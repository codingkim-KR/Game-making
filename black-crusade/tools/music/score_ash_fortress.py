# 검은 성전 — ash_fortress: "잿빛 성채". Bb minor, 84 bpm 4/4 march, 32 bars (loop ~91 s), stone + hall.
# Garrick's grey fortress: a field snare beats the march alone over a tuba pedal while a muted horn calls the royal
# fanfare in minor. A: Garrick's march (horns, trombones an octave below) over low brass chords and bass drum.
# B: the knight's code - Rowen's theme, mapped into Bb minor - in trombones and cellos, violins hanging high, snare on
# the rim. C: the march in full (trumpets, horns, violins, male choir, cymbal) and its cadence home; D: the muted call
# again, the snare alone, the dominant leading back.
from motifs import *
from orch_ext import snare, snare_roll, bass_drum, crash

MELODY_GAIN = 1.35
TITLE = '잿빛 성채'
BPM = 84
EQ = [(60, -1.5, 0.8), (2800, 1.5, 0.8)]

GA = "Bb3:1.5 C4:0.5 Db4:1 Bb3:1 | F4:3 Eb4:1 | Db4:1 C4:1 Bb3:1 Ab3:1 | Bb3:2 F3:2 | Gb3:1.5 Ab3:0.5 Bb3:1 Db4:1 | C4:2 Ab3:2 | F4:1.5 Gb4:0.5 F4:1 E4:1 | F4:4"
GA_CH = "Bbm:4 | F7:4 | Gb:4 | Bbm:4 | Gb:4 | Ab:4 | Db:2 C7:2 | F:4"
GA2 = GA.rsplit('|', 2)[0] + "| Db4:1.5 C4:0.5 Bb3:1 A3:1 | Bb3:4"
GA2_CH = GA_CH.rsplit('|', 2)[0] + "| Gb:2 F7:2 | Bbm:4"
CALL = "F4:0.75 F4:0.25 Bb4:1 Db5:0.75 Db5:0.25 F5:2"     # the royal fanfare, in minor

P_MAIN = [(0, .75, 1), (0.75, .3, 0), (1, .5, 0), (1.5, .4, 0), (1.75, .3, 0), (2, .7, 1), (2.75, .3, 0), (3, .5, 0),
          (3.25, .3, 0), (3.5, .45, 0), (3.75, .3, 0)]
P_ROLL = [(0, .75, 1), (1, .5, 0), (1.5, .4, 0), (3, .7, 1), (3.5, .45, 0), (3.75, .35, 0)]


def snare_bar(m, b, lvl=1.0, roll=False, wires=1.0):
    pat = P_ROLL if roll else P_MAIN
    for off, v, flam in pat:
        v = hv(v * lvl, 0.1)
        if flam:
            m.add(snare(v * 0.4, wires=wires), b + off - 0.06, pan=-0.12, rev=0.2, send='stone', human=0.002)
        m.add(snare(v, wires=wires), b + off, pan=-0.12, rev=0.2, send='stone', human=0.004)
    if roll:
        m.add(snare_roll(m.sec(1.0), 0.25 * lvl, 0.55 * lvl, wires=wires), b + 2, pan=-0.12, rev=0.2, send='stone', human=0.002)


def muted(ln):
    return peq(lp(horn_line(ln), 1600), 1100, 5, 2.0)


