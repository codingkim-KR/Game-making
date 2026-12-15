# 검은 성전 — market_city: "구해진 아이의 도시". C# minor, 92 bpm swung 4/4, 32 bars (loop ~83 s), room + hall.
# Neb grew up and runs the city's underside. A seedy swing groove: walking pizzicato bass with chromatic approach
# notes, brushes (swish on 1 and 3, taps on 2 and 4), finger snaps, a ride ping, low pizzicato stabs. The bandoneon
# plays Neb's childhood tune - the skipping pentatonic of the smugglers' road - grown up, swung and sly over m7 and
# dominant harmony with blue clashes. Bridge: a slinking chromatic line on a low reed while the bandoneon comps.
# A': bandoneon and a muted trumpet in octaves. A four-bar break of bass and snaps turns around to the top.
from motifs import *
from orch_ext import bando_line, bando, reed_line, snare, brush, snap

MELODY_GAIN = 1.3
TITLE = '구해진 아이의 도시'
BPM = 92
EQ = [(220, -1.5, 0.9), (2500, 1.5, 0.8)]

MC_CH = "C#m7:4 | E:2 B7:2 | C#m7:4 | B7:4 | E:2 C#m7:2 | G#m7:2 C#m7:2 | A7:2 G#m7:2 | C#m:4"
MC_B = "G#3:0.5 A3:0.5 B3:1 C#4:1 E4:1 | D#4:1.5 C#4:0.5 B3:2 | A3:0.5 B3:0.5 C#4:1 E4:1 F#4:1 | E4:4 | " \
       "G#4:0.5 A4:0.5 G#4:1 F#4:1 E4:1 | D#4:1.5 E4:0.5 F#4:2 | E4:1 D4:1 C#4:1 B3:1 | G#3:4"
MC_B_CH = "E:4 | B7:4 | A:4 | E:4 | C#m7:4 | B7:4 | A7:2 F#m:2 | G#7:4"


def upright(f, dur, vel):
    """pizzicato bass with the body thump of an upright (the plain pizz is thin at the bottom)"""
    x = pizz(f, dur, vel, body='bass')
    n = len(x)
    t = np.arange(n) / SR
    x = x + np.sin(2 * np.pi * f * t) * np.exp(-t / 0.3) * (1 - np.exp(-t / 0.004)) * vel * 0.35
    return tailfade(x, 0.2)


def walk(m, chs, vel=0.7):
    """walking bass: root, chord tone, chord tone, chromatic approach into the next chord"""
    seq = list(chs)
    for i, (b, sym, d) in enumerate(seq):
        ct = chord_tones(sym, 2)
        nxt = chord_tones(seq[(i + 1) % len(seq)][1], 2)[1]
        steps = int(round(d))
        for k in range(steps):
            if k == 0:
                mm = ct[1]
            elif k == steps - 1:
                mm = nxt + (1 if orch.R.random() < 0.5 else -1)
            else:
                mm = [ct[3], ct[2], ct[4]][k % 3]
            while mm > 52:
                mm -= 12
            while mm < 36:
                mm += 12
            m.add(upright(hz(mm), m.sec(0.9), hv(vel * (1.1 if k == 0 else 1.0))), b + k, pan=-0.05, rev=0.15, send='room', human=0.006)
            if k == steps - 1 and orch.R.random() < 0.35:     # swung pickup ghost note
                m.add(upright(hz(mm + 7 if mm + 7 <= 52 else mm - 5), m.sec(0.3), hv(vel * 0.45)), b + k + 2 / 3, rev=0.15, send='room')


def ride(vel=0.3):
    x = metal(560, vel, 1.4, decay=0.9, ratios=(1, 1.47, 2.09, 2.76, 3.53, 4.61, 5.9), amps=[0.5, 0.6, 0.5, 0.45, 0.4, 0.3, 0.25],
              strike=0.5, spread=0.008)
    return hp(x, 1500) * 0.8


def kit(m, bar0, bars, lvl=1.0, ride_on=True):
    for i in range(bars):
        b = (bar0 + i) * 4
        for off in (0, 2):
            m.add(brush(hv(0.42 * lvl), 0.5), b + off, pan=-0.2, rev=0.2, send='room')
        for off in (1, 3):
            m.add(snare(hv(0.2 * lvl), wires=0.6, f=210, dec=0.7), b + off, pan=-0.2, rev=0.2, send='room')
            m.add(snap(hv(0.45 * lvl)), b + off, pan=0.35, rev=0.25, send='room')
        if ride_on:
            for off, v in ((0, .32), (1, .3), (1 + 2 / 3, .22), (2, .3), (3, .3), (3 + 2 / 3, .22)):
                m.add(ride(hv(v * lvl)), b + off, pan=0.4, rev=0.2, send='room', human=0.003)


