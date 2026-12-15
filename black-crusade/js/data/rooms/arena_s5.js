/* Cycle 2 chapter 5 arenas (R-MON, the ruined bell monastery; music 'ruins'). Open in the browser with
   ?room=arena_s5_road&nosave or ?room=arena_s5_knots&nosave (set cycle 2 / hero sein for the cycle-2 stats).
     arena_s5_road   one of each (js/data/enemies_s5.js, js/sim/mobs_s5.js): altar; a sparrow; a roper; a shelf-bearer; a burial
                     goat with a pillar to run it into; the archivist reading at his ledger (calm until you come close or strike).
                     The right door leads to the knots.
     arena_s5_knots  the combinations: a shelf-bearer under two sparrows (pages to jump into a stoop); a roper with the goat
                     (the pull drags you onto the run; a pillar for the horns); the archivist with a shelf-bearer; a last
                     knot of roper, sparrow and shelf-bearer. Altars between the knots.
   The bell-keeper's own room is js/data/rooms/s5_bell.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ROOMS = BC.ROOMS || {};
  const E = (k, extra) => Object.assign({ t: 'enemy', k, face: -1 }, extra || {});
  const P = (k, x, y, o) => Object.assign({ k, x, y }, o || {});

  // a hall from rows of {x: char} overrides; floor row 13 (rows 14-16 solid); `cols` = solid pillars [x, top row]
  function hall(w, put, floors, cols) {
    const rows = [];
    for (let y = 0; y < 17; y++) {
      const r = new Array(w).fill('.');
      r[0] = (y >= 14 || y < 10) ? '#' : '.'; r[w - 1] = (y >= 14 || y < 10) ? '#' : '.';
      if (y >= 14 || y === 0) r.fill('#');
      rows.push(r);
    }
    for (const [x, top] of cols || []) for (let y = top; y <= 13; y++) { rows[y][x] = '%'; rows[y][x + 1] = '%'; }
    for (const [x0, x1, y, c] of floors || []) for (let x = x0; x <= x1; x++) rows[y][x] = c || '=';
    for (const [x, y, c] of put) rows[y][x] = c;
    return rows.map(r => r.join(''));
  }
  const MON = { region: 'R-MON', music: 'ruins', amb: 'wind', ambVol: 0.3, floor: 'stone' };

  const roadW = 136;
  BC.ROOMS.arena_s5_road = Object.assign({}, MON, {
    area: '시험장 · 버려진 종 수도원', name: '무너진 회랑',
    map: hall(roadW, [
      [3, 13, 'P'], [6, 13, 'a'], [0, 12, '#'], [0, 13, '#'], [0, 11, '#'], [0, 10, '#'],
      [26, 8, 's'], [46, 13, 'r'], [66, 13, 'b'], [88, 13, 'g'], [116, 13, 'A'], [119, 13, 'd'],
      [roadW - 1, 12, '2'],
    ], [], [[101, 10]]),
    legend: {
      a: { t: 'rest', id: 'arena_s5_road_rest' },
      s: E('rm_sparrow'), r: E('rm_roper'), b: E('rm_shelf'), g: E('rm_goat'),
      A: E('rm_archivist', { calm: true }), d: { t: 'deco', sheet: 'fx_s5', anim: 'records', depth: 5 },
    },
    doors: { 1: () => null, 2: ['arena_s5_knots', '1'] },
    props: [
      P('gothic_arches', 14, 12, { layer: 'far', sf: 0.7 }), P('vine_pillar', 20, 13), P('torn_banner', 32, 7), P('bells_beam', 40, 4, { dy: 20 }),
      P('split_bell', 56, 13), P('rope_garland', 62, 3, { dy: 30 }), P('broken_cart', 78, 13), P('lantern', 84, 8, { dy: 20 }),
      P('wheel', 95, 13), P('vine_pillar', 108, 13), P('bench_crate', 113, 13), P('prayer_relief', 122, 9, { layer: 'far', sf: 0.6 }),
      P('hanging_basket', 126, 3, { dy: 40 }), P('rubble_steps', 131, 13),
    ],
  });

  const knotW = 184;
  BC.ROOMS.arena_s5_knots = Object.assign({}, MON, {
    area: '시험장 · 버려진 종 수도원', name: '종 무덤 마당',
    map: hall(knotW, [
      [0, 12, '1'], [3, 13, 'P'], [6, 13, 'a'],
      // knot 1: a shelf-bearer under two sparrows
      [30, 13, 'b'], [26, 8, 's'], [36, 7, 's'],
      // knot 2: roper and goat (pillar at 84)
      [60, 13, 'c'], [70, 13, 'r'], [76, 13, 'g'],
      // knot 3: the archivist and a shelf-bearer
      [100, 13, 'e'], [112, 13, 'A'], [118, 13, 'b'],
      // knot 4: roper, sparrow, shelf-bearer
      [140, 13, 'f'], [154, 13, 'r'], [160, 8, 's'], [164, 13, 'b'],
      [knotW - 1, 10, '#'], [knotW - 1, 11, '#'], [knotW - 1, 12, '#'], [knotW - 1, 13, '#'],
    ], [], [[84, 10]]),
    legend: {
      a: { t: 'rest', id: 'arena_s5_knots_rest' }, c: { t: 'rest', id: 'arena_s5_knots_rest2' },
      e: { t: 'rest', id: 'arena_s5_knots_rest3' }, f: { t: 'rest', id: 'arena_s5_knots_rest4' },
      s: E('rm_sparrow'), r: E('rm_roper'), b: E('rm_shelf'), g: E('rm_goat'), A: E('rm_archivist'),
    },
    doors: { 1: ['arena_s5_road', '2'] },
    props: [
      P('vine_pillar', 12, 13), P('split_great_bell', 46, 13, { layer: 'far', sf: 0.8 }), P('bells_beam', 30, 4, { dy: 20 }), P('torn_banner', 66, 7),
      P('windlass', 92, 13), P('lantern', 104, 8, { dy: 20 }), P('rope_garland', 120, 3, { dy: 30 }), P('gothic_arches', 132, 12, { layer: 'far', sf: 0.7 }),
      P('fused_ropes', 150, 6, { dy: 8 }), P('split_bell', 170, 13), P('iron_rings', 176, 4, { dy: 10 }),
    ],
  });
})(typeof window !== 'undefined' ? window : globalThis);
