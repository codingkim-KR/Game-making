# 검은 성전 — boss_warden: "장부의 감시관". F# minor made harder (phrygian G, leading tone E#), 132 bpm 4/4 felt
# 3+3+2, 44 bars (loop 80 s), stone + glass. The ledger-keeper of the mirror-threshold market. A dark reed drone and a
# bandoneon breathing on F#-G; col legno strings knocking the 3+3+2 like a tally, pizzicato basses, and chains instead of
# drums. A: the smuggler road's market tune with every G# flattened, on the reed. B: its climbing answer on the
# bandoneon, violins plucking, chain lashes at the phrase ends. C: the count - clock ticks and coins in 16ths, sul
# ponticello tremolo, the tune's head tossed between reed and bandoneon a fourth apart, a chain dragged louder and
# louder. A': reed and bandoneon in octaves over everything. D: a low fiddle draws the head out slowly over the drone
# and the knocking, and the chains bring it round.
from motifs import *
from orch_ext import (reed_line, reed_drone, bando_line, bando, fiddle, col_legno, chain_hit, chain_drag, clock_tick, tek, dum,
                      bass_drum, cluster)

MELODY_GAIN = 1.1
TITLE = '장부의 감시관'
BPM = 132
EQ = [(120, 1.0, 0.9), (3200, 1.5, 0.8)]

WA = "F#4:0.5 G4:0.5 A4:1 G4:0.5 F#4:0.5 E#4:1 | F#4:3 C#4:1 | D4:0.5 E#4:0.5 F#4:1 G4:0.5 A4:0.5 B4:1 | C#5:3 r:1 | " \
     "D5:0.5 C#5:0.5 B4:1 C#5:0.5 B4:0.5 A4:1 | B4:0.5 A4:0.5 G4:1 A4:0.5 G4:0.5 F#4:1 | G4:1 E#4:1 D4:1 E#4:1 | F#4:4"
WA_CH = "F#m:4 | F#m:2 C#:2 | Bm:4 | C#:4 | D:4 | G:2 C#7:2 | C#7:4 | F#m:4"
WB = "A4:1 B4:0.5 C#5:0.5 D5:2 | C#5:1 B4:0.5 A4:0.5 G4:1 E#4:1 | F#4:1 G4:0.5 A4:0.5 B4:2 | C#5:4 | " \
     "D5:1 E5:0.5 F#5:0.5 E5:1 D5:1 | E5:1 D5:0.5 C#5:0.5 B4:2 | C#5:1 D5:1 C#5:1 B4:1 | C#5:4"
WB_CH = "D:4 | C#7:4 | Bm:4 | C#:4 | D:4 | Em:2 G:2 | G:2 C#:2 | C#7:4"
HEAD = "F#4:0.5 G4:0.5 A4:1 G4:0.5 F#4:0.5 E#4:1 | F#4:4"
TALLY = [0, 0, 7, 0, 0, 8, 0, -1]          # col legno 8ths over the root: accents on the 3+3+2 points


def knock(m, chs, vel=0.5, octave=4, pan=-0.3, body='violin', accent=1.45, voices=3):
    """col legno 8ths - a tally knocked on the strings"""
    vel *= 1.15
    for b, sym, d in chs:
        r = chord(sym.split('/')[0], octave)[0]
        k = 0
        while k * 0.5 < d - 1e-6:
            acc = accent if (k % 8) in (0, 3, 6) else 1.0
            mm = r + TALLY[k % 8]
            m.add(col_legno(hz(mm), 0.2, hv(vel * acc), voices=voices, body=body), b + k * 0.5, pan=pan + orch.R.uniform(-0.05, 0.05),
                  rev=0.15, send='stone', human=0.004)
            k += 1


def chains(m, bar0, bars, lvl=1.0, sparse=False):
    """chains as drums: heavy slap on the 3+3+2 points, light shakes between, a frame-drum 'dum' under the heavy ones"""
    lvl *= 1.25
    P = [(0, 1.0, 1.0), (1.5, 0.75, 0.8), (3, 0.85, 0.9)] if not sparse else [(0, 0.9, 1.0), (3, 0.6, 0.7)]
    L = [(0.75, 0.3), (2.25, 0.3), (2.5, 0.22), (3.5, 0.3)]
    for i in range(bars):
        b = (bar0 + i) * 4
        for off, v, h in P:
            m.add(chain_hit(hv(v * lvl, 0.1), heavy=h), b + off, pan=0.15 + 0.1 * (off - 1.5) / 1.5, rev=0.2, send='stone', human=0.004)
            m.add(dum(hv(0.75 * v * lvl), f=84), b + off, pan=0.05, rev=0.15, send='stone')
        if not sparse:
            for off, v in L:
                m.add(chain_hit(hv(v * lvl, 0.15), heavy=0.15, length=0.35), b + off, pan=-0.35, rev=0.2, send='stone', human=0.006)
        if i % 4 == 3 and not sparse:
            m.add(tek(hv(0.5 * lvl)), b + 3.75, pan=0.3, rev=0.15, send='stone')


