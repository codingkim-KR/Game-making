/* Cycle 2 · 4장 "네브의 도시" scenes (BC.STORY, hero Sein). Rooms: js/data/rooms/s4.js. Step vocabulary: js/data/story_c1.js header.
   Canon: thirty years after the cage, the boundary market is a city run by Neb (40). His "shelter" writes the people who cannot pay into a
   ledger and keeps them; he has hung up the protection certificate with Erne's name and dresses the place as a shelter the hero approved.
   Sein never rescued him and never says she did; Neb does not claim to know her and does not know the truth about Erne. No speeches: the
   certificate, the ledger and the two debtors on the posts speak. In a crisis he stands behind the people he manages (the fight's hostage
   device, js/sim/boss_neb.js).
   Chapter end: flag s4_done, chapter 5 -> s5_convoy '1' ('5장 · 기록과 폐수도원'; the card + title while that room does not exist).
   Helpers: BC.S4S.tip(w, key) (a one-line tip, once per save). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';
  const toast = (t, c) => BC.C1 && BC.C1.toast && BC.C1.toast(t, c || 0xe6c065);

  const TIPS = {
    hound: '시장 들개는 제 냄새 길로만 돌진한다 — 좌판 위로 비켜서라',
    tagblade: '장부 칼잡이는 두 번 다 빗나가면 장부를 펼친다 — 그때가 틈이다',
    netter: '투망 고리가 멈추면 곧 던진다 — 굴러서 빠져나가라',
    sealbow: '쇠뇌수는 같은 높이만 겨눈다 — 쏘고 나면 장전하느라 빈다',
  };
  BC.S4S = Object.assign(BC.S4S || {}, {
    tip(w, key) {
      const f = w.game.flags, k = 's4_tip_' + key;
      if (f[k] || !TIPS[key]) return;
      f[k] = true;
      toast(TIPS[key]);
    },
  });

  // ================================================================ 관문
  S.s4_arrive = [
    { letterbox: true, hud: false },
    { cap: '4장 · 네브의 도시', capT: 2800 },
    { walk: 'player', to: X(12), speed: 1.0, face: 1 },
    { who: N, say: '경계의 시장 도시. 석벽 대신 짐 상자와 차양을 쌓은 관문이 길을 막고 있다.' },
    { who: N, say: '문 위에 현수막이 걸려 있다. 줄 선 사람들은 그 아래에서 이름을 적는다.' },
    { who: '세인', say: '호송로가 이 도시를 지나간다고 했는데.' },
    { letterbox: false, hud: true },
    { do: w => BC.CY2.checkpoint(w, 's4_gate', 6, 1) },
  ];
  S.s4_gatesign = [
    { who: N, say: '「용사가 인정한 쉼터 — 보호 확인서가 있는 이는 누구나」' },
    { who: N, say: '아래 작은 글씨: 「이름, 나이, 가진 빚을 접수대에 적을 것」' },
  ];
  S.s4_gate_ref_a = [
    { who: '줄 선 사람', say: '쉼터에 들어가면 밥은 준다고 해요. 이름부터 적어야 하고요.' },
    { who: '줄 선 사람', say: '들어간 사람이 도로 나오는 건 못 봤지만.' },
  ];
  S.s4_gate_ref_b = [{ who: '줄 선 사람', say: '갈 데가 없어서요. 여기가 아니면 길바닥이니까.' }];
  S.s4_clerk = [
    { who: '접수 서기', say: '이름과 빚을 적으시오. 방값, 밥값, 보호료는 나중에 합산하오.' },
    { who: '접수 서기', say: '용사 후보님이라도 장부는 같습니다. 규정이오.' },
  ];

  // ================================================================ 짐표 거리
  S.s4_market_in = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(12), speed: 1.0, face: 1 },
    { who: N, say: '좌판 사이로 짐표 단 사람들이 오간다. 값을 치르지 못한 사람들의 이름표다.' },
    { who: N, say: '옛 밀매길의 자리에 새 지붕이 올라갔다. 짐 상자마다 쉼터의 도장이 찍혀 있다.' },
    { letterbox: false, hud: true },
  ];
  S.s4_fees = [
    { who: N, say: '「보호료 · 숙박료 · 식사료 · 장부 열람료」' },
    { who: N, say: '맨 아래 줄: 「갚지 못한 몫은 쉼터가 대신 지켜 둔다.」' },
  ];
  S.s4_prot_a = [
    { who: '보호받는 사람', say: '쉼터가 지켜 주고 있어요. 빚이 다 갚아지면 나갈 수 있대요.' },
    { who: '보호받는 사람', say: '삼 년째 금액이 똑같지만요.' },
  ];
  S.s4_prot_b = [
    { who: '보호받는 사람', say: '용사님이 허락하신 곳이라 안심하라더군. 그 용사 얼굴은 본 적 없소.' },
  ];
  S.s4_prot_child = [{ who: '아이', say: '쉼터 아저씨는 우리 이름을 다 알아요. 장부에 쓰여 있어서요.' }];
  S.s4_poster = [
    { who: N, say: '벽보. 낡은 종이를 크게 베낀 사본이고 모퉁이마다 쉼터의 도장이 찍혀 있다.' },
    { who: N, say: '「보호 확인서 — 네브, 열 살. 구출: 기사 에른.」' },
    { who: N, say: '그 아래 큰 글씨: 「용사가 인정한 쉼터」.' },
    { who: '세인', say: '...' },
  ];

  // ================================================================ 장부실
  S.s4_ledger_in = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(12), speed: 1.0, face: 1 },
    { who: N, say: '장부실. 선반마다 두꺼운 장부가 꽂혀 있고, 벽에는 이름과 금액이 빼곡하다.' },
    { letterbox: false, hud: true },
  ];
  S.s4_salelist = [
    { who: N, say: '「넘김 명부 — 이름 · 나이 · 값」' },
    { who: N, say: '값 옆에 날짜가 있다. 날짜가 지난 줄에는 선이 그어져 있다.' },
    { who: '세인', say: '...' },
  ];
  S.s4_debtboard = [
    { who: N, say: '「쉼터 이용자 채무 현황」 이자 칸이 달마다 한 줄씩 늘어 있다.' },
    { who: N, say: '합계 옆에 인장 하나. 「네브」.' },
  ];
  S.s4_led_ref = [
    { who: '장부에 오른 사람', say: '이름이 지워지면 나갈 수 있대요. 지워진 사람은 아직 못 봤고요.' },
  ];
  S.s4_nook = [
    { who: N, say: '빈 금고. 안쪽 판에 연필 자국이 남아 있다.' },
    { who: N, say: '「첫 해 — 값을 치르고 나간 사람 셋.」' },
  ];
  S.s4_ledger_take = st => st.flags.s4_ledger_taken ? [
    { who: N, say: '빈 장부대가 남아 있다.' },
  ] : [
    { who: N, say: '작업대 위에 펼쳐진 장부. 쉼터에 든 모든 이름과 금액이 한 권에 있다.' },
    { who: '세인', say: '이건 가져가겠습니다.' },
    { flag: 's4_ledger_taken' },
    { do: () => toast('쉼터 장부를 챙겼다') },
  ];

  // ================================================================ 쉼터 마당
  S.s4_certificate = [
    { who: N, say: '쉼터 마당 입구의 벽. 유리 없는 액자에 낡은 종이가 걸려 있다. 접힌 자국마다 손때가 까맣다.' },
    { who: N, say: '「보호 확인서 — 네브, 열 살. 구출: 기사 에른.」' },
    { who: N, say: '액자 아래 새 글씨: 「이 쉼터는 용사의 승인을 받았다.」' },
    { who: '세인', say: '...' },
  ];
  S.s4_neb_intro = st => [
    { letterbox: true, hud: false, flag: 's4_neb_intro' },
    { walk: 'player', to: X(14), speed: 1.0, face: 1 },
    { who: N, say: '쉼터 마당. 양 끝의 말뚝마다 사슬에 묶인 사람이 앉아 있다.' },
    { who: N, say: '한가운데에 단정한 검은 외투의 사내. 허리에 장부를 걸었고, 손목에는 바랜 짐표가 매여 있다.' },
    { anim: 'neb', name: 'intro', wait: 1000 },
    { who: '네브', say: '새로 온 용사 후보라고 들었소. 그분과는 얼굴이 다르군.' },
    ...(st.flags.s4_ledger_taken ? [
      { who: '네브', say: '장부실이 비었던데. 가져간 게 당신이오?' },
      { who: '세인', say: '이 장부는 돌려드릴 수 없습니다.' },
    ] : [
      { who: '세인', say: '장부를 가져가겠습니다. 말뚝의 사람들도 풀어 주십시오.' },
      { who: '네브', say: '장부는 쉼터의 것이오. 저 사람들은 빚이 있고.' },
    ]),
    { who: '네브', say: '쓸 만한 침입자 같군. 그 값은 치르게 하겠소.' },
    { music: 'boss_warden', fade: 0.4 },
    { letterbox: false, hud: true },
    { do: w => BC.S4.startNeb(w) },
  ];
  S.s4_neb_down = st => [
    { letterbox: true, hud: false },
    { wait: 500 },
    { who: '네브', say: '증서는 벽에 걸어 두면 장사가 됐소.' },
    { who: '네브', say: '구해 준 기사는 다시 오지 않았고.' },
    { who: '세인', say: '...' },
    { do: w => { const n = w.findTag('neb'); if (n) n.hold = 'death'; } },
    { wait: 400 },
    ...(st.flags.s4_ledger_taken ? [] : [
      { who: N, say: '쓰러진 네브의 허리에서 장부를 푼다.' },
      { flag: 's4_ledger_taken' },
      { do: () => toast('쉼터 장부를 챙겼다') },
    ]),
    { do: w => { for (const t of ['postL', 'postR']) { const p = w.findTag(t); if (p && p.cutFree) p.cutFree(); } } },
    { sfx: { id: 'chain_rattle', vol: 0.7 } },
    { walk: 'debtorL', to: X(20), speed: 1.2, nowait: true },
    { walk: 'debtorR', to: X(32), speed: 1.2, nowait: true },
    { walk: 'player', to: X(26), speed: 1.2, face: 1 },
    { wait: 700 },
    { who: '묶여 있던 여인', say: '무서울 때마다 저희를 앞에 세웠어요. 이름이 장부에 있으니까.' },
    { who: '묶여 있던 노인', say: '다치지 않은 건 당신이 저를 베지 않았기 때문이오.' },
    { who: '세인', say: '장부는 여기 있습니다. 찢어도 됩니다.' },
    { who: '묶여 있던 여인', say: '...정말 지워지나요?' },
    { who: '세인', say: '쉼터 사람들의 몫도 모두 이 한 권에 있습니다.' },
    { flag: 's4_ledger_returned' },
    { do: () => toast('장부를 돌려주었다') },
    { wait: 800 },
    { do: w => BC.CY2.checkpoint(w, 's4_shelter', 3, 1) },
  ].concat(BC.CY2.endChapter({
    title: '4장 · 네브의 도시', flag: 's4_done', chapter: 5, respawn: ['s4_shelter', 3, 1],
    next: ['s5_convoy', '1'], nextLabel: '5장 · 기록과 폐수도원',
  }));
})(typeof window !== 'undefined' ? window : globalThis);
