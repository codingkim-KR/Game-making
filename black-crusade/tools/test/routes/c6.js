// Chapter 6 "소금바람의 잔세" (js/data/rooms/c6.js, js/data/story_c6.js): autopilot steps for tools/test/flow.js and
// the chapter-6 start preset (the state a finished chapter 5 leaves).
//   node tools/test/flow.js --chapter 6 --turbo 4 --shots /tmp/c6
// The canal needs the flood wheel turned (the barge floats), then the barge ridden over; the signal tower needs both
// lifts ridden. The optional galley (Rota) is skipped; the gate's leave trigger ends the chapter.
const BASE_FLAGS = 'c1_open,hint_jump,hint_move,form_chosen,hint_form,seen_yard,hint_attack,hint_parry,spar_tries,spar_won,seen_royal,c1_call,c1_depart,ch1_title,hint_rest,seen_deserter,hint_dodge,hint_wall,hint_shield,hint_grade,hint_heal,seen_culvert,seen_gate,seen_morg,morg_down,hint_climb,seen_raul,raul_down,c1_return,c1_done,c2_cer_on,sword_granted,c2_hub,iris_met,c2_drill,c2_drill_done,c2_promise,forge_met,c2_depart,c2_done'.split(',');

module.exports = {
  start: {
    room: 'c6_field', level: 15, forms: ['long', 'great'], lineage: 'breach', skills: ['breach', 'quake'], chapter: 6,
    items: { cert_copy: 1 },
    flags: BASE_FLAGS.concat(['seen_hagen', 'hagen_down', 'c3_done', 'karden1_done', 'c4_done', 'c4_azel_done', 'c4_gate_open', 'c4_pack_done',
      'c5_arrived', 'c5_title', 'c5_azel_talk', 'c5_market_in', 'c5_tagger_down', 'c5_mref_talk', 'c5_cage_open', 'c5_cages_freed', 'c5_warden_seen',
      'warden_down', 'c5_neb_freed', 'c5_camp_seen', 'c5_mare_seen', 'neb_certificate', 'c5_cert_copy', 'c5_done']),
  },
  route: {
    c6_canal: [
      { talk: 'c6_wheel_flood', unless: 'c6_flood' },
      { flag: 'c6_flood', wait: true },
      { ride: 'c6_barge' },
    ],
    c6_signal: [
      { ride: 'c6_lift1' },
      { ride: 'c6_lift2' },
    ],
    // (the optional galley is not on the route: `--from c6_galley` fights Rota with this step)
    c6_galley: [{ fight: 'rota', flag: 'rota_down', trigger: true }],
    c6_gate: [{ flag: 'c6_done', walk: true }],
  },
  menu: {},
};
