/* Karden's two arenas (see js/sim/boss_karden.js; BC.C4K starts / ends the encounters).
   arena_karden_verge  B-VER-B01 거울 문턱: the first meeting, a 45 s survival encounter (chapter 4)
   arena_karden_throne E-PAL-B02 거울 궁전 왕좌: the final fight (chapter 8)
   Both: a short approach with a rest altar outside the arena, the arena (32 / 30 tiles) locked by the
   trigger, two one-way ledges three tiles up (safe from the floor beams, the cells and the pulse; the dash
   still reaches the knight who waits on them). No exits yet: the story / chapter rooms link them. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ROOMS = BC.ROOMS || {};
  const C4K = () => BC.C4K;

  // ================================================================ 거울 문턱 — the first meeting
  BC.ROOMS.arena_karden_verge = {
    region: 'B-VER', music: 'karden', amb: 'wind', area: '거울 문턱', name: '검은 왕의 길목', floor: 'stone',
    arena: { x0: 6, x1: 38 },
    map: [
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#.......===......................===...#',
      '#......................................#',
      '#......................................#',
      '#.Pa.......t...............K...........#',
      '########################################',
      '########################################',
      '########################################',
    ],
    legend: {
      a: { t: 'rest', id: 'karden_verge_rest' },
      K: { t: 'enemy', k: 'karden_survival', tag: 'karden', flag: 'karden1_done', face: -1 },
      t: { t: 'trigger', h: 5, run: w => C4K().trigger(w, 'survival') },
    },
    props: [
      { k: 'arch_frame', x: 1, y: 13 }, { k: 'gothic_pillar', x: 5, y: 13 },
      { k: 'mirror_slab', x: 7, y: 13 }, { k: 'mirror_slab', x: 37, y: 13 },
      { k: 'hanging_lantern', x: 13, y: 4 }, { k: 'torn_banners', x: 19, y: 7 }, { k: 'hanging_lantern', x: 31, y: 4 },
      { k: 'low_balustrade', x: 16, y: 13 }, { k: 'low_balustrade', x: 28, y: 13 }, { k: 'mirror_shard', x: 23, y: 13 },
    ],
  };

  // ================================================================ 거울 궁전 왕좌 — the final fight
  BC.ROOMS.arena_karden_throne = {
    region: 'E-PAL', music: 'karden', amb: 'wind', area: '카르덴의 거울 궁전', name: '왕좌의 방', floor: 'stone',
    arena: { x0: 6, x1: 36 },
    map: [
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#......................................#',
      '#.........===..................===.....#',
      '#......................................#',
      '#......................................#',
      '#.Pa.......t...............K...........#',
      '########################################',
      '########################################',
      '########################################',
    ],
    legend: {
      a: { t: 'rest', id: 'karden_throne_rest' },
      K: { t: 'enemy', k: 'karden', tag: 'karden', flag: 'karden_down', face: -1 },
      t: { t: 'trigger', h: 5, run: w => C4K().trigger(w, 'final') },
    },
    props: [
      { k: 'fluted_pillar', x: 5, y: 13 }, { k: 'mirror_column', x: 7, y: 13 }, { k: 'mirror_column', x: 35, y: 13 },
      { k: 'mirror_core', x: 37, y: 13 }, { k: 'banner_gold', x: 14, y: 8 }, { k: 'banner_gold', x: 28, y: 8 },
      { k: 'candelabra', x: 12, y: 13 }, { k: 'candelabra', x: 30, y: 13 }, { k: 'king_relief', x: 21, y: 8 },
      { k: 'shattered_slab', x: 25, y: 13 },
    ],
  };
})(typeof window !== 'undefined' ? window : globalThis);
