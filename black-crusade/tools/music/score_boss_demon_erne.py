# 검은 성전 — boss_demon_erne: "마왕 에른". D phrygian/minor, 160 bpm 4/4 driven 3+3+2, 48 bars (loop 72 s), hall + cathedral.
# Erne become the demon king: his sword theme in its corrupted form (A->Ab, B->Bb, tritone harmony) hammered by
# trombones and tuba over a 3+3+2 cello ostinato (D D D Eb D D Ab G) and war drums; Karden's chorale, moved to D, on
# organ and low choir; then the tragic heart - violins and women sing the ORIGINAL Holy Sword theme, the hero he was,
# over the drums; the corrupted theme returns with the whole choir; a battle where horns fling the true head against
# the corrupted one in the low brass; the ostinato alone leads back.
from motifs import *
from orch_ext import crash

MELODY_GAIN = 1.9
TITLE = '마왕 에른'
BPM = 160
EQ = [(45, -2.5, 0.7), (2800, 1.5, 0.8)]

KA_D = "D4:2 F4 E4 | Eb4:3 D4 | C4:2 Bb3 A3 | D4:4"
KB_D = "F4:2 A4 G4 | Ab4:3 G4 | F4:2 Eb4 D4 | C#4:2 D4:2"
KA_D_CH = "Dm:4 | Eb:4 | Cm:2 Gm:1 A:1 | Dm:4"
KB_D_CH = "Dm:4 | Ab:4 | Bb:2 Gm:2 | A:2 Dm:2"
OST = (50, 50, 50, 51, 50, 50, 56, 55)


def ost(m, b0, bars, vel=0.5, seq=OST, body='cello', pan=-0.2):
    for k in range(bars * 16):
        mm = seq[k % len(seq)]
        acc = 1.35 if (k % 8) in (0, 3, 6) else 1.0
        m.add(spicc(hz(mm), m.sec(0.25), hv(vel * acc), voices=3, body=body), b0 + k * 0.25, pan=pan, rev=0.1, send='hall')


