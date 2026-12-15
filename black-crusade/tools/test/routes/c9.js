// Chapter 9 "귀환과 배신" (js/data/rooms/c9.js, js/data/story_c9.js) and the cycle-1 ending (js/view/cinema.js):
// autopilot steps for tools/test/flow.js and the chapter-9 start preset (the state a finished chapter 8 leaves;
// Raul's cord and crest from chapter 1).
//   node tools/test/flow.js --chapter 9 --turbo 4 --shots /tmp/c9
// No fights. The landing and the parade are walked through (the gate trigger plays Rowen's scene and the travel);
// in the infirmary the clerk is asked ('간다'); the corridor opens door 2 once Orik has sealed it; in the grail
// chamber the knight waits for his one free step, strikes the breakable device and then stands still: the ending
// cinema takes over (Game and UI stop), rolls the credits and the run ends back at the title.
const BASE_FLAGS = 'c1_open,hint_jump,hint_move,form_chosen,hint_form,seen_yard,hint_attack,hint_parry,spar_tries,spar_won,seen_royal,c1_call,c1_depart,ch1_title,hint_rest,seen_deserter,hint_dodge,hint_wall,hint_shield,hint_grade,hint_heal,seen_culvert,seen_gate,seen_morg,morg_down,hint_climb,seen_raul,raul_down,c1_return,c1_done,c2_cer_on,sword_granted,c2_hub,iris_met,c2_drill,c2_drill_done,c2_promise,forge_met,c2_depart,c2_done'.split(',');

module.exports = {
  start: {
    room: 'c9_landing', level: 21, forms: ['long', 'great'], lineage: 'breach', skills: ['breach', 'quake'], chapter: 9,
    items: { raul_knot: 1, raul_crest: 1 },
    flags: BASE_FLAGS.concat(['hagen_down', 'c3_done', 'karden1_done', 'c4_done', 'warden_down', 'c5_done', 'c6_done', 'garrick_down', 'c7_done', 'karden_down', 'c8_done']),
  },
  // each room's opening scene moves the knight: wait for it first, so no path is planned from where he stood
  route: {
    c9_landing: [{ flag: 'c9_arrived', wait: true }],
    c9_parade: [{ flag: 'c9_parade_seen', wait: true }],
    c9_infirmary: [
      { flag: 'c9_signed', wait: true, unless: 'c9_inf_done' },   // the clerk walks in during the scene
      { talk: 'c9_clerk', unless: 'c9_inf_done' },
      { flag: 'c9_inf_done', wait: true },
    ],
    c9_corridor: [{ flag: 'c9_sealed', wait: true }],   // the gate drops behind him: plan the walk from there
    c9_grail: [
      { flag: 'c9_grail_free', wait: true, unless: 'c9_dev_broken' },
      { strike: 'c9_dev1', flag: 'c9_dev_broken' },
      { flag: 'c9_ending_never_set', wait: true },   // no flag sets this: stand still until the cinema stops the Game scene
    ],
  },
  menu: { '의식에 갈까?': '간다' },
};
