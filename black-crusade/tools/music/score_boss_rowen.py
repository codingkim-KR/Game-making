# 검은 성전 — boss_rowen: "근위대장 로웬". G minor, 3/4 at 176 bpm (one beat to the bar), 72 bars (loop ~74 s), hall + stone.
# The duel with old Rowen: his teaching theme grown into a fencing duel. Each 4/4 bar of the theme becomes two quick
# 3/4 bars. Intro: snare rolls and rim clicks, violin runs like blades, brass hits. A: the tragic (G minor) form of
# Rowen's theme in cellos + horns over a fierce oom-pah-pah of basses and spiccato strings. B: the theme as he taught
# it, Bb major, proud, in trumpets and horns. C: the exchange - violin runs against brass hemiolas (2+2+2 across the
# bars), fragments of the theme in the cellos. A': everything on the tragic theme; the dominant turns it back.
from motifs import *
from orch_ext import snare, snare_roll, crash

MELODY_GAIN = 1.4
TITLE = '근위대장 로웬'
BPM = 176
EQ = [(50, -2, 0.7), (3000, 1.5, 0.8)]

RM3 = "Bb3:3 | A3:2 G3:1 | A3:3 | D3:3 | C4:2 Bb3:1 | A3:2 G3:1 | F#3:3 | D3:3 | Eb3:2 F#3:1 | G3:2 A3:1 | Bb3:3 | C4:2 Eb4:1 | " \
      "D4:2 C4:1 | Bb3:2 A3:1 | G3:3 | r:3"
RM3_CH = "Gm:3 | Gm:3 | D:3 | D:3 | Cm:3 | Adim:3 | D:3 | D:3 | Eb:3 | Cm:3 | Gm:3 | Cm:3 | Gm:3 | Eb:2 D:1 | Gm:3 | Gm:3"
RB3 = "D4:3 | C4:2 Bb3:1 | C4:3 | F3:3 | Eb4:2 D4:1 | C4:2 Bb3:1 | A3:3 | F3:3 | G3:2 A3:1 | Bb3:2 C4:1 | D4:3 | Eb4:2 G4:1 | " \
      "F4:2 Eb4:1 | D4:2 C4:1 | Bb3:3 | r:3"
RB3_CH = "Bb:3 | Bb:3 | F:3 | F:3 | Eb:3 | Cm:3 | F:3 | F:3 | Gm:3 | Eb:3 | Bb:3 | Eb:3 | Bb:3 | Gm:2 F:1 | Bb:3 | Bb:3"
RUN_UP = [55, 57, 58, 60, 62, 63, 66, 67]            # G harmonic minor


def waltz(m, chs, vel=0.45, bass_vel=0.6):
    """bass on 1, spiccato chords on 2 and 3"""
    for b, vs, d, sym in voicings(chs, 55, 67, 3):
        root = bass_of(sym, 1)
        m.add(bowed(hz(root), m.sec(0.9), hv(bass_vel), voices=3, body='bass', attack=0.02, release=0.2), b, rev=0.12, send='stone')
        m.add(pizz(hz(root + 12), m.sec(0.5), hv(bass_vel * 0.8), body='cello'), b, pan=-0.1, rev=0.15, send='stone')
        for off in (1, 2):
            if off < d:
                for k, mm in enumerate(vs):
                    m.add(spicc(hz(mm), m.sec(0.3), hv(vel), voices=2, body='viola'), b + off, pan=-0.3 + 0.25 * k, rev=0.15, send='stone')


def snare_bar(m, b, lvl=1.0):
    for off, v in ((0, .6), (1, .32), (1.5, .28), (2, .45), (2.5, .32)):
        m.add(snare(hv(v * lvl), f=215), b + off, pan=-0.15, rev=0.15, send='stone', human=0.003)