def render():
    m = Mix(BPM, 128, sends=('room', 'hall'))
    intro = chseq("C#m7:4 | C#m7:4 | A7:4 | G#7:4", 0)
    A = chseq(MC_CH, 16)
    B = chseq(MC_B_CH, 48)
    A2 = chseq(MC_CH, 80)
    brk = chseq("C#m7:4 | C#m7:4 | A7:4 | G#7:4", 112)
    allc = intro + A + B + A2 + brk
    walk(m, allc, 0.95)
    kit(m, 0, 4, 0.9, ride_on=True)
    kit(m, 4, 24, 1.0)
    for bar in range(28, 32):                    # break: snaps + a lone brush + ride
        b = bar * 4
        for off, v in ((0, .3), (1, .28), (1 + 2 / 3, .2), (2, .28), (3, .28), (3 + 2 / 3, .2)):
            m.add(ride(hv(v)), b + off, pan=0.4, rev=0.2, send='room', human=0.003)
        for off in (1, 3):
            m.add(snap(hv(0.5)), b + off, pan=0.35, rev=0.25, send='room')
        m.add(brush(hv(0.3), 0.5), b, pan=-0.2, rev=0.2, send='room')
    # ---- intro: the low reed sneaks in
    line(m, swing(mel("r:4 | G#3:0.5 B3:0.5 C#4:1 r:2 | r:1 A3:0.5 G#3:0.5 E3:1 G3:1 | G#3:4", 0)),
         lambda ln: reed_line(ln, nasal=0.8, breath=0.07, vib=0.003, low=True), vel=0.7, pan=0.2, rev=0.3, send='room')
    # ---- A: Neb's tune, grown up, on the bandoneon
    neb = swing(mel(NEB, 16, transpose=4))
    line(m, neb, bando_line, vel=0.85, pan=0.12, rev=0.3, send='hall', legato_=0.92)
    for b, vs, d, sym in voicings(A, 55, 67, 3):     # low pizzicato stabs on the "and" of 2
        for mm in vs:
            m.add(pizz(hz(mm), m.sec(0.3), hv(0.38), body='cello'), b + 1 + 2 / 3, pan=-0.3, rev=0.2, send='room')
    # ---- B: chromatic line on the low reed, bandoneon comping
    line(m, swing(mel(MC_B, 48)), lambda ln: reed_line(ln, nasal=0.9, breath=0.06, vib=0.003, low=True), vel=0.8, pan=0.15, rev=0.3, send='hall')
    for b, vs, d, sym in voicings(B, 57, 70, 3):
        for off in (0, 1 + 2 / 3, 3):
            if off < d:
                for k, mm in enumerate(vs):
                    m.add(bando(hz(mm), m.sec(0.35 if off else 0.7), hv(0.5)), b + off, pan=-0.25 + 0.2 * k, rev=0.25, send='hall')
    # ---- A': bandoneon + muted trumpet in octaves, pizzicato stabs
    line(m, swing(mel(NEB, 80, transpose=4)), bando_line, vel=0.85, pan=0.1, rev=0.3, send='hall', legato_=0.92)
    line(m, swing(mel(NEB, 80, transpose=4, oct_=-1)), lambda ln: peq(lp(horn_line(ln, 'trumpet'), 2600), 1500, 6, 2.0),
         vel=0.75, pan=-0.2, rev=0.3, send='hall', legato_=0.9)
    for b, vs, d, sym in voicings(A2, 55, 67, 3):
        for mm in vs:
            m.add(pizz(hz(mm), m.sec(0.3), hv(0.42), body='cello'), b + 1 + 2 / 3, pan=-0.3, rev=0.2, send='room')
            if d >= 4:
                m.add(pizz(hz(mm), m.sec(0.3), hv(0.34), body='cello'), b + 3 + 2 / 3, pan=-0.3, rev=0.2, send='room')
    # ---- break: bandoneon turnaround
    line(m, swing(mel("r:8 | E4:0.5 D#4:0.5 E4:0.5 G#4:0.5 B4:1 A4:1 | G#4:1 B#3:1 D#4:1 G#3:1", 112)), bando_line, vel=0.75, pan=0.1,
         rev=0.3, send='hall')
    for b, vs, d, sym in voicings(brk, 57, 70, 3):
        for off in (0, 1 + 2 / 3):
            for k, mm in enumerate(vs):
                m.add(bando(hz(mm), m.sec(0.3), hv(0.45)), b + off, pan=-0.25 + 0.2 * k, rev=0.25, send='hall')
    pad(m, A2 + B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.4, release=0.6, body='viola', bright=0.6), 52, 64, nv=3, vel=0.15,
        rev=0.3, send='hall')
    return m.render()
