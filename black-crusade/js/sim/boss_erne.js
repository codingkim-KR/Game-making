/* The demon king (마왕): Erne, the hero of cycle 1, killed by the king and raised again by the cloned grail.

   Cycle 2's first meeting at the boundary (MJ B-VER-B01, cycle-2 variant): a 45 s survival encounter that
   BC.ERNE.encounter(w, opts) starts in the current room. He fights with the form the hero carried at the
   end of cycle 1 (BC.erneRecord().form -> sheet boss_erne_<long|great|rapier>, the player's own motions):
     A01 낯익은 서약베기 (oath, normal: every form parries)  long / great: the charged heavy; rapier: the flick
     A02 한걸음 단죄 (step, heavy: the great sword parries)  the point drops, then one fixed 6 m step-dash
     A03 공명 꺾기 (break, 15 s+, unblockable)  two plants: the floor's left half lights, then the right half
                                               0.65 s later; the cell around the centre (white lines) is safe
     A04 멈춘 처형 (execute, 30 s+, unblockable)  raised and held (the chest light shrinks), one 4.5 m chop
   Phase cues: 15 s he lowers the sword and listens; 30 s the chest light answers and he looks away.
   The resonance: at every oath's telegraph the knight's sword rings with his (sword_resonance; both tips
   shiver, the 'ring' fx); the first time it is loud (the music ducks). The plants of A03 ring out of tune.
   No HP defeat: the bar is the time left. Posture can break (stagger, pushed back 0.8 m).
   It ends after 45 s ('time') or when a hit would take the knight to 0 HP ('down': left at 1 HP), or by
   BC.ERNE.stop(w, reason) (a story event, e.g. a bell). Then he walks over, raises the sword over the knight,
   the swords ring, the sword stops; he looks away, steps back into the dark and is gone. No word.
   Flags: erne_met, erne_met_<reason>. Damage is absolute (def.atk2 = 1); tuned with tools/test/bossbot.js
   for Sein L6 (135 HP). Story API (BC.ERNE) at the bottom. */
