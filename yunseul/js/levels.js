/* 윤슬 — room data. Maps are 20x11 tiles (16px).
   Terrain: '#' wall  'T' tree  'H' house  'F' fence  'R' rock  '~' water  'B' bush  'W' stone wall  'K' cliff  'Y' railing
            '.' grass/floor  ',' path  ':' planks  '_' sand  '"' flowers  'o' pit
   Objects come from each room's legend. */
(function (root) {
'use strict';

const ROOMS = {};
function room(def) { ROOMS[def.id] = def; return def; }

// ---------------------------------------------------------------- Prologue: grandfather's house
room({
  id: 'h1', chapter: 0, name: '할아버지의 집', theme: 'house', music: 'home', echoes: 0, ambient: 0x6a6a9a, floor: ':',
  start: [8, 6], startDir: 'u',
  exits: {},
  map: [
    '####################',
    '####################',
    '###WWWWWWWWWWWWWW###',
    '###WWWsWWfqWWkWWW###',
    '###n:::::::::::::###',
    '###:G::::::::::":###',
    '###::::r:::::::::###',
    '###:::::::::tc:::###',
    '###::::::::::::::###',
    '#########w##########',
    '####################',
  ],
  legend: {
    G: { type: 'npc', id: 'grand', sprite: 'bed_grand', ox: 8, oy: -4, frozenFlag: 'frozen' },
    s: { type: 'deco', sprite: 'window', w: 2, under: 'W' },
    f: { type: 'deco', sprite: 'fireplace', under: 'W' },
    q: { type: 'deco', sprite: 'flame0', anim: ['flame0', 'flame1', 'flame2', 'flame3'], stopFlag: 'frozen', under: 'W', ox: -8, oy: 0, glow: true },
    k: { type: 'sign', id: 'clock', sprite: 'clock1', anim: ['clock0', 'clock1', 'clock2', 'clock1'], stopFlag: 'frozen', under: 'W', oy: -6 },
    r: { type: 'deco', sprite: 'rug', w: 3, h: 2, solid: false },
    n: { type: 'deco', sprite: 'nightstand', solid: true },
    t: { type: 'sign', id: 'photo', sprite: 'none', bake: 'table', w: 2 },
    c: { type: 'deco', sprite: 'chair', solid: true },
    '"': { type: 'deco', sprite: 'plant', solid: true },
    w: { type: 'warp', to: 'v1', at: [6, 3], dir: 'd', style: 'floor', needFlag: 'hasLantern', needText: '할아버지를 이대로 두고 갈 순 없어.' },
  },
  solids: [[5, 5], [4, 4], [5, 4], [13, 7], [7, 3]],
  hints: [],
});

// ---------------------------------------------------------------- Chapter 1: 멈춘 새벽 (village)
room({
  id: 'v1', chapter: 1, name: '앞마당', theme: 'village', music: 'village', echoes: 1,
  start: [6, 3], startDir: 'd', solveExit: 'e',
  exits: { e: 'v2' },
  map: [
    'TTTTTTTTTTTTTTTTTTTT',
    'TTHHHHHHHHHTT"".RTTT',
    'T.HHHHwHHHHT.....TTT',
    'T.....,...........BT',
    'T..a..,,,..........T',
    'T"......,,.........F',
    'T........,,,,,,,,,,A',
    'T.."..............FF',
    'TT.....""........TTT',
    'TTT.~~~~~.....TTTTTT',
    'TTTTT~~~~~TTTTTTTTTT',
  ],
  legend: {
    a: { type: 'plate', id: 'a' },
    A: { type: 'door', need: 'a', style: 'gate' },
    w: { type: 'warp', to: 'h1', at: [9, 8], dir: 'u', solid: false },
  },
  hints: ['발판에서 내려오면 문이 닫혀. 누군가 발판을 계속 밟고 있어야 해.', '발판 위에 선 채로 [C]를 눌러 봐. 그 모습이 메아리로 남을 거야.'],
});

room({
  id: 'v2', chapter: 1, name: '마을 길', theme: 'village', music: 'village', echoes: 2,
  start: [0, 6], startDir: 'r', solveExit: 'e',
  exits: { w: 'v1', e: 'v3' },
  map: [
    'HHHHHHHHHHHHHHHHHHHH',
    'HHHHHHHHHHHHHHHHHHHH',
    'F"...FFFFFFFF....."F',
    'F....F..a...F...g..F',
    'F....F......F......F',
    'F....FFFGFFFF......F',
    ',,,,,,,,,,,,,,,,,,,E',
    'F.....b..........".F',
    'F"...........""....F',
    'FFFFFFFFFFFFFFFFFFFF',
    'HHHHHHHHHHHHHHHHHHHH',
  ],
  legend: {
    a: { type: 'plate', id: 'a' },
    b: { type: 'plate', id: 'b' },
    G: { type: 'door', need: 'b', style: 'gate' },
    E: { type: 'door', need: 'a', style: 'gate' },
    g: { type: 'npc', id: 'granny', sprite: 'npc_granny' },
  },
  hints: ['울타리 안의 발판은 출구 문과, 바깥 발판은 울타리 문과 이어져 있어.', '메아리 둘이 필요해. 첫째는 바깥 발판, 둘째는 열린 울타리 안 발판.'],
});

room({
  id: 'v3', chapter: 1, name: '우물 광장', theme: 'village', music: 'village', echoes: 1,
  start: [0, 6], startDir: 'r', solveExit: 'e',
  exits: { w: 'v2', e: 'v4' },
  map: [
    'HHHHHHHHHHHHHHHHHHHH',
    'HHHHHHHHHHHHHHHHHHHH',
    'WWWWWWWWWWWWWWWWWWWW',
    'WWWWWWW,,A,,,,B,,,,,',
    'WWWWWWW.WWWWWWWWWWWW',
    'T"....,.......""...T',
    ',,,,,,,..........."T',
    'T..L....,,,,.......T',
    'T......,,OO,,..k.d.T',
    'T"".....,OO,.....""T',
    'TTTTTTTTTTTTTTTTTTTT',
  ],
  legend: {
    L: { type: 'lever', id: 'l' },
    A: { type: 'door', need: 'l', style: 'door' },
    B: { type: 'door', need: '!l', style: 'door' },
    O: { type: 'deco', sprite: 'well', solid: true },
    k: { type: 'npc', id: 'kids', sprite: 'npc_boy', kite: [10, -30] },
    d: { type: 'npc', id: 'kids', sprite: 'npc_girl' },
  },
  hints: ['레버를 당기면 왼쪽 문이 열리고 오른쪽 문이 닫혀. 다시 당기면 반대가 되지.', '두 문 사이에 들어간 뒤, 메아리가 레버를 다시 당겨 주면 돼. 메아리는 기억한 순간에 정확히 레버를 당겨.'],
});

room({
  id: 'v4', chapter: 1, name: '빵집 골목', theme: 'village', music: 'village', echoes: 2,
  start: [0, 3], startDir: 'r', solveExit: 'e',
  exits: { w: 'v3', e: 'v5' },
  map: [
    'HHHHHHHHHHHHHHHHHHHH',
    'HHHHHHHHHHHHHHHHHHHH',
    'W.1.....qHHHb.....2W',
    ',,,,,..............W',
    'W...,,,,,,,,,,,....W',
    'W.............,,...W',
    'W.............",,..W',
    'WW.......""......,.W',
    'HHHHH...........3,,D',
    'HHHHHHHHHHHHHHHHHHHH',
    'HHHHHHHHHHHHHHHHHHHH',
  ],
  legend: {
    q: { type: 'deco', sprite: 'awning', w: 4, sign: 'bread', solid: true },
    b: { type: 'npc', id: 'baker', sprite: 'npc_baker' },
    1: { type: 'brazier', id: 'l1', dur: 240, style: 'lamp' },
    2: { type: 'brazier', id: 'l2', dur: 240, style: 'lamp' },
    3: { type: 'brazier', id: 'l3', dur: 240, style: 'lamp' },
    D: { type: 'door', need: 'l1&l2&l3', style: 'door' },
  },
  hints: ['가로등은 섬광 [X]로 켜. 4초 동안만 타올라.', '세 가로등이 동시에 켜져 있어야 문이 열려. 먼 가로등을 맡은 메아리는 조금 기다렸다가 켜게 해 봐. 켜는 순간은 시계 밑 줄에 찍혀.'],
});

room({
  id: 'v5', chapter: 1, name: '부두', theme: 'village', music: 'boss', calmMusic: 'village', echoes: 2, floor: ':',
  start: [0, 8], startDir: 'r', solveExit: 'e', ambient: 0x5a6aa8,
  exits: { w: 'v4', e: 'f1' },
  map: [
    '~~~~~~~~~~~~~~~~~~~~',
    '~~~~:A:~~~~~:B:~~~~~',
    '~~~~:::~~~~~:::~~~~~',
    '~~~~~:~~~~~~~:~~~~~~',
    'R_~~~:~~~~~~~:~~~~~~',
    'Rn_:::::::::::::::::',
    'R__:::::::::::::::::',
    'R___~~~~~~:~~~~~~~~~',
    '_____~~~~:::~~~~~~~~',
    'R_c_~~~~~:C:~~~~~~~~',
    'RR~~~~~~~~~~~~~~~~~~',
  ],
  legend: {
    A: { type: 'bell', id: 'a' },
    B: { type: 'bell', id: 'b' },
    C: { type: 'bell', id: 'c' },
    n: { type: 'npc', id: 'sailor', sprite: 'npc_sailor', floor: '_' },
    c: { type: 'npc', id: 'cat', sprite: 'npc_cat', floor: '_' },
  },
  boss: {
    kind: 'wave', wall: 16, goal: ['a', 'b', 'c'], out: 'calm',
    lanes: [
      { row: 5, period: 3, phase: 0.8, warn: 1.0, sweep: 0.5, from: 16, to: 3 },
      { row: 6, period: 3, phase: 2.3, warn: 1.0, sweep: 0.5, from: 16, to: 3 },
    ],
  },
  hints: ['바닥이 반짝이는 줄은 곧 물보라가 덮쳐. 반대쪽 줄로 피하거나 옆 부두로 몸을 숨겨.', '세 종이 1.5초 안에 모두 울려야 해. 시계 밑 줄에 메아리가 섬광을 터뜨리는 순간이 찍혀 있으니까, 그때 너도 섬광을 터뜨려.'],
});

// ---------------------------------------------------------------- Chapter 2: 바람이 멈춘 숲 (forest)
room({
  id: 'f1', chapter: 2, name: '숲 입구', theme: 'forest', music: 'forest', echoes: 1, ambient: 0x58689e,
  start: [0, 5], startDir: 'r', solveExit: 'n',
  exits: { w: 'v5', n: 'f2' },
  map: [
    'TTTTTTTTTTTTTT,,TTTT',
    'TTTTTTTTTTTTTT,,TTTT',
    'TTTTTTTTTTTTT"..TTTT',
    'TTTTTTTTTTTT.....TTT',
    'TTT"..TTTTTT..s..TTT',
    ',,,,,,,,,,,,,,,..BTT',
    ',,,,,,,,,,,,,.....TT',
    'TTT.."...BB......"TT',
    'TTTTT.....TTTTTTTTTT',
    'TTTTTTTTTTTTTTTTTTTT',
    'TTTTTTTTTTTTTTTTTTTT',
  ],
  legend: {
    s: { type: 'sentinel', dir: 'd', spin: 0.022, range: 4.5, fov: 36 },
  },
  hints: ['멈춤이의 시야(부채꼴)에 들어가면 쫓아와. 가까이 가서 [X] 섬광을 터뜨리면 잠깐 굳어.', '멈춤이가 굳어 있는 동안 옆을 지나가면 돼. 섬광은 다시 쓰기까지 조금 걸려.'],
});

room({
  id: 'f2', chapter: 2, name: '무너지는 다리', theme: 'forest', music: 'forest', echoes: 2, ambient: 0x58689e,
  start: [14, 10], startDir: 'u', solveExit: 'e',
  exits: { s: 'f1', e: 'f3' },
  map: [
    'TTTTTTTTTTTTTTTTTTTT',
    'TTTTTTTTTTTTTTTTTTTT',
    'TTT"a.b"TTTTTTTTTTTT',
    'TTT.....TTTTTTTTTTTT',
    'TTToocoooooooooooTTT',
    'TTToocoooooooooooTTT',
    'TTToocoooooooooooTTT',
    'TTT"......."......A,',
    'TTT...............A,',
    'TTTTTTTTTTTTTT..TTTT',
    'TTTTTTTTTTTTTT,,TTTT',
  ],
  legend: {
    a: { type: 'plate', id: 'a' },
    b: { type: 'plate', id: 'b' },
    c: { type: 'crumble', delay: 40 },
    A: { type: 'door', need: 'a&b', style: 'gate' },
  },
  hints: ['금 간 다리는 누군가 밟고 지나가면 곧 무너져. 시간을 되감으면 다시 붙어.', '두 발판을 모두 밟아야 해. 다리가 무너지기 전에, 앞서 건너는 메아리를 바짝 따라가 봐.'],
});

room({
  id: 'f3', chapter: 2, name: '미끼', theme: 'forest', music: 'forest', echoes: 1, ambient: 0x58689e,
  start: [0, 7], startDir: 'r', solveExit: 'n',
  exits: { w: 'f2', n: 'f4' },
  map: [
    'TTTTTTTTTTTTTTT,TTTT',
    'TTTTTTTTTTTTTTT,TTTT',
    'TTTTTTTTTTTTTTT,TTTT',
    'TTT"...TTTTTTTTsTTTT',
    'TT.......TTTT.....TT',
    'TT..TTT.........."TT',
    'TT..TTT...........TT',
    ',,.......TT.......TT',
    ',,.......TT......"TT',
    'TT"...............TT',
    'TTTTTTTTTTTTTTTTTTTT',
  ],
  legend: {
    s: { type: 'sentinel', dir: 'd', range: 5, fov: 40, immune: true, chase: 0.9 },
  },
  hints: ['이 멈춤이는 빛을 삼켜서 섬광이 통하지 않아. 길목을 비키게 만들어야 해.', '멈춤이는 가장 가까이 보이는 상대를 쫓아. 메아리가 눈앞을 지나가며 멀리 달아나면, 그 틈에 길목으로!'],
});

room({
  id: 'f4', chapter: 2, name: '절벽 사당', theme: 'forest', music: 'boss', calmMusic: 'forest', echoes: 2, ambient: 0x4e5a92, floor: ',',
  start: [15, 10], startDir: 'u', solveExit: 'n',
  exits: { s: 'f3', n: 'l1' },
  map: [
    'TTTTTTTTTDTTTTTTTTTT',
    'TTTT",,,,,,,,,,,TTTT',
    'TT",,,,,,,,,,,,,,,TT',
    'TT,1R,,,,,,,,,R,2,TT',
    'TT,,,,,,,R,,,,,,,,TT',
    'TT,,,,,,,,,,,,,,,,TT',
    'TT,,,,R,,,,,R,,,,,TT',
    'TT,,,,,,,R,,,,,,,,TT',
    'TT",,,,,,3,,,,,,,"TT',
    'TTTTTTTTTTTTTTT,TTTT',
    'TTTTTTTTTTTTTTT,TTTT',
  ],
  legend: {
    1: { type: 'brazier', id: 'l1', dur: 240 },
    2: { type: 'brazier', id: 'l2', dur: 240 },
    3: { type: 'brazier', id: 'l3', dur: 240 },
    D: { type: 'door', need: 'calm', style: 'door' },
  },
  boss: { kind: 'owl', at: [9, 1], goal: ['l1', 'l2', 'l3'], out: 'calm', gazePeriod: 7, gazeFrom: 18, gazeTo: 162, gazeHold: 0.7, gazeWidth: 11, gazeRange: 13 },
  hints: ['부엉이의 눈길(주황빛 부채꼴)에 닿으면 붙들려. 바위 뒤에 숨으면 눈길이 닿지 않아.', '석등 세 개가 한꺼번에 타올라야 해. 석등은 4초 동안 타니까, 셋이 비슷한 때에 불을 붙여. 불붙인 순간은 시계 밑 줄에 찍혀.'],
});

// ---------------------------------------------------------------- Chapter 3: 등대의 심장 (lighthouse)
room({
  id: 'l1', chapter: 3, name: '등대 기관실', theme: 'tower', music: 'tower', echoes: 1, ambient: 0x4a4a7a,
  start: [9, 10], startDir: 'u', solveExit: 'e',
  exits: { s: 'f4', e: 'l2' },
  map: [
    'WWWWWWWWWWWWWWWWWWWW',
    'WWWWWWWWWWWWWWWWWWWW',
    'WE......MWWWWWWWWWWW',
    'WWWWWGWW.WWWW......W',
    'W.......,......p...W',
    'W.......,..........W',
    'W.......,..........W',
    'W.......C..........D',
    'W"................"W',
    'WWWWWWWWW.WWWWWWWWWW',
    'WWWWWWWWW.WWWWWWWWWW',
  ],
  legend: {
    E: { type: 'emitter', dir: 'r' },
    M: { type: 'mirror', m: '/' },
    G: { type: 'door', need: 'p', style: 'gate' },
    p: { type: 'plate', id: 'p' },
    C: { type: 'crystal', id: 'c' },
    D: { type: 'door', need: 'c', style: 'door' },
  },
  hints: ['거울 옆에서 [Z]를 누르면 거울이 돌아가. 빛줄기를 수정에 닿게 해 봐.', '거울이 있는 방의 창살은 발판과 이어져 있어. 메아리에게 발판을 맡겨.'],
});

room({
  id: 'l2', chapter: 3, name: '태엽 계단', theme: 'tower', music: 'tower', echoes: 2, ambient: 0x4a4a7a,
  start: [0, 7], startDir: 'r', solveExit: 'n',
  exits: { w: 'l1', n: 'l3' },
  map: [
    'WWWWWWWWW.WWWWWWWWWW',
    'WWWWWWWWW.WWWWWWWWWW',
    'WW..a..WW.WW..b..WWW',
    'WW.....WWDWW.....WWW',
    'WWWW1WWWW.WWWW2WWWWW',
    'W..................W',
    'W..................W',
    '...................W',
    'W"................"W',
    'WWWWWWWWWWWWWWWWWWWW',
    'WWWWWWWWWWWWWWWWWWWW',
  ],
  legend: {
    a: { type: 'plate', id: 'a' },
    b: { type: 'plate', id: 'b' },
    1: { type: 'gate', period: 6, a: 1, b: 2, style: 'bars' },
    2: { type: 'gate', period: 6, a: 4, b: 5, style: 'bars' },
    D: { type: 'door', need: 'a&b', style: 'door' },
  },
  hints: ['태엽 창살은 6초마다 1초 동안만 열려. 왼쪽은 1초에서 2초 사이, 오른쪽은 4초에서 5초 사이야.', '창살 안에 들어가면 다음에 열릴 때까지 갇혀. 발판 위라면 오히려 좋지!'],
});

room({
  id: 'l3', chapter: 3, name: '등불실', theme: 'tower', music: 'final', calmMusic: 'memory', echoes: 3, ambient: 0x3e3060,
  start: [9, 10], startDir: 'u', solveExit: 'none',
  exits: { s: 'l2' },
  map: [
    'WWWWWWWWWWWWWWWWWWWW',
    'WWWWWWWWWWWWWWWWWWWW',
    'WF.......M.......WWW',
    'W........c.........W',
    'W..................W',
    'W......k....d......W',
    'W..................W',
    'W..................W',
    'WE.....m....n.....GW',
    'WWWWWWWWW.WWWWWWWWWW',
    'WWWWWWWWW.WWWWWWWWWW',
  ],
  legend: {
    F: { type: 'emitter', dir: 'r' },
    E: { type: 'emitter', dir: 'r' },
    G: { type: 'emitter', dir: 'l' },
    M: { type: 'mirror', m: '/', spring: 180 },
    m: { type: 'mirror', m: '\\', spring: 180 },
    n: { type: 'mirror', m: '/', spring: 180 },
    c: { type: 'crystal', id: 'c3' },
    k: { type: 'crystal', id: 'c1' },
    d: { type: 'crystal', id: 'c2' },
  },
  boss: { kind: 'midnight', at: [9, 6], goal: ['c1', 'c2', 'c3'], out: 'calm',
    hands: [{ start: -90, step: 30, every: 0.75, snap: 0.15, len: 5, w: 6 }, { start: 150, step: 30, every: 3.0, snap: 0.3, len: 2.2, w: 6 }] },
  hints: ['시곗바늘은 째깍 하고 한 칸씩 움직여. 다음에 멈출 자리가 흐릿하게 보이니까, 그 부채꼴 밖에 서 있으면 안전해.', '태엽 거울은 돌린 뒤 3초가 지나면 제자리로 돌아가. 너와 메아리 둘이 거울을 하나씩 맡아서 3초 안에 모두 돌려. 돌린 순간은 시계 밑 줄에 찍혀.'],
});

root.ROOMS = ROOMS;
if (typeof module !== 'undefined' && module.exports) module.exports = ROOMS;
})(typeof globalThis !== 'undefined' ? globalThis : this);
