/* Chapter 7, the Ashen Citadel (E-ASH): the garrison that kept standing after the fall. Behaviour classes for
   the defs in js/data/enemies_c7.js (MJ's rules, simplified):
   BC.C7Hound     탄가루 사역견   barks twice before every rush (the rush windup is the two barks); after a rush it
                                  stands 0.8 s waiting for a signal that never comes; with a shield-bearer near it
                                  waits behind him; when an ally falls it does not attack at once but barks twice again.
   BC.C7Heelspear 뒤꿈치 창병     a long level thrust on flat floor; with a wall at his heels (or the knight below)
                                  he kicks the wall twice and drops onto a fixed point (its shadow shows from the
                                  windup on). Every turn: feet together, 0.6 s still (posture x2 while he does it).
   BC.C7Shield    급양 방패병     blocks frontal hits and answers the third with the shove (heavy); from behind he
                                  does not turn at once but tidies his ration sack first (1.2 s, shield tilted:
                                  no guard, posture x1.5).
   BC.C7Archer    성벽 시위수     two fixed posts; a line of fire only within 7 m, the bell plate rings, one beat,
                                  a straight arrow; then always the full 1.1 s reload. Pressed in melee: one bow
                                  shove, then he walks to his other post.
   BC.C7Runner    재 속 전령      runs to raise the garrison when he sees the knight (unless he is hit on the way);
                                  beyond 4 m a low leap that lands beside the knight, never behind; after two
                                  attacks he stops 1 s to check his dispatch token. 봉인 분진: an arcing ash ball onto
                                  a mark at the knight's feet (1 m burst).
   Room specs: archers `posts: [tx, tx]` (tile x of the two posts; default home and home + 6 tiles back). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const Mob = BC.Mob;
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }

  // ================================================================ E-ASH-N01 탄가루 사역견
  class C7Hound extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.mates = new Set();   // allies seen alive near it
      this.rebark = false;
    }
    tick() {
      if (this.state !== 'dead') {
        for (const e of this.world.ents) {
          if (e === this || !e.enemy || e.boss) continue;
          if (e.dead || e.state === 'dead') { if (this.mates.delete(e) && this.aggro) this.rebark = true; }   // an ally fell
          else if (Math.abs(e.b.x - this.b.x) < 300 && Math.abs(e.b.y - this.b.y) < 80) this.mates.add(e);
        }
      }
      super.tick();
    }
    shieldAlly() {
      const s = this.ally('rationshield', 260);
      return s && s.state !== 'dead' ? s : null;
    }
    s_idle() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      this.play('idle', true);
      if (this.aggro || this.canSee()) { this.aggro = true; this.notice(); this.setState('bark', 'bark'); }
    }
    // two barks: on first sight and again after an ally falls (no attack meanwhile)
    s_bark() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.p) this.face = sign(this.dx()) || this.face;
      if (this.st === 2 || this.st === 16) this.world.event('notice', { who: this, x: this.b.x + this.face * 10, y: this.b.y - 20, voice: 'bark' });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'bark', 42)) { this.cd = Math.max(this.cd, 12); this.setState('chase'); }
    }
    // after the rush: waits 0.8 s for the handler's signal
    s_wait() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      this.play('wait', true);
      if (this.st >= (this.def.waitT || 48)) this.setState('chase');
    }
    s_chase() {
      const p = this.p, b = this.b, def = this.def;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      if (this.rebark) { this.rebark = false; this.setState('bark', 'bark'); return; }
      const sh = this.shieldAlly();
      if (!sh) { super.s_chase(); return; }
      // a shield-bearer in the room: wait behind him (on the far side from the knight), rush past him
      const dx = this.dx(), adx = Math.abs(dx);
      this.face = sign(dx) || this.face;
      if (this.cd <= 0 && this.canAct()) {
        const opts = this.attackOptions(adx, this.dy()).filter(a => a.id === 'rush' || adx < 40);
        if (opts.length) {
          const a = this.pickAttack(opts);
          if (this.takeToken(a)) { this.startAttack(a); return; }
          this.cd = 8 + Math.floor(this.rng() * 16);
        }
      }
      const side = sign(sh.b.x - p.b.x) || -this.face;
      const tx = sh.b.x + side * 26, d = tx - b.x;
      let mv = Math.abs(d) > 6 ? sign(d) : 0;
      if (mv && !this.groundAhead(b.x + mv * (b.w / 2 + 4))) mv = 0;
      b.vx = approach(b.vx, mv * (Math.abs(d) > 60 ? def.speed : def.walk), def.acc || 0.25);
      this.play(Math.abs(b.vx) > 0.25 ? (Math.abs(b.vx) > def.walk + 0.2 ? 'run' : 'walk') : 'idle', true);
    }
  }
  BC.C7Hound = C7Hound;

  // ================================================================ E-ASH-N02 뒤꿈치 창병
  class C7Heelspear extends Mob {
    // a wall right behind his heels (he hooks them on it)
    wallBehind() {
      const b = this.b, room = this.world.room, x = b.x - this.face * (b.w / 2 + 8);
      return room.solidPx(x, b.y - 12) || room.solidPx(x, b.y - 30);
    }
    playerBelow() { return this.dy() > 24 && Math.abs(this.dx()) < 110; }
    canDrop() {
      if (!(this.wallBehind() || this.playerBelow())) return false;
      const p = this.p;
      return p && sign(this.dx()) === this.face && p.b.ground;
    }
    // 벽걸이 내림창: the landing point is fixed when the windup starts (shadow on the floor)
    dropStart(a) {
      const p = this.p, b = this.b, w = this.world, f = this.face, room = w.room;
      const reach = 33;
      // the landing point, fixed now: in front of the knight (the spear's reach short of him), on the knight's
      // own floor when it can be (down off the step he stands on), never in a pit or inside a wall
      const lo = b.x + f * 8, hi = b.x + f * 96;     // 0.3..3.8 m of leap
      const inLeap = x => (f > 0 ? x >= lo && x <= hi : x <= lo && x >= hi);
      const ground = x => {
        const gy = BC.groundY(w, x, b.y - 30);
        return gy < room.ph && !room.solidPx(x - 6, gy - 20) && !room.solidPx(x + 6, gy - 20) && !room.solidPx(x, gy - 44) ? gy : null;
      };
      let lx = null, gy = null;
      for (let d = reach; d >= 6 && lx == null; d -= 3) {              // the knight's level first
        const x = p.b.x - f * d, g = inLeap(x) ? ground(x) : null;
        if (g != null && Math.abs(g - p.b.y) <= 8) { lx = x; gy = g; }
      }
      for (let d = reach; d <= 90 && lx == null; d += 4) {             // else anywhere in his leap
        const x = clamp(p.b.x - f * d, Math.min(lo, hi), Math.max(lo, hi)), g = ground(x);
        if (g != null && g <= p.b.y + 8) { lx = x; gy = g; }
      }
      if (lx == null) { lx = b.x; gy = b.y; }
      if (w.lock) lx = clamp(lx, w.lock.x0 + 10, w.lock.x1 - 10);
      this.landX = lx; this.landY = gy;
      // the hop: up off the wall, down onto the point, landing on the stab frame
      const g = this.def.grav || 0.34, dy = gy - b.y;
      this.hopV = dy < 0 ? -Math.sqrt(2 * g * -dy) - 1.2 : -2.2;
      const k = this.hopV + g / 2, disc = Math.max(0, k * k + 2 * g * dy);
      this.hopN = clamp(Math.ceil((-k + Math.sqrt(disc)) / g), 8, a.acts[0][0] - 20);
      this.hopVX = Math.abs(lx - b.x) / Math.min(this.hopN, 11);   // across first (clear of his step), then down
      kill(this.shadow);
      this.shadow = w.spawn({ t: 'marker', w: 60, life: a.acts[0][0] + 4 }, lx + f * reach, gy);
    }
    dropTick(t, a) {
      const w0 = a.acts[0][0], b = this.b, n = this.hopN || 12;
      if (t === w0 - n) {        // springs off the wall: lands on the stab frame
        b.vy = this.hopV || -2.2;
        this.hopping = true; b.ground = false;
        this.world.event('land', { x: b.x - this.face * 8, y: b.y, v: 3.4, dust: true });
      }
      if (t >= w0 - n && t <= w0 + 2) {
        const r = this.landX - b.x, v = this.hopVX || 3;
        b.vx = b.ground && t > w0 - n + 2 ? 0 : Math.abs(r) <= v ? r : sign(r) * v;
      }
      if (t === w0) { this.world.event('land', { x: b.x + this.face * 30, y: b.y, v: 5, dust: true }); this.world.event('shake', { mag: 2, t: 6 }); }
      if (t === 2 || t === 18) this.world.event('rattle', { who: this, x: b.x - this.face * 8, y: b.y - 6 });   // two kicks on the wall
    }
    postureDmg(n, src) { return super.postureDmg(this.state === 'turn' ? n * 2 : n, src); }
    takeHit(src, h) {
      const r = super.takeHit(src, h);
      if (this.state !== 'attack') kill(this.shadow);
      return r;
    }
    die(src) { kill(this.shadow); super.die(src); }
  }
  BC.C7Heelspear = C7Heelspear;

  // ================================================================ E-ASH-N03 급양 방패병
  class C7Shield extends Mob {
    postureDmg(n, src) { return super.postureDmg(this.state === 'turn' ? n * 1.5 : n, src); }
    s_turn() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 1) this.world.event('rattle', { who: this, x: this.b.x - this.face * 10, y: this.b.y - 40 });
      if (this.st >= (this.def.turnDelay || 70)) { this.face = sign(this.dx()) || -this.face; this.blocks = 0; this.setState('chase'); }
    }
  }
  BC.C7Shield = C7Shield;

  // ================================================================ E-ASH-N04 성벽 시위수
  class C7Archer extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      const back = -(spec.face || this.face || 1);
      this.posts = spec.posts ? spec.posts.map(tx => tx * T + T / 2) : [x, x + back * 6 * T];
      this.postI = 0;   // which post (this.post is the posture meter)
      this.aimLine = null;
    }
    // a level line of fire to the knight within 7 m, on screen
    clearShot() {
      const p = this.p, b = this.b;
      if (!p || p.state === 'dead' || !this.onScreen()) return false;
      if (Math.abs(p.b.x - b.x) > (this.def.aimR || 178) || Math.abs(this.dy()) > 22) return false;
      return !BC.phys.raySolid(this.world.room, b.x + this.face * 14, b.y - 34, p.b.x, p.b.y - 24);
    }
    atPost() { return Math.abs(this.posts[this.postI] - this.b.x) <= 4; }
    s_chase() {
      const p = this.p, b = this.b, def = this.def;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      if (!this.atPost()) { this.setState('relocate'); return; }
      b.vx = approach(b.vx, 0, 0.3);
      const dx = this.dx();
      if (sign(dx) && Math.abs(dx) > 6) this.face = sign(dx);
      if (this.cd <= 0 && this.canAct()) {
        const opts = this.attackOptions(Math.abs(dx), this.dy());
        if (opts.length) {
          const a = this.pickAttack(opts);
          if (this.takeToken(a)) { this.startAttack(a); return; }
          this.cd = 8 + Math.floor(this.rng() * 12);
        }
      }
      this.play('idle', true);
      if (!this.canSee() && Math.abs(dx) > (def.sight || 200) * 1.6) { this.aggro = false; this.noticed = false; this.setState('idle'); }
    }
    // walks to the other fixed post (after the bow shove), the reload is not shortened by it
    s_relocate() {
      const b = this.b, tx = this.posts[this.postI], d = tx - b.x;
      if (Math.abs(d) <= 4 || this.st > 360) { b.vx = 0; this.setState('chase'); return; }
      let mv = sign(d);
      if (!this.groundAhead(b.x + mv * (b.w / 2 + 4))) { this.posts[this.postI] = b.x; mv = 0; }   // no floor that way: this is the post now
      this.face = mv || this.face;
      b.vx = approach(b.vx, mv * (this.def.walk || 0.8), 0.25);
      this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
    }
    afterShove() { this.postI = 1 - this.postI; return 'relocate'; }
    // the aim line: from the bow to the knight, locked 14 ticks before the release (the bell has rung by then)
    aimTick(t, a) {
      const w = this.world, p = this.p, b = this.b;
      const at = a.shootAt != null ? a.shootAt : a.acts[0][0];
      const lock = at - 14;
      const mx = b.x + this.face * 18, my = b.y - 34;
      if (t === 26 || t === 34) w.event('bell', { who: this, x: b.x - this.face * 6, y: b.y - 64, small: true });
      if (t < at) {
        if (!this.aimLine || this.aimLine.dead) this.aimLine = w.spawn({ t: 'deco', sheet: 'fx_c7', anim: 'aim40', depth: 11 }, mx, my + 1);
        const L = this.aimLine;
        if (t < lock && p) this.aimLen = clamp(Math.round((Math.abs(p.b.x - mx) - 4) / 20) * 20, 40, 180);
        L.anim = 'aim' + (this.aimLen || 40);
        L.face = this.face; L.b.x = mx; L.b.y = my + 1;
        L.alpha = t < lock ? 0.55 : (t % 4 < 2 ? 1 : 0.7);
      } else this.dropAim();
    }
    dropAim() { kill(this.aimLine); this.aimLine = null; }
    takeHit(src, h) {
      const r = super.takeHit(src, h);
      if (this.state !== 'attack') this.dropAim();
      return r;
    }
    die(src) { this.dropAim(); super.die(src); }
  }
  BC.C7Archer = C7Archer;

  // ================================================================ E-ASH-N06 재 속 전령
  // the ash ball: a fixed arc onto the mark; a 1 m burst where it lands
  function c7ash(world, sp, x, y) {
    return {
      world, proj: true, b: new BC.Body(x, y, 8, 8), face: sign(sp.vx) || 1, sheet: 'fx_c7', anim: 'ashball', animT: 0,
      vx: sp.vx, vy: sp.vy, g: sp.g, owner: sp.owner, t: 0, life: sp.life, tx: sp.tx, ty: sp.ty, hitSet: new Set(),
      get x() { return this.tx; },   // the burst's centre (knockback, parry facing)
      tick() {
        this.t++; this.animT++;
        this.vy += this.g; this.b.x += this.vx; this.b.y += this.vy;
        const landed = this.t >= this.life || (this.vy > 0 && this.b.y >= this.ty) || world.room.solidPx(this.b.x, this.b.y - 2);
        if (!landed) return;
        const bx = this.tx, by = this.ty, r = 13;
        world.enemyAttack(this, { dmg: sp.dmg, grade: 'normal', knock: 2.2, id: 'dust' }, [bx - r, by - 30, r * 2, 30], { world: true });
        world.spawn({ t: 'deco', sheet: 'fx_c7', anim: 'ashburst', depth: 11 }, bx, by);
        world.event('land', { x: bx, y: by, v: 4, dust: true });
        world.event('proj_pop', { x: bx, y: by - 6, kind: 'dust' });
        kill(sp.mark);
        kill(this);
      },
    };
  }
  Object.assign(BC.ENT, { c7ash });

  class C7Runner extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.heralded = !!spec.noHerald;
      this.attacks = 0;
    }
    s_idle() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      this.play('idle', true);
      if (this.aggro || this.canSee()) {
        this.aggro = true; this.notice();
        const t = this.heralded ? null : this.heraldTarget();
        this.heralded = true;
        if (t) { this.herald = t; this.setState('herald', 'run'); } else this.setState('chase');
      }
    }
    // the nearest ally that has not seen the knight yet
    heraldTarget() {
      let best = null, bd = this.def.heraldR || 320;
      for (const e of this.world.ents) {
        if (e === this || !e.enemy || e.dead || e.state === 'dead' || e.aggro || e.boss || e.state === 'dormant') continue;
        const d = Math.abs(e.b.x - this.b.x);
        if (d < bd && Math.abs(e.b.y - this.b.y) < 60) { best = e; bd = d; }
      }
      return best;
    }
    s_herald() {
      const b = this.b, t = this.herald;
      if (!t || t.dead || t.state === 'dead' || t.aggro || this.st > 300) { this.herald = null; this.setState('chase'); return; }
      const d = t.b.x - b.x;
      if (Math.abs(d) < 26) { b.vx = 0; this.setState('raise', 'raise'); return; }
      let mv = sign(d);
      if (!this.groundAhead(b.x + mv * (b.w / 2 + 4))) { this.herald = null; this.setState('chase'); return; }
      this.face = mv;
      b.vx = approach(b.vx, mv * (this.def.runV || 2.4), 0.3);
      this.play('run', true);
    }
    s_raise() {   // the token held high, a shout: the garrison wakes
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st === 10) {
        this.world.event('notice', { who: this, x: this.b.x, y: this.b.y - this.b.h - 4, voice: 'shout' });
        for (const e of this.world.ents) {
          if (!e.enemy || e.dead || e.state === 'dead' || e.boss || e.state === 'dormant') continue;
          if (Math.abs(e.b.x - this.b.x) < (this.def.raiseR || 120) && Math.abs(e.b.y - this.b.y) < 60 && !e.aggro) {
            e.aggro = true;
            if (e.state === 'idle' || e.state === 'patrol') { e.setState('chase'); if (e.notice) e.notice(); }
          }
        }
      }
      if (this.st >= BC.mobAnimTotal(this.sheet, 'raise', 44)) { this.herald = null; this.cd = Math.max(this.cd, 20); this.setState('chase'); }
    }
    takeHit(src, h) {
      if (this.state === 'herald') { this.herald = null; }   // stopped on the way
      const r = super.takeHit(src, h);
      if (this.state === 'herald') this.setState('chase');
      return r;
    }
    // after two attacks: 1 s checking the dispatch token
    afterAttack() {
      this.attacks++;
      if (this.attacks >= 2) { this.attacks = 0; return 'check'; }
      return 'chase';
    }
    s_check() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.play('check', true);
      if (this.st >= (this.def.checkT || 60)) this.setState('chase');
    }
    s_chase() {
      const p = this.p, b = this.b;
      if (p && p.state !== 'dead' && this.cd <= 0 && this.canAct()) {
        const adx = Math.abs(this.dx());
        if (adx > (this.def.leapR || 102) && adx < 230 && Math.abs(this.dy()) < 30 && !(this.cds.leap > 0) && p.b.ground) {
          this.leapStart(); return;
        }
      }
      super.s_chase();
    }
    // a low leap that lands beside the knight (on this side, never behind)
    leapStart() {
      const p = this.p, b = this.b, w = this.world;
      const side = sign(b.x - p.b.x) || -this.face;
      let lx = p.b.x + side * 30;
      if (w.lock) lx = clamp(lx, w.lock.x0 + 8, w.lock.x1 - 8);
      this.landX = lx;
      this.face = -side;
      this.cds.leap = 150;
      this.setState('leap', 'leap');
    }
    s_leap() {
      const b = this.b;
      if (this.st === 6) {
        const air = 18;
        b.vy = -0.34 * air / 2; b.vx = (this.landX - b.x) / air; b.ground = false; this.hopping = true;
        this.world.event('land', { x: b.x, y: b.y, v: 3, dust: true });
      } else if (this.st < 6) b.vx = approach(b.vx, 0, 0.5);
      if (this.st > 8 && b.ground) { b.vx = approach(b.vx, 0, 0.6); this.hopping = false; }
      if (this.st >= BC.mobAnimTotal(this.sheet, 'leap', 34)) { this.hopping = false; this.cd = Math.max(this.cd, 10); this.setState('chase'); }
    }
    // 봉인 분진: the cap off, a mark at the knight's feet (fixed when the windup starts)
    dustStart(a) {
      const p = this.p, w = this.world;
      this.dustX = p.b.x; this.dustY = BC.groundY(w, p.b.x, p.b.y - 20) || p.b.y;
      kill(this.dustMark);
      const flight = this.def.dustFlight || 26;
      this.dustMark = w.spawn({ t: 'marker', w: 28, life: (a.shootAt != null ? a.shootAt : a.acts[0][0]) + flight + 2 }, this.dustX, this.dustY);
    }
    dustTick(t, a) {
      const at = a.shootAt != null ? a.shootAt : a.acts[0][0];
      if (t !== at) return;
      const b = this.b, w = this.world;
      const mz = a.muzzle || [22, -40];
      const sx = b.x + this.face * mz[0], sy = b.y + mz[1];
      const T_ = this.def.dustFlight || 26, g = 0.3;
      const vx = (this.dustX - sx) / T_, vy = (this.dustY - sy - 0.5 * g * T_ * T_) / T_;
      w.spawn({ t: 'c7ash', vx, vy, g, life: T_, tx: this.dustX, ty: this.dustY, dmg: this.atkPow * (a.dmg || 34), owner: this, mark: this.dustMark }, sx, sy);
      w.event('shoot', { who: this, kind: 'dust', x: sx, y: sy });
      this.dustMark = null;
    }
    die(src) { kill(this.dustMark); super.die(src); }
  }
  BC.C7Runner = C7Runner;
})(typeof window !== 'undefined' ? window : globalThis);
