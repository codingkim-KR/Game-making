/* 탄약 장전 감독관 (K-GAT-B03), the commander of the grey gate thirty years on: 2.3 m, thick fire-proof apron, a huge
   bronze-tipped ram-rod and an ammo-barrel back pack. He seals the depot and works two FIXED LOADERS instead of
   soldiers (no summons). Def: js/data/enemies_s1.js (BC.ENEMIES.loader); art js/data/anim_s1.js (boss_loader, fx_s1).
   Phase 1: 장전봉 찍기 (the rod slammed down in front, heavy: only the great sword parries; dodge away, then hit the
     planted rod) and 단발 쇠뇌대 (white straps unfurl, a shoulder crossbow, an aim line; one bolt, normal). Only the
     left loader is live (the right one is a low cover). Each shot of his own costs one of his barrels.
   Phase 2 at 50 %: the lid pops, the right loader wakes, magazine +1, and
     비상 장전 연사: he hammers the rod butt twice, the loaders answer left then right (0.5 s apart), two bolts.
     화약 없는 탄통 굴리기: a keg rolled along the floor (unblockable, low: jump it) - the pack is hanging empty after it.
   Loaders (entity 'loadmach'): fire a low bolt on a fixed cycle (left every 6 s in phase 1; both every 5.5 s, half a cycle
     apart in phase 2) after a 1.2 s lit lamp + aim line; strike the handle (3 light hits, the machine's strikeBox) and it
     jams for 5 s and skips its shot (also a barrage shot). A loader only starts a shot while the knight is close to it.
   Reload (the opening): when his barrels are spent he turns the pack to the front and opens the lid: 2.4 s, damage x1.3,
     posture x1.8, nothing else. After a slam the rod stays planted for ~1 s (x1.15 / x1.5), after a keg the empty pack (x1.25).
   Story API (BC.S1): startLoader(w) locks the arena (room.def.arena, tiles), wakes him and the left loader, plays
   'boss_knight'; loaderTrigger(w) is the room trigger (a hook BC.S1.onLoaderIntro(w), when set, plays first and must call
   startLoader); loaderAnim(w, anim). Death: flags.loader_down, event 'loader_down', the arena opens; he kneels, falls; story
   's1_commander_down' starts if it exists. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach;
  const Mob = BC.Mob;

  const WIND = 72, AIM = 54, JAM = 300, REACH = 190, GATE = 216;
  const NOHIT = { dormant: 1, kneel: 1, dead: 1 };
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }

  // ================================================================ the fixed loader
  function loadmach(world, sp, x, y) {
    const side = sp.side || (x < world.room.pw / 2 ? -1 : 1);     // -1: at the left end (fires right)
    return {
      world, loadmach: true, tag: sp.tag || (side < 0 ? 'loadL' : 'loadR'), side, b: new BC.Body(x, y, 22, 40), face: -side,
      sheet: 'fx_s1', anim: sp.cover ? 'cover' : 'idle', animT: 0, depth: 7,
      state: sp.cover ? 'off' : 'idle', st: 0, wait: 120, fireAt: 0, hits: 0, line: null, owner: null, cyc: 360, offset: 0,
      get x() { return this.b.x; },
      muzzle() { return [this.b.x + this.face * 18, this.b.y - 30]; },
      handle() { const cx = this.b.x + this.face * 9; return [cx - 10, this.b.y - 22, 20, 24]; },
      strikeBox() { return this.state === 'off' ? null : this.handle(); },
      setAnim(a) { if (this.anim !== a) { this.anim = a; this.animT = 0; } },
      near() { const p = world.player; return p && p.state !== 'dead' && Math.abs(p.b.x - this.b.x) < GATE && Math.abs(p.b.y - this.b.y) < 90; },
      wake(cyc, offset) { this.cyc = cyc; this.state = 'idle'; this.wait = offset; this.setAnim('idle'); this.hits = 0; },
      sleep() { this.state = 'off'; this.setAnim('cover'); this.dropLine(); },
      ready() { return this.state === 'idle' || this.state === 'recover'; },
      // the commander calls a shot: it will fire `delay` ticks from now (the lamp and line show for the last AIM ticks)
      call(delay) {
        if (!this.ready()) return false;
        this.state = 'wind'; this.st = 0; this.fireAt = delay; this.setAnim('warn');
        return true;
      },
      struck(p, mi, hb) {
        if (this.state === 'off' || this.state === 'jam') return;
        this.hits++;
        world.event('hit', { x: this.b.x + this.face * 10, y: this.b.y - 14, dir: sign(this.b.x - p.b.x) || 1, dmg: 1, heavy: false, mat: 'armor' });
        world.event('rattle', { who: this, x: this.b.x, y: this.b.y - 20 });
        if (this.hits >= 3) {
          this.hits = 0; this.state = 'jam'; this.st = 0; this.setAnim('jam'); this.dropLine();
          world.event('door', { slam: true, x: this.b.x, y: this.b.y - 20 });
          world.event('shake', { mag: 2, t: 8 });
        }
      },
      dropLine() { kill(this.line); this.line = null; },
      fire() {
        const m = this.muzzle(), o = this.owner;
        const pow = o ? o.atkPow : 1;
        const pr = world.spawn({ t: 'proj', kind: 'bolt', dmg: pow * 20, grade: 'normal', vx: this.face * 6, vy: 0, owner: o || this, life: Math.ceil(REACH / 6) }, m[0], m[1]);
        if (pr) { pr.sheet = 'fx_s1'; pr.anim = 'bolt'; }
        world.event('shoot', { who: this, kind: 'bolt', x: m[0], y: m[1] });
        world.event('shake', { mag: 1.5, t: 6 });
        this.setAnim('fire'); this.dropLine();
      },
      tick() {
        this.animT++; this.st++;
        const live = this.owner && !this.owner.dead && this.owner.state !== 'dead' && this.owner.aggro;
        if (this.state === 'off') return;
        if (!live && this.state !== 'jam') { if (this.state === 'wind') { this.state = 'idle'; this.setAnim('idle'); this.dropLine(); } return; }
        if (this.state === 'idle') {
          if (this.wait > 0) this.wait--;
          else if (this.near()) { this.state = 'wind'; this.st = 0; this.fireAt = WIND; this.setAnim('warn'); }
        } else if (this.state === 'wind') {
          if (this.st === this.fireAt - AIM || (this.fireAt < AIM && this.st === 1)) {
            const m = this.muzzle();
            world.event('tele', { grade: 'normal', x: m[0], y: m[1] });
            this.line = world.spawn({ t: 'aimline', face: this.face, fireIn: this.fireAt - this.st }, m[0], m[1] + 1);
          }
          if (this.st >= this.fireAt) { this.fire(); this.state = 'recover'; this.st = 0; this.wait = this.cyc; }
        } else if (this.state === 'recover') {
          if (this.st > 14) { this.state = 'idle'; this.setAnim('idle'); }
        } else if (this.state === 'jam') {
          if (this.st >= JAM) { this.state = 'idle'; this.wait = 60; this.setAnim('idle'); }
        }
      },
    };
  }
  Object.assign(BC.ENT, { loadmach });

  // the pale dotted aim line from a muzzle (190 px); fireIn counts down to the shot (bots read aimline / len / fireIn)
  function aimline(world, sp, x, y) {
    return {
      world, aimline: true, b: new BC.Body(x, y, 4, 4), face: sp.face, len: REACH, fireIn: sp.fireIn, sheet: 'fx_s1', anim: 'aim190', animT: 0, depth: 9,
      tick() { this.animT++; if (--this.fireIn < -2) kill(this); },
    };
  }
  Object.assign(BC.ENT, { aimline });

  // ================================================================ the empty keg
  function keg(world, sp, x, y) {
    return {
      world, keg: true, b: new BC.Body(x, y, 16, 16), face: sp.face, sheet: 'fx_s1', anim: 'keg', animT: 0, depth: 8, t: 0, vx: sp.face * 2.6,
      dmg: sp.dmg, owner: sp.owner, hitSet: new Set(), broke: 0,
      get x() { return this.b.x; },
      tick() {
        this.animT++; this.t++;
        const b = this.b;
        if (this.broke) {
          if (++this.broke > 16) kill(this);
          return;
        }
        b.x += this.vx;
        const wall = world.room.solidPx(b.x + this.face * 8, b.y - 6);
        world.enemyAttack(this, { dmg: this.dmg, grade: 'unblockable', knock: 3, id: 'keg' }, [b.x - 8, b.y - 15, 16, 15], { world: true });
        if (this.t > 64 || wall) {
          this.broke = 1; this.vx = 0; this.anim = 'keg_break'; this.animT = 0;
          world.event('break', { x: b.x, y: b.y - 6, small: true });
          world.event('proj_pop', { x: b.x, y: b.y - 4, kind: 'debris' });
        }
      },
    };
  }
  Object.assign(BC.ENT, { keg });

  // ================================================================ the commander
  class Loader extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.face = spec.face || -1;
      this.ammo = def.mag || 3;
      if (!spec.active) this.setState('dormant', 'idle');
    }
    loaders() { return [this.world.findTag('loadL'), this.world.findTag('loadR')]; }
    clearShot() { const p = this.p; return !!p && !BC.phys.raySolid(this.world.room, this.b.x, this.b.y - 30, p.b.x, p.b.y - 30); }
    activate() {
      if (this.state !== 'dormant') return;
      this.aggro = true; this.noticed = true; this.cd = 60; this.hold = null;
      this.setState('chase');
      const [l, r] = this.loaders();
      if (l) { l.owner = this; l.wake(360, 150); }
      if (r) { r.owner = this; r.sleep(); }
    }
    s_dormant() { this.b.vx = 0; this.play(this.hold || 'idle', true); }
    // 1.0 normal, more while he is open
    weakMul() {
      const a = this.atk;
      if (this.state === 'reload' && this.st > 14 && this.st < BC.mobAnimTotal(this.sheet, 'reload', 150) - 10) return { d: 1.3, p: 1.8 };
      if (this.state === 'attack' && a && this.st - 1 >= a.acts[a.acts.length - 1][1]) {
        if (a.id === 'slam') return { d: 1.15, p: 1.5 };
        if (a.id === 'roll') return { d: 1.25, p: 1.5 };
      }
      return { d: 1, p: 1 };
    }
    takeHit(src, h) {
      if (NOHIT[this.state]) return 'none';
      const m = this.weakMul();
      if (m.d !== 1) h = Object.assign({}, h, { dmg: Math.round(h.dmg * m.d) });
      const r = super.takeHit(src, h);
      if (this.phase === 1 && this.hp > 0 && this.hp <= this.hpMax * 0.5) this.pendingP2 = true;
      if (this.pendingP2 && this.state !== 'attack' && this.state !== 'stagger' && this.state !== 'reload') { this.pendingP2 = false; this.toPhase2(); }
      return r;
    }
    postureDmg(n, src) { return super.postureDmg(n * this.weakMul().p, src); }
    s_stagger() {
      super.s_stagger();
      if (this.state === 'chase' && this.pendingP2) { this.pendingP2 = false; this.toPhase2(); }
    }
    s_chase() {
      if (this.pendingP2 && this.p && this.p.state !== 'dead') { this.pendingP2 = false; this.toPhase2(); return; }
      super.s_chase();
    }
    // ammo: a ranged move spends a barrel; none left -> the pack opens
    endAttack() {
      const id = this.atk && this.atk.id;
      super.endAttack();
      if (id === 'aim' || id === 'barrage' || id === 'roll') this.ammo--;
      if (this.ammo <= 0 && this.state === 'chase') this.setState('reload', 'reload');
      else if (this.pendingP2 && this.state === 'chase') { this.pendingP2 = false; this.toPhase2(); }
    }
    s_reload() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.face = sign(this.dx()) || this.face;
      const n = BC.mobAnimTotal(this.sheet, 'reload', 150);
      if (this.st === 24) this.world.event('rattle', { who: this, x: this.b.x - this.face * 12, y: this.b.y - 50 });
      if (this.st >= n) { this.ammo = this.def.mag + (this.phase >= 2 ? 1 : 0); this.cd = 24; this.setState('chase'); if (this.pendingP2) { this.pendingP2 = false; this.toPhase2(); } }
    }
    toPhase2() {
      this.phase = 2;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.post = Math.min(this.post, this.postMax * 0.5);
      this.ammo = (this.def.mag || 3) + 1;
      this.inv = BC.mobAnimTotal(this.sheet, 'phase2', 80) + 2;
      this.world.event('phase', { who: this, phase: 2 });
      this.setState('phase2', 'phase2');
      const [l, r] = this.loaders();
      if (l && l.state !== 'jam') l.wake(450, 20);
      if (r) { r.owner = this; r.wake(450, 245); }
    }
    s_phase2() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st === 30) this.world.event('rattle', { who: this, x: this.b.x, y: this.b.y - 40 });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'phase2', 80)) { this.cd = 30; this.setState('chase'); }
    }
    // barrage: left answers first, the right 0.5 s later (a jammed loader keeps silent)
    barrage(t, a) {
      if (t !== 0) return;
      const w0 = a.acts[0][0], [l, r] = this.loaders();
      if (l) l.call(w0);
      if (r) r.call(w0 + 30);
    }
    barrageOk() {
      const p = this.p, [l, r] = this.loaders();
      return !!p && [l, r].some(m => m && m.ready() && Math.abs(m.b.x - p.b.x) < REACH - 10 && m.near());
    }
    throwKeg(t, a) {
      if (t !== a.acts[0][0]) return;
      const b = this.b;
      this.world.spawn({ t: 'keg', face: this.face, dmg: this.atkPow * 28, owner: this }, b.x + this.face * 18, b.y);
      this.world.event('rattle', { who: this, x: b.x + this.face * 18, y: b.y - 10 });
    }
    aimLine(t, a) {
      if (t === a.acts[0][0] - 30) {
        const m = a.muzzle || [25, -32], b = this.b;
        kill(this.line);
        this.line = this.world.spawn({ t: 'aimline', face: this.face, fireIn: 30 }, b.x + this.face * m[0], b.y + m[1] + 1);
      }
      if (t === a.acts[0][0]) { kill(this.line); this.line = null; }
    }
    // ------------------------------------------------ death
    die(src) {
      this.hp = 0; this.atk = null; this.tele = 0; this.armor = false; this.broken = 0;
      const w = this.world, g = w.game, exp = this.def.exp || 0, coin = this.def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      if (coin) g.prog.coin = (g.prog.coin || 0) + coin;
      w.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin, boss: true });
      BC.checkLevel && BC.checkLevel(w);
      g.flags.loader_down = true;
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
      w.event('loader_down', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2 });
      w.lock = null;
      kill(this.line);
      for (const m of this.loaders()) if (m) { m.owner = null; m.dropLine(); if (m.state !== 'jam') m.setAnim('jam'); m.state = 'off'; }
      w.clearMusic(3);
      this.setState('kneel', BC.mobHasAnim(this.sheet, 'defeat') ? 'defeat' : 'idle');
      this.hold = this.anim;
    }
    s_kneel() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 110) {
        this.hold = 'death';
        this.setState('dead', 'death');
        if (BC.STORY && BC.STORY.s1_commander_down) this.world.startStory('s1_commander_down', { boss: this });
      }
    }
  }
  BC.Loader = Loader;

  // ================================================================ story API
  BC.S1 = Object.assign(BC.S1 || {}, {
    loader(w) { return w.findTag('loader'); },
    loaderArena(w) {
      const a = w.room.def.arena;
      return a ? { x0: a.x0 * T, x1: a.x1 * T, cam: true } : { x0: 0, x1: w.room.pw, cam: true };
    },
    loaderTrigger(w) {
      const r = BC.S1.loader(w);
      if (!r || r.state !== 'dormant' || w.game.flags.loader_down) return;
      if (typeof BC.S1.onLoaderIntro === 'function') BC.S1.onLoaderIntro(w); else BC.S1.startLoader(w);
    },
    startLoader(w) {
      const r = BC.S1.loader(w);
      if (!r || !(r instanceof Loader) || r.state !== 'dormant') return false;
      w.lock = BC.S1.loaderArena(w);
      r.activate();
      w.setMusic(BC.MUSIC && BC.MUSIC.boss_knight ? 'boss_knight' : null, 0.4);
      return true;
    },
    loaderAnim(w, anim) { const r = BC.S1.loader(w); if (r) { r.hold = anim; r.play(anim); } },
  });
})(typeof window !== 'undefined' ? window : globalThis);
