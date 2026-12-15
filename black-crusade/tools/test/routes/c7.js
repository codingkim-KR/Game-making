// Chapter 7 "잿빛 성채" (js/data/rooms/c7.js, js/data/story_c7.js): autopilot steps for tools/test/flow.js
// and the chapter-7 start preset (the state a finished chapter 6 leaves; Raul's cord from chapter 1).
//   node tools/test/flow.js --chapter 7 --turbo 4 --shots /tmp/c7
// The shell shaft needs cage lift A ridden, the winch turned and basket lift B ridden; the drill yard's
// gates come down while the garrison is up (the autopilot fights it); the hall needs Garrick beaten and
// his scene to end before door 2 opens.
const BASE_FLAGS = 'c1_open,hint_jump,hint_move,form_chosen,hint_form,seen_yard,hint_attack,hint_parry,spar_tries,spar_won,seen_royal,c1_call,c1_depart,ch1_title,hint_rest,seen_deserter,hint_dodge,hint_wall,hint_shield,hint_grade,hint_heal,seen_culvert,seen_gate,seen_morg,morg_down,hint_climb,seen_raul,raul_down,c1_return,c1_done,c2_cer_on,sword_granted,c2_hub,iris_met,c2_drill,c2_drill_done,c2_promise,forge_met,c2_depart,c2_done'.split(',');

module.exports = {
  start: {
    room: 'c7_terrace', level: 17, forms: ['long', 'great'], lineage: 'breach', skills: ['breach', 'quake'], chapter: 7,
    items: { raul_knot: 1 },
    flags: BASE_FLAGS.concat(['seen_hagen', 'hagen_down', 'c3_done', 'karden1_done', 'c4_done', 'warden_down', 'c5_done', 'c6_done']),
  },
  route: {
    c7_lift: [
      { ride: 'c7_lifta' },
      { talk: 'c7_winch', unless: 'c7_winch' },
      { ride: 'c7_liftb' },
    ],
    c7_hall: [
      { fight: 'garrick', flag: 'garrick_down', trigger: true },
      { flag: 'c7_garrick_done', wait: true },
    ],
  },
  menu: {},
};
