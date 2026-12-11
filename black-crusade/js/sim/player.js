/* The knight: movement and combat state machine (60 Hz, deterministic). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;

  const K = BC.PK = {
    RUN: 2.75, ACC: 0.5, DEC: 0.7, AIR_ACC: 0.38, AIR_DEC: 0.2,
    GRAV: 0.30, GRAV_FALL: 0.36, GRAV_CUT: 0.66, MAX_FALL: 7.2,
    JUMP_V: -6.6, COYOTE: 6, JBUF: 7,
    WALL_FALL: 1.5, WJ_VX: 3.3, WJ_VY: -6.2, WJ_LOCK: 9,
    DODGE: 24, DODGE_IF: [1, 11], DODGE_V: 4.3, DODGE_CD: 4,
    ADODGE: 18, ADODGE_IF: [1, 9], ADODGE_V: 4.5,
    HURT: 16, INV_HIT: 39,
    HEAL_T: 51, HEAL_AT: 33, HEAL_FRAC: 0.35,
    PARRY_T: 20, PARRY_CD: 12, RIPOSTE: 14, COUNTER_WIN: 32,
    CLIMB: 15, HANG_GRACE: 12,
    W: 12, H: 40,
  };

  class Player {
    constructor(world, x, y, prog) {
      this.world = world;
      this.kind = 'player';
      this.b = new BC.Body(x, y, K.W, K.H);
      this.face = 1;
      this.prog = prog;                // persistent progress (stats, unlocks)
      this.form = prog.form || 'long';
      this.sheet = prog.hero + '_' + this.form;
      this.state = 'move'; this.st = 0;
      this.anim = 'idle'; this.animT = 0; this.animSpeed = 1;
      this.hpMax = BC.heroHpMax(prog); this.hp = prog.hp != null ? Math.min(prog.hp, this.hpMax) : this.hpMax;
      this.flasks = prog.flasks != null ? prog.flasks : prog.flaskMax;
      this.res = prog.res || 0;
      this.coyote = 0; this.jbuf = 0; this.abuf = 0; this.hbuf = 0; this.dbuf = 0; this.pbuf = 0;
      this.airDodge = 1; this.inv = 0; this.iframe = false;
      this.dodgeCd = 0; this.parryCd = 0; this.wjLock = 0; this.hangGrace = 0;
      this.combo = null; this.move = null; this.mi = null; this.hitSet = new Set();
      this.charge = 0; this.counterT = 0; this.landT = 0; this.jumpHeld = false;
      this.lastSafe = { x, y }; this.safeT = 0;
      this.skillCd = [0, 0]; this.skill = null; this.skillD = null; this.skillTotal = 0; this.swapT = 0;
      this.ledgeAt = null; this.climbTo = null;
      this.ctrl = true;                 // false during cutscenes
      this.script = null;               // {walkTo, face, anim}
      this.events = [];
      this.stats = { kills: 0, parries: 0, hits: 0, uses: {} };
    }

    get x() { return this.b.x; } get y() { return this.b.y; }
    hurtbox() { return [this.b.x - 6, this.b.y - 40, 12, 40]; }
    setState(s, anim) { this.state = s; this.st = 0; if (anim) this.play(anim); }
    play(anim, keep) { if (this.anim !== anim || !keep) { this.anim = anim; this.animT = 0; } }
    setForm(f) { this.form = f; this.sheet = this.prog.hero + '_' + f; this.prog.form = f; }

    // ---------------------------------------------------------------- tick
    tick(inp) {
      const b = this.b;
      if (!this.ctrl && this.script && (this.script.walkTo != null || this.script.anim) && this.state !== 'dead') { this.tickScript(); return; }
      if (!this.ctrl) inp = this.scriptInput();
      // input buffers
      if (inp.jumpP) this.jbuf = K.JBUF; else if (this.jbuf > 0) this.jbuf--;
      if (inp.atkP) this.abuf = 10; else if (this.abuf > 0) this.abuf--;
      if (inp.heavyP) this.hbuf = 8; else if (this.hbuf > 0) this.hbuf--;
      if (inp.dodgeP) this.dbuf = 8; else if (this.dbuf > 0) this.dbuf--;
      if (inp.parryP) this.pbuf = 5; else if (this.pbuf > 0) this.pbuf--;
      this.jumpHeld = !!inp.jump;
      if (this.inv > 0) this.inv--;
      if (this.dodgeCd > 0) this.dodgeCd--;
      if (this.parryCd > 0) this.parryCd--;
      if (this.wjLock > 0) this.wjLock--;
      if (this.hangGrace > 0) this.hangGrace--;
      if (this.counterT > 0) this.counterT--;
      if (this.landT > 0) this.landT--;
      if (this.swapT > 0) this.swapT--;
      for (let i = 0; i < 2; i++) if (this.skillCd[i] > 0) this.skillCd[i]--;
      this.iframe = false;
      this.st++;
      this.animT += this.animSpeed;
      const fn = this['st_' + this.state];
      if (fn) fn.call(this, inp);
      // safe ground for spike/pit recovery
      if (b.ground && !b.onPlat && this.state === 'move') {
        if (++this.safeT > 8) { this.lastSafe = { x: b.x, y: b.y }; }
      } else this.safeT = 0;
    }

    dirInput(inp) { return (inp.r ? 1 : 0) - (inp.l ? 1 : 0); }

    runPhysics(inp, opts) {
      const b = this.b;
      opts = opts || {};
      const dir = opts.noControl ? 0 : this.dirInput(inp);
      const maxv = K.RUN * (opts.speed || 1);
      if (b.ground) {
        if (dir) b.vx = BC.approach(b.vx, dir * maxv, K.ACC);
        else b.vx = BC.approach(b.vx, 0, K.DEC);
      } else if (this.wjLock <= 0) {
        if (dir) b.vx = BC.approach(b.vx, dir * maxv, K.AIR_ACC);
        else b.vx = BC.approach(b.vx, 0, K.AIR_DEC);
      }
      if (!opts.noGrav) this.gravity(inp, opts.gravMul || 1);
      BC.phys.move(this.world.room, b);
      if (b.ground) { this.airDodge = 1; this.coyote = K.COYOTE; }
      else if (this.coyote > 0) this.coyote--;
    }

    gravity(inp, mul) {
      const b = this.b;
      let g = b.vy < 0 ? (this.jumpHeld ? K.GRAV : K.GRAV_CUT) : K.GRAV_FALL;
      b.vy = Math.min(b.vy + g * mul, K.MAX_FALL);
    }

    // ---------------------------------------------------------------- states
    st_move(inp) {
      const b = this.b;
      const dir = this.dirInput(inp);
      if (dir && this.wjLock <= 0) this.face = dir;
      // drop through one-way platform
      if (inp.d && this.jbuf > 0 && b.ground && b.onPlat) { b.dropT = 14; b.y += 2; b.ground = false; this.jbuf = 0; this.coyote = 0; }
      // jump
      if (this.jbuf > 0 && (b.ground || this.coyote > 0)) {
        b.vy = K.JUMP_V; this.jbuf = 0; this.coyote = 0; b.ground = false;
        this.emit('jump');
      }
      // wall slide / jump
      const ab = this.prog.abilities;
      const wallDir = b.wallR ? 1 : b.wallL ? -1 : 0;
      if (ab.wall && !b.ground && wallDir && dir === wallDir && b.vy > 0) {
        if (b.vy > K.WALL_FALL) b.vy = K.WALL_FALL;
        this.onWall = wallDir;
        if (this.jbuf > 0) {
          b.vx = -wallDir * K.WJ_VX; b.vy = K.WJ_VY; this.jbuf = 0; this.face = -wallDir; this.wjLock = K.WJ_LOCK;
          this.onWall = 0; this.airDodge = 1;
          this.emit('walljump');
        }
      } else this.onWall = 0;
      const wasAir = !b.ground; const fallV = b.vy;
      this.runPhysics(inp);
      if (b.ground && wasAir) { this.emit('land', { v: fallV }); if (fallV > 4.5) this.landT = 9; }
      // ledge grab
      if (!b.ground && b.vy > -1.2 && this.hangGrace <= 0 && dir === this.face) {
        const lg = BC.phys.ledge(this.world.room, b, this.face);
        if (lg) { this.ledgeAt = lg; this.setState('hang', 'hang'); b.vx = 0; b.vy = 0; this.emit('grab'); return; }
      }
      // actions
      if (this.tryActions(inp)) return;
      // animation
      if (b.ground) {
        if (this.landT > 0 && !dir) this.play('land', true);
        else if (Math.abs(b.vx) > 0.4) this.play('run', true);
        else this.play('idle', true);
      } else if (this.onWall) this.play('wall', true);
      else if (b.vy < -1.6) this.play('jump', true);
      else if (b.vy < 1.6) this.play('apex', true);
      else this.play('fall', true);
    }

    tryActions(inp) {
      const b = this.b, ab = this.prog.abilities;
      if (this.dbuf > 0 && this.dodgeCd <= 0) {
        const dir = this.dirInput(inp); if (dir) this.face = dir;
        if (b.ground) { this.dbuf = 0; this.setState('dodge', 'dodge'); this.emit('dodge'); return true; }
        if (this.airDodge > 0) { this.dbuf = 0; this.airDodge--; this.setState('airdodge', 'airdodge'); this.emit('dodge'); return true; }
      }
      if (this.pbuf > 0 && this.parryCd <= 0) { this.pbuf = 0; this.setState('parry', 'parry'); this.emit('parry_start'); return true; }
      if (this.abuf > 0) {
        this.abuf = 0;
        if (this.counterT > 0) return this.startMove('counter');
        if (!b.ground) {
          if (inp.d) return this.startMove('down');
          if (inp.u) return this.startMove('up');
          return this.startMove('air1');
        }
        if (inp.u) return this.startMove('up');
        return this.startMove('a1');
      }
      if (this.hbuf > 0 && b.ground) { this.hbuf = 0; return this.startMove('heavy'); }
      if (inp.healP && b.ground && this.flasks > 0 && this.hp < this.hpMax) { this.setState('heal', 'heal'); this.emit('heal_start'); return true; }
      if (inp.swapP && ab.swap && this.prog.forms.length > 1) { this.cycleForm(); }
      if ((inp.s1P || inp.s2P) && ab.skills) {
        const slot = inp.s1P ? 0 : 1;
        const id = this.prog.skills[slot];
        if (id && BC.SKILLS && BC.SKILLS[id]) {
          const sk = BC.SKILLS[id];
          if (this.skillCd[slot] <= 0 && this.res >= sk.cost && (!sk.cond || sk.cond(this))) {
            this.res -= sk.cost; this.skillCd[slot] = sk.cd * 60;
            this.startSkill(sk);
            return true;
          } else this.emit('skill_no', { slot, id, cd: this.skillCd[slot] > 0 });
        }
      }
      return false;
    }

    // resonance skill (js/data/skills.js): sk.start(p, d) now, sk.tick(p, t, inp, d) each tick until
    // it returns 'end' or sk.total(p) ticks pass; d is per-use scratch data
    startSkill(sk) {
      const sd = BC.ANIM_KNIGHTS && BC.ANIM_KNIGHTS[this.sheet];
      this.skill = sk; this.skillD = {};
      this.skillTotal = typeof sk.total === 'function' ? sk.total(this) : (sk.total || 30);
      this.setState('skill', sd && sd.anims[sk.anim] ? sk.anim : 'a1');
      this.move = 'skill_' + sk.id; this.hitSet.clear();
      this.abuf = 0; this.hbuf = 0;
      this.stats.uses['skill_' + sk.id] = (this.stats.uses['skill_' + sk.id] || 0) + 1;
      this.emit('skill', { id: sk.id, form: this.form });
      if (sk.start) sk.start(this, this.skillD);
    }

    // swap to the other prepared form; a short flourish (the view draws it) and no lost momentum
    cycleForm() {
      const forms = this.prog.forms;
      const i = forms.indexOf(this.form);
      this.setForm(forms[(i + 1) % forms.length]);
      this.abuf = 0; this.swapT = 16; this.emit('swap', { form: this.form });
    }

    // a move with altered numbers (skills: the stance's riposte)
    startMoveWith(id, mi) {
      this.move = id; this.mi = mi; this.hitSet.clear();
      this.setState('attack', mi.anim);
      this.charge = 0;
      this.emit('swing', { id, form: this.form });
      return true;
    }

    startMove(id) {
      const mi = BC.moveInfo(this.sheet, this.form, id);
      this.move = id; this.mi = mi; this.hitSet.clear();
      this.setState('attack', mi.anim);
      this.charge = 0;
      if (id === 'down') { this.b.vy = Math.min(this.b.vy, -1.0); }
      if (mi.air && !this.b.ground) this.b.vy = Math.min(this.b.vy, 0.5);
      this.stats.uses[id] = (this.stats.uses[id] || 0) + 1;
      this.emit('swing', { id, form: this.form });
      return true;
    }

    st_attack(inp) {
      const b = this.b, mi = this.mi;
      const t = this.st - 1;
      // ground lunges
      if (b.ground) {
        b.vx = BC.approach(b.vx, 0, 0.45);
        if (mi.lunge) for (const [lt, v] of mi.lunge) if (t === lt) b.vx = this.face * v;
      } else {
        const dir = this.dirInput(inp);
        if (dir) b.vx = BC.approach(b.vx, dir * K.RUN * 0.8, 0.25);
      }
      // gravity: air swings hang a little
      if (!b.ground) {
        if (this.move === 'down') b.vy = Math.min(b.vy + 0.42, 6.5);
        else this.gravity(inp, t < mi.act[1] ? 0.45 : 0.9);
      }
      BC.phys.move(this.world.room, b);
      if (b.ground) { this.airDodge = 1; this.coyote = K.COYOTE; }
      // charge
      if (this.move === 'heavy' && mi.chargeFrom != null && inp.heavy && t === mi.starts[mi.chargeFrom + 1] - 1) {
        this.setState('charge', 'charge'); this.charge = 0; this.emit('charge_start'); return;
      }
      // hit
      if (t === mi.act[0]) this.emit('slash', { id: this.move, form: this.form, heavy: !!mi.heavyHit, anim: mi.anim });
      if (t >= mi.act[0] && t < mi.act[1]) {
        this.world.playerAttack(this, mi);
      }
      // air move landing
      if (mi.air && b.ground && t > 2) {
        this.emit('land', { v: 3 });
        this.landT = 6; this.setState('move'); return;
      }
      // combo chain
      if (mi.chain && this.abuf > 0 && t >= mi.chainAt) {
        if (!mi.air || !b.ground) { this.abuf = 0; this.startMove(mi.chain); return; }
      }
      if (t >= mi.cancel) {
        if (this.dbuf > 0 || this.pbuf > 0 || (this.jbuf > 0 && b.ground)) { this.setState('move'); this.st_move(inp); return; }
        if (this.abuf > 0 && !mi.chain && !mi.air && this.move !== 'a3') { this.setState('move'); this.st_move(inp); return; }
      }
      if (t + 1 >= mi.total) { this.setState('move'); }
    }

    st_charge(inp) {
      const b = this.b;
      b.vx = BC.approach(b.vx, 0, 0.5);
      this.gravity(inp, 1);
      BC.phys.move(this.world.room, b);
      this.charge++;
      if (this.charge === 42) this.emit('charge_full');
      if (!inp.heavy || this.charge >= 60) {
        const lvl = Math.min(1, this.charge / 60);
        const mi = Object.assign({}, BC.moveInfo(this.sheet, this.form, 'release'));
        const base = BC.MOVES[this.form] ? BC.MOVES[this.form].heavy : BC.MOVES.long.heavy;
        mi.dmg = BC.lerp(base.dmg, mi.dmg, lvl);
        mi.post = BC.lerp(base.post, mi.post, lvl);
        mi.chargeLvl = lvl;
        this.move = 'release'; this.mi = mi; this.hitSet.clear();
        this.setState('attack', 'release');
        this.emit('release', { lvl });
      }
    }

    st_dodge(inp) {
      const b = this.b;
      const t = this.st - 1;
      this.iframe = t >= K.DODGE_IF[0] && t < K.DODGE_IF[1];
      if (t < 13) b.vx = this.face * K.DODGE_V;
      else b.vx = BC.approach(b.vx, 0, 0.55);
      this.gravity(inp, 1);
      BC.phys.move(this.world.room, b);
      if (!b.ground && this.coyote > 0) this.coyote--;
      if (b.ground) this.coyote = K.COYOTE;
      if (t >= 16) {
        if (this.jbuf > 0 && (b.ground || this.coyote > 0)) { this.setState('move'); this.st_move(inp); return; }
        if (this.abuf > 0) { this.setState('move'); if (this.tryActions(inp)) return; }
      }
      if (t + 1 >= K.DODGE) { this.dodgeCd = K.DODGE_CD; this.setState('move'); }
    }

    st_airdodge(inp) {
      const b = this.b;
      const t = this.st - 1;
      this.iframe = t >= K.ADODGE_IF[0] && t < K.ADODGE_IF[1];
      if (t < 11) { b.vx = this.face * K.ADODGE_V; b.vy = 0; }
      else { b.vx = BC.approach(b.vx, this.face * K.RUN * 0.6, 0.3); this.gravity(inp, 1); }
      BC.phys.move(this.world.room, b);
      if (b.ground) { this.setState('move'); return; }
      if (t >= 12 && this.abuf > 0) { this.setState('move'); if (this.tryActions(inp)) return; }
      if (t + 1 >= K.ADODGE) this.setState('move');
    }

    parryWindow() {
      return BC.WEAPONS[this.form].parry + (this.prog.bonus && this.prog.bonus.parry || 0);
    }

    st_parry(inp) {
      const b = this.b;
      b.vx = BC.approach(b.vx, 0, 0.6);
      this.gravity(inp, b.ground ? 1 : 0.5);
      BC.phys.move(this.world.room, b);
      if (this.st >= K.PARRY_T) { this.parryCd = K.PARRY_CD - K.PARRY_T > 0 ? K.PARRY_CD - K.PARRY_T : 0; this.setState('move'); }
    }

    parrying() {
      if (this.state === 'skill') return !!(this.skill.window && this.skill.window(this, this.skillD));
      return this.state === 'parry' && this.st <= this.parryWindow();
    }

    onParry(src) {
      this.setState('riposte', 'riposte');
      this.inv = Math.max(this.inv, 10);
      this.counterT = K.COUNTER_WIN;
      this.gainRes(12 + (this.prog.bonus && this.prog.bonus.parryRes || 0));
      this.stats.parries++;
      this.parryCd = 0;
    }

    st_riposte(inp) {
      const b = this.b;
      b.vx = BC.approach(b.vx, 0, 0.6);
      this.gravity(inp, 1);
      BC.phys.move(this.world.room, b);
      if (this.st > 4 && (this.abuf > 0 || this.dbuf > 0 || this.pbuf > 0 || this.jbuf > 0)) { this.setState('move'); this.st_move(inp); return; }
      if (this.st >= K.RIPOSTE) this.setState('move');
    }

    st_hurt(inp) {
      const b = this.b;
      b.vx = BC.approach(b.vx, 0, 0.18);
      this.gravity(inp, 1);
      BC.phys.move(this.world.room, b);
      if (this.st >= K.HURT) this.setState('move');
    }

    // held fast (a smuggler's net, ch5): no walking, jumping, dodging or parrying for t ticks; each
    // attack press tears at the cords (-8 ticks); a hit ends it (takeHit -> hurt). The source may
    // pull on the line through rootVx. Returns false when it cannot take hold (i-frames, cutscene...).
    root(t, src) {
      if (this.state === 'dead' || this.iframe || this.inv > 0 || !this.ctrl) return false;
      this.rootT = t; this.rootSrc = src || null; this.rootVx = 0;
      this.charge = 0; this.combo = null; this.b.vx = 0;
      const sd = BC.ANIM_KNIGHTS && BC.ANIM_KNIGHTS[this.sheet];
      this.setState('rooted', sd && sd.anims.pain ? 'pain' : 'hurt');
      this.emit('rooted', { t });
      return true;
    }

    st_rooted(inp) {
      const b = this.b;
      b.vx = BC.approach(b.vx, this.rootVx || 0, 0.5);
      this.gravity(inp, 1);
      BC.phys.move(this.world.room, b);
      if (inp.atkP) { this.rootT -= 8; this.emit('root_tear'); }
      if (--this.rootT <= 0) { this.rootT = 0; this.rootVx = 0; this.abuf = 0; this.setState('move'); this.emit('root_free'); }
    }

    st_heal(inp) {
      const b = this.b;
      this.runPhysics(inp, { speed: 0.35 });
      const dir = this.dirInput(inp); if (dir) this.face = dir;
      if (this.st === K.HEAL_AT) {
        this.flasks--; this.prog.flasks = this.flasks;
        const amt = Math.round(this.hpMax * K.HEAL_FRAC * (1 + (this.prog.bonus && this.prog.bonus.heal || 0)));
        this.hp = Math.min(this.hpMax, this.hp + amt);
        this.emit('heal', { amt });
      }
      if (this.st >= K.HEAL_T) this.setState('move');
      else if (this.st > K.HEAL_AT && (this.dbuf > 0 || this.abuf > 0)) { this.setState('move'); this.st_move(inp); }
    }

    st_hang(inp) {
      const b = this.b, lg = this.ledgeAt;
      b.x = lg.x - this.face * (b.w / 2 + 1);
      b.y = lg.y + b.h - 4;
      b.vx = 0; b.vy = 0;
      this.airDodge = 1;
      const dir = this.dirInput(inp);
      if (this.st < 4) return;
      if (inp.u || dir === this.face) {
        const to = BC.phys.standOn(this.world.room, b, lg, this.face);
        if (to) { this.climbTo = to; this.setState('climb', 'climb'); this.emit('climb'); return; }
      }
      if (this.jbuf > 0) {
        this.jbuf = 0;
        if (dir === -this.face) { b.vx = -this.face * 2.6; this.face = -this.face; }
        b.vy = K.JUMP_V * 0.92; this.hangGrace = 10; this.setState('move'); this.emit('jump'); return;
      }
      if (inp.d || dir === -this.face) { this.hangGrace = K.HANG_GRACE; b.y += 2; this.setState('move'); }
    }

    st_climb() {
      const b = this.b, to = this.climbTo, lg = this.ledgeAt;
      const t = this.st / K.CLIMB;
      const sx = lg.x - this.face * (b.w / 2 + 1), sy = lg.y + b.h - 4;
      if (t < 0.6) { b.x = sx; b.y = BC.lerp(sy, to.y, t / 0.6); }
      else { b.x = BC.lerp(sx, to.x, (t - 0.6) / 0.4); b.y = to.y; }
      b.vx = 0; b.vy = 0;
      if (this.st >= K.CLIMB) { b.x = to.x; b.y = to.y; b.ground = true; this.setState('move'); }
    }

    st_skill(inp) {
      const sk = this.skill;
      const r = sk.tick(this, this.st - 1, inp, this.skillD);
      if (this.state !== 'skill') return;      // the skill switched state itself (stance riposte)
      if (r === 'end' || this.st >= this.skillTotal) { this.iframe = false; this.setState('move'); }
    }

    st_dead() {
      const b = this.b;
      b.vx = BC.approach(b.vx, 0, 0.2);
      b.vy = Math.min(b.vy + K.GRAV_FALL, K.MAX_FALL);
      BC.phys.move(this.world.room, b);
      if (this.st === 100) this.world.onPlayerDead();
    }

    st_kneel(inp) {
      const b = this.b; b.vx = 0;
      this.gravity(inp, 1); BC.phys.move(this.world.room, b);
      if (this.ctrl && this.st > 20 && (this.dirInput(inp) || inp.jumpP || inp.atkP || inp.dodgeP)) this.setState('move');
    }

    st_idle(inp) {   // scripted stand (cutscenes)
      const b = this.b;
      b.vx = BC.approach(b.vx, 0, K.DEC);
      this.gravity(inp, 1); BC.phys.move(this.world.room, b);
    }

    // ---------------------------------------------------------------- combat
    gainRes(n) { this.res = Math.min(100, this.res + n); }

    // called by world when an enemy attack overlaps this hurtbox; returns outcome
    takeHit(src, atk) {
      if (this.state === 'dead') return 'none';
      if (this.iframe) return 'dodged';
      if (this.inv > 0) return 'none';
      const facing = BC.sign(src.x - this.b.x) === this.face || Math.abs(src.x - this.b.x) < 4;
      if (this.parrying() && facing && atk.grade !== 'unblockable') {
        const sk = this.state === 'skill' ? this.skill : null;
        if (atk.grade !== 'heavy' || BC.WEAPONS[this.form].parryHeavy || (sk && sk.parryAll)) {
          if (sk && sk.onParry) { this.stats.parries++; this.gainRes(6); sk.onParry(this, src, this.skillD); }
          else this.onParry(src);
          return 'parried';
        }
      }
      // damage
      const def = this.prog.def || 0;
      let dmg = Math.round(atk.dmg * 100 / (100 + def));
      if (this.prog.assist) dmg = Math.max(1, Math.round(dmg * this.prog.assist));
      this.hp -= dmg; this.lastDmg = dmg;
      this.inv = K.INV_HIT;
      this.stats.hits++;
      const dir = BC.sign(this.b.x - src.x) || -this.face;
      if (this.hp <= 0) {
        this.hp = 0; this.setState('dead', 'death');
        this.b.vx = dir * 2; this.b.vy = -2;
        this.emit('die');
        return 'killed';
      }
      if (this.state !== 'heal' || this.st < K.HEAL_AT) {
        this.setState('hurt', 'hurt');
        this.b.vx = dir * (atk.knock || 2.4);
        if (!this.b.ground || atk.launch) this.b.vy = atk.launch || -2.4;
      }
      this.emit('hurt', { dmg });
      return 'hit';
    }

    hazard(dmg) {   // spikes / pits: damage and return to the last safe spot
      if (this.state === 'dead') return;
      this.hp -= dmg;
      this.emit('hurt', { dmg, hazard: true });
      if (this.hp <= 0) { this.hp = 0; this.setState('dead', 'death'); this.emit('die'); return; }
      this.b.x = this.lastSafe.x; this.b.y = this.lastSafe.y; this.b.vx = 0; this.b.vy = 0;
      this.inv = K.INV_HIT; this.setState('move');
      this.emit('respawn_safe');
    }

    emit(type, data) { this.world.event(type, Object.assign({ who: this, x: this.b.x, y: this.b.y }, data || {})); }

    // ---------------------------------------------------------------- scripted control
    // cutscenes: this.script = {walkTo: x, speed, face, anim} (anim = held animation once arrived)
    tickScript() {
      const b = this.b, s = this.script;
      this.st++; this.animT += this.animSpeed;
      if (this.inv > 0) this.inv--;
      if (s.walkTo != null) {
        const dx = s.walkTo - b.x, sp = s.speed || 1.1;
        if (Math.abs(dx) > Math.max(1.5, sp)) {
          this.face = dx > 0 ? 1 : -1;
          b.vx = this.face * sp;
          if (this.state !== 'move') this.setState('move');
          this.play(sp > 1.8 ? 'run' : 'walk', true);
        } else {
          b.x = s.walkTo; b.vx = 0; s.walkTo = null;
          if (s.face) this.face = s.face;
          if (!s.anim) this.play('idle', true);
        }
      } else b.vx = BC.approach(b.vx, 0, K.DEC);
      if (s.walkTo == null && s.anim) { if (this.state !== 'idle') this.setState('idle'); this.play(s.anim, true); }
      this.gravity({ jump: false }, 1);
      BC.phys.move(this.world.room, b);
    }
    // persistent stats live in prog between rooms and saves
    snapshot() { this.prog.hp = this.hp; this.prog.flasks = this.flasks; this.prog.res = this.res; }
    restore(full) {
      this.hpMax = BC.heroHpMax(this.prog);
      if (full) { this.hp = this.hpMax; this.flasks = this.prog.flaskMax; }
      else { this.hp = this.prog.hp != null ? Math.min(this.prog.hp, this.hpMax) : this.hpMax; this.flasks = this.prog.flasks != null ? this.prog.flasks : this.prog.flaskMax; }
      this.res = this.prog.res || 0;
      this.inv = 0; this.charge = 0; this.combo = null; this.script = null; this.ctrl = true;
      this.setState('move', 'idle');
    }
    scriptInput() {
      const s = this.script, inp = {};
      if (s && s.walkTo != null) {
        const dx = s.walkTo - this.b.x;
        if (Math.abs(dx) > 2) { if (dx > 0) inp.r = true; else inp.l = true; }
        else { s.walkTo = null; if (s.face) this.face = s.face; }
      }
      return inp;
    }
  }
  BC.Player = Player;

  BC.heroHpMax = function (prog) {
    return 120 + 3 * (prog.level - 1) + 16 * (prog.lifeShards || 0);
  };
  BC.heroAtk = function (prog) {
    return 20 + (prog.level - 1) + 4 * (prog.upgrade || 0);
  };
})(typeof window !== 'undefined' ? window : globalThis);
