/* Cycle 1 · chapter 6 "소금바람의 잔세": lime-white salt and broken irrigation; the old wheat fields are the hunting
   ground of something with scything arms (nothing of it is ever shown: cut stalks, a carcass, tracks). The weak
   monsters only eat and repeat; one habit looks like drill, one rusted buckle bears the kingdom's mark - Erne
   notices, nobody explains. The refuge's survivors confirm that the rescue bell chapter 4's black king left for
   was a real call for help (they rang it three nights; something black came and the beasts scattered), and the
   cracked bell and its torn rope in the signal tower show it. Optional: 로타 and 단추 (js/sim/boss_rota.js; the
   scenes below replace its defaults; the same rewards whatever happens to 단추). Rooms: js/data/rooms/c6.js.
   Helpers: BC.C6S. Chapter 5's end hands over with C2.travel('c6_field', {door: '1'}, [['6장 · 소금바람의 잔세',
   3200]]); the arrival scene skips the card when that caption was just shown. The end hands over to c7_terrace
   (door '1'), else the "준비 중" card and the title. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';   // narration
  const C2 = () => BC.C2;
  const toast = (t, c) => BC.C1 && BC.C1.toast(t, c);

  // one-line tips (toasts; shown once per save, flag tip_c6_<key>)
  const TIPS = {
    rat: '소금턱 쥐는 갈라진 바닥에 숨어 있다 — 수정 소리가 나면 곧 튀어나온다',
    pack: '쥐 떼는 먹이 더미 곁을 떠나지 않는다 — 한 마리씩 끌어내서 상대하라',
    porter: '짐틀 멜꾼은 붙잡아 내려찍는다 — 손이 뻗는 순간 굴러서 빠져나가라',
    mourner: '뒤집힌 망부는 밀물 박자로 그물과 작살을 번갈아 던진다 — 박자를 세어라',
    sandpiper: '유리부리 도요는 활공한 뒤 날개를 접고 쫀다 — 접는 순간이 틈이다',
    saltbow: '염창 석궁잔류는 쥐를 불러내고 같은 높이만 겨눈다 — 쏜 뒤 장전이 틈이다',
    wind: '풀무 손잡이를 당기면 바람 기둥이 잠시 선다 — 몸이 뜨면 꼭대기에서 옆으로 건너라',
    lift: '승강대에 올라서 있으면 저절로 오르내린다',
  };

  const busy = () => { const ui = BC.C1 && BC.C1.ui(); return !!(ui && ui.story); };
  const cardShown = () => { const ui = BC.C1 && BC.C1.ui(); const t = ui && ui.caption && ui.caption.text; return typeof t === 'string' && t.indexOf('6장') === 0; };

  const C6S = BC.C6S = {
    TIPS, X,
    // per-room state (call from onEnter); scenes queued with later() start once nothing else is playing
    enter(w) { w.c6q = []; w.c6 = {}; },
    later(w, id, ctx) { (w.c6q = w.c6q || []).push([id, ctx || {}, w.room.id]); },
    tick(w) {
      const q = w.c6q;
      if (!q || !q.length || w.roomT <= 2) return;
      if (q[0][2] !== w.room.id) { q.shift(); return; }
      const p = w.player;
      if (!p || p.state === 'dead' || !p.ctrl || w.cutscene || busy()) return;
      const [id, ctx] = q.shift();
      w.startStory(id, ctx);
    },
    tip(w, key) {
      const f = w.game.flags, k = 'tip_c6_' + key;
      if (f[k] || !TIPS[key]) return;
      f[k] = true;
      w.event('hint', { key: 'c6_' + key, text: TIPS[key] });
      toast(TIPS[key], 0xe6c065);
    },
    fieldEnter(w) {
      C6S.enter(w);
      if (!w.game.flags.c6_arrived) C6S.later(w, 'c6_arrive');
    },
    pierEnter(w) {
      C6S.enter(w);
      if (!w.game.flags.c6_pier_seen) C6S.later(w, 'c6_pier_in');
    },
  };

  // ================================================================ 소금 밀밭
  S.c6_arrive = st => {
    const steps = [{ letterbox: true, hud: false, flag: 'c6_arrived', do: w => { w.game.chapter = Math.max(w.game.chapter || 0, 6); } }];
    if (!st.flags.c6_title && !cardShown()) steps.push({ cap: '6장 · 소금바람의 잔세', capT: 3000 });
    steps.push(
      { flag: 'c6_title', face: 'player', dir: 1, wait: 500 },
      { walk: 'player', to: X(9), speed: 1.0, face: 1 },
      { who: N, say: '석회빛 소금이 지평선까지 깔려 있다. 바람이 밀 그루터기를 스치고 지나간다.' },
      { who: '에른', say: '그날 종소리는 이쪽에서 났다.' },
      { do: w => { const g = w.game; g.respawn = { room: 'c6_field', x: X(4), y: 17 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
      { letterbox: false, hud: true },
    );
    return steps;
  };
  S.c6_stalks = [
    { who: N, say: '밀 그루터기가 한 줄로 잘려 있다. 낫질이 아니다. 한 번에 넓게 휘둘러 쓸어 간 폭이다.' },
    { who: N, say: '잘린 단면에 소금이 하얗게 맺혔다.' },
  ];
  S.c6_carcass = [
    { who: N, say: '짐승 한 마리가 밀밭 한가운데 쓰러져 있다. 상처는 몸통을 가로질러 하나뿐이다.' },
    { who: N, say: '뼈가 안쪽으로 접혀 있다. 아무도 먹지 않았다.' },
  ];
  S.c6_tracks = [
    { who: N, say: '굳은 소금 위에 깊은 자국이 두 줄 이어진다. 걸음 사이가 사람 키보다 넓다.' },
    { who: N, say: '자국은 수로 쪽으로 이어졌다가, 되돌아 나온다.' },
  ];
  S.c6_field_post = [
    { who: N, say: '말뚝에 녹슨 가죽끈이 걸려 있다. 버클에 왕국의 문장이 눌려 있다.' },
    { who: N, say: '끈은 누가 풀어 놓은 것처럼 곱게 접혀 있다.' },
  ];

  // ================================================================ 말라붙은 수로
  S.c6_canal_gate = [
    { who: N, say: '수문 앞에 먹이 부스러기가 네 줄로 곧게 놓여 있다. 쥐는 줄이 흐트러지면 다시 맞춘다.' },
  ];
  S.c6_canal_water = [
    { who: N, say: '수로 바닥에 소금이 두껍게 굳었다. 물은 오래전에 끊겼다.' },
    { who: N, say: '맞은편 둑으로 건너가는 거룻배가 모래 위에 얹혀 있다. 감아올리는 바퀴는 이쪽 둑에 있다.' },
  ];
  S.c6_flood_on = [
    { letterbox: true, hud: false, shake: [1.2, 40], wait: 600 },
    { who: N, say: '바퀴가 돌자 막혀 있던 수문이 열린다. 먼 둑 너머에서 물소리가 올라온다.' },
    { who: N, say: '소금 바닥 위로 물이 차오르고, 거룻배가 천천히 떠오른다.' },
    { letterbox: false, hud: true },
  ];
  S.c6_barge_dry = [{ who: N, say: '거룻배가 소금 위에 얹혀 움직이지 않는다. 물이 차야 뜰 것이다.' }];
  S.c6_drain_on = [
    { letterbox: true, hud: false, shake: [1.0, 30], wait: 500 },
    { who: N, say: '바퀴가 돌자 둑 위 수로의 물이 빠지고, 높은 덧문이 쇳소리를 내며 올라간다.' },
    { letterbox: false, hud: true },
  ];
  S.c6_gate_shut = [{ who: N, say: '높은 수로 끝에 쇠 덧문이 내려와 있다. 아래 둑에 감아올리는 바퀴가 있다.' }];
  S.c6_aqueduct = [{ who: N, say: '「위 수로 — 물길을 닫을 때는 아래 바퀴를 돌릴 것」 누가 쇠판에 새겨 놓았다.' }];

  // ================================================================ 잔세 피난소
  S.c6_pier_in = [
    { flag: 'c6_pier_seen', do: w => { const g = w.game; g.respawn = { room: 'c6_pier', x: X(8), y: 17 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    { who: N, say: '무너진 창고 아래 몇 사람이 모여 있다. 사람의 목소리가 오랜만이다.' },
  ];
  S.c6_tally = [
    { who: N, say: '벽에 숯으로 그은 줄이 사흘 치다. 줄마다 아래에 종 모양이 그려져 있다.' },
  ];
  S.c6_refuge_wall = [
    { who: N, say: '피난소 벽에 파인 홈이 일정하다. 짐승이 문을 긁은 자국이 아니다. 누가 같은 간격으로 두드렸다.' },
  ];
  S.c6_woman = st => {
    const first = !st.flags.c6_woman_talk;
    if (!first) return [{ who: '여인', say: '종은 아직 저 위에 걸려 있어요. 소리는 안 나지만.' }];
    return [
      { anim: 'c6_woman', name: 'talk', hold: false },
      { who: '에른', say: '종소리를 들었습니다. 멀리서.' },
      { who: '여인', say: '...들렸군요. 우린 아무도 안 들을 줄 알았어요.' },
      { who: '여인', say: '사흘 밤을 쳤어요. 짐승들이 문 앞까지 와서요. 밤마다 더 가까이.' },
      { who: '여인', say: '사흘째 새벽에 검은 갑옷이 왔어요. 짐승들이 그쪽으로 흩어졌어요.' },
      { flag: 'c6_woman_talk', who: '여인', say: '문은 열지 못했어요. 그래도 그날부터 아무도 안 왔어요.' },
      { anim: 'c6_woman', name: 'idle' },
    ];
  };
  S.c6_old = [
    { who: '노인', say: '밀밭에서 베는 소리가 나면 숨을 죽이오. 소리가 지나가면 밭에 나가 볼 것이 남지.' },
    { who: '노인', say: '검은 것이 지나간 자리엔 짐승만 쓰러져 있었소. 사람 쪽 문은 하나도 부서지지 않았고.' },
  ];
  S.c6_child = st => {
    const f = st.flags, first = !f.c6_child_talk;
    f.c6_child_talk = true;
    return [{ who: '아이', say: first ? '종줄은 내가 당겼어. 손바닥이 다 벗겨졌어.' : '종은 이제 안 울려. 줄이 끊어졌거든.' }];
  };
  S.c6_galley_sign = [
    { who: N, say: '좌초한 배의 현창이 열려 있다. 안에서 접시 부딪는 소리가 일정하게 난다.' },
    { who: N, say: '소리는 하나, 둘, 셋을 세고 처음으로 돌아간다.' },
  ];

  // ================================================================ 신호탑
  S.c6_signal_in = [
    { who: N, say: '탑 안은 소금바람이 위로 빨려 올라간다. 위쪽에서 줄 끝이 달그락거린다.' },
  ];
  S.c6_signal_log = [
    { who: N, say: '당직 기록판이다. 「사흘째 종. 나흘째 종줄 끊김. 다섯째 아침 종 멈춤. 짐승 소리 없음.」' },
  ];
  S.c6_bell_cracked = [
    { who: N, say: '갈라진 쇳소리가 난다. 종 몸통에 금이 안쪽에서 바깥으로 벌어져 있다.' },
    { who: N, say: '추가 닿는 자리마다 쇠가 반짝일 만큼 닳았다. 오래, 많이 쳤다.' },
  ];
  S.c6_bell_rope = [
    { who: N, say: '종줄이 손이 닿는 높이에서 끊겼다. 끊긴 끝에 천 조각이 겹겹이 감겨 있고, 천이 갈색으로 굳었다.' },
    { who: '에른', say: '...' },
  ];

  // ================================================================ 잔세 문루
  S.c6_gate_posts = [
    { who: N, say: '문루 기둥마다 같은 높이에 같은 홈이 파여 있다. 줄 맞춰 창을 세우던 자리 같다.' },
  ];
  S.c6_gate_end = [
    { who: N, say: '「잔세 — 피난소 문루」 아래에 누가 숯으로 덧썼다. 「문은 안에서 열 것」' },
  ];

  // the road's end: leave now (the knight may also go back; nothing holds him here)
  S.c6_leave = st => {
    if (st.flags.c6_done) return BC.ROOMS.c7_terrace ? C2().travel('c7_terrace', { door: '1' }).concat([{ letterbox: false, hud: true }]) : [];
    return S.c6_end();
  };
  // the end of chapter 6 → chapter 7 (c7_terrace, door 1) or the "준비 중" card and the title
  S.c6_end = () => {
    const steps = [
      { letterbox: true, hud: false },
      { walk: 'player', to: X(95), speed: 1.0, face: 1 },
      { who: '에른', say: '이 길 끝은 잿빛 성채라고 했지.' },
      { do: w => w.setMusic(null, 2.5) },
      { walk: 'player', to: X(98), speed: 0.9, nowait: true },
      { fade: 'out', t: 1400 },
      { cap: '6장 · 소금바람의 잔세 — 끝', capT: 3200 },
      { flag: 'c6_done', do: w => { const g = w.game; g.chapter = Math.max(g.chapter || 0, 7); g.respawn = { room: 'c6_gate', x: X(88), y: 17 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    ];
    if (BC.ROOMS.c7_terrace) steps.push(...C2().travel('c7_terrace', { door: '1' }, [['7장 · 잿빛 성채', 3200]]).slice(1), { letterbox: false, hud: true });
    else steps.push(
      { cap: '7장 · 잿빛 성채 — 준비 중', capT: 3600 },
      { do: (w, ui) => { if (w.game.saveNow) w.game.saveNow(); if (ui && ui.toTitle) ui.toTitle(); } },
    );
    return steps;
  };

  // ================================================================ 로타 (optional; BC.C6 in js/sim/boss_rota.js)
  // No verdict either way: she counts plates, he serves; whatever the knight does with 단추, the same rewards.
  S.c6_rota_intro = () => {
    const C6 = BC.C6, w = BC.game && BC.game.world, bt = w && C6.button(w), r = w && C6.rota(w);
    const steps = [
      { letterbox: true, hud: false, flag: 'c6_rota_seen' },
      { music: null, fade: 1.2 },
      { cam: 'rota', k: 0.05 },
      { wait: 500 },
      { who: N, say: '긴 식탁마다 빈 접시가 놓여 있다. 닻을 팔에 감은 선장이 접시를 하나씩 센다.' },
      { who: N, say: '한 바퀴를 다 세면 처음으로 돌아간다.' },
      { who: '단추', say: '선장님, 손님이에요.' },
    ];
    if (bt && r) steps.push(
      { walk: 'rota_button', to: r.b.x + (r.face < 0 ? -1 : 1) * 30, speed: 1.1 },
      { anim: 'rota_button', name: 'serve' },
      { wait: 700 },
    );
    steps.push(
      { who: '로타', say: '...식사는 아직이다.' },
      { cam: null },
      { letterbox: false, hud: true },
      { do: w2 => C6.startRota(w2) },
    );
    return steps;
  };
  S.c6_rota_down = () => {
    const w = BC.game && BC.game.world, C6 = BC.C6, bt = w && C6.button(w);
    const struck = !!(w && w.game.flags.c6_button_down);
    const steps = [
      { letterbox: true, hud: false },
      { wait: 600 },
      { who: N, say: '로타는 접시 하나를 세다 멈췄다.' },
    ];
    if (struck) steps.push({ who: N, say: '식탁 끝에 접시가 하나 더 놓여 있다. 단추 자리다.' });
    else if (bt && bt.state !== 'dead') steps.push({ who: N, say: '단추가 그 곁에 무릎을 꿇고 접시를 하나 내려놓았다.' });
    steps.push({ who: '에른', say: '...누구를 기다린 거지.' }, { letterbox: false, hud: true });
    return steps;
  };
})(typeof window !== 'undefined' ? window : globalThis);
