// Cycle 2 · 4장 "네브의 도시" (js/data/rooms/s4.js, js/data/story_s4.js): autopilot steps and the start preset (the state a finished s3 leaves:
// level 7, the holy sword granted, Erne met at the verge, one resonance skill learned).
//   node tools/test/flow.js --chapter s4 --turbo 4 --shots /tmp/s4
// Gate / market / ledger: walked through (the autopilot fights what is in its way in god mode); the ledger desk is read on the way (sign tag ledger_desk);
// the shelter: the intro scene starts Neb, the fight runs until neb_down, the scene after ends the chapter (-> s5_convoy '1' when it exists).
module.exports = {
  start: {
    room: 's4_gate', level: 7, cycle: 2, hero: 'sein', forms: ['long'], lineage: 'breach', skills: ['breach'], chapter: 4,
    flags: ['s0_open', 's0_w1', 's0_w2', 's0_w3', 's0_helped', 's0_court_seen', 's0_rowen_met', 'spar_won', 's0_audience', 's0_done', 's1_done',
      'sword_granted', 'forge_met', 's2_depart', 's2_done', 'erne_met', 's3_done'],
  },
  route: {
    s4_ledger: [{ talk: 'ledger_desk', unless: 's4_ledger_taken' }],
    s4_shelter: [{ fight: 'neb', flag: 'neb_down', trigger: true }, { flag: 's4_done', wait: true }],
  },
  menu: {},
};
