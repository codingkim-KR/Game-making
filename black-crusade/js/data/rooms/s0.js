/* Cycle 2 · 서막 (hero Sein): the eastern outpost passage that collapsed, the palace court with the statue of
   the hero Erne and its record, Rowen's ring (Rowen is 59 and captain of the guard) and the hall (the king).
     s0_outpost  동부 초소 · 통행로 (K-MIN): a short playable opening. A comrade, the weapon racks, an altar; then the
                 collapsed passage: crumbling floor over a spike trench, a rubble pile, a ledge. Three wounded
                 soldiers (talk: w1 w2 w3); the third one ends the room (rescue squad, the recommendation, travel
                 to s0_court). Crumbling 'x' tiles give way after 30 ticks of standing on them.
     s0_court    왕궁 · 안뜰: quiet. Erne's statue (sign S) with the record, the first hero's statue, the mural.
     s0_ring     왕궁 · 대련장: Rowen (rowen_old, enemy rowen_spar_old = BC.RowenSpar tuned for level 1, non-lethal);
                 his advice after the spar. Gate G stays shut until spar_won.
     s0_hall     왕궁 · 알현실: the king (Elian's face, npc_elian_king) announces the expedition; chapter end.
   Flags: s0_open, s0_w1 s0_w2 s0_w3, s0_helped, s0_court_seen, s0_rowen_met, spar_won (shared with cycle 1's spar),
   s0_audience, s0_done. Scenes: js/data/story_s0.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const R = BC.ROOMS;
  const C1 = () => BC.C1;
  const Y = () => BC.CY2;
  const P = (k, x, y, o) => Object.assign({ k, x, y }, o || {});

  // ---------------------------------------------------------------- old Rowen's spar (level-1 tuning)
  {
    const base = BC.ENEMIES.rowen_spar;
    const k = 0.9;
    BC.ENEMIES.rowen_spar_old = Object.assign({}, base, {
      name: '로웬 · 근위대장의 대련', short: '로웬', sheet: 'rowen_old', hp: 560, speed: 1.55, post: 130, exp: 120,
      winStory: 's0_spar_win', loseStory: 's0_spar_lose',
      attacks: base.attacks.map(a => {
        const b = Object.assign({}, a);
        if (b.dmg) b.dmg = Math.round(b.dmg * k);
        if (b.dmgs) b.dmgs = b.dmgs.map(d => Math.round(d * k));
        return b;
      }),
    });
  }

  // ================================================================ 동부 초소 · 통행로
  {
    const g = Y().grid(96);
    const put = (x, y, ch) => Y().put(g, x, y, ch), rect = (a, b, c, d, ch) => Y().rect(g, a, b, c, d, ch);
    rect(26, 1, 93, 6, '#');                 // the passage roof
    rect(46, 1, 48, 6, '.'); rect(76, 1, 78, 6, '.');   // two cracks that let the light in
    rect(32, 14, 43, 14, '.'); rect(32, 15, 43, 15, '^');   // the spike trench
    rect(33, 13, 34, 13, 'x'); rect(37, 12, 38, 12, 'x'); rect(41, 13, 42, 13, 'x');
    rect(38, 10, 40, 10, '=');
    rect(52, 12, 53, 13, '#');               // rubble, two high
    rect(60, 12, 61, 12, '='); rect(62, 11, 63, 13, '#');   // the second pile, a step before it
    rect(73, 12, 75, 12, '='); rect(77, 10, 79, 10, '=');
    rect(80, 11, 86, 13, '#');               // the ledge
    put(3, 13, 'P');
    put(5, 13, 'a'); put(9, 13, 'r'); put(11, 13, 'g'); put(13, 13, 's'); put(17, 13, 'c'); put(22, 13, 't');
    put(30, 13, 'k'); put(39, 9, 'o'); put(48, 13, 'w'); put(67, 13, 'v'); put(83, 10, 'W'); put(57, 13, 'q');
    R.s0_outpost = {
      region: 'K-MIN', music: 'grey_gate', amb: 'wind', ambVol: 0.5, area: '동부 초소 · 통행로', name: '무너진 통행로', floor: 'stone',
      map: Y().str(g),
      legend: {
        a: { t: 'rest', id: 's0_outpost_rest' },
        r: { t: 'rack', form: 'long' }, g: { t: 'rack', form: 'great' }, s: { t: 'rack', form: 'rapier' },
        c: { t: 'npc', sheet: 'npc_guard', tag: 'comrade', name: '병사', face: -1, talk: g => g.flags.s0_open ? 's0_comrade2' : 's0_comrade' },
        t: { t: 'trigger', h: 3, once: 's0_open', story: 's0_open' },
        k: { t: 'trigger', h: 3, run: w => { const f = w.game.flags; if (!f.s0_hint_x) { f.s0_hint_x = true; C1().toast('금 간 바닥은 오래 못 버틴다 — 멈추지 말고 건너라', 0xe6c065); } } },
        w: { t: 'npc', sheet: 'npc_soldier_hurt', tag: 'w1', name: '부상병', face: -1, lookAt: false, talk: g => g.flags.s0_w1 ? 's0_w1_after' : 's0_w1' },
        v: { t: 'npc', sheet: 'npc_soldier_hurt', tag: 'w2', name: '부상병', face: 1, lookAt: false, talk: g => g.flags.s0_w2 ? 's0_w2_after' : 's0_w2' },
        W: { t: 'npc', sheet: 'npc_soldier_hurt', tag: 'w3', name: '부상병', face: -1, lookAt: false, talk: g => g.flags.s0_w3 ? 's0_w3_after' : 's0_w3' },
        q: { t: 'trigger', h: 3, run: w => { const f = w.game.flags; if (!f.s0_hint_pile) { f.s0_hint_pile = true; C1().toast('높은 턱은 뛰어올라 가장자리를 잡고 오른다', 0xe6c065); } } },
        o: { t: 'pickup', item: 'coin', amount: 30, id: 's0_coin_trench' },
      },
      props: [
        P('timber_post', 4, 13), P('timber_brace', 9, 13), P('mine_carts', 20, 13), P('timber_post', 26, 13), P('beam_corner', 28, 13),
        P('chain_swag', 30, 9), P('rope_post_rocks', 45, 13), P('timber_post', 55, 13), P('crystal_cluster', 58, 13), P('iron_grate', 64, 13, { layer: 'far' }),
        P('timber_brace', 70, 13), P('chain_swag', 76, 9), P('timber_post', 88, 13), P('rope_post_rocks', 91, 13),
      ],
      onEnter(w) {
        const f = w.game.flags;
        for (const t of ['w1', 'w2', 'w3']) { const e = w.findTag(t); if (e && f['s0_' + t]) { e.hold = 'stand'; e.setAnim('stand'); } }
      },
      onTick(w) {
        C1().tick(w);
        // crumbling floor: 30 ticks under the feet and the tile goes
        const p = w.player, room = w.room;
        if (!p || p.state === 'dead') return;
        const tx = Math.floor(p.b.x / T), ty = Math.floor((p.b.y + 1) / T);
        const m = w.s0Crumb || (w.s0Crumb = {});
        for (const [k, t] of Object.entries(m)) if (t.dead) delete m[k];
        if (p.b.ground && room.get(tx, ty) === BC.TILE.CRUMB) {
          const key = tx + ',' + ty;
          m[key] = m[key] || { tx, ty, n: 0 };
          if (++m[key].n === 30) {
            room.set(tx, ty, BC.TILE.E); m[key].dead = true;
            w.event('break', { x: tx * T + T / 2, y: ty * T + T / 2, tx, ty, erupt: true });
          }
        }
      },
    };
  }

  // ================================================================ 왕궁 · 안뜰 (quiet: the statue of Erne)
  {
    const g = Y().grid(64, { doorL: true, doorR: true });
    Y().put(g, 4, 13, 'P');
    Y().put(g, 14, 13, 'F'); Y().put(g, 22, 13, 'M'); Y().put(g, 31, 13, 'S');
    Y().put(g, 8, 13, 'g'); Y().put(g, 56, 13, 'h'); Y().put(g, 19, 13, 'u'); Y().put(g, 42, 13, 'v'); Y().put(g, 38, 13, 'n');
    Y().put(g, 47, 13, 'e'); Y().put(g, 10, 13, 'a');
    R.s0_court = {
      region: 'K-PAL', music: 'dawn_city_30', area: '왕궁 · 안뜰', name: '왕궁 안뜰', floor: 'stone',
      map: Y().str(g),
      legend: {
        a: { t: 'rest', id: 's0_court_rest' },
        S: { t: 'sign', story: 's0_statue', verb: '살펴보기', h: 40 },
        F: { t: 'sign', story: 's0_first_statue', verb: '살펴보기', h: 40 },
        M: { t: 'sign', story: 's0_mural', verb: '살펴보기' },
        g: { t: 'npc', sheet: 'npc_guard_sword', name: '근위병', face: 1, talk: 's0_court_guard' },
        h: { t: 'npc', sheet: 'npc_guard_sword', name: '근위병', face: -1, talk: 's0_court_guard' },
        u: { t: 'npc', sheet: 'npc_oldman', name: '노인', face: -1, talk: 's0_court_oldman' },
        v: { t: 'npc', sheet: 'npc_woman', name: '시민', face: 1, talk: 's0_court_woman' },
        n: { t: 'npc', sheet: 'npc_child', name: '아이', face: -1, talk: 's0_court_child' },
        e: { t: 'npc', sheet: 'npc_merchant', name: '서기', face: -1, talk: 's0_court_clerk' },
      },
      doors: { 1: () => null, 2: ['s0_ring', '1'] },
      props: [
        P('flower_urn', 9, 13), P('hero_relief', 14, 13), P('flower_urn', 17, 13), P('sun_relief', 24, 10), P('leaf_relief', 28, 11),
        P('hero_relief', 31, 13, { flip: true }), P('flower_urn', 29, 13), P('flower_urn', 34, 13), P('ivy_pillar', 41, 13), P('ivy_pillar', 53, 13),
        P('tall_windows', 47, 6), P('balustrade', 47, 7), P('banner_sun', 43, 12), P('banner_sun', 51, 12), P('gothic_window', 60, 12),
        P('banner_mid', 3, 10), P('brass_lantern', 36, 13),
      ],
      onEnter(w) {
        const f = w.game.flags;
        if (!f.s0_court_seen) { f.s0_court_seen = true; Y().checkpoint(w, 's0_court', 4, 1); }
      },
      onTick(w) { C1().tick(w); },
    };
  }

  // ================================================================ 왕궁 · 대련장 (old Rowen)
  {
    const g = Y().grid(48, { doorL: true, doorR: true });
    Y().rect(g, 13, 11, 17, 11, '='); Y().rect(g, 30, 11, 34, 11, '=');
    Y().put(g, 3, 13, 'P'); Y().put(g, 34, 13, 'R'); Y().put(g, 44, 13, 'G'); Y().put(g, 41, 13, 'w'); Y().put(g, 8, 13, 'm'); Y().put(g, 11, 13, 'm');
    R.s0_ring = {
      region: 'K-PAL', music: 'training', area: '왕궁 · 대련장', name: '대련장', floor: 'wood',
      map: Y().str(g),
      legend: {
        R: { t: 'npc', sheet: 'rowen_old', tag: 'rowen', name: '로웬', face: -1, talk: g => g.flags.spar_won ? 's0_rowen_after' : g.flags.s0_rowen_met ? 's0_rowen_again' : 's0_rowen_intro' },
        G: { t: 'gate', h: 4, open: 'spar_won', say: 's0_ring_gate' },
        w: { t: 'npc', sheet: 'npc_guard', name: '경비병', face: -1, talk: 's0_ring_guard' },
        m: { t: 'enemy', k: 'target' },
      },
      doors: { 1: ['s0_court', '2'], 2: ['s0_hall', '1'] },
      props: [
        P('tall_windows', 9, 8), P('tall_windows', 24, 8), P('tall_windows', 39, 8), P('banner_mid', 16, 6), P('banner_mid', 32, 6),
        P('pilaster_relief', 3, 13), P('pilaster_relief', 44, 13), P('brass_lantern', 20, 13), P('brass_lantern', 28, 13), P('armillary_desk', 6, 13),
      ],
      onTick(w) { C1().tick(w); },
    };
  }

  // ================================================================ 왕궁 · 알현실 (the king)
  {
    const g = Y().grid(64, { doorL: true });
    Y().put(g, 4, 13, 'P'); Y().put(g, 9, 13, 't');
    R.s0_hall = {
      region: 'K-PAL', music: 'dawn_city_30', area: '왕궁 · 알현실', name: '알현실', floor: 'stone',
      map: Y().str(g),
      legend: {
        t: { t: 'trigger', h: 3, once: 's0_audience', story: 's0_audience' },
      },
      ents: [
        { t: 'npc', x: 54, y: 13, sheet: 'npc_elian_king', tag: 'king', name: '왕', face: -1, anim: 'sit', lookAt: false },
        { t: 'npc', x: 47, y: 13, sheet: 'rowen_old', tag: 'rowen', name: '로웬', face: -1, lookAt: false },
        { t: 'npc', x: 34, y: 13, sheet: 'npc_guard', tag: 'guard_a', name: '근위병', face: 1, anim: 'attention', lookAt: false },
        { t: 'npc', x: 58, y: 13, sheet: 'npc_guard', tag: 'guard_b', name: '근위병', face: -1, anim: 'attention', lookAt: false },
      ],
      doors: { 1: ['s0_ring', '2'] },
      props: [
        P('tall_windows', 16, 6), P('ivy_pillar', 12, 13), P('banner_sun', 20, 12), P('tall_windows', 28, 6), P('brass_lantern', 24, 13),
        P('ivy_pillar', 37, 13), P('banner_sun', 40, 12), P('tall_windows', 44, 6), P('balustrade', 44, 7), P('ivy_pillar', 50, 13),
        P('banner_mid', 56, 9), P('banner_mid', 60, 9), P('brass_lantern', 51, 13),
      ],
      onTick(w) { C1().tick(w); },
    };
  }
})(typeof window !== 'undefined' ? window : globalThis);
