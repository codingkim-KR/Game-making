/* 하겐 — 홍로성 권양주 (K-FOR-B01), the hoist master of the Red Furnace Keep, in a stolen hoist frame.
   Definition: js/data/enemies_c3.js (hagen). Sheets: boss_hagen (armoured), boss_hagen_s (phase 2, plates
   stripped by a vented valve), boss_hagen3 (phase 3, the frame broken, half the visor gone); fx: fx_c3.

   Fight start (BC.C3.startHagen): he throws the ledger toward the furnace and shuts his visor ('ledger' cue).
   Phase 1: A01 hoist hammer (orange) and A02 clamp line (orange, three clicks, target fixed 1 s before;
            a caught knight is dragged to hammer range), in that readable order: after a clamp comes the hammer.
   Phase 2 (65 %, 'gauge' cue: the pressure needle climbs a notch): + A03 coolant cutoff — the white pressure
            plate on one wall's safety valve rises while that side of the floor shows the warning band, then the
            side erupts in steam (red); sides alternate (left first). Striking (or opening) the pressurised valve
            vents it early: no eruption, and his armour plates blow off for 9 s (boss_hagen_s, steam from the
            plate seats, blows land on leather: damage taken x1.4, posture x1.3). After a cutoff he heads out of
            the next side's zone (walking; from far away he hoists himself over with the leap, aimed at that spot).
            + A04 hoist leap (red): the landing shadow is fixed when it starts; standing by a valve for 1.5 s draws it.
   Phase 3 (30 %, 'visor_break' cue: a visor half breaks, a frightened eye shows): + A05 alternating three-hit
            beat (orange) that ends in a forced stop of the broken frame, + A06 frame-burst push (red, long; pass
            under the frame or back off to the end); camping by a wall for 2 s draws the push.
   Switching arms (hammer <-> clamp) locks the frame for a moment first (MJ rule), clanking.
   Posture break: kneels 1.3 s. Phase cues: no damage taken, his hazards are cleared, 1.2 s before the next attack.
   Death: kneels ('defeat'), flag hagen_down, world event 'hagen_down', BC.STORY.c3_hagen_down if it exists.
   Events for the story: hagen_cue {cue: ledger | gauge | visor, phase}, phase {phase}, hagen_cutoff {side},
   hagen_strip {t}, hagen_plates, hagen_down. Entities: c3valve, c3steam, c3ledger. */
