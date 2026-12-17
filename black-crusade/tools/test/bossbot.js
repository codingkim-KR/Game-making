// Boss fight bot (headless): checks that each boss can be beaten and roughly how hard it is.
//   node tools/test/bossbot.js [boss,...] [--god] [--runs N] [--form long|great|rapier] [--level N] [--skill good|avg|poor] [-v]
// bosses: rowen (c1_ring), morg (c1_g_gateroad), raul (c1_g_towertop), plus every entry chapter data
// registers in BC.TEST_BOSSES ({ name: { room, start(w), boss(w), won(w), flags? } }).
//
// The bot plays like a person, not like the sim: it notices an attack some ticks after the windup
// starts, needs a reaction time on top of that, and then presses dodge/parry a little before the
// hit with imperfect timing. Too late = hit; too early = the roll's i-frames may be over by then.
// Sometimes it does not notice an attack at all (it was busy swinging).
const L = require('./load.js');
const B = L.load([], { quiet: true });

const args = process.argv.slice(2);
const opt = k => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : null; };
const god = args.includes('--god');
const runs = +(opt('runs') || 6);
const form = opt('form') || 'long';
const level = +(opt('level') || 1);
const skill = opt('skill') || 'good';
const wantArg = (args[0] && !args[0].startsWith('--')) ? args[0].split(',') : null;
const verbose = args.includes('-v');

// recognise: ticks from windup start until the player knows what is coming; react: reaction time;
// lead: how many ticks before the hit the player aims to press [min,max]; parry: chance to parry a white attack
// instead of rolling; miss: chance to not notice an attack at all; greedy: chance per tick to swing into a windup
const SKILLS = {
  good: { recognise: [4, 8], react: [11, 15], lead: [3, 9], parry: 0.5, miss: 0.04, greedy: 0.04, heal: 0.45 },
  avg: { recognise: [8, 14], react: [14, 20], lead: [1, 13], parry: 0.3, miss: 0.12, greedy: 0.12, heal: 0.35 },
  poor: { recognise: [12, 20], react: [17, 26], lead: [-2, 18], parry: 0.15, miss: 0.25, greedy: 0.25, heal: 0.3 },
};
const SK = SKILLS[skill];

// extraProg: a setup's prog overrides (e.g. { hero: 'sein' } for cycle 2)
function freshState(room, extraFlags, cyc, extraProg) {
  return {
    v: 1, cycle: cyc || 1, room, flags: Object.assign({ form_chosen: true, seen_morg: true, seen_raul: true, seen_yard: true }, extraFlags || {}), rests: {}, taken: {}, broken: {}, visited: {}, respawn: null, playT: 0,
    prog: Object.assign({ hero: 'erne', form, forms: [form], level, exp: 0, coin: 0, upgrade: 0, shards: 0, lifeShards: 0, flaskMax: 3, flasks: 3, res: 0,
      abilities: { wall: true, swap: false, skills: false }, skills: [null, null], bonus: {}, items: {} }, extraProg || {}),
    startStory() {}, saveNow() {},
  };
}

const SETUP = {
  rowen: { room: 'c1_ring', start: w => B.C1.startSpar(w), boss: w => w.findTag('rowen_boss'), won: w => w.game.flags.spar_won },
  morg: { room: 'c1_g_gateroad', start: w => B.C1.startMorg(w), boss: w => w.findTag('morg'), won: w => w.game.flags.morg_down },
  raul: { room: 'c1_g_towertop', start: w => B.C1.startRaul(w), boss: w => w.findTag('raul'), won: w => w.game.flags.raul_down },
};
Object.assign(SETUP, B.TEST_BOSSES || {});
const want = wantArg || Object.keys(SETUP);

function overlap(a, b) { return a[0] < b[0] + b[2] && b[0] < a[0] + a[2] && a[1] < b[1] + b[3] && b[1] < a[1] + a[3]; }

