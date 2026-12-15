/* Enemy definitions for cycle 2 chapter 4 (B-MKT thirty years on): Neb's crew (the chapter-5 smugglers, cool-tinted, trimmed for Sein
   at level 7-9: HP ~ 140, ATK ~ 27 -> 24-30 per ordinary hit, 9 cuts to drop one) and the site boss, the adult Neb
   (BC.Neb, js/sim/boss_neb.js; mechanics in its header). Boss damage is absolute (atk 1, `atk2` 1 so cycle 2's x1.45 does not apply
   twice). Grades: normal = every form parries, heavy = the great sword only, unblockable = dodge/jump. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};
  const E = BC.ENEMIES;
  const TINT = 0xc4cce0;

  function crew(base, name, extra) {
    const b = E[base];
    return Object.assign({}, b, { name, hp2: Math.round(b.hp * 0.9), atk2: 0.85, tint: TINT, exp: Math.round((b.exp || 30) * 0.9),
      init(e, sp) { e.tint = TINT; if (b.init) b.init(e, sp); } }, extra || {});
  }
  E.s4_tagblade = crew('tagblade', '장부 칼잡이');
  E.s4_hound = crew('sackhound', '시장 들개');
  E.s4_netter = crew('netter', '투망 일꾼');
  E.s4_sealbow = crew('sealbow', '인장 쇠뇌수');

  const tick = (e, t, a) => e.stepTick(t, a);
  const sledTick = (e, t, a) => e.callSled(t, a);
  const chainTick = (e, t, a) => e.callChains(t, a);
  const ringTick = (e, t, a) => e.throwHook(t, a);
  const after = e => e.shielded ? 'shield' : 'chase';

  Object.assign(E, {
    // B-MKT-B02 성인 네브
    neb: {
      name: '네브', short: '네브', sheet: 'boss_neb', cls: 'Neb', w: 16, h: 48, hp: 2000, hp2: 2000, atk: 1, atk2: 1, defense: 16, post: 200, poise: 2, mass: 4,
      speed: 1.5, walk: 0.9, keep: 54, backV: 2.8, sight: 900, sightY: 300, boss: true, exp: 150, coin: 184, mat: 'flesh', corpse: 1e9, grace: 30, rest: 18,
      breakT: 100, parryStagger: true, parryT: 40, anims: {}, after,
      attacks: [
        // 빚진 두 걸음: the bracelet shakes, the tip stops twice, a short dash and one cut (normal)
        { id: 'two', anim: 'two', range: [30, 118], ry: 32, dmg: 23, knock: 3.0, lunge: [[-1, 4.0]], onTick: tick, cd: 30, w: 1.3 },
        // 돌아온 고리: the hook knife flat at his side, thrown level and back on the same line (normal each way; works behind a hostage)
        { id: 'ring', anim: 'ring', range: [92, 236], ry: 36, dmg: 22, cd: 100, w: 1.0, shield: true, onTick: ringTick, cond: e => !e.hookOut },
        // 닫힌 거래 (phase 2): a lane board flashes three times, a cargo sled slides in from that end (unblockable, low: jump it)
        { id: 'close', anim: 'close', phase: 2, range: [40, 360], ry: 40, dmg: 30, grade: 'unblockable', cd: 220, w: 0.9, shield: true, onTick: sledTick },
        // 구조자의 빈자리 (phase 3): a fake leaving, the wrist turns, a thrust back (normal)
        { id: 'void', anim: 'void', phase: 3, range: [28, 104], ry: 32, dmg: 31, knock: 3.4, lunge: [[-1, 4.4]], onTick: tick, cd: 150, w: 0.9 },
        // 남은 장부 (phase 3): two floor chains, one side then the other 0.7 s later (heavy: only the great sword parries)
        { id: 'ledger', anim: 'ledger', phase: 3, range: [0, 230], ry: 40, dmg: 26, grade: 'heavy', cd: 220, w: 0.8, onTick: chainTick },
      ],
    },
  });

  // bossbot entry (tools/test/bossbot.js): `goal` = where a player who knows the device goes while he is behind his hostage
  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    neb: {
      room: 'arena_s4_shelter', cycle: 2, prog: { hero: 'sein' }, flags: { sword_granted: true },
      start: w => BC.S4.startNeb(w), boss: w => w.findTag('neb'), won: w => !!w.game.flags.neb_down,
      goal: w => { const n = w.findTag('neb'); return n && (n.shielded || n.state === 'haul') && n.dpost ? n.dpost.b.x : null; },
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
