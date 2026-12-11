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
  BC.MOVES = {
    long: {
      a1: { anim: 'a1', dmg: 1.0, post: 0.6, box: [2, -42, 38, 34], lunge: [[5, 2.6]], chain: 'a2', chainAt: 8, cancel: 10, res: 5, stop: 3, knock: 1.6 },
      a2: { anim: 'a2', dmg: 1.0, post: 0.6, box: [0, -62, 36, 54], lunge: [[5, 2.4]], chain: 'a3', chainAt: 8, cancel: 10, res: 5, stop: 3, knock: 1.6 },
      a3: { anim: 'a3', dmg: 1.35, post: 1.0, box: [4, -64, 42, 64], lunge: [[8, 3.6]], cancel: 16, res: 6, stop: 5, knock: 3.0, heavyHit: true },
      air1: { anim: 'air1', dmg: 0.9, post: 0.5, box: [2, -42, 38, 36], chain: 'air2', chainAt: 6, cancel: 10, res: 5, stop: 3, knock: 1.4, air: true },
      air2: { anim: 'air2', dmg: 0.9, post: 0.5, box: [0, -62, 36, 54], cancel: 10, res: 5, stop: 3, knock: 1.4, air: true },
      up: { anim: 'up', dmg: 1.0, post: 0.6, box: [-14, -82, 36, 50], cancel: 11, res: 5, stop: 3, knock: 1.0, launch: -3.5 },
      down: { anim: 'down', dmg: 1.1, post: 0.6, box: [-13, -8, 26, 30], cancel: 12, res: 5, stop: 3, knock: 0.5, air: true, pogo: true },
      heavy: { anim: 'heavy', dmg: 1.8, post: 1.8, box: [4, -48, 46, 44], lunge: [[14, 4.2]], cancel: 22, res: 8, stop: 6, knock: 4.0, heavyHit: true, chargeFrom: 1 },
      release: { anim: 'release', dmg: 2.4, post: 2.6, box: [4, -50, 54, 48], lunge: [[1, 6.5]], cancel: 16, res: 8, stop: 7, knock: 5.0, heavyHit: true },
      counter: { anim: 'a3', dmg: 1.7, post: 2.0, box: [4, -64, 44, 64], lunge: [[8, 4.0]], cancel: 16, res: 6, stop: 7, knock: 4.0, heavyHit: true },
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
