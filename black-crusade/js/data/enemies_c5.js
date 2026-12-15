/* Enemy definitions for chapter 5, the smugglers' road (B-MKT): the people who move refugees as cargo
   (tag sellers, sack hounds, netters, seal crossbows) and the site boss, the smuggling warden.
   Damage is scaled to a chapter-5 knight (ATK ~ 33, HP ~ 160): the people deal 28-36 and take 6-8
   ordinary cuts. Grades: every form parries normal; only the greatsword parries heavy; unblockable is a
   dodge. `fb` / `fbHits` are the fallback timings; the sprite sheets' own timing wins.
   Behaviour classes: js/sim/mobs_c5.js (BC.C5Tagblade, C5Sackhound, C5Netter, C5Sealbow) and
   js/sim/boss_warden.js (BC.Warden). Room specs: `ledger: <tile x>` gives a tag seller his post. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};

  const throwTick = (e, t, a) => e.throwTick(t, a);
  const aimTick = (e, t, a) => e.aimTick(t, a);

  Object.assign(BC.ENEMIES, {
    tagblade: {      // B-MKT-N01 짐표 칼잡이: two flat cuts after tapping his cargo tags; misses both -> checks his ledger
      name: '짐표 칼잡이', sheet: 'mob_tagblade', cls: 'C5Tagblade', w: 14, h: 44, hp: 230, atk: 1, defense: 15, post: 70,
      speed: 1.4, walk: 0.75, keep: 38, sight: 180, exp: 36, coin: 19, mat: 'flesh', voice: 'growl', anims: {}, rest: 34,
      retreatAt: 118, ledgerT: 48, leash: 320,
      attacks: [
        // 두 짐표: two taps on the tags at his belt, then two flat cuts on his own height (normal)
        { id: 'tags', anim: 'tags', range: [0, 44], ry: 24, dmgs: [28, 28], lungeEach: [0, 2.6], fbHits: [[39, 48], [56, 65]], fbTotal: 104 },
        // 송장 찌르기: a long straight thrust from 2-3 m (normal)
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [36, 76], dmg: 34, lunge: [[0, 5.0]], fric: 0.3, cd: 90, fb: [48, 9, 54] },
      ],
    },
    sackhound: {     // B-MKT-N02 포대 들개: dashes only along its scent line; a dodged dash leaves it sniffing, flank open
      name: '포대 들개', sheet: 'mob_sackhound', cls: 'C5Sackhound', w: 26, h: 22, hurt: [-15, -26, 30, 26], hp: 180, atk: 1, defense: 8, post: 50,
      mass: 1.2, speed: 2.2, walk: 0.9, keep: 70, sight: 200, exp: 30, coin: 12, mat: 'flesh', voice: 'bark', anims: { run: 'run' }, rest: 36,
      sniffT: 75,
      attacks: [
        // 포대 돌진: head low, a straight dash along the scent line (normal)
        { id: 'dash', anim: 'dash', range: [48, 128], ry: 6, dmg: 32, knock: 3.0, lunge: [[0, 7.0]], fric: 0.2, activeWhileFast: 2.4, cd: 60,
          cond: e => e.onLine() && !e.biteOnly, fb: [48, 9, 39] },
        // 짧은 물기: a short bite (normal)
        { id: 'bite', anim: 'bite', range: [0, 40], ry: 20, dmg: 28, lunge: [[0, 2.0]], fb: [33, 9, 39] },
      ],
    },
    netter: {       // B-MKT-N03 밧줄 투망꾼: the net (held 1 s, no damage), hauled in for the knot-knife
      name: '밧줄 투망꾼', sheet: 'mob_netter', cls: 'C5Netter', w: 14, h: 42, hp: 200, atk: 1, defense: 12, post: 60,
      speed: 1.2, walk: 0.7, keep: e => e.keepDist(), backoff: true, sight: 200, exp: 36, coin: 19, mat: 'flesh', voice: 'growl', anims: {}, rest: 40,
      keepNet: 118, keepKnife: 30, netFlight: 26, rootT: 60, yankV: 2.2, yankMin: 40, yankMax: 56, haulT: 120,
      attacks: [
        // 투망 덮기: a ring follows the knight and locks 10 ticks before the cast; inside it = held 1 s (unblockable: roll out)
        { id: 'throw', anim: 'throw', range: [96, 156], ry: 40, grade: 'unblockable', role: 'ranged', onScreen: true, ownBox: true, box: null, cd: 150,
          cond: e => e.canThrow(), onTick: throwTick, fb: [60, 9, 78] },
        // 매듭 칼: the hook knife, one diagonal cut (normal)
        { id: 'knife', anim: 'knife', range: [0, 44], dmg: 30, lunge: [[0, 2.6]], fb: [39, 9, 39] },
      ],
    },
    sealbow: {      // B-MKT-N04 인장 쇠뇌수: an aim line, a sealed bolt, a forced reload after every shot
      name: '인장 쇠뇌수', sheet: 'mob_sealbow', cls: 'C5Sealbow', w: 14, h: 44, hp: 190, atk: 1, defense: 12, post: 55,
      speed: 1.0, walk: 0.6, keep: 140, backoff: true, sight: 210, sightY: 60, exp: 36, coin: 19, mat: 'flesh', voice: 'growl', anims: {}, rest: 30,
      reloadT: 60, aimR: 186, role: 'ranged',
      attacks: [
        // 인장 볼트: on screen, within 7 m, a clear level line; the aim line locks 14 ticks before the shot (normal)
        { id: 'shot', anim: 'aim', range: [40, 178], ry: 24, dmg: 34, onScreen: true, lockFace: 14, cond: e => e.clearShot(), next: 'reload',
          proj: { kind: 'bolt', speed: 6, dmg: 34, life: 60, sheet: 'fx_c5', anim: 'sealbolt' }, onTick: aimTick, fb: [57, 9, 39] },
        // 장전 발차기: one kick at a knight who comes close, then the reload (normal)
        { id: 'kick', anim: 'kick', range: [0, 34], dmg: 24, knock: 3.6, role: 'melee', cd: 120, next: 'reload', fb: [42, 9, 60] },
      ],
    },

    // ================================================================ B-MKT-B01 밀매 감시관 (site boss; BC.Warden)
    warden: {
      name: '밀매 감시관', short: '감시관', sheet: 'boss_warden', cls: 'Warden', w: 20, h: 56, hp: 2800, atk: 1, defense: 16, post: 240, poise: 2, mass: 4,
      speed: 1.0, walk: 0.7, keep: 44, sight: 900, sightY: 300, boss: true, exp: 420, coin: 220, mat: 'armor', corpse: 1e9, grace: 30, rest: 40,
      breakT: 120, parryStagger: true, parryT: 36, dmgBar: 44, sideZone: 8, anims: {},
      attacks: [
        // 두 짐표: two taps on the tags on his chest, two cuts (normal; the quick second cut is the lighter one)
        { id: 'tags', anim: 'tags', range: [0, 60], dmgs: [26, 18], lungeEach: [0, 2.4], rest: 70, w: 1.0, fbHits: [[48, 57], [65, 74]], fbTotal: 113 },
        // 사슬 송장: the chain thrown along the floor, the cleaver on its end (heavy; it stops at a barrier)
        { id: 'chain', anim: 'chain', range: [24, 142], dmg: 46, grade: 'heavy', knock: 3.4, ownBox: true, box: e => e.chainBox(), cd: 150, w: 1.0,
          cond: e => e.chainRoom(), fb: [72, 9, 72] },
        // 회계 없는 처분 (phase 2): the cleaver in both hands, one forward chop (heavy)
        { id: 'chop', anim: 'chop', phase: 2, range: [0, 54], dmg: 54, grade: 'heavy', knock: 4.0, lunge: [[-4, 2.6]], cd: 120, w: 1.4, fb: [66, 9, 84] },
      ],
    },
  });

  // bossbot entry (tools/test/bossbot.js)
  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    warden: { room: 'arena_c5_warden', start: w => BC.C5.startWarden(w), boss: w => w.findTag('warden'), won: w => !!w.game.flags.warden_down },
  });
})(typeof window !== 'undefined' ? window : globalThis);
