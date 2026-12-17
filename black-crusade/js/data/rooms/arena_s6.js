/* Cycle 2 chapter 6 test arena (R-GAT; music 'grey_gate'). Open in the browser with ?room=arena_s6_gate&nosave.
     arena_s6_gate  R-GAT-B01 문턱 수비대장 (js/sim/boss_captain.js): the last evacuation gate. Altar and the way in outside the
                    arena; the trigger wakes him (BC.S6.captainTrigger). Arena x 6-60 (54 tiles = 34 m), flat floor; the gate at
                    tile 34 (the chain's anchor: he stays within ~7 m of it), a door pillar at each end (the warning lamps;
                    in phase 2 they slide in 2.5 m). The real room s6_gate (js/data/rooms/s6.js) uses the same layout. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ROOMS = BC.ROOMS || {};
  BC.S6_GATE_MAP = [
    '#................................................................#',
    '#................................................................#',
    '#................................................................#',
    '#................................................................#',
    '#................................................................#',
    '#................................................................#',
    '#................................................................#',
    '#................................................................#',
    '#................................................................#',
    '#................................................................#',
    '#................................................................#',
    '.................................................................#',
    '1................................................................#',
    '..aP..l...t...................W...G........................r.....#',
    '##################################################################',
    '##################################################################',
    '##################################################################',
  ];
  BC.S6_GATE_LEGEND = {
    a: { t: 'rest', id: 'arena_s6_gate_rest' },
    t: { t: 'trigger', h: 5, run: w => BC.S6.captainTrigger(w) },
    G: { t: 'gategate' },
    l: { t: 'gatepillar', tag: 'pillarL', face: 1 },
    r: { t: 'gatepillar', tag: 'pillarR', face: -1 },
    W: { t: 'enemy', k: 'captain', face: -1, tag: 'captain', flag: 'captain_down' },
  };
  BC.ROOMS.arena_s6_gate = {
    region: 'R-GAT', music: 'grey_gate', amb: 'wind', ambVol: 0.3, area: '시험장 · 회색문의 폐허', name: '마지막 피난문', floor: 'stone',
    arena: { x0: 6, x1: 60 },
    map: BC.S6_GATE_MAP,
    legend: BC.S6_GATE_LEGEND,
    doors: { 1: () => null },
    props: [
      { k: 'barrel', x: 4, y: 13 }, { k: 'crates', x: 63, y: 13 },
    ],
  };
})(typeof window !== 'undefined' ? window : globalThis);
