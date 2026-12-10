/* 윤슬 — tiny WebAudio engine: looping music with stems, one-shot sfx, text blips.
   Music files are rendered offline by tools/music (custom synth) and carry their own loop points. */
(function (root) {
'use strict';

const A = {
  ctx: null, master: null, musicBus: null, sfxBus: null, filter: null,
  buffers: {}, manifest: {}, cur: null, vol: { music: 0.8, sfx: 0.9 }, unlocked: false, pending: [],
  raw: {}, decoding: {}, prevKey: null,
};

A.init = function () {
  if (A.ctx) return;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  A.ctx = new AC();
  // music layers and effects can stack past full scale: a gentle safety limiter keeps the peaks clean.
  // (the compressor adds about +1.7 dB of automatic makeup gain at these settings, so the master is trimmed to match: levels below -3 dBFS come out unchanged)
  A.master = A.ctx.createGain(); A.master.gain.value = 0.85;
  A.limiter = A.ctx.createDynamicsCompressor();
  A.limiter.threshold.value = -3; A.limiter.knee.value = 2; A.limiter.ratio.value = 16;
  A.limiter.attack.value = 0.003; A.limiter.release.value = 0.2;
  A.master.connect(A.limiter); A.limiter.connect(A.ctx.destination);
  A.filter = A.ctx.createBiquadFilter(); A.filter.type = 'lowpass'; A.filter.frequency.value = 20000; A.filter.Q.value = 0.4;
  A.musicBus = A.ctx.createGain(); A.musicBus.gain.value = A.vol.music;
  A.musicBus.connect(A.filter); A.filter.connect(A.master);
  // a tap on the music path for the music room's spectrum bars
  A.analyser = A.ctx.createAnalyser(); A.analyser.fftSize = 1024; A.analyser.smoothingTimeConstant = 0.78;
  A.filter.connect(A.analyser);
  A.sfxBus = A.ctx.createGain(); A.sfxBus.gain.value = A.vol.sfx; A.sfxBus.connect(A.master);
  // Browsers only let sound start inside a real user gesture: on phones that is the end of a tap (touchend / pointerup),
  // not its start, so listen for both. A one-sample silent sound inside the gesture finishes the unlock on iOS.
  const unlock = () => {
    if (A.ctx.state !== 'running' && !document.hidden) { const p = A.ctx.resume(); if (p && p.catch) p.catch(() => {}); }
    if (!A.primed) {
      try { const s = A.ctx.createBufferSource(); s.buffer = A.ctx.createBuffer(1, 1, 22050); s.connect(A.ctx.destination); s.start(0); A.primed = true; } catch (e) {}
    }
    A.unlocked = true;
  };
  ['pointerdown', 'pointerup', 'keydown', 'touchstart', 'touchend', 'click'].forEach(ev => window.addEventListener(ev, unlock, { passive: true }));
  // music stops while the tab or app is in the background and picks up where it left off on return
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { if (A.ctx.state === 'running') { A.ctx.suspend(); A.bgSuspended = true; } }
    else if (A.bgSuspended) { A.bgSuspended = false; const p = A.ctx.resume(); if (p && p.catch) p.catch(() => {}); }
  });
};

A.setVolume = function (kind, v) {
  A.vol[kind] = v;
  if (!A.ctx) return;
  const bus = kind === 'music' ? A.musicBus : A.sfxBus;
  bus.gain.setTargetAtTime(v, A.ctx.currentTime, 0.05);
};

