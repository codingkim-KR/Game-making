# 검은 성전 — ending_destroy: "무너진 도시의 아침". G major, 3/4 at 72 bpm, 36 bars (loop 90 s), hall.
# The grail destroyed, the city broken, a humble and uncertain morning (also the credits). The Dawn City theme in its
# own key but slowed, sung by one wooden flute with soft strings and a few lute chords - no drums, no brass, no choir.
# Then the city's B phrase (the E minor turn) on the flute over the strings, the lute picking alone for a while, and a
# plain cadence home to G that does not insist.
from motifs import *
from score_dawn_city import B_MEL as DAWN_B, B_CH as DAWN_B_CH

MELODY_GAIN = 1.0
TITLE = '무너진 도시의 아침'
BPM = 72
COMP = (-26, 1.5, 0.1, 0.6)
EQ = [(250, -1.5, 0.9), (3500, 1.5, 0.7)]

PLAIN_CH = "G:3 | G:3 | C:3 | G:3 | Em:3 | C:3 | D:3 | Dsus4:3 | G:3 | Em:3 | C:3 | G:3 | Am:3 | Em:3 | Dsus4:1.5 D:1.5 | G:3"


def render():
    m = Mix(BPM, 108, sends=('hall',), bar=3)
    intro = chseq("G:3 | C:3 | Em:3 | Dsus4:1.5 D:1.5", 0)
    A = chseq(PLAIN_CH, 12)
    B = chseq(DAWN_B_CH, 60)
    soft = lambda f, d, v: bowed(f, d, v, voices=3, attack=1.0, release=1.3, body='viola', vib=0.003, bright=0.6)
    # ---- soft strings + a quiet low string under them
    pad(m, intro + A, soft, 55, 69, nv=3, vel=0.22, rev=0.45)
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.9, release=1.3, body='viola', vib=0.0035, bright=0.65), 55, 71, nv=3,
        vel=0.25, rev=0.45)
    bassline(m, intro + A + B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.8, release=1.2, body='cello', vib=0.002, bright=0.5),
             octave=2, vel=0.3, rev=0.4)
    # ---- lute: a rolled chord on each bar of the intro and A, picking alone in the middle of B
    for b, sym, d in intro + A:
        ct = chord_tones(sym, 3)
        for k, idx in enumerate((0, 3, 4, 5)):
            m.add(lute(hz(ct[idx]), m.sec(2.0), hv(0.36 - 0.04 * k)), b + k * 0.08, pan=-0.3, rev=0.35)
    arp(m, B[4:12], lute, [0, None, 4, None, 5, None], 0.5, octave=3, vel=0.26, pan=-0.35, rev=0.35)
    # ---- the flute: the city theme, slowed and plain
    line(m, mel("D4", 11) + mel(DAWN, 12), lambda ln: flute_line(ln, breath=0.09, vib=0.0035), vel=0.78, pan=0.1, rev=0.4)
    # ---- B: the city's B phrase - flute on the first and last quarter, the lute alone between
    bm = mel(DAWN_B, 60)
    line(m, [n for n in bm if n[0] < 72 or n[0] >= 96], lambda ln: flute_line(ln, breath=0.09, vib=0.0035), vel=0.72, pan=0.1, rev=0.4)
    each(m, [n for n in bm if 72 <= n[0] < 96], lambda f, d, v: lute(f, d, v, bright=0.5), vel=0.5, pan=0.05, rev=0.35)
    # ---- one far bell at the top of the loop
    m.add(lp(church_bell(hz(midi('G3')), 0.25, 6.0), 3500), 0, pan=-0.45, rev=0.85, dry=0.3)
    return m.render()
