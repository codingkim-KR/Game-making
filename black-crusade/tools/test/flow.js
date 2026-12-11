// Chapter flow test in the real game: starts a new game and plays through the rooms in order with an
// autopilot (god mode, turbo speed): advances dialogue, walks to the exit door along a rough
// reachability path (jumps, drops), picks a weapon at the rack, talks to NPCs that gate progress,
// fights the bosses until their flags are set. Where the walker gets stuck it teleports one path node
// ahead and counts an "assist" (a high count in one room means: check that room by hand).
//   node tools/test/flow.js [--turbo 4] [--until room] [--shots dir]
//   needs the dev server on http://127.0.0.1:8765
const { chromium } = require('playwright');
const fs = require('fs');
const args = process.argv.slice(2);
const opt = k => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : null; };
const turbo = +(opt('turbo') || 4);
const until = opt('until');
const shots = opt('shots');
if (shots) fs.mkdirSync(shots, { recursive: true });

// what each room needs before its exit (in order)
const ROUTE = {
  c1_yard: [{ act: 'rack', form: 'long' }],
  c1_ring: [{ talk: 'rowen' }, { fight: 'rowen_boss', flag: 'spar_won' }],
  c1_g_gateroad: [{ fight: 'morg', flag: 'morg_down', trigger: true }],
  c1_g_towertop: [{ fight: 'raul', flag: 'raul_down', trigger: true }],
  c1_g_inner: [{ flag: 'c1_return', walk: true }],
};

