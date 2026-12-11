# 검은 성전 — monastery: "종의 수도원". E phrygian, 54 bpm, 24 bars (loop ~107 s), cathedral.
# A cold nave: room tone and an organ flute drone on E/B, distant bells (heavily reverberated, darkened),
# soft female choir on Em / F/E (phrygian semitone) - then the monks' plainchant in unison, then the women
# answer the chant in canon an octave higher while glass tones hang above; it thins back to bells and drone.
from motifs import *

MELODY_GAIN = 1.5
TITLE = '종의 수도원'
BPM = 54
COMP = (-24, 1.6, 0.1, 0.5)
EQ = [(380, -3, 1.0), (3000, 4, 0.7), (8000, 5, 0.7)]

CHANT = "E3:2 F3 G3 | A3:2 G3:2 | F3 E3 D3 E3 | E3:4 | G3 A3 B3:2 | C4:2 B3 A3 | G3 F3 E3:2 | E3:4"


def render():
    m = Mix(BPM, 96, sends=('cathedral', 'stone'))
    # room tone + wind through the nave (whole loop, circular)
    n = m.L
    rt = circ_band(n, 50, 400, tilt=0.5) * circ_mod(n, [(3, 0.2), (7, 0.1)]) * 0.15 * 0.5
    wd = circ_band(n, 300, 900, tilt=0.3) * circ_mod(n, [(2, 0.45), (5, 0.25), (11, 0.1)], 0.6) * 0.5 * 0.2 * 0.25
    m.add(np.stack([rt + wd, np.roll(rt, n // 3) + np.roll(wd, n // 2)]), 0, rev=0.25, send='stone', human=0)
    # organ flute drone E2 + B2 (rearticulated every 8 bars, overlapping)
    for b in (0, 32, 64):
        for nm in ('E2', 'B2'):
            m.add(organ(hz(midi(nm)), m.sec(33), 0.45, reg='organ_flute', release=1.5, chiff=0.03), b, rev=0.5)
    # distant bells: (beat, note, vel)
    for b, nm, v in ((0, 'E3', 0.7), (10, 'B2', 0.5), (22, 'G3', 0.45), (32, 'E3', 0.6), (45, 'C3', 0.45), (58, 'B2', 0.5),
                     (64, 'E3', 0.65), (77, 'F3', 0.4), (88, 'B2', 0.45)):
        x = lp(church_bell(hz(midi(nm)), v, 7.0), 5000)
        m.add(x, b, pan=orch.R.uniform(-0.5, 0.5), rev=0.9, dry=0.25, gain=0.9)
    # female choir pad (phrygian colour over the drone)
    P = chseq("Em:8 | F:8 | Dm:8 | Em:8 | Em:8 | F:8 | G:4 F:4 | Em:8 | Em:8 | Am:8 | F:8 | Em:8", 0)
    pad(m, P, lambda f, d, v: choir(f, d, v, 'f', 'o', voices=6, attack=2.0, release=2.5, vib=0.004), 64, 76, nv=3, vel=0.32, rev=0.7)
    # monks' plainchant (bars 9-16) and the women's canon (bars 17-24)
    line(m, mel(CHANT, 32), choir_line, vel=0.85, pan=-0.05, rev=0.6, sex='m', vowel='a', voices=8, vowel2='o')
    line(m, mel(CHANT, 32, oct_=-1), choir_line, vel=0.5, pan=0.05, rev=0.6, sex='m', vowel='o', voices=6)
    line(m, mel(CHANT, 64, oct_=1), choir_line, vel=0.7, pan=0.2, rev=0.65, sex='f', vowel='a', voices=7)
    line(m, mel(CHANT, 66), choir_line, vel=0.5, pan=-0.25, rev=0.65, sex='m', vowel='u', voices=6)
    # glass tones and hand bells
    for b, nm, d in ((20, 'B5', 10), (48, 'C6', 8), (72, 'B5', 12), (86, 'F5', 8)):
        m.add(glass_harm(hz(midi(nm)), m.sec(d), 0.35, attack=2.5, release=2.5), b, pan=0.4, rev=0.7)
    for b in (8, 16, 28, 40, 56, 68, 84, 92):
        for k, nm in enumerate(('E5', 'B4', 'G5') if b % 3 else ('B5', 'F5', 'E6')):
            m.add(tubular(hz(midi(nm)), 0.2, 4.0), b + k * 0.33, pan=-0.4 + 0.2 * k, rev=0.8, dry=0.4)
            m.add(glassbell(hz(midi(nm)) * 2, 0.12, 2.5, dec=1.2), b + k * 0.33 + 0.01, pan=0.4 - 0.2 * k, rev=0.8, dry=0.3)
    # air in the nave: faint high breath of the space
    air = circ_band(m.L, 4000, 11000) * circ_mod(m.L, [(2, 0.4), (5, 0.2)], 0.8) * 0.006
    m.add(np.stack([air, np.roll(air, m.L // 2)]), 0, rev=0.3, human=0)
    # low strings sigh under the canon
    pad(m, chseq("Em:8 | Am:8 | F:8 | Em:8", 64), lambda f, d, v: bowed(f, d, v, voices=3, attack=1.5, release=2.0, body='cello', bright=0.6),
        40, 55, nv=2, vel=0.3, rev=0.6)
    return m.render()
