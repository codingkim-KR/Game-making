/* Karden (카르덴), the black king of the remnant world: the central boss.

   B-VER-B01 (chapter 4, the mirror threshold): the first meeting is a survival encounter. Phases by
   time survived: 0 s 낯익은 서약베기 (A01) + 한걸음 단죄 (A02); 15 s adds 공명 꺾기 (A03: two floor
   sword-beams, the left half then the right half, the centre cell always safe); 30 s adds 멈춘 처형 (A04).
   It ends when (a) 45 s are survived, (b) a hit would take the knight to 0 HP (he is knocked down at
   1 HP instead) or (c) the armour breaks (posture break or the armour bar emptied). Then Karden raises
   the sword for the finisher and holds ('finisher_hold'); the story takes over through
   BC.C4K.onEnd(w, reason). Without a story he stops (the two holy swords resonate), looks away and
   leaves. Flags: karden1_done, karden1_<time|down|armor>, plus karden_armor_shard on an armour break.

   E-PAL-B02 (chapter 8, the throne of the mirror palace): the final fight. Phase 1: heavy armour, wide
   cuts (A01 / A02). Phase 2 at 60 %: the armour breaks open, the old kingdom's two-hand grip, a precise
   duel (A01 A02 A03 A04) while two core pillars rise at the arena sides on a fixed 12-beat cycle (4 beats
   warning, 2 rising, 3 up, 3 lowering); A03 starts only on beat 0. Phase 3 when the body is spent: the
   body kneels inert, the mirror core hangs exposed 1.2 m up with its own HP: ring rays in a fixed order
   left -> up -> right (A05) and a ground pulse (A06) with a 2 s opening after it. Breaking the core ends
   him: a hand reaching out, the old kingdom's salute, no words. Flag karden_down; BC.C4K.onDown(w).

   Damage is absolute (def.atk = 1, attack dmg ~ half of MJ's numbers; tuned with tools/test/bossbot.js).
   Story API: BC.C4K at the bottom of this file. */
