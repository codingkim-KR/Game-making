/* 윤슬: 새벽을 켜는 아이 — Phaser runtime (rendering, input, cutscenes, UI). Rules live in sim.js. */
(function () {
'use strict';
const S = Sim, ST = STORY, AU = YAudio, ROOMS = window.ROOMS;
const T = S.T, PW = S.PW, PH = S.PH;
const W = 640, H = 360;
const ECHO_COL = [0x8ff8e2, 0xc6a8ff, 0xffb4d8, 0x9fd8ff];
const SAVE_KEY = 'yunseul.save.v1', SET_KEY = 'yunseul.settings.v1';
const D = { GROUND: 1, TRAIL: 2, CONE: 3, ACT: 10, FG: 1000, LIGHT: 2000, GLOW: 2100, BEAM: 2200, TOP: 3000 };
const ADD = Phaser.BlendModes.ADD, MULT = Phaser.BlendModes.MULTIPLY;
const CH_NAME = { 0: '서장', 1: '1장', 2: '2장', 3: '3장', 4: '종장' };

// ------------------------------------------------------------------ persistent state
const G = {
  save: null,
  settings: { music: 0.8, sfx: 0.9, textSpeed: 1, shake: true, trails: true, keys: true, speed: 1 },
  loadSettings() { try { Object.assign(this.settings, JSON.parse(localStorage.getItem(SET_KEY) || '{}')); } catch (e) {} },
  saveSettings() { try { localStorage.setItem(SET_KEY, JSON.stringify(this.settings)); } catch (e) {} AU.setVolume('music', this.settings.music); AU.setVolume('sfx', this.settings.sfx); },
  hasSave() { try { return !!localStorage.getItem(SAVE_KEY); } catch (e) { return false; } },
  newGame() { this.save = { room: 'h1', entry: null, solved: {}, flags: {}, seen: {}, deaths: 0, rewinds: 0, start: Date.now(), play: 0 }; this.write(); },
  load() {
    try { this.save = JSON.parse(localStorage.getItem(SAVE_KEY)); } catch (e) { this.save = null; }
    if (!this.save) this.newGame();
    else if (this.save.flags && this.save.flags.hasLantern) this.save.flags.frozen = true;   // saves from before the freeze had its own flag
  },
  write() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(this.save)); } catch (e) {} },
  // best replay records per room ("방 다시 하기"): { v1: { t: seconds, rw: fewest rewinds } }, kept apart from the story save
  best() { try { return JSON.parse(localStorage.getItem('yunseul.best') || '{}') || {}; } catch (e) { return {}; } },
  setBest(b) { try { localStorage.setItem('yunseul.best', JSON.stringify(b)); } catch (e) {} },
};
window.YG = G;

// ------------------------------------------------------------------ input (keyboard + gamepad + touch)
// Physical keys by KeyboardEvent.code, for keys an input method swallowed: with the Korean IME in 한글 mode a letter key
// can arrive as keyCode 229 / key "Process" (or as a jamo such as "ㅋ"), which Phaser cannot map, but its code still says
// KeyZ. Only such events are recorded, so other layouts (AZERTY…) keep their usual mapping.
const PHYS = {};
(function () {
  const ime = e => e.keyCode === 229 || e.key === 'Process' || (e.key && e.key.length === 1 && e.key.charCodeAt(0) > 0x7f);
  window.addEventListener('keydown', e => { if (e.code && ime(e)) PHYS[e.code] = true; }, true);
  window.addEventListener('keyup', e => { if (e.code) PHYS[e.code] = false; }, true);
  window.addEventListener('blur', () => { for (const c in PHYS) PHYS[c] = false; });
})();

class Input {
  constructor(scene) {
    this.scene = scene;
    const kb = scene.input.keyboard;
    this.k = kb.addKeys('W,A,S,D,UP,DOWN,LEFT,RIGHT,Z,X,C,R,V,H,P,SPACE,ENTER,ESC,SHIFT,BACKSPACE,J,K,L');
    kb.addCapture('UP,DOWN,LEFT,RIGHT,SPACE,SHIFT');
    this.kLatch = {};
    kb.on('keydown', e => { this.kLatch[e.keyCode] = true; });   // the plugin drops its listeners when the scene shuts down
    this.prev = {};
    this.cur = {};
    this.touch = { mx: 0, my: 0, btn: {}, latch: {} };
    this.holdR = 0;
  }
  padState() {
    const gp = this.scene.input.gamepad;
    const pad = gp && gp.total ? gp.getPad(0) : null;
    if (!pad) return null;
    const b = i => !!(pad.buttons[i] && pad.buttons[i].pressed);
    const ax = pad.leftStick ? pad.leftStick.x : 0, ay = pad.leftStick ? pad.leftStick.y : 0;
    return { mx: (b(15) ? 1 : 0) - (b(14) ? 1 : 0) + (Math.abs(ax) > 0.25 ? ax : 0), my: (b(13) ? 1 : 0) - (b(12) ? 1 : 0) + (Math.abs(ay) > 0.25 ? ay : 0),
      act: b(0), flash: b(2), rewind: b(3), back: b(1), undo: b(4), fast: b(5) || b(7), retry: b(8), pause: b(9), hint: b(6) };
  }
  poll() {
    // a touch button tapped and released between two frames still counts once (its press is latched until read)
    const k = this.k, p = this.padState() || {}, t = Object.assign({}, this.touch.btn);
    for (const n in this.touch.latch) if (this.touch.latch[n]) t[n] = true;
    this.touch.latch = {};
    // a key pressed and released between two frames still counts once (its keydown is latched until read)
    const kl = this.kLatch; this.kLatch = {};
    const d = x => x.isDown || !!kl[x.keyCode], q = l => !!PHYS['Key' + l];
    const c = {
      left: d(k.LEFT) || d(k.A) || q('A'), right: d(k.RIGHT) || d(k.D) || q('D'), up: d(k.UP) || d(k.W) || q('W'), down: d(k.DOWN) || d(k.S) || q('S'),
      act: d(k.Z) || d(k.SPACE) || d(k.ENTER) || d(k.J) || q('Z') || q('J') || !!p.act || !!t.act,
      flash: d(k.X) || d(k.K) || q('X') || q('K') || !!p.flash || !!t.flash,
      rewind: d(k.C) || d(k.L) || q('C') || q('L') || !!p.rewind || !!t.rewind,
      retry: d(k.R) || q('R') || !!p.retry || !!t.retry,
      undo: d(k.V) || d(k.BACKSPACE) || q('V') || !!p.undo,
      hint: d(k.H) || q('H') || !!p.hint,
      pause: d(k.ESC) || d(k.P) || q('P') || !!p.pause || !!t.pause,
      back: d(k.ESC) || d(k.X) || q('X') || !!p.back,
      fast: d(k.SHIFT) || !!p.fast,
    };
    let mx = (c.right ? 1 : 0) - (c.left ? 1 : 0), my = (c.down ? 1 : 0) - (c.up ? 1 : 0);
    // which device spoke last decides how key names are written on screen
    if (Object.keys(p).some(n => n === 'mx' || n === 'my' ? Math.abs(p[n]) > 0.5 : p[n])) G.device = 'pad';
    else if (Object.values(k).some(x => x.isDown) || Object.values(PHYS).some(Boolean)) G.device = 'kb';
    if (p.mx || p.my) { mx += p.mx; my += p.my; }
    if (this.touch.mx || this.touch.my) { mx += this.touch.mx; my += this.touch.my; }
    c.mx = Math.max(-1, Math.min(1, mx)); c.my = Math.max(-1, Math.min(1, my));
    c.mUp = c.my < -0.5; c.mDown = c.my > 0.5; c.mLeft = c.mx < -0.5; c.mRight = c.mx > 0.5;
    // a scene's first poll treats whatever is already held as old, so the press that opened it does not act again
    this.prev = this.fresh === false ? this.cur : c; this.fresh = false; this.cur = c;
  }
  pressed(n) { return !!this.cur[n] && !this.prev[n]; }
  down(n) { return !!this.cur[n]; }
}

const fmtSecs = s => s < 60 ? `${s}초` : `${Math.floor(s / 60)}분 ${s % 60}초`;

// Key names in on-screen text follow the last thing the player touched: keyboard letters, or gamepad buttons.
const PAD_NAMES = { Z: 'A', X: 'X', C: 'Y', R: 'SELECT', V: 'LB', H: 'LT', Esc: 'START', Shift: 'RB', 방향키: '스틱' };
function keyText(s) {
  if (G.device !== 'pad' || !s) return s;
  return s.replace(/\[R\]은/g, '[SELECT]는').replace(/\[(Z|X|C|R|V|H|Esc|Shift|방향키)\]/g, (m, k) => '[' + PAD_NAMES[k] + ']');
}

// ------------------------------------------------------------------ text helpers
function fontData(scene, key) { return scene.cache.bitmapFont.get(key).data; }
function wrapText(scene, key, text, maxW) {
  const fd = fontData(scene, key);
  const adv = ch => { const c = fd.chars[ch.charCodeAt(0)]; return c ? c.xAdvance : (ch === ' ' ? 5 : 12); };
  const out = [];
  for (const para of String(text).split('\n')) {
    const words = para.split(' ');
    let line = '', w = 0;
    for (const word of words) {
      const ww = [...word].reduce((s, ch) => s + adv(ch), 0);
      const sp = line ? adv(' ') : 0;
      if (line && w + sp + ww > maxW) { out.push(line); line = word; w = ww; }
      else { line += (line ? ' ' : '') + word; w += sp + ww; }
    }
    out.push(line);
  }
  return out.join('\n');
}
function txt(scene, x, y, s, key, opt) {
  opt = opt || {};
  key = key || 'g11';
  const size = fontData(scene, key).size;
  const t = scene.add.bitmapText(x, y, key, s, size * (opt.scale || 1));
  if (opt.tint != null) t.setTint(opt.tint);
  if (opt.origin) t.setOrigin(opt.origin[0], opt.origin[1]);
  if (opt.center) t.setCenterAlign();
  if (opt.shadow !== false) t.setDropShadow(opt.sx || 1, opt.sy || 1, 0x14101e, 1);
  if (opt.depth != null) t.setDepth(opt.depth);
  return t;
}

// ================================================================== Boot
class Boot extends Phaser.Scene {
  constructor() { super('Boot'); }
  preload() {
    const g = this.add.graphics();
    const bar = (p) => { g.clear(); g.fillStyle(0x2e222f, 1).fillRect(220, 176, 200, 8); g.fillStyle(0x8ff8e2, 1).fillRect(222, 178, 196 * p, 4); };
    bar(0);
    this.load.on('progress', bar);
    this.load.atlas('atlas', 'assets/img/atlas.png', 'assets/img/atlas.json');
    this.load.bitmapFont('g11', 'fonts/galmuri11.png', 'fonts/galmuri11.xml');
    this.load.bitmapFont('g9', 'fonts/galmuri9.png', 'fonts/galmuri9.xml');
    this.load.bitmapFont('g11b', 'fonts/galmuri11b.png', 'fonts/galmuri11b.xml');
    this.load.json('roommeta', 'assets/img/rooms/rooms_meta.json');
    this.load.image('title_night', 'assets/img/title_night.png');
    this.load.image('title_dawn', 'assets/img/title_dawn.png');
    for (const id in ROOMS) {
      this.load.image('bg_' + id, 'assets/img/rooms/' + id + '_bg.png');
      this.load.image('fg_' + id, 'assets/img/rooms/' + id + '_fg.png');
    }
  }
  create() {
    G.loadSettings();
    AU.init();
    AU.setVolume('music', G.settings.music); AU.setVolume('sfx', G.settings.sfx);
    const man = window.MUSIC_MANIFEST || {};
    AU.load(man);   // in the background: a track asked for before its file arrives starts when it does
    this.scene.start('Title');
  }
}

// ================================================================== Title
class Title extends Phaser.Scene {
  constructor() { super('Title'); }
  init(data) { this.back = data || {}; this.confirmNew = false; this.credText = null; }
  create() {
    this.cameras.main.fadeIn(900, 8, 8, 16);
    let ended = false;
    try { ended = !!(JSON.parse(localStorage.getItem(SAVE_KEY) || '{}').flags || {}).ended; } catch (e) {}
    this.add.image(0, 0, ended ? 'title_dawn' : 'title_night').setOrigin(0).setScale(2);
    // sparkles on the moon path (윤슬)
    this.sparks = [];
    for (let i = 0; i < 70; i++) {
      const y = 118 + Math.pow(Math.random(), 1.6) * 60;
      const spread = 6 + (y - 118) * 0.9;
      const x = 232 + (Math.random() - 0.5) * 2 * spread;
      const s = this.add.image(x * 2, y * 2, 'atlas', Math.random() < 0.3 ? 'p_spark' : 'p_dot').setBlendMode(ADD).setScale(2).setAlpha(0);
      s.setTint(Math.random() < 0.5 ? 0xfbff86 : 0xc7dcd0);
      this.sparks.push({ s, ph: Math.random() * 6.28, sp: 0.6 + Math.random() * 1.6 });
    }
    this.logo = txt(this, 320, 92, '윤슬', 'g11b', { scale: 5, origin: [0.5, 0.5], tint: 0xfdf3d0, sx: 2, sy: 2 });
    this.sub = txt(this, 320, 142, '새벽을 켜는 아이', 'g11', { origin: [0.5, 0.5], tint: 0xc7dcd0 });
    this.logo.setAlpha(0); this.sub.setAlpha(0);
    this.tweens.add({ targets: this.logo, alpha: 1, y: 88, duration: 1800, ease: 'Sine.easeOut', delay: 300 });
    this.tweens.add({ targets: this.sub, alpha: 1, duration: 1400, delay: 1200 });
    this.input2 = new Input(this);
    this.state = 'press';
    const touch = this.sys.game.device.input.touch;
    // inside an embedded page the game may not have the keyboard yet: then a click is what starts it (and gives it the keys)
    const pressText = () => touch ? '화면을 눌러 시작' : document.hasFocus() ? 'Z 또는 Enter를 눌러 시작' : '화면을 클릭해서 시작';
    this.press = txt(this, 320, 272, pressText(), 'g11', { origin: [0.5, 0.5], tint: 0xfdf3d0 });
    const onFocus = () => { if (this.state === 'press' && this.press && this.press.scene) this.press.setText(pressText()); };
    window.addEventListener('focus', onFocus); window.addEventListener('blur', onFocus);
    this.events.once('shutdown', () => { window.removeEventListener('focus', onFocus); window.removeEventListener('blur', onFocus); });
    this.tweens.add({ targets: this.press, alpha: 0.45, duration: 1100, yoyo: true, repeat: -1, ease: 'Sine.easeInOut' });
    this.foot = txt(this, 8, 352, 'v1.0 · 음악·그림·코드 모두 직접 제작', 'g9', { origin: [0, 1], tint: 0x9a8aa8 });
    this.input.on('pointerdown', (p) => { if (this.state === 'press') this.openMenu(); });
    this.t = 0;
    this.ended = ended;
    if (this.back.roomSelect) { this.openMenu(); this.openRooms(); }
  }
  openRooms() { if (this.credText) this.credits(); this.scene.launch('RoomSelect'); this.scene.pause(); }
  openMenu() {
    AU.init(); if (AU.ctx && AU.ctx.state !== 'running') AU.ctx.resume();
    AU.music('title', { fade: 0.5, fadeIn: 2 });
    this.state = 'menu';
    this.press.destroy();
    const items = [];
    if (G.hasSave()) {
      items.push(['이어하기', () => this.start(false)]);
      // where the story save stands, bottom left over the dark island: chapter, room and play time
      try {
        const sv = JSON.parse(localStorage.getItem(SAVE_KEY)), def = ROOMS[sv.room];
        if (def && !(sv.flags || {}).ended) {
          const min = Math.max(1, Math.round((sv.play || 0) / 60000));
          this.where = txt(this, 8, 338, `이어서: ${CH_NAME[def.chapter] || ''} · ${def.name} · ${min}분`, 'g9', { origin: [0, 1], tint: 0xc7dcd0 });
        }
      } catch (e) {}
    }
    if (this.ended) items.push(['방 다시 하기', () => this.openRooms()]);
    items.push(['처음부터', () => this.start(true)]);
    items.push(['설정', () => this.scene.launch('Settings', { from: 'Title' }) && this.scene.pause()]);
    items.push(['음악실', () => { if (this.credText) this.credits(); this.scene.launch('MusicRoom'); this.scene.pause(); }]);
    items.push(['만든 이', () => this.credits()]);
    this.items = items;
    this.sel = 0;
    const gap = items.length > 5 ? 20 : 22, y0 = items.length > 5 ? 228 : 236;
    this.menuTexts = items.map((it, i) => txt(this, 320, y0 + i * gap, it[0], 'g11', { origin: [0.5, 0.5], tint: 0xc7dcd0 }));
    this.cursor = this.add.image(0, 0, 'atlas', 'cursor').setScale(2);
    this.menuTexts.forEach((t, i) => { t.setInteractive({ useHandCursor: true }); t.on('pointerdown', () => { this.sel = i; this.choose(); }); t.on('pointerover', () => { if (this.sel !== i) { this.sel = i; this.refresh(); } }); });
    this.refresh();
  }
  refresh() {
    // moving off "처음부터" takes the "are you sure?" back, so a later single press can't wipe the save
    if (this.confirmNew) {
      const k = this.items.findIndex(it => it[0] === '처음부터');
      if (k >= 0 && k !== this.sel) { this.confirmNew = false; this.menuTexts[k].setText('처음부터'); }
    }
    this.menuTexts.forEach((t, i) => t.setTint(i === this.sel ? 0xfbff86 : 0x9babb2));
    const t = this.menuTexts[this.sel];
    this.cursor.setPosition(t.x - t.width / 2 - 16, t.y);
  }
  choose() {
    AU.sfx('select');
    this.items[this.sel][1]();
  }
  start(fresh) {
    if (this.state === 'go') return;
    if (fresh && G.hasSave() && !this.confirmNew) {
      this.confirmNew = true;
      this.menuTexts[this.sel].setText('정말 처음부터? (한 번 더)');
      this.refresh();   // the cursor moves out to the longer line
      return;
    }
    this.state = 'go';
    if (fresh) G.newGame(); else G.load();
    AU.stopMusic(1.2);
    this.cameras.main.fadeOut(900, 8, 8, 16);
    this.cameras.main.once('camerafadeoutcomplete', () => {
      this.scene.start('World', { room: G.save.room, entry: G.save.entry });
    });
  }
  credits() {
    if (this.credText) { this.credText.destroy(); this.credText = null; return; }
    this.credText = txt(this, 320, 196, '기획·그림·음악·프로그래밍: Claude\n글꼴: 갈무리 (Galmuri, OFL) · 엔진: Phaser 3 (MIT)\n팔레트: Resurrect 64 (Kerrie Lake)', 'g9', { origin: [0.5, 0.5], tint: 0xc7dcd0, center: true });
  }
  update(time, dt) {
    this.t += dt / 1000;
    for (const p of this.sparks) {
      const v = Math.sin(this.t * p.sp * 2.2 + p.ph);
      p.s.setAlpha(Math.max(0, v) ** 3);
    }
    if (this.logo) this.logo.y += Math.sin(this.t * 1.1) * 0.03 * Math.min(dt, 50) / 16.67;
    this.input2.poll();
    const I = this.input2;
    if (this.state === 'press' && (I.pressed('act') || I.pressed('pause'))) this.openMenu();
    else if (this.state === 'menu') {
      if (I.pressed('mUp')) { this.sel = (this.sel + this.items.length - 1) % this.items.length; this.refresh(); AU.sfx('tick'); }
      if (I.pressed('mDown')) { this.sel = (this.sel + 1) % this.items.length; this.refresh(); AU.sfx('tick'); }
      if (I.pressed('act')) this.choose();
    }
  }
}

