/* Chapter 4 normal enemies: the bell monastery (K-MON) and the mirror threshold (B-VER).
   Behaviour classes for js/data/enemies_c4.js, all built on BC.Mob (js/sim/bosses.js); MJ's rules
   (monsters.json behavior_rules) are noted on each class.

     BC.C4Graverobber  K-MON-N01 묘표 도굴꾼   the marker rack on his back takes blows from behind (no flinch,
                                                less damage) but his front is soft; two quick hits -> he drops the
                                                rack and hops back (thin armour now); later he walks back to it and
                                                stands still a long time shouldering it again
     BC.C4Lantern      K-MON-N03 등롱 차광꾼   the lit shutter lantern is a shield; he closes it and turns into a
                                                silhouette (only the white spear rim shows), thrusts out of the dark,
                                                then must relight it - the hand leaves the shield (opening)
     BC.C4Ram          K-MON-N04 절벽 뿔양     stamps first, never charges from beyond 5 m; a wall stops the charge
                                                for 1.4 s with the flank open; the horned head is hard; kicks behind;
                                                hops up onto ledges and steps down after the knight
     BC.C4Flyer        flying base, used by K-MON-N05 종루 은날개 and B-VER-N04 봉합 박쥐 (def.flyer):
                                                hovers by the knight, dives along a line that locks before launch,
                                                rests at the knight's height afterwards (every form reaches it)
     BC.C4Scratch      B-VER-N01 경면 긁개     waits in a visible mirror crack; within 5 m it raises its shell for
                                                1.2 s and climbs out; a missed rush -> it runs to a wall and the next
                                                rush only goes away from it; the shell flip leaves the belly open
     BC.C4Spear        B-VER-N02 반출봉 창수   lowers the staff within 3 m; a knight up on a platform -> he stays
                                                below holding the up-thrust telegraph instead of chasing
   Entities: c4wave (the bell echo cone), c4crack (mirror crack decal), c4rack (a dropped marker rack),
   c4flash (lantern light burst). Every attack starts only with its maker inside the camera view
   (1 m margin, BC.C4.inView). */
