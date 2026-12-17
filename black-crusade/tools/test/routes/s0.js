// Cycle 2 · 서막 (js/data/rooms/s0.js, js/data/story_s0.js): autopilot steps for tools/test/flow.js and the start preset.
//   node tools/test/flow.js --chapter s0 --turbo 4 --shots /tmp/s0
// Outpost: the three wounded soldiers (the third starts the rescue squad scene and the travel to the court);
// court: walked through; ring: Rowen's spar (talk starts it, then the fight until spar_won); hall: the king's audience
// and the chapter end (s1_road when it exists, else the "준비 중" card -> title).
module.exports = {
  start: { room: 's0_outpost', level: 1, cycle: 2, hero: 'sein', flags: [] },
  route: {
    s0_outpost: [{ talk: 'w1' }, { talk: 'w2' }, { talk: 'w3' }, { flag: 's0_court_seen', wait: true }],
    s0_ring: [{ talk: 'rowen', unless: 'spar_won' }, { fight: 'rowen_boss', flag: 'spar_won' }],
    s0_hall: [{ flag: 's0_audience', walk: true }, { flag: 's0_done', wait: true }],
  },
  menu: {},
};
