/* Chapter 8, the demon king's mirrored palace (E-PAL): the household turned reflection. Behaviour classes for the
   defs in js/data/enemies_c8.js (MJ's rules, simplified):
   BC.C8Wax    촛농 시종      when the knight comes within 1.4 m she turns her back to shield her hat candle (0.7 s),
                             then the tilted candelabra (heavy). A slow ember lob onto a mark at the knight's feet,
                             then she stands re-lighting the wick (66 ticks, open).
   BC.C8Crest  문장 판금검사  two level cuts; a knight still swinging afterwards meets the late oath thrust; a parried
                             sword makes him measure the distance again for 1 s (keeps 2.8 m, no attacks).
   BC.C8Drape  휘장 창수      pennon at the waist: a level thrust; pennon overhead: the leap onto a bright line shown
                             on the floor from the windup on (heavy). After two attacks he leans on the spear 1.2 s.
   BC.C8Tuner  성핵 조율자    a 12-beat cycle (40 ticks a beat): floor bands only on beats 4 and 8 (the chest ring
                             lights segment by segment, then the band under the marked spot shakes: unblockable);
                             one push at 2 m per four beats; every ~6 s he tunes a ward onto an ally (3 hits, 8 s,
                             it breaks when he falls). He is the one to kill first.
   BC.C8Maid   거울면 여종    reads the knight's spot: the same glyph in the glass and on the floor, the reflected hand
                             strikes it once (unblockable) and she wipes the mirror (open); the close swat; the echo:
                             if the knight swung in the last 4 s, she lifts the mirror and the cut comes back out of it.
   BC.C8Bird   수여 바늘새    a flyer (BC.C4Flyer): hovers up-and-aside of the knight on a fixed 40-degree line, three
                             notes (the beak blinks), the dive along that line; after two dives it perches low and
                             stops flapping; from the perch one needle stab. */
