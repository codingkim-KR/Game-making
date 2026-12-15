/* Cycle 2 · 1장 "회색문, 30년 뒤" (K-GAT, hero Sein): the old palisade is a stone wall, the cart road has a customs post and a
   memorial stone, the taxes are heavy and the refugees are kept out; the new commander works two fixed loaders.
     s1_road      회색문 · 수레길: arrival, a refugee queue turned back at the wall, gate hounds and one customs spear (altar).
     s1_toll      회색문 · 세관: the customs post; guards (blade x2, crossbow, spear) and refugees turned away; the optional
                  ledge nook (life shard) up a stair of boards.
     s1_memorial  회색문 · 추모비: the memorial stone (names only), an old woman who knew the ropes, one last guard, altar.
     s1_wall      회색문 · 탄약 감시실: the sealed depot (K-GAT-B03 탄약 장전 감독관 + two loaders, same layout as arena_s1_wall);
                  after the fight the seized ropes are carried out; chapter end -> s2_court '1'.
   Flags: s1_arrived, s1_customs, s1_mem_seen, s1_wall_intro, loader_down, s1_ropes, s1_done. Scenes: js/data/story_s1.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  const R = BC.ROOMS;
  const C1 = () => BC.C1;
  const Y = () => BC.CY2;
  const P = (k, x, y, o) => Object.assign({ k, x, y }, o || {});
  const E = (k, extra) => Object.assign({ t: 'enemy', k, face: -1 }, extra || {});
  const NPC = (sheet, name, talk, extra) => Object.assign({ t: 'npc', sheet, name, talk, face: -1 }, extra || {});
  const hint = (flag, text) => ({ t: 'trigger', h: 3, run: w => { const f = w.game.flags; if (!f[flag]) { f[flag] = true; C1().toast(text, 0xe6c065); } } });

  // ================================================================ 수레길
  {
    const g = Y().grid(84, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    rect(44, 12, 45, 13, '#');                   // a sandbag wall, two high
    rect(58, 11, 61, 11, '=');
    put(3, 13, 'P'); put(6, 13, 'a'); put(8, 13, 't'); put(16, 13, 'r'); put(19, 13, 'u'); put(32, 13, 'h'); put(52, 13, 'h'); put(68, 13, 's');
    put(26, 13, 'k'); put(40, 13, 'q');
    R.s1_road = {
      region: 'K-GAT', music: 'grey_gate', amb: 'wind', area: '회색문 · 수레길', name: '수레길', floor: 'stone',
      map: Y().str(g),
      legend: {
        a: { t: 'rest', id: 's1_road_rest' },
        t: { t: 'trigger', h: 3, once: 's1_arrived', story: 's1_arrive' },
        r: NPC('npc_refugee', '피난민', 's1_ref_road_a', { anim: 'cower', face: 1 }),
        u: NPC('npc_woman', '피난민', 's1_ref_road_b', { face: 1 }),
        k: hint('s1_hint_dodge', '구르기는 공격이 닿기 직전에 — 개는 돌진 뒤에 멈춘다'),
        q: hint('s1_hint_wall', '모래주머니 벽: 점프해서 가장자리를 잡고 오른다'),
        h: E('gate_hound'),
        s: E('toll_spear'),
      },
      doors: { 1: ['s0_hall', '1'], 2: ['s1_toll', '1'] },
      props: [
        P('sandbags', 14, 13), P('fence', 22, 13), P('crates', 30, 13), P('timber_truss', 36, 13), P('sandbags', 44, 13),
        P('stall_cloth', 55, 13), P('barrel', 63, 13), P('crenel_wall', 74, 13, { layer: 'far' }), P('pennant', 78, 13), P('rope_hook', 70, 13),
        P('ruin_wall', 4, 13, { layer: 'far' }),
      ],
      onTick(w) { C1().tick(w); },
    };
    delete R.s1_road.doors[1];
    R.s1_road.doors[1] = () => null;
  }

  // ================================================================ 세관
  {
    const g = Y().grid(88, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    // the nook: a stair of boards up to a ledge over the booth
    rect(22, 11, 25, 11, '='); rect(28, 9, 31, 9, '='); rect(34, 7, 37, 7, '='); rect(40, 5, 46, 5, '=');
    rect(56, 12, 57, 13, '#');                   // the customs counter
    put(3, 13, 'P'); put(8, 13, 't'); put(14, 13, 'r'); put(17, 13, 'u'); put(19, 13, 'v'); put(33, 13, 'b'); put(46, 4, 'L');
    put(50, 13, 'k'); put(52, 13, 'j'); put(62, 13, 'w'); put(68, 13, 'y'); put(75, 13, 'z'); put(80, 13, 'c'); put(60, 13, 'm');
    R.s1_toll = {
      region: 'K-GAT', music: 'grey_gate', amb: 'wind', area: '회색문 · 세관', name: '세관', floor: 'stone',
      map: Y().str(g),
      legend: {
        t: { t: 'trigger', h: 3, once: 's1_customs', story: 's1_customs' },
        r: NPC('npc_refugee', '피난민', 's1_toll_ref_a', { face: 1, anim: 'cower' }),
        u: NPC('npc_woman', '피난민', 's1_toll_ref_b', { face: 1 }),
        v: NPC('npc_child', '아이', 's1_toll_child', { face: 1 }),
        b: { t: 'sign', story: 's1_taxboard', verb: '읽기', h: 40 },
        k: { t: 'sign', story: 's1_booth', verb: '살펴보기', h: 40 },
        j: NPC('npc_merchant', '세관 서기', 's1_clerk', { face: -1 }),
        L: { t: 'pickup', item: 'life', id: 's1_life_nook' },
        m: hint('s1_hint_shield', '석궁은 조준선이 켜진 뒤에 쏜다 — 엄폐하거나 패링'),
        w: E('toll_blade'), y: E('toll_xbow'), z: E('toll_spear'), c: E('toll_blade'),
      },
      doors: { 1: ['s1_road', '2'], 2: ['s1_memorial', '1'] },
      props: [
        P('stall_cloth', 52, 13), P('timber_gate', 58, 13), P('crates', 49, 13), P('barrel', 54, 13), P('sandbags', 64, 13),
        P('crenel_wall', 80, 13, { layer: 'far' }), P('cage_lantern', 60, 8), P('banner_ochre', 70, 13), P('fence', 24, 13), P('ruin_wall', 10, 13, { layer: 'far' }),
        P('rope_hook', 44, 13),
      ],
      onTick(w) { C1().tick(w); },
    };
    R.s1_toll.doors[1] = ['s1_road', '2'];
  }

  // ================================================================ 추모비
  {
    const g = Y().grid(60, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    rect(16, 12, 17, 13, '#'); rect(44, 12, 45, 13, '#');
    put(3, 13, 'P'); put(6, 13, 'a'); put(30, 13, 'm'); put(22, 13, 'o'); put(25, 13, 'n'); put(40, 13, 's'); put(52, 13, 'h');
    put(10, 13, 't');
    R.s1_memorial = {
      region: 'K-GAT', music: 'grey_gate', amb: 'wind', ambVol: 0.5, area: '회색문 · 추모비', name: '추모비', floor: 'stone',
      map: Y().str(g),
      legend: {
        a: { t: 'rest', id: 's1_memorial_rest' },
        t: { t: 'trigger', h: 3, once: 's1_mem_seen', story: 's1_mem_enter' },
        m: { t: 'sign', story: 's1_memorial', verb: '읽기', h: 48 },
        o: NPC('npc_oldman', '노인', 's1_mem_elder', { face: 1 }),
        n: NPC('npc_child', '아이', 's1_mem_child', { face: 1 }),
        s: E('toll_spear'),
        h: E('gate_hound'),
      },
      doors: { 1: ['s1_toll', '2'], 2: ['s1_wall', '1'] },
      props: [
        P('relief_panel', 30, 13), P('sandbags', 16, 13), P('barrel', 20, 13), P('rubble', 38, 13), P('fence', 47, 13), P('pennant', 6, 13),
        P('crenel_wall', 54, 13, { layer: 'far' }), P('ruin_wall', 12, 13, { layer: 'far' }),
      ],
      onTick(w) { C1().tick(w); },
    };
  }

  // ================================================================ 탄약 감시실 (same layout as arena_s1_wall)
  {
    const map = BC.S1_WALL_MAP.slice();
    R.s1_wall = {
      region: 'K-GAT', music: 'grey_gate', amb: 'wind', ambVol: 0.4, area: '회색문 · 탄약 감시실', name: '탄약 감시실', floor: 'stone',
      arena: { x0: 5, x1: 45 },
      map,
      legend: {
        a: { t: 'rest', id: 's1_wall_rest' },
        t: { t: 'trigger', h: 5, run: w => BC.S1.loaderTrigger(w) },
        L: { t: 'loadmach', side: -1, tag: 'loadL' },
        R: { t: 'loadmach', side: 1, tag: 'loadR', cover: true },
        W: E('loader', { tag: 'loader', flag: 'loader_down' }),
      },
      doors: { 1: ['s1_memorial', '2'] },
      props: [
        P('barrel', 3, 13), P('crates', 14, 13), P('barrel', 18, 13), P('crates', 36, 13), P('portcullis', 46, 13, { layer: 'far' }),
        P('crenel_wall', 26, 13, { layer: 'far' }), P('cage_lantern', 22, 6), P('cage_lantern', 30, 6), P('rope_hook', 11, 13), P('rope_hook', 41, 13),
      ],
      onEnter(w) {
        // the seized ropes hang in the depot's rack until the commander falls
      },
      onTick(w) { C1().tick(w); },
    };
  }

  // the fight starts after the intro scene (js/data/story_s1.js)
  BC.S1 = BC.S1 || {};
  BC.S1.onLoaderIntro = w => w.startStory('s1_wall_intro');
})(typeof window !== 'undefined' ? window : globalThis);