// ================================================================== Music room (a track shows up once the player has heard it)
const TRACK_LIST = [
  ['title', '윤슬', '타이틀'],
  ['night', '자정을 앞둔 밤', '프롤로그'],
  ['bandi', '반디', '등불 속의 불씨'],
  ['home', '등대지기의 집', '할아버지의 집'],
  ['village', '멈춘 새벽', '1장 · 마을'],
  ['boss', '깨어나는 것들', '보스'],
  ['memory', '기억', '추억 장면'],
  ['forest', '바람이 멈춘 숲', '2장 · 숲'],
  ['tower', '등대의 심장', '3장 · 등대'],
  ['final', '자정의 그림자', '최종 보스'],
  ['ending', '새벽을 켜다', '엔딩'],
];
class MusicRoom extends Phaser.Scene {
  constructor() { super('MusicRoom'); }
  create() {
    this.inp = new Input(this);
    this.closing = false;   // scene objects are reused between visits
    const heard = AU.heard();
    heard.title = 1;
    this.add.rectangle(320, 180, 640, 360, 0x0b0a14, 0.86);
    this.add.nineslice(320, 182, 'atlas', 'panel', 290, 156, 8, 8, 8, 8).setScale(2);
    txt(this, 320, 18, '음악실', 'g11b', { origin: [0.5, 0.5], tint: 0xfdf3d0 });
    this.list = TRACK_LIST.map(([key, name, where], i) => {
      const open = !!heard[key];
      const y = 54 + i * 24;
      const num = txt(this, 52, y, String(i + 1).padStart(2, '0'), 'g9', { origin: [0, 0.5], tint: 0x6f6776 });
      const t = txt(this, 76, y, open ? name : '· · ·', 'g11', { origin: [0, 0.5], tint: open ? 0xc7dcd0 : 0x6f6776 });
      t.setInteractive({ useHandCursor: true });
      t.on('pointerdown', () => { this.sel = i; this.play(); });
      return { key, name, where, open, num, t };
    });
    this.cursor = this.add.image(0, 0, 'atlas', 'cursor').setScale(2);
    // now playing: spectrum bars, title, place in the story, position in the loop
    this.bars = this.add.graphics();
    this.npName = txt(this, 456, 210, '', 'g11b', { origin: [0.5, 0.5], tint: 0xfdf3d0 });
    this.npWhere = txt(this, 456, 232, '', 'g9', { origin: [0.5, 0.5], tint: 0x9babb2 });
    this.npTime = txt(this, 456, 252, '', 'g9', { origin: [0.5, 0.5], tint: 0x9babb2 });
    this.npLayers = txt(this, 456, 280, '', 'g9', { origin: [0.5, 0.5], tint: 0x8ff8e2, center: true });
    const got = this.list.filter(r => r.open).length;
    txt(this, 456, 304, `들은 곡 ${got} / ${TRACK_LIST.length}` + (got < TRACK_LIST.length ? '  ·  이야기를 진행하면 늘어나요' : ''), 'g9', { origin: [0.5, 0.5], tint: 0x6f6776 });
    const touch = this.sys.game.device.input.touch;
    const back = txt(this, 320, 346, touch ? '곡을 누르면 듣기 · 한 번 더 누르면 악기 층 · 여기를 눌러 돌아가기' : '[Z] 듣기   [C] 악기 층 바꾸기   [Esc] 돌아가기', 'g9', { origin: [0.5, 0.5], tint: 0x9babb2 });
    back.setInteractive({ useHandCursor: true }); back.on('pointerdown', () => this.close());
    this.sel = Math.max(0, this.list.findIndex(r => r.key === (AU.cur && AU.cur.key)));
    this.playing = AU.cur ? AU.cur.key : null;
    this.layers = 3;
    this.refresh();
  }
  refresh() {
    this.list.forEach((r, i) => {
      const on = i === this.sel, now = r.key === this.playing;
      r.t.setTint(!r.open ? (on ? 0x9babb2 : 0x6f6776) : now ? 0x8ff8e2 : on ? 0xfbff86 : 0xc7dcd0);
      r.num.setTint(now ? 0x8ff8e2 : 0x6f6776);
    });
    const r = this.list[this.sel];
    this.cursor.setPosition(r.num.x - 12, r.t.y);
    const p = this.list.find(x => x.key === this.playing);
    this.npName.setText(p ? p.name : '');
    this.npWhere.setText(p ? p.where : '');
    const m = (AU.manifest || {})[this.playing] || {};
    this.npLayers.setText(m.stems ? `악기 층 ${this.layers} / ${m.stems.length}\n(게임에서는 메아리 수만큼 더해져요)` : '');
  }
  play() {
    const r = this.list[this.sel];
    if (!r.open) { AU.sfx('fizzle', { vol: 0.6 }); return; }
    if (this.playing === r.key) { this.cycleLayers(); return; }   // the playing song again: change its layers (touch has no [C])
    AU.sfx('select');
    this.playing = r.key;
    AU.setLayers(this.layers, 0.01);
    AU.music(r.key, { fade: 0.6, fadeIn: 0.8, restart: true });
    this.refresh();
  }
  cycleLayers() {
    const m = (AU.manifest || {})[this.playing] || {};
    if (m.stems) { this.layers = (this.layers + 1) % (m.stems.length + 1); AU.setLayers(this.layers, 0.25); AU.sfx('tick'); this.refresh(); }
  }
  close() {
    if (this.closing) return;
    this.closing = true;
    AU.sfx('tick');
    AU.setLayers(0, 0.3);
    AU.music('title', { fade: 0.8, fadeIn: 1.5 });
    this.scene.stop();
    this.scene.resume('Title');
  }
  update() {
    this.inp.poll();
    const I = this.inp;
    if (I.pressed('mUp')) { this.sel = (this.sel + this.list.length - 1) % this.list.length; AU.sfx('tick'); this.refresh(); }
    if (I.pressed('mDown')) { this.sel = (this.sel + 1) % this.list.length; AU.sfx('tick'); this.refresh(); }
    if (I.pressed('act')) this.play();
    if (I.pressed('rewind')) this.cycleLayers();
    if (I.pressed('pause') || I.pressed('back')) { this.close(); return; }
    // spectrum bars over a soft floor line
    const g = this.bars, lv = AU.spectrum ? AU.spectrum(28) : null;
    g.clear();
    const x0 = 344, w = 8, gap = 0, base = 184, hmax = 110;
    g.fillStyle(0x2e222f, 0.9).fillRect(x0 - 6, base + 2, 28 * (w + gap) + 12, 2);
    for (let i = 0; i < 28; i++) {
      const v = lv ? Math.pow(lv[i], 1.6) : 0;
      const h = Math.max(2, Math.round(v * hmax / 2) * 2);
      const col = ECHO_COL[Math.floor(i / 7) % 4];
      g.fillStyle(col, 0.85).fillRect(x0 + i * (w + gap), base - h, w - 2, h);
      g.fillStyle(0xfdf3d0, 0.9).fillRect(x0 + i * (w + gap), base - h - 2, w - 2, 2);
    }
    if (this.playing && AU.cur) {
      const f = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
      this.npTime.setText(`${f(AU.position())} / ${f(AU.length())}  (반복)`);
    } else this.npTime.setText(this.playing ? '' : '[Z]로 곡을 골라 들어 보세요');
  }
}

// ================================================================== Room select (after the ending: replay any puzzle room from scratch)
const REPLAY_ROOMS = ['v1', 'v2', 'v3', 'v4', 'v5', 'f1', 'f2', 'f3', 'f4', 'l1', 'l2', 'l3'];
class RoomSelect extends Phaser.Scene {
  constructor() { super('RoomSelect'); }
  create() {
    this.inp = new Input(this);
    this.leaving = false;   // scene objects are reused between visits
    this.add.rectangle(320, 180, 640, 360, 0x0b0a14, 0.86);
    this.add.nineslice(320, 182, 'atlas', 'panel', 200, 156, 8, 8, 8, 8).setScale(2);
    txt(this, 320, 18, '방 다시 하기', 'g11b', { origin: [0.5, 0.5], tint: 0xfdf3d0 });
    const best = G.best();
    this.rows = REPLAY_ROOMS.map((id, i) => {
      const def = ROOMS[id], y = 54 + i * 22 + (def.chapter - 1) * 6;
      const first = i === 0 || ROOMS[REPLAY_ROOMS[i - 1]].chapter !== def.chapter;
      const ch = txt(this, 150, y, first ? CH_NAME[def.chapter] : '', 'g9', { origin: [0, 0.5], tint: 0x9babb2 });
      const t = txt(this, 196, y, def.name + (def.boss ? '  ★' : ''), 'g11', { origin: [0, 0.5], tint: 0xc7dcd0 });
      const e = txt(this, 486, y, '메아리 ' + (def.echoes || 0), 'g9', { origin: [1, 0.5], tint: 0x6f6776 });
      const rec = best[id];
      if (rec) txt(this, 432, y, '최고 ' + fmtSecs(rec.t), 'g9', { origin: [1, 0.5], tint: 0xc9a85a });
      t.setInteractive({ useHandCursor: true });
      t.on('pointerdown', () => { this.sel = i; this.go(); });
      return { id, ch, t, e };
    });
    this.cursor = this.add.image(0, 0, 'atlas', 'cursor').setScale(2);
    const touch = this.sys.game.device.input.touch;
    const back = txt(this, 320, 346, touch ? '여기를 눌러 돌아가기' : '[Z] 시작   [Esc] 돌아가기   · 이야기 저장은 그대로 남아요', 'g9', { origin: [0.5, 0.5], tint: 0x9babb2 });
    back.setInteractive({ useHandCursor: true }); back.on('pointerdown', () => this.close());
    this.sel = 0;
    this.refresh();
  }
  refresh() {
    this.rows.forEach((r, i) => r.t.setTint(i === this.sel ? 0xfbff86 : 0xc7dcd0));
    const r = this.rows[this.sel];
    this.cursor.setPosition(r.t.x - 14, r.t.y);
  }
  go() {
    if (this.leaving) return;
    this.leaving = true;
    AU.sfx('select');
    AU.stopMusic(0.8);
    const id = this.rows[this.sel].id;
    G.load();   // the story save (flags, seen scenes) is read but not moved: a replay never writes its room into it
    this.cameras.main.fadeOut(600, 8, 8, 16);
    this.cameras.main.once('camerafadeoutcomplete', () => { this.scene.stop('Title'); this.scene.start('World', { room: id, replay: true }); });
  }
  close() {
    if (this.leaving) return;
    this.leaving = true;
    AU.sfx('tick');
    this.scene.stop();
    this.scene.resume('Title');
  }
  update() {
    this.inp.poll();
    const I = this.inp;
    if (this.leaving) return;
    if (I.pressed('mUp')) { this.sel = (this.sel + this.rows.length - 1) % this.rows.length; AU.sfx('tick'); this.refresh(); }
    if (I.pressed('mDown')) { this.sel = (this.sel + 1) % this.rows.length; AU.sfx('tick'); this.refresh(); }
    if (I.pressed('act')) this.go();
    else if (I.pressed('pause') || I.pressed('back')) this.close();
  }
}


// ================================================================== Ending (narration, credits, the spring letter)
class Ending extends Phaser.Scene {
  constructor() { super('Ending'); }
  create() {
    const cam = this.cameras.main;
    cam.fadeIn(2400, 255, 248, 232);
    this.bg = this.add.image(0, 0, 'title_dawn').setOrigin(0).setScale(2);
    this.sparks = [];
    for (let i = 0; i < 90; i++) {
      const y = 112 + Math.pow(Math.random(), 1.4) * 66;
      const spread = 8 + (y - 112) * 1.1;
      const x = 120 + (Math.random() - 0.5) * 2 * spread;
      const sp = this.add.image(x * 2, y * 2, 'atlas', Math.random() < 0.35 ? 'p_spark' : 'p_dot').setBlendMode(ADD).setScale(2).setAlpha(0).setTint(Math.random() < 0.6 ? 0xfff6c0 : 0xffffff);
      this.sparks.push({ s: sp, ph: Math.random() * 6.28, sp: 0.6 + Math.random() * 1.8 });
    }
    this.band = this.add.rectangle(320, 318, 640, 84, 0x14101e, 0.55).setAlpha(0);
    this.line = txt(this, 320, 318, '', 'g11', { origin: [0.5, 0.5], tint: 0xfdf3d0, center: true });
    this.line.setLineSpacing(6);
    this.inp = new Input(this);
    this.t = 0; this.tapped = false; this.done = false;
    this.input.on('pointerdown', () => { if (this.done) this.tapped = true; });   // phones have no buttons on this screen
    AU.music('ending', { fade: 0.5, fadeIn: 3 });
    this.run();
  }
  wait(ms) { return new Promise(r => this.time.delayedCall(ms, r)); }
  fadeTo(obj, a, ms) { return new Promise(r => this.tweens.add({ targets: obj, alpha: a, duration: ms, onComplete: r })); }
  async run() {
    await this.wait(2600);
    this.fadeTo(this.band, 1, 800);
    for (const ln of ST.ENDING) {
      this.line.setText(ln).setAlpha(0);
      await this.fadeTo(this.line, 1, 900);
      await this.wait(2600 + ln.length * 40);
      await this.fadeTo(this.line, 0, 700);
    }
    await this.fadeTo(this.band, 0, 800);
    // credits roll
    const roll = this.add.container(0, 380);
    let y = 0;
    for (const [role, name] of ST.CREDITS) {
      if (role) { roll.add(txt(this, 320, y, role, role === ST.CREDITS[0][0] ? 'g11b' : 'g9', { origin: [0.5, 0.5], tint: role === ST.CREDITS[0][0] ? 0xfdf3d0 : 0x9babb2 })); y += 18; }
      if (name) { roll.add(txt(this, 320, y, name, 'g11', { origin: [0.5, 0.5], tint: 0xffffff })); y += 34; }
      else y += 16;
    }
    const shade = this.add.rectangle(320, 180, 640, 360, 0x14101e, 1).setDepth(1).setAlpha(0);
    roll.setDepth(2);
    this.tweens.add({ targets: shade, alpha: 0.5, duration: 1200 });
    await new Promise(r => this.tweens.add({ targets: roll, y: -y - 20, duration: (y + 400) * 22, ease: 'Linear', onComplete: r }));
    // the spring letter
    this.tweens.add({ targets: shade, alpha: 0.25, duration: 900 });
    const paper = this.add.container(0, 0).setDepth(3).setAlpha(0);
    paper.add(this.add.rectangle(326, 190, 330, 270, 0x14101e, 0.45));
    paper.add(this.add.rectangle(320, 184, 330, 270, 0xf4e6c8, 1).setStrokeStyle(2, 0xc8a878));
    paper.add(this.add.rectangle(320, 184, 314, 254, 0xf8eed8, 1));
    for (let k = 0; k < 9; k++) paper.add(this.add.rectangle(320, 84 + k * 24, 290, 1, 0xd8c4a0, 0.8));
    const letter = txt(this, 180, 66, '', 'g11', { tint: 0x3e3546, shadow: false }).setDepth(4);
    letter.setLineSpacing(8);
    const season = txt(this, 320, 34, '— 봄 —', 'g11', { origin: [0.5, 0.5], tint: 0xfdf3d0 }).setAlpha(0).setDepth(4);
    await this.fadeTo(paper, 1, 900);
    this.fadeTo(season, 1, 900);
    const full = ST.LETTER;
    for (let i = 1; i <= full.length; i++) { letter.setText(full.slice(0, i)); if (full[i - 1] !== ' ' && full[i - 1] !== '\n' && i % 2) AU.blip(420); await this.wait(full[i - 1] === '\n' ? 260 : 55); }
    await this.wait(3500);
    const sv = G.save || {};
    const mins = Math.max(1, Math.round((sv.play || 0) / 60000));
    const playT = mins >= 60 ? `${Math.floor(mins / 60)}시간 ${mins % 60}분` : `${mins}분`;
    const stats = txt(this, 320, 344, `플레이 시간 ${playT} · 되감기 ${sv.rewinds || 0}번 · 다시 시작 ${sv.deaths || 0}번`, 'g9', { origin: [0.5, 0.5], tint: 0xfdf3d0 }).setAlpha(0).setDepth(4);
    const end = txt(this, 320, 330, '— 끝 —', 'g11b', { origin: [0.5, 0.5], tint: 0xffffff }).setAlpha(0).setDepth(4);
    this.fadeTo(end, 1, 1200); this.fadeTo(stats, 1, 1200);
    this.done = true;
  }
  update(time, dt) {
    this.t += dt / 1000;
    for (const p of this.sparks) p.s.setAlpha(Math.max(0, Math.sin(this.t * p.sp * 2.2 + p.ph)) ** 3);
    this.inp.poll();
    const tap = this.tapped; this.tapped = false;
    if (this.done && (this.inp.pressed('act') || this.inp.pressed('pause') || tap)) {
      this.done = false;
      AU.stopMusic(1.5);
      this.cameras.main.fadeOut(1200, 8, 8, 16);
      this.cameras.main.once('camerafadeoutcomplete', () => this.scene.start('Title'));
    }
  }
}

