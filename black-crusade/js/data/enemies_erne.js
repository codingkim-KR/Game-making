/* The demon king (마왕): enemy def for cycle 2's first meeting at the boundary (B-VER-B01, cycle-2 variant).
   Behaviour: js/sim/boss_erne.js (BC.ErneEncounter, started by BC.ERNE.encounter). Cycle 2 only, so hp2 /
   atk2 are set: hp is unused (the bar shows the time left), atk2 = 1 (absolute damage). Grades follow MJ's
   parry columns: oath normal (every form), step heavy (the great sword), break / execute unblockable.
   The sheet is chosen by the cycle-1 record (boss_erne_long | _great | _rapier). Damage tuned for Sein L6
   (135 HP) with tools/test/bossbot.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};

  Object.assign(BC.ENEMIES, {
    erne_encounter: {
      name: '마왕', short: '마왕', sheet: 'boss_erne_long', cls: 'ErneEncounter', w: 16, h: 60,
      hp: 2700, hp2: 2700, atk: 1, atk2: 1, defense: 10, post: 360, poise: 2, mass: 4, speed: 0.95, walk: 0.6,
      sight: 900, sightY: 300, boss: true, exp: 0, coin: 0, mat: 'armor', corpse: 1e9, grace: 72, rest: 34, rest3: 20, breakT: 84,
      parryStagger: true, parryT: 34, parryPost: 0.8, dmgWave: 36, surviveT: 45 * 60, anims: { broken: 'stagger' },
      attacks: [
        // A01 낯익은 서약베기: the cycle-1 hero's own cut in his form, one long arc (normal); his sword and the knight's ring
        { id: 'oath', anim: 'oath', range: [0, 92], dmg: 34, knock: 3.0, lunge: [[-6, 3.0], [0, 3.4]], fric: 0.25, fb: [60, 9, 60],
          onTick: (e, t, a) => e.oathTick(t, a) },
        // A02 한걸음 단죄: the point drops, dust along the floor, one fixed 6 m step-dash (heavy)
        { id: 'step', anim: 'step', kind: 'thrust', range: [0, 200], dmg: 40, grade: 'heavy', knock: 3.8, ownBox: true, box: [2, -54, 54, 54],
          lunge: [[0, 7.4]], fric: 0.2, activeWhileFast: 3, lockFace: 14, cd: 150, fb: [72, 12, 69], onTick: (e, t, a) => e.stepTick(t, a) },
        // A03 공명 꺾기 (15 s+): two plants, the floor's left half then its right half 0.65 s later; the centre is safe (unblockable)
        { id: 'break', anim: 'break', range: [0, 9999], grade: 'unblockable', ownBox: true, box: null, turn: false, cd: 420, rest: 40,
          fbHits: [[84, 93], [123, 132]], fbTotal: 198, onStart: (e, a) => e.breakStart(a), onTick: (e, t, a) => e.breakTick(t, a) },
        // A04 멈춘 처형 (30 s+): raised and held while the chest light shrinks, one 4.5 m chop into the floor (unblockable)
        { id: 'execute', anim: 'execute', range: [0, 96], dmg: 48, grade: 'unblockable', knock: 4.4, launch: -3.0, ownBox: true, box: [6, -56, 90, 56],
          lunge: [[0, 3.0]], cd: 240, rest: 40, fb: [108, 9, 90], onTick: (e, t, a) => e.executeTick(t, a) },
      ],
    },
  });

  // headless boss bot (tools/test/bossbot.js): Sein in cycle 2 against each record form
  const test = form => ({
    room: 'arena_erne_verge', cycle: 2, prog: { hero: 'sein' }, survival: true,
    start: w => BC.ERNE.encounter(w, { form }), boss: w => BC.ERNE.boss(w), won: w => !!w.game.flags.erne_met,
    reason: w => ['time', 'down', 'event'].find(r => w.game.flags['erne_met_' + r]) || '?',
  });
  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    erne_encounter: test(undefined), erne_encounter_great: test('great'), erne_encounter_rapier: test('rapier'),
  });
})(typeof window !== 'undefined' ? window : globalThis);
