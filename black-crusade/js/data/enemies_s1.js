/* Enemy definitions for cycle 2 chapter 1 (K-GAT, thirty years on): the customs guards (the chapter-1 soldier
   sheets, tinted), the gate hounds (chapter-1 beasts) and the site boss, the ammunition-loading commander (BC.Loader,
   js/sim/boss_loader.js). Damage is scaled for Sein at level 2-4 (HP ~ 125, ATK ~ 22) without skills: ordinary
   guards deal 20-28, the boss 24-36 (absolute numbers; atk 1, `atk2` 1 so cycle 2's x1.45 does not apply twice). */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};
  const E = BC.ENEMIES;
  const TINT = 0xb8c4d8;    // the customs grey-blue over the old remnant sheets

  function variant(base, name, extra) {
    const b = E[base];
    return Object.assign({}, b, { name, hp2: Math.round(b.hp * 1.25), atk2: 1.1, tint: TINT,
      init(e) { e.tint = TINT; if (b.init) b.init(e); } }, extra || {});
  }
  E.toll_blade = variant('deserter', '세관 징수병');
  E.toll_spear = variant('spear', '세관 창병');
  E.toll_xbow = variant('xbow', '세관 쇠뇌수');
  E.toll_shield = variant('shield', '세관 방패병');
  E.gate_hound = Object.assign({}, E.hound, { name: '방책 사냥개', hp2: Math.round(E.hound.hp * 1.25), atk2: 1.1 });

  const aimTick = (e, t, a) => e.aimLine(t, a);
  const barrageTick = (e, t, a) => e.barrage(t, a);
  const kegTick = (e, t, a) => e.throwKeg(t, a);

  Object.assign(E, {
    // K-GAT-B03 탄약 장전 감독관
    loader: {
      name: '탄약 장전 감독관', short: '감독관', sheet: 'boss_loader', cls: 'Loader', w: 22, h: 56, hp: 1800, hp2: 1800, atk: 1, atk2: 1, defense: 10,
      post: 170, poise: 2, mass: 4, speed: 1.0, walk: 0.75, keep: 56, sight: 900, sightY: 300, boss: true, exp: 160, coin: 190, mat: 'armor',
      corpse: 1e9, grace: 30, rest: 64, breakT: 80, parryStagger: true, parryT: 36, mag: 3, anims: {},
      attacks: [
        // 장전봉 찍기: the bronze tip raised over the back, one vertical slam in front (heavy; sidestep it, hit the planted rod)
        { id: 'slam', anim: 'slam', range: [0, 84], dmg: 24, grade: 'heavy', knock: 3.6, ownBox: true, box: [6, -48, 80, 48], lunge: [[-6, 1.2]], cd: 160, w: 1.2 },
        // 단발 쇠뇌대: straps unfurl, the crossbow, an aim line; one bolt (normal; costs a barrel)
        { id: 'aim', anim: 'aim', range: [100, 300], ry: 60, dmg: 26, onScreen: true, lockFace: 30, cd: 150, w: 1.0, cond: e => e.ammo > 0 && e.clearShot(),
          proj: { kind: 'bolt', speed: 6, dmg: 26, life: 36, sheet: 'fx_s1', anim: 'bolt' }, onTick: aimTick },
        // 비상 장전 연사 (phase 2): the loaders answer left, then right (the loaders' bolts, 28 each)
        { id: 'barrage', anim: 'barrage', phase: 2, range: [0, 400], ry: 60, grade: 'normal', cd: 240, w: 1.1, cond: e => e.ammo > 0 && e.barrageOk(), onTick: barrageTick },
        // 화약 없는 탄통 굴리기 (phase 2): a keg along the floor (unblockable; jump it); the pack hangs empty after it
        { id: 'roll', anim: 'roll', phase: 2, range: [70, 240], ry: 60, grade: 'unblockable', cd: 200, w: 1.0, cond: e => e.ammo > 0, onTick: kegTick },
      ],
    },
  });

  // bossbot entry (tools/test/bossbot.js)
  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    loader: { room: 'arena_s1_wall', cycle: 2, start: w => BC.S1.startLoader(w), boss: w => w.findTag('loader'), won: w => !!w.game.flags.loader_down },
  });
})(typeof window !== 'undefined' ? window : globalThis);
