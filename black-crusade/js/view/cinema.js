/* Cinema: full-screen montages in their own scene (the cycle-1 ending now, the cycle-2 endings later) and the credits.

   BC.Cinema.play(id, opts) stops the Game and UI scenes and plays BC.CINEMA[id] (opts.from: a shot id to start at,
   opts.credits: only the credits; both for checking by hand / tests):
     { regions: ['K-PAL', ...]   region layers to load first (far / mid / face / cap / kit)
       shots: [shot, ...]        played in order
       credits: true | [items]   roll after the last shot (true = BC.CREDITS)
       done(scene) }             after the credits (default: mark cycle 1 cleared and go to the title)
   shot: { id, len: ms,
           in: ms (fade up from black) | xfade: ms (dissolve over the previous shot; single-layer shots only),
           out: ms (fade to black at the end), music: id | null, mfade: s, mfadeIn: s, also: [music ids switched to
           inside the shot, prefetched with the rest],
           snap: ms | [ms] (tests: window.__snap('end_<id>') or 'end_<id>_<n>'),
           build(c), tick(c, t, dt) }
   c (the shot's context): region layers c.far / c.mid / c.floor / c.haze, props c.kit, sprites c.actor (game sheets:
   play, walk, frame), c.g (graphics), c.glow, c.text, c.rect, c.layer (another top-level layer, e.g. a masked face),
   timing c.at(ms, fn), c.line(ms, who, text, dur, {type, cut}), c.cap(ms, text, dur), c.sfx / c.sfxAt, c.shake,
   c.k(t0, t1) (0..1 progress), c.dust / c.debris (particles), c.vars (free state). Times are ms at 1x; tests run
   them faster with BC.turbo. The letterbox bars (30 px) carry the lines (bottom) and captions (top).
   Also here: BC.C9V, the grail chamber's devices / beams / core for chapter 9 (view only). */