function run(name, seed) {
  const S = SETUP[name];
  const st = freshState(S.room, S.flags, S.cycle, S.prog);
  const w = new B.World(st);
  w.rng = B.rng(seed);
  w.hooks = { story: () => {}, rest: () => {}, dead: () => {}, save: () => {} };
  w.load(S.room, null);
  const p = w.player;
  for (let i = 0; i < 30; i++) w.step({});
  S.start(w);
  const boss = S.boss(w);
  if (!boss) return { err: 'no boss' };
  boss.rng = B.rng(seed * 7 + 1);
  const rnd = B.rng(seed * 13 + 5);
  const ri = (r) => r[0] + Math.floor(rnd() * (r[1] - r[0] + 1));
  let now = 0, hitsTaken = 0, dodges = 0, parryTries = 0, swingsSeen = 0;
  const hp0 = boss.hpMax;
  let lastHp = p.hp, minHp = p.hp, lostSpars = 0, healsUsed = 0;
  const plans = new Map();     // threat key -> {pressAt, hitAt, action, done}
  const seenEnts = new Map();
  let prev = {};
  let move = null, moveUntil = 0;    // forced movement (stepping out from under a falling chunk)
  const maxT = 60 * 60 * 6;
  const killer = {};
  const safeCell = () => {
    const xs = w.ents.filter(e => e.warn && e.mark === 'line').map(e => e.b.x).sort((a, b) => a - b);
    return xs.length >= 2 ? (xs[0] + xs[1]) / 2 : null;
  };
  while (now < maxT) {
    now++;
    if (god) { p.inv = 99; p.hp = p.hpMax; }
    const inp = {};
    const bx = boss.b.x, px = p.b.x, dx = bx - px, adx = Math.abs(dx);
    // ---------------------------------------------------------- notice new threats
    if (boss.state === 'attack' && boss.atk && boss.st === 1) swingsSeen++;
    if (boss.state === 'attack' && boss.atk) {
      const a = boss.atk, t = boss.st - 1;
      a.acts.forEach((win, i) => {
        const key = 'a' + swingsSeen + '.' + i;
        if (plans.has(key) || t > win[0]) return;
        const hitAt = now + (win[0] - t);
        // cue: the windup for the first hit, the previous hit for follow-ups
        const cueAt = i === 0 ? now - t : now + ((a.acts[i - 1][1]) - t);
        const earliest = cueAt + ri(SK.recognise) + ri(SK.react);
        const pressAt = Math.max(earliest, hitAt - ri(SK.lead));
        const missed = rnd() < SK.miss;
        const grade = a.grade || 'normal';
        const action = grade === 'normal' && rnd() < SK.parry ? 'parry' : 'dodge';
        plans.set(key, { pressAt, hitAt, action, missed, id: a.id, kind: 'atk', idx: i });
      });
    }
    if (boss.state === 'cwind' && boss.st === 1) {
      const n = 84;
      const hitAt = now + n;
      const earliest = now + ri(SK.recognise) + ri(SK.react);
      const pl = { pressAt: earliest, hitAt: hitAt + 200, action: "roll_through", missed: rnd() < SK.miss * 0.5, id: "charge", kind: "charge" };
      plans.set("c" + now, pl);
      if (process.env.DBG) console.log("cwind at", now, "adx", Math.round(adx), "press", pl.pressAt, "missed", pl.missed);
    }
    // floor warnings (landing shadows, red zones): each is noticed after a reaction delay
    for (const e of w.ents) {
      if (!e.warn || seenEnts.has(e)) continue;
      seenEnts.set(e, now + ri(SK.recognise) + ri(SK.react) + (rnd() < SK.miss ? 9999 : 0));
    }
    // aim lines (boss_loader.js: e.aimline, e.len, e.fireIn) and enemy projectiles in flight: noticed after a reaction delay, then
    // answered (roll / parry) when the bolt is `lead` ticks from the knight
    for (const e of w.ents) {
      const isLine = e.aimline, isProj = e.proj && !e.warn && !e.reflected && e.vx && e.owner;
      if (!isLine && !isProj) continue;
      let th = seenEnts.get(e);
      if (th == null) {
        th = { at: now + (isLine ? ri(SK.recognise) : Math.floor(ri(SK.recognise) / 2)) + ri(SK.react), lead: ri(SK.lead), done: false, miss: rnd() < SK.miss, par: rnd() < SK.parry };
        seenEnts.set(e, th);
      }
      if (th.done || th.miss || now < th.at || e.dead) continue;
      let t;
      if (isLine) {
        const rel = (px - e.b.x) * e.face;
        if (rel < -8 || rel > e.len + 8 || Math.abs(p.b.y - e.b.y) > 45) continue;
        t = (e.fireIn || 0) + Math.max(0, rel) / 6;
      } else {
        const rel = (px - e.b.x) * Math.sign(e.vx);
        if (rel < -4 || Math.abs(p.b.y - 26 - e.b.y) > 40) continue;
        t = rel / Math.abs(e.vx);
      }
      if (t > th.lead) continue;
      th.done = true;
      if (th.par && (!isProj || e.grade === 'normal')) { plans.set('t' + now + Math.random(), { pressAt: now, hitAt: now + t, action: 'parry', id: 'bolt', kind: 'atk2' }); }
      else plans.set('t' + now + Math.random(), { pressAt: now, hitAt: now + t, action: 'dodge', id: 'bolt', kind: 'atk2' });
    }
    let escape = null;
    {
      const dangers = [];
      for (const e of w.ents) {
        if (!e.warn || e.mark === 'line' || !(seenEnts.get(e) <= now)) continue;
        const left = (e.life || 0) - (e.t || 0);
        if (left > 70) continue;
        const hw = e.b.w / 2 + 8;
        dangers.push([e.b.x - hw, e.b.x + hw]);
      }
      const inside = x => dangers.some(([a, b]) => x > a && x < b);
      if (inside(px)) {
        let best = null;
        for (const [a, b] of dangers) for (const c of [a - 4, b + 4]) {
          if (inside(c)) continue;
          if (w.lock && (c < w.lock.x0 + 8 || c > w.lock.x1 - 8)) continue;
          if (best == null || Math.abs(c - px) < Math.abs(best - px)) best = c;
        }
        const sc = safeCell();
        if (sc != null && !inside(sc)) best = sc;
        escape = best;
      }
    }
    // ---------------------------------------------------------- act on plans due now
    let acted = false;
    const goalX = S.goal ? S.goal(w) : null;
    for (const [key, pl] of plans) {
      if (pl.done || now < pl.pressAt) continue;
      if (now > pl.hitAt + 30) { plans.delete(key); continue; }
      pl.done = true;
      if (pl.missed) { if (process.env.DBG) console.log('missed', pl.id, 'at', now); continue; }
      if (pl.kind === 'atk') {
        // only react if the attack can actually reach (a player judges distance)
        const a = boss.atk;
        if (!a || boss.state !== 'attack') continue;
        let box = a.boxes ? a.boxes[pl.idx] : a.box;
        if (typeof box === 'function') box = box(boss);
        if (box) {
          const wb = w.boxOf(boss, box);
          const lunge = (a.lunge ? Math.max(...a.lunge.map(l => Math.abs(l[1]))) : a.lungeEach ? a.lungeEach[1] : 0) * 9 + 16;
          if (!overlap([wb[0] - lunge, wb[1] - 10, wb[2] + lunge * 2, wb[3] + 20], p.hurtbox())) { if (process.env.DBG) console.log('out of range', pl.id, 'at', now, JSON.stringify(wb.map(Math.round)), Math.round(p.b.x)); continue; }
        }
        if (process.env.DBG) console.log('react', pl.id, pl.idx, 'at', now, 'hit due', pl.hitAt, pl.action, 'player', p.state, p.st, 'adx', Math.round(adx));
        if (pl.action === 'parry') { inp.parryP = true; parryTries++; }
        else {
          // roll away from the boss most of the time, through it sometimes
          const away = rnd() < 0.7;
          inp.dodgeP = true; inp[(dx > 0) === away ? 'l' : 'r'] = true; dodges++;
        }
        acted = true;
      } else if (pl.kind === 'atk2') {
        if (pl.action === 'parry') { inp.parryP = true; parryTries++; }
        else { inp.dodgeP = true; inp[(dx > 0) === (rnd() < 0.7) ? 'l' : 'r'] = true; dodges++; }
        acted = true;
      } else if (pl.kind === 'charge') {
        // armed: roll when the running beast's front is about `lead` ticks away
        if (!pl.lead) pl.lead = ri(SK.lead) + 2;
        const front = adx - (boss.b.w / 2 + 26);   // charge box reaches w/2+20 ahead of the centre
        const v = boss.state === 'cdash' ? Math.abs(boss.b.vx) + Math.abs(p.b.vx) : 0;
        const soon = boss.state === 'cdash' ? front / Math.max(1, v) : (boss.state === 'cwind' ? 84 - boss.st + Math.max(0, front) / 6 : 99);
        if (boss.state !== 'cwind' && boss.state !== 'cdash') continue;
        if (soon > pl.lead) { pl.done = false; continue; }
        inp.dodgeP = true; inp[dx > 0 ? "r" : "l"] = true; dodges++; acted = true;
        if (process.env.DBG) console.log("roll at", now, "player state", p.state, "adx", Math.round(adx), "boss", boss.state);
      }
    }
    // ---------------------------------------------------------- otherwise: fight
    if (!acted) {
      if (escape != null) {
        const d = escape - px;
        inp[d > 0 ? 'r' : 'l'] = true;
        if (Math.abs(d) > 60 && p.state === 'move' && rnd() < 0.15) inp.dodgeP = true;   // roll when it is far
      }
      else if (boss.state === 'cwind' && adx > 150) { /* hold position and watch the run */ }
      else if (goalX != null && rnd() >= SK.greedy * 0.3) {
        // a setup's goal(w) -> x: something other than the boss to strike (Neb: the lit post's lock while he stands behind a hostage)
        const d = goalX - px;
        if (Math.abs(d) > 20) { inp[d > 0 ? 'r' : 'l'] = true; if (Math.abs(d) > 90 && p.state === 'move' && rnd() < 0.06) inp.dodgeP = true; }
        else { if (Math.sign(d) !== p.face && Math.abs(d) > 4) inp[d > 0 ? 'r' : 'l'] = true; inp.atkP = (now % 7 === 0); }
      }
      else {
        const lowHp = p.hp < p.hpMax * SK.heal && p.flasks > 0;
        const bossBusy = boss.state === 'attack' && boss.atk && (boss.st - 1) >= boss.atk.act[1];
        const winding = boss.state === 'attack' && boss.atk && (boss.st - 1) < boss.atk.act[0];
        const open = !winding && (boss.state !== 'attack' || bossBusy);
        const reach = boss.b.w / 2 + 24;
        if (lowHp && adx > 100 && !winding) { inp.healP = true; healsUsed++; }
        else if (lowHp && adx <= 100) inp[dx > 0 ? 'l' : 'r'] = true;
        else if (adx > reach) inp[dx > 0 ? 'r' : 'l'] = true;
        else {
          if (Math.sign(dx) !== p.face && adx > 4) inp[dx > 0 ? 'r' : 'l'] = true;
          if (open || rnd() < SK.greedy) inp.atkP = (now % 7 === 0);
          if (boss.state === 'stagger' && rnd() < 0.04) { inp.heavyP = true; inp.heavy = true; }
        }
      }
    }
    // presses are edges
    for (const k of ['atkP', 'parryP', 'dodgeP', 'healP', 'heavyP', 'jumpP']) { if (inp[k] && prev[k]) inp[k] = false; }
    prev = { atkP: inp.atkP, parryP: inp.parryP, dodgeP: inp.dodgeP, healP: inp.healP, heavyP: inp.heavyP, jumpP: inp.jumpP };
    w.step(inp);
    if (process.env.TRACE && now % +process.env.TRACE === 0) console.log(now, 'boss', boss.state, boss.atk ? boss.atk.id : '-', Math.round(boss.hp), 'x', Math.round(boss.b.x), 'p', p.state, Math.round(p.b.x), p.hp, goalX != null ? 'goal ' + Math.round(goalX) : '');
    w.events.length = 0;
    if (p.hp < lastHp) {
      hitsTaken++;
      if (process.env.DBG) console.log("hit at", now, "by", boss.state === "attack" && boss.atk ? boss.atk.id : boss.state, "player state", p.state, "adx", Math.round(Math.abs(boss.b.x - p.b.x)), "hp", p.hp);
      const src = boss.state === 'attack' && boss.atk ? boss.atk.id : boss.state;
      killer[src] = (killer[src] || 0) + 1;
    }
    lastHp = p.hp; minHp = Math.min(minHp, p.hp);
    if (S.won(w)) return { win: true, t: now, hitsTaken, parries: p.stats.parries, parryTries, dodges, minHp, lostSpars, healsUsed, killer, endHp: p.hp / p.hpMax, reason: S.reason ? S.reason(w) : null };
    if (name === 'rowen' && boss.state === 'stop') { lostSpars++; boss.resetSpar(); if (lostSpars >= 3) return { win: false, t: now, hitsTaken, bossHp: boss.hp / hp0, lostSpars, killer }; }
    if (p.state === 'dead') return { win: false, t: now, hitsTaken, bossHp: boss.hp / hp0, killer, phase: boss.phase };
  }
  return { win: false, timeout: true, t: now, bossHp: boss.hp / hp0, killer };
}

