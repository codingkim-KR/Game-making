// Usage: node tools/test/jitter.js [room,room...] [runs]
// Timing-tolerance test: replays each room's reference solution with human-like timing noise
// (reaction lag before actions, hesitation at attempt start, +-D on timed waits) and reports success rates.
'use strict';
const P = require('path').join(__dirname, '..', '..') + '/';
const Sim = require(P+'js/sim.js'); require(P+'js/bosses.js');
const ROOMS = require(P+'js/levels.js'); const SOL = require(P+'tools/test/solutions.js');
const { driver } = require(P+'js/bot.js');
let seed = 12345; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const U = (a, b) => Math.round(a + (b - a) * rnd());
function perturb(script, D) {
  const out = [['wait', U(0, D)]];
  for (const c of script) {
    if (c[0] === 'until') out.push(['until', Math.max(0, c[1] + U(-D, D))]);
    else if (c[0] === 'wait') out.push(['wait', Math.max(0, c[1] + U(-D, D))]);
    else if (c[0] === 'act' || c[0] === 'flash') { out.push(['wait', U(0, D)]); out.push(c); }
    else out.push(c);
  }
  return out;
}
function run(id, D) {
  const def = ROOMS[id], sol = SOL[id];
  const sim = new Sim.RoomSim(def, sol.opts || {});
  const A = sol.attempts;
  for (let k = 0; k < A.length; k++) {
    const gen = driver(sim, perturb(A[k], D)); let r, n = 0;
    try {
      while (!(r = gen.next()).done) {
        sim.step(r.value); if (++n > 20000) return 'stuck';
        for (const e of sim.takeEvents()) if (e.type === 'caught') return 'caught:' + e.reason + '@a' + (k + 1);
        if (sim.exitDir()) break;
      }
    } catch (e) { return 'err'; }
    if (k === A.length - 1) {
      // allow a little time to finish (e.g. boss win after last action)
      for (let i = 0; i < 60 && !(sim.exitDir() === def.solveExit || sim.bossDown); i++) { sim.step({}); sim.takeEvents(); }
      return (sim.exitDir() === def.solveExit || (sol.win === 'boss' && sim.bossDown)) ? 'ok' : 'nowin';
    }
    sim.rewind(); sim.takeEvents();
  }
}
const ids = process.argv[2] ? process.argv[2].split(',') : Object.keys(SOL);
const Ds = [6, 12, 20, 30];
const N = +process.argv[3] || 60;
for (const id of ids) {
  const cells = Ds.map(D => { const why = {}; let ok = 0; for (let i = 0; i < N; i++) { const r = run(id, D); if (r === 'ok') ok++; else why[r] = (why[r] || 0) + 1; } const top = Object.entries(why).sort((a, b) => b[1] - a[1])[0]; return `D${D}:${String(Math.round(100 * ok / N)).padStart(3)}%` + (top ? `(${top[0]})` : ''); });
  console.log(id.padEnd(3), cells.join('  '));
}
