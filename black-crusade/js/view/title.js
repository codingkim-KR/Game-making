/* Title screen: dusk palace vista, drifting ash, logo, menu (new game / continue / settings / controls).
   Once cycle 1 is cleared (BC.isCleared1, js/view/cinema.js) "새 게임" becomes two entries: "1회차 · 에른의 성전"
   (a new game as before) and "2회차 · 세인의 성전", which calls BC.startCycle2(title). Cycle 2 replaces that hook;
   until then it shows a short "준비 중" card. A hook that starts a game can use title.buildConfirm(go) (asks before
   an existing save is overwritten) and title.go({ room, fresh: true }) after setting BC.state (state.cycle = 2). */
'use strict';
(function (root) {
  const BC = root.BC;
  const VW = BC.VW, VH = BC.VH;
  const C = () => BC.UI_COL;
  const L1 = '1회차 · 에른의 성전', L2 = '2회차 · 세인의 성전';

  // placeholder until cycle 2 exists (the cycle-2 files assign their own BC.startCycle2)
  BC.startCycle2 = BC.startCycle2 || function (title) { title.showCard(L2 + ' — 준비 중', 2600, () => title.buildMain(L2)); };

  class TitleScene extends Phaser.Scene {
    constructor() { super('Title'); }
    // { cleared: 1 } after the credits: the cursor starts on 2회차 (taken out of the scene's data, which Phaser keeps
    // for a later start without data)
    init(data) { this.opts = Object.assign({}, data || {}); if (data) delete data.cleared; }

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
      this.buildMain(this.opts.cleared && BC.isCleared1 && BC.isCleared1() ? L2 : null);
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
      if (this.card) { this.card.destroy(); this.card = null; }
    }
    // focus: the label of the item the cursor starts on (default: 이어하기 when there is a save)
    buildMain(focus) {
      this.clearMenus();
      const has = BC.hasSave(), two = !!(BC.isCleared1 && BC.isCleared1());
      const items = (two ? [
        { label: L1, on: () => has ? this.buildConfirm() : this.startNew() },
        { label: L2, on: () => BC.startCycle2(this) },
      ] : [
        { label: '새 게임', on: () => has ? this.buildConfirm() : this.startNew() },
      ]).concat([
        { label: '이어하기', disabled: !has, on: () => this.continueGame() },
        { label: '설정', on: () => this.buildSettings() },
        { label: '조작법', on: () => this.showControls() },
      ]);
      this.menu = new BC.Menu(this, items, { y: two ? 142 : 150, gap: 19, depth: 50 });
      const at = l => items.findIndex(it => it.label === l && !it.disabled);
      const k = at(focus || (has ? '이어하기' : ''));
      if (k >= 0) this.menu.i = k;
      this.mode = 'main';
    }
    // go: what "처음부터 시작" does after the save is deleted (default: a new cycle-1 game)
    buildConfirm(go) {
      this.clearMenus();
      this.prompt = this.add.bitmapText(VW / 2, 146, 'galmuri9', '저장된 여정을 지우고 처음부터 시작할까요?', 12).setOrigin(0.5).setTint(0xf2ecdc).setDepth(50);
      this.menu = new BC.Menu(this, [
        { label: '처음부터 시작', on: () => { BC.deleteSave(); if (go) go(); else this.startNew(); } },
        { label: '취소', on: () => this.buildMain() },
      ], { y: 172, gap: 19, depth: 50 });
      this.menu.i = 1;
      this.mode = 'confirm';
    }
    // a short framed card in place of the menu (any key closes it after a moment), then `then`
    showCard(text, ms, then) {
      this.clearMenus();
      const w = 300, h = 40, x = Math.round((VW - w) / 2), y = 160;
      const c = this.card = this.add.container(0, 0).setDepth(60);
      const g = this.add.graphics(); BC.drawFrame(g, x, y, w, h, 0.92); c.add(g);
      c.add(this.add.bitmapText(VW / 2, y + h / 2, 'galmuri11', text, 16).setOrigin(0.5).setTint(0xf2ecdc));
      c.setAlpha(0);
      this.cardT = 0; this.cardMs = ms || 2600; this.cardThen = then || (() => this.buildMain());
      this.mode = 'card';
    }
    updateCard(delta) {
      this.cardT += delta;
      const key = BC.input.ui('ok') || BC.input.ui('back') || BC.input.ui('menu');
      if (key && this.cardT > 500 && this.cardT < this.cardMs - 300) this.cardT = this.cardMs - 300;
      if (this.card) this.card.setAlpha(Math.min(1, this.cardT / 250, Math.max(0, (this.cardMs - this.cardT) / 300)));
      if (this.cardT >= this.cardMs) { const f = this.cardThen; this.cardThen = null; if (this.card) { this.card.destroy(); this.card = null; } if (f) f(); }
    }
    buildSettings() {
      this.clearMenus();
      this.menu = new BC.Menu(this, [
        { label: '음악', kind: 'volume', key: 'music' },
        { label: '효과음', kind: 'volume', key: 'sfx' },
        { label: '돌아가기', on: () => this.buildMain('설정') },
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
      if (this.mode === 'card') { this.updateCard(delta); return; }
      const menuP = BC.input.ui('menu');
      if (this.mode === 'controls') {
        if (BC.input.ui('back') || BC.input.ui('ok') || menuP) { BC.audio.ui('back'); this.buildMain('조작법'); }
        return;
      }
      const back = () => { BC.audio.ui('back'); this.buildMain(this.mode === 'settings' ? '설정' : null); };
      if (menuP && this.mode !== 'main') { back(); return; }
      if (this.menu) {
        const r = this.menu.update(delta);
        if (r === 'back' && this.mode !== 'main') back();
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
