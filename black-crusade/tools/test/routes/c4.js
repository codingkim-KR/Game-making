// Chapter 4 "도종 수도원과 첫 경계" (js/data/rooms/c4.js, js/data/story_c4.js): autopilot steps for
// tools/test/flow.js and the chapter-4 start preset (the state a finished chapter 3 leaves).
//   node tools/test/flow.js --chapter 4 --turbo 4 --shots /tmp/c4
// The bell tower needs its three bells struck in order ({strike: tag, flag}); the mirror threshold needs the
// pack cleared from the arena's middle, Karden's survival (god mode ends it by time or armour break) and the
// wanderer's scene to finish before door 2 opens.
const BASE_FLAGS = 'c1_open,hint_jump,hint_move,form_chosen,hint_form,seen_yard,hint_attack,hint_parry,spar_tries,spar_won,seen_royal,c1_call,c1_depart,ch1_title,hint_rest,seen_deserter,hint_dodge,hint_wall,hint_shield,hint_grade,hint_heal,seen_culvert,seen_gate,seen_morg,morg_down,hint_climb,seen_raul,raul_down,c1_return,c1_done,c2_cer_on,sword_granted,c2_hub,iris_met,c2_drill,c2_drill_done,c2_promise,forge_met,c2_depart,c2_done'.split(',');

module.exports = {
  start: {
    room: 'c4_cliff', level: 11, forms: ['long', 'great'], lineage: 'breach', skills: ['breach', 'quake'], chapter: 4,
    flags: BASE_FLAGS.concat(['seen_hagen', 'hagen_down', 'c3_done']),
  },
  route: {
    c4_belltower: [
      { strike: 'bell_a', flag: 'c4_bell_a' },
      { strike: 'bell_b', flag: 'c4_bell_b' },
      { strike: 'bell_c', flag: 'c4_bell_c' },
    ],
    c4_observatory: [{ flag: 'c4_gate_open' }],
    c4_verge: [
      { flag: 'c4_pack_done', near: 'c4_arena_mid', unless: 'karden1_done' },
      { fight: 'karden', flag: 'karden1_done' },
      { flag: 'c4_azel_done', wait: true },
    ],
  },
  menu: {},
};
