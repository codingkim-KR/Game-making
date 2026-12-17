/* Cycle 2 · 서막 scenes (BC.STORY, hero Sein). Rooms: js/data/rooms/s0.js. Step vocabulary: js/data/story_c1.js header.
   Canon: Sein is a stranger to Erne (nobody ties them together, nobody says "replacement"); the record on the statue
   reads 「성전에서 승리하고 귀환하였으나 성흔 후유증으로 서거」; Rowen (59) gives his advice after the spar; the king has
   Elian's face and never apologises (he stops mid-sentence and goes on). Chapter end → s1_road (or the card + title). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';
  const C1 = () => BC.C1;

  const S0 = BC.S0 = {
    // Rowen steps into the ring as the sparring boss (old Rowen, level-1 tuning: enemies rowen_spar_old)
    startSpar(w) {
      const n = w.findTag('rowen');
      const x = n ? n.b.x : X(34), y = n ? n.b.y : 14 * T;
      if (n) { n.dead = true; n.remove = true; }
      const old = w.findTag('rowen_boss');
      if (old) { old.dead = true; old.remove = true; }
      const e = w.spawn({ t: 'enemy', k: 'rowen_spar_old', tag: 'rowen_boss', face: -1 }, x, y);
      if (!e) return;
      e.startX = x;
      w.lock = { x0: 2 * T, x1: 46 * T, cam: true };
      e.activate();
      w.game.flags.spar_tries = (w.game.flags.spar_tries || 0) + 1;
    },
    rowenToNpc(w) {
      const e = w.findTag('rowen_boss');
      if (!e) return;
      const n = w.spawn({ t: 'npc', sheet: 'rowen_old', tag: 'rowen', name: '로웬', face: e.face, talk: 's0_rowen_after' }, e.b.x, e.b.y);
      if (n) { n.hold = e.anim; n.setAnim(e.anim); }
      e.dead = true; e.remove = true;
    },
    helped(g) { return !!(g.flags.s0_w1 && g.flags.s0_w2 && g.flags.s0_w3); },
  };

  // ================================================================ 동부 초소 · 통행로
  S.s0_comrade = [
    { who: '병사', say: '교대 조가 안쪽 통행로에 들어간 지 한참이다. 소식이 없어.' },
    { who: '병사', say: '선반에 쓸 만한 검이 있다. 하나 골라 가라.' },
  ];
  S.s0_comrade2 = [{ who: '병사', say: '바닥이 오래 못 버틴다. 멈추지 말고 건너라.' }];
  S.s0_open = [
    { letterbox: true, hud: false, flag: 's0_open' },
    { cap: '프롤로그 · 마지막 해', capT: 2600 },
    { walk: 'player', to: X(24), speed: 1.0, face: 1 },
    { shake: [2.5, 40] },
    { who: '병사', say: '...! 안쪽 통행로다. 또 무너졌어!' },
    { who: '병사', say: '교대하러 들어간 조가 저 안에 있다.' },
    { who: '세인', say: '제가 들어가겠습니다.' },
    { who: '병사', say: '혼자서? ...좋다. 밧줄은 내가 잡고 있겠다.' },
    { letterbox: false, hud: true },
    { do: w => C1().toast('부상병에게 다가가 W: 일으켜 세운다', 0xe6c065) },
  ];
  S.s0_w1 = [
    { letterbox: true },
    { face: 'w1', dir: 'player' },
    { who: '부상병', say: '여기...! 다리가 돌에 끼었다.' },
    { who: '세인', say: '움직이지 마십시오. 돌부터 치웁니다.' },
    { shake: [1.5, 10], sfx: 'hit_heavy' },
    { who: '세인', say: '어깨에 팔을 거십시오. 제가 일으킵니다.' },
    { do: w => { const e = w.findTag('w1'); if (e) { e.hold = 'stand'; e.setAnim('stand'); } } },
    { flag: 's0_w1' },
    { who: '부상병', say: '...살았군. 안쪽에 둘이 더 있다. 나는 여기서 기다리겠다.' },
    { letterbox: false },
    { do: w => C1().toast('구조 1 / 3', 0xe6c065) },
  ];
  S.s0_w1_after = [{ who: '부상병', say: '나는 괜찮다. 안쪽을 봐 주시오.' }];
  S.s0_w2 = [
    { letterbox: true },
    { face: 'w2', dir: 'player' },
    { who: '부상병', say: '또 누가 왔나... 보급 쪽은 어떻게 됐소.' },
    { who: '세인', say: '밖에서 밧줄을 잡고 있습니다. 숨을 쉬십시오. 길게.' },
    { shake: [1.5, 10], sfx: 'hit_heavy' },
    { do: w => { const e = w.findTag('w2'); if (e) { e.hold = 'stand'; e.setAnim('stand'); } } },
    { flag: 's0_w2' },
    { who: '부상병', say: '...셋째는 위쪽 턱에 있소. 거기가 제일 위험하오.' },
    { letterbox: false },
    { do: w => C1().toast('구조 2 / 3', 0xe6c065) },
  ];
  S.s0_w2_after = [{ who: '부상병', say: '위쪽 턱이오. 서두르시오.' }];
  S.s0_w3 = [
    { letterbox: true },
    { face: 'w3', dir: 'player' },
    { who: '부상병', say: '...왔군. 천장이 아직 울고 있소.' },
    { who: '세인', say: '말은 나가서 하십시오.' },
    { shake: [1.5, 10], sfx: 'hit_heavy' },
    { do: w => { const e = w.findTag('w3'); if (e) { e.hold = 'stand'; e.setAnim('stand'); } } },
    { flag: 's0_w3' },
    { do: w => C1().toast('구조 3 / 3', 0xe6c065) },
    { do: w => w.startStory('s0_end') },
  ];
  S.s0_w3_after = [{ who: '부상병', say: '고맙소.' }];

  S.s0_end = () => [
    { letterbox: true, hud: false, flag: 's0_helped' },
    { spawn: { t: 'npc', sheet: 'npc_guard_sword', tag: 'officer', name: '분대장', x: 92, y: 13, face: -1 } },
    { spawn: { t: 'npc', sheet: 'npc_guard', tag: 'sq1', name: '병사', x: 93, y: 13, face: -1 } },
    { spawn: { t: 'npc', sheet: 'npc_guard', tag: 'sq2', name: '병사', x: 94, y: 13, face: -1 } },
    { walk: 'officer', to: X(88), speed: 1.7, nowait: true },
    { walk: 'sq1', to: X(90), speed: 1.7, nowait: true },
    { walk: 'sq2', to: X(91), speed: 1.7 },
    { who: '분대장', say: '세인! 붕괴 소리가 초소까지 왔다. 몇 명이냐.' },
    { who: '세인', say: '셋입니다. 셋 다 숨이 붙어 있습니다.' },
    { who: '분대장', say: '들것! 안으로 들어가라!' },
    { wait: 700 },
    { who: '분대장', say: '병사 하나가 셋을 업고 나왔다. 이 얘기는 왕도까지 올라간다.' },
    { who: '분대장', say: '이번 해는 서른 해째 주기의 마지막 해다. 왕도가 후보를 모은다.' },
    { who: '세인', say: '...후보 말입니까.' },
    { who: '분대장', say: '네 이름을 적어 올렸다. 통행로가 무너지기 전에 이미 올린 것이다.' },
    { who: '세인', say: '저는 초소를 떠난 적이 없습니다.' },
    { who: '분대장', say: '그러니 가서 보고 와라.' },
    { do: w => { const g = w.game; g.chapter = Math.max(g.chapter || 0, 0); } },
  ].concat(BC.C2.travel('s0_court', { door: '1' }, [['며칠 뒤 — 새벽도, 왕궁 안뜰', 2600]]).slice(0)).concat([{ letterbox: false, hud: true }]);

  // ================================================================ 왕궁 · 안뜰
  S.s0_statue = [
    { who: N, say: '안뜰 한가운데, 검끝을 땅에 대고 정면을 보는 청년의 동상. 삼십 년 동안 닦인 돌이 희게 빛난다.' },
    { who: N, say: '받침돌의 명판.' },
    { who: N, say: '「용사 에른」' },
    { who: N, say: '「성전에서 승리하고 귀환하였으나 성흔 후유증으로 서거하였다. 향년 스물둘.」' },
    { who: '세인', say: '...스물둘.' },
    { who: N, say: '발치에 마른 꽃이 쌓여 있다. 한 송이만 아직 푸르다.' },
  ];
  S.s0_first_statue = [
    { who: N, say: '첫 용사의 상. 검끝을 땅에 대고, 왼손을 가슴에 얹은 채 고개를 숙였다.' },
    { who: N, say: "새벽도 사람들은 이 자세를 '첫 서약'이라 부른다." },
  ];
  S.s0_mural = [
    { who: N, say: '오래된 벽화. 늙은 왕이 성배를 받쳐 들고, 성배의 빛이 어린 왕자의 이마로 흘러든다.' },
    { who: N, say: '성배 아래에는 거꾸로 선 도시가 그려져 있다. 지붕도 탑도 모두 아래를 향했다.' },
    { who: N, say: '명판: 「선왕의 축복과 지하의 마왕 봉인」' },
  ];
  S.s0_court_guard = st => [{ who: '근위병', say: st.flags.spar_won ? '알현실은 대련장 너머요.' : '후보는 대련장으로 가시오. 근위대장께서 기다리시오.' }];
  S.s0_court_oldman = [
    { who: '노인', say: '저 동상은 해마다 이맘때 닦소. 서른 해째라 올해는 윤을 더 낸다더군.' },
  ];
  S.s0_court_woman = [{ who: '시민', say: '이맘때가 되면 다들 말이 줄어요. 그래도 꽃은 다들 놓고 가죠.' }];
  S.s0_court_child = [{ who: '아이', say: '동상 앞에서는 뛰면 안 돼요. 왜인지는 몰라요. 그냥 그래야 한대요.' }];
  S.s0_court_clerk = [{ who: '서기', say: '후보 명부에 동부 초소 출신은 처음이오. ...이름이 세인이던가.' }];

  // ================================================================ 왕궁 · 대련장
  S.s0_rowen_intro = [
    { letterbox: true, hud: false },
    { face: 'rowen', dir: 'player' },
    { anim: 'rowen', name: 'talk' },
    { who: '로웬', say: '동부 초소에서 올라온 후보인가.' },
    { who: '세인', say: '세인입니다. 근위대장님.' },
    { who: '로웬', say: '무너진 통로에서 셋을 끌어냈다고 들었다.' },
    { who: '세인', say: '혼자 한 일은 아닙니다. 밖에서 밧줄을 잡아 준 병사들이 있었습니다.' },
    { who: '로웬', say: '그렇게 답하는 놈이 대개 오래 간다.' },
    { who: '로웬', say: '대련 한 판 하자. 규칙은 하나. 쓰러지기 전에 멈춘다.' },
    { flag: 's0_rowen_met' },
    { walk: 'player', to: X(22), speed: 1.3, face: 1 },
    { face: 'rowen', dir: 'player' },
    { anim: 'rowen', name: 'salute', wait: 700 },
    { who: '로웬', say: '...간다.' },
    { letterbox: false, hud: true },
    { do: w => BC.S0.startSpar(w) },
  ];
  S.s0_rowen_again = [
    { letterbox: true, hud: false },
    { face: 'rowen', dir: 'player' },
    { who: '로웬', say: '다시 한 번? 좋다.' },
    { walk: 'player', to: X(22), speed: 1.3, face: 1 },
    { face: 'rowen', dir: 'player' },
    { anim: 'rowen', name: 'salute', wait: 600 },
    { letterbox: false, hud: true },
    { do: w => BC.S0.startSpar(w) },
  ];
  S.s0_spar_lose = (st, ctx) => {
    const n = st.flags.spar_losses = (st.flags.spar_losses || 0) + 1;
    const lines = n === 1 ? ['거기까지. 발이 먼저 서 버렸다.', '숨을 고르고. 다시 간다.']
      : n === 2 ? ['멈춰. ...아까보다 오래 버텼다.']
        : ['한 번 더. 이번에는 내 어깨를 봐라. 칼보다 먼저 움직인다.'];
    return [{ letterbox: true }]
      .concat(lines.map(l => ({ who: '로웬', say: l })))
      .concat([{ do: () => ctx.boss && ctx.boss.resetSpar() }, { letterbox: false }]);
  };
  S.s0_spar_win = [
    { letterbox: true, hud: false },
    { wait: 700 },
    { who: '로웬', say: '...졌군.' },
    { do: w => BC.S0.rowenToNpc(w) },
    { anim: 'rowen', name: 'idle' },
    { face: 'rowen', dir: 'player' },
    { who: '로웬', say: '무릎 탓은 안 한다. 발이 빨랐다.' },
    { anim: 'rowen', name: 'talk' },
    { who: '로웬', say: '칼을 쥔 손보다 돌아올 길을 먼저 봐라.' },
    { who: '세인', say: '...돌아올 길.' },
    { who: '로웬', say: '칼은 가르칠 사람이 많다. 그건 가르칠 사람이 적어서 말해 두는 거다.' },
    { who: '로웬', say: '안뜰은 지나왔나.' },
    { who: '세인', say: '예.' },
    { wait: 600 },
    { who: '로웬', say: '...그래. 폐하께서 알현을 기다리신다. 가라.' },
    { anim: 'rowen', name: 'idle' },
    { do: w => BC.CY2.checkpoint(w, 's0_ring', 36, -1) },
    { letterbox: false, hud: true },
  ];
  S.s0_rowen_after = [{ who: '로웬', say: '알현실은 저쪽이다. 폐하를 기다리게 하지 마라.' }];
  S.s0_ring_gate = [{ who: '경비병', say: '대련이 끝나기 전에는 지나갈 수 없소.' }];
  S.s0_ring_guard = st => [{ who: '경비병', say: st.flags.spar_won ? '근위대장과 맞서 서 있던 후보는 오랜만이오.' : '대련 중에는 문을 닫아 두는 것이 규칙이오.' }];

  // ================================================================ 왕궁 · 알현실 → chapter end
  S.s0_audience = () => [
    { letterbox: true, hud: false },
    { cap: '왕궁 · 알현실', capT: 2200 },
    { walk: 'player', to: X(38), speed: 1.0, face: 1 },
    { who: '근위병', say: '후보 세인, 앞으로!' },
    { cam: 'king', k: 0.05 },
    { anim: 'player', name: 'kneel' },
    { wait: 600 },
    { who: '왕', say: '고개를 들어라. 동부 초소의 세인.' },
    { anim: 'king', name: 'talk' },
    { who: '왕', say: '통행로가 무너진 날, 셋을 살렸다고 들었다.' },
    { anim: 'player', name: 'idle' },
    { who: '세인', say: '예. 병사들이 함께했습니다.' },
    { who: '왕', say: '서른 해째 주기의 마지막 해다. 경계가 다시 흔들린다.' },
    { who: '왕', say: '성검은 수여식에서 내린다. 그 전에—' },
    { wait: 800 },
    { who: '왕', say: '회색문의 방책부터 보고 오라. 지휘하는 자가 바뀌었다.' },
    { anim: 'king', name: 'idle' },
    { who: '세인', say: '명을 받들겠습니다.' },
    { cam: 'rowen', k: 0.05 },
    { who: '왕', say: '로웬. 길을 열어 주어라.' },
    { who: '로웬', say: '예, 폐하.' },
    { cam: null },
    { music: null, fade: 2.0 },
  ].concat(BC.CY2.endChapter({
    title: '프롤로그 · 마지막 해', flag: 's0_done', chapter: 1, respawn: ['s0_hall', 6, 1],
    next: ['s1_road', '1'], nextLabel: '1장 · 회색문, 30년 뒤',
  }));
})(typeof window !== 'undefined' ? window : globalThis);
