// Screenshot helper: node tools/test/shot.js <url-query> <out.png> [script.json]
// script: [[ms, 'down'|'up'|'press', key], ...] or {eval: '...'}
const { chromium } = require('playwright');
(async () => {
  const q = process.argv[2] || '';
  const out = process.argv[3] || '/tmp/look/shot.png';
  const steps = process.argv[4] ? JSON.parse(process.argv[4]) : [];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
  const logs = [];
  page.on('console', m => logs.push(m.type() + ': ' + m.text()));
  page.on('pageerror', e => logs.push('ERR: ' + e.message));
  await page.goto('http://127.0.0.1:8765/index.html' + q);
  await page.waitForTimeout(2500);
  await page.mouse.click(480, 270);
  for (const s of steps) {
    if (s[0] === 'wait') await page.waitForTimeout(s[1]);
    else if (s[0] === 'down') await page.keyboard.down(s[1]);
    else if (s[0] === 'up') await page.keyboard.up(s[1]);
    else if (s[0] === 'press') await page.keyboard.press(s[1]);
    else if (s[0] === 'eval') logs.push('EVAL: ' + JSON.stringify(await page.evaluate(s[1])));
    else if (s[0] === 'shot') await page.screenshot({ path: s[1] });
  }
  await page.screenshot({ path: out });
  console.log(logs.slice(0, 40).join('\n'));
  await browser.close();
})();
