/* Content enemies: BC.Mob (the behaviour base every enemy in js/data/enemies.js uses), the chapter-1
   bosses (Rowen's spar, Morg, Raul) and the small hazard entities they spawn.

   Attack timing comes from the sprite sheet (BC.ANIM_MOBS[sheet].anims[anim]: hit / hits / box /
   shoot) when the sheet has that animation, otherwise from the attack's fallback
   `fb: [windup, active, recovery]` in ticks (MJ's design data × 60) or `fbHits: [[t0, t1], ...]` +
   `fbTotal` for multi-hit moves. Lunges / hops / shots are timed relative to the first active tick,
   so they stay right when the art's timing replaces the fallback. Damage values are absolute
   (def.atk = 1, attack.dmg = MJ's damage). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;

  function sheetAnim(sheet, anim) {
    const s = BC.ANIM_MOBS && BC.ANIM_MOBS[sheet];
    return s && s.anims && s.anims[anim] || null;
  }
  BC.mobHasAnim = (sheet, anim) => !!sheetAnim(sheet, anim);
  BC.mobAnimTotal = (sheet, anim, fallback) => {
    const an = sheetAnim(sheet, anim);
    return an ? an.frames.reduce((n, f) => n + f[1], 0) : fallback;
  };

  // ---------------------------------------------------------------- attack timing
  const tcache = {};
  BC.mobTiming = function (def, a, sheetKey) {
    const sk = sheetKey || def.sheet;
    const key = (def.id || '') + '|' + sk + '|' + a.id;
    if (tcache[key]) return tcache[key];
    const an = sheetAnim(sk, a.anim || a.id);
    const info = Object.assign({}, a);
    if (an && an.frames.length && (an.hit || an.hits)) {
      const d = an.frames.map(f => f[1]);
      const starts = []; let t = 0;
      for (const x of d) { starts.push(t); t += x; }
      const win = h => [starts[Math.min(h[0], d.length - 1)], h[1] < d.length ? starts[h[1]] : t];
      info.acts = (an.hits || [an.hit]).map(win);
      info.total = t;
      // the art's box is the weapon's own sweep: pad it a little so near misses read as hits
      if (an.box && !a.ownBox && !a.boxes) { const b = an.box; info.box = [b[0] - 2, b[1] - 4, b[2] + 4, b[3] + 8]; }
      if (an.shoot) { info.shootAt = starts[Math.min(an.shoot[0], d.length - 1)]; info.muzzle = [an.shoot[1], an.shoot[2]]; }
      info.fromSheet = true;
    } else {
      const fb = a.fb || [36, 10, 40];
      if (a.fbHits) { info.acts = a.fbHits.map(h => [h[0], h[1]]); info.total = a.fbTotal || (a.fbHits[a.fbHits.length - 1][1] + fb[2]); }
      else { info.acts = [[fb[0], fb[0] + fb[1]]]; info.total = fb[0] + fb[1] + fb[2]; }
    }
    info.act = [info.acts[0][0], info.acts[info.acts.length - 1][1]];
    if (a.tele == null) info.tele = Math.max(0, info.acts[0][0] - (a.grade === 'unblockable' ? 22 : a.grade === 'heavy' ? 18 : 14));
    tcache[key] = info;
    return info;
  };

  const NOHURT = { dormant: 1, lurk: 1, yield: 1, stop: 1, kneel: 1 };

  // ================================================================ BASE
  class Mob extends BC.Enemy {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.atkObjs = [];
      this.flinches = [];
      this.armorT = 0;
      this.swings = 0;           // attacks since the last reset (Raul's two-swords rule, the copper target...)
      this.pGroundT = 0;         // how long the knight has stood on the ground (ambushers wait for it)
      this.blocks = 0;
      if (def.anims && def.anims.broken === undefined && BC.mobHasAnim(def.sheet, 'stagger')) def.anims.broken = 'stagger';
      if (def.startState && !spec.state) this.setState(def.startState, def.startAnim || 'idle');
      if (this.state === 'lurk') this.alpha = 0;
    }
    get dormant() { return this.state === 'dormant'; }
    // ------------------------------------------------ helpers
    ally(kind, dist, side) {   // nearest living ally (of a kind), optionally only on one side of this mob
      let best = null, bd = dist || 200;
      for (const e of this.world.ents) {
        if (e === this || !e.enemy || e.dead || e.state === 'dead' || (kind && e.kind !== kind)) continue;
        const d = e.b.x - this.b.x;
        if (side && sign(d) !== side) continue;
        if (Math.abs(d) < bd && Math.abs(e.b.y - this.b.y) < 60) { best = e; bd = Math.abs(d); }
      }
      return best;
    }
    alone() { return !this.ally(null, 220); }
    playerBehind() { return Math.abs(this.dx()) > 4 && sign(this.dx()) !== this.face; }
    onScreen() { return Math.abs(this.dx()) < BC.VW / 2 - 24 && Math.abs(this.dy()) < BC.VH / 2 - 10; }
    canAct() { return this.world.roomT > (this.def.grace != null ? this.def.grace : 75); }
    guardEdge() {
      const b = this.b;
      if (!b.ground || !b.vx || this.def.fly || this.hopping) return;
      const ahead = b.x + sign(b.vx) * (b.w / 2 + Math.abs(b.vx) + 2);
      if (!this.groundAhead(ahead)) b.vx = 0;
    }
    clampLock() {   // bosses stay inside the arena
      const L = this.world.lock, b = this.b;
      if (!L || !this.boss) return;
      const lo = L.x0 + b.w / 2, hi = L.x1 - b.w / 2;
      if (b.x < lo) { b.x = lo; if (b.vx < 0) b.vx = 0; }
      if (b.x > hi) { b.x = hi; if (b.vx > 0) b.vx = 0; }
    }
    hurtbox() { return NOHURT[this.state] ? null : super.hurtbox(); }
    say(text, ms) {   // a short line over the head during play (the UI's bark bubble); t = duration in ms
      ms = ms || Math.max(1800, 900 + text.length * 90);
      this.world.event('bark', { who: this, text, t: ms, ms, x: this.b.x, y: this.b.y - this.b.h - 6 });
    }

    tick() {
      if (this.armorT > 0) this.armorT--;
      const p = this.p;
      this.pGroundT = p && p.b.ground ? this.pGroundT + 1 : 0;
      super.tick();
      this.clampLock();
    }

    // ------------------------------------------------ shields
    guarding(p, mi) {
      const g = this.def.guard;
      if (!g || this.shieldBroken) return false;
      if (!(this.state === 'chase' || this.state === 'idle' || this.state === 'patrol' || this.state === 'guard' || (g.inAttack && this.state === 'attack' && this.st - 1 < this.atk.acts[0][0] - 6))) return false;
      if (mi && mi.pogo) return false;                                   // from above
      if (sign(p.b.x - this.b.x) !== this.face) return false;          // behind the shield
      if (p.b.y < this.b.y - this.b.h + 4) return false;               // over the rim
      this.blocks++;
      if (g.counter && this.blocks >= g.counter) { this.blocks = 0; this.wantCounter = true; this.cd = Math.min(this.cd, 6); }
      return true;
    }
    postureDmg(n, src) {
      if (this.def.exposedMul && this.state === 'exposed') n *= this.def.exposedMul;
      const r = super.postureDmg(n, src);
      if (r && this.def.guard && this.def.guard.breaks && !this.shieldBroken) {
        this.shieldBroken = true;
        this.world.event('shield_drop', { who: this, x: this.b.x + this.face * 8, y: this.b.y - 20 });
        if (BC.mobHasAnim(this.sheet, 'guardbreak')) this.play('guardbreak');
      }
      return r;
    }

    // ------------------------------------------------ states
    s_idle() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      this.play('idle', true);
      if (this.def.patrol && !this.aggro) { this.setState('patrol'); return; }
      if (this.aggro || this.canSee()) { this.aggro = true; this.setState('chase'); this.notice(); }
    }
    s_patrol() {
      super.s_patrol();
      if (this.state === 'chase') this.notice(true);
    }
    notice(already) {
      if (this.noticed) return;
      this.noticed = true;
      if (!already) this.world.event('notice', { who: this, x: this.b.x, y: this.b.y - this.b.h, voice: this.def.voice });
    }
    attackOptions(adx, dy) {
      const behind = this.playerBehind();
      return (this.def.attacks || []).filter(a => adx >= a.range[0] && adx <= a.range[1] && Math.abs(dy) <= (a.ry || 40) &&
        !(this.cds[a.id] > 0) && (!a.phase || a.phase <= (this.phase || 1)) && (!a.cond || a.cond(this)) &&
        (!a.onScreen || this.onScreen()) && (a.behind ? behind : (!behind || a.anySide)));
    }
    pickAttack(opts) {
      if (this.wantCounter) {   // a shield that just took two hits answers with its counter
        const c = opts.find(a => a.counter);
        this.wantCounter = false;
        if (c) return c;
      }
      const wOf = a => typeof a.w === 'function' ? a.w(this) : (a.w || 1);
      const tot = opts.reduce((s, a) => s + wOf(a), 0);
      let r = this.rng() * tot;
      for (const a of opts) { r -= wOf(a); if (r <= 0) return a; }
      return opts[opts.length - 1];
    }
    // at most one melee and one ranged attacker swing at once; windups start at least 24 ticks apart
    takeToken(a) {
      if (this.boss) return true;
      const role = a.role || this.def.role || 'melee', w = this.world;
      for (const e of w.ents) {
        if (e === this || !e.enemy || e.dead || e.state !== 'attack' || !e.atk || e.boss) continue;
        const r2 = e.atk.role || e.def.role || 'melee';
        if (r2 === role && e.st - 1 < e.atk.act[1]) return false;
      }
      if (w._mobAtkT != null && w.tick - w._mobAtkT < 24) return false;
      w._mobAtkT = w.tick;
      return true;
    }
    s_chase() {
      const def = this.def, b = this.b, p = this.p;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      // attacks first (some only make sense with the knight behind: rear fans, both-side sweeps)
      if (this.cd <= 0 && this.canAct() && (!def.landWait || this.pGroundT >= def.landWait)) {
        const opts = this.attackOptions(adx, this.dy());
        if (opts.length) {
          const a = this.pickAttack(opts);
          if (this.takeToken(a)) { this.startAttack(a); return; }
          this.cd = 8 + Math.floor(this.rng() * 16);
        }
      }
      // slow turners (spear, crawler, drill): jumping over them costs them time
      if (sign(dx) && sign(dx) !== this.face) {
        if (def.turnDelay && adx > 8) { this.setState('turn', def.anims && def.anims.turn || 'idle'); return; }
        this.face = sign(dx);
      }
      const want = typeof def.keep === 'function' ? def.keep(this) : (def.keep != null ? def.keep : 24);
      let mv = 0;
      if (adx > want + 8) mv = sign(dx);
      else if (adx < want - 14 && def.backoff) mv = -sign(dx);
      if (def.immobile) mv = 0;
      if (mv && !def.fly && !this.groundAhead(b.x + mv * (b.w / 2 + 4))) mv = 0;
      if (mv && Math.abs(b.x + mv * 8 - this.home) > (def.leash || 420) && sign(this.home - b.x) !== mv) mv = 0;
      const far = def.walkFar != null && adx > def.walkFar;
      const back = mv !== 0 && mv === -sign(dx);
      const spd = back || far ? (def.walk || def.speed * 0.5) : (def.advance && def.advance(this) === false ? (def.walk || def.speed * 0.5) : def.speed);
      b.vx = approach(b.vx, mv * spd, def.acc || 0.25);
      this.guardEdge();
      const an = def.anims || {};
      this.play(Math.abs(b.vx) > 0.25 ? (back || far || spd < def.speed ? (an.walk || 'walk') : (an.run || 'walk')) : (an.idle || 'idle'), true);
      if (!this.canSee() && adx > (def.sight || 170) * 1.6) { this.aggro = false; this.noticed = false; this.setState('idle'); }
    }
    s_turn() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st >= (this.def.turnDelay || 20)) { this.face = sign(this.dx()) || -this.face; this.setState('chase'); }
    }
    s_hurt() {
      this.b.vx = approach(this.b.vx, 0, 0.25);
      this.guardEdge();
      if (this.st >= (this.hurtT || 14)) this.setState(this.aggro ? 'chase' : 'idle');
    }
    s_stagger() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      this.guardEdge();
      if (this.st >= this.staggerT) {
        this.broken = 0;
        if (this.post >= this.postMax) this.post = this.postMax * 0.3;
        if (this.def.afterStagger === 'backstep') { this.backHold = 40; this.setState('backstep'); }
        else this.setState('chase');
      }
    }
    // short hop back (spear after a thrust, a cadet whose first cut was parried)
    s_backstep() {
      const b = this.b, n = BC.mobAnimTotal(this.sheet, 'backstep', 18);
      if (this.st === 1) { b.vx = -this.face * (this.def.backV || 2.2); this.play(BC.mobHasAnim(this.sheet, 'backstep') ? 'backstep' : 'walk'); }
      b.vx = approach(b.vx, 0, 0.1);
      this.guardEdge();
      if (this.st >= n + (this.backHold || 0)) { this.backHold = 0; this.setState('chase'); }
    }
    // deserters fall back behind a shield-bearer after one cut
    s_regroup() {
      const b = this.b, al = this.regroupTo;
      if (!al || al.dead || al.state === 'dead' || this.st > 70 || !this.p) { this.setState('chase'); return; }
      const tx = al.b.x - sign(this.dx()) * 24;
      const d = tx - b.x;
      b.vx = approach(b.vx, Math.abs(d) > 5 ? sign(d) * (this.def.speed || 1.2) : 0, 0.25);
      this.face = sign(this.dx()) || this.face;
      this.guardEdge();
      this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
      if (Math.abs(d) <= 5) { this.cd = Math.max(this.cd, 40); this.setState('chase'); }
    }
    // crossbow: always the full reload after a shot
    s_reload() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 1) this.world.event('reload', { who: this, x: this.b.x, y: this.b.y - 30 });
      this.play(BC.mobHasAnim(this.sheet, 'reload') ? 'reload' : 'idle', true);
      if (this.st >= (this.def.reloadT || 84)) this.setState('chase');
    }
    // ambushers: invisible until the knight is close, then 1.1 s of warning (dust, scraping, a shape)
    s_lurk() {
      this.alpha = 0; this.b.vx = 0;
      const p = this.p;
      if (p && p.state !== 'dead' && Math.abs(this.dx()) < (this.def.ambushR || 96) && Math.abs(this.dy()) < 56) {
        this.face = sign(this.dx()) || this.face;
        this.setState('signal', this.def.anims && this.def.anims.emerge || 'idle');
      }
    }
    s_signal() {
      const b = this.b;
      b.vx = 0;
      this.alpha = Math.min(1, this.st / 50);
      if (this.st % 14 === 1) this.world.event('land', { x: b.x + (this.rng() - 0.5) * 24, y: b.y, v: 3.4, dust: true });
      if (this.st === 2) this.world.event('rattle', { who: this, x: b.x, y: b.y - 10 });
      if (this.st === 24) this.notice();
      if (this.st >= (this.def.signalT || 66)) { this.alpha = 1; this.aggro = true; this.cd = 16; this.setState('chase'); }
    }
    // copper target: after two swings it shows its lock and stops (posture damage ×2)
    s_exposed() {
      this.b.vx = 0;
      this.play(BC.mobHasAnim(this.sheet, 'exposed') ? 'exposed' : 'idle', true);
      if (this.st >= (this.def.exposedT || 90)) { this.swings = 0; this.setState('chase'); }
    }

    // ------------------------------------------------ attacks
    startAttack(a) {
      const info = BC.mobTiming(this.def, a, this.sheet);
      this.atk = info; this.hitSet.clear(); this.dodgedSet = null;
      this.atkObjs = [];
      this.hopping = false;
      this.face = sign(this.dx()) || this.face;
      if (a.behind) this.face = -this.face;      // rear attacks keep the back to the knight
      this.armor = !!info.armor;
      this.setState('attack', info.anim || info.id);
      this.swings++;
      if (info.onStart) info.onStart(this, info);
      if (this.def.onAttack) this.def.onAttack(this, info);
    }
    atkObj(a, i) {
      if (!this.atkObjs[i]) {
        const dmg = this.atkPow * (a.dmgs ? a.dmgs[i] : (a.dmg || 1));
        this.atkObjs[i] = { dmg: this.capDmg(dmg), grade: a.grade || 'normal', knock: a.knock || 2.4, launch: a.launch, id: a.id + (i ? '#' + i : '') };
      }
      const o = this.atkObjs[i];
      if (this.def.nonlethal) o.dmg = this.capDmg(this.atkPow * (a.dmgs ? a.dmgs[i] : (a.dmg || 1)));
      return o;
    }
    capDmg(dmg) {   // sparring partners never take the knight below 1 HP
      if (!this.def.nonlethal) return dmg;
      const p = this.p, def = (p && p.prog && p.prog.def) || 0;
      return Math.max(0, Math.min(dmg, Math.floor((p.hp - 2) * (100 + def) / 100)));
    }
    s_attack() {
      const a = this.atk, b = this.b, t = this.st - 1;
      if (!a) { this.setState('chase'); return; }
      const w0 = a.acts[0][0];
      if (!a.behind && a.turn !== false && t < w0 - (a.lockFace != null ? a.lockFace : 10)) this.face = sign(this.dx()) || this.face;
      if (t === a.tele) {
        this.tele = 16; this.teleGrade = a.grade || 'normal';
        const at = a.teleAt ? a.teleAt(this) : null;
        this.world.event('tele', at ? { grade: this.teleGrade, x: at[0], y: at[1] } : { who: this, grade: this.teleGrade, x: b.x + this.face * 6, y: b.y - b.h * 0.8 });
        if (a.grade === 'heavy' || a.grade === 'unblockable' || this.def.commitArmor) this.armor = true;   // committed
      }
      if (this.tele > 0) this.tele--;
      if (b.ground && !this.hopping) b.vx = approach(b.vx, 0, a.fric || 0.35);
      if (a.lunge) for (const [dt, v] of a.lunge) if (t === w0 + dt) b.vx = this.face * v;
      if (a.lungeEach) for (const wv of a.acts) if (t === wv[0] + a.lungeEach[0]) b.vx = this.face * a.lungeEach[1];
      if (a.hop) for (const [dt, vy, vx] of a.hop) if (t === w0 + dt) { b.vy = vy; if (vx != null) b.vx = this.face * vx; this.hopping = true; b.ground = false; }
      if (a.track && t < w0 - (a.trackStop != null ? a.trackStop : 12)) {
        const dx = this.dx();
        b.vx = approach(b.vx, Math.abs(dx) > (a.trackTo || 30) ? sign(dx) * a.track : 0, 0.2);
      }
      if (this.hopping && b.ground && t > w0 + 2) { this.hopping = false; b.vx *= 0.3; }
      for (let i = 0; i < a.acts.length; i++) {
        const wv = a.acts[i];
        if (t === wv[0]) {
          if (i > 0) this.hitSet.clear();
          this.world.event('eslash', { who: this, grade: a.grade || 'normal', kind: a.kind, x: b.x + this.face * 10, y: b.y - b.h * 0.6, big: !!this.def.big, id: a.id });
        }
        const last = i === a.acts.length - 1;
        const live = (t >= wv[0] && t < wv[1]) || (last && a.activeWhileFast && t >= wv[0] && Math.abs(b.vx) >= a.activeWhileFast);
        if (live) {
          const box = a.boxes ? a.boxes[i] : a.box;
          if (box) this.world.enemyAttack(this, this.atkObj(a, i), typeof box === 'function' ? box(this) : box);
        }
      }
      if (a.proj && t === (a.shootAt != null ? a.shootAt : w0) + (a.proj.dt || 0)) this.fire(a, a.proj);
      if (a.onTick) a.onTick(this, t, a);
      this.guardEdge();
      if (t + 1 >= a.total) this.endAttack();
    }
    endAttack() {
      const a = this.atk;
      this.cd = a.rest != null ? a.rest : (this.def.rest != null ? this.def.rest : 30);
      if (a.cd) this.cds[a.id] = a.cd;
      this.lastAtk = a.id;
      this.atk = null; this.armor = false; this.hopping = false; this.tele = 0;
      const next = a.next || this.def.after || 'chase';
      const st = typeof next === 'function' ? next(this) : next;
      this.setState(st || 'chase', st && st !== 'chase' && st !== 'idle' && BC.mobHasAnim(this.sheet, st) ? st : null);
    }
    fire(a, pj) {
      const p = this.p, b = this.b;
      const mz = a.muzzle || [pj.ox != null ? pj.ox : 12, pj.oy != null ? pj.oy : -28];
      const sx = b.x + this.face * mz[0], sy = b.y + mz[1];
      let vx = this.face * (pj.speed || 4), vy = 0;
      if (pj.aim && p) {
        const tx = p.b.x, ty = p.b.y - 22;
        const d = Math.hypot(tx - sx, ty - sy) || 1;
        vx = (tx - sx) / d * pj.speed; vy = (ty - sy) / d * pj.speed;
        if (sign(vx) !== this.face) vx = this.face * Math.abs(vx);
      }
      const pr = this.world.spawn({ t: 'proj', kind: pj.kind || 'bolt', dmg: this.atkPow * (pj.dmg != null ? pj.dmg : a.dmg || 1), grade: pj.grade || a.grade || 'normal', vx, vy, grav: pj.grav || 0, owner: this, life: pj.life || 140 }, sx, sy);
      if (pr && pj.sheet) { pr.sheet = pj.sheet; pr.anim = pj.anim || 'idle'; }
      this.world.event('shoot', { who: this, kind: pj.kind || 'bolt', x: sx, y: sy });
      return pr;
    }

    // ------------------------------------------------ damage
    takeHit(src, h) {
      if (this.state === 'dead' || NOHURT[this.state]) return 'none';
      // no stun-lock: after two flinches inside a second, further light hits only push for a while
      const now = this.world.tick;
      this.flinches = this.flinches.filter(t => now - t < 60);
      const prevArmor = this.armor;
      if (this.armorT > 0 || this.flinches.length >= 2) this.armor = true;
      const was = this.state;
      const r = super.takeHit(src, h);
      if (this.state === 'hurt' && was !== 'hurt') { this.flinches.push(now); if (this.flinches.length >= 2) this.armorT = 50; }
      this.armor = this.state === 'attack' ? prevArmor : false;
      return r;
    }
    onParried(p, atk) {
      const W = BC.WEAPONS[p.form] || BC.WEAPONS.long;
      const post = (this.def.parryPost || 1) * (W.post * 2.2 + 12);
      if (this.postureDmg(post, p)) return;
      if (this.def.onParried && this.def.onParried(this, p) === false) return;
      // a multi-hit sequence keeps going: each beat is parried on its own
      if (this.atk && this.atk.acts.length > 1 && this.st - 1 < this.atk.acts[this.atk.acts.length - 1][0]) return;
      if (this.def.poise === 2 && !this.def.parryStagger) { this.cd = Math.max(this.cd, 20); return; }
      this.atk = null; this.armor = false; this.tele = 0; this.hopping = false;
      this.staggerT = this.def.parryT || 34;
      this.setState('stagger', 'hurt');
      this.b.vx = -this.face * 1.6;
    }
    die(src) {
      const def = this.def, g = this.world.game;
      this.atk = null; this.tele = 0; this.armor = false; this.hopping = false;
      const da = def.deathAnim && BC.mobHasAnim(this.sheet, def.deathAnim) ? def.deathAnim : 'death';
      this.setState('dead', da);
      if (def.nonlethal) {
        this.world.event('yield', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2 });
        if (def.onDie) def.onDie(this);
        return;
      }
      const exp = def.exp != null ? def.exp : 10, coins = def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      if (coins) g.prog.coin = (g.prog.coin || 0) + coins;
      this.world.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin: coins, boss: this.boss, elite: this.elite });
      BC.checkLevel && BC.checkLevel(this.world);
      if (def.onDie) def.onDie(this);
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
    }
    s_dead() {
      this.b.vx = approach(this.b.vx, 0, 0.2);
      if (this.def.revive && this.st > this.def.revive) { this.revive(); return; }
      if (this.st > (this.def.corpse || 70)) { this.dead = true; this.remove = true; }
    }
    revive() {
      this.hp = this.hpMax; this.post = 0; this.broken = 0; this.swings = 0;
      this.atk = null; this.tele = 0; this.flash = 0; this.aggro = false; this.noticed = false;
      this.setState('idle', 'idle');
      this.world.event('revive', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2 });
    }
  }
  BC.Mob = Mob;

  // ================================================================ hazard entities
  // Warning shapes have no art yet: they carry proj:true so the view's placeholder draws them in the
  // attack-warning colour, and warn:true so a later renderer can draw them properly.
  function warnEnt(world, x, y, w, h, life, extra) {
    return Object.assign({
      world, warn: true, proj: true, b: new BC.Body(x, y, w, h), face: 1, t: 0, life, alpha: 0.5,
      tick() {
        this.t++;
        this.alpha = 0.35 + 0.35 * (0.5 + 0.5 * Math.sin(this.t * 0.45));
        if (this.t > this.life) { this.dead = true; this.remove = true; }
      },
    }, extra || {});
  }
  // landing shadow for a falling chunk; {life}
  function marker(world, sp, x, y) {
    world.event('tele', { grade: 'unblockable', x, y: y - 2 });
    return warnEnt(world, x, y, sp.w || 26, 3, sp.life || 40, { mark: 'shadow' });
  }
  // a thrown harness chunk: falls along its arc, bursts where it lands (unblockable)
  function rock(world, sp, x, y) {
    return {
      world, rock: true, b: new BC.Body(x, y, 12, 12), face: sign(sp.vx) || 1, sheet: sp.sheet || 'fx_debris', anim: sp.anim || 'spin', animT: 0,
      vx: sp.vx, vy: sp.vy, g: sp.g, dmg: sp.dmg, hitSet: new Set(), t: 0, landed: -1, owner: sp.owner,
      get x() { return this.b.x; },
      tick() {
        this.t++; this.animT++;
        const b = this.b;
        if (this.landed < 0) {
          this.vy += this.g; b.x += this.vx; b.y += this.vy;
          if (world.room.solidPx(b.x, b.y) || b.y > world.room.ph) {
            this.landed = this.t; b.y = Math.floor(b.y / T) * T;
            world.event('break', { x: b.x, y: b.y - 6, small: true });
            world.event('proj_pop', { x: b.x, y: b.y - 4, kind: 'debris' });
          } else world.enemyAttack(this, { dmg: this.dmg, grade: 'unblockable', knock: 3, id: 'debris' }, [b.x - 7, b.y - 14, 14, 14], { world: true });
        } else {
          if (this.t - this.landed < 5) world.enemyAttack(this, { dmg: this.dmg, grade: 'unblockable', knock: 3, launch: -3, id: 'debris' }, [b.x - 16, b.y - 18, 32, 18], { world: true });
          if (this.t - this.landed > 6) { this.dead = true; this.remove = true; }
        }
        if (this.t > 400) { this.dead = true; this.remove = true; }
      },
    };
  }
  // Raul's command-flag lines: {zones:[[x0,x1]...], lines:[x...], warn, y, dmg}
  function lines(world, sp, x, y) {
    const gy = sp.y;
    for (const lx of sp.lines) {
      world.event('tele', { grade: 'unblockable', x: lx, y: gy - 4 });
      world.ents.push(warnEnt(world, lx, gy, 2, 40, sp.warn + 4, { mark: 'line', white: true }));
    }
    for (const [x0, x1] of sp.zones) if (x1 - x0 > 8) world.ents.push(warnEnt(world, (x0 + x1) / 2, gy, x1 - x0, 2, sp.warn, { mark: 'zone' }));
    return {
      world, trigger: true, b: new BC.Body(x, gy, 4, 4), face: 1, hitSet: new Set(), t: 0, dmg: sp.dmg,
      get x() { return this.b.x; },
      tick() {
        this.t++;
        if (this.t === sp.warn) {
          for (const [x0, x1] of sp.zones) for (let xx = x0 + 10; xx < x1; xx += 34) world.event('break', { x: xx, y: gy - 6, small: true });
          world.event('erupt', { x: this.b.x, y: gy });
          world.event('shake', { mag: 3, t: 12 });
        }
        if (this.t >= sp.warn && this.t < sp.warn + 8) {
          for (const [x0, x1] of sp.zones) if (x1 - x0 > 4) world.enemyAttack(this, { dmg: this.dmg, grade: 'unblockable', knock: 2.6, launch: -4.2, id: 'line' }, [x0, gy - 34, x1 - x0, 34], { world: true });
        }
        if (this.t > sp.warn + 10) { this.dead = true; this.remove = true; }
      },
    };
  }
  // invisible barrier column (solid tiles) until a flag condition holds; bumping it can start a story.
  // Pair it with something visible (a guard, a barricade prop): runtime tiles are not drawn.
  // {t:'gate', h (tiles, default 4), open: 'flag&flag', say: storyId}
  function gate(world, sp, x, y) {
    const tx = Math.floor(x / T), ty1 = Math.floor((y - 1) / T), ty0 = ty1 - (sp.h || 4) + 1;
    const g = {
      world, trigger: true, gate: true, b: new BC.Body(x, y, T, (sp.h || 4) * T), face: 1, closed: false, bumpT: 0,
      close() { for (let r = ty0; r <= ty1; r++) world.room.set(tx, r, BC.TILE.SOLID); this.closed = true; },
      open() { for (let r = ty0; r <= ty1; r++) world.room.set(tx, r, BC.TILE.E); this.closed = false; },
      tick() {
        if (this.closed && world.cond(sp.open)) { this.open(); return; }
        if (!this.closed || !sp.say) return;
        if (this.bumpT > 0) { this.bumpT--; return; }
        const p = world.player;
        const near = Math.abs(p.b.x - (tx * T + T / 2)) < T / 2 + p.b.w / 2 + 3;
        if (near && p.b.y > ty0 * T && p.b.y <= (ty1 + 1) * T + 2 && p.ctrl) { this.bumpT = 300; world.startStory(sp.say, { gate: this }); }
      },
    };
    if (!world.cond(sp.open)) g.close();
    return g;
  }
  Object.assign(BC.ENT, { marker, rock, lines, gate });

  // ================================================================ ROWEN — 첫 서약의 대련 (K-PAL-B01)
  // Non-lethal: the knight never drops below 1 HP; at 1 HP the spar stops and restarts at once.
  // Rowen yields at 0 HP. Phase 2 at 55 %: taps the floor twice ("이번엔 발을 보아라") and adds the
  // two-beat cut and the low ankle sweep; a knight who camps on a wooden stand only gets thrusts.
  // Repeating one action three times: he shows a reading stance first, then changes his pattern.
  class RowenSpar extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.hist = []; this.readT = 0; this.counterTo = null;
      this.startX = x;
      if (!spec.active) this.setState('dormant', 'idle');
    }
    activate() { this.aggro = true; this.noticed = true; this.cd = 40; this.setState('chase'); }
    s_dormant() { this.b.vx = 0; this.play('idle', true); }
    trackPlayer() {
      const w = this.world;
      for (let i = w.events.length - 1; i >= 0; i--) {
        const e = w.events[i];
        if (e.t !== w.tick) break;
        if (e.who !== w.player) continue;
        const k = e.type === 'swing' ? 'atk' : e.type === 'dodge' ? 'dodge' : e.type === 'parry_start' ? 'parry' : null;
        if (!k) continue;
        if (this.hist.length && this.hist[this.hist.length - 1] !== k) this.hist = [];
        this.hist.push(k);
        if (this.hist.length >= 3 && this.state === 'chase' && this.readT <= 0) {
          this.counterTo = k; this.hist = [];
          this.setState('read', BC.mobHasAnim(this.sheet, 'shoulder') ? 'shoulder' : 'idle');
          this.say(k === 'atk' ? '휘두르기만 해선 안 닿는다.' : k === 'dodge' ? '구르는 방향이 늘 같군.' : '막을 생각만 하면 늦는다.');
        }
      }
    }
    tick() {
      const st = this.state;
      if (st !== 'dormant' && st !== 'yield' && st !== 'stop') this.trackPlayer();
      if (this.readT > 0) this.readT--;
      super.tick();
      const p = this.p;
      if (this.aggro && this.state !== 'yield' && this.state !== 'stop' && p && p.hp <= 1 && p.state !== 'dead') this.sparLost();
    }
    s_read() {   // the reading stance: a clear warning before he changes his answer
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st >= 44) { this.readT = 240; this.cd = 0; this.setState('chase'); }
    }
    s_tap() {    // phase-2 cue: two taps of the blade on the floor
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 14 || this.st === 34) this.world.event('tap', { x: this.b.x + this.face * 22, y: this.b.y });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'tap', 56)) { this.cd = 20; this.setState('chase'); }
    }
    attackOptions(adx, dy) {
      let opts = super.attackOptions(adx, dy);
      const p = this.p;
      if (this.phase >= 2 && p && p.b.ground && p.b.onPlat) opts = opts.filter(a => a.id === 'thrust');
      if (this.counterTo) {
        const want = this.counterTo === 'atk' ? 'thrust' : this.counterTo === 'dodge' ? (this.phase >= 2 ? 'double' : 'slash') : (this.phase >= 2 ? 'sweep_low' : 'thrust');
        const c = opts.find(a => a.id === want);
        if (c) { this.counterTo = null; return [c]; }
      }
      return opts;
    }
    takeHit(src, h) {
      if (this.state === 'yield' || this.state === 'stop' || this.state === 'dormant' || this.state === 'tap') return 'none';
      const r = super.takeHit(src, h);
      if (this.phase === 1 && this.hp > 0 && this.hp <= this.hpMax * 0.55) {
        this.phase = 2;
        this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.post = 0;
        this.setState('tap', BC.mobHasAnim(this.sheet, 'tap') ? 'tap' : 'idle');
        this.world.event('phase', { who: this, phase: 2 });
        this.say('이번엔 발을 보아라.');
      }
      return r;
    }
    die() {      // no deaths in a spar: Rowen yields
      this.hp = 1; this.atk = null; this.tele = 0; this.armor = false; this.broken = 0;
      this.setState('yield', BC.mobHasAnim(this.sheet, 'yield') ? 'yield' : 'idle');
      this.hold = this.anim;
      this.world.event('yield', { who: this, x: this.b.x, y: this.b.y - 30 });
      const g = this.world.game;
      if (!g.flags.spar_won) { g.prog.exp = (g.prog.exp || 0) + (this.def.exp || 0); BC.checkLevel && BC.checkLevel(this.world); }
      g.flags.spar_won = true;
      this.world.lock = null;
      this.world.startStory(this.def.winStory || 'c1_spar_win', { boss: this });
    }
    s_yield() { this.b.vx = approach(this.b.vx, 0, 0.3); }
    s_stop() { this.b.vx = approach(this.b.vx, 0, 0.3); this.play('idle', true); }
    sparLost() {
      this.atk = null; this.tele = 0; this.armor = false;
      this.setState('stop', 'idle');
      this.world.event('yield', { who: this.p, x: this.p.b.x, y: this.p.b.y - 30, lost: true });
      this.world.startStory(this.def.loseStory || 'c1_spar_lose', { boss: this });
    }
    // called by the lose scene: both back to their marks, full health, fight again
    resetSpar() {
      const p = this.p, w = this.world;
      this.hp = this.hpMax; this.post = 0; this.broken = 0; this.phase = 1; this.hist = []; this.counterTo = null; this.readT = 0;
      this.b.x = this.startX; this.b.vx = 0; this.face = -1; this.inv = 0; this.cd = 50; this.swings = 0;
      this.setState('chase');
      p.hp = p.hpMax; p.flasks = p.prog.flaskMax; p.b.x = this.startX - 170; p.b.vx = 0; p.face = 1; p.inv = 30;
      p.setState('move', 'idle');
    }
  }
  BC.RowenSpar = RowenSpar;

  // ================================================================ MORG — 버려진 공성수 (K-GAT-B01)
  // Phase 1: siege charge (head lowered; tracking ends 0.4 s before it runs; a wall stops it in a
  // 1.6 s posture break without damage), forefoot stomp (also under the belly, after a shadow).
  // Phase 2 at 50 %: the harness splits (roar): harness chunks lobbed left/right in turn with landing
  // shadows, and a low turning tail sweep behind it. The knight can always pass under its body.
  class Morg extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.face = spec.face || -1;
      if (!spec.active) this.setState('dormant', 'idle');
    }
    activate() { this.aggro = true; this.noticed = true; this.cd = 50; this.setState('chase'); }
    s_dormant() { this.b.vx = 0; this.play('idle', true); }
    region(box) {   // head (front quarter: harness-armoured in phase 1), flank, rear
      if (!box) return 'flank';
      const rel = (box[0] + box[2] / 2 - this.b.x) * this.face;
      if (rel > this.b.w * 0.26) return 'head';
      if (rel < -this.b.w * 0.3) return 'rear';
      return 'flank';
    }
    takeHit(src, h) {
      if (this.state === 'dormant' || this.state === 'roar' || this.state === 'dead') return 'none';
      const reg = this.region(this.world.lastPlayerBox);
      const mul = reg === 'head' ? (this.phase >= 2 ? 0.9 : 0.6) : reg === 'flank' ? (this.phase >= 2 ? 1.25 : 1.0) : 1.0;
      h = Object.assign({}, h, { dmg: Math.max(1, Math.round(h.dmg * mul)), post: (h.post || 0) * (reg === 'head' ? 0.7 : 1) });
      const r = super.takeHit(src, h);
      if (this.phase === 1 && this.hp > 0 && this.hp <= this.hpMax * 0.5) this.toPhase2();
      else if (this.phase === 2 && this.hp > 0 && this.hp <= this.hpMax * 0.25) this.pendingP3 = true;   // after the current action
      return r;
    }
    // phase 3 "길들여지지 않은 발" (MJ stage-4 addition): the last harness line snaps; the freed head looks
    // the other way for the first time. New pattern: a leap that lands where the knight stood (shadow shown
    // for the whole windup + flight), then a front-paw stomp; the shoulder stays open afterwards.
    toPhase3() {
      this.phase = 3;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.post = 0;
      this.face = -this.face;
      const n = BC.mobAnimTotal(this.sheet, 'roar', 60);
      this.setState('unbridled', 'roar');
      this.inv = n + 30;
      this.world.event('phase', { who: this, phase: 3 });
      this.world.event('break', { x: this.b.x - this.face * 24, y: this.b.y - 64 });
      this.world.event('rattle', { who: this, x: this.b.x, y: this.b.y - 70 });
      this.leapNext = true;
    }
    s_unbridled() {
      this.b.vx = 0;
      const n = BC.mobAnimTotal(this.sheet, 'roar', 60);
      if (this.st === n) this.play('idle');
      if (this.st >= n + 30) { this.cd = 16; this.setState('chase'); }
    }
    startAttack(a) {
      super.startAttack(a);
      if (this.phase >= 3) this.leapNext = true;
    }
    endAttack() {      // after the leap's paw stomp the shoulder stays open for a while (2 s)
      const after = this.afterLeap;
      this.afterLeap = false;
      super.endAttack();
      if (after) this.cd = Math.max(this.cd, 80);
    }
    s_lwind() {      // crouch; the landing shadow is already on the floor (target fixed at the start)
      const b = this.b, p = this.p, L = this.world.lock;
      b.vx = approach(b.vx, 0, 0.2);
      if (this.st === 1) {
        const lo = (L ? L.x0 : 0) + b.w / 2 + 4, hi = (L ? L.x1 : this.world.room.pw) - b.w / 2 - 4;
        this.landX = clamp(p ? p.b.x : b.x, lo, hi);
        const gy = BC.groundY(this.world, this.landX, b.y - 30);
        this.world.spawn({ t: 'marker', life: 66 + 32 + 2, w: Math.round(b.w * 0.9) }, this.landX, gy);
        this.world.event('rattle', { who: this, x: b.x, y: b.y - 70 });
      }
      if (this.st >= 66) {
        this.setState('lair', 'charge');
        b.vy = -0.34 * 32 / 2; b.ground = false;
        this.leapVx = (this.landX - b.x) / 32;
        this.armor = true;
        this.world.event('land', { x: b.x, y: b.y, v: 5, dust: true });
      }
    }
    s_lair() {
      const b = this.b;
      b.vx = this.leapVx;
      if (b.ground && this.st > 4) {
        b.vx = 0; this.armor = false;
        this.hitSet.clear(); this.atkObjs = [];
        this.setState('lland', 'idle');
        this.world.event('shake', { mag: 5, t: 18 });
        this.world.event('land', { x: b.x, y: b.y, v: 7.2, dust: true });
        this.world.event('break', { x: b.x + this.face * 40, y: b.y - 6, small: true });
        this.world.event('break', { x: b.x - this.face * 40, y: b.y - 6, small: true });
      }
    }
    s_lland() {      // the landing hurts for a few ticks under the body, then the front paw comes down
      const b = this.b;
      if (this.st <= 5) this.world.enemyAttack(this, this.atkObj({ id: 'leap', dmg: this.def.dmgLeap || 40, grade: 'unblockable', knock: 4, launch: -4 }, 0), [-b.w * 0.45, -34, b.w * 0.9, 34]);
      if (this.st >= 8) {
        const p = this.p;
        this.face = p ? (sign(p.b.x - b.x) || this.face) : this.face;
        const a = this.def.attacks.find(x => x.id === 'stomp');
        this.startAttack(a);
        this.leapNext = false; this.afterLeap = true;
      }
    }
    toPhase2() {
      this.phase = 2;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.post = 0;
      const n = BC.mobAnimTotal(this.sheet, 'roar', 80);
      this.setState('roar', 'roar');
      this.inv = n;
      this.world.event('roar', { who: this, x: this.b.x + this.face * 80, y: this.b.y - 70, big: true });
      this.world.event('phase', { who: this, phase: 2 });
      this.world.event('break', { x: this.b.x + this.face * 50, y: this.b.y - 60 });   // the harness ring splits
    }
    s_roar() {
      this.b.vx = 0;
      if (this.st % 20 === 1) this.world.event('shake', { mag: 3, t: 14 });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'roar', 80)) { this.cd = 30; this.setState('chase'); }
    }
    s_chase() {
      const b = this.b, p = this.p, def = this.def;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.2); this.play('idle', true); return; }
      if (this.pendingP3 && this.canAct()) { this.pendingP3 = false; this.toPhase3(); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      const behind = sign(dx) !== this.face && adx > 10;
      const under = adx < b.w * 0.3;
      if (this.cd <= 0 && this.canAct()) {
        const A = id => def.attacks.find(a => a.id === id);
        let pick = null;
        if (this.phase >= 3 && this.leapNext && !behind && !under) { this.setState('lwind', 'charge_windup'); return; }
        if (under) pick = A('stomp_belly');
        else if (behind) {
          if (this.phase >= 2 && adx < b.w / 2 + 110 && !(this.cds.tail > 0)) pick = A(this.phase >= 3 ? 'tail3' : 'tail');
          else { this.setState('turn', 'turn'); return; }
        } else if (adx < b.w / 2 + 70) pick = A('stomp');
        else if (this.phase >= 2 && !(this.cds.debris > 0) && this.rng() < 0.45) pick = A('debris');
        if (!pick && !(this.cds.charge > 0) && !behind) { if (this.phase >= 3) this.leapNext = true; this.setState('cwind', 'charge_windup'); return; }
        if (!pick && this.phase >= 2 && !(this.cds.debris > 0)) pick = A('debris');
        if (pick) { this.startAttack(pick); return; }
      }
      // slow, heavy advance toward the knight
      let mv = 0;
      if (!behind && adx > b.w / 2 + 50) mv = sign(dx);
      b.vx = approach(b.vx, mv * def.speed, 0.05);
      this.play(Math.abs(b.vx) > 0.15 ? 'walk' : 'idle', true);
    }
    s_turn() {
      const b = this.b, n = BC.mobAnimTotal(this.sheet, 'turn', 40);
      b.vx = approach(b.vx, 0, 0.1);
      if (this.st === Math.floor(n / 2)) this.face = -this.face;
      if (this.st >= n) { this.cd = Math.min(this.cd, 10); this.setState('chase'); }
    }
    // ---- siege charge
    s_cwind() {
      const b = this.b, n = BC.mobAnimTotal(this.sheet, 'charge_windup', 84);
      b.vx = approach(b.vx, 0, 0.1);
      if (this.st < n - 24) this.face = sign(this.dx()) || this.face;   // tracking stops 0.4 s before the run
      if (this.st === n - 22) {
        this.tele = 18; this.teleGrade = 'unblockable'; this.armor = true;
        this.world.event('tele', { who: this, grade: 'unblockable', x: b.x + this.face * (b.w / 2 - 10), y: b.y - 50 });
      }
      if (this.tele > 0) this.tele--;
      if (this.st === 6 || this.st === 22 || this.st === 38) this.world.event('rattle', { who: this, x: b.x + this.face * 50, y: b.y - 70 });   // harness rings ring three times
      if (this.st > n - 30 && this.st % 6 === 0) this.world.event('land', { x: b.x + this.face * (b.w / 2 + 20 + (n - this.st) * 3), y: b.y, v: 3.3, dust: true });   // dust line
      if (this.st >= n) {
        this.dashDist = 0;
        this.dashMax = Math.max(240, Math.abs(this.dx()) + 150);
        this.hitSet.clear(); this.atkObjs = [];
        this.setState('cdash', 'charge');
        this.world.event('eslash', { who: this, grade: 'unblockable', kind: 'charge', x: b.x + this.face * 90, y: b.y - 40, big: true, id: 'charge' });
      }
    }
    s_cdash() {
      const b = this.b, v = this.phase >= 2 ? 6.0 : 5.2;
      b.vx = this.face * v;
      this.dashDist += v;
      this.armor = true;
      this.world.enemyAttack(this, this.atkObj({ id: 'charge', dmg: this.def.dmgCharge, grade: 'unblockable', knock: 5.5, launch: -4.5 }, 0), [b.w / 2 - 44, -84, 64, 80]);
      if (this.st % 9 === 0) this.world.event('step_big', { who: this, x: b.x, y: b.y });
      const frontX = b.x + this.face * (b.w / 2 + 3);
      const L = this.world.lock;
      const wall = this.world.room.solidPx(frontX, b.y - 20) || this.world.room.solidPx(frontX, b.y - 60) || b.hitWall ||
        (L && (frontX <= L.x0 + 1 || frontX >= L.x1 - 1));
      if (wall) { this.crash(); return; }
      if (this.dashDist >= this.dashMax) { this.armor = false; this.cds.charge = this.phase >= 2 ? 150 : 200; this.setState('skid', 'idle'); }
    }
    crash() {
      const b = this.b;
      b.vx = -this.face * 1.4;
      this.armor = false; this.tele = 0;
      this.cds.charge = this.phase >= 2 ? 170 : 220;
      const fx = b.x + this.face * (b.w / 2);
      this.world.event('break', { x: fx, y: b.y - 50, big: true });
      this.world.event('crash', { who: this, x: fx, y: b.y - 50 });
      this.world.event('shake', { mag: 5, t: 22 });
      // a wall crash is a posture break without health damage (1.6 s)
      this.broken = 1; this.post = this.postMax; this.postT = 120;
      this.staggerT = 96;
      this.setState('stagger', BC.mobHasAnim(this.sheet, 'crash') ? 'crash' : 'broken');
      this.world.event('posture_break', { who: this, x: b.x + this.face * 60, y: b.y - 70, crash: true });
    }
    s_skid() {   // drags its harness to stop
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.16);
      if (this.st % 6 === 0 && Math.abs(b.vx) > 0.5) this.world.event('land', { x: b.x + this.face * 70, y: b.y, v: 3.3, dust: true });
      if (Math.abs(b.vx) < 0.05 && this.st > 12) { this.cd = 30; this.setState('chase'); }
    }
    s_stagger() {
      this.b.vx = approach(this.b.vx, 0, 0.12);
      if (this.st > 22 && this.anim === 'crash') this.play('broken');
      if (this.st >= this.staggerT) { this.broken = 0; this.post = 0; this.cd = 24; this.setState('chase'); }
    }
    postureDmg(n, src) {
      const r = super.postureDmg(n, src);
      if (r) { this.staggerT = 78; if (BC.mobHasAnim(this.sheet, 'broken')) this.play('broken'); }   // kneels 1.3 s
      return r;
    }
    // ---- harness chunks: four lobs, left/right in turn, landing shadows shown while they fly
    debrisTick(t, a) {
      const w0 = a.acts[0][0];
      const i = [0, 10, 22, 32].indexOf(t - w0);
      if (i < 0) return;
      const b = this.b, w = this.world, p = this.p;
      const sx = b.x + this.face * (b.w / 2 - 16), sy = b.y - 80;
      const side = i % 2 === 0 ? -1 : 1;
      const base = p ? p.b.x : b.x;
      let tx = base + side * (26 + 44 * Math.floor(i / 2)) + (this.rng() - 0.5) * 20;
      const headX = b.x + this.face * (b.w / 2 - 16);
      if (Math.abs(tx - headX) < 40) tx = headX + side * 46;   // the safe spot is right under the head
      tx = clamp(tx, (w.lock ? w.lock.x0 : 0) + 12, (w.lock ? w.lock.x1 : w.room.pw) - 12);
      const gy = BC.groundY(w, tx, b.y - 40);
      const g = 0.2, vy0 = -6.4;
      const A = g / 2, B = vy0, C = sy - gy;
      const tt = (-B + Math.sqrt(B * B - 4 * A * C)) / (2 * A);
      w.spawn({ t: 'rock', vx: (tx - sx) / tt, vy: vy0, g, dmg: this.def.dmgDebris, owner: this }, sx, sy);
      w.spawn({ t: 'marker', life: Math.ceil(tt) + 2 }, tx, gy);
      w.event('shoot', { who: this, kind: 'debris', x: sx, y: sy });
    }
    die(src) {
      super.die(src);
      this.world.lock = null;
      this.world.event('shake', { mag: 4, t: 30 });
      this.world.game.flags.morg_down = true;
      this.world.startStory('c1_morg_down', {});
    }
  }
  BC.Morg = Morg;

  BC.groundY = function (world, x, fromY) {
    const room = world.room, tx = Math.floor(x / T);
    for (let ty = Math.max(0, Math.floor(fromY / T)); ty < room.h; ty++) if (room.solid(tx, ty) || room.get(tx, ty) === BC.TILE.PLAT) return ty * T;
    return room.ph;
  };

  // ================================================================ RAUL — 회색문의 지휘관 (K-GAT-B02)
  // Phase 1: the commander's sword (two cuts) then the half-shield shove. Phase 2 (65 %): plants the
  // command flag; when the knight hangs back he walks (never runs) to it and splits the floor with
  // two white lines (one side erupts, sides alternate); three-beat chase. Phase 3 (30 %): drops the
  // shield, a kingdom sword salute; rising cut from a low knee; the last salute thrust (target fixed).
  // Defeat: kneels in the kingdom salute, then falls; the old sword knot is left behind.
  class Raul extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.face = spec.face || -1;
      if (!spec.active) this.setState('dormant', 'idle');
      this.lineSide = 1; this.flagX = null; this.farT = 0;
    }
    activate() { this.aggro = true; this.noticed = true; this.cd = 30; this.setState('chase'); }
    s_dormant() { this.b.vx = 0; this.play('idle', true); }
    takeHit(src, h) {
      if (this.state === 'dormant' || this.state === 'flagdown' || this.state === 'salute' || this.state === 'laydown' || this.state === 'kneel' || this.state === 'dead') return 'none';
      const r = super.takeHit(src, h);
      if (this.hp > 0 && this.state !== 'kneel') {
        if (this.phase === 1 && this.hp <= this.hpMax * 0.65) this.toPhase(2);
        else if (this.phase === 2 && this.hp <= this.hpMax * 0.30) this.toPhase(3);
        else if (this.phase === 3 && this.hp <= this.hpMax * 0.15) this.pendingP4 = true;   // after the current action
      }
      return r;
    }
    onParried(p, atk) {
      const cmd = this.atk && this.atk.id === 'command';
      super.onParried(p, atk);
      // a parried command salute drops him to one knee: a long opening (2 s)
      if (cmd && this.state === 'stagger') { this.staggerT = 120; this.b.vx = 0; if (BC.mobHasAnim(this.sheet, 'kneel_salute')) this.play('kneel_salute'); }
    }
    toPhase(n) {
      this.phase = n;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.post = Math.min(this.post, this.postMax * 0.5);
      this.swings = 0;
      this.world.event('phase', { who: this, phase: n });
      if (n === 2) this.setState('flagdown', BC.mobHasAnim(this.sheet, 'flag_down') ? 'flag_down' : 'idle');
      else if (n === 3) {
        this.setState('salute', BC.mobHasAnim(this.sheet, 'salute') ? 'salute' : 'idle');
        this.world.event('shield_drop', { who: this, x: this.b.x - this.face * 10, y: this.b.y });
        this.shieldDown = true;
      } else {
        // phase 4 "깃발 없는 지휘": the command flag topples and lies across the boards; he salutes no one
        this.setState('laydown', BC.mobHasAnim(this.sheet, 'salute') ? 'salute' : 'idle');
        const f = this.world.findTag('raul_flag');
        if (f) { f.anim = 'fall'; f.animT = 0; f.alpha = 1; }
        this.commandNext = true; this.openSide = 0;
      }
    }
    s_laydown() {
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.4);
      const f = this.world.findTag('raul_flag');
      if (this.st === 28 && f) { this.world.event('land', { x: f.b.x + f.face * 30, y: f.b.y, v: 4, dust: true }); this.world.event('shake', { mag: 2, t: 8 }); this.world.event('flag_plant', { x: f.b.x + f.face * 30, y: f.b.y }); }
      const n = BC.mobAnimTotal(this.sheet, 'salute', 90);
      if (this.st === n) this.play('salute');          // the salute, once more, to no one
      if (this.st >= n + 50) { this.cd = 10; this.setState('chase'); }
    }
    s_flagdown() {   // plants the command flag in the floor and fixes it as a spear
      this.b.vx = approach(this.b.vx, 0, 0.4);
      const n = BC.mobAnimTotal(this.sheet, 'flag_down', 60);
      if (this.st === Math.floor(n * 0.6)) {
        const L = this.world.lock;
        this.flagX = clamp(this.b.x + this.face * 14, (L ? L.x0 : 0) + 40, (L ? L.x1 : this.world.room.pw) - 40);
        const f = this.world.spawn({ t: 'deco', sheet: 'prop_flagspear', anim: 'idle', tag: 'raul_flag', depth: 7 }, this.flagX, this.b.y);
        if (f) { f.b.w = 3; f.b.h = 46; }
        this.world.event('flag_plant', { x: this.flagX, y: this.b.y });
        this.world.event('shake', { mag: 2, t: 8 });
        if (this.def.sheet2 && BC.ANIM_MOBS && BC.ANIM_MOBS[this.def.sheet2]) this.sheet = this.def.sheet2;
      }
      if (this.st >= n) { this.cd = 20; this.setState('chase'); }
    }
    s_salute() {     // phase 3: the half-shield falls, a short kingdom sword salute
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= Math.min(90, BC.mobAnimTotal(this.sheet, 'salute', 70))) { this.cd = 16; this.setState('chase'); }
    }
    startAttack(a) {
      super.startAttack(a);
      if (this.phase === 4) this.commandNext = a.id !== 'command';   // new pattern -> one old pattern -> new pattern
    }
    s_chase() {
      const p = this.p, b = this.b, def = this.def;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      if (this.pendingP4) { this.pendingP4 = false; this.toPhase(4); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      this.face = sign(dx) || this.face;
      const far = adx > 150;
      this.farT = far ? this.farT + 1 : 0;
      const A = id => def.attacks.find(a => a.id === id);
      // phase 4: walks back to the fallen flag and gives the command there
      if (this.phase === 4 && this.commandNext && this.flagX != null) {
        const tdx = this.flagX - b.x;
        if (Math.abs(tdx) < 8 && this.cd <= 0 && this.canAct()) { this.startAttack(A('command')); return; }
        if (Math.abs(tdx) >= 8) { this.face = sign(tdx); b.vx = approach(b.vx, sign(tdx) * def.walk * 1.4, 0.2); this.play('walk', true); }
        else { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); }
        this.guardEdge();
        return;
      }
      // where he stands to pull the planted flag: the flag in his far hand's reach, facing the knight
      const gripX = this.flagX != null ? this.flagX - (sign(p.b.x - this.flagX) || 1) * 14 : null;
      const toFlag = this.phase >= 2 && this.phase < 4 && this.flagX != null && far && !(this.cds.plant > 0);
      if (this.cd <= 0 && this.canAct()) {
        let pick = null;
        if (toFlag && Math.abs(b.x - gripX) < 6) pick = A('plant');
        else if (!this.shieldDown && this.swings >= 2 && adx < 62) pick = A('shove');
        else if (adx < 70) {
          if (this.phase === 1) pick = A('slash');
          else if (this.phase === 2) pick = this.rng() < 0.5 ? A('slash') : A('triple');
          else pick = this.rng() < 0.4 ? A('slash') : this.rng() < 0.5 ? A('rising') : A('triple');
        } else if (adx < 112 && this.phase >= 2) pick = this.phase === 3 && this.rng() < 0.5 ? A('rising') : A('triple');
        else if (this.phase === 3 && adx < 170 && !(this.cds.salute_thrust > 0)) pick = A('salute_thrust');
        if (pick) { this.startAttack(pick); if (pick.id === 'shove') this.swings = 0; return; }
      }
      // measured steps; when the knight hangs back in phase 2+, he walks to the planted flag first
      let target = p.b.x - sign(dx) * 48;
      if (toFlag) target = gripX;
      const tdx = target - b.x;
      const mv = Math.abs(tdx) > 6 ? sign(tdx) : 0;
      if (toFlag && mv) this.face = mv;
      b.vx = approach(b.vx, mv * (far ? def.walk : def.speed), 0.2);
      this.guardEdge();
      this.play(Math.abs(b.vx) > 0.25 ? 'walk' : 'idle', true);
    }
    // the flag lines: everything on one side of the flag erupts except one cell between two white lines
    plantStart(a) {
      const w = this.world, b = this.b;
      this.lineSide = -this.lineSide;
      const p = this.p;
      if (p && Math.abs(p.b.x - b.x) > 60) this.lineSide = sign(p.b.x - b.x) || this.lineSide;   // the side the knight is on
      const s = this.lineSide;
      const x0 = w.lock ? w.lock.x0 : 0, x1 = w.lock ? w.lock.x1 : w.room.pw;
      const fx = this.flagX != null ? this.flagX : b.x;
      const near = fx + s * 26, far = s > 0 ? x1 - 2 : x0 + 2;
      const lo = Math.min(near, far), hi = Math.max(near, far);
      const cell = 52;
      const pos = lo + 24 + this.rng() * Math.max(8, hi - lo - cell - 48);
      const gy = BC.groundY(w, fx, b.y - 20);
      w.spawn({ t: 'lines', zones: [[lo, pos], [pos + cell, hi]], lines: [pos, pos + cell], warn: Math.max(30, a.acts[0][0] + 4), y: gy, dmg: this.def.dmgLines }, fx, gy);
    }
    // phase 2-3 plant: he pulls the standing flag out of the boards (the prop hides while he holds it)
    // and stabs it back into the same spot when the lines go live
    plantTick(t, a) {
      const f = this.world.findTag('raul_flag');
      if (!f || this.sheet !== this.def.sheet2) return;
      const an = BC.ANIM_MOBS[this.sheet] && BC.ANIM_MOBS[this.sheet].anims.plant;
      const grip = an ? an.frames[0][1] : 12;
      if (t < grip) { const want = this.flagX - this.face * 14; this.b.vx = clamp((want - this.b.x) * 0.25, -1.2, 1.2); }
      if (t === grip) f.alpha = 0;
      if (t === a.acts[0][0]) { f.alpha = 1; f.anim = 'shake'; f.animT = 0; }
    }
    // phase 4 command: the flag lies across the boards. Behind him the closed path erupts; ahead, a white
    // mark shows where the salute dash ends (fixed now). Parried: two seconds on one knee.
    commandStart(a) {
      const w = this.world, b = this.b;
      const L = w.lock, x0 = L ? L.x0 : 0, x1 = L ? L.x1 : w.room.pw;
      const fx = this.flagX != null ? this.flagX : b.x;
      let s = this.openSide ? -this.openSide : (sign(this.dx()) || this.face);
      if ((s > 0 ? x1 - fx : fx - x0) < 150) s = -s;           // never dash into a cramped side
      this.openSide = s;
      this.face = s;
      const gy = BC.groundY(w, fx, b.y - 20);
      const closed = s > 0 ? [x0 + 2, fx - 8] : [fx + 8, x1 - 2];
      const end = clamp(b.x + s * 190, x0 + 16, x1 - 16);
      w.spawn({ t: 'lines', zones: [closed], lines: [end], warn: a.acts[0][0], y: gy, dmg: this.def.dmgLines }, fx, gy);
    }
    die(src) {   // kneels in the kingdom salute, then falls
      this.hp = 0; this.atk = null; this.tele = 0; this.armor = false; this.broken = 0;
      const g = this.world.game, exp = this.def.exp || 0, coin = this.def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      g.prog.coin = (g.prog.coin || 0) + coin;
      this.world.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin, boss: true });
      BC.checkLevel && BC.checkLevel(this.world);
      g.flags.raul_down = true;
      this.world.lock = null;
      this.setState('kneel', BC.mobHasAnim(this.sheet, 'kneel_salute') ? 'kneel_salute' : 'idle');
      this.hold = this.anim;
    }
    s_kneel() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 110) {
        this.hold = 'death';
        this.setState('dead', 'death');
        const kx = this.b.x - this.face * 14;
        this.world.spawn({ t: 'pickup', item: 'raul_knot', id: 'raul_knot', name: '낡은 칼끈' }, kx, this.b.y);
        this.world.startStory('c1_raul_down', {});
      }
    }
  }
  BC.Raul = Raul;
})(typeof window !== 'undefined' ? window : globalThis);
