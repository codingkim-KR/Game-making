# 검은 성전 — chase: "귀환길의 추격". F minor, 150 bpm 4/4, 48 bars (loop ~77 s), stone canals + hall.
# Hunted through the capital's canals. A 16th-note cello/viola ostinato that never stops, low drums running in 8ths
# (war drums on a gallop, toms), staccato violin chords on the off-beats. The guards' horn call is the royal fanfare
# turned minor (C C F Ab Ab C); the hunters themselves are the grail line in trombones and tuba. A: the chase theme in
# horns. B: the grail line under high string tremolo. C: half-time - a narrow escape, violins alone on the theme,
# muffled drums. A': tutti. D: guard calls answering each other left and right while the ostinato climbs a semitone.
from motifs import *
from orch_ext import snare_roll, crash

MELODY_GAIN = 1.5
TITLE = '귀환길의 추격'
BPM = 150
EQ = [(50, -1.5, 0.7), (3000, 1.5, 0.8)]

CH_M = "C5:1.5 Ab4:0.5 F4:1 G4:1 | Ab4:1.5 Bb4:0.5 C5:2 | Db5:1.5 C5:0.5 Bb4:1 Ab4:1 | G4:3 C4:1 | " \
       "F4:1.5 G4:0.5 Ab4:1 F4:1 | Bb4:1.5 C5:0.5 Db5:2 | C5:1 Bb4:1 Ab4:1 G4:1 | F4:4"
CH_CH = "Fm:4 | Db:2 C:2 | Bbm:4 | C:4 | Fm:4 | Bbm:2 Db:2 | C7:4 | Fm:4"
CALL = "C4:0.75 C4:0.25 F4:1 Ab4:0.75 Ab4:0.25 C5:2"


def tom(f, vel):
    return membrane(f, vel, decay=0.22, slap=0.35, glide=0.22, length=1.0, dark=1.5) * 0.8


def ostinato(m, chs, vel=0.5, body='cello', octave=3, pan=-0.2):
    arp(m, chs, lambda f, d, v: spicc(f, d, v, voices=3, body=body), [1, 1, 3, 1, 2, 1, 3, 2], 0.25, octave=octave, vel=vel, pan=pan,
        rev=0.1, send='stone', accent=1.35, human=0.003)


def stabs(m, chs, vel=0.4):
    for b, vs, d, sym in voicings(chs, 60, 74, 3):
        for k in range(int(d)):
            for j, mm in enumerate(vs):
                m.add(spicc(hz(mm), m.sec(0.2), hv(vel), voices=3, body='violin'), b + k + 0.5, pan=0.3 + 0.05 * j, rev=0.15, send='hall')