// manifest: { key: { url, loopStart, loopEnd, stems: [...] } }
A.load = function (manifest, onProgress) {
  A.init();
  A.manifest = manifest;
  const keys = [];
  for (const k in manifest) {
    const m = manifest[k];
    if (m.url) keys.push([k, m.url]);
    if (m.stems) m.stems.forEach((s, i) => keys.push([k + '#' + i, s]));
  }
  let done = 0;
  // Sound effects are decoded at once. A music file stays compressed until its track is asked for (decoded, all 20
  // music files together would hold about half a gigabyte, too much for a phone): see A.ensure.
  // what the first minute needs comes first (effects, the title, the prologue's tunes), so on a slow line the title
  // tune isn't waiting behind fifteen megabytes of later chapters
  const early = k => k.indexOf('sfx:') === 0 || ['title', 'night', 'home'].indexOf(k) >= 0;
  const one = ([k, url]) => fetch(url).then(r => { if (!r.ok) throw new Error(url); return r.arrayBuffer(); })
    .then(buf => {
      if (A.manifest[k] && A.manifest[k].sfx || k.indexOf('sfx:') === 0) return A.decode(k, buf);
      A.raw[k] = buf;
      // a track that was asked for before its files arrived starts as soon as they are all here
      const base = k.split('#')[0];
      if (A.cur && A.cur.key === base && !A.cur.nodes.length && A.hasFiles(base)) A.music(base, Object.assign({}, A.cur.opt, { restart: true, fade: 0.2 }));
    })
    .catch(() => {}).then(() => { done++; if (onProgress) onProgress(done / keys.length); });
  return Promise.all(keys.filter(([k]) => early(k)).map(one)).then(() => Promise.all(keys.filter(([k]) => !early(k)).map(one)));
};
A.decode = function (k, buf) {
  return new Promise(res => { try { A.ctx.decodeAudioData(buf, b => { A.buffers[k] = b; res(); }, () => res()); } catch (e) { res(); } });
};
A.fileKeys = function (key) {
  const m = A.manifest[key] || {};
  return (m.url ? [key] : []).concat((m.stems || []).map((_, i) => key + '#' + i));
};
A.hasFiles = function (key) { return A.fileKeys(key).every(k => A.buffers[k] || A.raw[k]); };
// decode a track and its layers (from the kept compressed bytes; decodeAudioData takes a copy)
A.ensure = function (key) {
  return Promise.all(A.fileKeys(key).map(k => {
    if (A.buffers[k] || !A.raw[k]) return null;
    if (!A.decoding[k]) A.decoding[k] = A.decode(k, A.raw[k].slice(0)).then(() => { delete A.decoding[k]; });
    return A.decoding[k];
  }));
};
// only the playing track and the one before it stay decoded; the rest can be decoded again from their bytes
A.evict = function () {
  const keep = [A.cur && A.cur.key, A.prevKey];
  for (const k in A.buffers) {
    if (A.raw[k] && keep.indexOf(k.split('#')[0]) < 0) delete A.buffers[k];
  }
};

function startStem(buf, m, gain, when, offset) {
  const src = A.ctx.createBufferSource();
  src.buffer = buf;
  src.loop = m.loop !== false;
  if (m.loopStart != null) { src.loopStart = m.loopStart; src.loopEnd = m.loopEnd || buf.duration; }
  const g = A.ctx.createGain(); g.gain.value = gain;
  src.connect(g); g.connect(A.musicBus);
  src.start(when, offset || 0);
  return { src, g };
}

A.heard = function () {
  try { return JSON.parse(localStorage.getItem('yunseul.heard') || '{}') || {}; } catch (e) { return {}; }
};

A.music = function (key, opt) {
  opt = opt || {};
  if (!A.ctx) return;
  if (A.manifest[key]) {   // remember every track the player has heard (the music room lists them)
    const h = A.heard();
    if (!h[key]) { h[key] = 1; try { localStorage.setItem('yunseul.heard', JSON.stringify(h)); } catch (e) {} }
  }
  if (A.cur && A.cur.key === key && !opt.restart) { if (A.cur.nodes.length) A.wantKey = null; return; }
  const m = A.manifest[key];
  // not decoded yet: decode it, and start it then (if it is still the one wanted). The old track plays on meanwhile.
  if (m && A.hasFiles(key) && !A.fileKeys(key).every(k => A.buffers[k])) {
    const want = A.wantKey = key;
    A.ensure(key).then(() => { if (A.wantKey === want) A.music(key, Object.assign({}, opt, { restart: true })); });
    return;
  }
  A.wantKey = null;
  const fade = opt.fade != null ? opt.fade : 1.2;
  const prev = A.cur && A.cur.key;
  A.stopMusic(fade);
  if (prev && prev !== key) A.prevKey = prev;
  if (!m) return;
  const now = A.ctx.currentTime + 0.05;
  const cur = { key, nodes: [], layerGains: [], t0: now - (opt.offset || 0), m, opt };
  const main = A.buffers[key];
  if (main) {
    const n = startStem(main, m, 0, now, opt.offset);
    n.g.gain.setValueAtTime(0, now); n.g.gain.linearRampToValueAtTime(m.gain || 1, now + Math.max(0.05, opt.fadeIn != null ? opt.fadeIn : 0.6));
    cur.nodes.push(n);
  }
  (m.stems || []).forEach((_, i) => {
    const b = A.buffers[key + '#' + i];
    if (!b) return;
    const n = startStem(b, m, 0, now, opt.offset);
    cur.nodes.push(n); cur.layerGains.push(n.g);
  });
  A.cur = cur;
  A.setLayers(A.layers || 0, 0.01);
  if (cur.nodes.length) A.evict();
};

