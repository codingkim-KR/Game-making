/* Chapter 5 (B-MKT, the smugglers' road) enemy behaviour: the four smugglers and the thrown net.
   Definitions (numbers, attacks) live in js/data/enemies_c5.js; the art in js/data/anim_mobs_c5.js.

   BC.C5Tagblade  짐표 칼잡이   two flat cuts within 2 m on his own height; when both cuts miss he checks his
                               ledger (0.8 s opening); when the knight backs off he falls back to his ledger
                               post (spec.ledger, tiles) and waits there instead of chasing
   BC.C5Sackhound 포대 들개     dashes only along its scent line (the floor it was set on); a dodged dash
                               leaves it casting about for the scent (posture x2, damage x1.3), and its next
                               go is only a short bite
   BC.C5Netter    밧줄 투망꾼   throws the net at 4-6 m: a ring follows the knight and locks 10 ticks before
                               the cast; a caught knight is held 1 s (no damage, attack presses tear the
                               cords) and hauled in for the knot-knife; a net in the boards takes 2 s to haul
                               back (hands busy); any sword cuts a net in the boards (then knife only)
   BC.C5Sealbow   인장 쇠뇌수   aims only on screen within 7 m with a clear line (the pale aim line locks 14
                               ticks before the release; a blocked or lost line cancels the shot); a forced
                               reload after every shot; one kick when the knight comes close, then the reload
   BC.ENT.c5net   the thrown net: fly -> wrap (round the knight) | floor -> hauled in / cut */