def render():
    m = Mix(BPM, 128, sends=('stone', 'hall'))
    intro = chseq("Bbm:8 | Gb:4 | F:4", 0)
    A = chseq(GA_CH, 16)
    B = tchseq(ROWEN_MIN_CH, 48, 3)
    C = chseq(GA2_CH, 80)
    D = chseq("Bbm:4 | Gb:4 | Bbm:4 | F:4", 112)
    allc = intro + A + B + C + D
    low_brass = lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.07, release=0.45)
    # tuba / contrabass foundation
    bassline(m, allc, lambda f, d, v: brass(f, d, v, kind='tuba', voices=2, attack=0.08, release=0.4), octave=1, vel=0.55, rev=0.25,
             send='hall', pattern=[(0, 2, 0), (2, 2, 0)])
    bassline(m, allc, drone_bass, octave=1, vel=0.4, rev=0.3, send='hall')
    # intro + D: muted horn calls the fanfare in minor
    line(m, mel(CALL, 8), muted, vel=0.7, pan=0.3, rev=0.5, send='hall')
    line(m, mel(CALL, 120), muted, vel=0.65, pan=0.3, rev=0.5, send='hall')
    pad(m, intro + D, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.8, release=1.0, body='cello', bright=0.6), 46, 58, nv=3,
        vel=0.26, rev=0.4, send='hall')
    # A: Garrick's march
    line(m, mel(GA, 16), horn_line, vel=0.85, pan=0.15, rev=0.35, send='hall')
    line(m, mel(GA, 16, oct_=-1), horn_line, vel=0.55, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    pad(m, A, low_brass, 46, 58, nv=3, vel=0.42, rev=0.3, send='hall', pan_spread=0.35)
    # B: the knight's code (Rowen) darkly, trombones + cellos; violins hang high
    rk = mel(ROWEN_MIN, 48, transpose=3)
    line(m, mel("F3", 47, transpose=0) + rk, horn_line, vel=0.85, pan=-0.12, rev=0.3, send='hall', kind='trombone')
    line(m, rk, cello, vel=0.75, pan=0.18, rev=0.35, send='hall')
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.6, release=0.9, body='violin', bright=0.7, vib=0.003), 65, 77, nv=3,
        vel=0.2, rev=0.45, send='hall')
    pad(m, B, lambda f, d, v: brass(f, d, v, kind='horn', attack=0.3, release=0.6), 53, 65, nv=3, vel=0.3, rev=0.35, send='hall')
    # C: full march
    line(m, mel(GA2, 80, oct_=1), horn_line, vel=0.8, pan=0.2, rev=0.35, send='hall', kind='trumpet')
    line(m, mel(GA2, 80), horn_line, vel=0.85, pan=0.1, rev=0.35, send='hall')
    line(m, mel(GA2, 80, oct_=1), section_line, vel=0.6, pan=-0.2, rev=0.35, send='hall', body='violin')
    pad(m, C, low_brass, 46, 58, nv=3, vel=0.5, rev=0.3, send='hall', pan_spread=0.35)
    pad(m, C, lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.3, release=0.7), 50, 62, nv=3, vel=0.45, rev=0.45, send='hall')
    m.add(crash(0.55), 80, pan=0.3, rev=0.4, send='hall')
    m.add(cym_swell(m.sec(4), 0.45), 76, rev=0.4, send='hall')
    # percussion: snare march throughout, bass drum on 1 (and 3), timpani in B/C
    for bar in range(32):
        b = bar * 4
        sec = 'i' if bar < 4 else 'A' if bar < 12 else 'B' if bar < 20 else 'C' if bar < 28 else 'D'
        lvl = {'i': 0.85, 'A': 0.8, 'B': 0.5, 'C': 0.95, 'D': 0.85}[sec]
        snare_bar(m, b, lvl, roll=(bar % 4 == 3), wires=0.35 if sec == 'B' else 1.0)
        m.add(bass_drum(hv(0.55 if sec != 'B' else 0.4)), b, rev=0.3, send='stone')
        if sec in 'AC':
            m.add(bass_drum(hv(0.38)), b + 2, rev=0.3, send='stone')
        if sec in 'BC':
            root = bass_of([s for bb, s, d in allc if bb <= b][-1], 2)
            m.add(timp(hz(root if root <= 50 else root - 12), hv(0.5)), b, rev=0.3, send='hall')
    m.add(timp_roll(hz(41), m.sec(4), 0.15, 0.7), 124, rev=0.35, send='hall', gain=0.7)
    return m.render()
