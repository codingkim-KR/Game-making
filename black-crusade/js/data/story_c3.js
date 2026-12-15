/* Cycle 1 · chapter 3 "홍로성 공방": scenes, talk and the keep's workshop (BC.C3 helpers).
   Canon (docs/STORY.md): the keep makes blades and wall-repair stone; apart from the invader remnants, a private
   troop of the kingdom diverts the supplies; Hagen is a plain exploiter who binds the workers with fear (no
   misunderstanding, no redemption speech); machines tie into the fights (lifts, valves, shield lines); the
   breach skill opens the blocked supply road; afterwards the keep is a recovered base the player may leave at
   once. Flags: c3_arrive → c3_yard_scene / c3_extort_down → c3_fan → c3v_a / c3v_b → c3_quarters_in →
   seen_hagen → hagen_down (c3_hagen_down) → c3_freed_seen → c3_rubble_broken → c3_done.
   Rooms: js/data/rooms/c3.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';
  const C2 = () => BC.C2;
  const toast = (t, c) => BC.C1 && BC.C1.toast(t, c);
  const FOREMAN = '작업반장';

  // ---------------------------------------------------------------- the keep's workshop (c3_freed)
  const C3 = BC.C3 = BC.C3 || {};
  Object.assign(C3, {
    forgeMenu(w) {
      const pr = w.game.prog, lv = pr.upgrade || 0, next = C2().FORGE[lv], atk = BC.heroAtk(pr);
      const items = [];
      if (next) items.push({
        label: '검 강화   +' + lv + ' → +' + (lv + 1),
        desc: '은화 ' + next.coin + ' · 성검 조각 ' + next.shards + '   (가진 것: 은화 ' + (pr.coin || 0) + ' · 조각 ' + (pr.shards || 0) + ')   공격력 ' + atk + ' → ' + (atk + 4),
        on: w => C3.upgrade(w),
      });
      else items.push({ label: '검 강화   +' + lv + ' (끝)', desc: '더는 손댈 데가 없다. 공격력 ' + atk, on: () => [{ who: FOREMAN, say: '이 이상은 저희 망치로는 무립니다.' }, { menu: w => C3.forgeMenu(w) }] });
      items.push({ label: '이야기', desc: '작업반장과 이야기한다.', on: w => C3.foremanTalk(w).concat([{ menu: w => C3.forgeMenu(w) }]) });
      items.push({ label: '나가기', on: () => [{ anim: 'c3_foreman', name: 'idle' }] });
      return { title: '홍로성 공방', items, cancel: items.length - 1, width: 320 };
    },
    upgrade(w) {
      const pr = w.game.prog, lv = pr.upgrade || 0, next = C2().FORGE[lv];
      if (!next) return [{ menu: w => C3.forgeMenu(w) }];
      const lackC = (pr.coin || 0) < next.coin, lackS = (pr.shards || 0) < next.shards;
      if (lackC || lackS) {
        return [
          { who: FOREMAN, say: lackS ? '성검 조각이 모자랍니다. 그건 저희 쇠로는 못 메웁니다.' : '은화가 모자랍니다. 숯값은 있어야 불을 올리지요.' },
          { menu: w => C3.forgeMenu(w) },
        ];
      }
      pr.coin -= next.coin; pr.shards -= next.shards; pr.upgrade = lv + 1;
      return [
        { anim: 'c3_foreman', name: 'idle' },
        { sfx: 'hit_armor', wait: 350 }, { sfx: 'hit_armor', wait: 350 }, { sfx: { id: 'hit_heavy', vol: 0.8 }, wait: 500, shake: [1.5, 8] },
        { anim: 'c3_foreman', name: 'talk' },
        { who: FOREMAN, say: '됐습니다. 홍로성 쇠로 날을 다시 세웠습니다.' },
        { do: w => toast('검 강화 +' + pr.upgrade + ' · 공격력 ' + BC.heroAtk(pr), 0xe6c065) },
        { menu: w => C3.forgeMenu(w) },
      ];
    },
    foremanTalk(w) {
      const f = w.game.flags;
      if (!f.c3_foreman_talk) {
        f.c3_foreman_talk = true;
        return [
          { who: FOREMAN, say: '장부를 태우기 전에 다 같이 읽었습니다. 보수재는 하겐 사병들 막사로 갔더군요.' },
          { who: FOREMAN, say: '성벽 대신 자기 성을 쌓고 있었던 겁니다.' },
        ];
      }
      return [{ who: FOREMAN, say: '이제 품삯은 장부 말고 손에 쥐여 줍니다. 그게 다입니다.' }];
    },
  });

  // ---------------------------------------------------------------- 산길 보급로
  S.c3_arrive = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(6), speed: 1.0 },
    { face: 'c3_quarter', dir: 'player' },
    { anim: 'c3_quarter', name: 'talk' },
    { who: '보급관', say: '수레는 여기서 멈추오. 위쪽 길목에 회색문에서 흩어진 잔당이 눌러앉았소.' },
    { who: '보급관', say: '홍로성 굴뚝은 연기를 뿜는데, 성벽 보수재는 한 달째 한 수레도 안 내려왔소.' },
    { who: '보급관', say: '구원 요청 편지엔 이름이 없었소. 노동자들이 썼다는 것만 알지.' },
    { who: '에른', say: '길부터 열게요.' },
    { anim: 'c3_quarter', name: 'idle' },
    { do: w => { const g = w.game; g.chapter = Math.max(g.chapter || 0, 3); g.respawn = { room: 'c3_pass', x: X(12), y: 18 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    { letterbox: false, hud: true },
  ];
  S.c3_quarter = [{ who: '보급관', say: '수레는 내가 지키겠소. 길이 열리면 바로 따라 올라가지.' }];

  // ---------------------------------------------------------------- 하역장
  S.c3_yard_scene = [
    { letterbox: true, hud: false },
    { cam: 'c3_extort', k: 0.05 },
    { wait: 400 },
    { who: '노동자', say: '석 달째 품삯이 없습니다. 애가 아파서...' },
    { who: '집행검', say: '품삯은 장부에 달아 놨다. 하겐 님 장부에.' },
    { who: '집행검', say: '불만 있으면 직접 올라가서 말해. 이름 한 줄 더 적히겠지만.' },
    { face: 'c3_extort', dir: 'player' },
    { who: '집행검', say: '...넌 뭐야. 장부에 없는 얼굴인데.' },
    { walk: 'c3_worker1', to: X(3), speed: 1.8, nowait: true },
    { cam: null },
    { letterbox: false, hud: true },
    { do: w => { const e = w.findTag('c3_extort'); if (e) e.aggro = true; } },
  ];
  S.c3_yard_worker = st => st.flags.c3_extort_down
    ? [
      { who: '노동자', say: '...고맙다는 말은 못 합니다. 누가 볼지 몰라서요.' },
      { who: '노동자', say: '위로 가시려면 화물 승강로예요. 사람 태우는 데는 아니지만.' },
    ]
    : [{ who: '노동자', say: '...' }];

  // ---------------------------------------------------------------- 화물 승강로 · 흑맥광산
  S.c3_lift_sign = [{ who: N, say: '승강기 옆 철판에 새긴 글씨. 「화물 전용. 사람은 짐 다음.」' }];
  S.c3_mine_sign = [{ who: N, say: '갱도 입구의 나무판. 「3갱 할당량 — 미달자는 장부에 적는다.」' }];
  S.c3_fan_valve = [{ who: N, say: '밸브를 끝까지 돌리자, 환기 갱 깊은 곳에서 바람이 올라온다.' }];

  // ---------------------------------------------------------------- 증기 밸브실
  S.c3_valve_a = [{ who: N, say: '밸브를 돌리자 앞쪽 배관이 잠잠해진다. 대신 안쪽 배관이 끓어오른다.' }];
  S.c3_valve_b = [
    { shake: [1.5, 12] },
    { who: N, say: '마지막 밸브가 맞물린다. 안쪽 증기가 빠지고, 출구 쪽에서 빗장 풀리는 소리가 난다.' },
  ];
  S.c3_gate_shut = [{ who: N, say: '증기 압력으로 잠긴 철문이다. 어딘가의 밸브가 이걸 붙들고 있다.' }];

  // ---------------------------------------------------------------- 노동자 숙소
  S.c3_quarters_in = [
    { letterbox: true },
    { wait: 300 },
    { who: N, say: '숙소가 조용해진다. 아무도 고개를 들지 않는다.' },
    { letterbox: false },
  ];
  S.c3_q_worker = [{ who: '노동자', say: '...장부에 적히는 건 싫습니다. 다른 사람한테 물어보세요.' }];
  S.c3_q_woman = [{ who: '노동자', say: '어제 한 사람이 위로 불려 갔어요. 아직 안 내려왔어요.' }];
  S.c3_q_child = st => [{ who: '아이', say: st.flags.c3_child_talk ? '엄마가 기사님 쳐다보지 말래요.' : '기사님도 장부에 이름 있어요?' }, { flag: 'c3_child_talk' }];
  S.c3_q_oldman = [
    { who: '늙은 노동자', say: '하겐은 위층 제어대에 있소. 용광로 압력을 혼자 쥐고 있지.' },
    { who: '늙은 노동자', say: '...난 아무 말도 안 했소.' },
  ];
  S.c3_q_foreman = st => st.flags.c3_foreman_met
    ? [{ who: FOREMAN, say: '보수재는 매일 만들었습니다. 매일요. 어디로 실려 가는지는 장부에만 있습니다.' }]
    : [{ who: FOREMAN, say: '...저희는 아무것도 못 봤습니다.' }, { flag: 'c3_foreman_met' }];

  // ---------------------------------------------------------------- 권양 제어대 · 하겐
  S.c3_h_worker = [{ who: '노동자', say: '...올라오시면 안 됩니다. 압력 떨어지면 저희가 혼나요.' }];
  S.c3_h_oldman = [{ who: '늙은 노동자', say: '눈 마주치지 마시오. 장부에 적히오.' }];
  S.c3_hagen_intro = [
    { letterbox: true, hud: false },
    { cam: 'hagen', k: 0.05 },
    { wait: 500 },
    { sfx: 'page_turn' },
    { who: '하겐', say: '...없군. 장부에 없는 이름이야.' },
    { who: '하겐', say: '거기, 손 멈추지 마. 압력 떨어지면 너희 이름부터 지운다.' },
    { anim: 'c3_hw1', name: 'cower' }, { anim: 'c3_hw2', name: 'cower' },
    { cam: null },
    { who: '에른', say: '성벽 보수재가 한 달째 안 내려왔어. 어디로 갔지?' },
    { who: '하겐', say: '필요한 데로. 무너질 성벽보다 쓸모 있는 데로.' },
    { who: '하겐', say: '여긴 장부가 법이다. 적히면 일하고, 지워지면 끝이지.' },
    { who: '하겐', say: '네 이름은 어디에 적어 줄까, 기사.' },
    { letterbox: false, hud: true },
    { do: w => BC.C3.startHagen(w) },
  ];
  S.c3_hagen_retry = [
    { who: '하겐', say: '또 왔나. 장부에선 벌써 지웠는데.' },
    { do: w => BC.C3.startHagen(w) },
  ];

  // after Hagen: the keep three days on (also the fallback scene when c3_freed is entered otherwise)
  const freedArrive = () => [
    { letterbox: true, hud: false, flag: 'c3_freed_seen' },
    { walk: 'player', to: X(13), speed: 1.0 },
    { walk: 'c3_foreman', to: X(16), speed: 0.9 },
    { face: 'c3_foreman', dir: 'player' },
    { face: 'player', dir: 'c3_foreman' },
    { anim: 'c3_foreman', name: 'talk' },
    { who: FOREMAN, say: '...이제야 눈을 보고 말씀드립니다. 고맙습니다, 기사님.' },
    { who: FOREMAN, say: '이건 하겐 금고에서 나왔습니다. 장부엔 「빛나는 쇳조각」이라고만 적혀 있었지요.' },
    { do: w => { const pr = w.game.prog; pr.shards = (pr.shards || 0) + 1; w.event('pickup', { item: 'shard', amount: 1, x: w.player.b.x, y: w.player.b.y - 30, name: '성검 조각' }); } },
    { sfx: { id: 'pickup_item', vol: 0.8 } },
    { who: N, say: '성검 조각이다. 검에 대자 희미하게 울린다.' },
    { who: FOREMAN, say: '공방 불은 저희가 다시 지핍니다. 검 손볼 일 있으면 들르십시오.' },
    { anim: 'c3_foreman', name: 'idle' },
    { walk: 'c3_quarter2', to: X(20), speed: 1.3 },
    { face: 'c3_quarter2', dir: 'player' },
    { face: 'player', dir: 'c3_quarter2' },
    { anim: 'c3_quarter2', name: 'talk' },
    { who: '보급관', say: '보수재는 첫 수레로 회색문에 보내겠소. 하겐도 같은 수레로 왕도에 넘기고.' },
    { who: '보급관', say: '그런데 북쪽 수도원 길목이 무너졌소. 하겐 놈들이 일부러 막아 놨더군.' },
    { who: '에른', say: '그 길은 제가 열게요.' },
    { anim: 'c3_quarter2', name: 'idle' },
    { do: w => { const g = w.game; g.respawn = { room: 'c3_freed', x: X(6), y: 20 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    { letterbox: false, hud: true },
  ];
  S.c3_freed_arrive = () => freedArrive();

  S.c3_hagen_down = (st, ctx) => {
    const w = BC.game && BC.game.world, p = w && w.player;
    const led = w && w.findTag('hagen_ledger');
    const steps = [
      { letterbox: true, hud: false },
      { music: null, fade: 2.5 },
      { wait: 1200 },
      { cam: 'hagen', k: 0.05 },
      { who: N, say: '깨진 면갑 틈으로 눈 하나가 드러난다. 떨고 있다.' },
      { who: '하겐', say: '...오지 마.' },
      { who: '하겐', say: '장부... 장부만 있으면 다들 다시 줄을 서. 다시...' },
      { cam: null },
    ];
    let px = p ? p.b.x : X(28);
    if (led && p) {
      const side = led.b.x >= p.b.x ? -1 : 1;
      px = BC.clamp(led.b.x + side * 14, X(10), X(46));
      steps.push(
        { walk: 'player', to: px, speed: 1.2 },
        { face: 'player', dir: 'hagen_ledger' },
        { anim: 'player', name: 'reach' },
        { wait: 500 },
        { remove: 'hagen_ledger', sfx: 'page_turn' },
        { anim: 'player', name: 'idle' },
        { who: N, say: '그을린 장부. 이름마다 빚이 적혀 있다. 맨 아래 한 줄은 비어 있다.' },
      );
    }
    // the workers come up from the stair: the foreman first
    const fx = Math.max(X(3), px - 34), ft = Math.max(1, Math.floor(fx / T) - 15);   // just off screen, toward the stair
    steps.push(
      { spawn: { t: 'npc', sheet: 'npc_baker', tag: 'c3_foreman_h', name: FOREMAN, x: ft, y: 14, face: 1, lookAt: false } },
      { walk: 'c3_hw1', to: Math.max(X(2), fx - 26), speed: 1.2, nowait: true },
      { walk: 'c3_hw2', to: Math.max(X(1), fx - 48), speed: 1.1, nowait: true },
      { walk: 'c3_foreman_h', to: fx, speed: 1.4 },
      { face: 'player', dir: 'c3_foreman_h' },
      { face: 'c3_foreman_h', dir: 'player' },
      { anim: 'c3_hw1', name: 'idle' }, { anim: 'c3_hw2', name: 'idle' },
      { anim: 'c3_foreman_h', name: 'talk' },
      { who: FOREMAN, say: '...끝났습니까.' },
    );
    if (led) steps.push(
      { anim: 'player', name: 'reach' },
      { who: '에른', say: '이건 너희가 정해.' },
      { anim: 'player', name: 'idle' },
      { anim: 'c3_foreman_h', name: 'idle' },
      { who: N, say: '작업반장은 장부를 받아 들고 한참을 내려다본다.' },
      { anim: 'c3_foreman_h', name: 'talk' },
      { who: FOREMAN, say: '용광로에 넣겠습니다. 다 같이 보는 데서.' },
    );
    steps.push(
      { anim: 'c3_foreman_h', name: 'idle' },
      { who: N, say: '하겐은 끝내 고개를 들지 못했다.' },
      { sfx: { id: 'sword_resonance', vol: 0.8 }, shake: [1.5, 10] },
      { do: w => { const pr = w.game.prog; pr.fragments = (pr.fragments || 0) + 1; w.event('pickup', { item: 'fragment', amount: 1, x: w.player.b.x, y: w.player.b.y - 30, name: '전승 파편' }); w.event('skill_fx', { kind: 'stance', x: w.player.b.x, y: w.player.b.y }); } },
      { who: N, say: '검이 낮게 운다. 손끝에 또 하나의 자세가 걸린다.' },
      { menu: w => C2().learnMenu(w, null, false) },
      { do: w => { const g = w.game; g.respawn = { room: 'c3_freed', x: X(6), y: 20 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    );
    if (BC.ROOMS.c3_freed) steps.push(...C2().travel('c3_freed', { door: '1' }, [['사흘 뒤 — 홍로성', 2600]]), ...freedArrive());
    else steps.push({ letterbox: false, hud: true });
    return steps;
  };

  // ---------------------------------------------------------------- 수복된 공방
  S.c3_foreman = st => [
    { face: 'c3_foreman', dir: 'player' },
    { anim: 'c3_foreman', name: 'talk' },
    { who: FOREMAN, say: st.flags.c3_forge_seen ? '불 좋습니다. 무엇을 손볼까요?' : '공방이 다시 돕니다. 검을 맡기시겠습니까?' },
    { flag: 'c3_forge_seen' },
    { menu: w => C3.forgeMenu(w) },
  ];
  S.c3_f_worker = [
    { who: '노동자', say: '그때 못 한 말, 지금 합니다. 고맙습니다.' },
    { who: '노동자', say: '석 달 치 품삯을 한꺼번에 받았어요. 애 약부터 샀습니다.' },
  ];
  S.c3_f_woman = [{ who: '노동자', say: '불이 다시 붙었어요. 이번엔 우리 불이에요.' }];
  S.c3_f_child = [{ who: '아이', say: '엄마가 이제 기사님 쳐다봐도 된대요!' }];
  S.c3_f_oldman = [{ who: '늙은 노동자', say: '장부가 타는 걸 다들 끝까지 지켜봤소. 한 줄도 안 남기고.' }];
  S.c3_f_quarter = st => [{ who: '보급관', say: st.flags.c3_rubble_broken ? '길이 열렸으니 수레도 곧 따라가겠소. 몸조심하시오.' : '북쪽 길목이오. 저 돌무더기, 성검으로 크게 한 번 내리치면 될지도 모르겠소.' }];

  // the road's end: leave now or stay (the keep is a base; nothing holds the knight here)
  S.c3_leave = st => {
    if (st.flags.c3_done) return !BC.ROOMS.c4_cliff ? [] : S.c4_travel ? S.c4_travel(st) : C2().travel('c4_cliff', { door: '1' }).concat([{ letterbox: false, hud: true }]);
    return [
      { menu: { title: '떠날까?', cancel: 1, items: [
        { label: '떠난다', desc: '홍로성을 떠나 북쪽 수도원 길로 간다.', on: () => 'c3_end' },
        { label: '아직이다', desc: '공방에 들르거나 놓친 곳을 둘러볼 수 있다.', on: () => null },
      ] } },
    ];
  };
  S.c3_end = st => {
    const steps = [
      { letterbox: true, hud: false },
      { walk: 'player', to: X(97), speed: 1.0 },
      { music: null, fade: 2.5 },
      { fade: 'out', t: 1400 },
      { cap: '3장 · 홍로성 공방 — 끝', capT: 3200 },
      { flag: 'c3_done', do: w => { const g = w.game; g.chapter = 4; g.respawn = { room: 'c3_freed', x: X(6), y: 20 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    ];
    if (BC.ROOMS.c4_cliff) steps.push({ flag: 'c4_title' }, ...C2().travel('c4_cliff', { door: '1' }, [['4장 · 도종 수도원과 첫 경계', 3200]]).slice(1), { letterbox: false, hud: true });
    else steps.push(
      { cap: '4장 — 준비 중', capT: 3600 },
      { do: (w, ui) => { if (w.game.saveNow) w.game.saveNow(); if (ui && ui.toTitle) ui.toTitle(); } },
    );
    return steps;
  };
})(typeof window !== 'undefined' ? window : globalThis);
