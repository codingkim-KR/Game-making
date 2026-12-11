/* Enemy definitions for the prologue (K-PAL training yard) and chapter 1 (K-GAT, the Grey Gate).
   Numbers follow MJ's design data (monsters.json / bosses.json): windup / active / recovery seconds ×60
   are the fallback timings `fb` (the sprite sheet's own frame timing wins once the art exists), damage is
   MJ's damage (def.atk = 1), hp / exp / coins are scaled to this game's hero (ATK 20, HP 120).
   Behaviour lives in js/sim/bosses.js (BC.Mob and the boss classes); `cls` is resolved at spawn time. */
'use strict';
(function (root) {
  const BC = root.BC;
  const sign = BC.sign;

  // deserters fall back behind a shield-bearer after one cut, but only when there is one behind them
  function regroupNext(e) {
    const al = e.ally('shield', 150, -sign(e.dx()));
    if (al) { e.regroupTo = al; return 'regroup'; }
    return 'chase';
  }
  // hounds take turns: when one commits, the others hold for 1.5 s
  function houndTurns(e) {
    for (const o of e.world.ents) if (o !== e && o.kind === 'hound' && !o.dead && o.state !== 'dead') o.cd = Math.max(o.cd, 90);
  }
  // Morg's stomp shadows
  function shadow(e, off, w, life) {
    e.world.spawn({ t: 'marker', life: life, w: w }, e.b.x + e.face * off, e.b.y);
  }

  Object.assign(BC.ENEMIES, {
    // ================================================================ K-PAL training yard (non-lethal)
    cadet: {   // K-PAL-N01 청색띠 검술 후보
      name: '청색띠 후보생', sheet: 'mob_cadet', cls: 'Mob', w: 14, h: 44, hp: 70, atk: 1, defense: 0, post: 30,
      speed: 1.4, walk: 0.7, walkFar: 58, keep: 44, sight: 150, exp: 0, coin: 0, mat: 'flesh', nonlethal: true, corpse: 1e9,
      deathAnim: 'yield', afterStagger: 'backstep', anims: {}, rest: 34,
      attacks: [
        { id: 'slash', anim: 'slash', range: [0, 50], dmg: 10, box: [4, -42, 38, 30], lunge: [[0, 3.0]], fb: [39, 11, 42] },
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [30, 74], dmg: 10, box: [6, -34, 46, 10], lunge: [[0, 4.2]], fb: [48, 11, 42], cd: 90 },
      ],
    },
    drill: {   // K-PAL-N02 방패 교범병: blocks from the front; after two blocked hits it opens up and shoves
      name: '방패 교범병', sheet: 'mob_drill', cls: 'Mob', w: 18, h: 48, hp: 90, atk: 1, defense: 4, post: 50, poise: 1, mass: 1.5,
      speed: 0.9, walk: 0.6, keep: 34, turnDelay: 40, sight: 150, exp: 0, coin: 0, mat: 'wood', nonlethal: true, corpse: 1e9,
      deathAnim: 'yield', guard: { counter: 2 }, anims: {}, rest: 40,
      attacks: [
        { id: 'bash', anim: 'bash', counter: true, range: [0, 50], dmg: 11, grade: 'heavy', box: [6, -50, 34, 48], lunge: [[0, 2.6]], fb: [54, 12, 60] },
        { id: 'club', anim: 'club', range: [0, 50], dmg: 10, box: [4, -46, 36, 32], fb: [36, 11, 42] },
      ],
    },
    target: {  // K-PAL-N03 구리 자동 표적: winds up only when the knight is close; after two swings shows its lock
      name: '구리 자동 표적', sheet: 'mob_target', cls: 'Mob', w: 18, h: 44, hp: 60, atk: 1, defense: 0, post: 40, poise: 2, mass: 99,
      speed: 0, keep: 0, immobile: true, sight: 76, sightY: 40, exp: 0, coin: 0, mat: 'metal', nonlethal: true, revive: 240,
      exposedMul: 2, grace: 30, rest: 24, anims: {},
      attacks: [
        { id: 'spin', anim: 'spin', anySide: true, range: [0, 62], dmg: 8, ownBox: false, box: [-42, -42, 84, 20], fb: [60, 11, 42], next: e => e.swings >= 2 ? 'exposed' : 'chase' },
        { id: 'sweep', anim: 'sweep', anySide: true, range: [0, 70], dmg: 8, box: [-46, -16, 92, 16], fb: [66, 11, 42], next: e => e.swings >= 2 ? 'exposed' : 'chase' },
      ],
    },

    // ================================================================ K-GAT, the Grey Gate
    deserter: {   // K-GAT-N01 급료 탈주검: alone he goes for the big thrust; with a shield behind him he cuts and falls back
      name: '급료 탈주검', sheet: 'mob_deserter', cls: 'Mob', w: 14, h: 44, hp: 110, atk: 1, defense: 10, post: 40,
      speed: 1.5, walk: 0.8, keep: 38, sight: 170, exp: 22, coin: 11, mat: 'flesh', anims: {}, rest: 30,
      attacks: [
        { id: 'slash', anim: 'slash', range: [0, 52], dmg: 20, box: [4, -42, 40, 30], lunge: [[0, 3.2]], fb: [39, 11, 42], w: e => e.alone() ? 0.6 : 1.4, next: regroupNext },
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [30, 76], dmg: 22, box: [6, -34, 50, 10], lunge: [[0, 5.0]], fb: [54, 11, 60], w: e => e.alone() ? 1.6 : 0.4, cd: 70 },
      ],
    },
    spear: {      // K-GAT-N02 방책 창잡이: holds spear distance; walks with the spear lowered when far; slow to turn
      name: '방책 창잡이', sheet: 'mob_spear', cls: 'Mob', w: 14, h: 46, hp: 110, atk: 1, defense: 10, post: 45,
      speed: 1.3, walk: 0.6, walkFar: 150, keep: 60, backoff: true, turnDelay: 48, sight: 190, exp: 22, coin: 11, mat: 'flesh', anims: {}, rest: 34,
      backV: 2.0,
      attacks: [
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [34, 80], dmg: 22, box: [-6, -36, 82, 12], lunge: [[0, 3.0]], fb: [57, 11, 42], next: e => e.rng() < 0.5 ? 'backstep' : 'chase' },
        { id: 'sweep', anim: 'sweep', range: [0, 62], dmg: 16, box: [-10, -26, 72, 26], fb: [45, 11, 42], w: e => Math.abs(e.dx()) < 40 ? 1.6 : 0.5 },
      ],
    },
    xbow: {       // K-GAT-N03 성루 쇠뇌수: never shoots from off screen; always the full reload; one elbow when crowded
      name: '성루 쇠뇌수', sheet: 'mob_xbow', cls: 'Mob', w: 14, h: 44, hp: 80, atk: 1, defense: 5, post: 30,
      speed: 0.9, walk: 0.6, keep: 150, backoff: true, leash: 140, sight: 230, sightY: 150, exp: 22, coin: 11, mat: 'flesh', role: 'ranged', anims: {}, rest: 20,
      reloadT: 84,
      attacks: [
        { id: 'shot', anim: 'aim', range: [56, 232], ry: 150, onScreen: true, dmg: 24, fb: [78, 11, 42], proj: { kind: 'bolt', speed: 6, aim: true, dmg: 24, life: 120 }, next: 'reload' },
        { id: 'elbow', anim: 'elbow', range: [0, 40], dmg: 14, box: [4, -42, 30, 28], lunge: [[0, 2.2]], fb: [42, 11, 42], cd: 300, role: 'melee' },
      ],
    },
    shield: {     // K-GAT-N04 군량 방패병: blocks frontal hits; advances only with a crossbow behind it; a broken shield stays broken
      name: '군량 방패병', sheet: 'mob_shield', cls: 'Mob', w: 18, h: 54, hp: 150, atk: 1, defense: 12, post: 60, poise: 1, mass: 1.6,
      speed: 1.0, walk: 0.45, keep: 38, sight: 160, exp: 30, coin: 14, mat: 'armor', guard: { breaks: true, counter: 3 }, anims: {}, rest: 40,
      breakT: 120,
      advance: e => !!e.shieldBroken || !!e.ally('xbow', 220, -sign(e.dx())),
      attacks: [
        { id: 'bash', anim: 'bash', counter: true, range: [0, 50], dmg: 23, grade: 'heavy', knock: 3.6, box: [6, -54, 38, 52], lunge: [[0, 3.0]], fb: [60, 11, 66], cond: e => !e.shieldBroken },
        { id: 'smash', anim: 'smash', range: [10, 62], dmg: 25, grade: 'heavy', box: [14, -72, 36, 72], lunge: [[0, 1.6]], fb: [66, 11, 78], w: e => e.shieldBroken ? 2 : 0.7 },
      ],
    },
    hound: {      // K-GAT-N05 쐐기 공성개: wedge charge (drags its armour to stop); shakes its mane at both sides
      name: '쐐기 공성개', sheet: 'mob_hound', cls: 'Mob', w: 26, h: 24, hp: 90, atk: 1, defense: 5, post: 35, mass: 0.9,
      speed: 2.3, walk: 1.0, keep: 66, sight: 200, exp: 20, coin: 6, mat: 'flesh', voice: 'bark', anims: { run: 'run' }, rest: 36,
      onAttack: houndTurns,
      attacks: [
        { id: 'charge', anim: 'charge', range: [44, 122], dmg: 22, grade: 'heavy', knock: 3.4, box: [6, -26, 32, 24], lunge: [[0, 6.5]], fric: 0.18, activeWhileFast: 2.2, fb: [54, 11, 66], track: 0.8, trackTo: 70 },
        { id: 'shake', anim: 'shake', anySide: true, range: [0, 38], dmg: 16, box: [-30, -34, 60, 30], fb: [48, 11, 42] },
      ],
    },
    crawler: {    // K-GAT-N06 경계 가시등: lies hidden in the culvert, 1.1 s of warning, waits 1.25 s after the knight lands
      name: '경계 가시등', sheet: 'mob_crawler', cls: 'Mob', w: 28, h: 24, hp: 120, atk: 1, defense: 8, post: 45, mass: 1.2,
      speed: 1.5, walk: 0.8, keep: 56, turnDelay: 30, sight: 200, exp: 30, coin: 12, mat: 'flesh', voice: 'snarl', anims: {}, rest: 36,
      startState: 'lurk', ambushR: 100, signalT: 66, landWait: 75,
      attacks: [
        { id: 'pounce', anim: 'pounce', range: [44, 112], dmg: 23, box: [0, -28, 36, 28], hop: [[0, -4.0, 3.8]], fb: [66, 11, 42] },
        { id: 'spines', anim: 'spines', behind: true, range: [0, 70], dmg: 20, grade: 'heavy', box: [-66, -40, 62, 40], fb: [54, 11, 60] },
      ],
    },

    // ================================================================ bosses
    rowen_spar: {   // K-PAL-B01 로웬 — 첫 서약의 대련 (non-lethal; see BC.RowenSpar)
      name: '로웬 · 첫 서약의 대련', short: '로웬', sheet: 'rowen', cls: 'RowenSpar', w: 14, h: 46, hp: 680, atk: 1, defense: 8, post: 150, poise: 2, mass: 3,
      speed: 1.7, walk: 0.9, keep: 46, sight: 400, sightY: 200, boss: true, nonlethal: true, exp: 120, coin: 0, mat: 'armor', grace: 30, rest: 26,
      parryStagger: true, parryT: 40, anims: {},
      attacks: [
        { id: 'slash', anim: 'slash', range: [0, 58], dmg: 21, box: [4, -44, 46, 32], lunge: [[0, 3.2]], fb: [45, 11, 42] },
        { id: 'thrust', anim: 'thrust', kind: 'thrust', range: [40, 104], ry: 64, dmg: 23, ownBox: true,
          box: e => e.p && e.p.b.y < e.b.y - 24 ? [6, -88, 60, 52] : [6, -36, 60, 12], lunge: [[0, 5.6]], fb: [51, 11, 42] },
        { id: 'double', anim: 'double', phase: 2, range: [0, 74], dmgs: [16, 18], box: [4, -46, 48, 34], fbHits: [[48, 56], [75, 83]], fbTotal: 155, lungeEach: [0, 2.8] },
        { id: 'sweep_low', anim: 'sweep_low', phase: 2, range: [0, 80], dmg: 18, box: [-4, -16, 78, 16], lunge: [[0, 3.0]], fb: [60, 11, 66] },
      ],
    },
    morg: {         // K-GAT-B01 모르그 — 버려진 공성수 (see BC.Morg)
      name: '모르그 · 버려진 공성수', short: '모르그', sheet: 'boss_morg', cls: 'Morg', w: 190, h: 100, hp: 1650, atk: 1, defense: 15, post: 200, poise: 2, mass: 12,
      speed: 0.6, walk: 0.6, sight: 900, sightY: 300, boss: true, big: true, exp: 264, coin: 165, mat: 'flesh', voice: 'roar', corpse: 1e9, grace: 20, rest: 40,
      dmgCharge: 48, dmgDebris: 38, dmgLeap: 40, anims: {},
      attacks: [
        { id: 'stomp', anim: 'stomp', range: [0, 9999], dmg: 34, grade: 'unblockable', ownBox: true, box: [44, -40, 76, 40], fb: [66, 11, 78],
          teleAt: e => [e.b.x + e.face * 82, e.b.y - 4], onStart: e => shadow(e, 82, 70, 66) },
        { id: 'stomp_belly', anim: 'stomp', range: [0, 9999], dmg: 30, grade: 'unblockable', ownBox: true, box: [-64, -34, 128, 34], fb: [66, 11, 78],
          teleAt: e => [e.b.x, e.b.y - 4], onStart: e => shadow(e, 0, 120, 66) },
        { id: 'debris', anim: 'debris', phase: 2, range: [0, 9999], fb: [90, 40, 84], cd: 260, ownBox: true, box: null, onTick: (e, t, a) => e.debrisTick(t, a) },
        { id: 'tail', anim: 'tail', phase: 2, behind: true, range: [0, 9999], dmg: 36, grade: 'heavy', ownBox: true, box: [-204, -34, 124, 34], fb: [66, 11, 78], cd: 120 },
        // phase 3: the harness line is gone, the tail swing is shorter
        { id: 'tail3', anim: 'tail', phase: 3, behind: true, range: [0, 9999], dmg: 36, grade: 'heavy', ownBox: true, box: [-178, -34, 96, 34], fb: [66, 11, 78], cd: 120 },
      ],
    },
    raul: {         // K-GAT-B02 라울 — 회색문의 지휘관 (see BC.Raul)
      name: '라울 · 회색문의 지휘관', short: '라울', sheet: 'boss_raul', sheet2: 'boss_raul2', cls: 'Raul', w: 14, h: 48, hp: 1500, atk: 1, defense: 10, post: 160, poise: 2, mass: 3,
      speed: 1.5, walk: 0.75, sight: 900, sightY: 300, boss: true, exp: 300, coin: 180, mat: 'armor', corpse: 1e9, grace: 20, rest: 28,
      parryStagger: true, parryT: 40, dmgLines: 38, anims: {},
      attacks: [
        { id: 'slash', anim: 'slash', range: [0, 70], dmg: 34, box: [4, -46, 50, 34], lunge: [[0, 3.4]], fb: [42, 11, 42] },
        { id: 'shove', anim: 'shove', range: [0, 62], dmg: 30, grade: 'heavy', knock: 4.5, box: [6, -46, 34, 40], lunge: [[0, 3.8]], fb: [54, 11, 60] },
        { id: 'plant', anim: 'plant', phase: 2, range: [0, 9999], fb: [81, 11, 72], cd: 300, ownBox: true, box: null, turn: false,
          onStart: (e, a) => e.plantStart(a), onTick: (e, t, a) => e.plantTick(t, a) },
        { id: 'triple', anim: 'triple', phase: 2, range: [0, 112], dmg: 26, box: [4, -46, 48, 34], fbHits: [[51, 58], [69, 76], [87, 94]], fbTotal: 184, lungeEach: [0, 2.6] },
        { id: 'rising', anim: 'rising', phase: 3, range: [0, 112], dmg: 40, grade: 'heavy', box: [4, -72, 46, 72], lunge: [[0, 3.4]], fb: [60, 11, 78] },
        { id: 'salute_thrust', anim: 'salute_thrust', kind: 'thrust', phase: 3, range: [0, 170], dmg: 44, grade: 'heavy', ownBox: true, box: [6, -34, 40, 10],
          lunge: [[0, 7.6]], fric: 0.2, activeWhileFast: 3, lockFace: 12, fb: [84, 11, 108], cd: 260 },
        // phase 4 "깃발 없는 지휘" (MJ stage-4 addition): the flag lies across the boards; the closed side erupts,
        // the salute dash runs only along the open side (white mark = where it ends). Parried: 2 s on one knee.
        { id: 'command', anim: 'salute_thrust', kind: 'thrust', phase: 4, range: [0, 9999], dmg: 43, ownBox: true, box: [6, -34, 40, 10],
          lunge: [[0, 8.0]], fric: 0.16, activeWhileFast: 3, turn: false, fb: [84, 24, 120], onStart: (e, a) => e.commandStart(a) },
      ],
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
