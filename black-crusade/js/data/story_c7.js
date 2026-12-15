/* Cycle 1 · chapter 7 "잿빛 성채": the citadel with its walls hanging in the air, the garrison that kept
   standing (hounds, heel spears, ration shields, wall archers, ash runners), the shell shaft and its winch,
   the barracks (ration bundles nobody took), the drill yard's lockdown, the kennel, the broken rampart, the
   chapel (the same knot on every cord, one empty place: 「라울」), the command post (Garrick's order for the
   Grey Gate), Garrick (js/sim/boss_garrick.js), the gallows, the chapter end. Rooms: js/data/rooms/c7.js.
   Helpers: BC.C7S.
   Garrick: the hall's trigger plays BC.C7.onGarrickIntro (set here). When Erne carries Raul's sword cord
   (prog.items.raul_knot, chapter 1) or his house crest (prog.items.raul_crest), carried or not, Garrick
   bows his head over it, asks where it came from, and lifts his sword into his guard (the 'recognise' pose,
   held, flag c7_knot_seen); in his last phase he then says Raul's line once. Without either the intro is
   neutral. He dies in the kingdom's old salute (the pose of the palace statue): Erne cannot tell what it
   means; nothing is explained. His orders for the Grey Gate stay on the command-post table.
   Chapter 6 hands over with C2.travel('c7_terrace', {door: '1'}, [['7장 · 잿빛 성채', 3200]]) (or
   startStory('c7_travel')); the arrival skips the card when that caption was just shown.
   The end hands over to c8_roof (door '1') when it exists, else the "준비 중" card and the title. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';   // narration
  const C2 = () => BC.C2;

  // one-line tips (toasts; shown once per save, flag tip_c7_<key>)
  const TIPS = {
    hound: '사역견은 두 번 짖은 뒤 곧장 달려든다',
    spear: '창병은 등 뒤에 벽이 있으면 벽을 차고 뛰어 내리찍는다',
    shield: '방패병은 정면을 막는다 — 돌아서는 게 느리니 등 뒤를 노려라',
    archer: '시위수의 화살은 곧게만 난다 — 성가퀴 뒤로 숨어라',
    runner: '전령은 동료를 깨우러 달린다 — 가는 길에 베면 멈춘다',
  };

  // ---------------------------------------------------------------- view-only helpers (no-ops headless)
  const sfx = (id, o) => { const A = BC.audio; if (A && A.sfx) A.sfx(id, Object.assign({ jitter: 0, force: true }, o || {})); };
  const busy = () => { const ui = BC.C1 && BC.C1.ui(); return !!(ui && ui.story); };
  const cardShown = () => { const ui = BC.C1 && BC.C1.ui(); const t = ui && ui.caption && ui.caption.text; return typeof t === 'string' && t.indexOf('7장') === 0; };
  // what Erne carries of Raul's ('knot' first: it is what hangs at his belt)
  const relic = st => { const it = (st && st.prog && st.prog.items) || {}; return it.raul_knot ? 'knot' : it.raul_crest ? 'crest' : null; };

  const C7S = BC.C7S = {
    TIPS, X, relic,
    // per-room state (call from onEnter); scenes queued with later() start once nothing else is playing
    enter(w) {
      w.c7q = []; w.c7 = { downT: 0 }; w.c7pin = null;
      const f = w.game.flags;
      if (w.room.id === 'c7_hall' && f.garrick_down && !f.c7_garrick_done) f.c7_garrick_done = true;   // his scene was cut short (reload)
    },
    later(w, id, ctx) { (w.c7q = w.c7q || []).push([id, ctx || {}, w.room.id]); },
    tick(w) {
      const q = w.c7q;
      if (!q || !q.length || w.roomT <= 2) return;
      if (q[0][2] !== w.room.id) { q.shift(); return; }
      const p = w.player;
      if (!p || p.state === 'dead' || !p.ctrl || w.cutscene || busy()) return;
      const [id, ctx] = q.shift();
      w.startStory(id, ctx);
    },
    tip(w, key) {
      const f = w.game.flags, k = 'tip_c7_' + key;
      if (f[k] || !TIPS[key]) return;
      f[k] = true;
      w.event('hint', { key: 'c7_' + key, text: TIPS[key] });
      if (BC.C1) BC.C1.toast(TIPS[key], 0xe6c065);
    },

    // ---- 수비대 막사: the drill yard locks while the knight is in it with the garrison up
    yardTick(w) {
      const f = w.game.flags, p = w.player, x0 = 37 * T, x1 = 70 * T;
      const inside = b => b.x > x0 && b.x < x1;
      const foes = w.ents.filter(e => e.enemy && !e.dead && e.state !== 'dead' && e.spec && e.spec.c7yard && inside(e.b));
      if (!f.c7_yard_lock) {
        if (f.c7_yard_done || p.state === 'dead' || w.cutscene || p.b.x < x0 + 20 || p.b.x > x1 - 20) return;
        if (!foes.some(e => e.aggro)) return;
        f.c7_yard_lock = true;
        w.setMusic(BC.MUSIC && BC.MUSIC.lockdown ? 'lockdown' : null, 0.5);
        for (let i = 0; i < 3; i++) w.event('sound', { id: 'bell_toll', x: (x0 + x1) / 2, opt: { vol: 0.55 - i * 0.12, rate: 1.2, delay: i * 0.45 } });
        w.event('shake', { mag: 1.2, t: 12 });
        return;
      }
      if (foes.length) return;
      delete f.c7_yard_lock;
      f.c7_yard_done = true;
      w.clearMusic(2.5);
    },

    // ---- 가릭의 대회랑: the held 'recognise' pose and his last phase
    hallTick(w) {
      const f = w.game.flags, c = w.c7 || (w.c7 = {});
      if (f.garrick_down && !f.c7_garrick_done && !w.cutscene && !busy() && ++c.downT > 600) f.c7_garrick_done = true;   // his scene never came
      const g = BC.C7 && BC.C7.garrick(w);
      if (!g) return;
      if (w.c7pin != null && g.anim === 'recognise' && g.animT > w.c7pin) g.animT = w.c7pin;   // head bowed, the sword still down
      if (g.state === 'salute' && !c.saluted) {
        c.saluted = true;
        if (w.game.flags.c7_knot_seen && g.say) g.say('...성문은 내주지 않는다.', 2600);
      }
    },
  };

  // ================================================================ Garrick's intro (boss_garrick.js calls this hook)
  BC.C7 = BC.C7 || {};
  BC.C7.onGarrickIntro = w => {
    if (!w.room || w.room.id !== 'c7_hall') { BC.C7.startGarrick(w); return; }   // the test arena: straight in
    w.startStory(w.game.flags.c7_garrick_seen ? 'c7_garrick_retry' : 'c7_garrick_intro');
  };

  // ================================================================ arrival
  S.c7_travel = () => [{ flag: 'c7_title' }].concat(C2().travel('c7_terrace', { door: '1' }, [['7장 · 잿빛 성채', 3200]]), [{ letterbox: false, hud: true }]);
  S.c7_arrive = st => {
    const steps = [{ letterbox: true, hud: false, flag: 'c7_arrived', do: w => { w.game.chapter = Math.max(w.game.chapter || 0, 7); } }];
    if (!st.flags.c7_title && !cardShown()) steps.push({ cap: '7장 · 잿빛 성채', capT: 3000 });
    steps.push(
      { flag: 'c7_title', face: 'player', dir: 1, wait: 700 },
      { walk: 'player', to: X(11), speed: 0.9, face: 1 },
      { who: N, say: '해가 들지 않는 성채. 재가 눈처럼 내린다.' },
      { who: N, say: '성벽 몇 조각이 땅에서 떨어져 나와 허공에 떠 있다.' },
      { who: '에른', say: '...성벽이 떠 있어.' },
      { do: () => { sfx('dog_bark', { vol: 0.4, pan: 0.6 }); sfx('dog_bark_2', { vol: 0.32, pan: 0.75, delay: 0.5 }); }, wait: 1300 },
      { who: '에른', say: '원정대가 지나갈 길이야. 먼저 뚫어 둬야 해.' },
      { do: w => { const g = w.game; g.respawn = { room: 'c7_terrace', x: X(4), y: 20 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
      { letterbox: false, hud: true },
    );
    return steps;
  };
  S.c7_relief = [
    { who: N, say: '닳은 부조. 검 한 자루를 두 짐승이 받치고 있다.' },
    { who: '에른', say: '...어디서 본 것 같은데.' },
  ];

  // ================================================================ 포탄 승강로
  S.c7_lift_plate = [
    { who: N, say: '승강기 발판에 글자가 새겨져 있다. 「포탄 전용」.' },
    { who: N, say: '그 아래, 누군가 칼끝으로 긁어 써 놓았다. 「부상병도」.' },
  ];
  S.c7_winch = [{ who: N, say: '권양기가 삐걱이며 돈다. 비스듬한 줄이 팽팽해진다.' }];
  S.c7_winch_still = [{ who: N, say: '발판이 꿈쩍도 않는다. 줄이 늘어져 있다.' }];

  // ================================================================ 수비대 막사 · 사역견 우리
  S.c7_rations = [
    { who: N, say: '배급 상자. 꾸러미마다 이름이 적혀 있다.' },
    { who: N, say: '아무도 가져가지 않았다.' },
  ];
  S.c7_whistle = [{ who: N, say: '벽 고리에 개 부리는 호각이 걸려 있다. 먼지가 두껍게 앉았다.' }];

  // ================================================================ 서쪽 성벽길 · 수비대 예배당
  S.c7_spears = st => {
    const steps = [
      { who: N, say: '창걸이마다 칼끈이 같은 매듭으로 묶여 있다.' },
      { who: N, say: '한 자리가 비어 있다. 이름패에는 「라울」.' },
    ];
    if (relic(st) === 'knot') steps.push({ who: '에른', say: '...회색문에서 주운 칼끈과 같은 매듭이야.' });
    return steps;
  };
  S.c7_orders = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(115), speed: 0.9, face: 1 },
    { who: N, say: '지휘소. 상자 위에 지도가 펼쳐져 있다. 왕국 쪽 길목마다 핀이 꽂혀 있다.' },
    { who: N, say: '핀 하나에 명령서가 꿰여 있다. 「회색문을 막아라. 한 사람도 지나가게 하지 마라. — 가릭」' },
    { who: '에른', say: '...피난 수레가 막혀 있던 그 문.' },
    { letterbox: false, hud: true },
  ];

  // ================================================================ 가릭의 대회랑
  S.c7_garrick_intro = st => {
    const it = relic(st);
    const steps = [
      { letterbox: true, hud: false, flag: 'c7_garrick_seen' },
      { music: null, fade: 1.5 },
      { walk: 'player', to: X(14), speed: 0.9, face: 1 },
      { cam: 'garrick', k: 0.05 },
      { wait: 700 },
      { who: N, say: '회랑 한가운데, 기사 하나가 검끝을 바닥에 세우고 서 있다. 등 뒤로 성문이 닫혀 있다.' },
      { who: '가릭', say: '...문장 없는 기사로군.' },
      { who: '가릭', say: '이 성채는 닫혔다. 돌아가라.' },
      { who: '에른', say: '이 길 끝까지 가야 해. 비켜 줘.' },
      { who: '가릭', say: '회색문으로 내려간 부대도 그렇게 말하고 떠났다.' },
      { who: '가릭', say: '아무도 돌아오지 않았다.' },
    ];
    if (it) steps.push(
      { anim: 'garrick', name: 'recognise', do: w => { w.c7pin = 80; } },
      { wait: 1100 },
      { who: N, say: '가릭의 투구가 천천히 기운다. 시선이 에른의 허리춤에 멎었다.' },
      { who: '가릭', say: it === 'knot' ? '...그 칼끈.' : '...그 문장.' },
      { who: '가릭', say: '어디서 났나.' },
      { who: '에른', say: '회색문 성루에서. 깃발을 지키던 기사의 것이야.' },
      { wait: 1500 },
      { flag: 'c7_knot_seen', do: w => { w.c7pin = null; }, wait: 1700 },   // the sword comes up into his guard
    );
    else steps.push({ who: '가릭', say: '...검을 들어라.' });
    steps.push(
      { cam: null },
      { letterbox: false, hud: true },
      { do: w => BC.C7.startGarrick(w) },
    );
    return steps;
  };
  S.c7_garrick_retry = [
    { letterbox: true, hud: false },
    { cam: 'garrick', k: 0.06 },
    { who: '가릭', say: '...다시 왔나.' },
    { cam: null },
    { letterbox: false, hud: true },
    { do: w => BC.C7.startGarrick(w) },
  ];
  // he kneels in the old salute and stays so; Erne cannot tell what it means
  S.c7_garrick_down = (st, ctx) => {
    const w = BC.game && BC.game.world;
    if (!w || !w.room || w.room.id !== 'c7_hall') return [];   // the test arena has no scene
    const g = (ctx && ctx.boss) || (BC.C7.garrick && BC.C7.garrick(w)), p = w.player;
    const steps = [
      { letterbox: true, hud: false },
      { music: 'grief', fade: 2.5 },
      { wait: 700 },
      { cam: 'garrick', k: 0.05 },
    ];
    if (g && p) {
      const side = p.b.x < g.b.x ? -1 : 1, d = Math.abs(p.b.x - g.b.x);
      if (d > 60) steps.push({ walk: 'player', to: BC.clamp(g.b.x + side * 46, X(13), X(57)), speed: 0.8 });
      steps.push({ face: 'player', dir: 'garrick' });
    }
    steps.push(
      { wait: 600 },
      { who: N, say: '가릭은 한쪽 무릎을 꿇은 채 멈췄다. 검끝은 바닥에, 왼손은 가슴에. 고개는 숙였다.' },
      { wait: 500 },
      { who: '에른', say: '...왕궁 안뜰의 상과 같은 자세야.' },
      { wait: 900 },
      { who: '에른', say: '어디서 배운 거지.' },
      { wait: 1100 },
      { who: N, say: '대답은 없다.' },
      { cam: null },
      { flag: 'c7_garrick_done', do: w => { const gm = w.game; gm.respawn = { room: 'c7_hall', x: X(5), y: 12 * T, face: 1 }; if (gm.saveNow) gm.saveNow(); } },
      { letterbox: false, hud: true },
    );
    return steps;
  };

  // ================================================================ 북쪽 성문 · the chapter end
  S.c7_gibbet = [
    { who: N, say: '처형대 기둥마다 박차가 걸려 있다. 왕국 기병의 박차다.' },
  ];
  S.c7_end = () => {
    const steps = [
      { letterbox: true, hud: false },
      { walk: 'player', to: X(77), speed: 1.0, face: 1 },
      { wait: 600 },
      { who: N, say: '성문 너머, 잿빛 하늘 아래 궁 하나가 서 있다. 어딘가 낯익은 모양이다.' },
      { who: '에른', say: '...저기야.' },
      { do: w => w.setMusic(null, 2.5) },
      { walk: 'player', to: X(81), speed: 0.9, nowait: true },
      { fade: 'out', t: 1400 },
      { cap: '7장 · 잿빛 성채 — 끝', capT: 3200 },
      { flag: 'c7_done', do: w => { const g = w.game; g.chapter = Math.max(g.chapter || 0, 8); g.respawn = { room: 'c7_exit', x: X(70), y: 16 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    ];
    if (BC.ROOMS.c8_roof) steps.push(...C2().travel('c8_roof', { door: '1' }, [['8장 · 대칭 왕궁과 검은 왕', 3200]]).slice(1), { letterbox: false, hud: true });
    else steps.push(
      { cap: '8장 · 대칭 왕궁과 검은 왕 — 준비 중', capT: 3600 },
      { do: (w, ui) => { if (w.game.saveNow) w.game.saveNow(); if (ui && ui.toTitle) ui.toTitle(); } },
    );
    return steps;
  };
})(typeof window !== 'undefined' ? window : globalThis);