// ================================================================== World
class World extends Phaser.Scene {
  constructor() { super('World'); }
  init(data) {
    this.roomId = data.room || 'h1';
    this.entryArg = data.entry || null;
    this.replay = data.replay ? { start: Date.now(), ticks: 0, rewinds: 0, catches: 0 } : null;   // ticks: game time, so fast-forward is no shortcut   // post-game "방 다시 하기": a fresh copy of a solved room
    this.replayEnded = false;
    this.transitioning = false;
    this.roomTime = 0; this.roomCatches = 0; this.nudged = false; this.hintUsed = false;
    // the scene object is reused for every room: per-room state starts fresh here
    this.hintN = 0; this.holdR = 0; this.holdDone = false; this.stepPhase = -1; this.uiWasBusy = false; this.bot = null;
    this.pendAct = false; this.pendFlash = false; this.midT = 0;
    this.storyOn = {}; this.blockedAt = -1e9;
  }
  create() {
    const id = this.roomId, def = ROOMS[id];
    this.def = def;
    if (!this.replay) { G.save.room = id; G.save.entry = this.entryArg; G.write(); }
    // a reload in the middle of the prologue's first half (before the clock struck twelve) plays it again,
    // instead of leaving the house unfrozen with the door shut
    if (id === 'h1' && !this.replay && G.save.seen.prologue && !G.save.flags.frozen) delete G.save.seen.prologue;
    const cam = this.cameras.main;
    cam.setZoom(2).centerOn(PW / 2, PH / 2);
    cam.setBackgroundColor('#0b0a14');
    this.inp = new Input(this);
    if (!this.scene.isActive('UI')) this.scene.launch('UI');
    this.ui = this.scene.get('UI');
    this.meta = (this.cache.json.get('roommeta') || {})[id] || { lights: [] };

    this.add.image(0, 0, 'bg_' + id).setOrigin(0).setDepth(0);
    this.fg = this.add.image(0, 0, 'fg_' + id).setOrigin(0).setDepth(D.FG);
    this.fgKey = 'fg_' + id;

    // coming back in through this room's own way out means it was solved already (keeps its doors open)
    const ent = this.entryArg;
    if (ent && !this.replay && !G.save.solved[id] && def.solveExit) {
      const side = ent.x <= 4 ? 'w' : ent.x >= PW - 4 ? 'e' : ent.y <= 5 ? 'n' : ent.y >= PH - 3 ? 's' : null;
      if (side === def.solveExit) { G.save.solved[id] = true; G.write(); }
    }
    this.sim = new S.RoomSim(def, { solved: !this.replay && !!G.save.solved[id], flags: G.save.flags, entry: this.entryArg });
    // an entry point that is blocked (say, an old save after a map change) falls back to the room's start
    if (ent && this.sim.boxHitsSolid(this.sim.player.x, this.sim.player.y, false)) {
      this.sim.entry = { x: def.start[0] * T + 8, y: def.start[1] * T + 10, dir: def.startDir || 'd' };
      this.sim.resetLoop(true); this.sim.takeEvents();
      G.save.entry = null; G.write();
    }
    this.trailG = this.add.graphics().setDepth(D.TRAIL);
    this.coneG = this.add.graphics().setDepth(D.CONE);
    this.coneTopG = this.add.graphics().setDepth(D.GLOW + 1);   // cone outline above the darkness, so sight lines read in dark rooms
    this.beamG = this.add.graphics().setDepth(D.BEAM).setBlendMode(ADD);
    this.fxG = this.add.graphics().setDepth(D.GLOW + 1);

    this.frozenActors = {};
    this.objs = this.sim.objs.map(o => this.makeObj(o));
    this.clockG = this.add.graphics().setDepth(D.GLOW + 1);
    this.bossV = def.boss ? this.makeBossView(def.boss) : null;
    this.extraLights = null;
    // alpha mask of the over-layer (roofs, canopies) for the "behind something" silhouette
    try {
      const src = this.textures.get(this.fgKey).getSourceImage();
      const cnv = document.createElement('canvas'); cnv.width = src.width; cnv.height = src.height;
      const cx = cnv.getContext('2d'); cx.drawImage(src, 0, 0);
      const d = cx.getImageData(0, 0, src.width, src.height).data;
      this.fgMask = new Uint8Array(src.width * src.height);
      for (let i = 0; i < this.fgMask.length; i++) this.fgMask[i] = d[i * 4 + 3] > 0 ? 1 : 0;
    } catch (e) { this.fgMask = null; }
    // characters
    this.player = this.makeChar('hanui');
    this.echoSpr = [];
    this.sentSpr = [];
    this.actors = { hanui: this.player };
    // lighting
    this.ambient = Phaser.Display.Color.ValueToColor(def.ambient != null ? def.ambient : 0x6878b4);
    // after the ending the lamp room stays the way the finale left it: lit, in warm dawn light
    if (id === 'l3' && !this.replay && G.save.flags.ended) { this.ambient = Phaser.Display.Color.ValueToColor(0x5e4c6c); this.extraLights = [[PW / 2, 20, 160, 0xffe8b0, 0.9]]; }
    this.lightRT = this.add.renderTexture(0, 0, PW, PH).setOrigin(0).setDepth(D.LIGHT).setBlendMode(MULT);
    this.glows = [];
    // ambient motes (time dust, frozen in the air)
    this.motes = [];
    for (let i = 0; i < 26; i++) {
      const m = this.add.image(Math.random() * PW, Math.random() * PH, 'atlas', 'p_dot').setBlendMode(ADD).setDepth(D.GLOW).setAlpha(0);
      m.setTint(Math.random() < 0.5 ? 0x8ff8e2 : 0xc7dcd0).setScale(0.5);
      this.motes.push({ s: m, x: m.x, y: m.y, ph: Math.random() * 6.3, sp: 0.4 + Math.random() * 0.8, vx: 0, vy: 0 });
    }
    this.parts = this.add.particles(0, 0, 'atlas', { frame: ['p_dot', 'p_spark'], lifespan: 600, speed: { min: 10, max: 50 }, scale: { start: 1, end: 0 },
      alpha: { start: 1, end: 0 }, blendMode: 'ADD', emitting: false }).setDepth(D.GLOW + 2);
    this.shards = this.add.particles(0, 0, 'atlas', { frame: 'p_shard', lifespan: 700, speed: { min: 30, max: 80 }, gravityY: 120, rotate: { min: 0, max: 360 },
      alpha: { start: 1, end: 0 }, blendMode: 'ADD', emitting: false }).setDepth(D.GLOW + 2);

    this.acc = 0;
    this.tick = 0; this.animAcc = 0;
    this.cutscene = false;
    this.paused = false;
    this.lastEchoCount = 0;
    this.prompt = this.add.image(0, 0, 'atlas', 'key_z').setDepth(D.TOP).setVisible(false);
    this.bandiSpr = this.add.image(0, 0, 'atlas', 'bandi0').setDepth(D.TOP).setBlendMode(ADD).setVisible(false);
    this.lanternOn = true;
    this.syncChars(0);
    AU.setLayers(0);
    // a boss room whose boss is already beaten plays its calm tune, not the fight
    const mus = (this.sim.boss && this.sim.boss.defeated && def.calmMusic) || def.music;
    if (this.stillMidnight()) AU.stopMusic(0.6); else if (mus) AU.music(mus);
    const sc0 = ST.ROOM_ENTER[id];
    const firstCmds = sc0 && !G.save.seen[sc0] ? (ST.SCENES[sc0] || []).slice(0, 8) : [];
    if (firstCmds.some(c => c[0] === 'fadein')) cam.fadeOut(0, 8, 8, 16); else cam.fadeIn(350, 8, 8, 16);
    this.uiReady = false;
    const onUi = () => {
      this.uiReady = true;
      this.ui.attach(this);
      this.ui.roomTitle(def);
      // first-visit story
      const sc = ST.ROOM_ENTER[id];
      if (sc && !this.replay && !G.save.seen[sc]) this.time.delayedCall(10, () => this.runStory(sc));
      // a boss's after-scene that was cut short (the tab closed mid-scene) plays on the way back in,
      // so a memory is never lost and the finale always reaches the ending
      const ss = ST.ROOM_SOLVE[id];
      if (ss && !this.replay && G.save.solved[id] && !(ss === 'finale' ? G.save.flags.ended : G.save.seen[ss])) {
        // the owl is still perched, awake, so it can speak and then fly off as the scene says
        if (this.bossV && this.bossV.kind === 'owl') this.bossV.body.setVisible(true).clearTint().setFrame('owl_idle');
        this.time.delayedCall(900, () => this.runStory(ss));
      }
    };
    if (this.ui.ready) onUi(); else this.ui.events.once('uiready', onUi);
    // leaving the tab or app mid-room opens the pause menu, so coming back is never a surprise
    const onHidden = () => {
      if (this.cutscene || this.transitioning || this.bot || !this.uiReady || this.ui.busy() || (this.sim && this.sim.caught)) return;
      this.ui.openPause();
    };
    this.game.events.on('hidden', onHidden);
    this.events.once('shutdown', () => { this.ui.detach(this); this.game.events.off('hidden', onHidden); });
  }

  // ---------------------------------------------------------------- object sprites
  makeObj(o) {
    const x = o.tx * T + 8, y = o.ty * T + 8;
    const r = { o, x, y, spr: null, extra: [] };
    const img = (frame, ax, ay, depth) => this.add.image(ax, ay, 'atlas', frame).setDepth(depth != null ? depth : ay);
    switch (o.type) {
      case 'plate': r.spr = img('plate0', x, y, D.GROUND); break;
      case 'door': case 'gate': {
        if (o.style === 'gate') {
          const L = this.sim.isSolidTile(o.tx - 1, o.ty) || this.sim.terrain(o.tx - 1, o.ty) === 'F', Rr = this.sim.isSolidTile(o.tx + 1, o.ty) || this.sim.terrain(o.tx + 1, o.ty) === 'F';
          r.kind = (L && Rr) || (!this.sim.isSolidTile(o.tx, o.ty - 1) && !this.sim.isSolidTile(o.tx, o.ty + 1)) ? 'gate' : 'gatev';
          if (o.tx === 0 || o.tx === 19) r.kind = 'gatev';
          r.spr = img(r.kind + '0', x, r.kind === 'gate' ? y + 8 : y + 6, o.ty * T + 15);
        } else { r.kind = 'bars'; r.spr = img('bars0', x, y + 6, o.ty * T + 15); }
        break;
      }
      case 'bridge': r.spr = img('bridge0', x, y, D.GROUND); break;
      case 'lever': r.spr = img(o.startOn ? 'lever1' : 'lever0', x, y + 4, o.ty * T + 14); break;
      case 'brazier':
        if (o.style === 'lamp') { r.spr = img('lamp0', x, y + 6, o.ty * T + 14); r.lamp = true; }
        else { r.spr = img('brazier', x, y + 4, o.ty * T + 14); r.flame = this.add.image(x, y - 2, 'atlas', 'flame0').setDepth(D.GLOW).setBlendMode(ADD).setVisible(false); }
        break;
      case 'bell': r.spr = img('bell0', x, y + 6, o.ty * T + 14); break;
      case 'crystal': r.spr = img('crystal0', x, y + 4, o.ty * T + 14); break;
      case 'mirror': r.spr = img(o.base === '/' ? 'mirror_s' : 'mirror_b', x, y + 4, o.ty * T + 14); break;
      case 'emitter': r.spr = img('emitter_' + (o.dir || 'r'), x, y + 2, o.ty * T + 14); break;
      case 'crumble': r.spr = img('crumble0', x, y, D.GROUND); break;
      case 'vent': r.spr = img('vent', x, y, D.GROUND); break;
      case 'sign':
        if (o.sprite !== 'none') r.spr = img(o.sprite || 'sign', x + (o.ox || 0), y + 4 + (o.oy || 0), o.ty * T + 14);
        if (o.anim && !(o.stopFlag && G.save.flags[o.stopFlag])) r.anim = o.anim;
        if (o.id) this.frozenActors[o.id] = r;
        break;
      case 'npc': {
        const fr = o.sprite || 'npc_baker';
        r.spr = img(fr, x + (o.ox || 0), y + 6 + (o.oy || 0), o.ty * T + 14);
        if (o.frozenFlag ? G.save.flags[o.frozenFlag] : o.frozen !== false) { r.spr.setTint(0xb8c8ff); r.frost = true; }
        if (o.id) this.frozenActors[o.id] = r;
        if (o.kite) { r.extra.push(img('kite', x + o.kite[0], y + o.kite[1], D.FG + 1)); }
        break;
      }
      case 'deco':
        if (o.sprite && this.textures.get('atlas').has(o.sprite)) r.spr = img(o.sprite, x + (o.ox || 0), y + 6 + (o.oy || 0), o.ty * T + 14);
        if (r.spr && o.glow) r.spr.setBlendMode(ADD);
        if (o.anim && !(o.stopFlag && G.save.flags[o.stopFlag])) r.anim = o.anim;
        else if (o.anim && r.spr) r.spr.setTint(0x9fb8ff);
        if (o.id) this.frozenActors[o.id] = r;
        break;
      default: break;
    }
    return r;
  }

  makeChar(kind) {
    const sh = this.add.image(0, 0, 'atlas', 'shadow').setDepth(D.GROUND + 0.5);
    const s = this.add.image(0, 0, 'atlas', kind + '_didle');
    return { kind, s, sh, dir: 'd', walkT: 0, x: 0, y: 0, glow: null };
  }
  setCharFrame(c, dir, moving, walkT, special) {
    let fr;
    if (special) fr = special;
    else if (moving) fr = c.kind + '_' + dir + (Math.floor(walkT / 8) % 4);
    else fr = c.kind + '_' + dir + 'idle';
    if (c.s.frame.name !== fr) c.s.setFrame(fr);
  }
  placeChar(c, x, y) {
    c.x = x; c.y = y;
    c.s.setPosition(x, y + 1);
    c.s.setDepth(D.ACT + y);
    c.sh.setPosition(x, y + 1);
  }

  // ---------------------------------------------------------------- sync visuals with sim
  syncChars(dt) {
    const sim = this.sim, P = sim.player;
    if (!this.cutscene) {
      const fr = sim.caught ? null : undefined;
      this.player.dir = P.dir;
      this.setCharFrame(this.player, P.dir, P.moving, P.walkT, this.flashPose > 0 ? 'hanui_flash' : undefined);
      this.placeChar(this.player, P.x, P.y);
      this.player.s.setAlpha(sim.caught ? Math.max(0, sim.caught / 46) : 1);
      if (sim.caught) this.player.s.setTint(0x9090ff); else this.player.s.clearTint();
    }
    // echoes
    while (this.echoSpr.length < sim.echoes.length) {
      const c = this.makeChar('hanui');
      c.glow = this.add.image(0, 0, 'atlas', 'hanui_didle').setBlendMode(ADD).setDepth(D.GLOW).setAlpha(0.35);
      this.echoSpr.push(c);
    }
    while (this.echoSpr.length > sim.echoes.length) {
      const c = this.echoSpr.pop(); c.s.destroy(); c.sh.destroy(); if (c.glow) c.glow.destroy();
    }
    sim.echoes.forEach((e, i) => {
      const c = this.echoSpr[i], col = ECHO_COL[i % ECHO_COL.length];
      const f = e.rec.fl[Math.min(sim.t, e.rec.n - 1)] || 0;
      const fl = (f & 2) && sim.t < e.rec.n ? 'hanui_flash' : undefined;
      this.setCharFrame(c, e.dir || 'd', e.moving, sim.t, fl);
      this.placeChar(c, e.x, e.y);
      c.s.setTint(col);
      c.s.setAlpha(e.broken ? 0 : (e.done ? 0.6 : 0.78));
      c.sh.setAlpha(e.broken ? 0 : 0.6);
      c.glow.setFrame(c.s.frame.name).setPosition(c.s.x, c.s.y).setTint(col).setAlpha(e.broken ? 0 : 0.42 + Math.sin(this.tick * 0.08 + i) * 0.08);
    });
    // sentinels
    while (this.sentSpr.length < sim.sents.length) {
      const s = this.add.image(0, 0, 'atlas', 'sent_d0');
      const sh = this.add.image(0, 0, 'atlas', 'shadow').setDepth(D.GROUND + 0.5).setAlpha(0.8);
      this.sentSpr.push({ s, sh });
    }
    sim.sents.forEach((s, i) => {
      const sp = this.sentSpr[i];
      const dir = Math.abs(Math.cos(s.ang)) > Math.abs(Math.sin(s.ang)) ? (Math.cos(s.ang) > 0 ? 'r' : 'l') : (Math.sin(s.ang) > 0 ? 'd' : 'u');
      const f = Math.floor(this.tick / 14) % 2;
      let fr = s.state === 'stun' ? 'sent_stun' + (Math.floor(this.tick / 6) % 4) : (s.state === 'alert' || s.state === 'chase' || s.state === 'eat') ? 'sent_alert_' + dir + f : 'sent_' + dir + f;
      sp.s.setFrame(fr);
      const bob = Math.sin(this.tick * 0.07 + i * 2) * 1.2;
      sp.s.setPosition(s.x, s.y - 2 + bob).setDepth(D.ACT + s.y);
      sp.sh.setPosition(s.x, s.y + 1).setScale(1 - bob * 0.05);
    });
  }

