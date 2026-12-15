/* Chapter 6 (E-SALT, 소금바람의 잔세: lime-white salt, broken irrigation, the old wheat fields) enemy
   behaviour. Definitions (numbers, attacks) live in js/data/enemies_c6.js; the art in js/data/anim_mobs_c6.js.
   Weak monsters keep only wants and repeated habits. Every attack starts only with its maker inside the camera
   (1 m margin; BC.C4Mob).

   BC.C6Rat      E-SALT-N01 소금턱 쥐      comes out of a floor crack with a crystal chime (spec state: 'lurk');
                                           after two bites it stops to wipe its salt jaw, then runs back to its
                                           food pile (spec.pile, tile x; default: where it was set) and eats
                                           there with its back turned; from 3 m a low rolling ball (jump it)
   BC.C6Porter   E-SALT-N02 짐틀 멜꾼      takes a knight who comes close for cargo: the grab (unblockable); a
                                           dodged grab is followed at once by the empty frame slammed down in
                                           front (heavy) and his arm stays caught in it (1.2 s: the strap down
                                           his spine is open - posture x2, damage x1.3)
   BC.C6Mourner  E-SALT-N03 뒤집힌 망부    bound to a fixed tide of 7 one-second beats shared by every mourner:
                                           4 rising beats (ripples at his feet) - only the net (a ring follows the
                                           knight and locks before the cast; inside: unblockable, hauled 1 m toward
                                           him); 3 dry beats - only the harpoon thrust. A net in the boards is
                                           hauled back (hands busy) unless a sword cuts it - then he has no net
                                           and the rising beats are quiet
   BC.C6Piper    E-SALT-N04 유리부리 도요  hovers by the knight; the low glide (1 m over the floor, ~5 m) ends on
                                           the floor with the legs folded for 1 s (the sure counter); on the floor
                                           it walks and pecks three times only after 3 s there; a knight who jumps
                                           is not chased - it marks where he will land and goes there; then it
                                           takes off again
   BC.C6Saltbow  E-SALT-N05 염창 석궁잔류  calls the others when it first sees the knight (rats come out of their
                                           cracks); shoots only within 6.5 m on the same height with a clear line
                                           (pale aim line, locks 14 ticks before the release); after each shot it
                                           shakes the salt out for 1.2 s without turning, then reloads; the bow
                                           smashed down on a knight who comes close (heavy)
   BC.ENT.c6net  the mourner's net: fly -> floor (hits on landing) -> hauled in | cut by any sword. */