def render():
    m = Mix(BPM, 192, sends=('hall', 'cathedral'))
    intro = chseq("Dm:8 | Eb:4 | A:4", 0)
    A = chseq(HOLY_DARK_CH, 16)
    B = chseq(KA_D_CH + ' | ' + KB_D_CH, 48)
    C = chseq(HOLY_CH, 80)
    A2 = chseq(HOLY_DARK_CH, 112)
    D = chseq("Dm:4 | Eb:4 | Dm:4 | Ab:4 | Dm:4 | Eb:4 | Bb:4 | A:4", 144)
    T = chseq("Dm:8 | Eb:4 | A:4", 176)
    allc = intro + A + B + C + A2 + D + T
    # ---- organ pedal throughout, organ chords in B / A2
    bassline(m, allc, lambda f, d, v: organ(f, d, v, reg='organ_soft'), octave=1, vel=0.6, rev=0.35, send='cathedral', overlap=0.02)
    pad(m, B + A2, lambda f, d, v: organ(f, d, v, reg='organ_full'), 55, 70, nv=4, vel=0.45, rev=0.4, send='cathedral', overlap=0.02)
    bassline(m, allc, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.02, release=0.2), octave=1, vel=0.5, rev=0.12,
             send='hall', pattern=[(0, 1.2, 0), (1.5, 1.2, 0), (3, 0.8, 0)])
    # ---- intro: cluster D-Eb-Ab (organ + choir), brass rips, timpani roll
    for nm in ('D3', 'Eb3', 'Ab3', 'D4'):
        m.add(organ(hz(midi(nm)), m.sec(7.5), 0.5, reg='organ_full'), 0, rev=0.4, send='cathedral')
        m.add(choir(hz(midi(nm)), m.sec(3), 0.5, 'm', 'a', voices=6, attack=0.08, release=0.8), 0, rev=0.5, send='cathedral')
    for b in (8, 10, 12):
        for mm in (38, 50):
            m.add(brass(hz(mm), m.sec(1.2), 0.8, kind='trombone' if mm > 40 else 'tuba', attack=0.012, release=0.3, sfz=0.8), b, rev=0.3, send='hall')
    m.add(timp_roll(hz(38), m.sec(8), 0.15, 0.85), 8, rev=0.3, send='hall', gain=0.8)
    m.add(crash(0.5), 16, pan=0.3, rev=0.4, send='hall')
    # ---- ostinato
    ost(m, 8, 2, 0.42)
    ost(m, 16, 32, 0.45)
    ost(m, 144, 8, 0.55)
    ost(m, 176, 4, 0.45)
    # ---- A: the corrupted sword theme, low brass + horns an octave up
    line(m, mel(HOLY_DARK, 16), horn_line, vel=0.9, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    line(m, mel(HOLY_DARK, 16, oct_=-1), horn_line, vel=0.75, pan=0.05, rev=0.25, send='hall', kind='tuba')
    line(m, mel(HOLY_DARK, 16, oct_=1), horn_line, vel=0.75, pan=0.2, rev=0.3, send='hall')
    # ---- B: Karden's chorale in D - organ reed + low choir; brass riff on the 3+3+2 points
    each(m, mel(KA_D + ' | ' + KB_D, 48), lambda f, d, v: organ(f, d, v, reg='organ_reed'), vel=0.6, rev=0.4, send='cathedral', legato_=0.97)
    line(m, mel(KA_D + ' | ' + KB_D, 48, oct_=-1), choir_line, vel=0.85, rev=0.5, send='cathedral', sex='m', vowel='o', voices=8)
    for bar in range(12, 20):
        b = bar * 4
        for off, mm in ((0, 38), (1.5, 38), (3, 39)):
            for o, kind in ((12, 'trombone'), (0, 'tuba')):
                m.add(brass(hz(mm + o), m.sec(0.9), hv(0.7), kind=kind, voices=3, attack=0.012, release=0.2, sfz=0.6), b + off, pan=0.1, rev=0.25, send='hall')
    # ---- C: the hero he was - the original theme, violins + women, over the drums
    line(m, mel(HOLY, 80, oct_=1), section_line, vel=0.8, pan=-0.15, rev=0.4, send='hall', body='violin', legato_=1.03)
    line(m, mel(HOLY, 80), choir_line, vel=0.85, pan=0.15, rev=0.5, send='cathedral', sex='f', vowel='a', voices=8)
    line(m, mel(HOLY, 80, oct_=-1), cello, vel=0.7, pan=0.2, rev=0.35, send='hall')
    pad(m, C, lambda f, d, v: brass(f, d, v, kind='horn', attack=0.15, release=0.5), 50, 62, nv=3, vel=0.4, rev=0.35, send='hall')
    pad(m, C, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.25, release=0.5, body='viola'), 55, 67, nv=3, vel=0.3, rev=0.35, send='hall')
    # ---- A2: corrupted theme with the whole choir
    line(m, mel(HOLY_DARK, 112, oct_=1), choir_line, vel=0.88, pan=0.1, rev=0.5, send='cathedral', sex='f', vowel='a', voices=8)
    line(m, mel(HOLY_DARK, 112), choir_line, vel=0.85, pan=-0.1, rev=0.5, send='cathedral', sex='m', vowel='a', voices=8)
    line(m, mel(HOLY_DARK, 112), horn_line, vel=0.85, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    line(m, mel(HOLY_DARK, 112, oct_=-1), horn_line, vel=0.7, pan=0.05, rev=0.25, send='hall', kind='tuba')
    arp(m, A2, lambda f, d, v: spicc(f, d, v, voices=3, body='violin'), [4, 5, 6, 5, 4, 3, 4, 5], 0.25, octave=4, vel=0.32, pan=0.3,
        rev=0.15, send='hall')
    m.add(crash(0.55), 112, pan=0.3, rev=0.4, send='hall')
    # ---- D: battle - the true head (horns) against the corrupted head (trombones/tuba), syncopated stabs
    line(m, mel("D4:2 G4:2 | A4 B4 C5:2 | D5:1.5 C5:0.5 B4 G4 | A4:4 | D4:2 G4:2 | A4 B4 C5:2 | D5:2 Eb5:2 | D5:4", 144),
         horn_line, vel=0.9, pan=0.25, rev=0.3, send='hall')
    line(m, mel("r:4 | D3:2 G3:2 | Ab3 Bb3 C4:2 | D4:4 | r:4 | D3:2 G3:2 | Ab3:2 G3:2 | A3:4", 144), horn_line, vel=0.85, pan=-0.2,
         rev=0.25, send='hall', kind='trombone')
    for b, vs, d, sym in voicings(D, 50, 62, 3):
        for off in (0, 0.75, 1.5, 2.5, 3):
            for k, mm in enumerate(vs):
                m.add(brass(hz(mm), m.sec(0.4), hv(0.5), kind='trombone', voices=2, attack=0.01, release=0.18, sfz=0.6), b + off,
                      pan=(k - 1) * 0.3, rev=0.25, send='hall')
    pad(m, D, lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.2, release=0.5), 50, 62, nv=3, vel=0.42, rev=0.45, send='cathedral')
    m.add(cym_swell(m.sec(8), 0.5), 184, rev=0.4, send='hall')
    # ---- drums: war drums 3+3+2 (+16th pickups), rims on 8ths, timpani D / A
    for bar in range(48):
        b = bar * 4
        if bar < 2:
            continue
        pat = [(0, 0.95), (1.5, 0.75), (3, 0.8), (3.5, 0.55)] if bar < 4 or bar >= 44 else \
              [(0, 0.95), (0.75, 0.45), (1.5, 0.8), (2.25, 0.45), (3, 0.85), (3.5, 0.6), (3.75, 0.5)]
        for off, v in pat:
            m.add(war_drum(50 if off in (0, 1.5, 3) else 58, hv(v)), b + off, pan=-0.05, rev=0.2, send='hall')
        if 4 <= bar < 44:
            for k in range(8):
                m.add(frame_drum(230, hv(0.3 if k % 2 else 0.4), rim=True), b + k * 0.5, pan=0.25, rev=0.12, send='hall')
        m.add(timp(hz(38), hv(0.65)), b, rev=0.3, send='hall')
        m.add(timp(hz(45), hv(0.5)), b + 3, rev=0.3, send='hall')
        if bar % 8 == 4:
            m.add(boom(0.5, 75, 30, 2.0), b, rev=0.3, send='hall')
    for b in (44, 108, 140, 172):
        m.add(timp_roll(hz(45), m.sec(4), 0.2, 0.75), b, rev=0.3, send='hall', gain=0.7)
    return m.render()
