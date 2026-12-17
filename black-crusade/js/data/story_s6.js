/* Cycle 2 · 6장 "무너진 홍로성과 회색문" scenes (BC.STORY, hero Sein). Rooms: js/data/rooms/s6.js. Step vocabulary: js/data/story_c1.js header.
   Canon: past the monastery, the way down to the basin runs through the ruins of the places Erne freed: the Red Furnace Keep (its pressure
   doors and cooling works turned into garrison defences) and the grey gate (the refugee cart road now a fighting lane). The army here is not
   Garrick's: it is Erne-era garrison soldiers and workers left behind by the reversal, and its commander kept the army tags and the habit of
   command. Garrick and Raul never return. No speeches: tags, a cart, a valve Erne once turned. The captain (js/sim/boss_captain.js) is not
   Morg; he lets go of the evacuation handle only when he falls.
   Chapter end: flag s6_done, chapter 7 -> s7_city '1' ('7장 · 에른의 영역'; the card + title while that room does not exist). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';
  const toast = (t, c) => BC.C1 && BC.C1.toast && BC.C1.toast(t, c || 0xe6c065);

  const TIPS = {
    shield: '대장의 방패는 정면만 막는다 — 문 쪽으로 끌어낸 뒤 돌아 들어가면 그가 무릎으로 돌아서는 동안 옆구리가 열린다',
    slam: '방패를 내리찍은 뒤 그는 검사 자세로 멈춘다 — 그때가 반격이다',
  };
  BC.S6S = Object.assign(BC.S6S || {}, {
    tip(w, key) {
      const f = w.game.flags, k = 's6_tip_' + key;
      if (f[k] || !TIPS[key]) return;
      f[k] = true;
      toast(TIPS[key]);
    },
  });

  // ================================================================ 홍로성 터
  S.s6_arrive = [
    { letterbox: true, hud: false },
    { cap: '6장 · 무너진 홍로성과 회색문', capT: 2800 },
    { walk: 'player', to: X(12), speed: 1.0, face: 1 },
    { who: N, say: '수도원 아래로 내려서자 재가 쌓인 성터가 나온다. 홍로성이었던 곳이다.' },
    { who: N, say: '식은 가마 사이로 압력문이 반쯤 열린 채 굳어 있다. 문마다 누가 새로 달아 둔 쇠사슬이 걸려 있다.' },
    { who: '세인', say: '분지로 내려가는 길은 이 성터와 회색문을 지난다고 했다.' },
    { letterbox: false, hud: true },
    { do: w => BC.CY2.checkpoint(w, 's6_forge', 6, 1) },
  ];
  S.s6_forge_sign = [
    { who: N, say: '가마 앞 판자. 손으로 쓴 글씨가 바래 있다.' },
    { who: N, say: '「냉각 밸브 — 돌린 사람 이름을 적을 것.」 맨 아래 칸 서명은 이미 닳아 읽을 수 없다.' },
  ];
  S.s6_valve = [
    { who: N, say: '구리 밸브 바퀴. 손이 닿는 자리마다 윤이 나 있다. 오래전 누군가 같은 방향으로 이 밸브를 돌렸다.' },
    { who: N, say: '압력문이 낮게 울며 위로 올라간다.' },
  ];
  S.s6_gate_shut = [
    { who: N, say: '압력문이 내려앉아 있다. 가까이의 구리 밸브로 압력을 돌려야 열린다. 위의 정비 고리로 돌아 넘어갈 수도 있다.' },
  ];
  S.s6_tagwall = [
    { who: N, say: '식은 가마 옆 못판에 병사 인식표가 줄지어 걸려 있다. 어느 것에나 에른 때의 주둔 부대 번호가 찍혀 있다.' },
    { who: N, say: '떼어 가는 사람은 없었다. 인식표 아래 먼지는 쓸린 자국이 없다.' },
  ];
  S.s6_forge_nook = [
    { who: N, say: '정비 고리 끝의 좁은 턱. 도시락 깡통 하나, 뚜껑 안쪽에 연필 글씨가 있다.' },
    { who: N, say: '「불 끄는 날 — 다들 살아서 나갔다. 오늘 밥은 내가 산다.」' },
    { who: '세인', say: '...' },
  ];

  // ================================================================ 피난 수레길
  S.s6_lines_in = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(12), speed: 1.0, face: 1 },
    { who: N, say: '회색문 앞 수레길. 뒤집힌 수레와 쌓은 방책이 길을 층층이 막고 있다.' },
    { who: N, say: '수레마다 같은 줄이 지나간 바퀴 자국. 사람들은 이 길로 문을 향해 걸어 나갔다.' },
    { letterbox: false, hud: true },
  ];
  S.s6_cart = [
    { who: N, say: '뒤집힌 짐수레. 짐칸 바닥에 어린 손이 새긴 줄이 있다.' },
    { who: N, say: '구출된 날부터 센 눈금이다. 열을 넘기고는 끊겨 있다.' },
    { who: '세인', say: '이 수레를 탔던 아이는 어디까지 갔을까.' },
  ];
  S.s6_lines_sign = [
    { who: N, say: '방책에 걸린 천. 「피난민 통행 — 규정 순서대로 한 줄. 문턱에서 이름 확인」' },
    { who: N, say: '그 위에 덧쓴 글씨: 「문턱 지킴. 교대 없음.」' },
  ];

  // ================================================================ 마지막 피난문
  S.s6_gate_in = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(12), speed: 1.0, face: 1 },
    { who: N, say: '마지막 피난문. 양쪽 문기둥에서 쇠사슬이 문 한가운데의 손잡이 받침대로 이어진다.' },
    { who: N, say: '문 앞에 선 거구의 사내. 방패는 부러진 문턱 들보다. 한 손은 문 손잡이에 묶여 있다.' },
    { letterbox: false, hud: true },
  ];
  S.s6_captain_intro = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(14), speed: 1.0, face: 1 },
    { who: N, say: '그의 가슴 끈에 인식표가 걸려 있다. 에른 때 관문 수비대의 번호다. 모르그가 아니다. 그 뒤에 온 사람이다.' },
    { anim: 'captain', name: 'intro', wait: 1000 },
    { who: '수비대장', say: '문턱, 확인한다. 이름과 소속.' },
    { who: '세인', say: '세인입니다. 분지로 내려가야 합니다.' },
    { who: '수비대장', say: '통행 규정 위반. 문은 닫는다. 교대 올 때까지.' },
    { music: 'boss_warden', fade: 0.4 },
    { letterbox: false, hud: true },
    { do: w => BC.S6.startCaptain(w) },
  ];
  S.s6_captain_down = st => [
    { letterbox: true, hud: false },
    { wait: 500 },
    { who: '수비대장', say: '교대...' },
    { who: '수비대장', say: '문은... 아직 안 닫았다.' },
    { do: w => { const c = w.findTag('captain'); if (c) c.hold = 'death'; } },
    { wait: 500 },
    { who: N, say: '쓰러지고서야 쇠손잡이에서 손이 풀린다. 쇠사슬이 바닥에 길게 눕는다.' },
    { who: N, say: '문 곁 궤짝에 부대 명부와 보급 상자가 그대로 있다. 이름 옆에 해 이름이 적혀 있다. 에른이 문을 연 날이다.' },
    { who: '세인', say: '명부는 가져가겠습니다. 보급은 남은 사람들 몫으로 두고.' },
    { flag: 's6_records_taken' },
    { do: () => toast('부대 명부와 보급 상자를 확보했다') },
    { wait: 600 },
    { who: N, say: '피난문이 한 뼘 열린다. 문틈으로 아래 분지의 불빛이 비친다. 무너진 새벽의 도시가 있는 쪽이다.' },
    { do: w => BC.CY2.checkpoint(w, 's6_gate', 3, 1) },
  ].concat(BC.CY2.endChapter({
    title: '6장 · 무너진 홍로성과 회색문', flag: 's6_done', chapter: 7, respawn: ['s6_gate', 3, 1],
    next: ['s7_city', '1'], nextLabel: '7장 · 에른의 영역',
  }));
})(typeof window !== 'undefined' ? window : globalThis);
