/* 가릭 (E-ASH-B01), the knight who held the old kingdom's citadel to the end: 3.2 m, a long grooved fortress
   shield and a greatsword in one hand. The key boss of chapter 7 (def: js/data/enemies_c7.js, hall:
   js/data/rooms/arena_c7.js).
   Hall (room def): arena {x0, x1} (tiles) with a permanent refuge ledge at each end, and debris
   [[x0, x1], [x0, x1]] (tiles): the two outer strips of the floor, slabs that later rise. The rest is the
   centre floor, which never moves.
   Phase 1 - a slow, disciplined fortress: the shield blocks every frontal hit in neutral and in his windups
     (his back and his recoveries are open; he turns slowly; a hit in neutral makes him flinch once in a
     while). The fight opens with 성채 두 번 (A01: the blade's back taps the shield's edge twice, then a
     shield blow and a level cut). 문턱 지키기 (A02): the shield's foot set on the floor for 1.2 s, a shield
     charge, a chop over the shield at its end (heavy; 1.3 s open after it). A knight waiting on a refuge
     ledge gets the charge. Three blocked hits are answered at once - once the knight's swing has landed
     (he holds the shield up while one is coming, at most ~1.3 s). A knight inside him past his centre gets
     a heavy step away first. His windups keep real time: hit-stop from blows during them is made up.
   Phase 2 at 65 % - '…성채여, 일어서라.': he walks back to the centre, the crest lights, and from then on the
     outer debris rises on MJ's fixed 10 s cycle (2 s shaking and dust / 3 s rising 4 tiles / 3 s up / 2 s
     down); he keeps to the centre floor. 역상 군령 (A03, unblockable): the crest flashes, three stones shake
     on the floor along a fixed diagonal and a dotted guide shows it; a pale wave runs up that line from his
     sword (6 m). A knight who waits on raised debris gets the wave: he steps to the distance at which the
     line crosses the slab. 지킨 자의 반격 (A04): the shield lowered, the hilt to the chest, two quick cuts,
     a long stop; also his answer to three blocked hits.
   Phase 3 at 30 % - not anger but the forced end: he walks to the edge of the nearer debris and sets the
     shield down there (that slab comes to rest on it, up, for good), a short kingdom salute, then the
     greatsword in both hands (second sheet: a pauldron gone, the visor cracked, a bent knee, joints that move
     in jerks). 마지막 성문 (A05, heavy): three long cuts, the last straight down, then 1.6 s with the blade
     in the floor. Mixed in, through the same broken joints: Raul's three-beat pursuit and his low rising cut
     (which also reaches a knight on the raised slab). Every combo's direction is fixed before its first hit.
   Transitions happen at the next safe moment (never inside an attack); hazards are cancelled, the cue plays,
   and the first attack comes no sooner than 3.2 s after the transition began, with its whole windup.
   Several thresholds crossed at once are played in order. Debris never hurts and never pinches.
   Death: no words. The old kingdom's salute - on one knee, the sword's point on the floor, the left fist on
   the chest, the head bowed (the first hero's statue) - held. flags.garrick_down (+ the spawn's flag),
   event 'garrick_down', the hall opens, the music stops; story 'c7_garrick_down' after ~2 s if it exists.
   Story API (BC.C7): garrickTrigger(w) (room trigger; a hook BC.C7.onGarrickIntro(w), when set, plays first
   and must call startGarrick), startGarrick(w), garrickAnim(w, name) (holds 'sentinel', 'recognise',
   'idle', 'salute_death', ... for scenes; 'recognise' held when the fight starts skips his own wake). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const Mob = BC.Mob;

  // the debris cycle (ticks): warn 2 s, rise 3 s, hold 3 s, descend 2 s
  const CYC = 600, WARN = 120, RISE_END = 300, HOLD_END = 480;
  const RISE = 64;                    // px (4 tiles; a full jump reaches it)
  const NODMG = 120, SAFE = 72;       // transition: 2 s without damage, then 1.2 s before the first attack
  // the wave: from 18 px in front of him, 10 px up, along 28 degrees for 156 px, swept in 6 ticks
  const WAVE = { ox: 18, oy: -10, ang: 28, len: 156, sweep: 6 };
  const TAN = Math.tan(WAVE.ang * Math.PI / 180), COS = Math.cos(WAVE.ang * Math.PI / 180), SIN = Math.sin(WAVE.ang * Math.PI / 180);
  const FREE = { chase: 1, idle: 1, turn: 1 };
  const CUE = { tocentre: 1, command: 1, toshield: 1, salute: 1, wake: 1 };
  const SHIELD_UP = { chase: 1, idle: 1, turn: 0, step: 1, cwind: 1, cdash: 1, wake: 1, command: 1, tocentre: 1 };
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }
  function riders(world) {
    const out = [world.player.b];
    for (const e of world.ents) if ((e.enemy || e.npc) && !e.boss && !e.dead && e.b && !e.b.noClip) out.push(e.b);
    return out;
  }

  // ================================================================ hall pieces
  // an outer debris slab: a one-way mover whose top is flush with the floor while it is down. It carries
  // whoever stands on it (bodies on the floor over it too: the floor tiles win that race in the physics).
  function c7slab(world, sp, x, y) {
    const m = { x0: sp.x0, x1: sp.x1, top: y, dx: 0, dy: 0, slab: true };
    world.room.movers.push(m);
    const cx = (sp.x0 + sp.x1) / 2, base = sp.alt ? 'slab2' : 'slab';
    return {
      world, c7slab: true, tag: sp.tag, b: new BC.Body(cx, y, sp.x1 - sp.x0, 6), face: 1, sheet: 'fx_c7', anim: base, animT: 0, depth: 8.6,
      base, m, cx, floorY: y, h: 0, goal: 0, speed: 0, pinned: false, shaking: false,
      get x() { return this.b.x; },
      setGoal(h, ticks) { this.goal = h; this.speed = Math.max(0.2, Math.abs(h - this.h) / Math.max(1, ticks)); },
      setWarn(on) { if (this.shaking !== on) { this.shaking = on; this.anim = on ? base + '_warn' : base; this.animT = 0; } },
      tick() {
        this.animT++;
        const before = this.h;
        if (this.h !== this.goal) this.h = this.h < this.goal ? Math.min(this.goal, this.h + this.speed) : Math.max(this.goal, this.h - this.speed);
        let dy = before - this.h;            // < 0 while rising
        const rid = [];
        for (const b of riders(world)) {
          if (b.vy < 0) continue;
          if (b.mover === m || (b.ground && Math.abs(b.y - m.top) <= 1.5 && b.x + b.w / 2 > m.x0 && b.x - b.w / 2 < m.x1)) rid.push(b);
        }
        // never press a rider into a ceiling: hold still instead
        if (dy < 0) for (const b of rid) {
          if (world.room.solidPx(b.x - b.w / 2 + 1, b.y - b.h + dy) || world.room.solidPx(b.x + b.w / 2 - 1, b.y - b.h + dy)) { this.h = before; dy = 0; break; }
        }
        m.top = this.floorY - this.h; m.dy = dy; m.dx = 0;
        for (const b of rid) { b.y = m.top; b.ground = true; b.onPlat = true; b.mover = m; if (b.vy > 0) b.vy = 0; }
        this.b.y = m.top;
        this.b.x = this.cx + (this.shaking ? ((this.animT >> 1) % 3) - 1 : 0);
        if (this.shaking && this.animT % 12 === 3) world.event('land', { x: m.x0 + 8 + ((this.animT * 37) % (m.x1 - m.x0 - 16)), y: this.floorY, v: 2.4, dust: true });
        if (this.shaking && this.animT % 8 === 5) world.event('land', { x: (this.animT >> 3) & 1 ? m.x0 + 2 : m.x1 - 2, y: this.floorY, v: 2, dust: true });   // the seams spit grit
      },
    };
  }
  // 역상 군령: the wave sweeps up its fixed line in a few ticks; one hit per knight
  function c7wave(world, sp, x, y) {
    return {
      world, c7wave: true, b: new BC.Body(x, y, 8, 8), face: sp.face, sheet: 'fx_c7', anim: 'wave', animT: 0, depth: 11,
      hitSet: new Set(), t: 0, owner: sp.owner, s0: 0,
      get x() { return this.b.x; },
      tick() {
        this.t++; this.animT++;
        if (this.t <= sp.sweep + 1) {
          const s1 = Math.min(sp.len, sp.len * this.t / sp.sweep);
          for (let s = Math.max(0, this.s0 - 6); s <= s1; s += 6) {
            const cx = sp.ox + sp.face * s * COS, cy = sp.oy - s * SIN;
            const th = 3 + 5 * Math.pow(s / sp.len, 1.2);
            world.enemyAttack(this, { dmg: sp.dmg, grade: 'unblockable', knock: 3.2, launch: -3, id: 'order' }, [cx - 6, cy - th, 12, th * 2], { world: true });
          }
          this.s0 = s1;
        }
        if (this.t > 22) kill(this);
      },
    };
  }
  Object.assign(BC.ENT, { c7slab, c7wave });

  // ================================================================ GARRICK
  class Garrick extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.face = spec.face || -1;
      this.cyc = null;          // debris clock (ticks); null until the phase-2 command
      this.slabs = null;        // [left, right]
      this.pending = false;     // a phase threshold was crossed: played at the next safe moment
      this.first = true;        // the fight opens with 성채 두 번
      this.fx = [];             // the current attack's telegraph decos / wave
      this.blockT = 0;
      this.flinchAt = -999;
      if (!spec.active) this.setState('dormant', 'sentinel');
    }
    activate() {
      if (this.state !== 'dormant') return;
      this.aggro = true; this.noticed = true;
      if (this.hold === 'recognise') { this.hold = null; this.cd = 90; this.setState('chase'); return; }
      this.hold = null;
      this.cd = 30;
      this.setState('wake', 'recognise');
      this.animT = 88;          // from the moment he lifts the sword into his guard
    }
    s_dormant() { this.b.vx = 0; this.play(this.hold || 'sentinel', true); }
    s_wake() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= 72) this.setState('chase');
    }
    // ------------------------------------------------ the hall
    geo() {
      const w = this.world, d = w.room.def, a = d.arena || { x0: 0, x1: w.room.w };
      const z = d.debris || [[a.x0 + 3, a.x0 + 10], [a.x1 - 10, a.x1 - 3]];
      return { x0: a.x0 * T, x1: a.x1 * T, cL: z[0][1] * T, cR: z[1][0] * T, L: [z[0][0] * T, z[0][1] * T], R: [z[1][0] * T, z[1][1] * T], floor: this.floorY != null ? this.floorY : this.b.y };
    }
    makeSlabs() {
      const g = this.geo(), w = this.world;
      this.floorY = this.b.y;
      this.slabs = [g.L, g.R].map((z, i) => {
        w.spawn({ t: 'deco', sheet: 'fx_c7', anim: 'socket', depth: 8.4 }, (z[0] + z[1]) / 2, this.floorY);
        return w.spawn({ t: 'c7slab', x0: z[0], x1: z[1], alt: i === 1 }, (z[0] + z[1]) / 2, this.floorY);
      });
    }
    // the knight keeps out of his way: on a refuge ledge or raised debris, or (once the debris moves) on it
    camping() {
      const p = this.p, g = this.geo();
      if (!p || p.state === 'dead') return false;
      if (p.b.y < g.floor - 20) return true;
      return this.cyc != null && (p.b.x < g.cL - 4 || p.b.x > g.cR + 4);
    }
    clampLock() {
      super.clampLock();
      if (this.cyc != null && this.slabs && this.state !== 'dead') {   // the centre floor is his
        const g = this.geo(), b = this.b, lo = g.cL + b.w / 2 + 2, hi = g.cR - b.w / 2 - 2;
        if (b.x < lo) { b.x = lo; if (b.vx < 0) b.vx = 0; }
        if (b.x > hi) { b.x = hi; if (b.vx > 0) b.vx = 0; }
      }
    }
    tick() {
      // hit-stop (the world frozen by a blow) does not stretch his windups: the frozen ticks are made up at
      // once, so his blow lands at the same real time however often the knight strikes him meanwhile
      const wt = this.world.tick, gap = this.lastWt != null && wt - this.lastWt <= 16 ? wt - this.lastWt - 1 : 0;
      this.lastWt = wt;
      this.tick1();
      for (let i = 0; i < gap && this.windingUp(); i++) this.tick1();
    }
    windingUp() {
      if (this.state === 'attack' && this.atk) return this.st < this.atk.acts[0][0] - 1;
      return this.state === 'cwind';
    }
    tick1() {
      if (!this.slabs) this.makeSlabs();
      if (this.blockT > 0) this.blockT--;
      if (this.stepCd > 0) this.stepCd--;
      if (this.cyc != null && this.state !== 'dead') this.cycleTick();
      const st = this.stand;
      if (st && st.anim === 'shield_land' && st.animT >= 10) { st.anim = 'shield_stand'; st.animT = 0; }
      super.tick();
    }
    cycleTick() {
      const m = this.cyc++ % CYC, w = this.world;
      for (const s of this.slabs) {
        if (!s || s.pinned) continue;
        if (m === 0) { s.setWarn(true); w.event('rattle', { x: s.cx, y: s.floorY - 4 }); if (s === this.slabs[0] || this.slabs[0].pinned) w.event('shake', { mag: 1, t: 10 }); }
        if (m === WARN) { s.setWarn(false); s.setGoal(RISE, RISE_END - WARN); w.event('lift', { start: true, x: s.cx, y: s.floorY }); }
        if (m === RISE_END) w.event('lift', { stop: true, x: s.cx, y: s.floorY - RISE });
        if (m === HOLD_END) { s.setGoal(0, CYC - HOLD_END); w.event('lift', { start: true, x: s.cx, y: s.floorY - RISE }); }
        if (m === CYC - 1) { w.event('lift', { stop: true, x: s.cx, y: s.floorY }); w.event('land', { x: s.cx, y: s.floorY, v: 4, dust: true }); }
      }
    }
    // ------------------------------------------------ the shield (phases 1-2)
    guarding(p, mi) {
      if (this.phase >= 3 || this.state === 'dead') return false;
      if (mi && mi.pogo) return false;
      if (sign(p.b.x - this.b.x) !== this.face) return false;                 // his back is open
      let up = !!SHIELD_UP[this.state];
      if (this.state === 'attack' && this.atk) up = !this.atk.open && this.st - 1 < this.atk.acts[0][0] - 4;   // windups yes, swings and recoveries no
      if (!up) return false;
      this.blocks++;
      this.blockAt = this.world.tick;                 // the shield takes this hit's posture (x def.blockPost)
      if (this.state === 'chase' || this.state === 'idle') this.blockT = 12;
      if (this.blocks >= 3) { this.blocks = 0; this.wantCounter = true; this.cd = Math.min(this.cd, 24); }
      return true;
    }
    // ------------------------------------------------ choosing
    A(id) { return this.def.attacks.find(a => a.id === id); }
    choose(adx) {
      const ph = this.phase, p = this.p, pick = [];
      const add = (a, n) => { if (a && n > 0) pick.push([a, n]); };
      const camp = this.camping();
      if (this.first) { this.first = false; if (adx <= 110 && !camp) return this.A('castle'); }
      if (this.wantCounter) { this.wantCounter = false; if (ph < 3 && adx <= 100) return this.A(ph === 2 ? 'counter' : 'castle'); }
      const ready = id => !(this.cds[id] > 0);
      if (ph === 1) {
        if (camp && ready('threshold')) return 'threshold';
        if (adx <= 84) add(this.A('castle'), 1);
        if (adx > 90 && adx < 300 && ready('threshold')) add('threshold', adx > 150 ? 2 : 0.7);
      } else {
        const fits = this.waveFits();
        if (camp && fits && ready('order')) return this.A('order');
        const high = p.b.y < this.b.y - 40;          // up on raised debris: only the wave (or, later, the rising cut)
        if (ph === 2) {
          if (adx <= 84 && !high) add(this.A('castle'), 0.9);
          if (adx <= 108 && !high) add(this.A('counter'), 1.0);
          if (adx > 110 && adx < 300 && !camp && ready('threshold')) add('threshold', 1.2);
        } else {
          const above = p.b.y < this.b.y - 30;
          if (adx <= 132 && !above) add(this.A('gate'), 1.1);
          if (adx <= 110 && !above) add(this.A('triple'), 1.0);
          if (adx <= 100) add(this.A('rising'), above ? 3 : 0.6);
        }
        if (fits && ready('order') && adx > 36 && adx < 100 && !camp) add(this.A('order'), 0.5);
      }
      if (!pick.length) return null;
      let r = this.rng() * pick.reduce((s, o) => s + o[1], 0);
      for (const [a, n] of pick) { r -= n; if (r <= 0) return a; }
      return pick[pick.length - 1][0];
    }
    // the wave's band crosses the knight where he stands now (its line is fixed from where Garrick stands)
    waveFits() {
      const p = this.p, b = this.b;
      if (!p) return false;
      const hx = Math.abs(p.b.x - b.x) - WAVE.ox;
      if (hx < 0 || hx > WAVE.len * COS) return false;
      const band = -WAVE.oy + hx * TAN, feet = b.y - p.b.y;
      return band + 6 > feet && band - 6 < feet + p.b.h;
    }
    // where to stand so that the wave's line crosses the knight's middle (horizontal distance)
    waveDist() {
      const p = this.p, mid = this.b.y - p.b.y + p.b.h * 0.5;
      return clamp(WAVE.ox + (mid + WAVE.oy) / TAN, 30, WAVE.ox + WAVE.len * COS - 6);
    }
    // ------------------------------------------------ chase
    s_chase() {
      const p = this.p, b = this.b, def = this.def;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      if (this.pending) { this.nextPhase(); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      // the knight inside him, past his centre (where he could neither turn nor reach): a heavy step away first
      if (adx < 12 && sign(dx) !== this.face && Math.abs(p.b.y - b.y) < 24 && !(this.stepCd > 0) && this.canAct()) { this.stepOut(dx); return; }
      if (sign(dx) && sign(dx) !== this.face && adx > 8) { this.setState('turn', 'walk'); return; }
      // behind the shield he lets a swing already coming at him land first (at most ~1.3 s), then starts his own
      const swinging = this.phase < 3 && (p.state === 'attack' || p.state === 'skill') && adx < 90 && sign(dx) === this.face;
      this.holdT = swinging && this.cd <= 0 ? (this.holdT || 0) + 1 : 0;
      if (this.cd <= 0 && this.canAct() && this.blockT <= 0 && (!swinging || this.holdT > 80)) {
        const a = this.choose(adx);
        if (a === 'threshold') { this.setState('cwind', 'threshold'); return; }
        if (a) { this.startAttack(a); return; }
      }
      // measured steps; with the knight on the debris he takes the distance at which his wave crosses him
      const camp = this.phase >= 2 && this.camping();
      const want = camp ? this.waveDist() : this.phase >= 3 ? 58 : 64;
      let mv = 0;
      if (adx > want + 8) mv = sign(dx);
      else if (camp && adx < want - 8) mv = -sign(dx);
      const spd = this.phase >= 3 ? def.speed3 || def.speed : def.speed;
      b.vx = approach(b.vx, this.blockT > 0 ? 0 : mv * spd, 0.12);
      this.guardEdge();
      this.play(this.blockT > 0 ? 'block' : Math.abs(b.vx) > 0.15 ? 'walk' : 'idle', true);
    }
    s_turn() {   // slow: his back stays open for a while
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st >= (this.def.turnDelay || 26)) { this.face = sign(this.dx()) || -this.face; this.setState('chase'); }
    }
    stepOut(dx) {   // away from the knight, whichever side he stands on (his facing stays)
      this.stepDir = -(sign(dx) || this.face);
      this.stepCd = 120;
      this.setState('step', this.phase >= 3 ? 'walk' : 'block');
    }
    s_step() {
      const b = this.b;
      if (this.st === 1) { b.vx = this.stepDir * 3.4; this.world.event('step_big', { who: this, x: b.x, y: b.y }); }
      else b.vx = approach(b.vx, 0, 0.3);
      this.guardEdge();
      if (this.st === 12) this.world.event('land', { x: b.x, y: b.y, v: 3, dust: true });
      if (this.st >= 16) this.setState('chase');
    }
    // ------------------------------------------------ 문턱 지키기: the shield planted, the charge, the chop
    s_cwind() {
      const b = this.b, n = BC.mobAnimTotal(this.sheet, 'threshold', 72);
      b.vx = approach(b.vx, 0, 0.3);
      if (this.st < n - 20) this.face = sign(this.dx()) || this.face;
      if (this.st === 12) this.world.event('land', { x: b.x + this.face * 22, y: b.y, v: 4, dust: true });   // the shield's foot on the floor
      if (this.st === n - 18) {
        this.tele = 18; this.teleGrade = 'heavy'; this.armor = true;
        this.world.event('tele', { who: this, grade: 'heavy', x: b.x + this.face * 20, y: b.y - 50 });
      }
      if (this.tele > 0) this.tele--;
      if (this.st >= n) {
        this.dashDist = 0;
        this.dashMax = clamp(Math.abs(this.dx()) + 34, 110, 280);
        this.hitSet.clear(); this.dodgedSet = null; this.atkObjs = [];
        this.cds.threshold = this.phase >= 2 ? 300 : 240;
        this.setState('cdash', 'charge');
        this.world.event('eslash', { who: this, grade: 'heavy', kind: 'charge', x: b.x + this.face * 40, y: b.y - 40, big: true, id: 'charge' });
      }
    }
    s_cdash() {
      const b = this.b, v = this.def.dashV || 5.0, w = this.world;
      b.vx = this.face * v;
      this.dashDist += v;
      this.armor = true;
      if (this.tele > 0) this.tele--;
      w.enemyAttack(this, this.atkObj({ id: 'charge', dmg: this.def.dmgCharge || 50, grade: 'heavy', knock: 5.0, launch: -3 }, 0), [b.w / 2 - 14, -78, 34, 78]);
      if (this.st % 9 === 0) w.event('step_big', { who: this, x: b.x, y: b.y });
      const g = this.geo(), L = w.lock, fx = b.x + this.face * (b.w / 2 + 4);
      let stop = this.dashDist >= this.dashMax || !!b.hitWall || w.room.solidPx(fx, b.y - 8) || w.room.solidPx(fx, b.y - 40) ||
        (L && (fx <= L.x0 + 2 || fx >= L.x1 - 2)) || !this.groundAhead(fx);
      if (this.cyc != null && (fx <= g.cL + 2 || fx >= g.cR - 2)) stop = true;
      if (this.state !== 'cdash') return;            // parried (greatsword): staggered
      if (stop) {
        const f = this.face;
        b.vx = f * 1.2;
        this.armor = false;
        this.startAttack(this.A('chop'));
        this.face = f;                                // the chop keeps the charge's direction
      }
    }
    // ------------------------------------------------ 역상 군령: the line is fixed when the windup starts
    orderStart(a) {
      const b = this.b, w = this.world;
      this.clearFx();
      const o = this.waveO = { x: b.x + this.face * WAVE.ox, y: b.y + WAVE.oy, face: this.face };
      for (const k of [1, 3, 5]) {
        const x = o.x + o.face * WAVE.len * COS * k / 6;
        this.fx.push(w.spawn({ t: 'deco', sheet: 'fx_c7', anim: 'rubble', depth: 9.5, face: o.face }, x, BC.groundY(w, x, b.y - 40)));
      }
    }
    orderTick(t, a) {
      const w0 = a.acts[0][0], w = this.world, o = this.waveO;
      if (!o) return;
      if (t === 6 || t === 34 || t === 62) w.event('bell', { who: this, x: this.b.x + this.face * 14, y: this.b.y - 60, small: true });   // the crest flares
      if (t === Math.max(0, w0 - 44)) this.fx.push(w.spawn({ t: 'deco', sheet: 'fx_c7', anim: 'wave_tele', depth: 11, face: o.face }, o.x - o.face * 6, o.y + 4));
      if (t === w0) {
        this.clearFx();
        this.fx.push(w.spawn({ t: 'c7wave', ox: o.x, oy: o.y, face: o.face, len: WAVE.len, sweep: WAVE.sweep, dmg: this.atkPow * (a.dmg || 50), owner: this }, o.x - o.face * 6, o.y + 4));
        w.event('shake', { mag: 2, t: 8 });
      }
    }
    clearFx() { for (const e of this.fx) if (e && !e.c7wave) kill(e); this.fx = this.fx.filter(e => e && e.c7wave && !e.dead); }
    clearHazards() { for (const e of this.fx) kill(e); this.fx = []; this.waveO = null; }
    // ------------------------------------------------ damage, phases
    takeHit(src, h) {
      if (this.state === 'dead' || this.state === 'dormant') return 'none';
      if (CUE[this.state]) h = Object.assign({}, h, { post: 0 });
      const was = this.state;
      const r = super.takeHit(src, h);
      if (this.hp > 0) {
        // 준비 자세에는 경직: a hit that gets through in neutral stiffens him (not often)
        const now = this.world.tick;
        if (FREE[was] && this.state === was && now - this.flinchAt > 100) {
          this.flinchAt = now; this.hurtT = 16; this.atk = null;
          this.setState('hurt', 'hurt');
          this.b.vx = h.dir * 0.8;
        }
        this.checkPhase();
        if (this.pending && FREE[this.state]) this.nextPhase();
      }
      return r;
    }
    checkPhase() {
      const f = this.hp / this.hpMax, want = f <= 0.30 ? 3 : f <= 0.65 ? 2 : 1;
      if (want > this.phase) this.pending = true;
    }
    postureDmg(n, src) {
      if (CUE[this.state] || this.state === 'dormant') return false;
      if (this.blockAt === this.world.tick) n *= this.def.blockPost || 1;
      const r = super.postureDmg(n, src);
      if (r) { this.b.vx = -this.face * 3.4; this.clearHazards(); this.staggerT = this.def.breakT || 96; }   // pushed back 0.8 m
      return r;
    }
    // a parried beat knocks the shield (or the blade) aside: the rest of that attack does not come
    onParried(p, atk) {
      const W = BC.WEAPONS[p.form] || BC.WEAPONS.long;
      if (this.postureDmg((this.def.parryPost || 1) * (W.post * 2.2 + 12), p)) return;
      this.atk = null; this.armor = false; this.tele = 0; this.hopping = false;
      this.clearFx();
      this.staggerT = this.def.parryT || 30;
      this.cd = Math.max(this.cd, 20);
      this.setState('stagger', 'hurt');
      this.b.vx = -this.face * 1.6;
    }
    s_stagger() {
      super.s_stagger();
      if (this.state === 'chase' && this.pending) this.nextPhase();
    }
    s_hurt() {
      super.s_hurt();
      if (this.state === 'chase' && this.pending) this.nextPhase();
    }
    endAttack() {
      super.endAttack();
      this.clearFx();
      if (this.pending && this.state === 'chase') this.nextPhase();
    }
    nextPhase() {
      this.pending = false;
      if (this.phase >= 3) return;
      const n = this.phase + 1;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.hopping = false;
      this.post = Math.min(this.post, this.postMax * 0.4);
      this.wantCounter = false; this.blocks = 0; this.blockT = 0;
      this.clearHazards();
      this.phase = n;
      this.cueT0 = this.world.tick;
      this.world.event('phase', { who: this, phase: n });
      if (n === 2) this.setState('tocentre', 'walk');
      else {
        const g = this.geo();
        this.pinSide = Math.abs(this.b.x - g.cL) <= Math.abs(this.b.x - g.cR) ? -1 : 1;
        this.setState('toshield', 'walk');
      }
    }
    // the first attack after a cue: no sooner than NODMG + SAFE after the transition began
    endCue() {
      this.cd = Math.max(SAFE, NODMG + SAFE - (this.world.tick - (this.cueT0 || 0)));
      this.face = sign(this.dx()) || this.face;
      this.setState('chase');
      this.checkPhase();
    }
    walkTo(tx, lim) {
      const b = this.b, d = tx - b.x;
      if (Math.abs(d) <= 2 || this.st >= lim) { b.vx = 0; return true; }
      this.face = sign(d);
      b.vx = approach(b.vx, sign(d) * Math.min(0.8, Math.abs(d)), 0.2);
      this.play('walk', true);
      return false;
    }
    s_tocentre() {   // phase 2 cue: back on the centre floor, then the command
      const g = this.geo(), b = this.b;
      if (!this.walkTo(clamp(b.x, g.cL + b.w / 2 + 12, g.cR - b.w / 2 - 12), 240)) return;
      this.face = sign(this.dx()) || this.face;
      this.setState('command', 'command');
      this.say(this.def.commandLine || '…성채여, 일어서라.', 2400);
    }
    s_command() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st === 28 || this.st === 54 || this.st === 80) this.world.event('bell', { who: this, x: this.b.x + this.face * 14, y: this.b.y - 66, small: true });
      if (this.st === 40) this.world.event('shake', { mag: 2, t: 30 });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'command', 124)) { this.cyc = 0; this.endCue(); }
    }
    s_toshield() {   // phase 3 cue: to the edge of the nearer debris, facing it
      const g = this.geo(), b = this.b, side = this.pinSide || -1;
      if (!this.walkTo(side < 0 ? g.cL + b.w / 2 + 4 : g.cR - b.w / 2 - 4, 300)) return;
      this.face = side;
      this.sheet = this.def.sheet3 || this.sheet;
      this.shieldBroken = true;                       // no shield from here on (guard-break skills just hit)
      this.setState('salute', 'salute');
    }
    s_salute() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st === 30) this.plantShield();
      if (this.st >= BC.mobAnimTotal(this.sheet, 'salute', 106)) this.endCue();
    }
    // the shield set down just inside the debris strip: that slab comes to rest on it, up, for good
    plantShield() {
      const g = this.geo(), w = this.world, side = this.pinSide || this.face;
      const sx = side < 0 ? g.cL - 12 : g.cR + 12;
      kill(this.stand);
      this.stand = w.spawn({ t: 'deco', sheet: 'fx_c7', anim: 'shield_land', depth: 8.5, face: -side }, sx, this.floorY);
      w.event('land', { x: sx, y: this.floorY, v: 5, dust: true });
      w.event('block', { x: sx, y: this.floorY - 30, dir: side });
      const s = this.slabs && this.slabs[side < 0 ? 0 : 1];
      if (s) { s.pinned = true; s.setWarn(false); s.setGoal(RISE, 50); }
    }
    // ------------------------------------------------ death: the kingdom's salute, held
    die(src) {
      this.hp = 0; this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.pending = false; this.hopping = false;
      const w = this.world, g = w.game, exp = this.def.exp || 0, coin = this.def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      if (coin) g.prog.coin = (g.prog.coin || 0) + coin;
      w.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin, boss: true });
      BC.checkLevel && BC.checkLevel(w);
      g.flags.garrick_down = true;
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
      w.event('garrick_down', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2 });
      w.lock = null;
      w.clearMusic(3);
      this.clearHazards();
      this.cyc = null;
      if (this.slabs) for (const s of this.slabs) if (s && !s.pinned) { s.setWarn(false); s.setGoal(0, 90); }
      if (this.def.sheet3 && this.sheet !== this.def.sheet3) {   // fell with the shield still on his arm: it is set down now
        this.stand = w.spawn({ t: 'deco', sheet: 'fx_c7', anim: 'shield_land', depth: 9.5, face: this.face }, this.b.x - this.face * 24, this.b.y);
        this.sheet = this.def.sheet3;
      }
      this.hold = 'salute_death';
      this.setState('dead', 'salute_death');
    }
    s_dead() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      this.play('salute_death', true);
      if (this.st === 130 && BC.STORY && BC.STORY.c7_garrick_down) this.world.startStory('c7_garrick_down', { boss: this });
    }
  }
  BC.Garrick = Garrick;

  // ================================================================ story API
  BC.C7 = Object.assign(BC.C7 || {}, {
    garrick(w) { return w.findTag('garrick'); },
    garrickArena(w) {
      const a = w.room.def.arena;
      return a ? { x0: a.x0 * T, x1: a.x1 * T, cam: true } : { x0: 0, x1: w.room.pw, cam: true };
    },
    garrickTrigger(w) {
      const g = BC.C7.garrick(w);
      if (!g || g.state !== 'dormant' || w.game.flags.garrick_down) return;
      if (typeof BC.C7.onGarrickIntro === 'function') BC.C7.onGarrickIntro(w); else BC.C7.startGarrick(w);
    },
    startGarrick(w) {
      const g = BC.C7.garrick(w);
      if (!g || !(g instanceof Garrick) || g.state !== 'dormant') return false;
      w.lock = BC.C7.garrickArena(w);
      g.activate();
      w.setMusic(BC.MUSIC && BC.MUSIC.boss_garrick ? 'boss_garrick' : 'boss_knight', 0.4);
      return true;
    },
    // hold an animation for a scene ('sentinel', 'recognise', 'idle', 'salute_death', ...)
    garrickAnim(w, name) {
      const g = BC.C7.garrick(w);
      if (!g) return;
      if (!BC.mobHasAnim(g.sheet, name) && g.def.sheet3 && BC.mobHasAnim(g.def.sheet3, name)) g.sheet = g.def.sheet3;
      g.hold = name; g.play(name);
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
