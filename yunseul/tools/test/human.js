// Usage: node tools/test/human.js <l3|f4|v5> ['{"runs":20,"LK":60}']
// Reactive "telegraph reader": avoids tiles that the visible preview says will be hit within LK ticks,
// otherwise walks the shortest route to its goal. Reaction delay R (random 0..J) when starting from rest.
'use strict';
const P = require('path').join(__dirname, '..', '..') + '/';
const Sim = require(P+'js/sim.js'); require(P+'js/bosses.js');
const ROOMS = require(P+'js/levels.js');
const { T } = Sim;
const id = process.argv[2] || 'l3';
const over = process.argv[3] ? JSON.parse(process.argv[3]) : {};
const def = JSON.parse(JSON.stringify(ROOMS[id]));
Object.assign(def.boss, over.boss || {});
if (over.hands) def.boss.hands = over.hands;
if (over.legend) for (const k in over.legend) Object.assign(def.legend[k], over.legend[k]);
const PLAN = over.plan || ({ l3: { goals: [[10,2],[8,8],[11,8]], act: 'act', win: 180 }, f4: { goals: [[3,4],[16,4],[10,8]], act: 'flash', win: 240 }, v5: { goals: [[5,2],[13,2],[10,8]], act: 'flash', win: 90, at: 480 } })[id];
const TRIES = over.tries || 10, RUNS = over.runs || 30, LK = over.LK ?? 70, M = over.M ?? 3, J = over.J ?? 10;
let seed = over.seed || 7; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const cen = (tx, ty) => [tx * T + 8, ty * T + 10];
function runRoom() {
  const sim = new Sim.RoomSim(def, {});
  const probe = { emit() {}, t: 0, player: { x: 0, y: 0 }, echoes: [], caught: false, catchPlayer() { this.caught = true; }, breakEcho() {}, losClear: sim.losClear.bind(sim), solved: false, bossDown: false };
  const boss = Sim.BOSSES[def.boss.kind](def.boss, probe);
  const hc = new Map();
  const haz = (t, x, y) => { const k = t + ':' + Math.round(x) + ':' + Math.round(y); let v = hc.get(k); if (v === undefined) { probe.t = t; probe.player.x = x; probe.player.y = y; probe.caught = false; boss.step(probe); v = probe.caught; hc.set(k, v); } return v; };
  const hitM = (t, x, y) => haz(t, x, y) || haz(t, x + M, y) || haz(t, x - M, y) || haz(t, x, y + M) || haz(t, x, y - M);
  const BLOCK = ['lever', 'brazier', 'bell', 'crystal', 'emitter', 'mirror', 'pillar'];
  const pc = new Map();
  const passable = (x, y) => { const key = x + ',' + y; if (pc.has(key)) return pc.get(key); let ok = !(x < 0 || y < 0 || x >= 20 || y >= 11); if (ok) { const c = (sim.ter[y] || [])[x]; if (c == null || Sim.SOLID_T.has(c)) ok = false; const o = sim.objAt(x, y); if (o && (BLOCK.includes(o.type) || o.type === 'npc')) ok = false; const [px, py] = cen(x, y); if (sim.boss && [[0,0],[5,0],[-5,0],[0,5],[0,-5]].some(([a, b]) => sim.boss.solidAt(px + a, py + b))) ok = false; } pc.set(key, ok); return ok; };
  const distMap = (G) => { const d = new Map([[G.join(','), 0]]); const q = [G]; while (q.length) { const [x, y] = q.shift(); for (const [a, b] of [[1,0],[-1,0],[0,1],[0,-1]]) { const nx = x + a, ny = y + b, k = nx + ',' + ny; if (d.has(k) || !passable(nx, ny)) continue; d.set(k, d.get(x + ',' + y) + 1); q.push([nx, ny]); } } return d; };
  const badAt = (x, y, t0, n) => { const [px, py] = cen(x, y); for (let t = t0; t <= t0 + n; t += 1) if (hitM(t, px, py)) return true; return false; };
  const segOk = (x0, y0, x1, y1, t0, jj) => { const [ax, ay] = cen(x0, y0), [bx, by] = cen(x1, y1); for (let k = 0; k <= 15 + jj; k++) for (const d of [0, jj]) { const f = Math.max(0, Math.min(1, (k - d) / 15)); if (hitM(t0 + k, ax + (bx - ax) * f, ay + (by - ay) * f)) return false; } return true; };
  const tries = []; let firstAct = null;
  for (let k = 0; k < PLAN.goals.length; k++) {
    const G = PLAN.goals[k], last = k === PLAN.goals.length - 1, D = distMap(G);
    let n = 0, done = false;
    while (!done && n < TRIES) {
      n++;
      let target = null, delay = 0, acted = false, failed = false, steps = 0, moving = false;
      while (steps++ < 5000) {
        const Pl = sim.player, [tx, ty] = Sim.tileAt(Pl.x, Pl.y); let inp = {};
        if (target && delay > 0) { delay--; }
        else if (target) {
          const [px, py] = cen(...target), dx = px - Pl.x, dy = py - Pl.y;
          if (Math.abs(dx) < 1.2 && Math.abs(dy) < 1.2) target = null; else inp = { mx: Math.abs(dx) > 0.6 ? Math.sign(dx) : 0, my: Math.abs(dy) > 0.6 ? Math.sign(dy) : 0 };
        }
        if (!target) {
          const t = sim.t, jj = moving ? 0 : J;
          const atG = tx === G[0] && ty === G[1];
          const ready = k === 0 ? t >= (PLAN.at || 0) : (firstAct !== null && t >= firstAct + 10);
          if (atG && !acted && ready && !badAt(tx, ty, t, 3)) { inp = PLAN.act === 'act' ? { act: true } : { flash: true }; acted = true; if (k === 0) firstAct = t; moving = false; }
          else if (acted && !last) { done = true; break; }
          else {
            let next = null;
            const here = badAt(tx, ty, t, LK);
            if (here) {
              // flee: BFS to the nearest tile not hit within LK (judged from now), prefer nearer goal
              const q = [[tx, ty, null, 0]], seen = new Set([tx + ',' + ty]); let found = null;
              while (q.length) { const [x, y, f, dd] = q.shift(); if (dd > 0 && !badAt(x, y, t + dd * 15, LK)) { if (!found || (D.get(x + ',' + y) ?? 99) < (D.get(found[0] + ',' + found[1]) ?? 99)) found = [x, y, f, dd]; if (found && dd > found[3]) break; continue; } if (dd >= 4) continue; for (const [a, b] of [[1,0],[-1,0],[0,1],[0,-1]]) { const nx = x + a, ny = y + b, kk = nx + ',' + ny; if (seen.has(kk) || !passable(nx, ny)) continue; if (!segOk(x, y, nx, ny, t + dd * 15, dd === 0 ? jj : 0)) continue; seen.add(kk); q.push([nx, ny, f || [nx, ny], dd + 1]); } }
              if (found) next = found[2];
            } else {
              let best = null;
              for (const [a, b] of [[1,0],[-1,0],[0,1],[0,-1]]) { const nx = tx + a, ny = ty + b; if (!passable(nx, ny)) continue; if ((D.get(nx + ',' + ny) ?? 99) >= (D.get(tx + ',' + ty) ?? 99)) continue; if (!segOk(tx, ty, nx, ny, t, jj) || badAt(nx, ny, t + 15 + jj, LK)) continue; best = [nx, ny]; }
              next = best;
            }
            if (next) { target = next; delay = moving ? 0 : Math.floor(rnd() * (J + 1)); moving = true; }
            else moving = false;
          }
          if (k > 0 && firstAct !== null && !acted && t > firstAct + PLAN.win - 15) failed = true;
        }
        if (failed) break;
        sim.step(target && delay === 0 ? inp : (inp.act || inp.flash ? inp : {}));
        let caught = false; for (const e of sim.takeEvents()) if (e.type === 'caught') caught = true;
        if (caught) { if (process.env.TRACE) console.log('caught k', k, 't', sim.t, 'tile', Sim.tileAt(sim.player.x, sim.player.y)); failed = true; while (sim.caught) { sim.step({}); sim.takeEvents(); } break; }
        if (last && sim.bossDown) { done = true; break; }
      }
      if (!done) { sim.retry(); sim.takeEvents(); if (k === 0) firstAct = null; }
    }
    tries.push(done ? n : -n);
    if (!done) return tries;
    if (!last) { sim.rewind(); sim.takeEvents(); }
  }
  return tries;
}
const all = []; const t0 = Date.now();
for (let r = 0; r < RUNS; r++) all.push(runRoom());
const ok = all.filter(a => a.length === PLAN.goals.length && a.every(x => x > 0));
const avg = i => (ok.reduce((s, a) => s + a[i], 0) / Math.max(1, ok.length)).toFixed(2);
console.log(id, `LK=${LK} M=${M} J=${J}`, 'cleared', ok.length + '/' + RUNS, 'avg tries/attempt:', PLAN.goals.map((_, i) => avg(i)).join(' / '), `(${((Date.now() - t0) / 1000).toFixed(1)}s)`);
const fails = all.filter(a => !(a.length === PLAN.goals.length && a.every(x => x > 0)));
if (fails.length) console.log('  gave up at:', fails.slice(0, 8).map(a => JSON.stringify(a)).join(' '));
