/* UI scene: HUD (health, resonance, flasks, boss bar), dialogue and story playback, prompts. */
'use strict';
(function (root) {
  const BC = root.BC;
  const VW = BC.VW, VH = BC.VH;

  class UIScene extends Phaser.Scene {
    constructor() { super('UI'); }
    create() {
      this.g = this.add.graphics();
      this.txt = {};
      this.story = null;
      this.font = 'galmuri11';
      this.font9 = 'galmuri9';
      this.hudAlpha = 1;
      this.prompt = this.add.bitmapText(0, 0, this.font9, '', 12).setOrigin(0.5, 1).setTint(0xf0e8d0).setVisible(false);
      this.lvlTxt = this.add.bitmapText(10, 26, this.font9, '', 12).setTint(0xcfc6b0);
      this.bossName = this.add.bitmapText(VW / 2, VH - 30, this.font9, '', 12).setOrigin(0.5, 1).setTint(0xe8dcc0).setVisible(false);
      // dialogue
      this.dlg = this.add.container(0, 0).setVisible(false);
      this.dlgBg = this.add.graphics();
      this.dlgName = this.add.bitmapText(0, 0, this.font, '', 16).setTint(0xe8c878);
      this.dlgText = this.add.bitmapText(0, 0, this.font, '', 16).setTint(0xf2ecdc).setMaxWidth(VW - 80);
      this.dlgArrow = this.add.bitmapText(0, 0, this.font9, '▼', 12).setTint(0xe8c878);
      this.dlg.add([this.dlgBg, this.dlgName, this.dlgText, this.dlgArrow]);
      this.caption = this.add.bitmapText(VW / 2, VH / 2, this.font, '', 16).setOrigin(0.5).setTint(0xf2ecdc).setAlpha(0).setCenterAlign();
      this.letter = 0;
    }

    blocking() { return !!(this.story && this.story.block); }

    update(time, delta) {
      const gs = BC.game; if (!gs || !gs.world) return;
      const w = gs.world, p = w.player;
      this.drawHud(w, p);
      if (this.story) this.runStory(delta);
      // interaction prompt
      const it = !this.story && w.interactable();
      if (it) {
        const cam = gs.cameras.main;
        this.prompt.setText((BC.input.device === 'pad' ? '↑' : 'W') + ' ' + (it.rest ? '휴식' : it.pickup ? '줍기' : it.npc ? '대화' : '조사'));
        this.prompt.setPosition(Math.round(it.b.x - cam.scrollX), Math.round(it.b.y - it.b.h - 6 - cam.scrollY)).setVisible(true);
        if (BC.input.ui('act')) { BC.input.clearAll(); it.interact(); }
      } else this.prompt.setVisible(false);
    }

    drawHud(w, p) {
      const g = this.g; g.clear();
      // letterbox for cutscenes
      const lt = this.story && this.story.letterbox ? 1 : 0;
      this.letter += (lt - this.letter) * 0.12;
      if (this.letter > 0.01) {
        const h = Math.round(22 * this.letter);
        g.fillStyle(0x000000, 1); g.fillRect(0, 0, VW, h); g.fillRect(0, VH - h, VW, h);
      }
      const ha = this.story && this.story.hideHud ? 0 : 1;
      this.hudAlpha += (ha - this.hudAlpha) * 0.15;
      if (this.hudAlpha < 0.02) { this.lvlTxt.setVisible(false); return; }
      const A = this.hudAlpha;
      // health
      const x = 10, y = 10, wmax = 90 + Math.min(60, (p.hpMax - 120) * 0.5);
      g.fillStyle(0x0c0a10, 0.75 * A); g.fillRect(x - 2, y - 2, wmax + 4, 9);
      const hpw = Math.round(wmax * p.hp / p.hpMax);
      this.hpShow = this.hpShow == null ? p.hp : this.hpShow + (p.hp - this.hpShow) * 0.06;
      const ghost = Math.round(wmax * Math.max(p.hp, this.hpShow) / p.hpMax);
      g.fillStyle(0xe0d0a0, 0.6 * A); g.fillRect(x, y, ghost, 5);
      g.fillStyle(0xb8302f, A); g.fillRect(x, y, hpw, 5);
      g.fillStyle(0xe2584a, A); g.fillRect(x, y, hpw, 1);
      // resonance
      const rw = 70;
      g.fillStyle(0x0c0a10, 0.75 * A); g.fillRect(x - 2, y + 8, rw + 4, 5);
      g.fillStyle(0xe6c065, A); g.fillRect(x, y + 9, Math.round(rw * p.res / 100), 3);
      for (let i = 1; i < 5; i++) { g.fillStyle(0x0c0a10, A); g.fillRect(x + Math.round(rw * i / 5), y + 9, 1, 3); }
      // flasks
      for (let i = 0; i < p.prog.flaskMax; i++) {
        const fx = x + i * 8, fy = y + 16;
        g.fillStyle(0x0c0a10, 0.8 * A); g.fillRect(fx - 1, fy - 1, 7, 9);
        g.fillStyle(i < p.flasks ? 0xd8b860 : 0x3a3440, A); g.fillRect(fx, fy + 2, 5, 5); g.fillRect(fx + 1, fy, 3, 2);
      }
      this.lvlTxt.setVisible(true).setAlpha(A).setPosition(x + p.prog.flaskMax * 8 + 4, y + 15);
      this.lvlTxt.setText('Lv ' + p.prog.level + '  ' + (BC.WEAPONS[p.form] ? BC.WEAPONS[p.form].name : ''));
      // boss / elite bar
      const boss = w.ents.find(e => (e.boss || e.showBar) && !e.dead && e.state !== 'dead' && e.aggro);
      if (boss) {
        const bw = 240, bx = (VW - bw) / 2, by = VH - 24;
        g.fillStyle(0x0c0a10, 0.8); g.fillRect(bx - 2, by - 2, bw + 4, 10);
        g.fillStyle(0xb8302f, 1); g.fillRect(bx, by, Math.round(bw * boss.hp / boss.hpMax), 4);
        if (boss.postMax) {
          const pw = Math.round(bw * boss.post / boss.postMax);
          g.fillStyle(boss.broken ? 0xffffff : 0xe6c065, 1); g.fillRect(bx + (bw - pw) / 2, by + 5, pw, 2);
        }
        this.bossName.setText(boss.def.name || '').setVisible(true);
      } else this.bossName.setVisible(false);
    }

    // ---------------------------------------------------------------- story playback
    startStory(id, ctx) {
      const src = typeof id === 'string' ? BC.STORY[id] : id;
      if (!src) { console.warn('no story', id); return; }
      const steps = typeof src === 'function' ? src(BC.state, ctx) : src;
      this.story = { steps, i: -1, block: true, letterbox: false, hideHud: false, wait: 0, ctx: ctx || {}, id };
      BC.input.clearAll();
      this.nextStep();
    }
    nextStep() {
      const s = this.story;
      s.i++;
      if (s.i >= s.steps.length) { this.endStory(); return; }
      const st = s.steps[s.i];
      s.cur = st; s.t = 0;
      if (typeof st === 'function') { st(BC.game.world, this); this.nextStep(); return; }
      if (st.say) this.showLine(st.who || '', st.say);
      else this.dlg.setVisible(false);
      if (st.letterbox != null) s.letterbox = st.letterbox;
      if (st.hud != null) s.hideHud = !st.hud;
      if (st.wait) s.wait = st.wait;
      if (st.do) st.do(BC.game.world, this);
      if (st.cap) { this.caption.setText(st.cap).setAlpha(0); s.capT = 0; }
      s.block = st.free ? false : true;
      BC.game.world.player.ctrl = !s.block;
    }
    showLine(who, text) {
      const s = this.story;
      s.full = text; s.shown = 0; s.typing = true;
      this.dlg.setVisible(true);
      const boxH = 48, y0 = VH - boxH - 8;
      const g = this.dlgBg; g.clear();
      g.fillStyle(0x0a0810, 0.88); g.fillRect(20, y0, VW - 40, boxH);
      g.lineStyle(1, 0x8a7448, 0.9); g.strokeRect(20.5, y0 + 0.5, VW - 41, boxH - 1);
      this.dlgName.setText(who).setPosition(30, y0 + 5);
      this.dlgText.setText('').setPosition(30, y0 + (who ? 19 : 12));
      this.dlgArrow.setPosition(VW - 34, y0 + boxH - 12).setVisible(false);
    }
    runStory(delta) {
      const s = this.story, st = s.cur, inp = BC.input;
      s.t += delta;
      const adv = inp.ui('ok') || inp.ui('atk') || inp.ui('jump') || inp.ui('act');
      if (st && st.cap) {
        s.capT += delta;
        const d = st.capT || 2600;
        const a = s.capT < 500 ? s.capT / 500 : s.capT > d - 500 ? Math.max(0, (d - s.capT) / 500) : 1;
        this.caption.setAlpha(a);
        if (s.capT >= d) { this.caption.setAlpha(0); this.nextStep(); }
        return;
      }
      if (st && st.say) {
        if (s.typing) {
          s.shown += delta * 0.045;
          const n = Math.min(s.full.length, Math.floor(s.shown));
          this.dlgText.setText(s.full.slice(0, n));
          if (n >= s.full.length) { s.typing = false; this.dlgArrow.setVisible(true); }
          else if (adv) { s.typing = false; this.dlgText.setText(s.full); this.dlgArrow.setVisible(true); }
          return;
        }
        this.dlgArrow.setAlpha(0.5 + 0.5 * Math.sin(s.t / 160));
        if (adv) this.nextStep();
        return;
      }
      if (st && st.until) { if (st.until(BC.game.world, this)) this.nextStep(); return; }
      if (s.wait > 0) { s.wait -= delta; if (s.wait <= 0) this.nextStep(); return; }
      this.nextStep();
    }
    endStory() {
      const s = this.story;
      this.story = null;
      this.dlg.setVisible(false);
      BC.game.world.player.ctrl = true;
      BC.input.clearAll();
      if (s && s.ctx && s.ctx.done) s.ctx.done();
    }
  }
  BC.UIScene = UIScene;
})(typeof window !== 'undefined' ? window : globalThis);
