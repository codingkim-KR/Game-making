/* 성인 네브 (B-MKT-B02), 40: the boy from the smugglers' cage who grew up on the boundary and now runs the market's debt trade
   from his "shelter". 1.88 m, a neat black coat, a short sword, a hook-ring knife, a ledger on his belt and a faded cargo tag
   on his wrist. Def: js/data/enemies_s4.js (BC.ENEMIES.neb); art js/data/anim_s4.js (boss_neb, fx_s4); arena
   js/data/rooms/arena_s4.js (the real room s4_shelter uses the same layout). He never claims to know the knight.
   Attacks (damage numbers in the def):
     빚진 두 걸음   the bracelet shakes, the sword tip stops twice, a short dash and one cut (normal).
     돌아온 고리   the hook knife flat at his side, thrown level 5.5 m and back on the same line (normal each way). While it is out
                   and until he has it again he is open: damage x1.25, posture x1.5. Parry it and it drops: he fumbles.
     닫힌 거래 (phase 2)  one of the two side lane boards flashes three times; then a cargo sled slides in from the knight's end to a
                   step short of him (unblockable, low: jump it, or cross to the open side); he checks the ledger after (open).
     구조자의 빈자리 (phase 3)  turns away as if leaving, the wrist twists, a thrust back (normal; watch the wrist, not the feet).
     남은 장부 (phase 3)  hooks the knife in the ledger ring, two floor chains, left then right 0.7 s apart, ~6 m each (heavy:
                   only the great sword parries; the side whose chain has gone is safe).
   Hostage device (the debt posts): two posts at the arena ends each hold one debtor on a chain. At 65 % (with phase 2) and at 35 %
   (phase 3) he is in a crisis: he hauls the debtor of the post farthest from the knight in front of him by a tether and takes no
   damage behind it. A swing that lands on the debtor does nothing to him and costs the knight (-25 resonance, pushed back, the
   shield is held longer, flag s4_hostage_hit). The way out: the lit post's lock (strike it once) cuts the tether, the debtor
   runs, Neb reels (x1.25 damage, ~2 s). He still throws the hook and slides the sled behind the shield; after 7 s he lets the
   debtor go himself (no reward). Nothing the knight does can hurt a debtor.
   Story API (BC.S4): startNeb(w) locks the arena (room.def.arena, tiles), wakes him and plays the boss track; nebTrigger(w) is
   the room trigger (a hook BC.S4.onNebIntro(w), when set, plays first and must call startNeb); nebAnim(w, anim).
   Death: flags.neb_down, event 'neb_down', the arena opens, the debtors' tethers are off; he kneels, falls; story
   's4_neb_down' starts if it exists. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const Mob = BC.Mob;

  const SHIELD_MAX = 420, SHIELD_FRONT = 22, HOOK_LEN = 140, HOOK_V = 5, SLED_V = 3.2, CHAIN_LEN = 150;
  const FORM_HP = { long: 1.25, great: 1.0, rapier: 0.85 };
  const NOHIT = { dormant: 1, kneel: 1, dead: 1, haul: 1, cue: 1 };
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }
  const toast = (t, c) => { if (BC.C1 && BC.C1.toast) BC.C1.toast(t, c || 0xe6c065); };

  // a red band on the floor (mark 'zone'; bots read e.warn as a danger): x = centre, w = width, life in ticks
  function nebwarn(world, sp, x, y) {
    return {
      world, warn: true, proj: true, mark: 'zone', b: new BC.Body(x, y, sp.w, 2), face: 1, t: 0, life: sp.life, alpha: 0.5,
      tick() {
        this.t++;
        this.alpha = 0.35 + 0.35 * (0.5 + 0.5 * Math.sin(this.t * 0.45));
        if (this.t > this.life) kill(this);
      },
    };
  }

  // ================================================================ the hook-ring knife
  // out HOOK_LEN px along the floor at hand height, then back to the hand on the same line
  function nebhook(world, sp, x, y) {
    return {
      world, proj: true, nebhook: true, b: new BC.Body(x, y, 14, 8), face: sp.face, vx: sp.face * HOOK_V, owner: sp.owner, grade: 'normal',
      sheet: 'fx_s4', anim: 'hook', animT: 0, depth: 9, t: 0, x0: x, back: false, hitSet: new Set(), dmg: sp.dmg, dropped: 0,
      get x() { return this.b.x; },
      tick() {
        this.animT++; this.t++;
        const b = this.b, o = this.owner;
        if (this.dropped) { if (++this.dropped > 22) { kill(this); } b.y += 0.5; return; }
        if (!this.back) {
          b.x += this.vx;
          if (Math.abs(b.x - this.x0) >= HOOK_LEN || world.room.solidPx(b.x + sign(this.vx) * 8, b.y - 4)) {
            this.back = true; this.vx = -this.vx; this.hitSet.clear(); this.face = -this.face;
            world.event('rattle', { x: b.x, y: b.y - 4 });
          }
        } else {
          b.x += this.vx;
          const tx = o ? o.b.x + o.face * 14 : this.x0;
          if ((this.vx > 0 && b.x >= tx) || (this.vx < 0 && b.x <= tx)) { this.caught(); return; }
        }
        const out = world.enemyAttack(this, { dmg: this.dmg, grade: 'normal', knock: 2.6, id: 'ring' }, [b.x - 9, b.y - 6, 18, 9], { world: true });
        if (out === 'parried') this.dropHook();
      },
      onParried() { },
      dropHook() {
        this.dropped = 1; this.vx = 0; this.proj = false;
        world.event('proj_pop', { x: this.b.x, y: this.b.y - 4, kind: 'debris' });
        if (this.owner && this.owner.hookLost) this.owner.hookLost();
      },
      caught() {
        kill(this);
        if (this.owner && this.owner.hookCaught) this.owner.hookCaught();
        world.event('rattle', { x: this.b.x, y: this.b.y - 4 });
      },
    };
  }

  // ================================================================ the cargo sled (닫힌 거래)
  function nebsled(world, sp, x, y) {
    return {
      world, nebsled: true, b: new BC.Body(x, y, 40, 24), face: sp.face, vx: sp.face * SLED_V, owner: sp.owner, sheet: 'fx_s4', anim: 'sled', animT: 0,
      depth: 8, t: 0, x0: x, stop: sp.stop, dmg: sp.dmg, hitSet: new Set(), done: 0,
      get x() { return this.b.x; },
      tick() {
        this.animT++; this.t++;
        const b = this.b;
        if (this.done) {
          if (++this.done > 90) { world.event('break', { x: b.x, y: b.y - 6, small: true }); world.spawn({ t: 'deco', sheet: 'fx_s4', anim: 'dust', depth: 9, face: 1 }, b.x, b.y); kill(this); }
          return;
        }
        b.x += this.vx;
        if (this.t % 10 === 1) world.event('land', { x: b.x - this.face * 20, y: b.y, v: 1.6, dust: true });
        world.enemyAttack(this, { dmg: this.dmg, grade: 'unblockable', knock: 3.4, id: 'close' }, [b.x - 20, b.y - 24, 40, 24], { world: true });
        if ((this.vx > 0 && b.x >= this.stop) || (this.vx < 0 && b.x <= this.stop)) { this.done = 1; this.vx = 0; world.event('door', { slam: true, x: b.x, y: b.y - 10 }); world.event('shake', { mag: 2, t: 8 }); }
      },
    };
  }

  // a floor chain line (남은 장부): live for a few ticks, drawn as dust
  function nebchain(world, sp, x, y) {
    return {
      world, nebchain: true, b: new BC.Body(x, y, CHAIN_LEN, 14), face: sp.face, owner: sp.owner, t: 0, dmg: sp.dmg, hitSet: new Set(), x0: sp.x0, x1: sp.x1,
      tick() {
        this.t++;
        if (this.t === 1) {
          world.event('door', { slam: true, x: (this.x0 + this.x1) / 2, y: y - 6 });
          world.event('shake', { mag: 2, t: 8 });
          for (let i = 0; i < 4; i++) world.spawn({ t: 'deco', sheet: 'fx_s4', anim: 'dust', depth: 9, face: 1 }, this.x0 + (this.x1 - this.x0) * (i + 0.5) / 4, y);
        }
        if (this.t <= 9) world.enemyAttack(this, { dmg: this.dmg, grade: 'heavy', knock: 3.0, id: 'ledger' }, [this.x0, y - 14, this.x1 - this.x0, 14], { world: true });
        else kill(this);
      },
    };
  }

  // ================================================================ lane boards
  function nebboard(world, sp, x, y) {
    return {
      world, nebboard: true, tag: sp.tag, b: new BC.Body(x, y, 14, 34), face: 1, sheet: 'fx_s4', anim: 'lamp_off', animT: 0, depth: 7, onT: 0,
      flash(n) { this.onT = n; this.anim = 'lamp_warn'; },
      tick() { this.animT++; if (this.onT > 0 && --this.onT === 0) this.anim = 'lamp_off'; },
    };
  }

  // ================================================================ debt posts + the debtors
  function debtpost(world, sp, x, y) {
    const side = sp.side || (x < world.room.pw / 2 ? -1 : 1);
    return {
      world, debtpost: true, tag: sp.tag || (side < 0 ? 'postL' : 'postR'), side, b: new BC.Body(x, y, 12, 46), face: -side, sheet: 'fx_s4', anim: 'post', animT: 0, depth: 7,
      state: 'bound', hostage: null, who: sp.who || 'npc_refugee', st: 0, init: false,
      get x() { return this.b.x; },
      strikeBox() { return this.state === 'lit' ? [this.b.x - 9, this.b.y - 36, 18, 24] : null; },
      setAnim(a) { if (this.anim !== a) { this.anim = a; this.animT = 0; } },
      home() { return this.b.x + this.face * 18; },
      lights() { this.state = 'lit'; this.setAnim('post_lit'); },
      rebind() { this.state = 'bound'; this.setAnim('post'); },
      // the knight strikes the lit lock: the tether is cut
      struck(p, mi, hb) {
        if (this.state !== 'lit') return;
        world.event('hit', { x: this.b.x, y: this.b.y - 24, dir: sign(this.b.x - p.b.x) || 1, dmg: 1, heavy: false, mat: 'armor' });
        world.event('rattle', { who: this, x: this.b.x, y: this.b.y - 24 });
        const n = world.findTag('neb');
        if (n && n.onCut) n.onCut(this);
      },
      cutFree() { this.state = 'cut'; this.setAnim('post_cut'); },
      tick() {
        this.animT++;
        if (!this.init) {
          this.init = true;
          const d = world.spawn({ t: 'debtor', sheet: this.who, post: this, face: this.face, tag: this.side < 0 ? 'debtorL' : 'debtorR' }, this.home(), this.b.y);
          this.hostage = d;
        }
      },
    };
  }

  function debtor(world, sp, x, y) {
    return {
      world, debtor: true, npc: false, tag: sp.tag, b: new BC.Body(x, y, 12, 40), face: sp.face || 1, sheet: sp.sheet, anim: 'cower', animT: 0, depth: 6, post: sp.post,
      mode: 'bound', walkTo: null, speed: 1.8, hits: 0, name: '채무자', gone: false,
      get x() { return this.b.x; },
      strikeBox() { return this.mode === 'shield' ? [this.b.x - 10, this.b.y - 40, 20, 40] : null; },
      setAnim(a) { if (this.anim !== a) { this.anim = a; this.animT = 0; } },
      // the knight's swing lands on the debtor: nothing happens to him; it costs the knight
      struck(p, mi, hb) {
        if (this.mode !== 'shield') return;
        this.hits++;
        world.game.flags.s4_hostage_hit = true;
        p.res = Math.max(0, (p.res || 0) - 25);
        p.b.vx = -sign(this.b.x - p.b.x) * 3.2;
        world.event('hostage_hit', { x: this.b.x, y: this.b.y - 24, who: this });
        world.event('block', { x: this.b.x - sign(this.b.x - p.b.x) * 6, y: this.b.y - 24, dir: sign(this.b.x - p.b.x) });
        world.hitstop = Math.max(world.hitstop || 0, 4);
        const n = world.findTag('neb');
        if (n && n.shielded) n.shieldT = Math.min(n.shieldT, SHIELD_MAX - 60) - 0;   // he holds on longer
        if (BC.C1 && BC.C1.bark && this.hits === 1) BC.C1.bark(world, this, '그만! 제발!', 1400);
      },
      goTo(x, mode) { this.walkTo = x; this.mode = mode; },
      tick() {
        this.animT++;
        const b = this.b, n = world.findTag('neb');
        if (this.mode === 'shield' && n) {
          // in front of him, facing the knight's side
          const tx = n.b.x + n.face * SHIELD_FRONT;
          b.x += clamp(tx - b.x, -2.4, 2.4);
          this.face = -n.face;
          this.setAnim('cower');
          this.arrived = Math.abs(tx - b.x) < 3;
        } else if (this.walkTo != null) {
          const dx = this.walkTo - b.x;
          if (Math.abs(dx) > this.speed) { this.face = sign(dx); b.vx = this.face * this.speed; this.setAnim('walk'); this.arrived = false; }
          else {
            b.x = this.walkTo; b.vx = 0; this.walkTo = null; this.arrived = true;
            if (this.mode === 'toNeb') this.mode = 'shield';
            else if (this.mode === 'home') { this.mode = 'bound'; if (this.post) { this.face = this.post.face; this.post.rebind(); } this.setAnim('cower'); }
            else if (this.mode === 'flee') { this.mode = 'safe'; this.setAnim('cower'); this.face = this.post ? this.post.face : 1; }
          }
          if (this.mode === 'toNeb' && n) this.walkTo = n.b.x + n.face * SHIELD_FRONT;
        } else {
          b.vx = 0;
          this.setAnim('cower');
        }
        if (this.mode !== 'shield') { if (!b.ground || b.vy < 0) b.vy = Math.min(b.vy + 0.34, 7); BC.phys.move(world.room, b); }
        else { b.vy = 0; }
      },
    };
  }
  Object.assign(BC.ENT, { nebwarn, nebhook, nebsled, nebchain, nebboard, debtpost, debtor });

  // ================================================================ Neb
  class Neb extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.face = spec.face || -1;
      this.crisisDone = 0; this.pendingShield = false; this.shielded = false; this.shieldT = 0; this.dpost = null;
      this.hookOut = false; this.pendingP = 0;
      if (!spec.active) this.setState('dormant', 'idle');
    }
    posts() { return [this.world.findTag('postL'), this.world.findTag('postR')].filter(Boolean); }
    boards() { return [this.world.findTag('boardL'), this.world.findTag('boardR')]; }
    arena() {
      const a = this.world.room.def.arena, w = this.world;
      return a ? { x0: a.x0 * T, x1: a.x1 * T } : { x0: 0, x1: w.room.pw };
    }
    activate() {
      if (this.state !== 'dormant') return;
      this.aggro = true; this.noticed = true; this.cd = 70; this.hold = null;
      // the forms kill at different speeds: his health follows the sword in hand (long 1.25, great 1.0, rapier 0.85)
      const p = this.p, k = (p && FORM_HP[p.form]) || 1;
      this.hpMax = Math.round(this.def.hp2 * k); this.hp = this.hpMax;
      this.setState('chase');
    }
    s_dormant() { this.b.vx = 0; this.play(this.hold || 'idle', true); }
    hurtbox() { return this.shielded || this.state === 'haul' || this.state === 'cue' ? null : super.hurtbox(); }
    // ------------------------------------------------ openings
    weakMul() {
      const a = this.atk;
      if (this.state === 'attack' && a) {
        const t = this.st - 1;
        if (a.id === 'ring' && t >= a.acts[0][0] + 6) return { d: 1.25, p: 1.5 };
        if ((a.id === 'close' || a.id === 'ledger') && t >= a.acts[a.acts.length - 1][1]) return { d: 1.2, p: 1.4 };
        if (a.id === 'void' && t >= a.acts[0][1] + 6) return { d: 1.15, p: 1.3 };
      }
      return { d: 1, p: 1 };
    }
    takeHit(src, h) {
      if (NOHIT[this.state] || this.shielded) return 'none';
      const m = this.weakMul();
      if (m.d !== 1) h = Object.assign({}, h, { dmg: Math.round(h.dmg * m.d) });
      const r = super.takeHit(src, h);
      this.marks();
      this.consume();
      return r;
    }
    postureDmg(n, src) { return super.postureDmg(n * this.weakMul().p, src); }
    marks() {
      const f = this.hp / this.hpMax;
      if (this.hp <= 0) return;
      if (this.phase < 2 && f <= 0.65) this.pendingP = 2;
      if (this.phase < 3 && f <= 0.35) this.pendingP = 3;
      if (this.crisisDone < 2 && f <= (this.crisisDone === 0 ? 0.65 : 0.35)) this.pendingShield = true;
    }
    free() { return this.state === 'chase' && !this.atk; }
    consume() { if (this.free()) this.nextBeat(); }
    nextBeat() {
      if (this.pendingP) { const p = this.pendingP; this.pendingP = 0; this.toPhase(p); return true; }
      if (this.pendingShield) { this.pendingShield = false; this.startHaul(); return true; }
      return false;
    }
    s_chase() {
      if (this.p && this.p.state !== 'dead' && this.nextBeat()) return;
      // too close for any of his strokes: he gives ground (a short step back) and the dash comes from there
      if (this.cd <= 0 && this.canAct() && this.p && this.p.state !== 'dead' && Math.abs(this.dx()) < 31 && Math.abs(this.dy()) < 40) { this.face = sign(this.dx()) || this.face; this.backHold = 4; this.setState('backstep'); return; }
      super.s_chase();
    }
    s_stagger() {
      if (this.anim === 'snap' && this.st >= BC.mobAnimTotal(this.sheet, 'snap', 41)) this.play('stagger');
      super.s_stagger();
    }
    endAttack() {
      super.endAttack();
      if (this.state === 'chase') this.nextBeat();
    }
    onParried(p, atk) {
      if (this.shielded) return;
      super.onParried(p, atk);
    }
    // ------------------------------------------------ phases: the cue, then (at 65 % and 35 %) the crisis
    toPhase(n) {
      this.phase = n;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.hookOut = false;
      this.post = Math.min(this.post, this.postMax * 0.5);
      this.world.event('phase', { who: this, phase: n });
      this.setState('cue', n === 3 ? 'phase3' : 'phase2');
    }
    s_cue() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.face = sign(this.dx()) || this.face;
      const n = BC.mobAnimTotal(this.sheet, this.anim, 68);
      if (this.st >= n) {
        this.cd = 20;
        if (this.pendingShield) { this.pendingShield = false; this.startHaul(); } else this.setState('chase');
      }
    }
    startHaul() {
      const p = this.p, ps = this.posts().filter(q => q.hostage && q.state === 'bound' && q.hostage.mode === 'bound');
      if (!ps.length) { this.crisisDone++; this.setState('chase'); return; }
      // the post farthest from the knight
      ps.sort((a, b) => Math.abs(b.b.x - p.b.x) - Math.abs(a.b.x - p.b.x));
      this.dpost = ps[0];
      this.crisisDone++;
      this.atk = null; this.tele = 0; this.armor = false;
      this.face = sign(this.dx()) || this.face;
      this.dpost.lights();
      this.dpost.hostage.goTo(this.b.x + this.face * SHIELD_FRONT, 'toNeb');
      this.shielded = false;
      this.setState('haul', 'haul');
      this.world.event('rattle', { who: this, x: this.b.x, y: this.b.y - 30 });
      this.world.event('hostage_haul', { who: this, post: this.dpost });
      if (!this.world.game.flags.s4_hint_shield) {
        this.world.game.flags.s4_hint_shield = true;
        toast('인질 뒤의 그는 베이지 않는다 — 불이 켜진 ' + (this.dpost.side < 0 ? '왼쪽' : '오른쪽') + ' 말뚝의 자물쇠를 쳐서 끈을 끊는다', 0xe6c065);
      }
    }
    s_haul() {
      const b = this.b, h = this.dpost && this.dpost.hostage;
      b.vx = approach(b.vx, 0, 0.4);
      this.face = sign(this.dx()) || this.face;
      const n = BC.mobAnimTotal(this.sheet, 'haul', 54);
      if (h && h.mode === 'toNeb') h.walkTo = b.x + this.face * SHIELD_FRONT;
      if ((this.st >= n && h && h.mode === 'shield') || this.st > 150) {
        if (h) { h.mode = 'shield'; }
        this.shielded = true; this.shieldT = 0; this.cd = 70;
        this.setState('shield', 'hold');
      }
    }
    s_shield() {
      const b = this.b, p = this.p;
      b.vx = approach(b.vx, 0, 0.4);
      this.shieldT++;
      if (!p || p.state === 'dead') { this.play('hold', true); return; }
      this.face = sign(this.dx()) || this.face;
      this.play('hold', true);
      if (this.shieldT >= SHIELD_MAX) { this.release('time'); return; }
      if (this.cd <= 0 && this.canAct()) {
        const opts = this.attackOptions(Math.abs(this.dx()), this.dy()).filter(a => a.shield);
        if (opts.length) { this.startAttack(this.pickAttack(opts)); return; }
      }
    }
    // reason: 'time' (he lets the debtor go) | 'dead'
    release(reason) {
      const post = this.dpost, h = post && post.hostage;
      this.shielded = false;
      if (h) h.goTo(post.home(), 'home');
      if (post) post.rebind();
      this.cd = 50;
      if (reason === 'dead') return;
      this.setState('chase');
    }
    // the knight cut the lit post's lock
    onCut(post) {
      if (post !== this.dpost || !(this.shielded || this.state === 'haul')) return;
      const h = post.hostage;
      this.shielded = false;
      post.cutFree();
      if (h) {
        const a = this.arena();
        h.goTo(post.side < 0 ? a.x0 + 22 : a.x1 - 22, 'flee');
        h.setAnim('walk');
      }
      this.world.event('hostage_free', { who: h, x: post.b.x, y: post.b.y - 24 });
      this.atk = null; this.tele = 0; this.armor = false;
      this.broken = 1; this.staggerT = BC.mobAnimTotal(this.sheet, 'snap', 41) + 78;
      this.setState('stagger', 'snap');
      this.world.event('shake', { mag: 2, t: 10 });
    }
    // ------------------------------------------------ attack helpers
    // 돌아온 고리: the hook leaves at the active frame; he waits for it with the arm out
    throwHook(t, a) {
      if (t !== a.acts[0][0]) return;
      const b = this.b;
      this.hookOut = true;
      this.world.spawn({ t: 'nebhook', face: this.face, owner: this, dmg: this.atkPow * a.dmg }, b.x + this.face * 14, b.y - 18);
      this.world.event('eslash', { who: this, grade: 'normal', x: b.x + this.face * 16, y: b.y - 24, id: 'ring' });
    }
    hookCaught() { this.hookOut = false; }
    hookLost() {     // parried out of the air: the knife is on the floor, he fumbles
      this.hookOut = false;
      if (this.shielded) return;
      this.atk = null; this.armor = false; this.tele = 0;
      this.staggerT = 70; this.broken = 0;
      this.setState('stagger', 'hurt');
      this.b.vx = -this.face * 1.4;
    }
    // 닫힌 거래: the lane board on the knight's side flashes three times, then the sled comes in from that end to a step short of him
    callSled(t, a) {
      const A = this.arena(), b = this.b;
      if (t === 0) {
        const side = this.sledSide = (this.dx() >= 0 ? 1 : -1);       // the end the sled comes from
        this.sledStop = b.x + side * 34;
        const e0 = side < 0 ? A.x0 + 6 : A.x1 - 6;
        const x0 = Math.min(e0, this.sledStop), x1 = Math.max(e0, this.sledStop);
        this.world.spawn({ t: 'nebwarn', w: x1 - x0, life: a.acts[0][0] + Math.ceil((x1 - x0) / SLED_V) + 4 }, (x0 + x1) / 2, b.y);
        const bd = this.boards()[side < 0 ? 0 : 1];
        if (bd) bd.flash(a.acts[0][0] + 6);
      }
      if (t === a.acts[0][0]) {
        const side = this.sledSide, sx = side < 0 ? A.x0 + 6 : A.x1 - 6;
        this.world.spawn({ t: 'nebsled', face: -side, owner: this, dmg: this.atkPow * a.dmg, stop: this.sledStop }, sx, b.y);
      }
    }
    // 남은 장부: two floor chains, one side then the other 0.7 s later
    callChains(t, a) {
      const w0 = a.acts[0][0], b = this.b;
      if (t === 0) {
        this.chainFirst = this.dx() > 0 ? -1 : 1;           // the side towards the knight goes first
        this.chainX = b.x;
        for (const [side, at] of [[this.chainFirst, w0], [-this.chainFirst, w0 + 42]]) {
          const x0 = side < 0 ? this.chainX - 10 - CHAIN_LEN : this.chainX + 10, x1 = x0 + CHAIN_LEN;
          this.world.spawn({ t: 'nebwarn', w: CHAIN_LEN, life: at + 2 }, (x0 + x1) / 2, b.y);
        }
      }
      for (const [side, at] of [[this.chainFirst, w0], [-this.chainFirst, w0 + 42]]) {
        if (t === at) {
          const x0 = side < 0 ? this.chainX - 10 - CHAIN_LEN : this.chainX + 10, x1 = x0 + CHAIN_LEN;
          this.world.spawn({ t: 'nebchain', face: 1, owner: this, dmg: this.atkPow * a.dmg, x0, x1 }, x0, b.y);
        }
      }
    }
    // 빚진 두 걸음 / 구조자의 빈자리: small steps inside the windup (the tip stops twice; the fake retreat)
    stepTick(t, a) {
      const b = this.b;
      if (a.id === 'two') { if (t === 14 || t === 29) b.vx = this.face * 1.3; }
      if (a.id === 'void' && t < 34) b.vx = -this.face * 0.9;
    }
    // ------------------------------------------------ death
    die(src) {
      this.hp = 0; this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.shielded = false;
      const w = this.world, g = w.game, exp = this.def.exp || 0, coin = this.def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      if (coin) g.prog.coin = (g.prog.coin || 0) + coin;
      w.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin, boss: true });
      BC.checkLevel && BC.checkLevel(w);
      g.flags.neb_down = true;
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
      w.event('neb_down', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2 });
      w.lock = null;
      for (const q of this.posts()) { if (q.state === 'lit') q.rebind(); if (q.hostage && q.hostage.mode === 'shield') q.hostage.goTo(q.home(), 'home'); }
      w.clearMusic(3);
      this.setState('kneel', BC.mobHasAnim(this.sheet, 'defeat') ? 'defeat' : 'idle');
      this.hold = this.anim;
    }
    s_kneel() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 110) {
        this.hold = 'death';
        this.setState('dead', 'death');
        if (BC.STORY && BC.STORY.s4_neb_down) this.world.startStory('s4_neb_down', { boss: this });
      }
    }
  }
  BC.Neb = Neb;

  // ================================================================ story API
  BC.S4 = Object.assign(BC.S4 || {}, {
    neb(w) { return w.findTag('neb'); },
    nebArena(w) {
      const a = w.room.def.arena;
      return a ? { x0: a.x0 * T, x1: a.x1 * T, cam: true } : { x0: 0, x1: w.room.pw, cam: true };
    },
    nebTrigger(w) {
      const r = BC.S4.neb(w);
      if (!r || r.state !== 'dormant' || w.game.flags.neb_down) return;
      if (typeof BC.S4.onNebIntro === 'function') BC.S4.onNebIntro(w); else BC.S4.startNeb(w);
    },
    startNeb(w) {
      const r = BC.S4.neb(w);
      if (!r || !(r instanceof Neb) || r.state !== 'dormant') return false;
      w.lock = BC.S4.nebArena(w);
      r.activate();
      w.setMusic(BC.MUSIC && BC.MUSIC.boss_warden ? 'boss_warden' : (BC.MUSIC && BC.MUSIC.boss_knight ? 'boss_knight' : null), 0.4);
      return true;
    },
    nebAnim(w, anim) { const r = BC.S4.neb(w); if (r) { r.hold = anim; r.play(anim); } },
  });
})(typeof window !== 'undefined' ? window : globalThis);
