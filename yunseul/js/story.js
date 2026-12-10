/* 윤슬 — story, dialogue and cutscene scripts.
   Commands are run by the cutscene runner in game.js:
   ['say', who, expr, text]  ['narr', text]  ['wait', ms]  ['walk', actor, tx, ty]  ['face', actor, dir]
   ['actor', id, kind, tx, ty, dir]  ['hide', id]  ['emote', actor, kind]  ['music', key]  ['stopMusic', s]
   ['sfx', key]  ['fadeout', ms]  ['fadein', ms]  ['shake', ms, k]  ['flash', ms, hex]  ['card', title, sub]
   ['ambient', hex, ms]  ['freeze', actorId]  ['unfreeze', actorId]  ['flag', name]  ['bandi', 'show'|'hide']
   ['goto', room, tx, ty, dir]  ['call', name, ...args]  ['tint', hex, ms] */
(function (root) {
'use strict';

const NAMES = { hanui: '하늬', grand: '할아버지', bandi: '반디', shadow: '자정의 그림자', baker: '덕배 아저씨', granny: '순자 할머니',
  boy: '도윤', girl: '서아', sailor: '미루 언니', cat: '누룽지', owl: '바람지기 부엉이' };
const VOICE = { hanui: 620, grand: 330, bandi: 900, shadow: 180, baker: 300, granny: 520, boy: 700, girl: 760, sailor: 560, owl: 240 };

const SCENES = {
  // ------------------------------------------------------------------ prologue (h1, grandfather's house)
  prologue: [
    ['music', 'night', 2.5],
    ['ambient', 0x3a3a6e, 0],
    ['wait', 600],
    ['card', '윤슬', '새벽을 켜는 아이'],
    ['fadein', 1600],
    ['narr', '작은 섬마을, 등대지기 할아버지의 집.\n자정을 조금 앞둔 밤이었다.'],
    ['say', 'grand', 'closed', '…콜록, 콜록.'],
    ['say', 'hanui', 'sad', '할아버지, 괜찮아요? 물 더 떠 올까요?'],
    ['say', 'grand', 'normal', '괜찮다마다. 바닷바람이 목에 좀 걸린 게지.'],
    ['say', 'hanui', 'sad', '…내일 아침 배, 꼭 타야 해요?'],
    ['say', 'grand', 'normal', '뭍에 있는 큰 병원에 다녀와야 한단다.\n의사 선생님이 그러라는구나.'],
    ['say', 'hanui', 'determined', '그럼 등대는요? 할아버지 없으면\n누가 등대에 불을 켜요?'],
    ['say', 'grand', 'smile', '허허. 등대 불이 며칠 쉰다고\n바다가 길을 잃지는 않는단다.'],
    ['say', 'grand', 'normal', '그보다 하늬야. 아침이 오면 바다를 보렴.\n해가 물결 위에 부서지면서 반짝반짝 빛나지.'],
    ['say', 'grand', 'smile', '그걸 윤슬이라고 한단다.\n할아버지가 세상에서 제일 좋아하는 거야.'],
    ['say', 'hanui', 'sad', '……'],
    ['say', 'hanui', 'sad', '난 아침 같은 거, 안 왔으면 좋겠어요.'],
    ['wait', 500],
    ['say', 'grand', 'closed', '…그래. 실은 할아버지도 조금은,\n그런 마음이란다.'],
    ['stopMusic', 2.5],
    ['wait', 900],
    ['call', 'chime'],
    ['wait', 400],
    ['freeze', 'grand'],
    ['ambient', 0x2a3a78, 1200],
    ['wait', 1400],
    ['say', 'hanui', 'surprise', '…할아버지?'],
    ['flag', 'frozen'],
    ['call', 'objective', '할아버지에게 가 보자'],
  ],
  // the player walks to the bed and checks on grandfather; the rest of the prologue starts there
  prologue2: [
    ['call', 'faceTo', 'grand'],
    ['say', 'hanui', 'surprise', '할아버지! 왜 그래요? 대답 좀 해 봐요!'],
    ['wait', 600],
    ['call', 'lanternWake'],
    ['wait', 700],
    ['music', 'bandi', 1.5],
    ['say', 'bandi', 'worry', '으앗, 차가워! 시간이… 시간이 멈춰 버렸잖아!'],
    ['face', 'hanui', 'u'],
    ['emote', 'hanui', '!'],
    ['say', 'hanui', 'surprise', '누, 누구야?!'],
    ['say', 'bandi', 'normal', '나는 반디. 등대 불꽃의 마지막 불씨야.\n너희 할아버지가 매일 밤 나를 돌봐 줬지.'],
    ['say', 'bandi', 'worry', '방금 누군가의 간절한 소원이 자정을 붙잡았어.\n"내일이 오지 않게 해 주세요" 하는 소원이.'],
    ['say', 'bandi', 'worry', '그 바람에 등대 불이 꺼지고,\n온 섬의 시간이 얼어붙었어.'],
    ['say', 'hanui', 'sad', '그럼… 할아버지도 계속 이대로야?'],
    ['say', 'bandi', 'normal', '등대 꼭대기에서 불을 다시 켜면 돼.\n그러면 새벽이 다시 찾아올 거야.'],
    ['say', 'bandi', 'normal', '그리고 멈춘 시간 속에서는 신기한 일이 생겨.\n네가 걸었던 발자국이 "메아리"로 남거든.'],
    ['say', 'bandi', 'happy', '나는 네 등불 속에 있을게.\n함께 가자. 내가 길을 알려 줄게!'],
    ['say', 'hanui', 'determined', '…알았어.'],
    ['call', 'faceTo', 'grand'],
    ['say', 'hanui', 'determined', '할아버지, 조금만 기다려요.\n제가 꼭 아침을 데려올게요.'],
    ['call', 'takeLantern'],
    ['flag', 'hasLantern'],
    ['music', 'home', 2],
    ['say', 'bandi', 'normal', '등대는 마을 동쪽 부두를 지나,\n절벽 숲 너머에 있어.'],
    ['say', 'bandi', 'normal', '문은 아래쪽이야. 가자!'],
  ],
  grandTalk: [
    ['say', 'hanui', 'sad', '숨을 들이쉬던 그대로 멈춰 있어.'],
    ['say', 'bandi', 'normal', '걱정 마. 시간이 멈춘 동안에는\n아프지도, 나빠지지도 않아.'],
  ],
  clockTalk: [['say', 'hanui', 'normal', '열두 시 정각에서 바늘이 멈췄어.\n추도 꼼짝하지 않아.']],
  photoTalk: [['say', 'hanui', 'smile', '등대 앞에서 할아버지랑 찍은 사진.\n내가 일곱 살 때였나?']],

  // ------------------------------------------------------------------ chapter 1
  ch1_v1: [
    ['card', '1장', '멈춘 새벽'],
    ['say', 'hanui', 'surprise', '바람도, 파도 소리도 안 들려.\n정말로 다 멈췄구나.'],
    ['say', 'bandi', 'normal', '저기 대문 보여? 앞에 있는 발판을\n누군가 밟고 있는 동안에만 열려.'],
    ['say', 'hanui', 'normal', '내가 밟고 있으면\n문까지 갈 수가 없잖아.'],
    ['say', 'bandi', 'happy', '그래서 메아리가 있는 거지!\n발판 위에 서서 [C]를 눌러 봐.'],
    ['say', 'bandi', 'normal', '이곳의 시간이 맨 처음으로 되감기고,\n방금까지의 너는 메아리가 되어 똑같이 움직일 거야.'],
  ],
  firstRewind: [
    ['say', 'bandi', 'happy', '봤지? 저 아이가 방금 전의 너야.\n네가 했던 그대로 따라 할 거야.'],
    ['say', 'bandi', 'normal', '메아리가 발판을 밟아 주는 동안\n이번엔 네가 문으로 가!'],
  ],
  ch1_v2: [
    ['say', 'hanui', 'sad', '순자 할머니…\n빗자루를 든 채로 굳어 버렸어.'],
    ['say', 'bandi', 'normal', '이번엔 메아리가 둘이나 필요하겠는걸.\n오른쪽 위 불꽃 칸 수만큼 메아리를 남길 수 있어.'],
    ['say', 'bandi', 'normal', '실수하면 [V]로 마지막 메아리를 지울 수 있어.\n[R]은 메아리는 두고 지금 시도만 다시 하는 거고.'],
  ],
  ch1_v3: [
    ['say', 'bandi', 'normal', '우물 광장이야. 저 레버는 왼쪽 문과\n오른쪽 문을 번갈아 여닫아.'],
    ['say', 'hanui', 'normal', '하나가 열리면 하나가 닫히는 거네.'],
    ['say', 'bandi', 'normal', '메아리는 기억한 순간에 정확히 레버를 당겨.\n그 순간은 오른쪽 위 시계 밑 줄에 찍혀. 잘 맞춰 봐.'],
  ],
  ch1_v4: [
    ['say', 'hanui', 'smile', '덕배 아저씨네 빵집이다.\n…멈춰 있어도 빵 냄새는 나는 것 같아.'],
    ['say', 'bandi', 'normal', '골목 가로등은 등불의 빛으로 켤 수 있어.\n[X]를 눌러 봐. 다만 금방 꺼져.'],
    ['say', 'bandi', 'normal', '세 가로등이 한꺼번에 켜져 있어야\n문이 열릴 거야.'],
  ],
  ch1_v5: [
    ['music', 'boss', 1],
    ['say', 'hanui', 'surprise', '저게… 파도야?'],
    ['say', 'bandi', 'worry', '멈춘 파도야! 시간의 그림자가 깃들어서\n부두를 통째로 막고 있어.'],
    ['say', 'bandi', 'worry', '가끔 물보라를 쏟아내니까 조심해.\n바닥이 반짝이면 곧 덮친다는 뜻이야!'],
    ['say', 'bandi', 'normal', '안개 종 세 개를 한꺼번에 울리면\n파도를 깨울 수 있을 거야. [X]로 울릴 수 있어.'],
  ],
  ch1_win: [
    ['music', 'memory', 1.5],
    ['say', 'bandi', 'happy', '해냈어! 파도가 다시 바다로 돌아갔어.'],
    ['say', 'hanui', 'normal', '…할아버지랑 이 부두에서 낚시하던 생각이 나.'],
    ['call', 'memory', 'm1'],
    ['say', 'hanui', 'determined', '할아버지랑 같이, 그 아침을 꼭 다시 볼 거야.'],
    ['say', 'bandi', 'happy', '그럼 서두르자! 등대로 가려면 절벽 숲을 지나야 해.\n부두 끝으로 가 보자!'],
    ['music', 'village', 1.5],
  ],
  // ------------------------------------------------------------------ chapter 2: the forest
  ch2_f1: [
    ['music', 'forest', 1.5],
    ['card', '2장', '바람이 멈춘 숲'],
    ['say', 'hanui', 'normal', '숲이 너무 조용해…\n나뭇잎 하나 흔들리지 않아.'],
    ['say', 'bandi', 'worry', '쉿! 저기 봐. 멈춤이야.\n멈춘 시간에서 태어난 그림자들이지.'],
    ['say', 'bandi', 'normal', '저 녀석 눈앞(부채꼴)에 들어가면 쫓아와.\n붙잡히면 이번 시도는 처음부터야.'],
    ['say', 'bandi', 'happy', '하지만 등불 빛에는 약해!\n가까이에서 [X]로 섬광을 비추면 잠깐 굳어 버려.'],
  ],
  ch2_f2: [
    ['say', 'hanui', 'surprise', '다리가 금이 가 있어…'],
    ['say', 'bandi', 'normal', '누가 밟고 지나가면 곧 무너질 거야.\n그래도 되감으면 다시 붙어. 이 숲의 시간도 맴도니까.'],
    ['say', 'hanui', 'normal', '저 건너편 발판 두 개를 다 밟아야 문이 열리겠네.'],
  ],
  ch2_f3: [
    ['say', 'bandi', 'worry', '저 멈춤이는 달라. 빛을 삼켜 버려서\n섬광이 통하지 않아.'],
    ['say', 'hanui', 'normal', '길목을 딱 막고 있어…'],
    ['say', 'hanui', 'determined', '그럼 내 메아리가 눈앞을 지나가면서\n멀리 유인하면 되지 않을까?'],
    ['say', 'bandi', 'happy', '오, 좋은 생각이야! 메아리는 아프지 않으니까.\n…아마도.'],
  ],
  ch2_f4: [
    ['music', 'boss', 1],
    ['say', 'hanui', 'surprise', '커다란 부엉이…!'],
    ['say', 'bandi', 'worry', '바람지기 부엉이야. 숲의 바람을 지키는\n수호신인데… 악몽에 갇혀 버렸어.'],
    ['say', 'bandi', 'worry', '저 눈길에 닿으면 꼼짝도 못 하게 돼.\n바위 뒤에 숨으면 눈길이 닿지 않아!'],
    ['say', 'bandi', 'normal', '석등 세 개에 한꺼번에 불을 밝히면\n부엉이도 악몽에서 깨어날 거야.'],
  ],
  ch2_win: [
    ['music', 'memory', 1.5],
    ['say', 'owl', '', '…후우. 고맙구나, 작은 등불아.\n아주 긴 악몽이었다.'],
    ['say', 'owl', '', '등대로 가는 길이냐?\n조심하거라. 등대 꼭대기에 깊은 그림자가 웅크리고 있다.'],
    ['say', 'hanui', 'surprise', '그림자요…?'],
    ['say', 'owl', '', '그 그림자에게서 등대지기의 슬픔이 느껴지는구나.\n내가 이 숲에서 보았던 것을 너에게도 보여 주마.'],
    ['call', 'memory', 'm2'],
    ['say', 'hanui', 'sad', '할아버지는… 그날부터 혼자서\n나를 키우셨구나.'],
    ['call', 'bossLeave'],
    ['say', 'bandi', 'normal', '사당 뒤로 등대 가는 길이 열렸어.\n하늬야, 조금만 더 힘내자.'],
    ['music', 'forest', 1.5],
  ],
  // ------------------------------------------------------------------ chapter 3: the lighthouse
  ch3_l1: [
    ['music', 'tower', 1.5],
    ['card', '3장', '등대의 심장'],
    ['say', 'hanui', 'normal', '등대 밑 기관실이야.\n할아버지가 매일 기름칠하던 곳.'],
    ['say', 'bandi', 'normal', '저기 렌즈 조각이 빛을 내고 있어.\n거울 옆에서 [Z]를 누르면 거울이 돌아가.'],
    ['say', 'bandi', 'normal', '빛줄기가 수정에 닿으면 문이 열려.\n몸으로 빛을 가리면 끊기니까 조심하고!'],
  ],
  ch3_l2: [
    ['say', 'hanui', 'surprise', '톱니바퀴가 돌고 있어…!\n여긴 시간이 흐르고 있나 봐.'],
    ['say', 'bandi', 'normal', '등대의 심장은 아직 뛰고 있거든.\n창살들이 정해진 박자에 맞춰 열렸다 닫혀.'],
  ],
  ch3_l3: [
    ['music', 'memory', 1.5],
    ['say', 'hanui', 'sad', '여기가 등불실… 불이 꺼져 있어.'],
    ['say', 'bandi', 'worry', '하늬야, 등불 속에 마지막 기억이 남아 있어.\n…볼래?'],
    ['call', 'memory', 'm3'],
    ['say', 'hanui', 'cry', '할아버지…'],
    ['stopMusic', 1],
    ['shake', 600, 0.01],
    ['say', 'shadow', '', '…오지 마라, 아이야.'],
    ['music', 'final', 0.5],
    ['say', 'shadow', '', '날이 밝으면 노인은 떠난다.\n그리고 다시는 돌아오지 못할지도 모르지.'],
    ['say', 'shadow', '', '그러니 여기 머물러라.\n이 밤 속에서, 영원히 함께.'],
    ['say', 'hanui', 'sad', '…나도 그렇게 바랐어.\n내일이 안 왔으면 좋겠다고.'],
    ['say', 'hanui', 'determined', '그래도 안 돼! 할아버지가 날마다 보여 준 아침을,\n이번엔 내가 켤 거야!'],
    ['say', 'bandi', 'normal', '태엽 거울 세 개를 한꺼번에 돌려서\n빛을 수정에 모아!'],
    ['say', 'bandi', 'worry', '시곗바늘에 닿으면 안 돼! 바늘이 다음에 멈출 자리는\n흐릿하게 미리 보이니까, 그 자리를 피해.'],
  ],
  finale: [
    ['wait', 600],
    ['music', 'memory', 2],
    ['actor', 'grand', 'grand', 9, 6, 'd'],
    ['flash', 500, 0xffe8c0],
    ['wait', 900],
    ['narr', '그림자가 걷힌 자리에, 할아버지가 서 있었다.'],
    ['say', 'grand', 'sad', '…하늬야. 여기까지 혼자 온 게냐.'],
    ['say', 'hanui', 'cry', '혼자 아니었어요.\n반디도 있었고… 어제의 나도 계속 같이 있었어요.'],
    ['say', 'grand', 'closed', '미안하다. 너를 두고 떠나는 게 무서워서\n이 할아비 마음이 시간을 붙잡아 버렸구나.'],
    ['say', 'hanui', 'sad', '저도 무서워요. 할아버지 없는 내일이.'],
    ['say', 'hanui', 'determined', '그래도 할아버지랑 보낸 어제들이\n저를 도와줄 거예요. 지금까지 그랬던 것처럼요.'],
    ['call', 'allEchoes'],
    ['say', 'bandi', 'happy', '하늬야, 지금이야!\n등대에 불을 켜자!'],
    ['call', 'relight'],
    ['say', 'grand', 'smile', '…그래. 아침이 오는구나.'],
    ['say', 'grand', 'smile', '고맙다, 하늬야. 다녀오마.\n봄이 오면, 꼭.'],
    ['call', 'ending'],
  ],
  // memories: shown on a warm-tinted stage
  m1: [
    ['narr', '— 기억 하나 —'],
    ['say', 'grand', 'smile', '하늬야, 저기 봐라.\n해가 막 고개를 내밀었지?'],
    ['say', 'hanui', 'smile', '바다가 반짝반짝해요! 별이 떨어졌어요!'],
    ['say', 'grand', 'smile', '허허, 별이 아니라 윤슬이란다.\n햇살이 물결에 부서져서 생기는 빛이지.'],
    ['say', 'grand', 'normal', '밤이 아무리 길어도,\n아침은 꼭 이렇게 인사를 하러 온단다.'],
  ],
  m2: [
    ['narr', '— 기억 둘 —'],
    ['narr', '폭풍이 몰아치던 밤.\n등대 불빛만이 검은 바다를 가르고 있었다.'],
    ['say', 'grand', 'sad', '…배가 돌아오지 않는구나.\n아범아, 어멈아….'],
    ['say', 'grand', 'closed', '아가야, 울지 마라.\n할아비가 여기 있잖니.'],
    ['say', 'grand', 'normal', '이 등대 불은 꺼지지 않을 거다.\n네가 어디에 있든, 집으로 오는 길을 비춰 줄 거야.'],
    ['narr', '그날 밤 이후, 할아버지는\n단 하루도 등대 불을 끄지 않았다.'],
  ],
  m3: [
    ['narr', '— 기억 셋 —'],
    ['narr', '오늘 저녁, 해 질 무렵의 등불실.'],
    ['say', 'grand', 'sad', '…내가 떠나면, 저 아이는 혼자겠지.'],
    ['say', 'grand', 'closed', '차라리… 내일이 오지 않는다면.'],
    ['narr', '그 혼잣말은 등불 속에 스며들었다.\n그리고 자정이 되자, 그 바람이 불을 삼켜 버렸다.'],
  ],
  // talk lines for frozen villagers & props
  talk_granny: [['say', 'hanui', 'sad', '순자 할머니는 새벽마다 골목을 쓰셔.\n오늘도 제일 먼저 나오셨나 봐.']],
  talk_kids: [['say', 'hanui', 'smile', '도윤이랑 서아가 한밤중에 연을 날리고 있었네.\n…내일 아침에 혼나겠다.']],
  talk_baker: [['say', 'hanui', 'smile', '덕배 아저씨는 첫 배 손님들에게\n갓 구운 빵을 나눠 주셔.'], ['say', 'bandi', 'happy', '아침이 오면 나도 한 입만…!'], ['say', 'hanui', 'normal', '불씨도 빵을 먹어?']],
  talk_sailor: [['say', 'hanui', 'sad', '미루 언니가 아침 배를 준비하다 멈췄어.\n…할아버지가 탈 배.']],
  talk_cat: [['say', 'hanui', 'smile', '누룽지! 생선 훔치다 딱 걸린 자세야.']],
  sign_village: [['say', 'none', '', '← 등대지기 집     부두 →']],
};

// first-visit scene per room, and solve scene
const ROOM_ENTER = { h1: 'prologue', v1: 'ch1_v1', v2: 'ch1_v2', v3: 'ch1_v3', v4: 'ch1_v4', v5: 'ch1_v5', f1: 'ch2_f1', f2: 'ch2_f2', f3: 'ch2_f3', f4: 'ch2_f4', l1: 'ch3_l1', l2: 'ch3_l2', l3: 'ch3_l3' };
const ROOM_SOLVE = { v5: 'ch1_win', f4: 'ch2_win', l3: 'finale' };
const TALK = { grand: f => f.frozen && !f.hasLantern ? 'prologue2' : 'grandTalk', clock: 'clockTalk', photo: 'photoTalk', granny: 'talk_granny', kids: 'talk_kids', baker: 'talk_baker',
  sailor: 'talk_sailor', cat: 'talk_cat', sign_village: 'sign_village' };

const ENDING = [
  '등대에 불이 켜지자, 멈춰 있던 파도가 부서졌다.',
  '갈매기가 날아오르고, 덕배 아저씨의 빵이 노릇하게 익고,\n도윤이와 서아의 연이 아침 하늘로 올라갔다.',
  '누룽지는 결국 생선을 놓쳤고,\n순자 할머니는 골목을 마저 쓸었다.',
  '그리고 첫 배가 항구를 떠났다.',
  '하늬는 부두 끝에 서서,\n바다가 반짝이는 것을 오래도록 바라보았다.',
  '윤슬.\n햇살이 물결에 부서져 생기는 빛.',
];
const CREDITS = [
  ['윤슬: 새벽을 켜는 아이', ''],
  ['기획 · 이야기 · 퍼즐', 'Claude'],
  ['프로그래밍', 'Claude'],
  ['픽셀 아트 (모두 코드로 생성)', 'Claude'],
  ['음악 11곡 · 효과음 (직접 만든 신시사이저)', 'Claude'],
  ['게임 엔진', 'Phaser 3 (MIT)'],
  ['글꼴', '갈무리 Galmuri (SIL OFL 1.1)'],
  ['팔레트', 'Resurrect 64 — Kerrie Lake'],
  ['', '플레이해 주셔서 고마워요.'],
];
const LETTER = '하늬에게.\n\n수술은 잘 끝났단다. 의사 선생님이\n봄에는 집에 가도 된다는구나.\n\n등대 불은 잘 켜고 있겠지?\n아침마다 바다를 보렴.\n네가 켠 빛이 여기까지 닿는단다.\n\n— 할아버지가';

root.STORY = { NAMES, VOICE, SCENES, ROOM_ENTER, ROOM_SOLVE, TALK, ENDING, CREDITS, LETTER };
})(typeof globalThis !== 'undefined' ? globalThis : this);
