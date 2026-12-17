/* Enemy definitions for cycle 2 chapter 6 (R-FOR / R-GAT, the fallen furnace keep and grey gate): the remnants of Erne-era
   garrison soldiers and workers (the chapter-3 furnace kinds and the chapter-1 soldiers, darkened, trimmed for Sein at level
   11-12: ordinary hits 26-34) and the site boss, the successor gate captain (BC.Captain, js/sim/boss_captain.js; mechanics in
   its header). Boss damage is absolute (atk 1, `atk2` 1 so cycle 2's x1.45 does not apply twice). Grades: normal = every form
   parries, heavy = the great sword only, unblockable = dodge/jump. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};
  const E = BC.ENEMIES;
  const TINT = 0x9ea4b2;

  function rem(base, name, extra) {
    const b = E[base];
    return Object.assign({}, b, { name, hp2: Math.round(b.hp * 1.05), atk2: 0.95, tint: TINT, exp: Math.round((b.exp || 30) * 1.1),
      init(e, sp) { e.tint = TINT; if (b.init) b.init(e, sp); } }, extra || {});
  }
  E.s6_enforcer = rem('enforcer', '남은 집행검');
  E.s6_slagshield = rem('slagshield', '남은 방패꾼');
  E.s6_hauler = rem('chainhauler', '남은 운탄꾼');
  E.s6_ventbow = rem('ventbow', '남은 석궁수');
  E.s6_ashwing = rem('ashwing', '남은 재날개');
  E.s6_deserter = rem('deserter', '남은 탈주병');
  E.s6_spear = rem('spear', '남은 창병');
  E.s6_xbow = rem('xbow', '남은 쇠뇌수');
  E.s6_shield = rem('shield', '남은 방패병');
  E.s6_hound = Object.assign({}, E.hound, { name: '남은 공성개', hp2: Math.round(E.hound.hp * 1.05), atk2: 0.95, tint: TINT });

  const tick = (e, t, a) => e.stepTick(t, a);
  const gateTick = (e, t, a) => { e.stepTick(t, a); e.callGate(t, a); };

  Object.assign(E, {
    // R-GAT-B01 문턱 수비대장
    captain: {
      name: '수비대장', short: '수비대장', sheet: 'boss_captain', cls: 'Captain', w: 34, h: 100, hp: 2600, hp2: 2600, atk: 1, atk2: 1, defense: 18, post: 260, poise: 2, mass: 8,
      speed: 1.0, walk: 0.7, keep: 78, sight: 1100, sightY: 300, boss: true, exp: 230, coin: 300, mat: 'armor', corpse: 1e9, grace: 30, rest: 24,
      breakT: 110, parryStagger: true, parryT: 44, anims: {},
      attacks: [
        // 문턱 방패: wide stance, the beam's foot shows white, a shove, the beam driven down; then the 검사 자세 (heavy)
        { id: 'slam', anim: 'slam', range: [0, 150], ry: 40, dmg: 27, knock: 3.8, grade: 'heavy', onTick: tick, cd: 100, w: 1.1 },
        // 후임의 창: the point through the slit, a low long thrust (normal)
        { id: 'spear', anim: 'spear', range: [50, 175], ry: 40, dmg: 26, knock: 3.0, onTick: tick, cd: 40, w: 1.3 },
        // 피난문 닫힘 (phase 2): two floor bands 2.5-7 m either side of him, the centre safe (unblockable, low)
        { id: 'close', anim: 'close', phase: 2, range: [0, 300], ry: 60, dmg: 31, grade: 'unblockable', cd: 260, w: 0.9, onTick: gateTick },
        // 손잡이 사수 (phase 2): the chain wound round the waist, a low whirl, then a thrust (normal x2)
        { id: 'whirl', anim: 'whirl', phase: 2, range: [30, 170], ry: 40, dmg: 27, knock: 3.0, onTick: tick, cd: 150, w: 1.0, ownBox: true,
          boxes: [[8, -20, 140, 20], [64, -40, 100, 18]] },
        // the anti-safe-spot band over the end where the knight has stayed 6 s (forced by the brain, never picked)
        { id: 'corner', anim: 'close', range: [0, 2000], ry: 400, dmg: 30, grade: 'unblockable', cd: 0, w: 0, cond: () => false, onTick: gateTick },
      ],
    },
  });

  // bossbot entry (tools/test/bossbot.js)
  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    captain: {
      room: 'arena_s6_gate', cycle: 2, prog: { hero: 'sein' }, flags: { sword_granted: true },
      start: w => BC.S6.startCaptain(w), boss: w => w.findTag('captain'), won: w => !!w.game.flags.captain_down,
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
