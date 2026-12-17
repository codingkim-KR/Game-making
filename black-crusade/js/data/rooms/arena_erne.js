/* The demon king's first meeting, test arena (see js/sim/boss_erne.js; BC.ERNE.encounter starts it).
   arena_erne_verge  B-VER 거울 문턱: a short approach with a rest altar outside the arena, the arena (32 tiles)
   locked by the trigger, two one-way ledges three tiles up (safe from the floor light; the step-dash still
   reaches a knight who waits on them). The chapter's own room (s3_verge) calls the same hook.
   For a cycle-2 look in the browser set BC.state.cycle = 2 and prog.hero = 'sein' before entering. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ROOMS = BC.ROOMS || {};

  BC.ROOMS.arena_erne_verge = {
    region: 'B-VER', music: 'mirror', amb: 'wind', area: '시험장 · 첫 경계', name: '어둠 쪽 문턱', floor: 'stone',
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
      '#.Pa.......t...........................#',
      '########################################',
      '########################################',
      '########################################',
    ],
    legend: {
      a: { t: 'rest', id: 'erne_verge_rest' },
      t: { t: 'trigger', h: 5, run: w => BC.ERNE.encounter(w, {}) },
    },
    props: [
      { k: 'arch_frame', x: 1, y: 13 }, { k: 'gothic_pillar', x: 5, y: 13 },
      { k: 'mirror_slab', x: 7, y: 13 }, { k: 'mirror_slab', x: 37, y: 13 },
      { k: 'hanging_lantern', x: 13, y: 4 }, { k: 'torn_banners', x: 19, y: 7 }, { k: 'hanging_lantern', x: 31, y: 4 },
      { k: 'low_balustrade', x: 16, y: 13 }, { k: 'low_balustrade', x: 28, y: 13 }, { k: 'mirror_shard', x: 23, y: 13 },
    ],
  };
})(typeof window !== 'undefined' ? window : globalThis);
