// Headless puzzle verifier: runs scripted "human-like" solutions through the real simulation.
// Usage: node tools/test/solve.js [roomId ...]
'use strict';
const path = require('path');
const Sim = require(path.join(__dirname, '../../js/sim.js'));
try { require(path.join(__dirname, '../../js/bosses.js')); } catch (e) { if (!/Cannot find module/.test(e.message)) throw e; }
const ROOMS = require(path.join(__dirname, '../../js/levels.js'));
const SOL = require(path.join(__dirname, 'solutions.js'));
const { T, RW, RH } = Sim;

function checkMap(def) {
  const errs = [];
  if (def.map.length !== RH) errs.push(`rows=${def.map.length}`);
  def.map.forEach((r, i) => { if (r.length !== RW) errs.push(`row ${i} len=${r.length}`); });
  const known = new Set('#THFR~BWKY.,:_"ox'.split(''));
  def.map.forEach((r, y) => [...r].forEach((c, x) => { if (!known.has(c) && !(def.legend && def.legend[c])) errs.push(`unknown '${c}' at ${x},${y}`); }));
  return errs;
}

// BFS over tiles that are walkable ignoring doors (doors are treated as passable; the walker waits at them)

// Turns a script into per-tick inputs, closed-loop (like a player looking at the screen)
const { bfs, driver } = require('../../js/bot.js');

// rooms must line up: an exit on one side needs an open tile on the facing edge of the next room
function checkLinks() {
  const errs = [];
  const opp = { e: 'w', w: 'e', n: 's', s: 'n' };
  const open = (def, x, y) => { const c = (def.map[y] || '')[x]; if (c == null) return false; const lg = (def.legend || {})[c]; if (lg) return lg.type === 'door' || lg.type === 'gate' || !lg.solid; return !Sim.SOLID_T.has(c); };
  for (const id in ROOMS) {
    const def = ROOMS[id];
    for (const d in (def.exits || {})) {
      const to = ROOMS[def.exits[d]];
      if (!to) { errs.push(`${id}: exit ${d} -> missing room ${def.exits[d]}`); continue; }
      if (!(to.exits || {})[opp[d]] && !to.oneWay) errs.push(`${id}: ${to.id} has no ${opp[d]} exit back`);
      for (let k = 0; k < (d === 'e' || d === 'w' ? RH : RW); k++) {
        const here = d === 'e' ? open(def, RW - 1, k) : d === 'w' ? open(def, 0, k) : d === 'n' ? open(def, k, 0) : open(def, k, RH - 1);
        if (!here) continue;
        const there = d === 'e' ? open(to, 0, k) : d === 'w' ? open(to, RW - 1, k) : d === 'n' ? open(to, k, RH - 1) : open(to, k, 0);
        if (!there) errs.push(`${id} -> ${to.id}: opening at ${d === 'e' || d === 'w' ? 'row' : 'col'} ${k} has no matching opening`);
      }
    }
  }
  return errs;
}

function solve(id, verbose) {
  const def = ROOMS[id];
  const errs = checkMap(def);
  if (errs.length) return { id, ok: false, why: 'map: ' + errs.join('; ') };
  const sol = SOL[id];
  if (!sol) return { id, ok: false, why: 'no solution' };
  const sim = new Sim.RoomSim(def, sol.opts || {});
  const attempts = sol.attempts;
  let total = 0;
  for (let k = 0; k < attempts.length; k++) {
    const last = k === attempts.length - 1;
    const gen = driver(sim, attempts[k]);
    let res;
    while (!(res = gen.next()).done) {
      sim.step(res.value); total++;
      const ev = sim.takeEvents();
      for (const e of ev) {
        if (e.type === 'caught') return { id, ok: false, why: `caught (${e.reason}) in attempt ${k + 1} at t=${sim.t}` };
        if (e.type === 'echoBreak' && verbose) console.log(`  echo ${e.k + 1} broke (${e.reason}) at t=${sim.t}`);
      }
      if (sim.exitDir()) break;
    }
    if (last) {
      const ex = sim.exitDir();
      if (ex === def.solveExit || (sol.win === 'boss' && sim.bossDown)) return { id, ok: true, echoes: sim.echoes.length, loopT: sim.t, ticks: total };
      // keep walking a bit in case the script ended at the edge
      return { id, ok: false, why: `ended without exiting (${ex}) t=${sim.t} pos=${sim.player.x.toFixed(1)},${sim.player.y.toFixed(1)}` };
    }
    if (!sim.rewind()) return { id, ok: false, why: 'rewind refused in attempt ' + (k + 1) };
    sim.takeEvents();
  }
}

// negative checks: the room must NOT be solvable with fewer echoes than intended (spot check with the given "cheat" scripts)
function mustFail(id) {
  const def = ROOMS[id], sol = SOL[id];
  if (!sol || !sol.cheats) return [];
  const out = [];
  for (const cheat of sol.cheats) {
    const sim = new Sim.RoomSim(def, sol.opts || {});
    let exited = false;
    try {
      for (let k = 0; k < cheat.length; k++) {
        const gen = driver(sim, cheat[k]); let res;
        while (!(res = gen.next()).done) { sim.step(res.value); sim.takeEvents(); if (sim.exitDir() || sim.bossDown) { exited = true; break; } }
        if (exited) break;
        if (k < cheat.length - 1) sim.rewind();
      }
    } catch (e) { /* stuck = failed, which is what we want */ }
    out.push({ id, cheatOk: !exited });
  }
  return out;
}

if (require.main === module) {
  const linkErrs = checkLinks();
  for (const e of linkErrs) console.log('LINK ' + e);
  const ids = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(ROOMS).filter(k => SOL[k]);
  let bad = 0;
  for (const id of ids) {
    let r;
    try { r = solve(id, true); } catch (e) { r = { id, ok: false, why: e.message }; }
    console.log(r.ok ? `OK   ${id}  echoes=${r.echoes} finalT=${(r.loopT / 60).toFixed(1)}s totalTicks=${r.ticks}` : `FAIL ${id}  ${r.why}`);
    if (!r.ok) bad++;
    for (const m of mustFail(id)) { console.log(m.cheatOk ? `     ${id} shortcut correctly blocked` : `WARN ${id} SHORTCUT WORKS`); if (!m.cheatOk) bad++; }
  }
  const missing = Object.keys(ROOMS).filter(k => !SOL[k] && (ROOMS[k].echoes || ROOMS[k].boss));
  if (missing.length) console.log('no solution yet:', missing.join(' '));
  process.exit(bad ? 1 : 0);
}
module.exports = { solve, driver, bfs, checkMap };
