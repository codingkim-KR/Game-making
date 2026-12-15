# 검은 성전 — return_triumph: "귀환". Eb major, 116 bpm 4/4 parade march, 40 bars (loop ~83 s), hall + cathedral.
# The victory parade before the betrayal. The Dawn City theme re-cut as a quick march (each 3/4 bar of the original
# becomes half a 4/4 bar with a dotted lilt). Intro: the city's bells ring changes, a snare roll and the royal fanfare.
# A: trumpets + glockenspiel on the theme over a tuba/horn oom-pah band, snare, bass drum. A2: violins in thirds,
# choir "ah", harp glissandi and celesta - sweeter. Trio in Ab: strings legato, horns' countermelody, rim snare.
# A3: tutti with bells and cymbals. Coda: the fanfare again and an amen that is a little too sweet - Ab, then Ab minor
# (the first step of the grail's cycle) - before the bells begin again.
from motifs import *
from orch_ext import snare, snare_roll, bass_drum, crash, glock, celesta

MELODY_GAIN = 1.35
TITLE = '귀환'
BPM = 116
EQ = [(4500, 1.5, 0.7)]

DM = "G4:1.5 A4:0.5 B4:1.5 D5:0.5 | C5:0.5 B4:0.5 A4:1 B4:1.5 G4:0.5 | E4:1.5 F#4:0.5 G4:0.5 A4:0.5 B4:1 | A4:2 A4:1.5 D4:0.5 | " \
     "G4:1.5 A4:0.5 B4:1.5 D5:0.5 | E5:0.5 D5:0.5 C5:1 B4:1.5 G4:0.5 | C5:0.5 B4:0.5 A4:1 G4:0.5 F#4:0.5 E4:1 | D4:0.5 E4:0.5 F#4:1 G4:2"
DM_CH = "G:2 G:2 | Am:2 G:2 | Em:2 C:2 | D:2 D:2 | G:2 G:2 | C:2 G:2 | Am:2 Em:2 | D:2 G:2"
THIRDS = "E4:1.5 F#4:0.5 G4:1.5 B4:0.5 | A4:0.5 G4:0.5 F#4:1 G4:1.5 E4:0.5 | C4:1.5 D4:0.5 E4:0.5 F#4:0.5 G4:1 | F#4:2 F#4:1.5 D4:0.5 | " \
         "E4:1.5 F#4:0.5 G4:1.5 B4:0.5 | C5:0.5 B4:0.5 A4:1 G4:1.5 E4:0.5 | A4:0.5 G4:0.5 F#4:1 E4:0.5 D4:0.5 C4:1 | B3:0.5 C4:0.5 D4:1 B3:2"
COUNTER = "r:4 | E4:2 D4:2 | G4:2 E4:2 | F#4:4 | r:4 | G4:2 D4:2 | E4:2 B3:2 | A3:2 B3:2"
K = -4      # G -> Eb
PEAL = ['Eb5', 'D5', 'C5', 'Bb4', 'Ab4', 'G4', 'F4', 'Eb4']


def oompah(m, chs, vel=0.5, horn_vel=0.32):
    for b, vs, d, sym in voicings(chs, 55, 67, 3):
        root = bass_of(sym, 2)
        for off, iv in ((0, 0), (2, 7)):
            if off < d:
                m.add(brass(hz(root + iv), m.sec(0.8), hv(vel), kind='tuba', voices=2, attack=0.02, release=0.2), b + off, rev=0.25)
        for off in (1, 3):
            if off < d:
                for k, mm in enumerate(vs):
                    m.add(brass(hz(mm), m.sec(0.45), hv(horn_vel), kind='horn', voices=2, attack=0.015, release=0.15), b + off,
                          pan=(k - 1) * 0.3, rev=0.3)


def march_snare(m, bar0, bars, lvl=1.0, rim=False):
    P = [(0, .6), (0.5, .3), (0.75, .3), (1, .45), (1.5, .3), (2, .55), (2.5, .3), (2.75, .3), (3, .45), (3.5, .35), (3.75, .3)]
    for i in range(bars):
        b = (bar0 + i) * 4
        for off, v in P:
            m.add(snare(hv(v * lvl), wires=0.3 if rim else 1.0, f=230 if rim else 200), b + off, pan=-0.15, rev=0.2, human=0.004)