'use strict';
(function (root) {
  const BC = root.BC;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const Mob = BC.Mob;
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }

  // ---------------------------------------------------------------- fx entities
  // a timed fx_c8 animation; `follow` keeps it on a body
  function c8fx(world, sp, x, y) {
    return {
      world, deco: true, b: new BC.Body(x, y, 8, 8), face: sp.face || 1, sheet: 'fx_c8', anim: sp.anim, animT: 0, depth: sp.depth || 11,
      life: sp.life || 30, follow: sp.follow, alpha: sp.alpha != null ? sp.alpha : 1,
      tick() {
        this.animT++;
        const f = this.follow;
        if (f) {
          if (f.dead || f.state === 'dead') { kill(this); return; }
          this.b.x = f.b.x; this.b.y = f.b.y;
        }
        if (--this.life <= 0) kill(this);
      },
    };
  }
  // the ember: a fixed arc onto the mark; a 1 m burst where it lands (normal)
  function c8ember(world, sp, x, y) {
    return {
      world, proj: true, b: new BC.Body(x, y, 8, 8), face: sign(sp.vx) || 1, sheet: 'fx_c8', anim: 'ember', animT: 0,
      vx: sp.vx, vy: sp.vy, g: sp.g, owner: sp.owner, t: 0, life: sp.life, tx: sp.tx, ty: sp.ty, hitSet: new Set(),
      get x() { return this.tx; },
      tick() {
        this.t++; this.animT++;
        this.vy += this.g; this.b.x += this.vx; this.b.y += this.vy;
        const landed = this.t >= this.life || (this.vy > 0 && this.b.y >= this.ty) || world.room.solidPx(this.b.x, this.b.y - 2);
        if (!landed) return;
        const bx = this.tx, by = this.ty, r = 13;
        world.enemyAttack(this, { dmg: sp.dmg, grade: 'normal', knock: 2.4, id: 'ember' }, [bx - r, by - 30, r * 2, 30], { world: true });
        world.spawn({ t: 'c8fx', anim: 'emberburst', life: 20 }, bx, by);
        world.event('land', { x: bx, y: by, v: 4, dust: true });
        world.event('proj_pop', { x: bx, y: by - 6, kind: 'dust' });
        kill(sp.mark);
        kill(this);
      },
    };
  }
  Object.assign(BC.ENT, { c8fx, c8ember });

  // ================================================================ base: temporary fx + the tuner's ward
  class C8Mob extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.fxs = []; this.ward = null;
    }
    mk(sp, x, y) { const e = this.world.spawn(sp, x, y); this.fxs.push(e); return e; }
    dropFx() { for (const e of this.fxs) kill(e); this.fxs = []; }
    // ---- ward: three hits are swallowed (no damage, no flinch); 8 s; gone when the tuner falls
    giveWard(src, hits, t) {
      this.dropWard(false);
      const fx = this.world.spawn({ t: 'c8fx', anim: 'ward', life: t + 4, follow: this, depth: 10.5, face: this.face }, this.b.x, this.b.y);
      this.ward = { hits, t, src, fx };
    }
    dropWard(brk) {
      const w = this.ward; if (!w) return;
      this.ward = null; kill(w.fx);
      if (brk) this.world.spawn({ t: 'c8fx', anim: 'ward_break', life: 13, depth: 10.5 }, this.b.x, this.b.y);
    }
    tick() {
      const w = this.ward;
      if (w) { w.fx.face = this.face; if (--w.t <= 0 || !w.src || w.src.dead || w.src.state === 'dead') this.dropWard(true); }
      super.tick();
    }
    takeHit(src, h) {
      if (this.ward && this.state !== 'dead') {
        this.flash = 4;
        this.world.event('block', { x: this.b.x, y: this.b.y - this.b.h * 0.6, dir: h.dir });
        if (--this.ward.hits <= 0) this.dropWard(true);
        return 'hit';
      }
      const r = super.takeHit(src, h);
      if (this.state !== 'attack') this.dropFx();
      return r;
    }
    onParried(p, atk) { this.dropFx(); super.onParried(p, atk); }
    die(src) { this.dropFx(); this.dropWard(false); super.die(src); }
    // the tick an attack reaches a given frame (mobTiming marks it: shootAt when the sheet has a shoot frame)
    at(a) { return a.shootAt != null ? a.shootAt : a.acts[0][0]; }
    floorAt(x, y) {
      const g = BC.groundY(this.world, x, y);
      return g != null && g < this.world.room.ph ? g : y;
    }
  }
  BC.C8Mob = C8Mob;

  // ================================================================ E-PAL-N01 촛농 시종
  class C8Wax extends C8Mob {
    s_chase() {
      const p = this.p, def = this.def;
      if (p && p.state !== 'dead' && this.cd <= 0 && this.canAct() && !(this.cds.shelter > 0) &&
          Math.abs(this.dx()) < def.shelterR && Math.abs(this.dy()) < 30) {
        this.cds.shelter = def.shelterCd;
        this.setState('shelter', 'shelter');
        return;
      }
      super.s_chase();
    }
    // the back turned, the flame shielded; then the tilted candelabra (heavy)
    s_shelter() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.play('shelter', true);
      if (this.st >= this.def.shelterT) this.startAttack(this.def.attacks[0]);
    }
    s_rewick() {   // the new wick: she stands still, hands busy
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= BC.mobAnimTotal(this.sheet, 'rewick', this.def.rewickT)) { this.cd = Math.max(this.cd, 12); this.setState('chase'); }
    }
    // 꺼지지 않는 심지: the mark at the knight's feet is fixed when the windup starts
    wickStart(a) {
      const p = this.p, w = this.world;
      this.emX = p.b.x; this.emY = this.floorAt(p.b.x, p.b.y - 20);
      this.mk({ t: 'marker', w: 28, life: this.at(a) + (this.def.emberFlight || 40) + 2 }, this.emX, this.emY);
    }
    wickTick(t, a) {
      if (t !== this.at(a)) return;
      const b = this.b, w = this.world, mz = a.muzzle || [5, -18];
      const sx = b.x + this.face * mz[0], sy = b.y + mz[1];
      const F = this.def.emberFlight || 40, g = 0.3;
      const vx = (this.emX - sx) / F, vy = (this.emY - sy - 0.5 * g * F * F) / F;
      const mark = this.fxs.find(e => e.warn);
      w.spawn({ t: 'c8ember', vx, vy, g, life: F, tx: this.emX, ty: this.emY, dmg: this.atkPow * (a.dmg || 38), owner: this, mark }, sx, sy);
      w.event('shoot', { who: this, kind: 'dust', x: sx, y: sy });
      this.fxs = this.fxs.filter(e => e !== mark);
    }
  }
  BC.C8Wax = C8Wax;

  // ================================================================ E-PAL-N02 문장 판금검사
  class C8Crest extends C8Mob {
    afterPair() {
      const p = this.p;
      const swinging = p && (p.state === 'attack' || p.state === 'skill' || p.state === 'charge' || p.state === 'riposte');
      if (swinging && Math.abs(this.dx()) <= this.def.attacks[1].range[1] + 8) { this.queueOath = true; this.cd = 3; }
      return 'chase';
    }
    s_chase() {
      if (this.queueOath) {
        this.queueOath = false;
        const adx = Math.abs(this.dx());
        if (this.p.state !== 'dead' && this.canAct() && adx >= 30 && adx <= this.def.attacks[1].range[1] + 8) { this.startAttack(this.def.attacks[1]); return; }
      }
      super.s_chase();
    }
    // a parried sword: he measures the distance again before the next cut
    s_stagger() {
      const brokenBefore = this.broken;
      super.s_stagger();
      if (this.state === 'chase' && !brokenBefore) this.setState('measure', 'measure');
    }
    s_measure() {
      const p = this.p, b = this.b, def = this.def;
      if (!p || p.state === 'dead') { this.setState('chase'); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      this.face = sign(dx) || this.face;
      let mv = adx > def.measureR + 10 ? sign(dx) : adx < def.measureR - 10 ? -sign(dx) : 0;
      if (mv && !this.groundAhead(b.x + mv * (b.w / 2 + 4))) mv = 0;
      b.vx = approach(b.vx, mv * (def.walk || 0.6), 0.2);
      this.play('measure', true);
      if (this.st >= def.measureT) { this.cd = Math.max(this.cd, 8); this.setState('chase'); }
    }
  }
  BC.C8Crest = C8Crest;

  // ================================================================ E-PAL-N03 휘장 창수
  class C8Drape extends C8Mob {
    constructor(world, def, x, y, spec) { super(world, def, x, y, spec); this.swings2 = 0; }
    postureDmg(n, src) { return super.postureDmg(this.state === 'lean' ? n * 1.5 : n, src); }
    afterAttack() {
      if (++this.swings2 >= 2) { this.swings2 = 0; return 'lean'; }
      return 'chase';
    }
    s_lean() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.play('lean', true);
      if (this.st >= this.def.leanT) { this.cd = Math.max(this.cd, 10); this.setState('chase'); }
    }
    // 수여 창대: the point where the stab comes down is fixed now and shown by the line on the floor
    leapStart(a) {
      const p = this.p, b = this.b, w = this.world, room = w.room, f = this.face;
      const lo = b.x + f * 10, hi = b.x + f * 74;
      let lx = clamp(p.b.x - f * 41, Math.min(lo, hi), Math.max(lo, hi));
      if (w.lock) lx = clamp(lx, w.lock.x0 + 10, w.lock.x1 - 10);
      let gy = BC.groundY(w, lx, b.y - 30);
      if (gy == null || gy >= room.ph || room.solidPx(lx, gy - 20)) { lx = b.x; gy = b.y; }
      this.landX = lx; this.landY = gy;
      const g = this.def.grav || 0.34, dy = gy - b.y, w0 = a.acts[0][0];
      this.hopV = dy < 0 ? -Math.sqrt(2 * g * -dy) - 1.2 : -2.4;
      const k = this.hopV + g / 2, disc = Math.max(0, k * k + 2 * g * dy);
      this.hopN = clamp(Math.ceil((-k + Math.sqrt(disc)) / g), 10, w0 - 18);
      this.hopVX = Math.abs(lx - b.x) / Math.max(4, this.hopN - 2);
      this.mk({ t: 'c8fx', anim: 'landline', face: f, life: w0 + 8, depth: 10 }, lx + f * 41, gy);
    }
    leapTick(t, a) {
      const w0 = a.acts[0][0], b = this.b, n = this.hopN || 14;
      if (t === w0 - n) { b.vy = this.hopV || -2.4; this.hopping = true; b.ground = false; this.world.event('land', { x: b.x, y: b.y, v: 3, dust: true }); }
      if (t >= w0 - n && t <= w0 + 2) {
        const r = this.landX - b.x, v = this.hopVX || 3;
        b.vx = b.ground && t > w0 - n + 2 ? 0 : Math.abs(r) <= v ? r : sign(r) * v;
      }
      if (t === w0) { this.world.event('land', { x: b.x + this.face * 40, y: b.y, v: 5, dust: true }); this.world.event('shake', { mag: 2, t: 6 }); }
    }
  }
  BC.C8Drape = C8Drape;

  // ================================================================ E-PAL-N04 성핵 조율자
  class C8Tuner extends C8Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.clock = 0; this.ringMark = -1; this.pushGroup = -1; this.tuneTo = null;
    }
    get pushReady() { return this.pushGroup !== Math.floor(this.clock / (this.def.beat * 4)); }
    pushed() { this.pushGroup = Math.floor(this.clock / (this.def.beat * 4)); }
    tick() {
      if (this.aggro && this.state !== 'dead' && this.state !== 'stagger') this.clock++;
      super.tick();
    }
    wardTarget() {
      const def = this.def;
      let best = null, bd = def.wardR;
      for (const e of this.world.ents) {
        if (e === this || !e.enemy || e.dead || e.state === 'dead' || !e.giveWard || e.ward || e.def.fly || e.boss || !e.aggro) continue;
        const d = Math.abs(e.b.x - this.b.x);
        if (d < bd && Math.abs(e.b.y - this.b.y) < 50) { best = e; bd = d; }
      }
      return best;
    }
    s_chase() {
      const p = this.p, def = this.def;
      if (p && p.state !== 'dead' && this.canAct()) {
        const beat = Math.floor(this.clock / def.beat) % 12, cyc = Math.floor(this.clock / (def.beat * 12));
        const key = cyc * 2 + (beat === 7 ? 1 : 0);
        if ((beat === 3 || beat === 7) && this.ringMark !== key) {
          this.ringMark = key;
          const adx = Math.abs(this.dx());
          if (adx <= def.bandR && Math.abs(this.dy()) <= 30 && this.onScreen() && p.b.ground) { this.startAttack(def.attacks[0]); return; }
        }
        if (this.cd <= 0 && !(this.cds.tune > 0) && Math.abs(this.dx()) > 56) {
          const t = this.wardTarget();
          if (t) { this.tuneTo = t; this.cds.tune = Math.round(def.wardT * 0.75); this.setState('tune', 'tune'); return; }
        }
      }
      super.s_chase();
    }
    // 조율: the rod raised, the ring lit all round, a pulse; the ally's ward appears with the second pulse
    s_tune() {
      const b = this.b, t = this.tuneTo;
      b.vx = approach(b.vx, 0, 0.4);
      if (t && !t.dead) this.face = sign(t.b.x - b.x) || this.face;
      if (this.st === 20) this.mk({ t: 'c8fx', anim: 'pulse', life: 16, depth: 10.6 }, b.x, b.y);
      if (this.st === 32 && t && !t.dead && t.state !== 'dead' && !t.ward) {
        t.giveWard(this, this.def.wardHits, this.def.wardT);
        this.world.spawn({ t: 'c8fx', anim: 'pulse', life: 16, depth: 10.6 }, t.b.x, t.b.y);
        this.world.event('bell', { who: this, x: b.x, y: b.y - 40, small: true });
      }
      if (this.st >= BC.mobAnimTotal(this.sheet, 'tune', 60)) { this.tuneTo = null; this.cd = Math.max(this.cd, 24); this.setState('chase'); }
    }
    // 넷째 울림: the band under the marked spot is fixed 30 ticks before it shakes
    ringStart() { this.bandX = null; }
    ringTick(t, a) {
      const w0 = a.acts[0][0], p = this.p, w = this.world, half = this.def.bandHalf;
      if (t < w0 - 30 && p) this.bandX = p.b.x, this.bandY = p.b.y;
      if (t === w0 - 30 && this.bandX != null) {
        this.bandY = this.floorAt(this.bandX, this.bandY - 10);
        this.mk({ t: 'c8fx', anim: 'band_tele', life: 34, depth: 10 }, this.bandX, this.bandY);
        w.event('tele', { grade: 'unblockable', x: this.bandX, y: this.bandY - 2 });
      }
      if (this.bandX == null) return;
      if (t === w0) { this.dropFx(); w.spawn({ t: 'c8fx', anim: 'band', life: 14, depth: 10 }, this.bandX, this.bandY); w.event('shake', { mag: 2, t: 8 }); }
      if (t >= w0 && t < a.acts[0][1]) w.enemyAttack(this, this.atkObj(a, 0), [this.bandX - half, this.bandY - 34, half * 2, 34], { world: true });
    }
  }
  BC.C8Tuner = C8Tuner;

  // ================================================================ E-PAL-N05 거울면 여종
  class C8Maid extends C8Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.mem = null; this.markD = 60;
    }
    tick() {
      const w = this.world, pl = this.p;
      const seen = this._seen || (this._seen = new WeakSet());
      for (let i = w.events.length - 1; i >= 0; i--) {
        const e = w.events[i];
        if (seen.has(e)) break;
        seen.add(e);
        if (e.type === 'swing' && e.who === pl) this.mem = { t: w.tick, form: e.form };
      }
      super.tick();
    }
    // 반사 손끝: the glyph follows the knight until 24 ticks before the strike, then stays
    reachStart(a) {
      this.reachFx = this.mk({ t: 'c8fx', anim: 'rtele60', face: this.face, life: this.at(a) + 2, depth: 10.8 }, this.b.x, this.b.y);
      this.reachTick(0, a);
    }
    reachTick(t, a) {
      const w0 = a.acts[0][0], b = this.b, p = this.p, w = this.world, fx = this.reachFx;
      if (t < w0 - 24 && p) {
        this.face = sign(this.dx()) || this.face;
        this.markD = clamp(Math.round(Math.abs(this.dx()) / 10) * 10, 30, 150);
        this.markY = this.floorAt(b.x + this.face * this.markD, p.b.y - 10);
        if (fx) { fx.anim = 'rtele' + this.markD; fx.face = this.face; }
      }
      if (fx && t >= w0 - 24 && t < w0) fx.alpha = t % 4 < 2 ? 1 : 0.55;
      const mx = b.x + this.face * this.markD;
      if (t === w0) {
        if (fx) kill(fx);
        this.reachFx = null;
        this.mk({ t: 'c8fx', anim: 'rarm' + this.markD, face: this.face, life: 16, depth: 10.8 }, b.x, b.y);
      }
      if (t >= w0 && t < a.acts[0][1]) w.enemyAttack(this, this.atkObj(a, 0), [mx - 13, (this.markY || b.y) - 30, 26, 30], { world: true });
    }
    s_wipe() {   // she wipes the glass; her hands are full
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.play('wipe', true);
      if (this.st >= this.def.wipeT) { this.cd = Math.max(this.cd, 12); this.setState('chase'); }
    }
    echoReady() {
      const p = this.p;
      if (!this.mem || this.world.tick - this.mem.t > this.def.echoMem || this.cds.echo > 0 || this.cd > 0 || !this.canAct() || !this.onScreen()) return false;
      const adx = Math.abs(this.dx());
      return p.state !== 'dead' && adx >= 30 && adx <= 84 && Math.abs(this.dy()) < 24 && !this.playerBehind();
    }
    s_chase() {
      if (this.p && this.echoReady() && this.takeToken({ id: 'echo' })) {
        this.cds.echo = 280; this.echoForm = this.mem.form; this.mem = null; this.hitSet.clear(); this.dodgedSet = null;
        this.setState('echo', 'echo');
        return;
      }
      super.s_chase();
    }
    // 되울림: the mirror held up, the knight's own last cut comes back out of it (normal, parry it)
    s_echo() {
      const b = this.b, w = this.world, def = this.def, H = def.echoHold, t = this.st;
      b.vx = approach(b.vx, 0, 0.4);
      if (t < H - 10) this.face = sign(this.dx()) || this.face;
      if (t === H - 14) { w.event('tele', { who: this, grade: 'normal', x: b.x + this.face * 8, y: b.y - 34 }); this.tele = 16; this.teleGrade = 'normal'; }
      if (this.tele > 0) this.tele--;
      if (t === H) w.event('eslash', { who: this, grade: 'normal', x: b.x + this.face * 20, y: b.y - 24, id: 'echo' });
      if (t >= H && t < H + 6) {
        const f = this.face, reach = 82, x0 = f > 0 ? b.x + 4 : b.x - 4 - reach;
        if (!this.echoObj) this.echoObj = { dmg: this.atkPow * (this.echoForm === 'great' ? def.echoDmg[1] : def.echoDmg[0]), grade: 'normal', knock: 3, id: 'echo' };
        this.echoObj.dmg = this.atkPow * (this.echoForm === 'great' ? def.echoDmg[1] : def.echoDmg[0]);
        w.enemyAttack(this, this.echoObj, [x0, b.y - 46, reach, 46], { world: true });
      }
      if (t >= H + 30) { this.cd = Math.max(this.cd, 30); this.tele = 0; this.setState('chase'); }
    }
  }
  BC.C8Maid = C8Maid;

  // ================================================================ E-PAL-N06 수여 바늘새
  class C8Bird extends BC.C4Flyer {
    // the dive: three notes, the line locks on the third (fixed angle), a straight dive along it
    s_attack() {
      const a = this.atk;
      if (!a || !a.dive) { super.s_attack(); return; }
      const b = this.b, p = this.p, w = this.world, t = this.st - 1, w0 = a.acts[0][0], D = a.dive, lockAt = D.lockAt || 44;
      if (t === a.tele) { this.tele = 16; this.teleGrade = 'normal'; w.event('tele', { who: this, grade: 'normal', x: b.x + this.face * 4, y: b.y - b.h - 2 }); }
      if (this.tele > 0) this.tele--;
      if (t < w0) {
        if (t < lockAt && p) this.face = sign(this.dx()) || this.face;
        for (let i = 0; i < 3; i++) {
          if (t === lockAt - 18 * (2 - i)) {
            w.spawn({ t: 'c8fx', anim: 'note', face: this.face, life: 17, depth: 11 }, b.x + this.face * 13, b.y - 10);
            this.snd(this.F.cry || 'bell_small', { vol: 0.35, rate: 1.4 + 0.25 * i });
          }
        }
        b.vx = approach(b.vx, -this.face * 0.3, 0.06);
        b.vy = approach(b.vy, t < lockAt ? -0.2 : 0, 0.06);
      } else if (t === w0) {
        const ang = (D.ang || 40) * Math.PI / 180;
        this.dvx = Math.cos(ang) * D.speed * this.face; this.dvy = Math.sin(ang) * D.speed;
        this.diveLeft = D.len; this.diving = true;
        w.event('eslash', { who: this, grade: 'normal', x: b.x, y: b.y - b.h / 2, id: a.id });
      }
      if (this.diving) {
        if (t > w0 && (b.hitWall || b.hitCeil || (b.ground && this.dvy >= 0))) this.diving = false;
        else {
          b.vx = this.dvx; b.vy = this.dvy;
          this.diveLeft -= D.speed;
          w.enemyAttack(this, this.atkObj(a, 0), a.box);
          if (this.diveLeft <= 0) this.diving = false;
        }
        if (!this.diving) { b.vx *= 0.35; b.vy = Math.min(0, b.vy * 0.2); }
      } else if (t > w0) { b.vx = approach(b.vx, 0, 0.2); b.vy = approach(b.vy, -0.7, 0.12); }
      if (t + 1 >= a.total) this.endAttack();
    }
    // the perched needle returns to the perch
    endAttack() {
      const a = this.atk, was = a && a.perched;
      super.endAttack();
      if (was && this.state === 'chase' && this.perchSpot) { this.perched = true; this.setState('perch'); }
    }
  }
  BC.C8Bird = C8Bird;
})(typeof window !== 'undefined' ? window : globalThis);