'use strict';
(function (root) {
  const BC = root.BC;
  const Base = BC.C4Mob || BC.Mob;
  if (!Base) return;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const C6 = BC.C6 = BC.C6 || {};

  function kill(e) { if (e) { e.dead = true; e.remove = true; } }
  // did the knight take a hit or parry since mark()? (dodges and plain misses count as misses)
  function mark(e) { const p = e.p; return p ? [p.stats.hits, p.stats.parries] : null; }
  function missed(e, m) { const p = e.p; return !!(m && p && p.stats.hits === m[0] && p.stats.parries === m[1]); }
  function snd(e, id, opt, dy) { e.world.event('sound', { id, x: e.b.x, y: e.b.y - (dy != null ? dy : e.b.h / 2), opt }); }
  function deco(w, anim, x, y, depth, face) {
    const d = w.spawn({ t: 'deco', sheet: 'fx_c6', anim, depth: depth != null ? depth : 5 }, x, y);
    if (d && face) d.face = face;
    return d;
  }
  C6.kill = kill; C6.snd = snd; C6.deco = deco;

  // ================================================================ E-SALT-N01 소금턱 쥐
  // "틈에서 결정 소리를 내고 나온다." / "연속 물기 뒤 먹이 더미로 돌아가 잠시 등을 보인다."
  // Weakness: "두 번 물고 나면 결정턱을 닦느라 정지한다."
  class C6Rat extends Base {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.bites = 0;
      this.pileX = spec.pile != null ? spec.pile * T + T / 2 : x;
      this.placed = false;
    }
    placeDecos() {
      const w = this.world, b = this.b;
      const near = (anim, x) => w.ents.some(e => e.deco && e.sheet === 'fx_c6' && e.anim === anim && Math.abs(e.b.x - x) < 10);
      if (this.state === 'lurk' && !near('crack', b.x)) deco(w, 'crack', b.x, b.y, 5);
      if (this.def.pile !== false && !near('pile', this.pileX)) deco(w, 'pile', this.pileX, BC.groundY(w, this.pileX, b.y - 8), 5);
    }
    tick() {
      if (!this.placed) { this.placed = true; this.placeDecos(); }
      super.tick();
    }
    s_signal() {     // out of the crack: two crystal chimes, the white jaw first
      const b = this.b;
      b.vx = 0;
      this.alpha = Math.min(1, this.st / 24);
      if (this.st === 2 || this.st === 16) snd(this, 'bell_small', { vol: 0.32, rate: this.st === 2 ? 2.3 : 2.0 }, 4);
      if (this.st === 2) this.world.event('land', { x: b.x, y: b.y, v: 2.4, dust: true });
      if (this.st === 18) this.notice();
      if (this.st >= (this.def.signalT || 40)) { this.alpha = 1; this.aggro = true; this.cd = 12; this.setState('chase'); }
    }
    endAttack() {
      const id = this.atk && this.atk.id;
      super.endAttack();
      if (this.state === 'dead') return;
      if (id === 'roll') this.bites = 0;
      if (id === 'bite' && ++this.bites >= 2) { this.bites = 0; this.setState('wipe', 'wipe'); }
    }
    s_wipe() {       // the jaw wiped clean: it stands still, open
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 8 || this.st === 26) snd(this, 'bell_small', { vol: 0.16, rate: 2.7 }, 4);
      if (this.st >= (this.def.wipeT || 42)) {
        const far = Math.abs(this.pileX - this.b.x) > (this.def.pileR || 220);
        if (far || Math.abs(this.pileX - this.b.x) < 8) this.eat();
        else this.setState('topile', 'run');
      }
    }
    s_topile() {     // back to the food pile at a run
      const b = this.b, d = this.pileX - b.x;
      if (Math.abs(d) <= 6 || this.st > 150 || (this.st > 8 && Math.abs(b.vx) < 0.05)) { b.vx = 0; this.eat(); return; }
      this.face = sign(d) || this.face;
      b.vx = approach(b.vx, sign(d) * (this.def.speed || 2), 0.3);
      this.guardEdge();
      this.play('run', true);
    }
    eat() {          // its back to the knight while it eats
      this.face = this.p ? -(sign(this.dx()) || this.face) : this.face;
      this.setState('eat', 'eat');
    }
    s_eat() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st % 14 === 5) snd(this, 'bell_small', { vol: 0.1, rate: 2.9 }, 4);
      if (this.st >= (this.def.eatT || 54)) { this.cd = Math.max(this.cd, 10); this.setState('chase'); }
    }
    onRoad() {       // the roll needs the knight on the same floor and a floor all the way
      const p = this.p, b = this.b;
      if (!p || !p.b.ground || Math.abs(p.b.y - b.y) > 4) return false;
      const dir = sign(p.b.x - b.x) || this.face;
      for (let x = b.x; Math.abs(x - b.x) < Math.abs(p.b.x - b.x); x += dir * 8) if (!this.groundAhead(x)) return false;
      return true;
    }
  }
  BC.C6Rat = C6Rat;

  // ================================================================ E-SALT-N02 짐틀 멜꾼
  // "다가온 상대를 짐으로 오인해 들어올리려 한다." / "잡기를 피하면 빈 짐틀을 앞에 내려치고 팔이 끼인다."
  // Weakness: "짐틀을 내려놓은 뒤 등줄기의 짐끈이 노출된다."
  class C6Porter extends Base {
    startAttack(a) { super.startAttack(a); this.m0 = mark(this); }
    endAttack() {
      const id = this.atk && this.atk.id, m = this.m0;
      super.endAttack();
      if (this.state === 'dead') return;
      if (id === 'grab' && missed(this, m)) {   // the cargo got away: the empty frame comes down in front at once
        const s = this.def.attacks.find(a => a.id === 'slam');
        if (s) {
          this.cd = 0; this.startAttack(s);
          const skip = this.def.chainSkip || 15;     // he is already halfway into it
          this.st = skip; this.animT = skip;
          return;
        }
      }
      if (id === 'slam') {
        this.setState('stuck', 'stuck');
        this.world.event('land', { x: this.b.x + this.face * 34, y: this.b.y, v: 5, dust: true });
        snd(this, 'hit_armor', { vol: 0.6, rate: 0.6 });
      }
    }
    s_stuck() {      // the arm caught in the frame on the floor: the strap down his spine is open
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.play('stuck', true);
      if (this.st % 24 === 12) snd(this, 'chain_rattle', { vol: 0.35, rate: 0.8 });
      if (this.st >= (this.def.stuckT || 72)) this.setState('shoulder', 'shoulder');
    }
    s_shoulder() {
      this.b.vx = 0;
      if (this.st >= BC.mobAnimTotal(this.sheet, 'shoulder', 28)) { this.cd = Math.max(this.cd, 16); this.setState('chase'); }
    }
    postureDmg(n, src) { return super.postureDmg(this.state === 'stuck' ? n * 2 : n, src); }
    takeHit(src, h) {
      if (this.state === 'stuck') {     // he takes the cuts without letting go
        h = Object.assign({}, h, { dmg: Math.round(h.dmg * (this.def.stuckDmg || 1.3)) });
        this.armorT = Math.max(this.armorT, 1);
      }
      return super.takeHit(src, h);
    }
  }
  BC.C6Porter = C6Porter;

  // ================================================================ E-SALT-N03 뒤집힌 망부
  // "상승수의4박 동안만 그물 당김을 쓰고 마른3박엔 찌른다." / "물기둥에서 내려오면 추격을 멈추어 발 디딜 곳을 찾는다."
  // Weakness: "고정된 조수 박자에 묶여 있어 공격 순서를 미리 읽을 수 있다."
  const BEAT = 60, TIDE = 7, WET = 4;
  C6.tideBeat = w => Math.floor(w.tick / BEAT) % TIDE;
  class C6Mourner extends Base {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.net = null; this.ring = null; this.noNet = false; this.ripple = null; this.airT = 0;
    }
    beat() { return C6.tideBeat(this.world); }
    wet() { return this.beat() < WET; }
    wetLeft() { const m = this.world.tick % (BEAT * TIDE); return m < WET * BEAT ? WET * BEAT - m : 0; }
    dryLeft() { const m = this.world.tick % (BEAT * TIDE); return m >= WET * BEAT ? BEAT * TIDE - m : 0; }
    canCast() { return !this.noNet && !this.net; }
    keepDist() { return this.wet() && this.canCast() ? (this.def.keepNet || 104) : this.wet() ? (this.def.keepQuiet || 90) : (this.def.keepSpear || 46); }
    alt(a) { return this.noNet || this.net ? ({ idle: 'idle2', walk: 'walk2', hurt: 'hurt2' })[a] || null : null; }
    tick() {
      this.tideTick();
      super.tick();
      // "물기둥에서 내려오면 추격을 멈추어 발 디딜 곳을 찾는다": after a fall he stops to find his footing
      const b = this.b;
      if (!b.ground) this.airT++;
      else {
        if (this.airT > 14 && this.state === 'chase') this.setState('footing', 'idle');
        this.airT = 0;
      }
    }
    tideTick() {     // the ripples at his feet while the water rises
      const w = this.world, alive = this.state !== 'dead' && this.aggro;
      const wet = alive && this.wet();
      if (wet && (!this.ripple || this.ripple.dead)) this.ripple = deco(w, 'ripple', this.b.x, this.b.y, 5);
      if (!wet && this.ripple) { kill(this.ripple); this.ripple = null; }
      if (this.ripple) { this.ripple.b.x = this.b.x; this.ripple.b.y = this.b.y; }
      if (alive && w.tick % BEAT === 0 && this.onScreen()) {
        const bt = this.beat();
        if (bt === 0) snd(this, 'water_splash', { vol: 0.35, rate: 1.2 }, 2);
        else if (bt < WET) snd(this, 'step_water', { vol: 0.3, rate: 0.9 }, 2);
      }
    }
    s_footing() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= (this.def.footingT || 40)) this.setState('chase');
    }
    s_chase() {
      const net = this.net;
      if (net && net.dead) this.net = null;
      else if (net && net.state === 'floor') { this.setState('haul', 'haul'); return; }   // haul it back first
      super.s_chase();
    }
    // 역류 투망: the ring follows the knight through the swing and locks 10 ticks before the cast
    castTick(t, a) {
      const w = this.world, p = this.p, b = this.b;
      const rel = a.acts[0][0], lock = rel - 10, flight = this.def.netFlight || 22;
      const L = w.lock, lo = (L ? L.x0 : 0) + 14, hi = (L ? L.x1 : w.room.pw) - 14;
      if (t === 10 && p && !this.ring) {
        const rx = clamp(p.b.x, lo, hi);
        this.ring = w.spawn({ t: 'marker', w: 52, life: rel + flight - 10 }, rx, BC.groundY(w, rx, p.b.y - 4));
      }
      const ring = this.ring;
      if (ring && p && t < lock) {
        ring.b.x = clamp(p.b.x, lo, hi);
        ring.b.y = BC.groundY(w, ring.b.x, p.b.y - 4);
      }
      if (t === rel && ring) {
        const sx = b.x + this.face * 6, sy = b.y - 50;
        this.net = w.spawn({ t: 'c6net', owner: this, tx: ring.b.x, ty: ring.b.y, flight, dmg: this.atkPow * (a.dmg || 28), pull: this.def.pullV || 3.0 }, sx, sy);
        w.event('sound', { id: 'net_throw', x: sx, y: sy });
        this.ring = null;   // it dies on its own as the net lands
      }
    }
    dropRing() { kill(this.ring); this.ring = null; }
    s_haul() {       // hand over hand on the line: no attacks
      const net = this.net, n = this.def.haulT || 90;
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (!net || net.dead || net.state === 'cut') { this.net = null; this.setState('chase'); return; }
      if (net.state !== 'floor') return;
      const left = Math.max(1, n - this.st);
      net.b.x += (this.b.x + this.face * 10 - net.b.x) / left;
      this.face = sign(net.b.x - this.b.x) || this.face;
      if (this.st % 30 === 1) snd(this, 'chain_rattle', { vol: 0.4, rate: 1.1 });
      if (this.st >= n) { net.retire(); this.net = null; this.cd = Math.max(this.cd, 16); this.setState('chase'); }
    }
    netCut(net) {    // a sword cut the net in the boards: no more casts
      if (this.net !== net) return;
      this.noNet = true; this.net = null;
      if (this.state === 'haul') { this.cd = Math.max(this.cd, 24); this.setState('chase'); }
      this.play(this.anim === 'walk' || this.anim === 'walk2' ? 'walk' : 'idle', true);
    }
    takeHit(src, h) { const r = super.takeHit(src, h); if (this.state !== 'attack') this.dropRing(); return r; }
    postureDmg(n, src) { const r = super.postureDmg(n, src); if (r) this.dropRing(); return r; }
    endAttack() { this.dropRing(); super.endAttack(); }
    die(src) { this.dropRing(); kill(this.ripple); this.ripple = null; super.die(src); }
  }
  BC.C6Mourner = C6Mourner;

  // the net: {owner, tx, ty (the ring), flight, dmg, pull}. Its look is one fx_c6 deco at a time.
  function c6net(world, sp, x, y) {
    const owner = sp.owner, flight = sp.flight || 22, g = 0.35;
    const ay = y + 12;
    const vx = (sp.tx - x) / flight;
    const vy = (sp.ty - ay - g * flight * (flight + 1) / 2) / flight;
    const n = {
      world, c6net: true, hidden: true, b: new BC.Body(x, ay, 52, 8), face: sign(vx) || 1, state: 'fly', t: 0, vx, vy, g,
      owner, vis: null, landT: 0, dieT: 0, hitSet: new Set(),
      get x() { return this.b.x; },
      show(anim, depth) {
        kill(this.vis);
        this.vis = deco(world, anim, this.b.x, this.b.y, depth);
        if (this.vis) this.vis.face = this.face;
      },
      tick() {
        this.t++;
        const b = this.b;
        if (this.state === 'fly') {
          this.vy += this.g; b.x += this.vx; b.y += this.vy;
          if (this.t >= flight) this.land();
        } else if (this.state === 'floor') {
          if (this.vis && this.vis.anim === 'net_land' && this.t - this.landT >= 14) this.show('net_floor', 6);
          if ((!owner || owner.state === 'dead' || owner.dead) && this.t - this.landT > 240) this.retire();
        } else if (this.state === 'cut') {
          if (--this.dieT <= 0) this.retire();
        }
        if (this.vis) { this.vis.b.x = b.x; this.vis.b.y = b.y; this.vis.face = this.face; }
      },
      land() {
        const b = this.b, p = world.player;
        b.x = sp.tx; b.y = sp.ty;
        this.state = 'floor'; this.landT = this.t;
        world.event('land', { x: b.x, y: b.y, v: 2.6, dust: true });
        world.event('sound', { id: 'water_splash', x: b.x, y: b.y - 4, opt: { vol: 0.45, rate: 1.3 } });
        // the 2 m circle: unblockable; the knight caught in it is hauled 1 m toward the mourner
        const out = world.enemyAttack(this, { dmg: sp.dmg || 28, grade: 'unblockable', knock: 1.2, id: 'net' }, [b.x - 26, b.y - 44, 52, 46], { world: true });
        if (out === 'hit' && p && owner && owner.state !== 'dead') p.b.vx = sign(owner.b.x - p.b.x) * (sp.pull || 3.0);
        this.show('net_land', 6);
      },
      // any sword cuts it while it lies in the boards (world.playerAttack's mechanism hook)
      strikeBox() { return this.state === 'floor' ? [this.b.x - 26, this.b.y - 44, 52, 46] : null; },
      struck() { this.cut(); },
      cut() {
        if (this.state !== 'floor') return;
        this.state = 'cut'; this.dieT = 16;
        kill(this.vis); this.vis = null;
        world.event('break', { x: this.b.x, y: this.b.y - 6, small: true });
        world.event('sound', { id: 'whoosh_big', x: this.b.x, y: this.b.y - 8, opt: { vol: 0.55, rate: 1.3 } });
        if (owner && owner.netCut) owner.netCut(this);
      },
      retire() { kill(this.vis); this.vis = null; kill(this); },
    };
    n.show('net_fly', 11);
    return n;
  }
  BC.ENT.c6net = c6net;

  // ================================================================ E-SALT-N04 유리부리 도요
  // "바닥에3초 머물렀을 때만 부리 연타를 한다." / "플레이어가 뛰면 바로 쫓지 않고 착지 예상점을 예고한다."
  // Weakness: "활강 후 다리를 접었다 펴는1초가 확정 반격 시간."
  // def.fly is set (no gravity from the base); the bird falls by itself whenever it is on its legs.
  const ON_LEGS = { fold: 1, ground: 1, stagger: 1, dead: 1 };
  class C6Piper extends Base {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.legs = !!spec.legs;          // starts on the floor (else on the wing)
      this.groundT = 0; this.side = 0; this.ph = this.rng() * 6.28;
      this.homeY = y - (this.legs ? 0 : 0);
      this.goal = null; this.markD = null; this.pg = true;
      if (!this.legs) this.b.ground = false;
    }
    onLegs() { return this.legs || ON_LEGS[this.state]; }
    alt(a) { return a === 'hurt' && !this.onLegs() ? 'hurt_air' : null; }
    fall() {
      const b = this.b;
      if (!b.ground || b.vy < 0) b.vy = Math.min(b.vy + 0.34, 7);
    }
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
      const p = this.p, b = this.b, room = this.world.room, hv = this.def.hover || [70, -58];
      const rel = b.x - p.b.x;
      let side = this.side || sign(rel) || 1;
      if (sign(rel) && sign(rel) !== side && Math.abs(rel) > 28) side = sign(rel);
      this.side = side;
      let tx = p.b.x + side * hv[0], ty = p.b.y + hv[1] + Math.sin(this.world.tick * 0.05 + this.ph) * 4;
      const L = this.world.lock;
      tx = clamp(tx, (L ? L.x0 : 0) + b.w, (L ? L.x1 : room.pw) - b.w);
      ty = clamp(ty, b.h + 10, room.ph - 6);
      for (let k = 0; k < 8 && this.blocked(tx, ty); k++) ty += 8;
      if (this.blocked(tx, ty)) { tx = p.b.x - side * hv[0]; this.side = -side; }
      return [tx, ty];
    }
    tick() {
      const b = this.b;
      if (this.onLegs()) this.fall();
      else b.dropT = Math.max(b.dropT || 0, 2);     // on the wing it passes through planks
      const p = this.p;
      if (p) { this.jumped = this.pg && !p.b.ground && p.b.vy < -2; this.pg = p.b.ground; }
      super.tick();
    }
    // ---- on the wing
    s_idle() {
      const b = this.b;
      if (this.legs) { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); }
      else { this.steer(this.home, this.homeY + Math.sin(this.world.tick * 0.04 + this.ph) * 3, 0.6, 0.06); this.play('fly', true); }
      if (this.aggro || this.canSee()) { this.aggro = true; this.notice(); this.setState(this.legs ? 'ground' : 'chase'); }
    }
    s_chase() {
      const p = this.p, b = this.b;
      if (this.legs) { this.setState('ground'); return; }
      if (!p || p.state === 'dead') { this.steer(b.x, b.y, 0.5, 0.1); this.play('fly', true); return; }
      const [tx, ty] = this.hoverPoint();
      this.steer(tx, ty, this.def.speed || 1.5, this.def.acc || 0.1);
      this.face = sign(this.dx()) || this.face;
      this.play('fly', true);
      if (this.cd <= 0) this.tryGlide();
      if (this.state === 'chase' && !this.canSee() && Math.abs(this.dx()) > (this.def.sight || 170) * 1.6) { this.aggro = false; this.noticed = false; this.setState('idle'); }
    }
    tryGlide() {
      const p = this.p, b = this.b;
      if (!p || p.state === 'dead' || !this.canAct() || !this.onScreen() || !p.b.ground) return false;
      const a = this.def.attacks.find(x => x.id === 'glide');
      const adx = Math.abs(p.b.x - b.x);
      if (!a || adx < a.range[0] || adx > a.range[1] || this.cds.glide > 0) return false;
      if (p.b.y - b.y < 24 || BC.phys.raySolid(this.world.room, b.x, b.y - b.h / 2, p.b.x, p.b.y - 20)) return false;
      if (!this.takeToken(a)) { this.cd = Math.max(this.cd, 8); return false; }
      this.startAttack(a);
      return true;
    }
    // 낮은 활강: wings spread, the beak at the floor; then down to 1 m over the floor and level along it
    s_attack() {
      const a = this.atk;
      if (!a) { this.setState(this.legs ? 'ground' : 'chase'); return; }
      if (a.id !== 'glide') { this.b.vx = approach(this.b.vx, 0, 0.3); super.s_attack(); return; }
      const b = this.b, p = this.p, t = this.st - 1, w0 = a.acts[0][0], w = this.world;
      if (t === a.tele) {
        this.tele = 16; this.teleGrade = a.grade || 'normal';
        w.event('tele', { who: this, grade: this.teleGrade, x: b.x + this.face * 4, y: b.y - b.h - 2 });
      }
      if (this.tele > 0) this.tele--;
      if (t < w0) {
        if (t <= w0 - 16 && p) {      // tracks the knight until the line locks
          this.face = sign(p.b.x - b.x) || this.face;
          this.gy = p.b.ground ? p.b.y : BC.groundY(w, p.b.x, p.b.y - 4);
        }
        b.vx = approach(b.vx, -this.face * 0.3, 0.06);
        b.vy = approach(b.vy, t < w0 - 16 ? -0.3 : 0, 0.06);
        if (t === w0 - 16) snd(this, 'swing_rapier', { vol: 0.45, rate: 1.8 });
      } else {
        if (t === w0) {
          this.gliding = true; this.gt = 0;
          b.vx = this.face * (this.def.glideV || 4.4);
          w.event('eslash', { who: this, grade: a.grade || 'normal', x: b.x, y: b.y - b.h / 2, id: a.id });
        }
        if (this.gliding) {
          this.gt++;
          const gy = this.gy != null ? this.gy : b.y;
          b.vy = clamp((gy - b.y) * 0.25, -3, 4.2);
          if (Math.abs(gy - b.y) < 1) { b.y = gy; b.vy = 0; }
          if (this.gt > (this.def.glideT || 26)) b.vx = approach(b.vx, 0, 0.25);
          if (Math.abs(b.vx) >= 2) w.enemyAttack(this, this.atkObj(a, 0), a.box);
          if (b.hitWall || Math.abs(b.vx) < 0.4) this.land();
          return;
        }
      }
      if (t + 1 >= a.total) this.land();
    }
    land() {         // on the floor, the legs folded under it: the sure counter
      const b = this.b;
      this.gliding = false; this.atk = null; this.armor = false; this.tele = 0;
      this.cd = Math.max(this.cd, 20); this.cds.glide = this.def.glideCd || 90;
      this.legs = true; this.groundT = 0;
      b.vy = Math.max(b.vy, 0.5);
      this.world.event('land', { x: b.x, y: b.y, v: 2.6, dust: true });
      this.setState('fold', 'fold');
    }
    s_fold() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st >= (this.def.foldT || 60)) this.setState('ground');
    }
    // ---- on its legs
    landingX() {     // where a jumping knight will come down (his current run carried along)
      const p = this.p, floor = this.b.y;
      let x = p.b.x, y = p.b.y, vy = p.b.vy;
      for (let i = 0; i < 90; i++) { vy = Math.min(vy + (vy < 0 ? 0.3 : 0.36), 7.2); x += p.b.vx; y += vy; if (vy > 0 && y >= floor) break; }
      const L = this.world.lock;
      return clamp(x, (L ? L.x0 : 0) + 12, (L ? L.x1 : this.world.room.pw) - 12);
    }
    s_ground() {
      const b = this.b, p = this.p, def = this.def;
      this.legs = true; this.groundT++;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      // the knight jumped: no chase - the landing point is marked and it walks there
      if (this.jumped && b.ground) {
        const lx = this.landingX();
        this.goal = lx;
        kill(this.markD);
        this.markD = deco(this.world, 'mark', lx, BC.groundY(this.world, lx, b.y - 8), 6);
        this.markT = 0;
        snd(this, 'step_stone', { vol: 0.5, rate: 1.7 }, 2);
        this.world.event('tap', { x: lx, y: b.y });
      }
      if (this.markD) { if (++this.markT > 75) { kill(this.markD); this.markD = null; this.goal = null; } }
      const tx = this.goal != null ? this.goal : p.b.x;
      const d = tx - b.x, adx = Math.abs(this.dx());
      this.face = sign(this.goal != null ? d : this.dx()) || this.face;
      // three pecks: only after 3 s on the floor
      if (this.cd <= 0 && this.canAct() && this.groundT >= (def.peckAfter || 180) && p.b.ground && adx <= 34 && Math.abs(this.dy()) < 20) {
        const a = def.attacks.find(x => x.id === 'peck');
        if (a && this.takeToken(a)) { this.goal = null; kill(this.markD); this.markD = null; this.startAttack(a); return; }
      }
      const want = this.goal != null ? 2 : (def.keep || 26);
      const ad = Math.abs(d);
      let mv = ad > want + 4 ? sign(d) : 0;
      if (mv && !this.groundAhead(b.x + mv * (b.w / 2 + 4))) mv = 0;
      b.vx = approach(b.vx, mv * (def.walk || 0.9), 0.2);
      this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
      if (this.goal != null && ad <= 4 && p.b.ground) this.goal = null;
      if (this.groundT >= (def.groundMax || 330) || (adx > 170 && this.groundT > 40)) this.takeOff();
    }
    takeOff() {
      kill(this.markD); this.markD = null; this.goal = null;
      this.legs = false; this.groundT = 0;
      this.setState('takeoff', 'takeoff');
    }
    s_takeoff() {
      const b = this.b;
      b.ground = false;
      b.vx = approach(b.vx, -this.face * 0.4, 0.1);
      b.vy = approach(b.vy, -2.2, 0.4);
      if (this.st === 2) snd(this, 'whoosh_big', { vol: 0.3, rate: 1.6 });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'takeoff', 18)) { this.cd = Math.max(this.cd, 30); this.setState('chase'); }
    }
    endAttack() {
      const id = this.atk && this.atk.id;
      super.endAttack();
      if (this.state === 'dead') return;
      if (id === 'peck') this.takeOff();
      else if (this.state === 'chase' && this.legs) this.setState('ground');
    }
    s_hurt() {
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.25);
      if (!this.onLegs()) b.vy = approach(b.vy, 0, 0.25);
      if (this.st >= (this.hurtT || 14)) this.setState(this.legs ? 'ground' : this.aggro ? 'chase' : 'idle');
    }
    s_stagger() {    // posture broken: down on the floor, flapping
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st >= this.staggerT) {
        this.broken = 0;
        if (this.post >= this.postMax) this.post = this.postMax * 0.3;
        this.legs = true; this.groundT = Math.max(this.groundT, 60);
        this.cd = Math.max(this.cd, 20);
        this.setState('ground');
      }
    }
    die(src) { kill(this.markD); this.markD = null; super.die(src); }
  }
  BC.C6Piper = C6Piper;

  // ================================================================ E-SALT-N05 염창 석궁잔류
  // "6.5m 안에서 상대와 같은 높이일 때만 발사한다." / "발사 뒤 소금을 털어낼 때는 플레이어 쪽으로 돌지 못한다."
  // Weakness: "사격 후 어깨를 고정한 채1.2초 결정가루를 턴다." Also the region's signaller: it calls the others.
  class C6Saltbow extends Base {
    s_idle() {
      super.s_idle();
      if (this.state === 'chase' && !this.called) { this.called = true; this.setState('call', 'signal'); }
    }
    s_call() {       // the bow raised over the head, the crystal wrist rattled: the others come
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.face = sign(this.dx()) || this.face;
      if (this.st === 16) {
        snd(this, 'crossbow_reload', { vol: 0.8, rate: 0.75 }, 50);
        snd(this, 'bell_small', { vol: 0.4, rate: 1.7 }, 50);
        this.rally();
      }
      if (this.st >= BC.mobAnimTotal(this.sheet, 'signal', 60)) { this.cd = Math.max(this.cd, 20); this.setState('chase'); }
    }
    rally() {
      const R = this.def.rallyR || 300;
      for (const e of this.world.ents) {
        if (e === this || !e.enemy || e.dead || e.state === 'dead' || e.boss || e.state === 'dormant') continue;
        if (Math.abs(e.b.x - this.b.x) > R || Math.abs(e.b.y - this.b.y) > 120) continue;
        e.aggro = true;
        if (e.state === 'lurk') { e.face = sign(this.p.b.x - e.b.x) || e.face; e.setState('signal', e.def.anims && e.def.anims.emerge || 'idle'); }
        else if (e.state === 'idle' || e.state === 'patrol') { e.setState('chase'); if (e.notice) e.notice(true); }
      }
    }
    muzzle(a) {
      const mz = (a && a.muzzle) || [29, -37];
      return [this.b.x + this.face * mz[0], this.b.y + mz[1]];
    }
    lineClear(mx, my) {   // the knight in front, within 6.5 m, on the same height, nothing between
      const p = this.p, b = this.b;
      if (!p || p.state === 'dead') return false;
      if (sign(p.b.x - b.x) !== this.face || Math.abs(p.b.x - b.x) > (this.def.aimR || 166)) return false;
      if (Math.abs(p.b.y - b.y) > (this.def.levelY || 10)) return false;
      return !BC.phys.raySolid(this.world.room, mx, my, p.b.x, my);
    }
    clearShot() {
      const p = this.p;
      if (!p) return false;
      const f = this.face;
      this.face = sign(this.dx()) || f;
      const [mx, my] = this.muzzle(BC.mobTiming(this.def, this.def.attacks.find(a => a.id === 'shot'), this.sheet));
      const ok = this.lineClear(mx, my);
      this.face = f;
      return ok;
    }
    aimTick(t, a) {  // the pale aim line, locked 14 ticks before the release; a broken line cancels the shot
      const w = this.world, p = this.p;
      const rel = a.shootAt != null ? a.shootAt : a.acts[0][0], lock = rel - 14;
      const [mx, my] = this.muzzle(a);
      if (t > 6 && t < lock && !this.lineClear(mx, my)) { this.cancelShot(); return; }
      if (t >= 10 && t < rel) {
        if (!this.aimLine || this.aimLine.dead) this.aimLine = deco(w, 'aim40', mx, my + 1, 11);
        const L = this.aimLine;
        if (L) {
          if (t < lock && p) L.anim = 'aim' + clamp(Math.round((Math.abs(p.b.x - mx) - 4) / 20) * 20, 40, 180);
          L.b.x = mx; L.b.y = my + 1; L.face = this.face;
        }
      }
      if (t === 18) snd(this, 'crossbow_reload', { vol: 0.35, rate: 1.4 }, 36);
      if (t >= rel) this.dropAim();
    }
    dropAim() { kill(this.aimLine); this.aimLine = null; }
    cancelShot() {
      this.dropAim();
      this.atk = null; this.armor = false; this.tele = 0;
      this.cd = Math.max(this.cd, 30);
      this.setState('chase', 'idle');
    }
    s_shake() {      // shoulders fixed, the crystal powder shaken out: it cannot turn
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.play('shake', true);
      if (this.st % 16 === 4) this.world.event('land', { x: this.b.x + this.face * 12, y: this.b.y, v: 1.2, dust: true });
      if (this.st >= (this.def.shakeT || 72)) this.setState('reload', 'reload');
    }
    takeHit(src, h) {
      if (this.state === 'shake') this.armorT = Math.max(this.armorT, 1);    // he keeps shaking under the cuts
      const r = super.takeHit(src, h);
      if (this.state !== 'attack') this.dropAim();
      return r;
    }
    endAttack() { this.dropAim(); super.endAttack(); }
    postureDmg(n, src) { const r = super.postureDmg(n, src); if (r) this.dropAim(); return r; }
    die(src) { this.dropAim(); super.die(src); }
  }
  BC.C6Saltbow = C6Saltbow;
})(typeof window !== 'undefined' ? window : globalThis);
