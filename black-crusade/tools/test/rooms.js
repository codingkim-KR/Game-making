// Headless smoke test: load every room (or the ones named on the command line), run the
// simulation for a while with no input and then with a scripted walk + attacks, and report
// exceptions, missing enemy defs, stories and music ids, and door targets that do not exist.
//   node tools/test/rooms.js            all rooms
//   node tools/test/rooms.js c1_gate    one room
const L = require('./load.js');
const B = L.load(['js/data/music.js', 'js/data/sfx.js'], { quiet: true });   // music/sfx tables only to check ids
const fs = require('fs'), path = require('path');

function freshState(room) {
  return {
    v: 1, cycle: 1, room, flags: {}, rests: {}, taken: {}, broken: {}, visited: {}, respawn: null, playT: 0,
    prog: { hero: 'erne', form: 'long', forms: ['long'], level: 1, exp: 0, coin: 0, upgrade: 0, shards: 0, lifeShards: 0, flaskMax: 3, flasks: 3, res: 0,
      abilities: { wall: true, swap: false, skills: false }, skills: [null, null], bonus: {}, items: {} },
    startStory() {}, saveNow() {},
  };
}
const musicIds = new Set(Object.keys(B.MUSIC || {}));
const sfxIds = new Set(Object.keys(B.SFX_FILES || {}));
const regions = new Set(fs.readdirSync(path.join(L.ROOT, 'assets', 'regions')));
const want = process.argv.slice(2);
const ids = Object.keys(B.ROOMS).filter(id => !want.length || want.includes(id));
let bad = 0;
for (const id of ids) {
  const def = B.ROOMS[id];
  const notes = [];
  if (!regions.has(def.region)) notes.push('region ' + def.region + ' has no assets/regions folder');
  if (def.music && musicIds.size && !musicIds.has(def.music)) notes.push('music ' + def.music + ' not in BC.MUSIC');
  for (const [k, d] of Object.entries(def.doors || {})) if (d && d.room && !B.ROOMS[d.room]) notes.push('door ' + k + ' -> missing room ' + d.room);
  for (const k of Object.keys(def.legend || {})) if ('#=^B~x%'.includes(k) || /[0-9]/.test(k)) notes.push('legend key ' + k + ' is a terrain/door character (the entity never spawns)');
  for (const [k, sp] of Object.entries(def.legend || {})) {
    const list = Array.isArray(sp) ? sp : [sp];
    for (const s of list) {
      if (s.t === 'enemy' && !B.ENEMIES[s.k]) notes.push('legend ' + k + ': no enemy ' + s.k);
      for (const key of ['talk', 'story']) if (typeof s[key] === 'string' && !B.STORY[s[key]]) notes.push('legend ' + k + ': no story ' + s[key]);
    }
  }
  const st = freshState(id);
  const storyCalls = [];
  try {
    const w = new B.World(st);
    w.hooks = { story: (sid) => { storyCalls.push(sid); if (typeof sid === 'string' && !B.STORY[sid]) notes.push('startStory: no story ' + sid); }, rest: () => {}, dead: () => {}, save: () => {} };
    w.load(id, null);
    const evs = {};
    const run = (n, inp) => { for (let i = 0; i < n; i++) { w.step(inp ? inp(i) : {}); for (const e of w.events) { evs[e.type] = (evs[e.type] || 0) + 1; if (e.type === 'sound' && sfxIds.size && !sfxIds.has(e.id)) notes.push('sound ' + e.id + ' not in BC.SFX_FILES'); } w.events.length = 0; } };
    run(240);
    // walk right for a while, swinging now and then, then walk left
    run(600, i => ({ r: true, atkP: i % 40 === 0, jumpP: i % 90 === 45 }));
    run(600, i => ({ l: true, atkP: i % 40 === 20 }));
    const ens = w.ents.filter(e => e.enemy);
    console.log((notes.length ? '!! ' : 'ok ') + id.padEnd(22), 'ents', String(w.ents.length).padStart(3), 'enemies', ens.length, 'player', w.player.state, 'hp', w.player.hp + '/' + w.player.hpMax,
      storyCalls.length ? 'stories ' + [...new Set(storyCalls)].join(',') : '', Object.keys(evs).length ? 'events ' + Object.keys(evs).join(',') : '');
  } catch (err) {
    notes.push('EXCEPTION ' + (err && err.stack ? err.stack.split('\n').slice(0, 3).join(' | ') : err));
    console.log('!! ' + id);
  }
  if (notes.length) { bad++; for (const n of [...new Set(notes)]) console.log('     - ' + n); }
}
console.log(ids.length + ' rooms, ' + bad + ' with problems');
process.exitCode = bad ? 1 : 0;