'use strict';
(function (root) {
  const BC = root.BC;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const FX = 'boss_karden_fx', CORE = 'boss_karden_core';
  const BEAT = 22;                                  // the core pillars' beat (ticks); 12 beats a cycle
  const total = (sheet, a, fb) => BC.mobAnimTotal(sheet, a, fb);
  const CORE_DX = 9, CORE_DY = -31;                 // the exposed core: in front of the open chest, 1.2 m up
  const NOBOX = [-99999, -99999, 0, 0];             // a window that was called off (never overlaps)

  // ================================================================ small entities
  // visual effect from the fx / core sheet (no hits). {anim, face, life, depth, sheet}
  function kfx(world, sp, x, y) {
    const sheet = sp.sheet || FX;
    return {
      world, kfx: true, tag: sp.tag, b: new BC.Body(x, y, 4, 4), face: sp.face || 1, sheet, anim: sp.anim, animT: 0,
      depth: sp.depth || 9, t: 0, life: sp.life || total(sheet, sp.anim, 30), alpha: sp.alpha != null ? sp.alpha : 1,
      get x() { return this.b.x; },
      tick() { this.t++; this.animT++; if (this.t >= this.life) { this.dead = true; this.remove = true; } },
    };
  }
  // warning shapes (drawn by the view's warning renderer): mark 'zone' (red band at y), 'line' (vertical)
  function kwarn(world, x, y, w, h, life, extra) {
    return Object.assign({
      world, warn: true, proj: true, b: new BC.Body(x, y, w, h), face: 1, t: 0, life, alpha: 0.5,
      tick() {
        this.t++;
        this.alpha = 0.35 + 0.35 * (0.5 + 0.5 * Math.sin(this.t * 0.45));
        if (this.t > this.life) { this.dead = true; this.remove = true; }
      },
    }, extra || {});
  }
  // a world-space hit from one of Karden's hazards (survival: never below 1 HP, the encounter ends)
  function hazardHit(src, k, atk, box) {
    const w = src.world, p = w.player;
    if (!p || p.state === 'dead') return null;
    if (k && k.capInto) k.capInto(atk, atk.raw != null ? atk.raw : atk.dmg);
    const h0 = p.stats.hits;
    const r = w.enemyAttack(src, atk, box, { world: true });
    if (k && k.afterHit && p.stats.hits > h0) k.afterHit(atk);
    return r;
  }

  // survival A03 공명 꺾기: two floor sword-beams fired at fixed ticks {zones:[[x0,x1],..], at:[t,..], y, dmg}
  function kwaves(world, sp, x, y) {
    const k = sp.owner, gy = sp.y;
    const atks = sp.zones.map((z, i) => ({ dmg: sp.dmg, raw: sp.dmg, grade: 'unblockable', knock: 2.8, launch: -3.6, id: 'resonance#' + i }));
    return {
      world, trigger: true, b: new BC.Body(x, gy, 4, 4), face: 1, hitSet: new Set(), t: 0,
      get x() { return this.b.x; },
      tick() {
        this.t++;
        sp.zones.forEach(([x0, x1], i) => {
          const at = sp.at[i];
          if (this.t === at) {
            this.hitSet.clear();
            // 48 px segments spread so the light covers exactly the zone that hurts
            const n = Math.max(1, Math.ceil((x1 - x0 - 4) / 44)), step = n > 1 ? (x1 - x0 - 48) / (n - 1) : 0;
            for (let j = 0; j < n; j++) k.fx('wave', n > 1 ? x0 + 24 + j * step : (x0 + x1) / 2, gy, { depth: 9 });
            world.event('erupt', { x: (x0 + x1) / 2, y: gy });
            world.event('shake', { mag: 2, t: 8 });
          }
          if (this.t >= at && this.t < at + 8 && x1 - x0 > 4) hazardHit(this, k, atks[i], [x0, gy - 26, x1 - x0, 26]);
        });
        if (this.t > sp.at[sp.at.length - 1] + 10) { this.dead = true; this.remove = true; }
      },
    };
  }

  // final phase 2: the two core pillars at the arena sides, a fixed 12-beat cycle {xs, y, owner}
  function kpillars(world, sp, x, y) {
    const k = sp.owner, gy = sp.y, xs = sp.xs, C = 12 * BEAT;
    const atk = { dmg: sp.dmg, grade: 'unblockable', knock: 3.4, launch: -4.6, id: 'pillar' };
    return {
      world, trigger: true, kpillars: true, b: new BC.Body(x, gy, 4, 4), face: 1, hitSet: new Set(), t: 0,
      get x() { return this.b.x; },
      cycleT() { return this.t % C; },
      tick() {
        const ph = this.t % C;
        if (ph === 0) {
          for (const px of xs) { k.warnAt('zone', px, gy, 34, 2, 6 * BEAT); world.event('tele', { grade: 'unblockable', x: px, y: gy - 4 }); }
        }
        if (ph === 4 * BEAT) {
          this.hitSet.clear();
          for (const px of xs) { k.fx('pillar_rise', px, gy, { depth: 9 }); world.event('break', { x: px, y: gy - 6, small: true }); }
          world.event('shake', { mag: 2, t: 10 });
        }
        if (ph === 5 * BEAT) for (const px of xs) k.fx('pillar_up', px, gy, { depth: 9, life: 4 * BEAT });
        if (ph === 9 * BEAT) for (const px of xs) k.fx('pillar_fall', px, gy, { depth: 9 });
        if (ph >= 4 * BEAT && ph < 6 * BEAT) for (const px of xs) hazardHit(this, null, atk, [px - 13, gy - 112, 26, 112]);
        this.t++;
      },
    };
  }

  // final A03 성핵의 네 박: four floor cells light one per beat, the diagonal sword-beam hits them all
  function kcells(world, sp, x, y) {
    const k = sp.owner, gy = sp.y, f = sp.f;
    const L = world.lock, ax0 = L ? L.x0 : 0, ax1 = L ? L.x1 : world.room.pw;
    const cells = [];
    for (let i = 0; i < 4; i++) {
      const a = sp.x0 + f * (20 + 32 * i), b = a + f * 32;
      const c0 = clamp(Math.min(a, b), ax0, ax1), c1 = clamp(Math.max(a, b), ax0, ax1);
      cells.push([c0, c1]);
    }
    const atk = { dmg: sp.dmg, grade: 'unblockable', knock: 3.0, launch: -4.0, id: 'beats' };
    return {
      world, trigger: true, b: new BC.Body(x, gy, 4, 4), face: f, hitSet: new Set(), t: 0,
      get x() { return this.b.x; },
      tick() {
        this.t++;
        for (let i = 0; i < 4; i++) {
          const [c0, c1] = cells[i];
          if (this.t === 1 + i * BEAT && c1 - c0 > 4) {
            k.warnAt('zone', (c0 + c1) / 2, gy, c1 - c0, 2, sp.hitT - i * BEAT + 2);
            world.event('tele', { grade: 'unblockable', x: (c0 + c1) / 2, y: gy - 3 });
          }
        }
        if (this.t === sp.hitT + 1) {
          k.fx('beam', sp.x0, gy, { face: f, depth: 11 });
          for (const [c0, c1] of cells) if (c1 - c0 > 4) world.event('break', { x: (c0 + c1) / 2, y: gy - 6, small: true });
          world.event('shake', { mag: 3, t: 10 });
        }
        if (this.t > sp.hitT && this.t <= sp.hitT + 9) for (const [c0, c1] of cells) if (c1 - c0 > 4) hazardHit(this, null, atk, [c0, gy - 30, c1 - c0, 30]);
        if (this.t > sp.hitT + 12) { this.dead = true; this.remove = true; }
      },
    };
  }

  // the exposed mirror core (phase 3): follows the kneeling body, shows its hits and warnings
  function kcore(world, sp, x, y) {
    const k = sp.owner;
    return {
      world, kcore: true, b: new BC.Body(x, y, 16, 16), face: 1, sheet: CORE, anim: 'idle', animT: 0, depth: 11,
      flash: 0, tele: 0, teleGrade: null, alpha: 0, t: 0,
      get x() { return this.b.x; },
      play(a) { if (this.anim !== a) { this.anim = a; this.animT = 0; } },
      tick() {
        this.t++; this.animT++;
        if (this.flash > 0) this.flash--;
        if (!k || k.remove) { this.dead = true; this.remove = true; return; }
        const c = k.corePos();
        this.b.x = c[0]; this.b.y = c[1];
        this.alpha = Math.min(1, this.alpha + 0.04);
        this.tele = k.tele; this.teleGrade = k.teleGrade;
        if (this.anim === 'break' && this.animT > total(CORE, 'break', 74)) { this.dead = true; this.remove = true; }
        else if (this.anim === 'hurt' && this.animT >= 12) this.play('idle');
      },
    };
  }
  Object.assign(BC.ENT, { karden_fx: kfx, karden_waves: kwaves, karden_pillars: kpillars, karden_cells: kcells, karden_core: kcore });

  // ================================================================ shared base
  const KNOHURT = { dormant: 1, shatter: 1, regrip: 1, collapse: 1, dying: 1, dead: 1, ending: 1, finisher: 1, resolve: 1, leaving: 1 };
  class KardenBase extends BC.Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.boss = true;
      this.face = spec.face || -1;
      this.hz = []; this.actT = 0; this.campT = 0;
      if (!spec.active) this.setState('dormant', 'idle');
    }
    s_dormant() { this.b.vx = 0; this.play('idle', true); }
    activate() { this.aggro = true; this.noticed = true; this.actT = 0; this.cd = 24; this.setState('chase'); }
    canAct() { return this.actT > (this.def.grace != null ? this.def.grace : 72); }   // 1.2 s safe start
    tick() { if (this.aggro) this.actT++; super.tick(); }
    hurtbox() { return KNOHURT[this.state] ? null : super.hurtbox(); }
    A(id) { return this.def.attacks.find(a => a.id === id); }
    ready(id) { return !(this.cds[id] > 0); }
    arenaX() { const L = this.world.lock; return L ? [L.x0, L.x1] : [0, this.world.room.pw]; }
    floorY() { return BC.groundY(this.world, this.b.x, this.b.y - 20); }
    track(e) {
      if (e) this.hz.push(e);
      if (this.hz.length > 48) this.hz = this.hz.filter(h => !(h.dead && h.remove));
      return e;
    }
    clearHazards() { for (const e of this.hz) { e.dead = true; e.remove = true; } this.hz = []; }
    fx(anim, x, y, extra) { return this.track(this.world.spawn(Object.assign({ t: 'karden_fx', anim }, extra || {}), x, y)); }
    warnAt(mark, x, y, w, h, life, extra) {   // (not 'warn': the view and the bots read e.warn as a warning shape)
      const e = kwarn(this.world, x, y, w, h, life, Object.assign({ mark }, extra || {}));
      this.world.ents.push(e);
      return this.track(e);
    }
    // a box in world space -> the attack's box relative to this body (the view and bossbot mirror by face)
    rel(wx0, wy0, w, h) { return [this.face > 0 ? wx0 - this.b.x : this.b.x - wx0 - w, wy0 - this.b.y, w, h]; }
    // the knight hangs back at the arena's edge or on a ledge: the dash comes for him (anti-safe)
    campCheck() {
      const p = this.p;
      if (!p) return;
      const [x0, x1] = this.arenaX();
      const edge = p.b.x < x0 + 44 || p.b.x > x1 - 44 || p.b.y < this.b.y - 20;
      this.campT = edge && Math.abs(this.dx()) > 56 ? this.campT + 1 : 0;
    }
    // measured steps toward the knight (never runs)
    stepToward(keep) {
      const b = this.b, dx = this.dx(), adx = Math.abs(dx), def = this.def;
      this.face = sign(dx) || this.face;
      let mv = 0;
      if (adx > keep + 6) mv = sign(dx);
      else if (adx < keep - 18) mv = -sign(dx);
      if (mv && !this.groundAhead(b.x + mv * (b.w / 2 + 4))) mv = 0;
      b.vx = approach(b.vx, mv * (adx > 150 ? def.speed : mv === -sign(dx) ? def.walk : def.speed * 0.8), 0.2);
      this.guardEdge();
      this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
    }
    s_cue() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= (this.cueT || 60)) { this.cd = Math.max(this.cd, 16); this.setState('chase'); }
    }
    cue(anim, t) { this.atk = null; this.tele = 0; this.armor = false; this.cueT = t || total(this.sheet, anim, 60); this.setState('cue', anim); }
    // A02 (both encounters): the point drops, dust runs along the floor ahead of the front foot
    dustLine(n) {
      const b = this.b, gy = this.floorY();
      for (let i = 0; i < (n || 3); i++) this.world.event('land', { x: b.x + this.face * (16 + i * 22), y: gy, v: 2.6, dust: true });
    }
  }

  // ================================================================ B-VER-B01: the survival encounter
  class KardenSurvival extends KardenBase {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.sT = 0; this.sPhase = 1; this.ended = null; this.lastBreak = -9999; this.cuePending = null;
      this.lethalArm = false;
    }
    // ---- never below 1 HP: a hit that would reach 0 is capped and ends the encounter ('down')
    capInto(o, raw) {
      const p = this.p, def = (p && p.prog && p.prog.def) || 0;
      if (!p) return o;
      const real = Math.round(raw * 100 / (100 + def) * (p.prog.assist || 1));
      if (real >= p.hp || p.hp <= 1) { o.dmg = Math.max(0, Math.floor((p.hp - 1) * (100 + def) / 100)); o.lethal = true; if (p.prog.assist) o.dmg = 0; }
      else { o.dmg = raw; o.lethal = false; }
      return o;
    }
    atkObj(a, i) {
      const o = super.atkObj(a, i);
      this.capInto(o, this.atkPow * (a.dmgs ? a.dmgs[i] : (a.dmg || 1)));
      if (o.lethal) this.lethalArm = true;
      return o;
    }
    afterHit(o) {
      const p = this.p;
      if (p && p.state === 'dead') { p.hp = 1; p.setState('hurt', 'hurt'); }
      if (o.lethal) this.endSurvival('down');
    }
    tick() {
      const p = this.p, h0 = p ? p.stats.hits : 0;
      this.lethalArm = false;
      super.tick();
      if (this.ended || this.state === 'dormant' || !this.aggro) return;
      if (p && p.stats.hits > h0 && this.lethalArm) { this.afterHit({ lethal: true }); return; }
      this.sT++;
      if (this.sT === 15 * 60) { this.sPhase = 2; this.cuePending = 'salute'; this.world.event('phase', { who: this, phase: 2 }); }
      if (this.sT === 30 * 60) { this.sPhase = 3; this.cuePending = 'chest'; this.world.event('phase', { who: this, phase: 3 }); }
      if (this.sT >= (this.def.surviveT || 45 * 60)) this.endSurvival('time');
    }
    takeHit(src, h) {
      if (this.ended || KNOHURT[this.state]) return 'none';
      return super.takeHit(src, h);
    }
    postureDmg(n, src) {
      if (this.ended) return false;
      const r = super.postureDmg(n, src);
      if (r) this.endSurvival('armor');
      return r;
    }
    die() { if (!this.ended) { this.hp = 0; this.endSurvival('armor'); } }
    s_chase() {
      const p = this.p, b = this.b;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      // the phase cues: 15 s the kingdom salute (the mirrors answer), 30 s the chest light and a turned helm
      if (this.cuePending) { const c = this.cuePending; this.cuePending = null; this.cue(c); return; }
      this.campCheck();
      const adx = Math.abs(this.dx());
      if (this.cd <= 0 && this.canAct()) {
        let pick = null;
        if (this.sPhase >= 2 && this.ready('break') && this.sT - this.lastBreak > 420) pick = this.A('break');
        else if (this.campT > 110 && this.ready('step') && adx > 50) { pick = this.A('step'); this.campT = 0; }
        else if (adx < 88) pick = this.sPhase >= 3 && this.ready('execute') && this.rng() < 0.45 ? this.A('execute') : this.A('oath');
        else if (adx < 200 && this.ready('step')) pick = this.A('step');
        if (pick) { if (pick.id === 'break') this.lastBreak = this.sT; this.startAttack(pick); return; }
      }
      this.stepToward(42);
    }
    // A03: the left half of the floor fires on the first strike, the right half on the second; the cell
    // around the arena's centre (between the two white lines) is always safe
    breakStart(a) {
      const w = this.world, gy = this.floorY();
      const [x0, x1] = this.arenaX(), c = (x0 + x1) / 2, half = 28;
      const t1 = a.acts[0][0], t2 = a.acts[1][0];
      const zones = [[x0 + 2, c - half], [c + half, x1 - 2]];
      this.warnAt('zone', (zones[0][0] + zones[0][1]) / 2, gy, zones[0][1] - zones[0][0], 2, t1 + 1);
      this.warnAt('zone', (zones[1][0] + zones[1][1]) / 2, gy, zones[1][1] - zones[1][0], 2, t2 + 1);
      this.warnAt('line', c - half, gy, 2, 40, t2 + 4, { white: true });
      this.warnAt('line', c + half, gy, 2, 40, t2 + 4, { white: true });
      w.event('tele', { grade: 'unblockable', x: zones[0][0] + 20, y: gy - 4 });
      w.event('tele', { grade: 'unblockable', x: zones[1][1] - 20, y: gy - 4 });
      this.track(w.spawn({ t: 'karden_waves', owner: this, zones, at: [t1 + 1, t2 + 1], y: gy, dmg: this.atkPow * this.def.dmgWave }, c, gy));
    }
    stepTick(t, a) { if (t === a.tele) this.dustLine(3); }
    executeTick(t, a) {
      if (t !== a.acts[0][0] + 4) return;
      const b = this.b, gy = this.floorY();
      this.world.event('shake', { mag: 4, t: 14 });
      this.world.event('break', { x: b.x + this.face * 44, y: gy - 6 });
      for (let i = 0; i < 2; i++) this.fx('wave', b.x + this.face * (42 + 44 * i), gy, { depth: 9 });
    }

    // ---- the end: the knight is spared the last cut (for now)
    endSurvival(reason) {
      if (this.ended) return;
      this.ended = reason;
      const w = this.world, g = w.game, p = this.p, b = this.b;
      this.atk = null; this.tele = 0; this.armor = false; this.hopping = false; this.broken = 0; this.cuePending = null;
      this.clearHazards();
      for (const e of w.ents) if (e.warn && !e.dead && e.mark) { e.dead = true; e.remove = true; }
      this.hideBar = true;
      g.flags.karden1_done = true;
      g.flags['karden1_' + reason] = true;
      if (reason === 'armor') {
        g.flags.karden_armor_shard = true;
        const pr = g.prog; pr.items = pr.items || {}; pr.items.karden_armor_shard = (pr.items.karden_armor_shard || 0) + 1;
        w.event('break', { x: b.x + this.face * 4, y: b.y - 34, big: true });
        w.event('shake', { mag: 3, t: 12 });
        w.event('pickup', { item: 'karden_armor_shard', amount: 1, x: b.x, y: b.y - 30, name: '검은 갑주 조각' });
      }
      if (p) {
        if (p.state === 'dead') { p.hp = 1; p.setState('idle'); }
        if (reason === 'down') p.hp = 1;
        p.inv = Math.max(p.inv, 60);
        p.ctrl = false; p.b.vx = 0;
        p.script = { anim: reason === 'down' ? 'collapse' : 'kneel' };
      }
      w.event('phase', { who: this, phase: 'end', reason });
      this.setState('ending', reason === 'armor' ? 'armor_break' : 'idle');
    }
    s_ending() {
      const b = this.b, p = this.p;
      b.vx = approach(b.vx, 0, 0.3);
      const wait = this.ended === 'armor' ? total(this.sheet, 'armor_break', 84) : 30;
      if (this.st < wait) return;
      const side = sign(b.x - p.b.x) || -p.face || 1;
      const want = p.b.x + side * 30;
      if (Math.abs(want - b.x) > 3 && this.st < wait + 300 && this.groundAhead(b.x + sign(want - b.x) * (b.w / 2 + 4))) {
        this.face = sign(want - b.x); b.vx = this.face * (this.def.walk || 0.6); this.play('walk', true); return;
      }
      b.vx = 0;
      this.face = sign(p.b.x - b.x) || this.face;
      this.hold = 'finisher_hold';
      this.setState('finisher', 'finisher_hold');
    }
    s_finisher() {
      this.b.vx = 0;
      this.play('finisher_hold', true);
      if (this.st === 30) {
        const C = BC.C4K;
        if (C && typeof C.onEnd === 'function') { this.storyOwned = true; C.onEnd(this.world, this.ended); }
      }
      if (this.st >= 70 && !this.storyOwned) { this.hold = 'pause'; this.setState('resolve', 'pause'); this.world.event('resonance', { x: this.b.x, y: this.b.y - 50 }); }
    }
    // default ending (no story hook): the holy swords resonate, he stops, looks away and leaves
    s_resolve() {
      this.b.vx = 0;
      const n1 = total(this.sheet, 'pause', 66);
      if (this.st === n1) { this.hold = 'look_away'; this.play('look_away'); }
      if (this.st >= n1 + 80) this.leave();
    }
    leave() {
      if (this.state === 'leaving') return;
      const p = this.p;
      this.scripted = true;               // keeps moving during the story's cutscene
      this.world.lock = null;
      this.face = sign(this.b.x - (p ? p.b.x : this.b.x)) || this.face;
      this.hold = 'leave';
      this.setState('leaving', 'leave');
    }
    s_leaving() {
      const b = this.b;
      if (this.st === 10) { b.vy = -6.2; b.vx = this.face * 2.6; b.ground = false; this.world.event('land', { x: b.x, y: b.y, v: 4, dust: true }); }
      if (this.st > 10) { b.vx = this.face * 2.6; this.alpha = Math.max(0, 1 - (this.st - 18) / 30); }
      else b.vx = 0;
      if (this.st === 48) {
        this.dead = true; this.remove = true;
        if (!this.storyOwned) BC.C4K.release(this.world);
      }
    }
    clampLock() { if (this.state !== 'leaving') super.clampLock(); }
  }
  BC.KardenSurvival = KardenSurvival;

  // ================================================================ E-PAL-B02: the final fight
  const RINGS = ['ring_l', 'ring_u', 'ring_r', 'pulse'];
  class Karden extends KardenBase {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.ringI = 0; this.pillars = null; this.core = null;
      const cyc = world.game.cycle === 2 ? 1.6 : 1;
      this.coreHp = Math.round((def.coreHp || 1000) * cyc * (spec.hpMul || 1));
    }
    corePos() { return [this.b.x + this.face * CORE_DX, this.b.y + CORE_DY]; }
    hurtbox() {
      if (KNOHURT[this.state]) return null;
      if (this.phase === 3) { const [cx, cy] = this.corePos(); return [cx - 8, cy - 8, 16, 16]; }
      return super.hurtbox();
    }
    takeHit(src, h) {
      if (KNOHURT[this.state]) return 'none';
      const r = super.takeHit(src, h);
      if (this.phase === 3) {
        if (this.core && this.state !== 'dying') { this.core.flash = Math.max(this.core.flash, this.flash); if (this.core.anim === 'idle') this.core.play('hurt'); }
        this.flash = 0;
      } else if (this.phase === 1 && this.hp > 0 && this.hp <= this.hpMax * 0.6) this.toPhase2();
      return r;
    }
    postureDmg(n, src) { return this.phase === 3 ? false : super.postureDmg(n, src); }
    startAttack(a) {
      const f = this.face;
      this.comboOff = false;
      super.startAttack(a);
      if (this.phase === 3) this.face = f;            // the kneeling body does not turn
    }
    // the duel combos (A01 two cuts, A04 three hits): a cut that lands or is parried ends the sequence.
    // Landed: he does not follow up (the knight is thrown clear). Parried: his rhythm breaks (stagger).
    comboBox(i, box) { return e => (e.comboOff ? NOBOX : box); }
    comboTick(t, a) {
      for (let i = 1; i < a.acts.length; i++) if (t === a.acts[i][0] - 1 && this.p && this.hitSet.has(this.p)) this.comboOff = true;
    }
    onParried(p, atk) {
      const multi = this.atk && this.atk.acts.length > 1 && (this.atk.id === 'first' || this.atk.id === 'salute3');
      if (!multi) return super.onParried(p, atk);
      const W = BC.WEAPONS[p.form] || BC.WEAPONS.long;
      if (this.postureDmg((this.def.parryPost || 1) * (W.post * 2.2 + 12), p)) return;
      this.atk = null; this.armor = false; this.tele = 0; this.hopping = false;
      this.staggerT = this.def.parryT || 34;
      this.setState('stagger', 'hurt');
      this.b.vx = -this.face * 1.6;
    }
    tick() {
      super.tick();
      if (this.phase === 3 && this.state !== 'dying' && this.state !== 'dead') { this.b.vx = 0; this.flash = 0; }
    }
    clampLock() { if (this.state !== 'dying' && this.state !== 'dead') super.clampLock(); }

    // ---- phases
    toPhase2() {
      this.phase = 2;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.hopping = false;
      this.post = Math.min(this.post, this.postMax * 0.4);
      this.clearHazards();
      this.world.event('phase', { who: this, phase: 2 });
      this.setState('shatter', 'armor_break');
    }
    s_shatter() {
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.4);
      if (this.st === 8) { this.world.event('break', { x: b.x + this.face * 6, y: b.y - 40, big: true }); this.world.event('shake', { mag: 4, t: 16 }); }
      if (this.st >= 44) {
        if (this.def.sheet2 && BC.ANIM_MOBS && BC.ANIM_MOBS[this.def.sheet2]) this.sheet = this.def.sheet2;
        this.setState('regrip', 'regrip');
      }
    }
    s_regrip() {   // the kingdom two-hand grip; the chest crack opens; then the pillars start their beat
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= total(this.sheet, 'regrip', 98)) {
        const [x0, x1] = this.arenaX(), gy = this.floorY();
        this.pillars = this.track(this.world.spawn({ t: 'karden_pillars', owner: this, xs: [x0 + 22, x1 - 22], y: gy, dmg: this.atkPow * this.def.dmgPillar }, (x0 + x1) / 2, gy));
        this.cd = 20;
        this.setState('chase');
      }
    }
    toPhase3() {
      const w = this.world;
      this.phase = 3;
      this.atk = null; this.tele = 0; this.armor = true; this.broken = 0; this.hopping = false;
      this.clearHazards(); this.pillars = null;
      for (const e of w.ents) if (e.warn && !e.dead) { e.dead = true; e.remove = true; }
      if (this.def.sheet2 && BC.ANIM_MOBS && BC.ANIM_MOBS[this.def.sheet2]) this.sheet = this.def.sheet2;
      this.hp = this.hpMax = this.coreHp;
      this.post = 0; this.postMax = 0;
      this.def.name = this.def.coreName || this.def.name;
      w.event('phase', { who: this, phase: 3 });
      w.event('break', { x: this.b.x + this.face * 6, y: this.b.y - 34, big: true });
      w.event('shake', { mag: 4, t: 18 });
      this.setState('collapse', 'collapse');
    }
    s_collapse() {
      this.b.vx = 0;
      if (this.st === 40 && !this.core) {
        const [cx, cy] = this.corePos();
        this.core = this.world.spawn({ t: 'karden_core', owner: this }, cx, cy);
      }
      if (this.st >= total(this.sheet, 'collapse', 70) + 20) { this.cd = 40; this.actT = 0; this.setState('chase'); }
    }
    die() {
      if (this.phase < 3) { this.toPhase3(); return; }
      if (this.state === 'dying' || this.state === 'dead') return;
      const w = this.world, g = w.game, def = this.def;
      this.atk = null; this.tele = 0; this.armor = false; this.hp = 0;
      this.clearHazards();
      for (const e of w.ents) if (e.warn && !e.dead) { e.dead = true; e.remove = true; }
      if (this.core) { this.core.play('break'); this.core.flash = 6; }
      w.event('break', { x: this.corePos()[0], y: this.corePos()[1], big: true });
      w.event('shake', { mag: 5, t: 20 });
      const exp = def.exp || 0, coin = def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      g.prog.coin = (g.prog.coin || 0) + coin;
      w.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin, boss: true });
      BC.checkLevel && BC.checkLevel(w);
      g.flags.karden_down = true;
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
      w.lock = null;
      w.setMusic(null, 3);
      this.hideBar = true;
      this.hold = 'death';
      this.setState('dying', 'death');
    }
    s_dying() {
      this.b.vx = 0;
      if (this.st === total(this.sheet, 'death', 172) - 60) {
        this.setState('dead', 'death');
        this.animT = total(this.sheet, 'death', 172) - 60;
        const C = BC.C4K;
        if (C && typeof C.onDown === 'function') C.onDown(this.world);
      }
    }
    s_dead() { this.b.vx = 0; }

    // ---- the brain
    s_chase() {
      const p = this.p, b = this.b;
      if (this.phase === 3) {
        b.vx = 0;
        this.play('inert', true);
        if (this.cd <= 0 && this.canAct() && p && p.state !== 'dead') {
          const a = this.A(RINGS[this.ringI % RINGS.length]);
          this.ringI++;
          this.startAttack(a);
        }
        return;
      }
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      this.campCheck();
      const adx = Math.abs(this.dx());
      if (this.cd <= 0 && this.canAct()) {
        const pick = this.choose(adx);
        if (pick) { this.startAttack(pick); return; }
      }
      this.stepToward(this.phase === 2 ? 38 : 44);
    }
    choose(adx) {
      const P = this.pillars, ph = this.phase;
      // A03 only on the pillars' beat 0 (its cut lands with the pillars on beat 4); he keeps himself free for it
      if (ph === 2 && this.ready('beats') && P) {
        const c = P.cycleT();
        if (c < 3) return this.A('beats');
        if (c > 12 * BEAT - 56) return null;
      }
      if (this.campT > 110 && this.ready('advance') && adx > 50) { this.campT = 0; return this.A('advance'); }
      if (adx < 96) {
        if (ph === 2 && this.ready('salute3') && this.rng() < 0.4) return this.A('salute3');
        if (adx > 60 && this.ready('advance') && this.rng() < 0.3) return this.A('advance');
        // now and then he gives ground first: a few measured steps back, then the dash
        if (this.ready('advance') && this.rng() < 0.3) { this.setState('withdraw'); return null; }
        return this.A('first');
      }
      if (adx < 230 && this.ready('advance')) return this.A('advance');
      return null;
    }
    s_withdraw() {
      const b = this.b, dx = this.dx();
      this.face = sign(dx) || this.face;
      const back = -this.face;
      b.vx = approach(b.vx, this.groundAhead(b.x + back * (b.w / 2 + 4)) ? back * this.def.walk : 0, 0.2);
      this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
      if (this.st >= 40 || (Math.abs(dx) > 90 && this.st >= 16)) {
        if (this.ready('advance') && Math.abs(dx) > 50) this.startAttack(this.A('advance'));
        else { this.cd = 10; this.setState('chase'); }
      }
    }
    // A02 돌아갈 수 없는 전진: a resonance line fixed where the dash ends
    advanceStart(a) {
      const [x0, x1] = this.arenaX(), gy = this.floorY();
      const end = clamp(this.b.x + this.face * 150, x0 + 10, x1 - 10);
      this.warnAt('line', end, gy, 2, 44, a.acts[1][1]);
      this.world.event('tele', { grade: 'heavy', x: end, y: gy - 4 });
    }
    advanceTick(t, a) { if (t === a.tele) this.dustLine(2); }
    beatsStart(a) {
      const gy = this.floorY();
      this.track(this.world.spawn({ t: 'karden_cells', owner: this, f: this.face, x0: this.b.x, y: gy, hitT: a.acts[0][0], dmg: this.atkPow * this.def.dmgBeats }, this.b.x, gy));
    }
    // ---- phase 3: the core's rings (fixed order left -> up -> right) and the ground pulse
    coreBox(id) {
      const [cx, cy] = this.corePos(), gy = this.b.y;
      if (id === 'ring_l') return this.rel(cx - 173, cy - 6, 165, 12);
      if (id === 'ring_r') return this.rel(cx + 8, cy - 6, 165, 12);
      if (id === 'ring_u') return this.rel(cx - 6, cy - 180, 12, 172);
      return this.rel(this.b.x - 54, gy - 14, 108, 14);
    }
    ringStart(a) {
      const [cx, cy] = this.corePos(), gy = this.floorY(), W = a.acts[0][0];
      if (this.core) this.core.play(a.id);
      if (a.id === 'ring_l') this.warnAt('zone', cx - 90, cy + 1, 165, 2, W);
      else if (a.id === 'ring_r') this.warnAt('zone', cx + 90, cy + 1, 165, 2, W);
      else if (a.id === 'ring_u') this.warnAt('line', cx, cy - 8, 2, 160, W);
      else this.warnAt('zone', this.b.x, gy, 108, 2, W);
    }
    ringTick(t, a) {
      this.ringEnd(t, a);
      if (t !== a.acts[0][0]) return;
      const [cx, cy] = this.corePos(), gy = this.floorY();
      if (a.id === 'ring_l') this.fx('ray', cx, cy, { face: -1, depth: 11 });
      else if (a.id === 'ring_r') this.fx('ray', cx, cy, { face: 1, depth: 11 });
      else if (a.id === 'ring_u') this.fx('ray_v', cx, cy, { depth: 11 });
      else { this.fx('pulse', this.b.x, gy, { depth: 9 }); this.world.event('shake', { mag: 3, t: 12 }); }
    }
    ringEnd(t, a) { if (t === a.acts[0][1] && this.core && this.core.anim !== 'break') this.core.play('idle'); }
  }
  BC.Karden = Karden;

  // ================================================================ story API
  // Survival (chapter 4): the room's trigger calls BC.C4K.trigger(w, 'survival'). With a story hook
  // BC.C4K.onSurvivalIntro(w) the story plays its scene first and then calls BC.C4K.startSurvival(w).
  // When the encounter ends Karden walks over, raises the sword and holds ('finisher_hold'), then
  // BC.C4K.onEnd(w, reason) is called (reason 'time' | 'down' | 'armor'); the knight is left with
  // ctrl = false (anim 'collapse' or 'kneel'). The story drives Karden with its anim steps ('pause',
  // 'look_away') and ends with BC.C4K.leave(w) (the leap away; it ends with him removed). Without
  // onEnd the same happens by itself and control returns (BC.C4K.release).
  // Final (chapter 8): trigger(w, 'final') -> onFinalIntro(w) or startFinal(w). The core's death sets
  // karden_down; BC.C4K.onDown(w) runs when the death anim (reach, salute) reaches its held frame.
  BC.C4K = Object.assign(BC.C4K || {}, {
    onEnd: null, onDown: null, onSurvivalIntro: null, onFinalIntro: null,
    karden(w) { return w.findTag('karden'); },
    arena(w) {
      const a = w.room.def.arena, T = BC.T;
      return a ? { x0: a.x0 * T, x1: a.x1 * T, cam: true } : { x0: 0, x1: w.room.pw, cam: true };
    },
    trigger(w, which) {
      const C = BC.C4K, k = C.karden(w);
      if (!k || k.aggro || k.state !== 'dormant') return;
      if (which === 'final') { if (typeof C.onFinalIntro === 'function') C.onFinalIntro(w); else C.startFinal(w); }
      else if (typeof C.onSurvivalIntro === 'function') C.onSurvivalIntro(w); else C.startSurvival(w);
    },
    startSurvival(w) {
      const k = BC.C4K.karden(w);
      if (!k || !(k instanceof KardenSurvival) || k.aggro) return;
      w.lock = BC.C4K.arena(w);
      k.activate();
      w.setMusic('karden', 0.4);
    },
    startFinal(w) {
      const k = BC.C4K.karden(w);
      if (!k || !(k instanceof Karden) || k.aggro) return;
      w.lock = BC.C4K.arena(w);
      k.activate();
      w.setMusic('karden', 0.4);
    },
    // story helpers for the survival ending
    play(w, anim) { const k = BC.C4K.karden(w); if (k) { k.hold = anim; k.play(anim); } },
    leave(w) { const k = BC.C4K.karden(w); if (k && k.leave) k.leave(); },
    release(w) {   // the knight gets up; the arena opens
      const p = w.player;
      w.lock = null;
      w.clearMusic(2);
      if (p) { p.ctrl = true; p.script = null; p.inv = Math.max(p.inv, 30); if (p.state !== 'dead') p.setState('move'); }
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
