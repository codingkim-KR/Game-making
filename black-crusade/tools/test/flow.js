// Chapter flow test in the real game: starts a new game and plays through the rooms in order with an
// autopilot (god mode, turbo speed): advances dialogue, walks to the exit door along a rough
// reachability path (jumps, drops), picks a weapon at the rack, talks to NPCs that gate progress,
// fights the bosses until their flags are set. Where the walker gets stuck it teleports one path node
// ahead and counts an "assist" (a high count in one room means: check that room by hand).
//   node tools/test/flow.js [--turbo 4] [--until room] [--shots dir] [--chapter N] [--from room] [--level N]
//   needs the dev server on http://127.0.0.1:8765
// --chapter N starts at chapter N with the state a finished chapter N-1 leaves (START below, or the
// `start` export of tools/test/routes/cN.js: { room, entry, level, forms, skills, lineage, items: {}, flags: [...] }).
// The run ends when the game is back at the title (a chapter end), at --until room, or after 25 min (--minutes N).
const { chromium } = require('playwright');
const fs = require('fs');
const args = process.argv.slice(2);
const opt = k => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : null; };
const turbo = +(opt('turbo') || 4);
const until = opt('until');
const shots = opt('shots');
if (shots) fs.mkdirSync(shots, { recursive: true });
const chapterArg = opt('chapter');
// flags a finished chapter 2 leaves (hints seen, first meetings, bosses down)
const BASE_FLAGS = 'c1_open,hint_jump,hint_move,form_chosen,hint_form,seen_yard,hint_attack,hint_parry,spar_tries,spar_won,seen_royal,c1_call,c1_depart,ch1_title,hint_rest,seen_deserter,hint_dodge,hint_wall,hint_shield,hint_grade,hint_heal,seen_culvert,seen_gate,seen_morg,morg_down,hint_climb,seen_raul,raul_down,c1_return,c1_done,c2_cer_on,sword_granted,c2_hub,iris_met,c2_drill,c2_drill_done,c2_promise,forge_met,c2_depart,c2_done'.split(',');
const START = {
  3: { room: 'c3_pass', level: 9, forms: ['long', 'great'], lineage: 'breach', skills: ['breach', 'quake'], flags: BASE_FLAGS },
};

// what each room needs before its exit (in order). Step options: when: flag (only once it is set),
// unless: flag (skipped once it is set). Steps: {act:'rack'} {talk: tag} {fight: tag, flag} {flag (walk on
// until set; near: tag = stay by that ent instead)} {flag, wait: true (stand still until set)}
// {portal: room (walk to that doorway, press W)} {go: door (leave through that door now)} {to: [x, y] (a waypoint)}.
// A talk step is done once the story it starts begins. Exits default to door 2.
const ROUTE = {
  c1_yard: [{ act: 'rack', form: 'long' }],
  c1_ring: [{ talk: 'rowen', unless: 'c2_drill' }, { fight: 'rowen_boss', flag: 'spar_won' }, { flag: 'c2_drill_done', near: 'c2_dummy1', when: 'c1_done' }],
  c1_g_gateroad: [{ fight: 'morg', flag: 'morg_down', trigger: true }],
  c1_g_towertop: [{ fight: 'raul', flag: 'raul_down', trigger: true }],
  c1_g_inner: [{ flag: 'c1_return', walk: true }, { flag: 'sword_granted', wait: true }],
  // chapter 2: the ceremony starts by itself in the court; infirmary, ring (drill + promise), forge, departure
  c1_court: [{ flag: 'sword_granted', wait: true, when: 'c1_done' }, { portal: 'c2_infirmary', when: 'c1_done', unless: 'iris_met' }, { go: 1, when: 'c1_done', unless: 'c2_drill_done' }],
  c2_infirmary: [{ talk: 'iris', unless: 'iris_met' }, { flag: 'iris_met', wait: true }, { go: 1 }],
  c1_market: [{ portal: 'c2_forge', when: 'c1_done', unless: 'forge_met' }],
  c2_forge: [{ talk: 'mare', unless: 'forge_met' }, { flag: 'forge_met', wait: true }, { go: 1 }],
  c1_citygate: [{ talk: 'quarter', when: 'sword_granted', unless: 'c2_depart' }, { flag: 'c2_done', wait: true, when: 'sword_granted' }],
};
// choices in story menus, by panel title: the item whose label contains the text (default: the first item)
const MENU = { '마레의 대장간': '나가기', '로웬의 수련': '수련한다', '출발할까?': '출발한다', '휴식처': '떠나기' };
// chapters add their own steps in tools/test/routes/<chapter>.js: module.exports = { route: { room: [steps] }, menu: { title: pick } }
// (a room listed in several files gets the steps in file order)
{
  const fs = require('fs'), path = require('path');
  const dir = path.join(__dirname, 'routes');
  if (fs.existsSync(dir)) for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.js')).sort()) {
    const m = require(path.join(dir, f));
    for (const [room, steps] of Object.entries(m.route || {})) ROUTE[room] = (ROUTE[room] || []).concat(steps);
    Object.assign(MENU, m.menu || {});
    const n = (f.match(/^c(\d+)/) || f.match(/^(s\d+)/) || [])[1];   // c3.js -> '3'; cycle 2: s0.js -> 's0' (--chapter s0)
    if (n && m.start) START[n] = Object.assign({ flags: BASE_FLAGS }, m.start);
  }
}

