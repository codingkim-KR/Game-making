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
    G: { type: 'npc', id: 'grand', sprite: 'bed_grand', ox: 8, oy: -4, frozenFlag: 'hasLantern' },
    s: { type: 'deco', sprite: 'window', w: 2, under: 'W' },
    f: { type: 'deco', sprite: 'fireplace', under: 'W' },
    q: { type: 'deco', sprite: 'flame0', anim: ['flame0', 'flame1', 'flame2', 'flame3'], stopFlag: 'hasLantern', under: 'W', ox: -8, oy: 0, glow: true },
    k: { type: 'sign', id: 'clock', sprite: 'clock1', anim: ['clock0', 'clock1', 'clock2', 'clock1'], stopFlag: 'hasLantern', under: 'W', oy: -6 },
    r: { type: 'deco', sprite: 'rug', w: 3, h: 2, solid: false },
    n: { type: 'deco', sprite: 'nightstand', solid: true },
    t: { type: 'sign', id: 'photo', sprite: 'none', bake: 'table', w: 2 },
    c: { type: 'deco', sprite: 'chair', solid: true },
    '"': { type: 'deco', sprite: 'plant', solid: true },
    w: { type: 'warp', to: 'v1', at: [6, 3], dir: 'd', style: 'floor' },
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
    'F....F..a...F......F',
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
    'T......,,OO,,......T',
    'T"".....,OO,.....""T',
    'TTTTTTTTTTTTTTTTTTTT',
  ],
  legend: {
    L: { type: 'lever', id: 'l' },
    A: { type: 'door', need: 'l', style: 'door' },
    B: { type: 'door', need: '!l', style: 'door' },
    O: { type: 'deco', sprite: 'well', solid: true },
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
    'W.1.....qHHH......2W',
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
    1: { type: 'brazier', id: 'l1', dur: 240, style: 'lamp' },
    2: { type: 'brazier', id: 'l2', dur: 240, style: 'lamp' },
    3: { type: 'brazier', id: 'l3', dur: 240, style: 'lamp' },
    D: { type: 'door', need: 'l1&l2&l3', style: 'door' },
  },
  hints: ['가로등은 섬광 [X]으로 켜. 4초 동안만 타올라.', '세 가로등이 동시에 켜져 있어야 문이 열려. 먼 가로등을 맡은 메아리는 조금 기다렸다가 켜게 해 봐.'],
});

root.ROOMS = ROOMS;
if (typeof module !== 'undefined' && module.exports) module.exports = ROOMS;
})(typeof globalThis !== 'undefined' ? globalThis : this);
