# 검은 성전 — smuggler_road: "경면회랑의 밀매길". F# minor with the hijaz colour on the dominant (C# D E# F#),
# 96 bpm 4/4 felt 3+3+2, 36 bars (loop 90 s), stone corridor + glass (the mirror world leaks in).
# Intro: a low reed drone and the oud's riff alone, then the darbuka. A: a duduk-like reed sings the market tune over
# oud, pizzicato bass and darbuka/bendir. B: strings take a climbing answer (hijaz on C#), kanun runs and riq bustle.
# C: the market thins - over the drone a tin whistle plays Neb's tune, glass sparkles from the mirror border.
# A': reed + oud in octaves with violins, full percussion, cadence on F# minor back into the intro.
from motifs import *
from orch_ext import oud, kanun, dum, tek, ka, zill, reed_line, reed_drone

MELODY_GAIN = 1.3
TITLE = '경면회랑의 밀매길'
BPM = 96
EQ = [(110, 1.5, 0.9), (3200, 1.5, 0.8)]

SM_A = "F#4:0.5 G#4:0.5 A4:1 G#4:0.5 F#4:0.5 E#4:1 | F#4:3 C#4:1 | D4:0.5 E#4:0.5 F#4:1 G#4:0.5 A4:0.5 B4:1 | C#5:3 r:1 | " \
       "D5:0.5 C#5:0.5 B4:1 C#5:0.5 B4:0.5 A4:1 | B4:0.5 A4:0.5 G#4:1 A4:0.5 G#4:0.5 F#4:1 | G#4:1 E#4:1 D4:1 E#4:1 | F#4:4"
SM_CH = "F#m:4 | F#m:2 C#:2 | Bm:4 | C#:4 | D:4 | Bm:2 C#:2 | C#7:4 | F#m:4"
SM_B = "A4:1 B4:0.5 C#5:0.5 D5:2 | C#5:1 B4:0.5 A4:0.5 G#4:1 E#4:1 | F#4:1 G#4:0.5 A4:0.5 B4:2 | C#5:4 | " \
       "D5:1 E5:0.5 F#5:0.5 E5:1 D5:1 | E5:1 D5:0.5 C#5:0.5 B4:2 | C#5:1 D5:1 C#5:1 B4:1 | C#5:4"
SM_B_CH = "D:4 | C#:4 | Bm:4 | C#:4 | D:4 | E:4 | C#:4 | C#7:4"
HIJAZ_RUN = [85, 83, 81, 80, 78, 77, 74, 73]       # C#6 B5 A5 G#5 F#5 E#5 D5 C#5


def riff(m, chs, vel=0.5, pan=-0.3):
    """oud: continuous 8ths, accents on the 3+3+2 points"""
    pat = [1, 3, 4, 1, 3, 4, 2, 3]
    for b, sym, d in chs:
        ct = chord_tones(sym, 3)
        k = 0
        while k * 0.5 < d - 1e-6:
            acc = (k % 8) in (0, 3, 6)
            mm = ct[pat[k % 8]]
            m.add(oud(hz(mm), m.sec(0.5), hv(vel * (1.0 if acc else 0.62))), b + k * 0.5, pan=pan + orch.R.uniform(-0.05, 0.05),
                  rev=0.18, send='stone', human=0.008)
            k += 1


def darbuka(m, bar0, bars, lvl=1.0, sparse=False):
    A = [(0, 'D', .9), (0.5, 'k', .35), (0.75, 'T', .5), (1.5, 'D', .8), (2, 'k', .35), (2.25, 'T', .45), (2.5, 'k', .3),
         (3, 'T', .7), (3.5, 'T', .55), (3.75, 'k', .3)]
    F = [(0, 'D', .9), (0.5, 'T', .45), (0.75, 'k', .3), (1, 'T', .5), (1.5, 'D', .8), (2, 'T', .5), (2.25, 'k', .35),
         (2.5, 'T', .5), (2.75, 'k', .35), (3, 'T', .6), (3.25, 'k', .4), (3.5, 'T', .6), (3.75, 'T', .65)]
    S = [(0, 'D', .8), (1.5, 'D', .6), (3, 'T', .5)]
    for i in range(bars):
        b = (bar0 + i) * 4
        pat = S if sparse else (F if i % 4 == 3 else A)
        for off, s, v in pat:
            v = hv(v * lvl, 0.12)
            x = dum(v) if s == 'D' else tek(v) if s == 'T' else ka(v)
            m.add(x, b + off, pan=0.18 if s != 'D' else 0.08, rev=0.15, send='stone', human=0.006)


