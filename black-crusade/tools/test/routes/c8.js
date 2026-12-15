// Chapter 8 "대칭 왕궁과 검은 왕" (js/data/rooms/c8.js, js/data/story_c8.js): autopilot steps for tools/test/flow.js
// and the chapter-8 start preset (the state a finished chapter 7 leaves; Raul's cord and crest from chapter 1,
// the black armour shard from chapter 4).
//   node tools/test/flow.js --chapter 8 --turbo 4 --shots /tmp/c8
// The garden's well basket has to be ridden; in the gallery two waypoints ({to}) take the knight along the upper
// corridor and down through its planks; the library nook is visited through its doorway (and left by door 1); the mirror room's shutter opens from the reflected corridor: mirror A up, the lever, mirror
// B down. The throne: walk in until the trigger plays the intro, beat Karden (core), wait for his scene.
const BASE_FLAGS = 'c1_open,hint_jump,hint_move,form_chosen,hint_form,seen_yard,hint_attack,hint_parry,spar_tries,spar_won,seen_royal,c1_call,c1_depart,ch1_title,hint_rest,seen_deserter,hint_dodge,hint_wall,hint_shield,hint_grade,hint_heal,seen_culvert,seen_gate,seen_morg,morg_down,hint_climb,seen_raul,raul_down,c1_return,c1_done,c2_cer_on,sword_granted,c2_hub,iris_met,c2_drill,c2_drill_done,c2_promise,forge_met,c2_depart,c2_done'.split(',');
const C7_START = ['seen_hagen', 'hagen_down', 'c3_done', 'karden1_done', 'karden_armor_shard', 'c4_done', 'warden_down', 'c5_done', 'c6_done'];
const C7_STORY = ['c7_title', 'c7_arrived', 'c7_winch', 'c7_orders', 'c7_garrick_seen', 'c7_knot_seen', 'garrick_down', 'c7_garrick_done', 'c7_end_go', 'c7_done'];

module.exports = {
  start: {
    room: 'c8_roof', level: 19, forms: ['long', 'great'], lineage: 'breach', skills: ['breach', 'quake'], chapter: 8,
    items: { raul_knot: 1, raul_crest: 1, karden_armor_shard: 1 },
    flags: BASE_FLAGS.concat(C7_START, C7_STORY),
  },
  route: {
    c8_garden: [{ ride: 'c8_well' }],
    // the upper corridor, then down through its planks (the rough path would drop through the stone floor)
    c8_gallery: [
      { to: [58, 9], unless: 'c8_library_in' }, { to: [58, 14], unless: 'c8_library_in' },
      { portal: 'c8_library', unless: 'c8_library_in' },
    ],
    c8_library: [{ go: 1 }],
    c8_mirrors: [
      { talk: 'c8_mirror_a', unless: 'c8_gate' },
      { talk: 'c8_lever', unless: 'c8_gate' },
      { talk: 'c8_mirror_b', when: 'c8_mir_up' },
    ],
    c8_throne: [
      { flag: 'c8_karden_seen', near: 'karden' },
      { fight: 'karden', flag: 'karden_down', trigger: true },
      { flag: 'c8_karden_done', wait: true },
    ],
  },
  menu: {},
};
