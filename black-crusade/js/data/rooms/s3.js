/* Cycle 2 · 3장 "첫 경계" (K-MON → B-VER, hero Sein): thirty years on, the 도종 monastery still watches the boundary passage
   with its bell. The cloister and the bell tower are the cycle-1 places (the maps are copied from c4_cloister / c4_belltower,
   which load first), the mirror corridor is the arena of the demon king's first meeting.
     s3_cloister  기도 회랑: entry (s2's end travels here, door 1): the elder and a monk, the upside-down emblem and the face-down
                  mirrors shown again (a little lime wash over the cracks; nobody asks why), graverobbers and lantern bearers;
                  shard on the roof beam.
     s3_bell      종루: strike bell A -> gate A, bell B -> gate B, the great bell -> gate C (the way on); the swifts fold at every
                  stroke; lore fragment in the cracked alcove of the west wall (the optional nook); rest altar at the foot.
     s3_verge     거울 문턱 (B-VER): a pack of border creatures in the arena; when it is over the demon king steps out
                  (BC.ERNE.encounter, 45 s survival, story s3_erne_end after he leaves). Door 2 opens once erne_met is set.
     s3_screen_a / s3_screen_b  two mirror corridors behind the retreat (rest altar at the start of the first), real fights.
     s3_ridge     the wanderer (Azel) waits at the far end of the ridge; chapter end -> s4_gate '1'.
   Flags: s3_arrived, s3_bell_a/b/c, s3_bell_answered, s3_pack_on, s3_pack_done, erne_met (+ erne_met_<reason>), s3_erne_done,
   s3_azel_met, s3_azel_asked, s3_done. Scenes: js/data/story_s3.js (BC.S3 helpers). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const R = BC.ROOMS;
  const Y = () => BC.CY2;
  const C1 = () => BC.C1;
  const E = (k, extra) => Object.assign({ t: 'enemy', k, face: -1 }, extra || {});
  const NPC = (sheet, tag, name, talk, extra) => Object.assign({ t: 'npc', sheet, tag, name, talk, face: -1 }, extra || {});
  const sign = (story, verb) => ({ t: 'sign', story, verb: verb || '살펴보기', h: 40 });
  const hint = (flag, text) => ({ t: 'trigger', w: 2, h: 3, run: w => { const f = w.game.flags; if (!f[flag]) { f[flag] = true; C1().toast(text, 0xe6c065); } } });
  const setc = (map, x, y, ch) => { map[y] = map[y].slice(0, x) + ch + map[y].slice(x + 1); return map; };
  const tick = w => BC.S3.tick(w);

  // ================================================================ 기도 회랑 (the c4 cloister, thirty years later)
  {
    const src = R.c4_cloister;
    const map = setc(setc(src.map.slice(), 2, 17, 'a'), 66, 11, 'R');
    R.s3_cloister = Object.assign({}, src, {
      area: '도종 수도원 · 회랑', name: '기도 회랑',
      map,
      legend: {
        a: { t: 'rest', id: 's3_cloister_rest' },
        t: { t: 'trigger', w: 2, h: 3, once: 's3_arrived', story: 's3_arrive' },
        E: NPC('npc_monk', 'elder', '원로 수도사', g => (g.flags.s3_bell_c ? 's3_elder_after' : 's3_elder')),
        m: NPC('npc_monk', 'monk_a', '수도사', 's3_monk_a'),
        g: sign('s3_emblem'),
        l: sign('s3_mirrors'),
        k: sign('s3_tower_door'),
        G: E('graverobber'), L: E('lanternman'), R: E('cliffram'),
        s: { t: 'pickup', item: 'shard', id: 's3_cloister_shard' },
      },
      doors: { 1: () => null, 2: ['s3_bell', '1'] },
      onEnter: w => BC.S3.enter(w),
      onTick: tick,
    });
    // door 1 comes from s2's end (travel with {door: '1'}); a way back is not needed
  }

  // ================================================================ 종루 (the c4 bell tower)
  {
    const src = R.c4_belltower;
    const map = setc(src.map.slice(), 9, 36, 'a');
    R.s3_bell = Object.assign({}, src, {
      area: '도종 수도원 · 종루', name: '종루',
      map,
      legend: {
        a: { t: 'rest', id: 's3_bell_rest' },
        t: { t: 'trigger', w: 2, h: 3, once: 's3_tower_in', story: 's3_tower_in' },
        M: NPC('npc_monk', 'ringer', '종지기 수도사', 's3_ringer', { face: 1 }),
        A: { t: 'bell', tag: 'bell_a', flag: 's3_bell_a' },
        b: { t: 'bell', tag: 'bell_b', flag: 's3_bell_b' },
        O: { t: 'bell', tag: 'bell_c', flag: 's3_bell_c', big: true, stun: 220, story: 's3_great_bell' },
        g: { t: 'shutter', tag: 'gate_a', h: 4, open: 's3_bell_a', say: 's3_gate_shut' },
        j: { t: 'shutter', tag: 'gate_b', h: 4, open: 's3_bell_b', say: 's3_gate_shut' },
        k: { t: 'shutter', tag: 'gate_c', h: 4, open: 's3_bell_c', say: 's3_gate_shut' },
        L: E('lanternman'), G: E('graverobber'), W: E('bellswift'),
        f: { t: 'pickup', item: 'fragment', id: 's3_tower_fragment' },
      },
      doors: { 1: ['s3_cloister', '2'], 2: ['s3_verge', '1'] },
      onEnter: w => BC.S3.enter(w),
      onTick: tick,
    });
  }

  // ================================================================ 거울 문턱: the pack, then the demon king
  {
    const g = Y().grid(94, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    rect(23, 10, 25, 10, '='); rect(49, 10, 51, 10, '=');
    put(3, 13, 'P'); put(8, 13, 'a'); put(13, 13, 'k'); put(17, 13, 'G'); put(22, 13, 't');
    put(37, 13, 'm'); put(33, 13, 'S'); put(39, 13, 'V'); put(43, 13, 'b'); put(41, 13, 'S');
    R.s3_verge = {
      region: 'B-VER', music: 'mirror', amb: 'wind', area: '첫 경계 · 경면회랑', name: '거울 문턱', floor: 'stone',
      arena: { x0: 20, x1: 54 },
      map: Y().str(g),
      legend: {
        a: { t: 'rest', id: 's3_verge_rest' },
        k: sign('s3_tablets'),
        G: E('graverobber'),
        t: { t: 'trigger', w: 2, h: 4, run: w => BC.S3.packStart(w) },
        S: E('mirrorscratch', { s3pack: true, cond: '!erne_met' }),
        V: E('verspear', { s3pack: true, cond: '!erne_met' }),
        b: E('stitchbat', { s3pack: true, cond: '!erne_met' }),
        m: { t: 'deco', tag: 's3_arena_mid' },
      },
      doors: { 1: ['s3_bell', '2'], 2: g2 => (g2.flags.erne_met ? ['s3_screen_a', '1'] : null) },
      onEnter: w => BC.S3.vergeEnter(w),
      onTick: w => BC.S3.vergeTick(w),
      props: [
        { k: 'arch_frame', x: 2, y: 13 }, { k: 'name_tablets', x: 12, y: 13 }, { k: 'gothic_pillar', x: 17, y: 13 },
        { k: 'mirror_slab', x: 21, y: 13 }, { k: 'hanging_lantern', x: 28, y: 4 }, { k: 'torn_banners', x: 36, y: 7 },
        { k: 'hanging_lantern', x: 44, y: 4 }, { k: 'mirror_slab', x: 53, y: 13 }, { k: 'gothic_pillar', x: 57, y: 13 },
        { k: 'low_balustrade', x: 30, y: 13 }, { k: 'mirror_shard', x: 40, y: 13 },
        { k: 'armillary_pedestal', x: 64, y: 13 }, { k: 'mirror_slab_mid', x: 70, y: 13 }, { k: 'balustrade_arches', x: 78, y: 13 },
        { k: 'arch_frame', x: 90, y: 13 },
      ],
    };
  }

  // ================================================================ 두 거울 복도
  {
    const g = Y().grid(86, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    rect(30, 11, 33, 13, '#'); rect(34, 10, 36, 10, '='); rect(54, 12, 55, 13, '#'); rect(60, 9, 64, 9, '=');
    put(3, 13, 'P'); put(6, 13, 'a'); put(14, 13, 'h'); put(24, 13, 'S'); put(40, 13, 'V'); put(44, 7, 'b'); put(50, 13, 'S');
    put(62, 8, 'c'); put(70, 13, 'R'); put(78, 13, 'b');
    R.s3_screen_a = {
      region: 'B-VER', music: 'mirror', amb: 'wind', area: '첫 경계 · 경면회랑', name: '거울 복도', floor: 'stone',
      map: Y().str(g),
      legend: {
        a: { t: 'rest', id: 's3_screen_a_rest' },
        h: hint('s3_hint_screen', '거울면에 긁힌 자국 — 껍질을 세운 놈은 빗나가면 벽으로 달아난다'),
        S: E('mirrorscratch'), V: E('verspear'), b: E('stitchbat'), R: E('cliffram'),
        c: { t: 'pickup', item: 'coin', amount: 55, id: 's3_screen_a_coins' },
      },
      doors: { 1: ['s3_verge', '2'], 2: ['s3_screen_b', '1'] },
      onEnter: w => BC.S3.enter(w),
      onTick: tick,
      props: [
        { k: 'mirror_slab', x: 10, y: 13 }, { k: 'gothic_pillar', x: 18, y: 13 }, { k: 'torn_banners', x: 26, y: 6 },
        { k: 'hanging_lantern', x: 38, y: 4 }, { k: 'mirror_slab_mid', x: 46, y: 13 }, { k: 'mirror_shard', x: 52, y: 13 },
        { k: 'gothic_pillar', x: 58, y: 13 }, { k: 'balustrade_arches', x: 70, y: 13 }, { k: 'hanging_lantern', x: 72, y: 4 },
      ],
    };
  }
  {
    const g = Y().grid(90, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    rect(26, 11, 28, 11, '='); rect(32, 8, 34, 8, '='); rect(38, 11, 40, 11, '=');
    rect(56, 12, 59, 13, '#'); rect(70, 10, 73, 10, '=');
    put(3, 13, 'P'); put(16, 13, 'G'); put(33, 7, 'b'); put(46, 13, 'L'); put(52, 13, 'S'); put(63, 13, 'G'); put(72, 9, 'b'); put(80, 13, 'S');
    put(27, 10, 'f');
    R.s3_screen_b = {
      region: 'B-VER', music: 'mirror', amb: 'wind', area: '첫 경계 · 경면회랑', name: '긴 거울 복도', floor: 'stone',
      map: Y().str(g),
      legend: {
        G: E('graverobber'), L: E('lanternman'), S: E('mirrorscratch'), b: E('stitchbat'),
        f: { t: 'pickup', item: 'coin', amount: 70, id: 's3_screen_b_coins' },
      },
      doors: { 1: ['s3_screen_a', '2'], 2: ['s3_ridge', '1'] },
      onEnter: w => BC.S3.enter(w),
      onTick: tick,
      props: [
        { k: 'mirror_slab', x: 8, y: 13 }, { k: 'hanging_lantern', x: 20, y: 4 }, { k: 'name_tablets', x: 24, y: 13 },
        { k: 'gothic_pillar', x: 44, y: 13 }, { k: 'mirror_slab_mid', x: 50, y: 13 }, { k: 'torn_banners', x: 64, y: 6 },
        { k: 'hanging_lantern', x: 60, y: 4 }, { k: 'mirror_shard', x: 76, y: 13 }, { k: 'arch_frame', x: 86, y: 13 },
      ],
    };
  }

  // ================================================================ 능선 끝: the wanderer
  {
    const g = Y().grid(64, { doorL: true, doorR: true });
    const put = (x, y, ch) => Y().put(g, x, y, ch);
    put(3, 13, 'P'); put(6, 13, 'a'); put(12, 13, 't'); put(33, 13, 'z'); put(56, 13, 'e');
    R.s3_ridge = {
      region: 'B-VER', music: 'mirror', amb: 'wind', ambVol: 0.6, area: '첫 경계 · 능선 끝', name: '능선 끝', floor: 'stone',
      map: Y().str(g),
      legend: {
        a: { t: 'rest', id: 's3_ridge_rest' },
        t: { t: 'trigger', w: 2, h: 4, once: 's3_azel_met_t', story: 's3_azel_arrive' },
        z: NPC('npc_azel', 'azel', '방랑자', 's3_azel_talk', { cond: 's3_azel_met&!s3_done', lookAt: false }),
        e: { t: 'trigger', w: 3, h: 4, run: w => BC.S3.endTrigger(w) },
      },
      doors: { 1: ['s3_screen_b', '2'], 2: () => null },
      onEnter: w => BC.S3.ridgeEnter(w),
      onTick: tick,
      props: [
        { k: 'mirror_slab', x: 9, y: 13 }, { k: 'gothic_pillar', x: 20, y: 13 }, { k: 'torn_banners', x: 34, y: 6 },
        { k: 'balustrade_arches', x: 44, y: 13 }, { k: 'mirror_shard', x: 38, y: 13 }, { k: 'arch_frame', x: 61, y: 13 },
      ],
    };
  }
})(typeof window !== 'undefined' ? window : globalThis);
