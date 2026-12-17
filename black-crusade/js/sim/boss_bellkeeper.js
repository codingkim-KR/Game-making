/* 무음 종지기 (R-MON-B01), the silent bell-keeper of the ruined monastery, cycle 2 chapter 5 (optional boss, room s5_bell).
   On the day of the reversal he stopped the bells to keep the evacuation passage open; thirty years on, deaf and nameless, he
   still smothers every sound. A 7 m split bronze bell around a thin human torso: a pendulum on the far arm, a padded hammer in
   the near hand. Def `bellkeeper` in js/data/enemies_s5.js; art boss_bellkeeper (js/data/anim_mobs_s5.js).
   Phase 1 (start): 무음 내려찍기 slam (the three rim notches light in turn; heavy; the wrist glints white in the 1.5 s recovery:
     damage x1.2, posture x1.4) and 허공 종추, the pendulum hooked overhead then swung low (jump it) or high (stay down) (heavy).
   Phase 2 (HP <= 60 %): the bell tears (1.8 s, no damage dealt, then 1.2 s safe); two pieces of the shell fall in the middle as
     1.2 m steps (runtime solid tiles, drawn by bk_step). Adds 소거 맥동: a circle at his feet narrows three times, then a silence
     wave runs along the floor both ways (unblockable: jump it or stand on a step); then the ribcage stays open 1.5 s
     (damage x1.3, posture x1.6). And 종속의 사람: two pushes from inside the bell (heavy); the second one only goes outward,
     so stepping inside the rim lets it pass.
   Phase 3 (HP <= 25 %, after the current action): he holds his own breath (1.5 s, then 1.5 s safe). Adds 소리 없는 잔향: two
     lure plates are covered one after the other, the last one rings 1.8 s, then a low tremor runs from him toward that plate's
     side (unblockable; the other side and the steps are safe); the ribcage then stays open 2.2 s.
   Lure plates (bk_plate, three in the floor): strike one and it rings; his next blow goes to the plate, not to you (phase 1:
     only the two end plates answer; phase 3: after any plate his next attack waits 1.8 s).
   Anti safe-spot: 6 s in one corner and the next cycle is a low sweep across that corner, shown first as a red floor band.
   Avoid path: three hidden wall plates (bk_wallplate) in the room before the fight line; read all three first and he never
     wakes (flags s5_bell_avoided + s5_bell_done + s5_bell_records). Fight won: bellkeeper_down + s5_bell_done.
   Story hooks: BC.STORY.s5_bell_intro (fight start; the fight begins when it ends), s5_bell_after (after the kneel),
     s5_bell_avoid (after the third plate), s5_bell_plate1..3 (each plate); short built-in lines stand in for missing ones.
   API (BC.S5): bellTrigger(w) (the fight line), startBellkeeper(w), readPlate(w, plate), avoidBell(w), bellExit (door '2'
     target, set by the chapter: ['room', 'door']). */
