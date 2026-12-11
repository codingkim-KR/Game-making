/* Chapter 3 normal enemies: 홍로성 (K-FOR, the Red Furnace Keep) and 흑맥광산 (K-MIN, the Blackvein Mine).
   Behaviour classes for js/data/enemies_c3.js, all built on BC.Mob (js/sim/bosses.js); MJ's behaviour
   rules (monsters.json behavior_rules) are quoted on each class.

     BC.C3Enforcer    K-FOR-N01 임금문 집행검   cross-cut (white) and pay-chest kick (red). The first time a cut of
                                                 his is parried he does not kick: he steps back and announces the cut
                                                 again; later parries are answered with the kick
     BC.C3Slagshield  K-FOR-N02 슬래그 방패꾼   the slag shield heats up while he fights: frontal hits do 70 % (40 %
                                                 hot) and he turns slower when it is hot (more time to get round him);
                                                 after the double hammer he sets the shield down to cool (no shield,
                                                 posture damage x1.6)
     BC.C3Chainhauler K-FOR-N03 사슬 운탄꾼     chest-high hook (white) pulls the knight 1 m toward him, never toward a
                                                 drop; a missed hook sticks: two braced steps (open: more damage and
                                                 posture) then the low haul along the floor (orange: jump it)
     BC.C3Ventbow     K-FOR-N04 배기 석궁수     parryable bolt; starts aiming only while no steam column stands between
                                                 him and the knight and only on screen; always the full reload, the heat
                                                 fan blinds him then (hits from behind x1.3, posture x1.5)
     BC.C3Flyer       K-FOR-N06 굴뚝 재날개     hovers by the knight at chest height (rides an up-draft out of reach),
                                                 swoops along a chest-high line locked before it launches (white) and
                                                 rests on the floor after it; sheds an ash column under itself (red, floor
                                                 mark); parried or posture-broken -> downed on the floor
     BC.C3Boar        K-MIN-N03 철분 굴돼지     snout charge (orange) that ends with the snout stuck in the floor 1.4 s
                                                 (flank open: hard plates do not count); burrows, travels as a mound that
                                                 cannot be hit and stops at walls, erupts where the mark has shown 1.3 s
   Entity: c3fx (a one-shot fx_c3 animation that removes itself when it ends). */
