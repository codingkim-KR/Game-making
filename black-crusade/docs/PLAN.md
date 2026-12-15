# 검은 성전 — production plan (from v0.2)

Working plan for everything after the prologue + chapter 1 (v0.2, artifact
https://claude.ai/artifact/GZrJE3B7K7NSKSbNzcBYSq). Canon: MJ's story v0.6 (`01_story.md`, Drive id
12C9-nWixgH3pTjZKAEvQYvm6lPWNWLBl). Boss / monster numbers: `/home/user/bc_src/monsters/data/*.json`.
Update the **Status** list at the end whenever a step lands.

## Scope (compressed two cycles)
- Cycle 1 (Erne): ch2 … ch9 + mourning / reversal ending + credits. Every chapter 4–8 rooms.
- Cycle 2 (Sein): prologue → ch13 + keep / destroy endings, compressed (familiar places return as
  30-years-later variants or ruins; some chapters merged). New game after the cycle-1 credits.
- Canon bans (never break): Sein is not Erne reborn/clone/child; Erne never learns the truth on screen;
  Azel never explains (only the short lines in the canon); the demon king never enters the kingdom;
  Rowen is not revived and never joins; the keep ending is not happy; Karden says no "I was a hero".

## New systems
1. **Holy sword (ch2)**: `abilities.swap/skills = true`, `prog.forms = [first, second]` (second picked
   at Mare's forge, changeable there and at altars), R swaps. Skills `js/data/skills.js` `BC.SKILLS`,
   cost resonance (0–100), Q/E slots. Three lineages (canon: 방패 돌파 / 공중 추격 / 정밀 반격):
   - 돌파 `breach` (charging shoulder-cut, big posture dmg, breaks guards) · `quake` (ground slam wave)
   - 추격 `rise` (rising slash that launches + air dash) · `dive` (air dive thrust)
   - 응수 `stance` (counter stance: next hit auto-parried + riposte) · `mirror` (parry → sword-beam)
   First skill of the chosen lineage at the ceremony; others from **전승 파편** (boss drops / hidden).
2. **Forge / infirmary**: Mare upgrades the sword (`prog.upgrade`, +4 ATK) for coin + 성검 조각 (shard
   pickups); Iris adds +1 flask (herb items) and records stigma (story only).
3. **Altar menu**: rest / equip skills / form pair. No fast travel (chapters are linear).
4. **Mechanisms** (room ents): lift (moving platform on a path), lever/valve (toggles a flag → gates,
   steam vents), bell (strike: opens / stuns), wind vent (push), hoist basket. Crumble 'x', water '~' exist.
5. **Cinema** scene for montages (ending 1, keep / destroy endings): region layers + sprites + text,
   cross-fades, split / overlay, collapse (tilt, debris, shake).
6. **Cycles**: after the cycle-1 credits the title offers 1회차 / 2회차 (localStorage flag). Cycle 2 =
   hero `sein`, `state.cycle = 2`, same rooms with `cycle` variants where reused.
7. **Key items** (menu list): 라울의 가문 문장, 낡은 칼끈 (ch1, read by Garrick), 검은 갑주 조각 (ch4),
   보호 확인서 사본 (ch5), etc.

## Cycle 1
| ch | rooms (id prefix) | region / music | enemies (MJ ids) | boss / set piece |
|---|---|---|---|---|
| 2 성검 수여 | c1_court ceremony, c2_forge, c2_infirmary, c1_ring (Rowen promise, skill drill), c1_market, c1_citygate depart | K-PAL, K-CIT / ceremony, dawn_city, training | training dummies | holy sword, second form, first skill |
| 3 홍로성 | c3_pass, c3_yard, c3_lift, c3_mine, c3_valves, c3_quarters, c3_furnace, c3_freed | K-FOR, K-MIN / furnace_keep | K-FOR N01 집행검, N02 슬래그 방패꾼, N04 배기 석궁수, N06 재날개; K-MIN N03 철분 굴돼지 | 하겐 K-FOR-B01 (3 phases, valves strip armour) |
| 4 도종 수도원 / 첫 경계 | c4_cliff, c4_cloister, c4_belltower, c4_catacomb, c4_observatory, c4_verge, c4_verge2 | K-MON, B-VER / monastery, mirror, karden, azel | K-MON N01 도굴꾼, N03 등롱 차광꾼, N04 뿔양, N05 은날개; B-VER N01 긁개, N02 창수, N04 박쥐 | 카르덴 생존전 B-VER-B01 → bell rings → Azel |
| 5 밀매길 | c5_threshold, c5_market, c5_hoist, c5_cages, c5_ledger, c5_camp | B-VER, B-MKT / smuggler_road | B-MKT N01 칼잡이, N02 들개, N03 투망꾼, N04 쇠뇌수 | 밀매 감시관 B-MKT-B01; Neb (10) rescued, 보호 확인서; Mare's boundary workshop |
| 6 소금바람 | c6_field, c6_canal, c6_pier, c6_signal, c6_galley (optional Rota), c6_gate | E-SALT / salt_wind | E-SALT N02 멜꾼, N03 망부, N04 도요(flyer), N05 석궁잔류 | optional 로타 + 단추 (E-SALT-B02 adapted) |
| 7 잿빛 성채 | c7_terrace, c7_lift, c7_barracks, c7_rampart, c7_hall, c7_exit | E-ASH / ash_fortress | E-ASH N01 사역견, N02 창병, N03 방패병, N04 시위수 | 가릭 E-ASH-B01 (3 phases; reads Raul's crest; dies in the statue's salute) |
| 8 거울궁 | c8_roof, c8_garden, c8_gallery, c8_mirrors, c8_ante, c8_throne | E-PAL / mirror, karden | E-PAL N01 촛농 시종, N02 판금검사, N03 휘장 창수, N04 성핵 조율자 | 카르덴 E-PAL-B02 (armour → duel → core); Azel "돌아가는 길은 아직 같은가." |
| 9 귀환과 배신 | c9_landing, c9_parade, c9_infirmary, c9_corridor, c9_grail | K-LAK, K-CIT, K-PAL, H-CORE / return_triumph, betrayal | — | Orik's two pats, sealing, recovery device, sudden death |
| end | cinema: mourning → succession → reversal → demon Erne born → coronation → credits | grief, reversal | | title, cycle-2 unlock |

## Cycle 2 (compressed)
| ch | content | regions / music | boss |
|---|---|---|---|
| P | Sein's selection; Erne statue + record "서거"; Rowen 59 ("칼을 쥔 손보다 돌아올 길을 먼저 봐라"); king with Elian's face (no apology habit) | K-PAL, K-CIT / dawn_city_30, training | spar with old Rowen |
| 1 | Grey Gate 30 years on: built-up wall, toll house, memorial, refugees turned away; new commander | K-GAT / grey_gate | new commander (K-GAT-B03 adapted) |
| 2 | ceremony again (same praise lines), skills | K-PAL / ceremony | — |
| 3 | monastery + boundary: demon Erne first encounter (B-VER-B01 2nd form), Azel "네 앞의 아이도 끝내 돌아갔지" | K-MON, B-VER / monastery, boss_demon_erne | encounter |
| 4 | the rescued child's city: Neb 40, the certificate on the wall, ledger theft, hostage device | B-MKT / market_city | 성인 네브 B-MKT-B02 |
| 5 | record convoy → discarded records (hypothesis); optional ossuary | B-VER, B-TOM / archive | — |
| 6 | abandoned monastery + salt depot; Mare 64, Lien 42, Bern 61, Doa; medicine route | R-MON / ruins | 무음 종지기 R-MON-B01 |
| 7 | fallen forge + grey gate lines | R-FOR, R-GAT / ruins | 문턱 수비대장 R-GAT-B01 |
| 8 | Erne's domain: remnant city → remnant palace | R-CIT, R-PAL / boss_demon_erne | 마왕 에른 R-PAL-B01 (4 phases); Azel "이번에는 무엇을 가지고 돌아갈 셈이지?" |
| 9 | refuse purification; canal chase; Iris 51's deleted record | H-CAN, H-CIT / chase | — |
| 10 | Rowen 59 blocks the palace | H-PAL / boss_rowen | 근위대장 로웬 H-PAL-B01; dies after the seal box |
| 11 | succession archive; 보존회 takes the blueprints | H-ARK / archive | — |
| 12 | 삼관회 + king | H-CORE / boss_king | H-CORE-B01/B02; warns about Azel |
| choice | keep → montage (Sein 52 murdered, reversal, Azel's silhouette) / destroy → H-ASH evacuation → Azel boss + core → broken-city morning | H-ASH / ending_keep, boss_azel, ending_destroy | 아젤 H-ASH-B01 |

## Cycle 2 — build plan (compressed; room prefix `s<N>_`, story files `story_s<N>.js`)
Hero `sein` (sheets sein_long / great / rapier exist), `state.cycle = 2`, new game from the title (BC.startCycle2 in
js/view/title.js). Sein starts at level 1 (skills from s2's ceremony, same three lineages). Canon: docs/STORY.md 2회차.
Reuse cycle-1 enemies wherever the place returns (tinted or as remnants); new art only where listed.

| ch | rooms | regions / music | enemies | boss (MJ id) |
|---|---|---|---|---|
| s0 서막 | s0_outpost (passage collapse, wounded soldiers), s0_court (Erne statue + record "서거"), s0_ring (Rowen 59), s0_hall (king) | K-CIT, K-PAL / dawn_city_30, training | training | spar with old Rowen (RowenSpar, rowen_old) |
| s1 회색문 30년 뒤 | s1_road, s1_toll, s1_memorial, s1_wall | K-GAT / grey_gate | ch1 beasts + toll guards (ch1 soldier sheets) | 탄약 장전 감독관 K-GAT-B03 (new commander) |
| s2 성검 수여 | s2_court (same praise lines, BC.C2.PRAISE), s2_forge (Mare is at the boundary now: a stranger smith) | K-PAL / ceremony | — | — |
| s3 첫 경계 | s3_cloister, s3_bell, s3_verge | K-MON, B-VER / monastery, boss_demon_erne | c4 mobs | 마왕 에른 조우 B-VER-B01 (2nd form; flees/ends at a bell or time) |
| s4 네브의 도시 | s4_gate, s4_market, s4_ledger, s4_shelter | B-MKT / market_city | c5 mobs as Neb's gang | 성인 네브 B-MKT-B02 (hostage device) |
| s5 기록과 폐수도원 | s5_convoy, s5_records, s5_monastery (Mare 64, Lien 42, Bern 61, Doa), s5_bell | B-TOM, R-MON / archive, ruins | R-MON new (5) | 무음 종지기 R-MON-B01 |
| s6 무너진 대장간과 회색문 선 | s6_forge, s6_lines, s6_gate | R-FOR, R-GAT / ruins | c3 + ch1 remnants | 문턱 수비대장 R-GAT-B01 |
| s7 에른의 영역 | s7_city, s7_palace_out, s7_palace, s7_throne | R-CIT, R-PAL / boss_demon_erne | c8 court mobs as remnants | 마왕 에른 R-PAL-B01 (4 phases); Azel "이번에는 무엇을 가지고 돌아갈 셈이지?" |
| s8 정화 거부와 수로 | s8_square, s8_canal (chase), s8_infirmary (Iris 51) | H-CIT, H-CAN / chase | H-CIT new (5) | — |
| s9 근위대장 | s9_gate, s9_hall, s9_vault (seal box) | H-PAL / boss_rowen | H-CIT kinds as palace guards | 근위대장 로웬 H-PAL-B01 |
| s10 계승원과 왕 | s10_archive, s10_core, s10_throne, choice | H-ARK, H-CORE / archive, boss_king | H-ARK/H-CORE new (5) | 삼관회 H-CORE-B01 → 엘리안의 얼굴을 한 왕 H-CORE-B02 |
| keep | cinema 'ending_keep' | — / ending_keep | | |
| destroy | s11_evac (H-ASH), s11_core → cinema 'ending_destroy' | H-ASH / evacuation, boss_azel, ending_destroy | H-ASH remnants | 초대 용사 아젤 H-ASH-B01 + first cloned grail core |

Build order: cycle-2 framework + s0 + s2 → demon Erne (both fights) → s1 + commander → s3 → Neb + s4 → R-MON mobs +
bell-ringer + s5 → captain + s6 → s7 → H-CIT mobs + s8 → Rowen boss + s9 → H-ARK/H-CORE mobs + 삼관회/king + s10 →
endings (keep cinema; evacuation + Azel + destroy cinema) → full flow, balance, publish.

## Art lists
- Mobs: one builder per region file (`tools/art/mobs_<region>.py` + `build_mobs_<region>.py`, each writes
  its own `js/data/anim_mobs_<region>.js`, added to the manifest). Follow docs/ART_BRIEF.md.
- Bosses: Hagen, Karden (+ armour-broken sheet + core), 밀매 감시관, Rota + 단추, Garrick; cycle 2: new
  commander, demon Erne (encounter + giant), Neb 40, 종지기, 수비대장, old Rowen combat, king, Azel.

## Tests (keep green)
`node tools/test/rooms.js` · `node tools/test/bossbot.js <boss>` · `node tools/test/flow.js --turbo 4`
(extend ROUTE per chapter) · screenshots via `tools/test/tour.js`.

## Status
- [x] v0.2 prologue + ch1 published (PR #5)
- [x] ch2 systems: six resonance skills (`js/data/skills.js`, Q/E slots + cooldowns on the HUD, sword
  beam / floor wave projectiles), two-form pair + R swap flourish, Mare's forge (`c2_forge`: second form,
  +4 ATK upgrades for coin + 성검 조각, `BC.C2.FORGE`), Iris's infirmary (`c2_infirmary`: +1 flask once),
  altar menu (휴식 / 공명 기술 / 검 형태), story `{menu}` choice step
- [x] ch2 content (`js/data/story_c2.js`, `js/data/rooms/c2.js`): travel card, ceremony (Alder, Elian's
  slip, lineage → first skill), hub free time (forge, infirmary, Rowen's promise + skill drill, market
  chatter, canon mural), departure with the supply wagon → `c3_pass` door (until it exists: "3장 준비 중"
  card → title); flow.js ROUTE runs through it
- [x] mechanisms (`js/sim/mechanisms.js`, spec in its header): lift, lever/valve, shutter gate, steam vent,
  bell, wind vent, portal; test room `test_mech`
- [x] ch3 홍로성 (c3_pass … c3_freed, Hagen), ch4 수도원과 첫 경계 (c4_cliff … c4_verge2, Karden survival, Azel)
- [x] cycle 1 playable end to end (flow from the title through ch9, the ending cinema and the credits: 683 s at --turbo 4, 8 assists, level 23)
- [x] ch8 enemies (E-PAL-N01..N06: 촛농 시종, 문장 판금검사, 휘장 창수, 성핵 조율자 [wards allies], 거울면 여종 [echo], 수여 바늘새): `js/data/enemies_c8.js`, `js/sim/mobs_c8.js`, art `tools/art/mobs_c8.py`, test rooms `arena_c8_road` / `arena_c8_gallery`; L18 avg bot: 1v1 12-37% HP lost, combos 60-70%
- [x] ch5 경면회랑의 밀매길 (`js/data/rooms/c5.js`, `js/data/story_c5.js`, route `tools/test/routes/c5.js`): c5_threshold, market, hoist (2 baskets), cages (lever + shutters), ledger (Warden boss), camp (Mare); S.c5_end -> '6장 준비 중' card -> title until c6_field exists. flow --chapter 5 --turbo 4: ~80 s wall, 1 assist (cages), L13->15; ch4 -> c5_threshold hand-off verified
- [x] ch7 잿빛 성채 (`js/data/rooms/c7.js`, `js/data/story_c7.js`, route `tools/test/routes/c7.js`): terrace, lift (cage lift + winch + basket), barracks, rampart, hall (Garrick, knot/crest recognition), exit; S.c7_end -> c8_roof (or '8장 준비 중' card -> title). flow --chapter 7 --turbo 4: ~70 s wall, 1 assist (c7_lift), L17->19
- [x] ch6 enemies + Rota (E-SALT-N01..N05: 소금턱 쥐 [lurk pack, food pile], 짐틀 멜꾼 [grab -> slam -> stuck], 뒤집힌 망부 [tide beats: net / harpoon], 유리부리 도요 [glide -> fold -> peck], 염창 석궁잔류 [call, level shot, shake, reload]; boss 로타 + 단추: spare him -> she covers him, strike him -> fury + faster berserk set, same rewards): `js/data/enemies_c6.js`, `js/sim/mobs_c6.js`, `js/sim/boss_rota.js` (BC.C6.rotaTrigger / startRota, flags rota_down / c6_button_down, story ids c6_rota_intro / c6_rota_down with default scenes), art `tools/art/mobs_c6.py`, test rooms `arena_c6_road` / `arena_c6_rota`; bossbot L15 x16 (long/great/rapier): spare good 15-16 avg 13-16 poor 9-16, strike / berserk good 15-16 avg 13-15 poor 11-16; N06 흰거품 종괴 not done (no art)
- [x] ch6 소금바람의 잔세 rooms + story (`js/data/rooms/c6.js`, `js/data/story_c6.js`, route `tools/test/routes/c6.js`): c6_field (cut stalks / carcass / tracks, rat pack, gust lever -> up-draft to shard ledge), c6_canal (flood wheel -> barge ride, crossbow + net-man far bank, drain wheel -> aqueduct gate, life shard), c6_pier (refuge: rest altar, survivors' bell testimony, pier gaps, galley hatch), c6_galley (optional Rota + 단추, fragment on the far step), c6_signal (lift A, zig-zag boards, lift B, cracked rescue bell), c6_gate (rest altar, last pack, gust lever -> fragment ledge, c6_end -> c7_terrace); flow --chapter 6 --turbo 4: ~50 s wall, 0 assists, L15->17; ch5 -> c6_field hand-off verified (1 assist, c5_cages); Rota fought in c6_galley (flow `--from c6_galley`)
- [x] ch9 귀환과 배신 + 1회차 ending (`js/data/rooms/c9.js`, `js/data/story_c9.js`, `js/view/cinema.js`, route `tools/test/routes/c9.js`): c9_landing (Orik's two pats, the first tremor), c9_parade (Grey Gate cart family, Hongro workers, the merchant who learned his name; Rowen at the gate), c9_infirmary (Iris: rest and treatment heal it; the court's rite; Rowen signs the transfer), c9_corridor (Orik seals the gate behind him), c9_grail (praise, the sword given, the devices; one free step breaks one device; the core taken; no king fight) -> `BC.Cinema.play('ending1')`: mourning (coffin + glove, the record's blank), grail chamber (core box, mirrored seats, Elian's voice cut, the old king's grip), the reversal (50 s), the body in the shadow (holy-sword theme -> its low form), coronation + chronicle; credits (licenses, no names) -> title with 1회차 / 2회차 (`BC.startCycle2` placeholder card "준비 중"; cleared flag `blackcrusade.cleared1`, memory-only under ?nosave). Saves: nothing saves in the grail chamber or the cinema; 이어하기 after the credits resumes at the corridor checkpoint. flow --chapter 9 --turbo 4 --shots: ~95 s wall incl. ending + credits, 0 assists, back at the title
- [x] ch8 대칭 왕궁과 검은 왕 (`js/data/rooms/c8.js`, `js/data/story_c8.js`, route `tools/test/routes/c8.js`), right to left: c8_roof (the dawn palace's towers swapped, the collapsed ceiling shaft), c8_garden (the old garden sunk into a rock cave, well basket up), c8_gallery (the prologue gallery mirrored, rest altar; nook c8_library: mirror writing, 「새벽도」), c8_mirrors (corridor + its reflection, walk-through mirrors, the lever behind the glass), c8_ante (the court mirrored under a stone sky: statue hung from the ceiling, mural upside down), c8_throne (rest altar; Karden final via BC.C4K.onFinalIntro / onDown: the reach, the salute, no words; silent shard resonance with karden_armor_shard; Azel's first step inside, 「돌아가는 길은 아직 같은가.」, no answer; Rowen / Iris / Mare / the people -> home); S.c8_end -> c9_landing (or '9장 준비 중' card -> title). flow --chapter 8 --turbo 4: ~95 s wall, 0 assists, L19->22; ch7 -> c8_roof verified; bossbot karden L19: long good 6/6, avg 4/6, great poor 5/6
- [x] cycle 2 start — framework + s0 서막 + s2 성검 수여 (`js/data/cycle2.js`: `BC.startCycle2` [confirm before overwriting a save → new state cycle 2, hero `sein`, L1, `s0_outpost`], `BC.heroName`, `BC.CY2` grid / chapter-end helpers; rooms `js/data/rooms/s0.js` + `js/data/story_s0.js`: s0_outpost [crumbling passage over a spike trench, three wounded soldiers, rescue squad → recommendation], s0_court [Erne's statue + record], s0_ring [old Rowen, enemy `rowen_spar_old` = RowenSpar with `winStory`/`loseStory` defs, advice line], s0_hall [the king, no apology] → s1_road '1' or the "1장 · 회색문, 30년 뒤 — 준비 중" card; `js/data/rooms/s2.js` + `js/data/story_s2.js`: s2_court [ceremony with `BC.C2.PRAISE`, lineage → first skill], s2_hub [young smith's forge menu `BC.S2.forgeMenu`, altar, townspeople, quartermaster, gate] → s3_cloister '1' or the "3장 · 첫 경계 — 준비 중" card). Routes `tools/test/routes/s0.js` / `s2.js`, `flow.js --chapter s0|s2` (presets may set cycle / hero). flow --turbo 4: s0 ~40 s wall, 1 assist (spike trench), L1→2; s2 ~18 s, 0 assists. Saves keep `cycle` / `prog.hero`, 이어하기 resumes cycle 2
- [x] cycle 2 · 1장 회색문, 30년 뒤 (`js/data/rooms/s1.js` + `js/data/story_s1.js`, route `tools/test/routes/s1.js`): s1_road (door 1 in from s0, altar, hounds + customs spear), s1_toll (customs, refugees turned back, ledge nook with a life shard), s1_memorial (names-only stone, altar), s1_wall (the depot = `arena_s1_wall` layout) → ropes handed out → `s1_done` → s2_court '1'. Enemies `js/data/enemies_s1.js` (tinted ch1 soldier sheets `toll_*`, `gate_hound`; boss `loader`). Boss 탄약 장전 감독관 K-GAT-B03: `js/sim/boss_loader.js` (BC.Loader: 장전봉 찍기 / 단발 쇠뇌대 / phase 2 비상 장전 연사 + 탄통 굴리기; two fixed loaders `loadmach` fire on a cycle, 3 handle strikes jam one for 5 s; ammo 3 (+1) -> pack opens = reload opening ×1.3 dmg / ×1.8 posture), art `tools/art/boss_s1.py` + `build_boss_s1.py` → `boss_loader`, `fx_s1` sheets + `js/data/anim_s1.js`, `TEST_BOSSES.loader` (cycle 2; bossbot now reads `cycle` and reacts to aim lines / projectiles). bossbot L3 avg ×8: long 8/8, great 5/8, rapier 8/8; good 8/8 each; poor 5-6/8. flow --chapter s1 --turbo 4: ~37 s to s2_court, 0 assists, L2→5; s0 → s1 → s2 hand-off verified
- [x] cycle 2 · 마왕 첫 조우 B-VER-B01 (for s3_verge): `BC.ERNE.encounter(w, { endStory, form, arena, x, intro, surviveT, music })` in `js/sim/boss_erne.js` (BC.ErneEncounter, tag `erne`; `BC.ERNE.stop(w, reason)` for a bell / event; flags `erne_met` + `erne_met_<time|down|reason>`; built-in story `erne_retreat` = letterbox while he leaves → `opts.endStory` or control back). 45 s survival, bar = time left, name 마왕: A01 oath (normal) / A02 fixed step-dash (heavy) / 15 s A03 two floor waves left → right, centre safe / 30 s A04 execute (unblockable); cues listen (15 s) and chest (30 s); posture break pushes 0.8 m; a lethal hit leaves 1 HP and ends it ('down'). Resonance: every oath telegraph rings Sein's sword with his (sword_resonance, both tips shiver; the first loud), A03's plants ring out of tune. End: he walks over, raises the sword, the swords ring, the sword stops, he looks away and backsteps into the dark (shade + mist) — no word. Cycle-1 record `blackcrusade.erne1` = {form, lineage} written by `BC.markCleared1` (cinema.js), read by `BC.erneRecord()` (defaults long / first lineage) → sheet `boss_erne_<form>` with the player's own motions. Art `tools/art/erne_demon.py` (shared demon look for the later giant form) + `build_boss_erne.py` → `boss_erne_long|great|rapier|fx` + `js/data/anim_erne.js`; def `js/data/enemies_erne.js` (TEST_BOSSES `erne_encounter` / `_great` / `_rapier`), test room `arena_erne_verge`. bossbot (setup `prog` overrides + survival summary) Sein L6 ×40: avg survives 82–90 % (end HP mean 38–46 %), poor down 27–52 %, good 0–5 %
- Status: 2회차 · 4장 네브의 도시 — s4_gate/s4_market/s4_ledger/s4_shelter(arena_s4_shelter) + 보스 성인 네브(인질 장치: 불 켜진 말뚝 자물쇠를 쳐 끈을 끊는다). 평균 봇 L8 long/great/rapier 10/10, flow 어시스트 0, rooms 문제 0. 다음 s5_convoy 미구현.
- [x] cycle 2 · 3장 첫 경계 (`js/data/rooms/s3.js`, `js/data/story_s3.js`, route `tools/test/routes/s3.js`): s3_cloister (c4 cloister map, emblem / face-down mirrors shown again, entry door 1 from s2), s3_bell (c4 tower map, bells -> gates, fragment nook), s3_verge (pack -> `BC.ERNE.encounter`, story `s3_erne_end`, far bell, door 2 opens on `erne_met`), s3_screen_a / s3_screen_b (two fighting corridors, altar at the start of a), s3_ridge (Azel: 「네 앞의 아이도 끝내 돌아갔지」, menu -> 「돌아가는 등을 오래 봤지」) -> `s3_end` (flag `s3_done`, chapter 4) -> s4_gate '1'. flow --chapter s3 --turbo 4: ~70 s to s4_gate, 0 assists, L4->6 (bot clears ~70%; full clear ≈ L6 at the encounter, L7 at the end); flow --chapter s2 continues into s3 (L7 at s4_gate)
- Status: 2회차 · 6장 무너진 홍로성과 회색문 — s6_forge (R-FOR, 구리 밸브로 압력문 + 정비 고리 우회, 둥지 생명 조각) / s6_lines (R-GAT 수레길, 높은 회랑 우회) / s6_gate (= arena_s6_gate) + 보스 문턱 수비대장 (`js/sim/boss_captain.js`: 정면 방패, 무릎 돌기 지연으로 옆구리 열기, 문턱 방패 뒤 검사 자세 반격창, 2페이즈 피난문 닫힘·손잡이 사수, 한 구석 6초 체류 시 구석 띠). 아트 tools/art/boss_s6.py. L12 평균 봇 long/great/rapier 8/8, 남은 HP 약 20~60%, 약한 봇 간혹 패배; flow --chapter s6 어시스트 0; 장 끝 s7_city '1' (없으면 준비 중 카드).
- Status: 2회차 · 5장 전투 — R-MON 몹 rm_sparrow/rm_roper/rm_shelf/rm_goat/rm_archivist (`js/sim/mobs_s5.js`, `js/data/enemies_s5.js`, 시험장 arena_s5_road/arena_s5_knots) + 보스 무음 종지기 방 s5_bell (`js/sim/boss_bellkeeper.js`: 타종판 유인, 소거 맥동 뒤 갈비 열림 1.5초, 2페이즈 껍질 디딤돌·이중 밀기, 3페이즈 소리 없는 잔향; 숨은 벽 타종판 3개를 먼저 읽으면 싸움 없이 기록 회수 `s5_bell_avoided`). 아트 tools/art/mobs_s5.py. L10 평균 봇 long/great/rapier 8/8 (남은 HP 대체로 20~60%), 약한 봇 24판 1패; 1:1 전부 승, 조합 90/96; rooms 문제 0. 문 '2'는 `BC.S5.bellExit` 연결 대기.
