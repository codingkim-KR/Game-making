# 검은 성전 (Black Crusade) — design notes

Browser game built from MJ's "검은 성전 공동 개발" project (story canon v0.6 in Drive).
Everything here is the working spec; code is the source of truth for numbers.

## Format
- 2D side-scrolling action (metroidvania-lite, chapter based), Korean text.
- Art resolution **480×270**, integer-scaled. 1 m ≈ 25.5 px. Knight ≈ 48 px tall, tile 16 px.
- Two cycles, both endings, compressed: cycle 1 "에른의 성전" → reversal → cycle 2 "세인의 성전" → keep / destroy.

## Tech
- Phaser 3.90.0 (bundled, `lib/`), no bundler. Script order lives in `js/manifest.json` (sim + view).
- `js/sim/*` + `js/data/*` are deterministic (60 Hz) and run in Node (`tools/test/load.js`) for bots/tests.
- `js/view/*` draws the world: parallax layers, baked terrain canvas per room, sprites, effects, UI scene.
- Fonts: Galmuri 9/11 (OFL) as bitmap fonts (`tools/art/fonts.py`); native sizes 12 / 16 px line height.

## Art pipeline (all offline Python, `tools/art`)
- `regions.py`: MJ's region source sheets (2×2 panels: far / mid / material kit / foreground) →
  `assets/regions/<ID>/` far.png (0.8×, hazed), mid.png (0.5×, keyed, hazed), face/cap/plat crops
  from the material kit, kit atlas, region.json (fog/deep/sky colours). Each sheet is re-quantised to a
  per-region k-means palette so the soft generated art becomes a clean pixel grid. Crop rects per region
  in `regions.CFG`.
- `rig.py`: 2D skeleton → pixel sprite renderer (4×4 supersampled coverage, per-shape normals, key+rim
  light, hand-picked hue-shifted ramps, outer outline + inner depth lines, orphan cleanup).
- `humanoid.py`: shared humanoid skeleton + knight builder (Erne design "C—Dawn Mantle": bell helm with
  T slit, red armband, ivory/gold mantle & tabard, silver plate). `knight_anims.py`: key-pose animations
  with tick durations; cape/tabard secondary motion from a verlet chain.
- `build_knights.py` → `assets/sprites/<hero>_<form>.png/.json` + `js/data/anim_knights.js`
  (frame timing is shared with the sim: attack active frames come from the anim `hit` ranges).

## Controls (keyboard / pad)
A/D move, W/S aim (W also interacts), Space jump, J light, K heavy (hold to charge), Shift dodge,
L parry, F heal, Q/E skills, R form swap, Esc menu. Pad: A jump, X light, Y heavy, B dodge, RB parry,
LB heal, LT/RT skills, View swap.

## Combat (from MJ's 08/09 docs, simplified)
- Forms: 직검 (1.0× dmg, posture 10, widest parry 8 ticks), 대검 (1.6×, 22, parries heavy attacks),
  세검 (0.6×, 5, fast thrusts, air mobility). One form in the prologue, switching after the holy sword (ch2).
- Light combo 3 ground + 2 air, up/down (down = pogo on hit), heavy 1.8× (hold → charge, auto release
  at 1 s, 2.4×), parry window per form, riposte counter within 0.5 s after a parry.
- Dodge 24 ticks (i-frames 1–10), air dodge once per airtime. Hit invulnerability 39 ticks.
- Resonance 0–100: hit +5, heavy +8, parry +12, kill +6, elite +15 → two equipped skills (Q/E).
- Enemy attack grades: normal (white glint, parryable), heavy (orange, only 대검 parries), unblockable
  (red, dodge). Red/orange-red is reserved for attacks (backgrounds avoid it).
- Posture for elites/bosses: fills from hits/parries, break → long stagger, +25% damage.
- Damage = ATK × form × move × 100/(100+DEF). HP 120 + 3/level (+16 per life shard). ATK 20 + level + 4/upgrade.
- Death → back to last rest altar, nothing lost. Rest refills flasks and respawns enemies.

## Story structure (compressed)
Cycle 1 (Erne, 22): P 새벽도 훈련장 (K-CIT/K-PAL, Rowen spar) → 1 회색문 (K-GAT, Raul, boss Morg) →
2 성검 수여 (K-PAL; Iris, Mare; form switch + skills) → 3 홍로성/흑맥광산 (K-FOR/K-MIN; wall jump; Hagen) →
4 종의 수도원 → 경면회랑 (K-MON/B-VER; Karden survival, Azel) → 5 밀매길 (B-MKT; Neb 10) →
6 소금바람 잔존지 (E-SALT; Rota, 단추 optional) → 7 잿빛 성채 (E-ASH; Garrick) →
8 거울궁 (E-PAL; Karden 3 phases) → 9 귀환과 배신 (K-LAK/K-CAN/H-CORE; transfer, grail, death) →
reversal ending, credits, cycle 2.
Cycle 2 (Sein, 22): 새벽도 30년 후 (Erne statue, Rowen 59) → R-GAT / R-FOR / R-MON ruins
(demon Erne encounter uses the player's most-used cycle-1 moves) → B-MKT (Neb 40) → B-TOM (보존회 evidence) →
R-PAL (demon Erne boss) → H-CAN chase (Iris 51) → H-PAL (Rowen boss) → H-ARK → H-CORE (king) →
choice: keep (loop ending) / destroy (H-ASH evacuation, Azel boss, broken-city ending).
Canon bans respected: Sein is not Erne reborn; Erne never learns the truth on screen; Azel never explains;
the demon king never enters the kingdom; Rowen is not revived; the keep ending is not happy.