A.setLayers = function (n, t) {
  A.layers = n;
  if (!A.cur || !A.ctx) return;
  const m = A.manifest[A.cur.key] || {};
  A.cur.layerGains.forEach((g, i) => {
    const target = i < n ? (m.stemGain || 0.9) : 0;
    g.gain.setTargetAtTime(target, A.ctx.currentTime, t != null ? t : 0.6);
  });
};

// where the current track is now, in seconds (follows the loop points)
A.position = function () {
  if (!A.cur || !A.ctx) return 0;
  const m = A.cur.m || {}, buf = A.buffers[A.cur.key];
  const end = m.loopEnd || (buf ? buf.duration : 0), ls = m.loopStart || 0;
  let t = A.ctx.currentTime - A.cur.t0;
  if (end > ls && t > end) t = ls + ((t - end) % (end - ls));
  return Math.max(0, t);
};
A.length = function () {
  if (!A.cur) return 0;
  const m = A.cur.m || {}, buf = A.buffers[A.cur.key];
  return m.loopEnd || (buf ? buf.duration : 0);
};

// n log-spaced band levels (0..1) of the music
A.spectrum = function (n) {
  if (!A.analyser) return null;
  const N = A.analyser.frequencyBinCount;
  if (!A._fd || A._fd.length !== N) A._fd = new Uint8Array(N);
  A.analyser.getByteFrequencyData(A._fd);
  const out = new Array(n), lo = 2, hi = N * 0.5;
  for (let i = 0; i < n; i++) {
    const b0 = Math.floor(lo * Math.pow(hi / lo, i / n)), b1 = Math.max(b0 + 1, Math.floor(lo * Math.pow(hi / lo, (i + 1) / n)));
    let v = 0;
    for (let b = b0; b < b1; b++) v = Math.max(v, A._fd[b]);
    out[i] = v / 255;
  }
  return out;
};

A.stopMusic = function (fade) {
  A.wantKey = null;   // a stop also cancels a track that was still being decoded
  if (!A.cur || !A.ctx) return;
  const t = A.ctx.currentTime, f = fade != null ? fade : 1;
  for (const n of A.cur.nodes) {
    try { n.g.gain.cancelScheduledValues(t); n.g.gain.setValueAtTime(n.g.gain.value, t); n.g.gain.linearRampToValueAtTime(0, t + f); n.src.stop(t + f + 0.05); } catch (e) {}
  }
  A.cur = null;
};

// tape-like slow down & recover (used for rewind)
A.tape = function (dur) {
  if (!A.cur || !A.ctx) return;
  const t = A.ctx.currentTime;
  for (const n of A.cur.nodes) {
    const p = n.src.playbackRate;
    p.cancelScheduledValues(t); p.setValueAtTime(1, t);
    p.linearRampToValueAtTime(0.55, t + dur * 0.45);
    p.linearRampToValueAtTime(1, t + dur);
  }
};

A.muffle = function (on, t) {
  if (!A.ctx) return;
  A.filter.frequency.setTargetAtTime(on ? 900 : 20000, A.ctx.currentTime, t || 0.15);
};

A.sfx = function (key, opt) {
  opt = opt || {};
  if (!A.ctx || A.ctx.state !== 'running') return;
  const b = A.buffers['sfx:' + key] || A.buffers[key];
  if (!b) return;
  const src = A.ctx.createBufferSource();
  src.buffer = b;
  src.playbackRate.value = (opt.rate || 1) * (opt.jitter ? 1 + (Math.random() - 0.5) * opt.jitter : 1);
  const g = A.ctx.createGain(); g.gain.value = opt.vol != null ? opt.vol : 1;
  let node = g;
  if (opt.pan != null && A.ctx.createStereoPanner) {
    const p = A.ctx.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, opt.pan)); g.connect(p); node = p;
  }
  src.connect(g); node.connect(A.sfxBus);
  src.start();
  return src;
};

// soft text blip, synthesized
A.blip = function (pitch, vol) {
  if (!A.ctx || A.ctx.state !== 'running') return;
  const t = A.ctx.currentTime;
  const o = A.ctx.createOscillator(); o.type = 'triangle';
  o.frequency.setValueAtTime(pitch, t);
  o.frequency.exponentialRampToValueAtTime(pitch * 0.92, t + 0.05);
  const g = A.ctx.createGain();
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime((vol || 0.12), t + 0.005); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.06);
  o.connect(g); g.connect(A.sfxBus);
  o.start(t); o.stop(t + 0.07);
};

root.YAudio = A;
})(typeof globalThis !== 'undefined' ? globalThis : this);
