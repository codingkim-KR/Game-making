/* Animation lookup: (sheet, anim, ticks) -> atlas frame name. */
'use strict';
(function (root) {
  const BC = root.BC;
  const cache = {};
  function sheetData(sheet) {
    return (BC.ANIM_KNIGHTS && BC.ANIM_KNIGHTS[sheet]) || (BC.ANIM_MOBS && BC.ANIM_MOBS[sheet]) || null;
  }
  BC.sheetData = sheetData;
  BC.frameOf = function (sheet, anim, t) {
    const key = sheet + '|' + anim;
    let c = cache[key];
    if (!c) {
      const sd = sheetData(sheet);
      const an = sd && (sd.anims[anim] || sd.anims.idle);
      if (!an) return null;
      const ends = []; let s = 0;
      for (const f of an.frames) { s += f[1]; ends.push(s); }
      c = cache[key] = { names: an.frames.map(f => f[0]), ends, total: s, loop: an.loop };
    }
    let tt = t;
    if (c.loop) tt = t % c.total; else if (tt >= c.total) return c.names[c.names.length - 1];
    for (let i = 0; i < c.ends.length; i++) if (tt < c.ends[i]) return c.names[i];
    return c.names[c.names.length - 1];
  };
})(typeof window !== 'undefined' ? window : globalThis);
