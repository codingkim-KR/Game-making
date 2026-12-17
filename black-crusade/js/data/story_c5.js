/* Cycle 1 · chapter 5 "경면회랑의 밀매길": the smugglers' road past the mirror threshold. The wanderer (Azel)
   walks part of the way: he only points at the stone that holds, or his sword moves once; asked why he goes
   neither to the kingdom nor to the demon king he says 「안쪽은 내게 열리지 않는다.」 and answers nothing
   more. Refugees who paid for passage are tagged as cargo (짐표) and sold; Erne breaks the ring at the cargo
   yard (밀매 감시관, js/sim/boss_warden.js) and frees Neb (10). The freed are not all grateful: a guardian who
   came for another child, a guide who wants his fee, a merchant who runs for his own pass first. At the
   expedition's boundary camp the supply officer writes Neb a 보호 확인서 with Erne's name on it (only an
   object: Neb holds it, flag neb_certificate; Erne keeps the copy, item cert_copy); Mare has followed the
   supply line and keeps a temporary workshop there. Rooms: js/data/rooms/c5.js. Helpers: BC.C5S.
   Chapter 4 hands over with C2.travel('c5_threshold', {door: '1'}, [['5장 · 경면회랑의 밀매길', 3200]]); the
   arrival scene skips the card when that caption was just shown. The end hands over to c6_field (door '1')
   when it exists, else the "준비 중" card and the title. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';   // narration
  const C2 = () => BC.C2;
  const toast = (t, c) => BC.C1 && BC.C1.toast(t, c);

  // one-line tips (toasts; shown once per save, flag tip_c5_<key>)
  const TIPS = {
    crumble: '썩은 널빤지는 오래 버티지 못한다 — 멈추지 말고 건너라',
    tagblade: '짐표 칼잡이는 두 번 다 빗나가면 장부를 펼친다 — 그때가 틈이다',
    hound: '포대 들개는 제 냄새 길로만 돌진한다 — 노점 위로 비켜서라',
    netter: '투망 고리가 멈추면 곧 던진다 — 굴러서 빠져나가라',
    sealbow: '쇠뇌수는 같은 높이만 겨눈다 — 쏘고 나면 장전하느라 빈다',
    hoist: '바구니에 올라서 있으면 저절로 오르내린다',
  };

  // ---------------------------------------------------------------- view-only helpers (no-ops headless)
  const view = () => { const g = BC.game; return g && g.addFx ? g : null; };
  const fx = f => { const g = view(); if (g) g.addFx(f); };
  const busy = () => { const ui = BC.C1 && BC.C1.ui(); return !!(ui && ui.story); };
  const cardShown = () => { const ui = BC.C1 && BC.C1.ui(); const t = ui && ui.caption && ui.caption.text; return typeof t === 'string' && t.indexOf('5장') === 0; };
  const rand = () => Math.random();   // visual scatter only
  // a pale glint on a foothold the wanderer points at
  function glint(x, y) {
    fx({ kind: 'ring', x, y: y - 3, life: 30, r: 3, col: 0xf2ecdc });
    for (let i = 0; i < 6; i++) fx({ kind: 'spark', x: x + (rand() - 0.5) * 20, y: y - 2, vx: (rand() - 0.5) * 0.6, vy: -0.6 - rand() * 0.9, life: 18 + rand() * 10, col: 0xf2ecdc });
  }

  // where the wanderer stands: the entrance (arrival), the chasm's edge, across the chasm
  const AZEL = { start: { x: 16, face: -1, anim: 'watch' }, edge: { x: 41, face: 1, anim: 'watch' }, far: { x: 100, face: -1, anim: 'watch' } };
  const P1 = [52, 53], P2 = [63, 64];   // the stone piers in the chasm (tiles; tops at rows 17 and 15)

  const C5S = BC.C5S = {
    TIPS, X,
    // per-room state (call from onEnter); scenes queued with later() start once nothing else is playing
    enter(w) { w.c5q = []; w.c5 = {}; },
    later(w, id, ctx) { (w.c5q = w.c5q || []).push([id, ctx || {}, w.room.id]); },
    tick(w) {
      const q = w.c5q;
      if (!q || !q.length || w.roomT <= 2) return;
      if (q[0][2] !== w.room.id) { q.shift(); return; }
      const p = w.player;
      if (!p || p.state === 'dead' || !p.ctrl || w.cutscene || busy()) return;
      const [id, ctx] = q.shift();
      w.startStory(id, ctx);
    },
    tip(w, key) {
      const f = w.game.flags, k = 'tip_c5_' + key;
      if (f[k] || !TIPS[key]) return;
      f[k] = true;
      w.event('hint', { key: 'c5_' + key, text: TIPS[key] });
      toast(TIPS[key], 0xe6c065);
    },

    // ---- 갈라진 회랑: the wanderer walks ahead, points at the piers that hold, waits across the chasm
    spawnAzel(w, where) {
      const old = w.findTag('azel');
      if (old) { old.dead = true; old.remove = true; }
      const at = AZEL[where];
      const a = w.spawn({ t: 'npc', sheet: 'npc_azel', tag: 'azel', name: '방랑자', face: at.face, anim: at.anim, lookAt: false, talk: 'c5_azel_quiet' }, X(at.x), 17 * T);
      if (a) a.c5at = where;
      return a;
    },
    moveAzel(w, a, where) {
      const at = AZEL[where];
      a.b.x = X(at.x); a.walkTo = null; a.face = at.face; a.hold = at.anim; a.setAnim(at.anim); a.c5at = where;
    },
    // he raises his arm toward a foothold; the glint shows on it three times
    point(w, a, gx, gy) {
      const c = w.c5 || (w.c5 = {});
      a.face = BC.sign(gx - a.b.x) || a.face; a.hold = 'point'; a.setAnim('point');
      c.holdT = 170; c.gx = gx; c.gy = gy; c.glints = 3; c.glintT = 14;
      w.event('sound', { id: 'bell_small', x: gx, y: gy, opt: { vol: 0.18, rate: 1.7 } });
    },
    // the next foothold that holds, seen from where the knight is
    nextHold(w) {
      const p = w.player;
      if (p.b.x < X(P1[0])) return [P1[1] * T, 17 * T];
      if (p.b.x < X(P2[0])) return [P2[1] * T, 15 * T];
      return [X(76), 17 * T];
    },
    thresholdEnter(w) {
      C5S.enter(w);
      const f = w.game.flags;
      if (!f.c5_arrived) C5S.later(w, 'c5_arrive');
      else if (!f.c5_azel_talk) C5S.spawnAzel(w, 'edge');
    },
    thresholdTick(w) {
      C5S.tick(w);
      const f = w.game.flags, c = w.c5 || (w.c5 = {}), p = w.player, a = w.findTag('azel');
      if (c.glintT > 0 && --c.glintT === 0) { glint(c.gx, c.gy); if (--c.glints > 0) c.glintT = 40; }
      if (!a || !p) return;
      const quiet = !w.cutscene && !busy();
      // after the talk he walks back the way he came; gone once out of sight
      if (f.c5_azel_talk) { if (quiet && a.walkTo == null && Math.abs(a.b.x - p.b.x) > 300) { a.dead = true; a.remove = true; } return; }
      if (a.c5at === 'start' || a.walkTo != null && a.c5at !== 'edge') return;
      // a held gesture runs out: back to watching the road
      if (c.guardT > 0 && --c.guardT === 0) { a.hold = 'guard'; a.setAnim('guard'); c.holdT = 100; }
      if (c.holdT > 0 && --c.holdT === 0) { a.hold = 'watch'; a.setAnim('watch'); a.face = a.c5at === 'far' ? -1 : 1; }
      const hostile = w.ents.some(e => e.enemy && !e.dead && e.state !== 'dead' && e.state !== 'lurk' && Math.abs(e.b.x - p.b.x) < 220 && Math.abs(e.b.y - p.b.y) < 120);
      if (a.c5at === 'edge') {
        if (a.walkTo != null) return;   // still walking ahead
        // the mirror crack opens near the knight: his sword moves, once
        const sc = w.ents.find(e => e.enemy && e.spec && e.spec.k === 'mirrorscratch');
        if (!c.drew && sc && sc.state !== 'lurk' && Math.abs(sc.b.x - a.b.x) < 260) {
          c.drew = true; a.face = BC.sign(sc.b.x - a.b.x) || -1; a.hold = 'draw'; a.setAnim('draw'); c.guardT = 56; c.holdT = 0;
        }
        if (quiet && !hostile && p.b.ground && p.state !== 'dead' && !c.guardT && c.holdT <= 0) {
          const tx = Math.floor(p.b.x / T);
          if (!c.pt && p.b.x > X(31)) { c.pt = 1; C5S.point(w, a, ...C5S.nextHold(w)); C5S.tip(w, 'crumble'); }
          else if (c.pt === 1 && (tx === P1[0] || tx === P1[1]) && Math.abs(p.b.y - 17 * T) < 2) { c.pt = 2; C5S.point(w, a, P2[1] * T, 15 * T); }
        }
        // the knight is past the second pier and the wanderer is out of sight: he is across already
        if (p.b.x > X(P2[0] - 1) && Math.abs(a.b.x - p.b.x) > 270) C5S.moveAzel(w, a, 'far');
      } else if (a.c5at === 'far') {
        if (!c.talkQ && quiet && !hostile && p.b.ground && p.state !== 'dead' && p.b.x > X(91)) { c.talkQ = true; C5S.later(w, 'c5_azel_talk'); }
      }
    },

    // ---- 짐표 거리: the refugee gets up once the tag seller is down
    marketEnter(w) { C5S.enter(w); },
    marketTick(w) {
      C5S.tick(w);
      const r = w.findTag('c5_mref');
      if (r && r.baseAnim === 'cower' && w.game.flags.c5_tagger_down) { r.baseAnim = 'idle'; r.hold = null; r.setAnim('idle'); }
    },

    cagesEnter(w) { C5S.enter(w); },
    ledgerEnter(w) {
      C5S.enter(w);
      const f = w.game.flags;
      if (f.warden_down && !f.c5_neb_freed) C5S.later(w, 'c5_warden_down');   // the scene was cut short (reload)
    },

    // ---- 경계 진영
    campEnter(w) {
      C5S.enter(w);
      const f = w.game.flags;
      if (f.c5_neb_freed && !f.c5_camp_seen) C5S.later(w, 'c5_camp_arrive');
    },
    campTick(w) {
      C5S.tick(w);
      // the road's end asks again once the knight has walked away from it
      const room = w.room;
      const tr = room.c5Leave || (room.c5Leave = w.ents.find(e => e.trigger && e.spec && e.spec.id === 'c5_leave'));
      if (tr && tr.fired && !w.cutscene && w.player.b.x < tr.b.x - 3 * T) tr.fired = false;
      // Mare's hammer: every blow is heard (and seen) near her workshop
      const m = w.findTag('mare'), p = w.player;
      if (m && m.anim === 'hammer' && !w.cutscene && m.animT % 26 === 15 && Math.abs(m.b.x - p.b.x) < 280) {
        w.event('sound', { id: 'hit_armor', x: m.b.x, y: m.b.y - 12, opt: { vol: 0.2, rate: 1.55 } });
        for (let i = 0; i < 4; i++) fx({ kind: 'spark', x: m.b.x + m.face * 15, y: m.b.y - 13, vx: m.face * (0.4 + rand()) , vy: -0.8 - rand(), life: 10 + rand() * 8, col: 0xfff1c0 });
      }
    },

    // ---- Mare's temporary workshop: the same work as at her forge, her own words at the boundary
    forgeMenu(w) {
      const m = C2().forgeMenu(w);
      return Object.assign({}, m, {
        title: '마레의 임시 작업장',
        items: m.items.map(it => {
          if (it.label === '이야기') return Object.assign({}, it, { on: () => C5S.mareTalk(w).concat([{ menu: w => C5S.forgeMenu(w) }]) });
          if (it.label === '나가기') return it;
          return Object.assign({}, it, { on: it.on && (ww => C5S.wrapSteps(it.on(ww))) });
        }),
      });
    },
    // every way back to the forge menu comes back to this one
    wrapSteps(steps) {
      if (!Array.isArray(steps)) return steps;
      return steps.map(s => (s && typeof s.menu === 'function' ? Object.assign({}, s, { menu: w => C5S.wrapMenu(s.menu(w), w) }) : s));
    },
    wrapMenu(m, w) {
      if (!m) return m;
      if (m.title === '마레의 대장간') return C5S.forgeMenu(w);
      return Object.assign({}, m, { items: m.items.map(it => Object.assign({}, it, { on: it.on && (ww => C5S.wrapSteps(it.on(ww))) })) });
    },
    mareTalk(w) {
      const f = w.game.flags, n = f.c5_mare_talk = ((f.c5_mare_talk || 0) % 3) + 1;
      const say = [
        '보급선이 끊기지 않는 한 나는 여기 있을 거야. 숯이랑 쇠는 수레가 날라 주고.',
        '경계에선 칼이 빨리 상해. 자주 들러. 숫돌 값은 안 받을게.',
        '네브라는 애, 빵을 주면 꼭 반은 남겨 둬. 내일 몫이래.',
      ][n - 1];
      return [{ anim: 'mare', name: 'talk' }, { who: '마레', say }, { anim: 'mare', name: 'idle' }];
    },
  };

  // the warden's arena trigger (boss_warden.js): the yard's scene first; the test arena starts at once
  BC.C5 = Object.assign(BC.C5 || {}, {
    onWardenIntro(w) {
      if (!w.room || w.room.id !== 'c5_ledger') { BC.C5.startWarden(w); return; }
      w.startStory(w.game.flags.c5_warden_seen ? 'c5_warden_retry' : 'c5_warden_intro');
    },
  });

  // ================================================================ 갈라진 회랑
  S.c5_travel = () => [{ flag: 'c5_title' }].concat(C2().travel('c5_threshold', { door: '1' }, [['5장 · 경면회랑의 밀매길', 3200]]), [{ letterbox: false, hud: true }]);
  S.c5_arrive = st => {
    const steps = [{ letterbox: true, hud: false, flag: 'c5_arrived', do: w => { w.game.chapter = Math.max(w.game.chapter || 0, 5); C5S.spawnAzel(w, 'start'); } }];
    if (!st.flags.c5_title && !cardShown()) steps.push({ cap: '5장 · 경면회랑의 밀매길', capT: 3000 });
    steps.push(
      { flag: 'c5_title', face: 'player', dir: 1, wait: 500 },
      { walk: 'player', to: X(7), speed: 1.0, face: 1 },
      { who: N, say: '깨진 거울 사이로 바람이 지나간다. 회랑 저편에 누가 서 있다.' },
      { face: 'azel', dir: 'player', wait: 700 },
      { who: '에른', say: '...그때 그분이다.' },
      { face: 'azel', dir: 1, wait: 300 },
      { walk: 'azel', to: X(AZEL.edge.x), speed: 0.9, nowait: true, faceAfter: 1, do: w => { const a = w.findTag('azel'); if (a) a.c5at = 'edge'; } },
      { who: N, say: '방랑자는 말없이 앞서 걷는다. 돌아보지는 않는다.' },
      { do: w => { const g = w.game; g.respawn = { room: 'c5_threshold', x: X(4), y: 17 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
      { letterbox: false, hud: true },
    );
    return steps;
  };
  // spoken to, he answers with his hand: the next stone that holds
  S.c5_azel_quiet = () => [
    { do: w => { const a = w.findTag('azel'); if (a) C5S.point(w, a, ...C5S.nextHold(w)); } },
    { who: N, say: '방랑자는 말없이 앞쪽을 가리킨다.' },
  ];
  S.c5_azel_talk = [
    { letterbox: true, hud: false, flag: 'c5_azel_talk', music: 'azel', fade: 2 },
    { face: 'player', dir: 'azel' },
    { anim: 'azel', name: 'idle', face: 'azel', dir: 'player', wait: 600 },
    { who: '에른', say: '경계에서만 지내세요? 왕국으로도, 마왕 쪽으로도 가지 않고.' },
    { wait: 800 },
    { who: '방랑자', say: '안쪽은 내게 열리지 않는다.' },
    { who: '에른', say: '안쪽이요? 그게 무슨 뜻이에요?' },
    { face: 'azel', dir: 1, wait: 300 },
    { anim: 'azel', name: 'point', do: w => C5S.point(w, w.findTag('azel'), X(108), 17 * T), wait: 900 },
    { who: N, say: '방랑자는 대답 대신 밀매길 쪽을 가리킨다.' },
    { anim: 'azel', name: 'idle', wait: 400 },
    { walk: 'azel', to: X(77), speed: 0.9, nowait: true },
    { wait: 1300 },
    { face: 'player', dir: 1 },
    { who: '에른', say: '...대답은 안 해 주는구나.' },
    { music: 'room', fade: 2.5 },
    { letterbox: false, hud: true },
  ];
  S.c5_signpost = [{ who: N, say: '쓰러진 이정표. 「잔세 —」 그 밑에 누가 새로 새겼다. 「짐표 없는 자는 지나가지 말 것」' }];
  S.c5_stone = [{ who: N, say: '오래된 경계석이다. 글자가 거울처럼 닳아서 읽을 수 없다.' }];

  // ================================================================ 짐표 거리
  S.c5_market_in = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(10), speed: 1.0, face: 1 },
    { cam: 'c5_tagger', k: 0.08, wait: 600 },
    { who: '짐표 칼잡이', say: '통행값은 받았지. 그러니까 이제부터 넌 짐이야.' },
    { who: '피난민', say: '잔세까지 데려다준다고 했잖소...' },
    { who: '짐표 칼잡이', say: '데려다주지. 짐표 붙여서, 값 매겨서.' },
    { cam: null, face: 'c5_tagger', dir: 'player', wait: 400 },
    { who: '에른', say: '그 사람한테서 떨어져.' },
    { who: '짐표 칼잡이', say: '구경값은 없는데, 기사 나리. 칼값은 있지.' },
    { letterbox: false, hud: true, do: w => { const e = w.findTag('c5_tagger'); if (e) e.aggro = true; C5S.tip(w, 'tagblade'); } },
  ];
  S.c5_mref = st => (!st.flags.c5_tagger_down
    ? [{ who: '피난민', say: '저, 저놈부터...!' }]
    : st.flags.c5_mref_talk
      ? [{ who: '피난민', say: '감정장은 권양장 위요. 애들부터 찾아 주시오.' }]
      : [
        { anim: 'c5_mref', name: 'talk', hold: false },
        { who: '피난민', say: '...고맙소. 다들 그렇게 값을 치렀소. 잔세까지 데려다준다길래.' },
        { who: '피난민', say: '짐표가 붙으면 사람도 짐이오. 짐은 값을 매겨 팔고.' },
        { flag: 'c5_mref_talk', who: '피난민', say: '애들은 따로 끌고 갔소. 권양장 위, 감정장으로.' },
        { anim: 'c5_mref', name: 'idle' },
      ]);
  S.c5_tags = [{ who: N, say: '말뚝에 짐표가 빼곡히 걸려 있다. 「소금 두 포대」 「밀랍 한 상자」 「사람 하나」' }];
  S.c5_dock = [{ who: N, say: '「권양장 — 짐은 바구니로 올린다」' }];

  // ================================================================ 짐표 창고 · 권양장
  S.c5_stash_ledger = [
    { who: N, say: '짐표 장부다. 번호와 무게, 값이 줄지어 적혀 있다.' },
    { who: N, say: '이름 칸은 처음부터 없다.' },
  ];
  S.c5_hoist_sign = [{ who: N, say: '바구니 테에 글귀가 새겨져 있다. 「짐 먼저. 사람은 짐표 순서대로.」' }];

  // ================================================================ 짐 우리
  S.c5_cage_shut = [{ who: N, say: '쇠창살 너머에 사람들이 웅크리고 있다. 창살을 건 사슬이 위쪽 회랑으로 이어진다.' }];
  S.c5_cage_lever = [
    { letterbox: true, hud: false, shake: [1.5, 30], wait: 500 },
    { cam: X(72), y: 16 * T, k: 0.07, wait: 1000 },
    { walk: 'c5_merchant', to: X(85), speed: 1.7 },
    { anim: 'c5_merchant', name: 'talk', hold: false, who: '상인', say: '내 통행증...! 여기 어디 있을 텐데.' },
    { anim: 'c5_merchant', name: 'idle', who: N, say: '갇혀 있던 상인이 제일 먼저 뛰쳐나가 통행증 상자를 뒤진다.' },
    { cam: null, letterbox: false, hud: true },
  ];
  const guideMenu = w => {
    const pr = w.game.prog, has = (pr.coin || 0) >= 30;
    return {
      title: '길잡이', cancel: 1, width: 240,
      items: [
        { label: '은화 30을 준다', desc: has ? '가진 은화 ' + (pr.coin || 0) : '은화가 모자라다.', disabled: !has,
          on: w => { pr.coin -= 30; w.game.flags.c5_guide_paid = true; return [
            { anim: 'c5_guide', name: 'talk', hold: false, who: '길잡이', say: '현명하시오. 감정장은 저 문 너머요. 이 창고 끝.' },
            { anim: 'c5_guide', name: 'idle', who: N, say: '창고 끝에는 문이 하나뿐이다.' },
          ]; } },
        { label: '주지 않는다', on: () => [
          { anim: 'c5_guide', name: 'talk', hold: false, who: '길잡이', say: '공짜 길은 없소. ...뭐, 어차피 저 문 하나뿐이지만.' },
          { anim: 'c5_guide', name: 'idle' },
        ] },
      ],
    };
  };
  S.c5_cages_talk = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(62), speed: 1.0, face: 1 },
    { walk: 'c5_guardian', to: X(64), speed: 1.4 },
    { face: 'c5_guardian', dir: 'player' },
    { anim: 'c5_guardian', name: 'talk', hold: false, who: '보호자', say: '기사님, 우리 애 못 보셨어요? 열 살이에요. 사내아이요.' },
    { anim: 'c5_guardian', name: 'idle' },
    { face: 'c5_witness', dir: 'player' },
    { anim: 'c5_witness', name: 'talk', hold: false, who: '노인', say: '감시관이 데려갔소. 열 살쯤 된 사내아이를. 감정장으로.' },
    { anim: 'c5_witness', name: 'idle' },
    { anim: 'c5_guardian', name: 'talk', hold: false, who: '보호자', say: '우리 애예요. 틀림없어요.' },
    { anim: 'c5_guardian', name: 'idle' },
    { who: '에른', say: '제가 데려오겠습니다. 여기서 기다리세요.' },
    { walk: 'c5_guide', to: X(66), speed: 1.2 },
    { face: 'c5_guide', dir: 'player' },
    { anim: 'c5_guide', name: 'talk', hold: false, who: '길잡이', say: '감정장 가는 길은 내가 아오. 은화 서른 닢이면 알려 드리지.' },
    { anim: 'c5_guide', name: 'idle', menu: w => guideMenu(w) },
    { flag: 'c5_cages_freed' },
    { letterbox: false, hud: true },
  ];
  S.c5_merchant = st => [{ who: '상인', say: st.flags.c5_cage_open ? '통행증은 찾았소. 이제 나는 상인이오. 짐이 아니라.' : '여, 열어 주시오! 내 통행증이 저 상자에 있단 말이오!' }];
  S.c5_guardian = st => [{ who: '보호자', say: st.flags.c5_cages_freed ? '감정장은 저 문 너머래요. 부탁이에요.' : '우리 애가... 저 안쪽 어딘가에...' }];
  S.c5_witness = st => [{ who: '노인', say: st.flags.c5_cage_open ? '그 애 목에도 짐표가 걸려 있었소.' : '쉿. 감시관 귀는 밝소.' }];
  S.c5_guide = st => [{ who: '길잡이', say: !st.flags.c5_cage_open ? '꺼내 주면 길 하나 알려 드리지. 물론 값은 따로.' : st.flags.c5_guide_paid ? '값은 받았으니 할 말은 다 했소.' : '길값도 못 내는 기사라니.' }];
  S.c5_passbox = st => [{ who: N, say: st.flags.c5_cage_open ? '통행증 상자. 자물쇠가 뜯겨 나갔다.' : '통행증 상자. 감시관의 인장이 찍힌 종이가 잔뜩 들어 있다.' }];

  // ================================================================ 짐 감정장
  S.c5_board = [{ who: N, say: '감정판이다. 「어른 — 무게로. 아이 — 나이로.」' }];
  S.c5_warden_intro = [
    { letterbox: true, hud: false, flag: 'c5_warden_seen' },
    { cam: 'c5_neb', k: 0.06, wait: 1300 },
    { who: N, say: '감정판 옆에 아이 하나가 묶여 있다. 목에 짐표가 걸려 있다.' },
    { cam: 'warden', k: 0.08, do: w => BC.C5.wardenAnim(w, 'ledger'), wait: 1700 },
    { who: '밀매 감시관', say: '열 살. 사내. 이름 칸은 비움.' },
    { who: '밀매 감시관', say: '...짐표 하나.' },
    { do: w => BC.C5.wardenAnim(w, 'idle'), face: 'warden', dir: 'player', cam: null, wait: 400 },
    { who: '에른', say: '그 아이 놔.' },
    { who: '밀매 감시관', say: '기사라. 장부에 기사 값은 없는데.' },
    { do: w => BC.C5.wardenAnim(w, 'intro'), wait: 1500 },
    { who: '밀매 감시관', say: '장부를 덮을 때까지, 이 마당에선 아무도 못 나간다.' },
    { letterbox: false, hud: true, do: w => BC.C5.startWarden(w) },
  ];
  S.c5_warden_retry = [
    { letterbox: true, hud: false, face: 'warden', dir: 'player', wait: 300 },
    { who: '밀매 감시관', say: '또 왔군. 장부는 아직 안 덮였어.' },
    { letterbox: false, hud: true, do: w => BC.C5.startWarden(w) },
  ];
  // after the boss falls (boss_warden.js starts this anywhere: only the yard has the scene)
  S.c5_warden_down = st => {
    if (st.room !== 'c5_ledger' || st.flags.c5_neb_freed) return [];
    const steps = [
      { letterbox: true, hud: false, wait: 900 },
      { who: N, say: '감시관의 손에서 장부가 떨어진다. 펼쳐진 쪽에는 번호와 값뿐이다.' },
      { walk: 'player', to: X(60), speed: 1.1, face: 1 },
      { face: 'c5_neb', dir: 'player' },
      { anim: 'player', name: 'kneel', wait: 700 },
      { who: N, say: '에른이 아이의 손목을 풀고, 목에 걸린 짐표를 떼어 낸다.' },
      { anim: 'c5_neb', name: 'idle' },
      { who: '에른', say: '이제 괜찮아. 이름이 뭐니?' },
      { anim: 'c5_neb', name: 'talk', hold: false, who: '아이', say: '...네브요.' },
      { anim: 'c5_neb', name: 'idle', who: '에른', say: '네브. 나는 에른이야.' },
      { anim: 'player', name: 'idle' },
      // the guardian from the cages runs in
      { spawn: { t: 'npc', sheet: 'npc_woman', tag: 'c5_guardian_y', name: '보호자', face: 1, lookAt: false, x: 1, y: 13 } },
      { walk: 'c5_guardian_y', to: X(55), speed: 1.7 },
      { face: 'player', dir: 'c5_guardian_y' },
      { anim: 'c5_guardian_y', name: 'talk', hold: false, who: '보호자', say: '우리 애... 우리 애 어디...' },
      { anim: 'c5_guardian_y', name: 'idle', wait: 900 },
      { who: N, say: '보호자가 네브를 한참 들여다본다.' },
      { who: '보호자', say: '...아니야.' },
      { who: '보호자', say: '우리 애가 아니야.' },
      { walk: 'c5_guardian_y', to: X(1), speed: 1.0, nowait: true },
      { wait: 1500 },
      { who: N, say: '보호자는 돌아보지 않고 마당을 나간다.' },
      { face: 'c5_neb', dir: 'player' },
      { anim: 'c5_neb', name: 'talk', hold: false, who: '네브', say: '...저 이제 짐 아니에요?' },
      { anim: 'c5_neb', name: 'idle', who: '에른', say: '처음부터 아니었어.' },
      { flag: 'c5_neb_freed', remove: 'c5_guardian_y' },
    ];
    if (BC.ROOMS.c5_camp) steps.push(...C2().travel('c5_camp', { door: '1' }, [['경계 진영', 2400]]), { letterbox: false, hud: true });
    else steps.push({ letterbox: false, hud: true });
    return steps;
  };

  // ================================================================ 경계 진영
  S.c5_camp_arrive = [
    { letterbox: true, hud: false, flag: 'c5_camp_seen' },
    { walk: 'player', to: X(11), speed: 1.0, face: 1 },
    { anim: 'mare', name: 'idle', face: 'mare', dir: 'player', wait: 400 },
    { anim: 'mare', name: 'talk', hold: false, who: '마레', say: '에른! 살아 있었구나.' },
    { who: '에른', say: '마레? 여기까지 어떻게...' },
    { who: '마레', say: '보급 수레 따라왔지. 원정대가 여기 진을 친다길래, 나도 불부터 피웠어.' },
    { who: '마레', say: '칼 이리 줘 봐.' },
    { anim: 'mare', name: 'inspect', wait: 1500 },
    { anim: 'mare', name: 'talk', hold: false, who: '마레', say: '...또 엄지에 힘 줬지. 날이 한쪽으로 먹었어.' },
    { anim: 'mare', name: 'idle', who: '마레', say: '손볼 거 있으면 와. 여기서도 망치는 똑같이 들어.' },
    { walk: 'player', to: X(33), speed: 1.0, face: 1 },
    { face: 'c5_officer', dir: 'player' },
    { anim: 'c5_officer', name: 'talk', hold: false, who: '보급관', say: '감정장에서 데려온 아이요? 이름하고 나이를 대시오.' },
    { anim: 'c5_officer', name: 'idle', who: '에른', say: '네브. 열 살입니다.' },
    { anim: 'c5_officer', name: 'talk', hold: false, who: '보급관', say: '구출한 사람 이름도.' },
    { anim: 'c5_officer', name: 'idle', who: '에른', say: '에른. 왕도의 기사입니다.' },
    { sfx: 'page_turn', wait: 900 },
    { who: N, say: '보급관이 종이 두 장에 같은 글을 적고 인장을 찍는다.' },
    { who: N, say: '「보호 확인서 — 네브, 열 살. 구출: 기사 에른.」' },
    { walk: 'neb', to: X(38), speed: 1.0, faceAfter: -1 },
    { anim: 'neb', name: 'hold_paper', flag: 'neb_certificate', sfx: { id: 'page_turn', vol: 0.6 }, wait: 900 },
    { who: N, say: '네브가 확인서를 두 손으로 받아 든다.' },
    { anim: 'player', name: 'receive', wait: 800, do: w => {
      const g = w.game, pr = g.prog, p = w.player;
      pr.items = pr.items || {}; pr.items.cert_copy = 1; g.flags.c5_cert_copy = true;
      w.event('pickup', { item: 'cert_copy', amount: 1, x: p.b.x, y: p.b.y - 30, name: '보호 확인서 사본' });
    } },
    { who: '보급관', say: '사본은 기사께서 가지시오.' },
    { anim: 'player', name: 'idle' },
    { do: w => { const g = w.game; g.respawn = { room: 'c5_camp', x: X(28), y: 17 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    { letterbox: false, hud: true },
  ];
  S.c5_mare = st => [
    { anim: 'mare', name: 'talk', hold: false },
    { who: '마레', say: st.flags.c5_mare_seen ? '불 좋아. 뭐 손볼 거 있어?' : '여기 쇠는 왕도 쇠보다 물러. 그래도 불은 똑같이 뜨겁지.' },
    { flag: 'c5_mare_seen', anim: 'mare', name: 'idle' },
    { menu: w => C5S.forgeMenu(w) },
  ];
  S.c5_officer = [{ who: '보급관', say: '보급선은 이 진영까지요. 그 너머는 기사께서 먼저 보셔야 하오.' }];
  S.c5_camp_merchant = [{ who: '상인', say: '통행증에 원정대 인장도 받았소. 이제 나를 짐으로 볼 사람은 없겠지.' }];
  S.c5_neb = st => [
    { anim: 'neb', name: 'talk', hold: false },
    { who: '네브', say: '마레 아줌마가 빵 줬어요.' },
    { who: '네브', say: '반은 남겨 뒀어요. 내일 거.' },
    { anim: 'neb', name: st.flags.neb_certificate ? 'hold_paper' : 'idle' },
  ];
  S.c5_camp_oldman = [{ who: '노인', say: '그 애가 웃는 건 아직 못 봤소. 그래도 밥은 먹더이다.' }];
  S.c5_camp_guide = st => [{ who: '길잡이', say: st.flags.c5_guide_paid ? '은화는 잘 받았소. 다음 길이 필요하면 또 부르시오. 값은 그때 따로.' : '공짜 길은 없소, 기사 양반. 오늘은 운이 좋았던 거요.' }];
  S.c5_camp_guardian = st => {
    const f = st.flags, first = !f.c5_guardian_talk;
    f.c5_guardian_talk = true;
    return [{ who: '보호자', say: first ? '...그 애도 누군가의 애겠지요. 알아요.' : '우리 애는 아직 어딘가에 있어요. 장부에 이름이 없을 뿐이에요.' }];
  };

  // the road's end: leave now or stay (the camp is a base; nothing holds the knight here)
  S.c5_leave = st => {
    if (st.flags.c5_done) return BC.ROOMS.c6_field ? C2().travel('c6_field', { door: '1' }).concat([{ letterbox: false, hud: true }]) : [];
    return [
      { menu: { title: '떠날까?', cancel: 1, items: [
        { label: '떠난다', desc: '진영을 떠나 잔세로 가는 소금길에 오른다.', on: () => 'c5_end' },
        { label: '아직이다', desc: '마레의 작업장에 들르거나 놓친 곳을 둘러볼 수 있다.', on: () => null },
      ] } },
    ];
  };
  // the end of chapter 5 → chapter 6 (c6_field, door 1) or the "준비 중" card and the title
  S.c5_end = () => {
    const steps = [
      { letterbox: true, hud: false },
      { walk: 'player', to: X(69), speed: 1.0, face: 1 },
      { who: '에른', say: '이 길 끝이 잔세라고 했지. 그 종이 울리던 곳.' },
      { do: w => w.setMusic(null, 2.5) },
      { walk: 'player', to: X(72), speed: 0.9, nowait: true },
      { fade: 'out', t: 1400 },
      { cap: '5장 · 경면회랑의 밀매길 — 끝', capT: 3200 },
      { flag: 'c5_done', do: w => { const g = w.game; g.chapter = Math.max(g.chapter || 0, 6); g.respawn = { room: 'c5_camp', x: X(62), y: 17 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    ];
    if (BC.ROOMS.c6_field) steps.push(...C2().travel('c6_field', { door: '1' }, [['6장 · 소금바람의 잔세', 3200]]).slice(1), { letterbox: false, hud: true });
    else steps.push(
      { cap: '6장 · 소금바람의 잔세 — 준비 중', capT: 3600 },
      { do: (w, ui) => { if (w.game.saveNow) w.game.saveNow(); if (ui && ui.toTitle) ui.toTitle(); } },
    );
    return steps;
  };
})(typeof window !== 'undefined' ? window : globalThis);
