/* Cycle 2 · 3장 "첫 경계" scenes (BC.STORY, hero Sein) and the chapter's helpers (BC.S3). Rooms: js/data/rooms/s3.js.
   Canon: thirty years on the monastery still rings its bell toward the boundary; the upside-down emblem and the face-down mirrors
   are shown again, nobody explains them (a little new lime wash is the only change). At the boundary the demon king steps out
   after a pack of ordinary creatures (BC.ERNE.encounter; he is a stranger's enemy to Sein: no word, no recognition); after he is
   gone a far bell sounds, unexplained. Two long corridors later the wanderer (Azel) stands on the ridge, far from where the
   demon king was: 「네 앞의 아이도 끝내 돌아갔지」, and if asked, 「돌아가는 등을 오래 봤지」. Nothing more.
   Chapter end (function, so the next-room check runs at play time): s3_done -> s4_gate '1' ('4장 · 네브의 도시'). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';
  const C1 = () => BC.C1;
  const busy = () => { const ui = BC.C1 && BC.C1.ui(); return !!(ui && ui.story); };
  const sfx = (id, o) => { const A = BC.audio; if (A && A.sfx) A.sfx(id, Object.assign({ jitter: 0, force: true }, o || {})); };
  // the far bell: three strokes, low and slow
  function farBell(vol) { for (let i = 0; i < 3; i++) sfx('bell_big', { vol: (vol || 0.28) * (1 - i * 0.12), rate: 0.8, pan: 0.85, delay: i * 0.7 }); }

  const TIPS = { bell: '종을 치면 쇠살문이 열리고, 은날개는 날개를 접는다' };

  // ================================================================ helpers
  const S3 = BC.S3 = {
    enter(w) { w.s3q = []; w.s3 = {}; },
    later(w, id, ctx) { (w.s3q = w.s3q || []).push([id, ctx || {}, w.room.id]); },
    tick(w) {
      const q = w.s3q;
      if (!q || !q.length || w.roomT <= 2) return;
      if (q[0][2] !== w.room.id) { q.shift(); return; }
      const p = w.player;
      if (!p || p.state === 'dead' || !p.ctrl || w.cutscene || busy()) return;
      const [id, ctx] = q.shift();
      w.startStory(id, ctx);
    },
    tip(w, key) {
      const f = w.game.flags, k = 'tip_s3_' + key;
      if (f[k] || !TIPS[key]) return;
      f[k] = true;
      if (C1()) C1().toast(TIPS[key], 0xe6c065);
    },

    // ---- 거울 문턱
    vergeEnter(w) {
      const f = w.game.flags;
      S3.enter(w);
      if (!f.erne_met) { delete f.s3_pack_on; delete f.s3_pack_done; }
      else if (!f.s3_erne_done) f.s3_erne_done = true;   // the scene was cut short (reload): do not replay it
    },
    packStart(w) {
      const f = w.game.flags;
      if (f.erne_met || f.s3_pack_on) return;
      f.s3_pack_on = true;
      w.lock = BC.ERNE.arena(w);
      for (const e of w.ents) if (e.enemy && e.spec && e.spec.s3pack && !e.dead && e.state !== 'lurk') e.aggro = true;
    },
    vergeTick(w) {
      S3.tick(w);
      const f = w.game.flags, c = w.s3 || (w.s3 = {});
      if (!f.s3_pack_on || f.s3_pack_done || f.erne_met) return;
      if (w.ents.some(e => e.enemy && !e.dead && e.state !== 'dead' && e.spec && e.spec.s3pack)) { c.quiet = 0; return; }
      c.quiet = (c.quiet || 0) + 1;
      if (c.quiet === 1) w.setMusic(null, 3);
      const p = w.player;
      if (c.quiet >= 110 && p.state !== 'dead' && p.ctrl && p.b.ground && !w.cutscene && !busy()) {
        f.s3_pack_done = true;
        w.startStory('s3_erne_drop');
      }
    },
    // ---- 능선 끝
    ridgeEnter(w) {
      S3.enter(w);
      const f = w.game.flags;
      if (f.s3_azel_met_t && !f.s3_azel_met) f.s3_azel_met = true;   // cut short by a reload: the wanderer stays where he stood
    },
    endTrigger(w) {
      const f = w.game.flags;
      if (!f.s3_azel_met || f.s3_done || w.cutscene || busy()) return;
      w.startStory('s3_end');
    },
  };

  // ================================================================ 기도 회랑
  S.s3_arrive = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(7), speed: 1.0, face: 1 },
    { who: N, say: '절벽 위 수도원. 회랑 어딘가에서 종이 일정한 박자로 울린다.' },
    { face: 'elder', dir: 'player' },
    { anim: 'elder', name: 'talk' },
    { who: '원로 수도사', say: '왕도에서 오신 분이군요. 경계로 가시는 길은 종루를 지나야 합니다.' },
    { who: '원로 수도사', say: '종은 삼십 년째 같은 박자로 칩니다. 경계 쪽을 향해서요.' },
    { who: '세인', say: '무엇을 위해서입니까.' },
    { who: '원로 수도사', say: '그렇게 배웠습니다. 요즘은 도굴꾼과 뿔양이 회랑까지 올라와서, 종지기도 위에 갇혀 있고요.' },
    { anim: 'elder', name: 'idle' },
    { letterbox: false, hud: true, flag: 's3_arrived' },
  ];
  S.s3_elder = [{ who: '원로 수도사', say: '종루는 회랑 끝 문으로 오릅니다. 층마다 종을 쳐야 문이 열립니다.' }];
  S.s3_elder_after = [{ who: '원로 수도사', say: '큰 종 소리가 들렸습니다. 삼십 년 전과 같은 소리였지요.' }];
  S.s3_monk_a = [
    { who: '수도사', say: '아랫마을은 비었습니다. 저희는 종 곁을 떠날 수가 없어서요.' },
    { who: '수도사', say: '거울을 엎어 두는 것도, 문양도, 배운 대로 합니다. 왜인지 묻는 사람은 이제 없습니다.' },
  ];
  S.s3_emblem = [
    { who: N, say: '회랑 벽의 문양. 잔은 엎어져 있고, 해는 그 아래로 가라앉아 있다.' },
    { who: N, say: '갈라진 틈마다 새 회반죽이 덧발려 있다. 문양의 모양은 그대로다.' },
  ];
  S.s3_mirrors = [
    { who: N, say: '돌 의자마다 손거울이 엎어져 놓여 있다. 한 줄은 낡은 천으로 덮여 있다.' },
    { who: N, say: '엎어진 거울 곁에는 추 없는 작은 종과 마른 꽃이 있다.' },
  ];
  S.s3_tower_door = [{ who: N, say: '종루로 오르는 문이다. 빗장 자리에 새 쇠가 박혀 있다.' }];

  // ================================================================ 종루
  S.s3_tower_in = [
    { letterbox: true, hud: false },
    { face: 'ringer', dir: 'player' },
    { anim: 'ringer', name: 'talk' },
    { who: '종지기 수도사', say: '...기사님? 은날개가 둥지를 틀어서 문을 걸고 숨어 있었습니다.' },
    { who: '종지기 수도사', say: '층마다 종을 치면 쇠살문이 열립니다. 맨 위 큰 종이 경계로 가는 문을 엽니다.' },
    { who: '종지기 수도사', say: '제 다리로는 이제 못 오릅니다. 부탁드립니다.' },
    { anim: 'ringer', name: 'idle' },
    { letterbox: false, hud: true, do: w => S3.tip(w, 'bell') },
  ];
  S.s3_ringer = st => [{ who: '종지기 수도사', say: st.flags.s3_bell_c ? '큰 종이 울렸군요. 문이 열렸을 겁니다.' : '종은 세게 칠수록 멀리 갑니다. 큰 종은 맨 위층입니다.' }];
  S.s3_gate_shut = (st, ctx) => [{ who: N, say: ctx && ctx.gate && ctx.gate.tag === 'gate_c' ? '쇠살문이 내려와 있다. 사슬이 큰 종의 틀까지 이어진다.' : '쇠살문이 내려와 있다. 옆에 종이 매달려 있다.' }];
  S.s3_great_bell = st => (st.flags.s3_bell_answered ? [] : [
    { letterbox: true, hud: false, wait: 900 },
    { who: N, say: '큰 종소리가 산등성이를 따라 멀리 번져 간다. 은날개들이 일제히 날개를 접었다.' },
    { do: () => { for (let i = 0; i < 3; i++) sfx('bell_small', { vol: 0.3 - i * 0.03, rate: 1.06, pan: 0.7, delay: 0.3 + i * 0.55 }); }, wait: 2000 },
    { flag: 's3_bell_answered', who: N, say: '종소리가 잦아든 뒤, 경계 쪽에서 낮은 울림이 한 번 돌아온다.' },
    { letterbox: false, hud: true },
  ]);

  // ================================================================ 거울 문턱
  S.s3_tablets = [{ who: N, say: '이름을 새긴 돌판이 늘어서 있다. 대부분은 긁혀 나가 읽을 수 없다.' }];

  // the pack is down, the music has thinned out
  S.s3_erne_drop = [
    { letterbox: true, hud: false, do: w => w.setMusic(null, 1.5) },
    { wait: 900 },
    { who: '세인', say: '...조용하다.' },
    { who: N, say: '거울 바닥 끝에서 쇠 끄는 소리가 천천히 다가온다.' },
    { letterbox: false, hud: true, do: w => BC.ERNE.encounter(w, { endStory: 's3_erne_end' }) },
  ];

  // after he is gone (ctx.reason: 'time' | 'down' | ...)
  S.s3_erne_end = (st, ctx) => {
    const down = ctx && ctx.reason === 'down';
    return [
      { letterbox: true, hud: false },
      { wait: 700 },
      { who: N, say: down ? '칼끝이 멈춘 자리에 한참 서 있었다. 숨이 돌아온다.' : '검은 갑주가 어둠 속으로 사라졌다. 거울 바닥에 쇳자국만 남았다.' },
      { do: () => farBell(0.3), wait: 2400 },
      { who: N, say: '아득히 먼 곳에서 종이 울린다. 세 번.' },
      { who: '세인', say: '...검이 아직 떨린다.' },
      { who: '세인', say: '저것이 경계 너머에서 오는 것인가.' },
      { wait: 500 },
      { do: w => { const p = w.player; w.setRespawn(p.b.x, p.b.y, 1); if (w.game.saveNow) w.game.saveNow(); } },
      { flag: 's3_erne_done', do: w => { w.clearMusic(2.5); w.game.chapter = Math.max(w.game.chapter || 0, 3); } },
      { letterbox: false, hud: true },
    ];
  };

  // ================================================================ 능선 끝
  S.s3_azel_arrive = [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(20), speed: 1.0, face: 1 },
    { who: N, say: '바람 소리뿐이다. 능선 저편에서 발소리가 느리게 다가온다.' },
    { spawn: { t: 'npc', sheet: 'npc_azel', tag: 'azel', name: '방랑자', face: -1, lookAt: false, talk: 's3_azel_talk', x: 52, y: 13 } },
    { do: w => w.setMusic('azel', 1.5) },
    { walk: 'azel', to: X(33), speed: 0.8, faceAfter: -1 },
    { face: 'player', dir: 'azel' },
    { anim: 'azel', name: 'watch', wait: 1200 },
    { anim: 'azel', name: 'talk' },
    { who: '방랑자', say: '네 앞의 아이도 끝내 돌아갔지.' },
    { anim: 'azel', name: 'idle' },
    { who: '세인', say: '...누구를 말씀하십니까.' },
    { anim: 'azel', name: 'watch', wait: 1400 },
    { anim: 'azel', name: 'idle' },
    { flag: 's3_azel_met' },
    { do: w => { const p = w.player; w.setRespawn(p.b.x, p.b.y, 1); if (w.game.saveNow) w.game.saveNow(); } },
    { letterbox: false, hud: true },
  ];
  S.s3_azel_talk = st => {
    if (st.flags.s3_azel_asked) return [{ who: '방랑자', say: '더 할 말은 없다. 길은 동쪽이다.' }];
    return [
      { anim: 'azel', name: 'watch', wait: 600 },
      { menu: () => ({
        title: '방랑자', width: 300,
        items: [
          {
            label: '"앞의 아이"가 누구입니까',
            desc: '아까 한 말을 되묻는다.',
            on: () => [
              { who: '세인', say: '앞의 아이라니, 누구를 말씀하십니까.' },
              { anim: 'azel', name: 'talk' },
              { flag: 's3_azel_asked', who: '방랑자', say: '돌아가는 등을 오래 봤지.' },
              { anim: 'azel', name: 'idle' },
            ],
          },
          { label: '묻지 않는다', desc: '그냥 지나간다.', on: () => [{ anim: 'azel', name: 'idle' }] },
        ],
      }) },
    ];
  };

  // ================================================================ 장 끝 → 4장
  S.s3_end = () => [
    { letterbox: true, hud: false },
    { walk: 'player', to: X(58), speed: 1.0, face: 1 },
    { who: '세인', say: '동쪽으로 간다.' },
    { do: w => w.setMusic(null, 2.5) },
  ].concat(BC.CY2.endChapter({
    title: '3장 · 첫 경계', flag: 's3_done', chapter: 4, respawn: ['s3_ridge', 6, 1],
    next: ['s4_gate', '1'], nextLabel: '4장 · 네브의 도시',
  }));
})(typeof window !== 'undefined' ? window : globalThis);
