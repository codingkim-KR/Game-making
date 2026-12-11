/* World: one loaded room, the player, entities, combat resolution, hitstop and events.
   The view (Phaser) only reads this state and consumes world.events each frame. */
'use strict';
(function (root) {
  const BC = root.BC;
  const T = BC.T;

  class World {
    constructor(game) {
      this.game = game;           // persistent game state (save): prog, flags, cycle...
      this.events = [];
      this.ents = [];
      this.tick = 0;
      this.hitstop = 0;
      this.rng = BC.rng(1234);
      this.room = null;
      this.player = null;
      this.pending = null;        // room transition request
      this.lock = null;           // arena lock {x0,x1} while a boss/ambush is alive
      this.paused = false;
      this.hooks = {};            // set by the view: story(id, ctx), rest(altar), dead(), save()
      this.musicOverride = undefined;   // undefined: room music; null: silence; id: that track
    }

    event(type, data) { this.events.push(Object.assign({ type, t: this.tick }, data || {})); }

    // ---------------------------------------------------------------- rooms
    load(roomId, entry) {
      const def = BC.ROOMS[roomId];
      if (!def) throw new Error('no room ' + roomId);
      def.id = roomId;
      this.room = new BC.Room(def);
      this.ents = [];
      this.lock = null;
      this.pending = null;
      this.roomT = 0; this._groundT = 0;
      this.hitstop = 0;
      if (!(entry && entry.keepMusic)) this.musicOverride = undefined;
      const g = this.game;
      g.room = roomId;
      g.visited = g.visited || {};
      g.visited[roomId] = true;
      // walls broken earlier stay broken
      if (g.broken) for (const k in g.broken) {
        if (k.indexOf(roomId + ':') !== 0) continue;
        const xy = k.slice(roomId.length + 1).split(',');
        this.room.set(+xy[0], +xy[1], BC.TILE.E); this.room.broken.add(xy[0] + ',' + xy[1]);
      }
      // spawn entities from marks
      const legend = def.legend || {};
      for (const m of this.room.marks) {
        const spec = legend[m.ch];
        if (!spec) continue;
        const list = Array.isArray(spec) ? spec : [spec];
        for (const sp of list) this.spawn(sp, m.x * T + T / 2, (m.y + 1) * T, m);
      }
      for (const sp of def.ents || []) this.spawn(sp, sp.x * T + T / 2, (sp.y + 1) * T, sp);
      // player
      let px = 3 * T, py = (this.room.h - 2) * T, face = 1;
      const pm = this.room.mark('P');
      if (pm) { px = pm.x * T + T / 2; py = (pm.y + 1) * T; }
      if (entry && entry.door != null) {
        const d = this.room.mark(String(entry.door));
        if (d) {
          px = d.x * T + T / 2; py = (d.y + 1) * T;
          // step inside from the edge
          if (d.x === 0) { px += T; face = 1; } else if (d.x === this.room.w - 1) { px -= T; face = -1; }
          else face = entry.face || 1;
          // drop to floor below door mark
          for (let k = 0; k < 6 && !this.room.solid(Math.floor(px / T), Math.floor(py / T)); k++) py += T;
          if (d.y === this.room.h - 1) { py = (d.y) * T; }
          if (d.y === 0) { py = 2 * T + 40; }
          py = Math.floor(py / T) * T;
        }
      } else if (entry && entry.x != null) { px = entry.x; py = entry.y; face = entry.face || 1; }
      if (!this.player) this.player = new BC.Player(this, px, py, g.prog);
      const p = this.player;
      p.world = this;
      p.b.x = px; p.b.y = py; p.face = entry && entry.face || face; p.b.vx = entry && entry.keepV ? p.b.vx : 0;
      if (entry && entry.vy != null) p.b.vy = entry.vy;
      // never start embedded in a wall
      for (let k = 0; k < 40 && this.room.solidPx(px, py - 1); k++) py -= T;
      p.b.y = py;
      p.lastSafe = { x: px, y: py };
      p.b.ground = false;
      BC.phys.probeGround(this.room, p.b);
      this.entry = { room: roomId, x: px, y: py, face: p.face };
      this.event('room', { id: roomId });
      if (def.onEnter) def.onEnter(this);
      return this;
    }

    spawn(sp, x, y, m) {
      const ctor = BC.ENT[sp.t];
      if (!ctor) { console.warn('unknown ent', sp.t); return null; }
      if (sp.cond && !this.cond(sp.cond)) return null;
      const e = ctor(this, sp, x, y, m);
      if (e) { e.spec = sp; this.ents.push(e); }
      return e;
    }

    cond(c) {
      if (typeof c === 'function') return c(this.game, this);
      const f = this.game.flags;
      return c.split('&').every(k => k[0] === '!' ? !f[k.slice(1)] : !!f[k]);
    }

    // ---------------------------------------------------------------- tick
    step(inp) {
      if (this.paused) return;
      this.tick++;
      if (this.hitstop > 0) { this.hitstop--; return; }
      this.roomT++;
      const p = this.player;
      p.tick(inp);
      this._groundT = p.b.ground ? (this._groundT || 0) + 1 : 0;   // consecutive ticks the player has stood on ground
      for (let i = 0; i < this.ents.length; i++) {
        const e = this.ents[i];
        if (e.dead) continue;
        // during cutscenes enemies only animate (and walk where the story sends them)
        if (this.cutscene && e.enemy && !e.scripted) { if (e.cutsceneTick) e.cutsceneTick(); else e.animT++; continue; }
        e.tick();
      }
      if (this.ents.some(e => e.dead && e.remove)) this.ents = this.ents.filter(e => !(e.dead && e.remove));
      this.hazards();
      this.edges();
      if (this.lock) this.clampLock();
      const def = this.room.def;
      if (def.onTick) def.onTick(this);
    }

    hazards() {
      const p = this.player, b = p.b, room = this.room;
      if (p.state === 'dead') return;
      // spikes under or inside the body
      const c0 = Math.floor((b.x - b.w / 2 + 2) / T), c1 = Math.floor((b.x + b.w / 2 - 2) / T);
      const r0 = Math.floor((b.y - b.h + 2) / T), r1 = Math.floor((b.y + 1) / T);
      for (let c = c0; c <= c1; c++) for (let r = r0; r <= r1; r++) {
        if (room.get(c, r) === BC.TILE.SPIKE && (r * T + 6 < b.y + 1)) { p.hazard(18); return; }
      }
      // fell out
      if (b.y > room.ph + 60 && !this.pending) {
        const door = this.doorAt('B', b.x);
        if (!door) p.hazard(22);
      }
    }

    doorAt(edge, coord) {
      const room = this.room;
      for (const m of room.marks) {
        if (!/[0-9]/.test(m.ch)) continue;
        if (edge === 'L' && m.x === 0 && Math.abs((m.y + 0.5) * T - coord) < T * 3) return m;
        if (edge === 'R' && m.x === room.w - 1 && Math.abs((m.y + 0.5) * T - coord) < T * 3) return m;
        if (edge === 'B' && m.y === room.h - 1 && Math.abs((m.x + 0.5) * T - coord) < T * 3) return m;
        if (edge === 'U' && m.y === 0 && Math.abs((m.x + 0.5) * T - coord) < T * 3) return m;
      }
      return null;
    }

    edges() {
      if (this.pending || this.lock) return;
      const p = this.player, b = p.b, room = this.room;
      let edge = null, coord = 0;
      if (b.x < 2) { edge = 'L'; coord = b.y - 20; }
      else if (b.x > room.pw - 2) { edge = 'R'; coord = b.y - 20; }
      else if (b.y > room.ph + 4) { edge = 'B'; coord = b.x; }
      else if (b.y - b.h < -4) { edge = 'U'; coord = b.x; }
      if (!edge) return;
      const d = this.doorAt(edge, coord);
      if (!d) { if (edge === 'L') b.x = 2; if (edge === 'R') b.x = room.pw - 2; return; }
      // a door link is [room, door mark], {room, x, y, face} (px) or fn(game, world) -> either | null (shut)
      let link = (room.def.doors || {})[d.ch];
      if (typeof link === 'function') link = link(this.game, this);
      if (!link) { if (edge === 'L') b.x = 2; if (edge === 'R') b.x = room.pw - 2; return; }
      if (!Array.isArray(link)) { this.pending = Object.assign({ edge, face: p.face }, link); return; }
      this.pending = { room: link[0], door: link[1], edge, vy: edge === 'U' ? -6.4 : edge === 'B' ? b.vy : undefined, face: p.face };
    }

    clampLock() {
      const b = this.player.b, L = this.lock;
      if (b.x < L.x0 + b.w / 2) { b.x = L.x0 + b.w / 2; b.vx = Math.max(0, b.vx); }
      if (b.x > L.x1 - b.w / 2) { b.x = L.x1 - b.w / 2; b.vx = Math.min(0, b.vx); }
    }

    // ---------------------------------------------------------------- combat
    boxOf(actor, box) {
      const f = actor.face;
      const x = f > 0 ? actor.b.x + box[0] : actor.b.x - box[0] - box[2];
      return [x, actor.b.y + box[1], box[2], box[3]];
    }

    playerAttack(p, mi) {
      const hb = this.boxOf(p, mi.box);
      this.lastPlayerBox = hb;
      let any = false;
      for (const e of this.ents) {
        if (e.dead || p.hitSet.has(e)) continue;
        if (e.struck) {   // mechanisms (bells, levers): struck once per swing, no damage, no resonance
          const sb = e.strikeBox && e.strikeBox();
          if (sb && BC.overlap(hb, sb)) { p.hitSet.add(e); e.struck(p, mi, hb); }
          continue;
        }
        if (!e.hurtbox) continue;
        const hu = e.hurtbox();
        if (!hu || !BC.overlap(hb, hu)) continue;
        p.hitSet.add(e);
        any = true;
        this.hitEnemy(p, e, mi, hb);
      }
      // breakable walls
      const room = this.room;
      const c0 = Math.floor(hb[0] / T), c1 = Math.floor((hb[0] + hb[2]) / T);
      const r0 = Math.floor(hb[1] / T), r1 = Math.floor((hb[1] + hb[3]) / T);
      for (let c = c0; c <= c1; c++) for (let r = r0; r <= r1; r++) {
        if (room.get(c, r) === BC.TILE.BREAK) {
          room.set(c, r, BC.TILE.E); room.broken.add(c + ',' + r);
          this.event('break', { x: c * T + 8, y: r * T + 8, tx: c, ty: r });
          const key = room.id + ':' + c + ',' + r;
          this.game.broken = this.game.broken || {}; this.game.broken[key] = true;
        }
      }
      return any;
    }

    hitEnemy(p, e, mi, hb) {
      const prog = this.game.prog;
      const W = BC.WEAPONS[p.form];
      const from = BC.sign(e.b.x - p.b.x) || p.face;
      // guard (shields) blocks frontal light hits; guard-breaking skills (breakGuard) go through and
      // crack the guard instead
      if (mi.breakGuard && e.def && e.def.guard && !e.shieldBroken && e.postureDmg && BC.sign(p.b.x - e.b.x) === e.face) {
        e.postureDmg(W.post * mi.post * 0.8, p);
        this.event('guard_break', { x: e.b.x - from * 6, y: e.b.y - e.b.h * 0.6, dir: from });
      } else if (e.guarding && e.guarding(p, mi)) {
        const post = W.post * mi.post * 0.8;
        e.postureDmg(post, p);
        this.hitstop = Math.max(this.hitstop, 3);
        p.b.vx = -from * 2.2;
        this.event('block', { x: e.b.x - from * 6, y: e.b.y - e.b.h * 0.6, dir: from });
        p.gainRes(2);
        return;
      }
      let dmg = BC.heroAtk(prog) * W.dmg * mi.dmg;
      if (e.broken) dmg *= 1.25;
      if (prog.bonus && prog.bonus.dmg) dmg *= 1 + prog.bonus.dmg;
      dmg = Math.max(1, Math.round(dmg * 100 / (100 + (e.defense || 0))));
      const post = W.post * mi.post;
      const res = e.takeHit(p, { dmg, post, knock: mi.knock || 1.5, dir: from, heavy: !!mi.heavyHit, launch: mi.launch, kind: p.move });
      this.hitstop = Math.max(this.hitstop, mi.stop || 3);
      p.gainRes(mi.res || 5);
      if (mi.pogo) { p.b.vy = -5.8; p.airDodge = 1; this.event('pogo', { x: p.b.x, y: p.b.y }); }
      const cx = BC.clamp(p.b.x + p.face * 18, e.b.x - e.b.w / 2, e.b.x + e.b.w / 2);
      const cy = BC.clamp(hb[1] + hb[3] / 2, e.b.y - e.b.h, e.b.y - 4);
      this.event('hit', { x: cx, y: cy, dir: from, dmg, heavy: !!mi.heavyHit, kill: res === 'killed', target: e, mat: e.mat || 'flesh', skill: p.state === 'skill' || !!mi.skill });
      if (res === 'killed') {
        p.stats.kills++;
        p.gainRes(e.elite ? 15 : 6);
        this.hitstop = Math.max(this.hitstop, 7);
      }
    }

    // enemy attacks: atk = {dmg, grade, knock, id}; one hit per swing (e.hitSet)
    enemyAttack(e, atk, box, opts) {
      const p = this.player;
      if (p.state === 'dead') return null;
      const hb = opts && opts.world ? box : this.boxOf(e, box);
      if (!BC.overlap(hb, p.hurtbox())) return null;
      if (e.hitSet && e.hitSet.has(p)) return null;
      const out = p.takeHit(e, atk);
      if (out === 'none') return null;
      e.hitSet && e.hitSet.add(p);
      const cx = p.b.x - BC.sign(p.b.x - e.b.x) * 4, cy = p.b.y - 26;
      if (out === 'parried') {
        this.hitstop = Math.max(this.hitstop, 9);
        this.event('parry', { x: (p.b.x + e.b.x) / 2 + p.face * 6, y: p.b.y - 28, grade: atk.grade });
        e.onParried && e.onParried(p, atk);
      } else if (out === 'dodged') {
        if (!e.dodgedSet) e.dodgedSet = new Set();
        if (!e.dodgedSet.has(atk)) { e.dodgedSet.add(atk); this.event('dodged', { x: p.b.x, y: p.b.y - 20 }); p.gainRes(2); }
      } else {
        this.hitstop = Math.max(this.hitstop, out === 'killed' ? 12 : 5);
        this.event('phit', { x: cx, y: cy, dmg: p.lastDmg, grade: atk.grade, killed: out === 'killed' });
      }
      return out;
    }

    onPlayerDead() { this.event('player_dead'); if (this.hooks.dead) this.hooks.dead(this); else if (this.game.onDeath) this.game.onDeath(this); }

    // ---------------------------------------------------------------- story / progress helpers
    startStory(id, ctx) {
      if (this.hooks.story) return this.hooks.story(id, ctx || {});
      if (this.game.startStory) return this.game.startStory(id, ctx || {});
      return null;
    }
    setMusic(id, fade) { this.musicOverride = id == null ? null : id; this.musicFade = fade; }
    clearMusic(fade) { this.musicOverride = undefined; this.musicFade = fade; }
    findTag(tag) {
      if (tag === 'player') return this.player;
      if (tag && typeof tag === 'object') return tag;
      return this.ents.find(e => e.tag === tag && !(e.dead && e.remove)) || null;
    }
    setRespawn(x, y, face) { this.game.respawn = { room: this.room.id, x, y, face: face || 1 }; }
    // rest altar: full heal, flasks, respawn point; the view saves and resets the room's enemies
    rest(altar) {
      const g = this.game, p = this.player;
      g.rests = g.rests || {}; g.rests[altar.id] = true;
      this.setRespawn(p.b.x, p.b.y, p.face);
      p.hpMax = BC.heroHpMax(g.prog); p.hp = p.hpMax; p.flasks = g.prog.flaskMax; p.snapshot();
      p.b.vx = 0; p.setState('kneel', 'kneel');
      this.event('rest', { x: altar.b.x, y: altar.b.y - 16, altar });
      if (this.hooks.rest) this.hooks.rest(altar);
    }
    take(pk) {
      const g = this.game, pr = g.prog, p = this.player;
      g.taken = g.taken || {}; g.taken[pk.key] = true;
      const n = pk.amount || 1;
      switch (pk.item) {
        case 'coin': pr.coin = (pr.coin || 0) + n; break;
        case 'shard': pr.shards = (pr.shards || 0) + n; break;
        case 'life': {
          pr.lifeShards = (pr.lifeShards || 0) + n;
          const old = p.hpMax; p.hpMax = BC.heroHpMax(pr); p.hp += p.hpMax - old; break;
        }
        case 'flask': pr.flaskMax = (pr.flaskMax || 3) + n; p.flasks += n; break;
        case 'fragment': pr.fragments = (pr.fragments || 0) + n; break;   // 전승 파편: one more skill at an altar
        default: pr.items = pr.items || {}; pr.items[pk.item] = (pr.items[pk.item] || 0) + n;
      }
      pk.dead = true; pk.remove = true;
      this.event('pickup', { item: pk.item, amount: n, x: pk.b.x, y: pk.b.y, name: pk.name });
      if (pk.story) this.startStory(pk.story, { pickup: pk });
    }

    // nearest interactable for the prompt
    interactable() {
      const p = this.player;
      if (p.state !== 'move' || !p.b.ground) return null;
      let best = null, bd = 1e9;
      for (const e of this.ents) {
        if (e.dead || !e.interact || (e.canInteract && !e.canInteract())) continue;
        const d = Math.abs(e.b.x - p.b.x) + Math.abs((e.b.y - p.b.y)) * 0.5;
        if (d < (e.reach || 26) && d < bd) { best = e; bd = d; }
      }
      return best;
    }

    enemiesAlive(tag) { return this.ents.some(e => e.enemy && !e.dead && (!tag || e.tag === tag)); }
  }
  BC.World = World;
  BC.ENT = BC.ENT || {};

  // experience: need = 100 + 20 x (L - 1) per level (consumed on level up)
  BC.expNeed = L => 100 + 20 * (L - 1);
  BC.checkLevel = function (world) {
    const pr = world.game.prog;
    let up = 0;
    while ((pr.exp || 0) >= BC.expNeed(pr.level) && pr.level < 99) { pr.exp -= BC.expNeed(pr.level); pr.level++; up++; }
    if (!up) return 0;
    const p = world.player;
    if (p) { const old = p.hpMax; p.hpMax = BC.heroHpMax(pr); p.hp = Math.min(p.hpMax, p.hp + (p.hpMax - old)); }
    world.event('level', { level: pr.level, x: p ? p.b.x : 0, y: p ? p.b.y - 50 : 0 });
    return up;
  };
})(typeof window !== 'undefined' ? window : globalThis);
