/* Cycle 1 · chapter 9 "귀환과 배신": the return home, the infirmary, the sealed corridor and the grail chamber.
   Rooms: js/data/rooms/c9.js. Helpers: BC.C9S. The ending (mourning → succession → reversal → the body in the
   shadow → coronation → credits → title) is a cinema montage: BC.Cinema.play('ending1') (js/view/cinema.js).
   Canon (docs/STORY.md §9): the cheers are real; the hand shakes from stigma overload and Erne steadies his
   breath; Iris: rest and treatment will heal it; the court offers the purification rite at the original grail;
   Rowen signs the transfer approval for better treatment — neither Rowen nor Iris agrees to a death; Orik pats
   his shoulder twice as in training and leads him into the sealed corridor; the gate drops and the seal was not
   help; the king finishes his praise and asks for the sword; Erne gives it; the devices start and the king's
   manner changes; Erne knows he is betrayed and gets no explanation; one step of resistance, one device broken,
   nothing stops; the holy core is taken, short and sudden. No fight with the king, no last words, no face that
   knows. Erne never learns the truth on screen.
   Chapter 8 hands over with startStory('c9_travel') (or C2.travel('c9_landing', {door: '1'}, [['9장 · 귀환과
   배신', 3200]])); the arrival skips its card when that caption was just shown.
   Saves: checkpoints at the landing, the parade, the infirmary and the corridor; nothing saves in the grail chamber
   or the cinema, so after the credits 이어하기 resumes at the corridor checkpoint (Orik's seal, then the chamber
   again). The clear itself is kept apart from the save (BC.markCleared1 in cinema.js → the title's 2회차 entry). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';   // narration
  const C2 = () => BC.C2;
  const TITLE = '9장 · 귀환과 배신';

  const busy = () => { const ui = BC.C1 && BC.C1.ui(); return !!(ui && ui.story); };
  const cardShown = () => { const ui = BC.C1 && BC.C1.ui(); const t = ui && ui.caption && ui.caption.text; return typeof t === 'string' && t.indexOf('9장') === 0; };
  const checkpoint = (room, tx, ty, face) => w => { const g = w.game; g.respawn = { room, x: X(tx), y: ty * T, face: face || 1 }; if (g.saveNow) g.saveNow(); };

  // lines over heads as the knight walks by (non-blocking): [tag, text, delay ticks]
  const BARKS = {
    dock: () => [['c9_dock_child', '기사님이다! 진짜 기사님!', 0]],
    pier: () => [['c9_sailor', '어이, 기사님! 그 배 밧줄은 내가 맸소!', 0]],
    cadets: () => [['c9_cadet_a', '에른 선배! ...아니, 기사님!', 0], ['c9_cadet_b', '마왕을 이기셨대!', 55]],
    cart: () => [['c9_mother', '회색문 수레예요! 그때 그 수레!', 0], ['c9_cartkid', '저 이제 혼자서도 수레 밀어요!', 70], ['c9_cartold', '성문 연 사람이오. 내가 봤소!', 150]],
    hongro: () => [['c9_foreman', '홍로성 불은 안 꺼졌습니다!', 0], ['c9_worker', '품삯 받았어요! 장부 없이요!', 75]],
    merchant: () => [['c9_merchant', '에른! 에른 경! 이름 외웠소!', 0], ['c9_merchant', '짐표 말고, 이름으로!', 110]],
    baker: st => [['c9_baker', st.flags.bread_done ? '빵값은 그 꼬마가 갚았다오!' : '오늘 빵은 다 공짜요!', 0]],
    crowd: () => [['c9_crowd_a', '에른! 에른!', 0], ['c9_crowd_c', '에른! 에른!', 30], ['c9_crowd_s', '기사님이 돌아왔다!', 70]],
  };

  const C9S = BC.C9S = {
    X, TITLE,
    // per-room state (call from onEnter); scenes queued with later() start once nothing else is playing
    enter(w) {
      w.c9q = []; w.c9 = { barks: [] };
      w.c9g = { on: 0, lvl: 0, flare: 0, coreT: -1 };   // grail chamber: devices on (0/1) and eased level, flare, core leaving
    },
    later(w, id, ctx) { (w.c9q = w.c9q || []).push([id, ctx || {}, w.room.id]); },
    tick(w) {
      const c = w.c9;
      if (c && c.barks.length) {
        for (let i = c.barks.length - 1; i >= 0; i--) {
          const b = c.barks[i];
          if (--b[0] > 0) continue;
          c.barks.splice(i, 1);
          if (BC.C1) BC.C1.bark(w, b[1], b[2], Math.max(1700, 900 + b[2].length * 80));
        }
      }
      const q = w.c9q;
      if (!q || !q.length || w.roomT <= 2) return;
      if (q[0][2] !== w.room.id) { q.shift(); return; }
      const p = w.player;
      if (!p || p.state === 'dead' || w.cutscene || busy()) return;
      const [id, ctx] = q.shift();
      w.startStory(id, ctx);
    },
    barkSet(w, key) {
      const f = BARKS[key];
      if (!f || !w.c9) return;
      for (const [tag, text, d] of f(w.game)) w.c9.barks.push([1 + d, tag, text]);
    },
    // an NPC that walked off: gone once past the room's edge or far behind the knight
    dropFar(w, tag) {
      const e = w.findTag(tag), p = w.player;
      if (!e || w.cutscene || !p) return;
      if (e.b.x < 4 || e.b.x > w.room.pw - 4 || (e.walkTo == null && Math.abs(e.b.x - p.b.x) > 420)) { e.dead = true; e.remove = true; }
    },

    // ---- 성배실
    grailTick(w) {
      const g = w.c9g || (w.c9g = { on: 0, lvl: 0, flare: 0, coreT: -1 });
      g.lvl = BC.approach(g.lvl, g.on, 0.02);
      if (g.flare > 0) g.flare = Math.max(0, g.flare - 0.012);
      if (g.coreT >= 0) g.coreT++;
      if (g.on && w.tick % 50 === 0) w.event('core_pulse', { x: X(27), y: 12 * T, vol: 0.25 + 0.4 * g.flare });
      if (BC.C9V) BC.C9V.ensure(w);   // the devices, beams and the core (view only)
    },
    // Erne's one free step: control for a moment inside a short span; the breakable device is in reach
    freeStep(w) {
      const p = w.player, f = w.game.flags;
      f.c9_grail_free = true;
      p.script = null; p.setState('move'); p.ctrl = true;
      w.lock = { x0: X(17), x1: X(26), cam: false };
    },
    breakDevice(w) { const d = w.findTag('c9_dev1'); if (d && d.smash) d.smash(); },
  };

  // ================================================================ arrival · 염호 나루
  S.c9_travel = () => [{ flag: 'c9_title' }].concat(C2().travel('c9_landing', { door: '1' }, [[TITLE, 3200]]), [{ letterbox: false, hud: true }]);
  S.c9_arrive = st => {
    const steps = [{ letterbox: true, hud: false, flag: 'c9_arrived', do: w => { w.game.chapter = Math.max(w.game.chapter || 0, 9); } }];
    if (!st.flags.c9_title && !cardShown()) steps.push({ cap: TITLE, capT: 3000 });
    steps.push(
      { flag: 'c9_title', face: 'player', dir: 1, wait: 600 },
      { who: N, say: '염호 나루. 소금 바람에 깃발이 펄럭인다.' },
      { who: N, say: '배가 닿기도 전에 사람들이 손을 흔들고 있었다.' },
      { walk: 'player', to: X(15), speed: 0.9, face: 1 },
      { walk: 'orik', to: X(18), speed: 0.8 },
      { face: 'orik', dir: 'player' },
      { anim: 'orik', name: 'talk' },
      { who: '오릭', say: '에른.' },
      { who: '오릭', say: '살아서 돌아왔구나.' },
      { anim: 'orik', name: 'pat', wait: 500 },
      { anim: 'orik', name: 'pat', wait: 600 },
      { who: N, say: '오릭 경이 어깨를 두 번 두드린다. 훈련장에서 늘 그랬듯이.' },
      { who: '에른', say: '두 번은 여전하시네요.' },
      { anim: 'orik', name: 'talk' },
      { who: '오릭', say: '한 번은 잘했다는 뜻. 한 번은 다음 걸음.' },
      { who: '오릭', say: '행렬이 기다린다. 성문까지는 걸어서 가라. 다들 네 얼굴을 보고 싶어 한다.' },
      { anim: 'orik', name: 'idle' },
      { anim: 'player', name: 'pain', wait: 900 },
      { who: N, say: '손끝이 떨린다. 검 손잡이를 쥐었다가 놓는다.' },
      { anim: 'player', name: 'idle' },
      { who: N, say: '에른은 천천히 숨을 고른다.' },
      { who: '오릭', say: '...손은?' },
      { who: '에른', say: '배를 오래 타서 그래요.' },
      { who: '오릭', say: '행렬이 끝나면 의무실로 가라.' },
      { walk: 'orik', to: X(84), speed: 1.3, nowait: true },
      { do: checkpoint('c9_landing', 6, 14, 1) },
      { letterbox: false, hud: true },
    );
    return steps;
  };
  S.c9_ferryman = [
    { who: '나루지기', say: '배가 들어온다는 말에 새벽부터 다들 나와 있었소.' },
    { who: '나루지기', say: '잘 돌아오셨소, 기사님.' },
  ];
  S.c9_fisher = [{ who: '어부', say: '오늘은 소금이 유난히 반짝여요. 좋은 날이라 그런가 봐요.' }];
  S.c9_dock_child = [
    { who: '아이', say: '마왕 진짜 커요? 기사님보다 커요?' },
    { who: '에른', say: '...응. 컸어.' },
  ];
  S.c9_sailor = [
    { who: '뱃사람', say: '배 대는 밧줄을 내가 맸소.' },
    { who: '뱃사람', say: '손이 떨려서 세 번이나 다시 맸지 뭐요. 하하.' },
  ];
  S.c9_honor_guard = [{ who: '근위병', say: '기사 에른. 성문까지 모시겠습니다.' }];

  // ================================================================ 새벽도 · 개선 행렬
  S.c9_parade_open = [
    { letterbox: true, hud: false, flag: 'c9_parade_seen' },
    { sfx: { id: 'crowd_cheer', vol: 0.9 } },
    { walk: 'player', to: X(8), speed: 0.9, face: 1 },
    { who: N, say: '성문 안 큰길에 사람들이 줄지어 서 있다.' },
    { who: N, say: '누군가 이름을 부르자, 길 전체가 따라 부른다.' },
    { do: checkpoint('c9_parade', 5, 14, 1) },
    { letterbox: false, hud: true },
  ];
  S.c9_parade_end = () => {
    const steps = [
      { letterbox: true, hud: false },
      { walk: 'player', to: X(108), speed: 0.9, face: 1 },
      { sfx: { id: 'crowd_cheer', vol: 1 } },
      { who: N, say: '환호가 등 뒤에서 파도처럼 밀려온다.' },
      { face: 'player', dir: -1 },
      { anim: 'player', name: 'salute', wait: 1000 },
      { anim: 'player', name: 'pain', wait: 1000 },
      { who: N, say: '답례로 든 손이 떨린다. 멈추지 않는다.' },
      { who: N, say: '에른은 손을 내리고 숨을 고른다. 하나, 둘.' },
      { anim: 'player', name: 'idle', wait: 500 },
      { walk: 'rowen', to: X(111), speed: 1.0 },
      { face: 'rowen', dir: 'player' },
      { face: 'player', dir: 'rowen' },
      { anim: 'rowen', name: 'talk' },
      { who: '로웬', say: '...왔냐.' },
      { who: '에른', say: '왔어. 약속대로.' },
      { who: '로웬', say: '결투 얘기는 나중에. 손부터 보자.' },
      { who: '로웬', say: '이리스가 기다린다.' },
      { anim: 'rowen', name: 'idle' },
      { flag: 'c9_parade_done' },
    ];
    return steps.concat(C2().travel('c9_infirmary', { door: '1' }, []), [{ letterbox: false, hud: true }]);
  };
  S.c9_cadet = [{ who: '후보생', say: '저희도 성벽 시험 붙었어요! 로웬 경이 요즘 기사님 얘기만 해요.' }];
  S.c9_mother = [
    { who: '피난민', say: '회색문에서 수레에 타고 있던 애가 얘예요.' },
    { who: '피난민', say: '이젠 저보다 수레를 더 잘 밀어요.' },
  ];
  S.c9_cartkid = [
    { who: '아이', say: '기사님, 그때 그 짐승 무서웠어요?' },
    { who: '에른', say: '...조금.' },
  ];
  S.c9_cartold = [{ who: '피난민', say: '내 눈으로 봤소. 깃발이 내려가고 성문이 열리던 걸.' }];
  S.c9_foreman = [
    { who: '작업반장', say: '장부는 다 같이 보는 데서 태웠습니다. 불은 저희가 지키고 있고요.' },
    { who: '작업반장', say: '검 손볼 일 있으면 홍로성으로 오십시오.' },
  ];
  S.c9_worker = [{ who: '노동자', say: '이번 달 품삯도 받았어요. 장부 없이요.' }];
  S.c9_merchant = [
    { who: '상인', say: '밀매길에서 짐표 달고 있던 상인이오. 기억하시오?' },
    { who: '상인', say: '이번엔 내가 기억했소. 에른. 에른 경.' },
  ];
  S.c9_baker = st => [{ who: '빵집 주인', say: st.flags.bread_done ? '그 꼬마가 동전을 들고 왔더라고요. 기사님 이름을 대면서.' : '오늘은 빵값 안 받아요. 기사님 말고, 모두한테요.' }];
  S.c9_gate_guard = [{ who: '근위병', say: '왕궁 안에서 다들 기다리고 계십니다.' }];

  // ================================================================ 왕궁 · 의무실
  S.c9_infirmary = st => {
    if (st.flags.c9_signed) return [];
    return [
      { letterbox: true, hud: false, flag: 'c9_inf_seen', do: checkpoint('c9_infirmary', 4, 13, 1) },
      { walk: 'player', to: X(12), speed: 0.9, face: 1 },
      { face: 'iris', dir: 'player' },
      { anim: 'iris', name: 'talk' },
      { who: '이리스', say: '앉아요. 손부터.' },
      { walk: 'iris', to: X(14), speed: 0.8, faceAfter: -1 },
      { anim: 'iris', name: 'tend', wait: 1000 },
      { who: N, say: '손등의 성흔이 하얗게 달아올라 있다. 금이 갔던 자리마다 빛이 샌다.' },
      { who: '이리스', say: '과부하예요. 공명을 너무 오래 끌어 썼어요.' },
      { who: '에른', say: '...나을까?' },
      { anim: 'iris', name: 'talk' },
      { who: '이리스', say: '나아요. 쉬고, 치료받으면. 시간은 좀 걸려도.' },
      { anim: 'iris', name: 'write', wait: 800 },
      { who: N, say: '이리스가 기록부에 적는다. 「안정과 치료로 회복 가능.」' },
      { spawn: { t: 'npc', sheet: 'npc_merchant', tag: 'c9_clerk', name: '궁정 서기관', x: 1, y: 12, face: 1, lookAt: false, talk: 'c9_clerk' } },
      { sfx: { id: 'door_heavy', vol: 0.7 } },
      { walk: 'c9_clerk', to: X(5), speed: 1.0 },
      { face: 'player', dir: 'c9_clerk' }, { face: 'iris', dir: 'c9_clerk' }, { face: 'rowen', dir: 'c9_clerk' },
      { anim: 'c9_clerk', name: 'talk' },
      { who: '궁정 서기관', say: '궁정의 뜻을 전합니다.' },
      { who: '궁정 서기관', say: '용사의 성흔은 원본 성배 앞에서만 정화됩니다. 의식은 오늘 밤입니다.' },
      { who: '이리스', say: '여기서도 나아요. 시간이 걸릴 뿐이에요.' },
      { who: '궁정 서기관', say: '성배 앞이라면 사흘이면 됩니다.' },
      { who: '궁정 서기관', say: '이송 승인서입니다. 보호자의 서명이 필요합니다.' },
      { anim: 'c9_clerk', name: 'idle' },
      { face: 'rowen', dir: 'player' },
      { who: N, say: '로웬이 에른의 손을 본다. 아직 떨리고 있다.' },
      { who: '로웬', say: '...사흘이면 된다고.' },
      { face: 'rowen', dir: 'c9_clerk' },
      { sfx: { id: 'page_turn', vol: 0.9 }, wait: 700 },
      { who: N, say: '로웬이 승인서에 서명한다.' },
      { flag: 'c9_signed' },
      { who: '로웬', say: '더 빨리 낫는다면, 그게 낫지.' },
      { face: 'iris', dir: 'c9_clerk' },
      { who: '이리스', say: '의식 끝나면 바로 여기로 보내 주세요. 기록은 제가 이어서 써요.' },
      { who: '궁정 서기관', say: '그리 전하겠습니다.' },
      { face: 'rowen', dir: 'player' },
      { anim: 'rowen', name: 'shoulder' },
      { who: '로웬', say: '다녀와. 결투는 그다음이다.' },
      { who: '에른', say: '망토 걸고.' },
      { who: '로웬', say: '망토 걸고.' },
      { anim: 'rowen', name: 'idle' },
      { anim: 'iris', name: 'write' },
      { who: '궁정 서기관', say: '해가 지면 오릭 경이 모시러 옵니다. 준비되시면 말씀하십시오.' },
      { do: checkpoint('c9_infirmary', 9, 13, 1) },
      { letterbox: false, hud: true },
    ];
  };
  S.c9_clerk = [
    { face: 'c9_clerk', dir: 'player' },
    { who: '궁정 서기관', say: '준비되셨습니까?' },
    { menu: { title: '의식에 갈까?', items: [
      { label: '간다', desc: '오늘 밤, 성배 앞으로.', on: () => S.c9_inf_go() },
      { label: '조금 더 있는다', desc: '의무실을 둘러본다.', on: () => [{ who: '궁정 서기관', say: '문 앞에 있겠습니다.' }] },
    ] } },
  ];
  S.c9_inf_go = () => [
    { letterbox: true, hud: false },
    { who: '에른', say: '가요.' },
    { anim: 'iris', name: 'idle' },
    { face: 'iris', dir: 'player' },
    { who: '이리스', say: '사흘 뒤에 봐요. 손 쓰지 말고.' },
    { flag: 'c9_inf_done' },
  ].concat(C2().travel('c9_corridor', { door: '1' }, [['그날 밤 — 왕궁 깊은 곳', 2600]]).slice(1), [{ letterbox: false, hud: true }]);
  S.c9_rowen_inf = st => [{ who: '로웬', say: st.flags.c9_signed ? '다녀와. 결투는 손 다 나으면.' : '이리스 말 잘 들어.' }];
  S.c9_iris = st => [{ who: '이리스', say: st.flags.c9_signed ? '쉬면 나아요. 그건 제가 장담해요.' : '앉아요. 손부터.' }];
  S.c9_patient_a = [{ who: '부상병', say: '원정대 사람이오? ...살아 돌아왔구려. 잘됐소.' }];
  S.c9_patient_b = [{ who: '부상병', say: '이리스 선생은 한 번 본 손은 안 잊어요.' }];
  S.c9_ledger = st => [
    { who: N, say: '이리스의 기록부. 「에른 — 성흔 균열 세 줄, 왼손등.」 그 아래로 날짜가 이어진다.' },
    { who: N, say: st.flags.c9_signed ? '맨 아래 새 줄: 「성흔 과부하, 손 떨림. 안정과 치료로 회복 가능.」' : '맨 아래 줄은 아직 비어 있다.' },
  ];

  // ================================================================ 왕궁 · 봉검 회랑
  S.c9_corridor = st => {
    if (st.flags.c9_sealed) return [];
    return [
      { letterbox: true, hud: false, flag: 'c9_cor_seen', do: checkpoint('c9_corridor', 3, 13, 1) },
      { walk: 'orik', to: X(12), speed: 0.7, nowait: true },
      { walk: 'player', to: X(9), speed: 0.7, face: 1 },
      { who: N, say: '봉검 회랑. 벽감마다 검이 한 자루씩 잠들어 있다.' },
      { walk: 'orik', to: X(18), speed: 0.7, nowait: true },
      { walk: 'player', to: X(16), speed: 0.7, face: 1 },
      { face: 'orik', dir: 'player' },
      { anim: 'orik', name: 'talk' },
      { who: '오릭', say: '여기서부터는 혼자 간다. 의식의 법도다.' },
      { anim: 'orik', name: 'pat', wait: 500 },
      { anim: 'orik', name: 'pat', wait: 600 },
      { who: N, say: '어깨를 두 번. 훈련 때처럼.' },
      { who: '오릭', say: '...가라.' },
      { anim: 'orik', name: 'idle' },
      { walk: 'player', to: X(24), speed: 0.7, face: 1 },
      { face: 'player', dir: 'orik' },
      { anim: 'orik', name: 'seal', wait: 900 },
      { who: '오릭', say: '회랑을 봉한다. 의식이 끝날 때까지 아무도 들이지 않도록.' },
      { flag: 'c9_sealed', wait: 1100 },
      { who: N, say: '쇠창살이 내려앉았다. 이쪽에는 손잡이가 없다.' },
      { who: '에른', say: '...오릭 경?' },
      { anim: 'orik', name: 'idle' },
      { walk: 'orik', to: X(-2), speed: 0.9, nowait: true },
      { wait: 1800 },
      { who: N, say: '대답은 없다. 발소리만 멀어진다.' },
      { remove: 'orik' },
      { face: 'player', dir: 1 },
      { letterbox: false, hud: true },
    ];
  };
  S.c9_gate_shut = [{ who: N, say: '쇠창살은 꿈쩍도 않는다. 이쪽에는 손잡이도, 빗장도 없다.' }];
  S.c9_niche = [
    { who: N, say: '칼집째 사슬에 감긴 검. 이름패가 있던 자리는 깎여 나갔다.' },
    { who: '에른', say: '...누구 검이지.' },
  ];
  S.c9_niche_empty = [{ who: N, say: '빈 벽감 하나. 사슬만 걸려 있다.' }];

  // ================================================================ 성배실
  S.c9_grail = st => {
    if (st.flags.c9_done) return [];
    return [
      { letterbox: true, hud: false, flag: 'c9_grail_seen' },
      { walk: 'player', to: X(11), speed: 0.7, face: 1 },
      { who: N, say: '성배실. 금빛 관이 벽을 타고 올라 한곳에 모인다.' },
      { cam: 'c9_king', k: 0.04 },
      { wait: 700 },
      { anim: 'c9_king', name: 'talk' },
      { who: '알데르 왕', say: '에른. 가까이 오라.' },
      { cam: null },
      { walk: 'player', to: X(19), speed: 0.7, face: 1 },
      { who: '알데르 왕', say: '회색문을 열고, 홍로성의 불을 되찾고, 경계 너머까지 다녀왔다.' },
      { who: '알데르 왕', say: '백성들이 그대의 이름을 부르더구나. 왕국은 그대를 잊지 않을 것이다.' },
      { anim: 'c9_king', name: 'raise_hand' },
      { who: '알데르 왕', say: '이제 검을 성배에 맡겨라. 의식은 거기서 시작된다.' },
      { anim: 'c9_king', name: 'idle' },
      { who: '에른', say: '...예, 폐하.' },
      { walk: 'player', to: X(23), speed: 0.6, face: 1 },
      { anim: 'player', name: 'kneel' },
      { sfx: { id: 'block', vol: 0.6 }, wait: 400 },
      { who: N, say: '에른은 성배 앞 받침에 검을 꽂고 무릎을 꿇었다.' },
      { anim: 'c9_king', name: 'raise_hand', wait: 600 },
      { do: w => { w.c9g.on = 1; w.c9g.flare = 0.6; w.event('resonance', { x: X(23), y: 12 * T, vol: 0.8 }); }, shake: [1.5, 24] },
      { wait: 1200 },
      { anim: 'c9_king', name: 'grip', wait: 700 },   // his habit (the sword ceremony's grip); the ending shows it again
      { face: 'c9_king', dir: 1 },
      { anim: 'player', name: 'pain' },
      { who: N, say: '가슴 안쪽이 끌려 나간다. 숨이 걸린다.' },
      { who: '에른', say: '...폐하?' },
      { who: '알데르 왕', say: '움직이지 마라. 오래 걸리지 않는다.' },
      { who: '에른', say: '이건... 치료가 아니잖아.' },
      // the one free step: a moment of control, the breakable device within reach (BC.C9S.freeStep)
      { letterbox: false, do: w => C9S.freeStep(w), free: true, until: (w, ui) => !!w.game.flags.c9_dev_broken || ui.story.t > 9000 },
      (w, ui) => ui.startStory('c9_grail_end'),
    ];
  };
  S.c9_grail_end = st => {
    const steps = [{ letterbox: true, hud: false, do: w => { w.lock = null; } }];
    if (!st.flags.c9_dev_broken) steps.push(   // he did not move: the knight takes the step himself
      { walk: 'player', to: X(21) + 4, speed: 1.4, face: -1 },
      { anim: 'player', name: 'a1', wait: 160 },
      { do: w => C9S.breakDevice(w), wait: 400 },
    );
    steps.push(
      { do: w => { delete w.game.flags.c9_grail_free; w.c9g.flare = 1; w.event('core_pulse', { x: X(27), y: 12 * T, vol: 1 }); }, shake: [2.5, 20] },
      { face: 'c9_king', dir: 1 },
      { who: '알데르 왕', say: '계속하라.' },
      { anim: 'player', name: 'pain' },
      { do: w => { w.c9g.coreT = 0; w.event('sound', { id: 'heartbeat', x: w.player.b.x, y: w.player.b.y, opt: { vol: 1, jitter: 0 } }); } },
      { wait: 1400 },
      { anim: 'player', name: 'collapse' },
      { wait: 850 },
      { music: null, fade: 0.25 },
      { fade: 'out', t: 260 },
      { wait: 900 },
      { flag: 'c9_done', do: () => { if (BC.Cinema) BC.Cinema.play('ending1'); } },
    );
    return steps;
  };
})(typeof window !== 'undefined' ? window : globalThis);
