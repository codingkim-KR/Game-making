// Scripted solutions (one list of commands per attempt; every attempt but the last ends with a rewind).
// cheats: attempts that must NOT solve the room (guards against unintended shortcuts).
module.exports = {
  v1: {
    attempts: [
      [['to', 3, 4]],
      [['to', 18, 6], ['exit', 'e']],
    ],
    cheats: [
      [[['to', 3, 4], ['wait', 10], ['to', 18, 6], ['exit', 'e']]][0],
    ].map(a => [a]),
  },
  v2: {
    attempts: [
      [['to', 6, 7]],
      [['to', 8, 3]],
      [['to', 18, 6], ['exit', 'e']],
    ],
    cheats: [
      [[['to', 6, 7]], [['to', 8, 3], ['wait', 20], ['to', 18, 6], ['exit', 'e']]],
    ],
  },
  v3: {
    attempts: [
      [['to', 3, 6], ['until', 360], ['act']],
      [['to', 3, 6], ['act'], ['to', 11, 3], ['until', 380], ['to', 18, 3], ['exit', 'e']],
    ],
    cheats: [
      [[['to', 3, 6], ['act'], ['to', 11, 3], ['wait', 200], ['to', 18, 3], ['exit', 'e']]],
    ],
  },
  v4: {
    attempts: [
      [['to', 2, 3], ['until', 180], ['flash']],
      [['to', 18, 3], ['flash']],
      [['to', 17, 8], ['until', 330], ['flash'], ['to', 18, 8], ['exit', 'e']],
    ],
    cheats: [
      [[['to', 2, 3], ['flash']], [['to', 18, 3], ['flash'], ['to', 17, 8], ['flash'], ['to', 18, 8], ['exit', 'e']]],
    ],
  },
  v5: {
    attempts: [
      [['to', 3, 6], ['until', 110], ['to', 9, 6], ['to', 9, 5], ['to', 13, 5], ['to', 13, 2], ['until', 480], ['flash']],
      [['to', 5, 2], ['until', 480], ['flash']],
      [['to', 10, 8], ['until', 480], ['flash'], ['wait', 60], ['to', 15, 6], ['exit', 'e']],
    ],
    cheats: [
      // two bells are not enough
      [[['to', 5, 2], ['until', 480], ['flash']], [['to', 10, 8], ['until', 480], ['flash'], ['wait', 60], ['to', 15, 6], ['exit', 'e']]],
      // three bells, but too far apart in time
      [[['to', 3, 6], ['until', 110], ['to', 9, 6], ['to', 9, 5], ['to', 13, 5], ['to', 13, 2], ['until', 480], ['flash']], [['to', 5, 2], ['until', 600], ['flash']], [['to', 10, 8], ['until', 480], ['flash'], ['wait', 200], ['to', 15, 6], ['exit', 'e']]],
    ],
  },
  f1: {
    attempts: [
      [['to', 12, 5], ['flash'], ['to', 14, 1], ['exit', 'n']],
    ],
    cheats: [
      [[['to', 12, 5], ['to', 14, 1], ['exit', 'n']]],
    ],
  },
  f2: {
    attempts: [
      [['to', 5, 7], ['to', 5, 3], ['to', 4, 2]],
      [['to', 5, 7], ['to', 5, 3], ['to', 6, 2]],
      [['to', 17, 7], ['exit', 'e']],
    ],
    cheats: [
      // second echo crosses too late: the bridge is gone
      [[['to', 5, 7], ['to', 5, 3], ['to', 4, 2]], [['wait', 120], ['to', 5, 7], ['to', 5, 3], ['to', 6, 2]], [['to', 17, 7], ['exit', 'e']]],
      [[['to', 5, 7], ['to', 5, 3], ['to', 4, 2]], [['to', 17, 7], ['exit', 'e']]],
    ],
  },
  f3: {
    attempts: [
      [['to', 13, 7], ['wait', 10], ['to', 3, 7], ['to', 3, 4], ['to', 7, 4], ['to', 7, 8], ['to', 3, 8], ['to', 3, 4]],
      [['to', 17, 9], ['until', 330], ['to', 15, 4], ['to', 15, 1], ['exit', 'n']],
    ],
    cheats: [
      [[['to', 17, 9], ['to', 15, 4], ['to', 15, 1], ['exit', 'n']]],
      [[['to', 15, 5], ['flash'], ['to', 15, 1], ['exit', 'n']]],
    ],
  },
  f4: {
    attempts: [
      [['to', 14, 8], ['until', 40], ['to', 10, 8], ['until', 135], ['to', 10, 7], ['to', 10, 6], ['to', 9, 6], ['to', 9, 5], ['until', 330], ['to', 3, 5], ['to', 3, 4], ['until', 500], ['flash']],
      [['to', 14, 8], ['until', 110], ['to', 17, 7], ['to', 17, 5], ['to', 16, 4], ['until', 500], ['flash']],
      [['to', 10, 8], ['until', 500], ['flash'], ['wait', 30], ['to', 9, 1], ['exit', 'n']],
    ],
    cheats: [
      [[['to', 16, 4], ['until', 300], ['flash']], [['to', 10, 8], ['until', 300], ['flash'], ['wait', 30], ['to', 9, 1], ['exit', 'n']]],
    ],
  },
  l1: {
    attempts: [
      [['to', 15, 4]],
      [['to', 5, 4], ['to', 7, 2], ['act'], ['to', 5, 4], ['to', 18, 7], ['exit', 'e']],
    ],
    cheats: [
      [[['to', 5, 4], ['to', 7, 2], ['act'], ['to', 5, 4], ['to', 18, 7], ['exit', 'e']]],
    ],
  },
  l2: {
    attempts: [
      [['to', 4, 5], ['until', 62], ['to', 4, 2]],
      [['to', 14, 5], ['until', 242], ['to', 14, 2]],
      [['to', 9, 5], ['to', 9, 1], ['exit', 'n']],
    ],
    cheats: [
      [[['to', 4, 5], ['until', 62], ['to', 4, 2]], [['to', 9, 5], ['to', 9, 1], ['exit', 'n']]],
    ],
  },
  l3: {
    win: 'boss',
    attempts: [
      [['to', 9, 9], ['until', 14], ['to', 9, 8], ['until', 28], ['to', 10, 8], ['until', 42], ['to', 11, 8], ['until', 56], ['to', 11, 7], ['until', 70], ['to', 12, 7], ['until', 84], ['to', 13, 7], ['until', 98], ['to', 14, 7], ['until', 112], ['to', 15, 7], ['until', 126], ['to', 16, 7], ['until', 140], ['to', 16, 6], ['until', 154], ['to', 15, 6], ['until', 168], ['to', 14, 6], ['until', 182], ['to', 13, 6], ['until', 196], ['to', 12, 6], ['until', 210], ['to', 11, 6], ['until', 224], ['to', 11, 5], ['until', 238], ['to', 10, 5], ['until', 252], ['to', 10, 4], ['until', 266], ['to', 10, 3], ['until', 280], ['to', 10, 2], ['until', 460], ['act']],
      [['until', 14], ['to', 9, 9], ['until', 28], ['to', 9, 8], ['until', 42], ['to', 10, 8], ['until', 56], ['to', 11, 8], ['until', 70], ['to', 11, 7], ['until', 84], ['to', 12, 7], ['until', 98], ['to', 13, 7], ['until', 112], ['to', 14, 7], ['until', 126], ['to', 15, 7], ['until', 140], ['to', 15, 8], ['until', 322], ['to', 14, 8], ['until', 336], ['to', 13, 8], ['until', 350], ['to', 13, 7], ['until', 364], ['to', 12, 7], ['until', 378], ['to', 11, 7], ['until', 392], ['to', 10, 7], ['until', 406], ['to', 9, 7], ['until', 420], ['to', 8, 7], ['until', 434], ['to', 8, 8], ['until', 460], ['act']],
      [['until', 14], ['to', 9, 9], ['until', 28], ['to', 9, 8], ['until', 42], ['to', 10, 8], ['until', 56], ['to', 11, 8], ['until', 70], ['to', 11, 7], ['until', 84], ['to', 12, 7], ['until', 98], ['to', 13, 7], ['until', 112], ['to', 14, 7], ['until', 126], ['to', 15, 7], ['until', 140], ['to', 15, 8], ['until', 322], ['to', 14, 8], ['until', 336], ['to', 13, 8], ['until', 350], ['to', 13, 7], ['until', 364], ['to', 12, 7], ['until', 378], ['to', 11, 7], ['until', 392], ['to', 11, 8], ['until', 460], ['act']],
    ],
    cheats: [
      [[['to', 9, 9], ['until', 14], ['to', 9, 8], ['until', 28], ['to', 10, 8], ['until', 42], ['to', 11, 8], ['until', 56], ['to', 11, 7], ['until', 70], ['to', 12, 7], ['until', 84], ['to', 13, 7], ['until', 98], ['to', 14, 7], ['until', 112], ['to', 15, 7], ['until', 126], ['to', 16, 7], ['until', 140], ['to', 16, 6], ['until', 154], ['to', 15, 6], ['until', 168], ['to', 14, 6], ['until', 182], ['to', 13, 6], ['until', 196], ['to', 12, 6], ['until', 210], ['to', 11, 6], ['until', 224], ['to', 11, 5], ['until', 238], ['to', 10, 5], ['until', 252], ['to', 10, 4], ['until', 266], ['to', 10, 3], ['until', 280], ['to', 10, 2], ['until', 460], ['act']], [['until', 14], ['to', 9, 9], ['until', 28], ['to', 9, 8], ['until', 42], ['to', 10, 8], ['until', 56], ['to', 11, 8], ['until', 70], ['to', 11, 7], ['until', 84], ['to', 12, 7], ['until', 98], ['to', 13, 7], ['until', 112], ['to', 14, 7], ['until', 126], ['to', 15, 7], ['until', 140], ['to', 15, 8], ['until', 322], ['to', 14, 8], ['until', 336], ['to', 13, 8], ['until', 350], ['to', 13, 7], ['until', 364], ['to', 12, 7], ['until', 378], ['to', 11, 7], ['until', 392], ['to', 11, 8], ['until', 460], ['act']]],
    ],
  },
};
