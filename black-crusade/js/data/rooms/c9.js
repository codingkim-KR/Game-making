/* Cycle 1 · chapter 9 "귀환과 배신" rooms. No fights: the walk home, the infirmary, the sealed corridor and
   the grail chamber. Scenes and helpers: js/data/story_c9.js (BC.C9S); the grail room's devices and light
   are drawn by js/view/cinema.js (BC.C9V, browser only), which also plays the ending.
     c9_landing    염호 나루 (K-LAK): the boat is in; Orik waits on the pier (his two pats, as in training);
                   the first tremor in Erne's hand. Chapter 8 hands over with {door: '1'} (or startStory('c9_travel')).
     c9_parade     새벽도 · 개선 행렬 (K-CIT): the street lined with people who cheer and mean it — the Grey Gate
                   cart family, the Hongro workers, the merchant who learned his name, the baker; Rowen at the
                   palace gate; the hand that will not stop shaking (→ c9_infirmary).
     c9_infirmary  왕궁 · 의무실 (K-PAL, Iris's room from chapter 2): Iris: rest and treatment will heal it; the
                   court's purification rite at the original grail; Rowen signs the transfer approval
                   (→ travel to c9_corridor, that night).
     c9_corridor   왕궁 · 봉검 회랑 (K-PAL): Orik's two pats; past the iron gate Erne goes on alone; Orik's seal
                   drops the gate behind him and there is no handle on this side (→ c9_grail).
     c9_grail      성배실 (H-CORE): the king's praise, the sword given up at the socket, the recovery devices; one
                   free step (one device breaks, nothing stops); the holy core taken; black → the ending cinema.
   Checkpoints (respawn + save): the landing, the parade, the infirmary and the corridor (the last one). Nothing
   saves in the grail chamber, so a save never resumes inside the ending.
   Flags: c9_title, c9_arrived, c9_parade_seen, c9_parade_go, c9_parade_done, c9_inf_seen, c9_signed,
   c9_inf_done, c9_cor_seen, c9_sealed, c9_grail_seen, c9_grail_free, c9_dev_broken, c9_done. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const R = BC.ROOMS;
  const S9 = () => BC.C9S;     // js/data/story_c9.js (used at run time only)
  const npc = (sheet, name, extra) => Object.assign({ t: 'npc', sheet, name, face: -1 }, extra || {});
  const crowd = (sheet, extra) => npc(sheet, '시민', Object.assign({ anim: 'cheer', lookAt: false }, extra || {}));
  const bark = key => ({ t: 'trigger', w: 2, h: 3, run: w => S9().barkSet(w, key) });
  const sign = (story, verb) => ({ t: 'sign', story, verb: verb || '살펴보기' });
  const tick = w => S9().tick(w);
  const DARK = [14, 14, 20];

  // a recovery device in the grail chamber: struck like a mechanism (no damage, no resonance), only the
  // breakable one and only during Erne's one free step; drawn by BC.C9V (kit 'crystal_lamp_post')
  BC.ENT.c9device = function (world, sp, x, y) {
    return {
      world, trigger: true, c9dev: true, tag: sp.tag, b: new BC.Body(x, y, 16, 44), face: 1, breakable: !!sp.breakable, broken: false, animT: 0,
      get x() { return this.b.x; },
      strikeBox() { return this.breakable && !this.broken && world.game.flags.c9_grail_free ? [this.b.x - 10, this.b.y - 46, 20, 46] : null; },
      struck() { this.smash(); },
      smash() {
        if (this.broken) return;
        this.broken = true;
        world.game.flags.c9_dev_broken = true;
        world.event('break', { x: this.b.x, y: this.b.y - 34, big: true });
        world.event('shatter', { x: this.b.x, y: this.b.y - 34 });
        world.event('shake', { mag: 3, t: 14 });
      },
      tick() { this.animT++; },
    };
  };

  // ================================================================ 염호 나루
  R.c9_landing = {
    region: 'K-LAK', music: 'return_triumph', amb: 'wind', ambVol: 0.35, area: '염호 나루', name: '염호 나루', floor: 'wood',
    map: [
      '#..............................................................................#',
      '#..............................................................................#',
      '#..............................................................................#',
      '#..............................................................................#',
      '#..............................................................................#',
      '#..............................................................................#',
      '#..............................................................................#',
      '#..............................................................................#',
      '#........................................c.....................................#',
      '#.....................................======...................................#',
      '#..............................................................................#',
      '................................................................................',
      '1..............................................................................2',
      '...P......k...........o........f....t.............w.....u..........g.....h......',
      '################################################################################',
      '################################################################################',
      '################################################################################',
    ],
    legend: {
      o: npc('npc_orik', '오릭', { tag: 'orik', cond: '!c9_arrived', lookAt: false }),
      k: npc('npc_oldman', '나루지기', { face: 1, talk: 'c9_ferryman' }),
      f: npc('npc_woman', '어부', { talk: 'c9_fisher' }),
      c: npc('npc_child', '아이', { tag: 'c9_dock_child', anim: 'cheer', lookAt: false, talk: 'c9_dock_child' }),
      w: npc('npc_refugee', '뱃사람', { tag: 'c9_sailor', talk: 'c9_sailor' }),
      g: npc('npc_guard_sword', '근위병', { face: -1, anim: 'attention', lookAt: false, talk: 'c9_honor_guard' }),
      h: npc('npc_guard_sword', '근위병', { face: -1, anim: 'attention', lookAt: false, talk: 'c9_honor_guard' }),
      t: bark('dock'),
      u: bark('pier'),
    },
    doors: { 1: () => null, 2: ['c9_parade', '1'] },
    onEnter: w => { S9().enter(w); if (!w.game.flags.c9_arrived) S9().later(w, 'c9_arrive'); },
    onTick: w => { S9().tick(w); S9().dropFar(w, 'orik'); },
    props: [
      { k: 'pier_piles', x: 6, y: 16, layer: 'front', dy: 10 }, { k: 'mooring_post', x: 1, y: 13 }, { k: 'bollard_rope', x: 5, y: 13 },
      { k: 'salt_basket', x: 13, y: 13 }, { k: 'crate_stack', x: 15, y: 13 }, { k: 'lantern', x: 18, y: 10 },
      { k: 'boathouse', x: 26, y: 13 }, { k: 'sail_canopy', x: 33, y: 10 }, { k: 'crate_stack', x: 39, y: 13 }, { k: 'crate_stack', x: 42, y: 13 },
      { k: 'beam_banner', x: 47, y: 10 }, { k: 'crane_net', x: 54, y: 13 }, { k: 'reeds', x: 59, y: 13 }, { k: 'glass_float', x: 61, y: 9 },
      { k: 'watchtower', x: 63, y: 13 }, { k: 'salt_basket', x: 66, y: 13 }, { k: 'lantern', x: 70, y: 10 }, { k: 'arch_pair', x: 75, y: 13 },
      { k: 'beam_banner', x: 72, y: 10 }, { k: 'pier_piles', x: 40, y: 16, layer: 'front', dy: 10 },
    ],
  };

  // ================================================================ 새벽도 · 개선 행렬
  R.c9_parade = {
    region: 'K-CIT', music: 'return_triumph', amb: 'crowd_murmur', ambVol: 0.8, area: '새벽도 · 개선 행렬', name: '개선 행렬', floor: 'stone',
    map: [
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '#..........................................................................................................................#',
      '............................................................................................................................',
      '1..........................................................................................................................2',
      '...P..g...g..T..d..e......U...m.n..r........V...F..H.I........W...M...Y..K......Z..a..b..c...j..l..s.....E...G...R.....J....',
      '############################################################################################################################',
      '############################################################################################################################',
      '############################################################################################################################',
    ],
    legend: {
      g: npc('npc_guard_sword', '근위병', { face: 1, anim: 'attention', lookAt: false, talk: 'c9_honor_guard' }),
      d: npc('mob_cadet', '후보생', { tag: 'c9_cadet_a', face: -1, talk: 'c9_cadet' }),
      e: npc('mob_cadet', '후보생', { tag: 'c9_cadet_b', face: -1, talk: 'c9_cadet' }),
      // the Grey Gate cart (chapter 1)
      m: npc('npc_woman', '피난민', { tag: 'c9_mother', anim: 'cheer', lookAt: false, talk: 'c9_mother' }),
      n: npc('npc_child', '아이', { tag: 'c9_cartkid', anim: 'cheer', lookAt: false, talk: 'c9_cartkid' }),
      r: npc('npc_oldman', '피난민', { tag: 'c9_cartold', talk: 'c9_cartold' }),
      // the Hongro keep (chapter 3)
      F: npc('npc_baker', '작업반장', { tag: 'c9_foreman', talk: 'c9_foreman' }),
      H: npc('npc_refugee', '노동자', { tag: 'c9_worker', anim: 'cheer', lookAt: false, talk: 'c9_worker' }),
      I: npc('npc_refugee', '노동자', { anim: 'cheer', lookAt: false, talk: 'c9_worker' }),
      // the market: the merchant who learned his name (chapter 5), the baker (prologue)
      M: npc('npc_merchant', '상인', { tag: 'c9_merchant', talk: 'c9_merchant' }),
      K: npc('npc_baker', '빵집 주인', { tag: 'c9_baker', talk: 'c9_baker' }),
      a: crowd('npc_woman', { tag: 'c9_crowd_a' }), b: crowd('npc_oldman'), c: crowd('npc_child', { tag: 'c9_crowd_c' }),
      j: crowd('npc_refugee'), l: crowd('npc_woman', { face: 1 }), s: crowd('npc_merchant', { tag: 'c9_crowd_s' }),
      G: npc('npc_guard_sword', '근위병', { face: -1, anim: 'attention', lookAt: false, talk: 'c9_gate_guard' }),
      J: npc('npc_guard_sword', '근위병', { face: -1, anim: 'attention', lookAt: false, talk: 'c9_gate_guard' }),
      R: npc('rowen', '로웬', { tag: 'rowen', cond: '!c9_parade_done', lookAt: false }),
      T: bark('cadets'), U: bark('cart'), V: bark('hongro'), W: bark('merchant'), Y: bark('baker'), Z: bark('crowd'),
      E: { t: 'trigger', w: 2, h: 4, once: 'c9_parade_go', story: 'c9_parade_end' },
    },
    doors: { 1: () => null, 2: g => (g.flags.c9_parade_done ? ['c9_infirmary', '1'] : null) },
    onEnter: w => {
      S9().enter(w);
      const f = w.game.flags;
      if (!f.c9_parade_seen) S9().later(w, 'c9_parade_open');
      else if (f.c9_parade_go && !f.c9_parade_done) S9().later(w, 'c9_parade_end');   // reloaded inside the gate scene
    },
    onTick: tick,
    props: [
      { k: 'banner_blue', x: 2, y: 9 }, { k: 'arcade_wall', x: 9, y: 13 }, { k: 'lantern', x: 14, y: 10 }, { k: 'banner_blue', x: 18, y: 8 },
      { k: 'window_shutter', x: 23, y: 10 }, { k: 'wheat_basket', x: 28, y: 13 }, { k: 'barrel', x: 29, y: 13, dx: 8 }, { k: 'crate_stack', x: 34, y: 13, dx: 6 },
      { k: 'balcony_flowers', x: 32, y: 8 }, { k: 'banner_blue', x: 39, y: 8 }, { k: 'arch_windows', x: 42, y: 13 },
      { k: 'awning', x: 49, y: 9 }, { k: 'herb_bundles', x: 55, y: 9 }, { k: 'rope_bollards', x: 57, y: 13 }, { k: 'banner_blue', x: 60, y: 8 },
      { k: 'market_awnings', x: 68, y: 9 }, { k: 'bread_ovens', x: 76, y: 13 }, { k: 'water_spout', x: 79, y: 13, dx: 6 },
      { k: 'balcony_flowers', x: 86, y: 8 }, { k: 'banner_blue', x: 91, y: 8 }, { k: 'carved_balustrade', x: 95, y: 10 }, { k: 'lantern', x: 101, y: 10 },
      { k: 'bell_tower', x: 104, y: 13, layer: 'far', sf: 0.6 }, { k: 'ring_door', x: 115, y: 13 }, { k: 'banner_blue', x: 110, y: 9 }, { k: 'banner_blue', x: 120, y: 9 },
      { k: 'arch_windows', x: 115, y: 10 },
    ],
  };

  // ================================================================ 왕궁 · 의무실 (Iris's infirmary, chapter 2's room)
  R.c9_infirmary = {
    region: 'K-PAL', music: null, area: '왕궁 · 의무실', name: '의무실', floor: 'wood',
    far: false, mid: false, backWall: { tint: 0x8a8070 }, haze: [0, 0, 0, 0],
    map: [
      '####################################',
      '#..................................#',
      '#..................................#',
      '#..................................#',
      '#..................................#',
      '#..................................#',
      '#..................................#',
      '#..................................#',
      '#..................................#',
      '#..................................#',
      '...................................#',
      '1..................................#',
      '....P...R......I......p....q...l...#',
      '####################################',
      '####################################',
    ],
    legend: {
      R: npc('rowen', '로웬', { tag: 'rowen', face: 1, lookAt: false, talk: 'c9_rowen_inf' }),
      I: npc('npc_iris', '이리스', { tag: 'iris', anim: 'write', lookAt: false, talk: 'c9_iris' }),
      p: npc('npc_soldier_hurt', '부상병', { talk: 'c9_patient_a', lookAt: false }),
      q: npc('npc_soldier_hurt', '부상병', { face: 1, talk: 'c9_patient_b', lookAt: false }),
      l: sign('c9_ledger', '읽기'),
    },
    // after the signing (and on a reload at that checkpoint) the clerk waits by the door to take Erne away
    ents: [Object.assign(npc('npc_merchant', '궁정 서기관', { tag: 'c9_clerk', face: 1, lookAt: false, talk: 'c9_clerk', cond: 'c9_signed&!c9_inf_done' }), { x: 5, y: 12 })],
    doors: { 1: () => null },
    onEnter: w => { S9().enter(w); if (!w.game.flags.c9_inf_done) S9().later(w, 'c9_infirmary'); },
    onTick: tick,
    props: [
      { k: 'flower_urn', x: 2, y: 12 }, { k: 'bookshelf', x: 10, y: 12 }, { k: 'gothic_window', x: 16, y: 8 },
      { k: 'brass_lantern', x: 20, y: 9 }, { k: 'gothic_window', x: 24, y: 8 }, { k: 'armillary_desk', x: 28, y: 12 },
      { k: 'arched_niche', x: 32, y: 12 }, { k: 'banner_mid', x: 6, y: 7 }, { k: 'bookshelf', x: 33, y: 7 },
    ],
  };

  // ================================================================ 왕궁 · 봉검 회랑
  R.c9_corridor = {
    region: 'K-PAL', music: null, amb: 'wind', ambVol: 0.18, area: '왕궁 · 봉검 회랑', name: '봉검 회랑', floor: 'stone',
    far: false, mid: false, dark: true, sky: DARK, backWall: { tint: 0x4c5064 }, haze: [10, 10, 18, 0.25],
    map: [
      '##################################################################',
      '##################################################################',
      '#................................................................#',
      '#................................................................#',
      '#................................................................#',
      '#................................................................#',
      '#................................................................#',
      '#................................................................#',
      '#................................................................#',
      '#................................................................#',
      '..................................................................',
      '1................................................................2',
      '...P.....o..........S..........n............m.....................',
      '##################################################################',
      '##################################################################',
      '##################################################################',
    ],
    legend: {
      o: npc('npc_orik', '오릭', { tag: 'orik', cond: '!c9_sealed', lookAt: false }),
      S: { t: 'shutter', h: 11, open: '!c9_sealed', say: 'c9_gate_shut', tag: 'c9_gate' },
      n: sign('c9_niche'),
      m: sign('c9_niche_empty'),
    },
    doors: { 1: () => null, 2: g => (g.flags.c9_sealed ? ['c9_grail', '1'] : null) },
    onEnter: w => { S9().enter(w); if (!w.game.flags.c9_sealed) S9().later(w, 'c9_corridor'); },
    onTick: tick,
    props: [
      { k: 'pilaster_relief', x: 2, y: 12 }, { k: 'brass_lantern', x: 6, y: 9 }, { k: 'arched_niche', x: 13, y: 12 },
      { k: 'brass_lantern', x: 17, y: 9 }, { k: 'pilaster_relief', x: 24, y: 12 }, { k: 'arched_niche', x: 31, y: 12 },
      { k: 'brass_lantern', x: 37, y: 9 }, { k: 'pilaster_relief', x: 40, y: 12 }, { k: 'arched_niche', x: 44, y: 12 },
      { k: 'brass_lantern', x: 50, y: 9 }, { k: 'gothic_window', x: 55, y: 8, tint: 0x6a7088 }, { k: 'pilaster_relief', x: 60, y: 12 },
      { k: 'library_door', x: 64, y: 12, tint: 0x9a90a0 },
    ],
  };

  // ================================================================ 성배실
  R.c9_grail = {
    region: 'H-CORE', music: 'betrayal', amb: 'grail_hum', ambVol: 0.5, area: '성배실', name: '성배실', floor: 'stone',
    prefetch: ['grief', 'reversal', 'ceremony', 'credits', 'title'],
    map: [
      '##############################################',
      '##############################################',
      '#............................................#',
      '#............................................#',
      '#............................................#',
      '#............................................#',
      '#............................................#',
      '#............................................#',
      '#............................................#',
      '#............................................#',
      '#............................................#',
      '...............................K..f.....a..b.#',
      '1.............................################',
      '...P..g..h..........d.....e..#################',
      '##############################################',
      '##############################################',
      '##############################################',
    ],
    legend: {
      K: npc('npc_alder', '알데르 왕', { tag: 'c9_king', face: -1, lookAt: false }),
      g: npc('npc_guard_sword', '근위병', { tag: 'c9_guard_a', face: 1, anim: 'attention', lookAt: false }),
      h: npc('npc_guard_sword', '근위병', { tag: 'c9_guard_b', face: 1, anim: 'attention', lookAt: false }),
      a: npc('npc_guard', '성배지기', { face: -1, anim: 'attention', lookAt: false }),
      b: npc('npc_guard', '성배지기', { face: -1, anim: 'attention', lookAt: false }),
      d: { t: 'c9device', tag: 'c9_dev1', breakable: true },
      e: { t: 'c9device', tag: 'c9_dev2' },
      f: { t: 'c9device', tag: 'c9_dev3' },
    },
    doors: { 1: () => null },
    onEnter: w => { S9().enter(w); if (!w.game.flags.c9_done) S9().later(w, 'c9_grail'); },
    onTick: w => { S9().tick(w); S9().grailTick(w); },
    props: [
      { k: 'white_pillar', x: 2, y: 13 }, { k: 'crown_banner', x: 7, y: 9 }, { k: 'hanging_lamp', x: 11, y: 5 },
      { k: 'gold_conduits', x: 16, y: 13 }, { k: 'marble_column', x: 12, y: 13 }, { k: 'crown_banner', x: 22, y: 8 },
      { k: 'hanging_lamp', x: 26, y: 5 }, { k: 'three_kings_relief', x: 36, y: 8 }, { k: 'gold_column', x: 30, y: 11 },
      { k: 'gold_column', x: 42, y: 11 }, { k: 'chalice_urn', x: 37, y: 11, light: { r: 70, a: 0.45, c: 0xf6e6b0 } },
      { k: 'gold_conduits', x: 39, y: 11, dx: 12, alpha: 0.9 }, { k: 'hanging_lamp', x: 39, y: 4 }, { k: 'crystal_candle', x: 32, y: 11 },
      { k: 'balustrade', x: 41, y: 11, dy: 2 }, { k: 'small_urns', x: 28, y: 13 },
    ],
  };
})(typeof window !== 'undefined' ? window : globalThis);
