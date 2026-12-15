/* Enemy definitions for chapter 8, the demon king's mirrored palace (E-PAL): the palace household turned
   reflection - wax servants, crest knights, drape spears, core tuners, mirror maids and needle birds.
   Damage is scaled to a chapter-8 knight (level 18-19: ATK ~ 37-40, HP ~ 171-190): the household deals 33-49
   and takes 5-10 ordinary cuts. Grades: every form parries normal; only the greatsword parries heavy (orange);
   unblockable (red) is a dodge. `fb` are the fallback timings (MJ's seconds x 60); the sprite sheets' own
   timing wins (js/data/anim_mobs_c8.js, tools/art/mobs_c8.py).
   Behaviour classes: js/sim/mobs_c8.js (BC.C8Wax, C8Crest, C8Drape, C8Tuner, C8Maid, C8Bird). The core tuner
   wards the others (3 hits, 8 s, gone when he falls) - kill him first. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};

  const on = (m, ...a) => e => e[m](...a);

  Object.assign(BC.ENEMIES, {
    // ================================================================ E-PAL-N01 촛농 시종
    waxservant: {    // turns her back when the knight comes close, then the tilted candelabra (heavy); the ember lob
      name: '촛농 시종', sheet: 'mob_waxservant', cls: 'C8Wax', w: 14, h: 46, hp: 270, atk: 1, defense: 14, post: 70,
      speed: 0.7, walk: 0.5, keep: 40, sight: 190, exp: 57, coin: 35, mat: 'flesh', voice: 'growl', rest: 36,
      shelterR: 36, shelterT: 40, shelterCd: 200, rewickT: 66, emberFlight: 40,
      attacks: [
        // 기울인 촛대: the flames lean back, a wide diagonal sweep of the candelabra (heavy); also after she turned away
        { id: 'tilt', anim: 'tilt', range: [0, 80], ry: 30, dmg: 42, grade: 'heavy', knock: 3.4, lunge: [[-3, 4.4]], fric: 0.32,
          fb: [51, 9, 57] },
        // 꺼지지 않는 심지: the flame pinched off her hat candle, a slow lob onto the knight's spot, 1 m burst (normal)
        { id: 'wick', anim: 'wick', range: [60, 140], ry: 50, dmg: 38, onScreen: true, ownBox: true, box: null, cd: 170, role: 'ranged',
          onStart: (e, a) => e.wickStart(a), onTick: (e, t, a) => e.wickTick(t, a), next: 'rewick', fb: [60, 9, 39] },
      ],
    },
    // ================================================================ E-PAL-N02 문장 판금검사
    crestknight: {   // two level cuts; a knight still swinging afterwards meets the late thrust; parried -> measures again
      name: '문장 판금검사', sheet: 'mob_crestknight', cls: 'C8Crest', w: 14, h: 54, hp: 300, atk: 1, defense: 22, post: 85,
      speed: 1.0, walk: 0.6, keep: 44, sight: 200, exp: 57, coin: 35, mat: 'armor', voice: 'growl', rest: 34, poise: 1,
      parryT: 30, measureT: 60, measureR: 72,
      attacks: [
        // 문장 쌍획: sword on the shoulder by the cape, a 0.2 s stop of the wrist, two level cuts 0.32 s apart (normal)
        { id: 'pair', anim: 'pair', range: [0, 70], ry: 24, dmg: 35, knock: 2.6, lungeEach: [-2, 2.6], next: on('afterPair'),
          fb: [39, 9, 39] },
        // 늦은 서약: the sword upright before the chest a long extra moment, then a long straight lunge (normal)
        { id: 'oath', anim: 'oath', kind: 'thrust', range: [40, 90], ry: 22, dmg: 46, knock: 3.4, lunge: [[-1, 4.4]], fric: 0.3,
          w: 0.35, cd: 120, fb: [81, 9, 60] },
      ],
    },
    // ================================================================ E-PAL-N03 휘장 창수
    drapespear: {    // pennon at the waist = the level thrust; pennon overhead = the leap onto the bright line; rests after two
      name: '휘장 창수', sheet: 'mob_drapespear', cls: 'C8Drape', w: 14, h: 60, hp: 285, atk: 1, defense: 18, post: 80,
      speed: 0.9, walk: 0.55, keep: 86, backoff: true, sight: 210, exp: 57, coin: 35, mat: 'armor', voice: 'growl', rest: 34,
      mass: 1.4, leanT: 72,
      attacks: [
        // 휘장 낮추기: the spear level at the waist, the pennon hanging at his hip, a 4.2 m thrust (normal)
        { id: 'low', anim: 'low', kind: 'thrust', range: [0, 106], ry: 22, dmg: 42, knock: 3.0, lunge: [[-2, 4.4]], fric: 0.3,
          next: on('afterAttack'), fb: [48, 9, 39] },
        // 수여 창대: the pennon overhead, a bright line on the floor, a leap and a stab down onto it (heavy)
        { id: 'leap', anim: 'leap', range: [40, 112], ry: 40, dmg: 49, grade: 'heavy', knock: 3.8, launch: -2.5, ownBox: true,
          box: [18, -44, 46, 46], cd: 150, lockFace: 66, onStart: (e, a) => e.leapStart(a), onTick: (e, t, a) => e.leapTick(t, a),
          next: on('afterAttack'), fb: [66, 9, 66] },
      ],
    },
    // ================================================================ E-PAL-N04 성핵 조율자
    coretuner: {     // a 12-beat cycle: floor bands only on beats 4 and 8; a push at 2 m then quiet till the next downbeat
      name: '성핵 조율자', sheet: 'mob_coretuner', cls: 'C8Tuner', w: 14, h: 46, hp: 225, atk: 1, defense: 10, post: 60,
      speed: 0.75, walk: 0.5, keep: 110, backoff: true, sight: 220, exp: 57, coin: 35, mat: 'flesh', voice: 'growl', rest: 30,
      beat: 40, bandR: 153, bandHalf: 25, wardR: 170, wardHits: 3, wardT: 480,
      attacks: [
        // 넷째 울림: the chest ring lights segment by segment, the rod struck down; the marked band shakes (unblockable).
        // Started only by the beat clock (cond false for the random pick)
        { id: 'ring', anim: 'ring', range: [0, 153], ry: 60, dmg: 43, grade: 'unblockable', ownBox: true, box: null, role: 'ranged',
          cond: () => false, onStart: (e, a) => e.ringStart(a), onTick: (e, t, a) => e.ringTick(t, a), fb: [72, 9, 78] },
        // 조율봉 밀기: the rod level in both hands, one short shove at 2 m (normal); quiet until the next downbeat
        { id: 'push', anim: 'push', range: [0, 54], ry: 24, dmg: 36, knock: 4.4, lunge: [[-1, 3.0]], cond: e => e.pushReady,
          onStart: e => e.pushed(), fb: [42, 9, 39] },
      ],
    },
    // ================================================================ E-PAL-N05 거울면 여종
    mirrormaid: {    // reads the knight's spot, the same mark in the glass and on the floor, the reflected hand strikes it;
                     // the close swat; the echo: the knight's own last cut played back out of the mirror
      name: '거울면 여종', sheet: 'mob_mirrormaid', cls: 'C8Maid', w: 14, h: 44, hp: 250, atk: 1, defense: 12, post: 65,
      speed: 0.8, walk: 0.5, keep: 64, backoff: true, sight: 200, exp: 57, coin: 35, mat: 'flesh', voice: 'growl', rest: 32,
      wipeT: 66, echoMem: 240, echoHold: 30, echoDmg: [36, 44],
      attacks: [
        // 반사 손끝: the reflected arm along the fixed line onto the read spot, once (unblockable)
        { id: 'reach', anim: 'reach', range: [30, 140], ry: 40, dmg: 43, grade: 'unblockable', onScreen: true, ownBox: true, box: null,
          cd: 220, role: 'ranged', onStart: (e, a) => e.reachStart(a), onTick: (e, t, a) => e.reachTick(t, a), next: 'wipe', fb: [66, 9, 66] },
        // 손거울 쳐내기: the mirror swung out from behind her back in a close half circle (normal)
        { id: 'swat', anim: 'swat', range: [0, 56], ry: 24, dmg: 39, knock: 3.2, lunge: [[-2, 4.2]], fric: 0.34, fb: [48, 9, 39] },
      ],
    },
    // ================================================================ E-PAL-N06 수여 바늘새
    needlebird: {    // three notes, a dive along a fixed 40-degree line; after two dives it perches low and stops flapping
      name: '수여 바늘새', sheet: 'mob_needlebird', cls: 'C8Bird', w: 12, h: 16, hp: 150, atk: 1, defense: 8, post: 40,
      speed: 1.5, sight: 230, sightY: 140, exp: 46, coin: 28, mat: 'flesh', voice: 'bird', rest: 40, fly: true, leash: 420,
      flyer: { hover: [69, -58], acc: 0.12, perchAfter: 2, perchT: 54, restT: 54, cry: 'bell_small' },
      attacks: [
        // 세음 낙하: three small notes (the beak tip blinks with each); the line locks on the third, a straight dive (normal)
        { id: 'dive', anim: 'dive', range: [30, 140], ry: 140, dmg: 38, knock: 2.6, dive: { speed: 6.5, len: 118, lockAt: 44, ang: 40 },
          rest: 30, fb: [60, 9, 39] },
        // 횃대 바늘: on its perch the collar rings once, the head drawn back, one stab of the needle (normal)
        { id: 'needle', anim: 'needle', kind: 'thrust', range: [0, 52], ry: 30, dmg: 33, knock: 2.2, perched: true, lunge: [[-1, 3.6]],
          fb: [39, 9, 39] },
      ],
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
