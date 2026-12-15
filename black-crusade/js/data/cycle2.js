/* Cycle 2 (hero Sein) framework: the new-game hook the title's "2회차 · 세인의 성전" calls, the hero's name for shared
   text, a map-building helper for the cycle-2 rooms and the shared chapter-end step list.
   BC.startCycle2(title)   confirm before an existing save is overwritten (title.buildConfirm), then a new state:
                           cycle 2, prog.hero 'sein' (sheets sein_long / great / rapier), level 1, room s0_outpost.
                           Saves keep state.cycle / prog.hero, so 이어하기 resumes cycle 2 as it left off.
   BC.heroName(state)      '세인' / '에른' (state defaults to BC.state) — for shared stories that name the player.
   BC.CY2.grid(w, o)       a blank 17-row room (ceiling, floor rows 14-16, side walls; o.doorL / o.doorR open a door
                           mark '1' / '2' at row 12); BC.CY2.put / rect / str edit it and turn it into map strings.
   BC.CY2.endChapter(...)  captions, checkpoint, then the travel to the next chapter's room or the "준비 중" card + title.
   Canon: Sein is not Erne's heir in any sense; nothing here ties them together. Stories: story_s0.js, story_s2.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;

  BC.heroName = function (st) {
    st = st || BC.state;
    return st && st.prog && st.prog.hero === 'sein' ? '세인' : '에른';
  };

  BC.startCycle2 = function (title) {
    if (title.leaving) return;
    const go = () => {
      BC.state = BC.newState();
      const s = BC.state, pr = s.prog;
      s.cycle = 2; pr.hero = 'sein'; pr.level = 1; s.room = 's0_outpost'; s.chapter = 0;
      title.go({ room: 's0_outpost', fresh: true });
    };
    if (BC.hasSave()) title.buildConfirm(go); else go();
  };

  const CY2 = BC.CY2 = {
    X,
    grid(w, o) {
      o = o || {};
      const g = [];
      for (let r = 0; r < 17; r++) {
        const row = new Array(w).fill('.');
        if (r === 0 || r >= 14) row.fill('#');
        else { row[0] = '#'; row[w - 1] = '#'; }
        g.push(row);
      }
      if (o.doorL) { for (let r = 11; r <= 13; r++) g[r][0] = '.'; g[12][0] = '1'; }
      if (o.doorR) { for (let r = 11; r <= 13; r++) g[r][w - 1] = '.'; g[12][w - 1] = '2'; }
      return g;
    },
    put(g, x, y, ch) { if (g[y] && x >= 0 && x < g[y].length) g[y][x] = ch; },
    rect(g, x0, y0, x1, y1, ch) { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) CY2.put(g, x, y, ch); },
    str(g) { return g.map(r => r.join('')); },
    // the checkpoint after a scene: respawn at a standing place in `room` and save
    checkpoint(w, room, tx, face) {
      const g = w.game;
      g.respawn = { room, x: X(tx), y: 14 * T, face: face || 1 };
      if (g.saveNow) g.saveNow();
    },
    // chapter end: fade out, "<title> — 끝" caption, mark the chapter, then travel (next room exists) or the card + title
    // opts: { title, next: [room, door], nextCaps: ['3장 · ...'], nextLabel, chapter, flag, respawn: [room, tx, face] }
    endChapter(o) {
      const rs = o.respawn;
      const steps = [
        { fade: 'out', t: 1400 },
        { cap: o.title + ' — 끝', capT: 3200 },
        {
          flag: o.flag, do: w => {
            const g = w.game; g.chapter = Math.max(g.chapter || 0, o.chapter);
            if (rs) { g.respawn = { room: rs[0], x: X(rs[1]), y: 14 * T, face: rs[2] || 1 }; if (g.saveNow) g.saveNow(); }
          },
        },
      ];
      if (BC.ROOMS[o.next[0]]) steps.push(...BC.C2.travel(o.next[0], { door: o.next[1] }, [[o.nextLabel, 3200]]).slice(1), { letterbox: false, hud: true });
      else steps.push(
        { cap: o.nextLabel + ' — 준비 중', capT: 3600 },
        { do: (w, ui) => { if (w.game.saveNow) w.game.saveNow(); if (ui && ui.toTitle) ui.toTitle(); } },
      );
      return steps;
    },
  };
})(typeof window !== 'undefined' ? window : globalThis);