'use strict';
(function (root) {
  const BC = root.BC;
  const Mob = BC.Mob;
  if (!Mob) return;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const C4 = BC.C4 = BC.C4 || {};

  // ---------------------------------------------------------------- shared helpers
  // the part of the world the camera surely shows, [x0, y0, x1, y1]: GameScene.render follows the knight
  // with a look-ahead that eases between -34 and +34 px and a vertical target 60 % down the screen that
  // lags a jump, so this is the overlap of every such camera (clamped to the room / arena lock)
  C4.view = function (w) {
    const p = w.player, room = w.room, VW = BC.VW, VH = BC.VH;
    if (!p) return [0, 0, VW, VH];
    const L = w.lock;
    let lo = 0, hi = room.pw - VW;
    if (L && L.cam) { lo = L.x0; hi = L.x1 - VW; }
    const cx = look => room.pw <= VW ? (room.pw - VW) / 2 : clamp(p.b.x - VW / 2 + look, lo, Math.max(lo, hi));
    const cy = d => room.ph <= VH ? (room.ph - VH) / 2 : clamp(p.b.y - VH * 0.6 + d, 0, room.ph - VH);
    return [cx(34), cy(28), cx(-34) + VW, cy(-28) + VH];
  };
  // MJ's visibility gate: an attack starts only with its maker inside the camera, 1 m (25 px) in from the sides
  C4.inView = function (e, m) {
    const v = C4.view(e.world), b = e.b;
    m = m == null ? 25 : m;
    return b.x - b.w / 2 >= v[0] + m && b.x + b.w / 2 <= v[2] - m && b.y - b.h * 0.5 >= v[1] + 6 && b.y - b.h * 0.5 <= v[3] - 6;
  };
  // first standable surface (solid / one-way top) at or below y in column x, null if none within n tiles
  C4.floorBelow = function (room, x, y, n) {
    const tx = Math.floor(x / T);
    let ty = Math.floor(y / T);
    for (let k = 0; k < (n || 14); k++, ty++) {
      if (ty >= room.h) return null;
      const v = room.get(tx, ty);
      if (room.solid(tx, ty) || v === BC.TILE.PLAT) return ty * T;
    }
    return null;
  };
  const standable = (room, tx, ty) => room.solid(tx, ty) || room.get(tx, ty) === BC.TILE.PLAT;

  class C4Mob extends Mob {
    onScreen() { return C4.inView(this, 25); }
    attackOptions(adx, dy) { return this.onScreen() ? super.attackOptions(adx, dy) : []; }   // never from off-screen
    alt() { return null; }            // animation variant for the current mode (state-dependent sheets)
    play(a, keep) {
      const v = a && this.alt(a);
      Mob.prototype.play.call(this, v && BC.mobHasAnim(this.sheet, v) ? v : a, keep);
    }
    snd(id, opt, dy) { this.world.event('sound', { id, x: this.b.x, y: this.b.y - (dy != null ? dy : this.b.h / 2), opt }); }
    // did the swing that just ended connect? (dodged rolls count as misses)
    connected() {
      const p = this.p;
      return !!(p && this.hitSet.has(p)) && !(this.dodgedSet && this.dodgedSet.size);
    }
  }
  BC.C4Mob = C4Mob;

  // ================================================================ K-MON-N01 묘표 도굴꾼
  // "묘표를 등에 지었을 때 뒤쪽 경직에 강하지만 정면은 약하다." / "연속 공격 두 번을 받으면 짐을 내려놓고 가볍게
  // 후퇴한다." Weakness: without the rack the armour is thin, and shouldering it again takes long.
  class C4Graverobber extends C4Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.loaded = true; this.rack = null; this.hitTimes = []; this.bareT = 0;
    }
    // the rack is on his back while `loaded`; the 'drop' anim sheds it (its own frames, no _bare variant)
    alt(a) { return this.loaded === false && a !== 'drop' ? a + '_bare' : null; }
    tick() {
      if (!this.loaded) {
        this.bareT++;
        if (!this.rack && this.state !== 'drop' && this.state !== 'dead') this.shed();   // a drop cut short still leaves the rack
      }
      super.tick();
    }
    takeHit(src, h) {
      if (this.state === 'dead') return 'none';
      const sx = src && src.b ? src.b.x : this.b.x;
      const back = this.loaded && Math.abs(sx - this.b.x) > 3 && sign(sx - this.b.x) === -this.face;
      this.mat = back ? 'wood' : 'flesh';
      if (this.loaded) {
        if (back) {       // the rack takes it: less damage, little posture, no flinch
          h = Object.assign({}, h, { dmg: Math.max(1, Math.round(h.dmg * 0.55)), post: (h.post || 0) * 0.45 });
          this.armorT = Math.max(this.armorT, 1);
        } else h = Object.assign({}, h, { post: (h.post || 0) * 1.3 });
      }
      if (this.state === 'drop') this.armorT = Math.max(this.armorT, 1);   // the shrug-off is not interrupted
      const r = super.takeHit(src, h);
      if (r !== 'hit' || this.state === 'dead' || this.state === 'stagger') return r;
      const now = this.world.tick;
      this.hitTimes = this.hitTimes.filter(t => now - t < 80);
      this.hitTimes.push(now);
      if (this.loaded && this.hitTimes.length >= 2) {
        this.hitTimes = [];
        this.atk = null; this.tele = 0; this.armor = false;
        this.loaded = false; this.bareT = 0; this.rack = null;
        this.defense = this.def.defBare != null ? this.def.defBare : this.defense;
        this.setState('drop', 'drop');
      }
      return r;
    }
    shed() {
      const b = this.b, rx = b.x - this.face * 9;
      if (this.rack && !this.rack.dead) { this.rack.dead = true; this.rack.remove = true; }
      this.rack = this.world.spawn({ t: 'c4rack', sheet: this.sheet, face: this.face }, rx, b.y);
      this.world.event('land', { x: rx, y: b.y, v: 3.2, dust: true });
      this.snd('debris_fall', { vol: 0.5, rate: 1.2 });
    }
    s_drop() {       // "연속 공격 두 번을 받으면 짐을 내려놓고 가볍게 후퇴한다"
      const b = this.b, n = BC.mobAnimTotal(this.sheet, 'drop', 30);
      b.vx = approach(b.vx, 0, 0.3);
      this.guardEdge();
      if (this.st === Math.max(2, Math.round(n * 0.6)) && !this.rack) this.shed();
      if (this.st >= n) { if (!this.rack) this.shed(); this.backHold = 8; this.setState('backstep'); }
    }
    s_idle() {       // lost the knight: back to the rack first
      if (!this.loaded && this.rack && !this.rack.dead && Math.abs(this.rack.b.y - this.b.y) < 24) { this.setState('fetch'); return; }
      super.s_idle();
    }
    s_chase() {
      // later he goes back for the rack, when the knight is away from it
      const rk = this.rack, p = this.p;
      if (!this.loaded && rk && !rk.dead && this.bareT > (this.def.fetchAfter || 240) && p && p.state !== 'dead' &&
          Math.abs(p.b.x - rk.b.x) > 100 && Math.abs(rk.b.y - this.b.y) < 24) { this.setState('fetch'); return; }
      super.s_chase();
    }
    s_fetch() {
      const b = this.b, rk = this.rack, p = this.p;
      if (!rk || rk.dead || !p || p.state === 'dead') { this.setState('chase'); return; }
      if ((Math.abs(p.b.x - b.x) < 44 && this.canSee()) || this.st > 400) { this.bareT = 120; this.setState(this.aggro ? 'chase' : 'idle'); return; }
      // he crouches with the rack 9 px behind him, facing the knight (the pickup frames draw it there); if that spot
      // cannot be reached for a while, right beside it will do
      const side = sign(p.b.x - rk.b.x) || this.face, tx = rk.b.x + side * 9, d = tx - b.x;
      if (Math.abs(d) <= 2 || (this.st > 150 && Math.abs(rk.b.x - b.x) <= 12)) {
        b.vx = 0; this.face = side; this.setState('pickup', 'pickup'); return;
      }
      this.face = sign(d);
      b.vx = approach(b.vx, sign(d) * (this.def.speed || 1.2), 0.25);
      this.guardEdge();
      this.play('walk', true);
    }
    s_pickup() {     // a long, still stop: the opening MJ asks for (hits interrupt it)
      const b = this.b, n = BC.mobAnimTotal(this.sheet, 'pickup', 100);
      b.vx = approach(b.vx, 0, 0.4);
      if (this.st === Math.round(n * 0.7)) {
        this.loaded = true; this.defense = this.def.defense || 0;
        if (this.rack) { this.rack.dead = true; this.rack.remove = true; this.rack = null; }
        this.snd('debris_fall', { vol: 0.45, rate: 1.3 });
      }
      if (this.st >= n) { this.loaded = true; this.cd = Math.max(this.cd, 20); this.setState('chase'); }
    }
  }
  BC.C4Graverobber = C4Graverobber;

  // ================================================================ K-MON-N03 등롱 차광꾼
  // "등롱을 가리면 자신만 실루엣으로 바뀌고 공격 준비 윤곽은 남는다." / "등을 다시 켤 때 손을 빼므로 방패 기능이
  // 사라진다." The dark look is baked into the sheet (`*_dark` anims, the spear rim stays white).
  class C4Lantern extends C4Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.dark = false; this.darkT = 0;
    }
    alt(a) { return this.dark ? a + '_dark' : null; }
    tick() {
      if (this.dark) this.darkT++;
      super.tick();
    }
    s_chase() {
      const p = this.p;
      if (p && p.state !== 'dead' && this.cd <= 0 && this.canAct()) {
        const adx = Math.abs(this.dx());
        if (this.dark && this.darkT > (this.def.darkMax || 330)) { this.setState('relight', 'relight'); return; }
        // at spear range he sometimes closes the shutters (not again for a while, whichever way he decides)
        if (!this.dark && !(this.cds.shade > 0) && adx > 46 && adx < 150 && Math.abs(this.dy()) < 40 && this.onScreen()) {
          if (this.rng() < (this.def.shadeP || 0.4)) {
            this.cds.shade = this.def.shadeCd || 320;
            this.setState('shade', 'shade');
            return;
          }
          this.cds.shade = 70;
        }
      }
      super.s_chase();
    }
    s_shade() {      // shutters closed: the lamp light goes, he becomes a silhouette
      const b = this.b, n = BC.mobAnimTotal(this.sheet, 'shade', 30);
      b.vx = approach(b.vx, 0, 0.3);
      this.face = sign(this.dx()) || this.face;
      if (this.st === Math.round(n * 0.6)) { this.dark = true; this.darkT = 0; this.snd('lever', { vol: 0.6, rate: 1.4 }); }
      if (this.st >= n) { this.cd = Math.max(this.cd, 18); this.setState('chase'); }
    }
    s_relight() {    // the hand leaves the shield to open the shutter: no guard until it is done
      const b = this.b, n = BC.mobAnimTotal(this.sheet, 'relight', 66);
      b.vx = approach(b.vx, 0, 0.3);
      if (this.st === Math.round(n * 0.7) && this.dark) { this.dark = false; this.burst(0.6, 18, 22); this.snd('lever', { vol: 0.5, rate: 1.1 }); }
      if (this.st >= n) { this.dark = false; this.cd = Math.max(this.cd, 16); this.setState('chase'); }
    }
    burst(k, ox, oy) {   // light thrown forward from the lantern face (fx only); ox/oy = the face in the current frame
      const b = this.b;
      this.world.spawn({ t: 'c4flash', small: k != null && k < 1, face: this.face }, b.x + this.face * (ox != null ? ox : 19), b.y - (oy != null ? oy : 30));
    }
    postureDmg(n, src) {
      const r = super.postureDmg(n, src);
      if (r && this.dark) { this.dark = false; this.burst(0.6); this.play(this.anim); }   // a broken stance knocks the shutter open
      return r;
    }
  }
  BC.C4Lantern = C4Lantern;

  // ================================================================ K-MON-N04 절벽 뿔양
  // "첫 대면에서는 먼저 발을 구르고 5m 밖에서는 공격하지 않는다." / "돌진은 벽이나 완충 말뚝에 닿으면 1.4초 멈춘다."
  // Weakness: the head is hard, but after a crash the flank opens to any weapon.
  class C4Ram extends C4Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.stamped = !!spec.stamped;
    }
    notice(already) {
      const first = !this.noticed;
      super.notice(already);
      if (first && !this.stamped && this.state === 'chase') { this.stamped = true; this.setState('stamp', 'stamp'); }
    }
    s_stamp() {      // first meeting: two stamps of the forefeet, no attack
      const b = this.b, n = BC.mobAnimTotal(this.sheet, 'stamp', 54);
      b.vx = approach(b.vx, 0, 0.3);
      this.face = sign(this.dx()) || this.face;
      if (this.st === Math.round(n * 0.3) || this.st === Math.round(n * 0.62)) {
        this.world.event('land', { x: b.x + this.face * 12, y: b.y, v: 3.4, dust: true });
        this.world.event('stomp', { x: b.x + this.face * 12, y: b.y, mag: 1, vol: 0.5, rate: 1.3 });
      }
      if (this.st >= n) { this.cd = Math.max(this.cd, 24); this.setState('chase'); }
    }
    region(box) {
      if (!box) return 'flank';
      const rel = (box[0] + box[2] / 2 - this.b.x) * this.face;
      if (rel > this.b.w * 0.22) return 'head';
      return rel < -this.b.w * 0.3 ? 'rear' : 'flank';
    }
    takeHit(src, h) {
      if (this.state === 'dead') return 'none';
      const reg = this.region(src === this.p ? this.world.lastPlayerBox : null);
      let mul = 1, pm = 1;
      if (this.state === 'stun') { mul = 1.3; pm = 1.6; }
      else if (reg === 'head') { mul = 0.6; pm = 0.6; }
      this.mat = reg === 'head' && this.state !== 'stun' ? 'armor' : 'flesh';
      h = Object.assign({}, h, { dmg: Math.max(1, Math.round(h.dmg * mul)), post: (h.post || 0) * pm });
      return super.takeHit(src, h);
    }
    s_attack() {
      const a = this.atk;
      if (a && a.id === 'charge') {
        const t = this.st - 1, w0 = a.acts[0][0];
        if (t > w0 + 1 && t < w0 + 60 && this.b.hitWall) { this.crash(); return; }
      }
      super.s_attack();
    }
    crash() {        // the wall stops it: dazed 1.4 s, flank open
      const b = this.b;
      this.atk = null; this.armor = false; this.tele = 0; this.hopping = false;
      this.setState('stun', 'stun');
      b.vx = -this.face * 1.4;
      this.world.event('stomp', { x: b.x + this.face * b.w / 2, y: b.y - 12, mag: 3, vol: 0.8 });
      this.world.event('break', { x: b.x + this.face * (b.w / 2 + 4), y: b.y - 20, small: true });
    }
    s_stun() {
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.15);
      this.guardEdge();
      if (this.st >= (this.def.stunT || 84)) { this.cd = Math.max(this.cd, 20); this.setState('chase'); }
    }
    // ---- climbing: hop up onto a ledge the knight stands on, step down after a knight below
    s_chase() {
      const p = this.p, b = this.b;
      if (p && p.state !== 'dead' && b.ground && this.aggro && this.canAct()) {
        const dx = this.dx(), adx = Math.abs(dx), dy = p.b.y - b.y, dir = sign(dx) || this.face;
        if (dy < -20 && p.b.ground && adx < 170 && !(this.cds.leap > 0)) {
          const L = this.ledgeAhead(dir);
          if (L) { this.leapTo = L; this.face = dir; this.cds.leap = 100; this.setState('leap', 'leap'); return; }
        }
        if (dy > 24 && adx < 220 && adx > 8) {
          const ax = b.x + dir * (b.w / 2 + 4);
          if (!this.groundAhead(ax)) {
            const fy = C4.floorBelow(this.world.room, ax, b.y + 2, 8);
            if (fy != null && fy - b.y <= 7 * T) {
              this.face = dir; b.vx = approach(b.vx, dir * (this.def.walk || 0.8) * 1.6, 0.25);
              this.play('walk', true);
              return;
            }
          }
        }
      }
      super.s_chase();
    }
    // a surface 1-4 tiles above the feet in the next 4 columns, with room for the body on it, no higher
    // than the knight stands
    ledgeAhead(dir) {
      const room = this.world.room, b = this.b, p = this.p, fr = Math.floor((b.y - 1) / T);
      for (let k = 0; k < 4; k++) {
        const cx = Math.floor((b.x + dir * (b.w / 2 + 2 + k * T)) / T);
        for (let up = 1; up <= 4; up++) {
          const ry = fr + 1 - up;     // surface tile row; the feet would stand at ry * T
          if (!standable(room, cx, ry) || room.solid(cx, ry - 1)) continue;
          if (room.solid(cx, ry - 2) || room.solid(cx, ry - 3) || ry * T < p.b.y - 6) break;
          if (BC.phys.raySolid(room, b.x, b.y - b.h - 8 - up * T, (cx + 0.5) * T, ry * T - 8)) break;
          return { x: (cx + 0.5) * T + dir * 6, y: ry * T, up };
        }
      }
      return null;
    }
    s_leap() {
      const b = this.b, L = this.leapTo, crouch = this.def.leapCrouch || 18;
      if (this.st < crouch) { b.vx = approach(b.vx, 0, 0.3); return; }
      if (this.st === crouch) {
        const h = Math.max(16, b.y - L.y) + 14;
        b.vy = -Math.sqrt(2 * (this.def.grav || 0.34) * h); b.ground = false; this.hopping = true;
        this.world.event('land', { x: b.x, y: b.y, v: 3, dust: true });
      }
      if (this.st > crouch) {
        b.vx = this.face * (Math.abs(L.x - b.x) > 4 ? 2.2 : 0.4);
        if (b.ground && this.st > crouch + 3) {
          this.hopping = false; b.vx = 0;
          this.world.event('land', { x: b.x, y: b.y, v: 4, dust: true });
          this.cd = Math.max(this.cd, 16); this.setState('chase');
        }
      }
      if (this.st > 120) { this.hopping = false; this.setState('chase'); }
    }
  }
  BC.C4Ram = C4Ram;

  // ================================================================ flying base (K-MON-N05 / B-VER-N04)
  // def.flyer: { hover: [dx, dy] offset from the knight's feet, acc, perchAfter (dives before it must perch),
  //   perchT, bellFold (a ringing bell folds it), listen (ticks it hangs over a noise before diving),
  //   listenY, restOnMiss (a missed dive -> rests at the knight's height), restT, cry (sfx id) }
  // Attacks: dive {speed, len, lock} (locked line, body hits while diving), perched (only from a perch),
  // low (only while resting low). Vertical rest height: body bottom 28 px over the floor (MJ: 1.4 m).
  const FALLING = { fold: 1, stagger: 1, dead: 1 };
  class C4Flyer extends C4Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.F = def.flyer || {};
      this.flights = 0; this.noise = null; this.ph = this.rng() * 6.28;
      this.homeY = y; this.perched = false;
      this.b.ground = false;
    }
    // ---- movement
    steer(tx, ty, spd, acc) {
      const b = this.b, dx = tx - b.x, dy = ty - b.y, d = Math.hypot(dx, dy);
      const s = Math.min(spd, d * 0.09 + 0.05);
      b.vx = approach(b.vx, d > 0.5 ? dx / d * s : 0, acc);
      b.vy = approach(b.vy, d > 0.5 ? dy / d * s : 0, acc);
      return d;
    }
    blocked(x, y) {
      const room = this.world.room, b = this.b;
      return room.solidPx(x, y - 2) || room.solidPx(x, y - b.h + 1) || room.solidPx(x - b.w / 2 - 2, y - b.h / 2) || room.solidPx(x + b.w / 2 + 2, y - b.h / 2);
    }
    hoverPoint() {
      const p = this.p, b = this.b, room = this.world.room, F = this.F;
      const hv = F.hover || [64, -76];
      // keeps to its side of the knight; it changes sides only once the knight has passed well under it
      const rel = b.x - p.b.x;
      let side = this.side || sign(rel) || 1;
      if (sign(rel) && sign(rel) !== side && Math.abs(rel) > 28) side = sign(rel);
      this.side = side;
      let tx = p.b.x + side * hv[0], ty = p.b.y + hv[1] + Math.sin(this.world.tick * 0.05 + this.ph) * 4;
      const lea = this.def.leash || 400;
      tx = clamp(tx, this.home - lea, this.home + lea);
      tx = clamp(tx, b.w, room.pw - b.w); ty = clamp(ty, b.h + 10, room.ph - 6);
      for (let k = 0; k < 8 && this.blocked(tx, ty); k++) ty += 10;
      if (this.blocked(tx, ty)) { tx = p.b.x - side * hv[0] * 0.6; ty = p.b.y + hv[1] * 0.7; }
      // no line to the knight from there (a wall between): try the other side, then higher
      const ray = (x, y) => BC.phys.raySolid(room, x, y - b.h / 2, p.b.x, p.b.y - 20);
      if (ray(tx, ty)) {
        const ox = p.b.x - side * hv[0];
        if (!ray(ox, ty) && !this.blocked(ox, ty)) { this.side = -side; tx = ox; }
        else if (!ray(tx, ty - 28) && !this.blocked(tx, ty - 28)) ty -= 28;
      }
      return [tx, ty];
    }
    fall() {
      const b = this.b;
      if (!b.ground) b.vy = Math.min(b.vy + 0.3, 6);
      else { b.vy = 0; b.vx = approach(b.vx, 0, 0.3); }
    }
    // ---- senses: world events since the last look (world.events is appended to, and cleared by the view)
    senses() {
      const w = this.world, p = this.p, F = this.F;
      const seen = this._seen || (this._seen = new WeakSet());
      let bell = false, noise = null;
      for (let i = w.events.length - 1; i >= 0; i--) {
        const e = w.events[i];
        if (seen.has(e)) break;
        seen.add(e);
        // K-MON-N05 "종이 울릴 때는 공격을 멈추고 날개를 접는다." (a tap on a bell still swinging does not count)
        if (e.type === 'bell' && !(!e.ring && e.small && e.vol != null && e.vol < 0.5) && (e.x == null || Math.abs(e.x - this.b.x) < 420)) bell = true;
        // B-VER-N04 "소리가 난 지점 위에서1초 머물러 위치를 알려준다.": swings, jumps, rolls, landings, a parry, a flask
        if (!noise && p && e.who === p && (e.type === 'swing' || e.type === 'jump' || e.type === 'dodge' || e.type === 'parry_start' ||
            e.type === 'heal_start' || e.type === 'walljump' || (e.type === 'land' && e.v > 2.5))) noise = { x: p.b.x, y: p.b.y, t: w.tick };
      }
      if (F.listen && p && p.state !== 'dead') {
        if (!noise && p.b.ground && Math.abs(p.b.vx) > 1.4 && (w.tick + (this.ph * 10 | 0)) % 50 === 0) noise = { x: p.b.x, y: p.b.y, t: w.tick };   // running feet
        if (noise) this.noise = noise;
      }
      return bell;
    }
    tick() {
      // on the wing it passes through one-way planks; falling (folded, broken, dead) it lands on them
      if (!FALLING[this.state] && !(this.state === 'perch' && this.perched)) this.b.dropT = Math.max(this.b.dropT, 2);
      if (this.state !== 'dead') {
        const bell = this.senses();
        if (this.F.bellFold && this.state !== 'fold' && bell) {
          this.atk = null; this.tele = 0; this.armor = false; this.perched = false; this.hopping = false;
          this.setState('fold', 'fold');
        }
      }
      super.tick();
    }
    // ---- states
    s_idle() {
      this.steer(this.home, this.homeY + Math.sin(this.world.tick * 0.04 + this.ph) * 3, 0.6, 0.06);
      this.play('idle', true);
      if (this.aggro || this.canSee()) { this.aggro = true; this.setState('chase'); this.notice(); }
    }
    s_chase() {
      const p = this.p, b = this.b, F = this.F;
      this.perched = false;
      if (!p || p.state === 'dead') { this.steer(b.x, b.y, 0.5, 0.1); this.play('fly', true); return; }
      let tgt;
      const fresh = this.noise && this.world.tick - this.noise.t < 160;
      if (F.listen && fresh) {   // over the noise, a little to the side it came from
        const side = sign(b.x - this.noise.x) || this.side || 1;
        tgt = [this.noise.x + side * (F.listenX || 36), this.noise.y - (F.listenY || 92)];
      } else tgt = this.hoverPoint();
      if (F.listen && fresh) {
        for (let k = 0; k < 8 && this.blocked(tgt[0], tgt[1]); k++) tgt[1] += 10;
      }
      const d = this.steer(tgt[0], tgt[1], this.def.speed || 1.4, F.acc || 0.1);
      this.face = sign(this.dx()) || this.face;
      this.play('fly', true);
      if (F.listen) {
        if (fresh && d < 14 && this.cd <= 0 && this.canAct()) { this.noise = null; this.setState('listen', 'listen'); }
      } else if (this.cd <= 0) this.tryAttack();
      if (this.state === 'chase' && !this.canSee() && Math.abs(this.dx()) > (this.def.sight || 170) * 1.6) { this.aggro = false; this.noticed = false; this.setState('idle'); }
    }
    s_listen() {     // hangs over the noise for a second, calling, then dives
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.1); b.vy = approach(b.vy, Math.sin(this.st * 0.2) * 0.2, 0.1);
      this.face = sign(this.dx()) || this.face;
      if (this.st === 2) this.snd(this.F.cry || 'swing_rapier', { vol: 0.45, rate: 1.7 });
      if (this.st >= (this.F.listen || 60)) {
        if (!this.tryAttack()) { this.cd = Math.max(this.cd, 16); this.setState('chase'); }
      }
    }
    // the bell swift's echo away from a wall top (no ledge found) is called on the wing
    alt(a) { return a === 'echo' && !(this.perchSpot && this.perchSpot.ledge) ? 'echo_air' : null; }
    startAttack(a) { this.diving = false; super.startAttack(a); }
    tryAttack() {
      const p = this.p, b = this.b, st = this.state;
      if (!p || p.state === 'dead' || this.cd > 0 || !this.canAct() || !this.onScreen()) return false;
      const dx = p.b.x - b.x, dy = (p.b.y - 20) - (b.y - b.h / 2), dist = Math.hypot(dx, dy);
      const room = this.world.room;
      const opts = (this.def.attacks || []).filter(a => !(this.cds[a.id] > 0) && (!a.cond || a.cond(this)) &&
        dist >= a.range[0] && dist <= a.range[1] && (a.ry == null || Math.abs(dy) <= a.ry) &&
        (!a.dive || p.b.y - b.y >= (a.dive.minUp || 36)) &&     // a dive comes from above
        (a.perched ? st === 'perch' && this.perched : a.low ? st === 'rest' : (st !== 'perch' && st !== 'rest')) &&
        !BC.phys.raySolid(room, b.x, b.y - b.h / 2, p.b.x, p.b.y - 20));
      if (!opts.length) return false;
      const a = this.pickAttack(opts);
      if (!this.takeToken(a)) { this.cd = Math.max(this.cd, 8); return false; }
      this.startAttack(a);
      return true;
    }
    s_attack() {
      const a = this.atk;
      if (!a) { this.setState('chase'); return; }
      if (!a.dive) {     // echo / flick: hold the position (no gravity), the base handles tele + boxes
        this.b.vx = approach(this.b.vx, 0, 0.2); this.b.vy = approach(this.b.vy, 0, 0.2);
        super.s_attack();
        return;
      }
      const b = this.b, p = this.p, t = this.st - 1, w0 = a.acts[0][0], D = a.dive;
      const lockAt = w0 - (D.lock || 16);
      if (t === a.tele) {
        this.tele = 16; this.teleGrade = a.grade || 'normal';
        this.world.event('tele', { who: this, grade: this.teleGrade, x: b.x + this.face * 4, y: b.y - b.h - 2 });
      }
      if (this.tele > 0) this.tele--;
      if (t < w0) {
        if (t <= lockAt && p) {      // tracks the knight until the line locks (wings fold)
          this.aimX = p.b.x - b.x; this.aimY = (p.b.y - 18) - (b.y - b.h / 2);
          this.face = sign(this.aimX) || this.face;
        }
        if (t === lockAt) this.snd(this.F.cry || 'swing_rapier', { vol: 0.5, rate: 1.9 });
        b.vx = approach(b.vx, -this.face * 0.35, 0.06);
        b.vy = approach(b.vy, t < lockAt ? -0.25 : 0, 0.06);
      } else if (t === w0) {
        const d = Math.hypot(this.aimX || 1, this.aimY || 0) || 1;
        this.dvx = (this.aimX || this.face) / d * D.speed; this.dvy = (this.aimY || 0) / d * D.speed;
        this.diveLeft = D.len; this.diving = true;
        this.world.event('eslash', { who: this, grade: a.grade || 'normal', x: b.x, y: b.y - b.h / 2, id: a.id });
      }
      if (this.diving) {
        if (t > w0 && (b.hitWall || b.hitCeil || (b.ground && this.dvy >= 0))) this.diving = false;
        else {
          b.vx = this.dvx; b.vy = this.dvy;
          this.diveLeft -= D.speed;
          this.world.enemyAttack(this, this.atkObj(a, 0), a.box);
          if (this.diveLeft <= 0) this.diving = false;
        }
        if (!this.diving) { b.vx *= 0.35; b.vy = Math.min(0, b.vy * 0.2); }
      } else if (t > w0) {           // pulls up
        b.vx = approach(b.vx, 0, 0.2); b.vy = approach(b.vy, -0.7, 0.12);
      }
      if (t + 1 >= a.total) this.endAttack();
    }
    endAttack() {
      const a = this.atk, hit = this.connected();
      this.diving = false;
      super.endAttack();
      if (!a) return;
      if (a.dive) {
        this.flights++;
        if (this.F.restOnMiss && !hit) { this.goRest(); return; }
        if (this.F.perchAfter && this.flights >= this.F.perchAfter) { this.flights = 0; this.goPerch(); return; }
      }
      if (this.state !== 'chase' && this.state !== 'idle' && !this['s_' + this.state]) this.setState('chase');
    }
    // ---- resting at the knight's height
    restPoint(x) {
      const room = this.world.room, p = this.p, b = this.b;
      let fy = C4.floorBelow(room, x, b.y - 2, 14);
      if (fy == null || (p && Math.abs(fy - p.b.y) > 3 * T)) fy = p ? p.b.y : b.y + 28;
      return { x, y: fy - (this.F.restY || 28), ledge: false };
    }
    findPerch() {    // K-MON-N05 "두 차례 비행 뒤 반드시 기사 키 높이의 받침에 붙는다": a low wall top 16-32 px over the knight's floor
      const room = this.world.room, p = this.p, b = this.b;
      if (!p) return this.restPoint(b.x);
      const fl = p.b.y, cx0 = Math.floor(b.x / T);
      let best = null, bd = 1e9;
      for (let k = -10; k <= 10; k++) {
        const cx = cx0 + k;
        if (cx < 1 || cx >= room.w - 1) continue;
        for (let ry = Math.floor((fl - 32) / T); ry <= Math.floor((fl - 16) / T); ry++) {
          const top = ry * T;
          if (top < fl - 32 || top > fl - 16) continue;
          if (!room.solid(cx, ry) || room.solid(cx, ry - 1) || room.solid(cx, ry - 2)) continue;
          const x = (cx + 0.5) * T, d = Math.abs(x - b.x) + Math.abs(x - p.b.x) * 0.5;
          if (d < bd) { bd = d; best = { x, y: top, ledge: true }; }
        }
      }
      return best || this.restPoint(clamp(b.x, p.b.x - 90, p.b.x + 90));
    }
    goPerch() { this.perchSpot = this.findPerch(); this.perched = false; this.setState('perch', 'fly'); }
    s_perch() {
      const b = this.b, S = this.perchSpot;
      if (!S) { this.setState('chase'); return; }
      if (!this.perched) {
        const d = this.steer(S.x, S.y, (this.def.speed || 1.4) * 1.4, 0.14);
        this.face = sign(this.dx()) || this.face;
        this.play('fly', true);
        if (d < 2.5 || (this.st > 160 && d < 24)) {
          this.perched = true; this.perchT = 0; b.vx = 0; b.vy = 0;
          if (S.ledge) b.y = S.y;
          this.play(S.ledge ? 'perch' : 'rest');
        } else if (this.st > 240) { this.setState('chase'); }
        return;
      }
      b.vx = 0; b.vy = S.ledge ? 0 : approach(b.vy, (S.y - b.y) * 0.1, 0.05);
      this.perchT++;
      this.face = sign(this.dx()) || this.face;
      this.play(S.ledge ? 'perch' : 'rest', true);
      if (this.perchT > 24) this.tryAttack();
      if (this.state === 'perch' && this.perchT >= (this.F.perchT || 110)) { this.perched = false; this.cd = Math.max(this.cd, 24); this.setState('chase'); }
    }
    goRest() { const b = this.b; this.restSpot = this.restPoint(b.x); this.restT = 0; this.setState('rest', 'fly'); }
    s_rest() {       // B-VER-N04 "공격이 빗나가면 플레이어 높이1.4m까지 내려와 쉬어 모든 검이 닿는다."
      const S = this.restSpot, b = this.b;
      if (!S) { this.setState('chase'); return; }
      const d = this.steer(S.x, S.y, (this.def.speed || 1.2) * 1.5, 0.14);
      this.face = sign(this.dx()) || this.face;
      if (d < 5) {
        this.restT++;
        b.vx *= 0.85; b.vy *= 0.85;
        this.play('rest', true);
        if (this.restT > 8) this.tryAttack();
      } else this.play('fly', true);
      if (this.state === 'rest' && (this.restT >= (this.F.restT || 66) || this.st > 220)) { this.cd = Math.max(this.cd, 20); this.setState('chase'); }
    }
    takeHit(src, h) {
      if (this.state === 'fold') this.armorT = Math.max(this.armorT, 1);   // folded on the floor it takes the cuts without stirring
      return super.takeHit(src, h);
    }
    s_fold() {       // the bell: wings folded, it drops and lies still
      this.fall();
      this.play('fold', true);
      if (this.st >= (this.F.foldT || 150)) { this.cd = Math.max(this.cd, 30); this.setState('chase'); }
    }
    s_hurt() {
      const b = this.b;
      this.perched = false;
      b.vx = approach(b.vx, 0, 0.2); b.vy = approach(b.vy, 0, 0.25);
      if (this.st >= (this.hurtT || 14)) this.setState(this.aggro ? 'chase' : 'idle');
    }
    s_stagger() {    // posture broken: it drops to the floor and flaps there
      this.perched = false;
      this.fall();
      if (this.st >= this.staggerT) {
        this.broken = 0;
        if (this.post >= this.postMax) this.post = this.postMax * 0.3;
        this.b.vy = -1.2; this.cd = Math.max(this.cd, 20);
        this.setState('chase');
      }
    }
    s_dead() {
      this.fall();
      if (this.st > (this.def.corpse || 70)) { this.dead = true; this.remove = true; }
    }
    // ---- the bell echo (K-MON-N05 종음 되돌림): a narrow cone along the line fixed at the telegraph
    echoTick(t, a) {
      const b = this.b, p = this.p;
      if (t === a.tele && p) {
        const dx = p.b.x - b.x, dy = (p.b.y - 20) - (b.y - b.h / 2), d = Math.hypot(dx, dy) || 1;
        this.echoDir = [dx / d, dy / d];
        this.face = sign(dx) || this.face;
      }
      if (t === 20 || t === 46) this.snd('bell_small', { vol: 0.35, rate: 1.5 + (t === 46 ? 0.2 : 0) });
      if (t === a.acts[0][0]) {
        const dir = this.echoDir || [this.face, 0], sp = this.def.echoSpeed || 8;
        this.world.spawn({ t: 'c4wave', vx: dir[0] * sp, vy: dir[1] * sp, life: Math.round((this.def.echoRange || 124) / sp), dmg: this.atkPow * (a.dmg || 1), owner: this },
          b.x + dir[0] * 8, b.y - b.h / 2 + dir[1] * 8);
        this.snd('bell_small', { vol: 0.8, rate: 0.8 });
      }
    }
  }
  BC.C4Flyer = C4Flyer;

  // ================================================================ B-VER-N01 경면 긁개
  // "발자국 진동이 5m 안이면 딱지를 세워 예고한다." / "첫 돌진이 빗나가면 벽을 향해 도주하고 두 번째는 반대 방향으로만
  // 돌진한다." Weakness: after raising the shell the belly is open for 0.9 s.
  class C4Scratch extends C4Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      if (this.state === 'lurk') this.alpha = 1;     // the crack itself is visible (no ambush)
      this.second = false;
    }
    s_lurk() {
      const p = this.p;
      this.alpha = 1; this.b.vx = 0;
      this.play('lurk', true);
      if (p && p.state !== 'dead' && Math.abs(this.dx()) < (this.def.ambushR || 128) && Math.abs(this.dy()) < 56) {
        this.face = sign(this.dx()) || this.face;
        this.setState('signal', 'emerge');
      }
    }
    s_signal() {     // shell raised over the crack: 1.2 s of warning before it may act
      const b = this.b;
      b.vx = 0; this.alpha = 1;
      this.face = sign(this.dx()) || this.face;
      if (this.st === 2) {
        this.world.spawn({ t: 'c4crack', face: this.face }, b.x, b.y);
        this.snd('dark_pulse', { vol: 0.45, rate: 1.6 });
        this.world.event('rattle', { who: this, x: b.x, y: b.y - 8 });
      }
      if (this.st === 24) this.notice();
      if (this.st >= (this.def.signalT || 72)) { this.aggro = true; this.cd = 10; this.setState('chase'); }
    }
    // "딱지를 세운 뒤 배가 0.9초 노출된다": after the shell flip the pale belly is open for its recovery
    exposed() {
      const a = this.atk;
      return this.state === 'attack' && a && a.id === 'flip' && this.st - 1 >= a.acts[0][1];
    }
    // while the shell is still rising out of the crack, the crack covers it
    hurtbox() { return this.state === 'signal' && this.st < (this.def.coverT || 40) ? null : super.hurtbox(); }
    takeHit(src, h) {
      if (this.exposed()) h = Object.assign({}, h, { dmg: Math.round(h.dmg * 1.6), post: (h.post || 0) * 2 });
      else if (this.state === 'signal') {   // climbing out behind the raised glass shell: cuts glance off, no flinch
        h = Object.assign({}, h, { dmg: Math.max(1, Math.round(h.dmg * 0.3)), post: (h.post || 0) * 0.4 });
        this.armorT = Math.max(this.armorT, 1);
        this.mat = 'armor';
      }
      return super.takeHit(src, h);
    }
    endAttack() {
      const a = this.atk, hit = this.connected();
      super.endAttack();
      if (!a || a.id !== 'rush') return;
      if (this.second) { this.second = false; return; }
      if (!hit) { this.fleeDir = this.wallSide(); this.fleeX = this.b.x; this.setState('flee', 'run'); }
    }
    wallSide() {     // the wall to run to: away from the knight when there is one within 14 tiles
      const room = this.world.room, b = this.b, away = -sign(this.dx()) || -this.face;
      const dist = dir => {
        const ty = Math.floor((b.y - 4) / T);
        for (let k = 1; k <= 14; k++) {
          const tx = Math.floor((b.x + dir * k * T) / T);
          if (room.solid(tx, ty)) return k;
          if (!standable(room, tx, ty + 1)) return 99;   // a drop comes first
        }
        return 99;
      };
      const da = dist(away), db = dist(-away);
      return da < 99 || db >= 99 ? away : -away;
    }
    s_flee() {
      const b = this.b, dir = this.fleeDir;
      this.face = dir;
      b.vx = approach(b.vx, dir * (this.def.fleeV || 2.3), 0.35);
      this.guardEdge();
      this.play('run', true);
      if (b.hitWall || (b.vx === 0 && this.st > 4) || Math.abs(b.x - this.fleeX) > (this.def.fleeMax || 10) * T || this.st > 150) {
        b.vx = 0; this.face = -dir; this.setState('cornered', 'idle');
      }
    }
    s_cornered() {   // backs against the wall: the next rush only goes away from it
      const b = this.b, p = this.p, a = this.def.attacks.find(x => x.id === 'rush');
      b.vx = approach(b.vx, 0, 0.3);
      this.play('idle', true);
      if (!p || p.state === 'dead' || this.st > 360) { this.setState('chase'); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      if (sign(dx) === this.face && adx >= a.range[0] && adx <= a.range[1] + 20 && Math.abs(this.dy()) < 24 &&
          this.cd <= 0 && this.canAct() && this.onScreen() && this.takeToken(a)) {
        this.second = true;
        const f = this.face;
        this.startAttack(a);
        this.face = f;
        return;
      }
      if (sign(dx) === this.face && adx < a.range[0]) {
        const fl = this.def.attacks.find(x => x.id === 'flip');
        if (fl && this.cd <= 0 && this.canAct() && this.takeToken(fl)) { this.startAttack(fl); this.second = false; return; }
      }
    }
    s_attack() {
      const a = this.atk;
      if (a && this.second && a.id === 'rush') {       // the second rush may not turn
        const f = this.face;
        super.s_attack();
        if (this.state === 'attack') this.face = f;
        return;
      }
      super.s_attack();
    }
  }
  BC.C4Scratch = C4Scratch;

  // ================================================================ B-VER-N02 반출봉 창수
  // "플레이어가3m 안이면 검역봉을 낮춘다." / "높은 발판으로 피하면 추격 대신 아래에서 찌르기 예고를 고정한다."
  class C4Spear extends C4Mob {
    alt(a) {
      const p = this.p;
      if ((a === 'idle' || a === 'walk') && p && Math.abs(p.b.x - this.b.x) < (this.def.lowR || 77) && Math.abs(p.b.y - this.b.y) < 60) return a + '_low';
      return null;
    }
    s_chase() {
      const p = this.p, b = this.b;
      if (p && p.state !== 'dead' && this.aggro && b.ground) {
        const dy = p.b.y - b.y, adx = Math.abs(this.dx());
        if (p.b.ground && dy < -36 && adx < 130 && this.canAct()) { this.setState('brace', 'aimup'); return; }
      }
      super.s_chase();
      if (this.state === 'chase' && this.anim && this.anim.indexOf('idle') === 0) this.play('idle', true);
    }
    s_brace() {      // holds the up-thrust telegraph under the knight's platform
      const b = this.b, p = this.p;
      if (!p || p.state === 'dead') { this.setState('chase'); return; }
      const dx = this.dx(), dy = p.b.y - b.y;
      this.face = sign(dx) || this.face;
      this.play('aimup', true);
      if ((p.b.ground && dy > -20) || Math.abs(dx) > 190 || this.st > 900) { this.setState('chase'); return; }
      const want = Math.abs(dx) > 22 ? sign(dx) * 0.55 : 0;
      b.vx = approach(b.vx, want, 0.08);
      this.guardEdge();
      const a = this.def.attacks.find(x => x.id === 'upthrust');
      // the held thrust goes when the knight drops or jumps into the column over the fork, or stands right
      // above it on a plank for a while (no camping over his head)
      const camp = p.b.ground && p.b.onPlat && Math.abs(dx) < 26 && dy > -84 && dy < -30;
      this.campT = camp ? (this.campT || 0) + 1 : 0;
      const over = (!p.b.ground && Math.abs(dx) < 42 && dy > -104 && dy < -4) || this.campT > (this.def.campT || 50);
      if (a && this.cd <= 0 && this.st > 30 && over && this.onScreen() && this.takeToken(a)) {
        this.campT = 0;
        this.startAttack(a);
      }
    }
  }
  BC.C4Spear = C4Spear;

  // ================================================================ entities
  // the bell echo: a ring that widens as it travels the locked line (unblockable), stops at walls
  function c4wave(world, sp, x, y) {
    return {
      world, deco: true, c4: true, b: new BC.Body(x, y, 8, 8), face: sign(sp.vx) || 1, sheet: 'fx_c4', anim: 'wave', animT: 0, depth: 11,
      vx: sp.vx || 0, vy: sp.vy || 0, t: 0, life: sp.life || 15, dmg: sp.dmg || 26, owner: sp.owner, hitSet: new Set(),
      get x() { return this.b.x; },
      tick() {
        this.t++; this.animT++;
        const b = this.b;
        b.x += this.vx; b.y += this.vy;
        const r = 6 + this.t * 0.85;
        if (world.room.solidPx(b.x, b.y)) this.t = this.life;
        else world.enemyAttack(this, { dmg: this.dmg, grade: 'unblockable', knock: 2.6, id: 'echo' }, [b.x - r, b.y - r, r * 2, r * 2], { world: true });
        if (this.t >= this.life) { this.dead = true; this.remove = true; }
      },
    };
  }
  // the mirror crack a scratcher climbed out of (decal, stays)
  function c4crack(world, sp, x, y) {
    return { world, deco: true, c4: true, b: new BC.Body(x, y, 8, 8), face: sp.face || 1, sheet: 'fx_c4', anim: sp.anim || 'crack', animT: 0, depth: 5.5, tick() { this.animT++; } };
  }
  // the grave-marker rack lying where the robber dropped it
  function c4rack(world, sp, x, y) {
    return { world, deco: true, c4: true, b: new BC.Body(x, y, 20, 16), face: sp.face || 1, sheet: sp.sheet || 'mob_graverobber', anim: 'rack', animT: 0, depth: 9, tick() { this.animT++; } };
  }
  // lantern light burst (fx)
  function c4flash(world, sp, x, y) {
    return {
      world, deco: true, c4: true, b: new BC.Body(x, y, 8, 8), face: sp.face || 1, sheet: 'fx_c4', anim: sp.small ? 'flash_small' : 'flash', animT: 0, depth: 11, t: 0, alpha: 1,
      tick() { this.t++; this.animT++; this.alpha = Math.max(0, 1 - this.t / 18); if (this.t > 16) { this.dead = true; this.remove = true; } },
    };
  }
  Object.assign(BC.ENT, { c4wave, c4crack, c4rack, c4flash });
})(typeof window !== 'undefined' ? window : globalThis);
