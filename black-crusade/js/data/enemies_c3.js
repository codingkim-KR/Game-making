/* Enemy definitions for chapter 3: 홍로성 (K-FOR, the Red Furnace Keep) and 흑맥광산 (K-MIN).
   Numbers follow MJ's design data (monsters.json / bosses.json): windup / active / recovery seconds ×60 are the
   fallback timings `fb` (the sprite sheet's frame timing wins), damage is MJ's damage (def.atk = 1), hp /
   coins are scaled to the chapter-3 hero; exp is tuned so the chapter's rooms (js/data/rooms/c3.js: 13 of these,
   4 invader remnants and Hagen) take a level-9 arrival to about level 11.
   Grades: normal = white (every form parries), heavy = orange (only 대검 parries), unblockable = red (roll).
   Behaviour: js/sim/mobs_c3.js (normals), js/sim/boss_hagen.js (Hagen). */
'use strict';
(function (root) {
  const BC = root.BC;

  Object.assign(BC.ENEMIES, {
    // ================================================================ K-FOR, the Red Furnace Keep
    enforcer: {     // K-FOR-N01 임금문 집행검: cuts; after his first parried cut he steps back and warns again
      name: '임금문 집행검', sheet: 'mob_enforcer', cls: 'C3Enforcer', w: 14, h: 46, hp: 165, atk: 1, defense: 12, post: 45,
      speed: 1.4, walk: 0.75, keep: 40, sight: 170, exp: 22, coin: 14, mat: 'armor', anims: {}, rest: 30, backV: 2.8,
      attacks: [
        { id: 'slash', anim: 'slash', range: [0, 56], dmg: 25, lunge: [[0, 3.0]], fb: [36, 11, 42], w: 1.4 },
        { id: 'kick', anim: 'kick', range: [0, 40], dmg: 19, grade: 'unblockable', knock: 3.2, lunge: [[0, 2.6]], fb: [48, 11, 54], cd: 150, w: 0.7 },
      ],
    },
    slagshield: {   // K-FOR-N02 슬래그 방패꾼: hot shield (front x0.7 / x0.4, slow turn); two hammer blows -> cools it
      name: '슬래그 방패꾼', sheet: 'mob_slagshield', cls: 'C3Slagshield', w: 20, h: 60, hp: 205, atk: 1, defense: 14, post: 70, poise: 1, mass: 1.6,
      speed: 0.85, walk: 0.45, keep: 36, turnDelay: 30, sight: 160, exp: 24, coin: 14, mat: 'armor', anims: {}, rest: 40,
      breakT: 120, coolT: 100,
      attacks: [
        { id: 'bash', anim: 'bash', range: [0, 52], dmg: 30, grade: 'heavy', knock: 3.8, lunge: [[0, 3.0]], fb: [60, 11, 72], heat: 0.2 },
        { id: 'hammer', anim: 'hammer', range: [0, 44], dmg: 28, grade: 'heavy', knock: 3.0, lungeEach: [0, 1.2], fbHits: [[63, 69], [93, 99]], fbTotal: 183,
          heat: 0.3, next: 'cool', w: 1.2 },
      ],
    },
    chainhauler: {  // K-FOR-N03 사슬 운탄꾼: chest-high hook pulls 1 m; a missed hook sticks -> two steps -> low haul (jump)
      name: '사슬 운탄꾼', sheet: 'mob_chainhauler', cls: 'C3Chainhauler', w: 14, h: 50, hp: 175, atk: 1, defense: 10, post: 50,
      speed: 1.0, walk: 0.6, keep: 96, backoff: true, sight: 210, exp: 22, coin: 14, mat: 'flesh', anims: {}, rest: 34,
      attacks: [
        { id: 'hook', anim: 'hook', kind: 'thrust', range: [0, 150], ry: 30, dmg: 24, knock: 1.2, fb: [54, 11, 42], rest: 20, next: e => e.hooked ? 'reel' : 'chase' },
        { id: 'haul', anim: 'haul', range: [0, 0], ry: 60, dmg: 26, grade: 'heavy', knock: 3.2, launch: -3, fb: [66, 11, 78], cond: () => false, rest: 30 },
      ],
    },
    ventbow: {      // K-FOR-N04 배기 석궁수: aims only with no steam column between and on screen; full reload (blind)
      name: '배기 석궁수', sheet: 'mob_ventbow', cls: 'C3Ventbow', w: 14, h: 46, hp: 145, atk: 1, defense: 8, post: 35,
      speed: 0.9, walk: 0.6, keep: 150, backoff: true, leash: 140, sight: 240, sightY: 150, exp: 20, coin: 14, mat: 'flesh', role: 'ranged',
      anims: {}, rest: 20, reloadT: 84,
      attacks: [
        { id: 'shot', anim: 'aim', range: [48, 190], ry: 150, onScreen: true, dmg: 28, fb: [69, 11, 42], cond: e => !e.steamBetween(),
          proj: { kind: 'bolt', speed: 6, aim: true, dmg: 28, life: 120 }, next: 'reload' },
        { id: 'ram', anim: 'ram', range: [0, 40], dmg: 20, grade: 'heavy', knock: 3.4, lunge: [[0, 2.4]], fb: [48, 11, 60], cd: 200, role: 'melee' },
      ],
    },
    ashwing: {      // K-FOR-N06 굴뚝 재날개 (flying): chest-high swoop on a locked line, ash column under itself
      name: '굴뚝 재날개', sheet: 'mob_ashwing', cls: 'C3Flyer', w: 18, h: 22, hp: 125, atk: 1, defense: 4, post: 32, mass: 0.6, fly: true,
      speed: 1.4, sight: 210, sightY: 150, exp: 20, coin: 14, mat: 'flesh', anims: {}, rest: 46, grace: 60,
      hurt: [-13, -28, 24, 26], hoverX: 66, hoverY: 24, restT: 50, downT: 90,
      attacks: [
        { id: 'swoop', anim: 'swoop', range: [30, 150], ry: 90, dmg: 25, ownBox: true, box: [-12, -24, 30, 26], activeWhileFast: 2.0, turn: false,
          fb: [60, 11, 32], onTick: (e, t, a) => e.swoopTick(t, a), next: 'rest', w: 1.4 },
        { id: 'ash', anim: 'ash', range: [0, 120], ry: 120, dmg: 18, grade: 'unblockable', knock: 1.6, ownBox: true, box: [-9, -4, 18, 54], turn: false,
          fb: [78, 11, 72], cd: 260, onTick: (e, t, a) => e.ashTick(t, a) },
      ],
    },

    // ================================================================ K-MIN, the Blackvein Mine
    ironboar: {     // K-MIN-N03 철분 굴돼지: snout charge, stuck 1.4 s after it (flank open); burrow -> marked eruption
      name: '철분 굴돼지', sheet: 'mob_ironboar', cls: 'C3Boar', w: 48, h: 40, hp: 220, atk: 1, defense: 16, post: 60, poise: 1, mass: 2.2,
      speed: 1.1, walk: 0.8, keep: 84, backoff: true, turnDelay: 36, sight: 200, exp: 24, coin: 14, mat: 'armor', voice: 'growl', anims: {}, rest: 40,
      digV: 1.7, travelT: 80,
      attacks: [
        { id: 'charge', anim: 'charge', range: [40, 140], dmg: 30, grade: 'heavy', knock: 4, ownBox: true, box: [4, -36, 42, 36],
          lunge: [[0, 5.6]], fric: 0.16, activeWhileFast: 2.2, track: 0.7, trackTo: 60, trackStop: 16, fb: [66, 11, 84], w: 1.3 },
        { id: 'burrow', range: [0, 170], cd: 360, w: e => Math.abs(e.dx()) < 40 ? 3 : 0.8 },
        { id: 'erupt', anim: 'erupt', range: [0, 0], cond: () => false, dmg: 31, grade: 'unblockable', knock: 3, launch: -4.5, turn: false,
          fb: [78, 11, 90], onTick: (e, t, a) => e.eruptTick(t, a) },
      ],
    },

    // ================================================================ boss
    hagen: {        // K-FOR-B01 하겐 — 홍로성 권양주 (see BC.Hagen in js/sim/boss_hagen.js)
      name: '하겐 · 홍로성 권양주', short: '하겐', sheet: 'boss_hagen', cls: 'Hagen', w: 36, h: 80, hp: 2400, atk: 1, defense: 12, post: 220, poise: 2, mass: 6,
      speed: 0.7, walk: 0.67, sight: 900, sightY: 300, boss: true, big: true, exp: 200, coin: 210, mat: 'armor', corpse: 1e9, grace: 20, rest: 40,
      deathAnim: 'defeat', breakT: 78, parryStagger: true, parryT: 36, anims: {},
      dmgSteam: 36, stripT: 540, stripDef: -32, zoneFrac: 0.42, lockT: 26, comboStop: 30,
      attacks: [
        // A01 권양 망치: the hammer stands up on the stretched back frame, then a wide vertical blow
        { id: 'hammer', anim: 'hammer', range: [0, 64], dmg: 42, grade: 'heavy', knock: 4.4, ownBox: true, box: [4, -72, 62, 72], lunge: [[0, 1.2]],
          fb: [72, 11, 84], onTick: (e, t, a) => e.hammerTick(t, a) },
        // A02 집게 견인: three clicks, the line is fixed a second before; a caught knight is dragged to the hammer
        { id: 'clamp', anim: 'clamp', kind: 'thrust', range: [0, 150], ry: 50, dmg: 38, grade: 'heavy', knock: 1.5, lockFace: 60,
          fb: [60, 11, 78], onTick: (e, t, a) => e.clampTick(t, a) },
        // A03 냉각수 차단 (phase 2): one side of the floor erupts; its valve can be vented first
        { id: 'cutoff', anim: 'cutoff', phase: 2, range: [0, 9999], ry: 300, ownBox: true, box: null, turn: false, fb: [102, 11, 84], cd: 240,
          onStart: (e, a) => e.cutoffStart(a), onTick: (e, t, a) => e.cutoffTick(t, a) },
        // A04 권양 상승 타격 (phase 2): leap onto the spot fixed (and shadowed) when it starts
        { id: 'leap', anim: 'leap', phase: 2, range: [0, 9999], ry: 300, dmg: 46, grade: 'unblockable', knock: 4.5, launch: -4, turn: false, fb: [75, 11, 96], cd: 300,
          onStart: (e, a) => e.leapStart(a), onTick: (e, t, a) => e.leapTick(t, a) },
        // A05 양팔 교대 난타 (phase 3): hammer, clamp, hammer; the broken frame stops dead after it
        { id: 'combo', anim: 'combo', phase: 3, range: [0, 70], dmg: 40, grade: 'heavy', knock: 3.2, ownBox: true,
          boxes: [[6, -56, 52, 48], [8, -66, 44, 70], [4, -70, 50, 52]], lungeEach: [0, 2.0], fbHits: [[60, 68], [80, 88], [100, 108]], fbTotal: 222,
          onTick: (e, t, a) => e.comboTick(t, a) },
        // A06 골격 파열 밀기 (phase 3): slow frontal burst, long; pass under the frame or back off to the end
        { id: 'burst', anim: 'burst', phase: 3, range: [0, 170], ry: 60, dmg: 50, grade: 'unblockable', knock: 6, launch: -3.5, fb: [90, 11, 108], cd: 360,
          onTick: (e, t, a) => e.burstTick(t, a) },
      ],
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
