/* Bakes one room's terrain into a canvas texture from the region's material crops:
   face texture on solid tiles, a stone cap on walkable tops, beams for one-way platforms,
   1px outlines, and depth bands (distance from open space, posterised, dithered edges) in thick solids. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

  function img(scene, key) { return scene.textures.exists(key) ? scene.textures.get(key).getSourceImage() : null; }

  BC.bakeTerrain = function (scene, room, rid, key) {
    const W = room.pw, H = room.ph, w = room.w, h = room.h;
    const meta = scene.cache.json.get('reg_' + rid) || {};
    const deep = meta.deep || [20, 22, 30];
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const g = cv.getContext('2d'); g.imageSmoothingEnabled = false;
    const S = BC.TILE;
    const solid = (x, y) => { const v = room.get(x, y); return v === S.SOLID || v === S.BREAK || v === S.CRUMB; };
    const face = img(scene, 'reg_' + rid + '_face');
    const cap = img(scene, 'reg_' + rid + '_cap');
    const plat = img(scene, 'reg_' + rid + '_plat');
    // 1. face texture
    if (face) {
      g.fillStyle = g.createPattern(face, 'repeat');
    } else g.fillStyle = '#555a66';
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const v = room.t[y * w + x];
      if (v === S.SOLID || v === S.CRUMB) g.fillRect(x * T, y * T, T, T);
    }
    // 2. depth: pixel distance from open space inside solids (two-pass chamfer transform), posterised into
    //    bands that follow the shape (clean contours instead of soft blobs); 4 px Bayer-dithered transitions
    const mask = new Uint8Array(W * H);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (solid(x, y)) for (let yy = y * T; yy < y * T + T; yy++) mask.fill(1, yy * W + x * T, yy * W + x * T + T);
    const dt = new Float32Array(W * H);
    for (let i = 0; i < W * H; i++) dt[i] = mask[i] ? 1e4 : 0;
    const R2 = 1.414;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = y * W + x; if (!mask[i]) continue;
      let d = dt[i];
      if (x > 0 && dt[i - 1] + 1 < d) d = dt[i - 1] + 1;
      if (y > 0) {
        if (dt[i - W] + 1 < d) d = dt[i - W] + 1;
        if (x > 0 && dt[i - W - 1] + R2 < d) d = dt[i - W - 1] + R2;
        if (x < W - 1 && dt[i - W + 1] + R2 < d) d = dt[i - W + 1] + R2;
      }
      dt[i] = d;
    }
    for (let y = H - 1; y >= 0; y--) for (let x = W - 1; x >= 0; x--) {
      const i = y * W + x; if (!mask[i]) continue;
      let d = dt[i];
      if (x < W - 1 && dt[i + 1] + 1 < d) d = dt[i + 1] + 1;
      if (y < H - 1) {
        if (dt[i + W] + 1 < d) d = dt[i + W] + 1;
        if (x < W - 1 && dt[i + W + 1] + R2 < d) d = dt[i + W + 1] + R2;
        if (x > 0 && dt[i + W - 1] + R2 < d) d = dt[i + W - 1] + R2;
      }
      dt[i] = d;
    }
    const BANDS = meta.depthBands || [17, 30, 46], DARK = [0, 0.4, 0.66, 0.86], TW = 4;
    const im = g.getImageData(0, 0, W, H), P = im.data;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = y * W + x; if (!mask[i]) continue;
      const d = dt[i];
      if (d < BANDS[0]) continue;
      const th = (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16;
      let L = 0;
      for (let k = 0; k < BANDS.length; k++) {
        const b0 = BANDS[k];
        if (d >= b0 + TW) L = k + 1;
        else { if (d >= b0 && (d - b0) / TW > th) L = k + 1; break; }
      }
      if (!L) continue;
      const a = DARK[L], j = i * 4;
      P[j] = P[j] * (1 - a) + deep[0] * a; P[j + 1] = P[j + 1] * (1 - a) + deep[1] * a; P[j + 2] = P[j + 2] * (1 - a) + deep[2] * a;
    }
    g.putImageData(im, 0, 0);
    // 3. outlines (1px, on the solid side) + side shading
    const ol = 'rgb(' + deep.map(c => Math.max(0, c - 10)).join(',') + ')';
    g.fillStyle = ol;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      if (!solid(x, y)) continue;
      const X = x * T, Y = y * T;
      if (!solid(x, y - 1)) g.fillRect(X, Y, T, 1);
      if (!solid(x, y + 1)) g.fillRect(X, Y + T - 1, T, 1);
      if (!solid(x - 1, y)) g.fillRect(X, Y, 1, T);
      if (!solid(x + 1, y)) g.fillRect(X + T - 1, Y, 1, T);
    }
    // under-ceiling shadow (open tile below a solid one)
    g.fillStyle = 'rgba(' + deep.join(',') + ',0.35)';
    for (let y = 1; y < h; y++) for (let x = 0; x < w; x++) if (!solid(x, y) && solid(x, y - 1)) g.fillRect(x * T, y * T, T, 3);
    // 4. caps on exposed tops (runs), lip rises 2px above the surface
    if (cap) {
      const cw = cap.width, ch = cap.height;
      for (let y = 0; y < h; y++) {
        let x = 0;
        while (x < w) {
          if (solid(x, y) && !solid(x, y - 1) && room.get(x, y) !== S.BREAK) {
            let x1 = x; while (x1 < w && solid(x1, y) && !solid(x1, y - 1) && room.get(x1, y) !== S.BREAK) x1++;
            const X0 = x * T, X1 = x1 * T;
            let off = ((x * 37 + y * 11) % cw);
            for (let X = X0; X < X1;) {
              const sw = Math.min(cw - off, X1 - X);
              g.drawImage(cap, off, 0, sw, ch, X, y * T - 2, sw, ch);
              X += sw; off = 0;
            }
            // outline ends of the cap
            g.fillStyle = ol;
            g.fillRect(X0 - 1, y * T - 2, 1, ch); g.fillRect(X1, y * T - 2, 1, ch);
            g.fillRect(X0, y * T - 3, X1 - X0, 1);
            x = x1;
          } else x++;
        }
      }
    }
    // 5. one-way platforms
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      if (room.get(x, y) !== S.PLAT) continue;
      const X = x * T, Y = y * T;
      if (plat) {
        const sx = (x * 16) % Math.max(1, plat.width - T);
        g.drawImage(plat, sx, 0, T, plat.height, X, Y, T, plat.height);
      } else { g.fillStyle = '#7a5a34'; g.fillRect(X, Y, T, 5); }
      g.fillStyle = ol; g.fillRect(X, Y - 1, T, 1); g.fillRect(X, Y + (plat ? plat.height : 5), T, 1);
      if (room.get(x - 1, y) !== S.PLAT) g.fillRect(X - 1, Y - 1, 1, (plat ? plat.height : 5) + 2);
      if (room.get(x + 1, y) !== S.PLAT) g.fillRect(X + T, Y - 1, 1, (plat ? plat.height : 5) + 2);
    }
    // 6. spikes
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      if (room.get(x, y) !== S.SPIKE) continue;
      const X = x * T, Y = y * T;
      for (let k = 0; k < 4; k++) {
        const sx = X + k * 4;
        g.fillStyle = ol; g.beginPath(); g.moveTo(sx - 0.5, Y + T); g.lineTo(sx + 2, Y + 5); g.lineTo(sx + 4.5, Y + T); g.fill();
        g.fillStyle = '#9aa0a8'; g.beginPath(); g.moveTo(sx + 0.5, Y + T); g.lineTo(sx + 2, Y + 7); g.lineTo(sx + 3.5, Y + T); g.fill();
        g.fillStyle = '#d8dde0'; g.fillRect(sx + 2, Y + 8, 1, 3);
      }
    }
    // breakable walls: cracked look
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      if (room.get(x, y) !== S.BREAK) continue;
      const X = x * T, Y = y * T;
      if (face) { g.drawImage(face, (x * 16) % Math.max(1, face.width - T), (y * 16) % Math.max(1, face.height - T), T, T, X, Y, T, T); }
      g.fillStyle = ol;
      g.fillRect(X + 3, Y + 4, 1, 5); g.fillRect(X + 4, Y + 8, 4, 1); g.fillRect(X + 9, Y + 9, 1, 4); g.fillRect(X + 11, Y + 2, 1, 4);
    }
    if (scene.textures.exists(key)) scene.textures.remove(key);
    scene.textures.addCanvas(key, cv);
    return key;
  };
})(typeof window !== 'undefined' ? window : globalThis);