'use strict';
(function (root) {
  const BC = root.BC;
  const VW = BC.VW, VH = BC.VH;
  const BAR = 30, GROUND = 222;
  const GOLD = 0xe6c065, INK = 0xf2ecdc, SOFT = 0xcfc2a8, DIM = 0x8a8070;
  const clamp01 = v => (v < 0 ? 0 : v > 1 ? 1 : v);
  const ease = v => { v = clamp01(v); return v * v * (3 - 2 * v); };
  const lerp = (a, b, k) => a + (b - a) * k;
  const ADD = () => Phaser.BlendModes.ADD;
  const CLEARED1 = 'blackcrusade.cleared1';
  BC.CLEARED1_KEY = CLEARED1;
  // cycle 1 cleared (set after the credits): kept apart from the save, so a new game that overwrites the save keeps
  // the 2회차 entry on the title. ?nosave runs (tests) keep it in memory only.
  BC.isCleared1 = () => { if (BC.cleared1Mem) return true; try { return localStorage.getItem(CLEARED1) === '1'; } catch (e) { return false; } };
  // with it the record of cycle 1's Erne ('blackcrusade.erne1' = {form, lineage}: the form in his hand at the end, the
  // lineage of the ceremony); the demon Erne of cycle 2 fights with it (BC.erneRecord, js/sim/boss_erne.js)
  BC.ERNE1_KEY = 'blackcrusade.erne1';
  BC.markCleared1 = () => {
    BC.cleared1Mem = true;
    const pr = BC.state && BC.state.prog;
    if (pr && pr.hero !== 'sein') BC.erne1Mem = { form: pr.form || (pr.forms && pr.forms[0]) || 'long', lineage: pr.lineage || null };
    if (BC.noSave) return;
    try { localStorage.setItem(CLEARED1, '1'); if (BC.erne1Mem) localStorage.setItem(BC.ERNE1_KEY, JSON.stringify(BC.erne1Mem)); } catch (e) { }
  };
  const snap = name => { if (root.__snap) try { root.__snap(name); } catch (e) { } };   // test screenshots
  BC.CINEMA = BC.CINEMA || {};

  function tint(o, t) { if (t == null || !o.setTint) return; if (Array.isArray(t)) o.setTint(t[0], t[1] != null ? t[1] : t[0], t[2] != null ? t[2] : t[0], t[3] != null ? t[3] : (t[2] != null ? t[2] : t[0])); else o.setTint(t); }
  function makeGlow(scene) {
    const c = document.createElement('canvas'); c.width = c.height = 64;
    const g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)');
    gr.addColorStop(0.6, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    scene.textures.addCanvas('glow', c);
  }

  // ---------------------------------------------------------------- a sprite from the game's sheets
  class Actor {
    constructor(c, sheet, anim, x, y, o) {
      this.c = c; this.sheet = sheet; this.sd = BC.sheetData(sheet);
      this.x = x; this.y = y; this.face = o.face || 1; this.anim = anim || 'idle'; this.animT = o.animT || 0; this.rate = o.rate || 1;
      this.walkTo = null; this.speed = 0.5; this.then = 'idle'; this.frameName = null;
      this.spr = c.s.add.sprite(x, y, sheet);
      tint(this.spr, o.tint);
      if (o.alpha != null) this.spr.setAlpha(o.alpha);
      if (o.scale) this.spr.setScale(o.scale);
      (o.to || c.box).add(this.spr);
      this.draw();
    }
    play(anim, rate) { this.anim = anim; this.animT = 0; this.frameName = null; if (rate) this.rate = rate; return this; }
    walk(to, speed, then) { this.walkTo = to; this.speed = speed || 0.5; this.then = then || 'idle'; this.anim = 'walk'; this.frameName = null; return this; }
    frames(anim) { const an = this.sd && this.sd.anims[anim]; return an ? an.frames.map(f => f[0]) : []; }
    frame(anim, i) { const f = this.frames(anim); this.frameName = f.length ? f[Math.max(0, Math.min(f.length - 1, i))] : null; this.draw(); return this; }
    step(dt) {
      const k = dt * 0.06;   // game ticks
      if (this.walkTo != null) {
        const d = this.walkTo - this.x, st = this.speed * k;
        if (Math.abs(d) <= st) { this.x = this.walkTo; this.walkTo = null; this.play(this.then); }
        else { this.face = d > 0 ? 1 : -1; this.x += Math.sign(d) * st; }
      }
      this.animT += k * this.rate;
      this.draw();
    }
    draw() {
      if (!this.sd) return;
      const fr = this.frameName || BC.frameOf(this.sheet, this.anim, Math.floor(this.animT));
      if (fr) this.spr.setFrame(fr);
      const ax = this.sd.anchor[0] / this.sd.size[0], ay = this.sd.anchor[1] / this.sd.size[1];
      this.spr.setFlipX(this.face < 0);
      this.spr.setOrigin(this.face < 0 ? 1 - ax : ax, ay);
      this.spr.x = Math.round(this.x); this.spr.y = Math.round(this.y);
    }
  }

  // ---------------------------------------------------------------- one shot's objects and timeline
  class Ctx {
    constructor(scene, sh, depth) {
      this.s = scene; this.sh = sh; this.len = sh.len || 6000; this.t = 0; this.depth = depth;
      this.layers = []; this.actors = []; this.cues = []; this.parts = []; this.debrisL = []; this.vars = {}; this.alpha = 1;
      const sn = [].concat(sh.snap == null ? [] : sh.snap).sort((a, b) => a - b);
      this.snaps = sn.map((ms, i) => [ms, 'end_' + sh.id + (sn.length > 1 ? '_' + (i + 1) : '')]);
      this.box = this.layer();
      this.pg = null;   // particle graphics (made on first use, on top of the main layer)
    }
    layer(x, y) {
      const L = this.s.add.container(x || 0, y || 0).setDepth(this.depth + this.layers.length * 0.01);
      L.bx = x || 0; L.by = y || 0;
      this.layers.push(L);
      return L;
    }
    setAlpha(a) { if (a === this.alpha) return; this.alpha = a; for (const L of this.layers) L.setAlpha(a); }
    step(dt) {
      this.t += dt;
      while (this.cues.length && this.cues[0].t <= this.t) this.cues.shift().fn(this);
      for (const a of this.actors) a.step(dt);
      if (this.sh.tick) this.sh.tick(this, this.t, dt);
      this.stepParts(dt);
      while (this.snaps.length && this.snaps[0][0] <= this.t) snap(this.snaps.shift()[1]);
    }
    destroy() {
      for (const d of this.debrisL) d.spr.destroy();
      for (const L of this.layers) { if (L.mask) L.clearMask(); L.destroy(); }
      if (this.maskG) this.maskG.destroy();
      this.layers = []; this.actors = [];
    }
    // ---- timing
    at(ms, fn) { this.cues.push({ t: ms, fn }); this.cues.sort((a, b) => a.t - b.t); return this; }
    line(ms, who, text, dur, o) { return this.at(ms, () => this.s.showLine(who, text, dur, o)); }
    cap(ms, text, dur) { return this.at(ms, () => this.s.showCap(text, dur)); }
    k(t0, t1) { return clamp01((this.t - t0) / (t1 - t0)); }
    // ---- sound
    sfx(id, o) { BC.audio.sfx(id, Object.assign({ jitter: 0, force: true }, o || {})); }
    sfxAt(ms, id, o) { return this.at(ms, () => this.sfx(id, o)); }
    shake(mag, ms) { this.s.shakeMag = mag; this.s.shakeT = ms; }
    // ---- layers and props
    far(rid, o) {
      o = o || {};
      const im = this.s.add.image(o.x != null ? o.x : -7, o.y != null ? o.y : -112, 'reg_' + rid + '_far').setOrigin(0, 0);
      tint(im, o.tint); if (o.alpha != null) im.setAlpha(o.alpha); if (o.flipY) im.setFlipY(true);
      (o.to || this.box).add(im); return im;
    }
    mid(rid, o) {
      o = o || {};
      const key = 'reg_' + rid + '_mid', h = this.s.textures.get(key).getSourceImage().height;
      const ts = this.s.add.tileSprite(o.x || 0, o.y != null ? o.y : GROUND, o.w || VW, h, key).setOrigin(0, 1);
      ts.tilePositionX = o.off || 0;
      tint(ts, o.tint); if (o.alpha != null) ts.setAlpha(o.alpha);
      (o.to || this.box).add(ts); return ts;
    }
    floor(rid, o) {
      o = o || {};
      const y = o.y != null ? o.y : GROUND, to = o.to || this.box;
      const ts = this.s.add.tileSprite(o.x || 0, y, o.w || VW, VH - y, 'reg_' + rid + '_face').setOrigin(0, 0);
      tint(ts, o.tint); to.add(ts);
      const ck = 'reg_' + rid + '_cap';
      if (this.s.textures.exists(ck)) {
        const ch = this.s.textures.get(ck).getSourceImage().height;
        const cap = this.s.add.tileSprite(o.x || 0, y, o.w || VW, ch, ck).setOrigin(0, 0);
        tint(cap, o.tint); to.add(cap);
      }
      return ts;
    }
    haze(col, a, o) { const r = this.s.add.rectangle(0, 0, VW, VH, col, a).setOrigin(0, 0); ((o && o.to) || this.box).add(r); return r; }
    // a = fill alpha; a === 0 makes an opaque fill that starts hidden (fade it with setAlpha)
    rect(x, y, w, h, col, a, o) { const r = this.s.add.rectangle(x, y, w, h, col, a == null || a === 0 ? 1 : a).setOrigin(0, 0); if (a === 0) r.setAlpha(0); ((o && o.to) || this.box).add(r); return r; }
    kit(rid, k, x, y, o) {
      o = o || {};
      const key = 'kit_' + rid;
      if (!this.s.textures.exists(key) || !this.s.textures.get(key).has(k)) { console.warn('[cinema] missing kit', rid, k); return null; }
      const im = this.s.add.image(x, y, key, k).setOrigin(o.ox != null ? o.ox : 0.5, o.oy != null ? o.oy : 1);
      if (o.flip) im.setFlipX(true);
      tint(im, o.tint); if (o.alpha != null) im.setAlpha(o.alpha); if (o.scale) im.setScale(o.scale);
      (o.to || this.box).add(im); return im;
    }
    actor(sheet, anim, x, y, o) { const a = new Actor(this, sheet, anim, x, y, o || {}); this.actors.push(a); return a; }
    g(o) { const g = this.s.add.graphics(); ((o && o.to) || this.box).add(g); return g; }
    glow(x, y, o) {
      o = o || {};
      const im = this.s.add.image(x, y, 'glow').setBlendMode(ADD()).setScale(o.scale || 1).setAlpha(o.alpha != null ? o.alpha : 0.6);
      if (o.tint != null) im.setTint(o.tint);
      (o.to || this.box).add(im); return im;
    }
    text(x, y, str, o) {
      o = o || {};
      const t = this.s.add.bitmapText(x, y, o.font || 'galmuri11', str, o.size || (o.font === 'galmuri9' ? 12 : 16)).setOrigin(o.ox != null ? o.ox : 0.5, o.oy != null ? o.oy : 0.5);
      if (o.tint != null) t.setTint(o.tint);
      if (o.alpha != null) t.setAlpha(o.alpha);
      (o.to || this.box).add(t); return t;
    }
    // ---- particles: specks (dust, petals, motes) drawn as pixels, debris as spinning fx_debris sprites
    dust(p) { this.parts.push(Object.assign({ vx: 0, vy: 0, g: 0, life: 1000, t: 0, s: 1, a: 1, col: 0xffffff, sway: 0, ph: Math.random() * 6.28 }, p)); }
    debris(x, y, o) {
      o = o || {};
      const to = o.to || this.box;
      if (!this.s.textures.exists('fx_debris')) { this.dust({ x, y, vy: 0.02, g: 0.0004, life: 2400, s: 3, col: 0x3a3440, floor: o.floor }); return; }
      const spr = this.s.add.sprite(x, y, 'fx_debris').setOrigin(0.5, 0.58);
      tint(spr, o.tint != null ? o.tint : 0x8a8494);
      if (o.scale) spr.setScale(o.scale);
      to.add(spr);
      this.debrisL.push({ spr, x, y, vx: o.vx || (Math.random() - 0.5) * 0.03, vy: o.vy || 0, g: o.g || 0.0005, t: 0, floor: o.floor != null ? o.floor : GROUND + 2, done: false, anim: 'spin' });
    }
    stepParts(dt) {
      if (this.parts.length && !this.pg) this.pg = this.g();
      const g = this.pg;
      if (g) g.clear();
      for (let i = this.parts.length - 1; i >= 0; i--) {
        const p = this.parts[i];
        p.t += dt; p.vy += p.g * dt; p.x += (p.vx + Math.sin(p.ph + p.t * 0.003) * p.sway) * dt; p.y += p.vy * dt;
        if (p.floor != null && p.y >= p.floor) { p.y = p.floor; p.vy = 0; p.vx = 0; p.g = 0; }
        if (p.t >= p.life) { this.parts.splice(i, 1); continue; }
        if (p.update) p.update(p, dt);
        const fa = p.t < 200 ? p.t / 200 : p.t > p.life - 500 ? Math.max(0, (p.life - p.t) / 500) : 1;
        g.fillStyle(p.col, p.a * fa);
        g.fillRect(Math.round(p.x), Math.round(p.y), p.s, p.s);
      }
      for (const d of this.debrisL) {
        if (d.done) continue;
        d.t += dt; d.vy += d.g * dt; d.x += d.vx * dt; d.y += d.vy * dt;
        if (d.y >= d.floor) { d.y = d.floor; d.done = true; const f = BC.frameOf('fx_debris', 'land', 0); if (f) d.spr.setFrame(f); }
        else { const f = BC.frameOf('fx_debris', 'spin', Math.floor(d.t * 0.06)); if (f) d.spr.setFrame(f); }
        d.spr.x = Math.round(d.x); d.spr.y = Math.round(d.y);
      }
    }
  }

  // ---------------------------------------------------------------- the scene
  class CinemaScene extends Phaser.Scene {
    constructor() { super('Cinema'); }
    init(data) { this.opts = data || {}; }
    create() {
      BC.input = BC.input || new BC.Input();
      BC.input.clearAll();
      BC.cinema = this;
      this.def = BC.CINEMA[this.opts.id] || { shots: [] };
      this.cameras.main.setBackgroundColor('#000000');
      if (!this.textures.exists('glow')) makeGlow(this);
      this.shots = []; this.si = -1; this.phase = 'load'; this.shakeT = 0; this.shakeMag = 0;
      this.replay = BC.isCleared1();   // seen before: Esc skips
      const g = this.add.graphics().setDepth(80);
      g.fillStyle(0x000000, 1); g.fillRect(-8, -8, VW + 16, BAR + 8); g.fillRect(-8, VH - BAR, VW + 16, BAR + 8);
      this.capTx = this.add.bitmapText(VW / 2, BAR / 2, 'galmuri9', '', 12).setOrigin(0.5).setTint(0xb8ac90).setDepth(90).setAlpha(0);
      this.whoTx = this.add.bitmapText(0, VH - BAR / 2, 'galmuri11', '', 16).setOrigin(0, 0.5).setTint(GOLD).setDepth(90).setAlpha(0);
      this.lineTx = this.add.bitmapText(0, VH - BAR / 2, 'galmuri11', '', 16).setOrigin(0, 0.5).setTint(INK).setDepth(90).setAlpha(0);
      this.flashR = this.add.rectangle(0, 0, VW, VH, 0xffffff, 0).setOrigin(0, 0).setDepth(95);
      this.black = this.add.rectangle(0, 0, VW, VH, 0x000000, 1).setOrigin(0, 0).setDepth(100);
      if (this.replay) this.skipTx = this.add.bitmapText(VW - 6, 4, 'galmuri9', '건너뛰기: Esc', 12).setOrigin(1, 0).setTint(DIM).setAlpha(0.6).setDepth(101);
      this.line = null; this.cap = null; this.flash = 0;
      BC.audio.stopLoops();
      BC.audio.prefetch(this.musicList());
      // load the regions (and the first track) before anything shows
      let pending = 2, audioDone = false;
      const go = () => { if (--pending === 0 && this.phase === 'load') this.begin(); };
      const regs = (this.def.regions || []).slice();
      const next = () => { const r = regs.shift(); if (!r) { go(); return; } BC.ensureRegion(this, r, next); };
      next();
      const first = (this.def.shots[0] || {}).music;
      const adone = () => { if (!audioDone) { audioDone = true; go(); } };
      if (first && BC.audio.ensureMusic) BC.audio.ensureMusic(first).then(adone, adone); else adone();
      this.time.delayedCall(4000, adone);
      this.events.once('shutdown', () => { for (const c of this.shots) c.destroy(); this.shots = []; BC.audio.loop('cinema', null); if (BC.cinema === this) BC.cinema = null; });
    }
    musicList() {
      const l = [];
      for (const s of this.def.shots || []) for (const m of [s.music].concat(s.also || [])) if (m && l.indexOf(m) < 0) l.push(m);
      if (this.def.credits !== false) l.push('credits');
      l.push('title');
      return l;
    }
    // opts.from: start at that shot (id or index; for checking one shot), opts.credits: straight to the credits
    begin() {
      const f = this.opts.from, sh = this.def.shots;
      if (this.opts.credits) { this.endShots(); this.blackT = 2000; return; }
      this.phase = 'shots';
      this.startShot(typeof f === 'string' ? Math.max(0, sh.findIndex(s => s.id === f)) : f || 0);
    }
    startShot(i) {
      const sh = this.def.shots[i];
      if (!sh) { this.endShots(); return; }
      this.si = i;
      const c = new Ctx(this, sh, 10 + i);
      this.shots.push(c);
      if (sh.music !== undefined) {
        if (sh.music) BC.audio.music(sh.music, { fade: sh.mfade != null ? sh.mfade : 1.5, fadeIn: sh.mfadeIn });
        else BC.audio.stopMusic(sh.mfade != null ? sh.mfade : 1);
      }
      if (sh.build) sh.build(c);
      if (sh.xfade && this.shots.length > 1) c.setAlpha(0);
      c.step(0);
    }
    endShots() {
      for (const c of this.shots) c.destroy();
      this.shots = [];
      this.black.setAlpha(1);
      this.clearText();
      if (this.def.credits === false) { this.finish(); return; }
      this.phase = 'black'; this.blackT = 0;
    }
    // ---- lines (bottom bar) and captions (top bar)
    showLine(who, text, dur, o) {
      o = o || {};
      this.line = { who: who || '', text, dur: dur || 3000, t: 0, o, cut: false };
      this.whoTx.setText(who || '');
      this.lineTx.setText(text).setTint(who ? INK : SOFT);
      const ww = who ? this.whoTx.width + 8 : 0, lw = this.lineTx.width, x0 = Math.round((VW - ww - lw) / 2);
      this.whoTx.x = x0; this.lineTx.x = x0 + ww;
      if (o.type) this.lineTx.setText('');
    }
    showCap(text, dur) { this.cap = { t: 0, dur: dur || 3000 }; this.capTx.setText(text); }
    clearText() { this.line = null; this.cap = null; this.whoTx.setAlpha(0); this.lineTx.setAlpha(0); this.capTx.setAlpha(0); }
    tickText(dt) {
      const L = this.line;
      if (L) {
        L.t += dt;
        let a = Math.min(1, L.t / 250, Math.max(0, (L.dur - L.t) / 350));
        if (L.o.type) {   // typed out; `cut` = the line breaks off after that many letters
          const n = Math.min(L.text.length, Math.floor(L.t / L.o.type));
          if (L.o.cut != null && n >= L.o.cut) {
            if (!L.cut) { L.cut = true; L.cutT = L.t; if (L.o.onCut) L.o.onCut(); }
            a = 0;
          } else { this.lineTx.setText(L.text.slice(0, n)); a = Math.min(1, Math.max(0, (L.dur - L.t) / 350)); }
        }
        this.whoTx.setAlpha(a); this.lineTx.setAlpha(a);
        if (L.t >= L.dur || (L.cut && L.t > L.cutT + 50)) { this.line = null; this.whoTx.setAlpha(0); this.lineTx.setAlpha(0); }
      }
      const C = this.cap;
      if (C) {
        C.t += dt;
        this.capTx.setAlpha(Math.min(1, C.t / 500, Math.max(0, (C.dur - C.t) / 600)));
        if (C.t >= C.dur) { this.cap = null; this.capTx.setAlpha(0); }
      }
    }
    flashOnce(a) { this.flash = Math.max(this.flash, a); }

    update(time, delta) {
      if (BC.input.pollPad) BC.input.pollPad();
      const dt = Math.min(60, delta) * (BC.turbo || 1);
      if (this.phase === 'load') return;
      if (this.replay && BC.input.ui('menu')) { this.skip(); return; }
      if (this.phase === 'shots') this.tickShots(dt);
      else if (this.phase === 'black') { this.blackT += dt; if (this.blackT >= 2600) this.startCredits(); }
      else if (this.phase === 'credits') this.tickCredits(dt);
      else if (this.phase === 'end') { this.endT += dt; this.black.setAlpha(clamp01(this.endT / 1600)); if (this.endT >= 1800 && !this.left) { this.left = true; this.leave(); } }
      this.tickText(dt);
      // shake: the shot layers only (bars and text stay put)
      let ox = 0, oy = 0;
      if (this.shakeT > 0) { this.shakeT -= dt; const m = this.shakeMag * Math.min(1, this.shakeT / 200 + 0.3); ox = Math.round((Math.random() - 0.5) * 2 * m); oy = Math.round((Math.random() - 0.5) * 2 * m); }
      for (const c of this.shots) for (const L of c.layers) { L.x = L.bx + ox; L.y = L.by + oy; }
      if (this.flash > 0) { this.flash = Math.max(0, this.flash - dt / 260); }
      this.flashR.setAlpha(this.flash);
    }
    tickShots(dt) {
      for (const c of this.shots.slice()) c.step(dt);
      const cur = this.shots[this.shots.length - 1];
      if (!cur) return;
      const nx = this.def.shots[this.si + 1], lead = nx && nx.xfade ? nx.xfade : 0;
      if (!cur.handed && cur.t >= cur.len - lead) { cur.handed = true; this.startShot(this.si + 1); if (this.phase !== 'shots') return; }
      for (const c of this.shots.slice()) if (c.t >= c.len) { c.destroy(); this.shots.splice(this.shots.indexOf(c), 1); }
      const top = this.shots[this.shots.length - 1];
      if (top) top.setAlpha(top.sh.xfade && this.shots.length > 1 ? clamp01(top.t / top.sh.xfade) : 1);
      let b = 0;
      for (const c of this.shots) {
        const s = c.sh;
        if (s.in && c.t < s.in) b = Math.max(b, 1 - c.t / s.in);
        if (s.out && c.t > c.len - s.out) b = Math.max(b, (c.t - (c.len - s.out)) / s.out);
      }
      this.black.setAlpha(clamp01(b));
    }
    skip() {
      if (this.phase === 'shots' || this.phase === 'black') { BC.audio.stopMusic(0.6); this.endShots(); if (this.phase === 'black') this.blackT = 2000; return; }
      if (this.phase === 'credits') this.finish();
    }

    // ---- credits
    startCredits() {
      this.phase = 'credits'; this.credT = 0;
      BC.audio.music('credits', { fade: 0.5, fadeIn: 2.5 });
      const list = Array.isArray(this.def.credits) ? this.def.credits : BC.CREDITS;
      const box = this.credBox = this.add.container(0, 0).setDepth(50);
      let y = VH + 12;
      for (const it of list) {
        if (it.gap) { y += it.gap; continue; }
        const font = it.big ? 'galmuri11b' : it.small ? 'galmuri9' : 'galmuri11';
        const t = this.add.bitmapText(VW / 2, y, font, it.text, it.small ? 12 : 16).setOrigin(0.5, 0).setTint(it.col != null ? it.col : INK);
        if (it.big) t.setScale(2);
        box.add(t);
        if (it.last) this.credLast = y + (it.big ? 16 : it.small ? 6 : 8);
        y += it.big ? 36 : it.small ? 15 : 19;
      }
      if (this.credLast == null) this.credLast = y;
      this.black.setAlpha(0);
    }
    tickCredits(dt) {
      this.credT += dt;
      const stop = this.credLast - VH / 2;            // the last line rests in the middle
      const y = Math.min(stop, this.credT * 0.024);   // 24 px a second
      this.credBox.y = -Math.round(y);
      if (!this.snapMid && y >= stop * 0.5) { this.snapMid = true; snap('credits_1'); }
      if (y >= stop) {
        this.holdT = (this.holdT || 0) + dt;
        if (!this.snapEnd && this.holdT >= 900) { this.snapEnd = true; snap('credits_end'); }
        if (this.holdT >= 4600) this.finish();
      }
    }
    finish() {
      if (this.phase === 'end') return;
      this.phase = 'end'; this.endT = 0;
      BC.audio.stopMusic(2.2);
      if (this.def.done) return;   // custom ending: done() runs in leave()
      BC.markCleared1();
    }
    leave() {
      if (this.def.done) { this.def.done(this); return; }
      this.scene.start('Title', { cleared: 1 });   // the title points at the new 2회차 entry
    }
  }
  BC.CinemaScene = CinemaScene;

  BC.Cinema = {
    // start a montage from anywhere in play: stops Game + UI (queued like the pause menu's "to title")
    play(id, opts) {
      const pm = BC.phaser && BC.phaser.scene;
      if (!pm) return false;
      if (!pm.keys || !pm.keys.Cinema) pm.add('Cinema', CinemaScene, false);
      const data = Object.assign({ id }, opts || {});
      const ui = pm.getScene('UI');
      if (ui && ui.sys.isActive()) { ui.scene.stop('Game'); ui.scene.start('Cinema', data); }
      else if (BC.game && BC.game.sys && BC.game.sys.isActive()) BC.game.scene.start('Cinema', data);
      else { pm.getScenes(true).forEach(s => s.scene.stop()); pm.start('Cinema', data); }
      return true;
    },
    active() { return !!BC.cinema; },
  };

  // ---------------------------------------------------------------- procedural props
  // coffin on a bier (feet at y), draped in the kingdom's blue with the sun
  function drawCoffin(g, x, y, o) {
    o = o || {};
    const d = o.dark || 0;
    const sh = c => Phaser.Display.Color.IntegerToColor(c).darken(d).color;
    g.fillStyle(sh(0x2a2018), 1); g.fillRect(x - 22, y - 10, 3, 10); g.fillRect(x + 19, y - 10, 3, 10); g.fillRect(x - 2, y - 10, 3, 10);
    g.fillStyle(sh(0x3a2c20), 1); g.fillRect(x - 27, y - 13, 54, 3);
    g.fillStyle(sh(0x4a3424), 1); g.fillRect(x - 24, y - 24, 48, 11);
    g.fillStyle(sh(0x5c4130), 1); g.fillRect(x - 25, y - 28, 50, 4);
    g.fillStyle(sh(0xb89a58), 1); g.fillRect(x - 25, y - 28, 50, 1); g.fillRect(x - 24, y - 19, 48, 1);
    // the drape
    g.fillStyle(sh(0x34507a), 1); g.fillRect(x - 13, y - 29, 26, 16);
    g.fillStyle(sh(0x2a4064), 1); g.fillRect(x - 13, y - 15, 26, 2); g.fillRect(x - 6, y - 29, 1, 16); g.fillRect(x + 5, y - 29, 1, 16);
    g.fillStyle(sh(0xd8b862), 1); g.fillRect(x - 13, y - 14, 26, 1);
    g.fillRect(x - 2, y - 25, 4, 4); g.fillRect(x - 3, y - 24, 6, 2); g.fillRect(x - 1, y - 26, 2, 6);
    // white flowers
    if (!o.bare) {
      g.fillStyle(sh(0x5a7a4a), 1); g.fillRect(x - 9, y - 31, 18, 2);
      g.fillStyle(sh(0xf2eee2), 1);
      for (const fx of [-8, -4, 0, 4, 8]) g.fillRect(x + fx - 1, y - 32 - (fx % 8 === 0 ? 1 : 0), 2, 2);
    }
  }
  function drawGlove(g, x, y) {
    g.fillStyle(0x4a3826, 1); g.fillRect(x - 4, y - 3, 8, 3);
    g.fillStyle(0x6a5038, 1); g.fillRect(x - 3, y - 4, 5, 2); g.fillRect(x + 2, y - 4, 1, 1); g.fillRect(x + 3, y - 3, 2, 1);
    g.fillStyle(0x8a6c4c, 1); g.fillRect(x - 3, y - 4, 3, 1);
  }
  // a sickbed with someone asleep in it (feet at y); breath = 0..1
  function drawBed(g, x, y, breath) {
    g.fillStyle(0x4a3a2e, 1); g.fillRect(x - 24, y - 20, 3, 20); g.fillRect(x + 21, y - 13, 3, 13);   // head- and footboard
    g.fillStyle(0x6a5440, 1); g.fillRect(x - 24, y - 20, 3, 1); g.fillRect(x + 21, y - 13, 3, 1);
    g.fillStyle(0x5a4636, 1); g.fillRect(x - 21, y - 9, 42, 3); g.fillRect(x - 19, y - 6, 2, 6); g.fillRect(x + 17, y - 6, 2, 6);
    g.fillStyle(0xb4ae9e, 1); g.fillRect(x - 21, y - 12, 42, 3);                                       // mattress
    g.fillStyle(0xe2ddd0, 1); g.fillRect(x - 20, y - 16, 9, 4);                                        // pillow
    g.fillStyle(0xcaa888, 1); g.fillRect(x - 17, y - 19, 5, 4);                                        // the sleeper's face
    g.fillStyle(0x3a3028, 1); g.fillRect(x - 18, y - 20, 5, 2); g.fillRect(x - 18, y - 18, 1, 2);
    const b = Math.round(breath || 0);
    g.fillStyle(0x6a76a0, 1); g.fillRect(x - 12, y - 15 - b, 32, 3 + b); g.fillRect(x - 6, y - 17 - b, 14, 2);   // blanket
    g.fillStyle(0x8e9ac4, 1); g.fillRect(x - 12, y - 15 - b, 32, 1); g.fillRect(x - 6, y - 17 - b, 14, 1);
  }
  // a small timber house with its front wall gone: the sickroom of the abandoned face (feet at y; the bed goes inside)
  function drawHouse(g, x, y) {
    const W = 44, H = 54;
    g.fillStyle(0x4c4858, 1); g.fillRect(x - W, y - H, W * 2, H);                                     // back wall (plaster)
    g.fillStyle(0x57536a, 1); g.fillRect(x - W + 3, y - H + 3, 34, 20); g.fillRect(x + 4, y - H + 31, 36, 16);
    g.fillStyle(0x36313e, 1); g.fillRect(x - W, y - H + 26, W * 2, 3); g.fillRect(x - 2, y - H, 3, 26);   // beams
    for (let i = 0; i < 22; i++) g.fillRect(x - W + 4 + i, y - H + 3 + i, 2, 1);                        // a brace
    g.fillStyle(0x3a3546, 1); g.fillRect(x + 18, y - H + 6, 16, 17);                                    // the window, a night outside
    g.fillStyle(0x7c84a2, 1); g.fillRect(x + 19, y - H + 7, 14, 15);
    g.fillStyle(0x3a3546, 1); g.fillRect(x + 25, y - H + 7, 2, 15); g.fillRect(x + 19, y - H + 13, 14, 2);
    g.fillStyle(0x8a8296, 1); g.fillRect(x - W + 8, y - H + 31, 12, 2);                                 // a shelf: a jug, a cup
    g.fillStyle(0x7a6e7e, 1); g.fillRect(x - W + 9, y - H + 25, 4, 6); g.fillRect(x - W + 15, y - H + 28, 3, 3);
    g.fillStyle(0x3c3644, 1); g.fillRect(x - W, y - 5, W * 2, 5);                                      // floorboards
    g.fillStyle(0x504858, 1); g.fillRect(x - W, y - 5, W * 2, 1);
    g.fillStyle(0x6e6a7c, 1); g.fillRect(x - W - 8, y - H, 8, H); g.fillRect(x + W, y - H, 8, H);       // stone side walls
    g.fillStyle(0x8a869a, 1); g.fillRect(x - W - 8, y - H, 2, H); g.fillRect(x + W + 6, y - H, 2, H);
    g.fillStyle(0x58546a, 1); for (let yy = y - H + 7; yy < y; yy += 9) { g.fillRect(x - W - 8, yy, 8, 1); g.fillRect(x + W, yy, 8, 1); }
    g.fillStyle(0x3e3a4c, 1); g.fillPoints([{ x: x - W - 16, y: y - H }, { x: x + W + 16, y: y - H }, { x: x + 22, y: y - H - 30 }, { x: x - 22, y: y - H - 30 }], true);   // roof
    g.fillStyle(0x5e5a72, 1);
    for (let k = 0; k < 5; k++) { const yy = y - H - 3 - k * 6, hw = W + 16 - Math.round((k * 6 + 3) * (W - 6) / 30); g.fillRect(x - hw, yy, hw * 2, 1); }
    g.fillStyle(0x6e6a84, 1); g.fillRect(x - W - 16, y - H - 1, (W + 16) * 2, 2);
    g.fillStyle(0x4e4232, 1); g.fillRect(x + 26, y - 15, 11, 2); g.fillRect(x + 27, y - 13, 1, 8); g.fillRect(x + 35, y - 13, 1, 8);   // a stool
    g.fillStyle(0xd8cfa8, 1); g.fillRect(x + 30, y - 19, 2, 4);                                        // a candle
  }
  function drawThrone(g, x, y, col) {
    g.fillStyle(col || 0x262a40, 1); g.fillRect(x - 9, y - 48, 18, 38); g.fillRect(x - 11, y - 14, 22, 4); g.fillRect(x - 10, y - 10, 3, 10); g.fillRect(x + 7, y - 10, 3, 10);
    g.fillStyle(0xb89a58, 1); g.fillRect(x - 9, y - 48, 18, 1); g.fillRect(x - 9, y - 48, 1, 38); g.fillRect(x + 8, y - 48, 1, 38); g.fillRect(x - 11, y - 14, 22, 1);
    g.fillRect(x - 2, y - 52, 4, 4); g.fillRect(x - 1, y - 54, 2, 2);
  }
  // the cracked cloned grail (centre x, rim y, scale s)
  function drawGrail(g, x, y, s, a) {
    const P = (px, py) => ({ x: x + px * s, y: y + py * s });
    g.fillStyle(0xd8d0f0, 0.22 * a); g.fillPoints([P(-13, 0), P(13, 0), P(8, 11), P(-8, 11)], true);
    g.fillRect(x - 1.5 * s, y + 11 * s, 3 * s, 8 * s); g.fillRect(x - 7 * s, y + 19 * s, 14 * s, 2 * s);
    g.lineStyle(1, 0xeee8ff, 0.7 * a); g.strokePoints([P(-13, 0), P(13, 0), P(8, 11), P(-8, 11)], true);
    g.strokeRect(x - 1.5 * s, y + 11 * s, 3 * s, 8 * s); g.strokeRect(x - 7 * s, y + 19 * s, 14 * s, 2 * s);
    g.lineStyle(1, 0x1a1626, 0.9 * a); g.strokePoints([P(3, 0), P(5, 3), P(3, 5), P(6, 8), P(5, 11)], false);
  }
  // the small grail shape in the chest
  function drawChestGrail(g, x, y, a) {
    g.fillStyle(0xe4dcff, a);
    g.fillRect(x - 3, y - 4, 7, 1); g.fillRect(x - 2, y - 3, 5, 1); g.fillRect(x - 1, y - 2, 3, 1);
    g.fillRect(x, y - 1, 1, 2); g.fillRect(x - 2, y + 1, 5, 1);
  }
  function drawCrown(g, x, y, a) {
    g.fillStyle(0xe6c065, a); g.fillRect(x - 4, y - 2, 9, 3); g.fillRect(x - 4, y - 4, 1, 2); g.fillRect(x, y - 5, 1, 3); g.fillRect(x + 4, y - 4, 1, 2);
    g.fillStyle(0xfff4c8, a); g.fillRect(x, y - 1, 1, 1); g.fillRect(x - 3, y - 1, 1, 1); g.fillRect(x + 3, y - 1, 1, 1);
  }
  function drawDais(g, x, y) {
    const st = [[44, 4], [36, 4], [28, 4]];
    let yy = y;
    for (const [hw, h] of st) {
      g.fillStyle(0xe6dfd2, 1); g.fillRect(x - hw, yy - h, hw * 2, h);
      g.fillStyle(0xb8b0a0, 1); g.fillRect(x - hw, yy - 1, hw * 2, 1);
      g.fillStyle(0xc8a860, 1); g.fillRect(x - hw, yy - h, hw * 2, 1);
      yy -= h;
    }
    return yy;
  }
  // a parchment page; lines appear one by one: page.show(i)
  function makePage(c, cx, cy, w, h, title, lines, o) {
    o = o || {};
    const L = o.to || c.box, x0 = Math.round(cx - w / 2), y0 = Math.round(cy - h / 2);
    const g = c.g({ to: L });
    g.fillStyle(0x0a0810, 0.5); g.fillRect(x0 + 3, y0 + 3, w, h);
    g.fillStyle(0xd9cdb0, 1); g.fillRect(x0, y0, w, h);
    g.fillStyle(0xc4b694, 1); g.fillRect(x0, y0, w, 2); g.fillRect(x0, y0 + h - 2, w, 2); g.fillRect(x0, y0, 2, h); g.fillRect(x0 + w - 2, y0, 2, h);
    g.fillStyle(0xe4d9c0, 1); g.fillRect(x0 + 6, y0 + 5, w - 12, 1);
    const head = c.text(cx, y0 + 12, title, { font: 'galmuri9', tint: 0x6a5030, to: L });
    g.fillStyle(0xa8966c, 1); g.fillRect(x0 + 14, y0 + 21, w - 28, 1);
    const items = [g, head], texts = [];
    let y = y0 + 34;
    for (const ln of lines) {
      if (ln.smear) {   // a scraped-out line
        const sg = c.g({ to: L });
        sg.fillStyle(0xc8bc9c, 1); sg.fillRect(x0 + 16, y - 4, w - 40, 7);
        sg.fillStyle(0xb8aa86, 1); for (let k = 0; k < 9; k++) sg.fillRect(x0 + 20 + k * ((w - 48) / 9), y - 3 + (k % 3), 8, 1);
        sg.setAlpha(0); texts.push(sg); items.push(sg); y += 18; continue;
      }
      const t = c.text(x0 + 16, y, ln.text, { tint: ln.col || 0x2e241a, ox: 0, oy: 0.5, font: ln.font, to: L }).setAlpha(0);
      texts.push(t); items.push(t); y += ln.font === 'galmuri9' ? 15 : 18;
    }
    for (const it of items) if (it !== g && it !== head) { /* revealed later */ }
    const page = {
      items, texts, a: 0,
      setAlpha(a) { this.a = a; g.setAlpha(a); head.setAlpha(a); for (const t of texts) if (t.shown) t.setAlpha(a); },
      show(i) { const t = texts[i]; if (t) { t.shown = true; t.setAlpha(this.a); } },
    };
    page.setAlpha(0);
    return page;
  }

  // ---------------------------------------------------------------- 1회차 엔딩 (docs/STORY.md "1회차 엔딩")
  const FORM_SHEET = () => { const f = BC.state && BC.state.prog && BC.state.prog.form; const k = 'erne_' + (f || 'long'); return BC.sheetData(k) ? k : 'erne_long'; };
  // the square in front of the palace: the funeral (1a/1b) and, in the new world, the coronation (5)
  function square(c, o) {
    c.far('K-PAL', { x: -7, y: -40, tint: o.sky });
    if (o.haze) c.haze(o.haze[0], o.haze[1]);
    for (const x of [95, 285, 475]) c.kit('K-PAL', 'balustrade', x, GROUND, { tint: o.stone });
    for (const x of [150, 330]) {
      c.kit('K-PAL', 'pilaster_relief', x, GROUND, { tint: o.stone });
      if (o.banner === 'mourn') c.kit('K-CIT', 'banner_blue', x, GROUND - 100, { oy: 0, tint: 0x3a3a4c });
      else if (o.banner) c.kit('K-PAL', 'banner_sun', x, GROUND - 104, { oy: 0 });
    }
    c.floor('K-PAL', { tint: o.floor });
  }
  const MOURN_SKY = [0x9ca4b8, 0x9ca4b8, 0x6a7086, 0x6a7086];

  BC.CINEMA.ending1 = {
    regions: ['K-PAL', 'K-CIT', 'H-CORE', 'R-CIT', 'R-PAL'],
    credits: true,
    shots: [
      // ---- 1a: the funeral. The people mourn "the hero who could not overcome the wounds of the war", sincerely.
      {
        id: 'mourn', len: 16000, in: 1800, music: 'grief', mfade: 1, mfadeIn: 3, snap: 9000,
        build(c) {
          square(c, { sky: MOURN_SKY, haze: [0x1a1c28, 0.16], stone: 0xa4a4b0, floor: 0x9a98a4, banner: 'mourn' });
          const g = c.g(); drawCoffin(g, 240, GROUND);
          c.kit('K-PAL', 'flower_urn', 204, GROUND, { tint: 0xc8c8d0 }); c.kit('K-PAL', 'flower_urn', 276, GROUND, { tint: 0xc8c8d0 });
          const back = 0x8c8c9c, front = 0xc0c0cc;
          for (const [sh, x, f] of [['npc_oldman', 34, 1], ['npc_merchant', 66, 1], ['npc_refugee', 98, 1], ['npc_baker', 382, -1], ['npc_refugee', 414, -1], ['npc_woman', 446, -1]]) c.actor(sh, 'idle', x, GROUND - 5, { face: f, tint: back, rate: 0.5 });
          c.actor('npc_guard_sword', 'attention', 186, GROUND, { face: 1, tint: 0xc4c4d0, rate: 0.4 });
          c.actor('npc_guard_sword', 'attention', 294, GROUND, { face: -1, tint: 0xc4c4d0, rate: 0.4 });
          c.actor('npc_woman', 'kneel_pray', 50, GROUND, { face: 1, tint: front });
          c.vars.child = c.actor('npc_child', 'idle', 88, GROUND, { face: 1, tint: front, rate: 0.6 });
          c.vars.mother = c.actor('npc_woman', 'idle', 112, GROUND, { face: 1, tint: front, rate: 0.5 });
          c.actor('npc_baker', 'kneel_pray', 142, GROUND, { face: 1, tint: front });
          c.actor('npc_oldman', 'kneel_pray', 340, GROUND, { face: -1, tint: front });
          c.actor('npc_merchant', 'idle', 368, GROUND, { face: -1, tint: front, rate: 0.5 });
          c.actor('npc_woman', 'kneel_pray', 398, GROUND, { face: -1, tint: front });
          c.actor('npc_refugee', 'idle', 430, GROUND, { face: -1, tint: front, rate: 0.5 });
          for (const ms of [600, 6000, 11400]) c.sfxAt(ms, 'bell_toll', { vol: 0.55 });
          c.sfxAt(5200, 'crowd_mourn', { vol: 0.45 });
          c.cap(900, '사흘 뒤', 3400);
          c.line(2400, '전령', '용사 에른, 마왕과의 싸움으로 입은 후유증을', 3100);
          c.line(5500, '전령', '끝내 이기지 못하고 잠들다.', 2700);
          c.line(8300, '시민', '돌아오셨는데... 돌아오셨었는데.', 3000);
          c.line(11100, '아이', '기사님이 이긴 거 맞죠?', 2400);
          c.at(11100, () => c.vars.child.face = 1);
          c.line(13500, '시민', '...그래. 이겼어.', 2300);
          c.at(13300, () => { c.vars.mother.face = -1; c.vars.mother.play('kneel_pray'); });
        },
        tick(c, t) {   // white petals
          if (Math.floor(t / 260) !== c.vars.pk) { c.vars.pk = Math.floor(t / 260); c.dust({ x: 20 + Math.random() * 440, y: BAR, vy: 0.012 + Math.random() * 0.01, vx: 0.004, sway: 0.006, life: 9000, col: 0xf2eee4, a: 0.8, floor: GROUND + 2 + Math.random() * 10 }); }
        },
      },
      // ---- 1b: Rowen lays a glove before the coffin: the duel he will never get
      {
        id: 'glove', len: 16000, xfade: 1600, snap: 8200,
        build(c) {
          square(c, { sky: [0x5a6078, 0x5a6078, 0x2e3242, 0x2e3242], haze: [0x0a0c16, 0.3], stone: 0x6a6a7a, floor: 0x5a5a6a, banner: 'mourn' });
          const g = c.g(); drawCoffin(g, 240, GROUND, { dark: 25 });
          c.kit('K-PAL', 'brass_lantern', 206, GROUND, { tint: 0x9a9aa8 }); c.kit('K-PAL', 'brass_lantern', 274, GROUND, { tint: 0x9a9aa8 });
          c.glow(206, GROUND - 26, { scale: 0.7, tint: 0xf6e6b0, alpha: 0.35 }); c.glow(274, GROUND - 26, { scale: 0.7, tint: 0xf6e6b0, alpha: 0.35 });
          c.actor('npc_guard_sword', 'attention', 300, GROUND, { face: -1, tint: 0x7a7a88, rate: 0.3 });
          const r = c.vars.rowen = c.actor('rowen', 'walk', 40, GROUND, { face: 1, tint: 0xc8c8d4 });
          r.walk(212, 0.7, 'idle');
          c.vars.gl = c.g();
          c.at(4300, () => r.play('kneel'));
          c.sfxAt(1500, 'bell_toll', { vol: 0.35 });
          c.line(5900, '로웬', '받아. 결투 신청이다.', 3000);
          c.line(9300, '로웬', '...망토 걸고.', 2500);
          c.line(12600, '', '관 속은 비어 있다. 아무도 열어 보지 않았다.', 3300);
        },
        tick(c, t) {
          const a = c.k(5000, 5400);
          if (a > 0 && !c.vars.glDone) { c.vars.gl.clear(); drawGlove(c.vars.gl, 230, GROUND); c.vars.gl.setAlpha(a); if (a >= 1) c.vars.glDone = true; }
        },
      },
      // ---- 1c: Iris finds a blank in the record
      {
        id: 'record', len: 14500, xfade: 1400, out: 1500, snap: 9800,
        build(c) {
          const L = c.box;
          const w = c.s.add.tileSprite(0, 0, VW, VH, 'reg_K-PAL_face').setOrigin(0, 0).setTint(0x4a4640); L.add(w);
          c.kit('K-PAL', 'gothic_window', 344, 170, { tint: 0x5a6078 });
          c.glow(344, 132, { scale: 1.4, tint: 0x8090c0, alpha: 0.18 });
          c.kit('K-PAL', 'bookshelf', 96, GROUND, { tint: 0x7a7266 });
          c.kit('K-PAL', 'bookshelf', 150, GROUND, { tint: 0x6a6258 });
          c.floor('K-PAL', { tint: 0x5a5650 });
          c.kit('K-PAL', 'armillary_desk', 226, GROUND, { tint: 0x9a9080 });
          c.vars.iris = c.actor('npc_iris', 'write', 252, GROUND, { face: -1, tint: 0xd0c8bc });
          c.glow(232, GROUND - 40, { scale: 0.9, tint: 0xf6e6b0, alpha: 0.4 });
          c.haze(0x06060c, 0.12);
          const p = c.vars.page = makePage(c, 240, 112, 244, 116, '의무 기록 · 에른', [
            { text: '성흔 과부하. 손 떨림.' },
            { text: '안정과 치료로 회복 가능. — 이리스' },
            { smear: true },
            { text: '사인: 성흔 후유증.', col: 0x283044 },
          ]);
          c.sfxAt(2500, 'page_turn', { vol: 0.8 });
          [3100, 3900, 4800, 5700].forEach((ms, i) => c.at(ms, () => p.show(i)));
          c.line(8000, '이리스', '...이 줄은 왜 비어 있지.', 3000);
          c.line(11200, '이리스', '...회복할 수 있다고 썼는데.', 2700);
        },
        tick(c) { c.vars.page.setAlpha(c.k(2500, 2900)); },
      },
      // ---- 2a: the grail chamber: the core box closes
      {
        id: 'corebox', len: 9000, in: 1400, snap: 2600,
        build(c) {
          BC.audio.loop('cinema', 'grail_hum_loop', { vol: 0.5, fadeIn: 1.5 });
          c.far('H-CORE', { y: -110, tint: 0x8890a8 });
          c.mid('H-CORE', { tint: 0x707890 });
          c.haze(0x0a0e18, 0.3);
          c.floor('H-CORE', { tint: 0x8088a0 });
          c.actor('npc_guard', 'attention', 196, GROUND, { face: 1, tint: 0x6a6e80, rate: 0.3 });
          c.actor('npc_guard', 'attention', 284, GROUND, { face: -1, tint: 0x6a6e80, rate: 0.3 });
          c.vars.col = c.rect(230, BAR, 20, 160, 0xfff6e0, 0);   // the light column (alpha set in tick)
          const g = c.g();
          g.fillStyle(0x9a9cac, 1); g.fillRect(226, GROUND - 26, 28, 26); g.fillStyle(0xb89a58, 1); g.fillRect(224, GROUND - 26, 32, 2); g.fillRect(226, GROUND - 6, 28, 1);
          g.fillStyle(0x2c2a3a, 1); g.fillRect(223, GROUND - 44, 34, 18); g.fillStyle(0xb89a58, 1); g.fillRect(223, GROUND - 44, 34, 1); g.fillRect(223, GROUND - 29, 34, 1); g.fillRect(238, GROUND - 40, 4, 8);
          c.vars.orb = c.glow(240, GROUND - 46, { scale: 0.7, tint: 0xf6eed6, alpha: 0.85 });
          c.vars.orbC = c.rect(238, GROUND - 48, 4, 4, 0xffffff, 1);
          c.vars.lid = c.rect(222, GROUND - 58, 36, 5, 0x34324a, 1);
          c.vars.lidT = c.rect(222, GROUND - 58, 36, 1, 0xb89a58, 1);
          for (const ms of [700, 2300]) c.sfxAt(ms, 'core_pulse', { vol: 0.5 });
          c.at(4900, () => { c.sfx('door_heavy', { vol: 0.8 }); c.shake(1, 160); });
        },
        tick(c, t) {
          const k = ease(c.k(3600, 4800)), y = Math.round(lerp(GROUND - 58, GROUND - 49, k));
          c.vars.lid.y = y; c.vars.lidT.y = y;
          const pulse = 0.8 + 0.2 * Math.sin(t / 220);
          const vis = 1 - c.k(4300, 4850);
          c.vars.orb.setAlpha(0.85 * pulse * vis); c.vars.orbC.setAlpha(vis);
          c.vars.col.setAlpha(0.12 * vis * pulse);
        },
      },
      // ---- 2b: the succession device: two seats facing like mirrors; Elian's voice breaks off
      {
        id: 'succession', len: 13500, xfade: 1200, snap: 6400,
        build(c) {
          c.far('H-CORE', { y: -40, tint: 0x6a7088 });
          c.mid('H-CORE', { tint: 0x5a6078, off: 90 });
          c.haze(0x080a14, 0.35);
          c.floor('H-CORE', { tint: 0x6a7088 });
          c.kit('H-CORE', 'crystal_lamp_post', 128, GROUND, { tint: 0x9a9eb0 }); c.kit('H-CORE', 'crystal_lamp_post', 352, GROUND, { tint: 0x9a9eb0 });
          const g = c.g();
          g.lineStyle(3, 0x6a5a34, 1); g.beginPath(); g.arc(240, 172, 70, Math.PI, 0, false); g.strokePath();
          g.lineStyle(1, 0xd8c070, 0.8); g.beginPath(); g.arc(240, 172, 70, Math.PI, 0, false); g.strokePath();
          drawThrone(g, 170, GROUND); drawThrone(g, 310, GROUND);
          c.vars.nodes = [0, 1, 2, 3, 4].map(i => { const a = Math.PI + Math.PI * (i + 1) / 6; return c.glow(240 + Math.cos(a) * 70, 172 + Math.sin(a) * 70, { scale: 0.35, tint: 0xf6eed6, alpha: 0 }); });
          c.vars.alder = c.actor('npc_alder', 'sit', 170, GROUND, { face: 1 });
          c.vars.elian = c.actor('npc_elian_king', 'sit', 310, GROUND, { face: -1 });
          c.vars.fg = c.g();
          [1600, 1900, 2200, 2500, 2800].forEach((ms, i) => c.at(ms, () => { c.vars['n' + i] = true; c.sfx('core_pulse', { vol: 0.3 + i * 0.08 }); }));
          c.line(3400, '엘리안', '아버지. 저는 아직 준비가', 3000, { type: 85, cut: 12, onCut: () => { c.s.flashOnce(0.45); BC.audio.stopMusic(0.08); c.sfx('dark_pulse', { vol: 0.9 }); c.shake(2, 320); c.vars.cutT = c.t; } });
        },
        tick(c, t) {
          const V = c.vars, g = V.fg; g.clear();
          V.nodes.forEach((n, i) => { const on = V['n' + i] ? 1 : 0; const fade = V.cutT ? 1 - clamp01((t - V.cutT - 3600) / 1500) : 1; n.setAlpha(on * fade * (0.55 + 0.25 * Math.sin(t / 180 + i))); });
          if (V.cutT) {   // light flows from the old king's seat to the young one's
            const k = clamp01((t - V.cutT) / 3600);
            for (let j = 0; j < 7; j++) {
              const u = ((t / 900) + j / 7) % 1, a = Math.PI + Math.PI * u;
              const x = 240 + Math.cos(a) * 70, y = 172 + Math.sin(a) * 70;
              g.fillStyle(0xfffaf0, 0.9 * (1 - k * 0.8)); g.fillRect(Math.round(x) - 1, Math.round(y) - 1, 2, 2);
            }
            const grey = Math.round(lerp(255, 120, k));
            V.alder.spr.setTint(Phaser.Display.Color.GetColor(grey, grey, Math.round(lerp(255, 128, k))));
            if (k > 0 && k < 1) { g.fillStyle(0xfffaf0, 0.25 * Math.sin(k * Math.PI)); g.fillCircle(310, GROUND - 28, 8); }
          }
        },
      },
      // ---- 2c: the new body's hand closes on the armrest: the old king's habit
      {
        id: 'grip', len: 8000, xfade: 800, out: 2000, snap: 4300,
        build(c) {
          const g = c.g();
          for (let y = 0; y < VH; y += 2) { g.fillStyle(Phaser.Display.Color.GetColor(14 + y * 0.04, 16 + y * 0.04, 26 + y * 0.06), 1); g.fillRect(0, y, VW, 2); }
          // a close-up: the young body in the seat rises, and its hand closes the way the old king's did (his 'grip',
          // seen at the sword ceremony and in the grail chamber)
          const L = c.layer(244, 247); L.setScale(3);
          const tg = c.g({ to: L }); drawThrone(tg, 0, 0);
          c.vars.e = c.actor('npc_elian_king', 'sit', 0, 0, { face: -1, to: L });
          c.vars.up = c.actor('npc_elian_king', 'idle', 0, 0, { face: -1, to: L, alpha: 0, rate: 0.5 });
          c.glow(244, 140, { scale: 2.8, tint: 0x8890c0, alpha: 0.12 });
          c.at(1900, () => { c.vars.riseT = c.t; });
          c.at(3100, () => { c.vars.up.play('grip'); c.sfx('dark_pulse', { vol: 0.25 }); });
          c.at(7400, () => BC.audio.loop('cinema', null, { fadeOut: 1.6 }));
        },
        tick(c, t) {   // he rises: a short dissolve from the seated body to the standing one
          const k = c.vars.riseT != null ? ease((t - c.vars.riseT) / 500) : 0;
          c.vars.e.spr.setAlpha(1 - k); c.vars.up.spr.setAlpha(k);
        },
      },
      // ---- 3: the reversal. The bell and the mourning song go on while the two faces of the same square slowly
      //      overlap; the abandoned face tears loose with the people still in it. Slow on purpose.
      {
        id: 'reversal', len: 50000, in: 1800, out: 3500, music: 'grief', mfade: 0.6, mfadeIn: 4, snap: [29000, 42000],
        build(c) {
          const V = c.vars;
          // the abandoned face (behind; tilts as it goes)
          const A = V.A = c.box;
          const piv = V.piv = c.layer(240, 236); piv.setDepth(c.depth - 0.005);
          const pin = c.s.add.container(-240, -236); piv.add(pin);
          A.setVisible(false);
          const to = { to: pin };
          c.far('R-CIT', { x: -8, y: -120, tint: 0xa8a6b8, to: pin });
          c.mid('R-CIT', { tint: 0x9a98aa, to: pin });
          c.haze(0x141220, 0.18, to);
          c.kit('R-CIT', 'wheat_crate', 52, GROUND, Object.assign({ tint: 0x8a8898 }, to));
          c.kit('R-CIT', 'grain_sack', 132, GROUND, Object.assign({ tint: 0x9a96a0 }, to));
          c.kit('R-CIT', 'basket', 148, GROUND, Object.assign({ tint: 0x8a8898 }, to));
          V.house = c.g(to); drawHouse(V.house, 236, GROUND);
          V.bedG = c.g(to);                        // the sleeper's bed inside the house: sinks with it, behind the floor
          V.candle = c.glow(267, GROUND - 19, Object.assign({ scale: 0.55, tint: 0xf6e6b0, alpha: 0.5 }, to));
          c.kit('R-CIT', 'broken_arch', 430, GROUND, Object.assign({ tint: 0x7a788c }, to));
          V.stairL = c.kit('K-PAL', 'wood_stair', 452, GROUND, Object.assign({ tint: 0x6a6472 }, to));
          V.stairR = c.kit('K-PAL', 'wood_stair', 452, GROUND, Object.assign({ tint: 0x6a6472 }, to));
          if (V.stairL) V.stairL.setCrop(0, 0, 40, 70);
          if (V.stairR) V.stairR.setCrop(40, 0, 40, 70);
          c.floor('R-CIT', Object.assign({ tint: 0x8a8898 }, to));
          V.crackG = c.g(to);
          V.cofG = c.g(to); drawCoffin(V.cofG, 384, GROUND, { dark: 30, bare: true });
          V.woman = c.actor('npc_woman', 'idle', 74, GROUND, { face: 1, tint: 0xb4b2c0, to: pin });
          V.guardA = c.actor('npc_guard_sword', 'attention', 356, GROUND, { face: 1, tint: 0xa8a6b4, rate: 0.25, to: pin });
          V.darkA = c.rect(0, 0, VW, VH, 0x05040a, 0, to);
          V.debrisTo = pin;
          // the new face (in front, masked to the right of the seam)
          const N = V.N = c.layer();
          const tn = { to: N };
          c.far('K-CIT', { x: -7, y: -110, to: N });
          c.mid('K-CIT', { to: N });
          c.haze(0xd8e0ea, 0.1, tn);
          c.kit('K-CIT', 'market_awnings', 92, GROUND - 46, Object.assign({}, tn));
          c.kit('K-CIT', 'bread_ovens', 240, GROUND, tn);
          c.kit('K-CIT', 'bell_tower', 432, GROUND, tn);
          c.floor('K-CIT', tn);
          const cg = c.g(tn); drawCoffin(cg, 384, GROUND);
          for (const [sh, x] of [['npc_merchant', 70], ['npc_baker', 152]]) c.actor(sh, 'idle', x, GROUND - 5, { face: 1, tint: 0xb8bcc8, rate: 0.4, to: N });
          for (const [sh, x] of [['npc_oldman', 88], ['npc_woman', 112], ['npc_baker', 136], ['npc_merchant', 224], ['npc_child', 252]]) c.actor(sh, 'idle', x, GROUND, { face: 1, rate: 0.4, to: N });
          c.actor('npc_guard_sword', 'attention', 356, GROUND, { face: 1, rate: 0.25, to: N });
          // seam, dust and the overall dark on top
          const O = V.O = c.layer();
          V.seamG = c.g({ to: O });
          V.darkO = c.rect(0, 0, VW, VH, 0x020205, 0, { to: O });
          V.maskG = c.maskG = c.s.make.graphics({}, false);
          N.setMask(V.maskG.createGeometryMask());
          V.pg = c.g({ to: O }); c.pg = V.pg;
          // timeline
          for (let ms = 700; ms < 47000; ms += 5600) c.sfxAt(ms, 'bell_toll', { vol: 0.5 });
          c.at(12000, () => V.woman.walk(112, 0.13, 'idle'));
          c.at(19600, () => { V.crackA = 1; c.sfx('ground_crack', { vol: 0.6 }); c.shake(1.5, 500); });
          c.at(20100, () => V.woman.play('cower'));
          c.line(18200, '', '밀가루를 받으러 가던 사람.', 4600);
          c.line(24400, '', '병상에서 잠든 사람.', 4600);
          c.line(30800, '', '빈 관을 지키던 사람.', 4600);
          c.at(31600, () => { c.sfx('ground_crack', { vol: 0.8 }); c.shake(2, 600); V.crackC = 1; });
          c.at(37000, () => { c.sfx('collapse_rumble', { vol: 0.85 }); c.shake(3, 1000); });
          c.at(41600, () => { c.sfx('debris_fall', { vol: 0.7 }); c.shake(2, 700); });
          c.sfxAt(44500, 'bell_toll', { vol: 0.6 });
        },
        tick(c, t, dt) {
          const V = c.vars;
          // double exposure, then the seam moves across
          V.N.setAlpha(1 - 0.3 * ease(c.k(5000, 11000)));
          const sx = -24 + clamp01((t - 11000) / 25000) * 530;
          const m = V.maskG; m.clear(); m.fillStyle(0xffffff, 1);
          const pts = [];
          for (let y = 0; y <= VH; y += 6) pts.push({ x: sx + Math.sin(y * 0.13 + t * 0.0012) * 5 + ((y * 37) % 11) - 5, y });
          const poly = pts.concat([{ x: VW + 20, y: VH }, { x: VW + 20, y: 0 }]);
          if (sx < VW + 12) { m.fillPoints(poly, true); V.N.setVisible(true); } else V.N.setVisible(false);
          const g = V.seamG; g.clear();
          if (sx > -10 && sx < VW + 12) {
            g.lineStyle(2, 0x05040a, 0.6); g.strokePoints(pts.map(p => ({ x: p.x - 1, y: p.y })), false);
            g.lineStyle(1, 0xdcd6ee, 0.55 + 0.2 * Math.sin(t / 140)); g.strokePoints(pts, false);
          }
          // the abandoned face comes apart
          const sink = ease(c.k(22000, 40000)) * 48;
          const sy = Math.round(sink);
          V.house.y = sy; V.bedG.y = sy; V.candle.y = GROUND - 19 + sy; V.candle.setAlpha(0.5 * (1 - c.k(30000, 38000)) * (0.85 + 0.15 * Math.sin(t / 130)));
          if (V.stairR) { const k = ease(c.k(31600, 36500)); V.stairR.y = GROUND + Math.round(k * 26); V.stairR.x = 452 + Math.round(k * 6); V.stairR.rotation = k * 0.12; }
          V.piv.rotation = -0.045 * ease(c.k(36000, 46000));
          V.darkA.setAlpha(0.55 * ease(c.k(36000, 46000)));
          V.darkO.setAlpha(0.3 * ease(c.k(42000, 48000)));
          const bg = V.bedG; bg.clear(); drawBed(bg, 228, GROUND - 5, (Math.sin(t / 900) + 1) / 2 > 0.6 ? 1 : 0);
          const cr = V.crackG; cr.clear(); cr.fillStyle(0x07060c, 1);
          if (V.crackA) { const k = c.k(19600, 21000); cr.fillRect(96, GROUND, Math.round(40 * k), 2); cr.fillRect(118, GROUND + 2, Math.round(14 * k), 3); }
          if (V.crackC) { const k = c.k(31600, 33000); cr.fillRect(330, GROUND, Math.round(140 * k), 2); cr.fillRect(400, GROUND + 2, Math.round(30 * k), 4); }
          // debris and dust in the revealed part
          const rate = t < 14000 ? 0 : t < 36000 ? 520 : 160;
          if (rate && Math.floor(t / rate) !== V.dk) {
            V.dk = Math.floor(t / rate);
            const x = Math.random() * Math.min(VW, Math.max(10, sx));
            if (Math.random() < 0.45) c.dust({ x, y: BAR, vy: 0.02, g: 0.0003, life: 4200, s: Math.random() < 0.4 ? 3 : 2, col: 0x4e4c5c, a: 0.95, floor: GROUND + 1 + Math.random() * 6 });   // rubble
            else c.dust({ x, y: BAR, vy: 0.03, g: 0.0002, life: 3000, s: 1 + (Math.random() < 0.3 ? 1 : 0), col: 0x8a8898, a: 0.7, floor: GROUND + 1 });
          }
          if (sink > 0 && sink < 47 && Math.floor(t / 300) !== V.hk) { V.hk = Math.floor(t / 300); c.dust({ x: 190 + Math.random() * 100, y: GROUND - 2, vy: -0.01, vx: (Math.random() - 0.5) * 0.02, life: 1600, s: 2, col: 0x6a6878, a: 0.5 }); }
        },
      },
      // ---- 4: in the kingdom's shadow the cloned grail catches what it can; Erne's body moves; the grail grows in it
      {
        // music: the holy-sword theme (title track, solo cello) turns into its low, slow form (the reversal track's
        // opening statement, as Karden's music carried it) while the body rises
        id: 'shadow', len: 32000, in: 2000, out: 3000, music: 'title', mfade: 3, mfadeIn: 3, also: ['reversal'], snap: 25000,
        build(c) {
          const V = c.vars;
          c.far('R-PAL', { x: -8, y: -130, tint: 0x9a90b8 });
          c.mid('R-PAL', { tint: 0x6a6084 });
          c.haze(0x0a0814, 0.35);
          c.floor('R-PAL', { tint: 0x5a5470 });
          c.glow(240, 102, { scale: 1.6, tint: 0x9a90c8, alpha: 0.22 });
          V.gg = c.g();
          V.erne = c.actor(FORM_SHEET(), 'collapse', 226, GROUND, { face: 1, tint: 0x6a6280 });
          V.erne.frame('collapse', 4);
          V.chest = c.glow(244, GROUND - 6, { scale: 0.1, tint: 0xa898e8, alpha: 0 });
          V.cg = c.g();
          V.dark = c.rect(0, 0, VW, VH, 0x05040a, 0);
          const F = (ms, i) => c.at(ms, () => V.erne.frame('collapse', i));
          F(8500, 3); F(8700, 4); F(11000, 3); F(11350, 4);
          F(13500, 3); F(15000, 2); F(16500, 1); F(18000, 0);
          c.at(21500, () => V.erne.play('look_up'));
          for (const ms of [14000, 16400, 18400, 20000, 21400, 22600, 23600, 24400, 25100, 25700]) c.sfxAt(ms, 'heartbeat', { vol: 0.75 });
          c.sfxAt(18000, 'dark_pulse', { vol: 0.5 });
          c.at(13000, () => BC.audio.music('reversal', { fade: 6, fadeIn: 5, offset: 19.6 }));
        },
        tick(c, t) {
          const V = c.vars;
          const ga = 1 - 0.6 * c.k(23000, 30000);
          V.gg.clear(); drawGrail(V.gg, 240, 86, 1.6, ga);
          // broken lives fall; the cracked grail catches some, the rest slip through
          if (t < 23500 && Math.floor(t / 130) !== V.mk) {
            V.mk = Math.floor(t / 130);
            const x = 150 + Math.random() * 180, hit = Math.abs(x - 240) < 19;
            const caught = hit && Math.random() < 0.6;
            c.dust({ x, y: BAR, vy: 0.016 + Math.random() * 0.006, sway: 0.004, life: 14000, s: Math.random() < 0.3 ? 2 : 1, col: 0xeceaf6, a: 0.85, floor: GROUND - 1,
              update: caught ? (p => { if (p.y >= 98 && !p.held) { p.held = true; p.vy = 0; p.sway = 0; p.life = p.t + 900; p.col = 0xffffff; p.vx = (240 - p.x) / 900; } }) : null });
          }
          // the chest: the grail shape grows
          const fr = V.erne.frameName || '';
          const pose = { 'collapse/4': [18, -8], 'collapse/3': [14, -14], 'collapse/2': [8, -20], 'collapse/1': [2, -26], 'collapse/0': [1, -30] }[fr.replace(/^.*?(collapse\/\d)$/, '$1')] || [1, -32];
          const cx = 226 + pose[0], cy = GROUND + pose[1];
          const k = ease(c.k(14000, 26000)), beat = 0.85 + 0.15 * Math.sin(t / 160);
          V.chest.setPosition(cx, cy).setScale(0.12 + 0.5 * k).setAlpha((0.15 + 0.65 * k) * beat);
          V.cg.clear(); if (k > 0.05) drawChestGrail(V.cg, cx, cy, Math.min(1, k * 1.4) * beat);
          V.erne.spr.setTint(Phaser.Display.Color.GetColor(Math.round(lerp(106, 74, k)), Math.round(lerp(98, 64, k)), Math.round(lerp(128, 96, k))));
          V.dark.setAlpha(0.25 * c.k(24000, 29000));
        },
      },
      // ---- 5: the new world: the king with Elian's face is crowned; the chronicle keeps it all as ordinary history
      {
        id: 'crown', len: 30000, in: 1500, out: 3000, music: 'ceremony', mfade: 1, mfadeIn: 2, snap: [11000, 25000],
        build(c) {
          const V = c.vars;
          square(c, { sky: null, haze: [0xe0e8f0, 0.06], stone: null, floor: null, banner: 'sun' });
          const g = c.g(); const top = drawDais(g, 240, GROUND);
          V.king = c.actor('npc_elian_king', 'idle', 240, top, { face: -1, rate: 0.6 });
          V.top = top;
          c.actor('npc_guard_sword', 'attention', 180, GROUND, { face: 1, rate: 0.4 });
          c.actor('npc_guard_sword', 'attention', 300, GROUND, { face: -1, rate: 0.4 });
          V.crowd = [];
          for (const [sh, x, f] of [['npc_oldman', 34, 1], ['npc_merchant', 66, 1], ['npc_refugee', 98, 1], ['npc_baker', 382, -1], ['npc_refugee', 414, -1], ['npc_woman', 446, -1]]) V.crowd.push(c.actor(sh, 'kneel_pray', x, GROUND - 5, { face: f, tint: 0xc8ccd8 }));
          for (const [sh, x, f] of [['npc_woman', 50, 1], ['npc_child', 88, 1], ['npc_woman', 112, 1], ['npc_baker', 142, 1], ['npc_oldman', 340, -1], ['npc_merchant', 368, -1], ['npc_woman', 398, -1], ['npc_refugee', 430, -1]]) V.crowd.push(c.actor(sh, 'kneel_pray', x, GROUND, { face: f }));
          V.cr = c.g();
          V.dark = c.rect(0, 0, VW, VH, 0x08070c, 0);
          V.page = makePage(c, 240, 118, 262, 112, '왕국 연대기', [
            { text: '선왕 알데르 붕어. 엘리안 왕 즉위.' },
            { text: '같은 해, 용사 에른 —' },
            { text: '성전에서 승리하고 귀환하였으나' },
            { text: '성흔 후유증으로 서거.' },
          ]);
          c.sfxAt(400, 'bell_big', { vol: 0.6 });
          c.at(4300, () => { c.sfx('bell_small', { vol: 0.7 }); V.spark = c.t; });
          c.at(5200, () => V.king.play('raise_hand'));
          c.line(5800, '엘리안 왕', '새벽도의 백성들이여.', 3200);
          c.line(9400, '엘리안 왕', '왕국은 누구도 버리지 않는다.', 3400);
          c.at(12800, () => { c.sfx('crowd_cheer', { vol: 0.8 }); for (const a of V.crowd) { a.play('cheer'); a.animT = Math.random() * 20; } V.king.play('idle'); });
          c.at(14200, () => V.king.play('grip'));
          c.sfxAt(16800, 'page_turn', { vol: 0.8 });
          [17800, 19400, 21000, 22600].forEach((ms, i) => c.at(ms, () => V.page.show(i)));
          c.at(26800, () => BC.audio.stopMusic(3.5));
        },
        tick(c, t) {
          const V = c.vars;
          const k = ease(c.k(2600, 4200)), cy = Math.round(lerp(BAR + 6, V.top - 53, k));
          V.cr.clear(); drawCrown(V.cr, 239, cy, 1);
          if (V.spark && t - V.spark < 700) { const a = 1 - (t - V.spark) / 700; V.cr.fillStyle(0xfff8e0, a); V.cr.fillRect(237, cy - 9, 1, 4); V.cr.fillRect(233, cy - 4, 4, 1); V.cr.fillRect(242, cy - 4, 4, 1); }
          if (t > 12800 && t < 17000 && Math.floor(t / 90) !== V.ck) {   // confetti
            V.ck = Math.floor(t / 90);
            const cols = [0xf6f0e0, 0xe6c065, 0xb8d0e8];
            c.dust({ x: Math.random() * VW, y: BAR, vy: 0.03 + Math.random() * 0.02, sway: 0.01, life: 6000, s: 2, col: cols[V.ck % 3], a: 0.9, floor: GROUND + 2 + Math.random() * 12 });
          }
          V.dark.setAlpha(0.6 * ease(c.k(16000, 17000)));
          V.page.setAlpha(ease(c.k(16600, 17200)));
        },
      },
    ],
  };

  // credits: no real person's name anywhere
  BC.CREDITS = [
    { text: '검은 성전', big: true, col: GOLD },
    { text: 'B L A C K   C R U S A D E', small: true, col: SOFT },
    { gap: 30 },
    { text: '1회차 · 에른의 성전', col: INK },
    { gap: 14 },
    { text: '프롤로그 · 왕궁의 봄', small: true, col: SOFT },
    { text: '1장 · 회색문 수복', small: true, col: SOFT },
    { text: '2장 · 성검 수여와 짧은 귀환', small: true, col: SOFT },
    { text: '3장 · 홍로성 공방', small: true, col: SOFT },
    { text: '4장 · 도종 수도원과 첫 경계', small: true, col: SOFT },
    { text: '5장 · 경면회랑의 밀매길', small: true, col: SOFT },
    { text: '6장 · 소금바람의 잔세', small: true, col: SOFT },
    { text: '7장 · 잿빛 성채', small: true, col: SOFT },
    { text: '8장 · 대칭 왕궁과 검은 왕', small: true, col: SOFT },
    { text: '9장 · 귀환과 배신', small: true, col: SOFT },
    { gap: 34 },
    { text: '엔진', small: true, col: DIM },
    { text: 'Phaser 3 — MIT License', col: INK },
    { gap: 14 },
    { text: '글꼴', small: true, col: DIM },
    { text: 'Galmuri — SIL Open Font License 1.1', col: INK },
    { gap: 14 },
    { text: '그림 · 음악 · 효과음', small: true, col: DIM },
    { text: '이 게임을 위해 자체 도구로 만들었습니다', col: INK },
    { gap: 40 },
    { text: '돌아오지 못한 이들에게', col: SOFT },
    { gap: 70 },
    { text: '플레이해 주셔서 고맙습니다', col: GOLD, last: true },
  ];

  // ---------------------------------------------------------------- chapter 9: the grail chamber (view side)
  // story_c9.js calls BC.C9V.ensure(world) every tick in c9_grail: devices from the H-CORE kit, pale beams from their
  // crystals into Erne's chest while w.c9g.lvl rises, the broken device as a stump, and the core leaving for the grail.
  const C9V = BC.C9V = {
    ensure(w) {
      const gs = BC.game;
      if (!gs || !gs.add || gs.world !== w || gs.c9v) return;
      const st = gs.c9v = { imgs: new Map(), room: w.room, dead: false };
      st.g = gs.add.graphics().setDepth(12.5).setBlendMode(ADD());
      const draw = () => C9V.draw(gs, st);
      st.off = () => {
        if (st.dead) return;
        st.dead = true;
        gs.events.off('postupdate', draw);
        for (const im of st.imgs.values()) im.destroy();
        st.g.destroy(); if (st.orb) st.orb.destroy();
        if (gs.c9v === st) gs.c9v = null;
      };
      gs.events.on('postupdate', draw);
      gs.events.once('shutdown', st.off);
    },
    draw(gs, st) {
      const w = gs.world;
      if (!w || w.room !== st.room || !w.player) { st.off(); return; }
      const gv = w.c9g || { lvl: 0, flare: 0, coreT: -1 }, g = st.g, p = w.player, tk = w.tick;
      const cx = p.b.x + p.face * 2, cy = p.b.y - (p.anim === 'collapse' ? 10 : 22);
      g.clear();
      for (const e of w.ents) {
        if (!e.c9dev) continue;
        let im = st.imgs.get(e);
        if (!im) { im = gs.add.image(e.b.x, e.b.y, 'kit_H-CORE', 'crystal_lamp_post').setOrigin(0.5, 1).setDepth(7); st.imgs.set(e, im); }
        if (e.broken) { if (!im.broke) { im.broke = true; im.setCrop(0, 30, 24, 16); im.setTint(0x5a5a68); } continue; }
        const tx = e.b.x, ty = e.b.y - 38;
        const a = gv.lvl * (0.45 + 0.2 * Math.sin(tk * 0.21 + tx)) + gv.flare * 0.35;
        if (a > 0.02) {
          g.lineStyle(3, 0xf3ead2, Math.min(1, a * 0.3)); g.lineBetween(tx, ty, cx, cy);
          g.lineStyle(1, 0xffffff, Math.min(1, a)); g.lineBetween(tx, ty, cx + Math.sin(tk * 0.5 + tx) * 1.5, cy);
        }
        g.fillStyle(0xffffff, Math.min(1, 0.2 + a)); g.fillCircle(tx, ty, 1.5 + gv.flare * 2 + gv.lvl);
      }
      if (gv.lvl > 0.02 && gv.coreT < 0) { g.fillStyle(0xf6f0dc, Math.min(1, 0.3 * gv.lvl + 0.3 * gv.flare)); g.fillCircle(cx, cy, 3 + 2 * gv.lvl + Math.sin(tk * 0.3)); }
      if (gv.coreT >= 0) {   // the holy core leaves him for the grail
        const k = Math.min(1, gv.coreT / 80), ek = ease(k), gx = 600, gy = 166;
        if (!st.orb) { st.orb = gs.add.image(cx, cy, 'glow').setBlendMode(ADD()).setDepth(12.6).setTint(0xf6eed6); st.c0 = [cx, cy]; }
        const [x0, y0] = st.c0;
        st.orb.setPosition(lerp(x0, gx, ek), lerp(y0, gy, ek) - Math.sin(ek * Math.PI) * 18).setScale(0.55 * (1 - 0.5 * ek)).setAlpha(k < 1 ? 0.95 : Math.max(0, 1 - (gv.coreT - 80) / 30));
      }
    },
  };
})(typeof window !== 'undefined' ? window : globalThis);
