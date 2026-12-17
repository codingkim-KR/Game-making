/* 문턱 수비대장 (R-GAT-B01), the successor captain posted at the grey gate after Erne freed it: 4.2 m, Erne-era gate armour
   gone wrong, a broken threshold beam as a shield, a narrow spear, one hand clamped into the handle of the last evacuation
   gate (a chain from his belt to the gate: he cannot leave it, the only thing left of him is the trained reflex of not
   letting go). He is not Morg. Def: js/data/enemies_s6.js (BC.ENEMIES.captain); art js/data/anim_s6.js (boss_captain,
   boss_captain2 = tag fallen, fx_s6); arena js/data/rooms/arena_s6.js (the real room s6_gate uses the same layout).
   Shield rule: the beam covers his front; a strike from the front is turned (posture only). He turns on one knee: slowly
   (0.75 s) when the knight is on the far side from the gate, quickly (0.25 s) when the knight is on the gate's side (he
   guards the handle first) - so lure him to the gate side, cross over, and the flank is open while he turns (x1.2 damage,
   posture x1.5). The chain holds him within ~7 m of the gate.
   Attacks (damage in the def):
     문턱 방패  (heavy: only the great sword parries) feet wide, the beam's foot shows a white line, a shove, then the beam is
                driven into the floor: he freezes in the 검사 자세 for 1.3 s (damage x1.3, posture x1.6): the counter window.
     후임의 창  (normal) the point slides through the slit, then a long low thrust.
     피난문 닫힘 (phase 2, unblockable, low) he hauls the handle; the door pillars' lamps flash; two floor bands close in
                (2.5-7 m either side of him, fixed at the start); the centre 5 m beside his body is safe.
     손잡이 사수 (phase 2, normal x2) winds the chain, one low whirl (jump it), then a thrust (parry it); open for 1.5 s after.
   Anti-safe-spot: 6 s in the same end of the arena: a separate flashing band closes over that end (same attack, fixed at the start).
   Phase 2 at 50 % (cue: the evacuation tag drops off the beam; the pillars slide 2.5 m in each side, arena 29 m).
   Story API (BC.S6): startCaptain(w), captainTrigger(w) (hook BC.S6.onCaptainIntro first), captainAnim(w, anim).
   Death: flags.captain_down, event 'captain_down', the arena opens; he kneels and only then lets go; story 's6_captain_down'. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const Mob = BC.Mob;

  const LEASH = 190, SHUT = 62, CAMP_T = 360, CAMP_R = 150;
  const FORM_HP = { long: 1.25, great: 1.0, rapier: 0.85 };
  const NOHIT = { dormant: 1, kneel: 1, dead: 1, cue: 1 };
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }
  const toast = (t, c) => { if (BC.C1 && BC.C1.toast) BC.C1.toast(t, c || 0xe6c065); };

  function gatewarn(world, sp, x, y) {
    return {
      world, warn: true, proj: true, mark: 'zone', b: new BC.Body(x, y, sp.w, 2), face: 1, t: 0, life: sp.life, alpha: 0.5,
      tick() { this.t++; this.alpha = 0.35 + 0.35 * (0.5 + 0.5 * Math.sin(this.t * 0.45)); if (this.t > this.life) kill(this); },
    };
  }
  // a floor band that bites for a few ticks (피난문 닫힘): unblockable, low
  function gatesweep(world, sp, x, y) {
    return {
      world, gatesweep: true, b: new BC.Body(x, y, sp.w, 22), face: 1, owner: sp.owner, t: 0, dmg: sp.dmg, hitSet: new Set(), x0: sp.x0, x1: sp.x1,
      tick() {
        this.t++;
        if (this.t === 1) {
          world.event('door', { slam: true, x: (this.x0 + this.x1) / 2, y: y - 6 });
          world.event('shake', { mag: 2, t: 8 });
          for (let i = 0; i < 3; i++) world.spawn({ t: 'gatefx', anim: 'dust', life: 16 }, this.x0 + (this.x1 - this.x0) * (i + 0.5) / 3, y);
        }
        if (this.t <= 9) world.enemyAttack(this, { dmg: this.dmg, grade: 'unblockable', knock: 3.2, id: 'close' }, [this.x0, y - 22, this.x1 - this.x0, 22], { world: true });
        else kill(this);
      },
    };
  }
  function gatefx(world, sp, x, y) {
    return { world, deco: true, b: new BC.Body(x, y, 8, 8), face: sp.face || 1, sheet: 'fx_s6', anim: sp.anim, animT: 0, depth: sp.depth || 9, t: 0,
      tick() { this.animT++; if (++this.t > (sp.life || 20)) kill(this); } };
  }
  // the evacuation tag falling off the beam
  function gatetag(world, sp, x, y) {
    return { world, deco: true, b: new BC.Body(x, y, 6, 6), face: 1, sheet: 'fx_s6', anim: 'tag', animT: 0, depth: 9, vy: -1.5, t: 0,
      tick() {
        this.animT++; this.t++; this.vy += 0.28; this.b.y += this.vy; this.b.x += sp.vx || 0.6;
        if (this.b.y >= sp.floor - 2) { this.b.y = sp.floor - 2; this.vy = 0; this.anim = 'tag'; if (this.t > sp.floorT) kill(this); }
      } };
  }
  // the last gate (the chain's anchor) and the two door pillars
  function gategate(world, sp, x, y) {
    return { world, gategate: true, tag: 'gate', b: new BC.Body(x, y, 40, 90), face: 1, sheet: 'fx_s6', anim: 'gate', animT: 0, depth: 6, pullT: 0,
      pull(n) { this.pullT = n; this.anim = 'gate_pull'; },
      tick() { this.animT++; if (this.pullT > 0 && --this.pullT === 0) this.anim = 'gate'; } };
  }
  function gatepillar(world, sp, x, y) {
    return { world, gatepillar: true, tag: sp.tag, b: new BC.Body(x, y, 20, 100), face: sp.face || 1, sheet: 'fx_s6', anim: 'pillar', animT: 0, depth: 7, mode: 'open', flashT: 0,
      set(m) { this.mode = m; this.anim = m === 'shut' ? 'pillar_shut' : 'pillar'; },
      flash(n) { this.flashT = n; this.anim = 'pillar_pull'; },
      tick() { this.animT++; if (this.flashT > 0 && --this.flashT === 0) this.anim = this.mode === 'shut' ? 'pillar_shut' : 'pillar'; } };
  }
  Object.assign(BC.ENT, { gatewarn, gatesweep, gatefx, gatetag, gategate, gatepillar });

  class Captain extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.face = spec.face || -1;
      this.pendingP = 0; this.campT = 0; this.campSide = 0; this.forceCorner = 0; this.turnDur = 0;
      if (!spec.active) this.setState('dormant', 'idle');
    }
    gate() { return this.world.findTag('gate'); }
    arena() {
      const a = this.world.room.def.arena, w = this.world;
      return a ? { x0: a.x0 * T, x1: a.x1 * T } : { x0: 0, x1: w.room.pw };
    }
    activate() {
      if (this.state !== 'dormant') return;
      this.aggro = true; this.noticed = true; this.cd = 80; this.hold = null;
      const p = this.p, k = (p && FORM_HP[p.form]) || 1;
      this.hpMax = Math.round(this.def.hp2 * k); this.hp = this.hpMax;
      const g = this.gate(); this.hx = g ? g.b.x : this.b.x;
      this.setState('chase');
    }
    s_dormant() { this.b.vx = 0; this.play(this.hold || 'idle', true); }
    hurtbox() { return NOHIT[this.state] ? null : super.hurtbox(); }
    clampLock() {
      super.clampLock();
      if (this.hx != null && this.state !== 'dead' && this.state !== 'kneel') {
        const b = this.b, lo = this.hx - LEASH, hi = this.hx + LEASH;
        if (b.x < lo) { b.x = lo; if (b.vx < 0) b.vx = 0; }
        if (b.x > hi) { b.x = hi; if (b.vx > 0) b.vx = 0; }
      }
    }
    // ------------------------------------------------ the shield and the openings
    open() { return this.state === 'turn' || this.state === 'inspect' || this.state === 'stagger'; }
    guarding(p, mi) {
      if (NOHIT[this.state] || this.open()) return false;
      if (mi && mi.pogo) return false;
      if (sign(p.b.x - this.b.x) !== this.face) return false;          // behind the beam
      if (this.state === 'attack' && this.atk && this.atk.id !== 'slam' && this.st - 1 >= this.atk.acts[0][0]) return false;
      this.blocks++;
      this.beamHit = 6;
      return true;
    }
    weakMul() {
      const a = this.atk;
      if (this.state === 'inspect') return { d: 1.3, p: 1.6 };
      if (this.state === 'turn') return { d: 1.2, p: 1.5 };
      if (this.state === 'attack' && a) {
        const t = this.st - 1;
        if (a.id === 'whirl' && t >= a.acts[1][1]) return { d: 1.3, p: 1.6 };
        if ((a.id === 'close' || a.id === 'corner') && t >= a.acts[a.acts.length - 1][1]) return { d: 1.15, p: 1.4 };
        if (a.id === 'spear' && t >= a.acts[0][1] + 8) return { d: 1.1, p: 1.3 };
      }
      return { d: 1, p: 1 };
    }
    takeHit(src, h) {
      if (NOHIT[this.state]) return 'none';
      const m = this.weakMul();
      if (m.d !== 1) h = Object.assign({}, h, { dmg: Math.round(h.dmg * m.d) });
      const r = super.takeHit(src, h);
      this.marks();
      if (this.state === 'chase' && !this.atk) this.nextBeat();
      return r;
    }
    postureDmg(n, src) { return super.postureDmg(n * this.weakMul().p, src); }
    marks() { if (this.hp > 0 && this.phase < 2 && this.hp / this.hpMax <= 0.5) this.pendingP = 2; }
    nextBeat() { if (this.pendingP) { const p = this.pendingP; this.pendingP = 0; this.toPhase(p); return true; } return false; }
    endAttack() {
      const a = this.atk;
      super.endAttack();
      if (a && a.id === 'slam' && this.state !== 'dead') { this.setState('inspect', 'inspect'); return; }
      if (this.state === 'chase') this.nextBeat();
    }
    // ------------------------------------------------ states
    s_chase() {
      const p = this.p, b = this.b;
      if (p && p.state !== 'dead') {
        if (this.nextBeat()) return;
        this.trackCamp();
        const dx = this.dx();
        if (sign(dx) && sign(dx) !== this.face && Math.abs(dx) > 10) {
          const toGate = this.hx != null && sign(this.hx - b.x) === sign(dx);
          this.turnDur = toGate ? 15 : 46;
          this.setState('turn', 'turn');
          this.turnTo = sign(dx);
          return;
        }
        if (this.forceCorner && this.cd <= 0 && this.canAct()) { this.startAttack(this.def.attacks.find(a => a.id === 'corner')); return; }
      }
      super.s_chase();
    }
    s_turn() {
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.4);
      if (this.st === Math.max(1, Math.round(this.turnDur * 0.5))) this.face = this.turnTo || this.face;
      if (this.st >= this.turnDur) { this.face = sign(this.dx()) || this.face; this.setState('chase'); }
    }
    s_inspect() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.play('inspect', true);
      if (this.st === 1) { this.world.event('rattle', { who: this, x: this.b.x, y: this.b.y - 30 }); }
      if (this.st >= 78) { this.cd = 24; this.setState('chase'); }
    }
    trackCamp() {
      const p = this.p, A = this.arena();
      const side = p.b.x < A.x0 + CAMP_R ? -1 : p.b.x > A.x1 - CAMP_R ? 1 : 0;
      if (side && side === this.campSide) this.campT++; else { this.campT = 0; this.campSide = side; }
      if (this.campT >= CAMP_T && !this.forceCorner) { this.forceCorner = side; this.campT = 0; }
    }
    // ------------------------------------------------ phases
    toPhase(n) {
      this.phase = n;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0;
      this.post = Math.min(this.post, this.postMax * 0.5);
      this.world.event('phase', { who: this, phase: n });
      this.setState('cue', 'phase2');
    }
    s_cue() {
      const w = this.world;
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.face = sign(this.dx()) || this.face;
      if (this.st === 30) {
        this.sheet = 'boss_captain2';
        w.spawn({ t: 'gatetag', floor: this.b.y, vx: this.face * 0.5, floorT: 200 }, this.b.x + this.face * 20, this.b.y - 78);
        const g = this.gate(); if (g) g.pull(40);
        for (const t of ['pillarL', 'pillarR']) { const q = w.findTag(t); if (q) q.flash(40); }
        w.event('shake', { mag: 2, t: 10 });
      }
      if (this.st >= 30 && w.lock && this.shrunk !== 1) {
        const k = Math.min(1, (this.st - 30) / 48), A = this.arena();
        w.lock.x0 = A.x0 + SHUT * k; w.lock.x1 = A.x1 - SHUT * k;
        if (k >= 1) { this.shrunk = 1; for (const t of ['pillarL', 'pillarR']) { const q = w.findTag(t); if (q) q.set('shut'); } }
      }
      if (this.st >= BC.mobAnimTotal(this.sheet, 'phase2', 82)) { this.cd = 30; this.setState('chase'); }
    }
    // ------------------------------------------------ attack helpers
    stepTick(t, a) {
      const b = this.b;
      if (a.id === 'slam' && t === a.acts[0][0] - 2) b.vx = this.face * 2.8;
      if (a.id === 'spear' && t === a.acts[0][0] - 1) b.vx = this.face * 1.6;
      if (a.id === 'whirl') { if (t === a.acts[0][0]) b.vx = this.face * 1.4; if (t === a.acts[1][0] - 2) b.vx = this.face * 2.2; }
      if (a.id === 'slam' && t === a.acts[0][1]) {
        this.world.spawn({ t: 'gatefx', anim: 'shock', face: this.face, life: 14 }, b.x + this.face * 44, b.y);
        this.world.event('door', { slam: true, x: b.x + this.face * 44, y: b.y - 6 });
        this.world.event('shake', { mag: 2, t: 8 });
      }
    }
    // 피난문 닫힘 / the corner band: bands fixed at the start of the windup
    callGate(t, a) {
      const b = this.b, w = this.world, A = this.arena();
      const w0 = a.acts[0][0];
      if (t === 0) {
        const bands = [];
        if (a.id === 'corner') {
          const side = this.forceCorner || (this.dx() > 0 ? 1 : -1);
          const lo = this.world.lock ? this.world.lock.x0 : A.x0, hi = this.world.lock ? this.world.lock.x1 : A.x1;
          bands.push(side < 0 ? [lo, lo + 210] : [hi - 210, hi]);
          this.forceCorner = 0; this.campT = 0;
          const q = w.findTag(side < 0 ? 'pillarL' : 'pillarR'); if (q) q.flash(w0 + 6);
        } else {
          const cx = b.x;
          bands.push([cx - 179, cx - 64], [cx + 64, cx + 179]);
          for (const tg of ['pillarL', 'pillarR']) { const q = w.findTag(tg); if (q) q.flash(w0 + 6); }
        }
        this.bands = bands.map(([x0, x1]) => [Math.max(x0, A.x0), Math.min(x1, A.x1)]).filter(([x0, x1]) => x1 > x0);
        const g = this.gate(); if (g) g.pull(w0);
        for (const [x0, x1] of this.bands) w.spawn({ t: 'gatewarn', w: x1 - x0, life: w0 + 2 }, (x0 + x1) / 2, b.y);
      }
      if (t === w0 && this.bands) {
        for (const [x0, x1] of this.bands) w.spawn({ t: 'gatesweep', owner: this, dmg: this.atkPow * a.dmg, x0, x1, w: x1 - x0 }, x0, b.y);
        w.event('eslash', { who: this, grade: 'unblockable', x: b.x, y: b.y - 40, id: 'close' });
      }
    }
    // ------------------------------------------------ death
    die(src) {
      this.hp = 0; this.atk = null; this.tele = 0; this.armor = false; this.broken = 0;
      const w = this.world, g = w.game, exp = this.def.exp || 0, coin = this.def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      if (coin) g.prog.coin = (g.prog.coin || 0) + coin;
      w.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin, boss: true });
      BC.checkLevel && BC.checkLevel(w);
      g.flags.captain_down = true;
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
      w.event('captain_down', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2 });
      w.lock = null;
      for (const t of ['pillarL', 'pillarR']) { const q = w.findTag(t); if (q) q.set('open'); }
      w.clearMusic(3);
      this.setState('kneel', 'defeat');
      this.hold = 'defeat';
    }
    s_kneel() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 110) {
        this.hold = 'death';
        this.setState('dead', 'death');
        if (BC.STORY && BC.STORY.s6_captain_down) this.world.startStory('s6_captain_down', { boss: this });
      }
    }
  }
  BC.Captain = Captain;

  BC.S6 = Object.assign(BC.S6 || {}, {
    captain(w) { return w.findTag('captain'); },
    captainArena(w) {
      const a = w.room.def.arena;
      return a ? { x0: a.x0 * T, x1: a.x1 * T, cam: true } : { x0: 0, x1: w.room.pw, cam: true };
    },
    captainTrigger(w) {
      const r = BC.S6.captain(w);
      if (!r || r.state !== 'dormant' || w.game.flags.captain_down) return;
      if (typeof BC.S6.onCaptainIntro === 'function') BC.S6.onCaptainIntro(w); else BC.S6.startCaptain(w);
    },
    startCaptain(w) {
      const r = BC.S6.captain(w);
      if (!r || !(r instanceof Captain) || r.state !== 'dormant') return false;
      w.lock = BC.S6.captainArena(w);
      r.activate();
      w.setMusic(BC.MUSIC && BC.MUSIC.boss_warden ? 'boss_warden' : (BC.MUSIC && BC.MUSIC.boss_knight ? 'boss_knight' : null), 0.4);
      return true;
    },
    captainAnim(w, anim) { const r = BC.S6.captain(w); if (r) { r.hold = anim; r.play(anim); } },
  });
})(typeof window !== 'undefined' ? window : globalThis);