'use strict';
(function (root) {
  const BC = root.BC;
  const Mob = BC.Mob;
  if (!Mob) return;
  const T = BC.T;
  const sign = BC.sign, approach = BC.approach, clamp = BC.clamp;
  const C3 = BC.C3 = BC.C3 || {};

  // ---------------------------------------------------------------- shared helpers
  // standable cell (solid or one-way top) under px x at feet height y
  function standable(room, x, y) {
    const tx = Math.floor(x / T), ty = Math.floor((y + 2) / T);
    return room.solid(tx, ty) || room.get(tx, ty) === BC.TILE.PLAT;
  }
  // the same floor runs from x0 to x1 at feet height y: no drop and no wall in between
  C3.sameFloor = function (world, x0, x1, y) {
    const room = world.room, d = x1 - x0, n = Math.ceil(Math.abs(d) / 4);
    for (let i = 0; i <= n; i++) {
      const x = x0 + d * i / Math.max(1, n);
      if (!standable(room, x, y) || room.solidPx(x, y - 8) || room.solidPx(x, y - 30)) return false;
    }
    return true;
  };
  // pull a body toward x along its floor by at most `dist` px (the hurt state brakes 0.18 px/tick²)
  C3.pullToward = function (world, p, x, dist, vmax) {
    const dir = sign(x - p.b.x);
    let d = Math.min(dist, Math.abs(x - p.b.x));
    if (!dir || d < 3 || !p.b.ground) return 0;
    while (d >= 3 && !C3.sameFloor(world, p.b.x, p.b.x + dir * d, p.b.y)) d -= 4;
    if (d < 3) return 0;
    p.b.vx = dir * Math.min(vmax || 4.4, Math.sqrt(2 * 0.18 * d));
    return d;
  };

  // ================================================================ base
  // `defense` becomes a getter so a state can open or close the armour (the world reads it per hit);
  // Enemy's constructor assigns def.defense through the setter.
  class C3Mob extends Mob {
    get defense() { return (this._defBase || 0) + this.defMod(); }
    set defense(v) { this._defBase = v; }
    defMod() { return 0; }
    front() { const p = this.p; return !!p && (sign(p.b.x - this.b.x) || this.face) === this.face; }
    sound(id, vol) { this.world.event('sound', { id, x: this.b.x, y: this.b.y - this.b.h / 2, opt: { vol: vol || 0.8 } }); }
  }
  BC.C3Mob = C3Mob;

  // ================================================================ K-FOR-N01 임금문 집행검
  // "첫 공격을 막으면 발차기 대신 거리를 벌리고 다시 예고한다." / "체력이 낮아져도 시민 작업장으로 후퇴하지 않는다."
  // Weakness: the kick cannot be parried, but it is weak and slow to recover from.
  class C3Enforcer extends C3Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.parried = 0; this.nextPick = null; this.nextT = 0; this.reTele = false; this.afterParry = null;
    }
    tick() {
      if (this.nextT > 0 && --this.nextT === 0) { this.nextPick = null; this.reTele = false; }
      super.tick();
    }
    onParried(p, atk) {
      super.onParried(p, atk);
      if (this.state !== 'stagger' || this.broken) return;
      this.parried++;
      this.afterParry = this.parried === 1 ? 'reset' : 'kick';
    }
    s_stagger() {
      if (this.afterParry && this.st >= this.staggerT) {
        const k = this.afterParry;
        this.afterParry = null; this.broken = 0;
        if (k === 'reset') {   // widen the distance, then the same cut again with its warning shown twice
          this.backHold = 16; this.nextPick = 'slash'; this.nextT = 180; this.reTele = true;
          this.setState('backstep');
        } else { this.nextPick = 'kick'; this.nextT = 40; this.cd = 0; this.setState('chase'); }
        return;
      }
      super.s_stagger();
    }
    attackOptions(adx, dy) {
      const o = super.attackOptions(adx, dy);
      if (!this.nextPick) return o;
      const c = o.find(a => a.id === this.nextPick);
      if (c) { this.nextPick = null; this.nextT = 0; return [c]; }
      return this.nextPick === 'slash' ? [] : o;   // after the step back only the announced cut
    }
    startAttack(a) {
      super.startAttack(a);
      if (this.reTele && a.id === 'slash') {      // "다시 예고": the arm drawn back shows at once, then the usual warning
        this.reTele = false;
        this.tele = 16; this.teleGrade = 'normal';
        this.world.event('tele', { who: this, grade: 'normal', x: this.b.x + this.face * 6, y: this.b.y - this.b.h * 0.8 });
      }
    }
  }
  BC.C3Enforcer = C3Enforcer;

  // ================================================================ K-FOR-N02 슬래그 방패꾼
  // "방패가 달아오르면 정면 공격 피해가 줄지만 옆으로 돌아갈 시간이 늘어난다." / "두 번 망치질한 뒤 방패를 바닥에 내려
  // 열을 식힌다." Weakness: while it cools the shield gives no resistance; quick cuts and heavy blows both work.
  class C3Slagshield extends C3Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.heat = 0;
    }
    get hot() { return this.heat >= 0.5; }
    shieldUp() { const s = this.state; return s !== 'cool' && s !== 'cooldown' && s !== 'stagger' && s !== 'dead'; }
    shielded() { return this.shieldUp() && this.front(); }
    defMod() { return this.shielded() ? (this.hot ? 171 : 49) : 0; }   // 14 -> x0.7 / x0.4 of the open damage
    get mat() { return this.shielded() ? 'metal' : 'armor'; }
    set mat(v) { }
    postureDmg(n, src) {
      if (this.state === 'cool' || this.state === 'cooldown') n *= 1.6;
      else if (this.shielded()) n *= 0.7;
      return super.postureDmg(n, src);
    }
    takeHit(src, h) {
      if (this.state === 'cool' || this.state === 'cooldown') this.armorT = Math.max(this.armorT, 1);   // he keeps cooling
      return super.takeHit(src, h);
    }
    tick() {
      if (this.aggro && this.shieldUp()) this.heat = Math.min(1, this.heat + 0.0016);
      this.def.turnDelay = this.hot ? 56 : 30;
      if (this.hot && this.state !== 'dead' && this.state !== 'cool' && (this.world.tick + Math.floor(this.home)) % 30 === 0) {   // the hot rim hisses
        this.world.event('steam', { x: this.b.x + this.face * 10, y: this.b.y - 52, quiet: true });
        this.world.spawn({ t: 'c3fx', anim: 'hiss', life: 30, depth: 11, alpha: 0.85, vx: this.b.vx }, this.b.x + this.face * 14, this.b.y - 47);
      }
      super.tick();
    }
    startAttack(a) { super.startAttack(a); this.heat = Math.min(1, this.heat + (a.heat || 0)); }
    s_cool() {   // the shield stands on the floor, steaming
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.3);
      if (this.st === 1) {
        if (this.anim !== 'cool') this.play('cool');
        this.world.event('shield_drop', { who: this, x: b.x + this.face * 14, y: b.y });
      }
      if (this.st % 18 === 1) this.world.event('steam', { x: b.x + this.face * 14, y: b.y - 26, quiet: this.st > 1 });
      this.heat = Math.max(0, this.heat - 0.01);
      if (this.st >= (this.def.coolT || 100)) { this.heat = 0; this.setState('cooldown', 'cooldown'); }
    }
    s_cooldown() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st >= BC.mobAnimTotal(this.sheet, 'cooldown', 18)) { this.cd = Math.max(this.cd, 24); this.setState('chase'); }
    }
  }
  BC.C3Slagshield = C3Slagshield;

  // ================================================================ K-FOR-N03 사슬 운탄꾼
  // "갈고리를 던진 뒤 벽에 박히면 당겨 오기 전에 두 걸음 준비한다." / "플레이어를 끌어도 낙사 지점으로 밀지 않고 같은
  // 바닥에서 1m 당김만 준다." Weakness: with the hook stuck, the inside of the fixed chain is a wide opening.
  class C3Chainhauler extends C3Mob {
    anchored() { const a = this.atk; return this.state === 'attack' && a && a.id === 'haul' && this.st - 1 < a.acts[0][0]; }
    defMod() { return this.anchored() ? -28 : 0; }
    postureDmg(n, src) { return super.postureDmg(this.anchored() ? n * 1.5 : n, src); }
    startAttack(a) { super.startAttack(a); if (a.id === 'hook') this.hooked = false; }
    s_reel() {   // gathers the chain after a catch
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st >= BC.mobAnimTotal(this.sheet, 'reel', 24)) this.setState('chase');
    }
    s_attack() {
      const a = this.atk, p = this.p, hp0 = p ? p.hp : 0;
      super.s_attack();
      if (!a) return;
      const t = this.st - 1;
      if (a.id === 'hook') {
        if (!this.hooked && p && p.hp < hp0 && p.state === 'hurt') {          // caught: one metre toward him
          this.hooked = true;
          if (C3.pullToward(this.world, p, this.b.x + this.face * 20, 26, 3.2)) this.world.event('rattle', { who: this, x: p.b.x, y: p.b.y - 24 });
        }
        // a missed hook (dodged or short) sticks where it lands: he braces and hauls it back along the floor
        if (this.state === 'attack' && this.atk === a && !this.hooked && t === a.acts[0][1] + 3) {
          this.world.event('land', { x: this.b.x + this.face * 140, y: this.b.y, v: 3.4, dust: true });
          this.world.event('rattle', { who: this, x: this.b.x + this.face * 60, y: this.b.y - 20 });
          const haul = this.def.attacks.find(x => x.id === 'haul');
          this.atk = null;
          this.startAttack(haul);
        }
      } else if (a.id === 'haul' && this.state === 'attack' && this.atk === a) {
        if (t < a.acts[0][0]) this.armor = false;                                // braced, not armoured
        if (t >= 12 && t < 52 && this.groundAhead(this.b.x - this.face * (this.b.w / 2 + 4))) this.b.vx = -this.face * 0.35;   // two steps back
        if (t === 14 || t === 36) this.world.event('step', { x: this.b.x, y: this.b.y, vol: 0.5 });
      }
    }
  }
  BC.C3Chainhauler = C3Chainhauler;

  // ================================================================ K-FOR-N04 배기 석궁수
  // "증기가 막힌 순간에만 조준을 시작한다." / "화면에서 얼굴과 석궁이 모두 보이지 않으면 발사하지 않는다."
  // Weakness: during the reload the heat fan covers his view: open to a side approach.
  class C3Ventbow extends C3Mob {
    steamBetween() {
      const p = this.p;
      if (!p) return false;
      const x0 = Math.min(this.b.x, p.b.x) - 8, x1 = Math.max(this.b.x, p.b.x) + 8;
      for (const e of this.world.ents) {
        if (e.dead || !(e.mech === 'steam' || e.c3steam)) continue;
        const live = e.mech === 'steam' ? (e.phase === 'on' || e.phase === 'warn' || e.power > 0.15) : e.live;
        if (live && e.b.x + (e.b.w || 0) / 2 > x0 && e.b.x - (e.b.w || 0) / 2 < x1) return true;
      }
      return false;
    }
    defMod() { return this.state === 'reload' && !this.front() ? -24 : 0; }
    postureDmg(n, src) { return super.postureDmg(this.state === 'reload' ? n * 1.5 : n, src); }
  }
  BC.C3Ventbow = C3Ventbow;

  // ================================================================ K-FOR-N06 굴뚝 재날개 (flying)
  // "상승류가 켜지면 떠오르고 꺼지면 같은 벽 받침에 착지한다." / "재 구름은 반투명으로 배경만 흐리며 적의 예고를 덮지
  // 않는다." Weakness: without an up-draft it comes down to the knight's height, where every sword reaches.
  // def: hoverX (px from the knight), hoverY (body bottom over the knight's floor), hoverHi (in an up-draft),
  //      restT (ticks on the floor after a swoop), downT (ticks downed after a parry; a posture break doubles it)
  class C3Flyer extends C3Mob {
    constructor(world, def, x, y, spec) {
      super(world, def, x, y, spec);
      this.refY = y;
      this.b.y = y - (def.hoverY || 24);
      this.bobT = Math.floor(this.rng() * 120);
      this.downT = 0;
    }
    updraft() {   // a blowing up-draft column next to it carries it out of reach
      for (const e of this.world.ents) {
        if (e.mech !== 'wind' || e.dir !== 'up' || e.dead || !(e.power > 0.5)) continue;
        if (Math.abs(e.b.x - this.b.x) < e.b.w / 2 + 48 && this.b.y > e.b.y - e.b.h - 40 && this.b.y < e.b.y + 20) return e;
      }
      return null;
    }
    steer(tx, ty, spd, acc) {
      const b = this.b;
      b.vx = approach(b.vx, clamp((tx - b.x) * 0.06, -spd, spd), acc || 0.08);
      b.vy = approach(b.vy, clamp((ty - b.y) * 0.09, -spd, spd), acc || 0.08);
    }
    bob() { return Math.sin((this.world.tick + this.bobT) * 0.07) * 3; }
    track() { const p = this.p; if (p && p.b.ground && p.state !== 'dead') this.refY = p.b.y; }
    hurtbox() {
      if (this.state === 'dead' || this.inv > 0) return null;
      const low = this.state === 'downed' || this.state === 'rise' || this.state === 'rest';
      return this.world.boxOf(this, low ? [-16, -16, 32, 16] : (this.def.hurt || [-13, -28, 24, 26]));
    }
    tick() { this.track(); super.tick(); }
    s_idle() {
      const b = this.b;
      this.steer(b.x, this.refY - (this.def.hoverY || 24) + this.bob(), 0.6);
      this.play('idle', true);
      if (this.aggro || this.canSee()) { this.aggro = true; this.setState('chase'); this.notice(); }
    }
    s_chase() {
      const def = this.def, b = this.b, p = this.p;
      if (!p || p.state === 'dead') { this.steer(b.x, this.refY - def.hoverY + this.bob(), 0.8); this.play('fly', true); return; }
      const dx = this.dx(), adx = Math.abs(dx);
      const up = this.updraft();
      this.face = sign(dx) || this.face;
      if (!up && this.cd <= 0 && this.canAct()) {
        const opts = this.attackOptions(adx, this.refY - b.y);
        if (opts.length) {
          const a = this.pickAttack(opts);
          if (this.takeToken(a)) { this.startAttack(a); return; }
          this.cd = 8 + Math.floor(this.rng() * 16);
        }
      }
      const side = sign(b.x - p.b.x) || -this.face;
      const tx = p.b.x + side * def.hoverX;
      const ty = up ? up.b.y - up.b.h + 24 : this.refY - (def.hoverY || 24);
      this.steer(tx, ty + this.bob(), def.speed);
      this.play('fly', true);
      if (!this.canSee() && adx > (def.sight || 170) * 1.6) { this.aggro = false; this.noticed = false; this.setState('idle'); }
    }
    s_hurt() {
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.25); b.vy = approach(b.vy, 0, 0.3);
      if (this.st >= (this.hurtT || 14)) this.setState(this.aggro ? 'chase' : 'idle');
    }
    // swoop: closes in at chest height, the line locks with the warning, then a straight dash past the knight
    swoopTick(t, a) {
      const b = this.b, p = this.p, w0 = a.acts[0][0], lineY = this.refY - 16;
      if (t < a.tele) {
        const side = p ? (sign(b.x - p.b.x) || -this.face) : -this.face;
        this.face = -side;
        this.steer((p ? p.b.x : b.x) + side * 92, lineY, 2.2, 0.14);
      } else if (t === a.tele) {
        this.swoopEnd = (p ? p.b.x : b.x + this.face * 60) + this.face * 56;
        if ((this.swoopEnd - b.x) * this.face < 50) this.swoopEnd = b.x + this.face * 50;
      }
      if (t >= a.tele && t < w0) { b.vx = approach(b.vx, 0, 0.3); b.vy = clamp((lineY - b.y) * 0.2, -1.5, 1.5); }
      if (t === w0) { b.vx = this.face * clamp(Math.abs(this.swoopEnd - b.x) / 18, 3.6, 6.4); b.vy = 0; }
      if (t > w0) {
        b.vy = clamp((lineY - b.y) * 0.2, -1, 1);
        if ((b.x - this.swoopEnd) * this.face >= 0 || b.hitWall) b.vx = approach(b.vx, 0, 0.45);
      }
    }
    // ash: hangs over the knight, the column's spot is fixed (floor mark) with the red warning
    ashTick(t, a) {
      const b = this.b, p = this.p, w0 = a.acts[0][0], hy = this.refY - 46, lock = w0 - 34;
      if (t < lock) this.steer(p ? p.b.x : b.x, hy, 1.8, 0.12);
      else { b.vx = approach(b.vx, 0, 0.25); b.vy = clamp((hy - b.y) * 0.15, -1, 1); }
      if (t === lock) this.world.spawn({ t: 'marker', life: w0 - t + 12, w: 22 }, b.x, this.refY);
      if (t === w0) this.world.spawn({ t: 'c3fx', anim: 'ashfall', depth: 11 }, b.x, this.refY);   // the ash lands
      if (t >= w0 && t < w0 + 10 && t % 3 === 0) this.world.event('land', { x: b.x + (this.rng() - 0.5) * 10, y: this.refY, v: 3, dust: true });
    }
    startAttack(a) {
      super.startAttack(a);
      if (a.id === 'ash') this.armor = false;
    }
    onParried(p, atk) {
      const wasSwoop = this.atk && this.atk.id === 'swoop';
      super.onParried(p, atk);
      if (this.state === 'stagger') this.knockDown(wasSwoop ? (this.def.downT || 90) : 60);
    }
    postureDmg(n, src) {
      const r = super.postureDmg(n, src);
      if (r) this.knockDown((this.def.downT || 90) * 1.6);
      return r;
    }
    knockDown(t) {
      this.atk = null; this.tele = 0; this.armor = false; this.hopping = false;
      this.downT = Math.round(t); this.landT = 0;
      this.setState('downed', 'downed');
      this.b.vx *= 0.3; this.b.vy = Math.max(this.b.vy, 0.6);
    }
    fall() {   // gravity for the moments it is not flying
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.12);
      if (!b.ground) b.vy = Math.min(b.vy + 0.3, 6);
      else if (!this.landT) { this.landT = this.st; this.world.event('land', { x: b.x, y: b.y, v: 3.4, dust: true }); }
    }
    s_downed() {
      this.fall();
      if (this.st >= this.downT) {
        this.broken = 0;
        if (this.post >= this.postMax) this.post = this.postMax * 0.3;
        this.setState('rise', 'rise');
      }
    }
    s_rise() {
      const b = this.b;
      b.vx = approach(b.vx, 0, 0.2); b.vy = -1.2;
      if (this.st >= BC.mobAnimTotal(this.sheet, 'rise', 21)) { b.vy = -0.5; this.cd = Math.max(this.cd, 30); this.setState('chase'); }
    }
    // after a swoop it settles on the floor for a moment: every sword reaches it there
    s_rest() {
      const b = this.b;
      if (this.st === 1) { this.landT = 0; this.play('downed'); b.vx *= 0.4; }
      this.fall();
      if (this.st >= (this.def.restT || 50)) this.setState('rise', 'rise');
    }
    s_dead() {
      this.fall();
      if (this.st > (this.def.corpse || 70)) { this.dead = true; this.remove = true; }
    }
  }
  BC.C3Flyer = C3Flyer;

  // ================================================================ K-MIN-N03 철분 굴돼지
  // "땅속 이동은 먼지 선을 1.2초 먼저 보이며 벽을 통과하지 않는다." / "돌진 뒤 코를 땅에서 뽑는 1.4초 동안 멈춘다."
  // Weakness: with the snout stuck in the floor, the flank takes full damage whatever the back plates do.
  class C3Boar extends C3Mob {
    snoutStuck() {
      const a = this.atk;
      return this.state === 'attack' && a && a.id === 'charge' && this.st - 1 >= a.acts[0][1] + 10;
    }
    underground() {
      const a = this.atk;
      return this.state === 'under' || (this.state === 'dig' && this.st > 18) || (this.state === 'attack' && a && a.id === 'erupt' && this.st - 1 < a.acts[0][0]);
    }
    defMod() { return this.snoutStuck() ? -30 : 0; }
    postureDmg(n, src) { return super.postureDmg(this.snoutStuck() ? n * 1.4 : n, src); }
    hurtbox() { return this.underground() ? null : super.hurtbox(); }
    takeHit(src, h) { if (this.underground()) return 'none'; return super.takeHit(src, h); }
    startAttack(a) {
      if (a.id === 'burrow') {    // dig in, travel as a mound, then the erupt attack
        this.atk = null; this.tele = 0; this.armor = false;
        this.face = sign(this.dx()) || this.face;
        this.cds.burrow = a.cd || 360;
        this.setState('dig', 'dig');
        this.world.event('land', { x: this.b.x + this.face * 20, y: this.b.y, v: 3.4, dust: true });
        return;
      }
      super.startAttack(a);
    }
    s_dig() {
      this.b.vx = approach(this.b.vx, 0, 0.3);
      if (this.st % 8 === 0) this.world.event('land', { x: this.b.x + (this.rng() - 0.5) * 30, y: this.b.y, v: 3.4, dust: true });
      if (this.st >= BC.mobAnimTotal(this.sheet, 'dig', 42)) { this.travel = 0; this.setState('under', 'under'); }
    }
    s_under() {   // a dust line follows the knight; walls and drops stop it
      const b = this.b, p = this.p;
      const dx = p ? p.b.x - b.x : 0;
      const dir = sign(dx);
      const room = this.world.room;
      const ahead = b.x + dir * (b.w / 2 + 3);
      const blocked = !dir || room.solidPx(ahead, b.y - 8) || !this.groundAhead(ahead) ||
        (this.world.lock && (ahead < this.world.lock.x0 + 4 || ahead > this.world.lock.x1 - 4));
      b.vx = blocked || Math.abs(dx) < 4 ? 0 : dir * (this.def.digV || 1.7);
      if (dir) this.face = dir;
      this.travel++;
      if (this.st % 9 === 0) this.world.event('land', { x: b.x, y: b.y, v: 3, dust: true });
      if (this.st % 22 === 0) this.world.event('stomp', { x: b.x, y: b.y, mag: 0.8, vol: 0.35, rate: 0.7 });
      if ((Math.abs(dx) < 8 || blocked || this.travel >= (this.def.travelT || 80)) && this.st > 12) {
        b.vx = 0;
        this.startAttack(this.def.attacks.find(a => a.id === 'erupt'));
      }
    }
    eruptTick(t, a) {
      const b = this.b, w0 = a.acts[0][0];
      b.vx = 0;
      if (t === 0) this.world.spawn({ t: 'marker', life: w0 + 6, w: 54 }, b.x, b.y);
      if (t < w0 && t % 12 === 0) this.world.event('land', { x: b.x + (this.rng() - 0.5) * 36, y: b.y, v: 3, dust: true });
      if (t === w0) {
        this.world.event('erupt', { x: b.x, y: b.y });
        this.world.event('break', { x: b.x, y: b.y - 6, erupt: true });
        this.world.event('shake', { mag: 3, t: 12 });
      }
    }
  }
  BC.C3Boar = C3Boar;

  // ================================================================ entities
  // one-shot fx_c3 animation (steam columns, a dropped ledger...): {t:'c3fx', anim, life (ticks; default the
  // animation's length), face, depth, vx, sheet, tag, keep: true (stays after the animation)}
  BC.ENT.c3fx = function (world, sp, x, y) {
    const sheet = sp.sheet || 'fx_c3';
    const n = sp.life || BC.mobAnimTotal(sheet, sp.anim, 30);
    return {
      world, deco: true, c3fx: true, tag: sp.tag, b: new BC.Body(x, y, 8, 8), face: sp.face || 1, sheet, anim: sp.anim, animT: sp.animT || 0,
      depth: sp.depth != null ? sp.depth : 11, alpha: sp.alpha != null ? sp.alpha : 1, t: 0,
      tick() {
        this.animT++; this.t++;
        if (sp.vx) this.b.x += sp.vx;
        if (sp.fade && this.t > n - sp.fade) this.alpha = Math.max(0, (n - this.t) / sp.fade);
        if (!sp.keep && this.t >= n) { this.dead = true; this.remove = true; }
      },
    };
  };
})(typeof window !== 'undefined' ? window : globalThis);
