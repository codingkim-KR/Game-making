/* Cycle 1 · chapter 2 "성검 수여와 짧은 귀환": the road home from the Grey Gate, the holy-sword ceremony in
   the palace court, free time in the capital (Mare's forge, Iris's infirmary, Rowen's ring, the market) and
   the departure with the supply wagon. Also the menus of the holy sword that later chapters reuse:
   the altar menu (rest / resonance skills / form pair), the lineage choice and Mare's forge (BC.C2).
   Canon: the sword keeps the chosen form; Erne feels fragments of inherited stances, never memories;
   the mural is not decoded; Elian gets the order wrong and apologises; the king's praise is repeated word
   for word to Sein in cycle 2 (BC.C2.PRAISE). Rooms: js/data/rooms/c2.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const X = tx => tx * T + T / 2;
  const S = BC.STORY;
  const N = '';

  // the king's words at the ceremony (cycle 2 repeats them verbatim)
  const PRAISE = [
    '그대가 연 문으로 새벽이 들어왔다.',
    '이 검을 받으라. 다음 새벽도 그대 손에 맡긴다.',
  ];
  // Mare's upgrades: +4 attack each (BC.heroAtk)
  const FORGE = [
    { coin: 150, shards: 1 }, { coin: 300, shards: 2 }, { coin: 500, shards: 2 }, { coin: 750, shards: 3 }, { coin: 1000, shards: 3 },
  ];
  const FEEL = {
    long: '처음 쥐었던 그 무게 — 직검이다.',
    great: '두 손을 끌어내리는 그 무게 — 대검이다.',
    rapier: '손가락 끝까지 따라오는 가벼움 — 세검이다.',
  };
  const STANCE = {
    breach: '방패를 정면으로 밀어붙이던 누군가의 어깨.',
    pursuit: '적을 하늘로 몰아붙이던 누군가의 도약.',
    counter: '끝까지 기다렸다가 되받던 누군가의 손목.',
  };
  const W = f => BC.WEAPONS[f] || { name: f, desc: '' };
  const keys = () => (BC.KEYNAME && BC.KEYNAME[BC.input && BC.input.device === 'pad' ? 'pad' : 'kb']) || { s1: 'Q', s2: 'E', swap: 'R', act: 'W' };
  const toast = (t, c) => BC.C1 && BC.C1.toast(t, c);

  const C2 = BC.C2 = {
    PRAISE, FORGE,

    // ---------------------------------------------------------------- travel between distant places
    // fade to black, captions, load the room behind the black, fade back in (story steps)
    travel(room, entry, caps) {
      let arrived = false;
      return [{ letterbox: true, hud: false, fade: 'out', t: 900 }]
        .concat((caps || []).map(c => ({ cap: c[0], capT: c[1] || 2600 })))
        .concat([
          { do: () => { arrived = false; const gs = BC.game; if (gs && gs.enterRoom) gs.enterRoom(room, entry, () => { arrived = true; }); else arrived = true; } },
          { until: () => arrived },
          { wait: 300 },
          { fade: 'in', t: 900 },
        ]);
    },

    // ---------------------------------------------------------------- the holy sword
    grantSword(w, lineage) {
      const g = w.game, pr = g.prog, p = w.player;
      pr.lineage = lineage;
      pr.abilities.skills = true; pr.abilities.swap = true;
      pr.forms = pr.forms && pr.forms.length ? [pr.forms[0]] : [pr.form];
      BC.learnSkill(pr, BC.LINEAGE_FIRST[lineage]);
      g.flags.sword_granted = true;
      g.chapter = 2;
      if (p) { p.res = Math.max(p.res, 60); p.gainRes(0); }
      w.event('skill_fx', { kind: 'stance', x: p ? p.b.x : 0, y: p ? p.b.y : 0 });
    },
    lineageMenu() {
      return {
        title: '손에 남은 자세', width: 300,
        items: ['breach', 'pursuit', 'counter'].map(lin => {
          const L = BC.LINEAGES[lin], sk = BC.SKILLS[BC.LINEAGE_FIRST[lin]];
          return {
            label: L.name + ' — ' + sk.name,
            desc: STANCE[lin] + ' ' + sk.desc,
            on: w => {
              C2.grantSword(w, lin);
              return [
                { shake: [2, 14], sfx: { id: BC.SFX_FILES && BC.SFX_FILES.sword_resonance ? 'sword_resonance' : 'resonance_skill', vol: 0.9 } },
                { who: N, say: STANCE[lin] + ' 그 감각이 손끝에 남는다.' },
                { who: N, say: sk.name + '. 몸이 먼저 기억하는 것 같다. 기억은 아닌데도.' },
                { do: () => toast('공명 기술: ' + sk.name + ' (' + keys().s1 + ')', 0xe6c065) },
              ];
            },
          };
        }),
      };
    },
    // second form: the two forms the knight did not choose first
    formPickMenu(w, title, after) {
      const pr = w.game.prog, first = pr.forms[0];
      return {
        title: title || '두 번째 형태', width: 300,
        items: ['long', 'great', 'rapier'].filter(f => f !== first).map(f => ({
          label: W(f).name + (pr.forms[1] === f ? '  (지금)' : ''),
          desc: W(f).desc,
          on: w => {
            pr.forms = [first, f];
            w.game.flags.forge_met = true;
            toast('검 형태: ' + W(first).name + ' · ' + W(f).name + '  (' + keys().swap + '로 바꿔 쥔다)', 0xe6c065);
            w.event('swap', { who: w.player, form: w.player.form, x: w.player.b.x, y: w.player.b.y });
            return after ? after(w, f) : null;
          },
        })),
      };
    },

    // ---------------------------------------------------------------- altar menu (휴식 / 공명 기술 / 검 형태)
    altarMenu(w, altar) {
      const g = w.game, pr = g.prog;
      return {
        title: '휴식처', cancel: 3, width: 220,
        items: [
          { label: '휴식', desc: '체력과 회복약을 채우고 기록한다. 주위의 적이 다시 일어선다.', on: w => { if (altar) w.rest(altar); return null; } },
          { label: '공명 기술', desc: '두 칸 (' + keys().s1 + ' / ' + keys().s2 + ')에 넣을 기술을 고른다.' + (pr.fragments > 0 ? ' 전승 파편 ' + pr.fragments + '개.' : ''), disabled: !pr.abilities.skills, on: () => [{ menu: w => C2.skillsMenu(w, altar) }] },
          { label: '검 형태', desc: g.flags.forge_met ? '함께 들고 다닐 두 형태를 고른다. ' + keys().swap + '로 바꿔 쥔다.' : '마레의 대장간에서 두 번째 형태를 맞춘 뒤에.', disabled: !g.flags.forge_met, on: () => [{ menu: w => C2.formsMenu(w, altar) }] },
          { label: '떠나기', on: () => null },
        ],
      };
    },
    skillName(id) { return id && BC.SKILLS[id] ? BC.SKILLS[id].name : '— 비어 있음 —'; },
    skillDesc(id) { const s = BC.SKILLS[id]; return s.desc + '  [공명 ' + s.cost + ' · ' + s.cd + '초]'; },
    skillsMenu(w, altar) {
      const pr = w.game.prog, K = keys();
      const items = [
        { label: K.s1 + '   ' + C2.skillName(pr.skills[0]), desc: pr.skills[0] ? C2.skillDesc(pr.skills[0]) : '비어 있다.', on: () => [{ menu: w => C2.pickSkillMenu(w, 0, altar) }] },
        { label: K.s2 + '   ' + C2.skillName(pr.skills[1]), desc: pr.skills[1] ? C2.skillDesc(pr.skills[1]) : '비어 있다.', on: () => [{ menu: w => C2.pickSkillMenu(w, 1, altar) }] },
      ];
      if (pr.fragments > 0) items.push({ label: '전승 파편 ' + pr.fragments + ' — 새 기술', desc: '파편에 남은 자세 하나를 깨운다.', on: () => [{ menu: w => C2.learnMenu(w, altar) }] });
      items.push({ label: '돌아가기', on: () => altar ? [{ menu: w => C2.altarMenu(w, altar) }] : null });
      return { title: '공명 기술', items, cancel: items.length - 1, width: 300 };
    },
    pickSkillMenu(w, slot, altar) {
      const pr = w.game.prog;
      const owned = BC.SKILL_ORDER.filter(id => BC.skillOwned(pr, id));
      const items = owned.map(id => ({
        label: '[' + BC.LINEAGES[BC.SKILLS[id].lineage].name + '] ' + BC.SKILLS[id].name + (pr.skills[slot] === id ? '  ·' : ''),
        desc: C2.skillDesc(id),
        on: () => { BC.equipSkill(pr, slot, id); return [{ menu: w => C2.skillsMenu(w, altar) }]; },
      }));
      items.push({ label: '비우기', desc: '이 칸을 비워 둔다.', on: () => { pr.skills[slot] = null; return [{ menu: w => C2.skillsMenu(w, altar) }]; } });
      items.push({ label: '돌아가기', on: () => [{ menu: w => C2.skillsMenu(w, altar) }] });
      return { title: (slot ? keys().s2 : keys().s1) + ' 칸', items, cancel: items.length - 1, width: 300 };
    },
    // a fragment wakes the other skill of a lineage already held, or the first skill of a new lineage
    learnable(pr) {
      const out = [];
      for (const lin of ['breach', 'pursuit', 'counter']) {
        const ids = BC.SKILL_ORDER.filter(id => BC.SKILLS[id].lineage === lin);
        const has = ids.filter(id => BC.skillOwned(pr, id));
        if (has.length === ids.length) continue;
        if (has.length) out.push(...ids.filter(id => !BC.skillOwned(pr, id)));
        else out.push(BC.LINEAGE_FIRST[lin]);
      }
      return out;
    },
    learnMenu(w, altar, back) {
      const pr = w.game.prog;
      const items = C2.learnable(pr).map(id => ({
        label: '[' + BC.LINEAGES[BC.SKILLS[id].lineage].name + '] ' + BC.SKILLS[id].name,
        desc: C2.skillDesc(id),
        on: w => {
          pr.fragments = Math.max(0, (pr.fragments || 0) - 1);
          BC.learnSkill(pr, id);
          w.event('skill_fx', { kind: 'stance', x: w.player.b.x, y: w.player.b.y });
          toast('공명 기술: ' + BC.SKILLS[id].name, 0xe6c065);
          return [{ who: N, say: '파편 속 자세 하나가 손목으로 스며든다. ' + BC.SKILLS[id].name + '.' }].concat(back === false ? [] : [{ menu: w => C2.skillsMenu(w, altar) }]);
        },
      }));
      items.push({ label: back === false ? '나중에' : '돌아가기', desc: '파편은 휴식처에서 언제든 쓸 수 있다.', on: () => back === false ? null : [{ menu: w => C2.skillsMenu(w, altar) }] });
      return { title: '전승 파편 ' + (pr.fragments || 0), items, cancel: items.length - 1, width: 300 };
    },
    formsMenu(w, altar) {
      const pr = w.game.prog, f = pr.forms;
      return {
        title: '검 형태', cancel: 2, width: 280,
        items: [
          { label: '첫째   ' + W(f[0]).name, desc: W(f[0]).desc, on: () => [{ menu: w => C2.formSlotMenu(w, 0, altar) }] },
          { label: '둘째   ' + (f[1] ? W(f[1]).name : '—'), desc: f[1] ? W(f[1]).desc : '비어 있다.', on: () => [{ menu: w => C2.formSlotMenu(w, 1, altar) }] },
          { label: '돌아가기', on: () => altar ? [{ menu: w => C2.altarMenu(w, altar) }] : null },
        ],
      };
    },
    formSlotMenu(w, k, altar) {
      const pr = w.game.prog, other = pr.forms[1 - k];
      const items = ['long', 'great', 'rapier'].filter(f => f !== other).map(f => ({
        label: W(f).name + (pr.forms[k] === f ? '  ·' : ''), desc: W(f).desc,
        on: w => {
          pr.forms[k] = f;
          const p = w.player;
          if (pr.forms.indexOf(p.form) < 0) p.setForm(pr.forms[0]);
          w.event('swap', { who: p, form: p.form, x: p.b.x, y: p.b.y });
          return [{ menu: w => C2.formsMenu(w, altar) }];
        },
      }));
      items.push({ label: '돌아가기', on: () => [{ menu: w => C2.formsMenu(w, altar) }] });
      return { title: k ? '둘째 형태' : '첫째 형태', items, cancel: items.length - 1, width: 280 };
    },

    // ---------------------------------------------------------------- Mare's forge
    forgeMenu(w) {
      const pr = w.game.prog, lv = pr.upgrade || 0, next = FORGE[lv], atk = BC.heroAtk(pr);
      const items = [];
      if (next) items.push({
        label: '검 강화   +' + lv + ' → +' + (lv + 1),
        desc: '은화 ' + next.coin + ' · 성검 조각 ' + next.shards + '   (가진 것: 은화 ' + (pr.coin || 0) + ' · 조각 ' + (pr.shards || 0) + ')   공격력 ' + atk + ' → ' + (atk + 4),
        on: w => C2.upgrade(w),
      });
      else items.push({ label: '검 강화   +' + lv + ' (끝)', desc: '더는 손댈 데가 없다. 공격력 ' + atk, on: () => [{ who: '마레', say: '이 이상 손대면 검이 아니라 내 욕심이 돼.' }, { menu: w => C2.forgeMenu(w) }] });
      items.push({ label: w.game.flags.forge_met ? '두 번째 형태 바꾸기' : '두 번째 형태 맞추기', desc: '지금 둘째 형태: ' + (pr.forms[1] ? W(pr.forms[1]).name : '없음'), on: () => [{ menu: w => C2.formPickMenu(w, '두 번째 형태', () => [{ who: '마레', say: '손잡이에 표시해 뒀어. 바꿔 쥘 때 엄지가 먼저 알 거야.' }, { menu: w => C2.forgeMenu(w) }]) }] });
      items.push({ label: '이야기', desc: '마레와 이야기한다.', on: () => (S.c2_mare_talk(w.game)).concat([{ menu: w => C2.forgeMenu(w) }]) });
      items.push({ label: '나가기', on: () => [{ anim: 'mare', name: 'hammer' }] });
      return { title: '마레의 대장간', items, cancel: items.length - 1, width: 320 };
    },
    upgrade(w) {
      const pr = w.game.prog, lv = pr.upgrade || 0, next = FORGE[lv];
      if (!next) return [{ menu: w => C2.forgeMenu(w) }];
      const lackC = (pr.coin || 0) < next.coin, lackS = (pr.shards || 0) < next.shards;
      if (lackC || lackS) {
        return [
          { anim: 'mare', name: 'talk' },
          { who: '마레', say: lackS ? '성검 조각이 모자라. 성검에서 떨어져 나온 조각이라 아무 쇠로나 못 메워.' : '은화가 모자라. 숯값도 안 나와.' },
          { menu: w => C2.forgeMenu(w) },
        ];
      }
      pr.coin -= next.coin; pr.shards -= next.shards; pr.upgrade = lv + 1;
      return [
        { anim: 'mare', name: 'hammer' },
        { sfx: 'hit_armor', wait: 350 }, { sfx: 'hit_armor', wait: 350 }, { sfx: { id: 'hit_heavy', vol: 0.8 }, wait: 500, shake: [1.5, 8] },
        { anim: 'mare', name: 'inspect' },
        { who: '마레', say: lv === 0 ? '됐어. 날을 다시 세우고 손잡이도 새로 감았어. 이번엔 엄지 힘 좀 빼.' : '됐어. 이 정도면 쇳덩이 갑옷도 갈라질 거야.' },
        { do: w => toast('검 강화 +' + pr.upgrade + ' · 공격력 ' + BC.heroAtk(pr), 0xe6c065) },
        { anim: 'mare', name: 'idle' },
        { menu: w => C2.forgeMenu(w) },
      ];
    },

    // ---------------------------------------------------------------- Rowen's drill (c1_ring)
    startDrill(w) {
      const g = w.game;
      g.flags.c2_drill = true;
      w.c2DrillHits = 0;
      for (const [k, tx] of [[0, 14], [1, 19], [2, 24]]) {
        if (w.ents.some(e => e.tag === 'c2_dummy' + k && !e.dead)) continue;
        w.spawn({ t: 'enemy', k: 'c2_dummy', tag: 'c2_dummy' + k, face: 1 }, X(tx), 14 * T);
      }
    },
    drillTick(w) {
      const g = w.game;
      if (!g.flags.c2_drill || g.flags.c2_drill_done) return;
      // one count per skill use that lands (a dash that strikes a target three times is still one)
      for (const e of w.events) if (e.type === 'skill') w.c2DrillArmed = true;
      else if (e.type === 'hit' && e.skill && w.c2DrillArmed && e.target && e.target.kind === 'c2_dummy') {
        w.c2DrillArmed = false;
        w.c2DrillHits = (w.c2DrillHits || 0) + 1;
        if (w.c2DrillHits === 1) BC.C1.bark(w, 'rowen', '그거다. 한 번 더.', 1400);
        else if (w.c2DrillHits === 2) BC.C1.bark(w, 'rowen', '...어디서 배운 자세야?', 1600);
      }
      if ((w.c2DrillHits || 0) >= 3 && !w.c2DrillEnd) { w.c2DrillEnd = true; BC.C1.later(w, 'c2_drill_end'); }
      // the knight needs resonance for the drill: the dummies give it back quickly
      const p = w.player;
      if (p.res < 30 && w.tick % 30 === 0 && w.ents.some(e => e.kind === 'c2_dummy' && !e.dead)) p.gainRes(2);
    },
    endDrill(w) {
      for (const e of w.ents) if (e.kind === 'c2_dummy') { e.dead = true; e.remove = true; w.event('kill', { x: e.b.x, y: e.b.y - 20 }); }
    },

    // ---------------------------------------------------------------- departure
    gateOpen(g) { return !!g.flags.c1_depart && (!g.flags.c1_done || !!g.flags.c2_depart); },
  };

  // =============================================================== scenes
  // ---- the road home (end of chapter 1 → the court)
  S.c2_travel = () => C2.travel('c1_court', { x: X(24), y: 14 * T, face: 1 }, [
    ['2장 · 성검 수여와 짧은 귀환', 3400],
    ['사흘 뒤 — 새벽도, 왕궁 안뜰', 2400],
  ]).concat([{ do: w => w.startStory('c2_ceremony') }]);
  S.c2_inner_door = st => st.flags.sword_granted
    ? [{ who: '수비병', say: '왕도로 가는 길은 이미 다녀오셨잖소. 홍로성 소식은 들으셨소?' }]
    : [{ who: N, say: '왕도로 가는 수레가 문 밖에서 기다린다.' }, { do: w => w.startStory('c2_travel') }];

  // ---- the ceremony
  S.c2_ceremony = st => {
    const pr = st.prog;
    return [
      { letterbox: true, hud: false, music: 'ceremony', fade: 1.5, flag: 'c2_cer_on' },
      { cap: '왕궁 안뜰 · 성검 수여식', capT: 2400 },
      { walk: 'player', to: X(37), speed: 0.9, face: 1 },
      { face: 'c2_rowen', dir: 'player' },
      { who: '근위병', say: '후보생 에른, 앞으로!' },
      { cam: 'c2_alder', k: 0.05 },
      { anim: 'player', name: 'kneel' },
      { wait: 700 },
      { walk: 'c2_elian', to: X(41), speed: 0.8 },
      { anim: 'c2_elian', name: 'talk' },
      { who: '엘리안 왕자', say: '회색문을 연 기사 에른에게, 왕국은 이 검을—' },
      { anim: 'c2_elian', name: 'stumble', wait: 500 },
      { who: '엘리안 왕자', say: '...아. 맹세를 먼저 받아야 했죠. 죄송합니다, 아버지.' },
      { anim: 'c2_elian', name: 'bow', wait: 600 },
      { who: '알데르 왕', say: '괜찮다. 오늘은 기다릴 만한 날이다.' },
      { anim: 'c2_elian', name: 'idle' },
      { walk: 'c2_elian', to: X(43), speed: 0.8, faceAfter: -1 },
      { walk: 'c2_alder', to: X(40), speed: 0.6, faceAfter: -1 },
      { who: '알데르 왕', say: '에른. 고개를 들어라.' },
      { anim: 'c2_alder', name: 'raise_hand' },
      { who: '알데르 왕', say: PRAISE[0] },
      { who: '알데르 왕', say: PRAISE[1] },
      { anim: 'c2_alder', name: 'grip' },
      { anim: 'player', name: 'receive', wait: 900 },
      { do: w => w.event('skill_fx', { kind: 'stance', x: w.player.b.x, y: w.player.b.y }), shake: [2, 20], sfx: { id: BC.SFX_FILES && BC.SFX_FILES.sword_grant ? 'sword_grant' : 'resonance_skill', vol: 1 } },
      { do: (w, ui) => { const gs = BC.game; if (gs && gs.cameras) gs.cameras.main.flash(500, 255, 244, 214, true); } },
      { wait: 600 },
      { who: N, say: '검이 손 안에서 모양을 바꾼다. ' + FEEL[pr.form || 'long'] },
      { who: N, say: '낯선 감각이 손목을 타고 올라온다. 누군가의 발 디딤. 누군가의 호흡.' },
      { who: N, say: '기억은 아니다. 자세만 남아 있다.' },
      { menu: () => C2.lineageMenu() },
      { anim: 'c2_alder', name: 'idle' },
      { anim: 'player', name: 'salute', wait: 700 },
      { who: '엘리안 왕자', say: '축하합니다, 기사 에른. ...이번엔 순서대로 말했죠?' },
      { who: '알데르 왕', say: '회색문의 일은 로웬에게서 들었다. 그래도 그대의 입으로 짧게 듣고 싶구나.' },
      { anim: 'player', name: 'idle' },
      { who: '에른', say: '피난 수레는 모두 성 안으로 들어왔습니다. 수비대도 무사합니다.' },
      { who: '에른', say: '...지휘관은 쓰러지기 전에 왕국식 경례를 했습니다.' },
      { wait: 700 },
      { who: '알데르 왕', say: '...그런가. 수고했다.' },
      { who: '알데르 왕', say: '홍로성에서 구원 요청이 왔다. 보급 수레가 내일 새벽 성문을 나선다.' },
      { who: '알데르 왕', say: '그때까지는 쉬어라. 새벽도는 그대의 집이다.' },
      { anim: 'c2_elian', name: 'talk' },
      { who: '엘리안 왕자', say: '대장간의 마레가 그 검을 보고 싶어 했어요. 의무실의 이리스도요.' },
      { anim: 'c2_elian', name: 'idle' },
      { walk: 'c2_alder', to: X(58), speed: 0.6, nowait: true },
      { walk: 'c2_elian', to: X(58), speed: 0.7 },
      { do: w => { for (const tg of ['c2_alder', 'c2_elian']) { const e = w.findTag(tg); if (e) { e.dead = true; e.remove = true; } } } },
      { cam: 'c2_rowen', k: 0.05 },
      { walk: 'c2_rowen', to: X(33), speed: 1.1, faceAfter: 1 },
      { anim: 'c2_rowen', name: 'tap' },
      { who: '로웬', say: '기사 에른이라. ...입에 안 붙네.' },
      { anim: 'c2_rowen', name: 'talk' },
      { who: '로웬', say: '대련장에 있을게. 떠나기 전에 그 검 한 번 보여 줘.' },
      { anim: 'c2_rowen', name: 'idle' },
      { walk: 'c2_rowen', to: X(1), speed: 1.4, nowait: true },
      { cam: null, music: 'dawn_city', fade: 2.5 },
      { flag: ['c2_hub'], do: w => { if (w.game.saveNow) w.game.saveNow(); } },
      { letterbox: false, hud: true },
      { do: w => { const k = keys(); toast(k.s1 + ' / ' + k.s2 + ': 공명 기술 — 공명 게이지를 쓴다', 0xe6c065); toast('휴식처에서 기술과 형태를 바꿀 수 있다', 0xcfc6b0); } },
    ];
  };

  // ---- court, after the ceremony
  S.c2_court_guard = [{ who: '근위병', say: '기사 에른, 축하하오. 홍로성 보급 수레는 성문 광장에서 떠나오.' }];
  S.c2_court_oldman = [
    { who: '노인', say: '성검이 다시 깨어났구려. 영웅상 앞에서 받으니 그럴듯하오.' },
    { who: '노인', say: '저 양반도 처음엔 자네처럼 무릎을 꿇었겠지.' },
  ];
  S.c2_court_woman = [{ who: '시민', say: '왕자님이 또 순서를 틀리셨죠? 그래도 다들 웃었으니 됐어요.' }];
  S.c2_court_child = [
    { who: '아이', say: '기사님! 이제 진짜 기사님이죠? 성검 한 번만 보여 주세요!' },
    { who: '에른', say: '날은 만지지 마. 손잡이만.' },
    { who: '아이', say: '...손잡이가 반질반질해요.' },
  ];
  S.c2_infirmary_locked = [{ who: N, say: '의무실 문이다. 안에서 약초 냄새가 난다.' }];

  // ---- Mare's forge
  S.c2_mare = st => {
    if (st.flags.forge_met) return [{ anim: 'mare', name: 'talk' }, { who: '마레', say: '왔어? 불 앞이라 덥다.' }, { menu: w => C2.forgeMenu(w) }];
    return [
      { letterbox: true },
      { anim: 'mare', name: 'hammer', wait: 600 },
      { face: 'mare', dir: 'player' },
      { anim: 'mare', name: 'talk' },
      { who: '마레', say: '...거기 서 있지 말고 들어와. 불 앞이라 덥다.' },
      { who: '마레', say: '그게 성검이라고? 이리 줘 봐.' },
      { anim: 'mare', name: 'inspect', wait: 900 },
      { who: '마레', say: '날은 멀쩡하네. 문제는 손잡이야. 가죽이 한쪽만 닳았어.' },
      { who: '마레', say: '엄지로 너무 눌러. 회색문에서 버티느라 그랬겠지.' },
      { who: '에른', say: '...성검인데, 손잡이 얘기부터 해?' },
      { anim: 'mare', name: 'talk' },
      { who: '마레', say: '다들 이걸 보면 무릎부터 꿇던데. 나한텐 손잡이 갈 때 된 검이야.' },
      { who: '마레', say: '근데 이상하네. 이 검, 형태를 하나 더 기억할 수 있게 생겼어.' },
      { who: '마레', say: '두 번째로 쥘 형태를 골라. 손잡이 감는 김에 맞춰 줄게.' },
      { menu: w => C2.formPickMenu(w, '두 번째 형태') },
      { anim: 'mare', name: 'hammer', wait: 700 },
      { who: '마레', say: '됐어. 바꿔 쥘 땐 손목을 한 번 털어. 검이 알아들을 거야.' },
      { do: w => toast(keys().swap + ': 검 형태 바꾸기', 0xe6c065) },
      { anim: 'mare', name: 'talk' },
      { who: '마레', say: '날을 더 세우고 싶으면 은화랑 성검 조각을 가져와. 조각은 성검에서 떨어져 나온 거라 아무 데서나 안 나와.' },
      { who: '마레', say: '...위층 선반에 하나 굴러다니던데. 가져가든지.' },
      { letterbox: false },
      { menu: w => C2.forgeMenu(w) },
    ];
  };
  S.c2_mare_talk = st => {
    const lines = [
      ['마레', '검은 쓰는 사람 손을 닮아. 네 손잡이는 늘 왼쪽부터 닳더라.'],
      ['마레', '홍로성 대장장이들은 쇳물을 다룰 줄 알아. 근데 손잡이는 못 감아. 내 말 믿어.'],
      ['마레', '성검이든 뭐든, 부러지면 다시 녹여서 두들기면 돼. 사람은 그게 안 되니까 조심하고.'],
    ];
    const i = (st.flags.c2_mare_n = ((st.flags.c2_mare_n || 0) + 1)) % lines.length;
    return [{ anim: 'mare', name: 'talk' }, { who: lines[i][0], say: lines[i][1] }, { anim: 'mare', name: 'idle' }];
  };
  S.c2_forge_shelf = [{ who: N, say: '쇠 부스러기 사이에 희미하게 빛나는 조각이 끼어 있다.' }];

  // ---- Iris's infirmary
  S.c2_iris = st => {
    if (st.flags.iris_met) {
      const later = [
        [['이리스', '균열은 그대로예요. 늘지만 않으면 돼요.']],
        [['이리스', '공명을 끌어 쓴 날 밤에는 손이 저릴 거예요. 그게 정상이에요. ...정상이라고 적어 뒀어요.']],
        [['이리스', '홍로성까지 가는 길에 약초를 보면 따 와요. 회색꽃 말고, 노란 거요.']],
      ];
      const n = (st.flags.c2_iris_n = ((st.flags.c2_iris_n || 0) + 1)) % later.length;
      return [{ anim: 'iris', name: 'talk' }].concat(later[n].map(l => ({ who: l[0], say: l[1] }))).concat([{ anim: 'iris', name: 'write' }]);
    }
    return [
      { letterbox: true },
      { face: 'iris', dir: 'player' },
      { anim: 'iris', name: 'talk' },
      { who: '이리스', say: '에른? 회색문에서 돌아온 후보생... 아니, 이제 기사님이죠.' },
      { who: '이리스', say: '손 좀 보여 주세요. 검을 쥐는 손이요.' },
      { walk: 'iris', to: X(17), speed: 0.8, faceAfter: -1 },
      { anim: 'iris', name: 'tend', wait: 900 },
      { who: N, say: '손등의 성흔 위로 가는 금이 몇 줄 번져 있다.' },
      { who: '이리스', say: '성흔에 금이 갔네요. 공명을 너무 끌어 쓰면 이렇게 돼요.' },
      { anim: 'iris', name: 'write', wait: 600 },
      { who: '이리스', say: '기록해 둘게요. 날짜, 위치, 길이. ...아프진 않죠?' },
      { who: '에른', say: '전혀.' },
      { anim: 'iris', name: 'talk' },
      { who: '이리스', say: '그게 더 문제예요.' },
      { who: '이리스', say: '회복약 병 하나 더 챙겨 가세요. 홍로성까지는 멀어요.' },
      { do: w => { const pr = w.game.prog; pr.flaskMax = (pr.flaskMax || 3) + 1; w.player.flasks = pr.flaskMax; pr.flasks = pr.flaskMax; w.event('pickup', { item: 'flask', amount: 1, x: w.player.b.x, y: w.player.b.y - 20, name: '회복약 병' }); } },
      { flag: 'iris_met' },
      { who: '이리스', say: '균열이 늘면 꼭 다시 와요. 기록은 제가 할 테니까.' },
      { anim: 'iris', name: 'write' },
      { letterbox: false },
    ];
  };
  S.c2_patient_a = [{ who: '부상병', say: '회색문에서 다리를 다쳤소. 이리스 선생 말로는 한 달이면 걷는다더군.' }];
  S.c2_patient_b = [{ who: '부상병', say: '기사님 덕에 살았소. ...다음엔 나도 홍로성에 데려가 주시오. 농담이오.' }];
  S.c2_ledger = [
    { who: N, say: '이리스의 기록부. 이름과 날짜 옆에 작은 그림이 그려져 있다.' },
    { who: N, say: '맨 아래 새로 적힌 줄: 「에른 — 성흔 균열 세 줄, 왼손등. 통증 없음(?)」' },
  ];

  // ---- Rowen: the promise and the drill (c1_ring)
  S.c2_rowen = st => [
    { face: 'rowen', dir: 'player' },
    { anim: 'rowen', name: 'talk' },
    { who: '로웬', say: '왔네. 성검이라며. ...표적 세 개 세워 놨어. 공명 기술로 쳐 봐.' },
    { menu: { title: '로웬의 수련', items: [
      { label: '수련한다', desc: '표적을 공명 기술로 세 번 맞힌다. 공명이 모자라면 평소처럼 베어서 채운다.', on: w => { C2.startDrill(w); return [{ who: '로웬', say: '공명은 베고 막을수록 찬다. 모자라면 평소처럼 베어서 채워.' }, { anim: 'rowen', name: 'idle' }, { do: w => BC.C1.toast(keys().s1 + ' / ' + keys().s2 + ': 공명 기술', 0xe6c065) }]; } },
      { label: '이야기만 한다', desc: '수련은 나중에.', on: () => S.c2_promise(st) },
    ] } },
  ];
  S.c2_promise = st => {
    if (st.flags.c2_promise) return [{ who: '로웬', say: '약속 잊지 마. 망토 걸고.' }, { anim: 'rowen', name: 'idle' }];
    return [
      { anim: 'rowen', name: 'talk' },
      { who: '로웬', say: '홍로성이라. 거긴 쇳물 냄새 때문에 사흘은 밥맛이 없을 거다.' },
      { who: '로웬', say: '...에른. 돌아오면 진짜 결투를 하자. 목검 말고.' },
      { who: '에른', say: '이번엔 봐주지 마.' },
      { anim: 'rowen', name: 'shoulder' },
      { who: '로웬', say: '기사단 망토 걸고. 약속이다.' },
      { flag: 'c2_promise' },
      { anim: 'rowen', name: 'idle' },
    ];
  };
  S.c2_drill_end = st => [
    { letterbox: true },
    { do: w => C2.endDrill(w) },
    { face: 'rowen', dir: 'player' },
    { anim: 'rowen', name: 'talk' },
    { who: '로웬', say: '...그 자세, 어디서 배웠어? 내가 가르친 건 아닌데.' },
    { who: '에른', say: '모르겠어. 검이 먼저 움직여.' },
    { who: '로웬', say: '흠. 검이 사람을 가르치는 건 처음 보네.' },
    { flag: 'c2_drill_done' },
    { do: w => { w.game.prog.fragments = (w.game.prog.fragments || 0) + 1; w.event('pickup', { item: 'fragment', amount: 1, x: w.player.b.x, y: w.player.b.y - 30, name: '전승 파편' }); w.event('skill_fx', { kind: 'stance', x: w.player.b.x, y: w.player.b.y }); } },
    { who: N, say: '손끝에 또 하나의 자세가 걸린다. 아직 이름이 없다.' },
    { menu: w => C2.learnMenu(w, null, false) },
  ].concat(S.c2_promise(st)).concat([{ letterbox: false }]);
  S.c2_rowen_after = st => st.flags.c2_promise ? [{ who: '로웬', say: '약속 잊지 마. 돌아와서 결투. 망토 걸고.' }] : S.c2_promise(st);
  S.c2_ring_cadet = [{ who: '후보생', say: '에른 선배가 기사가 됐대! ...아, 기사님이라고 불러야 하나?' }];

  // ---- the market after the Grey Gate
  S.c2_baker = st => [{ who: '빵집 주인', say: st.flags.bread_done ? '그때 그 꼬마, 오늘 아침엔 동전을 들고 왔더라고요. 기사님 얘기를 하면서요.' : '회색문이 다시 열렸다면서요! 오늘 빵은 반값이에요. ...기사님만요.' }];
  S.c2_mason = [{ who: '석공', say: '회색문 돌을 새로 떠야 한다는군. 덕분에 일감이 넘쳐.' }];
  S.c2_worker = [{ who: '일꾼', say: '수여식 봤어요? 저는 일하느라... 종소리만 들었어요.' }];
  S.c2_worker2 = [{ who: '일꾼', say: '위에서 보니까 안뜰 행렬이 다 보이더라!' }];
  S.c2_clerk = [
    { who: '서기', say: '피난민 등록이 하루 만에 두 배가 됐소. 회색문 길이 열렸으니까.' },
    { who: '서기', say: '이름, 고향, 식구 수. 이번엔 웃으면서 말하더군.' },
  ];
  S.c2_refugee_a = [{ who: '피난민', say: '수레가 들어왔어요. 우리 마을 사람들도 다 왔고요.' }];
  S.c2_refugee_b = [{ who: '피난민', say: '배급표를 받았소. 해 지기 전에. 기사님 덕분이오.' }];
  S.c2_refugee_c = [{ who: '피난민', say: '애 아버지가 돌아왔어요. 다리를 다쳤지만... 살아 있어요. 지금 의무실에 있어요.' }];
  S.c2_gear_a = [{ who: '수비병', say: '홍로성 보급 수레에 실을 짐이 산더미야. 화약, 붕대, 밀가루...' }];
  S.c2_gear_b = [{ who: '수비병', say: '기사님, 홍로성으로 가신다고요? 거긴 쇳물 냄새가 진동한다던데.' }];
  S.c2_forge_locked = [{ who: N, say: '대장간 문이다. 안에서 망치 소리가 난다.' }];

  // ---- departure (c1_citygate)
  S.c2_quarter = st => {
    if (st.flags.c2_depart) return [{ who: '보급관', say: '다음 수레는 아직이오. (3장 · 홍로성 공방 — 준비 중)' }];
    return [
      { face: 'quarter', dir: 'player' },
      { who: '보급관', say: '홍로성행 보급 수레요. 해 뜨기 전에 떠나야 하오.' },
      { menu: { title: '출발할까?', cancel: 1, items: [
        { label: '출발한다', desc: '새벽도를 떠나 홍로성으로 향한다. (돌아올 수 없다)', on: () => 'c2_depart' },
        { label: '아직이다', desc: '대장간, 의무실, 대련장에 들를 수 있다.', on: () => [{ who: '보급관', say: '서두르시오. 짐은 기다려 주지 않소.' }] },
      ] } },
    ];
  };
  S.c2_depart = st => {
    const f = st.flags, steps = [{ letterbox: true, hud: false }];
    if (!f.forge_met) steps.push(
      { spawn: { t: 'npc', sheet: 'npc_mare', tag: 'mare', name: '마레', x: 1, y: 13, face: 1 } },
      { walk: 'mare', to: X(17), speed: 2.0 },
      { face: 'player', dir: 'mare' },
      { anim: 'mare', name: 'talk' },
      { who: '마레', say: '거기 서! 손잡이도 안 보여 주고 가려고?' },
      { anim: 'mare', name: 'inspect', wait: 700 },
      { who: '마레', say: '...역시 한쪽만 닳았네. 그리고 이 검, 형태를 하나 더 기억할 수 있어. 하나 골라.' },
      { menu: w => C2.formPickMenu(w, '두 번째 형태') },
      { who: '마레', say: '됐어. 바꿔 쥘 땐 손목을 한 번 털어. 그리고 엄지 힘 빼.' },
    );
    if (!f.c2_promise) steps.push(
      { spawn: { t: 'npc', sheet: 'rowen', tag: 'rowen', name: '로웬', x: 1, y: 13, face: 1 } },
      { walk: 'rowen', to: X(14), speed: 2.0 },
      { face: 'player', dir: 'rowen' },
      { anim: 'rowen', name: 'talk' },
      { who: '로웬', say: '인사도 없이 가냐.' },
      { who: '로웬', say: '...에른. 돌아오면 진짜 결투를 하자. 목검 말고.' },
      { who: '에른', say: '이번엔 봐주지 마.' },
      { anim: 'rowen', name: 'shoulder' },
      { who: '로웬', say: '기사단 망토 걸고. 약속이다.' },
      { flag: 'c2_promise' },
      { anim: 'rowen', name: 'idle' },
    );
    steps.push(
      { face: 'player', dir: 1 },
      { who: '보급관', say: '수레를 출발시켜라! 성문을 열어라!' },
      { flag: 'c2_depart', do: w => { w.event('gate_open', { x: X(44), y: 13 * T }); } },
      { wait: 900 },
      { walk: 'player', to: X(46), speed: 1.0 },
      { music: null, fade: 2.5 },
      { fade: 'out', t: 1400 },
      { cap: '2장 · 성검 수여와 짧은 귀환 — 끝', capT: 3200 },
      { flag: 'c2_done', do: w => { const g = w.game; g.chapter = 3; g.respawn = { room: 'c1_citygate', x: X(40), y: 14 * T, face: 1 }; if (g.saveNow) g.saveNow(); } },
    );
    if (BC.ROOMS.c3_pass) steps.push(...C2.travel('c3_pass', { door: '1' }, [['3장 · 홍로성 공방', 3200]]).slice(1), { letterbox: false, hud: true });
    else steps.push(
      { cap: '3장 · 홍로성 공방 — 준비 중', capT: 3600 },
      { do: (w, ui) => { if (w.game.saveNow) w.game.saveNow(); if (ui && ui.toTitle) ui.toTitle(); } },
    );
    return steps;
  };
  S.c2_gate_closed = [{ who: '성문 경비병', say: '보급 수레가 떠날 때 같이 여오. 보급관에게 말하시오.' }];
  S.c2_square_woman = [{ who: '시민', say: '오빠가 회색문에서 돌아왔어요! 기사님 이름을 백 번은 말하더라고요.' }];

  // ---- training dummy for Rowen's drill: the copper target without its swings
  if (BC.ENEMIES.target && !BC.ENEMIES.c2_dummy) {
    // never fights back; yields and stands again (corpse > revive, so it is never cleared away)
    BC.ENEMIES.c2_dummy = Object.assign({}, BC.ENEMIES.target, { name: '수련 표적', attacks: [], hp: 90, revive: 90, corpse: 1e9, sight: 0, grace: 1e9 });
  }
})(typeof window !== 'undefined' ? window : globalThis);