'use strict';
(function (root) {
  const BC = root.BC;
  const Mob = BC.Mob;
  if (!Mob) return;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const C3 = BC.C3 = BC.C3 || {};
  const has = (sheet, anim) => BC.mobHasAnim(sheet, anim);
  const sheetOk = k => !!(BC.ANIM_MOBS && BC.ANIM_MOBS[k]);
  const ARM = { hammer: 'hammer', clamp: 'clamp', cutoff: 'clamp' };

  class Hagen extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.face = spec.face || -1;
      this.stripT = 0; this.ventSide = world.game.cycle === 2 ? 1 : -1;   // MJ: cycle 2 starts on the right
      this.lastCutoff = -9999; this.campT = 0; this.cornerT = 0; this.lastArm = null; this.pending = null; this.goX = null; this.goT = 0;
      if (!spec.active) { this.setState('dormant', has(this.sheet, 'intro') ? 'intro' : 'idle'); this.hold = this.anim; }
    }
    get defense() { return (this._defBase || 0) + (this.stripT > 0 ? (this.def.stripDef || -32) : 0); }
    set defense(v) { this._defBase = v; }
    get stripped() { return this.stripT > 0; }
    get mat() { return this.stripT > 0 ? 'flesh' : (this._mat || 'armor'); }   // stripped: blows land on leather, not plate
    set mat(v) { this._mat = v; }

    // ------------------------------------------------ setup
    arenaL() { return this.world.lock || { x0: T, x1: this.world.room.pw - T }; }
    valves() { return this.world.ents.filter(e => e.c3valve && !e.dead); }
    valve(side) {
      const L = this.arenaL(), mid = (L.x0 + L.x1) / 2;
      return this.valves().find(v => sign(v.b.x - mid) === side) || null;
    }
    placeValves() {   // rooms normally place them ({t:'c3valve'}); otherwise one by each arena wall
      if (this.valves().length) return;
      const L = this.arenaL(), w = this.world;
      for (const s of [-1, 1]) {
        const x = s < 0 ? L.x0 + 22 : L.x1 - 22;
        w.spawn({ t: 'c3valve', tag: s < 0 ? 'hagen_valve_l' : 'hagen_valve_r' }, x, BC.groundY(w, x, this.b.y - 30));
      }
    }
    activate() {
      if (this.aggro) return;
      this.aggro = true; this.noticed = true; this.hold = null;
      this.placeValves();
      this.cue('ledger', 0);
      this.world.event('hagen_cue', { who: this, cue: 'ledger', phase: 1, x: this.b.x, y: this.b.y - 60 });
    }
    s_dormant() { this.b.vx = 0; this.play(has(this.sheet, 'intro') ? 'intro' : 'idle', true); }

    // ------------------------------------------------ phase cues
    cue(anim, inv) {
      this.atk = null; this.tele = 0; this.armor = false; this.hopping = false; this.pending = null;
      this.cueAnim = has(this.sheet, anim) ? anim : 'idle';
      this.cueN = has(this.sheet, anim) ? BC.mobAnimTotal(this.sheet, anim, 90) : 90;
      this.inv = inv;
      this.setState('cue', this.cueAnim);
    }
    toPhase(n) {
      this.phase = n;
      this.clearHazards();
      this.broken = 0; this.post = Math.min(this.post, this.postMax * 0.5);
      this.swings = 0; this.lastArm = null; this.campT = 0; this.cornerT = 0;
      if (n === 3) { this.stripT = 0; if (sheetOk('boss_hagen3')) this.sheet = 'boss_hagen3'; }
      const anim = n === 2 ? 'gauge' : 'visor_break';
      this.cue(anim, 0);
      this.inv = this.cueN;                                  // no damage while the cue plays
      this.world.event('phase', { who: this, phase: n });
      this.world.event('hagen_cue', { who: this, cue: n === 2 ? 'gauge' : 'visor', phase: n, x: this.b.x, y: this.b.y - 60 });
      if (n === 2) this.say('압력 올려!', 1400);
    }
    s_cue() {
      const b = this.b, w = this.world, t = this.st;
      b.vx = approach(b.vx, 0, 0.3);
      if (this.cueAnim === 'ledger') {
        if (t === 28) this.throwLedger();
        if (t === 48) w.event('sound', { id: 'door_slam', x: b.x, y: b.y - 70, opt: { vol: 0.5, rate: 1.4 } });   // the visor shuts
      } else if (this.cueAnim === 'gauge') {
        if (t === 16 || t === 28) { w.event('sound', { id: 'lever', x: b.x, y: b.y - 50, opt: { vol: 0.6, rate: 1.3 } }); w.event('steam', { x: b.x - this.face * 8, y: b.y - 62 }); }
      } else if (this.cueAnim === 'visor_break') {
        if (t === 8) {
          w.event('break', { x: b.x + this.face * 6, y: b.y - 72, small: true });
          w.event('sound', { id: 'hit_armor', x: b.x, y: b.y - 70, opt: { vol: 0.9, rate: 0.8 } });
          w.event('shake', { mag: 3, t: 14 });
        }
        if (t === 36) w.event('rattle', { who: this, x: b.x, y: b.y - 80 });
      }
      if (t >= this.cueN) {
        if (this.phase === 1 && this.hp <= this.hpMax * 0.65) { this.toPhase(2); return; }   // thresholds crossed during a cue
        if (this.phase === 2 && this.hp <= this.hpMax * 0.30) { this.toPhase(3); return; }
        this.cd = this.cueAnim === 'ledger' ? 90 : 72;
        this.setState('chase');
      }
    }
    throwLedger() {   // over his shoulder, toward the furnace behind him
      const b = this.b;
      this.world.spawn({ t: 'c3ledger', vx: -this.face * 1.7, vy: -3.4, tag: 'hagen_ledger' }, b.x + this.face * 14, b.y - 62);
      this.world.event('sound', { id: 'page_turn', x: b.x, y: b.y - 60, opt: { vol: 0.8 } });
    }

    // ------------------------------------------------ damage
    takeHit(src, h) {
      if (this.state === 'dormant' || this.state === 'dead') return 'none';
      const r = super.takeHit(src, h);
      if (this.hp > 0 && this.state !== 'cue') {
        if (this.phase === 1 && this.hp <= this.hpMax * 0.65) this.toPhase(2);
        else if (this.phase === 2 && this.hp <= this.hpMax * 0.30) this.toPhase(3);
      }
      return r;
    }
    postureDmg(n, src) { return super.postureDmg(this.stripT > 0 ? n * 1.3 : n, src); }
    s_stagger() {   // posture break: kneels 1.3 s (the sheet's 'stagger' is the kneel)
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st >= this.staggerT) {
        this.broken = 0;
        if (this.post >= this.postMax) this.post = this.postMax * 0.3;
        this.cd = Math.max(this.cd, 18);
        this.setState('chase');
      }
    }

    // ------------------------------------------------ the valves: strip the plates
    onValveOpen(v) {
      const s = this.steam;
      if (s && !s.dead && s.side === v.side && !s.erupted) s.cancel(true);
      this.strip();
      if (this.state === 'attack' && this.atk && this.atk.id === 'cutoff') {   // the frame loses its pressure
        const a = this.atk;
        if (a.cd) this.cds[a.id] = a.cd;
        this.lastAtk = a.id;
        this.atk = null; this.tele = 0; this.armor = false;
        this.setState('vented', 'hurt');
      }
    }
    strip() {
      const first = this.stripT <= 0;
      this.stripT = this.def.stripT || 540;
      if (this.phase === 2 && sheetOk('boss_hagen_s')) this.sheet = 'boss_hagen_s';
      if (!first) return;
      const b = this.b;
      this.world.event('shield_drop', { who: this, x: b.x - this.face * 4, y: b.y - 44 });
      this.world.event('shield_drop', { who: this, x: b.x + this.face * 10, y: b.y - 30 });
      this.world.event('steam', { x: b.x, y: b.y - 50 });
      this.world.event('hagen_strip', { who: this, x: b.x, y: b.y - 60, t: this.stripT });
      this.say('판이… 빠진다!', 1400);
    }
    s_vented() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st % 14 === 1) this.world.event('steam', { x: this.b.x + (this.rng() - 0.5) * 20, y: this.b.y - 46, quiet: true });
      if (this.st >= 50) { this.cd = Math.max(this.cd, 20); this.setState('chase'); }
    }
    clearHazards() {
      if (this.steam && !this.steam.dead) this.steam.cancel(false);
      this.steam = null;
      for (const v of this.valves()) v.relax();
      for (const e of this.world.ents) if (e.warn && e.owner === this) { e.dead = true; e.remove = true; }
    }

    tick() {
      if (this.stripT > 0 && --this.stripT === 0) {
        if (this.sheet === 'boss_hagen_s') this.sheet = 'boss_hagen';
        this.world.event('hagen_plates', { who: this, x: this.b.x, y: this.b.y - 60 });
      }
      if (this.stripT > 0 && this.stripT % 20 === 0 && this.state !== 'dead') this.world.event('steam', { x: this.b.x + (this.rng() - 0.5) * 16, y: this.b.y - 58, quiet: true });
      this.watch();
      super.tick();
    }
    // the knight waiting by a valve (phase 2+) draws the leap; waiting in a corner (phase 3) draws the push
    watch() {
      const p = this.p;
      if (!p || !this.aggro || this.state === 'dead') return;
      const near = this.valves().some(v => Math.abs(v.b.x - p.b.x) < 40) && p.b.ground;
      this.campT = near ? this.campT + 1 : Math.max(0, this.campT - 2);
      const L = this.arenaL();
      const corner = p.b.x - L.x0 < 70 || L.x1 - p.b.x < 70;
      this.cornerT = corner ? this.cornerT + 1 : Math.max(0, this.cornerT - 2);
    }

    // ------------------------------------------------ brain
    choose(adx) {
      const A = id => this.def.attacks.find(a => a.id === id);
      const ph = this.phase, ready = id => !(this.cds[id] > 0), r = this.rng();
      if (ph >= 2 && this.campT > 90 && ready('leap')) { this.campT = 0; return A('leap'); }
      if (ph >= 3 && this.cornerT > 120 && ready('burst') && adx < 170) { this.cornerT = 0; return A('burst'); }
      if (this.lastAtk === 'clamp' && adx < 70) return A('hammer');   // MJ: the clamp, then the hammer
      if (ph === 2 && (this.cds.cutoff || 0) < 150) {   // sides alternate: standing in the next side's zone, he walks out of it first
        if (this.cutoffSide() != null) { if (ready('cutoff') && (adx > 60 || r < 0.85 || this.world.tick - this.lastCutoff > 720)) return A('cutoff'); }
        else this.headOut();
      }
      if (ph === 1) {
        if (adx < 64) return r < 0.7 ? A('hammer') : A('clamp');
        if (adx < 150) return A('clamp');
        return null;
      }
      if (ph === 2) {
        if (adx < 64) return r < 0.55 ? A('hammer') : r < 0.82 || !ready('leap') ? A('clamp') : A('leap');
        if (adx < 150) return r < 0.6 || !ready('leap') ? A('clamp') : A('leap');
        return ready('leap') ? A('leap') : null;
      }
      if (adx < 64) return r < 0.45 ? A('combo') : r < 0.72 ? A('hammer') : r < 0.86 && ready('burst') ? A('burst') : A('clamp');
      if (adx < 150) return r < 0.4 ? A('clamp') : r < 0.7 && ready('burst') ? A('burst') : ready('leap') ? A('leap') : A('clamp');
      return ready('leap') ? A('leap') : null;
    }
    s_chase() {
      const p = this.p, b = this.b, def = this.def;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      this.face = sign(dx) || this.face;
      // heading out of the next cutoff zone: far from it, he hoists himself over (the leap, aimed at that spot);
      // walking, he only answers a knight standing in his way
      if (this.goX != null && this.cd <= 0 && this.canAct() && !(this.cds.leap > 0) && Math.abs(this.goX - b.x) > 100) {
        this.leapTo = this.goX; this.startAttack(def.attacks.find(a => a.id === 'leap')); return;
      }
      const busy = this.goX != null && !(adx < 50 && sign(dx) === sign(this.goX - b.x));
      if (this.cd <= 0 && this.canAct() && !busy) {
        const a = this.choose(adx);
        if (a) {
          const arm = ARM[a.id] || null;
          if (arm && this.lastArm && arm !== this.lastArm) { this.pending = a; this.lastArm = arm; this.setState('lock', 'idle'); return; }
          if (arm) this.lastArm = arm;
          this.startAttack(a); return;
        }
      }
      let mv = adx > 44 ? sign(dx) : 0, spd = def.speed;
      if (this.goX != null) {   // heading out of the next cutoff zone
        const gd = this.goX - b.x;
        if (Math.abs(gd) < 6 || ++this.goT > 240 || !(this.phase === 2)) this.goX = null;
        else { mv = sign(gd); spd = def.speed * 1.6; this.face = mv; }
      }
      b.vx = approach(b.vx, mv * spd, 0.1);
      if (mv && this.st % 24 === 12) this.world.event('step_big', { who: this, x: b.x, y: b.y });
      this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
    }
    // MJ: "팔을 바꿀 때 골격이 한 번 잠겨 대응할 시간이 생긴다" — the frame locks with a clank before the other arm moves
    s_lock() {
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.3);
      if (this.st === 2) { this.world.event('rattle', { who: this, x: b.x - this.face * 6, y: b.y - 74 }); this.world.event('steam', { x: b.x - this.face * 10, y: b.y - 70, quiet: true }); }
      if (this.st >= (this.def.lockT || 26)) {
        const a = this.pending; this.pending = null;
        if (a && this.p && this.p.state !== 'dead') { this.face = sign(this.dx()) || this.face; this.startAttack(a); } else this.setState('chase');
      }
    }
    startAttack(a) {
      super.startAttack(a);
      if (a.id === 'clamp') this.clamped = false;
    }
    s_attack() {
      const a = this.atk, p = this.p, hp0 = p ? p.hp : 0;
      super.s_attack();
      if (!a || !p) return;
      if (a.id === 'clamp' && !this.clamped && p.hp < hp0 && p.state === 'hurt') {   // dragged to the hammer
        this.clamped = true;
        if (C3.pullToward) C3.pullToward(this.world, p, this.b.x + this.face * 34, 150, 4.8);
        this.world.event('rattle', { who: this, x: p.b.x, y: p.b.y - 26 });
      }
    }

    // ------------------------------------------------ attack hooks (see the definition)
    clampTick(t, a) {
      if (t === 16 || t === 32 || t === 48) this.world.event('sound', { id: 'lever', x: this.b.x + this.face * 30, y: this.b.y - 40, opt: { vol: 0.7, rate: 1.5 } });
    }
    hammerTick(t, a) {
      const b = this.b;
      if (t === a.acts[0][0] + 1) {
        const x = b.x + this.face * 30;
        this.world.event('stomp', { x, y: b.y, mag: 4 });
        this.world.event('break', { x, y: b.y - 4, small: true });
        this.world.event('land', { x: x + this.face * 14, y: b.y, v: 6.5, dust: true });
      }
    }
    // coolant cutoff: the zone runs from one wall to 42 % of the arena; the valve on that wall pressurises
    zoneOf(side) {
      const L = this.arenaL(), span = (L.x1 - L.x0) * (this.def.zoneFrac || 0.42);
      return side < 0 ? [L.x0, L.x0 + span] : [L.x1 - span, L.x1];
    }
    headOut() {   // in the next cutoff's zone: walk (or hop) out of it
      if (this.phase !== 2 || this.goX != null || this.cutoffSide() != null) return;
      const z = this.zoneOf(this.ventSide);
      this.goX = this.ventSide < 0 ? z[1] + 40 : z[0] - 40; this.goT = 0;
    }
    cutoffSide() {
      const ok = s => { const z = this.zoneOf(s); return this.b.x < z[0] - 24 || this.b.x > z[1] + 24; };
      if (ok(this.ventSide)) return this.ventSide;
      if (this.goT > 240 && this.world.tick - this.lastCutoff > 600 && ok(-this.ventSide)) return -this.ventSide;   // could not get out
      return null;
    }
    cutoffStart(a) {
      const side = this.cutoffSide() || this.ventSide;
      this.goX = null; this.goT = 0;
      this.ventSide = -side;
      this.lastCutoff = this.world.tick;
      if (a.cd) this.cds[a.id] = a.cd + (a.total || 0);   // kept even if a kneel or a vented valve cuts the attack short
      const z = this.zoneOf(side), w = this.world;
      const gy = BC.groundY(w, (z[0] + z[1]) / 2, this.b.y - 20);
      const warn = a.acts[0][0];
      this.steam = w.spawn({ t: 'c3steam', x0: z[0], x1: z[1], warn, dmg: this.atkPow * (this.def.dmgSteam || 40), owner: this, side }, (z[0] + z[1]) / 2, gy);
      const v = this.valve(side);
      if (v) v.pressurise(this, side, warn);
      this.face = sign(this.dx()) || this.face;
      w.event('hagen_cutoff', { who: this, side, x: (z[0] + z[1]) / 2, y: gy });
    }
    cutoffTick(t, a) {
      if (t === 20 || t === 50 || t === 80) this.world.event('rattle', { who: this, x: this.b.x + this.face * 8, y: this.b.y - 90 });
      if (t === a.acts[0][0] + 12) for (const v of this.valves()) v.relax();
    }
    leapStart(a) {
      const L = this.arenaL(), b = this.b, p = this.p;
      const lo = L.x0 + b.w / 2 + 4, hi = L.x1 - b.w / 2 - 4;
      this.landX = clamp(this.leapTo != null ? this.leapTo : p ? p.b.x : b.x, lo, hi);
      this.leapTo = null;
      const gy = BC.groundY(this.world, this.landX, b.y - 30);
      const m = this.world.spawn({ t: 'marker', life: a.acts[0][0] + 4, w: 84 }, this.landX, gy);
      if (m) m.owner = this;
      this.face = sign(this.landX - b.x) || this.face;
    }
    leapTick(t, a) {
      const b = this.b, w0 = a.acts[0][0], up = w0 - 40, w = this.world;
      if (t === 6 || t === 20) w.event('rattle', { who: this, x: b.x, y: b.y - 96 });   // both chains go taut
      if (t === up) {
        b.vy = -0.34 * 40 / 2; b.ground = false; this.hopping = true;
        w.event('land', { x: b.x, y: b.y, v: 5, dust: true });
      }
      if (this.hopping && !b.ground && t < w0 + 4) b.vx = (this.landX - b.x) / Math.max(1, w0 - t);
      if (t === w0) {
        w.event('shake', { mag: 5, t: 18 });
        w.event('stomp', { x: b.x, y: b.y, mag: 5 });
        w.event('land', { x: b.x - 30, y: b.y, v: 7, dust: true }); w.event('land', { x: b.x + 30, y: b.y, v: 7, dust: true });
      }
    }
    comboTick(t, a) {   // the broken frame seizes after the third blow
      const end = a.acts[a.acts.length - 1][1];
      if (t === end + 4) {
        this.world.event('rattle', { who: this, x: this.b.x, y: this.b.y - 80 });
        this.world.event('steam', { x: this.b.x - this.face * 10, y: this.b.y - 70 });
        this.world.event('sound', { id: 'lever', x: this.b.x, y: this.b.y - 60, opt: { vol: 0.8, rate: 0.7 } });
      }
    }
    burstTick(t, a) {
      const b = this.b, w0 = a.acts[0][0];
      if (t === 30 || t === 60) this.world.event('rattle', { who: this, x: b.x - this.face * 10, y: b.y - 70 });
      if (t === w0) {
        this.world.event('steam', { x: b.x + this.face * 40, y: b.y - 30 });
        this.world.event('steam', { x: b.x + this.face * 90, y: b.y - 20 });
        this.world.event('crash', { who: this, x: b.x + this.face * 30, y: b.y - 50 });
      }
    }
    endAttack() {
      const a = this.atk;
      super.endAttack();
      if (a && a.id === 'combo') this.cd = Math.max(this.cd, this.def.comboStop || 30);
      if (a && a.id === 'cutoff') this.headOut();   // straight on toward the other side
    }

    die(src) {
      this.clearHazards();
      if (!has(this.sheet, 'defeat')) this.sheet = this.phase >= 3 && sheetOk('boss_hagen3') ? 'boss_hagen3' : 'boss_hagen';
      this.stripT = 0;
      super.die(src);
      const w = this.world, g = w.game;
      g.flags.hagen_down = true;
      w.lock = null;
      w.event('shake', { mag: 4, t: 30 });
      w.event('hagen_down', { who: this, x: this.b.x, y: this.b.y - 40 });
      if (BC.STORY && BC.STORY.c3_hagen_down) w.startStory('c3_hagen_down', { boss: this });
      else w.clearMusic(2);
    }
  }
  BC.Hagen = Hagen;

  // ================================================================ entities
  // the safety valve by each arena wall (fx_c3). Pressurised during a cutoff on its side: strike it or press W
  // to vent it early. {t:'c3valve', tag, face}
  BC.ENT.c3valve = function (world, sp, x, y) {
    return {
      world, mech: 'c3valve', c3valve: true, tag: sp.tag, b: new BC.Body(x, y, 20, 36), face: sp.face || 1,
      sheet: 'fx_c3', anim: 'valve_idle', animT: 0, depth: 9, mode: 'idle', modeT: 0, owner: null, side: 0, reach: 24, verb: '밸브 열기',
      get x() { return this.b.x; },
      setAnim(a) { if (this.anim !== a) { this.anim = a; this.animT = 0; } },
      pressurise(owner, side, t) { this.owner = owner; this.side = side; this.mode = 'press'; this.modeT = 0; this.pressT = (t || 102) + 12; this.setAnim('valve_press'); },
      relax() { if (this.mode === 'press') { this.mode = 'idle'; this.setAnim('valve_idle'); } },
      canInteract() { return this.mode === 'press'; },
      interact() { this.open(); },
      strikeBox() { return [this.b.x - 11, this.b.y - 38, 22, 38]; },
      struck() {
        if (this.mode === 'press') this.open();
        else world.event('block', { x: this.b.x, y: this.b.y - 26, dir: 1, small: true });
      },
      open() {
        if (this.mode !== 'press') return;
        this.mode = 'vent'; this.modeT = 0; this.setAnim('valve_vent');
        world.event('lever', { kind: 'valve', on: true, flag: null, x: this.b.x, y: this.b.y - 20 });
        world.event('steam', { x: this.b.x, y: this.b.y - 40 });
        world.event('shake', { mag: 2, t: 10 });
        if (this.owner && this.owner.onValveOpen && this.owner.state !== 'dead') this.owner.onValveOpen(this);
      },
      tick() {
        this.animT++; this.modeT++;
        if (this.mode === 'press' && this.modeT >= this.pressT) this.relax();   // the eruption has gone off
        else if (this.mode === 'vent' && this.modeT >= 40) { this.mode = 'spent'; this.modeT = 0; this.setAnim('valve_dead'); }
        else if (this.mode === 'spent' && this.modeT >= 240) { this.mode = 'idle'; this.setAnim('valve_idle'); }
      },
    };
  };

  // the cutoff eruption: a warning band from the wall, then scalding steam (unblockable) for a moment.
  // {t:'c3steam', x0, x1, warn (ticks), dmg, owner, side}
  BC.ENT.c3steam = function (world, sp, x, y) {
    const x0 = sp.x0, x1 = sp.x1, gy = y, W = x1 - x0;
    const zone = {
      world, warn: true, proj: true, mark: 'zone', owner: sp.owner, b: new BC.Body((x0 + x1) / 2, gy, W, 2), face: 1, t: 0, life: sp.warn, alpha: 0.5,
      tick() {
        this.t++;
        this.alpha = 0.35 + 0.35 * (0.5 + 0.5 * Math.sin(this.t * 0.45));
        if (this.t > this.life) { this.dead = true; this.remove = true; }
      },
    };
    world.ents.push(zone);
    world.event('tele', { grade: 'unblockable', ground: true, x: (x0 + x1) / 2, y: gy - 2 });
    const hiss = [];
    for (let i = 0, n = Math.max(3, Math.round(W / 34)); i < n; i++) {   // the floor grates hiss along the whole zone
      const f = world.spawn({ t: 'c3fx', anim: 'hiss', life: sp.warn, depth: 11, alpha: 0.8, animT: i * 3 }, x0 + W * (i + 0.5) / n, gy);
      if (f) hiss.push(f);
    }
    return {
      world, c3steam: true, trigger: true, side: sp.side, owner: sp.owner, b: new BC.Body((x0 + x1) / 2, gy, W, 64), face: 1,
      hitSet: new Set(), t: 0, live: false, erupted: false,
      get x() { return this.b.x; },
      cancel(vented) {
        for (const f of hiss.concat([zone])) { f.dead = true; f.remove = true; }
        this.dead = true; this.remove = true; this.live = false;
        if (vented) world.event('sound', { id: 'lever', x: this.b.x, y: gy - 20, opt: { vol: 0.5, rate: 0.6 } });
      },
      tick() {
        this.t++;
        if (this.t === sp.warn - 24) world.event('tele', { grade: 'unblockable', ground: true, x: this.b.x, y: gy - 2 });   // last call
        if (this.t === sp.warn) {
          this.erupted = true;
          world.event('steam', { x: this.b.x, y: gy - 10 });
          world.event('erupt', { x: this.b.x, y: gy });
          world.event('shake', { mag: 3, t: 16 });
          for (let i = 0, n = Math.max(2, Math.round(W / 24)); i < n; i++)
            world.spawn({ t: 'c3fx', anim: 'steam', depth: 11, animT: -(i % 3) * 3, life: 34 + (i % 3) * 3, face: i % 2 ? 1 : -1 }, x0 + 10 + (W - 20) * i / Math.max(1, n - 1), gy);
        }
        this.live = this.t >= sp.warn && this.t < sp.warn + 12;
        if (this.live) world.enemyAttack(this, { dmg: sp.dmg, grade: 'unblockable', knock: 3, launch: -4, id: 'steam' }, [x0, gy - 72, W, 72], { world: true });
        if (this.t > sp.warn + 14) { this.dead = true; this.remove = true; }
      },
    };
  };

  // the ledger he throws at the start: spins along its arc, then lies on the floor (story can find 'hagen_ledger')
  BC.ENT.c3ledger = function (world, sp, x, y) {
    return {
      world, deco: true, tag: sp.tag, b: new BC.Body(x, y, 10, 6), face: sign(sp.vx) || 1, sheet: 'fx_c3', anim: 'ledger', animT: 0, depth: 9,
      vx: sp.vx || 0, vy: sp.vy || 0, landed: false,
      tick() {
        this.animT++;
        if (this.landed) return;
        this.vy = Math.min(this.vy + 0.18, 6);
        this.b.x += this.vx; this.b.y += this.vy;
        const room = world.room;
        if (room.solidPx(this.b.x, this.b.y) || room.platPx(this.b.x, this.b.y)) {
          this.b.y = Math.floor(this.b.y / T) * T; this.landed = true; this.anim = 'ledger_floor'; this.animT = 0;
          world.event('land', { x: this.b.x, y: this.b.y, v: 3.4, dust: true });
        } else if (room.solidPx(this.b.x + sign(this.vx) * 4, this.b.y - 3)) this.vx = -this.vx * 0.3;
        if (this.b.y > room.ph) { this.dead = true; this.remove = true; }
      },
    };
  };

  // ================================================================ story helpers
  Object.assign(C3, {
    hagenArena(w) { const a = w.room.def.arena; return a ? { x0: a.x0 * T, x1: a.x1 * T, cam: true } : null; },
    // locks the arena (room.def.arena, tiles), wakes Hagen (ledger cue) and starts his music
    startHagen(w) {
      const h = w.findTag('hagen');
      if (!h || h.aggro || h.state === 'dead' || w.game.flags.hagen_down) return false;
      const L = C3.hagenArena(w);
      if (L) w.lock = L;
      w.game.flags.seen_hagen = true;
      h.activate();
      w.setMusic(BC.MUSIC && !BC.MUSIC.boss_hagen ? 'boss_knight' : 'boss_hagen', 0.6);
      return true;
    },
    // room trigger: the first time BC.STORY.c3_hagen_intro (when the story has it, ending in C3.startHagen),
    // later BC.STORY.c3_hagen_retry or straight into the fight
    hagenTrigger(w) {
      if (w.game.flags.hagen_down) return;
      const h = w.findTag('hagen');
      if (!h || h.aggro) return;
      const S = BC.STORY || {};
      if (!w.game.flags.seen_hagen && S.c3_hagen_intro) w.startStory('c3_hagen_intro', { boss: h });
      else if (w.game.flags.seen_hagen && S.c3_hagen_retry) w.startStory('c3_hagen_retry', { boss: h });
      else C3.startHagen(w);
    },
  });

  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    hagen: { room: 'arena_c3_hagen', start: w => C3.startHagen(w), boss: w => w.findTag('hagen'), won: w => !!w.game.flags.hagen_down },
  });
})(typeof window !== 'undefined' ? window : globalThis);
