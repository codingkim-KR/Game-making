/* Cycle 2 · 5장, the ruined bell monastery (R-MON): 무음 종실, the bell-keeper's hall (optional boss R-MON-B01, js/sim/boss_bellkeeper.js).
     door '1' (left)  entry, from s5_monastery (that room's door links here: ['s5_bell', '1'])
     door '2' (right) onward, open once s5_bell_done is set; its target is BC.S5.bellExit (['room', 'door'], set by the chapter)
   Before the fight line: a rest altar and the three hidden wall plates of the avoid path (bk_wallplate):
     1 high up behind the hanging fused ropes (platform climb from the plinth), 2 inside the broken bell plinth (break its left
     face), 3 low behind the split great bell by the door. Read all three before crossing the line and the keeper never wakes:
     s5_bell_avoided + s5_bell_done + s5_bell_records. Cross the line first and he wakes: arena x 18-70 (tiles) locks;
     the three lure plates (bk_plate) are in the floor at x 22 / 44 / 66; phase 2 drops two shell steps at x 29 and 55.
   Music: 'ruins' in the hall, 'boss_beast' for the fight. Flags: s5_bell_seen (fight line), bellkeeper_down, s5_bell_done,
   s5_bell_plate1..3, s5_bell_avoided, s5_bell_records. Story ids (optional, the chapter's): s5_bell_intro, s5_bell_after,
   s5_bell_avoid, s5_bell_plate1..3. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ROOMS = BC.ROOMS || {};
  const P = (k, x, y, o) => Object.assign({ k, x, y }, o || {});

  const W = 84;
  const rows = [];
  for (let y = 0; y < 17; y++) {
    const r = new Array(W).fill('.');
    if (y === 0 || y >= 14) r.fill('#');
    r[0] = (y >= 10 && y <= 13) ? '.' : '#';
    r[W - 1] = (y >= 10 && y <= 13) ? '.' : '#';
    rows.push(r);
  }
  const put = (x, y, c) => { rows[y][x] = c; };
  const fill = (x0, x1, y0, y1, c) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) rows[y][x] = c; };
  put(0, 12, '1'); put(W - 1, 12, '2');
  // the broken bell plinth (plate 2 inside, its left face breakable) and the climb to plate 1
  fill(12, 16, 10, 13, '%'); fill(13, 15, 11, 13, '.'); fill(12, 12, 11, 13, 'B');
  fill(7, 10, 6, 6, '=');
  put(3, 13, 'P'); put(9, 13, 'a');
  put(4, 13, 'k'); put(15, 13, 'j'); put(8, 5, 'h');
  put(20, 13, 't');
  put(22, 13, 'p'); put(44, 13, 'q'); put(66, 13, 'r');
  put(52, 13, 'K');
  const map = rows.map(r => r.join(''));

  BC.ROOMS.s5_bell = {
    region: 'R-MON', music: 'ruins', amb: 'wind', ambVol: 0.35, area: '버려진 종 수도원 · 종실', name: '무음 종실', floor: 'stone',
    arena: { x0: 18, x1: 70 },
    bellSteps: [29, 55],
    map,
    legend: {
      a: { t: 'rest', id: 's5_bell_rest' },
      t: { t: 'trigger', h: 8, run: w => BC.S5.bellTrigger(w) },
      h: { t: 'bk_wallplate', n: 1 }, j: { t: 'bk_wallplate', n: 2 }, k: { t: 'bk_wallplate', n: 3 },
      p: { t: 'bk_plate', idx: 0, tag: 'bk_plate0' }, q: { t: 'bk_plate', idx: 1, tag: 'bk_plate1' }, r: { t: 'bk_plate', idx: 2, tag: 'bk_plate2' },
      K: { t: 'enemy', k: 'bellkeeper', face: -1, tag: 'bellkeeper', flag: 'bellkeeper_down' },
    },
    doors: { 1: () => null, 2: g => (g.flags.s5_bell_done && BC.S5 && BC.S5.bellExit) || null },
    props: [
      P('prayer_relief', 40, 9, { layer: 'far', sf: 0.6 }), P('gothic_arches', 26, 12, { layer: 'far', sf: 0.7 }), P('gothic_arches', 62, 12, { layer: 'far', sf: 0.7 }),
      P('vine_pillar', 18, 13), P('vine_pillar', 70, 13), P('bells_beam', 33, 4, { dy: 20 }), P('bells_beam', 55, 4, { dy: 20 }),
      P('torn_banner', 26, 7), P('torn_banner', 62, 7), P('iron_rings', 44, 4, { dy: 10 }), P('rope_garland', 37, 3, { dy: 30 }), P('rope_garland', 51, 3, { dy: 30 }),
      P('split_bell', 74, 13), P('rubble_steps', 79, 13), P('windlass', 6, 9, { layer: 'far', sf: 0.8 }), P('lantern', 11, 8, { dy: 20 }), P('lantern', 77, 8, { dy: 20 }),
      P('broken_cart', 30, 13, { layer: 'far', sf: 0.85 }), P('hanging_basket', 47, 3, { dy: 40 }),
      // the two that hide plates 1 and 3
      P('fused_ropes', 8, 6, { layer: 'front', dy: 8 }), P('split_great_bell', 4, 13, { layer: 'front' }),
    ],
  };
})(typeof window !== 'undefined' ? window : globalThis);
