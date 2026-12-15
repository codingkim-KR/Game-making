// Random-input fuzz of the real simulation: exceptions, NaN, out-of-bounds, stuck-in-wall, echo limits,
// and any lucky solve (the random walker should never solve a room).
// Usage: node tools/test/fuzz.js [room,room...] [seed] [ticks per room]
'use strict';
const path = require('path');
const R = path.join(__dirname, '..', '..');
const Sim = require(path.join(R, 'js/sim.js'));
require(path.join(R, 'js/bosses.js'));
const ROOMS = require(path.join(R, 'js/levels.js'));
const { T, RW, RH, PW, PH } = Sim;
let seed = +process.argv[3] || 1;
const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const ids = process.argv[2] ? process.argv[2].split(',') : Object.keys(ROOMS);
const TICKS = +process.argv[4] || 60000;
const problems = {};
const SOL = require(path.join(R, 'tools/test/solutions.js'));
const MIN = {}; for (const k in SOL) MIN[k] = SOL[k].attempts.length - 1;
const note = (id, k) => { problems[id] = problems[id] || {}; problems[id][k] = (problems[id][k] || 0) + 1; };
for (const id of ids) {
  const def = ROOMS[id];
  let sim = new Sim.RoomSim(def, {});
  let mx = 0, my = 0, hold = 0, exits = 0, catches = 0, rewinds = 0, breaks = 0, wallTicks = 0, since = 0;
  const seen = new Set(); const startDir = def.startDir || 'r';
  const away = { r: [1, 0], l: [-1, 0], u: [0, -1], d: [0, 1] }[startDir] || [1, 0];
  try {
    for (let i = 0; i < TICKS; i++) {
      since++;
      if (hold-- <= 0) { const a = Math.floor(rnd() * 9); mx = [0, 1, -1, 0, 0, 1, -1, 1, -1][a]; my = [0, 0, 0, 1, -1, 1, 1, -1, -1][a]; hold = Math.floor(rnd() * 40);
        if (since < 240 && rnd() < 0.6) { mx = away[0] || mx; my = away[1] || my; } }
      seen.add(Math.floor(sim.player.x / T) + ',' + Math.floor(sim.player.y / T));
      const inp = { mx, my, act: rnd() < 0.02, flash: rnd() < 0.01 };
      if (sim.t === 0) since = 0;
      sim.step(inp);
      const r = rnd();
      if (r < 0.002) { sim.rewind(); rewinds++; }
      else if (r < 0.0025) sim.retry();
      else if (r < 0.0028) sim.undoEcho();
      else if (r < 0.0029) sim.clearEchoes();
      for (const e of sim.takeEvents()) { if (e.type === 'caught') catches++; if (e.type === 'echoBreak') breaks++; }
      const P = sim.player;
      if (!Number.isFinite(P.x) || !Number.isFinite(P.y)) { note(id, 'NaN player'); break; }
      if (sim.echoes.length > (sim.maxEchoes || 0)) note(id, 'too many echoes');
      for (const e of sim.echoes) if (!Number.isFinite(e.x) || !Number.isFinite(e.y)) note(id, 'NaN echo');
      if (!sim.caught && sim.boxHitsSolid(P.x, P.y, false)) { wallTicks++; if (wallTicks === 1 || wallTicks % 600 === 0) note(id, `inside solid at ${(P.x/T).toFixed(2)},${(P.y/T).toFixed(2)} t=${sim.t}`); } 
      if (sim.bossDown && !sim._bd) { sim._bd = 1; note(id, `BOSS DOWN with ${sim.echoes.length} echoes`); }
      const ex = sim.exitDir();
      if (ex) { exits++; if (!(def.exits || {})[ex]) note(id, 'exit with no target: ' + ex); if (ex === def.solveExit) note(id, `SOLVED via ${ex} with ${sim.echoes.filter(e => !e.broken).length} live echoes (min intended ${MIN[id]})`); sim = new Sim.RoomSim(def, {}); since = 0; continue; }
      if (P.x < -8 || P.x > PW + 8 || P.y < -8 || P.y > PH + 8) note(id, `out of bounds ${P.x.toFixed(0)},${P.y.toFixed(0)}`);
    }
  } catch (e) { note(id, 'EXCEPTION ' + e.message + ' ' + (e.stack || '').split('\n')[1]); }
  console.log(id.padEnd(3), `tiles=${seen.size} exits=${exits} caught=${catches} rewinds=${rewinds} echoBreaks=${breaks} wallTicks=${wallTicks}`, problems[id] ? JSON.stringify(problems[id]) : 'ok');
}
