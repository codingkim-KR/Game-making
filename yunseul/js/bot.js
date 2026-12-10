/* 윤슬 — scripted input driver shared by the headless solver and the in-browser test bot. */
(function (root) {
'use strict';
const Sim = root.Sim || (typeof require !== 'undefined' ? require('./sim.js') : null);
const { T, RW, RH } = Sim;
function bfs(sim, from, to) {
  const key = (x, y) => x + ',' + y;
  const passable = (x, y) => {
    if (x < 0 || y < 0 || x >= RW || y >= RH) return false;
    const c = sim.ter[y][x];
    if (Sim.SOLID_T.has(c)) return false;
    if (sim.extraSolids && sim.extraSolids.includes(x + ',' + y)) return false;
    const o = sim.objAt(x, y);
    if (o && ['lever', 'brazier', 'bell', 'crystal', 'emitter', 'mirror', 'pillar'].includes(o.type)) return false;
    if (o && (o.type === 'npc' || o.type === 'sign' || o.type === 'deco') && o.solid) return false;
    if (c === 'o') { const br = sim.objAt(x, y, 'bridge'); if (!br) return false; }
    return true;
  };
  const q = [from], prev = new Map([[key(...from), null]]);
  while (q.length) {
    const [x, y] = q.shift();
    if (x === to[0] && y === to[1]) break;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx, ny = y + dy, k = key(nx, ny);
      if (prev.has(k) || !passable(nx, ny)) continue;
      prev.set(k, [x, y]); q.push([nx, ny]);
    }
  }
  if (!prev.has(key(...to))) return null;
  const out = []; let cur = to;
  while (cur) { out.unshift(cur); cur = prev.get(key(...cur)); }
  return out;
}

function* driver(sim, script) {
  for (const cmd of script) {
    const [op, a, b] = cmd;
    if (op === 'wait') { for (let i = 0; i < a; i++) yield {}; }
    else if (op === 'until') { while (sim.t < a) yield {}; }
    else if (op === 'act') { yield { act: true }; }
    else if (op === 'flash') { yield { flash: true }; }
    else if (op === 'move') { const [dx, dy] = Sim.DIRS[a]; for (let i = 0; i < b; i++) yield { mx: dx, my: dy }; }
    else if (op === 'to' || op === 'exit') {
      let target = op === 'to' ? [a, b] : null;
      if (op === 'exit') {
        const P = sim.player, d = a;
        // walk to the edge tile of the exit on the player's row/col, then step out
        const [tx, ty] = Sim.tileAt(P.x, P.y);
        target = d === 'e' ? [RW - 1, ty] : d === 'w' ? [0, ty] : d === 'n' ? [tx, 0] : [tx, RH - 1];
      }
      const from = Sim.tileAt(sim.player.x, sim.player.y);
      const route = bfs(sim, from, target);
      if (!route) throw new Error(`no path ${from} -> ${target}`);
      for (const [wx, wy] of route.slice(1)) {
        const px = wx * T + 8, py = wy * T + 10;
        let guard = 0;
        while (true) {
          const P = sim.player, dx = px - P.x, dy = py - P.y;
          if (Math.abs(dx) < 1.2 && Math.abs(dy) < 1.2) break;
          if (++guard > 1200) throw new Error(`stuck going to ${wx},${wy} at t=${sim.t} pos=${P.x.toFixed(1)},${P.y.toFixed(1)}`);
          yield { mx: Math.abs(dx) > 0.6 ? Math.sign(dx) : 0, my: Math.abs(dy) > 0.6 ? Math.sign(dy) : 0 };
        }
      }
      if (op === 'exit') { const [dx, dy] = Sim.DIRS[{ e: 'r', w: 'l', n: 'u', s: 'd' }[a]]; for (let i = 0; i < 40; i++) { if (sim.exitDir()) return; yield { mx: dx, my: dy }; } }
    }
    else throw new Error('bad op ' + op);
  }
}

function* attempts(sim, list) {
  for (let k = 0; k < list.length; k++) {
    yield* driver(sim, list[k]);
    if (k < list.length - 1) yield { rewind: true };
  }
}
const YBot = { bfs, driver, attempts };
if (typeof module !== 'undefined' && module.exports) module.exports = YBot;
root.YBot = YBot;
})(typeof globalThis !== 'undefined' ? globalThis : this);
