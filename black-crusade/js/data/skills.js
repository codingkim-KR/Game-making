/* Resonance skills (공명 기술), unlocked with the holy sword in chapter 2.
   Three lineages (canon: 방패 돌파 / 공중 추격 / 정밀 반격), two skills each. A skill costs resonance
   (0-100, filled by hits, parries and kills) and has a cooldown. It runs as the player's 'skill' state:
     start(p, d)          once (d = per-use scratch object)
     tick(p, t, inp, d)   every tick, t = 0, 1, ...; return 'end' to finish early
   and ends after total(p) ticks. Hits go through world.hitEnemy with a move-like object
   ({dmg, post, knock, stop, res, heavyHit, launch, breakGuard}; dmg/post multiply the form's base like moves.js).
   prog: skillsOwned [ids], skills [slot Q, slot E], fragments (전승 파편: unlock one more skill at an altar).
   Player projectiles of the skills: ENT 'pbeam' (sword beam, pierces) and 'pwave' (floor shock wave). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign;

  BC.LINEAGES = {
    breach: { name: '돌파', desc: '방패와 진형을 정면으로 부수는 계보', col: 0xe6a04a },
    pursuit: { name: '추격', desc: '공중으로 몰아붙이고 내리꽂는 계보', col: 0x8fc0ff },
    counter: { name: '응수', desc: '받아치고 되갚는 정밀한 계보', col: 0xf2ecdc },
  };

  // a single strike of the skill against everything in box (relative to the feet, facing right)
  function strike(p, box, mv) {
    const mi = Object.assign({ box, dmg: 1, post: 1, knock: 2, stop: 5, res: 0 }, mv);
    p.world.playerAttack(p, mi);
  }
  function anim(p, name, fb) {
    const sd = BC.ANIM_KNIGHTS && BC.ANIM_KNIGHTS[p.sheet];
    return sd && sd.anims[name] ? name : fb;
  }
  function animLen(p, name) { return BC.animTotal(p.sheet, name) || 20; }
  function phys(p, inp, opt) {
    const b = p.b;
    opt = opt || {};
    if (opt.grav !== 0) {
      const g = b.vy < 0 ? BC.PK.GRAV : BC.PK.GRAV_FALL;
      b.vy = Math.min(b.vy + g * (opt.grav || 1), opt.maxFall || BC.PK.MAX_FALL);
    }
    if (opt.fric != null && b.ground) b.vx = BC.approach(b.vx, 0, opt.fric);
    BC.phys.move(p.world.room, b);
    if (b.ground) { p.airDodge = 1; p.coyote = BC.PK.COYOTE; }
  }

  BC.SKILLS = {
    // ================================================================ 돌파
    // 돌파 베기: a short crouch, then a charging cut that breaks shields and guards. i-frames while dashing.
    breach: {
      id: 'breach', lineage: 'breach', name: '돌파 베기', short: '돌파', cost: 40, cd: 4,
      desc: '몸을 낮췄다가 앞으로 내달리며 벤다. 방패와 막기를 무시하고 자세를 크게 무너뜨린다.',
      anim: 'charge',
      total: p => 9 + animLen(p, 'release'),
      start(p, d) { p.b.vx = -p.face * 1.2; p.emit('skill_fx', { kind: 'crouch' }); },
      tick(p, t, inp, d) {
        const b = p.b;
        if (t < 9) { b.vx = BC.approach(b.vx, 0, 0.3); phys(p, inp); return; }
        if (t === 9) { p.play('release'); p.emit('skill_fx', { kind: 'dash' }); p.emit('slash', { id: 'release', form: p.form, heavy: true, anim: 'release' }); }
        const k = t - 9;
        p.iframe = k < 12;
        if (k < 13) b.vx = p.face * (8.2 - k * 0.35);
        else b.vx = BC.approach(b.vx, 0, 0.6);
        phys(p, inp, { grav: b.ground ? 1 : 0.4 });
        if (k < 14) {
          if (k % 5 === 0) p.hitSet.clear();     // can hit a target again as the dash carries on
          strike(p, [-2, -42, 44, 40], { dmg: 1.5, post: 3.2, knock: 5.5, stop: 7, heavyHit: true, breakGuard: true });
        }
      },
    },
    // 지축 가르기: an overhead slam that splits the floor; two shock waves run along the ground.
    // In the air it drops straight down first.
    quake: {
      id: 'quake', lineage: 'breach', name: '지축 가르기', short: '지축', cost: 60, cd: 6,
      desc: '검을 땅에 내리꽂아 바닥을 따라 달리는 충격파 두 줄기를 일으킨다. 공중에서 쓰면 먼저 내리꽂힌다.',
      anim: 'heavy',
      total: p => 130,
      start(p, d) {
        d.air = !p.b.ground;
        if (d.air) { p.play(anim(p, 'down', 'heavy')); p.b.vy = 6.5; p.b.vx = 0; }
        else { d.slamAt = Math.max(8, BC.moveInfo(p.sheet, p.form, 'heavy').act[0]); d.end = animLen(p, 'heavy'); }
      },
      tick(p, t, inp, d) {
        const b = p.b;
        if (d.air && d.slamT == null) {
          b.vx = 0; b.vy = Math.min(b.vy + 0.5, 9);
          phys(p, inp, { grav: 0 });
          p.iframe = true;
          if (b.ground) { d.slamT = t; d.end = t + 22; }
          else if (t > 90) return 'end';
          else return;
        }
        if (!d.air) phys(p, inp, { fric: 0.5 });
        else phys(p, inp, { fric: 0.6 });
        const slam = d.air ? d.slamT : d.slamAt;
        if (t === slam) {
          p.hitSet.clear();
          strike(p, [-34, -34, 68, 34], { dmg: 1.7, post: 2.6, knock: 3.5, stop: 8, heavyHit: true, launch: -4.5 });
          for (const dir of [-1, 1]) p.world.spawn({ t: 'pwave', dir, owner: p }, b.x + dir * 14, b.y);
          p.emit('skill_fx', { kind: 'slam' });
          p.world.event('shake', { mag: 3.5, t: 14 });
        }
        if (t >= d.end) return 'end';
      },
    },

    // ================================================================ 추격
    // 승천 베기: a rising cut that throws light enemies upward and carries the knight with them.
    // The air dodge comes back, so it chains into air attacks.
    rise: {
      id: 'rise', lineage: 'pursuit', name: '승천 베기', short: '승천', cost: 30, cd: 3,
      desc: '올려 베며 함께 솟구친다. 가벼운 적은 공중으로 떠오르고, 공중 회피가 다시 채워진다.',
      anim: 'up',
      total: p => 18,
      start(p, d) { p.b.vy = -8.4; p.b.vx = p.face * 1.8; p.b.ground = false; p.emit('skill_fx', { kind: 'rise' }); p.emit('slash', { id: 'up', form: p.form, anim: 'up' }); },
      tick(p, t, inp, d) {
        const b = p.b;
        const dir = p.dirInput(inp);
        if (dir) b.vx = BC.approach(b.vx, dir * BC.PK.RUN * 0.7, 0.2);
        phys(p, inp, { grav: t < 10 ? 0.55 : 1 });
        if (t < 12) strike(p, [-8, -78, 38, 80], { dmg: 1.25, post: 1.4, knock: 1.2, stop: 4, launch: -6.5 });
        if (t === 12) { p.airDodge = 1; p.emit('skill_fx', { kind: 'rise_top' }); }
      },
    },
    // 낙성 찌르기: a diagonal dive thrust. Bounces off the first enemy it pierces; a heavy impact on landing.
    dive: {
      id: 'dive', lineage: 'pursuit', name: '낙성 찌르기', short: '낙성', cost: 40, cd: 4,
      desc: '비스듬히 내리꽂으며 찌른다. 적을 꿰뚫으면 튀어 오르고, 땅에 닿으면 주위를 짓누른다.',
      anim: 'down',
      total: p => 120,
      start(p, d) { d.hop = p.b.ground; if (d.hop) { p.b.vy = -4.6; p.b.ground = false; p.play('jump'); } else p.emit('skill_fx', { kind: 'dive' }); },
      tick(p, t, inp, d) {
        const b = p.b;
        if (d.hop && t < 9) { b.vx = p.face * 1.5; phys(p, inp, { grav: 0.8 }); if (t === 8) { p.play(anim(p, 'down', 'air1')); p.emit('skill_fx', { kind: 'dive' }); } return; }
        if (d.landT == null) {
          if (t === (d.hop ? 9 : 0)) p.play(anim(p, 'down', 'air1'));
          b.vx = p.face * 5.2; b.vy = 6.6;
          p.iframe = true;
          phys(p, inp, { grav: 0 });
          const n0 = p.hitSet.size;
          strike(p, [-6, -34, 36, 38], { dmg: 1.4, post: 1.6, knock: 2.5, stop: 6, heavyHit: true });
          if (p.hitSet.size > n0) {   // pierced someone: bounce up, air dodge back
            b.vy = -6.2; b.vx = -p.face * 1.0; p.airDodge = 1;
            p.emit('skill_fx', { kind: 'bounce' });
            return 'end';
          }
          if (b.ground || b.hitWall) { d.landT = t; p.hitSet.clear(); strike(p, [-26, -26, 52, 26], { dmg: 1.6, post: 2.4, knock: 3.5, stop: 7, heavyHit: true, launch: -3 }); p.emit('skill_fx', { kind: 'impact' }); p.world.event('shake', { mag: 2.5, t: 10 }); p.play('land'); }
          if (t > 70) return 'end';
          return;
        }
        phys(p, inp, { fric: 0.7 });
        if (t - d.landT >= 12) return 'end';
      },
    },

    // ================================================================ 응수
    // 응수 자세: a held stance. The first blow that lands from the front (white or orange, not red) is
    // turned aside and answered with a heavy riposte.
    stance: {
      id: 'stance', lineage: 'counter', name: '응수 자세', short: '응수', cost: 30, cd: 3,
      desc: '자세를 낮추고 기다린다. 정면에서 오는 흰 빛·주황 빛 공격을 받아내고 곧바로 무겁게 되벤다.',
      anim: 'parry',
      total: p => 62,
      start(p, d) { p.emit('skill_fx', { kind: 'stance' }); },
      window: (p, d) => p.st - 1 < 46,
      parryAll: true,
      tick(p, t, inp, d) {
        phys(p, inp, { fric: 0.6 });
        if (p.anim === 'parry' && p.animT > 10) p.animT = 10;     // hold the guard pose
        if (t === 46) { p.play('idle'); }
      },
      onParry(p, src, d) {
        p.emit('skill_fx', { kind: 'counter' });
        const mi = Object.assign({}, BC.moveInfo(p.sheet, p.form, 'counter'));
        mi.dmg *= 1.6; mi.post *= 2.2; mi.stop = 10; mi.res = 0;
        p.startMoveWith('counter', mi);
        p.inv = Math.max(p.inv, mi.total + 4);
      },
    },
    // 거울 검기: a short guard that turns any blow but red; then a sword beam flies forward
    // (twice as strong when the guard caught something).
    mirror: {
      id: 'mirror', lineage: 'counter', name: '거울 검기', short: '검기', cost: 50, cd: 5,
      desc: '짧게 받아친 뒤 검기를 날린다. 받아치기에 성공하면 검기가 두 배로 강해진다.',
      anim: 'parry',
      total: p => 14 + animLen(p, 'a1') + 4,
      start(p, d) { p.emit('skill_fx', { kind: 'guard' }); },
      window: (p, d) => p.st - 1 < 13,
      parryAll: true,
      tick(p, t, inp, d) {
        phys(p, inp, { fric: 0.6 });
        if (t === 14) {
          p.play('a1');
          p.emit('slash', { id: 'a1', form: p.form, anim: 'a1' });
          p.world.spawn({ t: 'pbeam', dir: p.face, owner: p, power: d.empowered ? 2.1 : 1.15 }, p.b.x + p.face * 18, p.b.y - 22);
          p.emit('skill_fx', { kind: 'beam', power: d.empowered ? 2 : 1 });
        }
      },
      onParry(p, src, d) { d.empowered = true; p.inv = Math.max(p.inv, 16); p.emit('skill_fx', { kind: 'counter' }); },
    },
  };
  BC.SKILL_ORDER = ['breach', 'quake', 'rise', 'dive', 'stance', 'mirror'];
  BC.LINEAGE_FIRST = { breach: 'breach', pursuit: 'rise', counter: 'stance' };

  // unlock / equip helpers (prog-level; used by the ceremony, the altar menu and tests)
  BC.skillOwned = (prog, id) => (prog.skillsOwned || []).indexOf(id) >= 0;
  BC.learnSkill = function (prog, id) {
    prog.skillsOwned = prog.skillsOwned || [];
    if (prog.skillsOwned.indexOf(id) < 0) prog.skillsOwned.push(id);
    prog.skills = prog.skills || [null, null];
    if (!prog.skills[0]) prog.skills[0] = id;
    else if (!prog.skills[1] && prog.skills[0] !== id) prog.skills[1] = id;
  };
  BC.equipSkill = function (prog, slot, id) {
    prog.skills = prog.skills || [null, null];
    const other = 1 - slot;
    if (prog.skills[other] === id) prog.skills[other] = prog.skills[slot];
    prog.skills[slot] = id;
  };

  // ---------------------------------------------------------------- player projectiles
  // sword beam: flies straight, pierces, hits each enemy once. {dir, owner, power}
  function pbeam(world, sp, x, y) {
    return {
      world, pproj: true, kind: 'beam', b: new BC.Body(x, y + 12, 18, 24), face: sp.dir, t: 0, life: 46, vx: sp.dir * 6.8, power: sp.power || 1,
      hitSet: new Set(), owner: sp.owner,
      get x() { return this.b.x; },
      tick() {
        this.t++;
        const b = this.b;
        b.x += this.vx;
        if (this.t > this.life || world.room.solidPx(b.x + this.face * 6, b.y - 12)) { this.dead = true; this.remove = true; world.event('skill_fx', { kind: 'beam_end', x: b.x, y: b.y - 12 }); return; }
        const p = this.owner || world.player;
        const box = [b.x - 9, b.y - 26, 18, 28];
        for (const e of world.ents) {
          if (e.dead || this.hitSet.has(e)) continue;
          if (e.struck) { const sb = e.strikeBox && e.strikeBox(); if (sb && BC.overlap(box, sb)) { this.hitSet.add(e); e.struck(p, { heavyHit: true }, box); } continue; }
          if (!e.enemy || !e.hurtbox) continue;
          const hb = e.hurtbox(); if (!hb || !BC.overlap(box, hb)) continue;
          this.hitSet.add(e);
          world.hitEnemy(p, e, { dmg: 1.0 * this.power, post: 1.2 * this.power, knock: 2.5, stop: 4, res: 0, heavyHit: this.power > 1.5, skill: true, box: [0, 0, 1, 1] }, box);
        }
      },
    };
  }
  // floor shock wave: runs along the ground for a while, stops at walls and ledges. {dir, owner}
  function pwave(world, sp, x, y) {
    return {
      world, pproj: true, kind: 'wave', b: new BC.Body(x, y, 14, 18), face: sp.dir, t: 0, life: 40, vx: sp.dir * 4.6,
      hitSet: new Set(), owner: sp.owner,
      get x() { return this.b.x; },
      tick() {
        this.t++;
        const b = this.b, room = world.room;
        b.x += this.vx;
        const ahead = b.x + this.face * 6;
        if (this.t > this.life || room.solidPx(ahead, b.y - 4) || !room.solidPx(ahead, b.y + 4) && room.get(Math.floor(ahead / T), Math.floor((b.y + 4) / T)) !== BC.TILE.PLAT) {
          this.dead = true; this.remove = true; world.event('skill_fx', { kind: 'wave_end', x: b.x, y: b.y }); return;
        }
        const p = this.owner || world.player;
        const box = [b.x - 7, b.y - 20, 14, 20];
        for (const e of world.ents) {
          if (e.dead || this.hitSet.has(e)) continue;
          if (e.struck) { const sb = e.strikeBox && e.strikeBox(); if (sb && BC.overlap(box, sb)) { this.hitSet.add(e); e.struck(p, { heavyHit: true }, box); } continue; }
          if (!e.enemy || !e.hurtbox) continue;
          const hb = e.hurtbox(); if (!hb || !BC.overlap(box, hb)) continue;
          if (e.def && e.def.fly) continue;          // runs along the floor only
          this.hitSet.add(e);
          world.hitEnemy(p, e, { dmg: 1.0, post: 1.6, knock: 2, stop: 3, res: 0, launch: -4.2, heavyHit: true, skill: true, box: [0, 0, 1, 1] }, box);
        }
      },
    };
  }
  Object.assign(BC.ENT = BC.ENT || {}, { pbeam, pwave });
})(typeof window !== 'undefined' ? window : globalThis);
