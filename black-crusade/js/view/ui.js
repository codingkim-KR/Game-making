/* UI scene: HUD (health, resonance, flasks, level, coins, boss bar), area captions, toasts,
   dialogue and cutscene playback (story steps), pause menu, death caption, low-health vignette. */
'use strict';
(function (root) {
  const BC = root.BC;
  const VW = BC.VW, VH = BC.VH;

  class UIScene extends Phaser.Scene {
    constructor() { super('UI'); }
    create() {
      this.g = this.add.graphics();
      this.vig = this.add.graphics().setDepth(-1);
      this.story = null;
      this.paused = false;
      this.font = 'galmuri11';
      this.font9 = 'galmuri9';
      this.hudAlpha = 1;
      this.prompt = this.add.bitmapText(0, 0, this.font9, '', 12).setOrigin(0.5, 1).setTint(0xf0e8d0).setVisible(false);
      this.lvlSh = this.add.bitmapText(11, 27, this.font9, '', 12).setTint(0x0a0810).setAlpha(0.8);
      this.lvlTxt = this.add.bitmapText(10, 26, this.font9, '', 12).setTint(0xe8dfc8);
      this.altTxt = this.add.bitmapText(0, 0, this.font9, '', 12).setTint(0xa89c86);
      this.slotKeys = [0, 1].map(() => this.add.bitmapText(0, 0, this.font9, '', 12).setOrigin(0.5, 0).setTint(0xcfc6b0));
      this.slotFlash = [0, 0];
      this.coinSh = this.add.bitmapText(VW - 7, 9, this.font9, '', 12).setOrigin(1, 0).setTint(0x0a0810).setAlpha(0.8);
      this.coinTxt = this.add.bitmapText(VW - 8, 8, this.font9, '', 12).setOrigin(1, 0).setTint(0xe6c065);
      this.bossName = this.add.bitmapText(VW / 2, VH - 30, this.font9, '', 12).setOrigin(0, 1).setTint(0xe8dcc0).setVisible(false);
      // dialogue
      this.dlg = this.add.container(0, 0).setVisible(false).setDepth(30);
      this.dlgBg = this.add.graphics();
      this.dlgName = this.add.bitmapText(0, 0, this.font, '', 16).setTint(0xe8c878);
      this.dlgText = this.add.bitmapText(0, 0, this.font, '', 16).setTint(0xf2ecdc).setMaxWidth(VW - 80);
      this.dlgArrow = this.add.bitmapText(0, 0, this.font9, '▼', 12).setTint(0xe8c878);
      this.dlg.add([this.dlgBg, this.dlgName, this.dlgText, this.dlgArrow]);
      this.caption = this.add.bitmapText(VW / 2, VH / 2, this.font, '', 16).setOrigin(0.5).setTint(0xf2ecdc).setAlpha(0).setCenterAlign().setDepth(31);
      // area caption + toasts + death
      this.areaG = this.add.graphics().setDepth(20);
      this.areaTxt = this.add.bitmapText(VW / 2, 52, this.font, '', 16).setOrigin(0.5).setTint(0xf2ecdc).setAlpha(0).setDepth(21);
      this.area = null;
      if (this._pendingArea) { const t = this._pendingArea; this._pendingArea = null; this.areaCaption(t); }
      this.toasts = [];
      this.deathG = this.add.graphics().setDepth(40);
      this.deathTxt = this.add.bitmapText(VW / 2, VH / 2 - 8, 'galmuri11b', '쓰러졌다', 16).setOrigin(0.5).setScale(2).setTint(0xe8dcc0).setAlpha(0).setDepth(41);
      this.deathSub = this.add.bitmapText(VW / 2, VH / 2 + 18, this.font9, '마지막 휴식처에서 다시 일어선다', 12).setOrigin(0.5).setTint(0x9a9080).setAlpha(0).setDepth(41);
      this.death = 0; this.deathOn = false;
      this.barkG = this.add.graphics().setDepth(18);
      this.barks = [];
      this.letter = 0;
      this.heartT = 0;
      this.events.once('shutdown', () => { this.closePause(true); });
    }

    blocking() { return !!(this.story && this.story.block) || this.paused; }

    update(time, delta) {
      const gs = BC.game; if (!gs || !gs.world || !gs.world.player || !gs.world.room) return;
      const w = gs.world, p = w.player;
      if (this.paused) { this.updatePause(delta); this.drawHud(w, p, delta); return; }
      // pause
      const menuP = BC.input.ui('menu');
      if (menuP && !this.story && !gs.seq && !gs.loading && !gs.trans) { this.openPause(); return; }
      this.drawHud(w, p, delta);
      if (this.story) this.runStory(delta * (BC.turbo || 1));
      // interaction prompt
      const it = !this.story && !gs.seq && w.interactable();
      if (it) {
        const cam = gs.cameras.main;
        const verb = it.verb || (it.rest ? '휴식' : it.pickup ? '줍기' : it.npc ? '대화' : '조사');
        this.prompt.setText((BC.input.device === 'pad' ? '↑' : 'W') + ' ' + verb);
        this.prompt.setPosition(Math.round(it.b.x - cam.scrollX), Math.round(it.b.y - it.b.h - 6 - cam.scrollY)).setVisible(true);
        if (BC.input.ui('act')) { BC.input.clearAll(); it.interact(); }
      } else { this.prompt.setVisible(false); BC.input.ui('act'); }
      this.drawOverlays(delta);
    }

    // ---------------------------------------------------------------- events from the world
    onEvent(e) {
      switch (e.type) {
        case 'level': this.toast('레벨 상승 · Lv ' + e.level, 0xe6c065); break;
        case 'pickup': {
          const nm = e.name || { coin: '은화', shard: '성검 조각', life: '생명의 조각', flask: '회복약 병', fragment: '전승 파편' }[e.item] || e.item;
          this.toast(nm + (e.amount > 1 ? ' ×' + e.amount : '') + ' 획득', 0xf2ecdc);
          break;
        }
        case 'bark': if (e.text) this.bark(e.who, e.text, e.t); break;
        case 'skill_no': if (e.slot != null) this.slotFlash[e.slot] = 320; break;
      }
    }
    // a short line spoken over an entity's head (combat barks); one per speaker
    bark(who, text, ms) {
      for (let i = this.barks.length - 1; i >= 0; i--) if (this.barks[i].who === who) { this.barks[i].t.destroy(); this.barks.splice(i, 1); }
      const t = this.add.bitmapText(0, 0, this.font9, text, 12).setOrigin(0.5, 1).setTint(0xf2ecdc).setMaxWidth(170).setCenterAlign().setDepth(19).setAlpha(0);
      this.barks.push({ who, t, age: 0, dur: ms || Math.max(1800, 900 + text.length * 90) });
    }
    drawBarks(delta) {
      const g = this.barkG; g.clear();
      const gs = BC.game, cam = gs && gs.cameras.main;
      for (let i = this.barks.length - 1; i >= 0; i--) {
        const b = this.barks[i]; b.age += delta;
        if (b.age > b.dur || !cam) { b.t.destroy(); this.barks.splice(i, 1); continue; }
        const al = b.age < 150 ? b.age / 150 : b.age > b.dur - 300 ? Math.max(0, (b.dur - b.age) / 300) : 1;
        const w = b.who && b.who.b ? b.who.b : null;
        const x = w ? w.x - cam.scrollX : VW / 2, y = w ? w.y - w.h - 10 - cam.scrollY : 80;
        const tw = b.t.width, th = b.t.height;
        const cx = Math.round(Math.max(tw / 2 + 6, Math.min(VW - tw / 2 - 6, x))), cy = Math.round(Math.max(th + 6, y));
        b.t.setPosition(cx, cy).setAlpha(al);
        g.fillStyle(0x0a0810, 0.6 * al); g.fillRect(cx - tw / 2 - 4, cy - th - 3, tw + 8, th + 5);
        g.fillStyle(0xe6c065, 0.5 * al); g.fillRect(cx - tw / 2 - 4, cy + 1, tw + 8, 1);
      }
    }
    toast(text, col) {
      const t = this.add.bitmapText(VW / 2, VH - 58, this.font9, text, 12).setOrigin(0.5).setTint(col || 0xf2ecdc).setAlpha(0).setDepth(22);
      this.toasts.push({ t, age: 0 });
      if (this.toasts.length > 3) { const o = this.toasts.shift(); o.t.destroy(); }
    }
    areaCaption(text) {
      if (!this.areaTxt || !this.areaTxt.scene) { this._pendingArea = text; return; }   // UI not created yet
      this.area = { text, age: 0 }; this.areaTxt.setText(text);
    }
    deathCaption() { this.deathOn = true; }
    endDeathCaption() { this.deathOn = false; }

    drawOverlays(delta) {
      this.drawBarks(delta);
      // area caption
      const ag = this.areaG; ag.clear();
      if (this.area) {
        const a = this.area; a.age += delta;
        const d = 3600;
        const al = a.age < 700 ? a.age / 700 : a.age > d - 900 ? Math.max(0, (d - a.age) / 900) : 1;
        this.areaTxt.setAlpha(al);
        const w = Math.max(80, this.areaTxt.width + 40);
        ag.fillStyle(0x0a0810, 0.45 * al); ag.fillRect(VW / 2 - w / 2, 40, w, 24);
        ag.fillStyle(0xe6c065, 0.9 * al); ag.fillRect(VW / 2 - w / 2 + 10, 40, w - 20, 1); ag.fillRect(VW / 2 - w / 2 + 10, 63, w - 20, 1);
        if (a.age >= d) { this.area = null; this.areaTxt.setAlpha(0); }
      }
      // toasts
      for (let i = this.toasts.length - 1; i >= 0; i--) {
        const o = this.toasts[i]; o.age += delta;
        const al = o.age < 200 ? o.age / 200 : o.age > 2200 ? Math.max(0, (2600 - o.age) / 400) : 1;
        o.t.setAlpha(al).setY(VH - 58 - (this.toasts.length - 1 - i) * 13 - Math.min(4, o.age / 60));
        // a faint backing strip keeps a toast readable over busy scenery and crowds
        const tw = o.t.width;
        ag.fillStyle(0x0a0810, 0.5 * al); ag.fillRect(Math.round(VW / 2 - tw / 2 - 6), Math.round(o.t.y - 6), Math.round(tw + 12), 12);
        if (o.age > 2600) { o.t.destroy(); this.toasts.splice(i, 1); }
      }
      // death caption
      this.death += ((this.deathOn ? 1 : 0) - this.death) * (this.deathOn ? 0.05 : 0.14);
      this.deathTxt.setAlpha(this.death); this.deathSub.setAlpha(this.death * 0.9);
    }

    drawHud(w, p, delta) {
      const g = this.g; g.clear();
      // letterbox for cutscenes
      const lt = this.story && this.story.letterbox ? 1 : 0;
      this.letter += (lt - this.letter) * 0.12;
      if (this.letter > 0.01) {
        const h = Math.round(22 * this.letter);
        g.fillStyle(0x000000, 1); g.fillRect(0, 0, VW, h); g.fillRect(0, VH - h, VW, h);
      }
      // low health vignette + heartbeat
      const vg = this.vig; vg.clear();
      const low = p.state !== 'dead' && p.hp > 0 && p.hp / p.hpMax < 0.3;
      if (low && !this.paused) {
        this.heartT -= delta;
        // two quick beats per cycle, like a pulse; deeper when closer to death
        const ph = (this.time.now % 900) / 900;
        const beat = Math.max(0, 1 - Math.abs(ph - 0.08) * 12) + 0.6 * Math.max(0, 1 - Math.abs(ph - 0.28) * 12);
        const depth = 1 - (p.hp / p.hpMax) / 0.3;
        const N = 16;
        for (let i = 0; i < N; i++) {
          const f = (N - i) / N;
          const a = (0.24 + 0.26 * depth + beat * 0.2) * f * f;
          vg.fillStyle(0x6a0818, a);
          vg.fillRect(0, i * 3, VW, 3); vg.fillRect(0, VH - (i + 1) * 3, VW, 3);
          vg.fillRect(i * 3, 0, 3, VH); vg.fillRect(VW - (i + 1) * 3, 0, 3, VH);
        }
        if (this.heartT <= 0) { this.heartT = 900; if (BC.audio.has('heartbeat')) BC.audio.sfx('heartbeat', { vol: 0.6, jitter: 0 }); }
      }
      const ha = this.story && this.story.hideHud ? 0 : 1;
      this.hudAlpha += (ha - this.hudAlpha) * 0.15;
      if (this.hudAlpha < 0.02) { this.lvlTxt.setVisible(false); this.lvlSh.setVisible(false); this.coinTxt.setVisible(false); this.coinSh.setVisible(false); this.bossName.setVisible(false); this.altTxt.setVisible(false); for (const t of this.slotKeys) t.setVisible(false); return; }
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
      // resonance (5 segments) and experience
      const rw = 70;
      g.fillStyle(0x0c0a10, 0.75 * A); g.fillRect(x - 2, y + 8, rw + 4, 6);
      g.fillStyle(0xe6c065, A); g.fillRect(x, y + 9, Math.round(rw * p.res / 100), 3);
      for (let i = 1; i < 5; i++) { g.fillStyle(0x0c0a10, A); g.fillRect(x + Math.round(rw * i / 5), y + 9, 1, 3); }
      const need = BC.expNeed ? BC.expNeed(p.prog.level) : 100;
      g.fillStyle(0x8fa6c8, 0.8 * A); g.fillRect(x, y + 13, Math.round(rw * Math.min(1, (p.prog.exp || 0) / need)), 1);
      // flasks
      for (let i = 0; i < p.prog.flaskMax; i++) {
        const fx = x + i * 8, fy = y + 17;
        g.fillStyle(0x0c0a10, 0.8 * A); g.fillRect(fx - 1, fy - 1, 7, 9);
        g.fillStyle(i < p.flasks ? 0xd8b860 : 0x3a3440, A); g.fillRect(fx, fy + 2, 5, 5); g.fillRect(fx + 1, fy, 3, 2);
      }
      const lvT = 'Lv ' + p.prog.level + '  ' + (BC.WEAPONS[p.form] ? BC.WEAPONS[p.form].name : '');
      const lx = x + p.prog.flaskMax * 8 + 4, ly = y + 16;
      this.lvlTxt.setVisible(true).setAlpha(A).setPosition(lx, ly).setText(lvT);
      this.lvlSh.setVisible(true).setAlpha(A * 0.8).setPosition(lx + 1, ly + 1).setText(lvT);
      // the other prepared form (R swaps)
      const forms = p.prog.forms || [], other = forms.length > 1 && p.prog.abilities.swap ? forms[(forms.indexOf(p.form) + 1) % forms.length] : null;
      if (other && BC.WEAPONS[other]) {
        const keys = BC.KEYNAME && BC.KEYNAME[BC.input.device === 'pad' ? 'pad' : 'kb'];
        this.altTxt.setVisible(true).setAlpha(A).setPosition(lx + this.lvlTxt.width + 6, ly).setText((keys && keys.swap || 'R') + ' ' + BC.WEAPONS[other].name);
        g.fillStyle(0x0c0a10, 0.45 * A); g.fillRect(Math.round(this.altTxt.x) - 3, ly + 1, Math.round(this.altTxt.width) + 6, 10);
      } else this.altTxt.setVisible(false);
      // the skill slots sit right of the health bar and clear of the level / form text (their key labels hang below)
      const textEnd = this.altTxt.visible ? this.altTxt.x + this.altTxt.width : lx + this.lvlTxt.width;
      this.drawSkillSlots(g, p, x, y, rw, A, delta, Math.max(x + wmax + 8, Math.ceil(textEnd) + 4));
      const ct = '◆ ' + (p.prog.coin || 0);
      this.coinTxt.setVisible(true).setAlpha(A).setText(ct);
      this.coinSh.setVisible(true).setAlpha(A * 0.8).setText(ct);
      // boss / elite bar
      const boss = w.ents.find(e => (e.boss || e.showBar) && !e.dead && e.state !== 'dead' && e.aggro && !e.hideBar);
      if (boss) {
        const bw = 240, bx = (VW - bw) / 2, by = VH - 24;
        g.fillStyle(0x0c0a10, 0.8 * A); g.fillRect(bx - 2, by - 2, bw + 4, 10);
        this.bossShow = this.bossShow == null || this.bossFor !== boss ? boss.hp : this.bossShow + (boss.hp - this.bossShow) * 0.05;
        this.bossFor = boss;
        g.fillStyle(0xe0d0a0, 0.5 * A); g.fillRect(bx, by, Math.round(bw * Math.max(boss.hp, this.bossShow) / boss.hpMax), 4);
        g.fillStyle(0xb8302f, A); g.fillRect(bx, by, Math.round(bw * boss.hp / boss.hpMax), 4);
        if (boss.postMax) {
          const pw = Math.round(bw * boss.post / boss.postMax);
          g.fillStyle(boss.broken ? 0xffffff : 0xe6c065, A); g.fillRect(bx + (bw - pw) / 2, by + 5, pw, 2);
        }
        this.bossName.setText(boss.def.name || '').setPosition(bx, by - 3).setVisible(true).setAlpha(A);
      } else this.bossName.setVisible(false);
    }

    // resonance skills: Q / E slots right of the resonance bar (cooldown sweep, cost notches on the bar)
    drawSkillSlots(g, p, x, y, rw, A, delta, x0) {
      const ab = p.prog.abilities, sk = p.prog.skills || [];
      if (!ab.skills || !BC.SKILLS) { for (const t of this.slotKeys) t.setVisible(false); return; }
      const keys = BC.KEYNAME[BC.input.device === 'pad' ? 'pad' : 'kb'];
      for (let i = 0; i < 2; i++) {
        const def = sk[i] && BC.SKILLS[sk[i]], sx = (x0 != null ? x0 : x + rw + 8) + i * 19, sy = y - 2, S = 16;
        if (this.slotFlash[i] > 0) this.slotFlash[i] -= delta;
        g.fillStyle(0x0c0a10, 0.8 * A); g.fillRect(sx, sy, S, S);
        const ready = def && p.skillCd[i] <= 0 && p.res >= def.cost;
        g.lineStyle(1, this.slotFlash[i] > 0 ? 0xc83a3a : ready ? 0xe6c065 : 0x5a5450, A); g.strokeRect(sx + 0.5, sy + 0.5, S - 1, S - 1);
        if (def) {
          const col = BC.LINEAGES[def.lineage] ? BC.LINEAGES[def.lineage].col : 0xe6c065;
          this.skillIcon(g, def.id, sx + S / 2, sy + S / 2, ready ? col : 0x6a6470, A);
          if (p.skillCd[i] > 0) { const k = p.skillCd[i] / (def.cd * 60); g.fillStyle(0x07060a, 0.65 * A); g.fillRect(sx + 1, sy + 1, S - 2, Math.round((S - 2) * k)); }
          // cost notch on the resonance bar
          g.fillStyle(ready ? 0xf6efdc : 0x8a8070, A); g.fillRect(x + Math.round(rw * def.cost / 100) - 1, y + 7, 2, 2);
        }
        const kl = this.slotKeys[i].setVisible(true).setAlpha(A * (def ? 1 : 0.5)).setPosition(sx + S / 2, sy + S + 1).setText(i === 0 ? keys.s1 : keys.s2);
        g.fillStyle(0x0c0a10, 0.6 * A); g.fillRect(Math.round(sx + S / 2 - kl.width / 2) - 3, sy + S + 1, Math.round(kl.width) + 6, 10);
      }
    }
    skillIcon(g, id, cx, cy, col, A) {
      g.fillStyle(col, A); g.lineStyle(1, col, A);
      switch (id) {
        case 'breach': g.fillRect(cx - 5, cy - 1, 7, 2); g.fillTriangle(cx + 1, cy - 4, cx + 1, cy + 4, cx + 6, cy); break;
        case 'quake': g.fillRect(cx - 6, cy + 4, 12, 1); g.fillTriangle(cx - 5, cy + 4, cx - 2, cy + 4, cx - 3.5, cy - 2); g.fillTriangle(cx + 2, cy + 4, cx + 5, cy + 4, cx + 3.5, cy - 2); g.fillRect(cx - 1, cy - 5, 2, 8); break;
        case 'rise': g.fillRect(cx - 1, cy - 2, 2, 8); g.fillTriangle(cx - 4, cy - 1, cx + 4, cy - 1, cx, cy - 6); break;
        case 'dive': g.lineBetween(cx - 4, cy - 4, cx + 3, cy + 3); g.fillTriangle(cx + 5, cy + 5, cx, cy + 4, cx + 4, cy); break;
        case 'stance': g.fillRect(cx - 1, cy - 6, 2, 12); g.strokeCircle(cx, cy, 5); break;
        case 'mirror': g.fillTriangle(cx - 2, cy - 6, cx + 4, cy, cx - 2, cy + 6); g.fillStyle(0x0c0a10, A); g.fillTriangle(cx - 4, cy - 4, cx + 1, cy, cx - 4, cy + 4); break;
        default: g.fillRect(cx - 2, cy - 2, 4, 4);
      }
    }

    // ---------------------------------------------------------------- choice menus inside stories
    // story step {menu: spec | fn(world, ui) -> spec}; spec = {title, items: [{label, desc, disabled,
    // on(world, ui) -> steps | null}], cancel: index (Esc picks it), width}. Steps returned by `on` run next.
    openChoice(spec) {
      const w = BC.game.world;
      const m = typeof spec === 'function' ? spec(w, this) : spec;
      const items = (m.items || []).filter(Boolean);
      BC.input.clearUi();
      const gap = 17, n = items.length, hasDesc = items.some(it => it.desc);
      const width = m.width || 236;
      const H = (m.title ? 24 : 8) + n * gap + (hasDesc ? 36 : 6);
      const dlgOn = this.dlg.visible;
      const top = Math.round(m.y != null ? m.y : Math.max(8, (dlgOn ? VH - 70 : VH) / 2 - H / 2));
      const c = { m, items, top, H, width, g: this.add.graphics().setDepth(34) };
      c.title = m.title ? this.add.bitmapText(VW / 2, top + 7, this.font, m.title, 16).setOrigin(0.5, 0).setTint(0xe6c065).setDepth(36) : null;
      c.desc = hasDesc ? this.add.bitmapText(VW / 2 - width / 2 + 12, top + H - 33, this.font9, '', 12).setTint(0xcfc6b0).setMaxWidth(width - 24).setDepth(36) : null;
      c.menu = new BC.Menu(this, items.map(it => ({ label: it.label, disabled: it.disabled, on: () => this.pickChoice(it) })), { y: top + (m.title ? 32 : 14), gap, depth: 36 });
      if (m.start != null) c.menu.i = m.start;
      this.choice = c;
      this.drawChoice();
    }
    drawChoice() {
      const c = this.choice; if (!c) return;
      c.g.clear();
      BC.drawFrame(c.g, VW / 2 - c.width / 2, c.top, c.width, c.H, 0.94);
      if (c.desc) {
        const it = c.items[c.menu.i];
        c.desc.setText(it && it.desc ? it.desc : '');
        c.g.fillStyle(0x8a7448, 0.6); c.g.fillRect(VW / 2 - c.width / 2 + 10, c.top + c.H - 38, c.width - 20, 1);
      }
    }
    pickChoice(it) {
      const s = this.story;
      this.closeChoice();
      let more = it.on ? it.on(BC.game.world, this) : null;
      if (typeof more === 'string') more = BC.STORY[more];
      if (typeof more === 'function') more = more(BC.state, s ? s.ctx : {});
      if (s && this.story === s) {
        if (Array.isArray(more) && more.length) s.steps.splice(s.i + 1, 0, ...more.filter(Boolean));
        this.nextStep();
      }
    }
    closeChoice() {
      const c = this.choice; if (!c) return;
      this.choice = null;
      c.menu.destroy(); c.g.destroy();
      if (c.title) c.title.destroy();
      if (c.desc) c.desc.destroy();
    }

    // ---------------------------------------------------------------- pause menu
    openPause() {
      if (this.paused) return;
      this.paused = true;
      BC.input.clearAll();
      if (this.area) { this.area = null; this.areaTxt.setAlpha(0); this.areaG.clear(); }
      BC.audio.muffle(true);
      BC.audio.ui('open');
      this.pauseG = this.add.graphics().setDepth(45);
      this.pauseTitle = this.add.bitmapText(VW / 2, 62, 'galmuri11b', '일시정지', 16).setOrigin(0.5).setTint(0xe6c065).setDepth(50);
      this.pauseMain();
    }
    pauseMain() {
      this.clearPausePage();
      BC.input.clearUi();
      this.pmode = 'main';
      this.pmenu = new BC.Menu(this, [
        { label: '계속', on: () => this.closePause() },
        { label: '조작법', on: () => { this.clearPausePage(); BC.input.clearUi(); this.pmode = 'controls'; this.ppage = BC.makeControlsPage(this, 60); } },
        { label: '설정', on: () => this.pauseSettings() },
        { label: '타이틀로', on: () => this.pauseQuit() },
      ], { y: 94, gap: 20, depth: 50 });
    }
    pauseSettings() {
      this.clearPausePage();
      BC.input.clearUi();
      this.pmode = 'settings';
      this.pmenu = new BC.Menu(this, [
        { label: '음악', kind: 'volume', key: 'music' },
        { label: '효과음', kind: 'volume', key: 'sfx' },
        { label: '돌아가기', on: () => { this.pauseMain(); this.pmenu.i = 2; } },
      ], { y: 100, gap: 20, depth: 50 });
    }
    pauseQuit() {
      this.clearPausePage();
      BC.input.clearUi();
      this.pmode = 'quit';
      this.ptext = this.add.bitmapText(VW / 2, 92, 'galmuri9', '마지막 휴식처까지의 진행이 기록되어 있습니다.', 12).setOrigin(0.5).setTint(0xcfc6b0).setDepth(50);
      this.pmenu = new BC.Menu(this, [
        { label: '타이틀로 나가기', on: () => this.toTitle() },
        { label: '취소', on: () => { this.pauseMain(); this.pmenu.i = 3; } },
      ], { y: 122, gap: 20, depth: 50 });
      this.pmenu.i = 1;
    }
    toTitle() {
      const gs = BC.game;
      if (gs && gs.world && gs.world.player) gs.world.player.snapshot();
      this.closePause(true);
      BC.audio.stopMusic(0.8);
      BC.audio.stopLoops();
      this.scene.stop('Game');
      this.scene.start('Title');
    }
    clearPausePage() {
      if (this.pmenu) { this.pmenu.destroy(); this.pmenu = null; }
      if (this.ppage) { this.ppage.destroy(); this.ppage = null; }
      if (this.ptext) { this.ptext.destroy(); this.ptext = null; }
    }
    closePause(silent) {
      if (!this.paused) return;
      this.paused = false;
      this.clearPausePage();
      if (this.pauseG) { this.pauseG.destroy(); this.pauseG = null; }
      if (this.pauseTitle) { this.pauseTitle.destroy(); this.pauseTitle = null; }
      BC.audio.muffle(false);
      if (!silent) BC.audio.ui('close');
      BC.input.clearAll();
    }
    updatePause(delta) {
      const g = this.pauseG;
      if (g) { g.clear(); g.fillStyle(0x07060a, 0.62); g.fillRect(0, 0, VW, VH); if (this.pmode !== 'controls') { const fw = this.pmode === 'main' ? 180 : 260; BC.drawFrame(g, VW / 2 - fw / 2, 44, fw, 136, 0.9); } }
      const menuP = BC.input.ui('menu');
      if (this.pmode === 'controls') {
        if (BC.input.ui('back') || BC.input.ui('ok') || menuP) { BC.audio.ui('back'); this.pauseMain(); this.pmenu.i = 1; }
        return;
      }
      if (menuP) { if (this.pmode === 'main') this.closePause(); else { BC.audio.ui('back'); const m = this.pmode; this.pauseMain(); this.pmenu.i = m === 'settings' ? 2 : 3; } return; }
      if (this.pmenu) {
        const r = this.pmenu.update(delta);
        if (r === 'back') { if (this.pmode === 'main') this.closePause(); else { BC.audio.ui('back'); const m = this.pmode; this.pauseMain(); this.pmenu.i = m === 'settings' ? 2 : 3; } }
      }
    }

    // ---------------------------------------------------------------- story playback
    // steps: {say, who} {letterbox} {hud} {wait: ms} {do: fn(world, ui)} {cap, capT} {until: fn} {free}
    //        {walk: who, to|dx, speed, face, nowait} {face: who, dir} {anim: who, name, hold}
    //        {cam: x|who|null, y, k} {music: id|null|'room', fade} {sfx: id|{id,vol}} {fade: 'out'|'in', t}
    //        {flag: k|[k]} {shake: [mag, ticks]} {spawn: spec} {remove: tag} {freeze: bool}
    startStory(id, ctx) {
      const src = typeof id === 'string' ? BC.STORY[id] : id;
      if (!src) { console.warn('no story', id); return; }
      const steps = typeof src === 'function' ? src(BC.state, ctx) : src;
      if (!steps || !steps.length) return;
      this.story = { steps, i: -1, block: true, letterbox: false, hideHud: false, wait: 0, ctx: ctx || {}, id };
      BC.input.clearAll();
      this.nextStep();
    }
    who(ref) {
      const w = BC.game.world;
      if (ref == null) return null;
      return w.findTag(ref);
    }
    nextStep() {
      const s = this.story;
      if (!s) return;
      s.i++;
      if (s.i >= s.steps.length) { this.endStory(); return; }
      const st = s.steps[s.i];
      s.cur = st; s.t = 0; s.wait = 0; s.walker = null; s.fading = false;
      const gs = BC.game, w = gs.world;
      if (typeof st === 'function') { st(w, this); if (this.story === s) this.nextStep(); return; }
      if (st.flag) for (const k of [].concat(st.flag)) w.game.flags[k] = true;
      if (st.unflag) for (const k of [].concat(st.unflag)) delete w.game.flags[k];
      // a numeric fade is the music fade; 'out' / 'in' is the camera fade (mfade = music fade next to a camera fade)
      if (st.music !== undefined) { const mf = typeof st.fade === 'number' ? st.fade : st.mfade; if (st.music === 'room') w.clearMusic(mf); else w.setMusic(st.music, mf); }
      if (st.sfx) { const o = typeof st.sfx === 'string' ? { id: st.sfx } : st.sfx; BC.audio.sfx(o.id, { vol: o.vol, jitter: 0, force: true }); }
      if (st.face) {
        const e = this.who(st.face);
        let d = st.dir;
        if (typeof d === 'string' || (d && typeof d === 'object')) { const o = this.who(d); d = o ? (BC.sign(o.b.x - e.b.x) || e.face) : e.face; }
        if (e && d) e.face = d;
      }
      if (st.anim) {
        const e = this.who(st.anim);
        if (e) {
          if (e === w.player) { e.script = Object.assign(e.script || {}, { anim: st.name }); e.animT = 0; }
          else { if (st.hold !== false) e.hold = st.name; if (e.play) e.play(st.name); else { e.anim = st.name; e.animT = 0; } if (e.setAnim) e.setAnim(st.name); }
        }
      }
      if (st.walk) {
        const e = this.who(st.walk);
        if (e) {
          const to = st.to != null ? st.to : e.b.x + (st.dx || 0);
          if (e === w.player) { e.script = { walkTo: to, speed: st.speed || 1.1, face: st.face || 0 }; }
          else { e.walkTo = to; e.speed = e.walkSpeed = st.speed || 1; e.faceAfter = st.faceAfter || 0; e.hold = null; }
          if (!st.nowait) s.walker = e;
        }
      }
      if (st.cam !== undefined) {
        if (st.cam === null) gs.camTarget = null;
        else {
          const e = typeof st.cam === 'number' ? null : this.who(st.cam);
          gs.camTarget = { x: e ? e.b.x : st.cam, y: st.y != null ? st.y : (e ? e.b.y : null), k: st.k || 0.06 };
        }
      }
      if (st.fade === 'out' || st.fade === 'in') {
        const cam = gs.cameras.main, t = st.t || 600;
        s.fading = true;
        if (st.fade === 'out') cam.fadeOut(t, 0, 0, 0); else cam.fadeIn(t, 0, 0, 0);
        cam.once(st.fade === 'out' ? 'camerafadeoutcomplete' : 'camerafadeincomplete', () => { if (this.story === s && s.cur === st) s.fading = false; });
      }
      if (st.shake) gs.shake(st.shake[0], st.shake[1]);
      if (st.spawn) { const sp = st.spawn; w.spawn(sp, sp.px != null ? sp.px : sp.x * BC.T + BC.T / 2, sp.py != null ? sp.py : (sp.y + 1) * BC.T, sp); }
      if (st.remove) { const e = this.who(st.remove); if (e && e !== w.player) { e.dead = true; e.remove = true; } }
      if (st.freeze !== undefined) s.freeze = !!st.freeze;
      if (st.say) this.showLine(st.who || '', st.say);
      else this.dlg.setVisible(false);
      if (st.menu) {   // a choice: the line (if any) shows at once and the panel waits for a pick
        if (st.say) { s.typing = false; this.dlgText.setText(s.full); this.dlgArrow.setVisible(false); }
        this.openChoice(st.menu);
      }
      if (st.letterbox != null) s.letterbox = st.letterbox;
      if (st.hud != null) s.hideHud = !st.hud;
      if (st.wait) s.wait = st.wait;
      if (st.do) st.do(w, this);
      if (st.cap) { this.caption.setText(st.cap).setAlpha(0); s.capT = 0; }
      s.block = st.free ? false : true;
      w.player.ctrl = !s.block;
    }
    showLine(who, text) {
      const s = this.story;
      s.full = text; s.shown = 0; s.typing = true; s.blipN = 0;
      s.pitch = 420 + ((who || '').split('').reduce((a, c) => a + c.charCodeAt(0), 0) % 7) * 40;
      this.dlg.setVisible(true);
      this.dlgText.setText(text);
      const lines = Math.max(1, Math.round(this.dlgText.getTextBounds().local.height / 16));
      this.dlgText.setText('');
      const boxH = (who ? 22 : 12) + lines * 16 + 6, y0 = VH - boxH - 8;
      const g = this.dlgBg; g.clear();
      g.fillStyle(0x0a0810, 0.9); g.fillRect(20, y0, VW - 40, boxH);
      g.lineStyle(1, 0x8a7448, 0.9); g.strokeRect(20.5, y0 + 0.5, VW - 41, boxH - 1);
      g.fillStyle(0xe6c065, 0.9); g.fillRect(20, y0, 2, 2); g.fillRect(VW - 22, y0, 2, 2); g.fillRect(20, y0 + boxH - 2, 2, 2); g.fillRect(VW - 22, y0 + boxH - 2, 2, 2);
      this.dlgName.setText(who).setPosition(30, y0 + 5);
      this.dlgText.setPosition(30, y0 + (who ? 21 : 8));
      this.dlgArrow.setPosition(VW - 34, y0 + boxH - 12).setVisible(false);
    }
    runStory(delta) {
      const s = this.story, st = s.cur, inp = BC.input;
      s.t += delta;
      if (st && st.menu) {
        const c = this.choice;
        if (!c) return;
        this.drawChoice();
        const r = c.menu.update(delta);
        if (r === 'back' && this.choice === c && c.m.cancel != null && c.items[c.m.cancel]) { BC.audio.ui('back'); this.pickChoice(c.items[c.m.cancel]); }
        return;
      }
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
          if (n > s.blipN) { for (let k = s.blipN; k < n; k++) if (k % 2 === 0 && s.full[k] !== ' ') { BC.audio.blip(s.pitch, 0.035); break; } s.blipN = n; }
          this.dlgText.setText(s.full.slice(0, n));
          if (n >= s.full.length) { s.typing = false; this.dlgArrow.setVisible(true); }
          else if (adv) { s.typing = false; this.dlgText.setText(s.full); this.dlgArrow.setVisible(true); }
          return;
        }
        this.dlgArrow.setAlpha(0.5 + 0.5 * Math.sin(s.t / 160));
        if (!adv) return;
        if (s.walker && s.walker.walkTo != null) return;
        BC.audio.blip(s.pitch * 1.3, 0.03);
        this.nextStep();
        return;
      }
      if (st && st.until) { if (st.until(BC.game.world, this)) this.nextStep(); return; }
      if (s.walker) {
        const e = s.walker, arrived = e === BC.game.world.player ? !(e.script && e.script.walkTo != null) : e.walkTo == null;
        if (!arrived) return;
        s.walker = null;
      }
      if (s.fading) return;
      if (s.wait > 0) { s.wait -= delta; if (s.wait <= 0) this.nextStep(); return; }
      this.nextStep();
    }
    endStory() {
      const s = this.story;
      this.closeChoice();
      this.story = null;
      this.dlg.setVisible(false);
      const gs = BC.game, w = gs.world;
      w.player.ctrl = true;
      if (w.player.script) w.player.script = null;
      if (w.player.state === 'idle') w.player.setState('move');
      for (const e of w.ents) if (e.enemy && e.hold && !e.keepHold) e.hold = null;
      gs.camTarget = null;
      BC.input.clearAll();
      if (s && s.ctx && s.ctx.done) s.ctx.done();
    }
  }
  BC.UIScene = UIScene;
})(typeof window !== 'undefined' ? window : globalThis);
