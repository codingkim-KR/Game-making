// Load the game's sim + data scripts into Node (same files the browser loads, in order).
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.join(__dirname, '..', '..');
const ORDER = require(path.join(ROOT, 'js', 'manifest.json'));
global.window = undefined;
function load(extra) {
  for (const f of ORDER.sim.concat(extra || [])) {
    const src = fs.readFileSync(path.join(ROOT, f), 'utf8');
    vm.runInThisContext(src, { filename: f });
  }
  return globalThis.BC;
}
module.exports = { load, ROOT };
