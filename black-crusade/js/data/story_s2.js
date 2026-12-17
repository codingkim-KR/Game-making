/* Cycle 2 · 2장 성검 수여 scenes (BC.STORY, hero Sein). Rooms: js/data/rooms/s2.js.
   Canon: the ceremony repeats cycle 1's praise words exactly (BC.C2.PRAISE) — no commentary on it; the king has
   Elian's face and no habit of apologising; Mare is not in the capital (a young stranger runs her forge, BC.S2.forgeMenu);
   Sein is not given anyone's memories — the sword only waits for a stance to be chosen. Chapter end → s3_cloister (or the card). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';
  const C2 = () => BC.C2;
  const toast = (t, c) => BC.C1 && BC.C1.toast(t, c);
  const keys = () => (BC.KEYNAME && BC.KEYNAME[BC.input && BC.input.device === 'pad' ? 'pad' : 'kb']) || { s1: 'Q', s2: 'E', swap: 'R', act: 'W' };
  const FEEL = {
    long: '손에 감기는 무게는 곧은 직검이다.',
    great: '두 손을 끌어내리는 무게. 대검이다.',
    rapier: '칼끝이 손가락 끝에서 시작되는 듯 가볍다. 세검이다.',
  };
  const STANCE = {
    breach: '방패째 밀고 들어가는 자세.',
    pursuit: '떠오른 적을 따라 올라가는 자세.',
    counter: '받아 내고 되돌려 치는 자세.',
  };
  const W = f => BC.WEAPONS[f] || { name: f, desc: '' };

  const S2 = BC.S2 = {
    lineageMenu() {
      return {
        title: '손에 맞는 자세', width: 300,
        items: ['breach', 'pursuit', 'counter'].map(lin => {
          const L = BC.LINEAGES[lin], sk = BC.SKILLS[BC.LINEAGE_FIRST[lin]];
          return {
            label: L.name + ' — ' + sk.name,
            desc: STANCE[lin] + ' ' + sk.desc,
            on: w => {
              C2().grantSword(w, lin);
              w.game.chapter = 3;
              return [
                { shake: [2, 14], sfx: { id: BC.SFX_FILES && BC.SFX_FILES.sword_resonance ? 'sword_resonance' : 'resonance_skill', vol: 0.9 } },
                { who: N, say: sk.name + '. ' + STANCE[lin] + ' 처음 쥐는 자세인데 손이 곧 맞아 든다.' },
                { do: () => toast('공명 기술: ' + sk.name + ' (' + keys().s1 + ')', 0xe6c065) },
              ];
            },
          };
        }),
      };
    },
    // the young smith's forge: upgrade (coin + shards), second form, a word
    forgeMenu(w) {
      const pr = w.game.prog, lv = pr.upgrade || 0, next = C2().FORGE[lv], atk = BC.heroAtk(pr);
      const items = [];
      if (next) items.push({
        label: '검 강화   +' + lv + ' → +' + (lv + 1),
        desc: '은화 ' + next.coin + ' · 성검 조각 ' + next.shards + '   (가진 것: 은화 ' + (pr.coin || 0) + ' · 조각 ' + (pr.shards || 0) + ')   공격력 ' + atk + ' → ' + (atk + 4),
        on: w => S2.upgrade(w),
      });
      else items.push({ label: '검 강화   +' + lv + ' (끝)', desc: '더는 손댈 데가 없다. 공격력 ' + atk, on: () => [{ who: '대장장이', say: '이 이상은 제 솜씨로는 안 됩니다.' }, { menu: w => S2.forgeMenu(w) }] });
      items.push({
        label: w.game.flags.forge_met ? '두 번째 형태 바꾸기' : '두 번째 형태 맞추기', desc: '지금 둘째 형태: ' + (pr.forms[1] ? W(pr.forms[1]).name : '없음'),
        on: () => [{ menu: w => C2().formPickMenu(w, '두 번째 형태', () => [{ who: '대장장이', say: '손잡이에 표시해 뒀습니다.' }, { menu: w => S2.forgeMenu(w) }]) }],
      });
      items.push({ label: '이야기', desc: '대장장이와 이야기한다.', on: () => S.s2_smith_talk(w.game).concat([{ menu: w => S2.forgeMenu(w) }]) });
      items.push({ label: '나가기', on: () => null });
      return { title: '새 대장간', items, cancel: items.length - 1, width: 320 };
    },
    upgrade(w) {
      const pr = w.game.prog, lv = pr.upgrade || 0, next = C2().FORGE[lv];
      if (!next) return [{ menu: w => S2.forgeMenu(w) }];
      const lackC = (pr.coin || 0) < next.coin, lackS = (pr.shards || 0) < next.shards;
      if (lackC || lackS) {
        return [
          { anim: 'smith', name: 'talk' },
          { who: '대장장이', say: lackS ? '성검 조각이 모자랍니다. 아무 쇠로나 메울 수 있는 게 아니라서요.' : '은화가 모자랍니다. 숯값이 빠듯해서요.' },
          { menu: w => S2.forgeMenu(w) },
        ];
      }
      pr.coin -= next.coin; pr.shards -= next.shards; pr.upgrade = lv + 1;
      return [
        { sfx: 'hit_armor', wait: 350 }, { sfx: 'hit_armor', wait: 350 }, { sfx: { id: 'hit_heavy', vol: 0.8 }, wait: 500, shake: [1.5, 8] },
        { who: '대장장이', say: '됐습니다. 날을 다시 세웠습니다.' },
        { do: w => toast('검 강화 +' + pr.upgrade + ' · 공격력 ' + BC.heroAtk(pr), 0xe6c065) },
        { menu: w => S2.forgeMenu(w) },
      ];
    },
  };

  // ================================================================ 왕궁 · 안뜰 — the ceremony
  S.s2_ceremony = st => {
    const pr = st.prog;
    const PRAISE = C2().PRAISE;
    return [
      { letterbox: true, hud: false, music: 'ceremony', fade: 1.5, flag: 's2_cer_on' },
      { cap: '2장 · 성검 수여', capT: 2600 },
      { cap: '왕궁 안뜰', capT: 1800 },
      { walk: 'player', to: X(37), speed: 0.9, face: 1 },
      { face: 's2_rowen', dir: 'player' },
      { who: '근위병', say: '후보 세인, 앞으로!' },
      { cam: 's2_king', k: 0.05 },
      { anim: 'player', name: 'kneel' },
      { wait: 700 },
      { walk: 's2_king', to: X(41), speed: 0.6, faceAfter: -1 },
      { who: '왕', say: '세인. 고개를 들어라.' },
      { anim: 's2_king', name: 'raise_hand' },
      { who: '왕', say: PRAISE[0] },
      { who: '왕', say: PRAISE[1] },
      { anim: 's2_king', name: 'grip' },
      { anim: 'player', name: 'receive', wait: 900 },
      { do: w => w.event('skill_fx', { kind: 'stance', x: w.player.b.x, y: w.player.b.y }), shake: [2, 20], sfx: { id: BC.SFX_FILES && BC.SFX_FILES.sword_grant ? 'sword_grant' : 'resonance_skill', vol: 1 } },
      { do: () => { const gs = BC.game; if (gs && gs.cameras) gs.cameras.main.flash(500, 255, 244, 214, true); } },
      { wait: 600 },
      { who: N, say: '검이 손 안에서 모양을 바꾼다. ' + FEEL[pr.form || 'long'] },
      { who: N, say: '쥐는 법을 고르라는 듯, 검이 기다린다.' },
      { menu: () => S2.lineageMenu() },
      { anim: 's2_king', name: 'idle' },
      { anim: 'player', name: 'salute', wait: 700 },
      { anim: 'player', name: 'idle' },
      { anim: 's2_king', name: 'talk' },
      { who: '왕', say: '회색문의 보고는 받았다.' },
      { who: '왕', say: '도종 수도원으로 가는 호송대가 내일 새벽 성문을 나선다. 그때까지는 쉬어라.' },
      { anim: 's2_king', name: 'idle' },
      { walk: 's2_king', to: X(58), speed: 0.6 },
      { do: w => { const e = w.findTag('s2_king'); if (e) { e.dead = true; e.remove = true; } } },
      { cam: 's2_rowen', k: 0.05 },
      { walk: 's2_rowen', to: X(33), speed: 1.0, faceAfter: 1 },
      { anim: 's2_rowen', name: 'talk' },
      { who: '로웬', say: '돌아올 길은 눈에 담아 뒀나.' },
      { who: '세인', say: '예.' },
      { who: '로웬', say: '...그럼 됐다. 떠나기 전에 거리 대장간에 들러라. 불을 새로 이은 집이다.' },
      { anim: 's2_rowen', name: 'idle' },
      { walk: 's2_rowen', to: X(20), speed: 1.1, nowait: true },
      { cam: null, music: 'dawn_city_30', fade: 2.5 },
      { do: w => { const f = w.game.flags; f.s2_court_seen = true; BC.CY2.checkpoint(w, 's2_court', 36, 1); } },
      { letterbox: false, hud: true },
      { do: () => { const k = keys(); toast(k.s1 + ' / ' + k.s2 + ': 공명 기술 — 공명 게이지를 쓴다', 0xe6c065); toast('휴식처에서 기술과 형태를 바꿀 수 있다', 0xcfc6b0); } },
    ];
  };
  S.s2_statue = [
    { who: N, say: '「용사 에른」. 동상은 오늘도 정면을 본다.' },
    { who: N, say: '발치의 꽃은 오늘 아침에 놓은 것이다.' },
  ];
  S.s2_mural = [
    { who: N, say: '오래된 벽화. 늙은 왕이 성배를 받쳐 들고, 성배의 빛이 어린 왕자의 이마로 흘러든다.' },
    { who: N, say: '명판: 「선왕의 축복과 지하의 마왕 봉인」' },
  ];
  S.s2_court_oldman = [{ who: '노인', say: '수여식이 끝나면 안뜰이 비는 소리가 난다오. 오늘은 더 크게 나는군.' }];
  S.s2_court_woman = [{ who: '시민', say: '검이 빛나는 걸 봤어요. 멀리서도 보이더라고요.' }];
  S.s2_court_child = [{ who: '아이', say: '그 검 무겁죠? 우리 아빠가 그러는데, 무거운 건 일부러 무겁대요.' }];

  // ================================================================ 새벽도 · 대장간 거리
  S.s2_smith = st => {
    if (st.flags.forge_met) return [{ anim: 'smith', name: 'talk' }, { who: '대장장이', say: '오셨습니까. 불 앞이라 덥습니다.' }, { menu: w => S2.forgeMenu(w) }];
    return [
      { letterbox: true },
      { face: 'smith', dir: 'player' },
      { anim: 'smith', name: 'talk' },
      { who: '대장장이', say: '성검을 받으신 분이시죠? 손부터 보여 주세요.' },
      { who: '대장장이', say: '저는 이 불을 물려받았을 뿐입니다. 원래 주인은 오래전에 경계로 떠났습니다.' },
      { who: '세인', say: '어떤 분이었습니까.' },
      { who: '대장장이', say: '마레라는 분입니다. 손잡이 얘기부터 하는 분이었다고 들었습니다. 저는 만난 적이 없고요.' },
      { who: '대장장이', say: '이 검은 형태를 하나 더 품을 수 있겠습니다. 두 번째로 쥘 형태를 고르세요.' },
      { menu: w => C2().formPickMenu(w, '두 번째 형태') },
      { who: '대장장이', say: '됐습니다. 바꿔 쥘 땐 손목을 한 번 터세요.' },
      { do: () => toast(keys().swap + ': 검 형태 바꾸기', 0xe6c065) },
      { who: '대장장이', say: '날을 더 세우고 싶으시면 은화와 성검 조각을 가져오세요. 조각은 지붕 위에 가끔 떨어져 있습니다.' },
      { letterbox: false },
      { menu: w => S2.forgeMenu(w) },
    ];
  };
  S.s2_smith_talk = st => {
    const lines = [
      '불이 낮아도 끄지 않는 게 이 집의 규칙입니다. 이유는 모르겠습니다.',
      '벽에 걸린 망치는 제 것이 아닙니다. 만지지 말라는 말도 못 들었고, 써도 된다는 말도 못 들었습니다.',
      '성검이든 쟁기든 손잡이가 닳는 쪽은 같습니다. 쓰는 사람의 엄지 쪽이죠.',
    ];
    const i = (st.flags.s2_smith_n = ((st.flags.s2_smith_n || 0) + 1)) % lines.length;
    return [{ anim: 'smith', name: 'talk' }, { who: '대장장이', say: lines[i] }];
  };
  S.s2_hub_child = [{ who: '아이', say: '후보님이다! 나도 크면 검 받을 거예요. ...엄마가 안 된대요.' }];
  S.s2_hub_oldman = [{ who: '노인', say: '수여식 종이 울리면 이 거리는 문을 닫고 창가로 가지. 오늘도 그랬소.' }];
  S.s2_hub_woman = [{ who: '시민', say: '의무실이 가득 찼어요. 병사 가족들이 밤새 줄을 서고요. 그래도 호송대는 떠나겠죠.' }];
  S.s2_hub_refugee = [{ who: '피난민', say: '회색문을 못 넘은 사람들이 아직 이 거리에 있소. 배급표는 받았으니 불평은 안 하겠소.' }];
  S.s2_notice = [
    { who: N, say: '「서른 해째 주기 — 후보 세인에게 성검을 수여한다.」' },
    { who: N, say: '「도종 수도원행 호송대는 내일 새벽 성문 광장에서 출발한다.」' },
  ];
  S.s2_gate_closed = [{ who: '성문 경비병', say: '호송대가 떠날 때 같이 여시오. 보급관에게 말하시오.' }];
  S.s2_gate_guard = [{ who: '성문 경비병', say: '호송대는 보급관 지휘요. 짐이 다 실리면 문을 열겠소.' }];
  S.s2_gate_guard2 = [{ who: '성문 경비병', say: '문은 열렸소. 길 조심하시오.' }];

  S.s2_quarter = st => {
    if (st.flags.s2_depart) return [{ who: '보급관', say: '호송대는 이미 떠났소.' }];
    return [
      { face: 'quarter', dir: 'player' },
      { who: '보급관', say: '도종 수도원행 호송대요. 해 뜨기 전에 떠나야 하오.' },
      { menu: { title: '출발할까?', cancel: 1, items: [
        { label: '출발한다', desc: '새벽도를 떠나 도종 수도원으로 향한다. (돌아올 수 없다)', on: () => 's2_depart' },
        { label: '아직이다', desc: '대장간, 휴식처, 거리를 둘러볼 수 있다.', on: () => [{ who: '보급관', say: '서두르시오. 짐은 기다려 주지 않소.' }] },
      ] } },
    ];
  };
  S.s2_depart = () => [
    { letterbox: true, hud: false },
    { face: 'player', dir: 1 },
    { who: '보급관', say: '호송대, 출발! 성문을 열어라!' },
    { flag: 's2_depart', do: w => { w.event('gate_open', { x: X(79), y: 13 * T }); } },
    { wait: 900 },
    { walk: 'player', to: X(82), speed: 1.0 },
    { music: null, fade: 2.5 },
  ].concat(BC.CY2.endChapter({
    title: '2장 · 성검 수여', flag: 's2_done', chapter: 3, respawn: ['s2_hub', 70, -1],
    next: ['s3_cloister', '1'], nextLabel: '3장 · 첫 경계',
  }));
})(typeof window !== 'undefined' ? window : globalThis);
