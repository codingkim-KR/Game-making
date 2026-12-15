# 검은 성전 — dawn_city_30: "새벽도, 삼십 년 뒤". F major, 3/4 at 80 bpm, 36 bars (loop 81 s), stone + hall.
# The same Dawn City theme thirty years later, a tone lower, slower and colder. The lute, flute, harp, hurdy-gurdy and
# horn are gone; a strict pizzicato clockwork (bass on one, two dry chord tones, no rubato) and a guard's rim tap keep
# the time; the theme is a thin nasal reed over muted, high, vibrato-less strings, with colder harmony (sus2, m7,
# maj7, sus4 instead of plain triads). The city's own B phrase follows in D minor on muted violins with a low reed
# counter-line, the rim taps tighten into a march figure; the bell at the top of the loop is a little out of tune.
from motifs import *
from orch_ext import reed_line, snare, bell_detuned
from score_dawn_city import B_MEL as DAWN_B, B_CH as DAWN_B_CH

MELODY_GAIN = 1.2
TITLE = '새벽도, 삼십 년 뒤'
BPM = 80
EQ = [(250, -2, 0.9), (4500, 1.0, 0.7)]

COLD_CH = "Fsus2:3 | F:3 | Gm7:3 | F:3 | Dm:3 | Bbmaj7:3 | Csus4:3 | C:3 | Dm:3 | F:3 | Bbmaj7:3 | F:3 | Gm7:3 | Dm:3 | C:3 | F:3"


def clockwork(m, chs, vel=0.45):
    """pizzicato: bass on 1, chord tones on 2 and 3 - same weight every time, no rubato"""
    for b, vs, d, sym in voicings(chs, 53, 65, 2):
        root = bass_of(sym.split('/')[0], 1)
        k = 0
        while k < d - 1e-6:
            if k % 3 == 0:
                x = pizz(hz(root), m.sec(0.5), vel * 1.1, body='bass')
                m.add(x, b + k, pan=-0.05, rev=0.15, send='stone', human=0)
            else:
                x = pizz(hz(vs[(k % 3) - 1]), m.sec(0.3), vel * 0.7, body='cello')
                m.add(x, b + k, pan=-0.25 + 0.5 * ((k % 3) - 1), rev=0.15, send='stone', human=0)
            k += 1


def render():
    m = Mix(BPM, 108, sends=('stone', 'hall'), bar=3)
    intro = chseq("Fsus2:3 | F:3 | Csus4:3 | C:3", 0)
    A = chseq(COLD_CH, 12)
    B = tchseq(DAWN_B_CH, 60, -2)
    allc = intro + A + B
    # ---- the bell, a little out of tune, and far
    m.add(lp(bell_detuned(hz(midi('F3')), 0.4, 6.0, cents=-22), 3500), 0, pan=-0.45, rev=0.8, dry=0.35, send='hall')
    m.add(lp(church_bell(hz(midi('C3')) * 2 ** (-18 / 1200), 0.3, 6.0), 3500), 60, pan=-0.45, rev=0.8, dry=0.3, send='hall')
    # ---- clockwork pizzicato everywhere
    clockwork(m, intro + A, 0.5)
    clockwork(m, B, 0.45)
    # ---- muted high strings: no vibrato, thin
    cold = lambda f, d, v: bowed(f, d, v, voices=3, attack=0.7, release=0.9, body='violin', vib=0.0005, bright=0.45, kind='soft')
    pad(m, intro + A, cold, 65, 77, nv=3, vel=0.17, rev=0.4, send='hall')
    pad(m, intro, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.8, release=1.0, body='cello', vib=0.001, bright=0.5), 48, 60,
        nv=3, vel=0.26, rev=0.35, send='hall')
    bassline(m, intro, lambda f, d, v: drone_bass(f, d, v, attack=0.8, release=0.8), octave=1, vel=0.32, rev=0.3, send='hall')
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.6, release=0.9, body='cello', vib=0.001, bright=0.5), 48, 60, nv=3,
        vel=0.24, rev=0.35, send='hall')
    bassline(m, B, lambda f, d, v: drone_bass(f, d, v, attack=0.6, release=0.8), octave=1, vel=0.32, rev=0.3, send='hall')
    # ---- A: the theme on a thin reed
    line(m, mel("C4", 11) + mel(DAWN, 12, transpose=-2), lambda ln: reed_line(ln, nasal=1.4, breath=0.04, vib=0.0015, bright=1.2),
         vel=0.75, pan=0.12, rev=0.3, send='hall')
    # ---- B: the city's B phrase in D minor, muted violins + low reed counter-line
    line(m, mel(DAWN_B, 60, transpose=-2), section_line, vel=0.62, pan=-0.12, rev=0.35, send='hall', body='violin', vib=0.0015,
         bright=0.55, legato_=1.02)
    line(m, mel("D4:6 | C4:6 | Bb3:6 | A3:6 | D4:6 | Bb3:6 | A3:6 | A3:3 C4:3", 60), lambda ln: reed_line(ln, nasal=1.0, breath=0.05,
         vib=0.002, low=True), vel=0.5, pan=0.22, rev=0.35, send='hall')
    # ---- the guard's rim tap: once a bar in A, a tight march figure in B
    for bar in range(36):
        b = bar * 3
        if bar < 20:
            m.add(snare(0.22, wires=0.15, f=260), b, pan=0.3, rev=0.3, send='stone', human=0)
        else:
            for off, v in ((0, 0.28), (1.5, 0.16), (2, 0.2), (2.5, 0.16)):
                m.add(snare(v, wires=0.25, f=250), b + off, pan=0.3, rev=0.3, send='stone', human=0)
    for b in (12, 36, 60, 84):
        m.add(timp(hz(41), 0.35), b, rev=0.4, send='hall')
    return m.render()