for (const name of want) {
  const res = [];
  for (let s = 1; s <= runs; s++) { if (process.env.ONLY && +process.env.ONLY !== s) continue; res.push(run(name, s * 101)); }
  const wins = res.filter(r => r.win);
  const fmt = r => r.win ? `W ${(r.t / 60).toFixed(0)}s hit${r.hitsTaken} hp${r.minHp}` : `L ${(r.t / 60).toFixed(0)}s boss${Math.round((r.bossHp || 0) * 100)}%${r.phase ? ' ph' + r.phase : ''}${r.timeout ? ' TIMEOUT' : ''}${r.err ? ' ' + r.err : ''}`;
  const avgT = res.reduce((n, r) => n + r.t, 0) / res.length / 60;
  const kill = {};
  for (const r of res) for (const [k, v] of Object.entries(r.killer || {})) kill[k] = (kill[k] || 0) + v;
  console.log(`${name.padEnd(6)} ${form} L${level} ${skill}${god ? ' god' : ''}: ${wins.length}/${res.length} wins, avg ${avgT.toFixed(0)}s, hits by ${JSON.stringify(kill)}`);
  // survival encounters (setup.survival, setup.reason(w)): how the encounter ended and the HP left at its end
  if (SETUP[name].survival) {
    const ends = {};
    for (const r of wins) ends[r.reason] = (ends[r.reason] || 0) + 1;
    const hp = wins.map(r => Math.round(r.endHp * 100)).sort((a, b) => a - b);
    const avg = hp.length ? Math.round(hp.reduce((a, b) => a + b, 0) / hp.length) : 0;
    console.log(`   survival: ends ${JSON.stringify(ends)}, end HP avg ${avg}% [${hp.join(' ')}]`);
  }
  if (verbose) console.log('   ' + res.map(r => fmt(r) + (r.reason ? ' ' + r.reason + ' ' + Math.round(r.endHp * 100) + '%' : '')).join(' | '));
}
