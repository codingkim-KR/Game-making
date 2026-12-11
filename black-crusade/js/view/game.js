/* Game scene: runs the fixed-step world and draws it (parallax layers, baked terrain,
   sprites, effects, camera). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T, VW = BC.VW, VH = BC.VH;
  const STEP = 1000 / 60;

  class GameScene extends Phaser.Scene {
    constructor() { super('Game'); }

    init(data) { this.startData = data || {}; }

    create() {
      this.inp = BC.input;
      this.state = BC.state;
      this.world = new BC.World(this.state);
      this.acc = 0;
      this.spr = new Map();
      this.fxList = [];
      this.shakeT = 0; this.shakeMag = 0;
      this.camX = 0; this.camY = 0; this.look = 0;
      this.cameras.main.setRoundPixels(true);
      this.dbg = this.add.graphics().setDepth(100);
      this.fxg = this.add.graphics().setDepth(25);
      this.debug = false;
      this.input.keyboard.on('keydown-F2', () => { this.debug = !this.debug; });
      BC.game = this;
      this.state.startStory = (id, ctx) => this.scene.get('UI').startStory(id, ctx);
      this.enterRoom(this.startData.room || this.state.room || 'test', this.startData.entry || null);
      this.scene.launch('UI');
    }

    // ---------------------------------------------------------------- rooms
    enterRoom(id, entry) {
      const def = BC.ROOMS[id];
      const rid = def.region;
      this.world.load(id, entry);
      this.buildRoom(rid);
      this.snapCamera();
    }

    buildRoom(rid) {
      // clear old
      for (const o of this.roomObjs || []) o.destroy();
      this.roomObjs = [];
      for (const [e, s] of this.spr) s.destroy();
      this.spr.clear();
      const room = this.world.room;
      const meta = this.cache.json.get('reg_' + rid) || {};
      const sky = meta.sky || [40, 44, 60];
      this.cameras.main.setBackgroundColor(Phaser.Display.Color.GetColor(sky[0], sky[1], sky[2]));
      const maxX = Math.max(1, room.pw - VW), maxY = Math.max(1, room.ph - VH);
      // far vista
      if (this.textures.exists('reg_' + rid + '_far')) {
        const im = this.add.image(0, 0, 'reg_' + rid + '_far').setOrigin(0, 0).setDepth(0);
        const fw = im.width, fh = im.height;
        const fx = Math.min(0.06, (fw - VW) / maxX), fy = Math.min(0.12, Math.max(0, (fh - VH) / maxY));
        im.setScrollFactor(fx, fy);
        im.y = room.def.farY != null ? room.def.farY : -Math.max(0, fh - VH - maxY * fy) * 0.5;
        this.roomObjs.push(im);
      }
      // mid architecture (tiled strip)
      if (this.textures.exists('reg_' + rid + '_mid') && room.def.mid !== false) {
        const src = this.textures.get('reg_' + rid + '_mid').getSourceImage();
        const ts = this.add.tileSprite(0, 0, VW, src.height, 'reg_' + rid + '_mid').setOrigin(0, 0).setScrollFactor(0).setDepth(1);
        ts.fm = room.def.midF || 0.3;
        ts.baseY = (room.def.midY != null ? room.def.midY : VH - 18 - src.height) + maxY * ts.fm;
        this.mid = ts;
        this.roomObjs.push(ts);
      } else this.mid = null;
      // terrain
      const key = 'terrain_' + room.id;
      BC.bakeTerrain(this, room, rid, key);
      const tim = this.add.image(0, 0, key).setOrigin(0, 0).setDepth(5);
      this.roomObjs.push(tim);
      this.terrainImg = tim;
      this.cameras.main.setBounds(0, 0, Math.max(room.pw, VW), Math.max(room.ph, VH));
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
      const blocked = ui && ui.blocking && ui.blocking();
      this.acc += Math.min(delta, 100);
      let n = 0;
      while (this.acc >= STEP && n < 4) {
        this.acc -= STEP; n++;
        const snap = blocked ? {} : this.inp.snap();
        if (!blocked || (ui && ui.cutsceneRunsWorld)) {
          this.world.step(snap);
          this.handleEvents();
          if (this.world.pending) { this.transition(); break; }
        }
      }
      this.render(delta);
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
        this.enterRoom(pd.room, { door: pd.door, face: pd.edge === 'L' ? -1 : pd.edge === 'R' ? 1 : p.face, vy: pd.vy, keepV });
        cam.fadeIn(160, 0, 0, 0);
        this.trans = false;
      });
    }

    handleEvents() {
      const evs = this.world.events;
      if (!evs.length) return;
      for (const e of evs) {
        const fn = this['ev_' + e.type];
        if (fn) fn.call(this, e);
        if (BC.sfx) BC.sfx(e);
      }
      this.world.events.length = 0;
    }

    // ---------------------------------------------------------------- effects
    shake(mag, t) { this.shakeMag = Math.max(this.shakeMag, mag); this.shakeT = Math.max(this.shakeT, t); }
    addFx(f) { f.t = 0; this.fxList.push(f); return f; }
    ev_hit(e) {
      this.shake(e.heavy ? 3 : 1.5, e.heavy ? 10 : 6);
      for (let i = 0; i < (e.heavy ? 10 : 6); i++) {
        const a = (e.dir > 0 ? 0 : Math.PI) + (Math.random() - 0.5) * 1.6;
        const v = 1.5 + Math.random() * 2.5;
        this.addFx({ kind: 'spark', x: e.x, y: e.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 0.6, life: 10 + Math.random() * 10, col: e.mat === 'metal' ? 0xfff1c0 : 0xf2f2f2 });
      }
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
    }
    ev_block(e) { this.ev_parry(Object.assign({}, e)); }
    ev_tele(e) { this.addFx({ kind: 'tele', x: e.x, y: e.y, life: 14, grade: e.grade, who: e.who }); }
    ev_land(e) { if (e.v > 3) this.dust(e.x, e.y, e.v > 6 ? 8 : 4); }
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
    ev_break(e) { this.shake(2, 8); for (let i = 0; i < 10; i++) this.addFx({ kind: 'chunk', x: e.x + (Math.random() - 0.5) * 12, y: e.y + (Math.random() - 0.5) * 12, vx: (Math.random() - 0.5) * 3, vy: -Math.random() * 3, life: 40 }); }
    ev_swing(e) { }
    dust(x, y, n) {
      for (let i = 0; i < n; i++) this.addFx({ kind: 'dust', x: x + (Math.random() - 0.5) * 10, y: y - 2, vx: (Math.random() - 0.5) * 1.2, vy: -Math.random() * 0.6, life: 18 + Math.random() * 10 });
    }

    // ---------------------------------------------------------------- render
    render(delta) {
      const w = this.world, p = w.player, room = w.room;
      // camera
      const b = p.b;
      const lookT = p.face * 34;
      this.look += (lookT - this.look) * 0.04;
      const tx = b.x - VW / 2 + this.look;
      const ty = b.y - VH * 0.6;
      this.camX += (tx - this.camX) * 0.16;
      const fy = b.vy > 4 ? 0.22 : b.ground ? 0.1 : 0.06;
      this.camY += (ty - this.camY) * fy;
      this.clampCam();
      let sx = 0, sy = 0;
      if (this.shakeT > 0) { this.shakeT--; sx = (Math.random() - 0.5) * 2 * this.shakeMag; sy = (Math.random() - 0.5) * 2 * this.shakeMag; this.shakeMag *= 0.88; }
      const cam = this.cameras.main;
      cam.scrollX = Math.round(this.camX + sx); cam.scrollY = Math.round(this.camY + sy);
      if (this.mid) {
        this.mid.tilePositionX = Math.round(cam.scrollX * this.mid.fm);
        this.mid.y = Math.round(this.mid.baseY - cam.scrollY * this.mid.fm);
      }
      // sprites
      const seen = new Set();
      this.drawEnt(p, seen, 12);
      for (const e of w.ents) if (!e.dead || e.state === 'dead') this.drawEnt(e, seen, e.enemy ? 10 : 8);
      for (const [e, s] of this.spr) if (!seen.has(e)) { s.destroy(); this.spr.delete(e); }
      this.drawFx();
      this.drawDebug();
    }

    drawEnt(e, seen, depth) {
      if (e.trigger || (e.dead && e.remove)) return;
      seen.add(e);
      let s = this.spr.get(e);
      const sd = e.sheet && BC.sheetData(e.sheet);
      if (!s) {
        if (sd && this.textures.exists(e.sheet)) {
          s = this.add.sprite(0, 0, e.sheet).setDepth(depth);
          s.sd = sd;
        } else {
          s = this.add.rectangle(0, 0, e.b.w, e.b.h, e.enemy ? 0xa04040 : e.npc ? 0x40a060 : e.rest ? 0xd0b060 : e.proj ? 0xff6040 : 0x6080c0).setOrigin(0.5, 1).setDepth(depth);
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
      // flashes: hit (white), invulnerability blink, telegraph glow
      if (e.flash > 0 && s.setTintFill) s.setTintFill(0xffffff);
      else if (e.tele > 0 && s.setTint) s.setTint(e.teleGrade === 'unblockable' ? 0xff6060 : e.teleGrade === 'heavy' ? 0xffb060 : 0xffffff);
      else if (s.clearTint) s.clearTint();
      if (e === this.world.player) s.setAlpha(e.inv > 0 && e.state !== 'dead' ? (Math.floor(e.inv / 3) % 2 ? 0.45 : 1) : 1);
    }

    drawFx() {
      const g = this.fxg; g.clear();
      const keep = [];
      for (const f of this.fxList) {
        f.t++;
        if (f.t > f.life) continue;
        keep.push(f);
        const k = 1 - f.t / f.life;
        switch (f.kind) {
          case 'spark':
            f.x += f.vx; f.y += f.vy; f.vy += 0.15; f.vx *= 0.94;
            g.fillStyle(f.col || 0xffffff, 1); g.fillRect(Math.round(f.x), Math.round(f.y), k > 0.5 ? 2 : 1, k > 0.5 ? 2 : 1);
            break;
          case 'flash':
            g.fillStyle(0xffffff, k); g.fillCircle(f.x, f.y, f.r * (0.6 + 0.4 * k));
            break;
          case 'ring':
            g.lineStyle(2, f.col || 0xfff0b0, k); g.strokeCircle(f.x, f.y, f.r + f.t * 2.2);
            break;
          case 'dust':
            f.x += f.vx; f.y += f.vy; f.vx *= 0.95;
            g.fillStyle(0xd8d0c0, 0.55 * k); g.fillRect(Math.round(f.x), Math.round(f.y), 2, 2);
            break;
          case 'ash':
            f.x += f.vx; f.y += f.vy; f.vy -= 0.02; f.vx *= 0.96; f.vy *= 0.97;
            g.fillStyle(k > 0.6 ? 0x2a2026 : 0x5a4a52, k); g.fillRect(Math.round(f.x), Math.round(f.y), 2, 2);
            break;
          case 'chunk':
            f.x += f.vx; f.y += f.vy; f.vy += 0.2;
            g.fillStyle(0x6a6e78, 1); g.fillRect(Math.round(f.x), Math.round(f.y), 3, 3);
            break;
          case 'tele': {
            const who = f.who; const x = who ? who.b.x + who.face * 8 : f.x, y = who ? who.b.y - who.b.h * 0.85 : f.y;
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
        if (e.atk && e.atk.box) { const t = e.st - 1; if (t >= e.atk.act[0] && t < e.atk.act[1]) { g.lineStyle(1, 0xff00ff, 1); g.strokeRect(...w.boxOf(e, e.atk.box)); } }
      }
    }
  }
  BC.GameScene = GameScene;
})(typeof window !== 'undefined' ? window : globalThis);
