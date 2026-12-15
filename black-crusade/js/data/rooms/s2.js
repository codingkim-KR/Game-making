/* Cycle 2 · 2장 성검 수여 (hero Sein): the palace court (the ceremony, the same praise words as in cycle 1) and the capital
   street (a short free time: the young smith, an altar, townspeople, the convoy's quartermaster and the city gate).
     s2_court  왕궁 · 안뜰 (K-PAL): entered by door '1' (chapter 1 travels here). The ceremony starts by itself
               (story s2_ceremony: the king, Rowen, BC.C2.PRAISE, the lineage choice → first skill). Door 2 → s2_hub once
               sword_granted.
     s2_hub    새벽도 · 대장간 거리 (K-CIT): door 1 from the court; the smith (tag smith: forge menu, second form), an
               altar, a roof shard, townspeople, notice board; quartermaster + gate G (open: s2_depart); door 2 →
               s3_cloister '1' once s2_depart (until it exists the story ends with the "준비 중" card + title).
   Flags: sword_granted (shared), s2_cer_on, s2_court_seen, forge_met (shared), s2_depart, s2_done.
   Scenes: js/data/story_s2.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  const R = BC.ROOMS;
  const C1 = () => BC.C1;
  const Y = () => BC.CY2;
  const P = (k, x, y, o) => Object.assign({ k, x, y }, o || {});

  // ================================================================ 왕궁 · 안뜰 (the ceremony)
  {
    const g = Y().grid(64, { doorL: true, doorR: true });
    Y().put(g, 4, 13, 'P'); Y().put(g, 31, 13, 'S'); Y().put(g, 10, 13, 'a');
    Y().put(g, 24, 13, 'u'); Y().put(g, 41, 13, 'v'); Y().put(g, 56, 13, 'n'); Y().put(g, 14, 13, 'm');
    R.s2_court = {
      region: 'K-PAL', music: 'dawn_city_30', area: '왕궁 · 안뜰', name: '왕궁 안뜰', floor: 'stone',
      map: Y().str(g),
      legend: {
        a: { t: 'rest', id: 's2_court_rest', cond: 'sword_granted' },
        S: { t: 'sign', story: 's2_statue', verb: '살펴보기', h: 40 },
        u: { t: 'npc', sheet: 'npc_oldman', name: '노인', face: -1, cond: 'sword_granted', talk: 's2_court_oldman' },
        v: { t: 'npc', sheet: 'npc_woman', name: '시민', face: 1, cond: 'sword_granted', talk: 's2_court_woman' },
        n: { t: 'npc', sheet: 'npc_child', name: '아이', face: -1, cond: 'sword_granted', talk: 's2_court_child' },
        m: { t: 'sign', story: 's2_mural', verb: '살펴보기' },
      },
      ents: [
        { t: 'npc', x: 46, y: 13, sheet: 'npc_elian_king', tag: 's2_king', name: '왕', face: -1, cond: '!sword_granted', lookAt: false },
        { t: 'npc', x: 20, y: 13, sheet: 'rowen_old', tag: 's2_rowen', name: '로웬', face: 1, cond: '!sword_granted', lookAt: false },
        { t: 'npc', x: 28, y: 13, sheet: 'npc_guard_sword', name: '근위병', face: 1, cond: '!sword_granted', anim: 'attention', lookAt: false },
        { t: 'npc', x: 52, y: 13, sheet: 'npc_guard_sword', name: '근위병', face: -1, cond: '!sword_granted', anim: 'attention', lookAt: false },
      ],
      doors: { 1: () => null, 2: g => g.flags.sword_granted ? ['s2_hub', '1'] : null },
      props: [
        P('flower_urn', 9, 13), P('hero_relief', 18, 13), P('flower_urn', 21, 13), P('sun_relief', 24, 10), P('leaf_relief', 28, 11),
        P('hero_relief', 31, 13, { flip: true }), P('flower_urn', 29, 13), P('flower_urn', 34, 13), P('ivy_pillar', 38, 13), P('ivy_pillar', 56, 13),
        P('tall_windows', 47, 6), P('balustrade', 47, 7), P('banner_sun', 43, 12), P('banner_sun', 51, 12), P('gothic_window', 60, 12),
        P('banner_mid', 3, 10), P('brass_lantern', 36, 13), P('brass_lantern', 49, 13),
      ],
      onEnter(w) {
        const f = w.game.flags;
        if (!f.sword_granted) C1().later(w, 's2_ceremony');
        else if (!f.s2_court_seen) { f.s2_court_seen = true; Y().checkpoint(w, 's2_court', 4, 1); }
      },
      onTick(w) { C1().tick(w); },
    };
  }

  // ================================================================ 새벽도 · 대장간 거리
  {
    const g = Y().grid(84, { doorL: true, doorR: true });
    Y().rect(g, 40, 11, 43, 11, '='); Y().rect(g, 46, 8, 50, 8, '=');
    Y().put(g, 4, 13, 'P'); Y().put(g, 8, 13, 'a'); Y().put(g, 15, 13, 'm'); Y().put(g, 22, 13, 'n'); Y().put(g, 27, 13, 'u'); Y().put(g, 33, 13, 'v');
    Y().put(g, 42, 10, 'o'); Y().put(g, 48, 7, 'z'); Y().put(g, 53, 13, 'k'); Y().put(g, 60, 13, 'c'); Y().put(g, 68, 13, 'q'); Y().put(g, 76, 13, 'g');
    Y().put(g, 79, 13, 'G');
    R.s2_hub = {
      region: 'K-CIT', music: 'dawn_city_30', area: '새벽도 · 대장간 거리', name: '대장간 거리', floor: 'stone',
      map: Y().str(g),
      legend: {
        a: { t: 'rest', id: 's2_hub_rest' },
        m: { t: 'npc', sheet: 'npc_baker', tag: 'smith', name: '젊은 대장장이', face: -1, talk: 's2_smith', reach: 34 },
        n: { t: 'npc', sheet: 'npc_child', name: '아이', face: 1, talk: 's2_hub_child' },
        u: { t: 'npc', sheet: 'npc_oldman', name: '노인', face: -1, talk: 's2_hub_oldman' },
        v: { t: 'npc', sheet: 'npc_woman', name: '시민', face: 1, talk: 's2_hub_woman' },
        c: { t: 'npc', sheet: 'npc_refugee', name: '피난민', face: -1, talk: 's2_hub_refugee' },
        q: { t: 'npc', sheet: 'npc_merchant', tag: 'quarter', name: '보급관', face: -1, talk: 's2_quarter' },
        g: { t: 'npc', sheet: 'npc_guard', name: '성문 경비병', face: 1, talk: g => g.flags.s2_depart ? 's2_gate_guard2' : 's2_gate_guard' },
        k: { t: 'sign', story: 's2_notice', verb: '읽기' },
        G: { t: 'gate', h: 4, open: 's2_depart', say: 's2_gate_closed' },
        o: { t: 'pickup', item: 'coin', amount: 20, id: 's2_coin_roof' },
        z: { t: 'pickup', item: 'shard', id: 's2_shard_roof' },
      },
      doors: { 1: ['s2_court', '2'], 2: g => g.flags.s2_depart && BC.ROOMS.s3_cloister ? ['s3_cloister', '1'] : null },
      props: [
        P('bread_ovens', 6, 13), P('lantern', 11, 10), P('crate_stack', 13, 13), P('barrel', 17, 13), P('barrel', 18, 13), P('awning', 15, 9),
        P('arcade_wall', 30, 13), P('bracket_beam', 30, 6), P('water_spout', 36, 13), P('market_awnings', 46, 12), P('window_shutter', 56, 12),
        P('balcony_flowers', 58, 9), P('arch_windows', 64, 13), P('banner_blue', 66, 9), P('crate_stack', 70, 13), P('wheat_basket', 72, 13),
        P('ring_door', 79, 13), P('arch_windows', 79, 10), P('banner_blue', 75, 9), P('lantern', 74, 10),
      ],
      onTick(w) { C1().tick(w); },
    };
  }
})(typeof window !== 'undefined' ? window : globalThis);
