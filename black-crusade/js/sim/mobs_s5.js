/* Cycle 2 chapter 5, the ruined bell monastery (R-MON) thirty years after the reversal: the monastery's own people and
   animals, caught in it. Behaviour classes for the defs in js/data/enemies_s5.js (MJ's rules, simplified):
   BC.S5Sparrow   종분 참새 (rm_sparrow)       a flyer (BC.C4Flyer): the breastbone hums twice and the head pulls back, a
                                              low 35-degree stoop (normal); three bronze scales shot one after another
                                              along a line fixed at the windup (normal, a parry knocks each away). After
                                              two flights it comes down to the floor to get its breath (1.4 s, open to
                                              every sword); it never attacks a knight who landed less than 0.8 s ago.
   BC.S5Roper     종줄 봉사자 (rm_roper)       the rope dropped to the floor taps twice, then a 90-degree sweep of the rope
                                              (normal) that drags the knight in; the bell weight whirled overhead and flung
                                              onto the spot marked at the windup (heavy, 1.5 m). After the throw he hauls
                                              the rope back (0.95 s) and cannot turn round.
   BC.S5Shelf     서가 등짐꾼 (rm_shelf)       the doors swing half open and the feet scrape twice, then the top of the
                                              case rams forward (normal); the loose pages: one harmless page 0.8 s ahead,
                                              then three slow pages at one height (unblockable: jump or roll). Struck from
                                              behind he pulls the doors shut, shuffles back and turns.
   BC.S5Goat      매장 짐승 (rm_goat)          the cliff-goat brain (BC.C4Ram): stamps on first sight; three hoof rolls and
                                              the wheel between the horns turns, then the run down the slope (heavy, no
                                              turning); a wall or pillar sticks the horns 1.6 s (head open). The load
                                              shaken: gravel along the floor to both sides (unblockable; right under the
                                              forelegs it starts past you).
   BC.S5Archivist 이름 없는 기록관 (rm_archivist, elite)  two quick thrusts (normal); the folded leaf flipped open in a long
                                              lunge, the hinge glows first (heavy); 기억 봉합: four name plates circle him,
                                              two of them light (one each side, low or high) and fire paper bands that way
                                              (unblockable: jump the low one, stay down under the high one; posture x1.6
                                              while he raises them). Spawned {calm: true} he reads at his ledger until the
                                              knight comes close or strikes; after two parried strokes he steps back.
   Fx entities (fx_s5 sheet): s5fx (timed anim), s5shot (straight projectile), s5weight (the falling bell weight),
   s5orbit (a name plate circling its owner). */
