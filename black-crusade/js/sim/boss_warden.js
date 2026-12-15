/* 밀매 감시관 (B-MKT-B01), the smuggling warden of the cargo yard: 2.15 m, a cargo chain wound on his arm
   with a cleaver on its end. The site boss of chapter 5 (the def is in js/data/enemies_c5.js).
   Phase 1: 두 짐표 (he taps the tags on his chest, two cuts: normal) and 사슬 송장 (the chain thrown along
   the floor with the cleaver on its end: heavy, ~5 m).
   Phase 2 at 50 %: he walks back to the centre floor, reads the ledger and shuts it (no damage during the
   cue), then adds
     장부 폐쇄: the side barriers close on a fixed cycle - left shut 6 s, both open 2 s, right shut 6 s, both
       open 2 s - each slam pulled down by the chain overhead (1.5 s windup, a red band over that side). The
       slam sweeps the side zone (unblockable; whoever is caught is shoved to the centre). The centre floor
       always stays, he never leaves it, and nothing hits through a barrier. The barriers keep their cycle
       even when he is staggered; he never starts an attack that would run into a pull.
     회계 없는 처분: the cleaver in both hands, one forward chop (heavy).
   Weakness: the chain hand empty for 1.2 s (72 ticks) after each slam, and the 1.2 s reel-back after a
   thrown chain: posture damage x1.8, damage x1.25 (and no attacks after a slam until he catches it).
   Story API (BC.C5): startWarden(w) locks the arena (room.def.arena, tiles), wakes him and plays
   'boss_warden' (else 'boss_knight'); wardenTrigger(w) is the room trigger (a story hook
   BC.C5.onWardenIntro(w), when set, plays first and must call startWarden); wardenAnim(w, anim) holds an anim
   ('intro', 'idle', 'defeat') for scenes. Death: flags.warden_down, event 'warden_down', the arena opens; he
   kneels ('defeat', ~1.8 s), then falls ('death'); story 'c5_warden_down' starts if it exists. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const Mob = BC.Mob;

  // the closing cycle in ticks from the first slam
  const CYCLE = 960, SHUT = 360, R_AT = 480, LEAD = 90, EMPTY = 72;
  const HAUL = 52;          // he hauls on the chain for the last 52 ticks of the warning (the anim's last windup frames)
  const BAR_W = 22, BAR_H = 74;
  const FREE = { chase: 1, idle: 1, turn: 1 };
  const NOHIT = { dormant: 1, ledger: 1, kneel: 1, dead: 1 };
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }

  // a red band on the floor over the side about to close (mark 'zone'; bots read e.warn as a danger)
  function c5warn(world, sp, x, y) {
    return {
      world, warn: true, proj: true, mark: 'zone', b: new BC.Body(x, y, sp.w, 2), face: 1, t: 0, life: sp.life, alpha: 0.5,
      tick() {
        this.t++;
        this.alpha = 0.35 + 0.35 * (0.5 + 0.5 * Math.sin(this.t * 0.45));
        if (this.t > this.life) kill(this);
      },
    };
  }

  // a side barrier: a plank wall hung on a chain. {side: -1|1, park: centre x when open (at the arena's end),
  // shut: centre x when closed, dmg, owner}. It is a wall at any height in every state (open it only stands
  // at the end of the arena).
  function c5barrier(world, sp, x, y) {
    const side = sp.side;
    return {
      world, c5barrier: true, tag: sp.tag, b: new BC.Body(sp.park, y, BAR_W, BAR_H), face: -side, sheet: 'fx_c5', anim: 'bar_slam', animT: 0, depth: 7,
      side, state: 'open', st: 0, hitSet: new Set(), owner: sp.owner, from: sp.park, to: sp.park, dur: 1,
      get x() { return this.b.x; },
      front() { return this.b.x - side * BAR_W / 2; },      // the face toward the centre
      setAnim(a) { if (this.anim !== a) { this.anim = a; this.animT = 0; } },
      alarm() { if (this.state === 'open') this.setAnim('bar_warn'); },   // (not 'warn': the view and bots read e.warn as a warning shape)
      slam() { this.hitSet.clear(); this.go('slam', sp.shut, 9); world.event('rattle', { x: this.b.x, y: this.b.y - 60 }); },
      open() { if (this.state === 'shut' || this.state === 'slam') { this.go('opening', sp.park, 26); world.event('rattle', { x: this.b.x, y: this.b.y - 60 }); } },
      go(state, to, dur) { this.state = state; this.st = 0; this.from = this.b.x; this.to = to; this.dur = dur; },
      tick() {
        this.st++; this.animT++;
        const b = this.b;
        if (this.state === 'slam' || this.state === 'opening') {
          const k = Math.min(1, this.st / this.dur);
          const e = this.state === 'slam' ? k * k : k * (2 - k);
          const f0 = this.front();
          b.x = this.from + (this.to - this.from) * e;
          if (this.state === 'slam') {   // the sweep since the last tick, full height (unblockable)
            const f1 = this.front();
            const x0 = Math.min(f0, f1) - (side < 0 ? BAR_W : 0), x1 = Math.max(f0, f1) + (side > 0 ? BAR_W : 0);
            world.enemyAttack(this, { dmg: sp.dmg, grade: 'unblockable', knock: 3.4, id: 'bar' }, [x0, b.y - BAR_H, x1 - x0, BAR_H], { world: true });
          }
          if (k >= 1) {
            if (this.state === 'slam') {
              this.state = 'shut'; this.setAnim('bar_slam');
              world.event('door', { slam: true, x: b.x, y: b.y - 30 });
              world.event('shake', { mag: 3, t: 10 });
              world.event('land', { x: this.front(), y: b.y, v: 6, dust: true });
            } else { this.state = 'open'; this.setAnim('bar'); }
          }
        }
        if (this.anim === 'bar_slam' && this.animT >= 21) this.setAnim('bar');
        this.hold(world.player);
        const o = this.owner;
        if (o && !o.dead && o.state !== 'dead') this.hold(o);
      },
      hold(ent) {
        if (!ent || !ent.b) return;
        const eb = ent.b, f = this.front();
        if (side < 0 && eb.x < f + eb.w / 2) { eb.x = f + eb.w / 2; if (eb.vx < 0) eb.vx = 0; }
        if (side > 0 && eb.x > f - eb.w / 2) { eb.x = f - eb.w / 2; if (eb.vx > 0) eb.vx = 0; }
      },
      retire() {   // hauled up out of sight when the warden falls
        world.event('land', { x: this.b.x, y: this.b.y, v: 4, dust: true });
        world.event('rattle', { x: this.b.x, y: this.b.y - 60 });
        kill(this);
      },
    };
  }
  Object.assign(BC.ENT, { c5warn, c5barrier });

  class Warden extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.face = spec.face || -1;
      this.cyc = null;        // phase-2 clock (ticks from the first slam); null until the ledger is shut
      this.emptyT = 0;        // the chain hand is empty
      this.bars = null;       // [left, right]
      this.inCentre = false;
      if (!spec.active) this.setState('dormant', 'idle');
    }
    activate() {
      if (this.state !== 'dormant') return;
      this.aggro = true; this.noticed = true; this.cd = 40; this.hold = null;
      this.setState('chase');
      this.raiseBars();
    }
    s_dormant() { this.b.vx = 0; this.play(this.hold || 'idle', true); }
    // arena geometry: ends (x0, x1) and the inner edges of the two side zones (iL, iR)
    geo() {
      const w = this.world, a = w.room.def.arena;
      const x0 = a ? a.x0 * T : 0, x1 = a ? a.x1 * T : w.room.pw;
      const sz = (w.room.def.sideZone || this.def.sideZone || 8) * T;
      return { x0, x1, iL: x0 + sz, iR: x1 - sz };
    }
    bar(side) { return this.bars ? this.bars[side < 0 ? 0 : 1] : null; }
    raiseBars() {
      if (this.bars) return;
      const g = this.geo(), w = this.world, dmg = this.atkPow * (this.def.dmgBar || 44);
      this.bars = [-1, 1].map(side => {
        const park = side < 0 ? g.x0 + BAR_W / 2 : g.x1 - BAR_W / 2;
        const bar = w.spawn({ t: 'c5barrier', side, park, shut: side < 0 ? g.iL - BAR_W / 2 : g.iR + BAR_W / 2, dmg, owner: this },
          park, BC.groundY(w, park, this.b.y - 20));
        w.event('land', { x: park, y: bar ? bar.b.y : this.b.y, v: 5, dust: true });
        return bar;
      });
    }
    retireBars() { if (this.bars) for (const b of this.bars) if (b && !b.dead) b.retire(); this.bars = null; }

    tick() {
      if (this.emptyT > 0) this.emptyT--;
      if (this.book && this.book.anim === 'ledger_drop' && this.book.animT >= 18) { this.book.anim = 'ledger'; this.book.animT = 0; }
      if (this.cyc != null && this.state !== 'dead' && this.state !== 'kneel') this.cycleTick();
      super.tick();
    }
    // ------------------------------------------------ 장부 폐쇄: the fixed cycle
    cycleTick() {
      const c = this.cyc++, m = ((c % CYCLE) + CYCLE) % CYCLE;
      if (m === CYCLE - LEAD) this.pullWarn(-1);
      if (m === R_AT - LEAD) this.pullWarn(1);
      if (m === CYCLE - HAUL) this.pullStart(-1);
      if (m === R_AT - HAUL) this.pullStart(1);
      if (c < 0) return;
      if (m === 0) this.slam(-1);
      if (m === R_AT) this.slam(1);
      if (m === SHUT) { const b = this.bar(-1); if (b) b.open(); }
      if (m === R_AT + SHUT) { const b = this.bar(1); if (b) b.open(); }
    }
    untilPull() {
      if (this.cyc == null) return 1e9;
      const m = ((this.cyc % CYCLE) + CYCLE) % CYCLE;
      let best = 1e9;
      for (const q of [CYCLE - HAUL, R_AT - HAUL]) { let d = q - m; if (d < 0) d += CYCLE; best = Math.min(best, d); }
      return best;
    }
    // 1.5 s before a slam: the red band over that side, the barrier's warning marks
    pullWarn(side) {
      const g = this.geo(), w = this.world;
      const zx = side < 0 ? (g.x0 + g.iL) / 2 : (g.iR + g.x1) / 2, zw = g.iL - g.x0;
      const gy = this.b.y;   // the yard's floor (the band lies under the low stands)
      kill(this.zone);
      this.zone = w.spawn({ t: 'c5warn', w: zw, life: LEAD + 4 }, zx, gy);
      w.event('tele', { grade: 'unblockable', x: zx, y: gy - 6 });
      const bar = this.bar(side);
      if (bar) bar.alarm();
    }
    // he hauls on the chain overhead when his hands are free (the barrier comes down either way); the
    // anim joins at its hauling frames so the slam lands on its frame
    pullStart(side) {
      if (!FREE[this.state]) return;
      this.atk = null; this.tele = 0; this.armor = false;
      this.setState('pull', 'pull');
      this.st = LEAD - HAUL; this.animT = LEAD - HAUL;
    }
    slam(side) {
      const bar = this.bar(side);
      if (bar) bar.slam();
      if (this.state === 'pull') this.emptyT = EMPTY;   // the chain went up with the barrier
    }
    s_pull() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st === LEAD - 22) { this.tele = 16; this.teleGrade = 'unblockable'; }
      if (this.tele > 0) this.tele--;
      if (this.st < LEAD && this.st % 24 === 6) this.world.event('rattle', { who: this, x: this.b.x, y: this.b.y - 80 });
      if (this.st > LEAD + 2 && this.emptyT <= 0) this.setState('catch', 'catch');
    }
    s_empty() {   // flinched while the hand was empty: still empty
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.play('empty', true);
      if (this.emptyT <= 0) this.setState('catch', 'catch');
    }
    s_catch() {   // the cleaver drops back into his hand along the chain
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st === 6) this.world.event('rattle', { who: this, x: this.b.x, y: this.b.y - 60 });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'catch', 20)) { this.cd = Math.max(this.cd, 12); this.setState('chase'); }
    }
    // the reel-back after a thrown chain counts as the empty hand too
    reeling() {
      const a = this.atk;
      return this.state === 'attack' && a && a.id === 'chain' && this.st - 1 >= a.acts[0][1];
    }
    weak() { return this.emptyT > 0 || this.reeling(); }
    clampLock() {
      super.clampLock();
      if (this.phase >= 2 && this.inCentre) {   // phase 2: the centre floor is his
        const g = this.geo(), b = this.b, lo = g.iL + b.w / 2 + 2, hi = g.iR - b.w / 2 - 2;
        if (b.x < lo) { b.x = lo; if (b.vx < 0) b.vx = 0; }
        if (b.x > hi) { b.x = hi; if (b.vx > 0) b.vx = 0; }
      }
    }
    // ------------------------------------------------ choices
    // free floor ahead (to the arena's end or a barrier's face), px from his centre
    freeAhead(dir) {
      const g = this.geo(), b = this.b;
      let edge = dir > 0 ? g.x1 : g.x0;
      if (this.bars) for (const bar of this.bars) if (bar && !bar.dead && bar.side === dir) { const f = bar.front(); edge = dir > 0 ? Math.min(edge, f) : Math.max(edge, f); }
      return Math.abs(edge - b.x);
    }
    chainRoom() { return this.freeAhead(sign(this.dx()) || this.face) >= 100; }
    // the chain stops at a barrier (nothing hits through it)
    chainBox() {
      const L = this.freeAhead(this.face);
      return [12, -24, clamp(L - 12, 0, 126), 38];
    }
    fits(a) { return this.phase < 2 || BC.mobTiming(this.def, a, this.sheet).total + 6 <= this.untilPull(); }
    s_chase() {
      const p = this.p, b = this.b, def = this.def;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      if (this.pendingP2) { this.pendingP2 = false; this.toPhase2(); return; }
      if (this.emptyT > 0) { this.setState('empty', 'empty'); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      this.face = sign(dx) || this.face;
      if (this.cd <= 0 && this.canAct()) {
        const opts = this.attackOptions(adx, this.dy()).filter(a => this.fits(a));
        if (opts.length) { this.startAttack(this.pickAttack(opts)); return; }
      }
      // measured steps: he keeps about two metres
      const keep = def.keep || 44;
      let mv = 0;
      if (adx > keep + 8) mv = sign(dx);
      if (mv && Math.abs(b.x + mv * 8 - this.home) > (def.leash || 2000)) mv = 0;
      b.vx = approach(b.vx, mv * (adx > 150 ? def.speed : def.walk), 0.2);
      this.guardEdge();
      this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
    }
    // ------------------------------------------------ damage, phase 2
    takeHit(src, h) {
      if (NOHIT[this.state]) return 'none';
      if (this.weak()) h = Object.assign({}, h, { dmg: Math.round(h.dmg * 1.25) });
      const r = super.takeHit(src, h);
      if (this.phase === 1 && this.hp > 0 && this.hp <= this.hpMax * 0.5) this.pendingP2 = true;
      if (this.pendingP2 && this.state !== 'attack' && this.state !== 'stagger') { this.pendingP2 = false; this.toPhase2(); }
      return r;
    }
    postureDmg(n, src) { return super.postureDmg(this.weak() ? n * 1.8 : n, src); }
    s_stagger() {
      super.s_stagger();
      if (this.state === 'chase' && this.pendingP2) { this.pendingP2 = false; this.toPhase2(); }
    }
    endAttack() {
      super.endAttack();
      if (this.pendingP2 && this.state === 'chase') { this.pendingP2 = false; this.toPhase2(); }
    }
    toPhase2() {
      this.phase = 2;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.post = Math.min(this.post, this.postMax * 0.5);
      this.emptyT = 0;
      this.world.event('phase', { who: this, phase: 2 });
      this.setState('tocentre', 'walk');
    }
    s_tocentre() {   // back to the centre floor, then the ledger
      const g = this.geo(), b = this.b;
      const tx = clamp(b.x, g.iL + b.w / 2 + 10, g.iR - b.w / 2 - 10), d = tx - b.x;
      if (Math.abs(d) > 2 && this.st < 240) {
        this.face = sign(d);
        b.vx = approach(b.vx, sign(d) * 1.3, 0.2);
        this.play('walk', true);
        return;
      }
      b.vx = 0; this.inCentre = true;
      this.face = sign(this.dx()) || this.face;
      this.inv = BC.mobAnimTotal(this.sheet, 'ledger', 120) + 2;
      this.setState('ledger', 'ledger');
    }
    s_ledger() {      // reads the ledger, shuts it, throws it down: the books are closed
      this.b.vx = approach(this.b.vx, 0, 0.4);
      const n = BC.mobAnimTotal(this.sheet, 'ledger', 120);
      if (this.st === 20) this.world.event('sound', { id: 'page_turn', x: this.b.x, y: this.b.y - 40 });
      if (this.st === Math.floor(n * 0.72)) {
        this.world.event('sound', { id: 'door_slam', x: this.b.x, y: this.b.y - 40, opt: { vol: 0.5, rate: 1.3 } });
        kill(this.book);
        this.book = this.world.spawn({ t: 'deco', sheet: 'fx_c5', anim: 'ledger_drop', depth: 9, face: this.face }, this.b.x + this.face * 16, this.b.y);
      }
      if (this.st >= n) { this.cyc = -(LEAD + 24); this.cd = 30; this.setState('chase'); }
    }
    // ------------------------------------------------ death
    die(src) {
      this.hp = 0; this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.emptyT = 0; this.cyc = null;
      const w = this.world, g = w.game, exp = this.def.exp || 0, coin = this.def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      if (coin) g.prog.coin = (g.prog.coin || 0) + coin;
      w.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin, boss: true });
      BC.checkLevel && BC.checkLevel(w);
      g.flags.warden_down = true;
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
      w.event('warden_down', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2 });
      w.lock = null;
      kill(this.zone); this.zone = null;
      this.retireBars();
      w.clearMusic(3);
      this.setState('kneel', BC.mobHasAnim(this.sheet, 'defeat') ? 'defeat' : 'idle');
      this.hold = this.anim;
    }
    s_kneel() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 110) {
        this.hold = 'death';
        this.setState('dead', 'death');
        if (BC.STORY && BC.STORY.c5_warden_down) this.world.startStory('c5_warden_down', { boss: this });
      }
    }
  }
  BC.Warden = Warden;

  // ================================================================ story API
  BC.C5 = Object.assign(BC.C5 || {}, {
    warden(w) { return w.findTag('warden'); },
    wardenArena(w) {
      const a = w.room.def.arena;
      return a ? { x0: a.x0 * T, x1: a.x1 * T, cam: true } : { x0: 0, x1: w.room.pw, cam: true };
    },
    wardenTrigger(w) {
      const r = BC.C5.warden(w);
      if (!r || r.state !== 'dormant' || w.game.flags.warden_down) return;
      if (typeof BC.C5.onWardenIntro === 'function') BC.C5.onWardenIntro(w); else BC.C5.startWarden(w);
    },
    startWarden(w) {
      const r = BC.C5.warden(w);
      if (!r || !(r instanceof Warden) || r.state !== 'dormant') return false;
      w.lock = BC.C5.wardenArena(w);
      r.activate();
      w.setMusic(BC.MUSIC && BC.MUSIC.boss_warden ? 'boss_warden' : 'boss_knight', 0.4);
      return true;
    },
    wardenAnim(w, anim) { const r = BC.C5.warden(w); if (r) { r.hold = anim; r.play(anim); } },
  });
})(typeof window !== 'undefined' ? window : globalThis);
