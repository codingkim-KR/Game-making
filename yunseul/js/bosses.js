/* 윤슬 — boss rules (deterministic, run inside RoomSim). Each returns an object with optional
   step(sim), signals(sim, s), solidAt(x, y), onPlate(o), onFlash(sim, body, isPlayer). */
(function (root) {
'use strict';
const Sim = root.Sim || (typeof require !== 'undefined' ? require('./sim.js') : null);
const { T, PW, PH } = Sim;

function inLane(b, row) { return Math.abs(b.y - (row * T + 10)) < 8; }

// ---------------------------------------------------------------- 1장: 멈춘 파도 (the frozen wave)
// Lanes of spray sweep the pier on a fixed schedule; ringing every fog bell inside the bells' window
// wakes the wave and it falls back into the sea.
Sim.BOSSES.wave = function (def, sim) {
  const cfg = def;
  return {
    kind: 'wave',
    lanes: [],
    defeated: !!(sim.solved || sim.bossDown),
    step(sim) {
      this.lanes = [];
      if (this.defeated) return;
      const t = sim.t;
      for (const L of cfg.lanes) {
        const per = Math.round(L.period * 60), warn = Math.round((L.warn || 1) * 60), sweep = Math.round((L.sweep || 0.5) * 60);
        const ph = (((t - Math.round(L.phase * 60)) % per) + per) % per;
        if (t < Math.round(L.phase * 60)) continue;
        const x1 = (L.from != null ? L.from : 20) * T, x0 = (L.to != null ? L.to : -2) * T;
        if (ph < warn) this.lanes.push({ row: L.row, mode: 'warn', k: ph / warn, x0, x1 });
        else if (ph < warn + sweep) {
          const k = (ph - warn) / sweep;
          const front = x1 - (x1 - x0) * k;
          this.lanes.push({ row: L.row, mode: 'sweep', k, front, x0, x1 });
          if (ph === warn) sim.emit({ type: 'spray', x: x1 - 24, y: L.row * T + 8 });
          const P = sim.player;
          if (!sim.caught && inLane(P, L.row) && P.x > front - 8 && P.x < front + 20) sim.catchPlayer('spray');
          sim.echoes.forEach((e, k2) => { if (!e.broken && inLane(e, L.row) && e.x > front - 8 && e.x < front + 20) sim.breakEcho(e, k2, 'spray'); });
        }
      }
    },
    signals(sim, s) {
      if (!this.defeated && cfg.goal.every(id => s[id])) {
        this.defeated = true; sim.bossDown = true;
        sim.emit({ type: 'bossWin', boss: 'wave' });
      }
      if (this.defeated) s[cfg.out || 'calm'] = true;
    },
    solidAt(x, y) { return !this.defeated && cfg.wall != null && x > cfg.wall * T - 5; },
  };
};

// ---------------------------------------------------------------- 2장: 바람지기 부엉이 (the wind-keeper owl)
// The owl's gaze sweeps the clearing like a lighthouse beam; its wingbeats blow through the vents.
// Light all lanterns at once and it wakes from its nightmare.
Sim.BOSSES.owl = function (def, sim) {
  const cfg = def;
  const cx = cfg.at[0] * T + 8, cy = cfg.at[1] * T + 8, ey = cy - 4;
  return {
    kind: 'owl', ex: cx, ey,
    defeated: !!(sim.solved || sim.bossDown),
    ang: 0, gaze: [],
    step(sim) {
      if (this.defeated) { this.gaze = []; return; }
      const t = sim.t;
      // gaze sweeps back and forth between two angles (degrees), with a pause at each end
      const per = Math.round(cfg.gazePeriod * 60);
      const ph = t % per;
      const half = per / 2;
      const a0 = cfg.gazeFrom * Math.PI / 180, a1 = cfg.gazeTo * Math.PI / 180;
      const hold = Math.round((cfg.gazeHold || 0.6) * 60);
      let k;
      if (ph < hold) k = 0;
      else if (ph < half) k = (ph - hold) / (half - hold);
      else if (ph < half + hold) k = 1;
      else k = 1 - (ph - half - hold) / (half - hold);
      k = k * k * (3 - 2 * k);
      this.ang = a0 + (a1 - a0) * k;
      const half_w = (cfg.gazeWidth || 14) * Math.PI / 180, R = (cfg.gazeRange || 12) * T;
      // cast the gaze wedge: anyone inside with clear line of sight is frozen in place (caught)
      const hit = (b) => {
        const dx = b.x - cx, dy = b.y - 4 - ey, d = Math.hypot(dx, dy);
        if (d > R || d < 10) return false;
        let da = Math.atan2(dy, dx) - this.ang;
        while (da > Math.PI) da -= 2 * Math.PI; while (da < -Math.PI) da += 2 * Math.PI;
        if (Math.abs(da) > half_w) return false;
        return sim.losClear(cx, ey, b.x, b.y - 4);
      };
      if (!sim.caught && hit(sim.player)) sim.catchPlayer('gaze');
      sim.echoes.forEach((e, k2) => { if (!e.broken && hit(e)) sim.breakEcho(e, k2, 'seen'); });
    },
    signals(sim, s) {
      if (!this.defeated && cfg.goal.every(id => s[id])) {
        this.defeated = true; sim.bossDown = true;
        sim.emit({ type: 'bossWin', boss: 'owl' });
      }
      if (this.defeated) s[cfg.out || 'calm'] = true;
    },
    solidAt(x, y) { return !this.defeated && Math.abs(x - cx) < 14 && y > cy - 18 && y < cy + 10; },
  };
};

// ---------------------------------------------------------------- 3장: 자정의 그림자 (the midnight shadow)
// Clock hands sweep around the room's centre. A hand with `every` ticks like a real clock: it rests,
// then snaps `step` degrees in the last `snap` seconds of each beat, so its next position can be shown
// ahead of time. Bring light to every crystal at once.
Sim.BOSSES.midnight = function (def, sim) {
  const cfg = def;
  const cx = cfg.at[0] * T + 8, cy = cfg.at[1] * T + 8;
  const D2R = Math.PI / 180;
  const beat = (h) => Math.round(h.every * 60), snapT = (h) => Math.max(1, Math.round((h.snap || 0.15) * 60));
  const angle = (h, t) => {
    if (!h.every) return (h.start + (t / 60) * h.speed) * D2R;
    const per = beat(h), sn = snapT(h), n = Math.floor(t / per), ph = t - n * per;
    let f = ph < per - sn ? 0 : (ph - (per - sn)) / sn;
    f = f * f * (3 - 2 * f);
    return (h.start + h.step * (n + f)) * D2R;
  };
  return {
    kind: 'midnight', cx, cy,
    defeated: !!(sim.solved || sim.bossDown),
    hands: [],
    angle,
    step(sim) {
      this.hands = [];
      if (this.defeated) return;
      const t = sim.t;
      for (const h of cfg.hands) {
        const a = angle(h, t);
        const v = { a, len: h.len * T, w: h.w || 7, next: a, warn: 0, from: a };
        if (h.every) {
          const per = beat(h), sn = snapT(h), n = Math.floor(t / per), ph = t - n * per;
          v.from = (h.start + h.step * n) * D2R;
          v.next = (h.start + h.step * (n + 1)) * D2R;
          v.warn = Math.min(1, ph / Math.max(1, per - sn));
          if (ph === per - sn) sim.emit({ type: 'clockTick', big: h.len >= 5 });
        }
        this.hands.push(v);
        const hit = (b) => {
          const dx = b.x - cx, dy = b.y - cy;
          const along = dx * Math.cos(a) + dy * Math.sin(a);
          const across = -dx * Math.sin(a) + dy * Math.cos(a);
          return along > 10 && along < h.len * T && Math.abs(across) < (h.w || 7);
        };
        if (!sim.caught && hit(sim.player)) sim.catchPlayer('hand');
        sim.echoes.forEach((e, k2) => { if (!e.broken && hit(e)) sim.breakEcho(e, k2, 'hand'); });
      }
    },
    signals(sim, s) {
      if (!this.defeated && cfg.goal.every(id => s[id])) {
        this.defeated = true; sim.bossDown = true;
        sim.emit({ type: 'bossWin', boss: 'midnight' });
      }
      if (this.defeated) s[cfg.out || 'calm'] = true;
    },
    solidAt(x, y) { return !this.defeated && Math.hypot(x - cx, y - cy) < 12; },
  };
};

if (typeof module !== 'undefined' && module.exports) module.exports = Sim.BOSSES;
})(typeof globalThis !== 'undefined' ? globalThis : this);