  syncObjs() {
    const sim = this.sim;
    for (const r of this.objs) {
      const o = r.o;
      if (!r.spr) continue;
      switch (o.type) {
        case 'plate': r.spr.setFrame(o.pressed ? 'plate1' : 'plate0'); break;
        case 'door': case 'gate': {
          const f = Math.min(3, Math.floor(o.amt * 3.999));
          r.spr.setFrame(r.kind + f);
          break;
        }
        case 'bridge': r.spr.setFrame('bridge' + Math.min(3, Math.floor(o.amt * 3.999))); break;
        case 'lever': r.spr.setFrame(o.on ? 'lever1' : 'lever0'); break;
        case 'brazier':
          if (r.lamp) r.spr.setFrame(o.lit > 0 ? 'lamp' + (1 + (Math.floor(this.tick / 5) % 2)) : 'lamp0');
          else { r.flame.setVisible(o.lit > 0); if (o.lit > 0) r.flame.setFrame('flame' + (Math.floor(this.tick / 5) % 4)).setAlpha(o.lit < 60 ? 0.4 + 0.6 * ((this.tick >> 2) & 1) : 1); }
          if (r.lamp && o.lit > 0 && o.lit < 60) r.spr.setFrame((this.tick >> 2) & 1 ? 'lamp0' : 'lamp1');
          break;
        case 'bell': {
          const since = sim.t - o.rungT;
          r.spr.setFrame(since < 40 ? 'bell' + (1 + (Math.floor(since / 5) % 2)) : 'bell0');
          break;
        }
        case 'crystal': {
          // once the last boss is down every crystal keeps glowing, whoever stands in the light
          const lit = o.lit || (this.sim.bossDown && this.def.boss && this.def.boss.kind === 'midnight');
          r.spr.setFrame(lit ? 'crystal1' : 'crystal0');
          if (lit && !r.wasLit) { AU.sfx('crystal', { vol: 0.6, pan: (r.x / PW - 0.5) }); this.burst(r.x, r.y - 4, 0x8ff8e2, 6); }
          r.wasLit = lit;
          break;
        }
        case 'mirror': r.spr.setFrame(o.m === '/' ? 'mirror_s' : 'mirror_b'); break;
        case 'sign': if (r.anim) r.spr.setFrame(r.anim[Math.floor(this.tick / 30) % r.anim.length]); break;
        case 'deco': if (r.anim) r.spr.setFrame(r.anim[Math.floor(this.tick / 6) % r.anim.length]); break;
        case 'crumble': r.spr.setFrame('crumble' + o.state); if (o.state === 1) r.spr.x = r.x + ((this.tick >> 1) & 1 ? 0.5 : -0.5); else r.spr.x = r.x; break;
        default: break;
      }
    }
  }

  // ---------------------------------------------------------------- lighting
  collectLights() {
    const L = [];
    const sim = this.sim, tk = this.tick;
    const flick = (k) => 1 + Math.sin(tk * 0.23 + k) * 0.04 + Math.sin(tk * 0.61 + k * 3) * 0.03;
    for (const l of (this.meta.lights || [])) {
      const [x, y, r, kind] = l;
      if (kind === 'window') L.push([x, y, r * flick(x), 0xffb050, 0.75]);
      else if (kind === 'lamp') L.push([x, y, r, 0xff9a40, 0.5]);
      else if (kind === 'fire') L.push(G.save.flags.frozen ? [x, y, r, 0x9fd8ff, 0.6] : [x, y, r * flick(y), 0xff8a30, 0.95]);
      else if (kind === 'moon') L.push([x, y, r, 0x9fb8ff, 0.6]);
      else L.push([x, y, r * flick(x + y), 0xffc070, 0.8]);
    }
    // lantern
    const P = this.player;
    if (this.lanternOn && !sim.caught) {
      const lx = P.x + (P.dir === 'l' ? -6 : P.dir === 'r' ? 6 : P.dir === 'd' ? -6 : 5), ly = P.y - 5;
      L.push([lx, ly, 52 * flick(1.7) + (this.flashPose > 0 ? this.flashPose * 2.4 : 0), 0xffd890, 1]);
      L.push([lx, ly, 14, 0xffffff, 0.6]);
    }
    sim.echoes.forEach((e, i) => { if (!e.broken) L.push([e.x, e.y - 6, 26, ECHO_COL[i % 4], 0.55]); });
    for (const r of this.objs) {
      const o = r.o;
      if (o.type === 'brazier' && o.lit > 0) L.push([r.x, r.lamp ? r.y - 14 : r.y - 4, (r.lamp ? 60 : 50) * flick(r.x), r.lamp ? 0xffe0a0 : 0xffa040, o.lit < 60 ? 0.6 : 1]);
      else if (o.type === 'brazier' && r.lamp) L.push([r.x, r.y - 14, 10, 0x8090ff, 0.4]);
      else if (o.type === 'plate' && o.pressed) L.push([r.x, r.y, 18, 0x8ff8e2, 0.7]);
      else if (o.type === 'plate') L.push([r.x, r.y, 10, 0x30e1b9, 0.35]);
      else if (o.type === 'crystal' && o.lit) L.push([r.x, r.y - 4, 40, 0x8ff8e2, 1]);
      else if (o.type === 'emitter') L.push([r.x, r.y - 2, 30, 0xfff0c0, 0.9]);
      else if (o.type === 'bell' && sim.t - o.rungT < (o.window || 90)) L.push([r.x, r.y - 4, 34, 0xffd040, 0.9 * (1 - (sim.t - o.rungT) / (o.window || 90)) + 0.2]);
      else if ((o.type === 'door' || o.type === 'gate') && o.amt < 0.5) L.push([r.x, r.y, 10, 0x30e1b9, 0.35]);
      else if (o.type === 'npc' && r.frost) L.push([r.x, r.y, 16, 0x9fb8ff, 0.4]);
    }
    for (const s of sim.sents) {
      const al = s.state === 'alert' || s.state === 'chase';
      L.push([s.x, s.y - 8, al ? 22 : 14, al ? 0xff4040 : 0xc6a8ff, al ? 0.9 : 0.5]);
    }
    for (const seg of (sim.beams || []).flat()) {
      const [x0, y0, x1, y1] = seg, n = Math.max(1, Math.round(Math.hypot(x1 - x0, y1 - y0) / 20));
      for (let i = 0; i <= n; i++) L.push([x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, 22, 0xfff0c0, 0.55]);
    }
    if (this.bandiSpr.visible) L.push([this.bandiSpr.x, this.bandiSpr.y, 26, 0xffe080, 0.9]);
    if (this.extraLights) for (const l of this.extraLights) L.push(l);
    return L;
  }
  drawLights() {
    const rt = this.lightRT;
    rt.clear();
    rt.fill(this.ambient.color, 1);
    const L = this.collectLights();
    for (const [x, y, r, c, a] of L) rt.stamp('atlas', 'light64', x, y, { blendMode: ADD, tint: c, alpha: a, scale: r / 32 });
    // bloom-ish highlights above the light layer
    let gi = 0;
    for (const [x, y, r, c, a] of L) {
      if (r < 24 || a < 0.7) continue;
      let g = this.glows[gi];
      if (!g) { g = this.add.image(0, 0, 'atlas', 'light32').setBlendMode(ADD).setDepth(D.GLOW); this.glows.push(g); }
      g.setVisible(true).setPosition(x, y).setTint(c).setAlpha(0.16 * a).setScale(r / 40);
      gi++;
    }
    for (; gi < this.glows.length; gi++) this.glows[gi].setVisible(false);
  }

  drawCones() {
    const g = this.coneG, gt = this.coneTopG, sim = this.sim;
    g.clear(); gt.clear();
    for (const s of sim.sents) {
      if (s.state === 'stun') continue;
      const al = s.state === 'alert' || s.state === 'chase';
      const pts = [{ x: s.x, y: s.y - 4 }];
      const N = 14;
      for (let i = 0; i <= N; i++) {
        const a = s.ang - s.fov + (2 * s.fov * i) / N;
        let d = 0;
        const step = 3;
        while (d < s.range) {
          const px = s.x + Math.cos(a) * (d + step), py = s.y - 4 + Math.sin(a) * (d + step);
          const tx = Math.floor(px / T), ty = Math.floor(py / T);
          const c = sim.terrain(tx, ty);
          if (c === null || c === '#' || c === 'T' || c === 'H' || c === 'W' || c === 'K' || c === 'R') break;
          let blocked = false;
          for (const o of sim.objs) if (o.tx === tx && o.ty === ty && (o.type === 'door' || o.type === 'gate') && o.amt < 0.5) blocked = true;
          if (blocked) break;
          d += step;
        }
        pts.push({ x: s.x + Math.cos(a) * d, y: s.y - 4 + Math.sin(a) * d });
      }
      g.fillStyle(al ? 0xe83b3b : 0xfbff86, al ? 0.28 : 0.15);
      g.fillPoints(pts, true);
      gt.lineStyle(1, al ? 0xff6b6b : 0xfbff86, al ? 0.55 : 0.28);
      gt.strokePoints(pts, true);
    }
  }

  drawTrails() {
    const g = this.trailG, sim = this.sim;
    g.clear();
    if (!G.settings.trails) return;
    sim.echoes.forEach((e, i) => {
      if (e.broken) return;
      const col = ECHO_COL[i % 4], r = e.rec;
      for (let t = Math.max(0, sim.t - (sim.t % 6)) + 6; t < r.n; t += 6) {
        const a = 0.42 * (1 - Math.min(1, (t - sim.t) / 600));
        if (a <= 0.03) break;
        g.fillStyle(col, a);
        g.fillRect(Math.round(r.xs[t]) - 0.5, Math.round(r.ys[t]) - 0.5, 1, 1);
      }
      if (r.n) { g.fillStyle(col, 0.5); g.fillCircle(r.xs[r.n - 1], r.ys[r.n - 1], 2); }
    });
  }

  drawBeams() {
    const g = this.beamG, sim = this.sim;
    g.clear();
    for (const [x0, y0, x1, y1] of (sim.beams || []).flat()) {
      const w = 3 + Math.sin(this.tick * 0.3) * 0.6;
      g.lineStyle(w + 3, 0xfbb954, 0.25); g.lineBetween(x0, y0, x1, y1);
      g.lineStyle(w, 0xfff2c0, 0.8); g.lineBetween(x0, y0, x1, y1);
      g.lineStyle(1, 0xffffff, 1); g.lineBetween(x0, y0, x1, y1);
    }
  }

  // clockwork timers: gate schedules and spring-back mirrors
  drawClocks() {
    const g = this.clockG, sim = this.sim;
    g.clear();
    const sec = sim.t / 60;
    for (const r of this.objs) {
      const o = r.o;
      if (o.type === 'gate' && o.period) {
        const cx = r.x, cy = r.y - 14, R = 5, per = o.period;
        const ph = (sec % per) / per;
        g.fillStyle(0x14101e, 0.75).fillCircle(cx, cy, R + 1.5);
        g.fillStyle(0x30e1b9, o.open ? 0.95 : 0.55);
        g.slice(cx, cy, R, -Math.PI / 2 + (o.a / per) * Math.PI * 2, -Math.PI / 2 + (o.b / per) * Math.PI * 2, false).fillPath();
        const a = -Math.PI / 2 + ph * Math.PI * 2;
        g.lineStyle(1.5, 0xfdf3d0, 1).lineBetween(cx, cy, cx + Math.cos(a) * R, cy + Math.sin(a) * R);
        g.lineStyle(1, 0x9babb2, 0.9).strokeCircle(cx, cy, R + 1);
      } else if (o.type === 'mirror' && o.spring && o.m !== o.base && !sim.bossDown) {
        const left = 1 - (sim.t - o.springT) / o.spring, cx = r.x, cy = r.y - 16;
        g.fillStyle(0x14101e, 0.7).fillCircle(cx, cy, 5);
        g.fillStyle(left < 0.3 ? 0xff6b6b : 0xfbff86, 0.95);
        g.slice(cx, cy, 4, -Math.PI / 2, -Math.PI / 2 + left * Math.PI * 2, false).fillPath();
      }
    }
  }

  // between the twelfth chime and Bandi waking up: grandfather's house, time stopped, no lantern yet
  stillMidnight() { return this.roomId === 'h1' && !!G.save.flags.frozen && !G.save.flags.hasLantern; }

  // ---------------------------------------------------------------- per-frame
  update(time, delta) {
    const dt = Math.min(delta, 50);
    this.inp.poll();
    const I = this.inp;
    // animation clock in 60 Hz steps, whatever the screen's refresh rate (flames, walk cycles and blinks keep their pace)
    this.animAcc += Math.min(delta, 100);
    const ticks = Math.floor(this.animAcc / (1000 / 60)); this.tick += ticks; this.animAcc -= ticks * (1000 / 60);
    if (this.flashPose > 0) this.flashPose -= dt / 16.67;
    if (!this.uiReady) return;
    const uiBusy = this.ui.busy(), uiWasBusy = this.uiWasBusy;
    // the keyboard is somewhere else (another window, or the page around an embedded game): the room holds still until a click brings it back
    const away = this.away = !this.sys.game.device.input.touch && G.device !== 'pad' && !this.bot && !document.hasFocus();
    if (!this.replay && !away && !['pause', 'keys', 'settings'].includes(this.ui.state)) G.save.play = (G.save.play || 0) + dt;   // play time, menus excluded
    this.uiWasBusy = uiBusy;
    if (this.cutscene || this.transitioning || uiBusy || uiWasBusy) this.pendAct = this.pendFlash = false;
    if (!this.cutscene && !this.transitioning && !uiBusy && !uiWasBusy && !away) {
      if (I.pressed('pause')) { this.ui.openPause(); }
      else if (I.pressed('hint')) { this.hintUsed = true; this.showHint(); }
      else { this.gameplay(dt, I); this.footsteps(I); }
      if (I.pressed('pause') || I.pressed('hint')) this.pendAct = this.pendFlash = false;
      if (this.stillMidnight()) {   // the goal comes back if the player lingers
        this.midT = (this.midT || 0) + dt;
        if (this.midT > 25000) { this.midT = 0; this.hooks().objective('할아버지에게 가 보자'); }
      }
      // a gentle nudge toward the hint key when the player seems stuck (once per visit)
      if (!this.hintUsed && !this.nudged && (this.def.hints || []).length && !G.save.solved[this.roomId]) {
        this.roomTime = (this.roomTime || 0) + dt;
        if (this.roomTime > 100000 || (this.roomCatches || 0) >= 4) { this.nudged = true; this.ui.toast('막혔다면 [H]를 눌러 봐. 반디가 도와줄게!'); }
      }
    }
    this.updateActors(dt);
    this.syncChars(dt);
    this.syncObjs();
    this.drawTrails();
    this.drawCones();
    this.drawBeams();
    if (this.bossV) this.drawBoss();
    this.drawClocks();
    this.drawLights();
    this.updateMotes(dt);
    this.updatePrompt();
    this.updateFg();
    this.ui.hud(this);
  }

  gameplay(dt, I) {
    const sim = this.sim;
    // retry / undo / rewind (edge triggered)
    if (I.down('retry')) { this.holdR = (this.holdR || 0) + dt; if (this.holdR > 900 && !this.holdDone) { this.holdDone = true; if (sim.echoes.length) { sim.clearEchoes(); this.onEvents(); this.ui.toast('메아리를 모두 지웠어'); AU.sfx('undo'); } } }
    else { if (this.holdR > 0 && !this.holdDone) { this.pendAct = this.pendFlash = false; sim.retry(); this.onEvents(); AU.sfx('retry'); this.flashFx(0x9fb8ff); } this.holdR = 0; this.holdDone = false; }
    if (I.pressed('undo') && sim.maxEchoes) { if (sim.undoEcho()) { this.onEvents(); AU.sfx('undo'); this.ui.toast('마지막 메아리를 지웠어'); } }
    if (I.pressed('rewind') && sim.maxEchoes) {
      this.pendAct = this.pendFlash = false;
      if (sim.rewind()) this.onEvents();
      return;
    }
    // On a 120/144 Hz screen many frames run no sim tick: a press is held here until a tick uses it, never dropped
    if (I.pressed('act')) this.pendAct = true;
    if (I.pressed('flash')) this.pendFlash = true;
    const steps = I.down('fast') || this.botFast ? 4 : 1;
    this.acc += this.bot ? dt : dt * (G.settings.speed || 1);   // assist: the whole room (echoes, guards, bosses) can run slower
    let first = true;
    if (this.bot) {
      while (this.acc >= 1000 / 60) {
        this.acc -= 1000 / 60;
        for (let s = 0; s < steps; s++) {
          if (!this.bot) return;
          const r = this.bot.next();
          if (r.done) { this.bot = null; return; }
          if (r.value.rewind) sim.rewind(); else { sim.step(r.value); if (this.replay) this.replay.ticks++; }
          this.onEvents();
          if (this.transitioning || this.checkExits()) { this.bot = null; return; }
          if (this.cutscene) return;
        }
      }
      return;
    }
    while (this.acc >= 1000 / 60) {
      this.acc -= 1000 / 60;
      for (let s = 0; s < steps; s++) {
        const act = first && this.pendAct, flash = first && this.pendFlash;
        if (first) { this.pendAct = this.pendFlash = false; first = false; }
        sim.step({ mx: I.cur.mx, my: I.cur.my, act, flash });
        if (this.replay) this.replay.ticks++;
        this.onEvents();
        if (this.transitioning) return;
        if (this.checkExits()) return;
        if (this.cutscene) return;   // a talk or a closed door started a scene: the rest of this frame waits for it
      }
    }
  }

