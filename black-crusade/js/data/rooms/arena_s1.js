/* Cycle 2 chapter 1 test arena (K-GAT; music 'grey_gate'). Open in the browser with ?room=arena_s1_wall&nosave.
     arena_s1_wall  K-GAT-B03 탄약 장전 감독관 (js/sim/boss_loader.js): the depot floor. Altar and the way in outside the arena;
                    the trigger wakes him (BC.S1.loaderTrigger). Arena x 5-45 (40 tiles = 25 m): a flat floor, a fixed
                    loader at each end (left live, right a low cover until phase 2). The real room s1_wall (js/data/rooms/s1.js)
                    uses the same layout. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ROOMS = BC.ROOMS || {};
  BC.S1_WALL_MAP = [
    '#............................................#',
    '#............................................#',
    '#............................................#',
    '#............................................#',
    '#............................................#',
    '#............................................#',
    '#............................................#',
    '#............................................#',
    '#............................................#',
    '#............................................#',
    '#............................................#',
    '.............................................#',
    '1............................................#',
    '..aP..t..L.............W..............R.....#',
    '##############################################',
    '##############################################',
    '##############################################',
  ];
  BC.ROOMS.arena_s1_wall = {
    region: 'K-GAT', music: 'grey_gate', amb: 'wind', ambVol: 0.4, area: '시험장 · 회색문', name: '탄약 감시실', floor: 'stone',
    arena: { x0: 5, x1: 45 },
    map: BC.S1_WALL_MAP,
    legend: {
      a: { t: 'rest', id: 'arena_s1_wall_rest' },
      t: { t: 'trigger', h: 5, run: w => BC.S1.loaderTrigger(w) },
      L: { t: 'loadmach', side: -1, tag: 'loadL' },
      R: { t: 'loadmach', side: 1, tag: 'loadR', cover: true },
      W: { t: 'enemy', k: 'loader', face: -1, tag: 'loader', flag: 'loader_down' },
    },
    doors: { 1: () => null },
    props: [
      { k: 'barrel', x: 3, y: 13 }, { k: 'crates', x: 49, y: 13 },
    ],
  };
})(typeof window !== 'undefined' ? window : globalThis);
