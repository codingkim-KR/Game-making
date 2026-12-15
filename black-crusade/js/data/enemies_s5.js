/* Enemy definitions for cycle 2 chapter 5: the ruined bell monastery (R-MON) thirty years on. The monastery's own
   people and animals, bent by the long silence. Trimmed for Sein at level 10 (HP ~ 147, ATK ~ 29): damage is
   absolute (atk 1, atk2 1, so cycle 2's x1.45 does not apply), 20-30 per ordinary hit and ~40 for the heavy ones;
   hp2 is the cycle-2 hp (8-10 long-sword cuts for the people, 4 for the sparrow). The menace comes from how they
   combine (a page wall you jump into a sparrow's stoop, a rope pull that drags you onto the goat's line), not speed.
   Numbers follow MJ's data (monsters.json): windup / active / recovery seconds x60 are the fallback timings `fb`
   (the sheet's own frame timing wins), damage = MJ's factor x ~30 (the rope pull trimmed to 24: its threat is where it drags you).
   Grades: parry by every form = normal, not by the rapier = heavy, by none = unblockable.
   Behaviour classes live in js/sim/mobs_s5.js (BC.S5Sparrow, S5Roper, S5Shelf, S5Goat, S5Archivist).
   The bell-keeper boss (R-MON-B01) is at the end of this file; its class is js/sim/boss_bellkeeper.js. */
