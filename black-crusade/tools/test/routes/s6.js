// Cycle 2 · 6장 "무너진 홍로성과 회색문" (js/data/rooms/s6.js, js/data/story_s6.js): autopilot steps and the start preset (the state a finished
// s5 leaves: level 11, the holy sword granted, the monastery's records and the bell keeper done).
//   node tools/test/flow.js --chapter s6 --turbo 4 --shots /tmp/s6
// Forge: the pressure door is shut until the cooling valve is turned (the autopilot turns it); lines: walked through; gate: the intro scene
// starts the captain, the fight runs until captain_down, the scene after ends the chapter (-> s7_city '1' when it exists).
module.exports = {
  start: {
    room: 's6_forge', level: 11, cycle: 2, hero: 'sein', forms: ['long'], lineage: 'breach', skills: ['breach'], chapter: 6,
    flags: ['s0_open', 's0_w1', 's0_w2', 's0_w3', 's0_helped', 's0_court_seen', 's0_rowen_met', 'spar_won', 's0_audience', 's0_done', 's1_done',
      'sword_granted', 'forge_met', 's2_depart', 's2_done', 'erne_met', 's3_done', 's4_done', 'neb_down', 's5_done', 's5_bell_done'],
  },
  route: {
    s6_forge: [{ talk: 's6_valve', unless: 's6_valve' }],
    s6_gate: [{ fight: 'captain', flag: 'captain_down', trigger: true }, { flag: 's6_done', wait: true }],
  },
  menu: {},
};
