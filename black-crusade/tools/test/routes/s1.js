// Cycle 2 · 1장 "회색문, 30년 뒤" (js/data/rooms/s1.js, js/data/story_s1.js): autopilot steps and the start preset (the state a
// finished s0 leaves: level 2, no holy sword yet).
//   node tools/test/flow.js --chapter s1 --turbo 4 --shots /tmp/s1
// Road / toll / memorial: walked through (the autopilot fights what is in its way in god mode); the wall: the intro scene
// starts the commander, the fight runs until loader_down, the rope scene ends the chapter (-> s2_court '1').
module.exports = {
  start: {
    room: 's1_road', level: 2, cycle: 2, hero: 'sein', forms: ['long'],
    flags: ['s0_open', 's0_w1', 's0_w2', 's0_w3', 's0_helped', 's0_court_seen', 's0_rowen_met', 'spar_won', 's0_audience', 's0_done'],
  },
  route: {
    s1_wall: [{ fight: 'loader', flag: 'loader_down', trigger: true }, { flag: 's1_done', wait: true }],
  },
  menu: {},
};