'use strict';
(function (root) {
  const BC = root.BC;
  BC.ENEMIES = BC.ENEMIES || {};
  const E = BC.ENEMIES;

  const featherTick = (e, t, a) => e.featherTick(t, a);
  const pullTick = (e, t) => e.pullTick(t);
  const haulStart = (e, a) => e.haulStart(a);
  const haulTick = (e, t, a) => e.haulTick(t, a);
  const pushTick = (e, t) => e.pushTick(t);
  const scatterTick = (e, t, a) => e.scatterTick(t, a);
  const chargeTick = (e, t, a) => e.chargeTick(t, a);
  const shakeTick = (e, t, a) => e.shakeTick(t, a);
  const sealStart = (e, a) => e.sealStart(a);
  const sealTick = (e, t, a) => e.sealTick(t, a);
  const unfoldTick = (e, t, a) => e.unfoldTick(t, a);

  Object.assign(E, {
    // R-MON-N01 종분 참새: a tiny bronze bird; two stoops, then it must get its breath on the floor
    rm_sparrow: {
      name: '종분 참새', sheet: 'mob_rm_sparrow', cls: 'S5Sparrow', fly: true, w: 12, h: 12, hurt: [-10, -19, 20, 21],
      hp: 64, hp2: 100, atk: 1, atk2: 1, defense: 6, post: 30, mass: 0.6, speed: 1.5, sight: 210, sightY: 150, leash: 360,
      exp: 26, coin: 12, mat: 'armor', anims: { broken: 'stagger' }, rest: 34, corpse: 90, landWait: 48,
      featherSpeed: 4.4, featherRange: 150,
      flyer: { hover: [62, -50], acc: 0.1, perchAfter: 2, perchT: 84 },
      attacks: [
        // 처마 쪼기: the breastbone hums twice, the head pulls back, a low 35-degree stoop (normal)
        { id: 'dive', anim: 'dive', range: [30, 112], ry: 200, dmg: 22, role: 'air', fb: [39, 12, 45], w: 2,
          dive: { speed: 7.0, len: 120, lock: 16, minUp: 30 } },
        // 금속 깃털: wings fold, three scales lift and fly one after another along one line (normal; a parry knocks each away)
        { id: 'feather', anim: 'feather', range: [56, 150], ry: 200, dmg: 16, role: 'ranged', onTick: featherTick, fb: [51, 12, 66], cd: 110 },
      ],
    },
    // R-MON-N02 종줄 봉사자: long rope arms; the rope drops and taps before the sweep; a missed weight leaves his back open
    rm_roper: {
      name: '종줄 봉사자', sheet: 'mob_rm_roper', cls: 'S5Roper', w: 16, h: 54, hp: 160, hp2: 250, atk: 1, atk2: 1, defense: 12, post: 85, poise: 1,
      mass: 1.2, speed: 1.1, walk: 0.6, keep: 78, backoff: true, sight: 200, exp: 44, coin: 22, mat: 'flesh', voice: 'growl', anims: {}, rest: 44,
      fall: 16, coilT: 57,
      attacks: [
        // 정시 당김: the knot pulled tight, the rope end taps the floor twice, a 90-degree sweep that drags the knight in (normal)
        { id: 'pull', anim: 'pull', range: [20, 100], dmg: 24, knock: -3.0, box: [8, -66, 94, 66], ownBox: true, onTick: pullTick, fb: [48, 12, 42] },
        // 종추 내려놓기: the shoulders rise, the hanging weight's shadow appears at the knight's feet; the weight drops there (heavy, 1.5 m)
        { id: 'haul', anim: 'haul', range: [36, 136], ry: 80, dmg: 40, grade: 'heavy', role: 'ranged', onStart: haulStart, onTick: haulTick,
          fb: [63, 12, 81], cd: 150, next: e => e.weightHit ? 'chase' : 'coil' },
      ],
    },
    // R-MON-N03 서가 등짐꾼: a scribe under a bookcase; struck from behind he shuts it, steps away and turns
    rm_shelf: {
      name: '서가 등짐꾼', sheet: 'mob_rm_shelf', cls: 'S5Shelf', w: 22, h: 46, hp: 150, hp2: 240, atk: 1, atk2: 1, defense: 16, post: 90,
      poise: 1, mass: 1.6, speed: 0.9, walk: 0.55, keep: 44, backoff: true, turnDelay: 24, sight: 200, exp: 42, coin: 20, mat: 'flesh', anims: {}, rest: 40,
      pageSpeed: 2.0, pageRange: 153, pageY: 16,
      attacks: [
        // 책등 밀기: the doors swing half open, the feet scrape twice, the case rams forward (normal)
        { id: 'push', anim: 'push', range: [0, 56], dmg: 28, knock: 3.2, box: [0, -52, 44, 48], ownBox: true, onTick: pushTick, fb: [45, 12, 42] },
        // 낙장 살포: paper leaks from the veil, one harmless page 0.8 s ahead, then three slow pages at one height (unblockable)
        { id: 'scatter', anim: 'scatter', range: [64, 153], dmg: 20, grade: 'unblockable', role: 'ranged', onTick: scatterTick, fb: [57, 12, 69], cd: 130 },
      ],
    },
    // R-MON-N06 매장 짐승: a burial goat with a cart wheel between the horns; a pillar or wall sticks the horns 1.6 s
    rm_goat: {
      name: '매장 짐승', sheet: 'mob_rm_goat', cls: 'S5Goat', w: 36, h: 42, hp: 190, hp2: 300, atk: 1, atk2: 1, defense: 14, post: 100,
      poise: 1, mass: 2, speed: 1.4, walk: 0.7, keep: 90, backoff: true, sight: 200, exp: 50, coin: 26, mat: 'flesh', anims: { run: 'run' },
      rest: 44, stunT: 96, leapCrouch: 18, gravelSpeed: 3.0, gravelRange: 92,
      attacks: [
        // 운반 비탈 돌진: three hoof rolls, the wheel turns, a run along the ground that cannot turn (heavy)
        { id: 'charge', anim: 'charge', range: [40, 153], dmg: 36, grade: 'heavy', knock: 3.6, lunge: [[0, 6.0]], fric: 0.16, activeWhileFast: 2.4,
          track: 0.5, trackTo: 70, trackStop: 20, onTick: chargeTick, fb: [69, 12, 78] },
        // 짐 털기: the shoulders rise, gravel falls off the load first, then two low streams to both sides (unblockable)
        { id: 'shake', anim: 'shake', range: [0, 72], dmg: 24, grade: 'unblockable', anySide: true, onTick: shakeTick, fb: [57, 12, 66], cd: 120 },
      ],
    },
    // R-MON-E02 이름 없는 기록관 (elite): reads at his ledger until disturbed; three moves, a step back after two parries
    rm_archivist: {
      name: '이름 없는 기록관', sheet: 'mob_rm_archivist', cls: 'S5Archivist', w: 14, h: 48, hp: 380, hp2: 620, atk: 1, atk2: 1, defense: 16,
      post: 170, poise: 1, elite: true, speed: 1.3, walk: 0.7, keep: 44, backoff: true, backV: 2.6, sight: 220, exp: 130, coin: 70, mat: 'flesh',
      anims: {}, rest: 36, wakeR: 64, bandSpeed: 3.4, bandRange: 102, bandHi: 48,
      attacks: [
        // 행간 찌르기: the iron bookmark's tip opens twice, the shoulder drops; two thrusts at one height (normal)
        { id: 'thrust2', anim: 'thrust2', kind: 'thrust', range: [0, 52], dmg: 28, lungeEach: [0, 2.0], fb: [33, 12, 45], fbHits: [[33, 45], [45, 57]], fbTotal: 102 },
        // 접힌 쪽 펴기: the folded leaf's hinge glows white first, then one long extending thrust (heavy)
        { id: 'unfold', anim: 'unfold', kind: 'thrust', range: [56, 116], dmg: 40, grade: 'heavy', knock: 3.0, lunge: [[0, 4.4]], fric: 0.3,
          onTick: unfoldTick, fb: [57, 12, 78], cd: 150 },
        // 기억 봉합: four torn name plates circle his chest; two light (one each side) and paper bands cross that way (unblockable)
        { id: 'seal', anim: 'seal', range: [0, 100], dmg: 28, grade: 'unblockable', role: 'ranged', anySide: true, onStart: sealStart, onTick: sealTick,
          fb: [78, 12, 84], cd: 220 },
      ],
    },

    // R-MON-B01 무음 종지기 (boss, optional): BC.Bellkeeper (js/sim/boss_bellkeeper.js); hp2 x the form factor there
    bellkeeper: {
      name: '무음 종지기', short: '종지기', sheet: 'boss_bellkeeper', cls: 'Bellkeeper', w: 56, h: 150, hurt: [-36, -150, 72, 150],
      hp: 3400, hp2: 3400, atk: 1, atk2: 1, defense: 18, post: 420, poise: 2, mass: 9, speed: 0.8, walk: 0.55, keep: 80, turnDelay: 24,
      sight: 900, sightY: 300, boss: true, exp: 220, coin: 270, mat: 'armor', corpse: 1e9, grace: 30, rest: 18, rest2: 10, breakT: 120,
      anims: { broken: 'stagger' }, waveSpeed: 3.2, waveRange: 186, tremorSpeed: 5.0, echoRange: 204,
      attacks: [
        // 무음 내려찍기: the three rim notches light in turn, the padded hammer comes down 3 m wide in front (heavy)
        { id: 'slam', anim: 'slam', range: [40, 150], ry: 60, dmg: 44, grade: 'heavy', knock: 3.4, box: [46, -64, 92, 64], ownBox: true,
          onTick: (e, t, a) => e.slamTick(t, a), fb: [72, 12, 90], w: 1.2 },
        // 허공 종추: the pendulum hooked overhead, then a wide swing at knee height (heavy: jump it) ...
        { id: 'swing_lo', anim: 'swing_lo', range: [0, 168], ry: 60, dmg: 30, grade: 'heavy', knock: 3.0, box: [-12, -34, 184, 30], ownBox: true,
          onTick: (e, t, a) => e.swingTick(t, a), fb: [60, 12, 72], cd: 60, w: 1 },
        // ... or at head height (heavy: stay down under it; he chooses it for a knight in the air or up on a step)
        { id: 'swing_hi', anim: 'swing_hi', range: [0, 168], ry: 90, dmg: 30, grade: 'heavy', knock: 3.0, box: [-12, -100, 184, 54], ownBox: true,
          onTick: (e, t, a) => e.swingTick(t, a), fb: [60, 12, 72], cd: 60, w: e => (!e.p.b.ground || e.p.b.y < e.b.y - 8 ? 3 : 0.6) },
        // 소거 맥동 (phase 2): the circle at his feet narrows three times, a silence wave runs both ways (unblockable); ribcage open 1.5 s
        { id: 'pulse', anim: 'pulse', phase: 2, range: [0, 230], ry: 80, dmg: 38, grade: 'unblockable', onTick: (e, t, a) => e.pulseTick(t, a),
          fb: [96, 12, 108], cd: 330, w: 1.6, next: 'open' },
        // 종속의 사람 (phase 2): the human arm on the floor, two pushes from inside; the second only outward (heavy)
        { id: 'push2', anim: 'push2', phase: 2, range: [0, 112], ry: 60, dmg: 36, grade: 'heavy', knock: 3.2, boxes: [[-24, -64, 120, 64], [44, -64, 92, 64]],
          onTick: (e, t, a) => e.pushTick(t, a), fbHits: [[66, 78], [88, 100]], fbTotal: 189, cd: 200, w: 1 },
        // 소리 없는 잔향 (phase 3): two plates covered, the last rings 1.8 s, a low tremor toward its side (unblockable); open 2.2 s
        { id: 'echo', anim: 'echo', phase: 3, range: [0, 600], ry: 120, dmg: 34, grade: 'unblockable', onStart: (e, a) => e.echoStart(a),
          onTick: (e, t, a) => e.echoTick(t, a), fb: [108, 36, 132], cd: 520, w: 1.2, next: 'open' },
      ],
    },
  });

  // bossbot entry (tools/test/bossbot.js); `reason` makes -v print the HP left at the end of each won run. The bot cannot jump:
  // here it hops up a shell step it walks into, as a player would (the steps are 1.2 m)
  BC.TEST_BOSSES = Object.assign(BC.TEST_BOSSES || {}, {
    bellkeeper: {
      room: 's5_bell', cycle: 2, prog: { hero: 'sein' }, flags: { sword_granted: true },
      start: w => {
        const p = w.player, step = w.step.bind(w);
        p.b.x = 24 * BC.T;
        w.step = inp => {
          if (inp && (inp.l || inp.r) && p.b.ground && p.b.hitWall && p.state === 'move' && p.b.y >= 13 * BC.T) { inp.jumpP = true; inp.jump = true; w._hop = 20; }
          else if (w._hop > 0) { w._hop--; if (inp) inp.jump = true; }
          return step(inp);
        };
        BC.S5.startBellkeeper(w);
      },
      boss: w => w.findTag('bellkeeper'), won: w => !!w.game.flags.bellkeeper_down, reason: () => 'down',
    },
  });
})(typeof window !== 'undefined' ? window : globalThis);
