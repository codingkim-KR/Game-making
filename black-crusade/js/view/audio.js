/* 검은 성전 — WebAudio engine (adapted from 윤슬's audio.js).
   Music: files are fetched on demand (and a few likely-next tracks are prefetched in the background),
   kept compressed, decoded when a track is asked for; only the playing and the previous track stay
   decoded (a decoded 2-minute stereo track is ~40 MB). Loop points and loudness gain come from BC.MUSIC.
   SFX: every file of BC.SFX_FILES (with its variations) is fetched and decoded at boot.
   BC.sfx(event) turns world events into sounds (pan from the screen position, quieter off-screen). */
'use strict';
(function (root) {
  const BC = root.BC;

  const A = {
    ctx: null, master: null, limiter: null, musicBus: null, sfxBus: null, ambBus: null, filter: null,
    buffers: {}, raw: {}, fetching: {}, decoding: {},
    cur: null, prevKey: null, wantKey: null,
    vol: { music: 0.75, sfx: 0.9 }, loops: {}, lastPlay: {}, active: {}, muffled: false, ready: false,
  };
  BC.audio = A;

  // ---------------------------------------------------------------- settings
  A.loadSettings = function () {
    try {
      const s = JSON.parse(localStorage.getItem('bc.settings') || '{}') || {};
      if (typeof s.music === 'number') A.vol.music = s.music;
      if (typeof s.sfx === 'number') A.vol.sfx = s.sfx;
    } catch (e) { }
  };
  A.saveSettings = function () {
    try {
      const s = JSON.parse(localStorage.getItem('bc.settings') || '{}') || {};
      s.music = A.vol.music; s.sfx = A.vol.sfx;
      localStorage.setItem('bc.settings', JSON.stringify(s));
    } catch (e) { }
  };
  A.setVolume = function (kind, v) {
    A.vol[kind] = Math.max(0, Math.min(1, v));
    A.saveSettings();
    if (!A.ctx) return;
    if (kind === 'music') A.musicBus.gain.setTargetAtTime(A.vol.music, A.ctx.currentTime, 0.05);
    else { A.sfxBus.gain.setTargetAtTime(A.vol.sfx, A.ctx.currentTime, 0.05); A.ambBus.gain.setTargetAtTime(A.vol.sfx, A.ctx.currentTime, 0.05); }
  };

  // ---------------------------------------------------------------- init
  A.init = function () {
    if (A.ctx) return;
    A.loadSettings();
    const AC = root.AudioContext || root.webkitAudioContext;
    if (!AC) return;
    A.ctx = new AC();
    // effects and music can stack past full scale: a gentle safety limiter keeps peaks clean
    A.master = A.ctx.createGain(); A.master.gain.value = 0.85;
    A.limiter = A.ctx.createDynamicsCompressor();
    A.limiter.threshold.value = -3; A.limiter.knee.value = 2; A.limiter.ratio.value = 16;
    A.limiter.attack.value = 0.003; A.limiter.release.value = 0.2;
    A.master.connect(A.limiter); A.limiter.connect(A.ctx.destination);
    A.filter = A.ctx.createBiquadFilter(); A.filter.type = 'lowpass'; A.filter.frequency.value = 20000; A.filter.Q.value = 0.5;
    A.musicBus = A.ctx.createGain(); A.musicBus.gain.value = A.vol.music;
    A.musicBus.connect(A.filter); A.filter.connect(A.master);
    A.sfxBus = A.ctx.createGain(); A.sfxBus.gain.value = A.vol.sfx; A.sfxBus.connect(A.master);
    A.ambBus = A.ctx.createGain(); A.ambBus.gain.value = A.vol.sfx; A.ambBus.connect(A.master);
    // Browsers only let sound start inside a real user gesture (on phones: the end of a tap)
    const unlock = () => {
      if (A.ctx.state !== 'running' && !document.hidden) { const p = A.ctx.resume(); if (p && p.catch) p.catch(() => { }); }
      if (!A.primed) {
        try { const s = A.ctx.createBufferSource(); s.buffer = A.ctx.createBuffer(1, 1, 22050); s.connect(A.ctx.destination); s.start(0); A.primed = true; } catch (e) { }
      }
      A.unlocked = true;
    };
    ['pointerdown', 'pointerup', 'keydown', 'touchstart', 'touchend', 'click'].forEach(ev => root.addEventListener(ev, unlock, { passive: true }));
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) { if (A.ctx.state === 'running') { A.ctx.suspend(); A.bgSuspended = true; } }
      else if (A.bgSuspended) { A.bgSuspended = false; const p = A.ctx.resume(); if (p && p.catch) p.catch(() => { }); }
    });
  };

  A.decode = function (k, buf) {
    return new Promise(res => {
      try { A.ctx.decodeAudioData(buf, b => { A.buffers[k] = b; res(true); }, () => res(false)); } catch (e) { res(false); }
    });
  };

  // ---------------------------------------------------------------- sfx loading
  A.sfxKeys = function (id) {
    const m = BC.SFX_FILES && BC.SFX_FILES[id];
    if (!m) return [];
    const out = [];
    for (let i = 1; i <= (m.vars || 1); i++) out.push('sfx:' + id + '#' + i);
    return out;
  };
  A.sfxUrl = function (id, i) {
    const m = BC.SFX_FILES[id];
    return i <= 1 ? m.file : m.file.replace(/\.mp3$/, '_' + i + '.mp3');
  };
  A.loadSfx = function (onProgress) {
    A.init();
    if (!A.ctx || !BC.SFX_FILES) return Promise.resolve();
    const jobs = [];
    for (const id in BC.SFX_FILES) {
      const n = BC.SFX_FILES[id].vars || 1;
      for (let i = 1; i <= n; i++) jobs.push([id, i]);
    }
    let done = 0;
    const one = ([id, i]) => fetch(A.sfxUrl(id, i)).then(r => { if (!r.ok) throw new Error(id); return r.arrayBuffer(); })
      .then(buf => A.decode('sfx:' + id + '#' + i, buf)).catch(() => { })
      .then(() => { done++; if (onProgress) onProgress(done / jobs.length); });
    // a few at a time so the first music file isn't stuck behind sixty effects
    let k = 0;
    const lane = () => k < jobs.length ? one(jobs[k++]).then(lane) : Promise.resolve();
    return Promise.all([lane(), lane(), lane(), lane()]).then(() => { A.ready = true; });
  };
  A.has = function (id) { return !!(BC.SFX_FILES && BC.SFX_FILES[id]); };

  // ---------------------------------------------------------------- music loading
  A.fetchMusic = function (id) {
    const m = BC.MUSIC && BC.MUSIC[id];
    if (!m) return Promise.resolve(false);
    if (A.raw[id] || A.buffers[id]) return Promise.resolve(true);
    if (!A.fetching[id]) {
      A.fetching[id] = fetch(m.file).then(r => { if (!r.ok) throw new Error(m.file); return r.arrayBuffer(); })
        .then(buf => { A.raw[id] = buf; delete A.fetching[id]; return true; })
        .catch(() => { delete A.fetching[id]; return false; });
    }
    return A.fetching[id];
  };
  A.ensureMusic = function (id) {
    if (A.buffers[id]) return Promise.resolve(true);
    return A.fetchMusic(id).then(ok => {
      if (!ok || !A.raw[id]) return false;
      if (A.buffers[id]) return true;
      if (!A.decoding[id]) A.decoding[id] = A.decode(id, A.raw[id].slice(0)).then(r => { delete A.decoding[id]; return r; });
      return A.decoding[id];
    });
  };
  // background prefetch of compressed bytes (two at a time)
  A.prefetchQ = [];
  A.prefetch = function (ids) {
    for (const id of [].concat(ids || [])) {
      if (!id || !BC.MUSIC || !BC.MUSIC[id] || A.raw[id] || A.fetching[id] || A.prefetchQ.indexOf(id) >= 0) continue;
      A.prefetchQ.push(id);
    }
    A.pumpPrefetch();
  };
  A.prefetchBusy = 0;
  A.pumpPrefetch = function () {
    while (A.prefetchBusy < 2 && A.prefetchQ.length) {
      const id = A.prefetchQ.shift();
      if (A.raw[id] || A.fetching[id]) continue;
      A.prefetchBusy++;
      A.fetchMusic(id).then(() => { A.prefetchBusy--; A.pumpPrefetch(); });
    }
  };
  A.evict = function () {
    const keep = [A.cur && A.cur.key, A.prevKey, A.wantKey];
    for (const k in A.buffers) {
      if (k.indexOf('sfx:') === 0) continue;
      if (A.raw[k] && keep.indexOf(k) < 0) delete A.buffers[k];
    }
  };

  // ---------------------------------------------------------------- music playback
  // A.music(id, {fade, fadeIn, restart}) ; id null/'' stops the music
  A.music = function (id, opt) {
    opt = opt || {};
    A.init();
    if (!A.ctx) return;
    if (!id) { A.wantKey = null; A.stopMusic(opt.fade); return; }
    if (A.cur && A.cur.key === id && !opt.restart) { A.wantKey = null; return; }
    const m = BC.MUSIC && BC.MUSIC[id];
    if (!m) { console.warn('[audio] no music', id); return; }
    if (!A.buffers[id]) {
      // not decoded yet: fetch/decode, then start it if it is still the one wanted. The old track plays on.
      if (A.wantKey === id) return;
      A.wantKey = id;
      A.ensureMusic(id).then(ok => { if (ok && A.wantKey === id) { A.wantKey = null; A.music(id, Object.assign({}, opt, { restart: true })); } });
      return;
    }
    A.wantKey = null;
    const fade = opt.fade != null ? opt.fade : 1.4;
    const prev = A.cur && A.cur.key;
    A.stopMusic(fade);
    if (prev && prev !== id) A.prevKey = prev;
    const now = A.ctx.currentTime + 0.03;
    const src = A.ctx.createBufferSource();
    src.buffer = A.buffers[id];
    src.loop = true;
    if (m.loop) { src.loopStart = m.loop[0]; src.loopEnd = Math.min(m.loop[1], src.buffer.duration); }
    const g = A.ctx.createGain();
    const target = (m.gain || 1);
    g.gain.setValueAtTime(0, now);
    g.gain.linearRampToValueAtTime(target, now + Math.max(0.05, opt.fadeIn != null ? opt.fadeIn : Math.min(1.2, fade + 0.2)));
    src.connect(g); g.connect(A.musicBus);
    src.start(now, opt.offset || 0);
    A.cur = { key: id, src, g, t0: now, m };
    A.evict();
  };
  A.stopMusic = function (fade) {
    if (!A.cur || !A.ctx) return;
    const t = A.ctx.currentTime, f = fade != null ? fade : 1.2;
    const n = A.cur;
    try {
      n.g.gain.cancelScheduledValues(t); n.g.gain.setValueAtTime(n.g.gain.value, t);
      n.g.gain.linearRampToValueAtTime(0, t + Math.max(0.02, f)); n.src.stop(t + Math.max(0.02, f) + 0.05);
    } catch (e) { }
    A.cur = null;
  };
  A.current = function () { return A.wantKey || (A.cur && A.cur.key) || null; };
  A.muffle = function (on, t) {
    if (!A.ctx) return;
    A.muffled = !!on;
    A.filter.frequency.setTargetAtTime(on ? 700 : 20000, A.ctx.currentTime, t || 0.12);
  };
  // briefly duck the music (big impacts, story stings)
  A.duck = function (amount, t) {
    if (!A.ctx) return;
    const g = A.musicBus.gain, now = A.ctx.currentTime;
    g.cancelScheduledValues(now); g.setValueAtTime(g.value, now);
    g.linearRampToValueAtTime(A.vol.music * (1 - amount), now + 0.05);
    g.linearRampToValueAtTime(A.vol.music, now + (t || 0.6));
  };

  // ---------------------------------------------------------------- sfx playback
  A.sfx = function (id, opt) {
    opt = opt || {};
    if (!A.ctx || A.ctx.state !== 'running') return null;
    const m = BC.SFX_FILES && BC.SFX_FILES[id];
    if (!m) return null;
    const now = A.ctx.currentTime;
    // the same effect within 25 ms is one sound (several hits in one tick)
    if (!opt.force && A.lastPlay[id] != null && now - A.lastPlay[id] < 0.025) return null;
    if ((A.active[id] || 0) >= (opt.max || 5)) return null;
    const n = m.vars || 1;
    let i = 1 + Math.floor(Math.random() * n);
    if (n > 1 && A.lastVar && A.lastVar[id] === i) i = i % n + 1;   // avoid the same take twice in a row
    (A.lastVar = A.lastVar || {})[id] = i;
    const b = A.buffers['sfx:' + id + '#' + i] || A.buffers['sfx:' + id + '#1'];
    if (!b) return null;
    A.lastPlay[id] = now;
    const src = A.ctx.createBufferSource();
    src.buffer = b;
    src.playbackRate.value = (opt.rate || 1) * (opt.jitter !== 0 ? 1 + (Math.random() - 0.5) * (opt.jitter != null ? opt.jitter : 0.08) : 1);
    const g = A.ctx.createGain(); g.gain.value = (m.gain || 1) * (opt.vol != null ? opt.vol : 1);
    let node = g;
    if (opt.pan && A.ctx.createStereoPanner) {
      const p = A.ctx.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, opt.pan)); g.connect(p); node = p;
    }
    src.connect(g); node.connect(opt.bus === 'amb' ? A.ambBus : A.sfxBus);
    src.start(now + (opt.delay || 0));
    A.active[id] = (A.active[id] || 0) + 1;
    src.onended = () => { A.active[id] = Math.max(0, (A.active[id] || 1) - 1); };
    return src;
  };

  // named loops: A.loop('charge', 'charge_loop') / A.loop('charge', null)
  A.loop = function (name, id, opt) {
    opt = opt || {};
    if (!A.ctx) return;
    const cur = A.loops[name];
    if (cur && cur.id === id) return;
    const now = A.ctx.currentTime;
    if (cur) {
      const f = opt.fadeOut != null ? opt.fadeOut : 0.6;
      try { cur.g.gain.cancelScheduledValues(now); cur.g.gain.setValueAtTime(cur.g.gain.value, now); cur.g.gain.linearRampToValueAtTime(0, now + f); cur.src.stop(now + f + 0.05); } catch (e) { }
      delete A.loops[name];
    }
    if (!id) return;
    const m = BC.SFX_FILES && BC.SFX_FILES[id];
    const b = m && A.buffers['sfx:' + id + '#1'];
    if (!b) { if (m && !A.ready) A.pendingLoops = Object.assign(A.pendingLoops || {}, { [name]: [id, opt] }); return; }
    const src = A.ctx.createBufferSource(); src.buffer = b; src.loop = true;
    const g = A.ctx.createGain();
    const v = (m.gain || 1) * (opt.vol != null ? opt.vol : 1);
    g.gain.setValueAtTime(0, now); g.gain.linearRampToValueAtTime(v, now + (opt.fadeIn != null ? opt.fadeIn : 0.8));
    src.connect(g); g.connect(opt.bus === 'sfx' ? A.sfxBus : A.ambBus);
    src.start(now, Math.random() * Math.max(0, b.duration - 0.1));
    A.loops[name] = { id, src, g };
  };
  A.stopLoops = function () { for (const k in A.loops) A.loop(k, null, { fadeOut: 0.3 }); };
  A.flushPending = function () {
    if (!A.pendingLoops) return;
    const p = A.pendingLoops; A.pendingLoops = null;
    for (const k in p) A.loop(k, p[k][0], p[k][1]);
  };

  // dialogue typing tick (synthesized when there is no text_blip file)
  A.blip = function (pitch, vol) {
    if (!A.ctx || A.ctx.state !== 'running') return;
    if (A.has('text_blip')) { A.sfx('text_blip', { vol: vol != null ? vol : 0.5, rate: (pitch || 600) / 600, jitter: 0.04 }); return; }
    const t = A.ctx.currentTime;
    const o = A.ctx.createOscillator(); o.type = 'triangle';
    o.frequency.setValueAtTime(pitch || 520, t);
    o.frequency.exponentialRampToValueAtTime((pitch || 520) * 0.9, t + 0.04);
    const g = A.ctx.createGain();
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol || 0.05, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.05);
    o.connect(g); g.connect(A.sfxBus);
    o.start(t); o.stop(t + 0.06);
  };
  A.ui = function (kind) {
    const id = kind === 'move' ? 'ui_move' : kind === 'back' ? 'ui_back' : kind === 'open' ? (A.has('menu_open') ? 'menu_open' : 'ui_ok') : kind === 'close' ? (A.has('menu_close') ? 'menu_close' : 'ui_back') : 'ui_ok';
    A.sfx(id, { jitter: 0, force: true });
  };

  // ---------------------------------------------------------------- world events -> sounds
  function pick(...ids) { for (const id of ids) if (A.has(id)) return id; return null; }
  function where(x) {
    const gs = BC.game;
    if (!gs || x == null) return { pan: 0, vol: 1 };
    const cam = gs.cameras.main;
    const cx = cam.scrollX + BC.VW / 2;
    const dx = x - cx;
    const pan = Math.max(-1, Math.min(1, dx / (BC.VW / 2))) * 0.6;
    const ad = Math.abs(dx);
    const vol = ad < BC.VW * 0.6 ? 1 : Math.max(0, 1 - (ad - BC.VW * 0.6) / (BC.VW * 0.9));
    return { pan, vol };
  }
  function play(id, e, opt) {
    if (!id) return;
    const w = where(e && (e.x != null ? e.x : e.who && e.who.b ? e.who.b.x : null));
    if (w.vol <= 0.02) return;
    opt = Object.assign({}, opt || {});
    opt.vol = (opt.vol != null ? opt.vol : 1) * w.vol;
    if (opt.pan == null) opt.pan = w.pan;
    A.sfx(id, opt);
  }
  const HEAVY_MOVES = { a3: 1, heavy: 1, release: 1, counter: 1 };
  BC.sfx = function (e) {
    if (!A.ctx) return;
    const who = e.who;
    switch (e.type) {
      // ---- player movement
      case 'jump': play('jump', e, { vol: 0.8 }); break;
      case 'walljump': play('jump', e, { vol: 0.8, rate: 1.06 }); play('ledge_grab', e, { vol: 0.35, rate: 1.3 }); break;
      case 'land': if (e.v > 5.6) play('land_heavy', e, { vol: 0.9 }); else if (e.v > 2.2) play('land', e, { vol: Math.min(1, 0.4 + e.v * 0.12) }); break;
      case 'grab': play('ledge_grab', e); break;
      case 'climb': play(stepId(), e, { vol: 0.5, rate: 0.9 }); break;
      case 'dodge': play('dodge', e); break;
      case 'step': play(stepId(e.floor), e, { vol: e.vol != null ? e.vol : 0.55 }); break;
      case 'parry_start': play('swing_rapier', e, { vol: 0.22, rate: 1.35 }); break;
      // ---- player combat
      case 'slash': {
        const id = e.form === 'great' ? 'swing_heavy' : e.form === 'rapier' ? 'swing_rapier' : HEAVY_MOVES[e.id] ? 'swing_heavy' : 'swing_light';
        play(id, e, { vol: e.form === 'great' ? 1 : 0.85, rate: e.form === 'great' ? 0.92 : 1 });
        break;
      }
      case 'charge_start': A.loop('charge', 'charge_loop', { bus: 'sfx', fadeIn: 0.25 }); break;
      case 'charge_full': play('charge_full', e); break;
      case 'release': A.loop('charge', null, { fadeOut: 0.08 }); play('release', e, { vol: 0.7 + 0.3 * (e.lvl || 0) }); break;
      case 'heal': play('heal', e); break;
      case 'hurt': play('hurt', e, { vol: e.hazard ? 0.8 : 1 }); if (A.cur) A.duck(0.35, 0.5); break;
      case 'die': A.loop('charge', null, { fadeOut: 0.05 }); play('death', e); break;
      // resonance skills: skill_<id> when the music/sfx table has it, else the generic resonance sound
      case 'skill': play(pick('skill_' + e.id, 'resonance_skill'), e); break;
      case 'skill_fx':
        if (e.kind === 'slam') play(pick('skill_quake_hit', 'ground_crack', 'break_wall'), e, { vol: 0.9 });
        else if (e.kind === 'impact') play(pick('skill_dive_hit', 'land_heavy'), e);
        else if (e.kind === 'beam') play(pick('skill_beam', 'whoosh_big'), e, { vol: 0.8, rate: e.power > 1 ? 0.9 : 1.1 });
        else if (e.kind === 'dash') play(pick('skill_dash', 'whoosh_big'), e, { vol: 0.7 });
        else if (e.kind === 'counter') play(pick('skill_counter', 'parry'), e, { vol: 0.8, rate: 0.9 });
        break;
      case 'skill_no': A.sfx('ui_back', { vol: 0.5 }); break;
      case 'swap': play(pick('form_swap', 'block'), e, A.has('form_swap') ? { vol: 0.8 } : { vol: 0.4, rate: e.form === 'great' ? 1.1 : 1.6 }); break;
      case 'guard_break': play(pick('shield_bash', 'block'), e, { rate: 0.85 }); play('posture_break', e, { vol: 0.6 }); break;
      // ---- contact
      case 'hit': {
        const mat = e.mat || 'flesh';
        play(mat === 'metal' || mat === 'armor' || mat === 'wood' ? 'hit_armor' : 'hit_flesh', e, { vol: 0.95, rate: mat === 'wood' ? 1.25 : 1 });
        if (e.heavy) play('hit_heavy', e, { vol: 0.75 });
        break;
      }
      case 'block': play(e.shield ? pick('shield_bash', 'block') : 'block', e); break;
      case 'parry': play('parry', e); if (A.cur) A.duck(0.25, 0.4); break;
      case 'dodged': play('swing_rapier', e, { vol: 0.25, rate: 1.5 }); break;
      case 'phit': play('hit_flesh', e, { vol: 0.9, rate: 0.85 }); if (e.grade === 'heavy' || e.grade === 'unblockable') play('hit_heavy', e, { vol: 0.8 }); break;
      case 'kill': play('enemy_die', e, { vol: e.boss ? 1 : 0.85 }); if (e.boss) play(pick('core_break', 'explosion'), e, { vol: 0.8 }); break;
      case 'posture_break': play('posture_break', e); break;
      case 'break': play('break_wall', e); break;
      // ---- enemies
      case 'tele': play(e.grade === 'unblockable' ? 'tele_unblockable' : e.grade === 'heavy' ? 'tele_heavy' : 'tele_normal', e, { jitter: 0 }); break;
      case 'eslash': {
        const big = e.big || (who && who.def && (who.def.big || who.def.boss && who.def.w > 30));
        const id = big ? pick('whoosh_big', 'swing_heavy') : e.grade === 'heavy' || e.grade === 'unblockable' ? 'swing_heavy' : (e.kind === 'thrust' ? pick('spear_thrust', 'swing_rapier') : 'swing_light');
        play(id, e, { vol: 0.75, rate: big ? 0.8 : 0.95 });
        break;
      }
      case 'notice': {
        const v = e.voice || (who && who.def && who.def.voice);
        if (v === 'growl') play('monster_growl', e, { vol: 0.7 });
        else if (v === 'roar') play('beast_roar', e, { vol: 0.9 });
        else if (v === 'bark') play(pick('dog_bark', 'monster_growl'), e, { vol: 0.7 });
        else if (v === 'snarl') play(pick('dog_snarl', 'monster_growl'), e, { vol: 0.7 });
        break;
      }
      case 'roar': play('beast_roar', e); break;
      case 'stomp': play(pick('stomp_giant', 'land_heavy'), e, { vol: e.vol || 1, rate: e.rate || 1 }); break;
      case 'shoot': {
        const k = e.kind || 'bolt';
        const id = k === 'bolt' ? pick('crossbow_shoot', 'arrow_shoot') : k === 'arrow' ? 'arrow_shoot' : k === 'magic' ? 'magic_bolt' : k === 'debris' ? pick('whoosh_big', 'swing_heavy') : k === 'key' ? 'swing_rapier' : 'arrow_shoot';
        play(id, e);
        break;
      }
      case 'reload': play(pick('crossbow_reload', 'lever'), e, { vol: 0.6 }); break;
      case 'proj_pop': {
        const k = e.kind || 'bolt';
        if (k === 'debris') play(pick('debris_fall', 'break_wall'), e, { vol: 0.7 });
        else if (k === 'magic') play('explosion', e, { vol: 0.35 });
        else play('arrow_hit', e, { vol: 0.55 });
        break;
      }
      // ---- world / progress
      case 'level': A.sfx('level_up', { jitter: 0 }); break;
      case 'pickup': play(e.item === 'coin' ? 'pickup_coin' : 'pickup_item', e); break;
      case 'rest': play('rest_bell', e, { jitter: 0 }); play(pick('rest_ignite'), e, { vol: 0.7 }); break;
      case 'door': play(pick(e.slam ? 'door_slam' : 'door_heavy', 'door_heavy'), e); break;
      case 'lever': play(e.kind === 'valve' || e.kind === 'wheel' ? pick('valve_turn', 'lever') : 'lever', e); break;
      case 'steam': play(pick('steam_burst', 'steam_hiss'), e, { vol: 0.8 }); break;
      case 'lift': if (e.start) play(pick('lift_start', 'chain_rattle', 'lift_stop'), e, { vol: 0.5, rate: A.has('lift_start') || A.has('chain_rattle') ? 1 : 1.15 }); else if (e.stop) play(pick('lift_stop', 'lever'), e, A.has('lift_stop') ? { vol: 0.6 } : { vol: 0.4, rate: 0.8 }); break;
      case 'shutter': play(pick('gate_close', 'door_slam', 'door_heavy'), e, { vol: 0.8 }); break;
      case 'stun': break;
      case 'bell': play(e.small ? pick('bell_small', 'rest_bell') : pick(e.big ? 'bell_big' : 'bell_toll', 'bell_toll', 'bell_big', 'rest_bell'), e, { vol: e.vol || 1, jitter: 0 }); break;
      case 'sound': play(e.id, e, e.opt); break;
      // ---- boss / set-piece events (content side)
      case 'erupt': play(pick('erupt', 'explosion'), e, { vol: 0.75 }); play('break_wall', e, { vol: 0.5, rate: 0.8 }); break;
      case 'crash': play('break_wall', e); play('explosion', e, { vol: 0.45, rate: 0.85 }); break;
      case 'gate_open': if (!e.quiet) play(pick('gate_open', 'door_heavy'), e); break;
      case 'step_big': play(pick('stomp_giant', 'land_heavy'), e, { vol: 0.55, rate: 0.9 }); break;
      case 'tap': play(stepId(), e, { vol: 0.7, rate: 1.1 }); break;
      case 'rattle': play(pick('chain_rattle', 'lever'), e, { vol: 0.45, rate: 1.2 }); break;
      case 'shield_drop': play('hit_armor', e, { vol: 0.8, rate: 0.7 }); break;
      case 'flag_plant': play(pick('flag_plant', 'land_heavy'), e, { vol: 0.8 }); break;
      case 'yield': play(pick('sword_drop', 'hit_armor'), e, { vol: 0.45, rate: 0.8 }); break;
      case 'phase': play(pick('phase_sting', 'tele_heavy'), e, { vol: 0.9, jitter: 0 }); if (A.cur) A.duck(0.3, 0.8); break;
      case 'resonance': play(pick('sword_resonance', 'resonance_skill'), e, { vol: e.vol || 1, jitter: 0 }); if (A.cur) A.duck(0.4, 1.2); break;
      case 'rooted': play(pick('net_throw', 'swing_light'), e, { vol: 0.7, rate: 0.85 }); break;
      case 'root_tear': play('swing_light', e, { vol: 0.35, rate: 1.4 }); break;
      case 'root_free': play(pick('net_throw', 'swing_light'), e, { vol: 0.4, rate: 1.3 }); break;
      case 'shatter': play(pick('mirror_shatter', 'break_wall'), e, { vol: e.vol || 1 }); break;
      case 'core_pulse': play(pick('core_pulse', 'dark_pulse'), e, { vol: e.vol || 1 }); break;
      case 'collapse': play(pick('collapse_rumble', 'debris_fall'), e, { vol: e.vol || 1 }); break;
    }
  };
  function stepId(floor) {
    const gs = BC.game;
    const f = floor || (gs && gs.world && gs.world.room && gs.world.room.def.floor) || 'stone';
    if (f === 'wood') return 'step_wood';
    if (f === 'water') return pick('step_water', 'step_stone');
    if (f === 'metal') return pick('step_metal', 'step_stone');
    return 'step_stone';
  }
})(typeof window !== 'undefined' ? window : globalThis);
