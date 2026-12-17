/* Cycle 2 chapter 4 test arena (B-MKT; music 'market_city'). Open in the browser with ?room=arena_s4_shelter&nosave.
     arena_s4_shelter  B-MKT-B02 성인 네브 (js/sim/boss_neb.js): the yard of his "shelter". Altar and the certificate wall outside the
                       arena; the trigger wakes him (BC.S4.nebTrigger). Arena x 6-46 (40 tiles = 25 m), flat floor; a lane board at
                       each end (the sled comes in from the flashing one), a debt post with a chained debtor 11 tiles either side of
                       the middle (the hostage device). The real room s4_shelter (js/data/rooms/s4.js) uses the same layout. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ROOMS = BC.ROOMS || {};
  BC.S4_SHELTER_MAP = [
    '#................................................#',
    '#................................................#',
    '#................................................#',
    '#................................................#',
    '#................................................#',
    '#................................................#',
    '#................................................#',
    '#................................................#',
    '#................................................#',
    '#................................................#',
    '#................................................#',
    '.................................................#',
    '1................................................#',
    '..aP...l.t.....D..........W..........E.......r...#',
    '##################################################',
    '##################################################',
    '##################################################',
  ];
  BC.S4_SHELTER_LEGEND = {
    a: { t: 'rest', id: 'arena_s4_shelter_rest' },
    t: { t: 'trigger', h: 5, run: w => BC.S4.nebTrigger(w) },
    l: { t: 'nebboard', tag: 'boardL' },
    r: { t: 'nebboard', tag: 'boardR' },
    D: { t: 'debtpost', side: -1, tag: 'postL', who: 'npc_woman' },
    E: { t: 'debtpost', side: 1, tag: 'postR', who: 'npc_oldman' },
    W: { t: 'enemy', k: 'neb', face: -1, tag: 'neb', flag: 'neb_down' },
  };
  BC.ROOMS.arena_s4_shelter = {
    region: 'B-MKT', music: 'market_city', amb: 'crowd_murmur', ambVol: 0.2, area: '시험장 · 네브의 도시', name: '쉼터 마당', floor: 'wood',
    arena: { x0: 6, x1: 46 },
    map: BC.S4_SHELTER_MAP,
    legend: BC.S4_SHELTER_LEGEND,
    doors: { 1: () => null },
    props: [
      { k: 'crate_stack', x: 4, y: 14 }, { k: 'barrel', x: 48, y: 14 },
    ],
  };
})(typeof window !== 'undefined' ? window : globalThis);
