// Cycle 2 · 3장 "첫 경계" (js/data/rooms/s3.js, js/data/story_s3.js): autopilot steps and the start preset (the state a finished
// s0 / s1 / s2 leaves: level 4, sword granted, first skill learned).
//   node tools/test/flow.js --chapter s3 --turbo 4 --shots /tmp/s3
// Bell tower: the three bells struck in order; verge: the pack is cleared from the arena's middle, the demon king's 45 s survival
// runs (god mode), the retreat scene ends; ridge: the wanderer's scene runs by itself, the end trigger (right end) starts the
// chapter end (s4_gate '1' when it exists, else the card -> title).
module.exports = {
  start: {
    room: 's3_cloister', level: 4, cycle: 2, hero: 'sein', forms: ['long'], lineage: 'breach', skills: ['breach'], chapter: 3,
    flags: ['s0_open', 's0_w1', 's0_w2', 's0_w3', 's0_helped', 's0_court_seen', 's0_rowen_met', 'spar_won', 's0_audience', 's0_done', 's1_done',
      'sword_granted', 's2_court_seen', 'forge_met', 's2_depart', 's2_done'],
  },
  route: {
    s3_bell: [
      { strike: 'bell_a', flag: 's3_bell_a' },
      { strike: 'bell_b', flag: 's3_bell_b' },
      { strike: 'bell_c', flag: 's3_bell_c' },
    ],
    s3_verge: [
      { flag: 's3_pack_done', near: 's3_arena_mid', unless: 'erne_met' },
      { flag: 's3_erne_done', wait: true },
    ],
    s3_ridge: [{ flag: 's3_azel_met' }],
  },
  menu: {},
};
