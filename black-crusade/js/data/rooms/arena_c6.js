/* Chapter 6 arenas (E-SALT, 소금바람의 잔세: lime-white salt, broken irrigation, a beached galley). Open in the
   browser with ?room=arena_c6_road&nosave or ?room=arena_c6_rota&nosave. The road's right door leads into the
   galley.
     arena_c6_road  test road for the remnants (js/data/enemies_c6.js, js/sim/mobs_c6.js), music 'salt_wind':
                    altar; a lone salt-jaw rat in a floor crack; a pack of three in cracks round one food pile;
                    a frame porter on open floor; a low gallery (no jumping over him) with an upturned net-man
                    on the tide; the old sluice (platforms, a wheel) with a glass-beak sandpiper on the wing and
                    one on its legs; the salt store - a crossbow remnant on a raised loading step (it only shoots
                    level) that calls out the rats in the cracks below; then a porter, a net-man and a second
                    crossbow together.
     arena_c6_rota  로타의 식기칸 (E-SALT-B02 adapted, js/sim/boss_rota.js), music 'salt_lake' until the fight:
                    the threshold (2 tiles up, altar) is outside the arena; crossing its edge fires the trigger
                    (BC.C6.rotaTrigger: the hook BC.C6.onRotaIntro or story 'c6_rota_intro' first). Arena x 10-51
                    (41 tiles of flat galley floor), three mess tables (x 17, 30, 43), Rota ~15 tiles in facing
                    the entrance, 단추 3 tiles behind her. The far step and the right door are left for the
                    chapter to link. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ROOMS = BC.ROOMS || {};
  const E = (k, extra) => Object.assign({ t: 'enemy', k, face: -1 }, extra || {});
  const TEAL = { c: 0x9cc4bb, a: 0.32, r: 54 };    // the salt lanterns burn pale

  // ================================================================ the remnants' road (test)
  BC.ROOMS.arena_c6_road = {
    region: 'E-SALT', music: 'salt_wind', amb: 'wind', ambVol: 0.55, area: '시험장 · 소금바람의 잔세', name: '염전 길', floor: 'stone',
    map: [
      '#..........................................................................................................................................................#',
      '#..........................................................................................................................................................#',
      '#..........................................................................................................................................................#',
      '#..........................................................................................................................................................#',
      '#..........................................................................................................................................................#',
      '#.....................................................................................=====................................................................#',
      '#..............................................................................................f...........................................................#',
      '#.............................................................#################............................................................................#',
      '#.............................................................#################..............=====.........................................................#',
      '#.............................................................#################............................................................................#',
      '#..........................................................................................................................................................#',
      '#.....................................................................................=====.............................b...................................',
      '#...............................................................................................................#############..............................2',
      '#..P..a..........r............k..k..k.............p....................m.............................g.......r..#############..r........q......n.....c......',
      '############################################################################################################################################################',
      '############################################################################################################################################################',
      '############################################################################################################################################################',
    ],
    legend: {
      a: { t: 'rest', id: 'arena_c6_road_rest' },
      r: E('saltrat', { state: 'lurk' }),
      k: E('saltrat', { state: 'lurk', pile: 40 }),
      p: E('porter'),
      m: E('mourner'),
      f: E('sandpiper'),
      g: E('sandpiper', { legs: true }),
      b: E('saltbow'),
      q: E('porter'),
      n: E('mourner'),
      c: E('saltbow'),
    },
    doors: { 2: ['arena_c6_rota', '1'] },
    props: [
      { k: 'bollard_rope', x: 9, y: 13 }, { k: 'crates', x: 12, y: 13 }, { k: 'salt_post', x: 22, y: 13 }, { k: 'barrel', x: 26, y: 13 },
      { k: 'cage_trap', x: 42, y: 13 }, { k: 'braced_timber', x: 46, y: 13 }, { k: 'tattered_banner', x: 55, y: 9 },
      { k: 'chain_frame', x: 59, y: 13 }, { k: 'hanging_lantern', x: 66, y: 11, light: TEAL }, { k: 'hanging_lantern', x: 75, y: 11, light: TEAL },
      { k: 'water_wheel', x: 92, y: 13 }, { k: 'iron_ring', x: 99, y: 13 }, { k: 'salt_post', x: 104, y: 13 },
      { k: 'salt_arcade', x: 118, y: 11 }, { k: 'crates', x: 114, y: 11 }, { k: 'barrel', x: 123, y: 11 },
      { k: 'gallows_beam', x: 131, y: 13 }, { k: 'chain_swag', x: 140, y: 6 }, { k: 'banner_salt', x: 146, y: 13 }, { k: 'bollard_rope', x: 152, y: 13 },
      { k: 'ruined_arch', x: 36, y: 13, layer: 'far', sf: 0.5 }, { k: 'ruined_arch', x: 128, y: 13, layer: 'far', sf: 0.5 },
      { k: 'barrel', x: 34, y: 16, dy: 2, layer: 'front' }, { k: 'crates', x: 106, y: 16, dy: 6, layer: 'front' },
    ],
  };

  // ================================================================ 로타의 식기칸 — E-SALT-B02 (adapted)
  BC.ROOMS.arena_c6_rota = {
    region: 'E-SALT', music: 'salt_lake', amb: 'wind', ambVol: 0.4, area: '소금바람의 잔세 · 식기칸', name: '로타의 식기칸', floor: 'wood',
    arena: { x0: 10, x1: 51 }, tables: [17, 30, 43],
    map: [
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '#..........................................................#',
      '............................................................',
      '1..........................................................2',
      '...P..a.....................................................',
      '##########.........................................#########',
      '##########t..............R..U......................#########',
      '############################################################',
      '############################################################',
      '############################################################',
    ],
    legend: {
      a: { t: 'rest', id: 'arena_c6_rota_rest' },
      t: { t: 'trigger', h: 6, run: w => BC.C6.rotaTrigger(w) },
      R: E('rota', { tag: 'rota', flag: 'rota_down' }),
      U: E('button', { tag: 'rota_button', flag: 'c6_button_down' }),
    },
    doors: { 1: ['arena_c6_road', '2'] },
    props: [
      { k: 'bollard_rope', x: 1, y: 11 }, { k: 'salt_post', x: 4, y: 11 }, { k: 'crates', x: 8, y: 11 },
      { k: 'braced_timber', x: 12, y: 13 }, { k: 'barrel', x: 14, y: 13 }, { k: 'chain_swag', x: 21, y: 5 }, { k: 'hanging_lantern', x: 24, y: 7, light: TEAL },
      { k: 'tattered_banner', x: 30, y: 6 }, { k: 'hanging_lantern', x: 36, y: 7, light: TEAL }, { k: 'chain_swag', x: 39, y: 5 },
      { k: 'crates', x: 47, y: 13 }, { k: 'braced_timber', x: 49, y: 13, flip: true },
      { k: 'iron_ring', x: 54, y: 11 }, { k: 'bollard_rope', x: 57, y: 11 },
      { k: 'ruined_arch', x: 30, y: 13, layer: 'far', sf: 0.6 },
      { k: 'crates', x: 33, y: 16, dy: 10, layer: 'front' },
    ],
  };
})(typeof window !== 'undefined' ? window : globalThis);
