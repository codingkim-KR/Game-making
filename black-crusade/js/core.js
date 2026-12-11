/* 검은 성전 — shared core: namespace, constants, small math helpers.
   Everything under js/sim and js/data runs in the browser and in Node (tools/test). */
'use strict';
(function (root) {
  const BC = root.BC = root.BC || {};
  BC.T = 16;              // tile size (art px)
  BC.VW = 480; BC.VH = 270; // view size (art px)
  BC.HZ = 60;             // simulation ticks per second

  BC.clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  BC.lerp = (a, b, t) => a + (b - a) * t;
  BC.approach = (v, target, step) => v < target ? Math.min(v + step, target) : Math.max(v - step, target);
  BC.sign = v => v > 0 ? 1 : v < 0 ? -1 : 0;
  BC.dist = (ax, ay, bx, by) => Math.hypot(ax - bx, ay - by);

  // deterministic RNG (mulberry32)
  BC.rng = function (seed) {
    let a = seed >>> 0;
    const f = function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    f.range = (lo, hi) => lo + (hi - lo) * f();
    f.int = (lo, hi) => lo + Math.floor((hi - lo + 1) * f());
    f.pick = arr => arr[Math.floor(f() * arr.length)];
    return f;
  };

  // axis-aligned boxes: [x, y, w, h] with x,y = top-left
  BC.overlap = (a, b) => a[0] < b[0] + b[2] && b[0] < a[0] + a[2] && a[1] < b[1] + b[3] && b[1] < a[1] + a[3];

  // registries filled by data files
  BC.ROOMS = BC.ROOMS || {};
  BC.ENEMIES = BC.ENEMIES || {};
  BC.STORY = BC.STORY || {};
})(typeof window !== 'undefined' ? window : globalThis);