  // footsteps that follow the ground: grass, cobbles and stone floors, wooden planks
  footsteps(I) {
    const sim = this.sim, P = sim.player;
    if (!P.moving || sim.caught || this.bot || I.down('fast')) { this.stepPhase = -1; return; }
    const k = Math.floor((P.walkT - 1) / 17);
    if (k === this.stepPhase) return;
    this.stepPhase = k;
    const tx = Math.floor(P.x / T), ty = Math.floor(P.y / T), c = sim.terrain(tx, ty), theme = this.def.theme;
    let kind = theme === 'tower' ? 'stone' : theme === 'house' ? 'wood' : 'grass';
    if (c === ':' || c === '=' || sim.objs.some(o => (o.type === 'crumble' || o.type === 'bridge') && o.tx === tx && o.ty === ty)) kind = 'wood';
    else if (c === ',') kind = 'stone';
    AU.sfx('step_' + kind, { vol: { grass: 0.2, stone: 0.45, wood: 0.17 }[kind], rate: 0.92 + Math.random() * 0.16, pan: (P.x / PW - 0.5) * 0.4 });
  }

  checkExits() {
    const sim = this.sim, P = sim.player;
    if (sim.caught) return false;
    if (this.replay) {   // in a replay the room is the whole trip: its way out ends it, any other way leaves it
      const ex = sim.exitDir();
      const warp = sim.objs.some(o => o.type === 'warp' && S.tileAt(P.x, P.y)[0] === o.tx && S.tileAt(P.x, P.y)[1] === o.ty);
      if (ex && (ex === this.def.solveExit || this.def.solveExit === 'any')) { this.replayDone(); return true; }
      if (ex || warp) { this.leaveReplay(); return true; }
      return false;
    }
    // warps
    for (const o of sim.objs) {
      if (o.type !== 'warp') continue;
      const [tx, ty] = S.tileAt(P.x, P.y);
      if (tx === o.tx && ty === o.ty) {
        if (o.needFlag && !G.save.flags[o.needFlag]) {   // not yet: step back inside and say why
          P.y = (o.ty - 1) * T + 10; P.dir = 'u';
          // she says why once; walking into it again right after (say, still holding the key) only holds her back
          if (o.needText && this.time.now - this.blockedAt > 3000) {
            this.blockedAt = Infinity;   // until the line is closed
            Promise.resolve(this.runScript([['say', 'hanui', 'sad', o.needText]])).then(() => { this.blockedAt = this.time.now; });
          }
          return false;
        }
        const [ax, ay] = o.at;
        this.goto(o.to, { x: ax * T + 8, y: ay * T + 10, dir: o.dir || 'd' });
        return true;
      }
    }
    const ex = sim.exitDir();
    if (ex) {
      const to = (this.def.exits || {})[ex];
      if (!to) return false;
      if (ex === this.def.solveExit || this.def.solveExit === 'any') this.markSolved();
      const entry = { x: ex === 'e' ? 3 : ex === 'w' ? PW - 3 : P.x, y: ex === 's' ? 4 : ex === 'n' ? PH - 2 : P.y, dir: { e: 'r', w: 'l', n: 'u', s: 'd' }[ex] };
      this.goto(to, entry);
      return true;
    }
    return false;
  }
  replayDone() {
    if (this.replayEnded) return;
    this.replayEnded = true;
    this.bot = null;
    const r = this.replay, secs = Math.max(1, Math.round(r.ticks / 60));
    const all = G.best(), old = all[this.roomId], fresh = !old || secs < old.t, fewer = !old || r.rewinds < old.rw;
    all[this.roomId] = { t: fresh ? secs : old.t, rw: fewer ? r.rewinds : old.rw };
    G.setBest(all);
    const note = !old ? '첫 기록!' : fresh ? '최고 기록!' : '최고 ' + fmtSecs(old.t);
    AU.sfx('solve', { vol: 0.8 });
    this.time.delayedCall(900, async () => {
      await this.ui.card(fresh && old ? '최고 기록!' : '다시 풀었어!', `${fmtSecs(secs)} · 되감기 ${r.rewinds}번 · 붙잡힘 ${r.catches}번 · ${note}`);
      this.leaveReplay();
    });
  }
  leaveReplay() {
    if (this.transitioning) return;
    this.transitioning = true;
    AU.stopMusic(1);
    this.cameras.main.fadeOut(800, 8, 8, 16);
    this.cameras.main.once('camerafadeoutcomplete', () => { this.scene.stop('UI'); this.scene.start('Title', { roomSelect: true }); });
  }
  markSolved() {
    if (this.replay) { this.replayDone(); return; }
    if (!G.save.solved[this.roomId]) { G.save.solved[this.roomId] = true; G.write(); AU.sfx('solve', { vol: 0.8 }); }
  }

  goto(room, entry, opt) {
    if (this.transitioning) return;
    this.transitioning = true;
    AU.sfx('step', { vol: 0.4 });
    const cam = this.cameras.main;
    cam.fadeOut(opt && opt.slow ? 900 : 260, 8, 8, 16);
    cam.once('camerafadeoutcomplete', () => { this.scene.restart({ room, entry }); });
  }

  onEvents() {
    const sim = this.sim;
    for (const e of sim.takeEvents()) {
      const pan = e.x != null ? (e.x / PW - 0.5) * 1.2 : 0;
      switch (e.type) {
        case 'rewind': {
          if (this.replay) this.replay.rewinds++; else G.save.rewinds++;
          AU.sfx('rewind'); AU.tape(0.7);
          this.flashFx(0x8ff8e2);
          if (e.from) this.burst(e.from.x, e.from.y - 6, ECHO_COL[(sim.echoes.length - 1) % 4], 14);
          this.burst(sim.player.x, sim.player.y - 6, 0xffffff, 10);
          for (const m of this.motes) { m.vx += (Math.random() - 0.5) * 3; m.vy -= 2 + Math.random() * 2; }
          if (e.replaced) this.ui.toast('메아리가 가득 차서 마지막 메아리를 덮어썼어');
          AU.setLayers(sim.echoes.length);
          if (!G.save.seen.firstRewind) { G.save.seen.firstRewind = 1; this.time.delayedCall(250, () => this.runScene('firstRewind')); }
          break;
        }
        case 'retry': if (e.after === 'caught') this.flashFx(0x9fb8ff); break;
        case 'undo': case 'clear': AU.setLayers(sim.echoes.length); break;
        case 'caught':
          if (this.replay) this.replay.catches++; else G.save.deaths++;
          AU.sfx(e.reason === 'fell' ? 'fall' : 'caught');
          if (G.settings.shake) this.cameras.main.shake(180, 0.006);
          this.burst(e.x, e.y - 6, 0xc6a8ff, 16);
          this.ui.toast({ fell: '발을 헛디뎠어…', crushed: '닫히는 문에 끼었어…', spray: '물보라에 휩쓸렸어…', gaze: '부엉이의 눈길에 붙들렸어…', hand: '시곗바늘에 휩쓸렸어…', gust: '바람에 떠밀렸어…' }[e.reason] || '멈춤이에게 붙잡혔어…');
          this.roomCatches = (this.roomCatches || 0) + 1;
          break;
        case 'echoBreak': {
          AU.sfx('shatter', { pan });
          const col = ECHO_COL[e.k % 4];
          this.shards.setParticleTint ? this.shards.setParticleTint(col) : null;
          this.shards.explode(14, e.x, e.y - 6);
          this.burst(e.x, e.y - 6, col, 8);
          this.ui.toast({ fell: '메아리가 구덩이에 빠져 부서졌어', seen: '메아리가 붙잡혀 부서졌어', shadow: '메아리가 붙잡혀 부서졌어', spray: '메아리가 물보라에 부서졌어', hand: '메아리가 시곗바늘에 부서졌어', crushed: '메아리가 문에 끼어 부서졌어' }[e.reason] || '메아리의 길이 막혀서 부서졌어');
          break;
        }
        case 'plate': AU.sfx(e.on ? 'plate_on' : 'plate_off', { pan, vol: 0.7 }); break;
        case 'door': case 'gate': AU.sfx(e.open ? 'door_open' : 'door_close', { pan, vol: 0.8 }); break;
        case 'bridge': AU.sfx('bridge', { pan }); break;
        case 'lever': AU.sfx('lever', { pan }); this.burst(e.x, e.y - 6, 0xfbff86, 5); break;
        case 'mirror': AU.sfx('mirror', { pan }); break;
        case 'flash':
          if (!e.echo) { this.flashPose = 10; }
          AU.sfx('flash', { pan, vol: e.echo ? 0.5 : 0.9 });
          this.ring(e.x, e.y, e.echo ? 0x8ff8e2 : 0xfff0a0);
          break;
        case 'brazier': AU.sfx('ignite', { pan }); this.burst(e.x, e.y - 8, 0xffa040, 10); break;
        case 'brazierOut': AU.sfx('fizzle', { pan, vol: 0.6 }); break;
        case 'bell': AU.sfx('bell', { pan }); this.ring(e.x, e.y - 6, 0xffd040); break;
        case 'stun': AU.sfx('stun', { pan }); break;
        case 'spotted': AU.sfx('alert', { pan }); break;
        case 'crack': AU.sfx('crack', { pan, vol: 0.6 }); break;
        case 'crumble': AU.sfx('crumble', { pan }); this.burst(e.x, e.y, 0x9babb2, 8); break;
        case 'talk': this.talk(e.obj); break;
        case 'bossWin': this.bossWin(); break;
        case 'spray': AU.sfx('splash', { pan, vol: 0.7 }); break;
        case 'clockTick': AU.sfx('clock', { vol: e.big ? 0.6 : 0.45, rate: e.big ? 1 : 0.75 }); break;
        default: if (e.sfx) AU.sfx(e.sfx, { pan }); break;
      }
    }
  }

  burst(x, y, col, n) {
    this.parts.setParticleTint ? this.parts.setParticleTint(col) : null;
    this.parts.explode(n, x, y);
  }
  ring(x, y, col) {
    const c = this.add.circle(x, y, 4).setStrokeStyle(1.5, col, 0.9).setDepth(D.GLOW + 1).setBlendMode(ADD);
    this.tweens.add({ targets: c, radius: S.FLASH_R, alpha: 0, duration: 380, ease: 'Cubic.easeOut', onComplete: () => c.destroy(),
      onUpdate: () => c.setStrokeStyle(1.5, col, c.alpha) });
  }
  flashFx(col) {
    const c = Phaser.Display.Color.ValueToColor(col);
    this.cameras.main.flash(220, c.red, c.green, c.blue, true);
  }

  updateMotes(dt) {
    const k = dt / 16.67;
    for (const m of this.motes) {
      m.vx *= 0.96; m.vy *= 0.96;
      m.x += m.vx * k; m.y += m.vy * k;
      if (m.y < -4) m.y = PH + 4; if (m.x < -4) m.x = PW + 4; if (m.x > PW + 4) m.x = -4;
      m.s.setPosition(m.x, m.y + Math.sin(this.tick * 0.01 * m.sp + m.ph) * 1.5);
      m.s.setAlpha(Math.max(0, Math.sin(this.tick * 0.02 * m.sp + m.ph)) * 0.55);
    }
  }

  updatePrompt() {
    const sim = this.sim, P = sim.player;
    // the bubble shows exactly what [Z] would reach (same rule as the sim)
    const o = !this.cutscene && !sim.caught ? sim.actTarget(P, true) : null;
    const best = o && this.objs.find(r => r.o === o);
    if (best) {
      const x = best.x + (o.type === 'npc' || o.type === 'sign' ? (o.ox || 0) + ((o.w || 1) - 1) * 8 : 0);
      this.prompt.setVisible(true).setPosition(x, best.y - 18 + Math.sin(this.tick * 0.12) * 1.2);
    } else this.prompt.setVisible(false);
  }

  updateFg() {
    // when the player is hidden behind roofs/canopies, show a faint silhouette above them
    const P = this.player;
    let hidden = false;
    if (this.fgMask) {
      const x = Math.round(P.x), y = Math.round(P.y - 8);
      if (x >= 0 && y >= 0 && x < PW && y < PH) hidden = !!this.fgMask[y * PW + x];
    }
    if (!this.silo) this.silo = this.add.image(0, 0, 'atlas', 'hanui_didle').setDepth(D.FG + 1).setTintFill(0xffe8b0).setAlpha(0);
    this.silo.setFrame(P.s.frame.name).setPosition(P.s.x, P.s.y).setAlpha(hidden ? 0.45 : 0);
  }

  // ---------------------------------------------------------------- story & cutscenes
  showHint() {
    if (this.stillMidnight()) { this.ui.toast('침대 옆에서 [Z]를 눌러 할아버지를 살펴보자', 3000); return; }   // Bandi is not awake yet
    const hints = this.def.hints || [];
    if (!hints.length) { this.ui.toast('여기선 힌트가 필요 없어'); return; }
    this.hintN = ((this.hintN || 0) % hints.length) + 1;
    const lines = [['bandi', 'show'], ['say', 'bandi', 'normal', hints[this.hintN - 1]]];
    if (this.hintN < hints.length) lines.push(['say', 'bandi', 'normal', '([H]를 한 번 더 누르면 더 자세히 알려 줄게.)']);
    lines.push(['bandi', 'hide']);
    this.runScript(lines);
  }

  talk(obj) {
    let key = ST.TALK[obj.talk || obj.id];
    if (typeof key === 'function') key = key(G.save.flags);
    if (key) this.runScene(key);
    else if (obj.text) this.runScript([['say', 'none', '', obj.text]]);
  }

  runScene(id) { return this.runScript(ST.SCENES[id] || []); }
  // a story scene counts as seen once it has played to its last line: stopping halfway plays it again next time
  runStory(id, delay) {
    if (this.storyOn[id]) return;
    this.storyOn[id] = true;
    return this.runScript((delay ? [['wait', delay]] : []).concat(ST.SCENES[id] || [], [['call', 'seen', id]]));
  }
  async runScript(cmds) {
    if (this.cutscene) { this.queued = (this.queued || []).concat([cmds]); return; }
    this.cutscene = true;
    this.prompt.setVisible(false);
    try { for (const c of cmds) { if (!this.scene.isActive()) break; await this.exec(c); } } catch (err) { console.error(err); }
    this.cutscene = false;
    if (this.sim) { this.acc = 0; }
    if (this.queued && this.queued.length) { const n = this.queued.shift(); this.runScript(n); }
  }
  wait(ms) { return new Promise(r => this.time.delayedCall(ms, r)); }

  async exec(c) {
    const [op, ...a] = c;
    switch (op) {
      case 'say': return this.ui.say(a[0], a[1], a[2]);
      case 'narr': return this.ui.narr(a[0]);
      case 'wait': return this.wait(a[0]);
      case 'card': return this.ui.card(a[0], a[1]);
      case 'music': AU.music(a[0], { fade: a[1] != null ? a[1] : 1.2 }); return;
      case 'stopMusic': AU.stopMusic(a[0] != null ? a[0] : 1.5); return;
      case 'sfx': AU.sfx(a[0]); return;
      case 'fadeout': this.cameras.main.fadeOut(a[0] || 600, 8, 8, 16); return this.wait(a[0] || 600);
      case 'fadein': this.cameras.main.fadeIn(a[0] || 600, 8, 8, 16); return this.wait((a[0] || 600) * 0.5);
      case 'shake': if (G.settings.shake) this.cameras.main.shake(a[0] || 300, a[1] || 0.01); return;
      case 'flash': { const col = Phaser.Display.Color.ValueToColor(a[1] || 0xffffff); this.cameras.main.flash(a[0] || 300, col.red, col.green, col.blue); return; }
      case 'ambient': {
        const from = this.ambient.clone(), to = Phaser.Display.Color.ValueToColor(a[0]);
        if (!a[1]) { this.ambient = to; return; }
        return new Promise(res => this.tweens.addCounter({ from: 0, to: 100, duration: a[1], onUpdate: tw => {
          const v = Phaser.Display.Color.Interpolate.ColorWithColor(from, to, 100, tw.getValue());
          this.ambient = Phaser.Display.Color.ValueToColor(Phaser.Display.Color.GetColor(v.r, v.g, v.b));
        }, onComplete: res }));
      }
      case 'flag': G.save.flags[a[0]] = true; G.write(); return;
      case 'bandi': return this.bandi(a[0]);
      case 'emote': return this.emote(a[0], a[1]);
      case 'face': { const ac = this.actor(a[0]); if (ac) { ac.dir = a[1]; if (ac === this.player) this.sim.player.dir = a[1]; } return; }
      case 'walk': return this.walkActor(a[0], a[1], a[2]);
      case 'actor': {
        const ac = this.makeChar(a[1]);
        ac.dir = a[4] || 'd';
        this.placeChar(ac, a[2] * T + 8, a[3] * T + 10);
        this.actors[a[0]] = ac;
        return;
      }
      case 'hide': { const ac = this.actors[a[0]]; if (ac) { ac.s.destroy(); ac.sh.destroy(); delete this.actors[a[0]]; } return; }
      case 'freeze': return this.freezeActor(a[0]);
      case 'goto': this.goto(a[0], { x: a[1] * T + 8, y: a[2] * T + 10, dir: a[3] || 'd' }, { slow: true }); return this.wait(2000);
      case 'call': { const f = this.hooks()[a[0]]; if (f) return f.apply(this, a.slice(1)); return; }
      case 'tint': return;
      default: console.warn('unknown cmd', op);
    }
  }

