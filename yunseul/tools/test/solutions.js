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
};