const AUTOPILOT = function (ROUTE) {
  const BC = window.__BC, T = BC.T;
  const A = window.__auto = { log: [], room: null, step: 0, assists: {}, stuck: 0, last: null, frame: 0, done: false, err: null, path: null, pathRoom: null, node: 0, held: {}, pressT: {} };
  const inp = BC.input;
  const press = k => { if (!A.held[k]) { inp.set(k, true); A.pressT[k] = 2; } };
  const hold = (k, v) => { if (!!A.held[k] !== !!v) { inp.set(k, !!v); A.held[k] = !!v; } };
  const releaseAll = () => { for (const k of ['l', 'r', 'u', 'd', 'jump', 'atk', 'dodge', 'act', 'ok']) { inp.set(k, false); A.held[k] = false; } };
  const log = m => { A.log.push((A.room || '?') + ': ' + m); };
  function standCells(room) {     // cells the knight can stand in (3 free rows, floor below)
    const S = [];
    const free = (x, y) => x >= 0 && x < room.w && y >= 0 && y < room.h && (!room.solid(x, y) || room.get(x, y) === BC.TILE.BREAK);
    for (let y = 2; y < room.h; y++) for (let x = 0; x < room.w; x++) {
      if (!free(x, y - 1) || !free(x, y - 2) || !free(x, y - 3 < 0 ? 0 : y - 3)) continue;
      if (y < room.h && (room.solid(x, y) || room.get(x, y) === BC.TILE.PLAT)) S.push([x, y]);
    }
    return S;
  }
  function plan(room, fx, fy, tx, ty) {
    const cells = standCells(room);
    const key = c => c[0] + ',' + c[1];
    const idx = new Map(cells.map((c, i) => [key(c), i]));
    const near = (x, y) => { let b = -1, bd = 1e9; cells.forEach((c, i) => { const d = Math.abs(c[0] - x) + Math.abs(c[1] - y) * 2; if (d < bd) { bd = d; b = i; } }); return b; };
    const s = near(fx, fy), g = near(tx, ty);
    const prev = new Int32Array(cells.length).fill(-1), seen = new Uint8Array(cells.length);
    const q = [s]; seen[s] = 1;
    while (q.length) {
      const i = q.shift(); if (i === g) break;
      const [x, y] = cells[i];
      for (let dx = -5; dx <= 5; dx++) for (let dy = -4; dy <= 8; dy++) {
        const j = idx.get((x + dx) + ',' + (y + dy)); if (j == null || seen[j]) continue;
        if (dy < 0 && Math.abs(dx) > 4) continue;          // jumps: up to 4 rows and 4 columns
        if (dy > 0 && Math.abs(dx) > 5 + dy) continue;
        if (dy === 0 && Math.abs(dx) > 1) {                  // a straight walk: the corridor must be open
          let blocked = false;
          for (let k = 1; k < Math.abs(dx); k++) { const cx = x + Math.sign(dx) * k; for (let r = 1; r <= 2; r++) { const v = room.get(cx, y - r); if (v === BC.TILE.SOLID || v === BC.TILE.CRUMB) blocked = true; } }
          if (blocked) continue;
        }
        seen[j] = 1; prev[j] = i; q.push(j);
      }
    }
    if (!seen[g]) return null;
    const out = []; for (let i = g; i !== -1; i = prev[i]) out.push(cells[i]);
    return out.reverse();
  }
  function door(room, n) {     // the standing cell at (or just below) the door mark
    const m = room.def.map;
    for (let y = 0; y < m.length; y++) {
      const x = m[y].indexOf(String(n));
      if (x < 0) continue;
      let yy = y + 1;
      while (yy < room.h && !room.solid(x, yy) && room.get(x, yy) !== BC.TILE.PLAT) yy++;
      return [x, yy];
    }
    return null;
  }
  function walkTo(w, p, tx, ty, opts) {
    const room = w.room;
    const px = Math.floor(p.b.x / T), py = Math.round(p.b.y / T);
    if (!A.path || A.pathRoom !== room.id + ':' + tx + ',' + ty) {
      A.path = plan(room, px, py, tx, ty) || [[tx, ty]]; A.node = 0; A.pathRoom = room.id + ':' + tx + ',' + ty; A.stuck = 0; A.bestProg = null;
    }
    while (A.node < A.path.length - 1) {
      const c = A.path[A.node];
      if (Math.abs(c[0] * T + T / 2 - p.b.x) < 10 && Math.abs(c[1] * T - p.b.y) < 20) A.node++; else break;
    }
    // skip ahead to the furthest node on the same row that is straight ahead
    const n = A.path[Math.min(A.node, A.path.length - 1)];
    const nx = n[0] * T + T / 2, ny = n[1] * T;
    const dx = nx - p.b.x;
    hold('r', dx > 3); hold('l', dx < -3);
    hold('d', false);
    if (ny < p.b.y - 6 && p.b.ground) press('jump');
    if ((p.b.wallR && dx > 0) || (p.b.wallL && dx < 0)) { if (p.b.ground) press('jump'); }
    if (ny > p.b.y + 8 && Math.abs(dx) < 8 && p.b.ground && p.b.onPlat) { hold('d', true); press('jump'); }
    hold('jump', !p.b.ground && p.b.vy < 0);
    // breakable wall in the way: hit it
    const ahead = Math.floor((p.b.x + Math.sign(dx) * 12) / T), rowMid = Math.floor((p.b.y - 20) / T);
    if (Math.abs(dx) > 3 && room.get(ahead, rowMid) === BC.TILE.BREAK) { if (A.frame % 7 === 0) press('atk'); }
    // progress check: a new best distance to the current node resets the clock
    const prog = Math.abs(nx - p.b.x) + Math.abs(ny - p.b.y);
    if (A.bestNode !== A.node || A.bestProg == null || prog < A.bestProg - 4) { A.bestProg = prog; A.bestNode = A.node; A.stuck = 0; }
    else A.stuck++;
    if (A.stuck > 90 * (BC.turbo || 1)) {
      const k = Math.min(A.node + 1, A.path.length - 1), c = A.path[k];
      p.b.x = c[0] * T + T / 2; p.b.y = c[1] * T; p.b.vx = 0; p.b.vy = 0;
      A.node = k; A.stuck = 0; A.bestProg = null;
      A.assists[room.id] = (A.assists[room.id] || 0) + 1;
    }
    const last = A.path[A.path.length - 1];
    return A.node >= A.path.length - 1 && Math.abs(last[0] * T + T / 2 - p.b.x) < 12 && Math.abs(last[1] * T - p.b.y) < 24;
  }
  function tick() {
    try {
      A.frame++;
      for (const k in A.pressT) { if (A.pressT[k] > 0 && --A.pressT[k] === 0) { inp.set(k, !!A.held[k]); } }
      const g = BC.game; if (!g || !g.world || !g.world.room || g.loading) return;
      const w = g.world, p = w.player, ui = BC.phaser.scene.getScene('UI');
      if (w.room.id !== A.room) { A.room = w.room.id; A.step = 0; A.path = null; A.exiting = false; log('enter'); if (window.__shot) window.__shot(A.room); }
      p.inv = 1e6; if (p.hp < p.hpMax) p.hp = p.hpMax;
      if (ui && ui.paused) { releaseAll(); press('menu'); return; }
      if (ui && ui.story) {
        hold('l', false); hold('r', false);
        const s = ui.story;
        if (s.id && s.id !== A.lastStory) { A.lastStory = s.id; log('story ' + (typeof s.id === 'string' ? s.id : '(fn)')); }
        if (s.cur && s.cur.say && A.frame % 6 === 0) press('ok');
        if (s.block) return;
      } else A.lastStory = null;
      // anything hostile within reach: fight it first (god mode; this is a flow test, not a balance test)
      const foe = w.ents.find(e => e.enemy && !e.dead && e.state !== 'dead' && e.state !== 'dormant' && e.state !== 'lurk' && !e.boss &&
        Math.abs(e.b.x - p.b.x) < 70 && Math.abs(e.b.y - p.b.y) < 40 && e.hurtbox && e.hurtbox());
      if (foe) {
        const dx = foe.b.x - p.b.x;
        hold('r', dx > 18); hold('l', dx < -18);
        if (Math.abs(dx) <= 18 && Math.sign(dx) !== p.face) hold(dx > 0 ? 'r' : 'l', true);
        if (A.frame % 7 === 0) press('atk');
        A.stuck = 0; A.bestProg = null;
        return;
      }
      const need = ROUTE[w.room.id] || [];
      const st = need[A.step];
      if (st) {
        if (st.act || st.talk) {
          const e = st.act === 'rack' ? w.ents.find(e => e.rack && e.form === st.form) : w.findTag(st.talk);
          if (!e) { log('missing ' + (st.act || st.talk)); A.step++; return; }
          const tx = Math.floor(e.b.x / T), ty = Math.round(e.b.y / T);
          if (walkTo(w, p, tx, ty) || Math.abs(e.b.x - p.b.x) < 14) { hold('l', false); hold('r', false); if (A.frame % 10 === 0) press('act'); }
          const ok = st.act === 'rack' ? w.game.flags.form_chosen : (ui && ui.story);
          if (ok) { log('done ' + (st.act || st.talk)); A.step++; A.path = null; }
          return;
        }
        if (st.fight) {
          if (w.game.flags[st.flag]) { log('won ' + st.fight); A.step++; A.path = null; return; }
          const b = w.findTag(st.fight);
          if (!b || b.state === 'dormant') {   // walk in until the arena trigger starts it
            const d = door(w.room, 2); walkTo(w, p, d[0], d[1]); return;
          }
          const dx = b.b.x - p.b.x, reach = b.b.w / 2 + 22;
          hold('r', dx > reach * 0.8); hold('l', dx < -reach * 0.8);
          if (Math.abs(dx) <= reach) { if (Math.sign(dx) !== p.face) hold(dx > 0 ? 'r' : 'l', true); if (A.frame % 8 === 0) press('atk'); }
          if (p.b.wallR || p.b.wallL) press('jump');
          return;
        }
        if (st.flag) {
          if (w.game.flags[st.flag]) { log('flag ' + st.flag); A.step++; return; }
          const d = door(w.room, 2) || [w.room.w - 2, w.room.h - 4];
          walkTo(w, p, Math.min(d[0], w.room.w - 3), d[1]);
          return;
        }
      }
      const d = door(w.room, 2);
      if (!d) { if (!A.done) { A.done = true; log('end (no exit door)'); } releaseAll(); return; }
      if (w.room.id === window.__until && !A.done) { A.done = true; log('until reached'); releaseAll(); return; }
      // exit: walk to the door cell, then on through the room edge
      const edgeR = d[0] >= w.room.w - 1, edgeL = d[0] <= 0;
      const tx = edgeR ? d[0] - 1 : edgeL ? 1 : d[0];
      if (A.exiting || walkTo(w, p, tx, d[1])) {
        A.exiting = true;
        hold('r', edgeR); hold('l', edgeL);
        if (p.b.wallR || p.b.wallL) press('jump');
      }
    } catch (e) { A.err = String(e && e.stack || e); }
  }
  BC.game.events.on('preupdate', tick);
};

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
  await page.addInitScript(u => { window.__until = u; }, until);
  await page.goto('http://127.0.0.1:8765/index.html?nosave');
  await page.waitForTimeout(2500);
  await page.mouse.click(480, 270);
  await page.evaluate(t => { window.__BC.turbo = t; window.__BC.test.newGame(); }, turbo);
  await page.waitForTimeout(1500);
  await page.evaluate(`(${AUTOPILOT.toString()})(${JSON.stringify(ROUTE)})`);
  const t0 = Date.now();
  let lastLog = 0, lastRoom = null, roomT = Date.now();
  while (Date.now() - t0 < 20 * 60 * 1000) {
    await page.waitForTimeout(1000);
    const st = await page.evaluate(() => { const A = window.__auto; return A ? { log: A.log, done: A.done, err: A.err, room: A.room, assists: A.assists } : null; });
    if (!st) continue;
    for (const l of st.log.slice(lastLog)) console.log(((Date.now() - t0) / 1000).toFixed(0).padStart(4) + 's ' + l);
    lastLog = st.log.length;
    if (st.room !== lastRoom) { lastRoom = st.room; roomT = Date.now(); if (shots) await page.screenshot({ path: `${shots}/${st.room}.png` }); }
    if (st.err) { console.log('AUTOPILOT ERROR', st.err); break; }
    if (st.done) break;
    if (Date.now() - roomT > 150 * 1000) {
      console.log('STUCK in', st.room);
      if (shots) await page.screenshot({ path: `${shots}/stuck_${st.room}.png` });
      const dbg = await page.evaluate(() => { const g = window.__BC.game, p = g.world.player, ui = window.__BC.phaser.scene.getScene('UI'); return { x: p.b.x, y: p.b.y, state: p.state, story: ui.story && ui.story.id, step: window.__auto.step, flags: Object.keys(window.__BC.state.flags).join(',') }; });
      console.log(JSON.stringify(dbg));
      break;
    }
  }
  const fin = await page.evaluate(() => ({ flags: Object.keys(window.__BC.state.flags), prog: window.__BC.state.prog, assists: window.__auto.assists, playT: window.__BC.state.playT }));
  console.log('assists per room:', JSON.stringify(fin.assists));
  console.log('flags:', fin.flags.join(','));
  console.log('level', fin.prog.level, 'exp', fin.prog.exp, 'coin', fin.prog.coin, 'form', fin.prog.form, 'sim time', (fin.playT / 60).toFixed(0) + 's');
  if (errors.length) console.log('PAGE ERRORS:\n' + [...new Set(errors)].slice(0, 20).join('\n'));
  await browser.close();
})();
