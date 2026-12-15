# 검은 성전 — furnace_keep: "홍로성". G minor (phrygian Ab), 92 bpm, 32 bars (loop ~83 s), stone hall.
# A working forge-castle: two anvils in a smith's rhythm, bellows breathing every half bar, low drums,
# cello/bass 8th ostinato and a heavy trombone/tuba line; the workers' chant (male choir in unison + horn)
# and then a dark horn melody over trombone chords; everything settles back to anvils and bellows.
from motifs import *

MELODY_GAIN = 1.2
TITLE = '홍로성'
BPM = 92
EQ = [(45, -3, 0.7), (2500, 2, 0.8)]

LOW = "G2:2 Ab2:1 G2:1 | F2:2 Eb2:2 | D2:3 Eb2:1 | D2:4 | G2:2 Ab2:1 G2:1 | Bb2:2 Ab2:2 | G2:2 F2:2 | D2:4"
CHANT = "G3 G3 Bb3 C4 | D4:2 C4:2 | Bb3 A3 G3 A3 | G3:4 | Bb3 Bb3 C4 D4 | Eb4:2 D4:2 | C4 Bb3 A3 Bb3 | G3:4"
HORN = "D4:2 Eb4 D4 | C4:2 Bb3:2 | A3:3 Bb3 | G3:4 | Bb3:2 C4 D4 | Eb4:2 F4 Eb4 | D4:2 C4 A3 | D4:4"


def render():
    m = Mix(BPM, 128, sends=('stone', 'hall'))
    CH = "Gm:4 | Fm:2 Eb:2 | D:4 | D:4 | Gm:4 | Bb:2 Ab:2 | Gm:2 F:2 | D:4"
    intro = chseq("Gm:8 | Eb:4 | D:4", 0)
    A = chseq(CH, 16)
    B = chseq("Gm:4 | Gm:2 Cm:2 | Gm:2 D:2 | Gm:4 | Bb:4 | Eb:2 Bb:2 | Cm:2 D:2 | Gm:4", 48)
    C = chseq("Gm:4 | Cm:2 Gm:2 | D:4 | Gm:4 | Eb:4 | Cm:4 | Gm/D:2 D:2 | D:4", 80)
    out = chseq("Gm:8 | Eb:4 | D:4", 112)
    allc = intro + A + B + C + out
    # anvils: smith rhythm (heavy - light light - heavy - light light light)
    for bar in range(32):
        b = bar * 4
        busy = 20 <= bar < 28
        for off, f, v in ((0, 1180, 0.6), (0.75, 1560, 0.3), (1, 1560, 0.35), (2, 1180, 0.55), (2.75, 1560, 0.3), (3, 1560, 0.32),
                          (3.5, 1560, 0.28 if busy else 0.0)):
            if v:
                m.add(anvil(f * (1 + 0.003 * ((bar * 7) % 3)), hv(v), 1.2), b + off, pan=0.45 if f > 1300 else 0.3, rev=0.3, send='stone', human=0.008)
        # bellows every half bar
        for off in (0, 2):
            m.add(bellows(m.sec(1.9), hv(0.55), 360 if off == 0 else 300), b + off + 0.05, pan=-0.45, rev=0.3, send='stone')
    # low drone / ostinato
    m.add(drone_bass(hz(31), m.sec(16), 0.55, attack=1.0, release=1.0), 0, rev=0.3, send='hall')
    m.add(drone_bass(hz(31), m.sec(16), 0.55, attack=1.0, release=1.0), 112, rev=0.3, send='hall')
    sp = lambda f, d, v: spicc(f, d, v, voices=3, body='cello')
    arp(m, A + B + C, sp, [0, 1, 0, 3, 0, 1, 2, 1], 0.5, octave=3, vel=0.45, pan=-0.2, rev=0.15, send='stone', accent=1.3)
    bassline(m, A + B + C, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.04, release=0.3), octave=1, vel=0.55,
             rev=0.15, send='stone', pattern=[(0, 1.5, 0), (2, 1.5, 0)])
    # low brass line (A, C)
    for b0, v in ((16, 0.8), (80, 0.7)):
        line(m, mel(LOW, b0, oct_=1), horn_line, vel=v, pan=0.1, rev=0.25, send='hall', kind='trombone')
        line(m, mel(LOW, b0), horn_line, vel=v * 0.85, pan=-0.05, rev=0.2, send='hall', kind='tuba')
    # workers' chant (B)
    line(m, mel(CHANT, 48), choir_line, vel=0.85, pan=0.0, rev=0.4, send='hall', sex='m', vowel='a', voices=7)
    line(m, mel(CHANT, 48), horn_line, vel=0.55, pan=0.2, rev=0.35, send='hall')
    pad(m, B, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.1, release=0.4), 43, 55, nv=3, vel=0.4, rev=0.3, send='hall')
    # horn melody (C)
    line(m, mel(HORN, 80), horn_line, vel=0.85, pan=0.15, rev=0.35, send='hall')
    line(m, mel(HORN, 80, oct_=1), section_line, vel=0.45, pan=-0.2, rev=0.35, send='hall', body='violin')
    pad(m, C, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.3, release=0.6, body='viola'), 55, 67, nv=3, vel=0.32, rev=0.35, send='hall')
    # drums
    for bar in range(4, 28):
        b = bar * 4
        m.add(war_drum(55, hv(0.7)), b, rev=0.2, send='stone')
        m.add(war_drum(62, hv(0.5)), b + 2, rev=0.2, send='stone')
        if bar >= 12:
            m.add(war_drum(70, hv(0.35)), b + 3.5, rev=0.2, send='stone')
        m.add(metal(420, hv(0.25), 1.0, decay=0.25, strike=0.4), b + 1, pan=-0.3, rev=0.25, send='stone')
    m.add(timp_roll(hz(38), m.sec(4), 0.15, 0.7), 76, rev=0.3, send='hall', gain=0.7)
    return m.render()
