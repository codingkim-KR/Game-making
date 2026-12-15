/* Cycle 1 · chapter 6 "소금바람의 잔세" rooms (E-SALT: lime-white salt, broken irrigation, the old wheat fields).
   Scenes: js/data/story_c6.js (BC.C6S). Enemies: js/data/enemies_c6.js (BC.C6Rat ... in js/sim/mobs_c6.js).
     c6_field    소금 밀밭: chapter 5 hands over here ({door: '1'}). Cut stalks, a carcass and the tracks of
                 something with scything arms (nothing of it is ever seen); a lone rat, a pack round a food pile,
                 a sandpiper; an up-draft to a ledge with a sword shard; a head-wind over the open flats.
     c6_canal    말라붙은 수로: a porter and rats on the left bank; the flood wheel lifts the barge (ride) over
                 the canal; on the far bank a crossbow remnant that calls rats out of the cracks, a net-man,
                 the drain wheel that opens the aqueduct gate (life shard behind it).
     c6_pier     잔세 피난소: rest altar (middle of the chapter), the survivors (the bell testimony), then the
                 pier: gaps, a porter, a net-man, a sandpiper, a deck with a crossbow; the hatch of the beached
                 galley (portal → c6_galley).
     c6_galley   식기칸 (optional): 로타 and 단추 (js/sim/boss_rota.js; arena x 10-51 like arena_c6_rota); lore
                 fragment on the far step.
     c6_signal   신호탑 (vertical): lift A (ride) to the crossbow landing, a zig-zag of boards under a sandpiper to
                 the second landing, lift B (ride) to the top; the cracked rescue bell (strike it) and its rope.
     c6_gate     잔세 문루: rest altar (near the end), the last pack (rats, porter, net-man, crossbow), a sandpiper;
                 up-draft to a ledge with a lore fragment; the leave trigger (c6_end → chapter 7).
   Flags: c6_arrived, c6_flood (lever), c6_drain (lever), c6_bell_struck, c6_woman_talk, c6_rota_seen, rota_down,
   c6_button_down, c6_done, tip_c6_*. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const R = BC.ROOMS;
  const X = tx => tx * T + T / 2;
  const S6 = () => BC.C6S;     // js/data/story_c6.js (loaded after this file; used at run time only)
  const E = (k, extra) => Object.assign({ t: 'enemy', k, face: -1 }, extra || {});
  const tip = key => ({ t: 'trigger', w: 2, h: 3, run: w => S6().tip(w, key) });
  const npc = (sheet, tag, name, talk, extra) => Object.assign({ t: 'npc', sheet, tag, name, talk, face: -1 }, extra || {});
  const sign = (story, verb) => ({ t: 'sign', story, verb: verb || '살펴보기' });
  const enter = w => S6().enter(w);
  const tick = w => S6().tick(w);
  const TEAL = { c: 0x9cc4bb, a: 0.32, r: 54 };    // the salt lanterns burn pale

  // map builder: a W x H grid, floor profile, ledges, marks (every letter not a terrain char is a legend entity)
  function grid(W, H) {
    const g = Array.from({ length: H }, () => new Array(W).fill('.'));
    const o = {
      put(x, y, c) { if (x >= 0 && x < W && y >= 0 && y < H) g[y][x] = c; return o; },
      rect(x0, y0, x1, y1, c) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) o.put(x, y, c); return o; },
      floor(segs) { for (const [x0, x1, t] of segs) o.rect(x0, t, x1, H - 1, '#'); return o; },
      plat(x0, x1, y) { return o.rect(x0, y, x1, y, '='); },
      marks(list) { for (const [x, y, c] of list) o.put(x, y, c); return o; },
      rows() { return g.map(r => r.join('')); },
    };
    return o;
  }

  // ================================================================ the barge (ride lift that waits for the flood)
  // {t: 'c6barge', need: 'c6_flood', still: story}: a 'ride' lift (mechanisms.js) that stays aground until the
  // flag holds; standing on it before that plays `still` once.
  BC.ENT = BC.ENT || {};
  BC.ENT.c6barge = function (world, sp, x, y) {
    const L = BC.ENT.lift(world, sp, x, y), run = L.tick;
    L.tick = function () {
      if (!sp.need || world.cond(sp.need)) return run.call(this);
      this.animT++;
      const f = world.game.flags, seen = 'seen_' + sp.still;
      if (sp.still && !f[seen] && !world.cutscene && world.player.b.mover === this.m && world.player.ctrl) { f[seen] = true; world.startStory(sp.still); }
    };
    return L;
  };

  // ================================================================ 소금 밀밭
  {
    const m = grid(124, 22).floor([[0, 39, 17], [40, 47, 16], [48, 57, 15], [58, 63, 16], [64, 123, 17]]);
    m.plat(96, 103, 9);
    m.marks([[0, 16, '1'], [3, 16, 'P'], [11, 16, 'k'], [24, 16, 'u'], [30, 16, 'r'], [44, 15, 'c'], [53, 14, 'j'], [61, 15, 't'],
      [72, 16, 'v'], [77, 16, 'q'], [80, 16, 'q'], [84, 16, 'q'], [94, 16, 'w'], [90, 16, 'G'], [100, 8, 's'], [102, 8, 'n'], [106, 16, 'd'],
      [108, 16, 'g'], [113, 16, 'h'], [123, 16, '2'], [92, 16, 'o'], [36, 16, 'z']]);
    R.c6_field = {
      region: 'E-SALT', music: 'salt_wind', amb: 'wind', ambVol: 0.6, area: '소금바람의 잔세', name: '소금 밀밭', floor: 'stone',
      map: m.rows(),
      legend: {
        k: sign('c6_stalks'), j: sign('c6_carcass'), t: sign('c6_tracks'), z: sign('c6_field_post'),
        u: tip('rat'), v: tip('pack'), d: tip('sandpiper'), o: tip('wind'),
        r: E('saltrat', { state: 'lurk' }),
        q: E('saltrat', { state: 'lurk', pile: 81 }),
        c: { t: 'pickup', item: 'coin', amount: 40, id: 'c6_field_coins' },
        w: { t: 'wind', w: 3, h: 11, dir: 'up', flag: 'c6_gust_field', invert: true },
        G: { t: 'lever', flag: 'c6_gust_field', timer: 900, kind: 'lever', tag: 'c6_gust_field', face: 1, verb: '당기기' },
        s: { t: 'pickup', item: 'shard', id: 'c6_field_shard' },
        n: { t: 'pickup', item: 'coin', amount: 70, id: 'c6_field_cache' },
        g: { t: 'wind', w: 12, h: 4, dir: 'left', force: 0.3 },
        h: E('sandpiper', { legs: true }),
      },
      doors: { 1: ['c5_camp', '2'], 2: ['c6_canal', '1'] },
      onEnter: w => S6().fieldEnter(w),
      onTick: tick,
      props: [
        { k: 'bollard_rope', x: 6, y: 16 }, { k: 'salt_post', x: 15, y: 16 }, { k: 'barrel', x: 19, y: 16 },
        { k: 'cage_trap', x: 27, y: 16 }, { k: 'salt_post', x: 34, y: 16 }, { k: 'tattered_banner', x: 42, y: 13 },
        { k: 'crates', x: 50, y: 14 }, { k: 'braced_timber', x: 55, y: 14 }, { k: 'salt_post', x: 66, y: 16 },
        { k: 'cage_trap', x: 76, y: 16 }, { k: 'banner_salt', x: 90, y: 16 }, { k: 'water_wheel', x: 98, y: 16, layer: 'mid' },
        { k: 'chain_frame', x: 110, y: 16 }, { k: 'salt_post', x: 118, y: 16 }, { k: 'bollard_rope', x: 121, y: 16 },
        { k: 'ruined_arch', x: 22, y: 16, layer: 'far', sf: 0.5 }, { k: 'ruined_arch', x: 62, y: 16, layer: 'far', sf: 0.5 },
        { k: 'ruined_arch', x: 100, y: 16, layer: 'far', sf: 0.5 },
        { k: 'barrel', x: 40, y: 19, dy: 4, layer: 'front' }, { k: 'crates', x: 86, y: 19, dy: 6, layer: 'front' },
      ],
    };
  }

  // ================================================================ 말라붙은 수로
  {
    const m = grid(124, 22).floor([[0, 35, 17], [57, 65, 17], [66, 68, 16], [69, 73, 15], [74, 76, 16], [77, 123, 17]]);
    m.plat(86, 88, 15).plat(89, 91, 13).plat(92, 110, 11);
    m.rect(95, 0, 111, 7, '#').rect(111, 8, 111, 11, '#');
    m.marks([[0, 16, '1'], [3, 16, 'P'], [8, 16, 'k'], [12, 16, 'r'], [16, 16, 'r'], [24, 16, 'p'], [19, 16, 'u'], [33, 16, 'f'], [28, 16, 'y'],
      [38, 17, 'b'], [60, 16, 'r'], [63, 16, 'r'], [71, 14, 'l'], [58, 16, 'e'], [80, 16, 'm'], [84, 16, 'v'],
      [102, 10, 'S'], [107, 10, 'L'], [100, 10, 'a'], [75, 15, 'i'], [123, 16, '2'], [114, 12, 'F'], [117, 16, 'c']]);
    R.c6_canal = {
      region: 'E-SALT', music: 'salt_wind', amb: 'wind', ambVol: 0.5, area: '소금바람의 잔세', name: '말라붙은 수로', floor: 'stone',
      map: m.rows(),
      legend: {
        k: sign('c6_canal_gate'), y: sign('c6_canal_water'), a: sign('c6_aqueduct'), e: tip('saltbow'), u: tip('porter'),
        r: E('saltrat', { state: 'lurk' }),
        p: E('porter'), m: E('mourner'), l: E('saltbow'),
        f: { t: 'lever', flag: 'c6_flood', once: true, kind: 'wheel', story: 'c6_flood_on', tag: 'c6_wheel_flood', face: 1, verb: '돌리기' },
        b: { t: 'c6barge', w: 5, path: [[16, 0]], mode: 'ride', kind: 'plank', speed: 1.2, ret: 360, chain: false, need: 'c6_flood', still: 'c6_barge_dry', tag: 'c6_barge' },
        v: { t: 'lever', flag: 'c6_drain', once: true, kind: 'wheel', story: 'c6_drain_on', tag: 'c6_wheel_drain', face: -1, verb: '돌리기' },
        S: { t: 'shutter', h: 3, open: 'c6_drain', say: 'c6_gate_shut', tag: 'c6_aq_gate' },
        L: { t: 'pickup', item: 'life', id: 'c6_canal_life' },
        i: tip('mourner'),
        F: E('sandpiper'),
        c: { t: 'pickup', item: 'coin', amount: 60, id: 'c6_canal_coins' },
      },
      doors: { 1: ['c6_field', '2'], 2: ['c6_pier', '1'] },
      onEnter: enter,
      onTick: tick,
      props: [
        { k: 'bollard_rope', x: 6, y: 16 }, { k: 'braced_timber', x: 10, y: 16 }, { k: 'salt_post', x: 19, y: 16 }, { k: 'crates', x: 27, y: 16 },
        { k: 'chain_frame', x: 34, y: 16 }, { k: 'hanging_lantern', x: 38, y: 12, light: TEAL }, { k: 'chain_swag', x: 46, y: 6 },
        { k: 'gallows_beam', x: 59, y: 16 }, { k: 'tattered_banner', x: 60, y: 12 }, { k: 'barrel', x: 65, y: 16 }, { k: 'cage_trap', x: 62, y: 16 },
        { k: 'iron_ring', x: 78, y: 16 }, { k: 'salt_post', x: 82, y: 16 }, { k: 'crates', x: 96, y: 10 }, { k: 'barrel', x: 99, y: 10 },
        { k: 'hanging_lantern', x: 104, y: 7, light: TEAL }, { k: 'salt_arcade', x: 118, y: 16 }, { k: 'braced_timber', x: 113, y: 16 },
        { k: 'ruined_arch', x: 44, y: 16, layer: 'far', sf: 0.5 }, { k: 'ruined_arch', x: 90, y: 16, layer: 'far', sf: 0.5 },
        { k: 'water_wheel', x: 76, y: 16, layer: 'mid' },
        { k: 'crates', x: 70, y: 19, dy: 6, layer: 'front' },
      ],
    };
  }

  // ================================================================ 잔세 피난소 · 부두
  {
    const m = grid(112, 22).floor([[0, 57, 17], [61, 71, 17], [75, 89, 17], [90, 96, 15], [97, 111, 17]]);
    m.plat(63, 66, 15);
    m.marks([[0, 16, '1'], [3, 16, 'P'], [8, 16, 'a'], [14, 16, 'k'], [19, 16, 'W'], [26, 16, 'O'], [33, 16, 'C'], [39, 16, 'y'],
      [47, 16, 'u'], [50, 16, 'p'], [55, 16, 'c'], [68, 16, 'm'], [66, 9, 'f'], [62, 16, 'i'], [82, 16, 'r'], [85, 16, 'r'], [88, 16, 'e'], [93, 14, 'l'],
      [101, 16, 'j'], [105, 16, 'o'], [111, 16, '2']]);
    R.c6_pier = {
      region: 'E-SALT', music: 'salt_wind', amb: 'wind', ambVol: 0.45, area: '소금바람의 잔세 · 피난소', name: '잔세 피난소', floor: 'wood',
      map: m.rows(),
      legend: {
        a: { t: 'rest', id: 'c6_pier_rest' },
        k: sign('c6_tally', '읽기'),
        W: npc('npc_woman', 'c6_woman', '여인', 'c6_woman', { face: 1 }),
        O: npc('npc_oldman', 'c6_old', '노인', 'c6_old', { face: -1, anim: 'kneel_pray', lookAt: false }),
        C: npc('npc_child', 'c6_child', '아이', 'c6_child', { face: 1 }),
        y: sign('c6_refuge_wall', '읽기'),
        u: tip('porter'), i: tip('mourner'), e: tip('saltbow'),
        p: E('porter'), m: E('mourner'), f: E('sandpiper'), l: E('saltbow'),
        r: E('saltrat', { state: 'lurk' }),
        c: { t: 'pickup', item: 'coin', amount: 50, id: 'c6_pier_coins' },
        j: sign('c6_galley_sign'),
        o: { t: 'portal', to: 'c6_galley', door: '1', face: 1, verb: '들어가기' },
      },
      doors: { 1: ['c6_canal', '2'], 2: ['c6_signal', '1'] },
      onEnter: w => S6().pierEnter(w),
      onTick: tick,
      props: [
        { k: 'bollard_rope', x: 5, y: 16 }, { k: 'hanging_cage', x: 13, y: 11, layer: 'mid' }, { k: 'salt_arcade', x: 22, y: 16 },
        { k: 'crates', x: 30, y: 16 }, { k: 'barrel', x: 36, y: 16 }, { k: 'braced_timber', x: 42, y: 16 }, { k: 'hanging_lantern', x: 24, y: 9, light: TEAL },
        { k: 'hanging_lantern', x: 35, y: 9, light: TEAL }, { k: 'salt_post', x: 52, y: 16 }, { k: 'chain_frame', x: 57, y: 16 },
        { k: 'bollard_rope', x: 60, y: 16 }, { k: 'salt_post', x: 73, y: 16 }, { k: 'gallows_beam', x: 79, y: 16 }, { k: 'cage_trap', x: 84, y: 16 },
        { k: 'crates', x: 91, y: 14 }, { k: 'banner_salt', x: 96, y: 16 }, { k: 'braced_timber', x: 109, y: 16 }, { k: 'iron_ring', x: 103, y: 16 },
        { k: 'ruined_arch', x: 30, y: 16, layer: 'far', sf: 0.5 }, { k: 'ruined_arch', x: 80, y: 16, layer: 'far', sf: 0.5 },
        { k: 'barrel', x: 46, y: 19, dy: 6, layer: 'front' },
      ],
    };
  }

  // ================================================================ 식기칸 (optional): the arena_c6_rota geometry
  {
    const rows = [
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '1..........................................................#',
      '#..P..a....................................................#',
      '##########.........................................#########',
      '##########t..............R..U......................#########',
      '############################################################',
      '############################################################',
      '############################################################',
    ];
    rows[9] = '.' + rows[9].slice(1, 59) + '#';
    rows[11] = '.' + rows[11].slice(1, 52) + 'f' + rows[11].slice(53, 55) + 'c' + rows[11].slice(56);
    rows[11] = rows[11].slice(0, 59) + '#';
    R.c6_galley = {
      region: 'E-SALT', music: 'salt_lake', amb: 'wind', ambVol: 0.4, area: '소금바람의 잔세 · 식기칸', name: '로타의 식기칸', floor: 'wood',
      arena: { x0: 10, x1: 51 }, tables: [17, 30, 43],
      prefetch: ['boss_rota'],
      map: rows,
      legend: {
        a: { t: 'rest', id: 'c6_galley_rest' },
        t: { t: 'trigger', h: 6, run: w => BC.C6.rotaTrigger(w) },
        R: E('rota', { tag: 'rota', flag: 'rota_down' }),
        U: E('button', { tag: 'rota_button', flag: 'c6_button_down' }),
        f: { t: 'pickup', item: 'fragment', id: 'c6_galley_fragment' },
        c: { t: 'pickup', item: 'coin', amount: 90, id: 'c6_galley_coins' },
      },
      doors: { 1: { room: 'c6_pier', x: X(105), y: 17 * T, face: -1 } },
      onEnter: enter,
      onTick: tick,
      props: [
        { k: 'bollard_rope', x: 1, y: 11 }, { k: 'salt_post', x: 4, y: 11 }, { k: 'crates', x: 8, y: 11 },
        { k: 'braced_timber', x: 12, y: 13 }, { k: 'barrel', x: 14, y: 13 }, { k: 'chain_swag', x: 21, y: 5 }, { k: 'hanging_lantern', x: 24, y: 7, light: TEAL },
        { k: 'tattered_banner', x: 30, y: 6 }, { k: 'hanging_lantern', x: 36, y: 7, light: TEAL }, { k: 'chain_swag', x: 39, y: 5 },
        { k: 'crates', x: 47, y: 13 }, { k: 'braced_timber', x: 49, y: 13, flip: true },
        { k: 'iron_ring', x: 54, y: 11 }, { k: 'barrel', x: 57, y: 11 },
        { k: 'ruined_arch', x: 30, y: 13, layer: 'far', sf: 0.6 },
        { k: 'crates', x: 33, y: 16, dy: 10, layer: 'front' },
      ],
    };
  }

  // ================================================================ 신호탑 (vertical)
  {
    const W = 44, H = 50;
    const m = grid(W, H);
    m.rect(0, 0, 1, H - 1, '#').rect(42, 0, 43, H - 1, '#');                // side walls
    m.rect(2, 47, 41, 49, '#');                                              // ground
    m.rect(0, 44, 1, 47, '.').rect(0, 47, 1, 47, '#');                       // door 1 opening (rows 44-46) over a floor
    m.rect(0, 44, 1, 46, '.');
    // landing 1 (row 31) with the lift A hole; lift A rises from the ground recess
    m.rect(2, 31, 30, 32, '#').rect(7, 31, 9, 32, '.').rect(7, 47, 9, 47, '.');
    // the zig-zag of boards from landing 1 up to landing 2 (every step two rows)
    m.plat(32, 38, 29).plat(34, 41, 27).plat(26, 32, 25).plat(20, 26, 23).plat(14, 20, 21);
    // landing 2 (row 19) hole for lift B; second slab left
    m.rect(2, 19, 13, 20, '#').rect(6, 19, 8, 20, '.');
    // top landing (row 5): hole for lift B, door 2 opening on the right
    m.rect(2, 5, 41, 6, '#').rect(6, 5, 8, 6, '.');
    m.rect(42, 2, 43, 4, '.').rect(42, 5, 43, 5, '#');
    m.marks([[0, 46, '1'], [3, 46, 'P'], [8, 47, 'L'], [14, 46, 'r'], [19, 46, 'r'], [30, 46, 'y'],
      [22, 30, 'l'], [16, 30, 'r'], [12, 30, 'e'], [4, 30, 'k'], [20, 12, 'F'], [7, 19, 'M'], [16, 20, 'u'],
      [28, 3, 'q'], [24, 4, 'z'], [36, 4, 'c'], [5, 4, 'g'], [43, 4, '2'], [33, 46, 'w']]);
    R.c6_signal = {
      region: 'E-SALT', music: 'salt_wind', amb: 'wind', ambVol: 0.7, area: '소금바람의 잔세 · 신호탑', name: '신호탑', floor: 'stone',
      far: false, mid: false, backWall: { tint: 0x2e3f3b }, sky: [20, 28, 30], haze: [0, 0, 0, 0], dark: true,
      map: m.rows(),
      legend: {
        L: { t: 'lift', w: 3, path: [[0, -16]], mode: 'ride', kind: 'basket', speed: 1.4, ret: 300, tag: 'c6_lift1' },
        M: { t: 'lift', w: 3, path: [[0, -14]], mode: 'ride', kind: 'basket', speed: 1.4, ret: 300, tag: 'c6_lift2' },
        r: E('saltrat', { state: 'lurk' }),
        l: E('saltbow'), e: tip('saltbow'), u: tip('sandpiper'),
        f: E('sandpiper'), F: E('sandpiper'),
        y: tip('lift'),
        k: sign('c6_signal_log', '읽기'),
        q: { t: 'bell', big: true, flag: 'c6_bell_struck', stun: 0, story: 'c6_bell_cracked', tag: 'c6_bell' },
        z: sign('c6_bell_rope', '살펴보기'),
        c: { t: 'pickup', item: 'coin', amount: 60, id: 'c6_signal_coins' },
        g: { t: 'pickup', item: 'coin', amount: 40, id: 'c6_signal_cache' },
        w: { t: 'trigger', w: 3, h: 4, once: 'c6_signal_in', story: 'c6_signal_in' },
      },
      doors: { 1: ['c6_pier', '2'], 2: ['c6_gate', '1'] },
      onEnter: enter,
      onTick: tick,
      props: [
        { k: 'braced_timber', x: 6, y: 46 }, { k: 'barrel', x: 22, y: 46 }, { k: 'crates', x: 38, y: 46 },
        { k: 'hanging_lantern', x: 12, y: 36, light: TEAL }, { k: 'chain_swag', x: 24, y: 24 }, { k: 'crates', x: 18, y: 30 },
        { k: 'barrel', x: 4, y: 30 }, { k: 'hanging_lantern', x: 12, y: 24, light: TEAL }, { k: 'braced_timber', x: 4, y: 18 },
        { k: 'gallows_beam', x: 29, y: 4 }, { k: 'tattered_banner', x: 14, y: 4 }, { k: 'hanging_lantern', x: 34, y: 2, light: TEAL },
        { k: 'salt_post', x: 38, y: 4 }, { k: 'barrel', x: 10, y: 4 },
      ],
    };
  }

  // ================================================================ 잔세 문루
  {
    const m = grid(100, 22).floor([[0, 31, 17], [32, 40, 16], [41, 61, 17], [62, 64, 16], [65, 72, 15], [73, 99, 17]]);
    m.plat(22, 30, 9);
    m.marks([[0, 16, '1'], [3, 16, 'P'], [9, 16, 'a'], [14, 16, 'k'], [20, 16, 'w'], [17, 16, 'G'], [27, 8, 'f'], [29, 8, 'n'], [35, 15, 'u'],
      [44, 16, 'q'], [47, 16, 'q'], [51, 16, 'q'], [57, 16, 'p'], [54, 16, 'v'], [69, 14, 'l'], [63, 15, 'r'],
      [78, 16, 'm'], [83, 9, 'F'], [86, 16, 'z'], [93, 16, 'T'], [96, 16, 'i'], [74, 16, 'y']]);
    R.c6_gate = {
      region: 'E-SALT', music: 'salt_wind', amb: 'wind', ambVol: 0.5, area: '소금바람의 잔세', name: '잔세 문루', floor: 'stone',
      map: m.rows(),
      legend: {
        a: { t: 'rest', id: 'c6_gate_rest' },
        k: sign('c6_gate_posts', '읽기'),
        w: { t: 'wind', w: 3, h: 11, dir: 'up', flag: 'c6_gust_gate', invert: true },
        G: { t: 'lever', flag: 'c6_gust_gate', timer: 900, kind: 'lever', tag: 'c6_gust_gate', face: 1, verb: '당기기' },
        f: { t: 'pickup', item: 'fragment', id: 'c6_gate_fragment' },
        n: { t: 'pickup', item: 'coin', amount: 80, id: 'c6_gate_cache' },
        u: tip('pack'), v: tip('porter'), y: tip('mourner'),
        q: E('saltrat', { state: 'lurk', pile: 48 }),
        r: E('saltrat', { state: 'lurk' }),
        p: E('porter'), m: E('mourner'), l: E('saltbow'), F: E('sandpiper'),
        z: sign('c6_gate_end', '읽기'),
        T: { t: 'trigger', w: 3, h: 5, id: 'c6_leave', story: 'c6_leave' },
        i: { t: 'pickup', item: 'coin', amount: 30, id: 'c6_gate_coins' },
      },
      doors: { 1: ['c6_signal', '2'] },
      onEnter: enter,
      onTick: tick,
      props: [
        { k: 'bollard_rope', x: 6, y: 16 }, { k: 'salt_post', x: 12, y: 16 }, { k: 'salt_arcade', x: 17, y: 16 }, { k: 'banner_salt', x: 22, y: 16 },
        { k: 'crates', x: 33, y: 15 }, { k: 'barrel', x: 38, y: 15 }, { k: 'cage_trap', x: 43, y: 16 }, { k: 'chain_frame', x: 54, y: 16 },
        { k: 'braced_timber', x: 60, y: 16 }, { k: 'hanging_lantern', x: 68, y: 11, light: TEAL }, { k: 'tattered_banner', x: 75, y: 12 },
        { k: 'gallows_beam', x: 88, y: 16 }, { k: 'salt_post', x: 91, y: 16 }, { k: 'iron_ring', x: 96, y: 16 },
        { k: 'ruined_arch', x: 36, y: 16, layer: 'far', sf: 0.5 }, { k: 'ruined_arch', x: 84, y: 16, layer: 'far', sf: 0.5 },
        { k: 'crates', x: 52, y: 19, dy: 6, layer: 'front' },
      ],
    };
  }
})(typeof window !== 'undefined' ? window : globalThis);
