/* Room mechanisms for every chapter: lifts, levers / valves, iron gates (shutters), steam vents, bells,
   wind vents and doorways. Put them in a room's legend (or def.ents) like any entity:
     legend: { L: { t: 'lift', w: 3, path: [[0, -6]], mode: 'ride' }, v: { t: 'lever', flag: 'c3_gate_a' } }
   Flags are save flags (world.game.flags), so a lever pulled once stays pulled; give room-local
   mechanisms room-prefixed flag names. Conditions (open / flag) are 'a&!b' strings or fn(game, world).
   Drawn procedurally by js/view/game.js (drawMech) in each region's palette (def.mechTint); events:
   'lever', 'bell', 'gate_open', 'shutter', 'steam', 'lift', 'door' (sounds in audio.js, fx in game.js). */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;
  const sign = BC.sign;

  function holds(world, c) { return c == null ? false : world.cond(c); }
  function setFlag(world, k, on) { const f = world.game.flags; if (on) f[k] = true; else delete f[k]; }
  function bodies(world) { const out = [world.player.b]; for (const e of world.ents) if ((e.enemy || e.npc) && !e.dead && e.b && !e.b.noClip) out.push(e.b); return out; }

  // ================================================================ lift
  // A moving one-way platform (stand on it, drop through with ↓ + jump). The mark is the plank's row
  // (its top = the top of the mark cell, like an '=' tile).
  //   {t:'lift', w: 3 (tiles wide), path: [[dx, dy], ...] (tile offsets from the mark; the mark is the start),
  //    speed: 1 (px/tick), wait: 50 (ticks at each end),
  //    mode: 'loop' (back and forth for ever, default) | 'flag' (to the path end while `flag` holds, back when not)
  //          | 'ride' (leaves when someone stands on it, comes back `ret` ticks after the end is left empty),
  //    flag, ret: 240, kind: 'plank' | 'basket' | 'cage' (look), chain: true (a chain up to the ceiling)}
  function lift(world, sp, x, y) {
    const wpx = (sp.w || 3) * T;
    const top0 = y - T;
    const pts = [[x, top0]].concat((sp.path || [[0, -4]]).map(([dx, dy]) => [x + dx * T, top0 + dy * T]));
    const lens = [];
    for (let i = 0; i < pts.length - 1; i++) lens.push(Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) || 1);
    const m = { x0: x - wpx / 2, x1: x + wpx / 2, top: top0, dx: 0, dy: 0, lift: true };
    world.room.movers.push(m);
    const N = pts.length - 1;
    const L = {
      world, mech: 'lift', kind: sp.kind || 'plank', chain: sp.chain !== false, b: new BC.Body(x, top0, wpx, 6), face: 1, tag: sp.tag,
      m, pts, s: 0, goal: 0, waitT: sp.wait != null ? sp.wait : 50, rideT: 0, emptyT: 0, moved: false, moving: false, animT: 0,
      get x() { return this.b.x; },
      pos(s) {
        const i = Math.min(N - 1, Math.max(0, Math.floor(s))), f = s - i;
        if (N === 0) return pts[0];
        return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f];
      },
      riders() { return bodies(world).filter(b => b.mover === m); },
      advance(d) {
        while (d > 1e-6 && this.s !== this.goal) {
          const up = this.goal > this.s;
          const i = up ? Math.floor(this.s) : Math.ceil(this.s) - 1;
          const len = lens[i] || 1, sEnd = up ? i + 1 : i;
          const remain = Math.abs(sEnd - this.s) * len;
          if (d >= remain) { this.s = sEnd; d -= remain; } else { this.s += (up ? 1 : -1) * d / len; d = 0; }
        }
      },
      tick() {
        this.animT++;
        const mode = sp.mode || 'loop', riders = this.riders();
        if (mode === 'loop') {
          if (this.s === this.goal) { if (this.waitT > 0) this.waitT--; else { this.goal = this.goal === 0 ? N : 0; this.waitT = sp.wait != null ? sp.wait : 50; } }
        } else if (mode === 'flag') {
          this.goal = holds(world, sp.flag) ? N : 0;
        } else {   // ride
          const atEnd = this.s === this.goal;
          if (riders.length) {
            this.emptyT = 0;
            if (atEnd && !this.moved && ++this.rideT > 18) { this.goal = this.goal === 0 ? N : 0; this.moved = true; this.rideT = 0; }
          } else {
            this.rideT = 0; this.moved = false;
            if (atEnd && this.goal !== 0 && ++this.emptyT > (sp.ret != null ? sp.ret : 240)) { this.goal = 0; this.emptyT = 0; this.moved = true; }
          }
        }
        const before = this.s;
        if (this.s !== this.goal) this.advance(sp.speed || 1);
        const wasMoving = this.moving;
        this.moving = this.s !== before;
        if (this.moving && !wasMoving) world.event('lift', { start: true, x: this.b.x, y: m.top });
        if (!this.moving && wasMoving) world.event('lift', { stop: true, x: this.b.x, y: m.top });
        const [nx, ny] = this.pos(this.s);
        let dx = nx - this.b.x, dy = ny - m.top;
        // never crush a rider into the ceiling: hold still instead
        if (dy < 0) for (const b of riders) if (world.room.solidPx(b.x - b.w / 2 + 1, b.y - b.h + dy) || world.room.solidPx(b.x + b.w / 2 - 1, b.y - b.h + dy)) { this.s = before; dx = 0; dy = 0; break; }
        m.x0 += dx; m.x1 += dx; m.top += dy; m.dx = dx; m.dy = dy;
        this.b.x += dx; this.b.y = m.top;
        for (const b of riders) { if (dx) BC.phys.moveX(world.room, b, dx); b.y = m.top; }
      },
    };
    return L;
  }

  // ================================================================ lever / valve
  // Toggles a flag: press W next to it, or strike it. {t:'lever', flag, kind: 'lever' | 'valve' | 'wheel',
  //   once: true (cannot be turned back), timer: ticks (turns itself back off), story: id (first pull), verb, face}
  // Emits 'lever' {on, flag, kind}. Gates (open: flag), lifts (mode 'flag'), steam and wind vents read the flag.
  function lever(world, sp, x, y) {
    const kind = sp.kind || 'lever';
    return {
      world, mech: 'lever', kind, b: new BC.Body(x, y, 12, kind === 'lever' ? 22 : 18), face: sp.face || 1, reach: 26, tag: sp.tag,
      verb: sp.verb || (kind === 'lever' ? '당기기' : '돌리기'), animT: 99, cool: 0, offT: 0,
      get on() { return !!world.game.flags[sp.flag]; },
      canInteract() { return !(sp.once && this.on) && this.cool <= 0 && (!sp.need || holds(world, sp.need)); },
      interact() { this.pull(); },
      strikeBox() { return [this.b.x - 8, this.b.y - this.b.h, 16, this.b.h]; },
      struck() { if (this.canInteract()) this.pull(); else world.event('block', { x: this.b.x, y: this.b.y - 12, dir: 1, small: true }); },
      pull(off) {
        const on = off ? false : !this.on;
        setFlag(world, sp.flag, on);
        this.cool = 24; this.animT = 0; this.offT = on && sp.timer ? sp.timer : 0;
        world.event('lever', { on, flag: sp.flag, kind, x: this.b.x, y: this.b.y - 12 });
        const seen = 'seen_' + (sp.story || '');
        if (sp.story && on && !world.game.flags[seen]) { world.game.flags[seen] = true; world.startStory(sp.story, { lever: this }); }
      },
      tick() {
        this.animT++;
        if (this.cool > 0) this.cool--;
        if (this.offT > 0 && --this.offT === 0 && this.on) this.pull(true);
      },
    };
  }

  // ================================================================ shutter (visible iron gate)
  // Bars across its column(s) until a condition holds; it rises when opened and drops again when the
  // condition stops holding (only when nobody stands under it). The mark is the gate's bottom cell.
  //   {t:'shutter', h: 4 (tiles), w: 1 (tiles), open: 'flag' | fn(game, world), say: story (bumped while shut), quiet}
  // (bosses.js has the invisible 'gate'; use this one where the player should see what blocks the way)
  function shutter(world, sp, x, y) {
    const w = sp.w || 1, h = sp.h || 4;
    const tx0 = Math.floor(x / T) - Math.floor((w - 1) / 2), ty1 = Math.floor((y - 1) / T), ty0 = ty1 - h + 1;
    const set = v => { for (let c = tx0; c < tx0 + w; c++) for (let r = ty0; r <= ty1; r++) world.room.set(c, r, v); };
    const box = [tx0 * T, ty0 * T, w * T, h * T];
    const g = {
      world, mech: 'shutter', b: new BC.Body(tx0 * T + w * T / 2, (ty1 + 1) * T, w * T, h * T), face: 1, tag: sp.tag,
      open: 0, closed: true, bumpT: 0, animT: 0,
      tick() {
        this.animT++;
        const want = holds(world, sp.open);
        if (want && this.closed) {
          this.closed = false; set(BC.TILE.E);
          world.event('gate_open', { x: this.b.x, y: this.b.y, quiet: !!sp.quiet || world.roomT < 3 });
          if (world.roomT < 3) this.open = 1;
        } else if (!want && !this.closed) {
          const occupied = bodies(world).some(b => BC.overlap(b.box(), box));
          if (!occupied) { this.closed = true; set(BC.TILE.SOLID); world.event('shutter', { x: this.b.x, y: this.b.y }); }
        }
        this.open = BC.approach(this.open, this.closed ? 0 : 1, this.closed ? 0.12 : 0.025);
        if (!this.closed || !sp.say) return;
        if (this.bumpT > 0) { this.bumpT--; return; }
        const p = world.player;
        const near = p.b.x + p.b.w / 2 > box[0] - 3 && p.b.x - p.b.w / 2 < box[0] + box[2] + 3 && p.b.y > box[1] && p.b.y <= box[1] + box[3] + 2;
        if (near && p.ctrl) { this.bumpT = 300; world.startStory(sp.say, { gate: this }); }
      },
    };
    if (holds(world, sp.open)) { g.closed = false; g.open = 1; } else set(BC.TILE.SOLID);
    return g;
  }

  // ================================================================ steam vent
  // A timed column of scalding steam (unblockable; dodge through it with the roll's i-frames).
  // Off → warning (the red/orange ground band of the warning style) → on.
  //   {t:'steam', w: 2 (tiles), h: 4 (tiles, upward from the mark's floor), on: 70, off: 110, warn: 36,
  //    phase: 0 (tick offset, to stagger several vents), dmg: 16, flag: 'valve_a' (the vent is shut while it holds),
  //    invert: true (runs only while the flag holds), hurtsEnemies: true}
  function steam(world, sp, x, y) {
    const wpx = (sp.w || 2) * T, hpx = (sp.h || 4) * T;
    const ON = sp.on || 70, OFF = sp.off || 110, WARN = Math.min(sp.warn || 36, OFF);
    const cyc = ON + OFF;
    return {
      world, mech: 'steam', b: new BC.Body(x, y, wpx, hpx), face: 1, tag: sp.tag, t: (sp.phase || 0) % cyc, phase: 'off', power: 0, hitSet: new Set(), eHit: new Set(), animT: 0,
      get x() { return this.b.x; },
      shut() { return sp.flag != null && (sp.invert ? !holds(world, sp.flag) : holds(world, sp.flag)); },
      tick() {
        this.animT++;
        if (this.shut()) { this.phase = 'shut'; this.power = BC.approach(this.power, 0, 0.08); return; }
        this.t = (this.t + 1) % cyc;
        const prev = this.phase;
        this.phase = this.t < OFF - WARN ? 'off' : this.t < OFF ? 'warn' : 'on';
        if (this.phase === 'warn' && prev !== 'warn') world.event('tele', { grade: 'unblockable', ground: true, x: this.b.x, y: this.b.y - 2 });
        if (this.phase === 'on' && prev !== 'on') { this.hitSet.clear(); this.eHit.clear(); world.event('steam', { x: this.b.x, y: this.b.y - 8 }); }
        this.power = BC.approach(this.power, this.phase === 'on' ? 1 : 0, this.phase === 'on' ? 0.25 : 0.05);
        if (this.phase !== 'on') return;
        if ((this.t - OFF) % 40 === 39) this.hitSet.clear();
        const box = [this.b.x - wpx / 2 + 2, this.b.y - hpx * Math.min(1, this.power * 1.4), wpx - 4, hpx * Math.min(1, this.power * 1.4)];
        world.enemyAttack(this, { dmg: sp.dmg || 16, grade: 'unblockable', knock: 2.2, launch: -3.2, id: 'steam' }, box, { world: true });
        if (sp.hurtsEnemies) for (const e of world.ents) {
          if (!e.enemy || e.dead || e.state === 'dead' || this.eHit.has(e) || !e.hurtbox) continue;
          const hb = e.hurtbox(); if (!hb || !BC.overlap(box, hb)) continue;
          this.eHit.add(e);
          e.takeHit(world.player, { dmg: Math.round((sp.dmg || 16) * 1.5), post: 12, knock: 1.5, dir: sign(e.b.x - this.b.x) || 1, heavy: false });
          world.event('hit', { x: e.b.x, y: e.b.y - e.b.h / 2, dir: sign(e.b.x - this.b.x) || 1, dmg: 0, steam: true, target: e, mat: 'flesh' });
        }
      },
    };
  }

  // ================================================================ bell
  // Strike it (attack, skill, sword beam, shock wave) to ring it: sets `flag` (opens a shutter), stuns
  // nearby ordinary enemies and shakes bosses' posture.
  //   {t:'bell', flag, stun: 140 (px radius; 0 = none), stunT: 90, cd: 90, story: id (first ring), big: true (great bell)}
  function bell(world, sp, x, y) {
    const big = !!sp.big;
    return {
      world, mech: 'bell', big, b: new BC.Body(x, y, big ? 30 : 16, big ? 34 : 20), face: 1, tag: sp.tag, swing: 0, swingV: 0, cd: 0, rung: 0, animT: 0,
      get x() { return this.b.x; },
      strikeBox() { return [this.b.x - this.b.w / 2, this.b.y - this.b.h, this.b.w, this.b.h]; },
      struck(p, mi) {
        const dir = sign(this.b.x - (p ? p.b.x : this.b.x)) || 1;
        this.swingV += dir * (mi && mi.heavyHit ? 0.11 : 0.07);
        if (this.cd > 0) { world.event('bell', { x: this.b.x, y: this.b.y - this.b.h / 2, small: true, vol: 0.35 }); return; }
        this.cd = sp.cd || 90; this.rung++;
        world.event('bell', { x: this.b.x, y: this.b.y - this.b.h / 2, small: !big, big, ring: true });
        world.event('shake', { mag: big ? 2.5 : 1.2, t: big ? 16 : 8 });
        if (sp.flag) world.game.flags[sp.flag] = true;
        const R = sp.stun != null ? sp.stun : 140;
        if (R > 0) for (const e of world.ents) {
          if (!e.enemy || e.dead || e.state === 'dead' || Math.abs(e.b.x - this.b.x) > R || Math.abs(e.b.y - this.b.y) > R * 0.7) continue;
          if (e.boss || (e.def && e.def.poise === 2)) { if (e.postureDmg) e.postureDmg((e.postMax || 0) * 0.2, world.player); continue; }
          e.atk = null; e.tele = 0; e.armor = false; e.staggerT = sp.stunT || 90; e.setState('stagger', 'hurt');
          world.event('stun', { who: e, x: e.b.x, y: e.b.y - e.b.h - 4 });
        }
        if (sp.story && this.rung === 1) world.startStory(sp.story, { bell: this });
      },
      tick() {
        this.animT++;
        if (this.cd > 0) this.cd--;
        this.swingV += -this.swing * 0.05; this.swingV *= 0.96; this.swing += this.swingV;
      },
    };
  }

  // ================================================================ wind vent
  // Pushes bodies inside its box (the player, ordinary enemies). Up-drafts carry the knight up the column
  // and let him hover at its top; side drafts shove.
  //   {t:'wind', w: 2, h: 6 (tiles; the box rises from the mark's floor), dir: 'up' | 'left' | 'right',
  //    force: 0.55, flag / invert (as steam: blows unless the flag holds, or only while it holds)}
  function wind(world, sp, x, y) {
    const wpx = (sp.w || 2) * T, hpx = (sp.h || 6) * T, dir = sp.dir || 'up', F = sp.force || 0.55;
    return {
      world, mech: 'wind', dir, b: new BC.Body(x, y, wpx, hpx), face: 1, tag: sp.tag, power: 1, animT: 0,
      get x() { return this.b.x; },
      blowing() { return !(sp.flag != null && (sp.invert ? !holds(world, sp.flag) : holds(world, sp.flag))); },
      tick() {
        this.animT++;
        this.power = BC.approach(this.power, this.blowing() ? 1 : 0, 0.04);
        if (this.power <= 0.01) return;
        const x0 = this.b.x - wpx / 2, x1 = this.b.x + wpx / 2, y0 = this.b.y - hpx, y1 = this.b.y;
        const push = (b, light) => {
          if (b.x < x0 || b.x > x1 || b.y - b.h > y1 || b.y < y0) return;
          const f = F * this.power * (light ? 1 : 0.5);
          if (dir === 'up') {
            const k = Math.min(1, (b.y - y0) / 40);           // fades near the top: the knight hovers there
            b.vy = Math.max(b.vy - (0.42 + f) * k, -3.4);
            if (b.vy < 0) b.ground = false;
          } else BC.phys.moveX(world.room, b, (dir === 'left' ? -1 : 1) * f * 2.4);
        };
        const p = world.player;
        if (p.state !== 'dead' && p.state !== 'hang' && p.state !== 'climb') push(p.b, true);
        for (const e of world.ents) if (e.enemy && !e.dead && !e.boss && !(e.def && e.def.mass > 3)) push(e.b, false);
      },
    };
  }

  // ================================================================ doorway
  // W next to it moves to another room (interiors off a street). {t:'portal', to: room id, door: mark in that
  //   room (a digit) | at: [tx, ty] (tiles), face, verb: '들어가기', open: cond, locked: story (when shut), w (tiles)}
  function portal(world, sp, x, y) {
    return {
      world, mech: 'portal', b: new BC.Body(x, y, (sp.w || 1) * T + 8, 40), face: 1, tag: sp.tag, reach: sp.reach || 22,
      verb: sp.verb || '들어가기', animT: 0, hidden: false,
      canInteract() { return !world.pending; },
      interact() {
        if (sp.open && !holds(world, sp.open)) { if (sp.locked) world.startStory(sp.locked, { door: this }); return; }
        world.event('door', { x: this.b.x, y: this.b.y - 20 });
        if (sp.run) sp.run(world, this);
        if (!BC.ROOMS[sp.to]) return;
        world.pending = sp.at ? { room: sp.to, x: sp.at[0] * T + T / 2, y: (sp.at[1] + 1) * T, face: sp.face || 1 } : { room: sp.to, door: sp.door != null ? String(sp.door) : '1', face: sp.face || 1 };
      },
      tick() { this.animT++; },
    };
  }

  Object.assign(BC.ENT, { lift, lever, valve: (w, sp, x, y) => lever(w, Object.assign({ kind: 'valve' }, sp), x, y), shutter, steam, bell, wind, portal });
})(typeof window !== 'undefined' ? window : globalThis);
