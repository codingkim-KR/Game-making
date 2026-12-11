/* Weapon forms and attack moves.  Timing comes from the baked animation frames
   (BC.ANIM_KNIGHTS); boxes are [x, y, w, h] relative to the feet, facing right (y up = negative). */
'use strict';
(function (root) {
  const BC = root.BC;

  BC.WEAPONS = {
    long:   { name: '직검', dmg: 1.0, post: 10, parry: 8, parryHeavy: false, speed: 1.0, desc: '균형 잡힌 기본 형태. 패링 여유가 가장 넓다.' },
    great:  { name: '대검', dmg: 1.6, post: 22, parry: 6, parryHeavy: true,  speed: 0.8, desc: '느리지만 자세를 크게 무너뜨린다. 강타도 받아낸다.' },
    rapier: { name: '세검', dmg: 0.6, post: 5,  parry: 6, parryHeavy: false, speed: 1.3, desc: '빠른 찌르기와 공중 기동. 방어 효율은 낮다.' },
  };

  // per form: move id -> props. anim = animation name in that form's sheet.
  //  dmg/post: multipliers of the form's base. lunge: [[tick, vx], ...] ground impulses.
  //  chain: next combo move, chainAt: earliest tick a buffered press continues the combo
  //  cancel: tick from which dodge/jump/parry may interrupt the recovery
  //  box: the exported blade box of the anim (BC.ANIM_KNIGHTS[sheet].anims[anim].box, the blade over
  //  the active frames incl. the second half of the swing into them) grown by 3 px, at least 12 px
  //  tall, starting at the body front (x 2) for forward moves and reaching down to y -24 on ground
  //  forward moves; pogo (down) boxes stay a gameplay box under the feet.
  //  Ticks (total / active) per form come from the sheets: long a1 18/5-7, great a1 32/12-16,
  //  rapier a1 15/4-6 (see tools/art/build_knights.py output).
  BC.MOVES = {
    long: {
      a1: { anim: 'a1', dmg: 1.0, post: 0.6, box: [2, -40, 47, 18], lunge: [[5, 2.6]], chain: 'a2', chainAt: 8, cancel: 10, res: 5, stop: 3, knock: 1.6 },
      a2: { anim: 'a2', dmg: 1.0, post: 0.6, box: [2, -73, 29, 49], lunge: [[5, 2.4]], chain: 'a3', chainAt: 8, cancel: 10, res: 5, stop: 3, knock: 1.6 },
      a3: { anim: 'a3', dmg: 1.35, post: 1.0, box: [2, -44, 47, 37], lunge: [[8, 3.6]], cancel: 16, res: 6, stop: 5, knock: 3.0, heavyHit: true },
      air1: { anim: 'air1', dmg: 0.9, post: 0.5, box: [2, -40, 45, 15], chain: 'air2', chainAt: 6, cancel: 10, res: 5, stop: 3, knock: 1.4, air: true },
      air2: { anim: 'air2', dmg: 0.9, post: 0.5, box: [2, -75, 21, 44], cancel: 10, res: 5, stop: 3, knock: 1.4, air: true },
      up: { anim: 'up', dmg: 1.0, post: 0.6, box: [-4, -77, 23, 46], cancel: 11, res: 5, stop: 3, knock: 1.0, launch: -3.5 },
      down: { anim: 'down', dmg: 1.1, post: 0.6, box: [-13, -8, 26, 30], cancel: 12, res: 5, stop: 3, knock: 0.5, air: true, pogo: true },
      heavy: { anim: 'heavy', dmg: 1.8, post: 1.8, box: [2, -35, 52, 22], lunge: [[14, 4.2]], cancel: 22, res: 8, stop: 6, knock: 4.0, heavyHit: true, chargeFrom: 1 },
      release: { anim: 'release', dmg: 2.4, post: 2.6, box: [2, -35, 56, 39], lunge: [[1, 6.5]], cancel: 16, res: 8, stop: 7, knock: 5.0, heavyHit: true },
      counter: { anim: 'a3', dmg: 1.7, post: 2.0, box: [2, -46, 49, 40], lunge: [[8, 4.0]], cancel: 16, res: 6, stop: 7, knock: 4.0, heavyHit: true },
    },
    // 대검: two-handed, slow and committed. Big windups (a1 active from tick 12), strong lunges,
    // heavy hitstop/knockback, long recoveries (cancel late), charge = horizontal cleave.
    great: {
      a1: { anim: 'a1', dmg: 1.0, post: 0.7, box: [-2, -55, 56, 57], lunge: [[11, 3.2]], chain: 'a2', chainAt: 20, cancel: 24, res: 6, stop: 6, knock: 3.2 },
      a2: { anim: 'a2', dmg: 1.1, post: 0.8, box: [0, -77, 58, 71], lunge: [[11, 2.8]], chain: 'a3', chainAt: 22, cancel: 26, res: 6, stop: 7, knock: 3.4 },
      a3: { anim: 'a3', dmg: 1.5, post: 1.4, box: [2, -78, 55, 83], lunge: [[14, 3.8]], cancel: 34, res: 8, stop: 9, knock: 5.0, heavyHit: true },
      air1: { anim: 'air1', dmg: 0.95, post: 0.6, box: [-1, -57, 53, 57], chain: 'air2', chainAt: 12, cancel: 14, res: 5, stop: 5, knock: 2.6, air: true },
      air2: { anim: 'air2', dmg: 0.95, post: 0.6, box: [-20, -84, 63, 57], cancel: 14, res: 5, stop: 5, knock: 2.2, air: true },
      up: { anim: 'up', dmg: 1.1, post: 0.7, box: [-14, -83, 39, 56], cancel: 16, res: 5, stop: 5, knock: 1.4, launch: -4.2 },
      down: { anim: 'down', dmg: 1.2, post: 0.7, box: [-12, -10, 30, 32], cancel: 14, res: 5, stop: 5, knock: 0.8, air: true, pogo: true },
      heavy: { anim: 'heavy', dmg: 1.8, post: 2.0, box: [2, -59, 60, 40], lunge: [[18, 4.8]], cancel: 34, res: 9, stop: 9, knock: 5.5, heavyHit: true, chargeFrom: 1 },
      release: { anim: 'release', dmg: 2.4, post: 2.8, box: [2, -59, 62, 41], lunge: [[1, 7.0]], cancel: 20, res: 9, stop: 10, knock: 6.5, heavyHit: true },
      counter: { anim: 'a2', dmg: 1.9, post: 2.4, box: [0, -77, 60, 73], lunge: [[10, 3.4]], cancel: 26, res: 6, stop: 10, knock: 5.0, heavyHit: true },
    },
    // 세검: quick thrusts with almost no windup (a1 active from tick 4), a 4-hit ground chain ending in
    // a lunge, fast air thrusts, light hitstop/knockback, early cancels; charge = long lunge thrust.
    rapier: {
      a1: { anim: 'a1', dmg: 1.0, post: 0.6, box: [2, -34, 50, 12], lunge: [[2, 2.6]], chain: 'a2', chainAt: 6, cancel: 9, res: 4, stop: 2, knock: 1.0 },
      a2: { anim: 'a2', dmg: 1.0, post: 0.6, box: [2, -45, 48, 21], lunge: [[2, 2.6]], chain: 'a3', chainAt: 6, cancel: 9, res: 4, stop: 2, knock: 1.0 },
      a3: { anim: 'a3', dmg: 1.05, post: 0.7, box: [2, -57, 45, 53], lunge: [[2, 2.2]], chain: 'a4', chainAt: 8, cancel: 11, res: 4, stop: 3, knock: 1.3 },
      a4: { anim: 'a4', dmg: 1.6, post: 1.2, box: [2, -32, 56, 12], lunge: [[8, 5.2]], cancel: 20, res: 6, stop: 5, knock: 2.6, heavyHit: true },
      air1: { anim: 'air1', dmg: 0.9, post: 0.5, box: [2, -39, 46, 12], chain: 'air2', chainAt: 7, cancel: 9, res: 4, stop: 2, knock: 1.0, air: true },
      air2: { anim: 'air2', dmg: 0.9, post: 0.5, box: [2, -32, 40, 26], cancel: 9, res: 4, stop: 2, knock: 1.0, air: true },
      up: { anim: 'up', dmg: 1.0, post: 0.5, box: [-3, -77, 21, 44], cancel: 11, res: 4, stop: 2, knock: 0.8, launch: -3.8 },
      down: { anim: 'down', dmg: 1.0, post: 0.5, box: [-9, -8, 24, 30], cancel: 11, res: 4, stop: 2, knock: 0.4, air: true, pogo: true },
      heavy: { anim: 'heavy', dmg: 1.9, post: 1.6, box: [2, -32, 58, 12], lunge: [[15, 5.6]], cancel: 28, res: 7, stop: 5, knock: 3.0, heavyHit: true, chargeFrom: 1 },
      release: { anim: 'release', dmg: 2.6, post: 2.2, box: [2, -31, 59, 12], lunge: [[1, 7.5]], cancel: 16, res: 8, stop: 6, knock: 4.0, heavyHit: true },
      counter: { anim: 'a4', dmg: 2.4, post: 1.8, box: [2, -33, 58, 14], lunge: [[8, 5.6]], cancel: 20, res: 6, stop: 7, knock: 3.0, heavyHit: true },
    },
  };

  // resolve timing from the animation sheet; cached per sheet key
  const cache = {};
  BC.moveInfo = function (sheetKey, form, id) {
    const key = sheetKey + ':' + form + ':' + id;
    if (cache[key]) return cache[key];
    const mv = BC.MOVES[form] && BC.MOVES[form][id] || BC.MOVES.long[id];
    const sheet = BC.ANIM_KNIGHTS[sheetKey] || BC.ANIM_KNIGHTS.erne_long;
    const an = sheet.anims[mv.anim];
    const d = an.frames.map(f => f[1]);
    const starts = []; let t = 0;
    for (const x of d) { starts.push(t); t += x; }
    const hit = an.hit || [1, 2];
    const info = Object.assign({}, mv, { total: t, starts, act: [starts[hit[0]], hit[1] < d.length ? starts[hit[1]] : t] });
    cache[key] = info;
    return info;
  };
  BC.animTotal = function (sheetKey, name) {
    const sheet = BC.ANIM_KNIGHTS[sheetKey] || BC.ANIM_KNIGHTS.erne_long;
    const an = sheet.anims[name];
    return an ? an.frames.reduce((s, f) => s + f[1], 0) : 0;
  };
})(typeof window !== 'undefined' ? window : globalThis);