const AUTOPILOT = function (ROUTE, MENU) {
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
    if (ny < p.b.y - 6 && p.b.ground) { if (A.pressT.jump > 0 && A.frame % 4 === 0) { inp.set('jump', false); A.pressT.jump = 0; } else press('jump'); }   // a press the knight missed (busy) is let go, so the next one is new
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
      if (typeof log === 'function') log('assist from ' + Math.round(p.b.x / T) + ',' + Math.round(p.b.y / T) + ' ' + p.state + (p.b.ground ? ' ground' : ' air'));
      p.b.x = c[0] * T + T / 2; p.b.y = c[1] * T; p.b.vx = 0; p.b.vy = 0;
      A.node = k; A.stuck = 0; A.bestProg = null;
      A.assists[room.id] = (A.assists[room.id] || 0) + 1;
      if (typeof log === 'function') log('assist at ' + Math.round(c[0]) + ',' + Math.round(c[1]));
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
        if (s.id && s.id !== A.lastStory) {
          A.lastStory = s.id; log('story ' + (typeof s.id === 'string' ? s.id : '(fn)'));
          const cur = (ROUTE[w.room.id] || [])[A.step];
          if (cur && cur.talk && A.talking) { log('done ' + cur.talk); A.step++; A.path = null; }
        }
        A.talking = false;
        if (ui.choice) {   // a choice panel: pick by title (MENU), else the first item
          const c = ui.choice, want = MENU[c.m.title];
          if (want) { const k = c.items.findIndex(it => (typeof it.label === 'function' ? it.label() : it.label).indexOf(want) >= 0); if (k >= 0) c.menu.i = k; }
          if (A.frame % 12 === 0) { press('ok'); log('menu ' + c.m.title + ' -> ' + (c.items[c.menu.i] && c.items[c.menu.i].label)); }
          return;
        }
        if (s.cur && s.cur.say && A.frame % 6 === 0) press('ok');
        if (s.block) return;
      } else A.lastStory = null;
      // anything hostile within reach: fight it first (god mode; this is a flow test, not a balance test)
      const foe = w.ents.find(e => e.enemy && !e.dead && e.state !== 'dead' && e.state !== 'dormant' && e.state !== 'lurk' && e.state !== 'fold' && !e.boss &&
        Math.abs(e.b.x - p.b.x) < 70 && Math.abs(e.b.y - p.b.y) < 40 && e.hurtbox && e.hurtbox());
      if (foe) {
        const dx = foe.b.x - p.b.x;
        hold('r', dx > 18); hold('l', dx < -18);
        if (Math.abs(dx) <= 18 && Math.sign(dx) !== p.face) hold(dx > 0 ? 'r' : 'l', true);
        // resonance skills once they are unlocked and affordable
        const sk = p.prog.abilities.skills && BC.SKILLS && p.prog.skills.map(id => id && BC.SKILLS[id]);
        const slot = sk ? sk.findIndex((d, i) => d && p.res >= d.cost && p.skillCd[i] <= 0) : -1;
        if (slot >= 0 && Math.abs(dx) < 40 && Math.sign(dx) === p.face && A.frame % 9 === 0) { press(slot ? 's2' : 's1'); log('skill ' + p.prog.skills[slot]); }
        else if (A.frame % 7 === 0) press('atk');
        A.stuck = 0; A.bestProg = null;
        return;
      }
      const need = ROUTE[w.room.id] || [];
      let st = need[A.step];
      while (st && ((st.when && !w.game.flags[st.when]) || (st.unless && w.game.flags[st.unless]))) { A.step++; st = need[A.step]; }
      if (st && st.wait) {   // stand still until the flag is set (scenes that run by themselves)
        releaseAll();
        if (w.game.flags[st.flag]) { log('flag ' + st.flag); A.step++; }
        return;
      }
      if (st && st.portal) {
        const e = w.ents.find(e => e.mech === 'portal' && e.spec && e.spec.to === st.portal);
        if (!e) { log('missing portal ' + st.portal); A.step++; return; }
        const tx = Math.floor(e.b.x / T), ty = Math.round(e.b.y / T);
        if (walkTo(w, p, tx, ty) || Math.abs(e.b.x - p.b.x) < 12) { hold('l', false); hold('r', false); if (A.frame % 10 === 0) press('act'); }
        if (w.pending) { log('portal ' + st.portal); A.step++; A.path = null; }
        return;
      }
      if (st && st.go != null) {
        const d = door(w.room, st.go);
        if (!d) { log('missing door ' + st.go); A.step++; return; }
        const edgeR = d[0] >= w.room.w - 1, edgeL = d[0] <= 0;
        if (A.exiting || walkTo(w, p, edgeR ? d[0] - 1 : edgeL ? 1 : d[0], d[1])) { A.exiting = true; hold('r', edgeR); hold('l', edgeL); if (p.b.wallR || p.b.wallL) press('jump'); }
        return;
      }
      if (st) {
        if (st.to) {   // {to: [x, y]}: walk to that standing cell first (a waypoint where the rough path would drop through a solid floor)
          if (walkTo(w, p, st.to[0], st.to[1])) { log('at ' + st.to); A.step++; A.path = null; }
          return;
        }
        if (st.strike) {   // {strike: tag, flag}: a bell (any struck mechanism): stand beside it, face it, swing until the flag is set
          if (w.game.flags[st.flag]) { log('rang ' + st.strike); A.step++; A.path = null; return; }
          const e = w.findTag(st.strike);
          if (!e) { log('missing ' + st.strike); A.step++; return; }
          const tx = Math.floor(e.b.x / T) + (st.side || -1);
          let ty = Math.floor(e.b.y / T);
          while (ty < w.room.h && !w.room.solid(tx, ty) && w.room.get(tx, ty) !== BC.TILE.PLAT) ty++;
          if (walkTo(w, p, tx, ty) || (Math.abs(e.b.x - p.b.x) < 24 && Math.abs(e.b.y - p.b.y) < 40)) {
            hold('l', false); hold('r', false);
            const d = Math.sign(e.b.x - p.b.x) || 1;
            if (d !== p.face) hold(d > 0 ? 'r' : 'l', true); else if (A.frame % 8 === 0) press('atk');
          }
          return;
        }
        if (st.ride) {   // {ride: tag}: a 'ride' lift (mechanisms.js): step on at its start, stand still until its far end
          const L = w.findTag(st.ride);
          if (!L || !L.m) { log('missing lift ' + st.ride); A.step++; return; }
          const on = p.b.mover === L.m, N = L.pts.length - 1, lx = (L.m.x0 + L.m.x1) / 2;
          if (on && L.s === N && !L.moving) { log('rode ' + st.ride); A.step++; A.path = null; return; }
          if (on) { releaseAll(); A.stuck = 0; A.bestProg = null; return; }
          if (L.s === 0 && p.b.ground && Math.abs(p.b.y - L.m.top) < 4 && Math.abs(lx - p.b.x) < Math.max(48, (L.m.x1 - L.m.x0) / 2 + 40)) { hold('r', lx > p.b.x + 4); hold('l', lx < p.b.x - 4); return; }
          if (L.s !== 0) { releaseAll(); return; }   // away or coming back: wait for it
          walkTo(w, p, Math.floor(lx / T), Math.round(L.m.top / T));
          return;
        }
        if (st.act || st.talk) {
          const e = st.act === 'rack' ? w.ents.find(e => e.rack && e.form === st.form) : w.findTag(st.talk);
          if (!e) { log('missing ' + (st.act || st.talk)); A.step++; return; }
          const tx = Math.floor(e.b.x / T), ty = Math.round(e.b.y / T);
          if (walkTo(w, p, tx, ty) || Math.abs(e.b.x - p.b.x) < 14) { hold('l', false); hold('r', false); if (A.frame % 10 === 0) { press('act'); A.talking = !!st.talk; } }
          const ok = st.act === 'rack' ? w.game.flags.form_chosen : (ui && ui.story);
          if (ok) { log('done ' + (st.act || st.talk)); A.step++; A.path = null; }
          return;
        }
        if (st.fight) {
          if (w.game.flags[st.flag]) { log('won ' + st.fight); A.step++; A.path = null; return; }
          const b = w.findTag(st.fight);
          if (!b || b.state === 'dormant') {   // walk in until the arena trigger starts it
            const d = door(w.room, 2) || [w.room.w - 3, w.room.h - 5]; walkTo(w, p, d[0], d[1]); return;
          }
          const dx = b.b.x - p.b.x, reach = b.b.w / 2 + 22;
          hold('r', dx > reach * 0.8); hold('l', dx < -reach * 0.8);
          if (Math.abs(dx) <= reach) { if (Math.sign(dx) !== p.face) hold(dx > 0 ? 'r' : 'l', true); if (A.frame % 8 === 0) press('atk'); }
          if (p.b.wallR || p.b.wallL) press('jump');
          return;
        }
        if (st.flag) {
          if (w.game.flags[st.flag]) { log('flag ' + st.flag); A.step++; return; }
          const by = st.near && w.findTag(st.near);
          if (by) { if (walkTo(w, p, Math.floor(by.b.x / T) - 2, Math.round(by.b.y / T))) { hold('l', false); hold('r', false); } return; }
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
  // cinema shots and credits call window.__snap(name) (js/view/cinema.js): saved as <shots>/<name>.png
  if (shots) await page.exposeFunction('__snap', name => page.screenshot({ path: `${shots}/${name}.png` }).catch(() => {}));
  await page.goto('http://127.0.0.1:8765/index.html?nosave');
  await page.waitForTimeout(2500);
  await page.mouse.click(480, 270);
  let st0 = chapterArg ? START[chapterArg] : null;
  if (chapterArg && !st0) { console.log('no START preset for chapter', chapterArg); process.exit(1); }
  if (opt('from')) st0 = Object.assign({}, st0 || { flags: BASE_FLAGS, level: 9, forms: ['long', 'great'] }, { room: opt('from') });
  if (st0 && opt('level')) st0.level = +opt('level');
  await page.evaluate(([t, st0]) => {
    const BC = window.__BC; BC.turbo = t;
    if (!st0) { BC.test.newGame(); return; }
    const mk = BC.newState;
    BC.newState = function () {
      const s = mk(), pr = s.prog;
      for (const f of st0.flags || []) s.flags[f] = s.flags[f] || true;
      pr.level = st0.level || pr.level;
      if (st0.forms) { pr.forms = st0.forms.slice(); pr.form = st0.forms[0]; }
      if (pr.forms.length > 1 || st0.skills) { pr.abilities.swap = pr.forms.length > 1; pr.abilities.skills = true; }
      if (st0.lineage) pr.lineage = st0.lineage;
      for (const id of st0.skills || []) { if (BC.learnSkill) BC.learnSkill(pr, id); }
      if (st0.skills) pr.skills = [st0.skills[0] || null, st0.skills[1] || null];
      if (st0.coin != null) pr.coin = st0.coin;
      if (st0.upgrade != null) pr.upgrade = st0.upgrade;
      if (st0.chapter != null) s.chapter = st0.chapter;
      if (st0.cycle) s.cycle = st0.cycle;      // cycle 2 presets: { cycle: 2, hero: 'sein' }
      if (st0.hero) pr.hero = st0.hero;
      if (st0.items) pr.items = Object.assign(pr.items || {}, st0.items);   // key items, e.g. { raul_knot: 1 }
      return s;
    };
    try { BC.test.newGame(st0.room); } finally { BC.newState = mk; }
  }, [turbo, st0]);
  await page.waitForTimeout(1500);
  await page.evaluate(`(${AUTOPILOT.toString()})(${JSON.stringify(ROUTE)}, ${JSON.stringify(MENU)})`);
  const t0 = Date.now();
  let lastLog = 0, lastRoom = null, roomT = Date.now();
  while (Date.now() - t0 < (+(opt('minutes') || 25)) * 60 * 1000) {
    await page.waitForTimeout(1000);
    const st = await page.evaluate(() => { const A = window.__auto; return A ? { log: A.log, done: A.done, err: A.err, room: A.room, assists: A.assists, title: window.__BC.test.scene().indexOf('Title') >= 0, chapter: window.__BC.state.chapter } : null; });
    if (!st) continue;
    if (st.title && Date.now() - t0 > 15000) { for (const l of st.log.slice(lastLog)) console.log(((Date.now() - t0) / 1000).toFixed(0).padStart(4) + 's ' + l); console.log(((Date.now() - t0) / 1000).toFixed(0).padStart(4) + 's back at the title (chapter ' + st.chapter + ' end)'); if (shots) { await page.waitForTimeout(3000); await page.screenshot({ path: `${shots}/title_end.png` }); } break; }
    for (const l of st.log.slice(lastLog)) { console.log(((Date.now() - t0) / 1000).toFixed(0).padStart(4) + 's ' + l); if (shots && /assist from/.test(l)) await page.screenshot({ path: `${shots}/assist_${st.room}_${lastLog}.png` }); }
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
