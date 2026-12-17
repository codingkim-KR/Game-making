/* Cycle 2 · 4장 "네브의 도시" (B-MKT, hero Sein): thirty years on the smugglers' market is a city run by Neb (40), the boy from the cage.
   His "shelter" takes in the people who cannot pay, writes them into a ledger and keeps them there; the protection certificate with
   Erne's name hangs on his wall. His crew are the old smugglers' kinds (the chapter-5 sheets, tinted).
     s4_gate     시장 도시 · 관문: arrival, the banner "용사가 인정한 쉼터", the intake desk, a hound and a tag cutter.
     s4_market   시장 도시 · 짐표 거리: stalls and tags, the notice with the certificate copy, three groups of Neb's crew, altar.
     s4_ledger   시장 도시 · 장부실: the debt boards and sale lists, the ledger to take, the ledger nook (life shard) up a stair of boards, altar.
     s4_shelter  시장 도시 · 쉼터 마당: the yard of the shelter (= arena_s4_shelter, BC.S4_SHELTER_MAP): the certificate wall, 성인 네브
                 (js/sim/boss_neb.js) and the two debt posts; chapter end -> s5_convoy '1'.
   Flags: s4_arrived, s4_market_in, s4_ledger_taken, s4_nook, s4_neb_intro, neb_down, s4_hostage_hit (the knight struck a debtor),
   s4_done. Scenes: js/data/story_s4.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  const R = BC.ROOMS;
  const C1 = () => BC.C1;
  const Y = () => BC.CY2;
  const S4 = () => BC.S4S;
  const P = (k, x, y, o) => Object.assign({ k, x, y }, o || {});
  const E = (k, extra) => Object.assign({ t: 'enemy', k, face: -1 }, extra || {});
  const NPC = (sheet, name, talk, extra) => Object.assign({ t: 'npc', sheet, name, talk, face: -1 }, extra || {});
  const hint = (flag, text) => ({ t: 'trigger', h: 3, run: w => { const f = w.game.flags; if (!f[flag]) { f[flag] = true; C1().toast(text, 0xe6c065); } } });
  const tip = key => ({ t: 'trigger', w: 2, h: 3, run: w => S4().tip(w, key) });
  const sign = (story, verb, extra) => Object.assign({ t: 'sign', story, verb: verb || '살펴보기', h: 40 }, extra || {});
  const MK = { region: 'B-MKT', music: 'market_city', amb: 'crowd_murmur', floor: 'wood' };

  // ================================================================ 관문
  {
    const g = Y().grid(78, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    rect(40, 12, 41, 13, '#');                         // a stacked crate wall, two high
    put(3, 13, 'P'); put(8, 13, 't'); put(16, 13, 'g'); put(22, 13, 'r'); put(25, 13, 'u'); put(29, 13, 'j'); put(37, 13, 'k'); put(46, 13, 'h');
    put(54, 13, 'q'); put(60, 13, 'e'); put(68, 13, 'm');
    R.s4_gate = Object.assign({}, MK, {
      ambVol: 0.25, area: '네브의 도시 · 관문', name: '관문',
      map: Y().str(g),
      legend: {
        t: { t: 'trigger', h: 3, once: 's4_arrived', story: 's4_arrive' },
        g: sign('s4_gatesign', '읽기'),
        r: NPC('npc_refugee', '줄 선 사람', 's4_gate_ref_a', { face: 1, anim: 'cower' }),
        u: NPC('npc_woman', '줄 선 사람', 's4_gate_ref_b', { face: 1 }),
        j: NPC('npc_merchant', '접수 서기', 's4_clerk', { face: -1 }),
        k: tip('hound'), q: tip('tagblade'), m: hint('s4_hint_wall', '쌓인 짐 위로는 점프해서 가장자리를 잡고 오른다'),
        h: E('s4_hound'), e: E('s4_tagblade'),
      },
      doors: { 1: () => null, 2: ['s4_market', '1'] },
      props: [
        P('canopy_arch', 4, 13), P('street_lamp', 11, 13), P('crate_stack', 14, 13), P('post_lantern_cloth', 19, 13), P('barrel', 21, 13),
        P('crate_stack', 30, 13), P('indigo_cloths', 33, 5, { dy: 36 }), P('small_lantern', 36, 5, { dy: 24 }), P('crates', 40, 13), P('barrel', 44, 13),
        P('pillar_lantern', 50, 13), P('clay_pot', 56, 13), P('post_lantern_cloth', 64, 13), P('sewer_arch', 72, 13), P('street_lamp', 75, 13),
      ],
      onTick(w) { C1().tick(w); },
    });
  }

  // ================================================================ 짐표 거리
  {
    const g = Y().grid(122, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    rect(48, 12, 49, 13, '#'); rect(82, 12, 83, 13, '#'); rect(106, 12, 107, 13, '#');
    rect(40, 11, 46, 11, '='); rect(60, 10, 64, 10, '='); rect(92, 11, 97, 11, '=');       // stall roofs
    put(3, 13, 'P'); put(6, 13, 't'); put(14, 13, 'q'); put(20, 13, 'e'); put(27, 13, 'm'); put(34, 13, 'k'); put(43, 10, 'n'); put(53, 13, 'a');
    put(62, 9, 'c'); put(68, 13, 'o'); put(72, 13, 'b'); put(76, 13, 'z'); put(88, 13, 'h'); put(94, 10, 'X'); put(100, 13, 'y'); put(110, 13, 'w'); put(116, 13, 'l');
    R.s4_market = Object.assign({}, MK, {
      ambVol: 0.3, area: '네브의 도시 · 짐표 거리', name: '짐표 거리',
      map: Y().str(g),
      legend: {
        t: { t: 'trigger', h: 3, once: 's4_market_in', story: 's4_market_in' },
        q: sign('s4_fees', '읽기'),
        e: E('s4_tagblade'),
        m: NPC('npc_woman', '보호받는 사람', 's4_prot_a', { face: 1 }),
        k: tip('netter'), n: E('s4_netter'),
        a: { t: 'rest', id: 's4_market_rest' },
        c: { t: 'pickup', item: 'coin', amount: 70, id: 's4_market_coins' },
        o: NPC('npc_oldman', '보호받는 사람', 's4_prot_b', { face: 1 }),
        b: [sign('s4_poster', '읽기', { h: 48 }), { t: 'deco', sheet: 'fx_s4', anim: 'cert', depth: 6, face: 1 }],
        z: NPC('npc_child', '아이', 's4_prot_child', { face: 1 }),
        h: E('s4_hound'), X: E('s4_sealbow'), y: E('s4_tagblade'), w: tip('sealbow'),
        l: E('s4_tagblade'),
      },
      doors: { 1: ['s4_gate', '2'], 2: ['s4_ledger', '1'] },
      props: [
        P('canopy_arch', 4, 13), P('street_lamp', 9, 13), P('crate_stack', 12, 13), P('barrel', 24, 13), P('post_lantern_cloth', 31, 13),
        P('hanging_rug', 26, 5, { dy: 50 }), P('small_lantern', 30, 5, { dy: 24 }), P('indigo_cloths', 35, 5, { dy: 36 }), P('cargo_net', 40, 5, { dy: 33 }),
        P('small_lantern', 44, 5, { dy: 24 }), P('crate_stack', 48, 13), P('pillar_lantern', 56, 13), P('relief_arch_panel', 70, 13), P('barrel', 66, 13),
        P('post_lantern_cloth', 78, 13), P('crates', 82, 13), P('indigo_cloths', 90, 5, { dy: 36 }), P('small_lantern', 95, 5, { dy: 24 }),
        P('hanging_rug', 100, 5, { dy: 50 }), P('crate_stack', 106, 13), P('street_lamp', 112, 13), P('clay_pot', 118, 13), P('arch_window', 60, 13, { layer: 'far' }),
      ],
      onTick(w) { C1().tick(w); },
    });
  }

  // ================================================================ 장부실
  {
    const g = Y().grid(100, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    // the nook: a stair of boards up to a ledge over the cages
    rect(20, 11, 23, 11, '='); rect(26, 9, 29, 9, '='); rect(32, 7, 35, 7, '='); rect(38, 5, 46, 5, '=');
    rect(58, 12, 59, 13, '#'); rect(76, 12, 77, 13, '#');
    put(3, 13, 'P'); put(6, 13, 't'); put(12, 13, 'b'); put(16, 13, 'u'); put(40, 13, 'e'); put(46, 4, 'L'); put(42, 4, 'i');
    put(52, 13, 'd'); put(62, 13, 'v'); put(66, 13, 'y'); put(72, 13, 'X'); put(82, 13, 'f'); put(86, 13, 'a'); put(36, 13, 'k');
    R.s4_ledger = Object.assign({}, MK, {
      ambVol: 0.2, area: '네브의 도시 · 장부실', name: '장부실',
      map: Y().str(g),
      legend: {
        t: { t: 'trigger', h: 3, once: 's4_ledger_in', story: 's4_ledger_in' },
        b: sign('s4_salelist', '읽기', { h: 48 }),
        u: NPC('npc_refugee', '장부에 오른 사람', 's4_led_ref', { face: 1, anim: 'cower' }),
        e: E('s4_tagblade'), k: tip('tagblade'),
        L: { t: 'pickup', item: 'life', id: 's4_life_nook' },
        i: sign('s4_nook', '읽기', { h: 30 }),
        d: sign('s4_debtboard', '읽기', { h: 48 }),
        v: sign('s4_ledger_take', '장부 가져오기', { h: 36, tag: 'ledger_desk' }),
        y: E('s4_netter'), X: E('s4_sealbow'), f: E('s4_tagblade'),
        a: { t: 'rest', id: 's4_ledger_rest' },
      },
      doors: { 1: ['s4_market', '2'], 2: ['s4_shelter', '1'] },
      props: [
        P('crates', 8, 13), P('barrel', 10, 13), P('crane_frame', 14, 13, { layer: 'far' }), P('cargo_net', 18, 5, { dy: 33 }), P('small_lantern', 24, 5, { dy: 24 }),
        P('barrel', 30, 13), P('crate_stack', 34, 13), P('wicker_lattice', 38, 13, { layer: 'far' }), P('small_lantern', 44, 5, { dy: 24 }),
        P('door_rings', 50, 13), P('crate_stack', 58, 13), P('post_lantern_cloth', 56, 13), P('clay_pot', 64, 13), P('hoist_crate', 69, 13), P('barrel', 74, 13),
        P('crate_stack', 76, 13), P('pillar_lantern', 80, 13), P('crates', 90, 13), P('street_lamp', 94, 13),
      ],
      onTick(w) { C1().tick(w); },
    });
  }

  // ================================================================ 쉼터 마당 (same layout as arena_s4_shelter)
  {
    const map = BC.S4_SHELTER_MAP.slice();
    const row = map[13].split(''); row[5] = 'c'; map[13] = row.join('');
    const legend = Object.assign({}, BC.S4_SHELTER_LEGEND, {
      a: { t: 'rest', id: 's4_shelter_rest' },
      c: [sign('s4_certificate', '읽기', { h: 52 }), { t: 'deco', sheet: 'fx_s4', anim: 'cert', depth: 6, face: 1 }],
    });
    R.s4_shelter = Object.assign({}, MK, {
      ambVol: 0.2, area: '네브의 도시 · 쉼터 마당', name: '쉼터 마당',
      arena: { x0: 6, x1: 46 },
      map,
      legend,
      doors: { 1: ['s4_ledger', '2'] },
      props: [
        P('crate_stack', 4, 13), P('barrel', 8, 13), P('relief_arch_panel', 5, 13, { layer: 'far' }), P('post_lantern_cloth', 20, 13), P('indigo_cloths', 22, 5, { dy: 36 }),
        P('small_lantern', 26, 5, { dy: 24 }), P('indigo_cloths', 30, 5, { dy: 36 }), P('pillar_lantern', 32, 13), P('hanging_rug', 18, 5, { dy: 50 }),
        P('hanging_rug', 34, 5, { dy: 50 }), P('crates', 47, 13), P('street_lamp', 48, 13), P('sewer_arch', 28, 13, { layer: 'far' }),
      ],
      onTick(w) { C1().tick(w); },
    });
  }

  // the fight starts after the intro scene (js/data/story_s4.js)
  BC.S4 = BC.S4 || {};
  BC.S4.onNebIntro = w => w.startStory('s4_neb_intro');
})(typeof window !== 'undefined' ? window : globalThis);