'use strict';
(function (root) {
  const BC = root.BC;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const FX = 'boss_erne_fx';
  const FORMS = ['long', 'great', 'rapier'];
  const total = (sheet, a, fb) => BC.mobAnimTotal(sheet, a, fb);
  const sheetAn = (sheet, anim) => { const s = BC.ANIM_MOBS && BC.ANIM_MOBS[sheet]; return (s && s.anims && s.anims[anim]) || null; };

  // ================================================================ the record of cycle 1
  // js/view/cinema.js (BC.markCleared1) keeps 'blackcrusade.erne1' = {form, lineage} (+ BC.erne1Mem in memory)
  BC.ERNE1_KEY = BC.ERNE1_KEY || 'blackcrusade.erne1';
  BC.erneRecord = function () {
    let r = BC.erne1Mem || null;
    if (!r && typeof localStorage !== 'undefined') { try { r = JSON.parse(localStorage.getItem(BC.ERNE1_KEY) || 'null'); } catch (e) { r = null; } }
    const L = BC.LINEAGES || {}, keys = Object.keys(L);
    return {
      form: r && FORMS.indexOf(r.form) >= 0 ? r.form : 'long',
      lineage: r && L[r.lineage] ? r.lineage : (keys[0] || null),
    };
  };

  // ================================================================ where the two sword tips are
  function frameIdx(an, t) {
    let n = 0;
    for (const f of an.frames) n += f[1];
    const tt = an.loop ? t % n : Math.min(t, n - 1);
    let s = 0;
    for (let i = 0; i < an.frames.length; i++) { s += an.frames[i][1]; if (tt < s) return i; }
    return an.frames.length - 1;
  }
  // his broken blade's tip (the sheets carry it per frame)
  function erneTip(e) {
    const an = sheetAn(e.sheet, e.anim);
    const tp = an && an.tips && an.tips[frameIdx(an, Math.floor(e.animT))];
    return tp ? [e.b.x + e.face * tp[0], e.b.y + tp[1]] : [e.b.x + e.face * 22, e.b.y - 44];
  }
  // the knight's tip: from the sheet when the anim has tips (attacks, parry), else the guard / the trailing sword
  const GUARD_TIP = { long: [34, -37], great: [27, -51], rapier: [40, -33] };
  const LOW_TIP = { long: [-16, -8], great: [-22, -18], rapier: [-17, -5] };
  function knightTip(p) {
    if (!p) return null;
    const sd = BC.ANIM_KNIGHTS && BC.ANIM_KNIGHTS[p.sheet], an = sd && sd.anims && sd.anims[p.anim];
    const tp = an && an.tips && an.tips[frameIdx(an, Math.floor(p.animT || 0))];
    if (tp) return [p.b.x + p.face * tp[0], p.b.y + tp[1]];
    const g = (p.anim === 'run' || p.anim === 'walk' || p.anim === 'walk_slow' ? LOW_TIP : p.anim === 'idle' || p.anim === 'hurt' ? GUARD_TIP : null);
    const q = g ? g[p.form] || g.long : [12, -26];
    return [p.b.x + p.face * q[0], p.b.y + q[1]];
  }

  // ================================================================ small entities
  // an effect from boss_erne_fx (no hits): {anim, life, depth, alpha, follow: () => [x, y], dy}
  function efx(world, sp, x, y) {
    const sheet = sp.sheet || FX;
    return {
      world, efx: true, b: new BC.Body(x, y, 4, 4), face: sp.face || 1, sheet, anim: sp.anim, animT: 0,
      depth: sp.depth || 9, t: 0, life: sp.life || total(sheet, sp.anim, 30), alpha: sp.alpha != null ? sp.alpha : 1,
      get x() { return this.b.x; },
      tick() {
        this.t++; this.animT++;
        if (sp.follow) { const q = sp.follow(); if (q) { this.b.x = q[0]; this.b.y = q[1] + (sp.dy || 0); } }
        if (sp.fadeOut && this.t > this.life - sp.fadeOut) this.alpha = Math.max(0, (sp.alpha != null ? sp.alpha : 1) * (this.life - this.t) / sp.fadeOut);
        if (this.t >= this.life) { this.dead = true; this.remove = true; }
      },
    };
  }
  // warning shapes (the view's warning renderer): mark 'zone' (red band at y), 'line' (vertical; white: true)
  function ewarn(world, x, y, w, h, life, extra) {
    return Object.assign({
      world, warn: true, proj: true, b: new BC.Body(x, y, w, h), face: 1, t: 0, life, alpha: 0.5,
      tick() {
        this.t++;
        this.alpha = 0.35 + 0.35 * (0.5 + 0.5 * Math.sin(this.t * 0.45));
        if (this.t > this.life) { this.dead = true; this.remove = true; }
      },
    }, extra || {});
  }
  // a world-space hit from one of his hazards (survival: never below 1 HP; a hit that would be lethal ends it)
  function hazardHit(src, k, atk, box) {
    const w = src.world, p = w.player;
    if (!p || p.state === 'dead') return null;
    if (k && k.capInto) k.capInto(atk, atk.raw != null ? atk.raw : atk.dmg);
    const h0 = p.stats.hits;
    const r = w.enemyAttack(src, atk, box, { world: true });
    if (k && k.afterHit && p.stats.hits > h0) k.afterHit(atk);
    return r;
  }
  // A03 공명 꺾기: the floor answers each plant {zones: [[x0, x1], ..], at: [t, ..], y, dmg, owner}
  function ewaves(world, sp, x, y) {
    const k = sp.owner, gy = sp.y;
    const atks = sp.zones.map((z, i) => ({ dmg: sp.dmg, raw: sp.dmg, grade: 'unblockable', knock: 2.8, launch: -3.6, id: 'erne_wave#' + i }));
    return {
      world, trigger: true, b: new BC.Body(x, gy, 4, 4), face: 1, hitSet: new Set(), t: 0,
      get x() { return this.b.x; },
      tick() {
        this.t++;
        sp.zones.forEach(([x0, x1], i) => {
          const at = sp.at[i];
          if (this.t === at) {
            this.hitSet.clear();
            // 44 px sheets of light spread so the light covers exactly the floor that hurts
            const n = Math.max(1, Math.ceil((x1 - x0 - 4) / 40)), step = n > 1 ? (x1 - x0 - 44) / (n - 1) : 0;
            for (let j = 0; j < n; j++) k.fx('wave', n > 1 ? x0 + 22 + j * step : (x0 + x1) / 2, gy, { depth: 9 });
            world.event('erupt', { x: (x0 + x1) / 2, y: gy });
            world.event('shake', { mag: 2, t: 8 });
          }
          if (this.t >= at && this.t < at + 8 && x1 - x0 > 4) hazardHit(this, k, atks[i], [x0, gy - 26, x1 - x0, 26]);
        });
        if (this.t > sp.at[sp.at.length - 1] + 10) { this.dead = true; this.remove = true; }
      },
    };
  }
  Object.assign(BC.ENT = BC.ENT || {}, { erne_fx: efx, erne_waves: ewaves });

  // ================================================================ B-VER-B01 (cycle 2): the survival encounter
  const NOHURT = { emerge: 1, ending: 1, finisher: 1, resolve: 1, retreat: 1, dead: 1 };
  class ErneEncounter extends BC.Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.boss = true;
      this.opts = spec.opts || {};
      this.form = FORMS.indexOf(spec.form) >= 0 ? spec.form : BC.erneRecord().form;
      this.sheet = 'boss_erne_' + this.form;
      this.face = spec.face || -1;
      this.surviveT = Math.round((this.opts.surviveT || 0) * 60) || def.surviveT || 45 * 60;
      this.hp = this.hpMax = this.surviveT;          // the bar is the time left
      this.hz = []; this.actT = 0; this.campT = 0; this.sT = 0; this.sPhase = 1; this.ended = null;
      this.lastBreak = -9999; this.cuePending = null; this.lethalArm = false; this.oaths = 0;
      this.introT = this.opts.intro === false ? 0 : 96;
      this.alpha = this.introT ? 0 : 1;
      this.setState('emerge', this.introT ? 'walk_slow' : 'draw');
    }
    // ---- small helpers
    canAct() { return this.actT > (this.def.grace != null ? this.def.grace : 72); }   // 1.2 s safe start
    hurtbox() { return NOHURT[this.state] ? null : super.hurtbox(); }
    A(id) { return this.def.attacks.find(a => a.id === id); }
    ready(id) { return !(this.cds[id] > 0); }
    arenaX() { const L = this.world.lock; return L ? [L.x0, L.x1] : [0, this.world.room.pw]; }
    floorY() { return BC.groundY(this.world, this.b.x, this.b.y - 20); }
    track(e) {
      if (e) this.hz.push(e);
      if (this.hz.length > 48) this.hz = this.hz.filter(h => !(h.dead && h.remove));
      return e;
    }
    clearHazards() {
      for (const e of this.hz) if (!(e.spec && e.spec.keep)) { e.dead = true; e.remove = true; }
      this.hz = this.hz.filter(e => !e.dead);
      for (const e of this.world.ents) if (e.warn && !e.dead && e.mark && e.owner === this) { e.dead = true; e.remove = true; }
    }
    fx(anim, x, y, extra) { return this.track(this.world.spawn(Object.assign({ t: 'erne_fx', anim }, extra || {}), x, y)); }
    warnAt(mark, x, y, w, h, life, extra) {
      const e = ewarn(this.world, x, y, w, h, life, Object.assign({ mark, owner: this }, extra || {}));
      this.world.ents.push(e);
      return this.track(e);
    }
    // the knight hangs back at the arena's edge or on a ledge: the dash comes for him (anti-safe)
    campCheck() {
      const p = this.p;
      if (!p) return;
      const [x0, x1] = this.arenaX();
      const edge = p.b.x < x0 + 44 || p.b.x > x1 - 44 || p.b.y < this.b.y - 20;
      this.campT = edge && Math.abs(this.dx()) > 56 ? this.campT + 1 : 0;
    }
    // measured steps toward the knight (he never runs)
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
    // the two swords ring together: both tips shiver ('ring'); big: the first time, the music ducks
    resonate(big, onlyKnight) {
      const w = this.world, p = this.p;
      if (!p) return;
      const kt = knightTip(p);
      if (big) w.event('resonance', { x: kt[0], y: kt[1], vol: 0.9 });
      else w.event('sound', { id: 'sword_resonance', x: kt[0], opt: { vol: onlyKnight ? 0.2 : 0.3, rate: onlyKnight ? 0.84 : 1 } });
      const life = big ? 78 : 42;
      this.fx('ring', kt[0], kt[1] + 20, { life, depth: 11, dy: 20, follow: () => knightTip(this.p), fadeOut: 12, keep: true });
      if (!onlyKnight) { const et = erneTip(this); this.fx('ring', et[0], et[1] + 20, { life, depth: 11, dy: 20, follow: () => erneTip(this), fadeOut: 12, keep: true }); }
    }
    // darkness over the sprite (0 = none, 1 = a near-black silhouette): he comes out of the dark and goes back into it
    shade(k) {
      if (k <= 0.02) { this.tint = null; return; }
      const v = Math.round(255 * (1 - 0.82 * Math.min(1, k))), b = Math.min(255, v + 10);
      this.tint = (v << 16) | (v << 8) | b;
    }
    dustLine(n) {   // A02: the point drops, dust runs along the floor ahead of the front foot
      const b = this.b, gy = this.floorY();
      for (let i = 0; i < (n || 3); i++) this.world.event('land', { x: b.x + this.face * (16 + i * 22), y: gy, v: 2.6, dust: true });
    }

    // ---- the intro: out of the dark (walk_slow, fading in), then the draw to the guard
    s_emerge() {
      const b = this.b, n = this.introT;
      if (this.st === 1) this.fx('mist', b.x, this.floorY(), { depth: 11, alpha: 0.8, keep: true });
      if (this.st < n) {
        this.alpha = Math.min(1, this.st / 40);
        this.shade(1 - this.st / n);
        b.vx = this.face * 0.45; this.play('walk_slow', true);
        if (!this.groundAhead(b.x + this.face * (b.w / 2 + 4))) b.vx = 0;
        return;
      }
      b.vx = 0; this.alpha = 1; this.shade(0);
      if (this.st === n || this.anim !== 'draw') { this.face = sign(this.dx()) || this.face; this.play('draw'); }
      if (this.st >= n + total(this.sheet, 'draw', 30)) this.activate();
    }
    activate() {
      this.aggro = true; this.noticed = true; this.actT = 0; this.cd = 24; this.alpha = 1; this.shade(0);
      this.setState('chase', 'idle');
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
      if (this.aggro && !this.ended) this.actT++;
      super.tick();
      if (this.ended || !this.aggro) return;
      if (p && p.stats.hits > h0 && this.lethalArm) { this.afterHit({ lethal: true }); return; }
      this.sT++;
      this.hp = Math.max(1, this.surviveT - this.sT);
      const T1 = Math.round(this.surviveT / 3), T2 = Math.round(this.surviveT * 2 / 3);
      if (this.sT === T1) { this.sPhase = 2; this.cuePending = 'listen'; this.world.event('phase', { who: this, phase: 2 }); }
      if (this.sT === T2) { this.sPhase = 3; this.cuePending = 'chest'; this.world.event('phase', { who: this, phase: 3 }); }
      if (this.sT >= this.surviveT) this.endSurvival('time');
    }
    // hits land (sparks, posture) but take nothing: there is no HP to lose here
    takeHit(src, h) {
      if (this.ended || NOHURT[this.state]) return 'none';
      return super.takeHit(src, Object.assign({}, h, { dmg: 0 }));
    }
    postureDmg(n, src) {
      if (this.ended || NOHURT[this.state]) return false;
      const r = super.postureDmg(n, src);
      if (r) { this.clearHazards(); this.b.vx = -this.face * 3.5; this.world.event('shake', { mag: 2, t: 8 }); }   // pushed back 0.8 m
      return r;
    }
    die() { this.hp = 1; }
    clampLock() { if (this.state !== 'retreat') super.clampLock(); }

    // ---- the fight
    s_chase() {
      const p = this.p, b = this.b;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      if (this.cuePending) { const c = this.cuePending; this.cuePending = null; this.cue(c); return; }
      this.campCheck();
      const adx = Math.abs(this.dx());
      if (this.cd <= 0 && this.canAct()) {
        let pick = null;
        if (this.sPhase >= 2 && this.ready('break') && this.sT - this.lastBreak > 420) pick = this.A('break');
        else if (this.campT > 110 && this.ready('step') && adx > 50) { pick = this.A('step'); this.campT = 0; }
        else if (adx < 88) {
          const r = this.rng();
          pick = this.sPhase >= 3 && this.ready('execute') && r < 0.45 ? this.A('execute') : this.ready('step') && r > 0.72 ? this.A('step') : this.A('oath');
        }
        else if (adx < 200 && this.ready('step')) pick = this.A('step');
        if (pick) { if (pick.id === 'break') this.lastBreak = this.sT; this.startAttack(pick); return; }
      }
      this.stepToward(42);
    }
    // the last third presses harder: shorter breaths between the attacks
    endAttack() { super.endAttack(); if (this.sPhase >= 3) this.cd = Math.min(this.cd, this.def.rest3 != null ? this.def.rest3 : this.cd); }
    // phase cues: 15 s the sword lowered, the head tilted (the knight's sword hums); 30 s the chest answers
    cue(anim) {
      this.atk = null; this.tele = 0; this.armor = false;
      this.cueT = total(this.sheet, anim, 60);
      this.setState('cue', anim);
      if (anim === 'listen') this.resonate(false, true);
      if (anim === 'chest') this.world.event('sound', { id: 'core_pulse', x: this.b.x, opt: { vol: 0.55, rate: 0.82 } });
    }
    s_cue() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= (this.cueT || 60)) { this.cd = Math.max(this.cd, 16); this.setState('chase'); }
    }
    // A01: at the telegraph the knight's sword answers his
    oathTick(t, a) { if (t === a.tele) this.resonate(this.oaths++ === 0); }
    stepTick(t, a) { if (t === a.tele) this.dustLine(3); }
    // A03: the left half of the floor lights on the first plant, the right half on the second; the cell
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
      this.track(w.spawn({ t: 'erne_waves', owner: this, zones, at: [t1 + 1, t2 + 1], y: gy, dmg: this.atkPow * this.def.dmgWave }, c, gy));
    }
    // the plants ring out of tune: two resonances a little apart in pitch
    breakTick(t, a) {
      for (const win of a.acts) {
        if (t !== win[0]) continue;
        const x = this.b.x;
        this.world.event('sound', { id: 'sword_resonance', x, opt: { vol: 0.36, rate: 0.9 } });
        this.world.event('sound', { id: 'sword_resonance', x, opt: { vol: 0.3, rate: 1.07 } });
      }
    }
    executeTick(t, a) {
      if (t !== a.acts[0][0] + 4) return;
      const b = this.b, gy = this.floorY();
      this.world.event('shake', { mag: 4, t: 14 });
      this.world.event('break', { x: b.x + this.face * 44, y: gy - 6 });
      for (let i = 0; i < 2; i++) this.fx('wave', b.x + this.face * (38 + 42 * i), gy, { depth: 9 });
    }

    // ---- the end: the raised sword stops over the knight; he looks away and steps back into the dark
    endSurvival(reason) {
      if (this.ended) return;
      this.ended = reason || 'event';
      const w = this.world, g = w.game, p = this.p;
      this.atk = null; this.tele = 0; this.armor = false; this.hopping = false; this.broken = 0; this.cuePending = null;
      this.alpha = 1; this.shade(0);
      this.clearHazards();
      this.hideBar = true;
      this.scripted = true;               // keeps moving during the retreat story's letterbox
      g.flags.erne_met = true;
      g.flags['erne_met_' + this.ended] = true;
      if (p) {
        if (p.state === 'dead') { p.hp = 1; p.setState('idle'); }
        if (this.ended === 'down') p.hp = 1;
        p.inv = Math.max(p.inv, 60);
        p.ctrl = false; p.b.vx = 0;
        p.script = { anim: this.ended === 'down' ? 'collapse' : 'kneel' };
      }
      w.event('phase', { who: this, phase: 'end', reason: this.ended });
      w.setMusic(null, 2.5);
      w.startStory('erne_retreat', { endStory: this.opts.endStory || null, reason: this.ended });
      this.setState('ending', 'idle');
    }
    s_ending() {
      const b = this.b, p = this.p;
      b.vx = approach(b.vx, 0, 0.3);
      if (this.st < 30 || !p) { this.play('idle', true); return; }
      const side = sign(b.x - p.b.x) || -p.face || 1;
      const want = p.b.x + side * 30;
      if (Math.abs(want - b.x) > 3 && this.st < 330 && this.groundAhead(b.x + sign(want - b.x) * (b.w / 2 + 4))) {
        this.face = sign(want - b.x); b.vx = this.face * (this.def.walk || 0.6); this.play('walk', true); return;
      }
      b.vx = 0;
      this.face = sign(p.b.x - b.x) || this.face;
      this.setState('finisher', 'finisher_hold');
    }
    s_finisher() {
      this.b.vx = 0;
      this.play('finisher_hold', true);
      if (this.st >= 54) { this.resonate(true); this.setState('resolve', 'pause'); }
    }
    s_resolve() {
      this.b.vx = 0;
      const n1 = total(this.sheet, 'pause', 66), n2 = n1 + total(this.sheet, 'look_away', 80);
      if (this.st === n1) this.play('look_away');
      if (this.st >= n2 + 24) { this.face = sign(this.dx()) || this.face; this.setState('retreat', 'backstep'); }
    }
    s_retreat() {   // backwards, still facing the knight; then he turns and the dark takes him
      const b = this.b, n = 72;
      if (this.st < n) { b.vx = -this.face * 0.5; this.play('backstep', true); this.shade(0.45 * this.st / n); return; }
      if (this.st === n) this.face = -this.face;
      b.vx = this.face * 0.45;
      this.play('walk_slow', true);
      const k = (this.st - n) / 96;
      this.shade(0.45 + 0.55 * k);
      this.alpha = Math.max(0, Math.min(1, 1 - (k - 0.3) / 0.7));
      if (this.st === n + 18) this.fx('mist', b.x + this.face * 8, this.floorY(), { depth: 11, alpha: 0.9, keep: true });
      if (this.st >= n + 100) this.gone();
    }
    gone() {
      const w = this.world;
      this.dead = true; this.remove = true;
      // the retreat story (BC.STORY.erne_retreat) hands control back; without one (headless) it happens here
      if (!w.cutscene) {
        const nx = this.opts.endStory;
        BC.ERNE.release(w);
        if (nx) w.startStory(nx, { reason: this.ended });
      }
    }
  }
  BC.ErneEncounter = ErneEncounter;

  // ================================================================ story API
  // BC.ERNE.encounter(w, opts) starts the encounter in the current room and returns him (tag 'erne').
  //   opts.endStory  story id started once he is gone (ctx {reason}); default: the built-in beat (letterbox
  //                  while he leaves, then control returns)
  //   opts.form      'long' | 'great' | 'rapier' (default: BC.erneRecord().form)
  //   opts.arena     {x0, x1} in tiles (default room.def.arena, else 30 tiles around the knight)
  //   opts.x         where he steps out (px; default 170 px from the knight, on the side with more room)
  //   opts.intro     false: no walk out of the dark (he draws at once)
  //   opts.surviveT  seconds (default 45); opts.music (default 'boss_demon_erne')
  // BC.ERNE.stop(w, reason) ends it now (a story event: 'bell', ...; flag erne_met_<reason>).
  // BC.ERNE.boss(w) / active(w); BC.ERNE.release(w) drops the lock, the music override and the knight's script.
  BC.ERNE = Object.assign(BC.ERNE || {}, {
    record: () => BC.erneRecord(),
    boss(w) { return w.findTag('erne'); },
    active(w) { const e = BC.ERNE.boss(w); return !!(e && !e.ended); },
    arena(w, a) {
      const T = BC.T, room = w.room, p = w.player;
      a = a || room.def.arena;
      if (a) return { x0: a.x0 * T, x1: a.x1 * T, cam: true };
      const span = Math.min(room.pw, 30 * T), x0 = clamp(Math.round(p.b.x - span / 2), 0, room.pw - span);
      return { x0, x1: x0 + span, cam: true };
    },
    encounter(w, opts) {
      opts = Object.assign({}, opts || {});
      const old = BC.ERNE.boss(w);
      if (old) return old;
      const p = w.player, L = BC.ERNE.arena(w, opts.arena);
      let x = opts.x;
      if (x == null) {
        const side = p.b.x - L.x0 < L.x1 - p.b.x ? 1 : -1;
        x = clamp(p.b.x + side * 170, L.x0 + 30, L.x1 - 30);
      }
      const y = BC.groundY(w, x, p.b.y - 30);
      const e = w.spawn({ t: 'enemy', k: 'erne_encounter', tag: 'erne', form: opts.form, opts, face: sign(p.b.x - x) || -1 }, x, y);
      if (!e) return null;
      w.lock = L;
      w.setMusic(opts.music || 'boss_demon_erne', 0.6);
      return e;
    },
    stop(w, reason) { const e = BC.ERNE.boss(w); if (e && e.endSurvival && !e.ended) e.endSurvival(reason || 'event'); },
    release(w, keepMusic) {
      const p = w.player;
      w.lock = null;
      if (!keepMusic) w.clearMusic(2);
      if (p) { p.ctrl = true; p.script = null; p.inv = Math.max(p.inv, 30); if (p.state !== 'dead') p.setState('move'); }
    },
  });

  // the built-in retreat beat: letterbox while he leaves; then the chapter's story (ctx.endStory) or control back
  BC.STORY.erne_retreat = (st, ctx) => [
    { letterbox: true, hud: false },
    { until: w => !BC.ERNE.boss(w) },
    { wait: 700 },
    { do: w => {
      const nx = ctx && ctx.endStory;
      if (nx) { w.lock = null; w.startStory(nx, { reason: ctx.reason }); }
      else BC.ERNE.release(w);
    } },
  ];
})(typeof window !== 'undefined' ? window : globalThis);
