// Cycle 2 · 2장 성검 수여 (js/data/rooms/s2.js, js/data/story_s2.js): autopilot steps and the start preset (the state a
// finished s0 / s1 leaves: level 4, no holy sword yet).
//   node tools/test/flow.js --chapter s2 --turbo 4 --shots /tmp/s2
// Court: the ceremony runs by itself (the lineage menu takes its first item); hub: the smith (second form, then the forge
// menu -> 나가기), the quartermaster ('출발한다') -> chapter end (s3_cloister when it exists, else the card -> title).
module.exports = {
  start: {
    room: 's2_court', level: 4, cycle: 2, hero: 'sein', forms: ['long'],
    flags: ['s0_open', 's0_w1', 's0_w2', 's0_w3', 's0_helped', 's0_court_seen', 's0_rowen_met', 'spar_won', 's0_audience', 's0_done', 's1_done'],
  },
  route: {
    s2_court: [{ flag: 'sword_granted', wait: true }],
    s2_hub: [{ talk: 'smith', unless: 'forge_met' }, { flag: 'forge_met', wait: true }, { talk: 'quarter', unless: 's2_depart' }, { flag: 's2_done', wait: true }],
  },
  menu: { '새 대장간': '나가기' },
};
