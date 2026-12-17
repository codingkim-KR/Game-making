/* Game scene: runs the fixed-step world and draws it (parallax layers, baked terrain, kit props,
   sprites, effects, slash trails, camera), loads regions on demand, plays room music, and runs the
   rest / death / respawn sequences. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T, VW = BC.VW, VH = BC.VH;
  const STEP = 1000 / 60;
  const OUTC = 0x140f17;

  // procedural fallback arcs (when a sheet has no tips): [cx, cy, r, a0, a1] facing right, degrees, 0 = forward, + = down
  const ARCS = {
    a1: [2, -30, 34, -70, 45], a2: [0, -30, 34, 60, -95], a3: [2, -32, 38, -120, 60], air1: [2, -30, 32, -70, 45], air2: [0, -30, 32, 60, -95],
    up: [0, -34, 34, 40, -150], down: [0, -26, 30, -60, 110], heavy: [2, -30, 40, -125, 55], release: [4, -30, 44, -110, 40], counter: [2, -32, 40, -120, 60],
  };

  class GameScene extends Phaser.Scene {
    constructor() { super('Game'); }

    init(data) { this.startData = data || {}; }

    create() {
      this.inp = BC.input = BC.input || new BC.Input();
      this.state = BC.state = BC.state || BC.newState();
      this.world = new BC.World(this.state);
      this.acc = 0;
      this.spr = new Map();
      this.fxList = [];
      this.trails = [];
      this.shakeT = 0; this.shakeMag = 0;
      this.camX = 0; this.camY = 0; this.look = 0; this.camTarget = null;
      this.cameras.main.setRoundPixels(true);
      this.dbg = this.add.graphics().setDepth(100);
      this.fxg = this.add.graphics().setDepth(25);
      this.trg = this.add.graphics().setDepth(13);
      this.propg = this.add.graphics().setDepth(7);
      this.projg = this.add.graphics().setDepth(14);   // procedural projectiles / thrown rocks
      this.warng = this.add.graphics().setDepth(6);    // ground warnings (landing shadows, eruption lines)
      this.mechg = this.add.graphics().setDepth(7.5);  // mechanisms (lifts, levers, gates, bells) without art
      this.mechfg = this.add.graphics().setDepth(13.5); // steam plumes, wind streaks, skill projectiles
      this.ghosts = [];                                // afterimages (skills, form swap)
      this.debug = false;
      this.lights = [];
      if (!this.textures.exists('glow')) {   // soft radial light (additive) for lanterns, candles, braziers
        const c = document.createElement('canvas'); c.width = c.height = 64;
        const g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
        gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)');
        gr.addColorStop(0.6, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
        g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
        this.textures.addCanvas('glow', c);
      }
      this.input.keyboard.on('keydown-F2', () => { this.debug = !this.debug; });
      this.loading = true;
      this.seq = null;            // running rest / death sequence
      this.roomMusic = undefined;
      this.lastArea = null;
      this.stepPhase = -1;
      BC.game = this;
      // hooks the simulation calls
      const ui = () => this.scene.get('UI');
      this.world.hooks = {
        story: (id, ctx) => ui().startStory(id, ctx),
        rest: altar => this.restSeq(altar),
        dead: () => this.deathSeq(),
        save: () => BC.saveGame(this.state),
      };
      this.state.startStory = (id, ctx) => ui().startStory(id, ctx);
      this.state.saveNow = () => BC.saveGame(this.state);
      this.scene.launch('UI');
      this.scene.bringToTop('UI');
      const d = this.startData;
      this.enterRoom(d.room || this.state.room || BC.startRoom(), d.entry || null, () => {
        this.cameras.main.fadeIn(d.kneel ? 900 : 500, 0, 0, 0);
        if (d.kneel && this.world.player) this.world.player.setState('kneel', 'kneel');
        if (d.fresh) BC.saveGame(this.state);
      });
      this.events.once('shutdown', () => { BC.audio.loop('amb', null); BC.audio.loop('charge', null); });
    }

    // ---------------------------------------------------------------- rooms
    enterRoom(id, entry, cb) {
      const def = BC.ROOMS[id];
      if (!def) { console.warn('no room', id); if (cb) cb(); return; }
      this.loading = true;
      BC.ensureRegion(this, def.region, () => {
        this.world.load(id, entry);
        this.buildRoom(def.region);
        this.snapCamera();
        this.trails = []; this.fxList = [];
        this.roomAudio(def);
        this.loading = false;
        const area = def.area || null;
        if (area && area !== this.lastArea) { const u = this.scene.get('UI'); if (u && u.areaCaption) u.areaCaption(area); }
        if (area) this.lastArea = area;
        this.prefetchNeighbours(def);
        if (cb) cb();
      });
    }

    roomAudio(def) {
      if (def.music !== undefined) this.roomMusic = def.music;
      this.applyMusic(true);
      BC.audio.loop('amb', def.amb ? (def.amb.indexOf('_loop') > 0 ? def.amb : def.amb + '_loop') : null, { vol: def.ambVol || 1 });
    }
    wantMusic() {
      const w = this.world;
      return w.musicOverride !== undefined ? w.musicOverride : this.roomMusic;
    }
    applyMusic(force) {
      const want = this.wantMusic();
      if (want === undefined) return;
      const cur = BC.audio.current();
      if (!force && (want || null) === (cur || null)) return;
      if ((want || null) === (cur || null)) return;
      BC.audio.music(want || null, { fade: this.world.musicFade != null ? this.world.musicFade : 1.4 });
    }
    prefetchNeighbours(def) {
      const ids = [];
      for (const k in def.doors || {}) { const d = def.doors[k]; const r = Array.isArray(d) ? BC.ROOMS[d[0]] : null; if (r && r.music) ids.push(r.music); }
      if (def.prefetch) ids.push(...def.prefetch);
      BC.audio.prefetch(ids);
    }

    buildRoom(rid) {
      for (const o of this.roomObjs || []) o.destroy();
      for (const gh of this.ghosts || []) gh.im.destroy();
      this.ghosts = [];
      this.roomObjs = [];
      this.lights = [];
      for (const [e, s] of this.spr) s.destroy();
      this.spr.clear();
      const room = this.world.room, def = room.def;
      const meta = this.cache.json.get('reg_' + rid) || {};
      const sky = def.sky || meta.sky || [40, 44, 60];
      this.cameras.main.setBackgroundColor(Phaser.Display.Color.GetColor(sky[0], sky[1], sky[2]));
      const maxX = Math.max(1, room.pw - VW), maxY = Math.max(1, room.ph - VH);
      // far vista
      if (this.textures.exists('reg_' + rid + '_far') && def.far !== false) {
        const im = this.add.image(0, 0, 'reg_' + rid + '_far').setOrigin(0, 0).setDepth(0);
        const fw = im.width, fh = im.height;
        const fx = Math.min(0.06, (fw - VW) / maxX), fy = Math.min(0.12, Math.max(0, (fh - VH) / maxY));
        im.setScrollFactor(fx, fy);
        im.y = def.farY != null ? def.farY : -Math.max(0, fh - VH - maxY * fy) * 0.5;
        if (def.farTint) im.setTint(def.farTint);
        this.roomObjs.push(im);
      }
      // mid architecture (tiled strip)
      const midOn = def.mid !== false && meta.mid !== false;
      if (this.textures.exists('reg_' + rid + '_mid') && midOn) {
        const src = this.textures.get('reg_' + rid + '_mid').getSourceImage();
        const ts = this.add.tileSprite(0, 0, VW, src.height, 'reg_' + rid + '_mid').setOrigin(0, 0).setScrollFactor(0).setDepth(1);
        ts.fm = def.midF || 0.3;
        ts.baseY = (def.midY != null ? def.midY : VH - 18 - src.height) + maxY * ts.fm;
        if (def.midTint) ts.setTint(def.midTint);
        this.mid = ts;
        this.roomObjs.push(ts);
      } else this.mid = null;
      // interiors (tunnels, halls): the region's masonry as a dim back wall instead of a vista
      //   def.backWall: true | {tint, alpha, key}
      if (def.backWall && this.textures.exists('reg_' + rid + '_face')) {
        const bw = def.backWall === true ? {} : def.backWall;
        const ts = this.add.tileSprite(0, 0, room.pw, room.ph, bw.key || 'reg_' + rid + '_face').setOrigin(0, 0).setDepth(0.5);
        ts.setTint(bw.tint != null ? bw.tint : 0x3a4252);
        if (bw.alpha != null) ts.setAlpha(bw.alpha);
        this.roomObjs.push(ts);
      }
      // aerial haze over the far + mid layers: pushes the backdrop back so actors and floors read first.
      // room def / region meta: haze: [r, g, b, alpha] (alpha 0 = off); default = sky colour at 0.24
      const fogc = meta.fog || sky, fk = meta.dark ? 1 : 0.74;
      const hz = def.haze || meta.haze || [fogc[0] * fk, fogc[1] * fk, fogc[2] * fk, meta.dark ? 0.22 : 0.34];
      if (hz[3] > 0) {
        const r = this.add.rectangle(0, 0, VW, VH, Phaser.Display.Color.GetColor(hz[0], hz[1], hz[2]), hz[3]).setOrigin(0, 0).setScrollFactor(0).setDepth(1.5);
        this.roomObjs.push(r);
      }
      // kit props behind the terrain line / in front of the actors
      for (const pr of def.props || []) this.addProp(rid, pr);
      // terrain
      const key = 'terrain_' + room.id;
      BC.bakeTerrain(this, room, rid, key);
      const tim = this.add.image(0, 0, key).setOrigin(0, 0).setDepth(5);
      this.roomObjs.push(tim);
      this.terrainImg = tim;
      this.cameras.main.setBounds(0, 0, Math.max(room.pw, VW), Math.max(room.ph, VH));
    }
    addProp(rid, pr) {
      const kit = pr.kit ? 'kit_' + pr.kit : 'kit_' + rid;
      if (!this.textures.exists(kit) || !this.textures.get(kit).has(pr.k)) { console.warn('[props] missing', kit, pr.k); return; }
      const x = (pr.x + 0.5) * T + (pr.dx || 0), y = (pr.y + 1) * T + (pr.dy || 0);
      const layer = pr.layer || 'back';
      const depth = pr.depth != null ? pr.depth : layer === 'front' ? 20 : layer === 'far' ? 2 : 4;
      const im = this.add.image(x, y, kit, pr.k).setOrigin(0.5, 1).setDepth(depth);
      if (pr.flip) im.setFlipX(true);
      if (pr.flipY) im.setFlipY(true);   // hung upside down (chapter 8's mirrored palace)
      if (pr.alpha != null) im.setAlpha(pr.alpha);
      if (layer === 'front') im.setTint(pr.tint != null ? pr.tint : 0x8a8494);
      else if (pr.tint != null) im.setTint(pr.tint);
      if (pr.sf != null && pr.sf !== 1) {
        // horizontal parallax around the prop's own position: it sits where it was authored when the
        // camera is centred on it (screen x = im.x - scrollX * sf)
        im.setScrollFactor(pr.sf, 1);
        im.x = Math.round(VW / 2 + (x - VW / 2) * pr.sf);
      }
      this.roomObjs.push(im);
      // warm light around lamps (dark rooms by default; pr.light: false|true|{r, a, c, dy})
      const def = this.world.room.def, meta = this.cache.json.get('reg_' + rid) || {};
      const lit = pr.light != null ? pr.light : /lantern|lamp|candle|brazier|torch|candelabra/.test(pr.k) && layer !== 'far' && (meta.dark || def.dark || (def.sky && def.sky[0] + def.sky[1] + def.sky[2] < 150));
      if (lit) {
        const L = pr.light && pr.light !== true ? pr.light : {};
        const r = L.r || 60, ly = y - im.height * 0.55 + (L.dy || 0);
        const gl = this.add.image(im.x, ly, 'glow').setDepth(depth + 0.1).setBlendMode(Phaser.BlendModes.ADD)
          .setTint(L.c != null ? L.c : 0xffb468).setScale(r / 32).setAlpha(L.a != null ? L.a : 0.38);
        if (pr.sf != null && pr.sf !== 1) gl.setScrollFactor(pr.sf, 1);
        const core = this.add.image(im.x, ly, 'glow').setDepth(depth + 0.1).setBlendMode(Phaser.BlendModes.ADD)
          .setTint(0xffe0a8).setScale(r / 32 * 0.32).setAlpha(0.5);
        if (pr.sf != null && pr.sf !== 1) core.setScrollFactor(pr.sf, 1);
        this.roomObjs.push(gl, core);
        this.lights.push({ gl, core, a: gl.alpha, ph: (x * 0.37) % 6.28 });
      }
    }

    snapCamera() {
      const p = this.world.player;
      this.look = p.face * 30;
      this.camX = p.b.x - VW / 2 + this.look; this.camY = p.b.y - VH * 0.62;
      this.clampCam();
    }
    clampCam() {
      const room = this.world.room;
      const lock = this.world.lock;
      let x0 = 0, x1 = room.pw - VW;
      if (lock && lock.cam) { x0 = lock.x0; x1 = lock.x1 - VW; }
      this.camX = room.pw <= VW ? (room.pw - VW) / 2 : BC.clamp(this.camX, x0, Math.max(x0, x1));
      this.camY = room.ph <= VH ? (room.ph - VH) / 2 : BC.clamp(this.camY, 0, room.ph - VH);
    }

    // ---------------------------------------------------------------- loop
    update(time, delta) {
      this.inp.pollPad();
      const ui = this.scene.get('UI');
      if (this.loading || !this.world.room) return;
      const paused = ui && ui.paused;
      const blocked = ui && ui.blocking && ui.blocking();
      this.world.cutscene = !!(ui && ui.story && ui.story.block);
      if (!paused) {
        const turbo = BC.turbo || 1;          // test runs only (window.__BC.turbo)
        this.acc += Math.min(delta, 100) * turbo;
        let n = 0;
        while (this.acc >= STEP && n < 4 * turbo) {
          this.acc -= STEP; n++;
          const snap = blocked || this.seq || this.trans ? {} : this.inp.snap();
          if (blocked) this.inp.snap();
          if (!(ui && ui.story && ui.story.freeze)) {
            this.world.step(snap);
            this.state.playT = (this.state.playT || 0) + 1;
            this.handleEvents();
            if (this.seq && this.seq.tick) this.seq.tick();
            if (this.world.pending && !this.trans) { this.transition(); break; }
          }
        }
      } else this.acc = 0;
      this.applyMusic(false);
      this.render(paused ? 0 : delta);
    }

    transition() {
      const pd = this.world.pending;
      this.world.pending = null;
      const p = this.world.player;
      const cam = this.cameras.main;
      this.trans = true;
      cam.fadeOut(140, 0, 0, 0);
      cam.once('camerafadeoutcomplete', () => {
        const keepV = pd.edge === 'U' || pd.edge === 'B';
        const entry = pd.x != null ? { x: pd.x, y: pd.y, face: pd.face || p.face } : { door: pd.door, face: pd.edge === 'L' ? -1 : pd.edge === 'R' ? 1 : pd.face || p.face, vy: pd.vy, keepV };
        this.enterRoom(pd.room, entry, () => {
          cam.fadeIn(160, 0, 0, 0);
          this.trans = false;
        });
      });
    }

    handleEvents() {
      const evs = this.world.events;
      if (!evs.length) return;
      for (const e of evs) {
        const fn = this['ev_' + e.type];
        if (fn) fn.call(this, e);
        if (BC.sfx) BC.sfx(e);
        const ui = this.scene.get('UI');
        if (ui && ui.onEvent) ui.onEvent(e);
      }
      this.world.events.length = 0;
    }

    // ---------------------------------------------------------------- sequences
    // rest altar: kneel, flame, save, then a short fade that resets the room's enemies
    restSeq(altar) {
      const w = this.world, p = w.player;
      BC.saveGame(this.state);
      this.addFx({ kind: 'ring', x: altar.b.x, y: altar.b.y - 18, life: 26, r: 4, col: 0xf6e6b0 });
      for (let i = 0; i < 18; i++) this.addFx({ kind: 'ember', x: altar.b.x + (Math.random() - 0.5) * 8, y: altar.b.y - 18, vx: (Math.random() - 0.5) * 0.8, vy: -0.4 - Math.random() * 1.2, life: 40 + Math.random() * 30 });
      let t = 0;
      this.seq = {
        tick: () => {
          t++;
          if (t === 46) {
            const cam = this.cameras.main;
            cam.fadeOut(260, 0, 0, 0);
            cam.once('camerafadeoutcomplete', () => {
              const face = p.face, x = p.b.x, y = p.b.y;
              this.enterRoom(w.room.id, { x, y, face, keepMusic: true }, () => {
                p.setState('kneel', 'kneel'); p.ctrl = true;
                cam.fadeIn(300, 0, 0, 0);
                const u = this.scene.get('UI'); if (u && u.toast) u.toast('휴식했다 · 기록됨');
                this.seq = null;
              });
            });
          }
        },
      };
    }
    // death: muffle, fade to black, caption, respawn at the last rest (or the room entry)
    deathSeq() {
      if (this.seq && this.seq.death) return;
      const w = this.world, cam = this.cameras.main;
      BC.audio.muffle(true, 0.4);
      BC.audio.loop('charge', null);
      this.seq = { death: true };
      const u = this.scene.get('UI');
      cam.fadeOut(900, 0, 0, 0);
      cam.once('camerafadeoutcomplete', () => {
        if (u && u.deathCaption) u.deathCaption();
        this.time.delayedCall(1700, () => {
          const st = this.state;
          const rp = st.respawn || w.entry || { room: w.room.id };
          const p = w.player;
          p.restore(true);
          p.snapshot();
          this.enterRoom(rp.room, rp.x != null ? { x: rp.x, y: rp.y, face: rp.face || 1 } : null, () => {
            BC.audio.muffle(false, 0.6);
            if (st.respawn) { p.setState('kneel', 'kneel'); }
            cam.fadeIn(700, 0, 0, 0);
            this.seq = null;
            if (u && u.endDeathCaption) u.endDeathCaption();
          });
        });
      });
    }

    // ---------------------------------------------------------------- effects
    shake(mag, t) { this.shakeMag = Math.max(this.shakeMag, mag); this.shakeT = Math.max(this.shakeT, t); }
    addFx(f) { f.t = 0; this.fxList.push(f); return f; }
    ev_hit(e) {
      this.shake(e.heavy ? 3 : 1.5, e.heavy ? 10 : 6);
      const dir = e.dir || 1;
      for (let i = 0; i < (e.heavy ? 12 : 7); i++) {
        const a = (dir > 0 ? 0 : Math.PI) + (Math.random() - 0.5) * 1.5;
        const v = 1.6 + Math.random() * 2.8;
        this.addFx({ kind: 'spark', x: e.x, y: e.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 0.6, life: 10 + Math.random() * 10, col: e.mat === 'metal' || e.mat === 'armor' ? 0xfff1c0 : 0xf2f2f2 });
      }
      // impact streaks along the blow
      for (let i = 0; i < (e.heavy ? 4 : 3); i++) {
        const a = (dir > 0 ? 0 : Math.PI) + (Math.random() - 0.5) * 0.9;
        this.addFx({ kind: 'streak', x: e.x, y: e.y, a, len: 8 + Math.random() * (e.heavy ? 14 : 8), life: 6 + Math.random() * 3 });
      }
      this.addFx({ kind: 'cut', x: e.x, y: e.y, a: (dir > 0 ? -0.7 : 0.7) + (Math.random() - 0.5) * 0.5, len: e.heavy ? 26 : 18, life: 7 });
      this.addFx({ kind: 'flash', x: e.x, y: e.y, life: 6, r: e.heavy ? 14 : 9 });
    }
    ev_phit(e) {
      this.shake(3, 12);
      this.cameras.main.flash(90, 120, 20, 20, true);
      for (let i = 0; i < 8; i++) {
        const a = Math.random() * Math.PI * 2, v = 1 + Math.random() * 2;
        this.addFx({ kind: 'spark', x: e.x, y: e.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 1, life: 14, col: 0xc83a3a });
      }
    }
    ev_parry(e) {
      this.shake(2.5, 8);
      this.addFx({ kind: 'ring', x: e.x, y: e.y, life: 16, r: 4 });
      this.addFx({ kind: 'flash', x: e.x, y: e.y, life: 8, r: 20 });
      for (let i = 0; i < 14; i++) {
        const a = Math.random() * Math.PI * 2, v = 2 + Math.random() * 3;
        this.addFx({ kind: 'spark', x: e.x, y: e.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 12 + Math.random() * 8, col: 0xfff0a0 });
      }
      for (let i = 0; i < 6; i++) this.addFx({ kind: 'streak', x: e.x, y: e.y, a: i * Math.PI / 3 + Math.random() * 0.4, len: 12 + Math.random() * 8, life: 8, col: 0xfff0a0 });
    }
    ev_block(e) { this.ev_parry(Object.assign({}, e)); }
    ev_tele(e) {
      if (e.ground || e.line) { this.addFx({ kind: e.line ? 'teleline' : 'teleground', x: e.x, y: e.y, life: e.line ? 10 : 14, grade: e.grade }); return; }
      const w = e.who, f = { kind: 'tele', x: e.x, y: e.y, life: 14, grade: e.grade, who: w };
      if (w && w.b) { f.ox = e.x != null ? e.x - w.b.x : w.face * 8; f.oy = e.y != null ? e.y - w.b.y : -w.b.h * 0.85; }
      this.addFx(f);
    }
    ev_land(e) { if (e.v > 3 || e.dust) this.dust(e.x, e.y, e.v > 6 ? 8 : 4); }
    ev_jump(e) { this.dust(e.x, e.y, 3); }
    ev_walljump(e) { this.dust(e.x, e.y - 20, 4); }
    ev_dodge(e) { this.dust(e.x, e.y, 4); }
    ev_kill(e) {
      for (let i = 0; i < 16; i++) {
        const a = Math.random() * Math.PI * 2, v = 0.6 + Math.random() * 2.2;
        this.addFx({ kind: 'ash', x: e.x + (Math.random() - 0.5) * 10, y: e.y + (Math.random() - 0.5) * 14, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 1.2, life: 30 + Math.random() * 30 });
      }
    }
    ev_posture_break(e) { this.shake(4, 16); this.addFx({ kind: 'ring', x: e.x, y: e.y, life: 22, r: 6, col: 0xffd070 }); }
    ev_break(e) {
      const n = e.big ? 18 : e.erupt ? 6 : 10;
      this.shake(e.big ? 4 : 2, e.big ? 14 : 8);
      for (let i = 0; i < n; i++) this.addFx({ kind: 'chunk', x: e.x + (Math.random() - 0.5) * (e.big ? 30 : 12), y: e.y + (Math.random() - 0.5) * 12, vx: (Math.random() - 0.5) * (e.erupt ? 1.5 : 3), vy: -Math.random() * (e.erupt ? 5 : 3) - (e.erupt ? 1.5 : 0), life: 40 });
      if (e.erupt) this.dust(e.x, e.y + 6, 4);
      // a broken wall tile (world.js: tx, ty) leaves the baked terrain at once, not only on the next visit
      const tex = e.tx != null && this.world.room && this.textures.get('terrain_' + this.world.room.id);
      if (tex && tex.context) { tex.context.clearRect(e.tx * T, e.ty * T, T, T); tex.refresh(); }
    }
    ev_erupt(e) { this.shake(4, 20); this.cameras.main.flash(120, 90, 40, 20, true); }
    ev_crash(e) { this.shake(5, 18); this.dust(e.x, e.y + 40, 12); this.addFx({ kind: 'flash', x: e.x, y: e.y, life: 8, r: 22 }); }
    ev_step_big(e) { this.shake(1.2, 5); this.dust(e.x, e.y, 3); }
    ev_tap(e) { this.dust(e.x, e.y, 2); }
    ev_gate_open(e) { this.shake(1.5, 20); this.dust(e.x, e.y, 6); }
    ev_flag_plant(e) { this.dust(e.x, e.y, 8); this.addFx({ kind: 'ring', x: e.x, y: e.y - 4, life: 20, r: 3, col: 0xe6c065 }); }
    ev_shield_drop(e) { for (let i = 0; i < 6; i++) this.addFx({ kind: 'spark', x: e.x, y: e.y - 4, vx: (Math.random() - 0.5) * 3, vy: -Math.random() * 2, life: 12, col: 0xfff1c0 }); this.dust(e.x, e.y, 4); }
    ev_roar(e) { this.shake(e.big ? 3 : 2, e.big ? 30 : 16); this.addFx({ kind: 'ring', x: e.x, y: e.y, life: 26, r: 10, col: 0xd8d0c0 }); this.addFx({ kind: 'ring', x: e.x, y: e.y, life: 34, r: 4, col: 0xd8d0c0 }); }
    ev_phase(e) {
      const w = e.who; this.shake(3, 16); this.cameras.main.flash(160, 255, 236, 200, true);
      if (w && w.b) this.addFx({ kind: 'ring', x: w.b.x, y: w.b.y - w.b.h / 2, life: 24, r: 8, col: 0xffd070 });
    }
    ev_yield(e) { this.addFx({ kind: 'ring', x: e.x, y: e.y, life: 18, r: 4, col: 0xf6efdc }); }
    ev_slash(e) { this.addTrail(e.who, e.anim || e.id, 'hero', e.id); }
    ev_eslash(e) { if (e.who) this.addTrail(e.who, e.who.anim, e.grade || 'normal', e.id); }
    ev_level(e) { const p = this.world.player; this.addFx({ kind: 'ring', x: p.b.x, y: p.b.y - 24, life: 30, r: 6, col: 0xe6c065 }); }
    ev_pickup(e) { this.addFx({ kind: 'ring', x: e.x, y: e.y - 6, life: 14, r: 2, col: 0xf6e6b0 }); }
    ev_stomp(e) { this.shake(e.mag || 2.5, 10); this.dust(e.x, e.y, 6); }
    ev_shake(e) { this.shake(e.mag || 3, e.t || 12); }

    // ---------------------------------------------------------------- holy sword: skills and form swap
    ev_skill(e) {
      const p = this.world.player, sk = BC.SKILLS && BC.SKILLS[e.id];
      const col = sk && BC.LINEAGES[sk.lineage] ? BC.LINEAGES[sk.lineage].col : 0xe6c065;
      this.addFx({ kind: 'ring', x: p.b.x, y: p.b.y - 22, life: 16, r: 6, col });
      this.addFx({ kind: 'flash', x: p.b.x + p.face * 6, y: p.b.y - 26, life: 6, r: 10 });
      for (let i = 0; i < 10; i++) { const a = Math.random() * Math.PI * 2; this.addFx({ kind: 'spark', x: p.b.x, y: p.b.y - 24, vx: Math.cos(a) * 2, vy: Math.sin(a) * 2 - 0.5, life: 14, col }); }
      this.cameras.main.flash(60, 255, 236, 190, true);
    }
    ev_skill_fx(e) {
      const p = this.world.player, f = p.face, x = e.x, y = e.y;
      switch (e.kind) {
        case 'crouch': this.dust(x, y, 4); this.addFx({ kind: 'streak', x: x - f * 4, y: y - 30, a: f > 0 ? Math.PI : 0, len: 14, life: 9, col: 0xe6a04a }); break;
        case 'dash':
          this.dust(x, y, 8); this.shake(2, 8);
          for (let i = 0; i < 6; i++) this.addFx({ kind: 'streak', x: x - f * 10, y: y - 8 - i * 6, a: f > 0 ? Math.PI : 0, len: 18 + Math.random() * 12, life: 10, col: 0xf6d090 });
          break;
        case 'slam':
          this.shake(4, 16); this.dust(x - 16, y, 6); this.dust(x + 16, y, 6);
          this.addFx({ kind: 'ring', x, y: y - 6, life: 20, r: 8, col: 0xe6a04a });
          this.addFx({ kind: 'flash', x: x + f * 14, y: y - 6, life: 8, r: 18 });
          for (let i = 0; i < 14; i++) this.addFx({ kind: 'chunk', x: x + (Math.random() - 0.5) * 40, y: y - 4, vx: (Math.random() - 0.5) * 4, vy: -2 - Math.random() * 4, life: 34 });
          break;
        case 'rise':
          this.dust(x, y, 5);
          for (let i = 0; i < 5; i++) this.addFx({ kind: 'streak', x: x + (i - 2) * 5, y: y - 6, a: -Math.PI / 2, len: 16 + Math.random() * 10, life: 10, col: 0x8fc0ff });
          break;
        case 'rise_top': this.addFx({ kind: 'ring', x, y: y - 24, life: 14, r: 4, col: 0x8fc0ff }); break;
        case 'dive': for (let i = 0; i < 4; i++) this.addFx({ kind: 'streak', x, y: y - 24, a: Math.atan2(-1, -f), len: 14 + i * 4, life: 9, col: 0x8fc0ff }); break;
        case 'bounce': this.addFx({ kind: 'ring', x, y: y - 10, life: 12, r: 4, col: 0x8fc0ff }); break;
        case 'impact':
          this.dust(x, y, 10); this.addFx({ kind: 'ring', x, y: y - 4, life: 18, r: 6, col: 0x8fc0ff });
          for (let i = 0; i < 8; i++) this.addFx({ kind: 'chunk', x: x + (Math.random() - 0.5) * 24, y: y - 3, vx: (Math.random() - 0.5) * 3, vy: -1.5 - Math.random() * 3, life: 28 });
          break;
        case 'stance': this.addFx({ kind: 'ring', x, y: y - 22, life: 20, r: 14, col: 0xf2ecdc }); this.addFx({ kind: 'aura', who: p, life: 46, col: 0xf2ecdc }); break;
        case 'guard': this.addFx({ kind: 'ring', x, y: y - 22, life: 12, r: 10, col: 0xf2ecdc }); break;
        case 'counter':
          this.shake(3, 10); this.cameras.main.flash(70, 255, 250, 235, true);
          this.addFx({ kind: 'flash', x: x + f * 10, y: y - 26, life: 9, r: 22 });
          for (let i = 0; i < 8; i++) this.addFx({ kind: 'streak', x: x + f * 10, y: y - 26, a: i * Math.PI / 4, len: 16, life: 9, col: 0xffffff });
          break;
        case 'beam': this.addFx({ kind: 'flash', x: x + f * 20, y: y - 22, life: 7, r: e.power > 1 ? 18 : 12 }); break;
        case 'beam_end': case 'wave_end': this.dust(x, y + (e.kind === 'beam_end' ? 12 : 0), 4); this.addFx({ kind: 'flash', x, y, life: 5, r: 8 }); break;
      }
    }
    ev_swap(e) {
      const p = this.world.player;
      if (!p || e.who && e.who !== p) return;
      const col = e.form === 'great' ? 0xe6a04a : e.form === 'rapier' ? 0x8fc0ff : 0xf2ecdc;
      this.addFx({ kind: 'ring', x: p.b.x, y: p.b.y - 24, life: 14, r: 5, col });
      // a glint running up the blade
      for (let i = 0; i < 8; i++) this.addFx({ kind: 'spark', x: p.b.x + p.face * (8 + i * 3), y: p.b.y - 20 - i * 2, vx: p.face * 0.3, vy: -0.6 - Math.random(), life: 10 + i, col });
      this.addGhost(p, col);
      const u = this.scene.get('UI');
      if (u && u.bark && BC.WEAPONS[e.form] && this.world.game.flags.sword_granted) u.bark(p, BC.WEAPONS[e.form].name, 800);
    }
    ev_guard_break(e) {
      this.shake(3.5, 12);
      this.addFx({ kind: 'ring', x: e.x, y: e.y, life: 16, r: 6, col: 0xe6a04a });
      for (let i = 0; i < 12; i++) { const a = (e.dir > 0 ? 0 : Math.PI) + (Math.random() - 0.5) * 2; this.addFx({ kind: 'spark', x: e.x, y: e.y, vx: Math.cos(a) * 3, vy: Math.sin(a) * 3 - 1, life: 14, col: 0xfff1c0 }); }
    }
    ev_stun(e) { this.addFx({ kind: 'stars', x: e.x, y: e.y, who: e.who, life: 80 }); }
    ev_steam(e) { for (let i = 0; i < 8; i++) this.addFx({ kind: 'dust', x: e.x + (Math.random() - 0.5) * 20, y: e.y, vx: (Math.random() - 0.5) * 1.6, vy: -0.5 - Math.random(), life: 22 }); }
    ev_lift(e) { if (e.stop) this.dust(e.x, e.y, 3); }
    ev_lever(e) { this.addFx({ kind: 'ring', x: e.x, y: e.y, life: 10, r: 2, col: e.on ? 0xe6c065 : 0xd8d0c0 }); }
    ev_bell(e) { if (e.ring) { this.addFx({ kind: 'ring', x: e.x, y: e.y, life: 30, r: 10, col: 0xe6c065 }); this.addFx({ kind: 'ring', x: e.x, y: e.y, life: 40, r: 4, col: 0xe6c065 }); } }
    ev_shutter(e) { this.shake(1.5, 8); this.dust(e.x, e.y, 6); }

    // afterimage of an actor's current frame (skills, swaps)
    addGhost(e, col) {
      if (!e.sheet || !this.textures.exists(e.sheet)) return;
      const sd = BC.sheetData(e.sheet), fr = sd && BC.frameOf(e.sheet, e.anim, Math.floor(e.animT));
      if (!fr) return;
      const ax = sd.anchor[0] / sd.size[0], ay = sd.anchor[1] / sd.size[1];
      const im = this.add.image(Math.round(e.b.x), Math.round(e.b.y), e.sheet, fr).setDepth(11).setFlipX(e.face < 0)
        .setOrigin(e.face < 0 ? 1 - ax : ax, ay).setTintFill(col || 0xe6c065).setAlpha(0.42).setBlendMode(Phaser.BlendModes.ADD);
      this.ghosts.push({ im, t: 0, life: 14 });
      if (this.ghosts.length > 14) this.ghosts.shift().im.destroy();
    }
    drawGhosts(adv) {
      for (let i = this.ghosts.length - 1; i >= 0; i--) {
        const gh = this.ghosts[i];
        if (adv) gh.t++;
        if (gh.t >= gh.life) { gh.im.destroy(); this.ghosts.splice(i, 1); continue; }
        gh.im.setAlpha(0.42 * (1 - gh.t / gh.life));
      }
    }

    // ---------------------------------------------------------------- mechanisms without art (mechanisms.js)
    drawMech(e) {
      const g = this.mechg, fg = this.mechfg, t = e.animT || 0, room = this.world.room;
      const OUT = 0x140f17, IRON = 0x4a4450, IRON_L = 0x7a7480, BRASS = 0xb08a4a, BRASS_L = 0xe6c065, WOOD = 0x6a4a32, WOOD_L = 0x8e6a48;
      const x = Math.round(e.b.x), y = Math.round(e.b.y);
      switch (e.mech) {
        case 'lift': {
          const w = e.b.w, x0 = Math.round(e.m.x0), top = Math.round(e.m.top);
          if (e.chain) {   // chains up to the ceiling
            for (const cx of [x0 + 4, x0 + w - 5]) {
              let cy = top - 1, n = 0;
              while (cy > 0 && !room.solidPx(cx, cy) && n++ < 40) cy -= 8;
              g.fillStyle(OUT, 1); g.fillRect(cx - 1, cy, 3, top - cy);
              for (let yy = top - 4; yy > cy; yy -= 4) { g.fillStyle(((yy + Math.round(e.m.top)) >> 2) % 2 ? IRON_L : IRON, 1); g.fillRect(cx, yy, 1, 3); }
            }
          }
          if (e.kind === 'cage' || e.kind === 'basket') {
            const h = e.kind === 'cage' ? 44 : 14;
            g.fillStyle(OUT, 1); g.fillRect(x0 - 1, top - h, 2, h); g.fillRect(x0 + w - 1, top - h, 2, h); g.fillRect(x0, top - h, w, 2);
            g.fillStyle(e.kind === 'cage' ? IRON_L : WOOD_L, 0.9);
            for (let xx = x0 + 4; xx < x0 + w - 2; xx += 6) g.fillRect(xx, top - h + 2, 1, h - 2);
          }
          g.fillStyle(OUT, 1); g.fillRect(x0 - 1, top - 1, w + 2, 8);
          g.fillStyle(e.kind === 'cage' ? IRON : WOOD, 1); g.fillRect(x0, top, w, 6);
          g.fillStyle(e.kind === 'cage' ? IRON_L : WOOD_L, 1); g.fillRect(x0, top, w, 1);
          for (let xx = x0 + 3; xx < x0 + w - 1; xx += 8) { g.fillStyle(BRASS, 1); g.fillRect(xx, top + 2, 2, 2); }
          if (e.moving) { g.fillStyle(0xd8d0c0, 0.35); g.fillRect(x0 + ((t * 2) % w), top + 5, 3, 1); }
          break;
        }
        case 'lever': {
          if (e.kind === 'lever') {
            g.fillStyle(OUT, 1); g.fillRect(x - 6, y - 6, 12, 6);
            g.fillStyle(IRON, 1); g.fillRect(x - 5, y - 5, 10, 5);
            g.fillStyle(IRON_L, 1); g.fillRect(x - 5, y - 5, 10, 1);
            const k = Math.min(1, t / 8), want = e.on ? 0.7 : -0.7, a = e.on ? BC.lerp(-0.7, 0.7, k) : BC.lerp(0.7, -0.7, k);
            const aa = (t >= 8 ? want : a) * e.face, L = 15;
            const hx = x + Math.sin(aa) * L, hy = y - 4 - Math.cos(aa) * L;
            g.lineStyle(3, OUT, 1); g.lineBetween(x, y - 4, hx, hy);
            g.lineStyle(1, IRON_L, 1); g.lineBetween(x, y - 4, hx, hy);
            g.fillStyle(OUT, 1); g.fillCircle(hx, hy, 3);
            g.fillStyle(e.on ? BRASS_L : IRON_L, 1); g.fillCircle(hx, hy, 2);
          } else {
            const r = 7, cy = y - 10, spin = (e.on ? 1 : -1) * Math.min(t, 24) * 0.12;
            g.fillStyle(OUT, 1); g.fillRect(x - 2, cy, 4, y - cy);
            g.fillStyle(IRON, 1); g.fillRect(x - 1, cy, 2, y - cy);
            g.lineStyle(3, OUT, 1); g.strokeCircle(x, cy, r);
            g.lineStyle(1, e.kind === 'valve' ? 0x5f9a86 : BRASS, 1); g.strokeCircle(x, cy, r);
            for (let i = 0; i < 4; i++) { const a = spin + i * Math.PI / 2; g.lineStyle(1, IRON_L, 1); g.lineBetween(x, cy, x + Math.cos(a) * r, cy + Math.sin(a) * r); }
            g.fillStyle(e.on ? BRASS_L : IRON_L, 1); g.fillRect(x - 1, cy - 1, 2, 2);
          }
          break;
        }
        case 'shutter': {
          const w = e.b.w, h = e.b.h, x0 = Math.round(e.b.x - w / 2), top = y - h, bottom = Math.round(y - e.open * (h - 6));
          if (bottom - top < 2) break;
          g.fillStyle(OUT, 1); g.fillRect(x0 - 1, top, w + 2, 3);
          for (let xx = x0 + 2; xx < x0 + w - 1; xx += 4) {
            g.fillStyle(OUT, 1); g.fillRect(xx - 1, top, 3, bottom - top);
            g.fillStyle(IRON_L, 1); g.fillRect(xx, top, 1, bottom - top);
            g.fillStyle(OUT, 1); g.fillTriangle(xx - 1, bottom, xx + 2, bottom, xx + 0.5, bottom + 3);
          }
          for (let yy = bottom - 10; yy > top + 2; yy -= 14) { g.fillStyle(OUT, 1); g.fillRect(x0, yy - 1, w, 3); g.fillStyle(IRON, 1); g.fillRect(x0, yy, w, 1); }
          break;
        }
        case 'steam': {
          const w = e.b.w, h = e.b.h, x0 = Math.round(x - w / 2);
          g.fillStyle(OUT, 1); g.fillRect(x0, y - 3, w, 3);
          g.fillStyle(IRON, 1); for (let xx = x0 + 1; xx < x0 + w - 1; xx += 3) g.fillRect(xx, y - 2, 2, 1);
          if (e.phase === 'warn') {
            const a = 0.45 + 0.35 * Math.sin(t * 0.5);
            g.fillStyle(0xff4a3a, a * 0.85); g.fillRect(x0, y - 4, w, 1);
            g.fillStyle(0xff4a3a, a * 0.35); g.fillRect(x0, y - 6, w, 2);
            for (let xx = x0 + ((t >> 2) % 6); xx < x0 + w; xx += 6) { g.fillStyle(0xffd0a0, a * 0.7); g.fillRect(xx, y - 5, 2, 1); }
            for (let i = 0; i < 3; i++) { const py = y - 6 - ((t * 0.8 + i * 9) % 18); fg.fillStyle(0xe8e4dc, 0.25); fg.fillCircle(x0 + w * (0.25 + 0.25 * i), py, 2); }
          }
          if (e.power > 0.02) {
            const H = h * Math.min(1, e.power * 1.4), n = Math.round(w / 3) + 6;
            for (let i = 0; i < n; i++) {
              const ph = ((t * 2.6 + i * 37) % H) / H, py = y - 4 - ph * H;
              const px = x + Math.sin(i * 1.7 + t * 0.09) * (w / 2 - 3) * (0.35 + ph * 0.8);
              const r = 3 + ph * 8;
              fg.fillStyle(ph < 0.2 ? 0xffffff : 0xdcd8d0, 0.42 * (1 - ph) * e.power); fg.fillCircle(px, py, r);
            }
          }
          break;
        }
        case 'bell': {
          const big = e.big, bw = big ? 26 : 12, bh = big ? 26 : 14, pivotY = y - e.b.h, a = e.swing;
          // yoke
          g.fillStyle(OUT, 1); g.fillRect(x - bw / 2 - 6, pivotY - 5, bw + 12, 5);
          g.fillStyle(WOOD, 1); g.fillRect(x - bw / 2 - 5, pivotY - 4, bw + 10, 3);
          const R = (px, py) => ({ x: x + px * Math.cos(a) - py * Math.sin(a), y: pivotY + px * Math.sin(a) + py * Math.cos(a) });
          const body = [R(-bw * 0.28, 2), R(bw * 0.28, 2), R(bw * 0.4, bh * 0.6), R(bw * 0.5, bh), R(-bw * 0.5, bh), R(-bw * 0.4, bh * 0.6)];
          g.fillStyle(OUT, 1); g.fillPoints(body.map(q => ({ x: q.x + (q.x > x ? 1 : -1), y: q.y + 1 })), true);
          g.fillStyle(0x8a6a2e, 1); g.fillPoints(body, true);
          const hl = [R(-bw * 0.22, 3), R(-bw * 0.1, 3), R(-bw * 0.18, bh * 0.9), R(-bw * 0.36, bh * 0.9)];
          g.fillStyle(0xc8a058, 1); g.fillPoints(hl, true);
          const rim = R(0, bh); g.fillStyle(BRASS_L, 1); g.fillRect(Math.round(rim.x - bw / 2), Math.round(rim.y) - 1, bw, 1);
          const cl = R(Math.sin(a * 2) * 2, bh + 2); g.fillStyle(OUT, 1); g.fillCircle(cl.x, cl.y, big ? 3 : 2);
          if (e.cd > (big ? 60 : 70)) { fg.lineStyle(1, BRASS_L, (e.cd - 60) / 40); fg.strokeCircle(x, pivotY + bh / 2, bw * 0.8 + (90 - e.cd) * 1.5); }
          break;
        }
        case 'wind': {
          if (e.power <= 0.02) break;
          const w = e.b.w, h = e.b.h, x0 = x - w / 2;
          g.fillStyle(OUT, 1); g.fillRect(Math.round(x0), y - 3, w, 3);
          g.fillStyle(IRON_L, 1); for (let xx = Math.round(x0) + 1; xx < x0 + w - 1; xx += 3) g.fillRect(xx, y - 2, 1, 1);
          for (let i = 0; i < 10; i++) {
            if (e.dir === 'up') {
              const ph = ((t * 3 + i * 53) % h) / h, px = x0 + ((i * 37) % w), py = y - ph * h;
              fg.fillStyle(0xe8f0ff, 0.28 * (1 - ph) * e.power); fg.fillRect(Math.round(px), Math.round(py), 1, 6 + Math.round(ph * 6));
            } else {
              const d = e.dir === 'left' ? -1 : 1, ph = ((t * 3 + i * 53) % w) / w, py = y - ((i * 29) % h), px = d > 0 ? x0 + ph * w : x0 + w - ph * w;
              fg.fillStyle(0xe8f0ff, 0.28 * (1 - ph) * e.power); fg.fillRect(Math.round(px), Math.round(py), 8, 1);
            }
          }
          break;
        }
        case 'portal': break;   // doorways are drawn by the room's props
      }
    }
    // the knight's skill projectiles: sword beam (crescent) and floor shock wave
    drawPProj(e) {
      const g = this.mechfg, x = e.b.x, f = e.face, t = e.t || 0;
      if (e.kind === 'beam') {
        const y = e.b.y - 14, big = e.power > 1.5, R = big ? 16 : 12;
        for (let k = 3; k >= 0; k--) {   // trailing afterimages
          const ox = x - f * k * 7, a = k === 0 ? 1 : 0.3 - k * 0.06;
          const pts = [];
          for (let i = 0; i <= 8; i++) { const an = (-70 + 140 * i / 8) * Math.PI / 180; pts.push({ x: ox + f * Math.cos(an) * R, y: y + Math.sin(an) * R * 1.3 }); }
          for (let i = 8; i >= 0; i--) { const an = (-60 + 120 * i / 8) * Math.PI / 180; pts.push({ x: ox + f * (Math.cos(an) * R * 0.55 - 3), y: y + Math.sin(an) * R * 1.1 }); }
          g.fillStyle(k === 0 ? 0xf6efdc : 0xe6c065, a); g.fillPoints(pts, true);
        }
        g.fillStyle(0xffffff, 0.9); g.fillRect(Math.round(x + f * R * 0.7) - 1, Math.round(y - R * 0.5), 2, Math.round(R));
        if (t % 3 === 0) this.addFx({ kind: 'spark', x: x - f * 6, y: y + (Math.random() - 0.5) * R * 2, vx: -f * 0.5, vy: 0, life: 10, col: 0xe6c065 });
      } else {
        const y = e.b.y;
        for (let i = 0; i < 4; i++) {
          const ox = x - f * i * 5, hh = (18 - i * 4) * (0.7 + 0.3 * Math.sin(t * 0.8 + i));
          g.fillStyle(OUTC, 1); g.fillTriangle(ox - 4, y, ox + 4, y, ox + f * 1, y - hh - 1);
          g.fillStyle(i === 0 ? 0xf6d090 : 0xe6a04a, 1 - i * 0.2); g.fillTriangle(ox - 3, y, ox + 3, y, ox + f * 1, y - hh);
        }
        if (t % 2 === 0) this.addFx({ kind: 'chunk', x: x + (Math.random() - 0.5) * 8, y: y - 2, vx: (Math.random() - 0.5) * 2, vy: -1 - Math.random() * 2, life: 18 });
      }
    }
    dust(x, y, n) {
      for (let i = 0; i < n; i++) this.addFx({ kind: 'dust', x: x + (Math.random() - 0.5) * 10, y: y - 2, vx: (Math.random() - 0.5) * 1.2, vy: -Math.random() * 0.6, life: 18 + Math.random() * 10 });
    }

    // slash trail: a ribbon along the blade tip over the attack's active frames
    addTrail(who, anim, grade, moveId) {
      if (!who || !who.sheet) return;
      const sd = BC.sheetData(who.sheet);
      const an = sd && sd.anims[anim];
      let pts = null;
      if (an && an.tips && an.hit) {
        const i0 = Math.max(0, an.hit[0] - 1), i1 = Math.min(an.tips.length - 1, an.hit[1]);
        const raw = [];
        for (let i = i0; i <= i1; i++) if (an.tips[i]) raw.push(an.tips[i]);
        if (raw.length >= 2) pts = smoothTips(raw);
      }
      if (!pts) {
        const arc = who === this.world.player ? ARCS[moveId] || ARCS[anim] : null;
        if (!arc) return;
        pts = [];
        const [cx, cy, r, a0, a1] = arc;
        for (let k = 0; k <= 12; k++) {
          const a = (a0 + (a1 - a0) * k / 12) * Math.PI / 180;
          pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r, cx + Math.cos(a) * r * 0.55, cy + Math.sin(a) * r * 0.55]);
        }
      }
      const hero = grade === 'hero';
      this.trails.push({ who, face: who.face, pts, t: 0, life: hero ? 11 : 13, reveal: hero ? 3 : 4, fill: hero ? 0xf6efdc : 0xdad6e2, edge: hero ? 0xe6c065 : grade === 'unblockable' ? 0xe0402f : grade === 'heavy' ? 0xf09a3a : 0xf2f2f2, ox: who.b.x, oy: who.b.y });
    }
    drawTrails() {
      const g = this.trg; g.clear();
      const keep = [];
      for (const tr of this.trails) {
        tr.t++;
        if (tr.t > tr.life) continue;
        keep.push(tr);
        const who = tr.who, f = tr.face;
        const bx = who && !who.dead ? who.b.x : tr.ox, by = who && !who.dead ? who.b.y : tr.oy;
        const n = tr.pts.length;
        const shown = Math.min(n, Math.ceil(n * Math.min(1, tr.t / tr.reveal)));
        const fade = tr.t <= tr.reveal ? 1 : 1 - (tr.t - tr.reveal) / (tr.life - tr.reveal);
        // tail fades first: start index moves forward as it fades
        const s0 = Math.floor((1 - fade) * (shown - 1));
        for (let i = Math.max(1, s0 + 1); i < shown; i++) {
          const p0 = tr.pts[i - 1], p1 = tr.pts[i];
          const a = fade * (0.25 + 0.6 * i / n);
          const X = v => bx + f * v;
          g.fillStyle(tr.fill, a);
          g.fillTriangle(X(p0[0]), by + p0[1], X(p1[0]), by + p1[1], X(p1[2]), by + p1[3]);
          g.fillTriangle(X(p0[0]), by + p0[1], X(p1[2]), by + p1[3], X(p0[2]), by + p0[3]);
          g.lineStyle(1, tr.edge, Math.min(1, a + 0.25));
          g.lineBetween(X(p0[0]), by + p0[1], X(p1[0]), by + p1[1]);
        }
      }
      this.trails = keep;
    }

    // ---------------------------------------------------------------- render
    render(delta) {
      const w = this.world, p = w.player, room = w.room;
      const b = p.b;
      if (this.camTarget) {
        const ct = this.camTarget;
        const tx = ct.x - VW / 2, ty = ct.y != null ? ct.y - VH * 0.6 : this.camY;
        const k = ct.k || 0.06;
        this.camX += (tx - this.camX) * k; this.camY += (ty - this.camY) * k;
      } else {
        const lookT = p.face * 34;
        this.look += (lookT - this.look) * 0.04;
        const tx = b.x - VW / 2 + this.look;
        const ty = b.y - VH * 0.6;
        this.camX += (tx - this.camX) * 0.16;
        const fy = b.vy > 4 ? 0.22 : b.ground ? 0.1 : 0.06;
        this.camY += (ty - this.camY) * fy;
      }
      this.clampCam();
      let sx = 0, sy = 0;
      if (this.shakeT > 0 && delta > 0) { this.shakeT--; sx = (Math.random() - 0.5) * 2 * this.shakeMag; sy = (Math.random() - 0.5) * 2 * this.shakeMag; this.shakeMag *= 0.88; }
      const cam = this.cameras.main;
      cam.scrollX = Math.round(this.camX + sx); cam.scrollY = Math.round(this.camY + sy);
      if (this.mid) {
        this.mid.tilePositionX = Math.round(cam.scrollX * this.mid.fm);
        this.mid.y = Math.round(this.mid.baseY - cam.scrollY * this.mid.fm);
      }
      // lamp flicker
      if (this.lights.length) {
        const tt = this.time.now * 0.001;
        for (const L of this.lights) {
          const f = 1 + 0.07 * Math.sin(tt * 7.1 + L.ph) + 0.05 * Math.sin(tt * 12.7 + L.ph * 2.3);
          L.gl.setAlpha(L.a * f); L.core.setAlpha(0.5 * f);
        }
      }
      // footsteps from the run cycle
      if (p.anim === 'run' && b.ground && p.state === 'move') {
        const ph = Math.floor(p.animT / 16) % 2;
        if (ph !== this.stepPhase) { this.stepPhase = ph; BC.sfx && BC.sfx({ type: 'step', x: b.x, y: b.y }); }
      } else this.stepPhase = -1;
      // sprites
      const seen = new Set();
      this.propg.clear(); this.projg.clear(); this.warng.clear(); this.mechg.clear(); this.mechfg.clear();
      if (delta > 0 && (p.state === 'skill' || p.swapT > 8) && (w.tick % 3 === 0)) this.addGhost(p, p.state === 'skill' && p.skill ? (BC.LINEAGES && BC.LINEAGES[p.skill.lineage] ? BC.LINEAGES[p.skill.lineage].col : 0xe6c065) : 0xf6efdc);
      this.drawGhosts(delta > 0);
      this.drawEnt(p, seen, 12);
      for (const e of w.ents) if (!e.dead || e.state === 'dead') this.drawEnt(e, seen, e.enemy ? 10 : e.npc ? 8 : e.depth || 9);
      for (const [e, s] of this.spr) if (!seen.has(e)) { s.destroy(); this.spr.delete(e); }
      this.drawTrails();
      this.drawFx(delta > 0);
      this.drawDebug();
    }

    drawEnt(e, seen, depth) {
      if (e.trigger || (e.dead && e.remove) || e.hidden) return;
      const sd = e.sheet && BC.sheetData(e.sheet);
      const art = !!(sd && this.textures.exists(e.sheet));
      if (e.warn) { this.drawWarn(e); return; }
      if (!art) {
        if (e.mech) { this.drawMech(e); return; }
        if (e.pproj) { this.drawPProj(e); return; }
        if (e.rest || e.pickup) { this.drawProcProp(e); return; }
        if (e.proj || e.rock) { this.drawProcProj(e); return; }
        if (e.deco || e.gate) return;   // decoration without art: draw nothing rather than a box
      }
      seen.add(e);
      let s = this.spr.get(e);
      if (!s) {
        if (sd && this.textures.exists(e.sheet)) {
          s = this.add.sprite(0, 0, e.sheet).setDepth(depth);
          s.sd = sd;
        } else {
          s = this.add.rectangle(0, 0, e.b.w, e.b.h, e.enemy ? 0xa04040 : e.npc ? 0x40a060 : e.proj ? 0xff6040 : 0x6080c0).setOrigin(0.5, 1).setDepth(depth);
        }
        this.spr.set(e, s);
      }
      if (s.sd) {
        if (e.sheet !== s.texture.key && this.textures.exists(e.sheet)) { s.setTexture(e.sheet); s.sd = BC.sheetData(e.sheet); }
        const fr = BC.frameOf(e.sheet, e.anim, Math.floor(e.animT));
        if (fr) s.setFrame(fr);
        const ax = s.sd.anchor[0] / s.sd.size[0], ay = s.sd.anchor[1] / s.sd.size[1];
        s.setFlipX(e.face < 0);
        s.setOrigin(e.face < 0 ? 1 - ax : ax, ay);
      }
      s.x = Math.round(e.b.x); s.y = Math.round(e.b.y);
      if (e.alpha != null && e !== this.world.player) s.setAlpha(e.alpha);
      // flashes: hit (white), invulnerability blink, telegraph glow
      if (e.flash > 0 && s.setTintFill) s.setTintFill(0xffffff);
      else if (e.tele > 0 && s.setTint) s.setTint(e.teleGrade === 'unblockable' ? 0xff6060 : e.teleGrade === 'heavy' ? 0xffb060 : 0xffffff);
      else if (e.tint != null && s.setTint) s.setTint(e.tint);
      else if (s.clearTint) s.clearTint();
      if (e === this.world.player) s.setAlpha(e.inv > 0 && e.state !== 'dead' && e.state !== 'kneel' ? (Math.floor(e.inv / 3) % 2 ? 0.45 : 1) : 1);
    }

    // hazard warnings from the content side ({warn, mark: 'shadow'|'line'|'zone', alpha pulses})
    drawWarn(e) {
      const g = this.warng, x = Math.round(e.b.x), y = Math.round(e.b.y), a = e.alpha != null ? e.alpha : 0.6;
      const red = 0xff4a3a, hot = 0xffd0a0;
      if (e.mark === 'line') {
        g.fillStyle(e.white ? 0xffffff : red, Math.min(1, a * 1.2)); g.fillRect(x, y - e.b.h, 1, e.b.h);
        g.fillStyle(red, a * 0.5); g.fillRect(x - 1, y - e.b.h, 3, e.b.h);
        g.fillStyle(hot, a); g.fillRect(x - 4, y - 1, 9, 1);
      } else if (e.mark === 'zone') {
        const w = e.b.w;
        g.fillStyle(red, a * 0.85); g.fillRect(Math.round(x - w / 2), y - 1, w, 1);
        g.fillStyle(red, a * 0.35); g.fillRect(Math.round(x - w / 2), y - 3, w, 2);
        for (let xx = Math.round(x - w / 2) + ((this.world.tick >> 2) % 8); xx < x + w / 2; xx += 8) { g.fillStyle(hot, a * 0.6); g.fillRect(xx, y - 2, 2, 1); }
      } else {
        // landing shadow: dark ellipse with a red rim that tightens as it lands
        const w = e.b.w * (0.6 + 0.4 * Math.min(1, (e.t || 0) / Math.max(1, e.life || 30)));
        g.fillStyle(0x0a0608, 0.35 + a * 0.3); g.fillEllipse(x, y - 1, w, 5);
        g.lineStyle(1, red, a); g.strokeEllipse(x, y - 1, w + 2, 6);
      }
    }
    // projectiles and thrown chunks without an fx sheet
    drawProcProj(e) {
      const g = this.projg, x = e.b.x, y = e.b.y - (e.rock ? 6 : 4);
      const vx = e.vx || 0, vy = e.vy || 0, sp = Math.hypot(vx, vy) || 1;
      const ux = vx / sp, uy = vy / sp;
      const k = e.kind || (e.rock ? 'debris' : 'bolt');
      if (k === 'magic') {
        const t = e.animT || 0, r = 3 + Math.sin(t * 0.5);
        g.fillStyle(0x8fa6ff, 0.25); g.fillCircle(x, y, r + 4);
        g.fillStyle(0xbcd0ff, 0.6); g.fillCircle(x, y, r + 1);
        g.fillStyle(0xffffff, 1); g.fillCircle(x, y, Math.max(1, r - 1));
        for (let i = 1; i <= 4; i++) { g.fillStyle(0x8fa6ff, 0.5 - i * 0.1); g.fillRect(Math.round(x - ux * i * 4), Math.round(y - uy * i * 4), 2, 2); }
      } else if (k === 'debris' || e.rock) {
        const t = (e.animT || e.t || 0) * 0.25, c = Math.cos(t), s2 = Math.sin(t);
        const pts = [[-6, -4], [5, -6], [7, 3], [-2, 6], [-7, 2]].map(([px, py]) => ({ x: x + px * c - py * s2, y: y + px * s2 + py * c }));
        g.fillStyle(0x1a1418, 1); g.fillPoints(pts.map(q => ({ x: q.x + (q.x > x ? 1 : -1), y: q.y + (q.y > y ? 1 : -1) })), true);
        g.fillStyle(0x6e6458, 1); g.fillPoints(pts, true);
        g.fillStyle(0x9a8e7c, 1); g.fillRect(Math.round(pts[1].x) - 1, Math.round(pts[1].y), 3, 2);
        if (e.landed == null || e.landed < 0) { g.fillStyle(0xd8d0c0, 0.4); g.fillRect(Math.round(x - ux * 9), Math.round(y - uy * 9), 2, 2); }
      } else {
        // bolt / arrow: dark shaft with a pale head and fletching, along the velocity
        const L = k === 'arrow' ? 13 : 11;
        const hx = x + ux * L / 2, hy = y + uy * L / 2, tx = x - ux * L / 2, ty = y - uy * L / 2;
        g.lineStyle(1, 0xf2f2f2, 0.25); g.lineBetween(tx - ux * 10, ty - uy * 10, tx, ty);   // motion streak
        g.lineStyle(3, 0x140f17, 0.9); g.lineBetween(tx, ty, hx, hy);
        g.lineStyle(1, e.reflected ? 0xe6c065 : 0x8a6a48, 1); g.lineBetween(tx, ty, hx, hy);
        g.fillStyle(0xdcdce4, 1); g.fillRect(Math.round(hx) - 1, Math.round(hy) - 1, 2, 2);
        g.fillStyle(0xc8c0b0, 1); g.fillRect(Math.round(tx) - 1, Math.round(ty) - 1, 2, 1);
        if (e.reflected) { g.fillStyle(0xfff0a0, 0.5); g.fillCircle(x, y, 4); }
      }
    }
    // rest altars and pickups without art: small procedural pixel props
    drawProcProp(e) {
      const g = this.propg, x = Math.round(e.b.x), y = Math.round(e.b.y), t = e.animT || 0;
      if (e.rest) {
        // stone altar with a sword-flame brazier
        g.fillStyle(0x140f17, 1); g.fillRect(x - 9, y - 15, 18, 15);
        g.fillStyle(0x6c6670, 1); g.fillRect(x - 8, y - 14, 16, 14);
        g.fillStyle(0x8e8892, 1); g.fillRect(x - 8, y - 14, 16, 2);
        g.fillStyle(0x4a4450, 1); g.fillRect(x - 6, y - 11, 12, 9);
        g.fillStyle(0x140f17, 1); g.fillRect(x - 11, y - 19, 22, 5);
        g.fillStyle(0x9b8a5a, 1); g.fillRect(x - 10, y - 18, 20, 3);
        g.fillStyle(0xe6c065, 1); g.fillRect(x - 10, y - 18, 20, 1);
        // the planted sword
        g.fillStyle(0x140f17, 1); g.fillRect(x - 1, y - 34, 3, 16);
        g.fillStyle(0xcdd2d8, 1); g.fillRect(x, y - 33, 1, 14);
        g.fillStyle(0xe6c065, 1); g.fillRect(x - 3, y - 26, 7, 1);
        if (e.lit) {
          const fl = Math.sin(t * 0.3) + Math.sin(t * 0.71);
          const h = 7 + Math.round(fl);
          g.fillStyle(0xe6c065, 0.25 + 0.1 * Math.sin(t * 0.2)); g.fillCircle(x, y - 24, 12);
          g.fillStyle(0xf6e6b0, 0.95); g.fillRect(x - 2, y - 19 - h, 5, h);
          g.fillStyle(0xffffff, 1); g.fillRect(x - 1, y - 18 - h + 2, 3, h - 3);
          if (t % 9 === 0) this.addFx({ kind: 'ember', x: x + (Math.random() - 0.5) * 4, y: y - 22, vx: (Math.random() - 0.5) * 0.3, vy: -0.4 - Math.random() * 0.5, life: 30 + Math.random() * 20 });
        } else {
          g.fillStyle(0x5a5450, 1); g.fillRect(x - 2, y - 20, 5, 2);
        }
        return;
      }
      // pickups bob and glint
      const by = y - 6 + Math.round(Math.sin(t * 0.08) * 2);
      const glow = 0.25 + 0.15 * Math.sin(t * 0.15);
      const col = e.item === 'coin' ? 0xe6c065 : e.item === 'life' ? 0xf6efdc : e.item === 'flask' ? 0xd8b860 : e.item === 'shard' ? 0xbcd6ff : 0xe8dcc0;
      g.fillStyle(col, glow); g.fillCircle(x, by, 7);
      g.fillStyle(0x140f17, 1); g.fillRect(x - 3, by - 4, 7, 9);
      g.fillStyle(col, 1); g.fillRect(x - 2, by - 3, 5, 7);
      g.fillStyle(0xffffff, 1); g.fillRect(x - 1, by - 2, 1, 2);
      if (t % 40 < 4) { g.fillStyle(0xffffff, 1); g.fillRect(x + 2, by - 6, 1, 3); g.fillRect(x + 1, by - 5, 3, 1); }
    }

    drawFx(adv) {
      const g = this.fxg; g.clear();
      const keep = [];
      for (const f of this.fxList) {
        if (adv) f.t++;
        if (f.t > f.life) continue;
        keep.push(f);
        const k = 1 - f.t / f.life;
        const mv = adv ? 1 : 0;
        switch (f.kind) {
          case 'spark':
            f.x += f.vx * mv; f.y += f.vy * mv; if (mv) { f.vy += 0.15; f.vx *= 0.94; }
            g.fillStyle(f.col || 0xffffff, 1); g.fillRect(Math.round(f.x), Math.round(f.y), k > 0.5 ? 2 : 1, k > 0.5 ? 2 : 1);
            break;
          case 'streak': {
            const d0 = 4 + (1 - k) * 10, d1 = d0 + f.len * k;
            g.lineStyle(1, f.col || 0xffffff, Math.min(1, k * 1.4));
            g.lineBetween(f.x + Math.cos(f.a) * d0, f.y + Math.sin(f.a) * d0, f.x + Math.cos(f.a) * d1, f.y + Math.sin(f.a) * d1);
            break;
          }
          case 'cut': {
            const L = f.len * (0.5 + 0.5 * Math.min(1, f.t / 2));
            const dx = Math.cos(f.a) * L / 2, dy = Math.sin(f.a) * L / 2;
            g.lineStyle(2, 0xffffff, k); g.lineBetween(f.x - dx, f.y - dy, f.x + dx, f.y + dy);
            g.lineStyle(1, 0xfff1c0, k * 0.8); g.lineBetween(f.x - dx * 1.2, f.y - dy * 1.2 + 1, f.x + dx * 1.2, f.y + dy * 1.2 + 1);
            break;
          }
          case 'flash':
            g.fillStyle(0xffffff, k); g.fillCircle(f.x, f.y, f.r * (0.6 + 0.4 * k));
            break;
          case 'ring':
            g.lineStyle(2, f.col || 0xfff0b0, k); g.strokeCircle(f.x, f.y, f.r + f.t * 2.2);
            break;
          case 'dust':
            f.x += f.vx * mv; f.y += f.vy * mv; if (mv) f.vx *= 0.95;
            g.fillStyle(0xd8d0c0, 0.55 * k); g.fillRect(Math.round(f.x), Math.round(f.y), 2, 2);
            break;
          case 'ash':
            f.x += f.vx * mv; f.y += f.vy * mv; if (mv) { f.vy -= 0.02; f.vx *= 0.96; f.vy *= 0.97; }
            g.fillStyle(k > 0.6 ? 0x2a2026 : 0x5a4a52, k); g.fillRect(Math.round(f.x), Math.round(f.y), 2, 2);
            break;
          case 'ember':
            f.x += f.vx * mv; f.y += f.vy * mv; if (mv) f.vx += (Math.random() - 0.5) * 0.05;
            g.fillStyle(k > 0.5 ? 0xf6e6b0 : 0xe6c065, k); g.fillRect(Math.round(f.x), Math.round(f.y), 1, 1);
            break;
          case 'chunk':
            f.x += f.vx * mv; f.y += f.vy * mv; if (mv) f.vy += 0.2;
            g.fillStyle(0x6a6e78, 1); g.fillRect(Math.round(f.x), Math.round(f.y), 3, 3);
            break;
          case 'teleground': case 'teleline': {
            const col = f.grade === 'unblockable' ? 0xff4a3a : f.grade === 'heavy' ? 0xffa040 : 0xffffff;
            const a = Math.sin(Math.PI * f.t / f.life);
            if (f.kind === 'teleground') { const hw = 6 + 8 * a; g.fillStyle(col, 0.85 * a); g.fillRect(f.x - hw, f.y, hw * 2, 1); g.fillStyle(col, 0.35 * a); g.fillRect(f.x - hw * 0.6, f.y - 2, hw * 1.2, 1); }
            else { g.fillStyle(col, 0.7 * a); g.fillRect(f.x, f.y - 40, 1, 40); g.fillStyle(col, 0.9 * a); g.fillRect(f.x - 3, f.y - 1, 7, 1); }
            break;
          }
          case 'aura': {   // a stance held: a pale outline breathing around the knight
            const who = f.who; if (!who || who.state !== 'skill') { f.t = f.life; break; }
            const r = 16 + 2 * Math.sin(f.t * 0.4);   // strokeEllipse takes width/height: keep it wider than the knight
            g.lineStyle(3, 0x14101c, 0.22 * k + 0.12); g.strokeEllipse(who.b.x, who.b.y - 22, r * 2.5, r * 3.5);
            g.lineStyle(1, f.col || 0xf2ecdc, 0.5 * k + 0.3); g.strokeEllipse(who.b.x, who.b.y - 22, r * 2.5, r * 3.5);
            g.lineStyle(1, f.col || 0xf2ecdc, 0.25 * k + 0.1); g.strokeEllipse(who.b.x, who.b.y - 22, r * 2.0, r * 3.0);
            if (f.t % 4 === 0) this.addFx({ kind: 'ember', x: who.b.x + (Math.random() - 0.5) * 20, y: who.b.y - 4, vx: 0, vy: -0.6, life: 20 });
            break;
          }
          case 'stars': {   // stunned by a bell
            const who = f.who, x = who && !who.dead ? who.b.x : f.x, y = who && !who.dead ? who.b.y - who.b.h - 6 : f.y;
            if (who && who.state !== 'stagger') { f.t = f.life; break; }
            for (let i = 0; i < 3; i++) { const a = f.t * 0.12 + i * 2.09; g.fillStyle(0xe6c065, Math.min(1, k * 2)); g.fillRect(Math.round(x + Math.cos(a) * 8), Math.round(y + Math.sin(a) * 2.5), 2, 2); }
            break;
          }
          case 'tele': {
            const who = f.who; const x = who && f.ox != null ? who.b.x + f.ox : f.x, y = who && f.oy != null ? who.b.y + f.oy : f.y;
            const col = f.grade === 'unblockable' ? 0xff4a3a : f.grade === 'heavy' ? 0xffa040 : 0xffffff;
            const r = 2 + 7 * Math.sin(Math.PI * f.t / f.life);
            g.fillStyle(col, 0.95); g.fillRect(x - r, y, r * 2, 1); g.fillRect(x, y - r, 1, r * 2);
            g.fillStyle(col, 0.5); g.fillRect(x - 1, y - 1, 3, 3);
            break;
          }
        }
      }
      this.fxList = keep;
    }

    drawDebug() {
      const g = this.dbg; g.clear();
      if (!this.debug) return;
      const w = this.world, p = w.player;
      g.lineStyle(1, 0x00ff00, 1); g.strokeRect(...p.hurtbox());
      if (p.state === 'attack' && p.mi) { const t = p.st - 1; if (t >= p.mi.act[0] && t < p.mi.act[1]) { g.lineStyle(1, 0xff0000, 1); g.strokeRect(...w.boxOf(p, p.mi.box)); } }
      for (const e of w.ents) {
        if (e.hurtbox) { const hb = e.hurtbox(); if (hb) { g.lineStyle(1, 0x00ffff, 1); g.strokeRect(...hb); } }
        if (e.atk && e.atk.box) {
          const t = e.st - 1;
          const wins = e.atk.acts || [e.atk.act];
          if (wins.some(wv => t >= wv[0] && t < wv[1])) { g.lineStyle(1, 0xff00ff, 1); g.strokeRect(...w.boxOf(e, e.atk.box)); }
        }
      }
      if (w.lock) { g.lineStyle(1, 0xffff00, 0.6); g.lineBetween(w.lock.x0, 0, w.lock.x0, w.room.ph); g.lineBetween(w.lock.x1, 0, w.lock.x1, w.room.ph); }
    }
  }

  // Catmull-Rom through the tip and base points (6 steps between frames)
  function smoothTips(raw) {
    const out = [];
    const n = raw.length;
    const P = i => raw[Math.max(0, Math.min(n - 1, i))];
    for (let i = 0; i < n - 1; i++) {
      for (let s = 0; s < 6; s++) {
        const t = s / 6, t2 = t * t, t3 = t2 * t;
        const q = [0, 0, 0, 0];
        for (let c = 0; c < 4; c++) {
          const p0 = P(i - 1)[c], p1 = P(i)[c], p2 = P(i + 1)[c], p3 = P(i + 2)[c];
          q[c] = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3);
        }
        out.push(q);
      }
    }
    out.push(raw[n - 1].slice());
    return out;
  }
  BC.GameScene = GameScene;
})(typeof window !== 'undefined' ? window : globalThis);