'use strict';
(function (root) {
  const BC = root.BC;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const Mob = BC.Mob;

  // did the knight take a hit or parry since mark()? (dodges and plain misses count as misses)
  function mark(e) { const p = e.p; return p ? [p.stats.hits, p.stats.parries] : null; }
  function missed(e, m) { const p = e.p; return !!(m && p && p.stats.hits === m[0] && p.stats.parries === m[1]); }
  function kill(ent) { if (ent) { ent.dead = true; ent.remove = true; } }

  // ================================================================ 짐표 칼잡이 (B-MKT-N01)
  class C5Tagblade extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.ledgerX = spec.ledger != null ? spec.ledger * BC.T + BC.T / 2 : x;   // his post
    }
    startAttack(a) { super.startAttack(a); this.m0 = mark(this); }
    endAttack() {
      const id = this.atk && this.atk.id, m = this.m0;
      super.endAttack();
      if (id === 'tags' && this.state !== 'dead' && missed(this, m)) {   // both cuts missed: the ledger
        this.setState('ledger', BC.mobHasAnim(this.sheet, 'ledger') ? 'ledger' : 'idle');
        this.world.event('sound', { id: 'page_turn', x: this.b.x, y: this.b.y - 24 });
      }
    }
    s_ledger() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= (this.def.ledgerT || 48)) { this.cd = Math.max(this.cd, 8); this.setState('chase'); }
    }
    s_chase() {
      const p = this.p, b = this.b, def = this.def;
      if (p && p.state !== 'dead' && this.aggro && Math.abs(this.dx()) > (def.retreatAt || 118)) {
        // the knight backed off: back to the ledger post, facing him, and wait there
        this.face = sign(this.dx()) || this.face;
        const d = this.ledgerX - b.x;
        b.vx = approach(b.vx, Math.abs(d) > 4 ? sign(d) * (def.walk || 0.75) : 0, 0.25);
        this.guardEdge();
        this.play(Math.abs(b.vx) > 0.25 ? 'walk' : 'idle', true);
        if (!this.canSee() && Math.abs(this.dx()) > (def.sight || 170) * 1.6) { this.aggro = false; this.noticed = false; this.setState('idle'); }
        return;
      }
      super.s_chase();
    }
  }
  BC.C5Tagblade = C5Tagblade;

  // ================================================================ 포대 들개 (B-MKT-N02)
  class C5Sackhound extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.lineY = y;              // the scent line: the floor it was set on
      this.biteOnly = false;
    }
    onLine() {
      const p = this.p;
      return !!(p && p.b.ground && Math.abs(p.b.y - this.lineY) < 4 && Math.abs(this.b.y - this.lineY) < 4);
    }
    startAttack(a) { super.startAttack(a); this.m0 = mark(this); }
    endAttack() {
      const id = this.atk && this.atk.id, m = this.m0;
      super.endAttack();
      if (id === 'bite') this.biteOnly = false;
      if (id === 'dash' && this.state !== 'dead' && missed(this, m)) {
        this.biteOnly = true;
        this.setState('sniff', BC.mobHasAnim(this.sheet, 'sniff') ? 'sniff' : 'idle');
      }
    }
    s_sniff() {   // lost the scent: nose in the boards, flank open
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 20) this.world.event('sound', { id: 'dog_snarl', x: this.b.x, y: this.b.y - 12, opt: { vol: 0.5 } });
      if (this.st >= (this.def.sniffT || 75)) { this.cd = Math.max(this.cd, 12); this.setState('chase'); }
    }
    postureDmg(n, src) { return super.postureDmg(this.state === 'sniff' ? n * 2 : n, src); }
    takeHit(src, h) {
      if (this.state === 'sniff') h = Object.assign({}, h, { dmg: Math.round(h.dmg * 1.3) });
      return super.takeHit(src, h);
    }
  }
  BC.C5Sackhound = C5Sackhound;

  // ================================================================ 밧줄 투망꾼 (B-MKT-N03)
  class C5Netter extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.noNet = false;      // the net was cut: knife only
      this.net = null;         // the net while it is out (flying, round the knight or in the boards)
      this.ring = null;        // the landing ring while he winds up
    }
    // without the net on his back (thrown or cut) he stands with the knife drawn
    play(a, keep) {
      if (this.noNet || this.net) { if (a === 'idle') a = 'idle2'; else if (a === 'walk') a = 'walk2'; }
      super.play(a, keep);
    }
    canThrow() { return !this.noNet && !this.net; }
    keepDist() { return this.canThrow() ? (this.def.keepNet || 118) : (this.def.keepKnife || 30); }
    holding(p) { return !!(p && this.net && p.state === 'rooted' && p.rootSrc === this.net); }
    s_chase() {
      const net = this.net;
      if (net && net.dead) this.net = null;
      else if (net && net.state === 'floor') { this.setState('haul', 'haul'); return; }   // haul it back first
      super.s_chase();
    }
    // 투망 덮기: the ring follows the knight through the swing and locks 10 ticks before the cast
    throwTick(t, a) {
      const w = this.world, p = this.p, b = this.b;
      const rel = a.acts[0][0], lock = rel - 10, flight = this.def.netFlight || 26;
      const L = w.lock, lo = (L ? L.x0 : 0) + 12, hi = (L ? L.x1 : w.room.pw) - 12;
      if (t === 12 && p && !this.ring) {
        const rx = clamp(p.b.x, lo, hi);
        this.ring = w.spawn({ t: 'marker', w: 52, life: rel + flight - 12 }, rx, BC.groundY(w, rx, p.b.y - 4));
      }
      const ring = this.ring;
      if (ring && p && t < lock) {
        ring.b.x = clamp(p.b.x, lo, hi);
        ring.b.y = BC.groundY(w, ring.b.x, p.b.y - 4);
      }
      if (t === rel && ring) {
        const sx = b.x + this.face * 8, sy = b.y - 46;
        this.net = w.spawn({ t: 'c5net', owner: this, tx: ring.b.x, ty: ring.b.y, flight, rootT: this.def.rootT || 60 }, sx, sy);
        w.event('sound', { id: 'hook_throw', x: sx, y: sy });
        this.ring = null;   // it dies on its own as the net lands
      }
    }
    dropRing() { kill(this.ring); this.ring = null; }
    // the net closed on the knight: the cast ends, he hauls the held knight in, then the knot-knife
    caught() {
      if (this.state === 'dead') return;
      this.atk = null; this.armor = false; this.tele = 0; this.hopping = false;
      this.setState('yank', 'haul');
    }
    s_yank() {
      const p = this.p, b = this.b, def = this.def;
      const held = this.holding(p);
      if (p) this.face = sign(this.dx()) || this.face;
      const adx = p ? Math.abs(this.dx()) : 0;
      if (held) {   // hand over hand: the knight is dragged toward the knife while he steps in
        const want = b.x + this.face * 26, v = def.yankV || 2.2;
        p.rootVx = clamp((want - p.b.x) * 0.08, -v, v);
        if (this.st % 12 === 1) this.world.event('sound', { id: 'chain_rattle', x: p.b.x, y: p.b.y - 20, opt: { vol: 0.5 } });
      }
      b.vx = approach(b.vx, adx > 40 ? this.face * (def.walk || 0.7) : 0, 0.2);
      this.guardEdge();
      if (!held && this.st > 4) { this.cd = Math.max(this.cd, 6); this.setState('chase'); return; }
      if (this.st >= (def.yankMin || 40) && (adx <= 40 || this.st >= (def.yankMax || 56))) {
        if (p) p.rootVx = 0;
        const k = def.attacks.find(x => x.id === 'knife');
        if (k && adx <= 52) { this.cd = 0; this.startAttack(k); }
        else { this.cd = Math.max(this.cd, 10); this.setState('chase'); }
      }
    }
    s_haul() {   // 2 s hand over hand on the line: no attacks
      const net = this.net, n = this.def.haulT || 120;
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (!net || net.dead || net.state === 'cut') { this.net = null; this.setState('chase'); return; }
      if (net.state !== 'floor') return;
      const left = Math.max(1, n - this.st);
      net.b.x += (this.b.x + this.face * 10 - net.b.x) / left;
      this.face = sign(net.b.x - this.b.x) || this.face;
      if (this.st % 40 === 1) this.world.event('sound', { id: 'chain_rattle', x: net.b.x, y: net.b.y - 4, opt: { vol: 0.45 } });
      if (this.st >= n) { net.retire(); this.net = null; this.cd = Math.max(this.cd, 20); this.setState('chase'); }
    }
    netCut(net) {   // any sword cuts the net: no more casts
      if (this.net !== net) return;
      this.noNet = true; this.net = null;
      if (this.state === 'haul') { this.cd = Math.max(this.cd, 24); this.setState('chase'); }
      this.play(this.anim === 'walk' ? 'walk' : 'idle', true);
    }
    letGo() { const p = this.p; if (this.holding(p)) p.rootVx = 0; }
    takeHit(src, h) {
      const r = super.takeHit(src, h);
      if (this.state !== 'attack') this.dropRing();
      if (this.state !== 'yank') this.letGo();
      return r;
    }
    postureDmg(n, src) { const r = super.postureDmg(n, src); if (r) { this.dropRing(); this.letGo(); } return r; }
    endAttack() { this.dropRing(); super.endAttack(); }
    die(src) { this.dropRing(); this.letGo(); super.die(src); }
  }
  BC.C5Netter = C5Netter;

  // the net: {owner, tx, ty (landing point = the ring), flight, rootT}. The logic entity is invisible; its
  // look is one fx_c5 deco at a time (the view fixes a sprite's depth when it is made, and the net goes from
  // in front of everything (round the knight) to behind the knight's feet (in the boards)).
  function c5net(world, sp, x, y) {
    const owner = sp.owner, flight = sp.flight || 26, g = 0.35;
    const ay = y + 12;   // the art's anchor sits 12 px under the flying net
    const vx = (sp.tx - x) / flight;
    const vy = (sp.ty - ay - g * flight * (flight + 1) / 2) / flight;
    const n = {
      world, c5net: true, hidden: true, b: new BC.Body(x, ay, 52, 8), face: sign(vx) || 1, state: 'fly', t: 0, vx, vy, g,
      owner, vis: null, landT: 0, lastRoot: 0, dieT: 0,
      get x() { return this.b.x; },
      show(anim, depth) {
        kill(this.vis);
        this.vis = world.spawn({ t: 'deco', sheet: 'fx_c5', anim, depth }, this.b.x, this.b.y);
        if (this.vis) this.vis.face = this.face;
      },
      tick() {
        this.t++;
        const b = this.b, p = world.player;
        if (this.state === 'fly') {
          this.vy += this.g; b.x += this.vx; b.y += this.vy;
          if (this.t >= flight) this.land();
        } else if (this.state === 'wrap') {
          b.x = p.b.x; b.y = p.b.y;
          if (p.rootT < this.lastRoot - 6) world.event('sound', { id: 'chain_rattle', x: b.x, y: b.y - 24, opt: { vol: 0.6, rate: 1.4 } });
          this.lastRoot = p.rootT;
          if (p.state !== 'rooted' || p.rootSrc !== this) this.toFloor();
        } else if (this.state === 'floor') {
          if (this.vis && this.vis.anim === 'net_land' && this.t - this.landT >= 14) this.show('net_floor', 6);
          if ((!owner || owner.state === 'dead' || owner.dead) && this.t - this.landT > 300) this.retire();
        } else if (this.state === 'cut') {
          if (--this.dieT <= 0) this.retire();
        }
        if (this.vis) { this.vis.b.x = b.x; this.vis.b.y = b.y; this.vis.face = this.face; }
      },
      land() {
        const b = this.b, p = world.player;
        b.x = sp.tx; b.y = sp.ty;
        world.event('land', { x: b.x, y: b.y, v: 2.4, dust: true });
        const hb = p && p.state !== 'dead' ? p.hurtbox() : null;
        const over = hb && BC.overlap(hb, [b.x - 26, b.y - 46, 52, 48]);
        if (over && p.root(sp.rootT || 60, this)) {
          this.state = 'wrap'; this.lastRoot = p.rootT;
          this.show('net_wrap', 13);
          world.event('sound', { id: 'chain_rattle', x: p.b.x, y: p.b.y - 20 });
          if (owner && owner.state !== 'dead' && owner.caught) owner.caught(this);
        } else {
          if (over) world.event('dodged', { x: p.b.x, y: p.b.y - 20 });
          this.toFloor();
        }
      },
      toFloor() {
        const b = this.b;
        this.state = 'floor'; this.landT = this.t;
        b.y = BC.groundY(world, b.x, b.y - 8);
        this.show('net_land', 6);
      },
      // a sword cuts it while it lies in the boards (the hook in world.playerAttack; hurtbox/takeHit is the
      // same thing for a world.js without that hook)
      // (as tall as a standing swing: a cut at the knight's waist over the net counts)
      strikeBox() { return this.state === 'floor' ? [this.b.x - 26, this.b.y - 44, 52, 46] : null; },
      struck() { this.cut(); },
      hurtbox() { return this.strikeBox(); },
      takeHit() { this.cut(); return 'hit'; },
      cut() {
        if (this.state !== 'floor') return;
        this.state = 'cut'; this.dieT = 18;
        this.show('net_cut', 9);
        world.event('break', { x: this.b.x, y: this.b.y - 6, small: true });
        world.event('sound', { id: 'whoosh_big', x: this.b.x, y: this.b.y - 8, opt: { vol: 0.6, rate: 1.3 } });
        if (owner && owner.netCut) owner.netCut(this);
      },
      retire() { kill(this.vis); this.vis = null; kill(this); },
    };
    n.show('net_fly', 11);
    return n;
  }
  BC.ENT.c5net = c5net;

  // ================================================================ 인장 쇠뇌수 (B-MKT-N04)
  class C5Sealbow extends Mob {
    muzzle(a) {
      const mz = (a && a.muzzle) || [19, -32];
      return [this.b.x + this.face * mz[0], this.b.y + mz[1]];
    }
    // a clear, level line to the knight in front of him, within his range
    lineClear(mx, my) {
      const p = this.p, b = this.b;
      if (!p || p.state === 'dead') return false;
      if (sign(p.b.x - b.x) !== this.face || Math.abs(p.b.x - b.x) > (this.def.aimR || 186)) return false;
      if (Math.abs(p.b.y - b.y) > 24) return false;
      return !BC.phys.raySolid(this.world.room, mx, my, p.b.x, my);
    }
    clearShot() {
      const p = this.p;
      if (!p) return false;
      const f = this.face;
      this.face = sign(this.dx()) || f;          // he turns to aim
      const [mx, my] = this.muzzle(BC.mobTiming(this.def, this.def.attacks.find(a => a.id === 'shot'), this.sheet));
      const ok = this.lineClear(mx, my);
      this.face = f;
      return ok;
    }
    // the aim line: a pale dotted line from the bow to the knight; it locks 14 ticks before the release
    aimTick(t, a) {
      const w = this.world, p = this.p;
      const rel = a.shootAt != null ? a.shootAt : a.acts[0][0], lock = rel - 14;
      const [mx, my] = this.muzzle(a);
      if (t > 6 && t < lock && !this.lineClear(mx, my)) { this.cancelShot(); return; }
      if (t >= 10 && t < rel) {
        if (!this.aimLine || this.aimLine.dead) this.aimLine = w.spawn({ t: 'deco', sheet: 'fx_c5', anim: 'aim40', depth: 11 }, mx, my + 1);
        const L = this.aimLine;
        if (t < lock && p) L.anim = 'aim' + clamp(Math.round((Math.abs(p.b.x - mx) - 4) / 20) * 20, 40, 200);
        L.b.x = mx; L.b.y = my + 1; L.face = this.face;
      }
      if (t >= rel) this.dropAim();
    }
    dropAim() { kill(this.aimLine); this.aimLine = null; }
    cancelShot() {
      this.dropAim();
      this.atk = null; this.armor = false; this.tele = 0;
      this.cd = Math.max(this.cd, 30);
      this.setState('chase', 'idle');
    }
    endAttack() { this.dropAim(); super.endAttack(); }
    takeHit(src, h) { const r = super.takeHit(src, h); if (this.state !== 'attack') this.dropAim(); return r; }
    postureDmg(n, src) { const r = super.postureDmg(n, src); if (r) this.dropAim(); return r; }
    die(src) { this.dropAim(); super.die(src); }
  }
  BC.C5Sealbow = C5Sealbow;
})(typeof window !== 'undefined' ? window : globalThis);
