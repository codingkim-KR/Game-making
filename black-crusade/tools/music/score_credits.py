# 검은 성전 — credits: "크레디트". D minor, 60 bpm 4/4, 36 bars (loop 144 s), hall + chapel.
# After the first cycle's reversal. A grand piano alone plays the Holy Sword theme (the oath: D G A B C) over pedalled
# broken chords; the violins take the theme's B phrase above the piano and a cello's counter-line; then the strings
# sing the whole theme once, high and full, a horn inside and the piano rippling under them. The piano returns alone,
# hymn-like, a solo violin above it - and the last phrase does not come home: A7 falls to Bbmaj7 (deceptive), the
# cello sinks through the grief motif (A G F E) and stops on E, and the piano echoes it high over Gm6. Nothing
# resolves; the loop begins the oath again.
from motifs import *
from orch_ext import grand

TITLE = '크레디트'
BPM = 60
MELODY_GAIN = 1.0
COMP = (-26, 1.5, 0.1, 0.6)
EQ = [(250, -1.5, 0.9), (4000, 1.5, 0.7)]

# left-hand voicings: bass, fifth, root, third, fifth/seventh (broken in 8ths, the pedal holds them to the change)
LHV = {
    'Dm': 'D2 A2 D3 F3 A3', 'G': 'G2 D3 G3 B3 D4', 'Am': 'A2 E3 A3 C4 E4', 'C': 'C2 G2 C3 E3 G3', 'Em': 'E2 B2 E3 G3 B3',
    'Asus4': 'A2 E3 A3 D4 E4', 'A': 'A2 E3 A3 C#4 E4', 'A7': 'A2 E3 G3 C#4 E4', 'Gm': 'G2 D3 G3 Bb3 D4', 'F': 'F2 C3 F3 A3 C4',
    'Bb': 'Bb1 F2 Bb2 D3 F3', 'D': 'D2 A2 D3 F#3 A3', 'Bbmaj7': 'Bb1 F2 A2 D3 F3', 'Gm6': 'G2 D3 E3 Bb3 D4',
}
D_MEL = "D4:2 G4:2 | A4 B4 C5:2 | D5:1.5 C5:0.5 B4 G4 | A4:4 | D4:2 G4:2 | A4 Bb4 C5:2 | Bb4:1.5 A4:0.5 G4 E4 | F4:4"
D_CH = "Dm:2 G:2 | Am:2 C:2 | G:2 Em:2 | Asus4:2 A:2 | Dm:2 Gm:2 | F:4 | Gm:2 A7:2 | Bbmaj7:4"
B_CELLO = "A3:4 | E4:2 D4:2 | F4:2 D4:2 | E4:4 | C4:2 E4:2 | D4:2 E4:2 | Bb3:2 A3:2 | F#3:4"
C_HORN = "F4:2 D4:2 | E4:2 E4:2 | D4:2 E4:2 | D4:2 C#4:2 | F4:2 D4:2 | C4:4 | D4:2 C#4:2 | D4:4"
DESCANT = "A5:2 Bb5:2 | C6:2 A5:2 | Bb5:2 G5:1 C#6:1 | A5:4"


def key(m, b, mm, d, vel, bright=0.8, pedal=0.25, rev=0.42, human=0.006):
    m.add(grand(hz(mm), d * m.spb, hv(vel, 0.06), bright=bright, pedal=pedal), b, rev=rev, human=human)


def broken(m, chs, vel=0.3, step=0.5, pat=(0, 1, 2, 3, 4, 3, 2, 1), bright=0.7):
    """the left hand: broken chords, each note held by the pedal until the harmony changes"""
    for b, sym, d in chs:
        v = [midi(n) for n in LHV[sym].split()]
        k = 0
        while k * step < d - 1e-6:
            idx = pat[k % len(pat)]
            if idx is not None:
                key(m, b + k * step, v[idx], d - k * step, vel * (1.15 if k == 0 else 1.0) * (0.9 if k % 2 else 1.0),
                    bright=bright, pedal=0.2)
            k += 1


def sing(m, nl, vel=0.55, lo=62, bright=0.85):
    """the right hand carrying the tune: higher notes speak a little louder"""
    for b, mm, d in nl:
        key(m, b, mm, d, vel * (1 + 0.012 * (mm - lo)), bright=bright, pedal=0.15, human=0.004)


def chord_at(chs, b):
    for c0, sym, d in chs:
        if c0 - 1e-6 <= b < c0 + d - 1e-6:
            return sym
    return chs[-1][1]


def hymn(m, nl, chs, vel=0.5):
    """the tune with a chord tone under it (a third to a sixth below), like a hymn played softly"""
    for b, mm, d in nl:
        key(m, b, mm, d, vel * (1 + 0.012 * (mm - 62)), bright=0.75, pedal=0.15, human=0.004)
        pc = pcs(chord_at(chs, b))
        under = [x for x in range(mm - 9, mm - 2) if x % 12 in pc]
        if under:
            key(m, b + 0.02, under[-1], d, vel * 0.55, bright=0.6, pedal=0.15, human=0.004)