  actor(id) {
    if (id === 'hanui') return this.player;
    return this.actors[id] || null;
  }
  walkActor(id, tx, ty) {
    const ac = this.actor(id);
    if (!ac) return;
    return new Promise(res => { ac.target = { x: tx * T + 8, y: ty * T + 10 }; ac.onArrive = res; });
  }
  updateActors(dt) {
    const k = dt / 16.67;
    for (const id in this.actors) {
      const ac = this.actors[id];
      if (ac === this.player && !this.cutscene) continue;
      if (ac.target) {
        const dx = ac.target.x - ac.x, dy = ac.target.y - ac.y, d = Math.hypot(dx, dy);
        const sp = 0.9 * k;
        if (d <= sp) {
          this.placeChar(ac, ac.target.x, ac.target.y);
          ac.target = null; ac.walkT = 0;
          if (ac === this.player) { this.sim.player.x = ac.x; this.sim.player.y = ac.y; }
          const f = ac.onArrive; ac.onArrive = null; if (f) f();
        } else {
          ac.dir = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'r' : 'l') : (dy > 0 ? 'd' : 'u');
          ac.walkT += k;
          this.placeChar(ac, ac.x + dx / d * sp, ac.y + dy / d * sp);
        }
      }
      if (this.cutscene || ac !== this.player) this.setCharFrame(ac, ac.dir, !!ac.target, ac.walkT);
    }
    if (this.cutscene && this.player) {
      // keep the sim in step with cutscene movement so play resumes from here
      this.sim.player.x = this.player.x; this.sim.player.y = this.player.y; this.sim.player.dir = this.player.dir;
      this.sim.entry = { x: this.player.x, y: this.player.y, dir: this.player.dir };
    }
  }

  emote(id, kind) {
    const ac = this.actor(id);
    if (!ac) return;
    const map = { '!': 'emo_excl', '?': 'emo_q', '…': 'emo_dots', '♪': 'emo_note', '♥': 'emo_heart' };
    const e = this.add.image(ac.x, ac.y - 24, 'atlas', map[kind] || 'emo_excl').setDepth(D.TOP);
    AU.sfx(kind === '!' ? 'alert' : 'tick', { vol: 0.5 });
    this.tweens.add({ targets: e, y: ac.y - 27, duration: 160, yoyo: true });
    return new Promise(res => this.time.delayedCall(800, () => { e.destroy(); res(); }));
  }

  bandi(mode) {
    const b = this.bandiSpr;
    if (mode === 'show') {
      const P = this.player;
      b.setVisible(true).setPosition(P.x - 6, P.y - 8).setAlpha(0);
      AU.sfx('bandi');
      return new Promise(res => this.tweens.add({ targets: b, y: P.y - 26, alpha: 1, duration: 320, ease: 'Back.easeOut', onComplete: res }));
    } else {
      const P = this.player;
      return new Promise(res => this.tweens.add({ targets: b, x: P.x - 6, y: P.y - 8, alpha: 0, duration: 260, ease: 'Sine.easeIn', onComplete: () => { b.setVisible(false); res(); } }));
    }
  }

  freezeActor(id) {
    for (const r2 of this.objs) if (r2.anim && r2.spr) { r2.anim = null; r2.spr.setFrame(r2.o.sprite); r2.spr.setTint(0x9fb8ff); }
    const r = this.frozenActors[id];
    if (r && r.spr) {
      this.tweens.addCounter({ from: 0, to: 100, duration: 900, onUpdate: tw => {
        const v = Phaser.Display.Color.Interpolate.ColorWithColor(Phaser.Display.Color.ValueToColor(0xffffff), Phaser.Display.Color.ValueToColor(0xb8c8ff), 100, tw.getValue());
        r.spr.setTint(Phaser.Display.Color.GetColor(v.r, v.g, v.b));
      } });
      r.frost = true;
      this.parts.setParticleTint ? this.parts.setParticleTint(0x9fd8ff) : null;
      this.parts.explode(16, r.x, r.y);
    }
  }

  hooks() {
    return {
      chime: () => {
        // the grandfather clock strikes midnight
        return new Promise(res => {
          let n = 0;
          const ring = () => {
            AU.sfx('chime', { vol: 0.9 - n * 0.02 });
            if (G.settings.shake && n === 11) this.cameras.main.shake(400, 0.004);
            n++;
            if (n < 12) this.time.delayedCall(n < 11 ? 620 : 900, ring); else this.time.delayedCall(1200, res);
          };
          ring();
        });
      },
      lanternWake: () => {
        AU.sfx('bandi');
        this.flashFx(0xfbff86);
        return this.bandi('show');
      },
      takeLantern: () => this.bandi('hide'),
      objective: (text) => {
        const touch = this.sys.game.device.input.touch;
        this.ui.toast(text + (touch ? '  (왼쪽 원으로 걷고 [Z]로 살펴보기)' : '  ([방향키]로 걷고 [Z]로 살펴보기)'), 6000);
      },
      faceTo: (id) => {
        const r = this.frozenActors[id], P = this.sim.player;
        if (!r || !r.spr) return;
        const dx = r.spr.x - P.x, dy = r.spr.y - P.y;
        const dir = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'r' : 'l') : (dy > 0 ? 'd' : 'u');
        P.dir = dir; if (this.player) this.player.dir = dir;
      },
      memory: (id) => this.ui.memory(id),
      allEchoes: () => new Promise(res => {
        // every echo made on the journey comes back for a moment
        const n = Math.max(6, Math.min(28, (G.save.rewinds || 0)));
        const ghosts = [];
        this.ui.toast('지금까지 남긴 메아리 ' + (G.save.rewinds || 0) + '개');
        for (let i = 0; i < n; i++) {
          const a = (i / n) * Math.PI * 2, r = 50 + (i % 3) * 16;
          const x = PW / 2 + Math.cos(a) * r * 1.5, y = 100 + Math.sin(a) * r * 0.7;
          const col = ECHO_COL[i % ECHO_COL.length];
          const g = this.add.image(x, y, 'atlas', 'hanui_uidle').setTint(col).setAlpha(0).setDepth(D.GLOW + 3).setBlendMode(ADD);
          ghosts.push(g);
          this.time.delayedCall(i * 70, () => { AU.sfx('chime', { vol: 0.25, rate: 0.9 + (i % 5) * 0.08 }); this.tweens.add({ targets: g, alpha: 0.8, duration: 300 }); });
        }
        this.time.delayedCall(n * 70 + 900, () => {
          ghosts.forEach((g, i) => this.tweens.add({ targets: g, x: PW / 2, y: 30, alpha: 0, scale: 0.4, duration: 900, delay: i * 20, ease: 'Quad.easeIn', onComplete: () => g.destroy() }));
          this.time.delayedCall(1100, res);
        });
      }),
      relight: () => new Promise(res => {
        AU.sfx('heal');
        this.cameras.main.flash(900, 255, 240, 200);
        this.extraLights = [[PW / 2, 20, 200, 0xffe8b0, 1]];
        for (let k = 0; k < 24; k++) this.time.delayedCall(k * 60, () => this.burst(PW / 2 + (Math.random() - 0.5) * 200, 20 + Math.random() * 120, 0xfff0c0, 6));
        const from = this.ambient.clone(), to = Phaser.Display.Color.ValueToColor(0xffe2c4);
        this.tweens.addCounter({ from: 0, to: 100, duration: 2600, onUpdate: tw => {
          const v = Phaser.Display.Color.Interpolate.ColorWithColor(from, to, 100, tw.getValue());
          this.ambient = Phaser.Display.Color.ValueToColor(Phaser.Display.Color.GetColor(v.r, v.g, v.b));
        }, onComplete: res });
      }),
      seen: k => { G.save.seen[k] = 1; G.write(); },
      ending: () => new Promise(() => {
        G.save.flags.ended = true; G.save.seen.finale = 1; G.save.room = 'l3'; G.write();
        AU.stopMusic(2);
        this.cameras.main.fadeOut(1800, 255, 248, 232);
        this.cameras.main.once('camerafadeoutcomplete', () => { this.scene.stop('UI'); this.scene.start('Ending'); });
      }),
      bossLeave: () => new Promise(res => {
        const v = this.bossV;
        if (!v || v.kind !== 'owl' || !v.body.visible) return res();
        AU.sfx('wind');
        let f = 0;
        const flap = this.time.addEvent({ delay: 110, loop: true, callback: () => { f ^= 1; v.body.setFrame(f ? 'owl_flap' : 'owl_idle'); } });
        this.tweens.add({ targets: v.body, y: v.body.y - 90, x: v.body.x + 30, alpha: 0, duration: 1600, ease: 'Quad.easeIn',
          onComplete: () => { flap.remove(); v.body.setVisible(false); res(); } });
        for (let k = 0; k < 10; k++) this.time.delayedCall(k * 100, () => this.burst(v.x + (Math.random() - 0.5) * 30, v.y - 10, 0xc7dcd0, 4));
      }),
    };
  }

  bossWin() {
    this.markSolved();
    this.bossDefeatFx();
    const sc = ST.ROOM_SOLVE[this.roomId];
    // the scene takes over at once (the room holds still while the boss falls), so no one can walk out before it
    if (sc && !this.replay && !G.save.seen[sc]) this.runStory(sc, 2300);
  }

  // ---------------------------------------------------------------- boss views
  makeBossView(cfg) {
    const sim = this.sim, dead = !!(sim.boss && sim.boss.defeated);
    const v = { kind: cfg.kind, cfg, gone: dead };
    v.g = this.add.graphics().setDepth(D.FG - 2);
    v.ga = this.add.graphics().setDepth(D.GLOW + 1).setBlendMode(ADD);
    if (cfg.kind === 'wave') {
      v.body = this.add.image(232, 0, 'atlas', 'wave_body').setOrigin(0, 0).setDepth(D.FG - 3);
      v.eye = this.add.image(278, 96, 'atlas', 'wave_eye_open').setDepth(D.FG - 2);
      v.eyeGlow = this.add.image(278, 96, 'atlas', 'light64').setBlendMode(ADD).setDepth(D.GLOW).setTint(0xc040ff).setAlpha(0.5).setScale(0.7);
      v.heads = cfg.lanes.map(() => this.add.image(0, 0, 'atlas', 'spray0').setDepth(D.FG - 2).setVisible(false));
      if (dead) [v.body, v.eye, v.eyeGlow].forEach(o => o.setVisible(false));
    } else if (cfg.kind === 'owl') {
      const [tx, ty] = cfg.at;
      v.x = tx * T + 8; v.y = ty * T + 8;
      v.body = this.add.image(v.x, v.y + 12, 'atlas', 'owl_idle').setDepth(v.y + 12);
      if (dead) v.body.setVisible(false); else v.body.setTint(0xd8c0ff);
      v.eyeGlow = this.add.image(v.x, v.y - 14, 'atlas', 'light64').setBlendMode(ADD).setDepth(D.GLOW).setTint(0xffa030).setAlpha(dead ? 0 : 0.35).setScale(0.6);
    } else if (cfg.kind === 'midnight') {
      const [tx, ty] = cfg.at;
      v.x = tx * T + 8; v.y = ty * T + 8;
      v.body = this.add.image(v.x, v.y + 14, 'atlas', 'shadow0').setDepth(D.CONE + 1);
      v.aura = this.add.image(v.x, v.y - 10, 'atlas', 'light64').setBlendMode(ADD).setDepth(D.GLOW).setTint(0xb040ff).setAlpha(0.45).setScale(1.4);
      if (dead) [v.body, v.aura].forEach(o => o.setVisible(false));
    }
    return v;
  }

  drawBoss() {
    const v = this.bossV, sim = this.sim, b = sim.boss, tk = this.tick, L = [];
    const hash = (n) => { const q = Math.sin(n * 12.9898 + 4.1) * 43758.5453; return q - Math.floor(q); };
    v.g.clear(); v.ga.clear();
    if (v.kind === 'wave') {
      if (!v.gone) {
        const P = sim.player;
        let ringing = 0;
        for (const o of sim.objs) if (o.type === 'bell' && sim.t - o.rungT < (o.window || 90)) ringing++;
        const ey = 96 + Phaser.Math.Clamp((P.y - 96) * 0.08, -4, 4);
        v.eye.setPosition(278 + (ringing >= 2 ? ((tk >> 1) & 1) : 0), ey).setFrame(ringing >= 2 ? 'wave_eye_half' : (tk % 240 < 8 ? 'wave_eye_half' : 'wave_eye_open'));
        v.eyeGlow.setPosition(278, ey).setAlpha(0.3 + 0.15 * Math.sin(tk * 0.07) + ringing * 0.1);
        v.body.x = 232 + (ringing >= 2 ? ((tk >> 1) & 1) : 0);
        L.push([278, ey, 44, 0xb050ff, 0.45]);
        L.push([258, 96, 70, 0x6fa0ff, 0.35]);
      }
      const lanes = (b && b.lanes) || [];
      v.heads.forEach(h => h.setVisible(false));
      lanes.forEach((ln, i) => {
        const top = ln.row * T, y = top + 8;
        if (ln.mode === 'warn') {
          const n = 5 + Math.floor(ln.k * 16), fr = Math.floor(tk / 5);
          for (let j = 0; j < n; j++) {
            const x = ln.x0 + hash(j * 7.3 + fr * 13.1 + i * 101) * (ln.x1 - ln.x0);
            const yy = top + 2 + hash(j * 3.7 + fr * 5.3 + i) * 12;
            v.ga.fillStyle(0xd8f4ff, 0.35 + 0.65 * ln.k);
            v.ga.fillRect(x - 1, yy, 3, 1); v.ga.fillRect(x, yy - 1, 1, 3);
          }
          v.g.fillStyle(0x9fd8ff, 0.06 + 0.16 * ln.k).fillRect(ln.x0, top, ln.x1 - ln.x0, T);
          if (ln.k > 0.6) L.push([ln.x1 - 6, y, 24 + ln.k * 10, 0x9fd8ff, 0.6]);
        } else if (ln.mode === 'sweep') {
          const f = ln.front, len = Math.min(90, ln.x1 - f + 30);
          for (let k = 0; k < len; k += 3) {
            const a = 0.85 * (1 - k / len);
            v.g.fillStyle(k < 10 ? 0xdff6ff : 0x5b8fe0, a).fillRect(f + 4 + k, top + 1 + (hash(k + tk) * 2 | 0), 3, T - 2 - (hash(k * 3 + tk) * 3 | 0));
            if (hash(k * 1.7 + tk * 0.3) > 0.6) v.g.fillStyle(0xffffff, a).fillRect(f + 4 + k, top + 2 + hash(k + tk * 2) * 11, 2, 1);
          }
          v.heads[i].setVisible(true).setPosition(f + 8, y).setFrame('spray' + ((tk >> 2) & 1));
          L.push([f + 6, y, 34, 0xbfe8ff, 0.8]);
          if (tk % 3 === 0) { this.parts.setParticleTint && this.parts.setParticleTint(0xdff6ff); this.parts.explode(2, f + 10, y + (hash(tk) - 0.5) * 12); }
        }
      });
    } else if (v.kind === 'owl') {
      const gz = (b && b.gaze) || null;
      if (!v.gone && b) {
        v.body.setFrame(tk % 200 < 6 ? 'owl_blink' : (b.flap ? 'owl_flap' : 'owl_idle'));
        const R = (v.cfg.gazeRange || 12) * T, hw = (v.cfg.gazeWidth || 14) * Math.PI / 180;
        const ox = v.x, oy = v.y - 4, pts = [{ x: ox, y: oy }], N = 16;
        for (let i = 0; i <= N; i++) {
          const a = b.ang - hw + (2 * hw * i) / N;
          let d = 10;
          while (d < R) {
            const px = ox + Math.cos(a) * (d + 3), py = oy + Math.sin(a) * (d + 3);
            const c = sim.terrain(Math.floor(px / T), Math.floor(py / T));
            if (c === null || c === '#' || c === 'T' || c === 'H' || c === 'W' || c === 'K' || c === 'R') break;
            d += 3;
          }
          pts.push({ x: ox + Math.cos(a) * d, y: oy + Math.sin(a) * d });
        }
        v.g.fillStyle(0xffb040, 0.2).fillPoints(pts, true);
        v.g.lineStyle(1, 0xffd080, 0.45).strokePoints(pts, true);
        for (let k = 1; k <= 4; k++) L.push([v.x + Math.cos(b.ang) * R * k / 5, v.y - 4 + Math.sin(b.ang) * R * k / 5, 22, 0xffb040, 0.5]);
        L.push([v.x, v.y - 14, 30, 0xffa030, 0.8]);
      }
    } else if (v.kind === 'midnight') {
      if (!v.gone && b) {
        v.body.setFrame('shadow' + (Math.floor(tk / 12) % 3));
        v.aura.setAlpha(0.35 + 0.1 * Math.sin(tk * 0.05));
        // the floor becomes a clock face: twelve marks just beyond the longest hand
        const hs = b.hands || [];
        const R0 = Math.max(48, ...hs.map(h => h.len)) + 6;
        for (let k = 0; k < 12; k++) {
          const a = -Math.PI / 2 + k * Math.PI / 6, big = k % 3 === 0;
          v.ga.fillStyle(big ? 0xd08cff : 0x9a6ab8, big ? 0.6 : 0.4).fillCircle(v.x + Math.cos(a) * R0, v.y + Math.sin(a) * R0, big ? 2 : 1);
        }
        for (const h of hs) {
          // where the hand will snap to next: a faint wedge that darkens as the tick approaches
          if (h.next !== h.a && h.warn > 0) {
            const w2 = h.warn * h.warn, n = 8, pts = [{ x: v.x, y: v.y }];
            for (let k = 0; k <= n; k++) { const a = h.from + (h.next - h.from) * k / n; pts.push({ x: v.x + Math.cos(a) * h.len, y: v.y + Math.sin(a) * h.len }); }
            v.g.fillStyle(0xff6bd0, 0.1 + 0.25 * w2).fillPoints(pts, true);
            v.ga.fillStyle(0xff6bd0, 0.04 + 0.12 * w2).fillPoints(pts, true);
            const gx = v.x + Math.cos(h.next) * h.len, gy = v.y + Math.sin(h.next) * h.len;
            v.ga.lineStyle(3, 0xffb0e8, 0.25 + 0.6 * w2).lineBetween(v.x + Math.cos(h.next) * 10, v.y + Math.sin(h.next) * 10, gx, gy);
          }
          const x1 = v.x + Math.cos(h.a) * h.len, y1 = v.y + Math.sin(h.a) * h.len;
          v.g.lineStyle(h.w * 2 + 2, 0x2e222f, 0.55).lineBetween(v.x, v.y, x1, y1);
          v.g.lineStyle(h.w * 2 - 2, 0x6b3e75, 0.9).lineBetween(v.x, v.y, x1, y1);
          v.ga.lineStyle(2, 0xff6bd0, 0.8).lineBetween(v.x + Math.cos(h.a) * 10, v.y + Math.sin(h.a) * 10, x1, y1);
          v.g.fillStyle(0xff9be0, 0.9).fillCircle(x1, y1, 2);
          for (let k = 1; k <= 3; k++) L.push([v.x + Math.cos(h.a) * h.len * k / 3, v.y + Math.sin(h.a) * h.len * k / 3, 18, 0xff60c0, 0.5]);
        }
        L.push([v.x, v.y - 10, 40, 0xb040ff, 0.7]);
      }
    }
    if (!v.gone || L.length) this.extraLights = L;
  }

  bossDefeatFx() {
    const v = this.bossV;
    if (!v || v.gone) return;
    v.gone = true;
    this.extraLights = null;
    AU.sfx(v.kind === 'wave' ? 'wave' : v.kind === 'owl' ? 'owl' : 'shadow');
    if (G.settings.shake) this.cameras.main.shake(900, 0.006);
    this.flashFx(0xdff6ff);
    if (v.kind === 'wave') {
      v.eye.setFrame('wave_eye_closed');
      this.tweens.add({ targets: [v.eye, v.eyeGlow], alpha: 0, duration: 900, delay: 500 });
      this.tweens.add({ targets: v.body, x: 330, alpha: 0, duration: 2000, delay: 600, ease: 'Quad.easeIn' });
      for (let k = 0; k < 14; k++) this.time.delayedCall(500 + k * 100, () => this.burst(250 + Math.random() * 40, Math.random() * PH, 0xdff6ff, 12));
    } else if (v.kind === 'owl') {
      v.body.setFrame('owl_blink').clearTint();
      this.time.delayedCall(900, () => v.body.setFrame('owl_idle'));
      this.tweens.add({ targets: v.eyeGlow, alpha: 0, duration: 800 });
      for (let k = 0; k < 8; k++) this.time.delayedCall(k * 120, () => this.burst(v.x + (Math.random() - 0.5) * 40, v.y - 10 + (Math.random() - 0.5) * 30, 0xc6a8ff, 8));
    } else if (v.kind === 'midnight') {
      this.tweens.add({ targets: [v.body, v.aura], alpha: 0, scaleX: 1.6, scaleY: 0.2, duration: 2200, ease: 'Quad.easeIn' });
      for (let k = 0; k < 20; k++) this.time.delayedCall(k * 90, () => this.burst(v.x + (Math.random() - 0.5) * 50, v.y - 20 + (Math.random() - 0.5) * 50, 0xff8ad8, 10));
    }
  }
}

