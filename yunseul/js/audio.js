/* 윤슬 — tiny WebAudio engine: looping music with stems, one-shot sfx, text blips.
   Music files are rendered offline by tools/music (custom synth) and carry their own loop points. */
(function (root) {
'use strict';

const A = {
  ctx: null, master: null, musicBus: null, sfxBus: null, filter: null,
  buffers: {}, manifest: {}, cur: null, vol: { music: 0.8, sfx: 0.9 }, unlocked: false, pending: [],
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
  A.sfxBus = A.ctx.createGain(); A.sfxBus.gain.value = A.vol.sfx; A.sfxBus.connect(A.master);
  const unlock = () => {
    if (A.ctx.state !== 'running') A.ctx.resume();
    A.unlocked = true;
  };
  ['pointerdown', 'keydown', 'touchstart'].forEach(ev => window.addEventListener(ev, unlock, { passive: true }));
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
  return Promise.all(keys.map(([k, url]) => fetch(url).then(r => { if (!r.ok) throw new Error(url); return r.arrayBuffer(); })
    .then(buf => new Promise((res) => A.ctx.decodeAudioData(buf, b => { A.buffers[k] = b; res(); }, () => res())))
    .catch(() => {}).then(() => { done++; if (onProgress) onProgress(done / keys.length); })));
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

A.music = function (key, opt) {
  opt = opt || {};
  if (!A.ctx) return;
  if (A.cur && A.cur.key === key && !opt.restart) return;
  const fade = opt.fade != null ? opt.fade : 1.2;
  A.stopMusic(fade);
  const m = A.manifest[key];
  if (!m) return;
  const now = A.ctx.currentTime + 0.05;
  const cur = { key, nodes: [], layerGains: [] };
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

A.stopMusic = function (fade) {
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
