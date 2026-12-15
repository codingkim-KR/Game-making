/* Cycle 1 · chapter 8 "대칭 왕궁과 검은 왕": the demon king's palace, more and more like the kingdom's own palace,
   mirrored and turned over (shown, never explained): the roof with the dawn palace's towers left and right
   swapped, the collapsed ceiling, the old garden sunk into a cave, the dawn gallery of the prologue running the
   other way, the books in mirror writing, the corridor and its reflection, the court under a stone sky (the
   mural turned over, the first hero's statue hanging from the ceiling), the coronation hall entered from the
   other side. Karden (js/sim/boss_karden.js, E-PAL-B02): heavy armour, the duel, the exposed core. Breaking the
   core ends him and the cloned grail together: his hand reaches out as if to a child, then the old kingdom's
   salute; no words (he cannot explain). Erne recognises the pose (Garrick, the statue) and nothing more.
   Then the wanderer comes into the demon castle for the first time, looks for a long while and says only
   「돌아가는 길은 아직 같은가.」; asked, he does not answer. Erne thinks of the people waiting and turns home.
   Erne never learns the truth on screen. Rooms: js/data/rooms/c8.js. Helpers: BC.C8S.
   Karden hooks (set here, chapter 8 only): BC.C4K.onFinalIntro (the throne's trigger: intro, then startFinal)
   and BC.C4K.onDown (his held salute); chapter 4's onEnd / onSurvivalIntro are left alone. Anywhere but
   c8_throne (the test arena) the fight starts at once and his death has no scene.
   Carried 검은 갑주 조각 (prog.items.karden_armor_shard, chapter 4): a small silent resonance at his death.
   Chapter 7 hands over with C2.travel('c8_roof', {door: '1'}, [['8장 · 대칭 왕궁과 검은 왕', 3200]]) (or
   startStory('c8_travel')); the arrival skips the card when that caption was just shown.
   The end hands over to c9_landing (door '1') when it exists, else the "준비 중" card and the title. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';   // narration
  const C2 = () => BC.C2;

  // one-line tips (toasts; shown once per save, flag tip_c8_<key>)
  const TIPS = {
    bird: '바늘새는 세 번 울고 곧게 내리꽂힌다 — 두 번 꽂으면 내려앉아 쉰다',
    drape: '휘장이 머리 위로 오르면 바닥에 빛줄이 그어진다 — 그 줄에서 비켜라',
    crest: '판금검사의 두 번 베기 뒤엔 늦은 찌르기가 온다 — 그때 휘두르지 마라',
    wax: '촛농 시종이 심지를 다시 붙이는 동안은 무방비다',
    tuner: '성핵 조율자는 동료에게 보호막을 씌운다 — 그부터 쓰러뜨려라',
    maid: '거울면 여종은 방금 휘두른 검을 거울에서 되돌려 보낸다',
    core: '드러난 성핵을 베어라 — 빛은 왼쪽, 위, 오른쪽 차례로 갈라진다',
  };

  // ---------------------------------------------------------------- view-only helpers (no-ops headless)
  const view = () => { const g = BC.game; return g && g.addFx ? g : null; };
  const fx = f => { const g = view(); if (g) g.addFx(f); };
  const sfx = (id, o) => { const A = BC.audio; if (A && A.sfx) A.sfx(id, Object.assign({ jitter: 0, force: true }, o || {})); };
  const busy = () => { const ui = BC.C1 && BC.C1.ui(); return !!(ui && ui.story); };
  const cardShown = () => { const ui = BC.C1 && BC.C1.ui(); const t = ui && ui.caption && ui.caption.text; return typeof t === 'string' && t.indexOf('8장') === 0; };
  const rand = () => Math.random();   // visual scatter only
  const karden = w => (BC.C4K && BC.C4K.karden ? BC.C4K.karden(w) : w.findTag('karden'));

  function swordRings(x, y, big) {
    fx({ kind: 'ring', x, y, life: big ? 44 : 26, r: big ? 6 : 3, col: 0xf2ecdc });
    fx({ kind: 'ring', x, y, life: big ? 60 : 34, r: 2, col: 0xe6c065 });
    if (big) fx({ kind: 'flash', x, y, life: 14, r: 10 });
    for (let i = 0; i < (big ? 10 : 5); i++) fx({ kind: 'ember', x: x + (rand() - 0.5) * 10, y: y + (rand() - 0.5) * 10, vx: (rand() - 0.5) * 0.8, vy: -0.3 - rand(), life: 36 + rand() * 30 });
  }
  // Erne's holy sword and Karden's answer each other (the last time softly)
  function resonance(w, soft) {
    const p = w.player, k = karden(w);
    w.event('resonance', { x: p.b.x, y: p.b.y - 30, vol: soft ? 0.45 : 1 });
    swordRings(p.b.x + p.face * 12, p.b.y - 26, !soft);
    if (k) swordRings(k.b.x + k.face * 10, k.b.y - (k.phase === 3 ? 30 : 60), !soft);
    const g = view(); if (!soft && g && g.cameras) g.cameras.main.flash(260, 236, 230, 214, true);
  }
  // the black armour shard from the first meeting answers once, quietly (no words)
  function shardRing(w) {
    const p = w.player, x = p.b.x - p.face * 5, y = p.b.y - 17;
    w.event('sound', { id: 'sword_resonance', x: p.b.x, opt: { vol: 0.22, rate: 0.72 } });
    fx({ kind: 'ring', x, y, life: 40, r: 2, col: 0x8a84a0 });
    fx({ kind: 'ring', x, y, life: 58, r: 1, col: 0xe6c065 });
  }
  // the body goes to ash from inside; true once it is gone
  function crumble(w) {
    const k = karden(w);
    if (!k) return true;
    k.alpha = Math.max(0, (k.alpha == null ? 1 : k.alpha) - 0.011);
    if (rand() < 0.5) fx({ kind: 'ash', x: k.b.x + (rand() - 0.5) * 18, y: k.b.y - 8 - rand() * 40, vx: (rand() - 0.5) * 0.4, vy: -0.2 - rand() * 0.5, life: 50 + rand() * 40 });
    if (k.alpha > 0) return false;
    k.dead = true; k.remove = true;
    return true;
  }

  const C8S = BC.C8S = {
    TIPS, X,
    // per-room state (call from onEnter); scenes queued with later() start once nothing else is playing
    enter(w) { w.c8q = []; w.c8 = {}; },
    later(w, id, ctx) { (w.c8q = w.c8q || []).push([id, ctx || {}, w.room.id]); },
    tick(w) {
      const q = w.c8q;
      if (!q || !q.length || w.roomT <= 2) return;
      if (q[0][2] !== w.room.id) { q.shift(); return; }
      const p = w.player;
      if (!p || p.state === 'dead' || !p.ctrl || w.cutscene || busy()) return;
      const [id, ctx] = q.shift();
      w.startStory(id, ctx);
    },
    tip(w, key) {
      const f = w.game.flags, k = 'tip_c8_' + key;
      if (f[k] || !TIPS[key]) return;
      f[k] = true;
      w.event('hint', { key: 'c8_' + key, text: TIPS[key] });
      if (BC.C1) BC.C1.toast(TIPS[key], 0xe6c065);
    },

    // ---- 뒤집힌 대관실
    throneEnter(w) {
      C8S.enter(w);
      const f = w.game.flags;
      if (f.karden_down && !f.c8_karden_done) f.c8_karden_done = true;   // his scene was cut short (reload)
      if (f.c8_karden_done && !f.c8_done) C8S.later(w, 'c8_azel');      // the wanderer and the way home
    },
    throneTick(w) {
      const f = w.game.flags, c = w.c8 || (w.c8 = {}), k = karden(w);
      if (k && k.phase === 3 && !c.coreTip && k.state !== 'dying' && k.state !== 'dead') { c.coreTip = true; C8S.tip(w, 'core'); }
      if (f.karden_down && !f.c8_karden_done && !c.fall) C8S.fall(w);
    },
    // the core is broken: frame his last gesture (the dying body keeps its own clock under the letterbox)
    fall(w) {
      const c = w.c8 || (w.c8 = {});
      if (c.fall || busy() || w.room.id !== 'c8_throne') return;
      const k = karden(w);
      if (k) k.scripted = true;
      c.fall = true;
      w.startStory('c8_karden_down');
    },
  };

  // ================================================================ Karden's hooks (boss_karden.js calls these)
  BC.C4K = Object.assign(BC.C4K || {}, {
    onFinalIntro(w) {
      if (!w.room || w.room.id !== 'c8_throne') { BC.C4K.startFinal(w); return; }   // the test arena: straight in
      w.startStory(w.game.flags.c8_karden_seen ? 'c8_karden_retry' : 'c8_karden_intro');
    },
    onDown(w) { if (w.room && w.room.id === 'c8_throne') C8S.fall(w); },
  });

  // ================================================================ 지붕
  S.c8_travel = () => [{ flag: 'c8_title' }].concat(C2().travel('c8_roof', { door: '1' }, [['8장 · 대칭 왕궁과 검은 왕', 3200]]), [{ letterbox: false, hud: true }]);
  S.c8_arrive = st => {
    const steps = [{ letterbox: true, hud: false, flag: 'c8_arrived', do: w => { w.game.chapter = Math.max(w.game.chapter || 0, 8); } }];
    if (!st.flags.c8_title && !cardShown()) steps.push({ cap: '8장 · 대칭 왕궁과 검은 왕', capT: 3000 });
    steps.push(
      { flag: 'c8_title', face: 'player', dir: -1, wait: 700 },
      { walk: 'player', to: X(103), speed: 0.9, face: -1 },
      { who: N, say: '궁의 지붕. 잿빛 하늘 아래 탑들이 늘어서 있다.' },
      { who: N, say: '탑의 높이도, 늘어선 순서도 새벽도 왕궁과 같다. 좌우만 뒤바뀌었다.' },
      { who: '에른', say: '...왕궁?' },
      { wait: 900 },
      { who: '에른', say: '아니야. 마왕의 궁이야. 여기서 끝내야 해.' },
      { do: w => { const g = w.game; g.respawn = { room: 'c8_roof', x: X(106), y: 16 * T, face: -1 }; if (g.saveNow) g.saveNow(); } },
      { letterbox: false, hud: true },
    );
    return steps;
  };
  S.c8_hole = [
    { letterbox: true, hud: false },
    { cam: X(46), y: 30 * T, k: 0.05 },
    { wait: 1100 },
    { who: N, say: '지붕이 안쪽으로 내려앉았다. 그 아래로 부서진 방들이 층층이 걸려 있다.' },
    { who: '에른', say: '...내려가는 수밖에.' },
    { cam: null },
    { letterbox: false, hud: true },
  ];

  // ================================================================ 옛 정원
  S.c8_garden_in = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(88), speed: 0.8, face: -1 },
    { cam: X(42), y: 21 * T, k: 0.04 },
    { wait: 1100 },
    { who: N, say: '땅속에 정원이 있다.' },
    { who: N, say: '돌이 된 꽃밭, 물 없는 분수, 바위에 묻힌 창.' },
    { who: '에른', say: '...정원이 땅 밑에 있어.' },
    { cam: null },
    { letterbox: false, hud: true },
  ];
  S.c8_bench = [{ who: N, say: '돌 벤치 위에 나무 검 하나. 손잡이가 아이 손에 맞게 짧다.' }];
  S.c8_flowers = [
    { who: N, say: '꽃잎 하나하나가 핀 모양 그대로 돌이 되었다.' },
    { who: N, say: '꽃 이름을 적은 팻말들. 글자가 모두 거울에 비친 것처럼 뒤집혀 있다.' },
  ];
  S.c8_well = [{ who: N, say: '우물. 두레박 대신 큰 바구니가 사슬에 걸려 있다. 위에서 찬 바람이 내려온다.' }];

  // ================================================================ 반대편 회랑 · 거울 서재
  S.c8_gallery_in = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(96), speed: 0.8, face: -1 },
    { wait: 700 },
    { who: N, say: '높은 창, 덩굴 기둥, 계단처럼 쌓인 단. 그 위로 이어진 회랑.' },
    { who: '에른', say: '...새벽 회랑이야. 후보생 때 처음 걸었던.' },
    { wait: 500 },
    { who: '에른', say: '방향만 반대야.' },
    { letterbox: false, hud: true },
  ];
  S.c8_books = [
    { who: N, say: '책등의 글자가 모두 거울 글씨다.' },
    { who: N, say: '책상 위에 펼친 습자책. 아이 글씨로 한 낱말을 거꾸로 따라 썼다. 「새벽도」' },
    { who: '에른', say: '...우리 도시 이름이잖아.' },
  ];

  // ================================================================ 거울의 방
  S.c8_mirrors_in = [{ who: N, say: '벽마다 거울이 걸려 있다. 비친 회랑은 이쪽과 반대로 뻗어 있다.' }];
  S.c8_gate_shut = [
    { who: N, say: '쇠살문이 내려와 있다. 이쪽에는 지렛대가 없다.' },
    { who: N, say: '옆 거울 속의 쇠살문은 올라가 있다.' },
  ];
  S.c8_mirror_lever = [{ who: N, say: '지렛대를 당긴다. 유리 저편에서 쇠사슬 감기는 소리가 난다.' }];
  // through the glass: a short fade, the knight on the other side (BC.ENT.c8mirror passes {to, face, set, clear})
  S.c8_mirror_step = (st, ctx) => {
    const c = ctx || {}, to = c.to || [0, 0];
    const steps = [
      { do: w => { w.event('sound', { id: 'sword_resonance', x: w.player.b.x, opt: { vol: 0.28, rate: 1.7 } }); fx({ kind: 'ring', x: w.player.b.x, y: w.player.b.y - 24, life: 24, r: 4, col: 0xd8d4ec }); } },
      { fade: 'out', t: 260 },
      { do: w => {
        const p = w.player, f = w.game.flags;
        p.b.x = X(to[0]); p.b.y = (to[1] + 1) * T; p.b.vx = 0; p.b.vy = 0;
        if (c.face) p.face = c.face;
        if (BC.phys && BC.phys.probeGround) BC.phys.probeGround(w.room, p.b);
        p.lastSafe = { x: p.b.x, y: p.b.y };
        if (c.set) f[c.set] = true;
        if (c.clear) delete f[c.clear];
        const g = view(); if (g && g.snapCamera) g.snapCamera();
      } },
      { wait: 140 },
      { fade: 'in', t: 320 },
    ];
    if (!st.flags.c8_mirror_seen) steps.push({ flag: 'c8_mirror_seen', who: N, say: '유리가 물처럼 갈라졌다가 등 뒤에서 닫힌다.' });
    return steps;
  };

  // ================================================================ 거꾸로 된 안뜰
  S.c8_ante_in = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(54), speed: 0.8, face: -1 },
    { cam: X(36), y: 12 * T, k: 0.04 },
    { wait: 1000 },
    { who: N, say: '안뜰이다. 발코니, 벽화, 화분. 왕궁 안뜰과 같은 자리에 같은 것들이 있다.' },
    { who: N, say: '다만 좌우가 뒤바뀌었고, 하늘 대신 돌 천장이 덮여 있다.' },
    { cam: X(49), y: 10 * T, k: 0.05 },
    { wait: 800 },
    { who: N, say: '천장에 상 하나가 거꾸로 매달려 있다.' },
    { cam: null },
    { letterbox: false, hud: true },
  ];
  S.c8_statue = [
    { who: N, say: '첫 용사의 상. 검끝을 땅에 대고, 왼손을 가슴에 얹은 채 고개를 숙였다.' },
    { who: N, say: '안뜰의 상과 똑같다. 천장에 거꾸로 매달려 있다는 것만 다르다.' },
    { who: '에른', say: '...왜 여기에도 있지.' },
  ];
  S.c8_mural = [
    { who: N, say: '벽화. 늙은 왕이 성배를 받쳐 들고, 성배의 빛이 어린 왕자의 이마로 흘러든다.' },
    { who: N, say: '안뜰의 벽화와 같은 그림이다. 위아래가 뒤집혀 걸려 있다.' },
    { who: N, say: '명판의 글자도 거울에 비친 것처럼 뒤집혀 있다.' },
    { who: '에른', say: '...안뜰의 그 벽화야.' },
  ];

  // ================================================================ 뒤집힌 대관실 · Karden
  S.c8_karden_intro = [
    { letterbox: true, hud: false, flag: 'c8_karden_seen' },
    { music: null, fade: 1.5 },
    { walk: 'player', to: X(31), speed: 0.8, face: -1 },
    { cam: 'karden', k: 0.05 },
    { wait: 900 },
    { who: N, say: '빈 왕좌 앞에 검은 기사가 서 있다. 검끝을 바닥에 세운 채, 왕좌 쪽을 향해.' },
    { face: 'karden', dir: 'player', wait: 800 },
    { do: w => resonance(w), wait: 1300 },
    { who: N, say: '두 자루의 검이 같은 소리로 운다.' },
    { who: '에른', say: '...경계의 그 기사.' },
    { anim: 'karden', name: 'first', wait: 1500 },
    { cam: null },
    { letterbox: false, hud: true, do: w => { const k = karden(w); if (k) k.hold = null; BC.C4K.startFinal(w); } },
  ];
  S.c8_karden_retry = [
    { letterbox: true, hud: false },
    { cam: 'karden', k: 0.06 },
    { face: 'karden', dir: 'player', wait: 500 },
    { who: N, say: '검은 기사가 다시 검을 든다.' },
    { cam: null },
    { letterbox: false, hud: true, do: w => { const k = karden(w); if (k) k.hold = null; BC.C4K.startFinal(w); } },
  ];

  // the wanderer comes in (the first time inside), one line, no answer, and leaves first; Erne turns home
  const wanderer = () => [
    { walk: 'player', to: X(33), speed: 0.8 },
    { face: 'player', dir: 1, wait: 600 },
    { music: 'azel', fade: 2.5 },
    { do: w => {
      w.spawn({ t: 'npc', sheet: 'npc_azel', tag: 'azel', name: '방랑자', face: -1, lookAt: false }, X(62), 16 * T);
      const gs = BC.game; if (gs) gs.camTarget = { x: X(43), y: w.player.b.y, k: 0.04 };
    } },
    { walk: 'azel', to: X(56), speed: 0.6 },
    { wait: 900 },
    { who: N, say: '방랑자가 문턱 앞에서 멈춘다. 한참 뒤에야 안으로 들어선다.' },
    { walk: 'azel', to: X(46), speed: 0.55 },
    { do: () => { const gs = BC.game; if (gs) gs.camTarget = { x: X(39), y: gs.world.player.b.y, k: 0.04 }; } },
    { anim: 'azel', name: 'watch', wait: 2400 },
    { who: N, say: '방랑자는 오래 궁 안을 둘러본다. 깨진 거울, 빈 왕좌, 바닥의 재.' },
    { anim: 'azel', name: 'idle', wait: 500 },
    { face: 'azel', dir: 'player', wait: 600 },
    { who: '방랑자', say: '돌아가는 길은 아직 같은가.' },
    { who: '에른', say: '...무슨 뜻이에요?' },
    { wait: 1100 },
    { face: 'azel', dir: -1, wait: 500 },
    { who: N, say: '방랑자는 대답 대신 빈 왕좌를 바라본다.' },
    { wait: 900 },
    { walk: 'azel', to: X(62), speed: 0.9, who: N, say: '그리고 먼저 돌아서 나간다.' },
    { remove: 'azel', music: 'dawn_city', fade: 3, wait: 900 },
    { who: N, say: '검을 쥔 손이 가늘게 떨린다.' },
    { who: '에른', say: '...이리스한테 손부터 보여 줘야겠다.' },
    { who: '에른', say: '로웬이랑은 결투하기로 했지. 망토 걸고.' },
    { who: '에른', say: '마레한테는, 이 검이 끝까지 버텼다고.' },
    { who: N, say: '회색문을 지나던 수레들. 다시 불을 지핀 홍로성. 경계에서 데려 나온 아이.' },
    { who: '에른', say: '돌아가자. 다들 기다리고 있어.' },
    { flag: 'c8_azel_done', cam: null },
  ].concat(S.c8_end());

  // his last gesture: started at the core's breaking (C8S.fall); the hand reaches out, the salute, held
  S.c8_karden_down = (st, ctx) => {
    const w = BC.game && BC.game.world;
    if (!w || !w.room || w.room.id !== 'c8_throne') return [];   // the test arena has no scene
    const k = karden(w), shard = !!(((st.prog && st.prog.items) || {}).karden_armor_shard || st.flags.karden_armor_shard);
    const steps = [
      { letterbox: true, hud: false },
      { cam: 'karden', k: 0.07 },
      { until: ww => { const kk = karden(ww); return !kk || kk.state === 'dead'; } },
      { music: 'grief', fade: 3 },
      { wait: 900 },
      { who: N, say: '손이 에른 쪽으로 뻗었다가 멈췄다. 어린아이를 부르듯, 낮게.' },
      { who: N, say: '그리고 천천히 가슴으로 돌아갔다. 무릎을 꿇은 채, 고개를 숙이고.' },
    ];
    const p = w.player;
    if (k && p) {
      const side = p.b.x < k.b.x ? -1 : 1, d = Math.abs(p.b.x - k.b.x);
      if (d > 84 || d < 56) steps.push({ walk: 'player', to: BC.clamp(k.b.x + side * 66, X(10), X(36)), speed: 0.7 });   // near, the blade clear of him
      steps.push({ face: 'player', dir: 'karden' });
    }
    steps.push(
      { wait: 600 },
      { who: '에른', say: '...또 그 자세야.' },
      { wait: 800 },
      { who: N, say: '투구 안쪽에서 무언가 말하려는 숨소리가 난다. 말이 되지 못한다.' },
      { who: '에른', say: '무슨 말을 하려는 거야.' },
      { wait: 1300 },
      { do: ww => resonance(ww, true), wait: 1500 },
    );
    if (shard) steps.push({ do: ww => shardRing(ww), wait: 1700 });
    steps.push(
      { shake: [1.5, 50], do: ww => ww.event('sound', { id: 'collapse_rumble', x: ww.player.b.x, opt: { vol: 0.3 } }) },
      { who: N, say: '검은 갑주가 안쪽부터 재가 되어 무너진다.' },
      { until: ww => crumble(ww) },
      { wait: 700 },
      { shake: [3, 30], do: ww => {
        ww.event('sound', { id: 'mirror_shatter', x: ww.player.b.x, opt: { vol: 0.4, rate: 0.8 } });
        const A = BC.audio; if (A && A.loop) A.loop('amb', null, { fadeOut: 3 });
      }, wait: 900 },
      { who: N, say: '궁 안의 거울들이 한꺼번에 금이 갔다가, 잠잠해진다.' },
      { music: null, fade: 3 },
      { wait: 1200 },
      { flag: 'c8_karden_done', do: ww => { const g = ww.game; g.respawn = { room: 'c8_throne', x: X(56), y: 16 * T, face: -1 }; if (g.saveNow) g.saveNow(); } },
    );
    return steps.concat(wanderer());
  };
  // after a reload past his death: the wanderer and the way home
  S.c8_azel = () => [{ letterbox: true, hud: false }].concat(wanderer());

  // ================================================================ the chapter end → chapter 9 (c9_landing) or the card and the title
  S.c8_end = () => {
    const steps = [
      { letterbox: true, hud: false },
      { face: 'player', dir: 1 },
      { walk: 'player', to: X(55), speed: 0.9, face: 1 },
      { do: w => w.setMusic(null, 2.5) },
      { walk: 'player', to: X(61), speed: 0.9, nowait: true },
      { fade: 'out', t: 1400 },
      { cap: '8장 · 대칭 왕궁과 검은 왕 — 끝', capT: 3200 },
      { flag: 'c8_done', do: w => { const g = w.game; g.chapter = Math.max(g.chapter || 0, 9); g.respawn = { room: 'c8_throne', x: X(56), y: 16 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    ];
    if (BC.ROOMS.c9_landing) steps.push(...C2().travel('c9_landing', { door: '1' }, [['9장 · 귀환과 배신', 3200]]).slice(1), { letterbox: false, hud: true });
    else steps.push(
      { cap: '9장 · 귀환과 배신 — 준비 중', capT: 3600 },
      { do: (w, ui) => { if (w.game.saveNow) w.game.saveNow(); if (ui && ui.toTitle) ui.toTitle(); } },
    );
    return steps;
  };
})(typeof window !== 'undefined' ? window : globalThis);
