/* Cycle 2 · 1장 "회색문, 30년 뒤" scenes (BC.STORY, hero Sein). Rooms: js/data/rooms/s1.js. Step vocabulary: js/data/story_c1.js header.
   Canon: the palisade became a stone wall, the cart road has a customs post and a memorial stone (names only, no commentary),
   taxes are heavy, refugees are kept out; the new commander seized even the rescue ropes as military supplies. Sein gets the
   ropes back to the people who need them and does not make speeches. Nobody here says who stood at this gate thirty years ago.
   Chapter end: flag s1_done -> s2_court '1' ('2장 · 성검 수여'). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';
  const C1 = () => BC.C1;

  // ================================================================ 수레길
  S.s1_arrive = [
    { letterbox: true, hud: false },
    { cap: '1장 · 회색문, 30년 뒤', capT: 2800 },
    { walk: 'player', to: X(12), speed: 1.0, face: 1 },
    { who: '세인', say: '회색문. 방책이라고 들었는데.' },
    { who: N, say: '길 끝에 회색 석벽이 솟아 있다. 문 앞에서 사람들의 줄이 멈춘다.' },
    { who: '세인', say: '지휘하는 자가 바뀌었다고 하셨지.' },
    { letterbox: false, hud: true },
    { do: w => BC.CY2.checkpoint(w, 's1_road', 6, 1) },
  ];
  S.s1_ref_road_a = [
    { who: '피난민', say: '사흘째 서 있어요. 통행세가 한 사람에 은화 두 닢이라 합니다.' },
    { who: '피난민', say: '우리한테 은화가 어디 있겠소.' },
  ];
  S.s1_ref_road_b = [
    { who: '피난민', say: '돌아가라고만 해요. 돌아갈 데가 없는데.' },
    { who: '피난민', say: '개를 조심해요. 문 앞에 풀어 놨어요.' },
  ];

  // ================================================================ 세관
  S.s1_customs = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(12), speed: 1.0, face: 1 },
    { who: N, say: '나무 차양 아래 세관 책상. 줄 선 사람들이 문 앞에서 되돌려지고 있다.' },
    { who: '세관 서기', say: '다음. 신고할 짐은? ...없다고? 그럼 통행세만 내시오.' },
    { who: '피난민', say: '짐이 없으니까 피난 온 거 아닙니까.' },
    { who: '세관 서기', say: '규정이오. 돌아가시오.' },
    { letterbox: false, hud: true },
  ];
  S.s1_toll_ref_a = [
    { who: '피난민', say: '우리 수레는 비탈 아래 박혀 있어요. 끌어올릴 밧줄이 있었는데...' },
    { who: '피난민', say: '밧줄까지 군수품이라며 가져갔습니다.' },
  ];
  S.s1_toll_ref_b = [{ who: '피난민', say: '세관을 통과한 사람은 아직 못 봤어요. 위에서 도장만 찍어 줍니다.' }];
  S.s1_toll_child = [{ who: '아이', say: '저 아저씨들은 왜 칼을 들고 계산을 해요?' }];
  S.s1_clerk = [
    { who: '세관 서기', say: '탄약 감시실은 봉쇄 중이오. 감독관님 허가 없이는 못 들어갑니다.' },
    { who: '세관 서기', say: '후보 나리라면... 그래도 못 들어갑니다. 규정이오.' },
  ];
  S.s1_taxboard = [
    { who: N, say: '세율표. 통행세, 짐 신고세, 방책 유지세, 수레바퀴세.' },
    { who: N, say: '맨 아래 줄: 「구조용 밧줄 및 철물은 군수품으로 압류한다.」' },
  ];
  S.s1_booth = [
    { who: N, say: '세관 책상. 압류 표찰이 달린 밧줄 다발 목록이 펼쳐져 있다. 보관처는 탄약 감시실.' },
  ];

  // ================================================================ 추모비
  S.s1_mem_enter = [
    { letterbox: true },
    { who: N, say: '수레길 옆, 허리 높이의 검은 비석. 앞에 마른 꽃과 작은 매듭 끈이 놓여 있다.' },
    { letterbox: false },
  ];
  S.s1_memorial = [
    { who: N, say: '「회색문에서 쓰러진 이들」' },
    { who: N, say: '「하르 · 미나 · 도윈 · 베라 · 오트 · 세르 · 페이 · 칼로」' },
    { who: N, say: '「이솔 · 단 · 룬 · 마티 · 오리 · 브란 · 소피 · 케일」' },
    { who: N, say: '「이름 없는 수비병 마흔한 명」' },
    { who: '세인', say: '...' },
  ];
  S.s1_mem_elder = [
    { who: '노인', say: '저 비석은 삼십 년 전에 세웠소. 줄 끈은 문을 건넌 사람들이 하나씩 묶고 간 거요.' },
    { who: '노인', say: '요즘은 문을 건너는 사람이 없어서 끈이 늘지 않소.' },
    { who: '노인', say: '밧줄만 있으면 비탈 아래 수레를 끌어올릴 텐데. 감독관이 다 거둬 갔지.' },
  ];
  S.s1_mem_child = [{ who: '아이', say: '끈을 묶으면 문이 열린대요. ...아직 안 열렸어요.' }];

  // ================================================================ 탄약 감시실
  S.s1_wall_intro = [
    { letterbox: true, hud: false, flag: 's1_wall_intro' },
    { walk: 'player', to: X(14), speed: 1.0, face: 1 },
    { who: N, say: '봉쇄된 탄약 감시실. 선반마다 압류 표찰이 달린 밧줄 다발이 쌓여 있다.' },
    { who: N, say: '양쪽 끝에 쇠 장전기 두 대. 한가운데, 앞치마를 두른 거구가 장전봉을 세우고 서 있다.' },
    { anim: 'loader', name: 'intro', wait: 600 },
    { who: '감독관', say: '허가 없는 출입. 압류 대상으로 등록한다.' },
    { who: '세인', say: '밧줄을 가지러 왔습니다.' },
    { who: '감독관', say: '그것은 군수품이다. 규정이다.' },
    { who: '세인', say: '비탈 아래에 수레가 있습니다.' },
    { who: '감독관', say: '규정이다.' },
    { music: 'boss_knight', fade: 0.4 },
    { letterbox: false, hud: true },
    { do: w => BC.S1.startLoader(w) },
  ];
  S.s1_commander_down = () => [
    { letterbox: true, hud: false },
    { wait: 500 },
    { who: '감독관', say: '...탄통이 비었다. 표찰을 잠그지 못했어.' },
    { who: '세인', say: '밧줄은 가져가겠습니다.' },
    { wait: 500 },
    { do: w => { const r = w.findTag('loader'); if (r) r.hold = 'death'; } },
    { do: w => C1().toast('압류 밧줄을 챙겼다', 0xe6c065) },
    { flag: 's1_ropes' },
    { spawn: { t: 'npc', sheet: 'npc_refugee', tag: 'ra', name: '피난민', x: 3, y: 13, face: 1 } },
    { spawn: { t: 'npc', sheet: 'npc_woman', tag: 'rb', name: '피난민', x: 2, y: 13, face: 1 } },
    { spawn: { t: 'npc', sheet: 'npc_oldman', tag: 'rc', name: '노인', x: 1, y: 13, face: 1 } },
    { walk: 'ra', to: X(10), speed: 1.5, nowait: true },
    { walk: 'rb', to: X(8), speed: 1.5, nowait: true },
    { walk: 'rc', to: X(6), speed: 1.5 },
    { walk: 'player', to: X(12), speed: 1.2, face: -1 },
    { who: '노인', say: '표찰이 부서지는 소리가 문밖까지 들렸소.' },
    { who: '세인', say: '이쪽입니다. 비탈 아래 수레 몫입니다.' },
    { who: '피난민', say: '...이게 다요? 전부 그대로 있었네.' },
    { who: '세인', say: '매듭은 위쪽 말뚝에 두 번 감으십시오.' },
    { who: '노인', say: '고맙소. 문 앞 비석에 끈을 하나 더 묶어 두겠소.' },
    { wait: 700 },
    { do: w => BC.CY2.checkpoint(w, 's1_wall', 3, 1) },
  ].concat(BC.CY2.endChapter({
    title: '1장 · 회색문, 30년 뒤', flag: 's1_done', chapter: 2, respawn: ['s1_wall', 3, 1],
    next: ['s2_court', '1'], nextLabel: '2장 · 성검 수여',
  }));
})(typeof window !== 'undefined' ? window : globalThis);
