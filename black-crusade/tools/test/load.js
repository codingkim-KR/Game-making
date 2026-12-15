// Load the game's sim + data scripts into Node (same files the browser loads, in order).
// Files that do not exist yet (other builders add them) are skipped, like the browser loader does.
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.join(__dirname, '..', '..');
const ORDER = JSON.parse(fs.readFileSync(path.join(ROOT, 'js', 'manifest.json'), 'utf8'));
global.window = undefined;
function load(extra, opts) {
  opts = opts || {};
  for (const f of ORDER.sim.concat(extra || [])) {
    const fp = path.join(ROOT, f);
    if (!fs.existsSync(fp)) { if (!opts.quiet) console.warn('[load] skipped missing', f); continue; }
    const src = fs.readFileSync(fp, 'utf8');
    vm.runInThisContext(src, { filename: f });
  }
  return globalThis.BC;
}
module.exports = { load, ROOT };
