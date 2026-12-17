/* 로타 (E-SALT-B02 '식기칸의 마지막 선장', adapted): a 2.3 m monster-knight, the galley's last captain - a bone
   anchor on its chain for a left arm, a low captain's cap, a folded lace tablecloth for a mantle - and 단추, her
   small attendant (a steward's coat with one big button, a tray of empty plates). The optional fight of
   chapter 6 (defs: js/data/enemies_c6.js, galley: js/data/rooms/arena_c6.js).
   Galley (room def): arena {x0, x1} (tiles) and tables [tx, ...] (low mess tables, spawned by her). Place Rota
   (k 'rota', tag 'rota', flag 'rota_down') well inside the arena facing the entrance, 단추 (k 'button', tag
   'rota_button', flag 'c6_button_down') ~3 tiles behind her, and a trigger on the threshold that runs
   BC.C6.rotaTrigger(w).
   The rewards are the same whatever happens to 단추; nothing is scored.
   단추 alive - her protective stance. He keeps behind her, away from the knight, and she guards him:
     정박 닻 (normal): a white line on the floor, the anchor flung straight along it (4 m); then the chain is
       reeled in (1.2 s) and she looks back at him (0.6 s) - the long opening.
     빈 배의 선회 (heavy): two wide turns, the second all round.
     식탁 전도 (unblockable): the mess table by the knight shudders three times under a marked square and turns
       over (it lies a few seconds, then stands again) - no safe camping by a table.
     Phase 2 at 55 %: the anchor planted, the cap set straight, a salute to the empty seats (no damage taken
     to posture during it), then also
       반사 항로 (unblockable): three marks on the floor in turn - the knight's spot first, then 2.4 m beyond,
         then 2.4 m short - and the anchor comes down on each; the spot already struck is safe.
       돌아오지 않는 식사 (unblockable): the anchor flung 5 m and dragged back low along the floor (jump it or
         roll through it), then yanked straight up in front of her.
     Her posture breaks -> 단추 throws himself in front of her, arms spread: from his side her body cannot be
     touched, only his (three ordinary cuts end him). Spared, he is pulled back as she rises and she spreads
     the tablecloth over him with her back to the knight (cover: ~2 s open, damage x1.2, posture x1.5; a break
     during cover is a clean one - he stays under the cloth). She also covers him when the knight comes near
     him (7 s cooldown) or strikes him (at once).
   단추 struck down (flags.c6_button_down) - at her next free moment she walks to him, kneels, lays the
   tablecloth over him (her lantern left by him) and rises with the anchor in both hands: berserk. A
   different, faster set - she runs, rests less, chains the anchor into a leap, turns at once, guards nothing
   (lower defense) and has no phase cue: 정박 닻, 빈 배의 선회, 돌아오지 않는 식사 (all faster) and 닻 내려찍기
   (unblockable: a leap onto a marked spot, anchor first; ~1 s stuck after it). On a retry with 단추 already
   down she starts the fight this way.
   Death: no answer. She counts one dish and stops, on one knee (단추, if alive, kneels by her).
   flags.rota_down (+ the spawn's flag), event 'rota_down', the arena opens, the music stops; story
   'c6_rota_down' ~2 s later if it exists.
   Story API (BC.C6): rotaTrigger(w) (room trigger: the hook BC.C6.onRotaIntro(w) when set, else story
   'c6_rota_intro' the first time (flag c6_rota_seen), else straight in; every path ends in startRota),
   startRota(w), rota(w), button(w), rotaAnim(w, who, name) (holds an anim for scenes - who 'rota' | 'button';
   Rota 'idle' 'cue' ..., 단추 'serve' 'kneel' ...). Default scenes for the two story ids are set at the end of
   this file only when missing; a chapter story file loaded later replaces them.
   Test flag c6_test_spare (tools/test/bossbot.js): 단추 cannot be struck (a knight who spares him). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const Mob = BC.Mob;
  if (!Mob) return;
  const C6 = BC.C6 = BC.C6 || {};

  const FREE = { chase: 1, idle: 1, turn: 1 };
  const CUE = { wake: 1, cue: 1, tofury: 1, fury: 1 };
  const COVER = { tocover: 1, cover: 1 };
  const NODMG = 90, SAFE = 60;        // after a cue: the first attack no sooner than this (ticks from its start)
  const CAST = { first: 22, gap: 18, life: 78, step: 60 };   // 반사 항로: marks appear 18 ticks apart, strike 78 later
  function kill(e) { if (e) { e.dead = true; e.remove = true; } }
  function snd(w, id, x, y, opt) { w.event('sound', { id, x, y, opt }); }
  function deco(w, anim, x, y, depth, face) {
    const d = w.spawn({ t: 'deco', sheet: 'fx_c6', anim, depth: depth != null ? depth : 6 }, x, y);
    if (d && face) d.face = face;
    return d;
  }
  function lockX(w, x, m) {
    const L = w.lock;
    return clamp(x, (L ? L.x0 : 0) + m, (L ? L.x1 : w.room.pw) - m);
  }

  // ================================================================ entities
  // a mess table: up -> shake (three heaves) -> flip (turns over) -> down (lies a while) -> up
  function c6table(world, sp, x, y) {
    return {
      world, c6table: true, deco: true, b: new BC.Body(x, y, 54, 20), face: sp.face || 1, sheet: 'fx_c6', anim: 'table', animT: 0,
      depth: 8.6, state: 'up', downT: 0, hitSet: new Set(),
      get x() { return this.b.x; },
      set(anim) { this.anim = anim; this.animT = 0; },
      tick() {
        this.animT++;
        if (this.state === 'shake' && this.anim === 'table_shake' && this.animT >= 14) this.set('table');
        else if (this.state === 'flip' && this.animT >= 72) { this.state = 'down'; this.downT = 0; this.set('table_down'); }
        else if (this.state === 'down' && ++this.downT >= (sp.rightT || 420)) {
          this.state = 'up'; this.set('table');
          world.event('land', { x: this.b.x, y: this.b.y, v: 1.6, dust: true });
        }
      },
      heave() {
        if (this.state !== 'up' && this.state !== 'shake') return;
        this.state = 'shake'; this.set('table_shake');
        snd(world, 'step_wood', this.b.x, this.b.y - 8, { vol: 0.7, rate: 0.7 });
        world.event('land', { x: this.b.x, y: this.b.y, v: 1.2, dust: true });
      },
      calm() { if (this.state === 'shake') { this.state = 'up'; this.set('table'); } },
      flip() {
        this.state = 'flip'; this.set('table_flip'); this.hitSet.clear();
        snd(world, 'whoosh_big', this.b.x, this.b.y - 20, { vol: 0.6, rate: 0.8 });
      },
    };
  }
  // 반사 항로: one marked spot; the anchor comes down on it `at` ticks later (unblockable). {owner, at, dmg}
  function c6drop(world, sp, x, y) {
    const mk = world.spawn({ t: 'marker', w: 40, life: sp.at + 2 }, x, y);     // the warning (bots read e.warn)
    const look = deco(world, 'mark', x, y, 6);
    return {
      world, trigger: true, b: new BC.Body(x, y, 4, 4), face: 1, t: 0, hitSet: new Set(), vis: null,
      get x() { return this.b.x; },
      tick() {
        const at = sp.at, owner = sp.owner;
        this.t++;
        if (this.t === at - 10) this.vis = deco(world, 'anchor_drop', x, y - 90, 9.5);
        if (this.vis && this.t < at) this.vis.b.y = y - 9 * (at - this.t);
        if (this.t === at) {
          kill(this.vis); kill(look);
          this.vis = deco(world, 'anchor_hit', x, y, 9.5);
          world.event('land', { x, y, v: 5, dust: true });
          world.event('shake', { mag: 2, t: 8 });
          snd(world, 'hit_heavy', x, y - 10, { vol: 0.75, rate: 0.8 });
        }
        if (this.t >= at && this.t < at + 6 && owner && owner.state !== 'dead')
          world.enemyAttack(this, { dmg: sp.dmg, grade: 'unblockable', knock: 3, launch: -3, id: 'cast' }, [x - 18, y - 44, 36, 44], { world: true });
        if (this.t >= at + 40) { kill(this.vis); kill(this); }
      },
      cancel() { kill(this.vis); kill(look); kill(mk); kill(this); },
    };
  }
  Object.assign(BC.ENT, { c6table, c6drop });

  // where 단추 stands in this room (his legend mark), for the retry with him already down
  C6.buttonHome = function (w) {
    const lg = w.room.def.legend || {};
    for (const ch of Object.keys(lg)) {
      const sp = lg[ch];
      if (sp && sp.t === 'enemy' && sp.k === 'button') { const m = w.room.mark(ch); if (m) return { x: m.x * T + T / 2, y: (m.y + 1) * T }; }
    }
    return null;
  };

  // ================================================================ 단추
  // Never attacks. States: wait (before the fight), follow (behind her), rush -> block (in front of her
  // while her posture is broken), cower (under her tablecloth), hurt, dead, mourn -> kneel (by her at the end).
  const NOTRAY = { rush: 1, block: 1, cower: 1 };
  class C6Button extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.face = spec.face || -1;
      this.rota = null; this.tray = true; this.shielding = false;
      this.setState('wait', 'idle');
    }
    hurtbox() {
      if (this.world.game.flags.c6_test_spare) return null;          // bossbot: a knight who spares him
      if (this.state === 'wait' || this.state === 'mourn' || this.state === 'kneel') return null;
      return super.hurtbox();
    }
    canAct() { return false; }
    clampX(x) { return lockX(this.world, x, this.b.w / 2 + 2); }
    tick() {
      if (!this.rota) { this.rota = this.world.ents.find(e => e instanceof Rota) || null; if (this.rota) this.rota.btnRef = this; }
      super.tick();
    }
    throwIn() { if (this.state === 'dead') return; this.tray = false; this.setState('rush', 'rush'); }
    cower() { if (this.state === 'dead') return; this.shielding = false; this.tray = false; this.b.vx = 0; this.setState('cower', 'cower'); }
    uncower() { if (this.state === 'cower') { this.tray = true; this.setState('follow'); } }
    mourn() { if (this.state === 'dead') return; this.shielding = false; this.setState('mourn', 'walk'); }
    s_idle() { this.setState('follow'); }
    s_chase() { this.setState('follow'); }
    s_wait() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      this.play(this.hold || 'idle', true);
      const r = this.rota;
      if (r && r.state !== 'dormant') { this.hold = null; this.setState(r.state === 'dead' ? 'kneel' : 'follow', 'idle'); }
    }
    // behind her, on the side away from the knight; he peeks past her at him
    s_follow() {
      const r = this.rota, p = this.p, b = this.b, def = this.def;
      this.shielding = false;
      if (!r || r.state === 'dead') { this.mourn(); return; }
      if (r.shieldWanted && r.state === 'stagger') { this.throwIn(); return; }
      this.tray = true;
      const side = sign(p.b.x - r.b.x) || r.face;
      const tx = this.clampX(r.b.x - side * (def.behind || 52));
      const d = tx - b.x, ad = Math.abs(d);
      b.vx = approach(b.vx, ad > 5 ? sign(d) * (ad > 36 ? def.speed : def.walk) : 0, 0.25);
      this.face = Math.abs(b.vx) > 0.25 ? sign(b.vx) : side;
      this.play(Math.abs(b.vx) > 1.1 ? 'run' : Math.abs(b.vx) > 0.25 ? 'walk' : 'idle', true);
    }
    // her stance broken: he throws himself between her and the knight
    frontX() {
      const r = this.rota, side = sign(this.p.b.x - r.b.x) || r.face;
      return [this.clampX(r.b.x + side * (this.def.front || 24)), side];
    }
    s_rush() {
      const r = this.rota, b = this.b;
      if (!r || r.state !== 'stagger' || !r.shieldWanted) { this.setState('follow'); return; }
      const [tx, side] = this.frontX(), d = tx - b.x;
      if (Math.abs(d) <= 4) { b.vx = 0; this.face = side; this.shielding = true; this.setState('block', 'block'); return; }
      this.face = sign(d);
      b.vx = approach(b.vx, sign(d) * (this.def.rushV || 3.2), 0.6);
      this.play('rush', true);
    }
    s_block() {
      const r = this.rota, b = this.b;
      if (!r || r.state !== 'stagger' || !r.shieldWanted) { this.shielding = false; this.setState('follow'); return; }
      const [tx, side] = this.frontX();
      if (Math.abs(tx - b.x) > 10) { this.shielding = false; this.setState('rush', 'rush'); return; }   // the knight went round
      this.shielding = true; this.face = side;
      b.vx = approach(b.vx, 0, 0.4);
      this.play('block', true);
    }
    s_cower() {
      const r = this.rota;
      this.b.vx = approach(this.b.vx, 0, 0.4);
      this.play('cower', true);
      if (!r || r.state === 'dead') { this.mourn(); return; }
      if (!COVER[r.state] && r.state !== 'stagger') { this.tray = true; this.setState('follow'); }
    }
    s_mourn() {      // to her side, then on his knees
      const r = this.rota, b = this.b;
      if (!r) { this.setState('kneel', 'kneel'); return; }
      const side = sign(b.x - r.b.x) || -r.face;
      const tx = this.clampX(r.b.x + side * 18), d = tx - b.x;
      if (Math.abs(d) > 3 && this.st < 200) { this.face = sign(d); b.vx = approach(b.vx, sign(d) * (this.def.walk || 0.8), 0.2); this.play('walk', true); return; }
      b.vx = 0; this.face = sign(r.b.x - b.x) || this.face;
      this.setState('kneel', 'kneel');
    }
    s_kneel() { this.b.vx = 0; this.play(this.hold || 'kneel', true); }
    takeHit(src, h) {
      const was = this.state;
      const r = super.takeHit(src, h);
      if (r === 'hit') {
        if (this.state === 'hurt') {
          this.play(this.tray && !NOTRAY[was] ? 'hurt_tray' : 'hurt');
          if (was === 'block' || was === 'rush') this.shielding = was === 'block';   // still in her way while he reels
        }
        const ro = this.rota;
        if (ro && ro.state !== 'dead' && !ro.berserk) ro.coverNow = true;
      }
      return r;
    }
    s_hurt() {
      super.s_hurt();
      if (this.state !== 'hurt') this.shielding = false;
    }
    // no reward, no ash: he stays where he fell (she covers him)
    die(src) {
      const w = this.world, g = w.game;
      this.atk = null; this.tele = 0; this.armor = false; this.shielding = false;
      this.setState('dead', 'death');
      g.flags.c6_button_down = true;
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
      snd(w, 'enemy_die', this.b.x, this.b.y - 14, { vol: 0.45, rate: 1.3 });
      w.event('c6_button_down', { who: this, x: this.b.x, y: this.b.y - 14 });
      const ro = this.rota;
      if (ro && ro.state !== 'dead') ro.onButtonDown(this);
    }
  }
  BC.C6Button = C6Button;

  // ================================================================ 로타
  class Rota extends Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.phase = 1; this.boss = true;
      this.face = spec.face || -1;
      this.berserk = false; this.first = true; this.pending = false; this.furyWanted = false;
      this.coverNow = false; this.coverCd = 0; this.shieldWanted = false;
      this.fx = []; this.ftab = null; this.btnRef = undefined; this.cueT0 = 0;
      // the mess tables stand from the start
      const d = world.room.def;
      if (d.tables && !world.ents.some(e => e.c6table)) {
        for (const tx of d.tables) { const px = tx * T + T / 2; world.spawn({ t: 'c6table' }, px, BC.groundY(world, px, y - 20)); }
      }
      // a retry with 단추 already down: his place lies under her tablecloth, the lantern beside it
      if (world.game.flags.c6_button_down) {
        const h = C6.buttonHome(world);
        if (h) { deco(world, 'mantle', h.x, h.y, 10.5); deco(world, 'lantern', h.x + 20, h.y, 9.6); }
      }
      if (!spec.active) this.setState('dormant', 'idle');
    }
    get btn() { const bt = this.btnRef; return bt && !bt.dead && bt.state !== 'dead' ? bt : null; }
    linkButton() {
      this.btnRef = this.world.ents.find(e => e instanceof C6Button) || null;
      if (this.btnRef) this.btnRef.rota = this;
    }
    get tables() { return this.world.ents.filter(e => e.c6table && !e.dead); }
    // the berserk set has its own sheet anims (idle_b, run_b, hurt_b, stagger_b, death_b, reel_b ...)
    play(a, keep) {
      if (this.berserk && a && a.slice(-2) !== '_b') {
        const v = a === 'walk' ? 'run_b' : a + '_b';
        if (BC.mobHasAnim(this.sheet, v)) a = v;
      }
      Mob.prototype.play.call(this, a, keep);
    }
    activate() {
      if (this.state !== 'dormant') return;
      this.aggro = true; this.noticed = true; this.hold = null;
      this.linkButton();
      const bt = this.btn;
      this.cueT0 = this.world.tick;
      if (!bt) {           // 단추 is already down: she starts without anything to guard
        this.goBerserk(true);
        this.cd = 40;
        this.setState('wake', 'fury');
        this.animT = 70;   // from the moment she rises with the anchor
        return;
      }
      bt.hold = null; bt.walkTo = null;
      if (bt.state === 'wait') bt.setState('follow', 'idle');
      this.cd = 40;
      this.setState('wake', 'idle');
    }
    s_dormant() { this.b.vx = 0; this.play(this.hold || 'idle', true); }
    s_wake() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= (this.berserk ? 56 : 40)) { this.face = sign(this.dx()) || this.face; this.setState('chase'); }
    }
    // hit-stop (the world frozen by a blow) does not stretch her windups: the frozen ticks are made up at once,
    // so the blow lands at the same real time however often the knight strikes her meanwhile (as Garrick)
    tick() {
      const wt = this.world.tick, gap = this.lastWt != null && wt - this.lastWt <= 16 ? wt - this.lastWt - 1 : 0;
      this.lastWt = wt;
      this.tick1();
      for (let i = 0; i < gap && this.state === 'attack' && this.atk && this.st < this.atk.acts[0][0] - 1; i++) this.tick1();
    }
    tick1() {
      if (this.btnRef === undefined) this.linkButton();
      if (this.coverCd > 0) this.coverCd--;
      if (this.fx.length && this.world.tick % 30 === 0) this.fx = this.fx.filter(e => e && !e.dead);
      super.tick();
    }
    inView() { return !BC.C4 || BC.C4.inView(this, 8); }

    // ------------------------------------------------ choosing
    A(id) { return this.def.attacks.find(a => a.id === id); }
    pick(opts) {
      const tot = opts.reduce((s, o) => s + o[1], 0);
      let r = this.rng() * tot;
      for (const o of opts) { r -= o[1]; if (r <= 0) return o[0]; }
      return opts.length ? opts[opts.length - 1][0] : null;
    }
    tableNear(x, r) {
      let best = null, bd = 1e9;
      for (const t of this.tables) {
        const d = Math.abs(t.b.x - x);
        if (t.state === 'up' && d <= r + 27 && d < bd) { best = t; bd = d; }
      }
      return best;
    }
    choose(adx) {
      const cds = this.cds, ok = id => !(cds[id] > 0), o = [];
      if (this.berserk) {
        if (adx <= 56 && ok('spin_b')) o.push([this.A('spin_b'), 2]);
        if (adx <= 110) o.push([this.A('anchor_b'), adx <= 64 ? 1.5 : 3]);
        if (adx >= 60 && adx <= 190 && ok('leap')) o.push([this.A('leap'), adx > 110 ? 4 : 1.5]);
        if (adx >= 40 && adx <= 150 && ok('drag_b')) o.push([this.A('drag_b'), 1.5]);
        return this.pick(o);
      }
      if (this.first) { if (adx > 110) return null; this.first = false; return this.A('anchor'); }
      if (adx >= 24 && adx <= 220 && ok('flip') && this.tableNear(this.p.b.x, 16)) o.push([this.A('flip'), adx > 110 ? 5 : 2]);
      if (this.phase >= 2) {
        if (adx >= 24 && adx <= 240 && ok('cast')) o.push([this.A('cast'), adx > 110 ? 4 : 2.5]);
        if (adx >= 24 && adx <= 150 && ok('drag')) o.push([this.A('drag'), 2]);
      }
      if (adx <= 64 && ok('spin')) o.push([this.A('spin'), 2]);
      if (adx <= 110) o.push([this.A('anchor'), adx <= 64 ? 1.5 : 3]);
      return this.pick(o);
    }
    s_chase() {
      const b = this.b, p = this.p, def = this.def;
      if (!p || p.state === 'dead') { b.vx = approach(b.vx, 0, 0.3); this.play('idle', true); return; }
      if (this.furyWanted) { this.startFury(); return; }
      if (this.pending) { this.nextPhase(); return; }
      if (this.wantCover()) { this.startCover(); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      if (sign(dx) && sign(dx) !== this.face) {
        if (!this.berserk && adx > 8) { this.setState('turn', 'idle'); return; }   // slow: her back stays open a while
        this.face = sign(dx);
      }
      if (this.cd <= 0 && this.canAct() && this.inView()) {
        const a = this.choose(adx);
        if (a) { this.startAttack(a); return; }
      }
      const want = this.berserk ? 34 : 60;
      let mv = adx > want + 6 ? sign(dx) : 0;
      if (mv && !this.groundAhead(b.x + mv * (b.w / 2 + 4))) mv = 0;
      const spd = this.berserk ? (def.speedB || 1.6) : (def.speed || 0.75);
      b.vx = approach(b.vx, mv * spd, this.berserk ? 0.3 : 0.2);
      this.play(Math.abs(b.vx) > 0.2 ? 'walk' : 'idle', true);
    }

    // ------------------------------------------------ attacks
    // 정박 닻: the white line on the floor along the anchor's path, until the throw
    anchorTick(t, a) {
      const w0 = a.acts[0][0], b = this.b;
      if (t === 6) { const L = deco(this.world, 'aim100', b.x + this.face * 12, b.y - 1, 6, this.face); if (L) { this.fx.push(L); this.aimL = L; } }
      if (this.aimL) { this.aimL.b.x = b.x + this.face * 12; this.aimL.b.y = b.y - 1; this.aimL.face = this.face; }
      if (t >= w0 && this.aimL) { kill(this.aimL); this.aimL = null; }
    }
    // after the throw the chain is reeled in; with 단추 alive she looks back at him
    s_reel() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st === 10) snd(this.world, 'chain_rattle', this.b.x, this.b.y - 30, { vol: 0.5, rate: this.berserk ? 1.3 : 0.9 });
      if (this.st < BC.mobAnimTotal(this.sheet, this.anim, 72)) return;
      if (this.furyWanted) { this.startFury(); return; }
      if (this.berserk) {     // a knight who backed off gets the leap at once; else she gets her breath back
        const adx = Math.abs(this.dx());
        if (adx >= 70 && adx <= 190 && !(this.cds.leap > 0) && this.inView()) { this.startAttack(this.A('leap')); return; }
        this.setState('pant', 'idle');
        return;
      }
      if (this.btn) { this.setState('glance', 'glance'); return; }
      this.setState('chase');
    }
    s_pant() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= (this.def.pantT || 24)) this.setState('chase');
    }
    s_glance() {
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.st >= BC.mobAnimTotal(this.sheet, 'glance', 36)) this.setState('chase');
    }
    // 식탁 전도: the table nearest the knight shudders three times under its mark, then turns over
    flipTick(t, a) {
      const w0 = a.acts[0][0], w = this.world;
      if (t === 0) {
        const tb = this.ftab = this.tableNear(this.p.b.x, 60);
        if (tb) { tb.state = 'shake'; this.fx.push(w.spawn({ t: 'marker', w: 60, life: w0 + 2 }, tb.b.x, tb.b.y)); }
      }
      const tb = this.ftab;
      if (!tb) return;
      if (t === 12 || t === 32 || t === 52) tb.heave();
      if (t === w0 - 12) tb.flip();
      if (t >= w0 && t < a.acts[0][1]) {
        if (t === w0) { w.event('land', { x: tb.b.x, y: tb.b.y, v: 5, dust: true }); w.event('shake', { mag: 2.5, t: 10 }); snd(w, 'hit_heavy', tb.b.x, tb.b.y - 10, { vol: 0.8, rate: 0.7 }); }
        w.enemyAttack(tb, this.atkObj(a, 0), [tb.b.x - 30, tb.b.y - 56, 60, 56], { world: true });
      }
    }
    // 반사 항로: three marks in turn (the knight's spot, beyond it, short of it); the anchor comes down on each
    castTick(t, a) {
      const w = this.world, p = this.p;
      for (let i = 0; i < 3; i++) {
        if (t !== CAST.first + i * CAST.gap) continue;
        if (i === 0) { this.castX = p.b.x; this.castDir = sign(p.b.x - this.b.x) || this.face; }
        const off = [0, 1, -1][i] * CAST.step * this.castDir;
        const x = lockX(w, this.castX + off, 22);
        const y = BC.groundY(w, x, this.b.y - 8);
        this.fx.push(w.spawn({ t: 'c6drop', owner: this, at: CAST.life, dmg: this.atkPow * (a.dmg || 46) }, x, y));
        snd(w, 'bell_small', x, y - 6, { vol: 0.4, rate: 1.4 + i * 0.25 });
      }
    }
    // 돌아오지 않는 식사, first beat: the anchor dragged back low along the floor, from ~6 m out to her feet
    dragLow() {
      const a = this.atk, t = this.st - 1;
      const wv = a ? a.acts[0] : [0, 1], k = clamp((t - wv[0]) / Math.max(1, wv[1] - wv[0]), 0, 1);
      const ax = 150 - k * 130;
      return [ax - 16, -16, 32, 16];
    }
    // 닻 내려찍기 (berserk): a marked spot where the knight stood; a leap onto it, the anchor first
    leapTick(t, a) {
      const b = this.b, w = this.world, w0 = a.acts[0][0], AIR = 28;
      if (t === 0) {
        this.leapX = lockX(w, this.p.b.x, 26);
        this.fx.push(w.spawn({ t: 'marker', w: 48, life: w0 + 2 }, this.leapX, BC.groundY(w, this.leapX, b.y - 8)));
      }
      if (t === w0 - AIR) {
        const tx = lockX(w, this.leapX - this.face * 16, b.w / 2 + 2);
        this.hopping = true; b.ground = false;
        b.vy = -0.34 * (AIR - 1) / 2;
        b.vx = (tx - b.x) / AIR;
        snd(w, 'whoosh_big', b.x, b.y - 30, { vol: 0.7, rate: 0.8 });
      }
      if (this.hopping && b.ground && t > w0 - AIR + 4) {
        this.hopping = false; b.vx = 0;
        w.event('land', { x: b.x, y: b.y, v: 6, dust: true });
        w.event('shake', { mag: 3, t: 12 });
        snd(w, 'stomp_giant', b.x, b.y - 10, { vol: 0.8 });
      }
    }

    // ------------------------------------------------ cover (단추 alive)
    wantCover() {
      const bt = this.btn, p = this.p;
      if (!bt || this.berserk || bt.state === 'rush' || bt.state === 'block' || bt.state === 'wait') return false;
      if (this.coverNow) return true;
      if (this.coverCd > 0) return false;
      return Math.abs(p.b.x - bt.b.x) < 56 && Math.abs(p.b.y - bt.b.y) < 48;
    }
    startCover() {
      this.coverNow = false;
      this.coverCd = this.def.coverCd || 420;
      this.atk = null; this.tele = 0; this.armor = false;
      this.btn.cower();
      this.setState('tocover', 'walk');
    }
    // she steps to the knight's side of him and turns her back on the knight
    s_tocover() {
      const bt = this.btn, b = this.b, p = this.p;
      if (!bt) { this.setState('chase'); return; }
      const side = sign(p.b.x - bt.b.x) || -this.face;
      const tx = lockX(this.world, bt.b.x + side * 14, b.w / 2 + 1), d = tx - b.x;
      if (Math.abs(d) > 3 && this.st < 45) { this.face = sign(d); b.vx = approach(b.vx, sign(d) * 1.8, 0.4); this.play('walk', true); return; }
      b.vx = 0;
      this.face = sign(bt.b.x - b.x) || -side;
      snd(this.world, 'whoosh_big', b.x, b.y - 30, { vol: 0.4, rate: 1.3 });
      this.setState('cover', 'cover_in');
    }
    s_cover() {
      const n = BC.mobAnimTotal(this.sheet, 'cover_in', 16);
      this.b.vx = approach(this.b.vx, 0, 0.4);
      if (this.anim === 'cover_in' && this.animT >= n) this.play('cover', true);
      if (!this.btn || this.st >= n + (this.def.coverT || 96)) {
        this.cd = Math.max(this.cd, 24);
        if (this.btn) this.btn.uncower();
        if (this.furyWanted) { this.startFury(); return; }
        if (sign(this.dx()) && sign(this.dx()) !== this.face) this.setState('turn', 'idle'); else this.setState('chase');
      }
    }

    // ------------------------------------------------ damage
    shielded() {     // 단추 in front of her, between her and the knight
      const bt = this.btn, p = this.p;
      return !!(bt && bt.shielding && p && sign(p.b.x - this.b.x) === sign(bt.b.x - this.b.x));
    }
    hurtbox() { return this.shielded() ? null : super.hurtbox(); }
    takeHit(src, h) {
      if (this.state === 'dead' || this.state === 'dormant') return 'none';
      if (CUE[this.state]) h = Object.assign({}, h, { post: 0 });
      else if (COVER[this.state]) h = Object.assign({}, h, { dmg: Math.round(h.dmg * (this.def.coverDmg || 1.2)), post: (h.post || 0) * (this.def.coverPost || 1.5) });
      else if (this.berserk && this.def.dmgB) h = Object.assign({}, h, { dmg: Math.round(h.dmg * this.def.dmgB) });   // nothing guarded any more
      const r = super.takeHit(src, h);
      if (this.hp > 0 && !this.berserk && this.phase < 2 && this.hp <= this.hpMax * (this.def.phase2 || 0.55)) this.pending = true;
      return r;
    }
    postureDmg(n, src) {
      if (CUE[this.state] || this.state === 'dormant' || this.state === 'dead') return false;
      const was = this.state;
      const r = super.postureDmg(n, src);
      if (r) {
        this.b.vx = -(sign(this.dx()) || this.face) * 3.4;     // pushed back 0.8 m
        this.clearFx();
        this.staggerT = this.def.breakT || 110;
        const bt = this.btn;
        if (bt && !this.berserk) {
          if (COVER[was]) bt.cower();                  // under the cloth: a clean break
          else { this.shieldWanted = true; bt.throwIn(); }
        }
      }
      return r;
    }
    onParried(p, atk) {
      super.onParried(p, atk);
      if (this.state === 'stagger') { this.clearFx(); if (this.aimL) { kill(this.aimL); this.aimL = null; } }
    }
    s_stagger() {
      super.s_stagger();
      if (this.state === 'stagger') return;
      // 단추 spared through her stagger: she pulls him back and covers him
      const bt = this.btn;
      if (bt && !this.berserk && this.shieldWanted && (bt.state === 'block' || bt.state === 'rush' || bt.state === 'hurt')) this.coverNow = true;
      this.shieldWanted = false;
    }
    endAttack() {
      const a = this.atk;
      super.endAttack();
      if (this.aimL) { kill(this.aimL); this.aimL = null; }
      this.ftab = null;
      if (this.berserk && a && a.rest == null && this.state !== 'dead') this.cd = this.def.restB != null ? this.def.restB : this.cd;
      if (this.state === 'chase') { if (this.furyWanted) this.startFury(); else if (this.pending) this.nextPhase(); }
    }
    clearFx() {
      for (const e of this.fx) { if (e && e.cancel) e.cancel(); else kill(e); }
      this.fx = [];
      if (this.ftab) { this.ftab.calm(); this.ftab = null; }
      this.aimL = null;
    }

    // ------------------------------------------------ cues
    nextPhase() {
      this.pending = false;
      if (this.berserk || this.phase >= 2) return;
      this.phase = 2;
      this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.hopping = false;
      this.post = Math.min(this.post, this.postMax * 0.4);
      this.clearFx();
      this.cueT0 = this.world.tick;
      this.world.event('phase', { who: this, phase: 2 });
      this.setState('cue', 'cue');
    }
    s_cue() {        // the anchor planted, the cap set straight, a salute to the empty seats
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.4);
      if (this.st === 22) { this.world.event('land', { x: b.x + this.face * 16, y: b.y, v: 4, dust: true }); snd(this.world, 'hit_heavy', b.x, b.y - 8, { vol: 0.6, rate: 0.7 }); }
      if (this.st === 70) snd(this.world, 'bell_small', b.x, b.y - 40, { vol: 0.35, rate: 1.6 });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'cue', 120)) this.endCue();
    }
    endCue() {
      this.cd = Math.max(SAFE, NODMG + SAFE - (this.world.tick - (this.cueT0 || 0)));
      this.face = sign(this.dx()) || this.face;
      this.setState('chase');
    }
    onButtonDown(bt) {
      this.furyWanted = true;
      this.shieldWanted = false; this.coverNow = false;
      if (FREE[this.state] || COVER[this.state] || this.state === 'glance') this.startFury();
    }
    startFury() {
      this.furyWanted = false; this.pending = false;
      this.atk = null; this.tele = 0; this.armor = false; this.hopping = false; this.broken = 0;
      this.clearFx();
      this.cueT0 = this.world.tick;
      this.setState('tofury', 'walk');
    }
    s_tofury() {     // to him
      const b = this.b, body = this.btnRef;
      const tx = body ? lockX(this.world, body.b.x + (sign(b.x - body.b.x) || 1) * 20, b.w / 2 + 1) : b.x, d = tx - b.x;
      if (Math.abs(d) > 3 && this.st < 90) { this.face = sign(d); b.vx = approach(b.vx, sign(d) * 1.2, 0.3); this.play('walk', true); return; }
      b.vx = 0;
      if (body) this.face = sign(body.b.x - b.x) || this.face;
      this.setState('fury', 'fury');
    }
    s_fury() {       // she kneels, lays the tablecloth over him, leaves the lantern, rises with the anchor in both hands
      const w = this.world, b = this.b, body = this.btnRef;
      b.vx = approach(b.vx, 0, 0.4);
      if (this.st === 46 && body) {
        deco(w, 'mantle', body.b.x, body.b.y, 10.5, this.face);
        deco(w, 'lantern', b.x + this.face * 8, b.y, 9.6);
        snd(w, 'whoosh_big', body.b.x, body.b.y - 8, { vol: 0.35, rate: 1.4 });
      }
      if (this.st === 96) w.event('roar', { who: this, x: b.x, y: b.y - 40, big: true });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'fury', 126)) this.goBerserk(false);
    }
    goBerserk(start) {
      this.berserk = true;
      if (this.def.defenseB != null) this.defense = this.def.defenseB;
      this.cds = {}; this.first = false; this.pending = false; this.coverNow = false; this.shieldWanted = false;
      this.post = Math.min(this.post, this.postMax * 0.3);
      if (start) return;
      this.cd = Math.max(SAFE, NODMG + SAFE - (this.world.tick - (this.cueT0 || 0)));
      this.face = sign(this.dx()) || this.face;
      this.setState('chase');
    }

    // ------------------------------------------------ death: one dish counted, then still
    die(src) {
      this.hp = 0; this.atk = null; this.tele = 0; this.armor = false; this.broken = 0; this.hopping = false;
      this.pending = false; this.furyWanted = false; this.shieldWanted = false;
      const w = this.world, g = w.game, exp = this.def.exp || 0, coin = this.def.coin || 0;
      g.prog.exp = (g.prog.exp || 0) + exp;
      if (coin) g.prog.coin = (g.prog.coin || 0) + coin;
      w.event('kill', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2, exp, coin, boss: true });
      BC.checkLevel && BC.checkLevel(w);
      g.flags.rota_down = true;
      if (this.spec && this.spec.flag) g.flags[this.spec.flag] = true;
      w.event('rota_down', { who: this, x: this.b.x, y: this.b.y - this.b.h / 2 });
      w.lock = null;
      w.clearMusic(3);
      this.clearFx();
      const bt = this.btn;
      if (bt) bt.mourn();
      this.setState('dead', 'death');
    }
    s_dead() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st === 44 || this.st === 74) snd(this.world, 'bell_small', this.b.x + this.face * 10, this.b.y - 20, { vol: 0.3, rate: 1.9 });
      if (this.st === 130 && BC.STORY && BC.STORY.c6_rota_down) this.world.startStory('c6_rota_down', { boss: this });
    }
  }
  BC.Rota = Rota;

  // ================================================================ story API
  Object.assign(C6, {
    rota(w) { return w.findTag('rota'); },
    button(w) { return w.findTag('rota_button'); },
    rotaArena(w) {
      const a = w.room.def.arena;
      return a ? { x0: a.x0 * T, x1: a.x1 * T, cam: true } : { x0: 0, x1: w.room.pw, cam: true };
    },
    rotaTrigger(w) {
      const r = C6.rota(w);
      if (!r || r.state !== 'dormant' || w.game.flags.rota_down) return;
      if (typeof C6.onRotaIntro === 'function') { C6.onRotaIntro(w); return; }
      const S = BC.STORY || {};
      if (!w.game.flags.c6_rota_seen && S.c6_rota_intro) w.startStory('c6_rota_intro', { boss: r });
      else C6.startRota(w);
    },
    startRota(w) {
      const r = C6.rota(w);
      if (!r || !(r instanceof Rota) || r.state !== 'dormant') return false;
      w.game.flags.c6_rota_seen = true;
      w.lock = C6.rotaArena(w);
      r.activate();
      w.setMusic(BC.MUSIC && BC.MUSIC.boss_rota ? 'boss_rota' : 'boss_knight', 0.4);
      return true;
    },
    // hold an animation for a scene: who 'rota' | 'button'
    rotaAnim(w, who, name) {
      const e = who === 'button' ? C6.button(w) : C6.rota(w);
      if (e && e.state !== 'dead') { e.hold = name; e.play(name); }
    },
  });

  // ================================================================ default scenes (a chapter story file replaces them)
  const S = BC.STORY = BC.STORY || {};
  const N = '';
  if (!S.c6_rota_intro) S.c6_rota_intro = () => {
    const w = BC.game && BC.game.world, bt = w && C6.button(w), r = w && C6.rota(w);
    const steps = [
      { letterbox: true, hud: false, flag: 'c6_rota_seen' },
      { music: null, fade: 1.2 },
      { cam: 'rota', k: 0.05 },
      { wait: 500 },
      { who: N, say: '긴 식탁마다 빈 접시가 놓여 있다. 닻을 팔에 감은 선장이 그것을 하나씩 센다.' },
      { who: '단추', say: '선장님, 손님이에요.' },
    ];
    if (bt && r) steps.push(
      { walk: 'rota_button', to: r.b.x + (r.face < 0 ? -1 : 1) * 30, speed: 1.1 },   // a step in front of her, to the guest
      { anim: 'rota_button', name: 'serve' },
      { wait: 700 },
    );
    steps.push(
      { who: '로타', say: '...식사는 아직이다.' },
      { cam: null },
      { letterbox: false, hud: true },
      { do: w2 => C6.startRota(w2) },
    );
    return steps;
  };
  if (!S.c6_rota_down) S.c6_rota_down = () => {
    const w = BC.game && BC.game.world, bt = w && C6.button(w);
    const steps = [
      { letterbox: true, hud: false },
      { wait: 600 },
      { who: N, say: '로타는 접시 하나를 세다 멈췄다.' },
    ];
    if (bt && bt.state !== 'dead') steps.push({ who: N, say: '단추가 그 곁에 무릎을 꿇었다.' });
    steps.push({ who: '에른', say: '...누구를 기다린 거지.' }, { letterbox: false, hud: true });
    return steps;
  };
})(typeof window !== 'undefined' ? window : globalThis);