def render():
    m = Mix(BPM, 192, sends=('stone', 'hall'))
    intro = chseq("Fm:8 | Db:4 | C:4", 0)
    A = chseq(CH_CH, 16)
    B = tchseq(GRAIL_CH, 48, -3)          # the grail cycle a minor third lower: F-Fm-C#-C#m-A-Am-F
    C = chseq(CH_CH, 80)
    A2 = chseq(CH_CH, 112)
    D = chseq("Fm:4 | Fm:4 | Gbm:4 | Gbm:4 | Fm:4 | Db:4 | Bbm:4 | C:4", 144)
    T = chseq("Fm:8 | Db:4 | C:4", 176)
    allc = intro + A + B + C + A2 + D + T
    # ---- ostinato everywhere (quieter in C)
    for seg, v in ((intro, 0.5), (A, 0.5), (B, 0.52), (A2, 0.55), (D, 0.55), (T, 0.5)):
        ostinato(m, seg, v)
    ostinato(m, C, 0.36, body='viola', octave=3, pan=-0.3)
    bassline(m, allc, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.02, release=0.2), octave=1, vel=0.55, rev=0.1,
             send='stone', pattern=[(0, 0.75, 0), (0.75, 0.75, 0), (2, 0.75, 0), (2.75, 0.75, 0)])
    # ---- guard calls (intro, D)
    line(m, mel(CALL, 8), horn_line, vel=0.8, pan=0.4, rev=0.5, send='hall')
    for i, b0 in enumerate((146, 154, 162, 170)):
        line(m, mel(CALL, b0, transpose=(1 if 152 <= b0 < 160 else 0)), horn_line, vel=0.8, pan=(-0.5 if i % 2 else 0.5), rev=0.5, send='hall')
    # ---- A: chase theme in horns, staccato violins
    line(m, mel(CH_M, 16, oct_=-1), horn_line, vel=0.9, pan=0.15, rev=0.3, send='hall')
    line(m, mel(CH_M, 16, oct_=-2), horn_line, vel=0.55, pan=0.2, rev=0.3, send='hall', kind='trombone')
    stabs(m, A, 0.38)
    # ---- B: the hunters - grail line in low brass, high tremolo strings
    gl = mel(GRAIL, 48, transpose=-3, oct_=-1)
    line(m, gl, horn_line, vel=0.9, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    line(m, [(b, mm - 12, d) for b, mm, d in gl], horn_line, vel=0.75, pan=0.05, rev=0.25, send='hall', kind='tuba')
    for b, vs, d, sym in voicings(B, 72, 84, 3):
        for mm in vs:
            x = bowed(hz(mm), m.sec(d), 0.22, voices=3, attack=0.05, release=0.3, body='violin', vib=0.0)
            n = x.shape[1]
            x = x * (0.6 + 0.4 * np.abs(np.sin(np.pi * np.arange(n) / SR * 12)))      # tremolo
            m.add(x, b, pan=0.35, rev=0.2, send='hall')
    # ---- C: half-time escape - violins alone on the theme, muffled drums, a ticking pizz
    line(m, mel(CH_M, 80, oct_=0), section_line, vel=0.72, pan=-0.15, rev=0.35, send='hall', body='violin', legato_=0.95)
    bassline(m, C, lambda f, d, v: pizz(f, d, v, body='cello'), octave=2, vel=0.55, rev=0.15, send='stone',
             pattern=[(0, 1, 0), (1, 1, 7), (2, 1, 12), (3, 1, 7)])
    # ---- A2: tutti
    line(m, mel(CH_M, 112), section_line, vel=0.75, pan=-0.15, rev=0.3, send='hall', body='violin')
    line(m, mel(CH_M, 112, oct_=-1), horn_line, vel=0.9, pan=0.15, rev=0.3, send='hall')
    line(m, mel(CH_M, 112, oct_=-2), horn_line, vel=0.65, pan=0.2, rev=0.3, send='hall', kind='trombone')
    stabs(m, A2, 0.42)
    m.add(crash(0.45), 112, pan=0.3, rev=0.35, send='hall')
    # ---- D: brass stabs under the calls
    for b, vs, d, sym in voicings(D, 46, 58, 3):
        for off in (0, 1.5, 3):
            for k, mm in enumerate(vs):
                m.add(brass(hz(mm), m.sec(0.5), hv(0.5), kind='trombone', voices=2, attack=0.01, release=0.18, sfz=0.6), b + off,
                      pan=(k - 1) * 0.3, rev=0.25, send='hall')
    m.add(cym_swell(m.sec(8), 0.45), 184, rev=0.4, send='hall')
    # ---- drums
    for bar in range(48):
        b = bar * 4
        half = 20 <= bar < 28
        if half:
            m.add(lp(war_drum(50, hv(0.7)), 500), b, rev=0.3, send='stone')
            m.add(lp(war_drum(56, hv(0.5)), 500), b + 2.5, rev=0.3, send='stone')
            continue
        for off, v in ((0, 0.9), (0.75, 0.5), (2, 0.8), (2.75, 0.5)):
            m.add(war_drum(50 if off in (0, 2) else 60, hv(v)), b + off, pan=-0.05, rev=0.18, send='stone')
        if bar >= 2:
            for k, (off, f) in enumerate(((0.5, 140), (1, 112), (1.5, 140), (2.5, 112), (3, 140), (3.5, 165))):
                m.add(tom(f, hv(0.42 + (0.1 if bar >= 44 else 0))), b + off, pan=0.2 - 0.12 * (k % 3), rev=0.15, send='stone')
        if bar % 2 == 0 and bar >= 4:
            m.add(timp(hz(41), hv(0.6)), b, rev=0.25, send='hall')
    for b in (44, 108, 140):
        m.add(snare_roll(m.sec(4), 0.15, 0.65), b, pan=-0.2, rev=0.2, send='stone')
    m.add(timp_roll(hz(41), m.sec(4), 0.2, 0.8), 188, rev=0.3, send='hall', gain=0.7)
    return m.render()
