// Chapter 3 "홍로성 공방" for tools/test/flow.js (rooms: js/data/rooms/c3.js, story: js/data/story_c3.js):
//   node tools/test/flow.js --chapter 3 --turbo 4 --shots /tmp/c3 [--until c4_cliff]
// The lift shaft is three 'ride' lifts in a row ({ride: tag}); the mine's vent valve starts the wind shafts
// that carry the knight up to the exit; the valve hall needs valve A (front steam off) and valve B (inner steam
// off, the iron gate opens); Hagen starts from the arena trigger; in the freed keep the rubble falls to the
// autopilot's resonance skills (only heavy blows and skills break it) and the road's end menu leaves.
module.exports = {
  start: { room: 'c3_pass', level: 9, forms: ['long', 'great'], lineage: 'breach', skills: ['breach', 'quake'], chapter: 3 },
  route: {
    c3_lift: [{ ride: 'c3_lift1' }, { ride: 'c3_lift2' }, { ride: 'c3_lift3' }],
    c3_mine: [{ talk: 'c3_fan', unless: 'c3_fan' }],
    c3_valves: [{ talk: 'c3_valve_a', unless: 'c3v_a' }, { talk: 'c3_valve_b', unless: 'c3v_b' }],
    c3_hagen: [{ fight: 'hagen', flag: 'hagen_down', trigger: true }],
    c3_freed: [{ flag: 'c3_freed_seen', wait: true }],
  },
  menu: { '떠날까?': '떠난다', '홍로성 공방': '나가기' },
};
