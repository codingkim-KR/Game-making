// Browser fuzz: random key presses in every room (menus, settings and hints included), then checks the game is not stuck.
// Serve this folder first (python3 -m http.server 8765), then: node tools/test/browser_fuzz.js [rooms] [seconds per room] [seed]
// Needs Playwright with a Chromium build (npm i playwright).
const { chromium } = require('playwright');
const rooms = process.argv[2] ? process.argv[2].split(',') : ['h1','v1','v2','v3','v4','v5','f1','f2','f3','f4','l1','l2','l3'];
const SECS = +process.argv[3] || 25;
let seed = +process.argv[4] || 7;
const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
(async () => {
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  const errs = [];
  page.on('pageerror', e => errs.push('PAGEERROR: ' + e.message + ' | ' + (e.stack || '').split('\n').slice(1, 3).join(' | ')));
  page.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  const seen = { prologue: 1, firstRewind: 1 };
  for (const k of ['ch1_v1','ch1_v2','ch1_v3','ch1_v4','ch1_v5','ch1_win','ch2_f1','ch2_f2','ch2_f3','ch2_f4','ch2_win','ch3_l1','ch3_l2','ch3_l3','finale']) seen[k] = 1;
  await page.addInitScript((a) => { if (!localStorage.getItem('fz')) { localStorage.setItem('fz', 1); localStorage.setItem('yunseul.save.v1', JSON.stringify({ room: a.room, entry: null, solved: {}, flags: { hasLantern: true }, seen: a.seen, deaths: 0, rewinds: 0, start: 0, play: 0 })); } }, { room: rooms[0], seen });
  await page.goto((process.env.YUNSEUL_URL || 'http://127.0.0.1:8765/index.html'));
  await page.waitForTimeout(1500);
  const tap = async (k, ms) => { await page.keyboard.down(k); await page.waitForTimeout(ms || 60); await page.keyboard.up(k); };
  await tap('z'); await page.waitForTimeout(400); await tap('z'); await page.waitForTimeout(1800);
  const KEYS = ['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','z','x','c','c','r','v','h','Shift','Escape','Enter','Backspace'];
  for (const room of rooms) {
    const cur = await page.evaluate(() => __Y.world().roomId);
    if (cur !== room) { await page.evaluate((r) => __Y.jump(r), room); await page.waitForTimeout(1500); }
    const t0 = Date.now(); let n = 0;
    while (Date.now() - t0 < SECS * 1000) {
      const k = KEYS[Math.floor(rnd() * KEYS.length)];
      const hold = k.startsWith('Arrow') ? 100 + rnd() * 700 : (k === 'r' && rnd() < 0.2 ? 1300 : 50 + rnd() * 100);
      await tap(k, hold); n++;
      await page.waitForTimeout(rnd() * 120);
    }
    // recovery: close any menu/dialogue, then confirm the world is in play and responds to movement
    let st;
    for (let i = 0; i < 40; i++) {
      st = await page.evaluate(() => { const w = __Y.world(), u = __Y.ui(); return { room: w.roomId, cut: !!w.cutscene, ui: u.state, tr: !!w.transitioning, paused: !!w.paused, x: w.sim && w.sim.player.x, y: w.sim && w.sim.player.y }; });
      if (!st.cut && st.ui == null && !st.tr && !st.paused) break;
      await tap(st.ui === 'pause' || st.ui === 'keys' ? 'Escape' : 'z'); await page.waitForTimeout(250);
    }
    const before = await page.evaluate(() => { const p = __Y.world().sim.player; return [p.x, p.y]; });
    let moved = false;
    for (const k of ['ArrowLeft','ArrowRight','ArrowDown','ArrowUp']) { await tap(k, 400); const p = await page.evaluate(() => { const p = __Y.world().sim.player; return [p.x, p.y]; }); if (Math.hypot(p[0] - before[0], p[1] - before[1]) > 1) { moved = true; break; } }
    const after = await page.evaluate(() => { const w = __Y.world(), u = __Y.ui(); return { room: w.roomId, ui: u.state, cut: !!w.cutscene, paused: !!w.paused, echoes: w.sim.echoes.length }; });
    console.log(room.padEnd(3), `keys=${n}`, 'end:', JSON.stringify(st), 'moved=' + moved, JSON.stringify(after));
    await page.screenshot({ path: `/tmp/yunseul_fz_${room}.png` });
  }
  console.log(errs.length ? errs.slice(0, 20).join('\n') : 'no page errors');
  await browser.close();
})();
