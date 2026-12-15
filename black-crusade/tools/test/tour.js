// Room tour: screenshots of every room (or the given ones) at several camera positions.
// usage: node tools/test/tour.js [room,room,...] [outdir] [--story]
//   needs the dev server on http://127.0.0.1:8765 (python3 -m http.server 8765 in black-crusade/)
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const want = process.argv[2] && process.argv[2] !== 'all' ? process.argv[2].split(',') : null;
  const out = process.argv[3] || '/tmp/look/tour';
  const keepStory = process.argv.includes('--story');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
  const logs = [];
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') logs.push(m.type() + ': ' + m.text()); });
  page.on('pageerror', e => logs.push('ERR: ' + e.message));
  await page.goto('http://127.0.0.1:8765/index.html?nosave');
  await page.waitForTimeout(2500);
  const rooms = want || await page.evaluate(() => Object.keys(window.__BC.ROOMS).filter(k => k !== 'test'));
  for (const id of rooms) {
    await page.goto('http://127.0.0.1:8765/index.html?nosave&room=' + id);
    await page.waitForTimeout(2600);
    await page.mouse.click(480, 270);
    const info = await page.evaluate((keep) => {
      const BC = window.__BC, g = BC.game;
      if (!g || !g.world || !g.world.room) return null;
      const ui = BC.phaser.scene.getScene('UI');
      if (!keep && ui && ui.story) ui.endStory();
      const r = g.world.room;
      return { pw: r.pw, ph: r.ph, w: r.w, h: r.h };
    }, keepStory);
    if (!info) { logs.push('no world for ' + id); continue; }
    const n = Math.max(1, Math.ceil(info.pw / 480));
    const xs = [];
    for (let i = 0; i < n; i++) xs.push(Math.min(info.pw - 20, 240 + i * 480));
    let k = 0;
    for (const x of xs) {
      await page.evaluate((x) => {
        const BC = window.__BC, g = BC.game, w = g.world, p = w.player, r = w.room, T = BC.T;
        const ui = BC.phaser.scene.getScene('UI');
        if (ui && ui.story && !window.__keepStory) ui.endStory();
        const cx = Math.floor(x / T);
        // choose the standing spot in this column closest to the player's current height
        let best = null;
        for (let row = 1; row < r.h; row++) {
          const here = r.get(cx, row - 1), below = r.get(cx, row);
          if (!r.solid(cx, row - 1) && !r.solid(cx, row - 2) && !r.solid(cx, row - 3) && (r.solid(cx, row) || below === BC.TILE.PLAT)) {
            const y = row * T;
            if (best == null || Math.abs(y - p.b.y) < Math.abs(best - p.b.y)) best = y;
          }
        }
        p.b.x = x; if (best != null) p.b.y = best; p.b.vx = 0; p.b.vy = 0;
      }, x);
      await page.waitForTimeout(900);
      await page.screenshot({ path: `${out}/${id}_${k}.png` });
      k++;
    }
  }
  console.log(logs.slice(0, 60).join('\n'));
  await browser.close();
})();
