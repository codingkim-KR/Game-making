/* Cycle 1 · chapter 2 rooms: Mare's forge (K-FOR interior off the market) and Iris's infirmary (K-PAL
   interior off the court), plus chapter-2 changes to the prologue rooms (the ceremony cast in the court,
   doorways, new talk after the Grey Gate, Rowen's drill, the departure at the city gate). The prologue
   files stay as they were for the prologue; everything for chapter 2 hangs on flags set here:
   c1_done → (travel) → sword_granted (ceremony) → forge_met / iris_met / c2_promise / c2_drill_done → c2_depart → c2_done.
   Scenes: js/data/story_c2.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const C2 = () => BC.C2;
  const R = BC.ROOMS;
  // talk = chapter-2 story once `flag` holds, else the room's own talk
  const after = (flag, id, old) => (g, n) => (g.flags[flag] ? (typeof id === 'function' ? id(g, n) : id) : (typeof old === 'function' ? old(g, n) : old));

  // ================================================================ 마레의 대장간 (off the market)
  R.c2_forge = {
    region: 'K-FOR', music: 'dawn_city', amb: 'fire', ambVol: 0.5, area: '새벽도 · 마레의 대장간', name: '마레의 대장간', floor: 'wood',
    far: false, mid: false, backWall: { tint: 0x6a4a40 }, sky: [34, 26, 26], haze: [0, 0, 0, 0], dark: true,
    map: [
      '########################################',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#.............................s........#',
      '#.......................============...#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '.......................................#',
      '1......................................#',
      '.....n......M.........L...........k....#',
      '########################################',
      '########################################',
    ],
    legend: {
      M: { t: 'npc', sheet: 'npc_mare', tag: 'mare', name: '마레', face: -1, anim: 'hammer', talk: 'c2_mare', reach: 34 },
      L: { t: 'lift', w: 3, path: [[0, -7]], mode: 'ride', kind: 'basket', ret: 300 },
      s: { t: 'pickup', item: 'shard', id: 'c2_shard_loft' },
      k: { t: 'sign', story: 'c2_forge_sign', verb: '읽기' },
      n: { t: 'sign', story: 'c2_furnace', verb: '살펴보기' },
    },
    doors: { 1: { room: 'c1_market', x: X(57), y: 14 * T, face: 1 } },
    props: [
      { k: 'hammer_pillar', x: 2, y: 13 }, { k: 'furnace_window', x: 6, y: 13, light: { r: 90, a: 0.5, c: 0xff8a40 } },
      { k: 'giant_bellows', x: 17, y: 5, layer: 'far' }, { k: 'tool_crate', x: 15, y: 13 }, { k: 'keg', x: 17, y: 13 },
      { k: 'chain_hook', x: 26, y: 4 }, { k: 'chain_hook', x: 33, y: 4 }, { k: 'lantern', x: 9, y: 9 }, { k: 'lantern', x: 29, y: 9 },
      { k: 'valve_wheels', x: 30, y: 12 }, { k: 'ore_cart', x: 33, y: 13 }, { k: 'pipe_bracket', x: 36, y: 5 },
      { k: 'banner_hanging', x: 20, y: 3 }, { k: 'iron_grate', x: 27, y: 12, layer: 'far' },
    ],
  };

  // ================================================================ 이리스의 의무실 (off the court)
  R.c2_infirmary = {
    region: 'K-PAL', music: 'title', area: '왕궁 · 의무실', name: '의무실', floor: 'wood',
    far: false, mid: false, backWall: { tint: 0x8a8070 }, haze: [0, 0, 0, 0],
    map: [
      '##################################',
      '#................................#',
      '#................................#',
      '#................................#',
      '#................................#',
      '#................................#',
      '#................................#',
      '#................................#',
      '#................................#',
      '#................................#',
      '.................................#',
      '1................................#',
      '.....a......I....p...q....l......#',
      '##################################',
      '##################################',
    ],
    legend: {
      a: { t: 'rest', id: 'c2_infirmary_rest' },
      I: { t: 'npc', sheet: 'npc_iris', tag: 'iris', name: '이리스', face: -1, anim: 'write', talk: 'c2_iris' },
      p: { t: 'npc', sheet: 'npc_soldier_hurt', name: '부상병', face: -1, talk: 'c2_patient_a', lookAt: false },
      q: { t: 'npc', sheet: 'npc_soldier_hurt', name: '부상병', face: 1, talk: 'c2_patient_b', lookAt: false },
      l: { t: 'sign', story: 'c2_ledger', verb: '읽기' },
    },
    doors: { 1: { room: 'c1_court', x: X(36), y: 14 * T, face: -1 } },
    props: [
      { k: 'flower_urn', x: 2, y: 12 }, { k: 'bookshelf', x: 9, y: 12 }, { k: 'gothic_window', x: 15, y: 8 },
      { k: 'brass_lantern', x: 19, y: 9 }, { k: 'gothic_window', x: 23, y: 8 }, { k: 'armillary_desk', x: 26, y: 12 },
      { k: 'arched_niche', x: 30, y: 12 }, { k: 'banner_mid', x: 6, y: 7 }, { k: 'bookshelf', x: 31, y: 7 },
    ],
  };

  // ================================================================ chapter 2 in the prologue rooms
  const S = BC.STORY;
  S.c2_forge_sign = [{ who: '', say: '「손잡이 가는 데 은화 다섯 닢. 성검도 예외 없음. — 마레」' }];
  S.c2_furnace = [{ who: '', say: '불이 낮게 타고 있다. 마레는 밤에도 이 불을 끄지 않는다고 했다.' }];
  S.c2_gate_bump = st => (st.flags.c1_done && !st.flags.c2_depart ? S.c2_gate_closed : S.c1_gate_guard);

  // ---- 회색문 안뜰: the way home after chapter 1
  {
    const r = R.c1_g_inner;
    if (r) r.ents = (r.ents || []).concat([
      { t: 'portal', x: 46, y: 13, cond: 'c1_done', verb: '왕도로 돌아가기', run: w => w.startStory('c2_inner_door') },
    ]);
  }

  // ---- 왕궁 안뜰: the ceremony cast, the infirmary door, new talk
  {
    const r = R.c1_court;
    if (r) {
      const L = r.legend;
      L.g.talk = after('sword_granted', 'c2_court_guard', L.g.talk);
      L.h.talk = after('sword_granted', 'c2_court_guard', L.h.talk);
      L.u.talk = after('sword_granted', 'c2_court_oldman', L.u.talk);
      L.v.talk = after('sword_granted', 'c2_court_woman', L.v.talk);
      L.n.talk = after('sword_granted', 'c2_court_child', L.n.talk);
      const cer = 'c1_done&!sword_granted';
      r.ents = (r.ents || []).concat([
        { t: 'npc', x: 44, y: 13, sheet: 'npc_alder', tag: 'c2_alder', name: '알데르 왕', face: -1, cond: cer, lookAt: false },
        { t: 'npc', x: 46, y: 13, sheet: 'npc_elian', tag: 'c2_elian', name: '엘리안 왕자', face: -1, cond: cer, lookAt: false },
        { t: 'npc', x: 22, y: 13, sheet: 'rowen', tag: 'c2_rowen', name: '로웬', face: 1, cond: cer, lookAt: false },
        { t: 'npc', x: 35, y: 13, sheet: 'npc_guard', name: '근위병', face: 1, cond: cer, anim: 'attention', lookAt: false },
        { t: 'npc', x: 50, y: 13, sheet: 'npc_guard', name: '근위병', face: -1, cond: cer, anim: 'attention', lookAt: false },
        { t: 'portal', x: 36, y: 13, to: 'c2_infirmary', door: '1', face: 1, verb: '의무실', open: 'c1_done', locked: 'c2_infirmary_locked' },
      ]);
      r.props = (r.props || []).concat([{ k: 'library_door', x: 36, y: 13 }]);
      const tick0 = r.onTick;
      r.onTick = function (w) {
        if (tick0) tick0(w);
        const f = w.game.flags;
        // the ceremony starts from the road-home scene; this is the fallback when the court is entered otherwise
        if (f.c1_done && !f.sword_granted && !f.c2_cer_on && w.roomT === 150) w.startStory('c2_ceremony');
        const ro = w.findTag('c2_rowen');
        if (ro && f.sword_granted && ro.walkTo == null && ro.b.x < X(3)) { ro.dead = true; ro.remove = true; }
      };
    }
  }

  // ---- 새벽도 시장: talk after the Grey Gate, the forge door, a shard on the roofs
  {
    const r = R.c1_market;
    if (r) {
      const L = r.legend;
      L.b.talk = after('c1_done', 'c2_baker', L.b.talk);
      L.w.talk = after('c1_done', 'c2_mason', L.w.talk);
      L.X.talk = after('c1_done', 'c2_worker', L.X.talk);
      L.y.talk = after('c1_done', 'c2_worker2', L.y.talk);
      L.c.talk = after('c1_done', 'c2_clerk', L.c.talk);
      L.r.talk = after('c1_done', 'c2_refugee_a', L.r.talk);
      L.q.talk = after('c1_done', 'c2_refugee_b', L.q.talk);
      L.n.talk = after('c1_done', 'c2_refugee_c', L.n.talk);
      L.g.talk = after('c1_done', 'c2_gear_a', L.g.talk);
      L.s.talk = after('c1_done', 'c2_gear_b', L.s.talk);
      r.ents = (r.ents || []).concat([
        { t: 'portal', x: 57, y: 13, to: 'c2_forge', door: '1', face: 1, verb: '대장간', open: 'c1_done', locked: 'c2_forge_locked' },
        { t: 'pickup', x: 67, y: 3, item: 'shard', id: 'c2_shard_roof', cond: 'c1_done' },
      ]);
      r.props = (r.props || []).concat([{ k: 'ring_door', x: 57, y: 13 }, { k: 'lantern', x: 55, y: 11 }]);
    }
  }

  // ---- 대련장: Rowen's promise and the skill drill
  {
    const r = R.c1_ring;
    if (r) {
      const L = r.legend;
      L.R.talk = after('sword_granted', g => g.flags.c2_drill_done ? 'c2_rowen_after' : g.flags.c2_drill ? 'c2_rowen_drill' : 'c2_rowen', L.R.talk);
      const tick0 = r.onTick;
      r.onTick = function (w) { if (tick0) tick0(w); if (BC.C2) BC.C2.drillTick(w); };
      const enter0 = r.onEnter;
      r.onEnter = function (w) {
        if (enter0) enter0(w);
        const f = w.game.flags;
        if (f.c2_drill && !f.c2_drill_done && BC.C2) BC.C2.startDrill(w);   // the dummies stand again after a reload
      };
    }
    S.c2_rowen_drill = [{ who: '로웬', say: '표적 세 번. 공명 기술로. 공명이 모자라면 평소처럼 베어서 채워.' }];
  }

  // ---- 성문 광장: the gate stays shut until the wagon leaves; the quartermaster; the departure
  {
    const r = R.c1_citygate;
    if (r) {
      const L = r.legend;
      L.G.open = (g, w) => BC.C2 ? BC.C2.gateOpen(g) : !!g.flags.c1_depart;
      L.G.say = 'c2_gate_bump';
      L.g.talk = after('c1_done', g => g.flags.c2_depart ? 'c1_gate_guard2' : 'c2_gate_closed', L.g.talk);
      L.f.talk = after('c1_done', g => g.flags.c2_depart ? 'c1_gate_guard2' : 'c2_gate_closed', L.f.talk);
      L.w.talk = after('c1_done', 'c2_square_woman', L.w.talk);
      for (const e of r.ents || []) if (e.tag === 'rowen' || e.tag === 'messenger') e.cond = 'c1_depart&!c1_done';
      r.ents = (r.ents || []).concat([
        { t: 'npc', x: 38, y: 13, sheet: 'npc_merchant', tag: 'quarter', name: '보급관', face: -1, cond: 'sword_granted', talk: 'c2_quarter' },
      ]);
      r.props = (r.props || []).concat([{ k: 'crate_stack', x: 35, y: 13 }, { k: 'barrel', x: 36, y: 13 }, { k: 'crate_stack', x: 40, y: 13 }, { k: 'wheat_basket', x: 41, y: 13 }]);
      const d2 = r.doors[2];
      r.doors[2] = (g, w) => g.flags.c2_depart ? (BC.ROOMS.c3_pass ? ['c3_pass', '1'] : null) : d2;
    }
  }
})(typeof window !== 'undefined' ? window : globalThis);
