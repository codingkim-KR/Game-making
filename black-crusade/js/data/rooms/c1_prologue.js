/* Cycle 1 · prologue "왕궁의 봄": the palace gallery (movement), the training yard (weapon racks,
   copper targets, cadets), Rowen's sparring ring, the palace court (first hero's statue, the mural,
   King Alder and Prince Elian), the dawn-city market and the city gate (the call to the Grey Gate).
   Map legend: '#' solid, '=' one-way plank, 'B' breakable, digits = doors, letters = legend marks.
   Props: {k, x, y} — x = tile column (centre), y = tile row whose bottom the prop stands on. */
'use strict';
(function (root) {
  const BC = root.BC;
  const C1 = () => BC.C1;
  const hint = key => w => C1().hint(w, key);

  // ================================================================ 새벽 회랑 — start, movement
  BC.ROOMS.c1_gallery = {
    start: true,
    region: 'K-PAL', music: 'training', area: '왕궁 · 새벽 회랑', name: '새벽 회랑', floor: 'stone',
    map: [
      '################################################################',
      '#....................................................#.........#',
      '#....................................................#.........#',
      '#....................................................#..#....o.#',
      '#....................................................#..#..#####',
      '#....................................................#..#..#...#',
      '#....................................................#..#..#...#',
      '#....................................................#..#..#...#',
      '#.............................................j......#..#..#...#',
      '#...........................#################========#..#..#...#',
      '#...........................#........................#..#..#...#',
      '#..................#####....#...................................',
      '#..................#####....#..................................2',
      '#..P...a..h..##..c.#####.i..#..........................k........',
      '################################################################',
      '################################################################',
      '################################################################',
    ],
    legend: {
      a: { t: 'rest', id: 'c1_gallery_rest' },
      c: { t: 'npc', sheet: 'mob_cadet', tag: 'cadet_run', name: '후보생', face: -1, cond: '!c1_open', lookAt: false },
      h: { t: 'trigger', h: 3, run: hint('jump') },
      i: { t: 'trigger', h: 3, run: hint('ledge') },
      j: { t: 'trigger', h: 2, run: hint('drop') },
      k: { t: 'trigger', h: 3, run: hint('wall') },
      o: { t: 'pickup', item: 'coin', amount: 30, id: 'coin_alcove' },
    },
    doors: { 2: ['c1_yard', '1'] },
    props: [
      { k: 'tall_windows', x: 8, y: 8 }, { k: 'ivy_pillar', x: 2, y: 13 }, { k: 'ivy_pillar', x: 12, y: 13 },
      { k: 'flower_urn', x: 10, y: 13 }, { k: 'banner_sun', x: 16, y: 7 }, { k: 'brass_lantern', x: 21, y: 10 },
      { k: 'ivy_pillar', x: 26, y: 13 }, { k: 'gothic_window', x: 36, y: 13 }, { k: 'banner_sun', x: 41, y: 13 },
      { k: 'balustrade', x: 36, y: 8 }, { k: 'chain_hoist', x: 49, y: 13 }, { k: 'pilaster_relief', x: 54, y: 13 },
      { k: 'arched_niche', x: 61, y: 13 }, { k: 'brass_lantern', x: 58, y: 13 },
    ],
    onEnter(w) { if (!w.game.flags.c1_open) C1().later(w, 'c1_open'); },
    onTick(w) { C1().tick(w); },
  };

  // ================================================================ 훈련장 — racks, targets, cadets
  BC.ROOMS.c1_yard = {
    region: 'K-PAL', music: 'training', area: '왕궁 · 훈련장', name: '훈련장', floor: 'stone',
    map: [
      '#..........................................................................#',
      '#..........................................................................#',
      '#..........................................................................#',
      '#..........................................................................#',
      '#........................................o.................................#',
      '#.......................................===................................#',
      '#..........................................................................#',
      '#..........................................e...............................#',
      '#.....................................=======..............................#',
      '#..........................................................................#',
      '#....................................c.....................................#',
      '....................................===========.............................',
      '1..........................................................................2',
      '......r.g.s.t...R...u..m.......m................#.v....d.....k......d...#...',
      '############################################################################',
      '############################################################################',
      '############################################################################',
    ],
    legend: {
      r: { t: 'rack', form: 'long' },
      g: { t: 'rack', form: 'great' },
      s: { t: 'rack', form: 'rapier' },
      t: { t: 'trigger', h: 3, once: 'seen_yard', story: 'c1_yard_rowen' },
      R: { t: 'npc', sheet: 'rowen', tag: 'rowen', name: '로웬', face: -1, cond: '!seen_yard', talk: 'c1_yard_rowen' },
      u: { t: 'trigger', h: 3, run: hint('attack') },
      v: { t: 'trigger', h: 3, run: hint('parry') },
      m: { t: 'enemy', k: 'target' },
      c: { t: 'npc', sheet: 'mob_cadet', name: '후보생', face: 1, talk: 'c1_cadet_a' },
      e: { t: 'npc', sheet: 'mob_cadet', name: '후보생', face: -1, talk: 'c1_cadet_b' },
      o: { t: 'pickup', item: 'coin', amount: 10, id: 'coin_stands' },
      d: { t: 'enemy', k: 'cadet' },
      k: { t: 'enemy', k: 'drill' },
    },
    ents: [{ t: 'sign', x: 27, y: 13, story: 'c1_target_note', verb: '읽기' }],
    doors: { 1: ['c1_gallery', '2'], 2: ['c1_ring', '1'] },
    props: [
      { k: 'banner_mid', x: 3, y: 10 }, { k: 'flower_urn', x: 13, y: 13 }, { k: 'balustrade', x: 27, y: 13 },
      { k: 'ivy_pillar', x: 19, y: 13 }, { k: 'ivy_pillar', x: 34, y: 13 }, { k: 'wood_stair', x: 41, y: 13 },
      { k: 'banner_sun', x: 41, y: 4 }, { k: 'ivy_pillar', x: 48, y: 12 }, { k: 'banner_mid', x: 60, y: 9 },
      { k: 'ivy_pillar', x: 72, y: 12 }, { k: 'brass_lantern', x: 52, y: 13 }, { k: 'brass_lantern', x: 69, y: 13 },
      { k: 'balustrade_end', x: 74, y: 13 },
    ],
    onTick(w) {
      C1().tick(w);
      // Rowen walks off toward the ring after his talk; drop him once he is out of sight
      const r = w.findTag('rowen');
      if (r && w.game.flags.seen_yard && Math.abs(r.b.x - w.player.b.x) > 300) { r.dead = true; r.remove = true; }
    },
  };

  // ================================================================ 대련장 — Rowen's spar
  BC.ROOMS.c1_ring = {
    region: 'K-PAL', music: 'training', area: '왕궁 · 대련장', name: '대련장', floor: 'wood',
    map: [
      '################################################',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '.............=====............=====.............',
      '1..............................................2',
      '..................................R.........wGX.',
      '################################################',
      '################################################',
      '################################################',
    ],
    legend: {
      R: { t: 'npc', sheet: 'rowen', tag: 'rowen', name: '로웬', face: -1, talk: g => !g.flags.form_chosen ? 'c1_spar_noform' : !g.flags.spar_won ? 'c1_spar_intro' : 'c1_rowen_after' },
      G: { t: 'gate', h: 4, open: 'spar_won', say: 'c1_ring_gate' },
      w: { t: 'npc', sheet: 'npc_guard', name: '경비병', face: 1, talk: 'c1_ring_guard' },
      X: { t: 'npc', sheet: 'npc_guard', name: '경비병', face: -1, talk: 'c1_ring_guard' },
    },
    doors: { 1: ['c1_yard', '2'], 2: ['c1_court', '1'] },
    props: [
      { k: 'tall_windows', x: 9, y: 8 }, { k: 'tall_windows', x: 24, y: 8 }, { k: 'tall_windows', x: 39, y: 8 },
      { k: 'banner_mid', x: 16, y: 6 }, { k: 'banner_mid', x: 32, y: 6 }, { k: 'pilaster_relief', x: 3, y: 13 },
      { k: 'pilaster_relief', x: 44, y: 13 }, { k: 'brass_lantern', x: 12, y: 13 }, { k: 'brass_lantern', x: 36, y: 13 },
      { k: 'armillary_desk', x: 6, y: 13 },
    ],
    onTick(w) { C1().tick(w); },
  };

  // ================================================================ 왕궁 안뜰 — statue, mural, the royal family
  BC.ROOMS.c1_court = {
    region: 'K-PAL', music: 'title', area: '왕궁 · 안뜰', name: '왕궁 안뜰', floor: 'stone',
    map: [
      '#..............................................................#',
      '#..............................................................#',
      '#..............................................................#',
      '#..............................................................#',
      '#..............................................................#',
      '#..............................................................#',
      '#..............................................................#',
      '#............................................E.A...............#',
      '#........................................#############.........#',
      '#..............................................................#',
      '#..............................................................#',
      '................................................................',
      '1..............................................................2',
      '..............S.....u.....M....t..v....g...............h..n.....',
      '################################################################',
      '################################################################',
      '################################################################',
    ],
    legend: {
      S: { t: 'sign', story: 'c1_statue', verb: '살펴보기', h: 40 },
      M: { t: 'sign', story: 'c1_mural', verb: '살펴보기' },
      t: { t: 'trigger', h: 3, once: 'seen_royal', story: 'c1_royal' },
      A: { t: 'npc', sheet: 'npc_alder', tag: 'alder', name: '알데르 왕', face: -1, hidden: true, cond: '!seen_royal', lookAt: false },
      E: { t: 'npc', sheet: 'npc_elian', tag: 'elian', name: '엘리안 왕자', face: -1, hidden: true, cond: '!seen_royal', lookAt: false },
      g: { t: 'npc', sheet: 'npc_guard_sword', tag: 'guard_l', name: '근위병', face: 1, talk: 'c1_court_guard' },
      h: { t: 'npc', sheet: 'npc_guard_sword', tag: 'guard_r', name: '근위병', face: -1, talk: 'c1_court_guard' },
      u: { t: 'npc', sheet: 'npc_oldman', name: '노인', face: -1, talk: 'c1_court_oldman' },
      v: { t: 'npc', sheet: 'npc_woman', name: '시민', face: 1, talk: g => g.flags.seen_royal ? 'c1_court_woman2' : 'c1_court_woman' },
      n: { t: 'npc', sheet: 'npc_child', name: '아이', face: -1, talk: 'c1_court_child' },
    },
    doors: { 1: ['c1_ring', '2'], 2: ['c1_market', '1'] },
    props: [
      { k: 'flower_urn', x: 9, y: 13 }, { k: 'hero_relief', x: 14, y: 13 }, { k: 'flower_urn', x: 19, y: 13 },
      { k: 'sun_relief', x: 24, y: 10 }, { k: 'leaf_relief', x: 28, y: 11 }, { k: 'leaf_relief', x: 21, y: 11, flip: true },
      { k: 'ivy_pillar', x: 41, y: 13 }, { k: 'ivy_pillar', x: 53, y: 13 }, { k: 'tall_windows', x: 47, y: 6 },
      { k: 'balustrade', x: 47, y: 7 }, { k: 'banner_sun', x: 43, y: 12 }, { k: 'banner_sun', x: 51, y: 12 },
      { k: 'gothic_window', x: 60, y: 12 }, { k: 'banner_mid', x: 3, y: 10 }, { k: 'brass_lantern', x: 33, y: 13 },
    ],
    onTick(w) { C1().tick(w); },
  };

  // ================================================================ 새벽도 시장 — city vignettes
  BC.ROOMS.c1_market = {
    region: 'K-CIT', music: 'dawn_city', area: '새벽도 · 아침 시장', name: '아침 시장', floor: 'stone',
    map: [
      '#..................................................................................#',
      '#..................................................................................#',
      '#..................................................................................#',
      '#...............................................................o..................#',
      '#.............................................................=====................#',
      '#..................................................................................#',
      '#.........................y........................................................#',
      '#.......................=====.............................====.....................#',
      '#..................................................................................#',
      '#.........................w........................................................#',
      '#.....................=========.......................====.........................#',
      '....................................................................................',
      '1..................................................................................2',
      '..........b..h......X...............k.....c..r.q.n......................g..s........',
      '####################################################################################',
      '####################################################################################',
      '####################################################################################',
    ],
    legend: {
      b: { t: 'npc', sheet: 'npc_baker', tag: 'baker', name: '빵집 주인', face: 1, talk: 'c1_bread' },
      h: { t: 'npc', sheet: 'npc_child', tag: 'child', name: '아이', face: -1, cond: '!bread_done', talk: 'c1_bread' },
      w: { t: 'npc', sheet: 'npc_oldman', name: '석공', face: 1, talk: 'c1_mason' },
      X: { t: 'npc', sheet: 'npc_refugee', name: '일꾼', face: 1, talk: 'c1_worker' },
      y: { t: 'npc', sheet: 'npc_refugee', name: '일꾼', face: -1, talk: 'c1_worker2' },
      c: { t: 'npc', sheet: 'npc_merchant', name: '서기', face: 1, talk: 'c1_clerk' },
      r: { t: 'npc', sheet: 'npc_refugee', name: '피난민', face: -1, talk: 'c1_refugee_a' },
      q: { t: 'npc', sheet: 'npc_oldman', name: '피난민', face: -1, talk: 'c1_refugee_b' },
      n: { t: 'npc', sheet: 'npc_woman', name: '피난민', face: -1, talk: 'c1_refugee_c' },
      o: { t: 'pickup', item: 'coin', amount: 20, id: 'coin_roof' },
      g: { t: 'npc', sheet: 'npc_guard', name: '수비병', face: 1, talk: 'c1_gearcheck_a' },
      s: { t: 'npc', sheet: 'npc_guard_sword', name: '수비병', face: -1, talk: 'c1_gearcheck_b' },
    },
    doors: { 1: ['c1_court', '2'], 2: ['c1_citygate', '1'] },
    props: [
      { k: 'bread_ovens', x: 6, y: 13 }, { k: 'wheat_basket', x: 12, y: 13 }, { k: 'awning', x: 10, y: 9 },
      { k: 'arcade_wall', x: 26, y: 13 }, { k: 'bracket_beam', x: 26, y: 6 }, { k: 'rope_bollards', x: 18, y: 13 },
      { k: 'crate_stack', x: 31, y: 13 }, { k: 'water_spout', x: 36, y: 13 }, { k: 'crate_stack', x: 41, y: 13 },
      { k: 'market_awnings', x: 46, y: 9 }, { k: 'window_shutter', x: 51, y: 12 }, { k: 'balcony_flowers', x: 56, y: 9 },
      { k: 'awning', x: 60, y: 6 }, { k: 'arch_windows', x: 64, y: 13 }, { k: 'herb_bundles', x: 64, y: 3 },
      { k: 'barrel', x: 69, y: 13 }, { k: 'barrel', x: 70, y: 13 }, { k: 'banner_blue', x: 74, y: 9 },
      { k: 'ring_door', x: 79, y: 13 }, { k: 'lantern', x: 33, y: 10 }, { k: 'lantern', x: 77, y: 10 },
    ],
    onTick(w) { C1().tick(w); },
  };

  // ================================================================ 성문 광장 — the call
  BC.ROOMS.c1_citygate = {
    region: 'K-CIT', music: 'dawn_city', area: '새벽도 · 성문 광장', name: '성문 광장', floor: 'stone',
    map: [
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '#..............................................#',
      '................................................',
      '1..............................................2',
      '..........w.......t.......................g.Gf..',
      '################################################',
      '################################################',
      '################################################',
    ],
    legend: {
      t: { t: 'trigger', h: 3, once: 'c1_call', story: 'c1_call' },
      G: { t: 'gate', h: 4, open: 'c1_depart', say: 'c1_gate_closed' },
      g: { t: 'npc', sheet: 'npc_guard', tag: 'gate_guard', name: '성문 경비병', face: -1, talk: g => g.flags.c1_depart ? 'c1_gate_guard2' : 'c1_gate_guard' },
      f: { t: 'npc', sheet: 'npc_guard', name: '성문 경비병', face: -1, talk: g => g.flags.c1_depart ? 'c1_gate_guard2' : 'c1_gate_guard' },
      w: { t: 'npc', sheet: 'npc_woman', name: '시민', face: 1, talk: 'c1_square_woman' },
    },
    ents: [
      { t: 'npc', x: 16, y: 13, sheet: 'rowen', tag: 'rowen', name: '로웬', face: 1, cond: 'c1_depart', talk: 'c1_rowen_send' },
      { t: 'npc', x: 24, y: 13, sheet: 'npc_guard', tag: 'messenger', name: '전령', face: -1, cond: 'c1_depart', talk: 'c1_messenger' },
    ],
    doors: { 1: ['c1_market', '2'], 2: ['c1_g_road', '1'] },
    props: [
      { k: 'bell_tower', x: 5, y: 13 }, { k: 'fence_cross', x: 15, y: 13 }, { k: 'arcade_wall', x: 30, y: 13 },
      { k: 'carved_balustrade', x: 30, y: 10 }, { k: 'ring_door', x: 44, y: 13 }, { k: 'arch_windows', x: 44, y: 10 },
      { k: 'banner_blue', x: 40, y: 9 }, { k: 'banner_blue', x: 47, y: 9 }, { k: 'barrel', x: 22, y: 13 },
      { k: 'lantern', x: 37, y: 10 },
    ],
    onTick(w) { C1().tick(w); },
  };
})(typeof window !== 'undefined' ? window : globalThis);
