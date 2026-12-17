/* Cycle 1 · prologue and chapter 1 scenes (BC.STORY), tutorial hints, and the chapter's helpers (BC.C1):
   arena starts for Rowen's spar, Morg and Raul, the weapon racks and things to look at.
   Story steps (js/view/ui.js): {say, who} {letterbox} {hud} {wait: ms} {do: fn(world, ui)} {cap, capT}
   {until} {free} {walk: tag, to|dx, speed, face, nowait} {face: tag, dir} {anim: tag, name}
   {cam: tag|x|null} {music: id|null|'room', fade} {sfx} {fade} {flag} {shake: [mag, ticks]}
   {spawn: spec} {remove: tag}. A story may be a function (state, ctx) -> steps.
   Canon: the hero never learns the truth on screen; nothing here explains Raul, the statue or the mural. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;

  // ---------------------------------------------------------------- tutorial hints (shown once per save)
  const KEYS = () => (BC.KEYNAME && BC.KEYNAME[BC.input && BC.input.device === 'pad' ? 'pad' : 'kb']) ||
    { jump: 'Space', atk: 'J', heavy: 'K', dodge: 'Shift', parry: 'L', heal: 'F', act: 'W' };
  const HINTS = {
    move: k => `A/D 이동 · ${k.jump} 점프`,
    jump: k => `${k.jump} 점프 — 길게 누를수록 높이 뛴다`,
    ledge: () => '높은 턱은 뛰어올라 가장자리를 잡고 오른다',
    drop: k => `↓ + ${k.jump}: 얇은 발판 아래로 내려선다`,
    wall: k => `벽에 붙은 채 ${k.jump}: 벽 차기`,
    rest: k => `${k.act}: 휴식 — 체력과 회복약을 채우고, 쓰러지면 여기서 다시 선다`,
    attack: k => `${k.atk} 공격 · ${k.heavy} 강공격 (길게 누르면 모아 베기)`,
    parry: k => `${k.parry} 패링: 흰 빛의 공격을 받아쳐 반격 · ${k.dodge} 회피`,
    dodge: k => `${k.dodge} 회피 — 구르는 순간에는 공격이 닿지 않는다`,
    heal: k => `${k.heal} 회복약 — 휴식하면 다시 채워진다`,
    bolt: k => `쇠뇌 화살도 ${k.parry} 패링으로 되받아칠 수 있다`,
    shield: () => '방패는 정면만 막는다 — 등 뒤를 잡거나 자세를 무너뜨려라',
    grade: () => '흰 빛은 패링 · 주황 빛은 대검만 패링 · 붉은 빛은 피할 것',
    form: () => '받침대에서 검을 바꿀 수 있다 — 대련장에 들어가기 전까지',
    climb: () => '발판은 아래에서 뚫고 오를 수 있다 · 높은 턱은 매달려 오른다',
  };

  const FEEL = {
    long: '손에 감기는 무게가 익숙하다.',
    great: '두 손으로도 묵직하다. 한 번 휘두르면 멈추기 어렵겠다.',
    rapier: '가볍다. 칼끝이 손가락처럼 따라온다.',
  };

  // ---------------------------------------------------------------- chapter helpers
  const C1 = BC.C1 = {
    X,
    ui() { const g = BC.game; return g && g.scene && g.scene.get ? g.scene.get('UI') : null; },
    toast(text, col) { const ui = this.ui(); if (ui && ui.toast) ui.toast(text, col); },
    hint(w, key) {
      const f = w.game.flags, k = 'hint_' + key;
      if (f[k] || !HINTS[key]) return;
      f[k] = true;
      const text = HINTS[key](KEYS());
      w.event('hint', { key, text });
      this.toast(text, 0xe6c065);
    },
    // a line over someone's head that does not stop play (UI bark bubble; t = duration in ms)
    bark(w, who, text, ms) {
      const e = typeof who === 'string' ? w.findTag(who) : who;
      if (!e) return;
      ms = ms || Math.max(1800, 900 + text.length * 90);
      w.event('bark', { who: e, text, t: ms, ms });
    },
    // stories asked for while a room loads start on its third tick (the UI may not be up yet)
    later(w, id) { w.c1Next = id; },
    tick(w) {
      if (w.c1Next && w.roomT > 2 && w.player && w.player.state !== 'dead') { const id = w.c1Next; w.c1Next = null; w.startStory(id); }
    },
    arena(w) { const a = w.room.def.arena; return { x0: a.x0 * T, x1: a.x1 * T, cam: true }; },

    // the weapon rack: the chosen form becomes the only form until chapter 2
    setForm(w, f) {
      const g = w.game, pr = g.prog, p = w.player;
      pr.form = f; pr.forms = [f];
      if (p) p.setForm(f);
      g.flags.form_chosen = true;
      w.event('swap', { who: p, form: f, x: p ? p.b.x : 0, y: p ? p.b.y : 0 });
    },

    // ---- Rowen's spar: the NPC steps into the ring as the sparring boss
    startSpar(w) {
      const n = w.findTag('rowen');
      const x = n ? n.b.x : X(34), y = n ? n.b.y : 14 * T;
      if (n) { n.dead = true; n.remove = true; }
      const old = w.findTag('rowen_boss');
      if (old) { old.dead = true; old.remove = true; }
      const e = w.spawn({ t: 'enemy', k: 'rowen_spar', tag: 'rowen_boss', face: -1 }, x, y);
      if (!e) return;
      e.startX = x;
      w.lock = { x0: 2 * T, x1: 46 * T, cam: true };
      e.activate();
      w.game.flags.spar_tries = (w.game.flags.spar_tries || 0) + 1;
    },
    rowenToNpc(w) {
      const e = w.findTag('rowen_boss');
      if (!e) return;
      const n = w.spawn({ t: 'npc', sheet: 'rowen', tag: 'rowen', name: '로웬', face: e.face, talk: 'c1_rowen_after' }, e.b.x, e.b.y);
      if (n) { n.hold = e.anim; n.setAnim(e.anim); }
      e.dead = true; e.remove = true;
    },

    // ---- Morg: the first crossing plays the rope scene, later ones start the fight at once
    morgTrigger(w) {
      if (w.game.flags.morg_down) return;
      const m = w.findTag('morg');
      if (!m || m.aggro) return;
      if (!w.game.flags.seen_morg) w.startStory('c1_morg_intro');
      else this.startMorg(w);
    },
    startMorg(w) {
      const m = w.findTag('morg');
      if (!m || m.aggro) return;
      w.lock = this.arena(w);
      m.activate();
      w.setMusic('boss_beast', 0.8);
    },

    // ---- Raul
    raulTrigger(w) {
      if (w.game.flags.raul_down) return;
      const r = w.findTag('raul');
      if (!r || r.aggro) return;
      w.startStory(w.game.flags.seen_raul ? 'c1_raul_retry' : 'c1_raul_intro');
    },
    startRaul(w) {
      const r = w.findTag('raul');
      if (!r || r.aggro) return;
      w.lock = this.arena(w);
      r.activate();
      w.setMusic('boss_knight', 0.4);
    },
  };

  // ---------------------------------------------------------------- story props
  // weapon rack: {t:'rack', form:'long'|'great'|'rapier'} (drawn as a glinting item until it has art)
  BC.ENT.rack = function (world, sp, x, y) {
    const f = sp.form, W = BC.WEAPONS[f] || { name: f };
    return {
      world, pickup: true, rack: true, item: 'rack', form: f, b: new BC.Body(x, y, 12, 26), face: 1,
      sheet: sp.sheet || 'prop_rack', anim: f, animT: 0, reach: 24, verb: W.name + ' 들기', tag: sp.tag,
      interact() { world.startStory('c1_rack', { form: f, rack: this }); },
      tick() { this.animT++; },
    };
  };
  // something to look at: {t:'sign', story, verb, h (px)}
  BC.ENT.sign = function (world, sp, x, y) {
    return {
      world, trigger: true, sign: true, b: new BC.Body(x, y, sp.w || 14, sp.h || 30), face: 1,
      reach: sp.reach || 30, verb: sp.verb || '살펴보기', tag: sp.tag,
      interact() { world.startStory(sp.story, { sign: this }); },
      tick() { },
    };
  };

  const S = BC.STORY;
  const N = '';   // narration (no speaker)

  // ================================================================ PROLOGUE · 왕궁의 봄
  S.c1_open = [
    { letterbox: true, hud: false, flag: 'c1_open' },
    { cap: '프롤로그 · 왕궁의 봄', capT: 2800 },
    { walk: 'player', to: X(10), speed: 1.0, face: 1 },
    { face: 'cadet_run', dir: 'player' },
    { who: '후보생', say: '에른! 아직 회랑에 있었어?' },
    { who: '후보생', say: '로웬 경이 벌써 훈련장에 나와 계셔. 오늘 성벽 시험 전 마지막 점검이래!' },
    { walk: 'cadet_run', to: X(27), speed: 2.4, nowait: true },
    { who: '에른', say: '먼저 가! 금방 따라갈게.' },
    { wait: 500 },
    { remove: 'cadet_run' },
    { letterbox: false, hud: true },
    { do: w => C1.hint(w, 'move') },
  ];

  // ---- 훈련장
  S.c1_yard_rowen = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(13), speed: 1.2, face: 1 },
    { face: 'rowen', dir: 'player' },
    { anim: 'rowen', name: 'talk' },
    { who: '로웬', say: '왔구나. 회랑 계단은 또 세 칸씩 뛰어 올라왔고?' },
    { who: '에른', say: '두 칸씩이었어.' },
    { who: '로웬', say: '그래, 많이 컸네.' },
    { who: '로웬', say: '받침대에 직검, 대검, 세검이 있다. 오늘은 손에 맞는 걸 하나 골라.' },
    { who: '로웬', say: '구리 표적으로 감을 잡고, 후보생들이랑도 한 판씩 붙어 봐.' },
    { who: '로웬', say: '다 됐으면 대련장으로 와. 오늘은 내가 직접 상대해 주지.' },
    { anim: 'rowen', name: 'idle' },
    { letterbox: false, hud: true },
    { walk: 'rowen', to: X(47), speed: 1.5, nowait: true, free: true },
    { do: w => C1.hint(w, 'attack'), free: true },
  ];
  S.c1_rowen_yard2 = [{ who: '로웬', say: '검은 골랐어? 다 됐으면 대련장으로.' }];
  S.c1_rack = (st, ctx) => {
    const f = ctx.form, W = BC.WEAPONS[f];
    if (st.flags.form_chosen && st.prog.form === f) return [{ who: N, say: W.name + '. 이미 손에 익은 검이다.' }];
    const first = !st.flags.form_chosen;
    return [
      { who: N, say: W.name + ' — ' + W.desc },
      { do: w => C1.setForm(w, f) },
      { who: N, say: (BC.heroName ? BC.heroName(st) : '에른') + '은 ' + W.name + '을 집어 들었다. ' + FEEL[f] },
      first ? { do: w => C1.hint(w, 'form') } : null,
    ].filter(Boolean);
  };
  S.c1_target_note = [
    { who: N, say: '— 구리 자동 표적 —  가까이 서면 태엽이 감긴다.' },
    { who: N, say: '두 바퀴 돈 뒤에는 자물쇠가 드러나니, 그때 몰아칠 것. (옆 손잡이를 내리면 멈춤)' },
  ];
  S.c1_cadet_a = [
    { who: '후보생', say: '로웬 경 대련은 아무도 단번에 못 넘겼대. 난 세 번 졌어.' },
    { who: '후보생', say: '어깨를 봐. 칼보다 어깨가 먼저 움직이거든.' },
  ];
  S.c1_cadet_b = [{ who: '후보생', say: '성벽 시험 붙으면 회색문 수비대로 간대. 요즘 그쪽이 시끄럽다던데.' }];

  // ---- 대련장
  S.c1_spar_noform = [{ who: '로웬', say: '빈손으로 대련하자고? 받침대에서 검부터 골라 와.' }];
  S.c1_spar_intro = st => [
    { letterbox: true, hud: false },
    { face: 'rowen', dir: 'player' },
    st.flags.spar_tries ? { who: '로웬', say: '다시 한 번? 좋지.' } : { who: '로웬', say: '규칙은 하나. 쓰러지기 전에 멈춘다.' },
    st.flags.spar_tries ? null : { who: '로웬', say: '막든 피하든 베든 상관없어. 네 검을 보여 줘.' },
    { walk: 'player', to: X(22), speed: 1.3, face: 1 },
    { face: 'rowen', dir: 'player' },
    { anim: 'rowen', name: 'salute', wait: 700 },
    { who: '로웬', say: '...간다.' },
    { letterbox: false, hud: true },
    { do: w => C1.startSpar(w) },
  ].filter(Boolean);
  S.c1_spar_lose = (st, ctx) => {
    const n = st.flags.spar_losses = (st.flags.spar_losses || 0) + 1;
    const lines = n === 1 ? ['거기까지. 발이 먼저 무너졌어.', '숨 고르고. 다시 간다.']
      : n === 2 ? ['멈춰. ...그래도 아까보단 오래 버텼다.']
        : ['한 번 더. 이번엔 내 어깨를 봐. 칼보다 먼저 움직인다.'];
    return [{ letterbox: true }]
      .concat(lines.map(l => ({ who: '로웬', say: l })))
      .concat([{ do: () => ctx.boss && ctx.boss.resetSpar() }, { letterbox: false }]);
  };
  S.c1_spar_win = [
    { letterbox: true, hud: false },
    { wait: 700 },
    { who: '로웬', say: '...졌다, 졌어.' },
    { do: w => C1.rowenToNpc(w) },
    { anim: 'rowen', name: 'idle' },
    { face: 'rowen', dir: 'player' },
    { who: '로웬', say: '발 디딤이 한결 나아졌네. 처음 왔을 땐 검보다 발이 먼저 넘어지더니.' },
    { who: '에른', say: '그 얘기는 이제 그만 좀 해.' },
    { who: '로웬', say: '평생 할 거다.' },
    { anim: 'rowen', name: 'talk' },
    { who: '로웬', say: '가 봐. 오늘 폐하께서 안뜰을 지나신다더라.' },
    { who: '로웬', say: '후보생이 늦으면 혼나는 건 교관이야. 알지?' },
    { anim: 'rowen', name: 'idle' },
    { letterbox: false, hud: true },
  ];
  S.c1_rowen_after = [{ who: '로웬', say: '안뜰은 저쪽이다. 영웅상 앞에서 넋 놓고 서 있지 말고.' }];
  S.c1_ring_gate = [{ who: '경비병', say: '대련이 끝나기 전엔 못 지나가네, 후보생.' }];
  S.c1_ring_guard = st => [{ who: '경비병', say: st.flags.spar_won ? '잘 싸웠네. 안뜰로 가 보게.' : '대련 중엔 문을 닫아 두는 게 규칙이네.' }];

  // ---- 왕궁 안뜰
  S.c1_statue = [
    { who: N, say: '첫 용사의 상. 검끝을 땅에 대고, 왼손을 가슴에 얹은 채 고개를 숙였다.' },
    { who: N, say: "새벽도 사람들은 이 자세를 '첫 서약'이라 부른다." },
    { who: '에른', say: '...왜 고개를 숙인 모습으로 남겼을까.' },
  ];
  S.c1_mural = [
    { who: N, say: '오래된 벽화. 늙은 왕이 성배를 받쳐 들고, 성배의 빛이 어린 왕자의 이마로 흘러든다.' },
    { who: N, say: '성배 아래에는 거꾸로 선 도시가 그려져 있다. 지붕도 탑도 모두 아래를 향했다.' },
    { who: N, say: '명판: 「선왕의 축복과 지하의 마왕 봉인」' },
    { who: '에른', say: '...학당에서 배운 그대로네. 축복과 봉인.' },
  ];
  S.c1_royal = [
    { letterbox: true, hud: false, music: 'ceremony', fade: 1 },
    { walk: 'player', to: X(34), speed: 1.0, face: 1 },
    { who: '근위병', say: '폐하께서 납시오!' },
    { do: w => { for (const [tag, x] of [['alder', 53], ['elian', 52]]) { const e = w.findTag(tag); if (e) { e.b.x = X(x); e.hidden = false; } } } },
    { cam: 'alder', k: 0.05 },
    { walk: 'elian', to: X(45), speed: 0.8, nowait: true },
    { walk: 'alder', to: X(47), speed: 0.7 },
    { face: 'alder', dir: -1 }, { face: 'elian', dir: -1 },
    { anim: 'alder', name: 'raise_hand' },
    { who: '알데르 왕', say: '새벽도의 백성들이여.' },
    { who: '알데르 왕', say: '회색문 너머의 소란은 곧 가라앉을 것이다. 왕국은 누구도 버리지 않는다.' },
    { anim: 'alder', name: 'idle' },
    { who: '엘리안 왕자', say: '그리고 오늘 성벽 시험을 치르는 후보생들에게는... 음,' },
    { who: '엘리안 왕자', say: '아, 이건 시험이 끝난 뒤에 할 말이었죠. 죄송합니다, 아버지.' },
    { anim: 'elian', name: 'bow', wait: 500 },
    { who: '알데르 왕', say: '...계속하거라.' },
    { anim: 'elian', name: 'idle' },
    { who: '엘리안 왕자', say: '모두 무사히 돌아오길 바랍니다. 진심으로요.' },
    { walk: 'alder', to: X(53), speed: 0.7, nowait: true },
    { walk: 'elian', to: X(53), speed: 0.8 },
    { do: w => { for (const tag of ['alder', 'elian']) { const e = w.findTag(tag); if (e) { e.dead = true; e.remove = true; } } } },
    { cam: null, music: 'room', fade: 2 },
    { letterbox: false, hud: true },
  ];
  S.c1_court_guard = st => [{ who: '근위병', say: st.flags.seen_royal ? '후보생, 시험 잘 치르게.' : '물러서시오. 폐하께서 곧 나오신다.' }];
  S.c1_court_oldman = [
    { who: '노인', say: '저 영웅상 말이오. 내 할아버지 때도 저 자세 그대로였소.' },
    { who: '노인', say: '비가 오나 눈이 오나, 고개 한 번 안 드는 양반이지.' },
  ];
  S.c1_court_woman = [{ who: '시민', say: '오늘 폐하께서 발코니에 나오신대요. 자리를 맡아 둬야지.' }];
  S.c1_court_woman2 = [{ who: '시민', say: '왕자님은 늘 한 박자 늦으셔. 그래도 저 말씀만은 진심이야.' }];
  S.c1_court_child = [
    { who: '아이', say: '기사님! 그 검 진짜예요? 만져 봐도 돼요?' },
    { who: '에른', say: '날은 만지지 마. 손잡이만.' },
  ];

  // ---- 새벽도 시장
  S.c1_bread = (st, ctx) => {
    if (st.flags.bread_done) return [{ who: '빵집 주인', say: '갓 구운 빵 냄새가 회색문까지 간다더군. 다들 무사해야 할 텐데.' }];
    const coin = (st.prog.coin || 0) >= 1;
    return [
      { letterbox: true },
      { face: 'child', dir: 'baker' },
      { who: '아이', say: '빵... 하나만 주세요. 내일 꼭 갚을게요.' },
      { who: '빵집 주인', say: '외상은 안 된다니까. 동전 한 닢이면 되는데.' },
      { face: 'player', dir: 'baker' },
    ].concat(coin ? [
      { do: w => { w.game.prog.coin -= 1; } },
      { who: N, say: '에른은 동전 한 닢을 건넸다.' },
      { who: '빵집 주인', say: '...운 좋은 날이구나, 꼬마야.' },
    ] : [
      { who: '에른', say: '...지금은 가진 게 없어요.' },
      { who: '빵집 주인', say: '에휴. 됐다, 오늘은 기사 후보님 얼굴 봐서 달아 두지.' },
    ]).concat([
      { face: 'child', dir: 'player' },
      { who: '아이', say: '고맙습니다!' },
      { flag: 'bread_done' },
      { walk: 'child', dx: -260, speed: 2.2, nowait: true },
      { wait: 700 },
      { letterbox: false },
    ]);
  };
  S.c1_mason = [{ who: '석공', say: '금 간 데가 어제보다 늘었어. 회색문 쪽이 시끄러우니 손이 모자라.' }];
  S.c1_worker = [
    { who: '일꾼', say: '밧줄 당겨! 하나, 둘—' },
    { who: '일꾼', say: '아, 후보생님. 거기 서 계시면 돌 떨어집니다!' },
  ];
  S.c1_worker2 = [{ who: '일꾼', say: '위는 내가 볼 테니 아래나 잘 잡아!' }];
  S.c1_clerk = [
    { who: '서기', say: '이름, 고향, 식구 수. 천천히 말하시오.' },
    { who: '서기', say: '줄은 길어도 다 들어갈 수 있소. 새벽도는 문을 닫지 않으니까.' },
  ];
  S.c1_refugee_a = [{ who: '피난민', say: '회색문 밖 마을에서 왔어요. 수레는 성문 앞에 두고 몸만...' }];
  S.c1_refugee_b = [{ who: '피난민', say: '등록하면 배급표를 준다더군. 해 지기 전에만 받으면 된대.' }];
  S.c1_refugee_c = [{ who: '피난민', say: '애 아버지가 아직 회색문 쪽에 있어요. 수비대랑 같이 있다고만...' }];
  S.c1_gearcheck_a = [{ who: '수비병', say: '끈 조여! 방패 끈이 헐거우면 첫 방에 날아간다.' }];
  S.c1_gearcheck_b = [{ who: '수비병', say: '후보생인가? 오늘이 성벽 시험이라지. 행운을 비네.' }];

  // ---- 성문 광장: the call
  S.c1_square_woman = st => [{ who: '시민', say: st.flags.c1_call ? '회색문이라니... 우리 오빠가 거기 있어요.' : '오늘은 종이 왜 이렇게 이르게 울리지...' }];
  S.c1_gate_guard = [{ who: '성문 경비병', say: '시험 날이라 바깥 문은 닫혀 있네. 볼일은 내일 보게.' }];
  S.c1_gate_guard2 = [{ who: '성문 경비병', say: '길은 열어 뒀네. 몸조심하게, 후보생.' }];
  S.c1_gate_closed = S.c1_gate_guard;
  S.c1_call = [
    { letterbox: true, hud: false, music: null, fade: 1.2 },
    { do: w => w.event('bell', { x: X(5), y: 80 }) },
    { wait: 1000 },
    { spawn: { t: 'npc', sheet: 'npc_guard', tag: 'messenger', name: '전령', x: 44, y: 13, face: -1, talk: 'c1_messenger' } },   // through the postern door (ring_door prop)
    { sfx: 'door_slam' },
    { walk: 'messenger', to: X(24), speed: 2.6 },
    { face: 'player', dir: 'messenger' },
    { who: '전령', say: '회색문이 뚫렸습니다! 피난 수레가 성문 앞에 갇혔어요!' },
    { who: '성문 경비병', say: '수비대는 뭘 하고 있나!' },
    { who: '전령', say: '점거군이 군량고를 쥐고 길을 막았습니다. 거대한 짐승까지 끌고 와서...' },
    { spawn: { t: 'npc', sheet: 'rowen', tag: 'rowen', name: '로웬', x: 1, y: 13, face: 1, talk: 'c1_rowen_send' } },
    { walk: 'rowen', to: X(15), speed: 2.2 },
    { who: '로웬', say: '...성벽 시험은 미뤄야겠군.' },
    { face: 'player', dir: 'rowen' },
    { face: 'rowen', dir: 'player' },
    { who: '로웬', say: '에른. 먼저 가서 피난민 길부터 열어. 넌 발이 빠르니까.' },
    { who: '에른', say: '로웬은?' },
    { who: '로웬', say: '안쪽 사람들 정리하고 바로 따라간다.' },
    { who: '로웬', say: '무리하지 마. 기사단 망토는 아직 내 거니까.' },
    { flag: 'c1_depart' },
    { who: '성문 경비병', say: '성문을 열어라!' },
    { do: w => w.event('gate_open', { x: X(44), y: 13 * T }) },
    { music: 'grey_gate', fade: 2 },
    { letterbox: false, hud: true },
  ];
  S.c1_rowen_send = [
    { who: '로웬', say: '어서 가. 회색문 수비대가 기다린다.' },
    { who: '로웬', say: '...발은 내가 가르친 대로. 알지?' },
  ];
  S.c1_messenger = [{ who: '전령', say: '수비병들이 아직 버티고 있습니다. 서둘러 주십시오!' }];

  // ================================================================ CHAPTER 1 · 회색문 수복
  S.c1_ch1_title = [
    { letterbox: true, hud: false, flag: 'ch1_title' },
    { cap: '1장 · 회색문 수복', capT: 3000 },
    { letterbox: false, hud: true },
    { do: w => C1.hint(w, 'rest'), free: true },
  ];
  S.c1_road_ref_a = [{ who: '피난민', say: '성문 앞에 수레가 줄줄이 묶였어요. 짐승이... 커다란 짐승이 길을 막고 있어요.' }];
  S.c1_road_ref_b = [{ who: '피난민', say: '탈주병들이 배급 자루를 털어 가요. 아이들 몫까지 전부...' }];
  S.c1_road_victim = (st, ctx) => {
    const w = ctx.npc && ctx.npc.world;
    const d = w && w.findTag('deserter1');
    if (d && !d.dead && d.state !== 'dead') return [{ who: '피난민', say: '사, 살려 주세요...' }];
    return [
      { who: '피난민', say: '고, 고맙습니다... 급료가 끊겼다면서 애들 배급까지 빼앗아 갔어요.' },
      { who: '피난민', say: '회색문까지 가시려면 참호를 지나야 해요. 창잡이들이 울타리를 쥐고 있어요.' },
    ];
  };
  S.c1_kennel_soldier = [
    { who: '부상병', say: '개들 조심해. 한 놈이 덤비면 다른 놈은 기다렸다가 번갈아 와.' },
    { who: '부상병', say: '돌진하고 나면 갑옷을 질질 끌면서 멈추더라. 그때가 기회야.' },
  ];
  S.c1_culvert_soldier = [
    { who: '수비병', say: '이 앞이 성문 도로다. 모르그가 수레 행렬을 막고 있어.' },
    { who: '수비병', say: '벽에 들이받게 만들어. 머리를 쇠마구로 묶어 놔서, 벽에 박으면 한참 못 일어나.' },
  ];

  // ---- 성문 도로: Morg
  S.c1_gate_arrive = [
    { letterbox: true, hud: false, flag: 'seen_gate' },
    { walk: 'player', to: X(11), speed: 1.1, face: 1 },
    { face: 'sgt', dir: 'player' },
    { who: '수비병', say: '후보생? 하필 지금... 아니, 잘 왔다.' },
    { cam: 'morg', k: 0.05 },
    { wait: 700 },
    { who: '수비병', say: '모르그다. 점거군이 길들인 공성수지. 수레가 전부 저 녀석 너머에 묶여 있다.' },
    { who: '수비병', say: '머리에 쇠마구를 씌워 놨어. 돌진하다 벽에 박으면 한동안 못 일어난다.' },
    { cam: null },
    { who: '피난민', say: '제발... 아이들이 수레에 있어요.' },
    { letterbox: false, hud: true },
  ];
  S.c1_sgt = [{ who: '수비병', say: '벽 쪽으로 유인해. 돌진이 벽에 박히면 그때 몰아쳐.' }];
  S.c1_sgt_after = [{ who: '수비병', say: '성루로 올라가. 지휘관 놈이 아직 깃발을 쥐고 있어.' }];
  S.c1_gate_ref = [{ who: '피난민', say: '제발... 아이들이 수레에 있어요.' }];
  S.c1_morg_intro = [
    { letterbox: true, hud: false, flag: 'seen_morg' },
    { cam: 'morg', k: 0.07 },
    { wait: 500 },
    { do: w => { const m = w.findTag('morg'); if (m) w.event('rattle', { who: m, x: m.b.x, y: m.b.y - 60 }); } },
    { anim: 'morg', name: 'roar', shake: [3, 30] },
    { do: w => { const m = w.findTag('morg'); if (m) w.event('roar', { who: m, x: m.b.x + m.face * 80, y: m.b.y - 70 }); } },
    { wait: 900 },
    { who: '수비병', say: '끈이 끊어졌다! 물러서!' },
    { cam: null, letterbox: false, hud: true },
    { do: w => C1.startMorg(w) },
  ];
  S.c1_morg_down = [
    { letterbox: true, hud: false, music: null, fade: 1.5 },
    { wait: 1400 },
    { who: '수비병', say: '...쓰러졌다! 수레를 밀어! 어서!' },
    { music: 'grey_gate', fade: 2 },
    { walk: 'ref1', to: X(72), speed: 1.5, nowait: true },
    { walk: 'ref2', to: X(72), speed: 1.3, nowait: true },
    { walk: 'ref3', to: X(72), speed: 1.7, nowait: true },
    { wait: 1000 },
    { who: '피난민', say: '고맙습니다, 기사님! 고맙습니다!' },
    { who: '에른', say: '아직 기사는 아니에요.' },
    { walk: 'sgt', dx: 90, speed: 1.4 },
    { who: '수비병', say: '성루로 올라가. 지휘관 놈이 아직 깃발을 쥐고 있다. 저 깃발이 내려가야 성문이 열려.' },
    { letterbox: false, hud: true },
  ];

  // ---- 성루 꼭대기: Raul
  S.c1_raul_intro = [
    { letterbox: true, hud: false, music: null, fade: 1, flag: 'seen_raul' },
    { walk: 'player', to: X(13), speed: 1.0, face: 1 },
    { cam: 'raul', k: 0.05 },
    { wait: 900 },
    { face: 'raul', dir: 'player' },
    { anim: 'raul', name: 'salute', wait: 900 },
    { who: '라울', say: '성문은 내주지 않는다.' },
    { who: '에른', say: '피난민만 지나가게 해 줘. 그러면 싸울 이유도—' },
    { anim: 'raul', name: 'idle' },
    { who: '라울', say: '...검을 들어라.' },
    { cam: null },
    { do: w => w.event('door', { slam: true, x: X(2), y: 13 * T }) },
    { letterbox: false, hud: true },
    { do: w => C1.startRaul(w) },
  ];
  S.c1_raul_retry = [
    { letterbox: true, hud: false },
    { face: 'raul', dir: 'player' },
    { who: '라울', say: '...다시 왔군.' },
    { do: w => w.event('door', { slam: true, x: X(2), y: 13 * T }) },
    { letterbox: false, hud: true },
    { do: w => C1.startRaul(w) },
  ];
  S.c1_raul_down = (st, ctx) => [
    { letterbox: true, hud: false, music: 'grief', fade: 1.5 },
    { wait: 1200 },
    ctx && ctx.knotX != null ? { walk: 'player', to: ctx.knotX - 12, speed: 0.9 } : null,
    { anim: 'player', name: 'kneel', wait: 700 },
    { do: w => { const k = w.findTag('knot'); if (k) w.take(k); } },
    { do: w => {   // the knot (spawned without a tag) and his house crest: chapter 7's Garrick knows both
      const k = w.ents.find(e => e.pickup && !e.dead && e.item === 'raul_knot'); if (k) w.take(k);
      const pr = w.game.prog; pr.items = pr.items || {};
      if (!pr.items.raul_crest) { pr.items.raul_crest = 1; w.event('pickup', { item: 'raul_crest', amount: 1, x: w.player.b.x, y: w.player.b.y - 30, name: '라울의 가문 문장' }); }
    } },
    { wait: 500 },
    { who: '에른', say: '...방금 그 자세. 왕국 기사들의 경례였어.' },
    { who: '에른', say: '어디서 배운 거지?' },
    { anim: 'player', name: 'idle', wait: 400 },
    { who: '수비병', say: '깃발이 내려갔다! 성문을 열어라!' },
    { do: w => w.event('gate_open', { x: w.player.b.x, y: w.player.b.y }) },
    { letterbox: false, hud: true, music: 'grey_gate', fade: 2 },
  ].filter(Boolean);

  // ---- 회색문 안뜰: the end of chapter 1
  S.c1_return = [
    { letterbox: true, hud: false, music: 'return_triumph', fade: 1 },
    { walk: 'player', to: X(26), speed: 1.0, face: 1 },
    { anim: 'sol1', name: 'cheer' }, { anim: 'sol2', name: 'cheer' },
    { face: 'captain', dir: 'player' },
    { who: '수비대장', say: '후보생 에른. 회색문 수비대를 대신해 감사하오.' },
    { who: '수비대장', say: '방금 왕궁에서 전령이 왔소. 성검 수여식을 앞당긴다는군.' },
    { who: '수비대장', say: '로웬 경이 추천서를 올렸다던데. ...축하하오, 기사 에른.' },
    { who: '에른', say: '...아직 실감이 안 나요.' },
    { face: 'player', dir: -1 },
    { wait: 900 },
    { cap: '1장 · 회색문 수복 — 끝', capT: 3200 },
    { flag: 'c1_done', do: w => { if (w.game.saveNow) w.game.saveNow(); } },
    { do: w => { if (BC.STORY.c2_travel) w.startStory('c2_travel'); } },   // chapter 2 (story_c2.js)
    { face: 'player', dir: 1 },
    { letterbox: false, hud: true },
  ];
  S.c1_captain = S.c1_captain_after = st => st.flags.sword_granted
    ? [{ who: '수비대장', say: '기사 에른. 회색문은 우리가 지키겠소. 홍로성 쪽을 부탁하오.' }]
    : [{ who: '수비대장', say: '성검 수여식은 왕궁 안뜰에서 열린다오. 왕도로 가는 수레가 문 앞에 있소.' }];
  S.c1_inner_soldier = [{ who: '수비병', say: '깃발이 내려가자마자 저놈들 다 흩어졌어. 후보생 덕이야!' }];
  S.c1_inner_ref = [{ who: '피난민', say: '덕분에 살았어요. 수레도, 아이들도 전부요.' }];
  S.c1_inner_child = st => (st.prog.items && st.prog.items.raul_knot)
    ? [{ who: '아이', say: '기사님, 그 끈은 뭐예요? 예쁘다.' }, { who: '에른', say: '...나도 잘 몰라.' }]
    : [{ who: '아이', say: '기사님이다! 진짜 기사님이다!' }];
})(typeof window !== 'undefined' ? window : globalThis);
