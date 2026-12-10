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
      [['until', 300], ['to', 15, 9], ['until', 315], ['to', 15, 8], ['until', 330], ['to', 14, 8], ['until', 345], ['to', 13, 8], ['until', 375], ['to', 12, 8], ['until', 390], ['to', 11, 8], ['until', 405], ['to', 10, 8], ['until', 420], ['to', 10, 7], ['until', 435], ['to', 10, 6], ['until', 450], ['to', 9, 6], ['until', 465], ['to', 8, 6], ['until', 480], ['to', 7, 6], ['until', 495], ['to', 7, 5], ['until', 510], ['to', 6, 5], ['until', 525], ['to', 5, 5], ['until', 540], ['to', 4, 5], ['until', 555], ['to', 3, 5], ['until', 570], ['to', 3, 4], ['until', 585], ['to', 2, 4], ['until', 615], ['to', 3, 4], ['until', 640], ['flash']],
      [['until', 105], ['to', 15, 9], ['until', 120], ['to', 15, 8], ['until', 135], ['to', 16, 8], ['until', 150], ['to', 16, 7], ['until', 165], ['to', 16, 6], ['until', 180], ['to', 16, 5], ['until', 195], ['to', 16, 4], ['until', 640], ['flash']],
      [['until', 450], ['to', 15, 9], ['until', 465], ['to', 15, 8], ['until', 480], ['to', 14, 8], ['until', 495], ['to', 13, 8], ['until', 540], ['to', 12, 8], ['until', 555], ['to', 11, 8], ['until', 570], ['to', 10, 8], ['until', 640], ['flash'], ['wait', 30], ['to', 9, 1], ['exit', 'n']],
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
      [['to', 9, 9], ['until', 15], ['to', 9, 8], ['until', 30], ['to', 10, 8], ['until', 45], ['to', 11, 8], ['until', 60], ['to', 11, 7], ['until', 75], ['to', 12, 7], ['until', 90], ['to', 13, 7], ['until', 105], ['to', 14, 7], ['until', 120], ['to', 15, 7], ['until', 135], ['to', 15, 6], ['until', 150], ['to', 15, 5], ['until', 165], ['to', 14, 5], ['until', 180], ['to', 13, 5], ['until', 195], ['to', 13, 4], ['until', 210], ['to', 12, 4], ['until', 225], ['to', 11, 4], ['until', 240], ['to', 10, 4], ['until', 255], ['to', 10, 3], ['until', 270], ['to', 10, 2], ['until', 450], ['act']],
      [['until', 45], ['to', 9, 9], ['until', 60], ['to', 9, 8], ['until', 75], ['to', 10, 8], ['until', 90], ['to', 11, 8], ['until', 105], ['to', 11, 7], ['until', 120], ['to', 12, 7], ['until', 135], ['to', 13, 7], ['until', 150], ['to', 14, 7], ['until', 165], ['to', 15, 7], ['until', 240], ['to', 14, 7], ['until', 255], ['to', 13, 7], ['until', 270], ['to', 12, 7], ['until', 285], ['to', 11, 7], ['until', 300], ['to', 10, 7], ['until', 315], ['to', 10, 8], ['until', 330], ['to', 9, 8], ['until', 345], ['to', 8, 8], ['until', 450], ['act']],
      [['until', 45], ['to', 9, 9], ['until', 60], ['to', 9, 8], ['until', 75], ['to', 10, 8], ['until', 90], ['to', 11, 8], ['until', 105], ['to', 11, 7], ['until', 120], ['to', 12, 7], ['until', 135], ['to', 13, 7], ['until', 150], ['to', 14, 7], ['until', 165], ['to', 15, 7], ['until', 180], ['to', 14, 7], ['until', 195], ['to', 13, 7], ['until', 210], ['to', 12, 7], ['until', 225], ['to', 11, 7], ['until', 240], ['to', 11, 8], ['until', 450], ['act']],
    ],
    cheats: [
      [[['to', 9, 9], ['until', 15], ['to', 9, 8], ['until', 30], ['to', 10, 8], ['until', 45], ['to', 11, 8], ['until', 60], ['to', 11, 7], ['until', 75], ['to', 12, 7], ['until', 90], ['to', 13, 7], ['until', 105], ['to', 14, 7], ['until', 120], ['to', 15, 7], ['until', 135], ['to', 15, 6], ['until', 150], ['to', 15, 5], ['until', 165], ['to', 14, 5], ['until', 180], ['to', 13, 5], ['until', 195], ['to', 13, 4], ['until', 210], ['to', 12, 4], ['until', 225], ['to', 11, 4], ['until', 240], ['to', 10, 4], ['until', 255], ['to', 10, 3], ['until', 270], ['to', 10, 2], ['until', 450], ['act']], [['until', 45], ['to', 9, 9], ['until', 60], ['to', 9, 8], ['until', 75], ['to', 10, 8], ['until', 90], ['to', 11, 8], ['until', 105], ['to', 11, 7], ['until', 120], ['to', 12, 7], ['until', 135], ['to', 13, 7], ['until', 150], ['to', 14, 7], ['until', 165], ['to', 15, 7], ['until', 240], ['to', 14, 7], ['until', 255], ['to', 13, 7], ['until', 270], ['to', 12, 7], ['until', 285], ['to', 11, 7], ['until', 300], ['to', 10, 7], ['until', 315], ['to', 10, 8], ['until', 330], ['to', 9, 8], ['until', 345], ['to', 8, 8], ['until', 450], ['act']]],
    ],
  },
};