'use strict';
(function (root) {
  const BC = root.BC;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp, T = BC.T;
  const Mob = BC.Mob;
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }
  function snd(e, id, opt) { e.world.event('sound', { id, x: e.b.x, y: e.b.y - 20, opt }); }
  // top of the first solid tile at or below y (px), scanning at most n tiles
  function floorAt(room, x, y, n) {
    const cx = Math.floor(x / T);
    for (let r = Math.floor(y / T), k = 0; k < (n || 12); r++, k++) if (room.solid(cx, r)) return r * T;
    return null;
  }
  BC.S5 = Object.assign(BC.S5 || {}, { floorAt });

  // ---------------------------------------------------------------- fx entities
  function s5fx(world, sp, x, y) {
    return {
      world, deco: true, b: new BC.Body(x, y, 8, 8), face: sp.face || 1, sheet: 'fx_s5', anim: sp.anim, animT: 0, depth: sp.depth || 11,
      life: sp.life || 30, follow: sp.follow, alpha: sp.alpha != null ? sp.alpha : 1,
      tick() {
        this.animT++;
        const f = this.follow;
        if (f) { if (f.dead || f.state === 'dead') { kill(this); return; } this.b.x = f.b.x; this.b.y = f.b.y; }
        if (--this.life <= 0) kill(this);
      },
    };
  }
  // a straight projectile drawn from fx_s5 (feather, page, band, gravel): {anim, vx, vy, dmg, grade, life, w, h, harmless}
  function s5shot(world, sp, x, y) {
    const w = sp.w || 8, h = sp.h || 8;
    return {
      world, proj: true, b: new BC.Body(x, y, w, h), face: sign(sp.vx) || 1, sheet: 'fx_s5', anim: sp.anim, animT: 0,
      vx: sp.vx, vy: sp.vy || 0, owner: sp.owner, dmg: sp.dmg, grade: sp.grade || 'normal', life: sp.life || 90, t: 0,
      harmless: !!sp.harmless, alpha: sp.alpha != null ? sp.alpha : 1, hitSet: new Set(), knock: sp.knock || 2.4, id: sp.id || sp.anim,
      get x() { return this.b.x; },
      pop() { world.event('proj_pop', { x: this.b.x, y: this.b.y - h / 2, kind: 'dust' }); kill(this); },
      onParried() { this.pop(); },
      tick() {
        this.t++; this.animT++;
        const b = this.b;
        b.x += this.vx; b.y += this.vy;
        if (this.t > this.life || world.room.solidPx(b.x + sign(this.vx) * w / 2, b.y - h / 2)) { this.pop(); return; }
        if (this.harmless || this.dead) return;
        const r = world.enemyAttack(this, { dmg: this.dmg, grade: this.grade, knock: this.knock, id: this.id }, [b.x - w / 2, b.y - h, w, h], { world: true });
        if (r === 'hit' || r === 'killed') kill(this);
      },
    };
  }
  // the bell weight: falls onto (x, y) after `fall` ticks; a 1.5 m thud (heavy); lies there a moment
  function s5weight(world, sp, x, y) {
    const fall = sp.fall || 16;
    return {
      world, deco: true, b: new BC.Body(x, y - fall * 9, 12, 12), face: 1, sheet: 'fx_s5', anim: 'weight', animT: 0, depth: 13,
      t: 0, hitSet: new Set(), owner: sp.owner, tx: x, ty: y,
      get x() { return this.b.x; },
      tick() {
        this.t++; this.animT++;
        const b = this.b;
        if (this.t < fall) { b.y = this.ty - (fall - this.t) * 9; return; }
        if (this.t === fall) {
          b.y = this.ty; this.anim = 'weight_hit'; this.animT = 0;
          world.event('land', { x: b.x, y: b.y, v: 6, dust: true });
          world.event('stomp', { x: b.x, y: b.y, mag: 2, vol: 0.7, rate: 0.8 });
          world.event('shake', { mag: 2, t: 8 });
        }
        if (this.t >= fall && this.t < fall + 3 && !(this.owner && this.owner.state === 'dead')) {
          const r = world.enemyAttack(this, { dmg: sp.dmg, grade: 'heavy', knock: 3.0, launch: -2.6, id: 'weight' }, [this.tx - 19, this.ty - 36, 38, 36], { world: true });
          if (r && this.owner) this.owner.weightHit = true;
        }
        if (this.t > fall + 40) kill(this);
      },
    };
  }
  // a name plate circling its owner (the archivist's 기억 봉합): {owner, ang (deg), lit, life}
  function s5orbit(world, sp, x, y) {
    return {
      world, deco: true, b: new BC.Body(x, y, 6, 6), face: 1, sheet: 'fx_s5', anim: sp.lit ? 'nameplate_lit' : 'nameplate', animT: 0, depth: 11,
      owner: sp.owner, ang: sp.ang || 0, life: sp.life || 80, lit: !!sp.lit, t: 0, tele: 0, teleGrade: 'unblockable', ry: sp.ry || 0,
      tick() {
        this.t++; this.animT++;
        const o = this.owner;
        if (!o || o.dead || o.state !== 'attack') { kill(this); return; }
        const a = (this.ang + this.t * 4) * Math.PI / 180;
        const r = Math.min(1, this.t / 12);
        this.b.x = o.b.x + Math.cos(a) * 20 * r;
        this.b.y = o.b.y - 30 + Math.sin(a) * 9 * r + this.ry * r;
        this.tele = this.lit && this.t > 20 && (this.t >> 3) % 2 ? 4 : 0;
        if (--this.life <= 0) kill(this);
      },
    };
  }
  Object.assign(BC.ENT, { s5fx, s5shot, s5weight, s5orbit });

  // ================================================================ R-MON-N01 종분 참새
  class S5Sparrow extends BC.C4Flyer {
    // never right after the knight lands (0.8 s)
    tryAttack() {
      if (this.pGroundT < (this.def.landWait || 0)) return false;
      return super.tryAttack();
    }
    // the breath on the floor: always the floor near the knight (open to every sword)
    findPerch() {
      const room = this.world.room, p = this.p, b = this.b;
      const x = p ? clamp(b.x, p.b.x - 80, p.b.x + 80) : b.x;
      const fy = floorAt(room, x, Math.min(b.y, p ? p.b.y - 4 : b.y), 14);
      return fy != null ? { x, y: fy, ledge: true } : this.restPoint(x);
    }
    // the breastbone hums twice (two tells) before the stoop
    s_attack() {
      const a = this.atk;
      if (a && a.dive) {
        const t = this.st - 1;
        if (t === 2 || t === 14) snd(this, 'bell_small', { vol: 0.3, rate: 1.8 });
      }
      super.s_attack();
    }
    // 금속 깃털: three scales along the line fixed when the scales lift (the knight's spot then), one after another
    featherTick(t, a) {
      const b = this.b, p = this.p, w0 = a.acts[0][0];
      if (t === w0 - 18 && p) {
        const sx = b.x + this.face * 4, sy = b.y - 9;
        const dx = p.b.x - sx, dy = (p.b.y - 20) - sy, d = Math.hypot(dx, dy) || 1;
        this.fline = [dx / d, dy / d, sx, sy];
        this.face = sign(dx) || this.face;
      }
      for (const k of [0, 6, 12]) {
        if (t === w0 + k && this.fline) {
          const [ux, uy] = this.fline, sp = this.def.featherSpeed || 4.4;
          this.world.spawn({ t: 's5shot', anim: 'feather', vx: ux * sp, vy: uy * sp, dmg: this.atkPow * a.dmg, grade: 'normal', owner: this,
            life: Math.round((this.def.featherRange || 150) / sp), w: 8, h: 6, knock: 1.6, id: 'feather' }, b.x + ux * 6, b.y - 6 + uy * 6);
          snd(this, 'swing_rapier', { vol: 0.35, rate: 2.0 });
        }
      }
    }
  }
  BC.S5Sparrow = S5Sparrow;

  // ================================================================ R-MON-N02 종줄 봉사자
  class S5Roper extends Mob {
    // 종추 내려놓기: the spot is fixed at the windup's start (the knight's feet); its shadow shows at once
    haulStart(a) {
      const p = this.p, b = this.b;
      const tx = clamp(p.b.x, b.x - 136, b.x + 136);
      const fy = floorAt(this.world.room, tx, Math.min(p.b.y, b.y) - 8, 16);
      this.drop = { x: tx, y: fy != null ? fy : p.b.y };
      this.weightHit = false;
      this.face = sign(tx - b.x) || this.face;
      this.world.spawn({ t: 'marker', w: 38, life: a.acts[0][0] + (this.def.fall || 16) }, this.drop.x, this.drop.y);
    }
    haulTick(t, a) {
      if (t === 12 || t === 30) snd(this, 'swing_heavy', { vol: 0.3, rate: 0.7 });
      if (t === a.acts[0][0] && this.drop) {
        this.world.spawn({ t: 's5weight', fall: this.def.fall || 16, dmg: this.atkPow * a.dmg, owner: this }, this.drop.x, this.drop.y);
        snd(this, 'swing_heavy', { vol: 0.6, rate: 0.6 });
      }
    }
    // the rope tapping the floor (the pull's tell)
    pullTick(t) {
      if (t === 10 || t === 26) this.world.event('land', { x: this.b.x + this.face * 30, y: this.b.y, v: 2.6, dust: true });
    }
    // a missed throw: the rope hauled back in first, no turning round (his back stays open)
    s_coil() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      this.play('coil', true);
      if (this.st >= (this.def.coilT || 57)) { this.cd = Math.max(this.cd, 20); this.setState('chase'); }
    }
  }
  BC.S5Roper = S5Roper;

  // ================================================================ R-MON-N03 서가 등짐꾼
  class S5Shelf extends Mob {
    pushTick(t) {
      if (t === 12 || t === 34) this.world.event('land', { x: this.b.x - this.face * 6, y: this.b.y, v: 2.4, dust: true });
    }
    // 낙장 살포: a harmless page 0.8 s ahead, then three slow pages at one height
    scatterTick(t, a) {
      const b = this.b, w0 = a.acts[0][0], sp = this.def.pageSpeed || 2.0;
      const mk = (harmless) => this.world.spawn({ t: 's5shot', anim: 'sheet', vx: this.face * sp, vy: 0, dmg: this.atkPow * a.dmg, grade: 'unblockable',
        owner: this, life: Math.round((this.def.pageRange || 153) / sp), w: 10, h: 10, harmless, alpha: harmless ? 0.55 : 1, knock: 2.0, id: 'page' },
      b.x + this.face * 10, b.y - (this.def.pageY || 16));
      if (t === w0 - 48) mk(true);
      for (const k of [0, 10, 20]) if (t === w0 + k) mk(false);
      if (t === w0) snd(this, 'swing_heavy', { vol: 0.3, rate: 1.6 });
    }
    // struck from behind: the doors pulled shut, a shuffle back and he turns
    takeHit(src, h) {
      const behind = src === this.p && sign(src.b.x - this.b.x) !== this.face && Math.abs(src.b.x - this.b.x) > 2;
      const r = super.takeHit(src, h);
      if (behind && r === 'hit' && (this.state === 'hurt' || this.state === 'chase' || this.state === 'idle' || this.state === 'turn' || this.state === 'attack')) {
        this.atk = null; this.tele = 0;
        this.setState('shut', 'shut');
      }
      return r;
    }
    s_shut() {
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.3);
      if (this.st === 8) b.vx = -(sign(this.dx()) || -this.face) * 1.5;      // a short retreat from the knight
      this.guardEdge();
      if (this.st >= BC.mobAnimTotal(this.sheet, 'shut', 24) + 10) { this.face = sign(this.dx()) || -this.face; this.cd = Math.max(this.cd, 18); this.setState('chase'); }
    }
  }
  BC.S5Shelf = S5Shelf;

  // ================================================================ R-MON-N06 매장 짐승
  class S5Goat extends BC.C4Ram {
    crash() {        // horns stuck in the wall / pillar: 1.6 s, head and forelegs open
      const b = this.b;
      this.atk = null; this.armor = false; this.tele = 0; this.hopping = false;
      this.setState('stun', 'stuck');
      b.vx = -this.face * 0.6;
      this.world.event('stomp', { x: b.x + this.face * b.w / 2, y: b.y - 12, mag: 3, vol: 0.8 });
      this.world.event('break', { x: b.x + this.face * (b.w / 2 + 4), y: b.y - 20, small: true });
    }
    s_stun() {
      this.play('stuck', true);
      super.s_stun();
    }
    chargeTick(t, a) {
      if (t === 16 || t === 31 || t === 46) {
        this.world.event('land', { x: this.b.x + this.face * 14, y: this.b.y, v: 3, dust: true });
        this.world.event('stomp', { x: this.b.x + this.face * 14, y: this.b.y, mag: 1, vol: 0.4, rate: 1.2 });
      }
    }
    // 짐 털기: gravel off the load first, then a shake: two low streams along the floor, one each way
    shakeTick(t, a) {
      const b = this.b, w0 = a.acts[0][0];
      if (t === 12 || t === 30) this.world.event('land', { x: b.x - this.face * 10, y: b.y, v: 2, dust: true });
      if (t === w0) {
        const sp = this.def.gravelSpeed || 3.0;
        for (const s of [-1, 1]) {
          this.world.spawn({ t: 's5shot', anim: 'gravel', vx: s * sp, vy: 0, dmg: this.atkPow * a.dmg, grade: 'unblockable', owner: this,
            life: Math.round((this.def.gravelRange || 92) / sp), w: 14, h: 10, knock: 2.2, id: 'gravel' }, b.x + s * (b.w / 2 + 16), b.y);
        }
        this.world.event('shake', { mag: 1.5, t: 8 });
        snd(this, 'swing_heavy', { vol: 0.5, rate: 0.7 });
      }
    }
  }
  BC.S5Goat = S5Goat;

  // ================================================================ R-MON-E02 이름 없는 기록관
  const SEALS = [['low', 'high'], ['high', 'low'], ['low', 'low'], ['high', 'high']];
  class S5Archivist extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.parries = 0;
      if (spec.calm) this.setState('read', 'read');
    }
    // calm: reading at the ledger until the knight comes close or strikes
    s_read() {
      const b = this.b, p = this.p;
      b.vx = 0;
      this.play('read', true);
      if (this.aggro || (p && p.state !== 'dead' && Math.abs(this.dx()) < (this.def.wakeR || 64) && Math.abs(this.dy()) < 40) ||
          (this.spec && this.spec.wake && this.world.game.flags[this.spec.wake])) this.wake();
    }
    wake() {
      this.aggro = true; this.cd = Math.max(this.cd, 34);
      this.face = sign(this.dx()) || this.face;
      this.setState('chase'); this.notice();
    }
    takeHit(src, h) {
      if (this.state === 'read') { const r = super.takeHit(src, h); if (this.state !== 'dead') this.wake(); return r; }
      return super.takeHit(src, h);
    }
    postureDmg(n, src) {   // raising the plates leaves him open (posture x1.6)
      const a = this.atk;
      if (this.state === 'attack' && a && a.id === 'seal' && this.st - 1 < a.acts[0][0]) n *= 1.6;
      return super.postureDmg(n, src);
    }
    onParried(p, atk) {
      this.parries++;
      const was = this.state;
      super.onParried(p, atk);
      if (this.parries >= 2 && this.state !== 'dead') {
        this.parries = 0;
        if (this.state === 'stagger' && this.broken) return;
        this.atk = null; this.tele = 0; this.armor = false;
        this.backHold = 20;
        this.setState('backstep');
      }
      void was;
    }
    // 기억 봉합: four plates circle him; two light (one each side) - low or high - and fire paper bands that way
    sealStart(a) {
      const pat = SEALS[Math.floor(this.rng() * SEALS.length)];
      this.seal = { front: pat[0], back: pat[1], dir: this.face };
      const life = a.acts[0][0] + 2;
      const lit = { 0: pat[0] === 'low', 1: pat[0] === 'high', 2: pat[1] === 'low', 3: pat[1] === 'high' };
      [0, 90, 180, 270].forEach((ang, i) => {
        this.world.spawn({ t: 's5orbit', owner: this, ang: ang + (this.face < 0 ? 180 : 0), lit: !!lit[i], life, ry: i % 2 ? -14 : 8 }, this.b.x, this.b.y - 30);
      });
    }
    sealTick(t, a) {
      const S = this.seal, b = this.b;
      if (!S) return;
      if (t === a.acts[0][0]) {
        const sp = this.def.bandSpeed || 3.4;
        for (const [side, h] of [[S.dir, S.front], [-S.dir, S.back]]) {
          const by = h === 'low' ? b.y : b.y - (this.def.bandHi || 48);
          this.world.spawn({ t: 's5shot', anim: 'band', vx: side * sp, vy: 0, dmg: this.atkPow * a.dmg, grade: 'unblockable', owner: this,
            life: Math.round((this.def.bandRange || 102) / sp), w: 28, h: h === 'low' ? 12 : 10, knock: 2.4, id: 'band_' + h }, b.x + side * 12, by);
        }
        snd(this, 'swing_heavy', { vol: 0.45, rate: 1.3 });
        this.seal = null;
      }
    }
    unfoldTick(t, a) {
      if (t === 28) snd(this, 'bell_small', { vol: 0.3, rate: 2.2 });
    }
  }
  BC.S5Archivist = S5Archivist;
})(typeof window !== 'undefined' ? window : globalThis);
