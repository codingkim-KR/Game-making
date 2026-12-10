// dumps room data as JSON for the python art pipeline
const path = require('path');
const ROOMS = require(path.join(__dirname, '../js/levels.js'));
const out = {};
for (const [k, r] of Object.entries(ROOMS)) out[k] = { id: r.id, theme: r.theme, map: r.map, legend: r.legend || {}, exits: r.exits || {}, deco: r.deco || [], floor: r.floor || '.', night: !!r.night };
process.stdout.write(JSON.stringify(out));