def render():
    m = Mix(BPM, 216, sends=('hall', 'stone'), bar=3)
    intro = chseq("Gm:6 | D:6 | Gm:6 | D:6", 0)
    A = chseq(RM3_CH, 24)
    B = chseq(RB3_CH, 72)
    C = chseq("Gm:6 | Eb:6 | Cm:6 | D:6 | Gm:6 | Ab:6 | Cm:3 Adim:3 | D:6", 120)
    A2 = chseq(RM3_CH, 168)
    # ---- intro: blades - violin runs, brass hits, rolls
    for k in range(4):
        b0 = k * 6
        sym = 'Gm' if k % 2 == 0 else 'D'
        for mm in chord_tones(sym, 3)[1:4]:
            m.add(brass(hz(mm), m.sec(0.8), 0.7, kind='trombone', attack=0.01, release=0.25, sfz=0.7), b0, rev=0.3, send='hall')
        run = RUN_UP if k % 2 == 0 else RUN_UP[::-1]
        for j, mm in enumerate(run):
            m.add(spicc(hz(mm + 12), m.sec(0.25), hv(0.42 + 0.03 * j), voices=3, body='violin'), b0 + 2 + j * 0.5, pan=0.3, rev=0.2, send='hall')
        m.add(snare_roll(m.sec(1.5), 0.2, 0.55), b0 + 0.5, pan=-0.15, rev=0.2, send='stone')
    bassline(m, intro, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.02, release=0.3), octave=1, vel=0.6, rev=0.15,
             send='stone', pattern=[(0, 1, 0), (3, 1, 0)])
    # ---- A: tragic theme in cellos + horns
    line(m, mel("D3", 23) + mel(RM3, 24), cello, vel=0.85, pan=0.15, rev=0.3, send='hall')
    line(m, mel("D3", 23) + mel(RM3, 24, oct_=1), horn_line, vel=0.75, pan=-0.1, rev=0.3, send='hall')
    waltz(m, A, 0.42, 0.55)
    # ---- B: as he taught it - Bb major, trumpets + horns, strings held
    line(m, mel("F3", 71) + mel(RB3, 72, oct_=1), horn_line, vel=0.85, pan=0.15, rev=0.35, send='hall', kind='trumpet')
    line(m, mel("F3", 71) + mel(RB3, 72), horn_line, vel=0.8, pan=0.25, rev=0.35, send='hall')
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.15, release=0.4, body='viola'), 55, 70, nv=3, vel=0.32, rev=0.3, send='hall')
    waltz(m, B, 0.38, 0.55)
    # ---- C: the exchange - violin runs vs brass hemiolas, theme fragments in the cellos
    for b, sym, d in C:
        ct = chord_tones(sym, 4)
        run = [ct[1], ct[2], ct[3], ct[4], ct[5], ct[6], ct[5], ct[4], ct[3], ct[2], ct[3], ct[4]]
        for j, mm in enumerate(run):
            m.add(spicc(hz(mm), m.sec(0.25), hv(0.36 + (0.08 if j % 3 == 0 else 0)), voices=3, body='violin'), b + j * 0.5, pan=0.3, rev=0.15, send='hall')
    for b, vs, d, sym in voicings(C, 46, 60, 3):
        for off in (0, 2, 4):
            if off >= d:
                continue
            for k, mm in enumerate(vs):
                m.add(brass(hz(mm), m.sec(0.7), hv(0.55), kind='trombone', voices=2, attack=0.01, release=0.2, sfz=0.6), b + off,
                      pan=(k - 1) * 0.3, rev=0.25, send='hall')
    line(m, mel("Bb3:3 | A3:2 G3:1 | A3:3 | D3:3 | r:12 | C4:2 Bb3:1 | A3:2 G3:1 | F#3:3 | D3:3 | r:12", 120), cello, vel=0.8, pan=0.15,
         rev=0.3, send='hall')
    bassline(m, C, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.02, release=0.2), octave=1, vel=0.6, rev=0.12,
             send='stone', pattern=[(0, 1, 0), (2, 1, 0), (4, 1, 0)])
    # ---- A2: everything on the tragic theme
    line(m, mel("D4", 167) + mel(RM3, 168, oct_=1), section_line, vel=0.8, pan=-0.15, rev=0.3, send='hall', body='violin', legato_=1.02)
    line(m, mel("D3", 167) + mel(RM3, 168), horn_line, vel=0.85, pan=0.15, rev=0.3, send='hall')
    line(m, mel(RM3, 168), cello, vel=0.7, pan=0.2, rev=0.3, send='hall')
    pad(m, A2, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.04, release=0.3), 46, 58, nv=3, vel=0.42, rev=0.3, send='hall')
    waltz(m, A2, 0.45, 0.6)
    m.add(crash(0.5), 168, pan=0.3, rev=0.35, send='hall')
    # ---- percussion: snare every bar, timpani every two bars, rolls into each section
    for bar in range(72):
        b = bar * 3
        sec = 'i' if bar < 8 else 'A' if bar < 24 else 'B' if bar < 40 else 'C' if bar < 56 else 'A2'
        if sec != 'i':
            snare_bar(m, b, {'A': 0.8, 'B': 0.9, 'C': 0.85, 'A2': 1.0}[sec])
        if bar % 2 == 0:
            sym = [s for bb, s, d in intro + A + B + C + A2 if bb <= b][-1]
            root = bass_of(sym, 2)
            m.add(timp(hz(root if root <= 50 else root - 12), hv(0.55)), b, rev=0.25, send='hall')
        if sec in ('C',) and bar % 2 == 1:
            m.add(war_drum(56, hv(0.55)), b + 1, rev=0.2, send='stone')
    for b in (69, 117, 165):
        m.add(snare_roll(m.sec(3), 0.2, 0.7), b, pan=-0.15, rev=0.2, send='stone')
    m.add(cym_swell(m.sec(6), 0.4), 210, rev=0.4, send='hall')
    return m.render()
