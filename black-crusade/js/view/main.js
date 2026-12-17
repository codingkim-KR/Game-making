/* Boot: load shared assets, game state + save/load, start scenes. */
'use strict';
(function (root) {
  const BC = root.BC;
  const SAVE_KEY = 'blackcrusade.save.v1';

  BC.startRoom = function () {
    if (BC.START_ROOM && BC.ROOMS[BC.START_ROOM]) return BC.START_ROOM;
    for (const k in BC.ROOMS) if (BC.ROOMS[k].start) return k;
    return 'test';
  };

  BC.newState = function () {
    return {
      v: 1, cycle: 1, room: BC.startRoom(), flags: {}, rests: {}, taken: {}, broken: {}, visited: {}, respawn: null, playT: 0,
      prog: {
        hero: 'erne', form: 'long', forms: ['long'], level: 1, exp: 0, coin: 0, upgrade: 0, shards: 0, lifeShards: 0,
        flaskMax: 3, flasks: 3, res: 0, abilities: { wall: true, swap: false, skills: false }, skills: [null, null], skillsOwned: [], fragments: 0, lineage: null, bonus: {}, items: {},
      },
    };
  };

  // ---------------------------------------------------------------- save / load
  const KEEP = ['v', 'cycle', 'room', 'flags', 'rests', 'taken', 'broken', 'visited', 'respawn', 'prog', 'playT', 'chapter', 'cleared'];
  BC.noSave = /[?&]nosave\b/.test(root.location ? root.location.search : '');
  BC.saveGame = function (state) {
    state = state || BC.state;
    if (!state || BC.noSave) return false;
    const gs = BC.game;
    if (gs && gs.world && gs.world.player) gs.world.player.snapshot();
    const out = {};
    for (const k of KEEP) if (state[k] !== undefined) out[k] = state[k];
    if (!out.respawn && gs && gs.world && gs.world.entry) out.respawn = Object.assign({}, gs.world.entry);
    try { localStorage.setItem(SAVE_KEY, JSON.stringify({ t: Date.now(), state: out })); BC.savedAt = Date.now(); return true; } catch (e) { return false; }
  };
  BC.loadSave = function () {
    try {
      const s = JSON.parse(localStorage.getItem(SAVE_KEY) || 'null');
      if (!s || !s.state || !s.state.prog) return null;
      return s;
    } catch (e) { return null; }
  };
  BC.hasSave = function () { return !BC.noSave && !!BC.loadSave(); };
  BC.deleteSave = function () { try { localStorage.removeItem(SAVE_KEY); } catch (e) { } };
  BC.stateFromSave = function (s) {
    const st = BC.newState();
    Object.assign(st, JSON.parse(JSON.stringify(s.state)));
    st.prog = Object.assign(BC.newState().prog, st.prog);
    if (!BC.ROOMS[st.room]) st.room = BC.startRoom();
    if (st.respawn && !BC.ROOMS[st.respawn.room]) st.respawn = null;
    return st;
  };

  // ---------------------------------------------------------------- scenes
  class Boot extends Phaser.Scene {
    constructor() { super('Boot'); }
    preload() {
      const W = BC.VW, H = BC.VH;
      const bar = this.add.graphics();
      this.load.on('progress', v => { bar.clear(); bar.fillStyle(0x3a3440, 1); bar.fillRect(W / 2 - 60, H / 2, 120, 3); bar.fillStyle(0xd8b860, 1); bar.fillRect(W / 2 - 60, H / 2, 120 * v, 3); });
      this.load.bitmapFont('galmuri11', 'fonts/galmuri11.png', 'fonts/galmuri11.xml');
      this.load.bitmapFont('galmuri9', 'fonts/galmuri9.png', 'fonts/galmuri9.xml');
      this.load.bitmapFont('galmuri11b', 'fonts/galmuri11b.png', 'fonts/galmuri11b.xml');
      // a packed build (tools/stage.py) carries the atlas JSON inside the script bundle: BC.PACKED.sprites[key]
      const SJ = k => (BC.PACKED && BC.PACKED.sprites && BC.PACKED.sprites[k]) || ('assets/sprites/' + k + '.json');
      for (const k of Object.keys(BC.ANIM_KNIGHTS || {})) this.load.atlas(k, 'assets/sprites/' + k + '.png', SJ(k));
      for (const k of Object.keys(BC.ANIM_MOBS || {})) this.load.atlas(k, 'assets/sprites/' + k + '.png', SJ(k));
      BC.loadRegion(this, BC.TITLE_REGION);
    }
    create() {
      BC.input = BC.input || new BC.Input();
      BC.audio.init();
      BC.audio.loadSfx();
      BC.audio.prefetch(['title']);
      const q = new URLSearchParams(location.search);
      const room = q.get('room');
      if (room && BC.ROOMS[room]) {
        BC.state = BC.newState(); BC.state.room = room;
        if (/^s\d+_/.test(room)) { BC.state.cycle = 2; BC.state.prog.hero = 'sein'; }   // cycle-2 rooms: ?room=s2_court
        this.scene.start('Game', { room });
      } else this.scene.start('Title');
    }
  }

  BC.TITLE_REGION = 'K-PAL';
  BC.loadRegion = function (scene, rid) {
    const base = 'assets/regions/' + rid + '/';
    const P = BC.PACKED && BC.PACKED.regions && BC.PACKED.regions[rid];   // packed build: region.json + kit.json in the bundle
    if (!scene.cache.json.exists('reg_' + rid)) { if (P) scene.cache.json.add('reg_' + rid, P.region); else scene.load.json('reg_' + rid, base + 'region.json'); }
    for (const k of ['far', 'mid', 'face', 'cap', 'plat']) if (!scene.textures.exists('reg_' + rid + '_' + k)) scene.load.image('reg_' + rid + '_' + k, base + k + '.png');
    if (!scene.textures.exists('kit_' + rid)) scene.load.atlas('kit_' + rid, base + 'kit.png', P ? P.kit : base + 'kit.json');
  };
  BC.regionReady = function (scene, rid) {
    return scene.cache.json.exists('reg_' + rid) && scene.textures.exists('reg_' + rid + '_face') && scene.textures.exists('reg_' + rid + '_far') && scene.textures.exists('kit_' + rid);
  };
  // load a region's layers on demand; cb runs once they are in (at once when already loaded)
  const waiting = {};
  BC.ensureRegion = function (scene, rid, cb) {
    if (!rid || BC.regionReady(scene, rid)) { if (cb) cb(); return; }
    if (waiting[rid]) { if (cb) waiting[rid].push(cb); return; }
    waiting[rid] = cb ? [cb] : [];
    BC.loadRegion(scene, rid);
    const done = () => { const l = waiting[rid] || []; delete waiting[rid]; for (const f of l) f(); };
    scene.load.once('complete', done);
    if (!scene.load.isLoading()) scene.load.start();
  };

  BC.start = function () {
    const cfg = {
      type: Phaser.WEBGL,
      parent: 'game',
      width: BC.VW, height: BC.VH,
      pixelArt: true,
      roundPixels: true,
      backgroundColor: '#0b0a10',
      scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
      input: { gamepad: false },
      fps: { target: 60, smoothStep: false },
      scene: [Boot, BC.TitleScene, BC.GameScene, BC.UIScene],
    };
    BC.phaser = new Phaser.Game(cfg);
    root.__BC = BC;
    BC.installTestHooks && BC.installTestHooks();
  };

  // ---------------------------------------------------------------- test hooks (Playwright)
  BC.installTestHooks = function () {
    BC.test = {
      newGame(room) { BC.state = BC.newState(); if (room) BC.state.room = room; BC.phaser.scene.getScenes(true).forEach(s => { if (s.scene.key !== 'Game') s.scene.stop(); }); BC.phaser.scene.start('Game', { room: BC.state.room }); return true; },
      warp(room, entry) { const g = BC.game; if (!g) return false; g.enterRoom(room, entry || null); return true; },
      step(n, inp) { const g = BC.game; if (!g) return 0; for (let i = 0; i < (n || 1); i++) { g.world.step(inp || {}); g.handleEvents(); } return g.world.tick; },
      player() { const g = BC.game; if (!g || !g.world.player) return null; const p = g.world.player; return { x: p.b.x, y: p.b.y, vx: p.b.vx, vy: p.b.vy, hp: p.hp, hpMax: p.hpMax, state: p.state, anim: p.anim, face: p.face, room: g.world.room.id, res: p.res, flasks: p.flasks }; },
      enemies() { const g = BC.game; if (!g) return []; return g.world.ents.filter(e => e.enemy).map(e => ({ kind: e.kind, x: e.b.x, y: e.b.y, hp: e.hp, state: e.state, anim: e.anim, dead: !!e.dead })); },
      ents() { const g = BC.game; if (!g) return []; return g.world.ents.map(e => ({ t: e.enemy ? 'enemy' : e.npc ? 'npc' : e.rest ? 'rest' : e.pickup ? 'pickup' : e.trigger ? 'trigger' : e.proj ? 'proj' : 'other', tag: e.tag, kind: e.kind, x: e.b.x, y: e.b.y })); },
      state() { return BC.state; },
      story() { const ui = BC.phaser.scene.getScene('UI'); return ui && ui.story ? { id: ui.story.id, i: ui.story.i } : null; },
      scene() { return BC.phaser.scene.getScenes(true).map(s => s.scene.key); },
      audio() { const A = BC.audio; return { state: A.ctx && A.ctx.state, music: A.current(), sfxReady: A.ready, loops: Object.keys(A.loops) }; },
    };
  };
})(typeof window !== 'undefined' ? window : globalThis);