def ledger(m, b0, bars, vel=0.3):
    """the count: escapement ticks in 16ths, a coin now and then"""
    for k in range(bars * 16):
        acc = 1.0 if k % 4 == 0 else 0.6 if k % 2 == 0 else 0.45
        m.add(clock_tick(hv(vel * acc), f=2600, tock=(k % 8 == 4)), b0 + k * 0.25, pan=0.45, rev=0.15, send='stone', human=0.002)
        if k % 16 == 14:
            m.add(metal(orch.R.uniform(3300, 3900), hv(0.18), 0.4, decay=0.12, ratios=(1, 1.58, 2.4, 3.3), amps=[1, 0.5, 0.3, 0.15],
                        strike=0.3), b0 + k * 0.25, pan=-0.45, rev=0.3, send='glass')


def render():
    m = Mix(BPM, 176, sends=('stone', 'glass'))
    intro = chseq("F#m:8 | G:4 | C#:4", 0)
    A = chseq(WA_CH, 16)
    B = chseq(WB_CH, 48)
    C = chseq("F#m:4 | G:4 | F#m:4 | Bm:2 C#:2 | F#m:4 | G:4 | D:2 G:2 | C#7:4", 80)
    A2 = chseq(WA_CH, 112)
    D = chseq("F#m:8 | G:4 | C#7:4 | F#m:8 | G:4 | C#:4", 144)
    allc = intro + A + B + C + A2 + D

    # ---- the drone: low reed F#1/F#2 + C#3 for the whole loop; the bandoneon breathing F#-G in the intro and D
    m.add(reed_drone(hz(midi('F#2')), m.sec(176), 0.6, attack=2.0, release=2.0), 0, pan=-0.1, rev=0.3, send='stone', human=0)
    m.add(reed_drone(hz(midi('C#3')), m.sec(176), 0.32, attack=2.0, release=2.0), 0, pan=0.15, rev=0.3, send='stone', human=0)
    m.add(drone_bass(hz(midi('F#1')), m.sec(176), 0.32, attack=3.0, release=3.0), 0, rev=0.3, send='stone', human=0)
    for b0 in (0, 144, 160):
        for nm, v in (('F#3', 0.5), ('G3', 0.42), ('C#4', 0.38)):
            m.add(bando(hz(midi(nm)), m.sec(7.5), v, attack=1.2, release=0.8), b0, pan=0.25, rev=0.3, send='stone')

    # ---- the knocking (col legno), pizzicato basses on 3+3+2
    knock(m, intro[2:], 0.42)
    knock(m, A, 0.48)
    knock(m, B, 0.4, octave=3, body='viola', pan=-0.35)
    knock(m, C, 0.36)
    knock(m, A2, 0.52)
    knock(m, D, 0.42)
    knock(m, A2, 0.36, octave=3, body='viola', pan=0.25)
    bassline(m, A + B + A2 + D[2:], lambda f, d, v: pizz(f, d, v, body='bass'), octave=1, vel=0.8, rev=0.15, send='stone',
             pattern=[(0, 1.5, 0), (1.5, 1.5, 0), (3, 1, 7)])
    bassline(m, C, lambda f, d, v: pizz(f, d, v, body='bass'), octave=1, vel=0.7, rev=0.15, send='stone', pattern=[(0, 1, 0), (3, 1, 0)])

    # ---- intro: a chain dragged in, glass from the mirror border, the reed's call
    m.add(chain_drag(m.sec(6), 0.55), 2, pan=0.4, rev=0.35, send='stone')
    line(m, mel("r:8 | C#5:3 D5:0.5 C#5:0.5 | B4:0.5 A4:0.5 G4:1 A4:0.5 G4:0.5 F#4:0.5 E#4:0.5", 0), reed_line, vel=0.72, pan=0.15,
         rev=0.35, send='stone')

    # ---- A: the market tune, harder, on the reed; violas hold the harmony thinly
    line(m, mel(WA, 16), reed_line, vel=0.85, pan=0.12, rev=0.3, send='stone')
    pad(m, A, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.4, release=0.5, body='viola', bright=0.6, vib=0.002), 54, 66, nv=3,
        vel=0.2, rev=0.3, send='stone')

    # ---- B: the answer on the bandoneon; violins pluck the chords on the off-beats; chain lashes
    line(m, mel(WB, 48), bando_line, vel=0.85, pan=-0.12, rev=0.3, send='stone')
    line(m, mel("r:2 F#4:2 | r:2 E#4:2 | r:2 D4:2 | E#4:4 | r:2 A4:2 | r:2 G4:2 | r:2 E#4:2 | E#4:4", 48), reed_line, vel=0.5,
         pan=0.25, rev=0.35, send='stone', low=True)
    for b, vs, d, sym in voicings(B, 62, 74, 3):
        for off in (0.5, 1.5, 2, 3.5):
            if off < d:
                for j, mm in enumerate(vs):
                    m.add(pizz(hz(mm), m.sec(0.3), hv(0.5), body='violin'), b + off + 0.02 * j, pan=0.35, rev=0.2, send='stone')
    for b in (55.5, 63.5, 71.5, 79):
        m.add(chain_hit(0.85, heavy=1.3, length=0.9), b, pan=-0.4, rev=0.3, send='stone')

    # ---- C: the count - ticks, coins, ponticello tremolo, the head between reed and bandoneon, a chain dragged louder
    ledger(m, 80, 8, 0.3)
    for b, vs, d, sym in voicings(C, 66, 78, 3):
        for k, mm in enumerate(vs):
            x = bowed(hz(mm), m.sec(d), 0.18, voices=3, attack=0.05, release=0.25, body='violin', vib=0.0, bright=1.5)
            n = x.shape[1]
            x = peq(x * (0.5 + 0.5 * np.abs(np.sin(np.pi * np.arange(n) / SR * 13))), 3500, 4, 1.2)
            m.add(x, b, pan=-0.35 + 0.15 * k, rev=0.25, send='glass')
    for i, b0 in enumerate((80, 84, 88, 92, 96, 100, 104, 108)):
        k = (5 if i % 2 else 0) + (2 if i >= 4 else 0)
        fn = reed_line if i % 2 == 0 else bando_line
        line(m, mel(HEAD, b0, transpose=k), fn, vel=0.72, pan=0.2 if i % 2 == 0 else -0.2, rev=0.35, send='stone')
    m.add(chain_drag(m.sec(14), 0.75, density=40), 94, pan=-0.3, rev=0.3, send='stone')
    cluster(m, 96, [42, 43, 49], 16, vel=0.18, body='cello', rev=0.35, send='stone', attack=3.0, release=1.0, bright=0.7)

    # ---- A': reed + bandoneon in octaves, violins on top, low cello line
    line(m, mel(WA, 112), reed_line, vel=0.88, pan=0.1, rev=0.3, send='stone')
    line(m, mel(WA, 112, oct_=-1), bando_line, vel=0.8, pan=-0.15, rev=0.3, send='stone')
    line(m, mel(WA, 112, oct_=1), section_line, vel=0.42, pan=-0.3, rev=0.35, send='glass', body='violin')
    pad(m, A2, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.2, release=0.4, body='cello', bright=0.8), 45, 57, nv=3, vel=0.28,
        rev=0.3, send='stone')
    for k in range(8):
        m.add(glassbell(hz(midi(['F#6', 'G6', 'C#7', 'A6', 'E#6', 'D7', 'G6', 'F#6'][k])), hv(0.15), 1.6, dec=0.9), 112 + k * 4 + 2.5,
              pan=(-0.6 if k % 2 else 0.6), rev=0.6, send='glass')

    # ---- D: a low fiddle draws the head out over the drone and the knocking
    line(m, mel("F#3:1 G3:1 A3:2 G3:1 F#3:1 E#3:2 | F#3:8 | r:8 | D3:1 E#3:1 F#3:2 G3:1 A3:1 G3:2 | F#3:6 E#3:2", 144),
         lambda ln: fiddle(ln, vib=0.004, bow=0.1, nasal=4.0), vel=0.85, pan=0.15, rev=0.35, send='stone')
    m.add(chain_drag(m.sec(8), 0.6), 166, pan=0.35, rev=0.3, send='stone')

    # ---- chains as drums; bass drum on the bar in A'; frame drum pickups into each section
    chains(m, 0, 2, 0.6, sparse=True)
    chains(m, 2, 2, 0.8)
    chains(m, 4, 8, 1.0)
    chains(m, 12, 8, 0.85)
    chains(m, 20, 8, 0.7, sparse=True)
    chains(m, 28, 8, 1.1)
    chains(m, 36, 4, 0.7, sparse=True)
    chains(m, 40, 4, 0.9)
    for bar in range(28, 36):
        m.add(bass_drum(hv(0.45), f=48), bar * 4, rev=0.25, send='stone')
    for b in (14, 46, 78, 110, 174):
        for k, off in enumerate((0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75)):
            m.add(frame_drum(160 + 15 * k, hv(0.22 + 0.04 * k), rim=True), b + off, pan=0.25, rev=0.15, send='stone')
    return m.render()
