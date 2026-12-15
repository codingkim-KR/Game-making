/* 윤슬: 새벽을 켜는 아이 — deterministic room simulation (60 ticks/s).
   No rendering here: the same code runs in the browser and in Node tests. */
(function (root) {
'use strict';

const T = 16, RW = 20, RH = 11, PW = RW * T, PH = RH * T;
const SPEED = 1.15;            // px per tick (69 px/s)
const BW = 4, BH = 3;          // body half extents (feet box)
const FLASH_CD = 40, FLASH_STUN = 150, FLASH_R = 38, ACT_R = 18, LIGHT_R = 24;
const TALK_R = 22;   // people and signs answer from a little farther than levers, so standing beside them is enough
const MAX_REC = 60 * 150;      // 2.5 minutes per attempt
const DIRS = { r: [1, 0], l: [-1, 0], u: [0, -1], d: [0, 1] };
const DIRN = ['d', 'l', 'r', 'u'];

// ---------- terrain ----------
// solid: '#'(wall) 'T'(tree) 'H'(house) 'F'(fence) 'R'(rock) '~'(water) 'B'(bush) 'W'(brick)
// walk : '.'(floor) ','(path) ':'(alt floor) '='(bridge/planks) '_'(sand) '"'(flowers)
// hazard: 'o'(pit) 'x'(crumble floor, object)
const SOLID_T = new Set(['#', 'T', 'H', 'F', 'R', '~', 'B', 'W', 'K', 'Y']);
const PIT_T = new Set(['o']);

// ---------- tiny boolean expression compiler for door conditions ----------
function compileCond(src) {
  if (src == null || src === '') return () => false;
  const toks = String(src).match(/[A-Za-z0-9_]+|[&|!()]/g) || [];
  let i = 0;
  function prim() {
    const t = toks[i++];
    if (t === '!') { const f = prim(); return s => !f(s); }
    if (t === '(') { const f = orE(); i++; return f; }
    if (t === 'true') return () => true;
    return s => !!s[t];
  }
  function andE() { let f = prim(); while (toks[i] === '&') { i++; const a = f, b = prim(); f = s => a(s) && b(s); } return f; }
  function orE() { let f = andE(); while (toks[i] === '|') { i++; const a = f, b = andE(); f = s => a(s) || b(s); } return f; }
  return orE();
}

function tileAt(px, py) { return [Math.floor(px / T), Math.floor(py / T)]; }

class Recording {
  constructor() { this.xs = new Float32Array(MAX_REC); this.ys = new Float32Array(MAX_REC); this.fl = new Uint8Array(MAX_REC); this.n = 0; }
  push(x, y, flags) { if (this.n >= MAX_REC) return; this.xs[this.n] = x; this.ys[this.n] = y; this.fl[this.n] = flags; this.n++; }
  trimmed() { const r = new Recording(); r.xs = this.xs.slice(0, this.n); r.ys = this.ys.slice(0, this.n); r.fl = this.fl.slice(0, this.n); r.n = this.n; return r; }
}
// flags: bit0 act, bit1 flash, bits2-3 dir index, bit4 moving

class RoomSim {
  constructor(def, opts = {}) {
    this.def = def;
    this.id = def.id;
    this.maxEchoes = def.echoes || 0;
    this.loopLimit = def.loopLimit || 0;
    this.solved = !!opts.solved;
    this.flagsGlobal = opts.flags || {};
    this.entry = opts.entry || { x: def.start[0] * T + 8, y: def.start[1] * T + 10, dir: def.startDir || 'd' };
    this.echoes = [];
    this.parse();
    this.run = new Recording();
    this.events = [];
    this.resetLoop(true);
  }

  // ---------- parsing ----------
  parse() {
    const d = this.def, L = d.legend || {};
    this.ter = [];
    this.objs = [];
    this.sentDefs = [];
    for (let y = 0; y < RH; y++) {
      const row = (d.map[y] || '').padEnd(RW, '#');
      const tr = [];
      for (let x = 0; x < RW; x++) {
        const c = row[x];
        const lg = L[c];
        if (lg) {
          tr.push(lg.floor || d.floor || '.');
          const o = Object.assign({ tx: x, ty: y, ch: c }, lg);
          if (o.type === 'sentinel') { this.sentDefs.push(o); continue; }
          if (o.type === 'npc' || o.type === 'sign' || o.type === 'deco') { o.solid = o.solid !== false; }
          this.objs.push(o);
        } else if (c === 'x') { tr.push('.'); this.objs.push({ type: 'crumble', tx: x, ty: y, ch: c }); }
        else tr.push(c);
      }
      this.ter.push(tr);
    }
    for (const o of this.objs) {
      if (o.type === 'door' || o.type === 'gate' || o.type === 'bridge' || o.type === 'emitter') o.condF = compileCond(o.need != null ? o.need : (o.type === 'emitter' ? 'true' : ''));
      if (o.type === 'door' && o.invert) { const f = o.condF; o.condF = s => !f(s); }
      if (o.type === 'mirror') o.base = o.m || '/';
    }
    this.extraSolids = (d.solids || []).map(([x, y]) => x + ',' + y);
  }

  // ---------- loop control ----------
  resetLoop(first) {
    this.t = 0;
    this.caught = 0; this.caughtReason = '';
    this.signals = {};
    this.beams = [];
    for (const o of this.objs) {
      o.on = false; o.lit = 0; o.rungT = -9999; o.state = 0; o.timer = 0; o.pressed = false;
      if (o.type === 'door' || o.type === 'gate' || o.type === 'bridge') { o.open = this.solved && o.type === 'door' && !o.loopOnly ? true : !!o.startOpen; o.amt = o.open ? 1 : 0; }
      if (o.type === 'lever') o.on = !!o.startOn;
      if (o.type === 'mirror') o.m = o.base;
      if (o.type === 'npc' && o.path) { o.pi = 0; }
    }
    this.sents = this.sentDefs.map((s, i) => ({
      i, x: s.tx * T + 8, y: s.ty * T + 10, dir: s.dir || 'd', ang: dirAngle(s.dir || 'd'),
      path: (s.path || [[s.tx, s.ty]]).map(p => [p[0] * T + 8, p[1] * T + 10]), pi: 0, wait: 0,
      state: 'patrol', stun: 0, target: null, lost: 0, alert: 0, speed: s.speed || 0.62, chase: s.chase || 0.95,
      range: (s.range || 4.5) * T, fov: (s.fov || 38) * Math.PI / 180, spin: s.spin || 0, pause: s.pause || 40, eat: 0, immune: !!s.immune,
    }));
    this.player = { x: this.entry.x, y: this.entry.y, dir: this.entry.dir || 'd', moving: false, flashCd: 0, walkT: 0, gx: 0, gy: 0 };
    this.run = new Recording();
    for (const e of this.echoes) { e.broken = false; e.brokenT = 0; e.x = e.rec.xs[0]; e.y = e.rec.ys[0]; e.dir = DIRN[(e.rec.fl[0] >> 2) & 3]; e.done = false; e.moving = false; }
    this.boss = this.def.boss ? makeBoss(this.def.boss, this) : null;
    this.computeSignals();
    this.updateDoors(true);
    this.emit({ type: first ? 'start' : 'loop' });
  }
  rewind() {
    if (!this.maxEchoes) return false;
    if (this.run.n < 4) { this.retry(); return false; }
    const rec = this.run.trimmed();
    let replaced = false;
    if (this.echoes.length >= this.maxEchoes) { this.echoes.pop(); replaced = true; }
    this.echoes.push({ rec, broken: false, x: rec.xs[0], y: rec.ys[0], dir: 'd', id: (this.echoSerial = (this.echoSerial || 0) + 1) });
    const runEnd = { x: this.player.x, y: this.player.y };
    this.resetLoop();
    this.emit({ type: 'rewind', replaced, from: runEnd });
    return true;
  }
  retry() { this.resetLoop(); this.emit({ type: 'retry' }); }
  undoEcho() { if (!this.echoes.length) return false; this.echoes.pop(); this.resetLoop(); this.emit({ type: 'undo' }); return true; }
  clearEchoes() { this.echoes = []; this.resetLoop(); this.emit({ type: 'clear' }); }
  emit(e) { this.events.push(e); }
  takeEvents() { const e = this.events; this.events = []; return e; }

  // ---------- queries ----------
  terrain(tx, ty) { if (tx < 0 || ty < 0 || tx >= RW || ty >= RH) return null; return this.ter[ty][tx]; }
  objAt(tx, ty, type) { for (const o of this.objs) if (o.tx === tx && o.ty === ty && (!type || o.type === type)) return o; return null; }
  isSolidTile(tx, ty, forSent) {
    if (tx < 0 || ty < 0 || tx >= RW || ty >= RH) return this.edgeSolid(tx, ty);
    const c = this.ter[ty][tx];
    if (SOLID_T.has(c)) return true;
    if (this.extraSolids.length && this.extraSolids.includes(tx + ',' + ty)) return true;
    for (const o of this.objs) {
      if (o.tx !== tx || o.ty !== ty) continue;
      if (o.type === 'door' || o.type === 'gate') { if (o.amt < 0.5) return true; }
      else if (o.type === 'bridge') { /* walkable when open, pit otherwise */ }
      else if (o.type === 'lever' || o.type === 'brazier' || o.type === 'bell' || o.type === 'crystal' || o.type === 'emitter' || o.type === 'mirror' || o.type === 'pillar') return true;
      else if ((o.type === 'npc' || o.type === 'sign' || o.type === 'deco') && o.solid) return true;
    }
    if (forSent && this.isPit(tx * T + 8, ty * T + 8)) return true;
    return false;
  }
  edgeSolid(tx, ty) {
    // outside the room: passable only through an exit gap (the edge tile next to it is walkable)
    const cx = clamp(tx, 0, RW - 1), cy = clamp(ty, 0, RH - 1);
    if (SOLID_T.has(this.ter[cy][cx])) return true;
    const ex = this.def.exits || {};
    if (tx < 0 && ex.w) return false; if (tx >= RW && ex.e) return false;
    if (ty < 0 && ex.n) return false; if (ty >= RH && ex.s) return false;
    return true;
  }
  isPitObj(tx, ty) {
    for (const o of this.objs) {
      if (o.tx !== tx || o.ty !== ty) continue;
      if (o.type === 'crumble' && o.state === 2) return true;
      if (o.type === 'bridge' && o.amt < 0.5) return true;
    }
    return false;
  }
  isPit(px, py) {
    const [tx, ty] = tileAt(px, py);
    const c = this.terrain(tx, ty);
    if (c && PIT_T.has(c)) { const o = this.objAt(tx, ty, 'bridge'); if (!o || o.amt < 0.5) return true; return false; }
    return this.isPitObj(tx, ty);
  }
  boxHitsSolid(x, y, forSent) {
    const x0 = Math.floor((x - BW) / T), x1 = Math.floor((x + BW - 0.001) / T);
    const y0 = Math.floor((y - BH) / T), y1 = Math.floor((y + BH - 0.001) / T);
    for (let ty = y0; ty <= y1; ty++) for (let tx = x0; tx <= x1; tx++) if (this.isSolidTile(tx, ty, forSent)) return true;
    if (this.boss && this.boss.solidAt && this.boss.solidAt(x, y)) return true;
    return false;
  }
  bodies() {
    const out = [];
    if (!this.caught) out.push(this.player);
    for (const e of this.echoes) if (!e.broken) out.push(e);
    return out;
  }
  bodyOnTile(tx, ty) {
    for (const b of this.bodies()) { const [bx, by] = tileAt(b.x, b.y); if (bx === tx && by === ty) return true; }
    return false;
  }
  losClear(x0, y0, x1, y1) {
    const dx = x1 - x0, dy = y1 - y0, dist = Math.hypot(dx, dy), n = Math.ceil(dist / 4);
    for (let i = 1; i < n; i++) {
      const px = x0 + dx * i / n, py = y0 + dy * i / n;
      const [tx, ty] = tileAt(px, py);
      const c = this.terrain(tx, ty);
      if (c === null) return false;
      if (c === '#' || c === 'T' || c === 'H' || c === 'W' || c === 'K' || c === 'R') return false;
      for (const o of this.objs) if (o.tx === tx && o.ty === ty && (o.type === 'door' || o.type === 'gate') && o.amt < 0.5) return false;
    }
    return true;
  }

  // ---------- main step ----------
  step(inp) {
    inp = inp || {};
    const P = this.player;
    if (this.caught) {
      this.caught--;
      if (this.caught === 0) { this.resetLoop(); this.emit({ type: 'retry', after: 'caught' }); }
      return;
    }
    const t = this.t;
    // ---- player movement
    let mx = inp.mx || 0, my = inp.my || 0;
    const l = Math.hypot(mx, my);
    if (l > 1) { mx /= l; my /= l; }
    P.moving = l > 0.1;
    if (P.moving) {
      if (Math.abs(mx) > Math.abs(my) + 0.01) P.dir = mx > 0 ? 'r' : 'l'; else if (Math.abs(my) > 0.01) P.dir = my > 0 ? 'd' : 'u';
      P.walkT++;
    } else P.walkT = 0;
    // wind push
    const g = this.gustAt(P.x, P.y);
    this.moveBody(P, mx * SPEED + g[0], my * SPEED + g[1]);
    // ---- actions
    let flags = (DIRN.indexOf(P.dir) & 3) << 2 | (P.moving ? 16 : 0);
    if (P.flashCd > 0) P.flashCd--;
    if (inp.act) { flags |= 1; this.doAct(P, true); }
    if (inp.flash && P.flashCd <= 0) { flags |= 2; P.flashCd = FLASH_CD; this.doFlash(P, true); }
    this.run.push(P.x, P.y, flags);
    // ---- echoes
    for (let k = 0; k < this.echoes.length; k++) {
      const e = this.echoes[k];
      if (e.broken) continue;
      const r = e.rec;
      if (t < r.n) {
        e.px = e.x; e.py = e.y;
        e.x = r.xs[t]; e.y = r.ys[t];
        const f = r.fl[t];
        e.dir = DIRN[(f >> 2) & 3]; e.moving = !!(f & 16); e.done = false;
        if (f & 1) this.doAct(e, false);
        if (f & 2) this.doFlash(e, false);
        if (this.boxHitsSolid(e.x, e.y, false)) { this.breakEcho(e, k, 'blocked'); continue; }
      } else { e.done = true; e.moving = false; }
      if (this.isPit(e.x, e.y)) { this.breakEcho(e, k, 'fell'); continue; }
    }
    // ---- world
    this.updateCrumbles();
    this.updateTimers();
    this.computeSignals();
    this.updateDoors(false);
    this.updateSentinels();
    if (this.boss) this.boss.step(this);
    // ---- player hazards
    if (!this.caught) {
      if (this.isPit(P.x, P.y)) this.catchPlayer('fell');
      else if (this.boxHitsSolid(P.x, P.y, false) && this.crushCheck(P)) this.catchPlayer('crushed');
    }
    this.t++;
    if (this.loopLimit && this.t >= this.loopLimit && !this.caught) { this.emit({ type: 'timeup' }); this.rewind(); }
  }
  crushCheck(b) {
    const [tx, ty] = tileAt(b.x, b.y);
    for (const o of this.objs) if ((o.type === 'door' || o.type === 'gate') && o.amt < 0.5 && Math.abs(o.tx * T + 8 - b.x) < 8 + BW && Math.abs(o.ty * T + 8 - b.y) < 8 + BH) return true;
    return !!(this.boss && this.boss.solidAt && this.boss.solidAt(b.x, b.y));
  }
  catchPlayer(reason) {
    if (this.caught) return;
    this.caught = 46; this.caughtReason = reason;
    this.emit({ type: 'caught', reason, x: this.player.x, y: this.player.y });
  }
  breakEcho(e, k, reason) {
    e.broken = true;
    this.emit({ type: 'echoBreak', k, reason, x: e.x, y: e.y });
  }
  moveBody(b, vx, vy) {
    const stepAxis = (ax, v) => {
      if (!v) return false;
      const n = Math.ceil(Math.abs(v) / 0.25), dv = v / n;
      for (let i = 0; i < n; i++) {
        const nx = ax === 0 ? b.x + dv : b.x, ny = ax === 1 ? b.y + dv : b.y;
        if (this.boxHitsSolid(nx, ny, false)) return true;
        b.x = nx; b.y = ny;
      }
      return false;
    };
    const hx = stepAxis(0, vx), hy = stepAxis(1, vy);
    // corner assist: when pushing straight into a corner, slide toward the nearby free lane
    if (hx && Math.abs(vy) < 0.01) this.nudge(b, 1, Math.sign(vx), 0);
    if (hy && Math.abs(vx) < 0.01) this.nudge(b, 0, 0, Math.sign(vy));
  }
  nudge(b, axis, sx, sy) {
    for (let off = 1; off <= 6; off++) for (const sg of [1, -1]) {
      const ox = axis === 0 ? sg * off : 0, oy = axis === 1 ? sg * off : 0;
      if (!this.boxHitsSolid(b.x + ox, b.y + oy, false) && !this.boxHitsSolid(b.x + ox + sx, b.y + oy + sy, false)) {
        const mx = Math.sign(ox) * 0.7, my = Math.sign(oy) * 0.7;
        if (!this.boxHitsSolid(b.x + mx, b.y + my, false)) { b.x += mx; b.y += my; }
        return;
      }
    }
  }
  gustAt(x, y) {
    let gx = 0, gy = 0;
    for (const o of this.objs) {
      if (o.type !== 'vent') continue;
      const per = o.period || 180, dur = o.dur || 50, ph = o.phase || 0;
      const k = (this.t + per - ph) % per;
      if (k >= dur) continue;
      const [dx, dy] = DIRS[o.dir || 'r'];
      const len = (o.len || 6);
      // lane: tiles from vent along dir until solid
      const lx = Math.floor(x / T), ly = Math.floor(y / T);
      for (let i = 1; i <= len; i++) {
        const tx = o.tx + dx * i, ty = o.ty + dy * i;
        if (this.isSolidTile(tx, ty, false)) break;
        if (tx === lx && ty === ly) { const s = (o.power || 1.7) * (k < 8 ? k / 8 : 1); gx += dx * s; gy += dy * s; break; }
      }
    }
    return [gx, gy];
  }
  // What the act key reaches from b: the nearest lever or mirror within ACT_R, or (the player only) the nearest person or
  // sign within TALK_R, measured from the middle of wide things such as the bed. The game's [Z] bubble uses this too.
  actTarget(b, isPlayer) {
    let best = null, bd = Infinity;
    for (const o of this.objs) {
      let r, ox = o.tx * T + 8;
      if (o.type === 'lever' || o.type === 'mirror') r = ACT_R;
      else if (isPlayer && (o.type === 'npc' || o.type === 'sign')) { r = TALK_R; ox += (o.ox || 0) + ((o.w || 1) - 1) * 8; }
      else continue;
      const d = (ox - b.x) ** 2 + (o.ty * T + 8 - b.y) ** 2;
      if (d < r * r && d < bd) { bd = d; best = o; }
    }
    return best;
  }
  doAct(b, isPlayer) {
    const best = this.actTarget(b, isPlayer);
    if (!best) return;
    if (best.type === 'lever') { best.on = !best.on; this.emit({ type: 'lever', on: best.on, x: best.tx * T + 8, y: best.ty * T + 8, echo: !isPlayer }); }
    else if (best.type === 'mirror') { best.m = best.m === '/' ? '\\' : '/'; best.springT = this.t; this.emit({ type: 'mirror', x: best.tx * T + 8, y: best.ty * T + 8, echo: !isPlayer }); }
    else if (isPlayer) this.emit({ type: 'talk', obj: best });
  }
  doFlash(b, isPlayer) {
    this.emit({ type: 'flash', x: b.x, y: b.y - 6, echo: !isPlayer });
    for (const s of this.sents) {
      if (!s.immune && (s.x - b.x) ** 2 + (s.y - b.y) ** 2 < FLASH_R * FLASH_R && this.losClear(b.x, b.y - 4, s.x, s.y - 4)) {
        s.stun = FLASH_STUN; s.state = 'stun'; s.target = null; this.emit({ type: 'stun', x: s.x, y: s.y });
      }
    }
    for (const o of this.objs) {
      const ox = o.tx * T + 8, oy = o.ty * T + 8, d = (ox - b.x) ** 2 + (oy - b.y) ** 2;
      if (d > LIGHT_R * LIGHT_R) continue;
      if (o.type === 'brazier') { if (!o.lit) this.emit({ type: 'brazier', x: ox, y: oy }); o.lit = o.dur || 240; }
      if (o.type === 'bell') { o.rungT = this.t; this.emit({ type: 'bell', x: ox, y: oy, id: o.id }); }
    }
    if (this.boss && this.boss.onFlash) this.boss.onFlash(this, b);
  }
  updateCrumbles() {
    for (const o of this.objs) {
      if (o.type !== 'crumble') continue;
      if (o.state === 0) { if (this.bodyOnTile(o.tx, o.ty)) { o.state = 1; o.timer = o.delay || 28; this.emit({ type: 'crack', x: o.tx * T + 8, y: o.ty * T + 8 }); } }
      else if (o.state === 1) { if (--o.timer <= 0) { o.state = 2; this.emit({ type: 'crumble', x: o.tx * T + 8, y: o.ty * T + 8 }); } }
    }
  }
  updateTimers() {
    for (const o of this.objs) if (o.type === 'brazier' && o.lit > 0) { o.lit--; if (!o.lit) this.emit({ type: 'brazierOut', x: o.tx * T + 8, y: o.ty * T + 8 }); }
    // clockwork mirrors spring back to their resting angle
    if (!this.bossDown) for (const o of this.objs) if (o.type === 'mirror' && o.spring && o.m !== o.base && this.t - o.springT >= o.spring) { o.m = o.base; this.emit({ type: 'mirror', x: o.tx * T + 8, y: o.ty * T + 8, echo: true, spring: true }); }
  }
  computeSignals() {
    const s = this.signals;
    for (const k in s) s[k] = false;
    for (const o of this.objs) {
      if (!o.id) continue;
      if (o.type === 'plate') { const p = this.bodyOnTile(o.tx, o.ty) || (this.boss && this.boss.onPlate && this.boss.onPlate(o)); if (p !== o.pressed) this.emit({ type: 'plate', on: p, x: o.tx * T + 8, y: o.ty * T + 8 }); o.pressed = p; if (p) s[o.id] = true; else if (s[o.id] === undefined) s[o.id] = false; }
      else if (o.type === 'lever') { if (o.on) s[o.id] = true; }
      else if (o.type === 'brazier') { if (o.lit > 0) s[o.id] = true; }
      else if (o.type === 'bell') { if (this.t - o.rungT < (o.window || 90)) s[o.id] = true; }
    }
    // global flags usable in conditions
    for (const k in this.flagsGlobal) if (this.flagsGlobal[k]) s['F_' + k] = true;
    // timed gates
    const sec = this.t / 60;
    s.T = true;
    // beams (light) – computed after plates/levers so mirrors & emitters can depend on them
    this.traceBeams();
    for (const o of this.objs) if (o.type === 'crystal' && o.id && o.lit) s[o.id] = true;
    if (this.boss && this.boss.signals) this.boss.signals(this, s);
    this.sec = sec;
  }
  traceBeams() {
    this.beams = [];
    for (const o of this.objs) if (o.type === 'crystal') o.lit = false;
    for (const em of this.objs) {
      if (em.type !== 'emitter') continue;
      if (!em.condF(this.signals)) continue;
      let [dx, dy] = DIRS[em.dir || 'r'];
      let x = em.tx, y = em.ty, segs = [], sx = x * T + 8, sy = y * T + 8, guard = 0;
      while (guard++ < 80) {
        const nx = x + dx, ny = y + dy;
        const c = this.terrain(nx, ny);
        if (c === null || c === '#' || c === 'W' || c === 'T' || c === 'H' || c === 'K' || c === 'R' || c === 'B' || c === 'F' || c === 'Y') { segs.push([sx, sy, x * T + 8 + dx * 8, y * T + 8 + dy * 8]); break; }
        // bodies block the light
        let blocked = null;
        for (const b of this.bodies()) { const [bx, by] = tileAt(b.x, b.y - 3); if (bx === nx && by === ny) { blocked = b; break; } }
        if (blocked) { const bxp = dx ? blocked.x - dx * 3 : nx * T + 8, byp = dy ? blocked.y - 3 - dy * 3 : ny * T + 8; segs.push([sx, sy, bxp, byp]); break; }
        const o = this.objAt(nx, ny);
        if (o && (o.type === 'door' || o.type === 'gate') && o.amt < 0.5) { segs.push([sx, sy, nx * T + 8 - dx * 8, ny * T + 8 - dy * 8]); break; }
        if (o && o.type === 'mirror') {
          const cx = nx * T + 8, cy = ny * T + 8; segs.push([sx, sy, cx, cy]);
          if (o.m === '/') { [dx, dy] = [-dy, -dx]; } else { [dx, dy] = [dy, dx]; }
          sx = cx; sy = cy; x = nx; y = ny; continue;
        }
        if (o && o.type === 'crystal') { o.lit = true; segs.push([sx, sy, nx * T + 8, ny * T + 8]); break; }
        if (o && (o.type === 'lever' || o.type === 'brazier' || o.type === 'bell' || o.type === 'emitter' || o.type === 'pillar' || ((o.type === 'npc' || o.type === 'deco') && o.solid))) { segs.push([sx, sy, nx * T + 8 - dx * 8, ny * T + 8 - dy * 8]); break; }
        // sentinels in the light are stunned
        for (const s of this.sents) { const [qx, qy] = tileAt(s.x, s.y - 3); if (qx === nx && qy === ny && s.state !== 'stun') { s.stun = 40; s.state = 'stun'; s.target = null; } }
        x = nx; y = ny;
      }
      this.beams.push(segs);
    }
  }
  updateDoors(instant) {
    const s = this.signals, sec = this.t / 60;
    for (const o of this.objs) {
      if (o.type === 'door' || o.type === 'bridge') {
        const want = (this.solved && o.type === 'door' && !o.loopOnly) ? true : o.condF(s);
        if (want !== o.open) { o.open = want; this.emit({ type: o.type === 'door' ? 'door' : 'bridge', open: want, x: o.tx * T + 8, y: o.ty * T + 8 }); }
      } else if (o.type === 'gate') {
        // timed gate: open during [a,b) seconds of every period (or of the loop)
        const per = o.period || 0, a = o.a || 0, b = o.b || 1;
        const tt = per ? sec % per : sec;
        const want = (tt >= a && tt < b) || (o.need ? o.condF(s) : false);
        if (want !== o.open) { o.open = want; this.emit({ type: 'gate', open: want, x: o.tx * T + 8, y: o.ty * T + 8 }); }
      } else continue;
      const prev = o.amt;
      if (instant) o.amt = o.open ? 1 : 0;
      else o.amt = clamp(o.amt + (o.open ? 0.125 : -0.125), 0, 1);
      if (prev >= 0.5 && o.amt < 0.5) {
        // closing: crush anything inside
        const cx = o.tx * T + 8, cy = o.ty * T + 8;
        for (let k = 0; k < this.echoes.length; k++) { const e = this.echoes[k]; if (!e.broken && Math.abs(e.x - cx) < 8 + BW - 1 && Math.abs(e.y - cy) < 8 + BH - 1) this.breakEcho(e, k, 'crushed'); }
        const P = this.player; if (!this.caught && Math.abs(P.x - cx) < 8 + BW - 1 && Math.abs(P.y - cy) < 8 + BH - 1) this.catchPlayer('crushed');
      }
    }
  }
  // ---------- sentinels ("멈춤이") ----------
  updateSentinels() {
    for (const s of this.sents) {
      if (s.eat > 0) { s.eat--; continue; }
      if (s.state === 'stun') { if (--s.stun <= 0) { s.state = 'return'; } continue; }
      // look for targets
      let tgt = null, td = 1e9;
      const cands = [];
      if (!this.caught) cands.push(this.player);
      for (const e of this.echoes) if (!e.broken) cands.push(e);
      for (const b of cands) {
        const dx = b.x - s.x, dy = b.y - s.y, d = Math.hypot(dx, dy);
        if (d > s.range) continue;
        const near = d < 14;
        let da = Math.atan2(dy, dx) - s.ang; while (da > Math.PI) da -= 2 * Math.PI; while (da < -Math.PI) da += 2 * Math.PI;
        if ((near || Math.abs(da) <= s.fov) && this.losClear(s.x, s.y - 4, b.x, b.y - 4)) { if (d < td) { td = d; tgt = b; } }
      }
      if (s.state === 'patrol' || s.state === 'return') {
        if (tgt) { s.state = 'alert'; s.alert = 18; s.target = tgt; this.emit({ type: 'spotted', x: s.x, y: s.y, echo: tgt !== this.player }); continue; }
        const [px, py] = s.state === 'return' ? this.nearestWaypoint(s) : s.path[s.pi];
        const dx = px - s.x, dy = py - s.y, d = Math.hypot(dx, dy);
        if (d < 0.8) {
          if (s.state === 'return') { s.state = 'patrol'; s.pi = s.path.findIndex(p => p[0] === px && p[1] === py); if (s.pi < 0) s.pi = 0; }
          if (s.wait > 0) { s.wait--; if (s.spin) s.ang += s.spin; continue; }
          if (s.path.length > 1) { s.pi = (s.pi + 1) % s.path.length; s.wait = s.pause; }
          else if (s.spin) s.ang += s.spin;
          continue;
        }
        const sp = Math.min(s.speed, d);
        this.moveSent(s, dx / d * sp, dy / d * sp);
        s.ang = turnTo(s.ang, Math.atan2(dy, dx), 0.12);
      } else if (s.state === 'alert') {
        s.ang = turnTo(s.ang, Math.atan2(s.target.y - s.y, s.target.x - s.x), 0.3);
        if (--s.alert <= 0) s.state = 'chase';
      } else if (s.state === 'chase') {
        const b = s.target;
        if (!b || b.broken || (b === this.player && this.caught)) { s.state = 'return'; s.target = null; continue; }
        // switch to a closer visible target
        if (tgt && tgt !== b && td < Math.hypot(b.x - s.x, b.y - s.y) - 8) s.target = tgt;
        const T2 = s.target;
        const dx = T2.x - s.x, dy = T2.y - s.y, d = Math.hypot(dx, dy);
        const seen = d < s.range * 1.6 && this.losClear(s.x, s.y - 4, T2.x, T2.y - 4);
        if (!seen) { if (++s.lost > 50) { s.state = 'return'; s.target = null; s.lost = 0; continue; } } else s.lost = 0;
        if (d < 9) {
          if (T2 === this.player) this.catchPlayer('shadow');
          else { const k = this.echoes.indexOf(T2); this.breakEcho(T2, k, 'shadow'); }
          s.state = 'return'; s.target = null; s.eat = 40; continue;
        }
        this.moveSent(s, dx / d * s.chase, dy / d * s.chase);
        s.ang = turnTo(s.ang, Math.atan2(dy, dx), 0.25);
      }
    }
  }
  nearestWaypoint(s) { let best = s.path[0], bd = 1e9; for (const p of s.path) { const d = (p[0] - s.x) ** 2 + (p[1] - s.y) ** 2; if (d < bd) { bd = d; best = p; } } return best; }
  moveSent(s, vx, vy) {
    const nx = s.x + vx; if (!this.boxHitsSolid(nx, s.y, true)) s.x = nx;
    const ny = s.y + vy; if (!this.boxHitsSolid(s.x, ny, true)) s.y = ny;
  }

  // ---------- state helpers for the renderer ----------
  solvedNow() { return this.def.goal ? !!this.signals[this.def.goal] : false; }
  exitDir() {
    const P = this.player;
    if (P.x < -2) return 'w'; if (P.x > PW + 2) return 'e'; if (P.y < -2) return 'n'; if (P.y > PH + 2) return 's';
    return null;
  }
}

function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
function dirAngle(d) { return d === 'r' ? 0 : d === 'd' ? Math.PI / 2 : d === 'l' ? Math.PI : -Math.PI / 2; }
function turnTo(a, b, k) { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return a + clamp(d, -k, k); }

// ---------- bosses (filled in by bosses.js) ----------
const BOSSES = {};
function makeBoss(def, sim) { const f = BOSSES[def.kind]; return f ? f(def, sim) : null; }

const Sim = { RoomSim, Recording, T, RW, RH, PW, PH, SPEED, FLASH_R, LIGHT_R, DIRS, DIRN, BOSSES, compileCond, clamp, turnTo, dirAngle, tileAt, SOLID_T };
if (typeof module !== 'undefined' && module.exports) module.exports = Sim;
root.Sim = Sim;
})(typeof globalThis !== 'undefined' ? globalThis : this);