def render():
    m = Mix(BPM, 144, sends=('hall', 'chapel'))
    A = chseq(HOLY_CH, 0)
    B = chseq(HOLY_B_CH, 32)
    C = chseq(HOLY_CH, 64)
    D = chseq(D_CH, 96)
    K = chseq("Bbmaj7:4 | Gm6:4 | Bbmaj7:4 | Gm6:4", 128)
    soft = lambda f, d, v: bowed(f, d, v, voices=3, attack=1.4, release=1.8, body='viola', vib=0.0025, bright=0.55)
    deep = lambda f, d, v: bowed(f, d, v, voices=3, attack=1.2, release=1.6, body='cello', vib=0.002, bright=0.55)
    low = lambda f, d, v: drone_bass(f, d, v, attack=1.4, release=1.8)

    # ---- A: the piano alone; the violas creep in under the second phrase
    sing(m, mel(HOLY, 0), 0.62)
    broken(m, A, 0.24)
    pad(m, A[8:], soft, 50, 65, nv=3, vel=0.14, rev=0.5, send='chapel')

    # ---- B: the violins take the B phrase; a cello answers inside; the piano keeps the pedal turning
    line(m, mel(HOLY_B, 32), section_line, vel=0.62, pan=-0.15, rev=0.42, send='chapel', body='violin', legato_=1.03,
         voices=6, vib=0.0045, bright=0.8, attack=0.25, release=0.8)
    line(m, mel(B_CELLO, 32), lambda ln: cello(ln, vib=0.0055, bright=0.7, release=1.0, attack=0.3), vel=0.6, pan=0.2, rev=0.45,
         send='chapel')
    broken(m, B, 0.21, bright=0.65)
    pad(m, B, soft, 50, 64, nv=3, vel=0.15, rev=0.5, send='chapel')
    bassline(m, B, low, octave=1, vel=0.24, rev=0.4, send='chapel')
    for b0, ph in ((44, "C5 D5 E5 G5"), (60, "A5 F#5 D5 A4")):          # the piano answers the held notes
        sing(m, mel(ph, b0), 0.36, bright=0.9)

    # ---- C: the strings sing the whole theme, high; a horn inside; the piano ripples under them
    line(m, mel(HOLY, 64, oct_=1), section_line, vel=0.72, pan=-0.15, rev=0.42, send='chapel', body='violin', legato_=1.03,
         voices=6, vib=0.0045, bright=0.85, attack=0.2, release=0.8)
    line(m, mel(HOLY, 64), section_line, vel=0.5, pan=0.18, rev=0.42, send='chapel', body='viola', legato_=1.03,
         voices=4, vib=0.004, bright=0.75, attack=0.22, release=0.8)
    line(m, mel(C_HORN, 64), lambda ln: horn_line(ln, 'horn'), vel=0.42, pan=0.3, rev=0.5, send='chapel')
    broken(m, C, 0.22, bright=0.7)
    pad(m, C, deep, 45, 60, nv=3, vel=0.18, rev=0.5, send='chapel')
    bassline(m, C, low, octave=1, vel=0.3, rev=0.4, send='chapel')
    for b, nm in ((64, 'A5'), (72, 'B5'), (80, 'F5'), (92, 'D6')):         # a high bell-note from the piano at each phrase
        key(m, b, midi(nm), 4, 0.26, bright=0.9, pedal=0.6, rev=0.55)
    m.add(cym_swell(4 * m.spb, 0.22), 60, pan=0.1, rev=0.6, send='chapel')
    m.add(timp(73.4, 0.38), 64, pan=-0.1, rev=0.5, send='chapel')
    m.add(timp_roll(55.0, 3.6, 0.08, 0.3), 76, pan=-0.1, rev=0.5, send='chapel')
    m.add(timp(73.4, 0.3), 80, pan=-0.1, rev=0.5, send='chapel')

    # ---- D: the piano alone again, hymn-like; a solo violin above; the last phrase falls short of home
    hymn(m, mel(D_MEL, 96), D, 0.56)
    broken(m, D, 0.2, step=1.0, pat=(0, 2, 3, 2), bright=0.6)
    pad(m, D[8:], soft, 48, 62, nv=3, vel=0.12, rev=0.5, send='chapel')
    line(m, mel(DESCANT, 112), lambda ln: cello(ln, body='violin', vib=0.006, bright=0.85, release=1.2, attack=0.35), vel=0.5,
         pan=0.25, rev=0.55, send='chapel')

    # ---- coda: the grief motif in the cello stops on E; the piano echoes it high over Gm6 and lets it ring
    pad(m, K, soft, 50, 65, nv=3, vel=0.13, rev=0.55, send='chapel')
    line(m, mel("A3:1.5 G3:0.5 F3:1 E3:5", 128), lambda ln: cello(ln, vib=0.005, bright=0.65, release=1.6, attack=0.3), vel=0.62,
         pan=0.12, rev=0.5, send='chapel')
    for b, nm, d in ((128, 'Bb1', 4), (128.5, 'F2', 3.5), (132, 'G2', 4), (132.5, 'D3', 3.5), (136, 'Bb1', 4), (140, 'G2', 4)):
        key(m, b, midi(nm), d, 0.26, bright=0.55, pedal=0.4)
    sing(m, mel("A5:1.5 G5:0.5 F5:1 E5:5", 136), 0.34, lo=74, bright=0.8)
    for nm in ('G4', 'Bb4', 'D5'):
        key(m, 140.03, midi(nm), 4, 0.16, bright=0.6, pedal=0.6, rev=0.55)
    return m.render()
