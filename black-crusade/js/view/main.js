/* Boot: load shared assets, create the game state, start scenes. */
'use strict';
(function (root) {
  const BC = root.BC;

  BC.newState = function () {
    return {
      cycle: 1, room: 'test', flags: {}, rests: {}, taken: {}, broken: {}, visited: {},
      prog: {
        hero: 'erne', form: 'long', forms: ['long'], level: 1, exp: 0, coin: 0, upgrade: 0, shards: 0, lifeShards: 0,
        flaskMax: 3, flasks: 3, res: 0, abilities: { wall: true, swap: false, skills: false }, skills: [null, null], bonus: {},
      },
    };
  };

  class Boot extends Phaser.Scene {
    constructor() { super('Boot'); }
    preload() {
      const W = BC.VW, H = BC.VH;
      const bar = this.add.graphics();
      this.load.on('progress', v => { bar.clear(); bar.fillStyle(0x3a3440, 1); bar.fillRect(W / 2 - 60, H / 2, 120, 3); bar.fillStyle(0xd8b860, 1); bar.fillRect(W / 2 - 60, H / 2, 120 * v, 3); });
      this.load.bitmapFont('galmuri11', 'fonts/galmuri11.png', 'fonts/galmuri11.xml');
      this.load.bitmapFont('galmuri9', 'fonts/galmuri9.png', 'fonts/galmuri9.xml');
      this.load.bitmapFont('galmuri11b', 'fonts/galmuri11b.png', 'fonts/galmuri11b.xml');
      for (const k of Object.keys(BC.ANIM_KNIGHTS)) this.load.atlas(k, 'assets/sprites/' + k + '.png', 'assets/sprites/' + k + '.json');
      if (BC.ANIM_MOBS) for (const k of Object.keys(BC.ANIM_MOBS)) this.load.atlas(k, 'assets/sprites/' + k + '.png', 'assets/sprites/' + k + '.json');
      BC.loadRegion(this, 'K-GAT');
    }
    create() {
      BC.input = BC.input || new BC.Input();
      BC.state = BC.state || BC.newState();
      const q = new URLSearchParams(location.search);
      const room = q.get('room');
      this.scene.start('Game', room ? { room } : {});
    }
  }

  BC.loadRegion = function (scene, rid) {
    const base = 'assets/regions/' + rid + '/';
    scene.load.json('reg_' + rid, base + 'region.json');
    for (const k of ['far', 'mid', 'face', 'cap', 'plat']) scene.load.image('reg_' + rid + '_' + k, base + k + '.png');
    scene.load.atlas('kit_' + rid, base + 'kit.png', base + 'kit.json');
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
      scene: [Boot, BC.GameScene, BC.UIScene],
    };
    BC.phaser = new Phaser.Game(cfg);
    window.__BC = BC;
  };
})(typeof window !== 'undefined' ? window : globalThis);