def render():
    m = Mix(BPM, 160, sends=('hall', 'cathedral'))
    A = tchseq(DM_CH, 16, K)
    A2 = tchseq(DM_CH, 48, K)
    T = tchseq(DM_CH, 80, K + 5)
    A3 = tchseq(DM_CH, 112, K)
    coda = chseq("Eb:4 | Bb:4 | Ab:4 | Abm:2 Eb:2", 144)
    intro = chseq("Eb:8 | Bb:4 | Eb:4", 0)
    # ---- bells: peal (changes on a descending Eb scale) in the intro and coda, the big bell at the top
    for b0 in (0, 144):
        for k in range(24):
            nm = PEAL[(k + (k // 8) * 3) % 8]
            m.add(tubular(hz(midi(nm)), hv(0.38), 4.0), b0 + k * 0.5, pan=-0.4 + 0.12 * (k % 4), rev=0.55, send='cathedral', human=0.01)
    m.add(church_bell(hz(midi('Eb3')), 0.6, 7.0), 0, pan=0.25, rev=0.7, send='cathedral')
    m.add(church_bell(hz(midi('Bb2')), 0.45, 7.0), 112, pan=-0.25, rev=0.7, send='cathedral')
    # ---- royal fanfare (trumpets, horns an octave below)
    for b0 in (4, 12, 148):
        line(m, mel(FANFARE, b0, transpose=1), horn_line, vel=0.85, pan=0.25, rev=0.4, kind='trumpet')
        line(m, mel(FANFARE, b0, transpose=1, oct_=-1), horn_line, vel=0.6, pan=0.3, rev=0.4)
    pad(m, intro, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.4, release=0.6, body='viola'), 55, 70, nv=3, vel=0.3, rev=0.4)
    bassline(m, intro + coda, lambda f, d, v: brass(f, d, v, kind='tuba', voices=2, attack=0.1, release=0.4), octave=1, vel=0.5, rev=0.3)
    # ---- A: trumpets + glockenspiel, band
    line(m, mel(DM, 16, transpose=K), horn_line, vel=0.85, pan=0.15, rev=0.3, kind='trumpet')
    line(m, mel(DM, 16, transpose=K, oct_=-1), horn_line, vel=0.55, pan=0.25, rev=0.3)
    each(m, mel(DM, 16, transpose=K, oct_=1), lambda f, d, v: glock(f, d, v), vel=0.45, pan=-0.3, rev=0.3)
    oompah(m, A, 0.5, 0.3)
    # ---- A2: violins in thirds, choir "ah", harp glissandi, celesta - sweeter
    line(m, mel(DM, 48, transpose=K, oct_=1), section_line, vel=0.72, pan=-0.15, rev=0.4, body='violin', legato_=1.02)
    line(m, mel(THIRDS, 48, transpose=K, oct_=1), section_line, vel=0.55, pan=0.15, rev=0.4, body='violin', legato_=1.02)
    pad(m, A2, lambda f, d, v: choir(f, d, v, 'f', 'a', voices=6, attack=0.3, release=0.6), 63, 75, nv=3, vel=0.36, rev=0.5)
    each(m, mel(DM, 48, transpose=K, oct_=1), lambda f, d, v: celesta(f, d, v), vel=0.38, pan=0.35, rev=0.35)
    for b0 in (48, 56, 64, 72):
        for k in range(10):
            mm = midi('Eb4') + [0, 2, 4, 5, 7, 9, 11, 12, 14, 16][k]
            m.add(harp(hz(mm), m.sec(1), hv(0.28)), b0 + 3 + k * 0.1, pan=0.45, rev=0.45, human=0.002)
    oompah(m, A2, 0.42, 0.22)
    # ---- trio in Ab: strings legato, horns countermelody, rim snare, soft tuba
    line(m, mel(DM, 80, transpose=K + 5), section_line, vel=0.72, pan=-0.1, rev=0.45, body='violin', legato_=1.05, attack=0.25)
    line(m, mel(COUNTER, 80, transpose=K + 5), horn_line, vel=0.62, pan=0.25, rev=0.4)
    pad(m, T, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.35, release=0.6, body='viola'), 56, 68, nv=3, vel=0.28, rev=0.4)
    bassline(m, T, lambda f, d, v: pizz(f, d, v, body='bass'), octave=1, vel=0.65, rev=0.25, pattern=[(0, 1, 0), (1, 1, 7)])
    each(m, mel(DM, 80, transpose=K + 5, oct_=1)[::2], lambda f, d, v: celesta(f, d, v), vel=0.3, pan=0.35, rev=0.4)
    # ---- A3: tutti
    line(m, mel(DM, 112, transpose=K), horn_line, vel=0.9, pan=0.15, rev=0.35, kind='trumpet')
    line(m, mel(DM, 112, transpose=K, oct_=-1), horn_line, vel=0.75, pan=0.25, rev=0.35)
    line(m, mel(DM, 112, transpose=K, oct_=1), section_line, vel=0.62, pan=-0.2, rev=0.4, body='violin')
    line(m, mel(THIRDS, 112, transpose=K, oct_=1), section_line, vel=0.45, pan=-0.3, rev=0.4, body='violin')
    pad(m, A3, lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.25, release=0.5), 51, 63, nv=3, vel=0.42, rev=0.5)
    each(m, mel(DM, 112, transpose=K, oct_=1), lambda f, d, v: glock(f, d, v), vel=0.4, pan=-0.35, rev=0.3)
    oompah(m, A3, 0.55, 0.32)
    for b in (112, 120, 128, 136):
        m.add(crash(hv(0.4)), b, pan=0.35, rev=0.4)
    # ---- coda: amen with the minor iv, strings + choir
    pad(m, coda, lambda f, d, v: choir(f, d, v, 'f', 'a', voices=6, attack=0.4, release=0.8), 60, 72, nv=3, vel=0.4, rev=0.55)
    pad(m, coda, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.3, release=0.7, body='viola'), 51, 66, nv=4, vel=0.32, rev=0.45)
    m.add(glass_harm(hz(midi('Cb5')), m.sec(2.5), 0.2, attack=0.4, release=1.2), 156, pan=0.4, rev=0.6)
    # ---- warmth under the band: cellos + basses on the roots (half notes)
    bassline(m, A + A2 + A3, lambda f, d, v: bowed(f, d, v, voices=3, body='cello', attack=0.05, release=0.35), octave=2, vel=0.5,
             rev=0.3, pattern=[(0, 2, 0)])
    pad(m, A + A3, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.2, release=0.5, body='viola'), 50, 62, nv=3, vel=0.26, rev=0.35)
    # ---- percussion
    m.add(snare_roll(m.sec(4), 0.15, 0.6), 0, pan=-0.15, rev=0.25)
    m.add(snare_roll(m.sec(4), 0.15, 0.55), 8, pan=-0.15, rev=0.25)
    march_snare(m, 4, 16, 0.85)
    march_snare(m, 20, 8, 0.6, rim=True)
    march_snare(m, 28, 8, 0.95)
    march_snare(m, 36, 2, 0.7)
    m.add(snare_roll(m.sec(2), 0.2, 0.6), 158, pan=-0.15, rev=0.25)
    for bar in range(4, 38):
        b = bar * 4
        trio = 20 <= bar < 28
        m.add(bass_drum(hv(0.4 if trio else 0.55), f=56), b, rev=0.25)
        if not trio:
            m.add(bass_drum(hv(0.4), f=56), b + 2, rev=0.25)
        if bar % 2 == 0 and not trio:
            m.add(crash(hv(0.22), 1.6, f=520), b, pan=0.35, rev=0.3)
    m.add(timp_roll(hz(39), m.sec(4), 0.15, 0.7), 108, rev=0.35, gain=0.75)
    m.add(timp(hz(39), 0.6), 112, rev=0.35)
    return m.render()
