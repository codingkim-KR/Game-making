/* Shared menu widgets (title + pause): framed panels, a vertical list with a cursor
   (keyboard, pad, mouse/touch), volume rows, and the controls page. */
'use strict';
(function (root) {
  const BC = root.BC;
  const VW = BC.VW, VH = BC.VH;
  const GOLD = 0xe6c065, INK = 0xf2ecdc, DIM = 0x8a8070, OFF = 0x5a5450;

  BC.drawFrame = function (g, x, y, w, h, a) {
    g.fillStyle(0x0a0810, a == null ? 0.88 : a); g.fillRect(x, y, w, h);
    g.lineStyle(1, 0x8a7448, 0.95); g.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1);
    g.fillStyle(GOLD, 0.9);
    for (const [cx, cy] of [[x, y], [x + w - 2, y], [x, y + h - 2], [x + w - 2, y + h - 2]]) g.fillRect(cx, cy, 2, 2);
  };

  // items: [{label, on(), disabled, kind:'volume', key:'music'|'sfx'}]
  class Menu {
    constructor(scene, items, opt) {
      this.scene = scene; this.items = items; this.opt = opt || {};
      this.i = 0; while (this.items[this.i] && this.items[this.i].disabled) this.i++;
      this.texts = []; this.g = scene.add.graphics().setDepth((this.opt.depth || 50) - 1);
      this.x = this.opt.x != null ? this.opt.x : VW / 2; this.y = this.opt.y != null ? this.opt.y : VH / 2;
      this.gap = this.opt.gap || 18; this.align = this.opt.align || 'center';
      this.width = this.opt.width || 150;
      for (let k = 0; k < items.length; k++) {
        const t = scene.add.bitmapText(0, 0, this.opt.font || 'galmuri11', '', 16).setDepth(this.opt.depth || 50).setOrigin(this.align === 'center' ? 0.5 : 0, 0.5);
        t.setInteractive({ useHandCursor: true });
        t.on('pointerover', () => { if (!this.dead && !this.items[k].disabled && this.i !== k) { this.i = k; BC.audio.ui('move'); } });
        t.on('pointerdown', () => { if (this.dead || this.items[k].disabled) return; this.i = k; this.activate(); });
        this.texts.push(t);
        // volume rows: label right-aligned left of centre, bar left-aligned right of it
        if (items[k].kind === 'volume') {
          t.setOrigin(1, 0.5);
          const bar = scene.add.bitmapText(0, 0, this.opt.font || 'galmuri11', '', 16).setDepth(this.opt.depth || 50).setOrigin(0, 0.5);
          bar.setInteractive({ useHandCursor: true });
          bar.on('pointerdown', (ptr) => { if (this.dead) return; this.i = k; const v = Math.round(Math.max(0, Math.min(10, (ptr.x - bar.x) / Math.max(1, bar.width) * 10 + 0.5))); BC.audio.setVolume(items[k].key, v / 10); BC.audio.ui('move'); });
          (this.bars = this.bars || [])[k] = bar;
        }
      }
      this.visible = true; this.t = 0;
      this.layout();
    }
    layout() {
      for (let k = 0; k < this.items.length; k++) {
        const y = Math.round(this.y + k * this.gap);
        if (this.bars && this.bars[k]) { this.texts[k].setPosition(Math.round(this.x - 26), y); this.bars[k].setPosition(Math.round(this.x - 14), y); }
        else this.texts[k].setPosition(Math.round(this.x), y);
      }
    }
    barOf(it) { const v = Math.round(BC.audio.vol[it.key] * 10); return '■'.repeat(v) + '□'.repeat(10 - v); }
    labelOf(it) { return typeof it.label === 'function' ? it.label() : it.label; }
    allTexts() { return this.bars ? this.texts.concat(this.bars.filter(Boolean)) : this.texts; }
    setVisible(v) { this.visible = v; this.g.setVisible(v); for (const t of this.allTexts()) t.setVisible(v); }
    destroy() { this.dead = true; this.visible = false; this.g.destroy(); for (const t of this.allTexts()) t.destroy(); }
    activate() {
      const it = this.items[this.i];
      if (!it || it.disabled) { BC.audio.ui('back'); return; }
      if (it.kind === 'volume') { this.adjust(1, true); return; }
      BC.audio.ui('ok');
      if (it.on) it.on();
    }
    adjust(d, wrap) {
      const it = this.items[this.i];
      if (!it || it.kind !== 'volume') return;
      let v = Math.round(BC.audio.vol[it.key] * 10) + d;
      if (wrap && v > 10) v = 0;
      v = Math.max(0, Math.min(10, v));
      BC.audio.setVolume(it.key, v / 10);
      if (it.key === 'sfx') BC.audio.sfx('hit_flesh', { vol: 0.6, force: true });
      else BC.audio.ui('move');
    }
    // returns 'back' when the back key was pressed
    update(dt) {
      if (!this.visible || this.dead) return null;
      this.t += dt || 16;
      const inp = BC.input;
      const n = this.items.length;
      if (inp.ui('u')) { let k = this.i; for (let s = 0; s < n; s++) { k = (k - 1 + n) % n; if (!this.items[k].disabled) break; } if (k !== this.i) { this.i = k; BC.audio.ui('move'); } }
      if (inp.ui('d')) { let k = this.i; for (let s = 0; s < n; s++) { k = (k + 1) % n; if (!this.items[k].disabled) break; } if (k !== this.i) { this.i = k; BC.audio.ui('move'); } }
      if (inp.ui('l')) this.adjust(-1);
      if (inp.ui('r')) this.adjust(1);
      let res = null;
      if (inp.ui('ok')) { this.activate(); if (this.dead) return null; }
      else if (inp.ui('back')) res = 'back';
      // draw
      const g = this.g; g.clear();
      for (let k = 0; k < n; k++) {
        const it = this.items[k], t = this.texts[k], bar = this.bars && this.bars[k];
        t.setText(this.labelOf(it));
        const sel = k === this.i;
        const col = it.disabled ? OFF : sel ? GOLD : INK;
        t.setTint(col).setAlpha(it.disabled ? 0.7 : 1);
        if (bar) bar.setText(this.barOf(it)).setTint(sel ? GOLD : DIM);
        if (sel && !it.disabled) {
          let x0, x1;
          if (bar) { x0 = t.x - t.width; x1 = bar.x + bar.width; }
          else { const w = t.width; x0 = this.align === 'center' ? t.x - w / 2 : t.x; x1 = x0 + w; }
          const pulse = Math.sin(this.t / 180) > 0 ? 1 : 0;
          g.fillStyle(GOLD, 1);
          g.fillRect(Math.round(x0 - 10 - pulse), Math.round(t.y - 2), 3, 3);
          g.fillRect(Math.round(x1 + 7 + pulse), Math.round(t.y - 2), 3, 3);
        }
      }
      return res;
    }
  }
  BC.Menu = Menu;

  // controls page lines (keyboard + pad)
  BC.controlsLines = function () {
    const K = BC.KEYNAME.kb, P = BC.KEYNAME.pad;
    return [
      ['이동', 'A D / ← →', '스틱 / 방향키'],
      ['점프 (벽에서 다시 점프)', K.jump + ' / Z', P.jump],
      ['공격 (↑ 올려베기, 공중 ↓ 내려찍기)', K.atk + ' / X', P.atk],
      ['강공격 (길게 눌러 모으기)', K.heavy + ' / V', P.heavy],
      ['회피 (공중 1회)', K.dodge + ' / C', P.dodge],
      ['패링 (막은 뒤 공격하면 반격)', K.parry + ' / B', P.parry],
      ['회복약', K.heal, P.heal],
      ['검 형태 바꾸기', K.swap, P.swap],
      ['공명 기술 1 / 2', K.s1 + ' / ' + K.s2, P.s1 + ' / ' + P.s2],
      ['대화·조사·휴식', 'W / ↑', '↑'],
      ['메뉴', 'Esc', P.menu],
    ];
  };
  // draws the controls page into a container; returns it
  BC.makeControlsPage = function (scene, depth) {
    const c = scene.add.container(0, 0).setDepth(depth || 60);
    const g = scene.add.graphics();
    const w = 420, h = 230, x = (VW - w) / 2, y = (VH - h) / 2;
    BC.drawFrame(g, x, y, w, h, 0.94);
    c.add(g);
    c.add(scene.add.bitmapText(VW / 2, y + 8, 'galmuri11', '조작법', 16).setOrigin(0.5, 0).setTint(GOLD));
    c.add(scene.add.bitmapText(x + 236, y + 28, 'galmuri9', '키보드', 12).setTint(DIM));
    c.add(scene.add.bitmapText(x + 336, y + 28, 'galmuri9', '게임패드', 12).setTint(DIM));
    BC.controlsLines().forEach((r, i) => {
      const yy = y + 44 + i * 15;
      c.add(scene.add.bitmapText(x + 14, yy, 'galmuri9', r[0], 12).setTint(INK));
      c.add(scene.add.bitmapText(x + 236, yy, 'galmuri9', r[1], 12).setTint(GOLD));
      c.add(scene.add.bitmapText(x + 336, yy, 'galmuri9', r[2], 12).setTint(GOLD));
    });
    c.add(scene.add.bitmapText(VW / 2, y + h - 14, 'galmuri9', '돌아가기: Esc / ' + BC.KEYNAME.pad.dodge, 12).setOrigin(0.5, 0).setTint(DIM));
    return c;
  };
  BC.UI_COL = { GOLD, INK, DIM, OFF };
})(typeof window !== 'undefined' ? window : globalThis);
