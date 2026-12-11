/* Title screen: dusk palace vista, drifting ash, logo, menu (new game / continue / settings / controls). */
'use strict';
(function (root) {
  const BC = root.BC;
  const VW = BC.VW, VH = BC.VH;
  const C = () => BC.UI_COL;

  class TitleScene extends Phaser.Scene {
    constructor() { super('Title'); }

    create() {
      BC.input = BC.input || new BC.Input();
      BC.input.clearAll();
      this.t = 0;
      this.leaving = false;
      const rid = BC.TITLE_REGION;
      this.cameras.main.setBackgroundColor('#0b0a10');
      // vista: the palace at dusk (the far layer, darkened toward the bottom)
      if (this.textures.exists('reg_' + rid + '_far')) {
        const im = this.add.image(0, 0, 'reg_' + rid + '_far').setOrigin(0, 0);
        const h = Math.min(im.height, 436);
        im.setCrop(0, 0, im.width, h);
        this.bgW = im.width; this.bgH = h;
        im.y = -Math.max(0, h - VH) * 0.45;
        im.setTint(0xa898b8, 0xa898b8, 0x463a52, 0x463a52);
        this.bg = im;
      }
      this.shade = this.add.graphics();
      this.drawShade();
      this.fx = this.add.graphics();
      this.ash = [];
      for (let i = 0; i < 70; i++) this.ash.push(this.newAsh(true));
      // logo
      this.logoSh = this.add.bitmapText(VW / 2 + 2, 62, 'galmuri11b', '검은 성전', 16).setOrigin(0.5).setScale(3).setTint(0x0a0810).setAlpha(0.8);
      this.logo = this.add.bitmapText(VW / 2, 60, 'galmuri11b', '검은 성전', 16).setOrigin(0.5).setScale(3).setTint(0xe6c065);
      this.sub = this.add.bitmapText(VW / 2, 96, 'galmuri9', 'B L A C K   C R U S A D E', 12).setOrigin(0.5).setTint(0xcfc2a8).setAlpha(0.85);
      this.logo.setAlpha(0); this.logoSh.setAlpha(0); this.sub.setAlpha(0);
      this.ver = this.add.bitmapText(VW - 6, VH - 4, 'galmuri9', 'v0.2', 12).setOrigin(1, 1).setTint(0x8a8070).setAlpha(0.7);
      this.focusNote = this.add.bitmapText(VW / 2, VH - 16, 'galmuri9', '화면을 클릭해서 시작', 12).setOrigin(0.5).setTint(0xf2ecdc).setVisible(false);
      this.input.on('pointerdown', () => { if (root.focus) try { root.focus(); } catch (e) { } });
      this.buildMain();
      BC.audio.music('title', { fade: 0.8, fadeIn: 2.5 });
      this.cameras.main.fadeIn(900, 0, 0, 0);
    }

    drawShade() {
      const g = this.shade; g.clear();
      for (let y = 0; y < VH; y += 2) {
        const k = y / VH;
        const a = 0.16 + 0.58 * Math.pow(k, 1.6) + 0.22 * Math.max(0, 1 - y / 40);
        g.fillStyle(0x0b0a10, Math.min(0.9, a)); g.fillRect(0, y, VW, 2);
      }
    }
    newAsh(any) {
      return { x: Math.random() * VW, y: any ? Math.random() * VH : VH + 4, vx: 0.05 + Math.random() * 0.25, vy: -(0.12 + Math.random() * 0.35), s: Math.random() < 0.3 ? 2 : 1, a: 0.3 + Math.random() * 0.5, ph: Math.random() * 6.28, ember: Math.random() < 0.12 };
    }

    clearMenus() {
      BC.input.clearUi();
      if (this.menu) { this.menu.destroy(); this.menu = null; }
      if (this.page) { this.page.destroy(); this.page = null; }
      if (this.prompt) { this.prompt.destroy(); this.prompt = null; }
    }
    buildMain() {
      this.clearMenus();
      const has = BC.hasSave();
      const items = [
        { label: '새 게임', on: () => has ? this.buildConfirm() : this.startNew() },
        { label: '이어하기', disabled: !has, on: () => this.continueGame() },
        { label: '설정', on: () => this.buildSettings() },
        { label: '조작법', on: () => this.showControls() },
      ];
      this.menu = new BC.Menu(this, items, { y: 150, gap: 19, depth: 50 });
      if (has) this.menu.i = 1;
      this.mode = 'main';
    }
    buildConfirm() {
      this.clearMenus();
      this.prompt = this.add.bitmapText(VW / 2, 146, 'galmuri9', '저장된 여정을 지우고 처음부터 시작할까요?', 12).setOrigin(0.5).setTint(0xf2ecdc).setDepth(50);
      this.menu = new BC.Menu(this, [
        { label: '처음부터 시작', on: () => { BC.deleteSave(); this.startNew(); } },
        { label: '취소', on: () => this.buildMain() },
      ], { y: 172, gap: 19, depth: 50 });
      this.menu.i = 1;
      this.mode = 'confirm';
    }
    buildSettings() {
      this.clearMenus();
      this.menu = new BC.Menu(this, [
        { label: '음악', kind: 'volume', key: 'music' },
        { label: '효과음', kind: 'volume', key: 'sfx' },
        { label: '돌아가기', on: () => this.buildMain() },
      ], { y: 156, gap: 19, depth: 50 });
      this.prompt = this.add.bitmapText(VW / 2, VH - 30, 'galmuri9', '← → 로 조절', 12).setOrigin(0.5).setTint(0x8a8070).setDepth(50);
      this.mode = 'settings';
    }
    showControls() {
      this.clearMenus();
      this.page = BC.makeControlsPage(this, 60);
      this.mode = 'controls';
    }

    startNew() {
      if (this.leaving) return;
      BC.state = BC.newState();
      this.go({ room: BC.state.room, fresh: true });
    }
    continueGame() {
      const s = BC.loadSave();
      if (!s) { this.buildMain(); return; }
      BC.state = BC.stateFromSave(s);
      const rp = BC.state.respawn;
      this.go(rp ? { room: rp.room, entry: { x: rp.x, y: rp.y, face: rp.face }, kneel: true } : { room: BC.state.room });
    }
    go(data) {
      this.leaving = true;
      BC.audio.ui('ok');
      BC.audio.stopMusic(1.2);
      this.cameras.main.fadeOut(700, 0, 0, 0);
      this.cameras.main.once('camerafadeoutcomplete', () => { this.clearMenus(); this.scene.start('Game', data); });
    }

    update(time, delta) {
      this.t += delta;
      BC.input.pollPad();
      // logo fade in
      const a = Math.min(1, Math.max(0, (this.t - 400) / 1400));
      this.logo.setAlpha(a); this.logoSh.setAlpha(a * 0.8); this.sub.setAlpha(a * 0.85);
      if (this.bg) {
        const span = Math.max(0, this.bgW - VW);
        this.bg.x = -Math.round(span * (0.5 + 0.5 * Math.sin(this.t / 26000)));
      }
      this.drawAsh();
      const unfocused = typeof document !== 'undefined' && document.hasFocus && !document.hasFocus();
      this.focusNote.setVisible(unfocused && Math.floor(this.t / 600) % 2 === 0);
      if (this.leaving) return;
      const menuP = BC.input.ui('menu');
      if (this.mode === 'controls') {
        if (BC.input.ui('back') || BC.input.ui('ok') || menuP) { BC.audio.ui('back'); this.buildMain(); this.menu.i = 3; }
        return;
      }
      if (menuP && this.mode !== 'main') { BC.audio.ui('back'); const was = this.mode; this.buildMain(); if (was === 'settings') this.menu.i = 2; return; }
      if (this.menu) {
        const r = this.menu.update(delta);
        if (r === 'back' && this.mode !== 'main') { BC.audio.ui('back'); const was = this.mode; this.buildMain(); if (was === 'settings') this.menu.i = 2; }
      }
    }
    drawAsh() {
      const g = this.fx; g.clear();
      for (let i = 0; i < this.ash.length; i++) {
        const p = this.ash[i];
        p.ph += 0.02; p.x += p.vx + Math.sin(p.ph) * 0.15; p.y += p.vy;
        if (p.y < -4 || p.x > VW + 4) { this.ash[i] = this.newAsh(false); continue; }
        if (p.ember) { g.fillStyle(0xe6c065, p.a * (0.6 + 0.4 * Math.sin(p.ph * 3))); g.fillRect(Math.round(p.x), Math.round(p.y), 1, 1); }
        else { g.fillStyle(0x2a2430, p.a); g.fillRect(Math.round(p.x), Math.round(p.y), p.s, p.s); }
      }
    }
  }
  BC.TitleScene = TitleScene;
})(typeof window !== 'undefined' ? window : globalThis);