// the key bar only lists what this room actually uses
function keyBarText(w, touch) {
  const sim = w.sim, def = w.def || {};
  const has = (...ts) => (sim.objs || []).some(o => ts.includes(o.type));
  const parts = [];
  if (touch) {   // on a touch screen the buttons carry the same letters; undo, hints and settings live in the ≡ menu
    if (!sim.maxEchoes) parts.push('왼쪽 원을 끌어 걷기');
    if (has('lever', 'mirror', 'npc', 'sign') || !sim.maxEchoes) parts.push('[Z] 살펴보기');
    if (has('bell', 'brazier') || (sim.sentDefs || []).some(o => !o.immune)) parts.push('[X] 등불');
    if (sim.maxEchoes) parts.push('[C] 되감기', '[R] 다시');
    else if (sim.boss || (sim.sentDefs || []).length) parts.push('[R] 다시');
    parts.push('[≡] 메뉴·힌트');
    return parts.join('  ');
  }
  if (!sim.maxEchoes) parts.push('[방향키] 걷기');
  if (has('lever', 'mirror', 'npc', 'sign') || !sim.maxEchoes) parts.push('[Z] 살펴보기');
  if (has('bell', 'brazier') || (sim.sentDefs || []).some(o => !o.immune)) parts.push('[X] 등불');
  if (sim.maxEchoes) parts.push('[C] 되감기', '[R] 다시', '[V] 메아리 지우기');
  else if (sim.boss || (sim.sentDefs || []).length) parts.push('[R] 다시');
  if ((def.hints || []).length) parts.push('[H] 힌트');
  parts.push('[Esc] 메뉴');
  if (G.device === 'pad') return keyText(parts.join('  ').replace('[방향키] 걷기', '[스틱] 걷기'));
  return parts.join('  ');
}

// ================================================================== UI overlay (HUD, dialogue, menus)
class UI extends Phaser.Scene {
  constructor() { super('UI'); }
  create() {
    this.inp = new Input(this);
    this.world = null;
    this.layer = this.add.container(0, 0).setDepth(10);
    // HUD
    this.roomName = txt(this, 10, 8, '', 'g9', { tint: 0xc7dcd0 });
    this.timer = txt(this, 630, 30, '', 'g9', { origin: [1, 0], tint: 0x9babb2 });
    this.keys = txt(this, 320, 350, '', 'g9', { origin: [0.5, 1], tint: 0x9babb2 });
    this.awayBg = this.add.rectangle(320, 150, 250, 24, 0x0b0a14, 0.8).setVisible(false);
    this.awayTip = txt(this, 320, 150, '화면을 클릭하면 이어서 할 수 있어요', 'g11', { origin: [0.5, 0.5], tint: 0xfdf3d0 }).setVisible(false);
    this.awayT = 0;
    this.slots = [];
    this.tl = null; this.tlKey = null; this.tlSim = null; this.dodge = {}; this.keyRoom = null;   // reset what a previous visit left behind
    this.toastText = txt(this, 320, 40, '', 'g11', { origin: [0.5, 0.5], tint: 0xfdf3d0 }).setAlpha(0);
    // dialogue
    this.dlg = this.add.container(0, 0).setVisible(false).setDepth(20);
    this.panel = this.add.nineslice(320, 304, 'atlas', 'panel', 312, 44, 8, 8, 8, 8).setScale(2);
    this.portrait = this.add.image(54, 304, 'atlas', 'pt_hanui_normal').setScale(2);
    this.nameBg = this.add.nineslice(70, 250, 'atlas', 'nametag', 40, 12, 4, 4, 4, 4).setScale(2).setOrigin(0, 0.5);
    this.nameText = txt(this, 80, 250, '', 'g11b', { origin: [0, 0.5], tint: 0xfdf3d0 });
    this.body = txt(this, 100, 268, '', 'g11', { tint: 0xffffff });
    this.body.setLineSpacing(4);
    this.arrow = this.add.image(606, 336, 'atlas', 'arrow').setScale(2);
    this.dlg.add([this.panel, this.portrait, this.nameBg, this.nameText, this.body, this.arrow]);
    // narration
    this.narrBg = this.add.rectangle(320, 180, 640, 360, 0x0b0a14, 0).setDepth(18);
    this.narrText = txt(this, 320, 180, '', 'g11', { origin: [0.5, 0.5], center: true, tint: 0xe8e0d0 }).setDepth(19).setAlpha(0);
    this.narrText.setLineSpacing(6);
    // chapter card
    this.cardBg = this.add.rectangle(320, 180, 640, 360, 0x0b0a14, 0).setDepth(30);
    this.cardTitle = txt(this, 320, 162, '', 'g11b', { origin: [0.5, 0.5], scale: 3, tint: 0xfdf3d0, sx: 2, sy: 2 }).setDepth(31).setAlpha(0);
    this.cardSub = txt(this, 320, 206, '', 'g11', { origin: [0.5, 0.5], tint: 0xc7dcd0 }).setDepth(31).setAlpha(0);
    // fade overlay for memories
    this.memBg = this.add.rectangle(320, 180, 640, 360, 0x1a1008, 0).setDepth(16);
    this.state = null;
    this.touchUI();
    this.ready = true;
    this.events.emit('uiready');
    this.events.once('shutdown', () => { this.ready = false; });
  }
  attach(w) { this.world = w; }
  detach(w) { if (this.world === w) this.world = null; }
  busy() { return !!this.state; }

  roomTitle(def) {
    this.roomName.setText((CH_NAME[def.chapter] || '') + ' · ' + def.name);
    this.roomName.setAlpha(0);
    this.tweens.add({ targets: this.roomName, alpha: 1, duration: 600 });
  }

  hud(w) {
    const sim = w.sim;
    this.awayT = w.away && !w.cutscene && !this.state ? this.awayT + this.game.loop.delta : 0;
    const showAway = this.awayT > 500;
    this.awayBg.setVisible(showAway); this.awayTip.setVisible(showAway);
    const n = sim.maxEchoes;
    // HUD text fades out of the way when Hanui walks underneath it (room edges are play space too)
    const P = sim.player, px = P.x * 2, py = P.y * 2 - 12;
    const under = (x0, y0, x1, y1) => px > x0 - 18 && px < x1 + 18 && py > y0 - 26 && py < y1 + 22;
    const ease = (k, hit) => { this.dodge = this.dodge || {}; const v = this.dodge[k] == null ? 1 : this.dodge[k]; return (this.dodge[k] = v + ((hit ? 0.22 : 1) - v) * 0.15); };
    const rx = this.sys.game.device.input.touch ? 578 : 630;   // leave the corner to the touch menu button
    const aTop = ease('top', under(rx - Math.max(n * 18 + 8, 124), 0, rx + 10, sim.echoes.length ? 66 : 40));
    const aKeys = ease('keys', under(320 - this.keys.width / 2, 340, 320 + this.keys.width / 2, 352));
    const aName = ease('name', under(0, 0, 14 + this.roomName.width, 22));
    while (this.slots.length < n) this.slots.push(this.add.image(0, 0, 'atlas', 'echo_empty').setScale(2));
    this.slots.forEach((s, i) => {
      s.setVisible(i < n && !w.cutscene);
      if (i >= n) return;
      s.setPosition(rx - (n - 1 - i) * 18 - 6, 16);
      const e = sim.echoes[i];
      if (e) { s.setFrame(e.broken ? 'echo_used' : 'echo_full').setTint(ECHO_COL[i % 4]).setAlpha((e.broken ? 0.6 : 1) * aTop); }
      else s.setFrame('echo_empty').clearTint().setAlpha(0.9 * aTop);
    });
    const show = !w.cutscene && n > 0;
    this.timer.setVisible(show).setText(show ? (sim.t / 60).toFixed(1) + '초' : '').setAlpha(aTop).setX(rx);
    this.drawTimeline(w, rx, aTop, show);
    if (this.keyRoom !== w.roomId || this.keyDev !== G.device) { this.keyRoom = w.roomId; this.keyDev = G.device; this.keyLine = keyBarText(w, this.sys.game.device.input.touch); }
    this.keys.setVisible(!w.cutscene && G.settings.keys).setText(this.keyLine).setAlpha(aKeys);
    this.roomName.setVisible(!w.cutscene);
    if (!this.tweens.isTweening(this.roomName)) this.roomName.setAlpha(aName);
  }

  // a small timeline under the clock: when each echo acts (tick) or flashes (tall tick), where it stops (bar),
  // and the current attempt's own actions (light ticks below). Makes the "all at the same moment" puzzles readable.
  drawTimeline(w, rx, alpha, show) {
    const g = this.tl || (this.tl = this.add.graphics());
    g.clear();
    const sim = w.sim;
    if (!show || !sim.echoes.length) return;
    const key = w.roomId + ':' + sim.echoes.map(e => e.id).join(',');
    if (this.tlKey !== key || this.tlSim !== sim) {
      this.tlKey = key; this.tlSim = sim;
      this.tlMarks = sim.echoes.map(e => { const r = e.rec, out = []; for (let t = 0; t < r.n; t++) if (r.fl[t] & 3) out.push([t, r.fl[t] & 3]); return { n: r.n, out }; });
    }
    const span = Math.max(600, sim.t + 60, ...this.tlMarks.map(m => m.n + 30));
    const W = 120, x0 = rx - W, y = 46;
    const X = t => Math.round(x0 + (t / span) * W);
    const lanes = this.tlMarks.length, py = y + lanes * 4 + 1, bot = py + 4;
    g.fillStyle(0x14101e, 0.62 * alpha).fillRect(x0 - 3, y - 4, W + 6, bot - y + 7);
    for (let sec = 0; sec * 60 <= span; sec++) g.fillStyle(0x6f6776, (sec % 5 ? 0.6 : 1) * alpha).fillRect(X(sec * 60), bot, 1, sec % 5 ? 1 : 2);
    this.tlMarks.forEach((m, k) => {
      const ly = y + k * 4, broken = sim.echoes[k] && sim.echoes[k].broken;
      g.fillStyle(ECHO_COL[k % 4], (broken ? 0.3 : 0.5) * alpha).fillRect(x0, ly + 1, X(m.n) - x0, 1);
      g.fillStyle(ECHO_COL[k % 4], (broken ? 0.4 : 1) * alpha);
      for (const [t, f] of m.out) { if (f & 2) g.fillRect(X(t) - 1, ly - 1, 3, 4); else g.fillRect(X(t) - 1, ly, 2, 3); }
    });
    const r = sim.run;
    g.fillStyle(0xfdf3d0, 0.95 * alpha);
    for (let t = 0; t < r.n; t++) if (r.fl[t] & 3) g.fillRect(X(t) - 1, py, 2, 3);
    g.fillStyle(0xffffff, alpha).fillRect(X(sim.t), y - 4, 1, bot - y + 6);
  }

  toast(s, ms) {
    this.toastText.setText(keyText(s)).setAlpha(1).setY(44);
    this.tweens.killTweensOf(this.toastText);
    this.tweens.add({ targets: this.toastText, alpha: 0, y: 38, delay: ms || 1500, duration: 500 });
  }

  // ---- dialogue
  say(who, expr, text) {
    text = keyText(text);
    return new Promise(res => {
      this.state = 'say';
      this.dlg.setVisible(true);
      const hasPt = who && who !== 'none' && this.textures.get('atlas').has('pt_' + who + '_' + (expr || 'normal'));
      const ptKey = hasPt ? 'pt_' + who + '_' + (expr || 'normal') : (who === 'shadow' ? 'pt_shadow' : null);
      this.portrait.setVisible(!!ptKey);
      if (ptKey) this.portrait.setFrame(ptKey);
      const name = ST.NAMES[who] || '';
      this.nameBg.setVisible(!!name); this.nameText.setVisible(!!name).setText(name);
      if (name) this.nameBg.setSize(Math.max(24, (this.nameText.width + 20) / 2), 12);
      const x0 = ptKey ? 100 : 36;
      this.body.setX(x0);
      this.full = wrapText(this, 'g11', text, 600 - x0);
      this.shown = 0;
      this.voice = ST.VOICE[who] || 500;
      this.body.setText('');
      this.arrow.setVisible(false);
      this.onDone = res;
      this.charT = 0;
      AU.muffle(false);
      this.dlg.setAlpha(0);
      this.tweens.add({ targets: this.dlg, alpha: 1, duration: 120 });
    });
  }
  narr(text) {
    return new Promise(res => {
      this.state = 'narr';
      this.narrText.setText(text);
      this.tweens.add({ targets: this.narrBg, fillAlpha: 0.7, duration: 500 });
      this.tweens.add({ targets: this.narrText, alpha: 1, duration: 900 });
      this.onDone = () => {
        this.tweens.add({ targets: this.narrBg, fillAlpha: 0, duration: 500 });
        this.tweens.add({ targets: this.narrText, alpha: 0, duration: 400, onComplete: res });
      };
      this.narrReady = 0;
    });
  }
  card(title, sub) {
    return new Promise(res => {
      this.state = 'card';
      this.cardTitle.setText(title); this.cardSub.setText(sub || '');
      AU.sfx('card');
      this.tweens.add({ targets: this.cardBg, fillAlpha: 0.85, duration: 600 });
      this.tweens.add({ targets: [this.cardTitle, this.cardSub], alpha: 1, duration: 900, delay: 300 });
      this.time.delayedCall(2900, () => {
        this.tweens.add({ targets: [this.cardTitle, this.cardSub], alpha: 0, duration: 700 });
        this.tweens.add({ targets: this.cardBg, fillAlpha: 0, duration: 900, delay: 300, onComplete: () => { this.state = null; res(); } });
      });
    });
  }
  memory(id) {
    // warm sepia overlay + the memory dialogue; returns when done
    return new Promise(async res => {
      this.tweens.add({ targets: this.memBg, fillAlpha: 0.72, duration: 900 });
      await new Promise(r => this.time.delayedCall(900, r));
      const w = this.world;
      for (const c of (ST.SCENES[id] || [])) { if (w) await w.exec(c); }
      this.tweens.add({ targets: this.memBg, fillAlpha: 0, duration: 900, onComplete: res });
    });
  }