def render():
    m = Mix(BPM, 144, sends=('stone', 'glass'))
    intro = chseq("F#m:8 | C#:4 | C#7:4", 0)
    A = chseq(SM_CH, 16)
    B = chseq(SM_B_CH, 48)
    C = tchseq(NEB_CH, 80, -3)
    A2 = chseq(SM_CH, 112)
    # low reed drone F#2 + C#3 under everything (one loop-long note: release wraps onto the attack)
    m.add(reed_drone(hz(42), m.sec(144), 0.55, attack=2.0, release=2.0), 0, pan=-0.1, rev=0.3, send='stone', human=0)
    m.add(reed_drone(hz(49), m.sec(144), 0.32, attack=2.0, release=2.0), 0, pan=0.15, rev=0.3, send='stone', human=0)
    # oud riff (lighter under the melodies, absent in the breakdown except plucked chords)
    riff(m, intro, 0.75)
    riff(m, A, 0.42)
    riff(m, B, 0.45)
    riff(m, A2, 0.42)
    for b, sym, d in C:
        for j, mm in enumerate(chord_tones(sym, 3)[1:4]):
            m.add(oud(hz(mm), m.sec(1.5), hv(0.32)), b + j * 0.12, pan=-0.3, rev=0.3, send='stone')
    # pizzicato bass on the 3+3+2 points
    bassline(m, intro[2:] + A + B + A2, lambda f, d, v: pizz(f, d, v, body='bass'), octave=1, vel=0.75, rev=0.15, send='stone',
             pattern=[(0, 1.5, 0), (1.5, 1.5, 0), (3, 1, 7)])
    bassline(m, C, lambda f, d, v: pizz(f, d, v, body='bass'), octave=1, vel=0.55, rev=0.2, send='stone', pattern=[(0, 2, 0)])
    # intro: the reed calls over the drone
    line(m, mel("r:4 | C#5:3 D5:0.5 C#5:0.5 | B4:0.5 A4:0.5 G#4:1 A4:0.5 G#4:0.5 F#4:0.5 E#4:0.5 | F#4:4", 0), reed_line, vel=0.7,
         pan=0.15, rev=0.4, send='stone')
    # A: the market tune on the reed
    line(m, mel(SM_A, 16), reed_line, vel=0.8, pan=0.12, rev=0.3, send='stone')
    pad(m, A, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.5, release=0.6, body='viola', bright=0.7), 54, 66, nv=3, vel=0.22, rev=0.35, send='stone')
    # B: strings climb, the reed answers with long tones, kanun runs at phrase ends, riq bustle
    line(m, mel(SM_B, 48), section_line, vel=0.72, pan=-0.12, rev=0.35, send='stone', body='violin', legato_=1.03)
    line(m, mel("r:2 F#4:2 | r:2 E#4:2 | r:2 D4:2 | E#4:4 | r:2 A4:2 | r:2 G#4:2 | r:2 E#4:2 | E#4:4", 48), reed_line, vel=0.55,
         pan=0.25, rev=0.35, send='stone', low=True)
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.3, release=0.5, body='cello'), 47, 60, nv=3, vel=0.28, rev=0.3, send='stone')
    for b0 in (60, 76):
        for j, mm in enumerate(HIJAZ_RUN):
            m.add(kanun(hz(mm), m.sec(0.3), hv(0.5)), b0 + 2 + j * 0.25, pan=0.4, rev=0.3, send='stone', human=0.003)
    for bar in range(12, 20):
        for k in range(8):
            m.add(tamb(hv(0.22 if k % 2 else 0.3)), bar * 4 + k * 0.5 + 0.25, pan=-0.35, rev=0.15, send='stone')
        if bar % 2 == 0:
            m.add(zill(hv(0.35)), bar * 4, pan=0.45, rev=0.3, send='glass')
    # C: breakdown - Neb's tune on a tin whistle (an octave up), glass sparkles from the mirror border
    line(m, mel(NEB, 80, transpose=-3, oct_=1), lambda ln: flute_line(ln, breath=0.12, vib=0.004), vel=0.62, pan=0.2, rev=0.4, send='glass')
    pad(m, C, lambda f, d, v: bowed(f, d, v, voices=3, attack=1.0, release=1.2, body='viola', kind='soft', bright=0.6), 57, 69, nv=3,
        vel=0.2, rev=0.45, send='glass')
    wt = ['F#5', 'G#5', 'A#5', 'C6', 'D6', 'E6']
    for k in range(16):
        nm = wt[(k * 5) % 6]
        m.add(glassbell(hz(midi(nm)), hv(0.16), 1.6, dec=0.9), 80 + k * 2 + 1.25, pan=(-0.6 if k % 2 else 0.6), rev=0.6, send='glass')
    m.add(glass_harm(hz(midi('C4')), m.sec(14), 0.18, attack=3.0, release=3.0), 82, pan=0.3, rev=0.6, send='glass')
    # A': reed + oud (octave) + violins
    line(m, mel(SM_A, 112), reed_line, vel=0.85, pan=0.1, rev=0.3, send='stone')
    each(m, mel(SM_A, 112, oct_=-1), lambda f, d, v: oud(f, min(d, 0.6), v), vel=0.5, pan=-0.2, rev=0.25, send='stone')
    line(m, mel(SM_A, 112, oct_=1), section_line, vel=0.42, pan=-0.25, rev=0.35, send='stone', body='violin')
    pad(m, A2, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.4, release=0.6, body='viola'), 54, 68, nv=3, vel=0.28, rev=0.35, send='stone')
    for bar in range(28, 36):
        for k in range(8):
            m.add(tamb(hv(0.2 if k % 2 else 0.28)), bar * 4 + k * 0.5 + 0.25, pan=-0.35, rev=0.15, send='stone')
    # percussion: darbuka + bendir
    darbuka(m, 0, 4, 0.85)
    darbuka(m, 4, 16, 1.0)
    darbuka(m, 20, 6, 0.7, sparse=True)
    darbuka(m, 26, 2, 0.9)
    darbuka(m, 28, 8, 1.05)
    for bar in list(range(0, 20)) + list(range(28, 36)):
        m.add(frame_drum(88, hv(0.42)), bar * 4, pan=-0.05, rev=0.2, send='stone')
        m.add(frame_drum(88, hv(0.3)), bar * 4 + 2, pan=-0.05, rev=0.2, send='stone')
    m.add(cym_swell(m.sec(4), 0.3), 108, rev=0.4, send='glass')
    return m.render()
