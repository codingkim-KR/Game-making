/* Enemy definitions for chapter 4: the bell monastery on the cliff (K-MON, remnant intruders and beasts)
   and the first threshold, the mirror border (B-VER, border creatures and confiscation guards).
   Numbers follow MJ's design data (monsters.json): windup / active / recovery seconds ×60 are the fallback
   timings `fb` (the sprite sheet's own frame timing wins once the art exists), damage is MJ's damage
   scaled to a chapter-4 knight (ATK ≈ 30, HP ≈ 150); hp is ~4/5 of MJ's for the people and beasts and
   small for the tiny ones (they die in 3-4 cuts), exp / coins are MJ's.
   Grades: parry by every form = normal, not by the rapier = heavy, by none = unblockable.
   Behaviour classes live in js/sim/mobs_c4.js (BC.C4Graverobber, C4Lantern, C4Ram, C4Flyer, C4Scratch,
   C4Spear); `cls` is resolved at spawn time. Attacks never start with the attacker outside the camera
   (BC.C4.inView, MJ's 1 m inner margin). Each `box` equals the sheet's art box padded the way BC.mobTiming
   pads it, so the fallback and the drawn attack agree (rush keeps its own box: ownBox). */
'use strict';
(function (root) {
  const BC = root.BC;

  const spearNext = e => (e.rng() < 0.4 ? 'backstep' : 'chase');
  // the lantern burst at the moment the shield is shoved out (light only, the push box does the damage)
  const pushFlash = (e, t, a) => { if (t === a.acts[0][0]) e.burst(1, 28, 30); };
  const ramCry = (e, t, a) => { if (t === a.acts[0][0]) e.snd('beast_charge', { vol: 0.8 }); };
  const echoTick = (e, t, a) => e.echoTick(t, a);

  Object.assign(BC.ENEMIES, {
    // ================================================================ K-MON 도종 수도원 (remnants and beasts)
    graverobber: {   // K-MON-N01 묘표 도굴꾼: the marker rack on his back soaks hits from behind; two quick hits and he drops it
      name: '묘표 도굴꾼', sheet: 'mob_graverobber', cls: 'C4Graverobber', w: 16, h: 42, hp: 200, atk: 1, defense: 14, defBare: 4, post: 60,
      speed: 1.3, walk: 0.7, keep: 46, sight: 190, exp: 32, coin: 17, mat: 'flesh', voice: 'growl', anims: {}, rest: 32,
      backV: 2.4, fetchAfter: 240,
      attacks: [
        // 묘표 곡괭이: a high arc that ends with the pick in the ground (normal)
        { id: 'pick', anim: 'pick', range: [0, 64], dmg: 30, box: [5, -50, 29, 56], lunge: [[0, 2.4]], fb: [51, 11, 42] },
        // 빈 명패 던지기: an empty name plaque thrown flat (normal; 6 m at most)
        { id: 'throw', anim: 'throw', range: [72, 150], dmg: 26, role: 'ranged', cd: 150, fb: [60, 11, 42],
          proj: { kind: 'debris', speed: 4.5, dmg: 26, life: 34, ox: 10, oy: -34, sheet: 'fx_c4', anim: 'plaque' } },
      ],
    },
    lanternman: {    // K-MON-N03 등롱 차광꾼: the lit shutter lantern is a shield; shuttered he is a silhouette that thrusts, then relights unguarded
      name: '등롱 차광꾼', sheet: 'mob_lanternman', cls: 'C4Lantern', w: 16, h: 46, hp: 220, atk: 1, defense: 14, post: 70,
      speed: 0.8, walk: 0.55, keep: 50, turnDelay: 30, sight: 180, exp: 32, coin: 17, mat: 'armor', voice: 'growl', anims: {}, rest: 36,
      guard: { counter: 2 }, darkMax: 330, shadeCd: 320,
      attacks: [
        // 등롱 밀기: the lit lantern shoved out with a flash (heavy: the rapier cannot turn it)
        { id: 'push', anim: 'push', range: [0, 62], dmg: 28, grade: 'heavy', knock: 3.2, box: [6, -44, 34, 40], lunge: [[0, 2.6]], counter: true,
          cond: e => !e.dark, onTick: pushFlash, fb: [54, 11, 66] },
        // 차광 뒤 찌르기: out of the dark, a long thrust; only the white rim of the spear shows the windup (normal)
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [34, 92], dmg: 32, box: [16, -37, 44, 16], lunge: [[0, 3.6]],
          cond: e => e.dark, next: 'relight', fb: [54, 11, 42] },
      ],
    },
    cliffram: {      // K-MON-N04 절벽 뿔양: stamps first, charges from no further than 5 m; a wall stuns it 1.4 s with the flank open
      name: '절벽 뿔양', sheet: 'mob_cliffram', cls: 'C4Ram', w: 36, h: 40, hp: 240, atk: 1, defense: 12, post: 80, poise: 1, mass: 2,
      speed: 1.4, walk: 0.7, keep: 84, backoff: true, sight: 200, exp: 32, coin: 17, mat: 'flesh', anims: { run: 'run' }, rest: 40, stunT: 84, leapCrouch: 18,
      attacks: [
        // 뿔 돌진: head down, a straight charge (heavy); hitting a wall or post ends it in a daze
        { id: 'charge', anim: 'charge', range: [0, 128], dmg: 34, grade: 'heavy', knock: 3.6, box: [20, -63, 26, 45], lunge: [[0, 6.8]], fric: 0.16,
          activeWhileFast: 2.4, track: 0.6, trackTo: 70, trackStop: 20, onTick: ramCry, fb: [72, 11, 84] },
        // 뒷발 차기: both hind hooves at a knight behind it (heavy)
        { id: 'kick', anim: 'kick', range: [0, 44], dmg: 28, grade: 'heavy', knock: 3.0, behind: true, box: [-38, -45, 33, 28], fb: [54, 11, 66], cd: 60 },
      ],
    },
    bellswift: {     // K-MON-N05 종루 은날개: hovers, dives; after two flights it must rest on a low wall (or low in the air); a bell folds it
      name: '종루 은날개', sheet: 'mob_bellswift', cls: 'C4Flyer', fly: true, w: 14, h: 14, hurt: [-10, -18, 20, 22], hp: 64, atk: 1, defense: 6, post: 28, mass: 0.6,
      speed: 1.5, sight: 200, sightY: 140, leash: 360, exp: 20, coin: 10, mat: 'flesh', anims: { broken: 'stagger' }, rest: 30, corpse: 90,
      echoSpeed: 8, echoRange: 115,
      flyer: { hover: [62, -100], acc: 0.1, perchAfter: 2, perchT: 110, bellFold: true, foldT: 150, restY: 28 },
      attacks: [
        // 은날개 가르기: wings folded, a dive along a line that locks 16 ticks before it launches (normal)
        { id: 'slice', anim: 'dive', range: [30, 140], ry: 200, dmg: 26, box: [-10, -16, 24, 18], role: 'air', fb: [54, 11, 42],
          dive: { speed: 8.5, len: 150, lock: 16 } },
        // 종음 되돌림: from the perch, the bell's own ring thrown back along a fixed line (unblockable: dodge)
        { id: 'echo', anim: 'echo', range: [0, 120], ry: 200, dmg: 26, grade: 'unblockable', role: 'air', perched: true, cd: 60, onTick: echoTick, fb: [78, 11, 72] },
      ],
    },

    // ================================================================ B-VER 첫 경계 · 거울 경계 (border creatures and guards)
    mirrorscratch: { // B-VER-N01 경면 긁개: waits in a visible mirror crack, raises its shell for 1.2 s, rushes; a missed rush sends it to a wall
      name: '경면 긁개', sheet: 'mob_mirrorscratch', cls: 'C4Scratch', w: 22, h: 14, hurt: [-13, -28, 26, 28], hp: 70, atk: 1, defense: 8, post: 30, mass: 0.7,
      speed: 2.0, walk: 1.0, keep: 70, sight: 200, exp: 22, coin: 13, mat: 'armor', anims: { run: 'run' }, rest: 30,
      startState: 'lurk', startAnim: 'lurk', ambushR: 128, signalT: 72, fleeV: 2.4,
      attacks: [
        // 긁힘 돌진: hooks scrape the floor three times, then a low straight rush (normal)
        { id: 'rush', anim: 'rush', range: [36, 104], dmg: 26, box: [-4, -16, 30, 16], ownBox: true, lunge: [[0, 6.2]], fric: 0.22, activeWhileFast: 2.6, fb: [42, 9, 39] },
        // 등각 젖힘: the shell flips up in a low fan (heavy); the pale belly stays open 0.9 s after
        { id: 'flip', anim: 'flip', range: [0, 44], dmg: 30, grade: 'heavy', knock: 3.0, box: [-2, -26, 44, 26], fb: [54, 9, 54], cd: 50 },
      ],
    },
    verspear: {      // B-VER-N02 반출봉 창수: lowers the forked staff within 3 m; under a knight on a high platform he holds the up-thrust
      name: '반출봉 창수', sheet: 'mob_verspear', cls: 'C4Spear', w: 14, h: 46, hp: 200, atk: 1, defense: 14, post: 65,
      speed: 1.3, walk: 0.6, keep: 62, backoff: true, turnDelay: 36, backV: 2.0, lowR: 77, sight: 190, exp: 37, coin: 23, mat: 'flesh', voice: 'growl', anims: {}, rest: 34,
      attacks: [
        // 검역 찌르기: the measuring fork driven straight out (normal); the grip stays in front of him after
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [36, 88], dmg: 30, box: [34, -38, 46, 17], lunge: [[0, 2.4]], fb: [39, 9, 39], next: spearNext },
        // 들어올린 짐: the staff heaved up and over (heavy), aimed at a knight close in or in the air
        { id: 'lift', anim: 'lift', range: [0, 70], ry: 70, dmg: 34, grade: 'heavy', knock: 3.0, box: [2, -105, 66, 90], fb: [57, 9, 60], cd: 90,
          w: e => (!e.p.b.ground || Math.abs(e.dx()) < 40 ? 3 : 1) },
        // up-thrust from the held 'aimup' stance under a platform (started by C4Spear.s_brace only)
        { id: 'upthrust', anim: 'upthrust', kind: 'thrust', range: [0, 0], dmg: 30, box: [-2, -113, 15, 94], fb: [30, 9, 39], cond: () => false, rest: 24 },
      ],
    },
    stitchbat: {     // B-VER-N04 봉합 박쥐: hangs 1 s over the last noise, dives; a missed dive brings it down to 1.4 m to rest
      name: '봉합 박쥐', sheet: 'mob_stitchbat', cls: 'C4Flyer', fly: true, w: 16, h: 14, hurt: [-10, -18, 20, 22], hp: 72, atk: 1, defense: 6, post: 30, mass: 0.6,
      speed: 1.3, sight: 210, sightY: 150, leash: 360, exp: 22, coin: 13, mat: 'flesh', anims: { broken: 'stagger' }, rest: 30, corpse: 90,
      flyer: { hover: [56, -104], acc: 0.09, listen: 60, listenX: 36, listenY: 108, restOnMiss: true, restT: 70, restY: 28, cry: 'swing_rapier' },
      attacks: [
        // 접힌 급강하: the mirror wing folds, a dive along a locked line (normal)
        { id: 'dive', anim: 'dive', range: [0, 150], ry: 200, dmg: 27, box: [-10, -16, 24, 18], role: 'air', fb: [51, 9, 39],
          dive: { speed: 8, len: 150, lock: 16 } },
        // 막날개 튕김: resting low, the torn membrane flicked out (normal)
        { id: 'flick', anim: 'flick', range: [0, 42], ry: 60, dmg: 24, box: [0, -14, 34, 22], role: 'air', low: true, fb: [42, 9, 51] },
      ],
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
