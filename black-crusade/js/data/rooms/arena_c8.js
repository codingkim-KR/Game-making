/* Chapter 8 arenas (E-PAL, the demon king's mirrored palace; music 'mirror'). Open in the browser with
   ?room=arena_c8_road&nosave or ?room=arena_c8_gallery&nosave.
     arena_c8_road     test road for the household (js/data/enemies_c8.js, js/sim/mobs_c8.js): altar; a wax servant
                       alone; a crest knight alone; a drape spear alone; a core tuner alone; a mirror maid alone;
                       then a mixed knot (tuner + crest knight + wax servant) that shows the tuner's ward. The right
                       door leads to the gallery.
     arena_c8_gallery  거울 회랑: two levels of platforms for the needle birds (two birds), a mirror maid on the floor
                       and a wax servant; an altar by the left door. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ROOMS = BC.ROOMS || {};
  const E = (k, extra) => Object.assign({ t: 'enemy', k, face: -1 }, extra || {});

  // a map from rows of {x: char} overrides on an empty hall; floor row is 13 (rows 14-16 solid)
  function hall(w, put, floors) {
    const rows = [];
    for (let y = 0; y < 17; y++) {
      const r = new Array(w).fill('.');
      r[0] = '#'; r[w - 1] = (y >= 14 || y < 10) ? '#' : '.';
      if (y >= 14) r.fill('#');
      rows.push(r);
    }
    for (const [x, y, c] of put) rows[y][x] = c;
    for (const [x0, x1, y, c] of floors || []) for (let x = x0; x <= x1; x++) rows[y][x] = c || '=';
    return rows.map(r => r.join(''));
  }

  const roadW = 132;
  BC.ROOMS.arena_c8_road = {
    region: 'E-PAL', music: 'mirror', amb: 'wind', ambVol: 0.3, area: '시험장 · 거울 궁전', name: '궁중 길', floor: 'stone',
    map: hall(roadW, [
      [3, 13, 'P'], [6, 13, 'a'], [26, 13, 'w'], [46, 13, 'c'], [66, 13, 'd'], [86, 13, 't'], [106, 13, 'm'],
      [118, 13, 'T'], [123, 13, 'C'], [127, 13, 'W'], [roadW - 1, 12, '2'], [roadW - 1, 11, '.'], [roadW - 1, 13, '.'],
    ]),
    legend: {
      a: { t: 'rest', id: 'arena_c8_road_rest' },
      w: E('waxservant'), c: E('crestknight'), d: E('drapespear'), t: E('coretuner'), m: E('mirrormaid'),
      T: E('coretuner'), C: E('crestknight'), W: E('waxservant'),
    },
    doors: { 2: ['arena_c8_gallery', '1'] },
    props: [
      { k: 'fluted_pillar', x: 2, y: 13 }, { k: 'candelabra', x: 12, y: 13 }, { k: 'mirror_column', x: 18, y: 13 },
      { k: 'banner_gold', x: 24, y: 8 }, { k: 'urn', x: 34, y: 13 }, { k: 'mirror_column', x: 40, y: 13 },
      { k: 'arch_drapes', x: 52, y: 13 }, { k: 'candelabra', x: 58, y: 13 }, { k: 'banner_gold', x: 70, y: 8 },
      { k: 'fluted_pillar', x: 76, y: 13 }, { k: 'mirror_column', x: 82, y: 13 }, { k: 'urn', x: 92, y: 13 },
      { k: 'candelabra', x: 98, y: 13 }, { k: 'arch_drapes', x: 112, y: 13 }, { k: 'mirror_column', x: 120, y: 13 },
      { k: 'banner_gold', x: 128, y: 8 }, { k: 'hanging_mirror', x: 60, y: 5, layer: 'far', sf: 0.5 },
      { k: 'hanging_mirror', x: 120, y: 5, layer: 'far', sf: 0.5 },
    ],
  };

  const galW = 80;
  BC.ROOMS.arena_c8_gallery = {
    region: 'E-PAL', music: 'mirror', amb: 'wind', ambVol: 0.3, area: '시험장 · 거울 궁전', name: '거울 회랑', floor: 'stone',
    map: hall(galW, [
      [3, 13, 'P'], [6, 13, 'a'], [0, 12, '1'], [0, 11, '.'], [0, 13, '.'], [0, 10, '.'],
      [34, 13, 'm'], [58, 13, 'w'], [29, 5, 'n'], [53, 5, 'N'],
    ], [[14, 22, 10], [28, 36, 7], [42, 50, 10], [52, 62, 7], [66, 72, 10]]),
    legend: {
      a: { t: 'rest', id: 'arena_c8_gallery_rest' },
      m: E('mirrormaid'), w: E('waxservant'), n: E('needlebird'), N: E('needlebird'),
    },
    doors: { 1: ['arena_c8_road', '2'] },
    props: [
      { k: 'fluted_pillar', x: 2, y: 13 }, { k: 'mirror_column', x: 12, y: 13 }, { k: 'candelabra', x: 26, y: 13 },
      { k: 'mirror_column', x: 40, y: 13 }, { k: 'urn', x: 48, y: 13 }, { k: 'candelabra', x: 64, y: 13 },
      { k: 'mirror_column', x: 74, y: 13 }, { k: 'hanging_mirror', x: 30, y: 4, layer: 'far', sf: 0.5 },
      { k: 'hanging_mirror', x: 60, y: 4, layer: 'far', sf: 0.5 },
    ],
  };
})(typeof window !== 'undefined' ? window : globalThis);
