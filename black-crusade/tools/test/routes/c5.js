// Chapter 5 "경면회랑의 밀매길" (js/data/rooms/c5.js, js/data/story_c5.js): autopilot steps for tools/test/flow.js
// and the chapter-5 start preset (the state a finished chapter 4 leaves).
//   node tools/test/flow.js --chapter 5 --turbo 4 --shots /tmp/c5
// The hoist needs both baskets ridden; the cage block needs its lever pulled (opens the shutters); the ledger
// needs the warden beaten; the camp's end scene starts at the leave trigger.
const BASE_FLAGS = 'c1_open,hint_jump,hint_move,form_chosen,hint_form,seen_yard,hint_attack,hint_parry,spar_tries,spar_won,seen_royal,c1_call,c1_depart,ch1_title,hint_rest,seen_deserter,hint_dodge,hint_wall,hint_shield,hint_grade,hint_heal,seen_culvert,seen_gate,seen_morg,morg_down,hint_climb,seen_raul,raul_down,c1_return,c1_done,c2_cer_on,sword_granted,c2_hub,iris_met,c2_drill,c2_drill_done,c2_promise,forge_met,c2_depart,c2_done'.split(',');

module.exports = {
  start: {
    room: 'c5_threshold', level: 13, forms: ['long', 'great'], lineage: 'breach', skills: ['breach', 'quake'], chapter: 5,
    flags: BASE_FLAGS.concat(['seen_hagen', 'hagen_down', 'c3_done', 'karden1_done', 'c4_done', 'c4_azel_done', 'c4_gate_open', 'c4_pack_done']),
  },
  route: {
    c5_hoist: [
      { ride: 'c5_hoist1' },
      { ride: 'c5_hoist2' },
    ],
    c5_cages: [
      { talk: 'c5_lever', unless: 'c5_cage_open' },
      { flag: 'c5_cage_open', wait: true },
    ],
    c5_ledger: [{ fight: 'warden', flag: 'warden_down', trigger: true }],
    c5_camp: [{ flag: 'c5_done', walk: true }],
  },
  menu: {},
};