  update(time, dt) {
    this.inp.poll();
    const I = this.inp;
    const tap = this.tapAct; this.tapAct = false;
    if (this.state === 'say') {
      const speed = [0.5, 1, 2][G.settings.textSpeed != null ? G.settings.textSpeed : 1] || 1;
      const ff = I.down('fast');   // hold Shift to fast-forward dialogue
      if (this.shown < this.full.length) {
        if (ff) this.charT = 1e9;
        this.charT += dt * 0.045 * speed;
        let adv = false;
        while (this.charT >= 1 && this.shown < this.full.length) {
          this.charT -= 1;
          const ch = this.full[this.shown++];
          if (ch !== ' ' && ch !== '\n' && this.shown % 2 === 1) adv = true;
          if (ch === '.' || ch === '?' || ch === '!' || ch === '…' || ch === ',') this.charT -= 4;
        }
        if (adv) AU.blip(this.voice * (0.95 + Math.random() * 0.1), 0.06);
        this.body.setText(this.full.slice(0, this.shown));
        if (I.pressed('act') || tap) { this.shown = this.full.length; this.body.setText(this.full); }
      } else {
        this.arrow.setVisible(true).setY(336 + (Math.floor(time / 300) % 2));
        this.ffT = ff ? (this.ffT || 0) + dt : 0;
        if (I.pressed('act') || I.pressed('back') || tap || this.ffT > 260) {
          this.ffT = 0;
          AU.sfx('tick', { vol: 0.5 });
          this.state = null;
          this.dlg.setVisible(false);
          const f = this.onDone; this.onDone = null; if (f) f();
        }
      }
    } else if (this.state === 'narr') {
      this.narrReady += dt;
      if (this.narrReady > 600 && (I.pressed('act') || I.pressed('back') || tap || (I.down('fast') && this.narrReady > 900))) { this.state = null; const f = this.onDone; this.onDone = null; f && f(); }
    } else if (this.state === 'pause') this.pauseUpdate(I);
    else if (this.state === 'keys') { this.keyT += dt; if (this.keyT > 200 && (I.pressed('act') || I.pressed('pause') || I.pressed('back') || tap)) { AU.sfx('tick'); this.closeKeys(); } }
  }

  // ---- pause menu
  openPause() {
    this.state = 'pause';
    this.pauseFrame = this.game.loop.frame;   // the key that opened it must not also act on it
    AU.muffle(true);
    AU.sfx('pause');
    this.pbg = this.add.rectangle(320, 180, 640, 360, 0x0b0a14, 0.72).setDepth(40);
    this.ppanel = this.add.nineslice(320, 180, 'atlas', 'panel', 110, 92, 8, 8, 8, 8).setScale(2).setDepth(41);
    this.pitems = [
      ['계속하기', () => this.closePause()],
      ['힌트 듣기', () => { this.closePause(); if (this.world) { this.world.hintUsed = true; this.world.showHint(); } }],
      ['조작법', () => { this.closePause(); this.openKeys(); }],
      ['마지막 메아리 지우기', () => { const w = this.world; this.closePause(); if (w && w.sim.undoEcho()) { w.onEvents(); AU.sfx('undo'); this.toast('마지막 메아리를 지웠어'); } }, 'echo'],
      ['메아리 모두 지우기', () => { const w = this.world; this.closePause(); if (w && w.sim.echoes.length) { w.sim.clearEchoes(); w.onEvents(); AU.sfx('undo'); this.toast('메아리를 모두 지웠어'); } }, 'echo'],
      ['설정', () => { this.closePause(); this.scene.launch('Settings', { from: 'UI' }); this.state = 'settings'; }],
      ['타이틀로', () => { this.closePause(); AU.stopMusic(0.8); const w = this.world; this.scene.stop('World'); this.scene.stop('UI'); this.scene.start('Title'); }],
    ];
    const w = this.world;
    if (!(w && w.sim && w.sim.maxEchoes)) this.pitems = this.pitems.filter(it => it[2] !== 'echo');
    if (!(w && w.def && (w.def.hints || []).length)) this.pitems = this.pitems.filter(it => it[0] !== '힌트 듣기');
    this.psel = 0;
    const gap = this.pitems.length > 6 ? 25 : 28, y0 = 180 - ((this.pitems.length - 1) * gap) / 2;
    this.ptexts = this.pitems.map((it, i) => txt(this, 320, y0 + i * gap, it[0], 'g11', { origin: [0.5, 0.5] }).setDepth(42));
    this.ptitle = txt(this, 320, 82, '잠시 멈춤', 'g9', { origin: [0.5, 0.5], tint: 0x9babb2 }).setDepth(42);
    this.ptexts.forEach((t, i) => { t.setInteractive(); t.on('pointerdown', () => { this.psel = i; this.pitems[i][1](); }); });
    this.prefresh();
  }
  prefresh() { this.ptexts.forEach((t, i) => t.setTint(i === this.psel ? 0xfbff86 : 0xc7dcd0)); }
  pauseUpdate(I) {
    if (this.game.loop.frame === this.pauseFrame) return;
    if (I.pressed('mUp')) { this.psel = (this.psel + this.pitems.length - 1) % this.pitems.length; this.prefresh(); AU.sfx('tick'); }
    if (I.pressed('mDown')) { this.psel = (this.psel + 1) % this.pitems.length; this.prefresh(); AU.sfx('tick'); }
    if (I.pressed('act')) { AU.sfx('select'); this.pitems[this.psel][1](); }
    else if (I.pressed('pause') || I.pressed('back')) { AU.sfx('tick'); this.closePause(); }
  }
  openKeys() {
    this.state = 'keys';
    AU.muffle(true);
    const pad = G.device === 'pad', touch = !pad && this.sys.game.device.input.touch;
    const lines = touch ? [
      ['왼쪽 원', '끌어서 걷기'],
      ['Z', '살펴보기 · 레버 · 거울'],
      ['X', '등불 섬광 (종 · 가로등 · 석등, 멈춤이 굳히기)'],
      ['C', '되감기: 방금까지의 나를 메아리로 남기기'],
      ['R', '이번 시도만 다시 (길게: 메아리 모두 지우기)'],
      ['≡', '메뉴: 힌트 · 메아리 지우기 · 설정'],
      ['대사', '대사창이나 화면을 눌러서 넘기기'],
      ['시간 줄', '시계 밑: 메아리가 레버·거울·섬광을 쓴 순간'],
    ] : [
      [pad ? '스틱 · 십자키' : '방향키 · WASD', '걷기'],
      [pad ? 'A' : 'Z', '살펴보기 · 레버 · 거울 · 대사 넘기기'],
      ['X', '등불 섬광 (종 · 가로등 · 석등, 멈춤이 굳히기)'],
      [pad ? 'Y' : 'C', '되감기: 방금까지의 나를 메아리로 남기기'],
      [pad ? 'SELECT' : 'R', '이번 시도만 다시 (길게: 메아리 모두 지우기)'],
      [pad ? 'LB' : 'V', '마지막 메아리 지우기'],
      [pad ? 'LT' : 'H', '반디의 힌트'],
      [pad ? 'RB · RT' : 'Shift', '4배속 · 대사 빨리 넘기기'],
      [pad ? 'START' : 'Esc', '잠시 멈춤'],
      ['시간 줄', '시계 밑: 메아리가 레버·거울·섬광을 쓴 순간'],
    ];
    const objs = [];
    objs.push(this.add.rectangle(320, 180, 640, 360, 0x0b0a14, 0.78).setDepth(40));
    objs.push(this.add.nineslice(320, 184, 'atlas', 'panel', 178, 140, 8, 8, 8, 8).setScale(2).setDepth(41));
    objs.push(txt(this, 320, 64, '조작법', 'g11', { origin: [0.5, 0.5], tint: 0xfbff86 }).setDepth(42));
    lines.forEach(([k, d], i) => {
      objs.push(txt(this, 226, 86 + i * 19, k, 'g9', { origin: [1, 0], tint: 0xfbff86 }).setDepth(42));
      objs.push(txt(this, 238, 86 + i * 19, d, 'g9', { tint: 0xc7dcd0 }).setDepth(42));
    });
    objs.push(txt(this, 320, 290, pad ? '키보드와 터치 화면도 쓸 수 있어요.  [A] 닫기' : touch ? '키보드와 게임패드도 쓸 수 있어요.  화면을 눌러 닫기' : '게임패드와 터치 화면도 쓸 수 있어요.  [Z] 닫기', 'g9', { origin: [0.5, 0.5], tint: 0x9babb2 }).setDepth(42));
    this.keyObjs = objs;
    this.keyT = 0;
  }
  closeKeys() {
    (this.keyObjs || []).forEach(o => o.destroy());
    this.keyObjs = null;
    this.state = null;
    this.openPause();
  }
  closePause() {
    if (this.state === 'pause') this.state = null;
    AU.muffle(false);
    [this.pbg, this.ppanel, this.ptitle, ...(this.ptexts || [])].forEach(o => o && o.destroy());
    this.ptexts = null;
  }

  // ---- touch controls (shown on touch devices)
  touchUI() {
    if (!this.sys.game.device.input.touch) return;
    const W2 = this.add.container(0, 0).setDepth(50).setAlpha(0.55);
    const stick = this.add.circle(76, 290, 40, 0xffffff, 0.12).setStrokeStyle(2, 0xffffff, 0.3);
    const knob = this.add.circle(76, 290, 16, 0xffffff, 0.3);
    W2.add([stick, knob]);
    const btn = (x, y, label, key) => {
      const c = this.add.circle(x, y, 24, 0xffffff, 0.14).setStrokeStyle(2, 0xffffff, 0.35);
      const t = txt(this, x, y, label, label === '≡' ? 'g11' : 'g11b', { origin: [0.5, 0.5] });
      c.setInteractive();
      c.on('pointerdown', () => { this.touchBtn(key, true); }); c.on('pointerup', () => this.touchBtn(key, false)); c.on('pointerout', () => this.touchBtn(key, false));
      W2.add([c, t]);
    };
    btn(586, 296, 'Z', 'act'); btn(536, 316, 'X', 'flash'); btn(586, 238, 'C', 'rewind'); btn(536, 258, 'R', 'retry'); btn(612, 30, '≡', 'pause');
    this.input.addPointer(2);
    this.input.on('pointermove', p => this.touchStick(p, stick, knob));
    this.input.on('pointerdown', p => this.touchStick(p, stick, knob));
    // a tap anywhere that is not a button moves dialogue on, like [Z] (people tap the text box, not the small Z)
    this.input.on('pointerdown', (p, over) => { if (!(over && over.length) && ['say', 'narr', 'keys'].includes(this.state)) this.tapAct = true; });
    this.input.on('pointerup', p => { if (p.id === this.stickId) { this.stickId = null; knob.setPosition(stick.x, stick.y); this.setTouchMove(0, 0); } });
  }
  touchStick(p, stick, knob) {
    if (!p.isDown) return;
    if (this.stickId == null && p.x < 260 && p.y > 120) this.stickId = p.id;
    if (p.id !== this.stickId) return;
    let dx = p.x - stick.x, dy = p.y - stick.y;
    const d = Math.hypot(dx, dy), m = 34;
    if (d > m) { dx = dx / d * m; dy = dy / d * m; }
    knob.setPosition(stick.x + dx, stick.y + dy);
    this.setTouchMove(Math.abs(dx) > 8 ? dx / m : 0, Math.abs(dy) > 8 ? dy / m : 0);
  }
  setTouchMove(x, y) {
    for (const sc of [this, this.world, this.scene.get('Title')]) if (sc && sc.inp) { sc.inp.touch.mx = x; sc.inp.touch.my = y; }
  }
  touchBtn(key, on) {
    for (const sc of [this, this.world]) if (sc && sc.inp) { sc.inp.touch.btn[key] = on; if (on) (sc.inp.touch.latch = sc.inp.touch.latch || {})[key] = true; }
  }
}

// ================================================================== Settings
class Settings extends Phaser.Scene {
  constructor() { super('Settings'); }
  init(d) { this.from = d.from; }
  create() {
    this.inp = new Input(this);
    this.add.rectangle(320, 180, 640, 360, 0x0b0a14, 0.85);
    this.add.nineslice(320, 180, 'atlas', 'panel', 150, 120, 8, 8, 8, 8).setScale(2);
    txt(this, 320, 76, '설정', 'g11b', { origin: [0.5, 0.5], tint: 0xfdf3d0 });
    const s = G.settings;
    const pct = v => Math.round(v * 10) + '/10';
    this.rows = [
      ['음악 크기', () => pct(s.music), d => { s.music = Phaser.Math.Clamp(Math.round((s.music + d * 0.1) * 10) / 10, 0, 1); }],
      ['효과음 크기', () => pct(s.sfx), d => { s.sfx = Phaser.Math.Clamp(Math.round((s.sfx + d * 0.1) * 10) / 10, 0, 1); AU.sfx('tick'); }],
      ['글자 속도', () => ['느리게', '보통', '빠르게'][s.textSpeed], d => { s.textSpeed = (s.textSpeed + d + 3) % 3; }],
      ['게임 속도 (도움)', () => Math.round((s.speed || 1) * 100) + '%', d => { const v = [1, 0.8, 0.6], i = v.indexOf(s.speed || 1); s.speed = v[(Math.max(0, i) + (d < 0 ? 2 : 1)) % 3]; }],
      ['화면 흔들림', () => s.shake ? '켜기' : '끄기', () => { s.shake = !s.shake; }],
      ['메아리 경로 표시', () => s.trails ? '켜기' : '끄기', () => { s.trails = !s.trails; }],
      ['조작 안내', () => s.keys ? '켜기' : '끄기', () => { s.keys = !s.keys; }],
      ['전체 화면', () => this.scale.isFullscreen ? '켜기' : '끄기', () => { if (this.scale.isFullscreen) this.scale.stopFullscreen(); else this.scale.startFullscreen(); }],
      ['돌아가기', () => '', () => this.close()],
    ];
    this.sel = 0;
    this.labels = this.rows.map((r, i) => txt(this, 200, 104 + i * 21, r[0], 'g11', { origin: [0, 0.5] }));
    this.vals = this.rows.map((r, i) => txt(this, 440, 104 + i * 21, '', 'g11', { origin: [1, 0.5] }));
    this.labels.forEach((t, i) => { t.setInteractive(); t.on('pointerdown', () => { this.sel = i; this.rows[i][2](1); this.refresh(); G.saveSettings(); }); });
    this.refresh();
  }
  refresh() {
    this.rows.forEach((r, i) => {
      this.labels[i].setTint(i === this.sel ? 0xfbff86 : 0xc7dcd0);
      this.vals[i].setText(r[1]()).setTint(i === this.sel ? 0xfbff86 : 0x9babb2);
    });
  }
  close() {
    G.saveSettings();
    this.scene.stop();
    if (this.from === 'Title') this.scene.resume('Title');
    else { const ui = this.scene.get('UI'); if (ui) { ui.state = null; ui.openPause(); } }
  }
  update() {
    this.inp.poll();
    const I = this.inp;
    if (I.pressed('mUp')) { this.sel = (this.sel + this.rows.length - 1) % this.rows.length; AU.sfx('tick'); }
    if (I.pressed('mDown')) { this.sel = (this.sel + 1) % this.rows.length; AU.sfx('tick'); }
    if (I.pressed('mLeft')) this.rows[this.sel][2](-1);
    if (I.pressed('mRight')) this.rows[this.sel][2](1);
    if (I.pressed('act')) this.rows[this.sel][2](1);
    if (I.pressed('pause')) this.close();
    if (I.pressed('mLeft') || I.pressed('mRight') || I.pressed('act')) G.saveSettings();
    this.refresh();
  }
}

// ================================================================== boot the game
window.addEventListener('load', () => {
  const game = new Phaser.Game({
    type: Phaser.AUTO, parent: 'game', width: W, height: H, backgroundColor: '#0b0a14', pixelArt: true,
    scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
    input: { gamepad: true, activePointers: 3 },
    scene: [Boot, Title, World, UI, Settings, MusicRoom, RoomSelect, Ending],
  });
  window.YGAME = game;
  // closing or leaving the tab keeps the latest play time and counters (rooms and story flags are saved as they happen)
  const flush = () => { if (G.save) G.write(); };
  document.addEventListener('visibilitychange', () => { if (document.hidden) flush(); });
  window.addEventListener('pagehide', flush);
  window.__Y = { world: () => game.scene.getScene('World'), ui: () => game.scene.getScene('UI'), G,
    drive: (list, fast) => { const w = game.scene.getScene('World'); w.sim.clearEchoes(); w.onEvents(); w.botFast = !!fast; w.bot = YBot.attempts(w.sim, list); },
    jump: (room, flags) => { Object.assign(G.save.flags, flags || {}); const w = game.scene.getScene('World'); w.scene.restart({ room }); } };
});
})();
