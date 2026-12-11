/* Enemy definitions for chapter 7, the Ashen Citadel (E-ASH): the garrison that kept standing after the
   fall (dust hounds, heel spears, ration shields, wall archers, ash runners) and the key boss, 가릭.
   Damage is scaled to a chapter-7 knight (ATK ~ 38, HP ~ 175): the garrison deals 30-40 and takes 6-9
   ordinary cuts. Grades: every form parries normal; only the greatsword parries heavy (MJ's "straight +
   greatsword"); unblockable is a dodge. `fb` / `fbHits` are the fallback timings (MJ's seconds x 60); the
   sprite sheets' own timing wins (js/data/anim_mobs_c7.js).
   Behaviour classes: js/sim/mobs_c7.js (BC.C7Hound, C7Heelspear, C7Shield, C7Archer, C7Runner) and
   js/sim/boss_garrick.js (BC.Garrick). Room specs: archers `posts: [tx, tx]` (their two fixed posts, tile x);
   runners `noHerald: true` (start fighting at once). */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};

  const aimTick = (e, t, a) => e.aimTick(t, a);
  const afterAttack = e => e.afterAttack();

  Object.assign(BC.ENEMIES, {
    // ================================================================ E-ASH-N01 탄가루 사역견
    ashhound: {      // two barks, then a straight ground rush; waits behind a shield-bearer; an ally falls -> barks again
      name: '탄가루 사역견', sheet: 'mob_ashhound', cls: 'C7Hound', w: 26, h: 24, hurt: [-16, -30, 32, 30], hp: 220, atk: 1, defense: 10, post: 55,
      mass: 1.2, speed: 2.2, walk: 0.9, keep: 60, sight: 200, exp: 47, coin: 29, mat: 'flesh', voice: 'bark', anims: { run: 'run' }, rest: 34,
      waitT: 48,
      attacks: [
        // 탄가루 돌진: the two barks are its windup, then 5 m along the floor (normal); 0.8 s still after it
        { id: 'rush', anim: 'rush', range: [48, 128], ry: 10, dmg: 34, knock: 3.0, lunge: [[0, 7.5]], fric: 0.2, activeWhileFast: 2.4, cd: 90, next: 'wait',
          fb: [54, 9, 39] },
        // 낮은 물기: a short snap (normal)
        { id: 'snap', anim: 'snap', range: [0, 42], ry: 18, dmg: 30, lunge: [[0, 2.2]], fb: [39, 9, 39] },
      ],
    },
    // ================================================================ E-ASH-N02 뒤꿈치 창병
    heelspear: {     // a long level thrust; heels on a wall (or the knight below): two kicks and a drop on a fixed point
      name: '뒤꿈치 창병', sheet: 'mob_heelspear', cls: 'C7Heelspear', w: 14, h: 52, hp: 260, atk: 1, defense: 16, post: 75,
      speed: 1.1, walk: 0.6, keep: 64, sight: 200, exp: 47, coin: 29, mat: 'flesh', voice: 'growl', anims: { turn: 'heels' }, rest: 36,
      turnDelay: 36,
      attacks: [
        // 긴 찌르기: 3.8 m, level (normal)
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [0, 97], ry: 20, dmg: 36, knock: 2.6, lunge: [[-2, 3.4]], fric: 0.3, fb: [45, 9, 39] },
        // 벽걸이 내림창: kicks the wall twice, springs, the spear down on the marked point (heavy)
        { id: 'drop', anim: 'drop', range: [30, 110], ry: 60, dmg: 40, grade: 'heavy', knock: 3.6, cd: 150, lockFace: 60,
          cond: e => e.canDrop(), onStart: (e, a) => e.dropStart(a), onTick: (e, t, a) => e.dropTick(t, a), fb: [60, 9, 69] },
      ],
    },
    // ================================================================ E-ASH-N03 급양 방패병
    rationshield: {  // blocks frontal hits, the third is answered with the shove; from behind: tidies his sack first
      name: '급양 방패병', sheet: 'mob_rationshield', cls: 'C7Shield', w: 20, h: 58, hp: 300, atk: 1, defense: 20, post: 100,
      speed: 0.7, walk: 0.5, keep: 30, sight: 180, exp: 47, coin: 29, mat: 'armor', voice: 'growl', anims: { turn: 'tidy' }, rest: 40,
      mass: 2, poise: 1, guard: { counter: 3 }, turnDelay: 70,
      attacks: [
        // 급양 밀치기: the shield's whole weight forward (heavy); also the answer to the third blocked hit
        { id: 'shove', anim: 'shove', range: [0, 72], ry: 24, dmg: 40, grade: 'heavy', knock: 4.2, counter: true, w: 0.5, cd: 60, lunge: [[0, 3.0]], fb: [57, 9, 60] },
        // 내려베기: a short cleaver chop over the rim (normal)
        { id: 'cleave', anim: 'cleave', range: [0, 64], ry: 24, dmg: 36, lunge: [[0, 2.0]], fb: [48, 9, 39] },
      ],
    },
    // ================================================================ E-ASH-N04 성벽 시위수
    wallarcher: {    // a line within 7 m, the bell plate, one beat, a straight arrow; the full reload; shove, other post
      name: '성벽 시위수', sheet: 'mob_wallarcher', cls: 'C7Archer', w: 14, h: 48, hp: 230, atk: 1, defense: 12, post: 60,
      speed: 0.8, walk: 0.8, keep: 0, sight: 210, sightY: 60, exp: 47, coin: 29, mat: 'flesh', voice: 'growl', anims: {}, rest: 30,
      reloadT: 66, aimR: 178, role: 'ranged',
      attacks: [
        // 성벽 직사: the aim line locks 14 ticks before the release; a straight arrow (normal)
        { id: 'shot', anim: 'shoot', range: [40, 178], ry: 22, dmg: 36, onScreen: true, lockFace: 14, cond: e => e.clearShot(), next: 'reload',
          proj: { kind: 'arrow', speed: 6.5, dmg: 36, life: 30 }, onTick: aimTick, fb: [57, 9, 39] },
        // 활 밀치기: one shove with the bow at a knight who comes close, then he walks to his other post (normal)
        { id: 'shove', anim: 'shove', range: [0, 54], ry: 24, dmg: 30, knock: 3.8, role: 'melee', next: e => e.afterShove(), fb: [45, 9, 39] },
      ],
    },
    // ================================================================ E-ASH-N06 재 속 전령
    ashrunner: {     // runs to raise the garrison; a low leap that lands beside the knight; checks his token after two attacks
      name: '재 속 전령', sheet: 'mob_ashrunner', cls: 'C7Runner', w: 12, h: 40, hp: 220, atk: 1, defense: 10, post: 55,
      speed: 1.6, walk: 0.8, keep: 30, sight: 200, exp: 47, coin: 29, mat: 'flesh', voice: 'growl', anims: { run: 'run' }, rest: 30,
      runV: 2.4, leapR: 102, checkT: 60, dustFlight: 26, heraldR: 320, raiseR: 120,
      attacks: [
        // 전령 찌르기: a quick short-sword thrust (normal)
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [0, 64], ry: 20, dmg: 32, lunge: [[0, 3.0]], next: afterAttack, fb: [36, 9, 39] },
        // 봉인 분진: an arcing ash ball onto the mark at the knight's feet, 1 m burst (normal)
        { id: 'dust', anim: 'dust', range: [60, 102], ry: 30, dmg: 34, onScreen: true, ownBox: true, box: null, cd: 140, role: 'ranged',
          onStart: (e, a) => e.dustStart(a), onTick: (e, t, a) => e.dustTick(t, a), next: afterAttack, fb: [57, 9, 39] },
      ],
    },

    // ================================================================ E-ASH-B01 가릭 (key boss; BC.Garrick)
    // Attacks are chosen by BC.Garrick.choose (ranges here are only notes). Boxes are the art's per-hit boxes
    // (padded); the wave of 'order' is its own entity (c7wave).
    garrick: {
      name: '가릭', short: '가릭', sheet: 'boss_garrick', sheet3: 'boss_garrick3', cls: 'Garrick', w: 28, h: 78, hurt: [-16, -78, 34, 78],
      hp: 3000, atk: 1, defense: 20, post: 200, poise: 2, mass: 5, speed: 0.56, speed3: 0.6, sight: 900, sightY: 300, boss: true,
      exp: 564, coin: 232, mat: 'armor', corpse: 1e9, grace: 30, rest: 36, blockPost: 1.5, breakT: 96, parryStagger: true, parryT: 30, turnDelay: 26,
      dashV: 5.0, dmgCharge: 50, guard: { breaks: false }, anims: {},
      attacks: [
        // A01 성채 두 번: the blade's back taps the shield's edge twice, then the shield blow and the level cut in one
        // motion (one window: one parry or one roll answers it; a parried shield blow stops the cut) (normal)
        { id: 'castle', anim: 'castle', range: [0, 84], dmg: 30, knock: 3.0, lunge: [[0, 2.4]], rest: 70,
          onTick: (e, t) => { if (t === 8 || t === 22) e.world.event('block', { x: e.b.x + e.face * 20, y: e.b.y - 72, dir: e.face, small: true }); },
          fb: [51, 36, 39] },
        // A02 문턱 지키기, the end of the charge: a chop over the shield (heavy); 1.3 s open after it
        { id: 'chop', anim: 'chop', range: [0, 74], dmg: 54, grade: 'heavy', knock: 4.2, turn: false, fb: [14, 9, 78] },
        // A03 역상 군령 (phase 2+): the wave along a fixed diagonal, 6 m (unblockable)
        { id: 'order', anim: 'order', phase: 2, range: [36, 156], dmg: 50, grade: 'unblockable', ownBox: true, box: null, turn: false, cd: 200,
          onStart: (e, a) => e.orderStart(a), onTick: (e, t, a) => e.orderTick(t, a), fb: [90, 9, 78] },
        // A04 지킨 자의 반격 (phase 2): the shield lowered, two quick cuts, a long stop (normal)
        { id: 'counter', anim: 'counter', phase: 2, range: [0, 100], dmg: 34, open: true, lunge: [[0, 3.4]], rest: 60, fb: [63, 24, 84] },
        // A05 마지막 성문 (phase 3): three long cuts, the last straight down; 1.6 s with the blade in the floor (heavy)
        { id: 'gate', anim: 'gate', phase: 3, range: [0, 132], dmgs: [44, 44, 54], grade: 'heavy', knock: 3.8,
          boxes: [[13, -64, 66, 32], [11, -62, 66, 29], [16, -59, 56, 63]], lungeEach: [0, 3.6], rest: 30, fbHits: [[84, 93], [103, 112], [124, 133]], fbTotal: 229 },
        // Raul's three-beat pursuit, forced through broken joints (phase 3, normal)
        { id: 'triple', anim: 'triple', phase: 3, range: [0, 110], dmgs: [34, 34, 38], boxes: [[13, -66, 64, 25], [14, -53, 60, 34], [15, -61, 64, 25]],
          lungeEach: [0, 3.0], rest: 30, fbHits: [[51, 58], [69, 76], [87, 94]], fbTotal: 195 },
        // Raul's low rising cut (phase 3, heavy): from the floor to well over his head (reaches the raised slab)
        { id: 'rising', anim: 'rising', phase: 3, range: [0, 100], dmg: 46, grade: 'heavy', knock: 3.4, launch: -4, ownBox: true, box: [8, -104, 50, 104],
          lunge: [[0, 3.0]], rest: 30, fb: [60, 11, 78] },
      ],
    },
  });

  // bossbot entry (tools/test/bossbot.js)
  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    garrick: { room: 'arena_c7_garrick', start: w => BC.C7.startGarrick(w), boss: w => w.findTag('garrick'), won: w => !!w.game.flags.garrick_down },
  });
})(typeof window !== 'undefined' ? window : globalThis);
