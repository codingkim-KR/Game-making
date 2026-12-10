# 윤슬: 새벽을 켜는 아이

꺼져 버린 등대를 다시 켜러 떠나는 아이의 이야기. 지나간 내 발자국이 "메아리"가 되어 함께 퍼즐을 푸는 탑다운 픽셀 아트 퍼즐 어드벤처입니다.

- 13개 방(프롤로그 + 마을 5 + 숲 4 + 등대 3), 보스 3종, 약 30~45분
- 그림, 음악 11곡, 효과음 37종을 모두 코드로 직접 만들었습니다 (`tools/`)
- 키보드, 게임패드, 터치 화면 지원. 진행은 브라우저에 자동 저장됩니다
- 타이틀의 음악실에서 이야기 중에 들은 곡을 다시 들을 수 있습니다
- 엔딩을 보면 타이틀에 '방 다시 하기'가 생겨서 아무 퍼즐 방이나 처음 상태로 다시 풀 수 있습니다 (방마다 최고 기록이 남습니다)

## 실행

빌드가 필요 없는 정적 웹 페이지입니다. 이 폴더를 아무 정적 서버로 열면 됩니다.

```bash
cd yunseul
python3 -m http.server 8000
# 브라우저에서 http://localhost:8000 열기
```

`index.html`을 파일로 바로 열면 브라우저 보안 정책 때문에 소리와 글꼴이 막힐 수 있으니 서버로 여세요.

다른 페이지 안에 들어간 채로 열리면(예: 미리보기 창) 게임 화면을 한 번 클릭해야 키보드가 게임에 닿습니다. 그때는 타이틀에 '화면을 클릭해서 시작'이 보입니다.

## 조작

| 행동 | 키보드 | 게임패드 |
|---|---|---|
| 이동 | 방향키 / WASD | 스틱 / 십자키 |
| 살펴보기·레버·거울·대사 | Z / Space / Enter | A |
| 섬광 | X | X |
| 되감기 (지금 시도를 메아리로 남기기) | C | Y |
| 다시 (길게: 메아리 모두 지우기) | R | Back |
| 마지막 메아리 지우기 | V / Backspace | LB |
| 힌트 | H | LT |
| 4배속 · 대사 빨리 넘기기 | Shift | RB / RT |
| 일시정지 (조작법·설정) | Esc / P | Start |

## 폴더

| 경로 | 내용 |
|---|---|
| `js/sim.js` | 결정론적 퍼즐 시뮬레이션 (60Hz, Node에서도 동작) |
| `js/bosses.js` | 보스 3종의 규칙 |
| `js/levels.js` | 방 지도, 오브젝트, 힌트 |
| `js/story.js` | 대사, 기억, 결말, 크레딧 |
| `js/game.js` | Phaser 3 장면, 조명, 연출, 입력 |
| `js/audio.js` | 음악(루프 지점, 스템 레이어)과 효과음 |
| `js/bot.js` | 풀이 스크립트를 입력으로 바꾸는 자동 플레이어 |
| `tools/art/` | 스프라이트, 타일, 초상화, 보스, 타이틀, 비트맵 글꼴 생성기 (Python, Pillow) |
| `tools/music/` | 신시사이저, 작곡, 효과음 (Python, numpy) |
| `tools/test/` | 검증 도구 |
| `docs/DESIGN.md` | 설계 문서 |

## 검증

```bash
node tools/test/solve.js          # 모든 방이 풀리는지, 지름길이 막혔는지
node tools/test/jitter.js v1,l3 40  # 입력 타이밍을 사람처럼 흔들었을 때 성공률 (방, 시행 횟수)
node tools/test/human.js l3       # 앞을 조금만 내다보고 늦게 반응하는 가상 플레이어로 보스 시험
node tools/test/fuzz.js           # 무작위 입력으로 시뮬레이션 오류·벽 끼임·우연한 풀이 찾기
node tools/test/browser_fuzz.js   # 실제 게임에서 무작위 키 입력 (정적 서버를 8765 포트로 먼저 열어 두기)
```

## 사용한 무료 자료

- [Phaser 3](https://phaser.io) (MIT)
- [갈무리 Galmuri](https://github.com/quiple/galmuri) 글꼴 (SIL Open Font License 1.1)
- [Resurrect 64](https://lospec.com/palette-list/resurrect-64) 팔레트 (Kerrie Lake)
