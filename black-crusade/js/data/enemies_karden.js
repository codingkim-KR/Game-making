/* Karden (카르덴), the black king: enemy defs for the survival encounter (B-VER-B01, chapter 4) and the
   final fight (E-PAL-B02, chapter 8). Behaviour: js/sim/boss_karden.js (BC.KardenSurvival / BC.Karden).
   Grades follow MJ's parry columns: all forms -> normal, straight + great only -> heavy, none -> unblockable.
   Damage ~ half of MJ's numbers (hero HP ~150-170 at levels 12-16). */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};
  const NOBOX = [-99999, -99999, 0, 0];
  const combo = box => e => (e.comboOff ? NOBOX : box);      // a later window of a combo (see BC.Karden.comboTick)
  const ring = (id, dmg, fb, rest, extra) => Object.assign({
    id, anim: 'inert', range: [0, 9999], dmg, grade: 'unblockable', knock: 3.2, ownBox: true, box: e => e.coreBox(id), turn: false,
    fb, rest, onStart: (e, a) => e.ringStart(a), onTick: (e, t, a) => e.ringTick(t, a),
  }, extra || {});

  Object.assign(BC.ENEMIES, {
    // ---- B-VER-B01: 45 s survival. hp = the armour's integrity (emptied or posture broken -> 'armor' end)
    karden_survival: {
      name: '카르덴 · 검은 왕', short: '카르덴', sheet: 'boss_karden', cls: 'KardenSurvival', w: 16, h: 60,
      hp: 2400, atk: 1, defense: 16, post: 420, poise: 2, mass: 4, speed: 0.95, walk: 0.6, sight: 900, sightY: 300,
      boss: true, exp: 0, coin: 0, mat: 'armor', corpse: 1e9, grace: 72, rest: 34, breakT: 120,
      parryStagger: true, parryT: 34, parryPost: 0.8, dmgWave: 35, surviveT: 45 * 60, anims: {},
      attacks: [
        // A01 낯익은 서약베기: the hero's oath cut, one long horizontal arc (normal)
        { id: 'oath', anim: 'oath', range: [0, 92], dmg: 33, knock: 3.0, lunge: [[-6, 3.0], [0, 3.4]], fric: 0.25, fb: [60, 9, 60] },
        // A02 한걸음 단죄: the point drops, dust along the floor, one straight step-dash (heavy)
        { id: 'step', anim: 'step', kind: 'thrust', range: [40, 200], dmg: 38, grade: 'heavy', knock: 3.8, ownBox: true, box: [2, -58, 54, 50],
          lunge: [[0, 7.4]], fric: 0.2, activeWhileFast: 3, lockFace: 14, cd: 150, fb: [72, 9, 72], onTick: (e, t, a) => e.stepTick(t, a) },
        // A03 공명 꺾기 (15 s+): the floor beams (left half, then right half; the centre is safe) (unblockable)
        { id: 'break', anim: 'break', range: [0, 9999], grade: 'unblockable', ownBox: true, box: null, turn: false, cd: 420, rest: 40,
          fbHits: [[84, 93], [123, 132]], fbTotal: 198, onStart: (e, a) => e.breakStart(a) },
        // A04 멈춘 처형 (30 s+): overhead, held, one wide chop into the floor (unblockable)
        { id: 'execute', anim: 'execute', range: [0, 96], dmg: 45, grade: 'unblockable', knock: 4.4, launch: -3.0, ownBox: true, box: [6, -54, 88, 54],
          lunge: [[0, 3.0]], cd: 240, rest: 40, fb: [108, 9, 90], onTick: (e, t, a) => e.executeTick(t, a) },
      ],
    },

    // ---- E-PAL-B02: the final fight. hp = the body (phases 1-2, phase 2 at 60 %); coreHp = phase 3
    karden: {
      name: '카르덴 · 검은 왕', coreName: '카르덴 · 드러난 성핵', short: '카르덴', sheet: 'boss_karden', sheet2: 'boss_karden2', cls: 'Karden',
      w: 16, h: 60, hp: 3300, coreHp: 1700, atk: 1, defense: 24, post: 320, poise: 2, mass: 4, speed: 1.0, walk: 0.6,
      sight: 900, sightY: 300, boss: true, exp: 684, coin: 280, mat: 'armor', corpse: 1e9, grace: 72, rest: 68, breakT: 130,
      parryStagger: true, parryT: 40, dmgPillar: 30, dmgBeats: 40, anims: {},
      attacks: [
        // A01 무너진 영웅의 첫 획: the hero's basic stance one breath late, two cuts (normal)
        { id: 'first', anim: 'first', range: [0, 96], dmg: 21, knock: 2.8, lunge: [[0, 2.8]], boxes: [[9, -46, 44, 37], combo([8, -77, 44, 49])],
          fbHits: [[54, 63], [93, 102]], fbTotal: 141, onTick: (e, t, a) => e.comboTick(t, a) },
        // A02 돌아갈 수 없는 전진: a resonance line where it ends, the dash, a vertical cut (heavy)
        { id: 'advance', anim: 'advance', kind: 'thrust', range: [50, 230], dmg: 42, grade: 'heavy', knock: 4.0, ownBox: true,
          boxes: [[-2, -56, 42, 54], [6, -60, 54, 60]], lunge: [[0, 8.4]], fric: 0.2, lockFace: 14, cd: 200,
          fbHits: [[72, 80], [80, 89]], fbTotal: 167, onStart: (e, a) => e.advanceStart(a), onTick: (e, t, a) => e.advanceTick(t, a) },
        // A03 성핵의 네 박 (phase 2, only on the pillars' beat 0): four cells, one diagonal beam (unblockable)
        { id: 'beats', anim: 'beats', range: [0, 9999], grade: 'unblockable', ownBox: true, box: null, turn: false, cd: 560, rest: 36,
          fb: [90, 9, 78], onStart: (e, a) => e.beatsStart(a) },
        // A04 수복하지 못한 검례 (phase 2): sword to the chest, the helm drops, three hits, the last delayed (normal)
        { id: 'salute3', anim: 'salute3', range: [0, 110], dmg: 28, knock: 3.0, lungeEach: [0, 2.0], cd: 260,
          boxes: [[14, -45, 43, 20], combo([11, -43, 43, 20]), combo([14, -30, 35, 33])], fbHits: [[66, 71], [93, 98], [134, 140]], fbTotal: 236,
          onTick: (e, t, a) => e.comboTick(t, a) },
        // A05 노출핵의 갈라진 원 (phase 3): fixed order left -> up -> right; A06 남은 맥박: the ground pulse
        ring('ring_l', 42, [90, 9, 60], 24),
        ring('ring_u', 42, [90, 9, 60], 24),
        ring('ring_r', 42, [90, 9, 60], 24),
        ring('pulse', 48, [120, 9, 100], 120, { launch: -3.2, knock: 3.6 }),
      ],
    },
  });

  // bossbot entries (tools/test/bossbot.js)
  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    karden_survival: { room: 'arena_karden_verge', start: w => BC.C4K.startSurvival(w), boss: w => w.findTag('karden'), won: w => !!w.game.flags.karden1_done },
    karden: { room: 'arena_karden_throne', start: w => BC.C4K.startFinal(w), boss: w => w.findTag('karden'), won: w => !!w.game.flags.karden_down },
  });
})(typeof window !== 'undefined' ? window : globalThis);
