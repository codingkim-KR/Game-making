# 검은 성전 — azel: "방랑자". A dorian, 5/4 (3+2), 54 bpm, 16 bars (loop ~89 s), hall + glass.
# The wanderer: one bowed instrument (a nasal, scratchy rebec-like fiddle) alone with a sparse harp and the air.
# Two bars of nothing but an open fifth on the harp; the fiddle sings Azel's theme (bare fifth A-E, the dorian F#,
# and the Holy Sword's third bar D-C-B-G an octave down) over its own open A string; silence again, in which the harp
# remembers the head of the Holy Sword (A-D, E-F#-G) and a glass tone finishes it out of tune; the fiddle comes back
# with the first phrase an octave higher, fragile, and holds the A while the loop returns to the harp's fifth.
from motifs import *
from orch_ext import fiddle

MELODY_GAIN = 1.0
TITLE = '방랑자'
BPM = 54
COMP = (-26, 1.5, 0.1, 0.6)
EQ = [(250, -1.5, 0.9), (3000, 2, 0.8), (7000, 2, 0.7)]

HARP = [(0, 'A2', .5), (0.06, 'E3', .4), (3, 'E4', .25), (10, 'A2', .45), (15, 'D3', .4), (18, 'A3', .2), (20, 'G2', .4),
        (23, 'E3', .35), (25, 'A2', .4), (28, 'E4', .2), (30, 'C3', .4), (33, 'G3', .3), (35, 'D3', .4), (38, 'F#4', .2),
        (40, 'A2', .4), (43, 'E3', .35), (45, 'E2', .45), (45.06, 'B2', .3), (60, 'A2', .4), (65, 'D3', .35), (70, 'G2', .35),
        (73, 'E3', .3), (75, 'A2', .4), (75.06, 'E3', .3), (78, 'A3', .2)]


def render():
    m = Mix(BPM, 80, sends=('hall', 'glass'), bar=5)
    n = m.L
    # the air: faint circular wind / room
    a = circ_band(n, 150, 900, tilt=0.4) * circ_mod(n, [(5, 0.4), (9, 0.25), (17, 0.15)], 0.7)
    a += circ_band(n, 1500, 5000) * np.maximum(0, circ_mod(n, [(7, 0.5), (13, 0.3)], 0.2)) * 0.3
    a = a / (np.std(a) + 1e-9) * 0.018
    m.add(np.stack([a, np.roll(a, n // 2)]), 0, rev=0.2, send='hall', human=0)
    # harp
    for b, nm, v in HARP:
        m.add(harp(hz(midi(nm)), m.sec(3), hv(v, 0.05)), b, pan=-0.25 + 0.2 * (midi(nm) > 55), rev=0.5, send='hall', human=0.01)
    # the fiddle: Azel's theme over its own open A string
    line(m, mel(AZEL, 10), lambda ln: fiddle(ln, vib=0.004, bow=0.08), vel=0.82, pan=0.1, rev=0.45, send='hall')
    m.add(bowed(hz(57), m.sec(19), 0.12, voices=1, attack=1.5, release=1.5, kind='soft', body='viola', bright=0.6, vib=0.001),
          10, pan=0.12, rev=0.45, send='hall')
    m.add(bowed(hz(57), m.sec(19), 0.1, voices=1, attack=1.5, release=2.0, kind='soft', body='viola', bright=0.6, vib=0.001),
          30, pan=0.12, rev=0.45, send='hall')
    # silence - the harp remembers the head of the Holy Sword, a glass tone finishes it (out of tune)
    for b, nm, d, v in ((50, 'A3', 2, .42), (52, 'D4', 3, .4), (55, 'E4', 1, .36), (56, 'F#4', 1, .36), (57, 'G4', 3, .4)):
        m.add(harp(hz(midi(nm)), m.sec(d), v), b, pan=-0.1, rev=0.6, send='glass')
    for i, (b, nm, d) in enumerate(((57.5, 'A4', 1.5), (59, 'G4', 0.5), (59.5, 'F#4', 1), (60.5, 'D4', 1), (61.5, 'E4', 3))):
        m.add(glass_harm(hz(midi(nm)) * (1 + 0.007 * math.sin(i * 1.9)), m.sec(d) * 1.1, 0.2 - 0.015 * i, attack=0.3, release=1.6),
              b, pan=0.35, rev=0.7, send='glass')
    # the fiddle returns an octave higher, fragile, holding A
    line(m, mel(AZEL.split('|')[0] + '|' + '|'.join(AZEL.split('|')[1:4]), 60, oct_=1),
         lambda ln: fiddle(ln, vib=0.0055, bow=0.06, bright=0.8, attack=0.3), vel=0.62, pan=0.05, rev=0.55, send='hall')
    return m.render()