'use strict';
(function (root) {
  const BC = root.BC;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp, T = BC.T;
  const Mob = BC.Mob;
  const FORM_HP = { long: 1.15, great: 1.0, rapier: 0.75 };
  const NOHIT = { dormant: 1, peace: 1, kneel: 1, dead: 1 };
  const N = '';
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }
  function snd(w, id, x, y, opt) { w.event('sound', { id, x, y, opt }); }
  const keeperOf = w => w.findTag('bellkeeper');

  // ---------------------------------------------------------------- entities
  // a floor band in the warning red: {w, life, owner, hold (the bossbot ignores it: the danger comes later)}
  function bkwarn(world, sp, x, y) {
    return {
      world, warn: true, proj: true, mark: 'zone', b: new BC.Body(x, y, sp.w || 40, 2), face: 1, t: 0, life: sp.life || 60, alpha: 0.5, owner: sp.owner,
      tick() {
        this.t++;
        this.alpha = 0.35 + 0.35 * (0.5 + 0.5 * Math.sin(this.t * 0.45));
        const o = this.owner;
        if (this.t > this.life || (o && (o.dead || o.state === 'dead'))) kill(this);
      },
    };
  }
  // 타종판: a small lure plate in the floor; {idx: 0 left, 1 middle, 2 right}
  function bk_plate(world, sp, x, y) {
    return {
      world, deco: true, plate: true, tag: sp.tag, idx: sp.idx || 0, b: new BC.Body(x, y, 22, 10), face: 1,
      sheet: 'fx_s5', anim: 'plate_dark', animT: 0, depth: 5, ringT: 0, covered: 0, blink: 0, tele: 0, teleGrade: 'unblockable',
      get x() { return this.b.x; },
      live() {
        const k = keeperOf(world);
        if (!k || !k.aggro || NOHIT[k.state]) return false;
        return !this.covered && (k.phase >= 2 || this.idx !== 1);
      },
      strikeBox() { return [this.b.x - 12, this.b.y - 18, 24, 18]; },
      struck() {
        if (!this.live()) { world.event('block', { x: this.b.x, y: this.b.y - 6, dir: 1, small: true }); return; }
        if (this.ringT > 0) return;
        this.ring(70);
        const k = keeperOf(world);
        if (k) k.hear(this);
      },
      ring(t) {
        this.ringT = t || 70;
        world.event('bell', { x: this.b.x, y: this.b.y - 8, small: true, vol: 0.7, ring: true });
        world.event('shake', { mag: 0.8, t: 4 });
      },
      tick() {
        this.animT++;
        if (this.ringT > 0) this.ringT--;
        const a = this.covered ? 'plate_dark' : this.ringT > 0 ? 'plate_ring' : this.live() ? 'plate' : 'plate_dark';
        if (this.anim !== a) { this.anim = a; this.animT = 0; }
        if (this.blink > 0) this.blink--;
        this.tele = this.blink > 0 && (this.blink >> 3) % 2 ? 4 : 0;
      },
    };
  }
  // 숨은 타종판 (the avoid path): {n: 1..3}; read it (interact)
  function bk_wallplate(world, sp, x, y) {
    const key = 's5_bell_plate' + sp.n;
    return {
      world, deco: true, b: new BC.Body(x, y, 16, 24), face: 1, sheet: 'fx_s5', anim: world.game.flags[key] ? 'wallplate_read' : 'wallplate', animT: 0,
      depth: sp.depth || 5, reach: 24, verb: '읽기', n: sp.n, tag: sp.tag,
      canInteract() { const k = keeperOf(world); return !world.lock && !(k && k.aggro); },
      interact() { BC.S5.readPlate(world, this); },
      tick() { this.animT++; this.anim = world.game.flags[key] ? 'wallplate_read' : 'wallplate'; },
    };
  }
  // a fallen piece of the bell shell (phase 2): 4 x 2 tiles of runtime solid from (tx, ty); x, y = its bottom centre
  function bk_step(world, sp, x, y) {
    return {
      world, deco: true, step: true, tag: sp.tag, b: new BC.Body(x, y - 150, 64, 32), face: sp.face || 1, sheet: 'fx_s5', anim: 'step', animT: 0, depth: 6,
      t: 0, landed: false, fy: y, tx: sp.tx, ty: sp.ty,
      tiles() { const out = []; for (let c = this.tx; c < this.tx + 4; c++) for (let r = this.ty; r < this.ty + 2; r++) out.push([c, r]); return out; },
      tick() {
        this.t++; this.animT++;
        if (this.landed) return;
        this.b.y = Math.min(this.fy, this.b.y + 1 + this.t * 0.45);
        if (this.b.y >= this.fy) { this.landed = true; this.place(); }
      },
      place() {
        const room = world.room, pb = world.player.b, top = this.ty * T;
        for (const [c, r] of this.tiles()) room.set(c, r, BC.TILE.SOLID);
        // never trap the knight: one standing where it lands ends up on top of it
        if (pb.x + pb.w / 2 > this.tx * T && pb.x - pb.w / 2 < (this.tx + 4) * T && pb.y > top) { pb.y = top; pb.vy = 0; }
        world.event('stomp', { x: this.b.x, y: this.fy, mag: 3, vol: 0.9, rate: 0.8 });
        world.event('break', { x: this.b.x, y: this.fy - 10 });
        world.event('shake', { mag: 3, t: 12 });
      },
    };
  }
  Object.assign(BC.ENT, { bkwarn, bk_plate, bk_wallplate, bk_step });

  // ================================================================ the bell-keeper
  class Bellkeeper extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true; this.face = spec.face || -1;
      this.pendingP = 0; this.lure = null; this.aimX = null; this.cornerT = 0; this.insideT = 0; this.cornerSide = 0; this.openT = 90; this.echoDue = false;
      this.stepTiles = null;
      if (world.game.flags.s5_bell_avoided) this.setState('peace', 'still');
      else if (!spec.active) this.setState('dormant', 'still');
    }
    // phase 2 and 3 draw the torn bell: every anim with a '2' version uses it
    play(a, keep) {
      if (this.phase >= 2 && a && BC.mobHasAnim(this.sheet, a + '2')) a = a + '2';
      super.play(a, keep);
    }
    dx() { return this.aimX != null ? this.aimX - this.b.x : super.dx(); }
    arena() {
      const L = this.world.lock;
      return L ? { x0: L.x0, x1: L.x1 } : { x0: 0, x1: this.world.room.pw };
    }
    activate() {
      if (this.state !== 'dormant') return;
      this.aggro = true; this.noticed = true; this.cd = 70;
      const p = this.p, k = (p && FORM_HP[p.form]) || 1;
      this.hpMax = Math.round(this.def.hp2 * k); this.hp = this.hpMax;
      this.setState('chase');
    }
    s_dormant() { this.b.vx = 0; this.play('still', true); }
    s_peace() { this.b.vx = 0; this.play('still', true); }
    hurtbox() { return NOHIT[this.state] ? null : super.hurtbox(); }
    // the steps are 1.2 m: he steps over them (they only stop the knight and the floor waves), never stops on one
    tick() {
      const S = this.stepTiles, room = this.world.room;
      if (S) for (const [c, r] of S) room.set(c, r, BC.TILE.E);
      super.tick();
      if (S) for (const [c, r] of S) room.set(c, r, BC.TILE.SOLID);
      const sp = this.onStep();
      if (sp && (this.state === 'chase' || this.state === 'shuffle')) {
        const p = this.p, mid = (sp[0] + sp[1]) / 2;
        const out = p ? (p.b.x < mid ? -1 : 1) : (this.b.x < mid ? -1 : 1);
        this.b.vx = out * (this.def.speed || 0.8);
        this.face = this.state === 'chase' ? out : this.face;
        this.play('walk', true);
      }
    }
    onStep() {
      const b = this.b;
      for (const sp of this.stepSpans || []) if (b.x > sp[0] - 22 && b.x < sp[1] + 22) return sp;
      return null;
    }
    attackOptions(adx, dy) { return this.onStep() ? [] : super.attackOptions(adx, dy); }
    // ------------------------------------------------ openings
    weakMul() {
      const a = this.atk;
      if (this.state === 'open') return { d: 1.3, p: 1.6 };
      if (this.state === 'attack' && a) {
        const t = this.st - 1;
        if (a.id === 'slam' && t >= a.acts[0][1] + 4) return { d: 1.2, p: 1.4 };        // the wrist after the third notch
        if ((a.id === 'pulse' || a.id === 'echo') && t >= a.acts[a.acts.length - 1][1]) return { d: 1.3, p: 1.6 };
      }
      return { d: 1, p: 1 };
    }
    takeHit(src, h) {
      if (NOHIT[this.state]) return 'none';
      const m = this.weakMul();
      if (m.d !== 1) h = Object.assign({}, h, { dmg: Math.round(h.dmg * m.d) });
      this.mat = m.d > 1 ? 'flesh' : 'armor';
      const r = super.takeHit(src, h);
      this.marks();
      if (this.free()) this.nextBeat();
      return r;
    }
    postureDmg(n, src) {
      if (this.state === 'tear' || this.state === 'hush') return false;      // a phase change is never cut short
      return super.postureDmg(n * this.weakMul().p, src);
    }
    marks() {
      if (this.hp <= 0) return;
      const f = this.hp / this.hpMax;
      if (this.phase < 2 && f <= 0.6) this.pendingP = 2;
      else if (this.phase === 2 && f <= 0.25) this.pendingP = 3;
    }
    free() { return this.state === 'chase' && !this.atk; }
    nextBeat() {
      if (this.pendingP) { this.toPhase(this.pendingP); return true; }
      return false;
    }
    // ------------------------------------------------ sound: the lure plates
    hear(plate) {
      if (NOHIT[this.state] || !this.aggro) return;
      this.lure = { x: plate.b.x, plate, t: this.world.tick };
      if (this.phase >= 3) this.cd = Math.max(this.cd, 108);      // "whichever plate first, the next attack starts 1.8 s later"
      this.world.event('tele', { grade: 'normal', x: plate.b.x, y: plate.b.y - 10 });
    }
    // ------------------------------------------------ chase
    s_chase() {
      const p = this.p, b = this.b;
      if (p && p.state !== 'dead' && this.nextBeat()) return;
      this.trackCorner();
      if (this.lure) { this.chaseLure(); return; }
      if (p && p.state !== 'dead' && this.cd <= 0 && this.canAct()) {
        if (this.echoDue && this.phase >= 3) { this.echoDue = false; this.startAttack(this.atkDef('echo')); return; }
        if (this.cornerT >= 360) { this.cornerT = 0; this.startSweep(); return; }
      }
      // a knight inside the rim: he gives ground (a heavy shuffle back) so the hammer has room
      if (p && p.state !== 'dead' && Math.abs(this.dx()) < 34 && Math.abs(this.dy()) < 40) this.insideT++; else this.insideT = 0;
      if (this.insideT > 30 && this.canAct()) { this.insideT = 0; this.face = sign(this.dx()) || this.face; this.setState('shuffle'); return; }
      // a turn is slow: he finishes the step before he faces the knight again
      super.s_chase();
      if (this.state === 'chase') this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
    }
    atkDef(id) { return this.def.attacks.find(a => a.id === id); }
    chaseLure() {
      const L = this.lure, b = this.b, A = this.arena();
      if (this.world.tick - L.t > 600) { this.lure = null; return; }      // a lure lasts 10 s; he hurries to it (1.5x his walk)
      const d = L.x - b.x, ad = Math.abs(d), want = 92;
      this.face = sign(d) || this.face;
      let mv = 0;
      if (ad > want + 8) mv = sign(d); else if (ad < want - 24) mv = -sign(d);
      const nx = b.x + mv * 10;
      if (nx < A.x0 + b.w / 2 + 4 || nx > A.x1 - b.w / 2 - 4) mv = 0;
      b.vx = approach(b.vx, mv * (this.def.speed || 0.8) * 1.5, 0.2);
      this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
      if (this.cd <= 0 && this.canAct() && (Math.abs(ad - want) <= 30 || mv === 0)) {
        this.aimX = L.x; this.lure = null;
        this.startAttack(this.atkDef('slam'));
        this.lured = true;
      }
    }
    // 6 s in one corner: a low sweep across it, shown first as a red floor band
    trackCorner() {
      const p = this.p, A = this.arena();
      if (!p || p.state === 'dead' || !this.world.lock) { this.cornerT = 0; return; }
      const side = p.b.x < A.x0 + 80 ? -1 : p.b.x > A.x1 - 80 ? 1 : 0;
      if (side && side === this.cornerSide) this.cornerT++;
      else { this.cornerSide = side; this.cornerT = 0; }
    }
    startSweep() {
      const A = this.arena(), side = this.cornerSide || sign(this.dx()) || 1;
      const wallX = side < 0 ? A.x0 : A.x1;
      this.sweepX = wallX;
      this.aimX = wallX;
      const a = Object.assign({}, this.atkDef('swing_lo'), { id: 'sweep', cd: 0,
        box: e => { const reach = Math.abs(e.sweepX - e.b.x) + 6; return [-12, -34, Math.max(172, reach + 12), 30]; } });
      this.startAttack(a);
      const x0 = side < 0 ? A.x0 : A.x1 - 150;
      this.world.spawn({ t: 'bkwarn', w: 150, life: this.atk.acts[0][0] + 4, owner: this }, x0 + 75, this.b.y);
    }
    // ------------------------------------------------ attacks (onTick hooks from the def)
    startAttack(a) {
      super.startAttack(a);
      if (this.aimX != null) this.face = sign(this.aimX - this.b.x) || this.face;
    }
    endAttack() {
      const a = this.atk;
      const id = a && a.id;
      super.endAttack();
      if (this.phase >= 2 && id !== 'pulse' && id !== 'echo') this.cd = Math.min(this.cd, this.def.rest2 != null ? this.def.rest2 : this.cd);   // torn: less breath between blows
      this.aimX = null; this.lured = false;
      if (id === 'echo') { this.openT = 132; this.uncover(); }
      if (id === 'pulse') this.openT = 90;
      if (this.state === 'chase') this.nextBeat();
    }
    slamTick(t, a) {
      const b = this.b, w0 = a.acts[0][0];
      if (t === 20 || t === 38 || t === 56) snd(this.world, 'bell_small', b.x, b.y - 30, { vol: 0.25, rate: 0.6 });   // the notches (no sound left in the bell)
      if (t === w0 + 2) {
        const x = b.x + this.face * 92;
        this.world.event('stomp', { x, y: b.y, mag: 3, vol: 0.9, rate: 0.9 });
        this.world.event('land', { x, y: b.y, v: 6, dust: true });
        this.world.event('shake', { mag: 2.5, t: 10 });
      }
    }
    swingTick(t, a) {
      if (t === 18) snd(this.world, 'chain_rattle', this.b.x, this.b.y - 120, { vol: 0.5, rate: 0.7 });
      if (t === a.acts[0][0] - 2) snd(this.world, 'whoosh_big', this.b.x, this.b.y - 40, { vol: 0.7, rate: 0.8 });
    }
    // 종속의 사람: the second push goes only outward (inside the rim is safe)
    pushTick(t, a) {
      const b = this.b;
      if (t === 10) this.world.event('land', { x: b.x + this.face * 30, y: b.y, v: 3, dust: true });   // the human hand on the floor
      for (const wv of a.acts) if (t === wv[0]) { b.vx = this.face * 1.2; snd(this.world, 'swing_heavy', b.x, b.y - 60, { vol: 0.6, rate: 0.7 }); }
    }
    // 소거 맥동: a circle at his feet narrows three times, then the silence wave both ways; the ribcage opens after
    pulseTick(t, a) {
      const b = this.b, w = this.world, fire = a.shootAt != null ? a.shootAt : a.acts[0][0];
      const steps = [0, Math.round(fire * 0.33), Math.round(fire * 0.66)];
      const k = steps.indexOf(t);
      if (k >= 0) {
        if (this.ring0) kill(this.ring0);
        this.ring0 = w.spawn({ t: 'bkwarn', w: 300 - k * 100, life: 9999, owner: this }, b.x, b.y);
        snd(w, 'bell_small', b.x, b.y - 30, { vol: 0.35 - k * 0.1, rate: 0.5 });
        // each narrowing is a red (unblockable) flash on him as well, so the count reads even with the floor covered
        this.tele = 12; this.teleGrade = 'unblockable';
        w.event('tele', { who: this, grade: 'unblockable', x: b.x + this.face * 6, y: b.y - b.h * 0.8 });
      }
      if (t === fire) {
        kill(this.ring0); this.ring0 = null;
        const sp = this.def.waveSpeed || 3.2;
        for (const s of [-1, 1]) {
          w.spawn({ t: 's5shot', anim: 'wave', vx: s * sp, vy: 0, dmg: this.atkPow * a.dmg, grade: 'unblockable', owner: this,
            life: Math.round((this.def.waveRange || 186) / sp), w: 22, h: 18, knock: 2.6, id: 'wave' }, b.x + s * 30, b.y);
        }
        w.event('shake', { mag: 2, t: 10 });
        snd(w, 'dark_pulse', b.x, b.y - 30, { vol: 0.8, rate: 0.8 });
      }
      if (t === a.acts[0][1] + 10) this.endAttack();      // straight into the opening (state 'open')
    }
    // 소리 없는 잔향 (phase 3): two plates covered in turn, the last one rings 1.8 s, a low tremor toward its side
    echoStart(a) {
      const plates = this.plates();
      const w0 = a.acts[0][0];
      if (!plates.length) { this.echo = { dir: sign(this.dx()) || this.face }; return; }
      // the last plate: the one on the knight's side, farthest from him (the far side stays open)
      const p = this.p, b = this.b;
      const pick = plates.slice().sort((u, v) => {
        const su = sign(u.b.x - b.x) === sign(p.b.x - b.x) ? 0 : 1, sv = sign(v.b.x - b.x) === sign(p.b.x - b.x) ? 0 : 1;
        return su - sv || Math.abs(v.b.x - b.x) - Math.abs(u.b.x - b.x);
      })[0];
      const others = plates.filter(q => q !== pick);
      const dir = sign(pick.b.x - b.x) || sign(this.dx()) || this.face;
      this.echo = { last: pick, others, dir, coverAt: [Math.round(w0 * 0.2), Math.round(w0 * 0.45)] };
      this.face = dir;
      const A = this.arena(), reach = this.def.echoRange || 204;
      const x0 = dir > 0 ? b.x + 10 : Math.max(A.x0, b.x - 10 - reach), x1 = dir > 0 ? Math.min(A.x1, b.x + 10 + reach) : b.x - 10;
      this.world.spawn({ t: 'bkwarn', w: x1 - x0, life: w0 + 2, owner: this }, (x0 + x1) / 2, b.y);
    }
    echoTick(t, a) {
      const E = this.echo, b = this.b, w = this.world, w0 = a.acts[0][0];
      if (!E) return;
      if (t < w0) this.face = E.dir;
      if (E.others) E.others.forEach((q, i) => { if (t === E.coverAt[i]) { q.covered = 1; w.event('land', { x: q.b.x, y: q.b.y, v: 2.4, dust: true }); } });
      if (E.last && t === E.coverAt[1]) { E.last.blink = w0 - t; E.last.ring(w0 - t + 20); }
      if (t === w0) {
        const sp = this.def.tremorSpeed || 5.0;
        w.spawn({ t: 's5shot', anim: 'tremor', vx: E.dir * sp, vy: 0, dmg: this.atkPow * a.dmg, grade: 'unblockable', owner: this,
          life: Math.round((this.def.echoRange || 204) / sp), w: 26, h: 16, knock: 2.8, id: 'tremor' }, b.x + E.dir * 20, b.y);
        w.event('shake', { mag: 3, t: 14 });
        snd(w, 'ground_crack', b.x, b.y, { vol: 0.8, rate: 0.8 });
      }
      if (t === a.acts[0][1] + 10) this.endAttack();
    }
    uncover() { for (const q of this.plates()) { q.covered = 0; q.blink = 0; } this.echo = null; }
    plates() { return this.world.ents.filter(e => e.plate && !e.dead); }
    s_shuffle() {
      const b = this.b, A = this.arena(), back = -this.face;
      const room = back < 0 ? b.x - A.x0 - b.w / 2 : A.x1 - b.w / 2 - b.x;
      b.vx = room > 8 ? back * 1.5 : 0;
      this.play('walk', true);
      if (this.st === 12 || this.st === 30) this.world.event('stomp', { x: b.x, y: b.y, mag: 1, vol: 0.5, rate: 0.8 });
      if (this.st >= 36 || room <= 8) { b.vx = 0; this.cd = Math.min(this.cd, 6); this.setState('chase'); }
    }
    // the ribcage held open after the wave / the echo
    s_open() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      this.play('open', true);
      if (this.st >= this.openT) { this.cd = Math.max(this.cd, 24); this.setState('chase'); }
    }
    s_stagger() {
      super.s_stagger();
      if (this.state === 'chase') this.nextBeat();
    }
    // ------------------------------------------------ phases
    cancelAll() {
      this.atk = null; this.tele = 0; this.armor = false; this.lure = null; this.aimX = null; this.hopping = false; this.broken = 0;
      for (const e of this.world.ents) if (e !== this && e.owner === this && !e.plate) kill(e);
      if (this.ring0) { kill(this.ring0); this.ring0 = null; }
      this.uncover();
    }
    toPhase(n) {
      this.pendingP = 0;
      this.cancelAll();
      this.phase = n;
      this.world.event('phase', { who: this, phase: n });
      if (n === 2) { this.setState('tear', 'tear'); snd(this.world, 'collapse_rumble', this.b.x, this.b.y - 80, { vol: 0.8 }); }
      else { this.setState('hush', 'hush'); this.echoDue = true; }
    }
    s_tear() {      // the bell tears; the first real breath; two shell pieces fall as steps
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.3);
      if (this.st === 30) snd(this.world, 'heartbeat', b.x, b.y - 80, { vol: 0.7 });
      if (this.st === 46) this.dropSteps();
      if (this.st >= BC.mobAnimTotal(this.sheet, 'tear', 108)) { this.cd = 72; this.setState('chase'); this.marks(); }
    }
    s_hush() {      // he gathers his hands into his own chest to stop the breath
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st >= BC.mobAnimTotal(this.sheet, 'hush', 90)) { this.cd = 90; this.setState('chase'); }
    }
    dropSteps() {
      if (this.stepTiles) return;
      const w = this.world, def = w.room.def, A = this.arena();
      const xs = def.bellSteps || [Math.round((A.x0 + (A.x1 - A.x0) * 0.3) / T) - 2, Math.round((A.x0 + (A.x1 - A.x0) * 0.7) / T) - 2];
      const floorRow = Math.floor(this.b.y / T);
      this.stepTiles = []; this.stepSpans = xs.map(tx => [tx * T, (tx + 4) * T]);
      xs.forEach((tx, i) => {
        const st = w.spawn({ t: 'bk_step', tx, ty: floorRow - 2, face: i ? -1 : 1, tag: 'bk_step' + i }, (tx + 2) * T, floorRow * T);
        if (st) for (let c = tx; c < tx + 4; c++) for (let r = floorRow - 2; r < floorRow; r++) this.stepTiles.push([c, r]);
      });
    }
    // ------------------------------------------------ the end
    die(src) {
      this.cancelAll();
      this.hp = 0;
      const w = this.world, g = w.game, exp = this.def.exp || 0, coin = this.def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      if (coin) g.prog.coin = (g.prog.coin || 0) + coin;
      w.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin, boss: true });
      BC.checkLevel && BC.checkLevel(w);
      g.flags.bellkeeper_down = true; g.flags.s5_bell_done = true;
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
      w.lock = null;
      w.clearMusic(3);
      this.setState('kneel', 'stagger');
    }
    s_kneel() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 100) {
        this.setState('dead', 'death');
        const w = this.world;
        w.startStory(BC.STORY && BC.STORY.s5_bell_after ? 's5_bell_after' : LINES.after, { boss: this });
      }
    }
  }
  BC.Bellkeeper = Bellkeeper;

  // ================================================================ lines (stand-ins until the chapter's story file has its own)
  const LINES = {
    intro: [
      { letterbox: true, hud: false },
      { who: N, say: '갈라진 종 안에 사람의 몸통이 서 있다. 아무 소리도 나지 않는다.' },
      { who: '세인', say: '지나가야 합니다. 길을 비켜 주십시오.' },
      { letterbox: false, hud: true },
    ],
    after: [
      { who: N, say: '종지기가 무릎을 꿇는다. 처음으로 숨소리가 들린다.' },
      { who: N, say: '종 안쪽에 새긴 기록을 챙겼다.' },
    ],
    plate: {
      1: [{ who: N, say: '벽 속의 작은 타종판. 새긴 글이 남아 있다.' }, { who: N, say: '"반전의 날. 종을 멈춤. 피난 통로를 열어 둠."' }],
      2: [{ who: N, say: '"종이 울리면 사람이 쓰러졌다. 줄을 모두 끊었다."' }],
      3: [{ who: N, say: '"이름은 잊어도 된다. 소리만 막으면 된다."' }],
    },
    avoid: [
      { who: N, say: '세 판의 기록이 맞아떨어진다. 종지기는 아직 통로를 지키고 있을 뿐이다.' },
      { who: '세인', say: '싸울 까닭이 없군요. 기록만 가져가겠습니다.' },
      { who: N, say: '종지기의 기록을 챙겼다.' },
    ],
  };

  // ================================================================ story API
  BC.S5 = Object.assign(BC.S5 || {}, {
    bellExit: BC.S5 && BC.S5.bellExit || null,
    keeper: keeperOf,
    bellArena(w) {
      const a = w.room.def.arena;
      return a ? { x0: a.x0 * T, x1: a.x1 * T, cam: true } : { x0: 0, x1: w.room.pw, cam: true };
    },
    // the fight line (room trigger)
    bellTrigger(w) {
      const k = keeperOf(w), f = w.game.flags;
      if (!k || k.state !== 'dormant' || f.s5_bell_done) return;
      f.s5_bell_seen = true;
      const go = () => BC.S5.startBellkeeper(w);
      w.lock = BC.S5.bellArena(w);       // no walking back out while he wakes
      w.startStory(BC.STORY && BC.STORY.s5_bell_intro ? 's5_bell_intro' : LINES.intro, { boss: k, done: go });
      if (BC.S5.autoStart) go();         // headless runs without a story player
    },
    startBellkeeper(w) {
      const k = keeperOf(w);
      if (!k || !(k instanceof Bellkeeper) || k.state !== 'dormant') return false;
      w.lock = BC.S5.bellArena(w);
      k.activate();
      w.setMusic(BC.MUSIC && BC.MUSIC.boss_beast ? 'boss_beast' : null, 0.4);
      return true;
    },
    readPlate(w, plate) {
      const f = w.game.flags, n = plate.n, k = keeperOf(w);
      f['s5_bell_plate' + n] = true;
      const avoid = f.s5_bell_plate1 && f.s5_bell_plate2 && f.s5_bell_plate3 && !f.s5_bell_done && (!k || k.state === 'dormant');
      const own = BC.STORY && BC.STORY['s5_bell_plate' + n] ? 's5_bell_plate' + n : LINES.plate[n];
      if (!avoid) { w.startStory(own, { sign: plate }); return; }
      BC.S5.avoidBell(w);
      const tail = BC.STORY && BC.STORY.s5_bell_avoid ? 's5_bell_avoid' : LINES.avoid;
      if (typeof own !== 'string' && typeof tail !== 'string') w.startStory(own.concat(tail), { sign: plate });
      else w.startStory(own, { sign: plate, done: () => w.startStory(tail, { sign: plate }) });
    },
    avoidBell(w) {
      const f = w.game.flags;
      f.s5_bell_avoided = true; f.s5_bell_done = true; f.s5_bell_records = true;
      const k = keeperOf(w);
      if (k && k.state === 'dormant') k.setState('peace', 'still');
      if (BC.C1 && BC.C1.toast) BC.C1.toast('종지기의 기록을 챙겼다', 0xe6c065);
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
