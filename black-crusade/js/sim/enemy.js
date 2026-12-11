/* Data-driven enemies + simple world entities (NPCs, rest altars, pickups, triggers). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;

  // timing for an enemy attack from its animation sheet (BC.ANIM_MOBS[sheet].anims[anim]):
  //  hit [i,j] -> act window; hits [[i,j],...] -> several windows (acts); box from the sheet when the
  //  attack has none (or box:'auto'); shoot [frame, mx, my] -> projectile time and muzzle.
  const tcache = {};
  BC.mobAttack = function (def, a) {
    const key = (def.id || '') + ':' + def.sheet + ':' + a.id;
    if (tcache[key]) return tcache[key];
    const sheet = BC.ANIM_MOBS && BC.ANIM_MOBS[def.sheet];
    const an = sheet && sheet.anims[a.anim || a.id];
    let info;
    if (an) {
      const d = an.frames.map(f => f[1]);
      const starts = []; let t = 0;
      for (const x of d) { starts.push(t); t += x; }
      const win = h => [starts[h[0]], h[1] < d.length ? starts[h[1]] : t];
      const hit = a.hit || an.hit || [1, 2];
      info = Object.assign({ total: t, starts }, a);
      info.act = a.act || win(hit);
      const hits = a.hits || (!a.hit && !a.act ? an.hits : null);
      if (hits && hits.length) { info.acts = hits.map(win); info.act = [info.acts[0][0], info.acts[info.acts.length - 1][1]]; }
      if ((!a.box || a.box === 'auto') && an.box) info.box = an.box;
      if (a.proj && a.proj.t == null && an.shoot) {
        info.proj = Object.assign({}, a.proj, { t: starts[an.shoot[0]] });
        if (a.proj.ox == null) info.proj.ox = an.shoot[1];
        if (a.proj.oy == null) info.proj.oy = an.shoot[2];
      }
      if (a.total) info.total = a.total;
    } else {
      info = Object.assign({ total: 50, act: [24, 30] }, a);
      if (info.box === 'auto') info.box = [0, -36, 30, 30];
    }
    if (info.proj && info.proj.t == null) info.proj = Object.assign({}, info.proj, { t: info.act[0] });
    if (info.tele == null) info.tele = Math.max(0, info.act[0] - (a.grade === 'unblockable' ? 22 : a.grade === 'heavy' ? 18 : 14));
    tcache[key] = info;
    return info;
  };

  class Enemy {
    constructor(world, def, x, y, spec) {
      this.world = world; this.def = def; this.enemy = true;
      this.kind = def.id;
      this.b = new BC.Body(x, y, def.w, def.h);
      this.face = spec.face || (world.player && world.player.b.x < x ? -1 : 1);
      const hm = (world.game.cycle === 2 ? (def.hp2 || def.hp * 1.6) : def.hp) * (spec.hpMul || 1);
      this.hp = this.hpMax = Math.round(hm);
      this.atkPow = (world.game.cycle === 2 ? (def.atk2 || def.atk * 1.45) : def.atk) * (spec.atkMul || 1);
      this.defense = def.defense || 0;
      this.post = 0; this.postMax = def.post || 0; this.postT = 0;
      this.state = spec.state || 'idle'; this.st = 0;
      this.anim = 'idle'; this.animT = 0; this.sheet = def.sheet;
      this.atk = null; this.hitSet = new Set();
      this.cd = 30; this.cds = {}; this.flash = 0; this.broken = 0;
      this.home = x; this.aggro = !!spec.aggro; this.elite = !!def.elite; this.boss = !!def.boss;
      this.tag = spec.tag; this.mat = def.mat || 'flesh';
      this.tele = 0; this.teleGrade = null;
      this.alpha = 1; this.inv = 0;
      this.rng = BC.rng((x * 31 + y * 17) | 0);
      if (def.init) def.init(this, spec);
    }
    get x() { return this.b.x; } get y() { return this.b.y; }
    hurtbox() {
      if (this.state === 'dead' || this.inv > 0) return null;
      const hb = this.def.hurt;
      if (hb) return this.world.boxOf(this, hb);
      return [this.b.x - this.b.w / 2, this.b.y - this.b.h, this.b.w, this.b.h];
    }
    play(a, keep) { if (this.anim !== a || !keep) { this.anim = a; this.animT = 0; } }
    setState(s, anim) { this.state = s; this.st = 0; if (anim) this.play(anim); }
    get p() { return this.world.player; }
    dx() { return this.p.b.x - this.b.x; }
    dy() { return this.p.b.y - this.b.y; }
    canSee() {
      const p = this.p; if (p.state === 'dead') return false;
      const d = Math.abs(this.dx());
      if (d > (this.def.sight || 170) || Math.abs(this.dy()) > (this.def.sightY || 90)) return false;
      return !BC.phys.raySolid(this.world.room, this.b.x, this.b.y - this.b.h * 0.7, p.b.x, p.b.y - 30);
    }

    tick() {
      this.st++; this.animT++;
      if (this.flash > 0) this.flash--;
      if (this.inv > 0) this.inv--;
      if (this.cd > 0) this.cd--;
      for (const k in this.cds) if (this.cds[k] > 0) this.cds[k]--;
      if (this.postT > 0) this.postT--; else if (this.post > 0 && !this.broken) this.post = Math.max(0, this.post - this.postMax * 0.006);
      const fn = this['s_' + this.state];
      if (this.def.ai && this.def.ai[this.state]) this.def.ai[this.state](this);
      else if (fn) fn.call(this);
      if (!this.def.fly) {
        if (!this.b.ground || this.b.vy < 0) this.b.vy = Math.min(this.b.vy + (this.def.grav || 0.34), 7);
      }
      BC.phys.move(this.world.room, this.b);
      if (this.b.y > this.world.room.ph + 80 && this.state !== 'dead') { this.hp = 0; this.die(); this.remove = true; }
    }

    // cutscenes: no AI; walkTo/walkSpeed/faceAfter and hold (held anim) come from story steps
    cutsceneTick() {
      this.animT++;
      if (this.flash > 0) this.flash--;
      this.tele = 0;
      const b = this.b;
      if (this.walkTo != null) {
        const dx = this.walkTo - b.x, sp = this.walkSpeed || this.def.walk || 1;
        if (Math.abs(dx) > sp) { this.face = BC.sign(dx); b.vx = this.face * sp; this.play('walk', true); }
        else { b.x = this.walkTo; b.vx = 0; this.walkTo = null; if (this.faceAfter) this.face = this.faceAfter; this.play(this.hold || 'idle', true); }
      } else { b.vx = BC.approach(b.vx, 0, 0.4); if (this.hold) this.play(this.hold, true); else if (this.state !== 'dead' && this.anim !== 'idle' && !this.atk) this.play('idle', true); }
      if (!this.def.fly) { if (!b.ground || b.vy < 0) b.vy = Math.min(b.vy + (this.def.grav || 0.34), 7); }
      BC.phys.move(this.world.room, b);
    }

    // ------------------------------------------------ default melee brain
    s_idle() {
      this.b.vx = BC.approach(this.b.vx, 0, 0.3);
      this.play('idle', true);
      if (this.def.patrol && !this.aggro) {
        this.setState('patrol'); return;
      }
      if (this.aggro || this.canSee()) { this.aggro = true; this.setState('chase'); this.world.event('notice', { who: this, x: this.b.x, y: this.b.y - this.b.h }); }
    }
    s_patrol() {
      const def = this.def, b = this.b;
      const range = def.patrol;
      if (this.st === 1) this.pdir = this.pdir || this.face;
      b.vx = this.pdir * (def.walk || def.speed * 0.45);
      this.face = this.pdir;
      this.play('walk', true);
      const ahead = b.x + this.pdir * (b.w / 2 + 4);
      const blocked = b.hitWall || !this.groundAhead(ahead) || Math.abs(b.x + this.pdir - this.home) > range;
      if (blocked) { this.pdir = -this.pdir; b.vx = 0; }
      if (this.canSee()) { this.aggro = true; this.setState('chase'); this.world.event('notice', { who: this, x: b.x, y: b.y - b.h }); }
    }
    groundAhead(x) {
      const room = this.world.room;
      const tx = Math.floor(x / T), ty = Math.floor((this.b.y + 2) / T);
      return room.solid(tx, ty) || room.get(tx, ty) === BC.TILE.PLAT;
    }
    s_chase() {
      const def = this.def, b = this.b, p = this.p;
      const dx = this.dx(), adx = Math.abs(dx);
      if (p.state === 'dead') { b.vx = BC.approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      this.face = BC.sign(dx) || this.face;
      // pick an attack
      if (this.cd <= 0) {
        const opts = (def.attacks || []).filter(a => adx >= a.range[0] && adx <= a.range[1] && Math.abs(this.dy()) <= (a.ry || 40) && !(this.cds[a.id] > 0) && (!a.cond || a.cond(this)));
        if (opts.length) {
          let tot = opts.reduce((s, a) => s + (a.w || 1), 0), r = this.rng() * tot;
          let pick = opts[0];
          for (const a of opts) { r -= (a.w || 1); if (r <= 0) { pick = a; break; } }
          this.startAttack(pick); return;
        }
      }
      // keep distance band
      const want = def.keep || 22;
      let mv = 0;
      if (adx > want + 6) mv = BC.sign(dx);
      else if (adx < want - 10 && def.backoff) mv = -BC.sign(dx);
      const ahead = b.x + mv * (b.w / 2 + 4);
      if (mv && !this.groundAhead(ahead) && !def.fly) mv = 0;
      if (Math.abs(b.x - this.home) > (def.leash || 400) && BC.sign(this.home - b.x) !== mv) mv = 0;
      b.vx = BC.approach(b.vx, mv * def.speed, def.acc || 0.25);
      this.play(Math.abs(b.vx) > 0.3 ? 'walk' : 'idle', true);
      if (!this.canSee() && adx > (def.sight || 170) * 1.6) { this.aggro = false; this.setState('idle'); }
    }

    startAttack(a) {
      const info = BC.mobAttack(this.def, a);
      this.atk = info; this.hitSet.clear(); this.dodgedSet = null;
      this.setState('attack', info.anim || info.id);
      this.face = BC.sign(this.dx()) || this.face;
      this.armor = !!info.armor;
    }
    s_attack() {
      const a = this.atk, b = this.b, t = this.st - 1;
      if (a.turnUntil != null && t < a.turnUntil) this.face = BC.sign(this.dx()) || this.face;
      if (t === a.tele) { this.tele = 16; this.teleGrade = a.grade || 'normal'; this.world.event('tele', { who: this, grade: a.grade || 'normal', x: b.x + this.face * 6, y: b.y - b.h * 0.8 }); }
      if (this.tele > 0) this.tele--;
      if (b.ground) b.vx = BC.approach(b.vx, 0, a.fric || 0.35);
      if (a.lunge) for (const [lt, v] of a.lunge) if (t === lt) b.vx = this.face * v;
      if (a.hop) for (const [lt, vy, vx] of a.hop) if (t === lt) { b.vy = vy; if (vx != null) b.vx = this.face * vx; }
      if (a.track && t < a.act[0]) b.vx = BC.approach(b.vx, BC.sign(this.dx()) * a.track, 0.2);
      const wins = a.acts || [a.act];
      for (const wv of wins) {
        if (t === wv[0]) {
          if (a.acts) this.hitSet.clear();
          this.world.event('eslash', { who: this, grade: a.grade || 'normal', kind: a.kind, x: b.x + this.face * 10, y: b.y - b.h * 0.6, big: !!this.def.big, id: a.id });
        }
        if (t >= wv[0] && t < wv[1] && a.box) {
          this.world.enemyAttack(this, { dmg: this.atkPow * (a.dmg || 1), grade: a.grade || 'normal', knock: a.knock || 2.4, launch: a.launch, id: a.id }, a.box);
        }
      }
      if (a.proj && t === a.proj.t) this.shoot(a.proj);
      if (a.onTick) a.onTick(this, t);
      if (t + 1 >= a.total) {
        this.cd = a.rest != null ? a.rest : (this.def.rest || 30);
        if (a.cd) this.cds[a.id] = a.cd;
        this.atk = null; this.armor = false;
        this.setState(this.def.after || 'chase');
      }
    }
    shoot(pj) {
      const p = this.p;
      const sx = this.b.x + this.face * (pj.ox || 10), sy = this.b.y + (pj.oy || -24);
      let vx = this.face * (pj.speed || 3), vy = 0;
      if (pj.aim) {
        const tx = p.b.x, ty = p.b.y - 22;
        const d = Math.hypot(tx - sx, ty - sy) || 1;
        vx = (tx - sx) / d * pj.speed; vy = (ty - sy) / d * pj.speed;
      }
      if (pj.lob) { vx = BC.clamp((p.b.x - sx) / 40, -4, 4); vy = -4.5; }
      this.world.spawn({ t: 'proj', kind: pj.kind || 'bolt', dmg: this.atkPow * (pj.dmg || 0.8), grade: pj.grade || 'normal', vx, vy, grav: pj.lob ? 0.2 : (pj.grav || 0), owner: this, life: pj.life || 160 }, sx, sy);
      this.world.event('shoot', { who: this, kind: pj.kind || 'bolt', x: sx, y: sy });
    }

    s_hurt() {
      this.b.vx = BC.approach(this.b.vx, 0, 0.25);
      if (this.st >= (this.hurtT || 14)) this.setState(this.aggro ? 'chase' : 'idle');
    }
    s_stagger() {   // parried / posture broken
      this.b.vx = BC.approach(this.b.vx, 0, 0.3);
      if (this.st >= this.staggerT) { this.broken = 0; if (this.post >= this.postMax) this.post = this.postMax * 0.3; this.setState('chase'); }
    }
    s_dead() {
      this.b.vx = BC.approach(this.b.vx, 0, 0.2);
      if (this.st > (this.def.corpse || 70)) { this.dead = true; this.remove = true; }
    }

    // ------------------------------------------------ damage
    postureDmg(n, src) {
      if (!this.postMax) return false;
      this.post += n; this.postT = 120;
      if (this.post >= this.postMax && !this.broken) {
        this.post = this.postMax; this.broken = 1;
        this.staggerT = this.def.breakT || 150;
        this.atk = null; this.armor = false; this.tele = 0;
        this.setState('stagger', this.def.anims && this.def.anims.broken || 'hurt');
        this.world.event('posture_break', { who: this, x: this.b.x, y: this.b.y - this.b.h * 0.7 });
        return true;
      }
      return false;
    }
    takeHit(src, h) {
      if (this.state === 'dead') return 'none';
      this.hp -= h.dmg;
      this.flash = 6;
      this.aggro = true;
      const brokeNow = this.postureDmg(h.post || 0, src);
      if (this.hp <= 0) { this.hp = 0; this.die(src); return 'killed'; }
      const poise = this.def.poise || 0;   // 0 flinch always, 1 only heavy, 2 never
      const canFlinch = !this.broken && !this.armor && (poise === 0 || (poise === 1 && h.heavy));
      if (!brokeNow && canFlinch && this.state !== 'stagger') {
        this.atk = null; this.tele = 0;
        this.hurtT = h.heavy ? 22 : 14;
        this.setState('hurt', 'hurt');
        const m = this.def.mass || 1;
        this.b.vx = h.dir * h.knock / m;
        if (h.launch && m < 1.5) this.b.vy = h.launch;
      } else if (!this.broken) {
        this.b.vx += h.dir * h.knock * 0.15;
      }
      if (this.def.onHit) this.def.onHit(this, h);
      return 'hit';
    }
    onParried(p, atk) {
      const W = BC.WEAPONS[p.form];
      const post = (this.def.parryPost || 1) * (W.post * 2.2 + 12);
      if (this.postureDmg(post, p)) return;
      if (this.def.poise === 2 && !this.def.parryStagger) { this.cd = Math.max(this.cd, 20); return; }
      this.atk = null; this.armor = false; this.tele = 0;
      this.staggerT = this.def.parryT || 34;
      this.setState('stagger', 'hurt');
      this.b.vx = -this.face * 1.6;
    }
    die(src) {
      this.setState('dead', 'death');
      this.atk = null; this.tele = 0;
      const g = this.world.game;
      g.prog.exp = (g.prog.exp || 0) + (this.def.exp || 10);
      const coins = this.def.coin || 0;
      this.world.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp: this.def.exp || 10, coin: coins, boss: this.boss, elite: this.elite });
      if (coins) g.prog.coin = (g.prog.coin || 0) + coins;
      BC.checkLevel && BC.checkLevel(this.world);
      if (this.def.onDie) this.def.onDie(this);
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
    }
  }
  BC.Enemy = Enemy;

  // ---------------------------------------------------------------- projectiles
  class Proj {
    constructor(world, sp, x, y) {
      this.world = world; this.proj = true;
      this.b = new BC.Body(x, y + 4, 8, 8);
      this.b.noClip = true;
      this.vx = sp.vx; this.vy = sp.vy; this.grav = sp.grav || 0;
      this.dmg = sp.dmg; this.grade = sp.grade; this.kind = sp.kind; this.owner = sp.owner;
      this.life = sp.life; this.face = BC.sign(sp.vx) || 1; this.hitSet = new Set();
      this.reflected = false; this.anim = sp.kind; this.animT = 0; this.sheet = 'fx';
    }
    get x() { return this.b.x; }
    tick() {
      this.animT++;
      this.vy += this.grav;
      this.b.x += this.vx; this.b.y += this.vy;
      if (--this.life <= 0 || this.world.room.solidPx(this.b.x, this.b.y - 4)) { this.pop(); return; }
      const box = [this.b.x - 4, this.b.y - 8, 8, 8];
      if (!this.reflected) {
        const out = this.world.enemyAttack(this, { dmg: this.dmg, grade: this.grade, knock: 2, id: 'proj' }, box, { world: true });
        if (out === 'parried') {
          this.reflected = true; this.vx = -this.vx * 1.4; this.vy = -Math.abs(this.vy) * 0.5; this.grav = 0; this.life = 90;
        } else if (out && out !== 'dodged') this.pop();
      } else {
        for (const e of this.world.ents) {
          if (!e.enemy || e.dead || !e.hurtbox) continue;
          const hb = e.hurtbox(); if (!hb || !BC.overlap(box, hb)) continue;
          e.takeHit(this.world.player, { dmg: this.dmg * 2, post: 18, knock: 2, dir: BC.sign(this.vx), heavy: true });
          this.world.event('hit', { x: this.b.x, y: this.b.y - 4, dir: BC.sign(this.vx), dmg: this.dmg * 2, heavy: true, target: e });
          this.pop(); break;
        }
      }
    }
    onParried() { }
    pop() { this.dead = true; this.remove = true; this.world.event('proj_pop', { x: this.b.x, y: this.b.y - 4, kind: this.kind }); }
  }

  // ---------------------------------------------------------------- simple entities
  // NPCs: talk = story id (or fn(game, npc) -> id); scripted: walkTo/speed/faceAfter, hold = held anim
  function npc(world, sp, x, y) {
    const base = sp.anim || 'idle';
    const n = {
      world, npc: true, tag: sp.tag, b: new BC.Body(x + (sp.dx || 0), y, sp.w || 12, sp.h || 40), face: sp.face || -1, sheet: sp.sheet, anim: base, animT: 0,
      baseAnim: base, name: sp.name, talk: sp.talk, reach: sp.reach || 30, hidden: !!sp.hidden, solid: false,
      walkTo: null, speed: 1, faceAfter: 0, hold: null,
      interact() { if (this.talk) world.startStory(typeof this.talk === 'function' ? this.talk(world.game, this) : this.talk, { npc: this }); },
      canInteract() { return !!this.talk && !this.hidden && this.walkTo == null; },
      setAnim(a) { if (this.anim !== a) { this.anim = a; this.animT = 0; } },
      tick() {
        this.animT++;
        const b = this.b;
        if (this.walkTo != null) {
          const dx = this.walkTo - b.x;
          if (Math.abs(dx) > this.speed) { this.face = BC.sign(dx); b.vx = this.face * this.speed; this.setAnim(this.speed > 1.8 ? 'run' : 'walk'); }
          else { b.x = this.walkTo; b.vx = 0; this.walkTo = null; if (this.faceAfter) this.face = this.faceAfter; this.setAnim(this.hold || this.baseAnim); }
        } else {
          b.vx = 0;
          if (this.hold) this.setAnim(this.hold);
          else if (sp.lookAt !== false && world.player && !this.hidden) { const d = world.player.b.x - b.x; if (Math.abs(d) < 70) this.face = BC.sign(d) || this.face; }
        }
        if (!sp.float) { if (!b.ground || b.vy < 0) b.vy = Math.min(b.vy + 0.34, 7); BC.phys.move(world.room, b); }
        else b.x += b.vx;
      },
    };
    return n;
  }
  function rest(world, sp, x, y) {
    return {
      world, rest: true, b: new BC.Body(x, y, 16, 32), face: 1, sheet: sp.sheet || 'props', anim: 'altar', animT: 0, id: sp.id || (world.room.id + ':rest'), reach: 28, tag: sp.tag,
      get lit() { return !!(world.game.rests && world.game.rests[this.id]); },
      // with the holy sword the altar opens its menu (rest / resonance skills / form pair: BC.C2.altarMenu)
      interact() {
        if (world.game.flags.sword_granted && BC.C2 && BC.C2.altarMenu) world.startStory([{ menu: w => BC.C2.altarMenu(w, this) }], { altar: this });
        else world.rest(this);
      },
      tick() { this.animT++; },
    };
  }
  function pickup(world, sp, x, y) {
    const key = world.room.id + ':' + (sp.id || (x + ',' + y));
    if (world.game.taken && world.game.taken[key]) return null;
    return {
      world, pickup: true, b: new BC.Body(x, y - 2, 10, 10), face: 1, sheet: sp.sheet || 'props', anim: sp.item || 'shard', animT: 0, item: sp.item || 'shard', amount: sp.amount || 1, key, reach: 22, tag: sp.tag,
      name: sp.name, story: sp.story, manual: !!sp.manual,
      // picked up by touch; `manual: true` pickups need the interact button instead
      interact() { world.take(this); },
      canInteract() { return this.manual; },
      tick() {
        this.animT++;
        if (this.manual || this.dead || world.cutscene) return;
        const p = world.player;
        if (!p || p.state === 'dead') return;
        const hb = p.hurtbox();
        if (hb && BC.overlap(hb, [this.b.x - 7, this.b.y - 12, 14, 14])) world.take(this);
      },
    };
  }
  function trigger(world, sp, x, y) {
    return {
      world, trigger: true, b: new BC.Body(x, y, (sp.w || 1) * T, (sp.h || 3) * T), face: 1, fired: false,
      tick() {
        if (this.fired) return;
        const p = world.player.b;
        const x0 = this.b.x - T / 2, x1 = x0 + this.b.w;
        if (p.x >= x0 && p.x <= x1 && p.y <= this.b.y + 2 && p.y >= this.b.y - this.b.h) {
          if (sp.once && world.game.flags[sp.once]) { this.fired = true; return; }
          this.fired = true;
          if (sp.once) world.game.flags[sp.once] = true;
          if (sp.story) world.startStory(sp.story, { trigger: this });
          if (sp.run) sp.run(world, this);
        }
      },
    };
  }
  function proj(world, sp, x, y) { return new Proj(world, sp, x, y); }
  function enemy(world, sp, x, y) {
    const def = BC.ENEMIES[sp.k];
    if (!def) { console.warn('no enemy', sp.k); return null; }
    if (sp.flag && world.game.flags[sp.flag]) return null;   // unique enemy already beaten
    const Ctor = def.cls ? BC[def.cls] : Enemy;
    return new Ctor(world, Object.assign({ id: sp.k }, def), x, y, sp);
  }
  function deco(world, sp, x, y) {
    return { world, deco: true, tag: sp.tag, b: new BC.Body(x, y, 8, 8), face: sp.face || 1, sheet: sp.sheet || 'props', anim: sp.anim, animT: 0, depth: sp.depth, tick() { this.animT++; } };
  }
  Object.assign(BC.ENT = BC.ENT || {}, { npc, rest, pickup, trigger, proj, enemy, deco });
})(typeof window !== 'undefined' ? window : globalThis);
