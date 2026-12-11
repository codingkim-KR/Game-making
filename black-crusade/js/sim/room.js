/* Room collision grid + kinematic AABB body movement. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const E = 0, SOLID = 1, PLAT = 2, SPIKE = 3, BREAK = 4, WATER = 5, CRUMB = 6;
  BC.TILE = { E, SOLID, PLAT, SPIKE, BREAK, WATER, CRUMB };
  const CH = { '#': SOLID, '=': PLAT, '^': SPIKE, 'B': BREAK, '~': WATER, 'x': CRUMB, '%': SOLID };

  class Room {
    constructor(def) {
      this.def = def;
      this.id = def.id;
      const rows = def.map;
      this.h = rows.length;
      this.w = Math.max.apply(null, rows.map(r => r.length));
      this.pw = this.w * T; this.ph = this.h * T;
      this.t = new Uint8Array(this.w * this.h);
      this.marks = [];          // {ch, x, y} non-terrain letters/digits (spawns, doors)
      for (let y = 0; y < this.h; y++) {
        const row = rows[y];
        for (let x = 0; x < this.w; x++) {
          const c = row[x] || '.';
          const v = CH[c];
          if (v !== undefined) this.t[y * this.w + x] = v;
          else if (c !== '.' && c !== ' ') this.marks.push({ ch: c, x, y });
        }
      }
      this.broken = new Set();
      this.movers = [];         // moving one-way platforms (lifts): {x0, x1, top, dx, dy} in px, see mechanisms.js
    }
    // outside the map, edge cells extend outward (openings at edges stay open)
    get(tx, ty) {
      if (tx < 0) tx = 0; else if (tx >= this.w) tx = this.w - 1;
      if (ty < 0) ty = 0; else if (ty >= this.h) return E;
      return this.t[ty * this.w + tx];
    }
    set(tx, ty, v) { if (tx >= 0 && ty >= 0 && tx < this.w && ty < this.h) this.t[ty * this.w + tx] = v; }
    solid(tx, ty) { const v = this.get(tx, ty); return v === SOLID || v === BREAK || v === CRUMB; }
    solidPx(px, py) { return this.solid(Math.floor(px / T), Math.floor(py / T)); }
    platPx(px, py) { return this.get(Math.floor(px / T), Math.floor(py / T)) === PLAT; }
    mark(ch) { return this.marks.find(m => m.ch === ch); }
    marksOf(ch) { return this.marks.filter(m => m.ch === ch); }
  }
  BC.Room = Room;

  // ---------------------------------------------------------------- bodies
  // x = centre, y = feet (bottom). w,h = box size.
  class Body {
    constructor(x, y, w, h) {
      this.x = x; this.y = y; this.w = w; this.h = h;
      this.vx = 0; this.vy = 0;
      this.ground = false; this.wasGround = false;
      this.wallL = false; this.wallR = false;
      this.hitWall = 0; this.hitCeil = false;
      this.dropT = 0;            // ticks of falling through one-way platforms
      this.onPlat = false;
      this.noClip = false;
    }
    box() { return [this.x - this.w / 2, this.y - this.h, this.w, this.h]; }
  }
  BC.Body = Body;

  const EPS = 0.001;
  function rowsOf(b) { return [Math.floor((b.y - b.h) / T), Math.floor((b.y - EPS) / T)]; }
  function colsOf(b) { return [Math.floor((b.x - b.w / 2) / T), Math.floor((b.x + b.w / 2 - EPS) / T)]; }

  function moveX(room, b, dx) {
    b.hitWall = 0;
    if (!dx) return;
    const steps = Math.ceil(Math.abs(dx) / 7);
    const s = dx / steps;
    for (let i = 0; i < steps; i++) {
      b.x += s;
      const [r0, r1] = rowsOf(b);
      if (s > 0) {
        const cx = Math.floor((b.x + b.w / 2 - EPS) / T);
        for (let r = r0; r <= r1; r++) if (room.solid(cx, r)) { b.x = cx * T - b.w / 2; b.hitWall = 1; return; }
      } else {
        const cx = Math.floor((b.x - b.w / 2) / T);
        for (let r = r0; r <= r1; r++) if (room.solid(cx, r)) { b.x = (cx + 1) * T + b.w / 2; b.hitWall = -1; return; }
      }
    }
  }

  // a mover under the feet: one-way, landed on only from above (top within the fall of this step)
  function moverAt(room, b, prevBottom, y) {
    if (!room.movers || !room.movers.length || b.dropT > 0) return null;
    const l = b.x - b.w / 2, r = b.x + b.w / 2;
    for (const m of room.movers) {
      if (r <= m.x0 || l >= m.x1) continue;
      if (prevBottom <= m.top + 0.01 + Math.max(0, -(m.dy || 0)) && y >= m.top) return m;
    }
    return null;
  }

  function moveY(room, b, dy) {
    b.hitCeil = false;
    const wasGround = b.ground;
    b.ground = false; b.onPlat = false; b.mover = null;
    if (!dy) { probeGround(room, b); return; }
    const steps = Math.ceil(Math.abs(dy) / 7);
    const s = dy / steps;
    for (let i = 0; i < steps; i++) {
      const prevBottom = b.y;
      b.y += s;
      const [c0, c1] = colsOf(b);
      if (s > 0) {
        const ry = Math.floor((b.y - EPS) / T);
        for (let c = c0; c <= c1; c++) {
          const v = room.get(c, ry);
          const top = ry * T;
          if (v === SOLID || v === BREAK || v === CRUMB || (v === PLAT && b.dropT <= 0 && prevBottom <= top + 0.01)) {
            b.y = top; b.vy = 0; b.ground = true; b.onPlat = v === PLAT; return;
          }
        }
        const mv = moverAt(room, b, prevBottom, b.y);
        if (mv) { b.y = mv.top; b.vy = 0; b.ground = true; b.onPlat = true; b.mover = mv; return; }
      } else {
        const ry = Math.floor((b.y - b.h) / T);
        for (let c = c0; c <= c1; c++) if (room.solid(c, ry)) { b.y = (ry + 1) * T + b.h; b.vy = 0; b.hitCeil = true; return; }
      }
    }
    if (!b.ground && dy >= 0) probeGround(room, b);
  }

  function probeGround(room, b) {
    if (b.vy < 0) return;
    if (room.movers && room.movers.length && b.dropT <= 0) {
      const l = b.x - b.w / 2, r = b.x + b.w / 2;
      for (const m of room.movers) if (r > m.x0 && l < m.x1 && Math.abs(b.y - m.top) <= 0.6) { b.y = m.top; b.ground = true; b.onPlat = true; b.mover = m; return; }
    }
    const [c0, c1] = colsOf(b);
    const ry = Math.floor((b.y + 0.5) / T);
    if (Math.abs(b.y - ry * T) > 0.6) return;
    for (let c = c0; c <= c1; c++) {
      const v = room.get(c, ry);
      if (v === SOLID || v === BREAK || v === CRUMB || (v === PLAT && b.dropT <= 0)) { b.ground = true; b.onPlat = v === PLAT; b.y = ry * T; return; }
    }
  }

  function sense(room, b) {
    const [r0, r1] = rowsOf(b);
    const rr0 = r0 + 1;   // ignore head row for wall contact (ledges)
    const cl = Math.floor((b.x - b.w / 2 - 1) / T), cr = Math.floor((b.x + b.w / 2 + 1 - EPS) / T);
    b.wallL = false; b.wallR = false;
    let nl = 0, nr = 0;
    for (let r = rr0; r <= r1; r++) { if (room.solid(cl, r)) nl++; if (room.solid(cr, r)) nr++; }
    b.wallL = nl >= 2; b.wallR = nr >= 2;
  }

  BC.phys = {
    move(room, b) {
      b.wasGround = b.ground;
      if (b.dropT > 0) b.dropT--;
      if (b.noClip) { b.x += b.vx; b.y += b.vy; return; }
      moveX(room, b, b.vx);
      if (b.hitWall) b.vx = 0;
      moveY(room, b, b.vy);
      sense(room, b);
    },
    moveX, moveY, probeGround, sense,
    // is there a grabbable ledge in front of the body's hands?
    ledge(room, b, face) {
      const handY = b.y - b.h + 4;
      const fx = face > 0 ? b.x + b.w / 2 + 2 : b.x - b.w / 2 - 2;
      const tx = Math.floor(fx / T);
      const ty = Math.floor(handY / T);
      // tile at hand height solid, tile above it free, and the body's column above is free
      for (const r of [ty, ty + 1]) {
        if (room.solid(tx, r) && !room.solid(tx, r - 1) && !room.solid(tx, r - 2) && !room.solid(tx, r - 3)) {
          const top = r * T;
          if (Math.abs(top - handY) <= 9) {
            const headCol = Math.floor(b.x / T);
            if (!room.solid(headCol, r - 1) && !room.solid(headCol, r - 2)) return { x: face > 0 ? tx * T : (tx + 1) * T, y: top };
          }
        }
      }
      return null;
    },
    // feet position after climbing onto that ledge, if the body fits
    standOn(room, b, ledge, face) {
      const x = ledge.x + face * (b.w / 2 + 2);
      const y = ledge.y;
      const c0 = Math.floor((x - b.w / 2) / T), c1 = Math.floor((x + b.w / 2 - EPS) / T);
      const r0 = Math.floor((y - b.h) / T), r1 = Math.floor((y - EPS) / T);
      for (let c = c0; c <= c1; c++) for (let r = r0; r <= r1; r++) if (room.solid(c, r)) return null;
      return { x, y };
    },
    raySolid(room, x0, y0, x1, y1) {
      const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 6);
      for (let i = 1; i < n; i++) {
        const t = i / n;
        if (room.solidPx(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)) return true;
      }
      return false;
    },
  };
})(typeof window !== 'undefined' ? window : globalThis);
