/* Cycle 1 · chapter 4 "도종 수도원과 첫 경계": the pilgrim road to the bell monastery, the monks, the catacomb
   (the emblem upright and upside down, old burial customs: shown, never explained), the bell tower, the
   watchers who open the boundary gate, the mirror threshold: a pack of border creatures, then Karden drops in
   (survival, js/sim/boss_karden.js) and leaves for the rescue bell of the 잔세 refuge; the wanderer (Azel)
   gives first aid and explains nothing. Rooms: js/data/rooms/c4.js. Helpers: BC.C4S.
   Chapter 3 hands over with C2.travel('c4_cliff', {door: '1'}, [['4장 · 도종 수도원과 첫 경계', 3200]]) (or
   startStory('c4_travel')); the arrival scene skips the card when that caption was just shown.
   The end hands over to c5_threshold (door '1') when it exists, else the "준비 중" card and the title. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';   // narration
  const C2 = () => BC.C2;
  // music: a story step may say { music: id|null|'room', fade: seconds } (numeric fade = music fade; fade 'out'/'in' = camera fade)

  // one-line tips (toasts; shown once per save, flag tip_c4_<key>)
  const TIPS = {
    ram: '뿔양은 돌진하다 벽에 박으면 한동안 비틀거린다',
    swift: '은날개는 두 번 날고 나면 낮은 담에 내려앉아 쉰다',
    robber: '도굴꾼은 정면에서 연달아 치면 등짐을 내려놓는다',
    lantern: '등롱을 다시 켜는 순간에는 방패가 없다 — 그때 쳐라',
    bell: '종을 치면 쇠살문이 열리고, 은날개는 날개를 접는다',
    scratch: '거울 긁개는 껍질을 세운 뒤 달려든다 — 빗나가면 벽으로 달아난다',
  };

  // ---------------------------------------------------------------- view-only helpers (no-ops headless)
  const view = () => { const g = BC.game; return g && g.addFx ? g : null; };
  const fx = f => { const g = view(); if (g) g.addFx(f); };
  const sfx = (id, o) => { const A = BC.audio; if (A && A.sfx) A.sfx(id, Object.assign({ jitter: 0, force: true }, o || {})); };
  const busy = () => { const ui = BC.C1 && BC.C1.ui(); return !!(ui && ui.story); };
  const cardShown = () => { const ui = BC.C1 && BC.C1.ui(); const t = ui && ui.caption && ui.caption.text; return typeof t === 'string' && t.indexOf('4장') === 0; };
  const rand = () => Math.random();   // visual scatter only

  // the bells on the cliff: no ringer, no rhythm
  function wildBells() {
    sfx('bell_toll', { vol: 0.32, rate: 0.92, pan: 0.5 });
    sfx('bell_small', { vol: 0.26, rate: 1.12, pan: 0.65, delay: 0.42 });
    sfx('bell_toll', { vol: 0.2, rate: 0.84, pan: 0.4, delay: 1.25 });
  }
  // the rescue bell of the 잔세 refuge, very far to the east: three strokes
  function rescueBell(vol) {
    for (let i = 0; i < 3; i++) sfx('bell_big', { vol: (vol || 0.3) * (1 - i * 0.12), rate: 0.82, pan: 0.85, delay: i * 0.62 });
  }
  function swordRings(x, y, big) {
    fx({ kind: 'ring', x, y, life: big ? 44 : 26, r: big ? 6 : 3, col: 0xf2ecdc });
    fx({ kind: 'ring', x, y, life: big ? 60 : 34, r: 2, col: 0xe6c065 });
    if (big) fx({ kind: 'flash', x, y, life: 14, r: 10 });
    for (let i = 0; i < (big ? 10 : 5); i++) fx({ kind: 'ember', x: x + (rand() - 0.5) * 10, y: y + (rand() - 0.5) * 10, vx: (rand() - 0.5) * 0.8, vy: -0.3 - rand(), life: 36 + rand() * 30 });
  }
  const hilt = e => [e.b.x + e.face * 12, e.b.y - 26];
  // the two holy swords answer each other (Erne's and Karden's)
  function resonance(w) {
    const p = w.player, k = BC.C4K && BC.C4K.karden(w);
    w.event('resonance', { x: p.b.x, y: p.b.y - 30 });
    swordRings(...hilt(p), true);
    if (k) swordRings(k.b.x + k.face * 16, k.b.y - 62, true);
    const g = view(); if (g && g.cameras) g.cameras.main.flash(260, 236, 230, 214, true);
  }
  // after the first aid: Erne's sword and the wanderer's ring once, briefly
  function brief(w) {
    const p = w.player, a = w.findTag('azel');
    w.event('sound', { id: 'sword_resonance', x: p.b.x, opt: { vol: 0.32, rate: 1.3 } });
    swordRings(...hilt(p), false);
    if (a) swordRings(a.b.x - a.face * 6, a.b.y - 22, false);
  }
  function firstAid(w) {
    const p = w.player, pr = w.game.prog;
    p.hpMax = BC.heroHpMax(pr); p.hp = p.hpMax; p.flasks = pr.flaskMax;
    if (p.snapshot) p.snapshot();
    w.event('sound', { id: 'heal', x: p.b.x, opt: { vol: 0.5 } });
    fx({ kind: 'ring', x: p.b.x, y: p.b.y - 20, life: 30, r: 4, col: 0xf6e6b0 });
  }

  const C4S = BC.C4S = {
    TIPS, X,
    // per-room state (call from onEnter); scenes queued with later() start once nothing else is playing
    enter(w) { w.c4q = []; w.c4 = {}; },
    later(w, id, ctx) { (w.c4q = w.c4q || []).push([id, ctx || {}, w.room.id]); },
    tick(w) {
      const q = w.c4q;
      if (!q || !q.length || w.roomT <= 2) return;
      if (q[0][2] !== w.room.id) { q.shift(); return; }
      const p = w.player;
      if (!p || p.state === 'dead' || !p.ctrl || w.cutscene || busy()) return;
      const [id, ctx] = q.shift();
      w.startStory(id, ctx);
    },
    tip(w, key) {
      const f = w.game.flags, k = 'tip_c4_' + key;
      if (f[k] || !TIPS[key]) return;
      f[k] = true;
      w.event('hint', { key: 'c4_' + key, text: TIPS[key] });
      if (BC.C1) BC.C1.toast(TIPS[key], 0xe6c065);
    },

    // ---- 거울 문턱: the pack, then Karden
    vergeEnter(w) {
      const f = w.game.flags;
      C4S.enter(w);
      if (!f.karden1_done) { delete f.c4_pack_on; delete f.c4_pack_done; }
      else if (!f.c4_azel_done) f.c4_azel_done = true;   // the scene was cut short (reload): do not replay it
    },
    packStart(w) {
      const f = w.game.flags;
      if (f.karden1_done || f.c4_pack_on) return;
      f.c4_pack_on = true;
      w.lock = BC.C4K.arena(w);
      for (const e of w.ents) if (e.enemy && e.spec && e.spec.c4pack && !e.dead && e.state !== 'lurk') e.aggro = true;
      C4S.tip(w, 'scratch');
    },
    vergeTick(w) {
      C4S.tick(w);
      const f = w.game.flags, c = w.c4 || (w.c4 = {});
      if (!f.c4_pack_on || f.c4_pack_done || f.karden1_done) return;
      if (w.ents.some(e => e.enemy && !e.dead && e.state !== 'dead' && e.spec && e.spec.c4pack)) { c.quiet = 0; return; }
      c.quiet = (c.quiet || 0) + 1;
      if (c.quiet === 1) w.setMusic(null, 3);            // the music thins out: it feels over
      const p = w.player;
      if (c.quiet >= 110 && p.state !== 'dead' && p.ctrl && p.b.ground && !w.cutscene && !busy()) {
        f.c4_pack_done = true;
        w.startStory('c4_karden_drop');
      }
    },
    spawnKarden(w) {
      const p = w.player, a = w.room.def.arena || { x0: 0, x1: w.room.w };
      const lo = a.x0 * T + 56, hi = a.x1 * T - 56, mid = (a.x0 + a.x1) * T / 2;
      const side = p.b.x < mid ? 1 : -1;
      const x = Math.max(lo, Math.min(hi, p.b.x + side * 120));
      const k = w.spawn({ t: 'enemy', k: 'karden_survival', tag: 'karden', face: -side }, x, 3 * T);
      if (k) { k.b.ground = false; k.b.vy = 2; k.face = -side; }
      w.event('sound', { id: 'whoosh_big', x, opt: { vol: 0.8 } });
    },
    landKarden(w) {
      const k = w.findTag('karden');
      if (!k) return;
      w.event('land', { x: k.b.x, y: k.b.y, v: 7, dust: true });
      w.event('break', { x: k.b.x, y: k.b.y - 4, big: true });
      w.event('sound', { id: 'ground_crack', x: k.b.x, opt: { vol: 0.7 } });
    },

    // ---- 무너진 다리: the relay bell still sways; dust off the broken ends
    verge2Enter(w) {
      C4S.enter(w);
      const r = w.findTag('relay');
      if (r) r.swingV = 0.07;
    },
    verge2Tick(w) {
      C4S.tick(w);
      const t = w.roomT;
      if (t % 200 === 60) { const r = w.findTag('relay'); if (r && Math.abs(r.swing) < 0.05) r.swingV += 0.025 * (r.swing > 0 ? -1 : 1); }
      if (t % 170 === 0) w.event('land', { x: X(29) + 6, y: 15 * T, v: 1, dust: true });
      if (t % 170 === 85) w.event('land', { x: X(38) - 6, y: 15 * T, v: 1, dust: true });
      if (t % 510 === 255) w.event('sound', { id: 'debris_fall', x: X(34), y: 16 * T, opt: { vol: 0.25 } });
    },
  };

  // Karden's survival ends: the chapter's scene in c4_verge; anywhere else (the test arena) his own ending
  BC.C4K = Object.assign(BC.C4K || {}, {
    onEnd(w, reason) {
      if (!w.room || w.room.id !== 'c4_verge') { const k = w.findTag('karden'); if (k) k.storyOwned = false; return; }
      if (reason === 'time') {   // a long stand earns spoils too (the armour break gets its piece from the boss itself)
        const g = w.game, pr = g.prog, k = BC.C4K.karden(w);
        pr.items = pr.items || {}; pr.items.karden_armor_shard = (pr.items.karden_armor_shard || 0) + 1; g.flags.karden_armor_shard = true;
        if (k) w.event('pickup', { item: 'karden_armor_shard', amount: 1, x: k.b.x, y: k.b.y - 30, name: '검은 갑주 조각' });
      }
      w.startStory('c4_karden_end', { reason, px: w.player.b.x });
    },
  });

  // ================================================================ 절벽 순례로
  S.c4_travel = () => [{ flag: 'c4_title' }].concat(C2().travel('c4_cliff', { door: '1' }, [['4장 · 도종 수도원과 첫 경계', 3200]]), [{ letterbox: false, hud: true }]);
  S.c4_arrive = st => {
    const steps = [{ letterbox: true, hud: false, flag: 'c4_arrived', do: w => { w.game.chapter = Math.max(w.game.chapter || 0, 4); } }];
    if (!st.flags.c4_title && !cardShown()) steps.push({ cap: '4장 · 도종 수도원과 첫 경계', capT: 3000 });
    steps.push(
      { flag: 'c4_title', face: 'player', dir: 1, do: () => wildBells(), wait: 1000 },
      { shake: [1.2, 40], sfx: { id: 'collapse_rumble', vol: 0.2 }, wait: 900 },
      { who: N, say: '절벽 위 수도원에서 종이 제멋대로 울린다. 박자도 순서도 없다.' },
      { walk: 'player', to: X(10), speed: 1.0, face: 1 },
      { anim: 'pilgrim', name: 'talk' },
      { face: 'pilgrim', dir: 'player' },
      { who: '순례자', say: '기사님도 수도원에 가세요? 문이 사흘째 닫혀 있어요.' },
      { who: '순례자', say: '종은 저렇게 혼자 울고요. 위에는 아무도 없는데.' },
      { who: '에른', say: '원정대가 이 길로 경계를 넘어요. 먼저 길을 살피러 왔습니다.' },
      { who: '순례자', say: '위쪽 길엔 뿔양이 내려왔어요. 절벽에만 붙어 살던 놈들인데.' },
      { anim: 'pilgrim', name: 'kneel_pray' },
      { letterbox: false, hud: true },
    );
    return steps;
  };
  S.c4_pilgrim = st => [{ who: '순례자', say: st.flags.c4_bell_c ? '종이 다시 제 박자로 울려요. 이제 기도가 위까지 닿겠지요.' : '종소리가 그치면 내려가려고요. 기사님, 부디 조심하세요.' }];

  // ================================================================ 기도 회랑
  S.c4_cloister_in = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(6), speed: 1.0, face: 1 },
    { face: 'elder', dir: 'player' },
    { anim: 'elder', name: 'talk' },
    { who: '원로 수도사', say: '왕도의 기사님이시군요. 와 주셔서 다행입니다.' },
    { who: '원로 수도사', say: '도굴꾼들이 지하 묘소를 파고 들어와, 그 길로 위까지 올라왔습니다.' },
    { who: '원로 수도사', say: '종루 문은 안에서 빗장이 걸렸고요. 이제 들어갈 길은 묘소 쪽뿐입니다.' },
    { who: '에른', say: '종이 혼자 울리던데요.' },
    { who: '원로 수도사', say: '경계가 흔들리면 종이 저절로 웁니다. 요즘은 부쩍 잦아졌지요.' },
    { who: '원로 수도사', say: '꼭대기의 큰 종을 울려 주십시오. 그 소리를 들어야 관측소가 석문을 엽니다.' },
    { anim: 'elder', name: 'idle' },
    { letterbox: false, hud: true },
  ];
  S.c4_elder = [{ who: '원로 수도사', say: '묘소로 내려가는 계단은 안뜰 끝에 있습니다. 등롱 든 자들을 조심하십시오.' }];
  S.c4_elder_after = [{ who: '원로 수도사', say: '큰 종 소리를 들었습니다. 이제 관측소가 답하겠지요.' }];
  S.c4_monk_a = [{ who: '수도사', say: '아랫마을 사람들은 다 피난했습니다. 저희는 종 곁을 떠날 수가 없어서요.' }];
  S.c4_tower_door = [{ who: N, say: '종루로 오르는 문이다. 안에서 빗장을 걸어 꿈쩍도 하지 않는다.' }];

  // ================================================================ 지하 묘소
  S.c4_emblem_up = [
    { who: N, say: '입구 위에 문양이 새겨져 있다. 잔 위로 해가 떠오르는 모양이다.' },
    { who: '에른', say: '왕궁 정문에 있는 것과 같은 문양이다.' },
  ];
  S.c4_niche_a = [{ who: N, say: '벽감마다 유골이 누워 있다. 가슴 위에는 손거울이 하나씩 엎어져 있다.' }];
  S.c4_niche_b = [{ who: N, say: '유골의 손마다 작은 종이 쥐여 있다. 종 안에 추가 없다.' }];
  S.c4_dig = [{ who: N, say: '관 뚜껑이 뜯겨 나갔다. 도굴꾼들이 무언가를 쓸어 담다가 흘리고 갔다.' }];
  S.c4_emblem_down = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(79), speed: 0.8, face: 1 },
    { anim: 'player', name: 'look_up', wait: 600 },
    { who: N, say: '안쪽 벽에도 같은 문양이 있다.' },
    { who: N, say: '이번에는 거꾸로다. 잔은 엎어져 있고, 해는 그 아래로 가라앉는다.' },
    { who: '에른', say: '...왜 거꾸로 새겼지.' },
    { letterbox: false, hud: true },
  ];
  S.c4_emblem_look = [{ who: N, say: '거꾸로 새긴 문양. 잔은 엎어져 있고, 해는 그 아래에 있다.' }];
  S.c4_keeper = [
    { anim: 'keeper', name: 'talk' },
    { who: '묘지기', say: '도굴꾼들은... 가셨습니까. 고맙습니다. 이분들도 다시 편히 누우시겠군요.' },
    { who: '에른', say: '거울은 왜 엎어 두나요? 종에는 추도 없고요.' },
    { who: '묘지기', say: '제 스승도, 그 스승도 그렇게 했습니다. 왜냐고 묻는 사람은 없었지요.' },
    { who: '에른', say: '저 거꾸로 된 문양은요?' },
    { who: '묘지기', say: '처음부터 그렇게 새겨져 있었습니다. 저보다 훨씬 오래된 것이라서요.' },
    { flag: 'c4_keeper', who: '묘지기', say: '쉬어 가십시오. 종루로 오르는 계단은 저 끝입니다.' },
    { anim: 'keeper', name: 'idle' },
  ];
  S.c4_keeper_again = st => [{ who: '묘지기', say: st.flags.c4_bell_c ? '종소리가 여기까지 내려왔습니다. 이분들도 들으셨을 겁니다.' : '종루는 저 끝 계단 위입니다. 위는 아직 날개 달린 것들 천지예요.' }];

  // ================================================================ 종루
  S.c4_tower_in = [
    { letterbox: true, hud: false },
    { face: 'ringer', dir: 'player' },
    { anim: 'ringer', name: 'talk' },
    { who: '종지기 수도사', say: '...기사님? 은날개들이 종루에 둥지를 틀어서, 문을 걸고 숨어 있었습니다.' },
    { who: '종지기 수도사', say: '층마다 종을 치면 쇠살문이 열립니다. 은날개도 종소리에는 날개를 접고요.' },
    { who: '종지기 수도사', say: '맨 위 큰 종까지 부탁드립니다. 제 다리로는 이제 못 올라갑니다.' },
    { anim: 'ringer', name: 'idle' },
    { letterbox: false, hud: true, do: w => C4S.tip(w, 'bell') },
  ];
  S.c4_ringer = st => [{ who: '종지기 수도사', say: st.flags.c4_bell_c ? '큰 종이 울렸군요. 관측소가 답을 했을 겁니다.' : '종은 세게 칠수록 멀리 갑니다. 큰 종은 맨 위층에 있습니다.' }];
  S.c4_gate_shut = (st, ctx) => [{ who: N, say: ctx && ctx.gate && ctx.gate.tag === 'gate_c' ? '쇠살문이 내려와 있다. 사슬이 큰 종의 틀까지 이어진다.' : '쇠살문이 내려와 있다. 옆에 매달린 종과 사슬로 이어져 있다.' }];
  S.c4_great_bell = st => (st.flags.c4_bell_answered ? [] : [
    { letterbox: true, hud: false, wait: 900 },
    { who: N, say: '큰 종소리가 산등성이를 따라 멀리 번져 간다. 은날개들이 일제히 날개를 접었다.' },
    { do: () => { for (let i = 0; i < 3; i++) sfx('bell_small', { vol: 0.3 - i * 0.03, rate: 1.06, pan: 0.7, delay: 0.3 + i * 0.55 }); }, wait: 2000 },
    { flag: 'c4_bell_answered', who: N, say: '잠시 뒤, 동쪽 관측소에서 작은 종이 세 번 답한다.' },
    { letterbox: false, hud: true },
  ]);

  // ================================================================ 경계 관측소
  S.c4_observe = [
    { letterbox: true, hud: false, flag: 'c4_observe' },
    { walk: 'player', to: X(50), speed: 1.0, face: 1 },
    { face: 'observer', dir: 'player' },
    { anim: 'observer', name: 'talk' },
    { who: '관측 수도사', say: '종루의 큰 종을 울리신 분이군요. 사흘 만에 신호를 받았습니다.' },
    { anim: 'observer', name: 'idle', shake: [1.2, 30], do: w => w.event('sound', { id: 'bell_small', x: X(48), opt: { vol: 0.5, rate: 1.2 } }), wait: 1000 },
    { who: '관측 수도사', say: '보십시오. 바람도 없는데 종이 웁니다. 경계 너머가 흔들린다는 뜻이지요.' },
    { who: '관측 수도사', say: '요즘은 흔들림이 잦습니다. 무언가 무거운 것이 경계 너머를 오가는 것처럼요.' },
    { who: '에른', say: '원정대가 이 길로 경계를 넘습니다. 먼저 살펴보고 오겠습니다.' },
    { who: '관측 수도사', say: '석문을 열지요. 해가 지기 전에 돌아오십시오.' },
    { anim: 'gm1', name: 'pull_rope' },
    { anim: 'gm2', name: 'pull_rope', wait: 700 },
    { flag: 'c4_gate_open', cam: 'bgate', wait: 1700 },
    { do: w => w.setMusic('mirror', 2) },
    { anim: 'gm1', name: 'idle' },
    { anim: 'gm2', name: 'idle', cam: null, wait: 400 },
    { letterbox: false, hud: true },
  ];
  S.c4_observer = st => (st.flags.c4_gate_open
    ? [{ who: '관측 수도사', say: '석문 너머는 경면회랑입니다. 길이 거울처럼 번들거리니 발밑을 조심하십시오.' }]
    : S.c4_observe);
  S.c4_gate_monk = st => [{ who: '수도사', say: st.flags.c4_gate_open ? '문은 열어 두겠습니다. 무사히 돌아오십시오.' : '관측 수도사님 말씀이 있어야 문을 엽니다.' }];
  S.c4_gate_wait = [{ who: N, say: '경계 석문이 닫혀 있다. 수도사들이 줄을 붙든 채 신호를 기다린다.' }];

  // ================================================================ 거울 문턱
  S.c4_tablets = [{ who: N, say: '이름을 새긴 돌판이 늘어서 있다. 대부분은 긁혀 나가 읽을 수 없다.' }];

  // the pack is down, the music has thinned out: Karden drops in (he senses Erne's holy core)
  S.c4_karden_drop = [
    { letterbox: true, hud: false, do: w => w.setMusic(null, 1.5) },
    { wait: 800 },
    { who: '에른', say: '...끝났나.' },
    { anim: 'player', name: 'pain', shake: [1.5, 24], do: w => { const p = w.player; w.event('sound', { id: 'core_pulse', x: p.b.x, opt: { vol: 0.9 } }); swordRings(p.b.x, p.b.y - 28, false); }, wait: 900 },
    { who: N, say: '가슴 안쪽이 쿵, 하고 울린다. 손에 쥔 검이 저 혼자 떨린다.' },
    { anim: 'player', name: 'look_up', wait: 500 },
    { do: w => C4S.spawnKarden(w) },
    { until: w => { const k = w.findTag('karden'); return !k || (k.b.ground && k.b.vy >= 0); } },
    { do: w => C4S.landKarden(w), shake: [7, 26], wait: 800 },
    { cam: 'karden', k: 0.08 },
    { anim: 'karden', name: 'first', wait: 1700 },
    { who: N, say: '검은 갑주의 기사. 투구 틈 너머로는 아무것도 보이지 않는다.' },
    { anim: 'player', name: 'idle', cam: null },
    { who: '에른', say: '...버텨야 해.' },
    { letterbox: false, hud: true, do: w => { const k = w.findTag('karden'); if (k) k.hold = null; BC.C4K.startSurvival(w); } },
  ];

  // the end of the survival: reason 'time' | 'armor' | 'down'; Karden holds the finisher ('finisher_hold')
  S.c4_karden_end = (st, ctx) => {
    const r = (ctx && ctx.reason) || 'time', px = ctx && ctx.px != null ? ctx.px : X(36);
    const steps = [{ letterbox: true, hud: false, do: w => w.setMusic(null, 2.5) }];
    // a player who fought well stays on his feet (only the 'down' ending shows him fallen)
    if (r === 'armor') steps.push(
      { anim: 'player', name: 'pain', wait: 300 },
      { who: N, say: '검은 갑주의 한 귀퉁이가 깨져 나갔다. 발치에 구른 쇳조각이 아직 뜨겁다.' },
      { who: '에른', say: '...닿았어. 저 갑주에.' },
    );
    else if (r === 'down') steps.push(
      { wait: 700 },
      { who: N, say: '몸이 말을 듣지 않는다. 검을 쥔 손가락만 겨우 움직인다.' },
    );
    else steps.push(
      { anim: 'player', name: 'pain', wait: 400 },
      { who: N, say: '긴 싸움에 검은 갑주의 이음새가 헐거워졌다. 떨어진 쇳조각 하나가 발치에 있다.' },
      { who: '에른', say: '...아직이야. 아직 서 있어.' },
    );
    steps.push(
      { who: N, say: '검은 기사가 검을 높이 치켜든다.' },
      { do: w => { resonance(w); BC.C4K.play(w, 'pause'); }, wait: 1500 },
      { who: N, say: '두 자루의 검이 같은 소리로 울린다. 내려오던 칼끝이 허공에서 멈췄다.' },
      { wait: 500 },
      { do: () => rescueBell(0.32), wait: 2300 },
      { do: w => BC.C4K.play(w, 'look_away'), wait: 900 },
      { do: () => rescueBell(0.26), who: N, say: '아득히 먼 곳에서 종이 울린다. 세 번, 쉬었다가 또 세 번.' },
      { do: w => { BC.C4K.leave(w); const k = BC.C4K.karden(w); if (k) k.face = 1; } },
      { until: w => !BC.C4K.karden(w) },
      { anim: 'player', name: 'kneel', wait: 900 },
      { who: '에른', say: '...종소리 쪽으로 갔어.' },
      { fade: 'out', t: 1400 },
      { wait: 1200, do: w => {
        const a = w.spawn({ t: 'npc', sheet: 'npc_azel', tag: 'azel', name: '방랑자', face: -1, lookAt: false }, Math.min(px + 250, w.room.pw - 20), 17 * T);
        if (a) a.walkTo = null;
      } },
      { fade: 'in', t: 1200, cam: null, do: w => w.setMusic('azel', 1.5) },
      { walk: 'azel', to: px + 30, speed: 0.8, faceAfter: -1 },
      { face: 'player', dir: 'azel' },
      { anim: 'azel', name: 'crouch_help', wait: 600 },
      { who: '방랑자', say: '숨 쉬어. 천천히.' },
      { anim: 'player', name: 'pain' },
      { anim: 'azel', name: 'idle', do: w => firstAid(w), wait: 900 },
      { who: N, say: '방랑자가 상처를 묶는다. 손놀림에 망설임이 없다.' },
      { do: w => brief(w), wait: 1000 },
      { who: N, say: '두 사람의 검이 짧게 울렸다가 잠잠해진다. 방랑자는 망토 자락으로 제 칼자루를 덮었다.' },
      { anim: 'player', name: 'look_up', who: '에른', say: '...고맙습니다. 방금 그 검은 기사는—' },
      { face: 'azel', dir: 1 },
      { anim: 'azel', name: 'watch', wait: 1300 },
      { who: '에른', say: '경계에서 오래 지내셨나 봐요.' },
      { anim: 'azel', name: 'idle' },
      { who: '방랑자', say: '오래 걸었지.' },
      { walk: 'azel', to: px + 330, speed: 0.9 },
      { remove: 'azel' },
      { face: 'player', dir: 1 },
      { who: '에른', say: '...경계에서 오래 버텨 온 검객인가 보다.' },
      { flag: 'c4_azel_done', do: w => { const p = w.player; w.setRespawn(p.b.x, p.b.y, 1); if (w.game.saveNow) w.game.saveNow(); } },
      { do: w => w.clearMusic(2.5) },
      { letterbox: false, hud: true },
    );
    return steps;
  };

  // ================================================================ 무너진 다리
  S.c4_footprints = [{ who: N, say: '부서진 돌 위에 쇠 발자국이 깊게 패어 있다. 모두 동쪽을 향했다.' }];
  S.c4_relay = [{ who: N, say: '「잔세 피난소 · 구조 종 중계」 종에 매달린 줄이 아직 흔들린다.' }];
  S.c4_refugee = st => (st.flags.c4_ref_talked
    ? [{ who: '피난민', say: '저 종이 울리면 다들 피난소로 모여요. 그게 약속이거든요.' }]
    : [
      { anim: 'ref_w', name: 'talk' },
      { who: '피난민', say: '아까 그 종소리 들으셨어요? 잔세 피난소의 구조 종이에요.' },
      { who: '피난민', say: '정말 급할 때만 치는 종이에요. 애 아버지가 거기서 종을 지키는데...' },
      { who: '에른', say: '다리는 언제 무너졌습니까?' },
      { who: '피난민', say: '방금요. 시커먼 것이 종소리 쪽으로 건너뛰면서 부서졌어요.' },
      { flag: 'c4_ref_talked', who: '피난민', say: '...아무 일 없어야 할 텐데요.' },
      { anim: 'ref_w', name: 'idle' },
    ]);
  S.c4_child = [{ who: '아이', say: '아빠가 종을 쳤을 거야. 아빠는 종 치는 사람이니까.' }];

  // the end of chapter 4 → chapter 5 (c5_threshold, door 1) or the "준비 중" card and the title
  S.c4_end = () => {
    const steps = [
      { letterbox: true, hud: false },
      { walk: 'player', to: X(84), speed: 1.0, face: 1 },
      { who: '에른', say: '원정대가 닿기 전에, 이 길 끝까지 봐 둬야 해.' },
      { do: w => w.setMusic(null, 2.5) },
      { walk: 'player', to: X(87), speed: 0.9, nowait: true },
      { fade: 'out', t: 1400 },
      { cap: '4장 · 도종 수도원과 첫 경계 — 끝', capT: 3200 },
      { flag: 'c4_done', do: w => { const g = w.game; g.chapter = Math.max(g.chapter || 0, 5); g.respawn = { room: 'c4_verge2', x: X(78), y: 15 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    ];
    if (BC.ROOMS.c5_threshold) steps.push(...C2().travel('c5_threshold', { door: '1' }, [['5장 · 경면회랑의 밀매길', 3200]]).slice(1), { letterbox: false, hud: true });
    else steps.push(
      { cap: '5장 · 경면회랑의 밀매길 — 준비 중', capT: 3600 },
      { do: (w, ui) => { if (w.game.saveNow) w.game.saveNow(); if (ui && ui.toTitle) ui.toTitle(); } },
    );
    return steps;
  };
})(typeof window !== 'undefined' ? window : globalThis);
