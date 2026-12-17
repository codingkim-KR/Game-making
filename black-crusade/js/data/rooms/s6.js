/* Cycle 2 · 6장 "무너진 홍로성과 회색문" (R-FOR, R-GAT, hero Sein): the ruins of the places Erne freed in cycle 1, now the remnant world: its soldiers
   and workers were left behind by the reversal and keep the old posts. Two ways through the first two rooms: the front line, and a bypass
   along old maintenance rings / high gantries (both playable).
     s6_forge  홍로성 터 (R-FOR): the cold furnace hall. Front line: remnant kinds on the floor and the pressure door, shut until the copper cooling
               valve is turned (the valve Erne once turned). Bypass: the maintenance ring over the door (a crossbow and a moth up there).
               The nook on the ring's far-left ledge (life shard). Altar.
     s6_lines  피난 수레길 (R-GAT): the cart road: overturned carts and barricade walls, the grey gate's soldiers in lines; the high gantry runs
               over the whole lane (a short one with a crossbowman). The cart from the rescue. Altar before the gate.
     s6_gate   마지막 피난문 (R-GAT): the arena (= arena_s6_gate, BC.S6_GATE_MAP): the gate, two door pillars, the captain (js/sim/boss_captain.js);
               chapter end -> s7_city '1'.
   Flags: s6_arrived, s6_valve (the cooling valve turned), s6_nook, s6_lines_in, s6_gate_in, captain_down, s6_records_taken, s6_done.
   Scenes: js/data/story_s6.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  const R = BC.ROOMS;
  const C1 = () => BC.C1;
  const Y = () => BC.CY2;
  const S6 = () => BC.S6S;
  const X = tx => tx * BC.T + BC.T / 2;
  const P = (k, x, y, o) => Object.assign({ k, x, y }, o || {});
  const E = (k, extra) => Object.assign({ t: 'enemy', k, face: -1 }, extra || {});
  const hint = (flag, text) => ({ t: 'trigger', h: 3, run: w => { const f = w.game.flags; if (!f[flag]) { f[flag] = true; C1().toast(text, 0xe6c065); } } });
  const tip = key => ({ t: 'trigger', w: 2, h: 3, run: w => S6().tip(w, key) });
  const sign = (story, verb, extra) => Object.assign({ t: 'sign', story, verb: verb || '살펴보기', h: 40 }, extra || {});
  const FOR = { region: 'R-FOR', music: 'furnace_keep', amb: 'fire', floor: 'metal', dark: true };
  const GAT = { region: 'R-GAT', music: 'grey_gate', amb: 'wind', floor: 'stone' };

  // ================================================================ 홍로성 터
  {
    const g = Y().grid(96, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    // the nook ledge (far left, up a stair of three planks) and the maintenance ring over the pressure door
    rect(13, 12, 15, 12, '='); rect(9, 10, 11, 10, '='); rect(4, 8, 7, 8, '=');
    rect(18, 12, 21, 12, '='); rect(25, 10, 28, 10, '='); rect(32, 8, 35, 8, '='); rect(38, 6, 80, 6, '=');
    rect(83, 8, 86, 8, '='); rect(88, 10, 91, 10, '=');
    rect(46, 12, 47, 13, '#'); rect(74, 12, 75, 13, '#');
    put(3, 13, 'P'); put(6, 13, 't'); put(11, 13, 'a'); put(8, 13, 'g'); put(24, 13, 'e'); put(34, 13, 's'); put(41, 13, 'k'); put(52, 13, 'h');
    put(57, 13, 'v'); put(66, 13, 'e'); put(72, 5, 'b'); put(70, 9, 'w'); put(80, 13, 's'); put(86, 13, 'u'); put(60, 13, 'm');
    put(6, 7, 'L'); put(5, 7, 'i'); put(26, 9, 'c');
    R.s6_forge = Object.assign({}, FOR, {
      ambVol: 0.4, area: '홍로성 터', name: '홍로성 터', haze: [18, 12, 12, 0.2], backWall: { tint: 0x5c5250 },
      map: Y().str(g),
      legend: {
        t: { t: 'trigger', h: 3, once: 's6_arrived', story: 's6_arrive' },
        g: sign('s6_forge_sign', '읽기'),
        a: { t: 'rest', id: 's6_forge_rest' },
        e: E('s6_enforcer'), s: E('s6_slagshield'), h: E('s6_hauler'), b: E('s6_ventbow'), w: E('s6_ashwing'),
        k: tip('shield'), u: E('s6_enforcer'), m: sign('s6_tagwall', '읽기', { h: 36 }),
        v: { t: 'valve', flag: 's6_valve', once: true, story: 's6_valve', tag: 's6_valve', verb: '돌리기' },
        L: { t: 'pickup', item: 'life', id: 's6_life_nook' },
        i: sign('s6_forge_nook', '읽기', { h: 30 }),
        c: { t: 'pickup', item: 'coin', amount: 60, id: 's6_forge_coins' },
      },
      doors: { 1: () => null, 2: ['s6_lines', '1'] },
      props: [
        P('arch_pillars', 5, 13, { layer: 'far' }), P('tool_rack', 14, 13), P('anvil', 17, 13), P('barrel', 20, 13), P('slag_rubble', 29, 13),
        P('twin_lamps', 31, 13), P('torn_banner', 36, 5, { dy: 40 }), P('pipe_run', 44, 4, { layer: 'far' }), P('gantry_chains', 50, 5, { dy: 30 }),
        P('railing', 54, 13), P('wall_lantern', 58, 9), P('freight_lift', 68, 13, { layer: 'far' }), P('slag_rubble', 78, 13), P('anvil_gear_relief', 84, 13, { layer: 'far' }),
        P('twin_lamps', 90, 13), P('barrel', 93, 13),
      ],
      onTick(w) {
        C1().tick(w);
        // the pressure door: shut until the valve is turned (the maintenance ring goes round over it)
        if (w.roomT === 1) w.spawn({ t: 'shutter', h: 6, open: 's6_valve', say: 's6_gate_shut', tag: 's6_door' }, X(62), 14 * BC.T);
      },
    });
  }

  // ================================================================ 피난 수레길
  {
    const g = Y().grid(124, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    rect(24, 12, 27, 13, '#'); rect(44, 12, 45, 13, '#'); rect(60, 11, 63, 13, '#'); rect(78, 11, 79, 13, '#'); rect(96, 12, 99, 13, '#');
    // the high gantry over the lane (stairs up at the left, down at the right)
    rect(14, 12, 16, 12, '='); rect(18, 10, 21, 10, '='); rect(24, 8, 46, 8, '='); rect(48, 6, 72, 6, '='); rect(75, 8, 100, 8, '=');
    rect(103, 10, 106, 10, '='); rect(107, 12, 109, 12, '=');
    put(3, 13, 'P'); put(6, 13, 't'); put(10, 13, 'a'); put(33, 13, 'd'); put(30, 13, 'k'); put(38, 13, 'p'); put(52, 13, 'f'); put(57, 13, 'q'); put(54, 5, 'X');
    put(68, 13, 'o'); put(86, 13, 'd'); put(92, 13, 'p'); put(104, 13, 'f'); put(36, 7, 'c'); put(90, 7, 'V'); put(114, 13, 'a'); put(66, 5, 'c');
    put(40, 13, 'r'); put(70, 13, 'n');
    R.s6_lines = Object.assign({}, GAT, {
      ambVol: 0.4, area: '회색문 · 피난 수레길', name: '피난 수레길', haze: [16, 16, 18, 0.2],
      map: Y().str(g),
      legend: {
        t: { t: 'trigger', h: 3, once: 's6_lines_in', story: 's6_lines_in' },
        a: { t: 'rest', id: 's6_lines_rest' },
        d: E('s6_deserter'), p: E('s6_spear'), f: E('s6_shield'), q: E('s6_xbow'), X: E('s6_xbow'), o: E('s6_hound'), V: E('s6_ventbow'),
        k: sign('s6_cart', '살펴보기', { h: 36 }), r: sign('s6_lines_sign', '읽기', { h: 40 }), n: tip('slam'),
        c: { t: 'pickup', item: 'coin', amount: 70, id: 's6_lines_coins' },
      },
      doors: { 1: ['s6_forge', '2'], 2: ['s6_gate', '1'] },
      props: [
        P('supply_cart', 25, 13), P('cart_wheel', 22, 13), P('crates', 36, 13), P('torn_banners', 42, 4, { dy: 40, layer: 'far' }), P('supply_cart', 45, 13),
        P('crate_x', 50, 13), P('hanging_lantern', 56, 4, { dy: 20 }), P('supply_cart', 61, 13), P('plank_panel', 66, 13, { layer: 'far' }), P('crates', 74, 13),
        P('iron_portcullis', 78, 13), P('gallows_lantern', 84, 13), P('crate_x2', 90, 13), P('supply_cart', 97, 13), P('torn_banners', 100, 4, { dy: 40, layer: 'far' }),
        P('memorial_wall', 116, 13, { layer: 'far' }), P('chains', 112, 5, { dy: 30 }),
      ],
      onTick(w) { C1().tick(w); },
    });
  }

  // ================================================================ 마지막 피난문 (same layout as arena_s6_gate)
  {
    const map = BC.S6_GATE_MAP.slice();
    const legend = Object.assign({}, BC.S6_GATE_LEGEND, {
      a: { t: 'rest', id: 's6_gate_rest' },
      u: { t: 'trigger', h: 5, once: 's6_gate_in', story: 's6_gate_in' },
    });
    { const r = map[13].split(''); r[4] = 'u'; map[13] = r.join(''); }
    R.s6_gate = Object.assign({}, GAT, {
      ambVol: 0.3, area: '회색문 · 마지막 피난문', name: '마지막 피난문',
      arena: { x0: 6, x1: 60 },
      map, legend,
      doors: { 1: ['s6_lines', '2'] },
      props: [
        P('barrel', 4, 13), P('crates', 63, 13), P('memorial_wall', 14, 13, { layer: 'far' }), P('torn_banners', 24, 4, { dy: 40, layer: 'far' }),
        P('torn_banners', 44, 4, { dy: 40, layer: 'far' }), P('gallows_lantern', 22, 13), P('gallows_lantern', 48, 13), P('chains', 34, 5, { dy: 30 }),
      ],
      onTick(w) { C1().tick(w); },
    });
  }

  // the fight starts after the intro scene (js/data/story_s6.js)
  BC.S6 = BC.S6 || {};
  BC.S6.onCaptainIntro = w => {
    w.startStory('s6_captain_intro');
  };
})(typeof window !== 'undefined' ? window : globalThis);
