/* Enemy definitions for chapter 6, 소금바람의 잔세 (E-SALT): the salt flats round the old harbour and its
   broken irrigation - salt-jaw rats, frame porters, the upturned net-men, glass-beak sandpipers, salt-store
   crossbow remnants - and the optional galley fight, 로타 with her attendant 단추.
   Damage is scaled to a chapter-6 knight (ATK ~ 34, HP ~ 162; MJ's numbers x 0.85): the remnants deal 17-42
   and take 3 (rat) to 10 (porter) ordinary cuts. Grades: every form parries normal; only the greatsword
   parries heavy (MJ's "not by the rapier"); unblockable is a dodge. `fb` / `fbHits` are the fallback timings
   (MJ's seconds x 60); the sprite sheets' own timing wins (js/data/anim_mobs_c6.js).
   Behaviour classes: js/sim/mobs_c6.js (BC.C6Rat, C6Porter, C6Mourner, C6Piper, C6Saltbow) and
   js/sim/boss_rota.js (BC.Rota, BC.C6Button). Room specs: rats `state: 'lurk'` (in a floor crack, out with a
   crystal chime when the knight comes near) and `pile: <tile x>` (their food pile); sandpipers `legs: true`
   (start on the floor instead of on the wing). */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};

  const castTick = (e, t, a) => e.castTick(t, a);
  const aimTick = (e, t, a) => e.aimTick(t, a);

  Object.assign(BC.ENEMIES, {
    // ================================================================ E-SALT-N01 소금턱 쥐
    saltrat: {       // out of a crack with a crystal chime; two bites -> wipes its jaw, back to the food pile, back turned
      name: '소금턱 쥐', sheet: 'mob_saltrat', cls: 'C6Rat', w: 18, h: 12, hurt: [-11, -26, 22, 26], hp: 95, atk: 1, defense: 6, post: 30,
      mass: 0.8, speed: 2.0, walk: 0.9, keep: 18, sight: 190, ambushR: 104, exp: 22, coin: 10, mat: 'flesh', anims: { run: 'run', emerge: 'emerge' }, rest: 30,
      signalT: 40, wipeT: 42, eatT: 54, pileR: 220, leash: 360,
      attacks: [
        // 결정 물기: the white jaw opens, the whiskers stand straight; a short low bite (normal)
        { id: 'bite', anim: 'bite', range: [0, 30], ry: 16, dmg: 20, lunge: [[0, 3.0]], fb: [33, 9, 39] },
        // 소금 굴림: curled up, the crystals on its back flash; a low straight roll, 3 m (normal; jump it)
        { id: 'roll', anim: 'roll', range: [40, 84], ry: 6, dmg: 27, knock: 2.8, lunge: [[0, 4.6]], fric: 0.12, activeWhileFast: 2.0, cd: 150,
          cond: e => e.onRoad(), fb: [51, 9, 39] },
      ],
    },
    // ================================================================ E-SALT-N02 짐틀 멜꾼
    porter: {        // takes the knight for cargo: the grab; a dodged grab -> the empty frame slammed down, his arm caught in it
      name: '짐틀 멜꾼', sheet: 'mob_porter', cls: 'C6Porter', w: 22, h: 60, hurt: [-13, -62, 26, 62], hp: 300, atk: 1, defense: 14, post: 90,
      mass: 2.2, poise: 1, speed: 0.8, walk: 0.55, keep: 34, sight: 190, exp: 42, coin: 26, mat: 'flesh', voice: 'growl', anims: {}, rest: 40,
      stuckT: 72, stuckDmg: 1.3, chainSkip: 15,
      attacks: [
        // 짐 잡기: the frame stood up, both hands open; a grab in front (unblockable: roll back, then 1.2 s open)
        { id: 'grab', anim: 'grab', range: [0, 54], ry: 24, dmg: 38, grade: 'unblockable', knock: 3.4, launch: -4.2, lunge: [[0, 3.0]], fric: 0.3, w: 2,
          fb: [60, 9, 72] },
        // 틀 내려놓기: the frame rattles, the arm goes upright; brought straight down in front (heavy)
        { id: 'slam', anim: 'slam', range: [30, 74], ry: 30, dmg: 42, grade: 'heavy', knock: 3.8, cd: 150, fb: [63, 9, 63] },
      ],
    },
    // ================================================================ E-SALT-N03 뒤집힌 망부
    mourner: {       // the tide: 4 rising beats = only the net, 3 dry beats = only the harpoon
      name: '뒤집힌 망부', sheet: 'mob_mourner', cls: 'C6Mourner', w: 14, h: 48, hp: 230, atk: 1, defense: 12, post: 65,
      speed: 1.0, walk: 0.6, keep: e => e.keepDist(), backoff: true, sight: 200, exp: 42, coin: 26, mat: 'flesh', voice: 'growl', anims: {}, rest: 34,
      keepNet: 104, keepQuiet: 90, keepSpear: 46, netFlight: 22, pullV: 3.0, haulT: 90, footingT: 40,
      attacks: [
        // 역류 투망: the three floats hang down; a ring follows the knight and locks 10 ticks before the cast;
        // a 2 m circle on the floor (unblockable), the knight in it hauled 1 m toward him
        { id: 'cast', anim: 'cast', range: [64, 132], ry: 40, dmg: 28, grade: 'unblockable', role: 'ranged', onScreen: true, ownBox: true, box: null, cd: 100,
          cond: e => e.canCast() && e.wetLeft() >= 48, onTick: castTick, fb: [57, 9, 60] },
        // 작살 짚기: the harpoon hand up by the ear; a straight thrust, 3.3 m (normal)
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [0, 84], ry: 20, dmg: 33, knock: 2.6, lunge: [[0, 3.0]], fric: 0.3,
          cond: e => !e.wet() && e.dryLeft() >= 24, fb: [42, 9, 39] },
      ],
    },
    // ================================================================ E-SALT-N04 유리부리 도요
    sandpiper: {     // the low glide, then 1 s folded on the floor; pecks only after 3 s on its legs; marks a jumper's landing
      name: '유리부리 도요', sheet: 'mob_sandpiper', cls: 'C6Piper', w: 16, h: 30, hurt: [-10, -34, 20, 34], hp: 170, atk: 1, defense: 8, post: 50,
      fly: true, mass: 0.8, speed: 1.5, walk: 0.9, acc: 0.1, keep: 26, sight: 210, sightY: 140, exp: 42, coin: 26, mat: 'flesh', anims: {}, rest: 30,
      hover: [72, -58], glideV: 4.4, glideT: 26, glideCd: 90, foldT: 60, peckAfter: 180, groundMax: 330,
      attacks: [
        // 낮은 활강: both wings spread, the beak pointed at the floor; a level glide 1 m over the floor, ~5 m (normal)
        { id: 'glide', anim: 'glide', range: [40, 150], dmg: 34, knock: 3.0, role: 'melee', fb: [60, 9, 60] },
        // 물자국 쪼기: the neck folds three times; three quick pecks in front (normal)
        { id: 'peck', anim: 'peck', range: [0, 34], ry: 20, dmgs: [17, 17, 17], knock: 1.8, lungeEach: [0, 1.2], fbHits: [[42, 46], [51, 55], [60, 64]], fbTotal: 103 },
      ],
    },
    // ================================================================ E-SALT-N05 염창 석궁잔류
    saltbow: {       // calls the others; a level shot within 6.5 m; 1.2 s shaking the salt out (no turning), then the reload
      name: '염창 석궁잔류', sheet: 'mob_saltbow', cls: 'C6Saltbow', w: 14, h: 48, hp: 210, atk: 1, defense: 12, post: 60,
      speed: 0.7, walk: 0.5, keep: 112, backoff: true, sight: 220, sightY: 70, exp: 42, coin: 26, mat: 'flesh', voice: 'growl', anims: {}, rest: 30,
      aimR: 166, levelY: 10, shakeT: 72, reloadT: 32, rallyR: 300, role: 'ranged',
      attacks: [
        // 굳은 쇠뇌: the crystal wrist twisted, white powder falling; one level bolt (normal; a parry sends it back)
        { id: 'shot', anim: 'shoot', range: [40, 166], ry: 10, dmg: 35, onScreen: true, lockFace: 14, cond: e => e.clearShot(), next: 'shake',
          proj: { kind: 'bolt', speed: 6, dmg: 35, life: 34, sheet: 'fx_c6', anim: 'saltbolt' }, onTick: aimTick, fb: [63, 9, 48] },
        // 쇠뇌 머리치기: the broken bow raised upright; brought down close (heavy)
        { id: 'smash', anim: 'smash', range: [0, 40], ry: 24, dmg: 32, grade: 'heavy', knock: 3.4, role: 'melee', cd: 100, fb: [48, 9, 60] },
      ],
    },

    // ================================================================ 단추 (Rota's attendant; BC.C6Button)
    // Never attacks. Keeps behind her; throws himself in front of her when her posture breaks. Three ordinary
    // cuts end him (flags.c6_button_down; no reward), and she fights on without guarding anything.
    button: {
      name: '단추', sheet: 'mob_button', cls: 'C6Button', w: 12, h: 28, hurt: [-8, -30, 16, 30], hp: 80, atk: 1, defense: 0, post: 0,
      mass: 0.8, speed: 1.8, walk: 0.8, rushV: 3.2, behind: 52, front: 24, sight: 900, sightY: 300, exp: 0, coin: 0, mat: 'flesh', corpse: 1e9,
      grace: 0, anims: {}, attacks: [],
    },

    // ================================================================ 로타, 식기칸의 마지막 선장 (E-SALT-B02; BC.Rota)
    // Optional. Attacks are chosen by BC.Rota.choose (ranges here are only notes). With 단추 alive she keeps
    // him behind her and covers him (her back open); once he is down the *_b set: faster, no cover, defenseB.
    rota: {
      name: '로타', short: '로타', sheet: 'boss_rota', cls: 'Rota', w: 24, h: 60, hurt: [-13, -62, 26, 62],
      hp: 3300, atk: 1, defense: 18, defenseB: 4, dmgB: 1.3, post: 220, poise: 2, mass: 4, speed: 0.75, speedB: 1.6, sight: 900, sightY: 300, boss: true,
      exp: 504, coin: 208, mat: 'flesh', corpse: 1e9, grace: 30, rest: 40, restB: 36, pantT: 24, breakT: 110, parryStagger: true, parryT: 32, turnDelay: 22,
      coverT: 80, coverCd: 420, coverDmg: 1.2, coverPost: 1.5, phase2: 0.55, anims: {},
      attacks: [
        // 정박 닻: the anchor arm drawn back, a white line on the floor; the anchor flung straight along it, 4 m
        // (normal); then the chain reeled in (and, with 단추 alive, a look back at him)
        { id: 'anchor', anim: 'anchor', range: [0, 110], dmg: 52, knock: 3.0, next: 'reel', onTick: (e, t, a) => e.anchorTick(t, a), fb: [63, 9, 39] },
        // 빈 배의 선회: the cap lowered, the anchor arm level; two wide turns, the second all round (heavy)
        { id: 'spin', anim: 'spin', range: [0, 64], dmgs: [46, 46], grade: 'heavy', knock: 3.4, boxes: [[-8, -68, 66, 70], [-44, -68, 88, 70]],
          lungeEach: [0, 1.6], cd: 120, fbHits: [[69, 78], [90, 99]], fbTotal: 183 },
        // 식탁 전도: the anchor hooks the mess table by the knight; it shudders three times and turns over its 2 m
        // square (unblockable: step out of the mark)
        { id: 'flip', anim: 'flip', range: [24, 220], dmg: 55, grade: 'unblockable', ownBox: true, box: null, cd: 300, turn: false,
          teleAt: e => e.ftab ? [e.ftab.b.x, e.ftab.b.y - 26] : null, onTick: (e, t, a) => e.flipTick(t, a), fb: [72, 9, 72] },
        // 반사 항로 (phase 2): three marks on the floor in turn - the knight's spot first - and the anchor comes
        // down on each (unblockable; the spot already struck is safe)
        { id: 'cast', anim: 'cast', phase: 2, range: [24, 240], dmg: 52, grade: 'unblockable', ownBox: true, box: null, cd: 360, rest: 60, turn: false,
          onTick: (e, t, a) => e.castTick(t, a), fb: [90, 9, 90] },
        // 돌아오지 않는 식사 (phase 2): the anchor flung 5 m and dragged back low along the floor (jump it or roll
        // through it), then yanked straight up in front of her (unblockable)
        { id: 'drag', anim: 'drag', phase: 2, range: [24, 150], dmgs: [42, 50], grade: 'unblockable', knock: 2.6, cd: 360,
          boxes: [e => e.dragLow(), [6, -78, 44, 78]], fbHits: [[84, 102], [126, 135]], fbTotal: 249 },
        // ---- 단추 down: her mantle laid over him, the same anchor without anything left to guard
        { id: 'anchor_b', anim: 'anchor_b', berserk: true, range: [0, 110], dmg: 38, knock: 3.0, next: 'reel', onTick: (e, t, a) => e.anchorTick(t, a),
          fb: [43, 9, 31] },
        { id: 'spin_b', anim: 'spin_b', berserk: true, range: [0, 56], dmgs: [38, 38], grade: 'heavy', knock: 3.4, rest: 50,
          boxes: [[-8, -68, 66, 70], [-44, -68, 88, 70]], lungeEach: [0, 1.6], cd: 240, fbHits: [[50, 59], [71, 80]], fbTotal: 141 },
        { id: 'drag_b', anim: 'drag_b', berserk: true, range: [40, 150], dmgs: [34, 42], grade: 'unblockable', knock: 2.6, cd: 300,
          boxes: [e => e.dragLow(), [6, -78, 44, 78]], fbHits: [[67, 85], [109, 118]], fbTotal: 204 },
        // 닻 내려찍기: a leap onto the marked spot, the anchor first (unblockable); ~1 s stuck after it
        { id: 'leap', anim: 'leap', berserk: true, range: [60, 190], dmg: 46, grade: 'unblockable', knock: 3.4, launch: -3, ownBox: true,
          box: [-8, -56, 48, 58], cd: 180, turn: false, onTick: (e, t, a) => e.leapTick(t, a), fb: [54, 9, 60] },
      ],
    },
  });

  // bossbot entries (tools/test/bossbot.js): 'rota' = 단추 spared (the test flag keeps him out of the swings),
  // 'rota_strike' = the bot strikes him when he blocks (berserk mid-fight), 'rota_berserk' = 단추 already down
  // when the fight starts
  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    rota: { room: 'arena_c6_rota', flags: { c6_test_spare: true }, start: w => BC.C6.startRota(w), boss: w => w.findTag('rota'), won: w => !!w.game.flags.rota_down },
    rota_strike: { room: 'arena_c6_rota', start: w => BC.C6.startRota(w), boss: w => w.findTag('rota'), won: w => !!w.game.flags.rota_down },
    rota_berserk: { room: 'arena_c6_rota', flags: { c6_button_down: true }, start: w => BC.C6.startRota(w), boss: w => w.findTag('rota'), won: w => !!w.game.flags.rota_down },
  });
})(typeof window !== 'undefined' ? window : globalThis);
