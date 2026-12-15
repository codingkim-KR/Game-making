# 검은 성전 — reversal: "검은 성전". D minor/phrygian, 48 bpm, 24 bars (loop 120 s), cathedral.
# The betrayed hero becomes the demon king. Funeral bells on D and Ab (a tritone) over a low drone; the Holy
# Sword theme returns two octaves down with A->Ab and B->Bb, harmonised with tritone substitutions (Ab for A,
# Eb7 for A7) and played by detuned horns and trombones over organ and war drums; then the whole choir takes
# it while violins wail the grief motif; at the end the original theme drifts by in glass, out of tune, a memory.
from motifs import *

TITLE = '검은 성전'
BPM = 48
EQ = [(40, -2, 0.7), (3000, 2, 0.8)]
COMP = (-24, 1.6, 0.1, 0.5)


def sour_brass(nl, m, kind, vel, pan, detune=24.0, oct_=0):
    for b, mm, d in nl:
        x = brass(hz(mm + 12 * oct_), m.sec(d) * 1.02, hv(vel, 0.05), kind=kind, voices=4, detune=detune, attack=0.18, release=0.7)
        m.add(x, b, pan=pan, rev=0.45, human=0.012)


def render():
    m = Mix(BPM, 96, sends=('cathedral',))
    intro = chseq("Dm:8 | Eb:4 | Dm:4", 0)
    A = chseq(HOLY_DARK_CH, 16)
    B = chseq(HOLY_DARK_CH, 48)
    coda = chseq("Dm:4 | Gm:4 | Eb:4 | Dm:4", 80)
    # drones: D1 + Ab1 tritone shadow, low strings
    m.add(drone_bass(hz(midi('D1')), m.sec(96), 0.6, attack=4.0, release=4.0), 0, rev=0.4, human=0)
    for b in (0, 80):
        m.add(drone_bass(hz(midi('G#1')), m.sec(16), 0.35, attack=5.0, release=4.0), b, rev=0.5)
    # funeral bells
    for b, nm, v in ((0, 'D3', 0.7), (4, 'G#2', 0.5), (8, 'D3', 0.6), (12, 'G#2', 0.45), (16, 'D3', 0.65), (48, 'D3', 0.7),
                     (52, 'G#2', 0.55), (80, 'D3', 0.55), (88, 'G#2', 0.4)):
        m.add(lp(church_bell(hz(midi(nm)), v, 8.0), 4000), b, pan=0.25 if 'G' in nm else -0.2, rev=0.75, dry=0.6)
    # intro: low choir cluster (phrygian D-Eb)
    for nm in ('D2', 'A2', 'D3'):
        m.add(choir(hz(midi(nm)), m.sec(15), 0.5, 'm', 'u', voices=6, attack=4.0, release=3.0), 0, rev=0.6)
    m.add(choir(hz(midi('Eb3')), m.sec(6), 0.35, 'm', 'u', voices=6, attack=3.0, release=2.0), 8, rev=0.6)
    # A: corrupted theme in detuned brass over organ + drums
    pad(m, A, lambda f, d, v: organ(f, d, v, reg='organ_soft'), 50, 65, nv=3, vel=0.5, rev=0.45, overlap=0.03)
    bassline(m, A + B + coda, lambda f, d, v: organ(f, d, v, reg='organ_soft'), octave=1, vel=0.6, rev=0.4, overlap=0.03)
    sour_brass(mel(HOLY_DARK, 16, oct_=1), m, 'horn', 0.7, 0.15)
    sour_brass(mel(HOLY_DARK, 16), m, 'trombone', 0.75, -0.1)
    pad(m, A, lambda f, d, v: bowed(f, d, v, voices=3, attack=1.0, release=1.2, body='cello', vib=0.006), 38, 52, nv=2, vel=0.4, rev=0.5)
    # B: the whole choir on the corrupted theme, violins wail the grief motif, full organ
    line(m, mel(HOLY_DARK, 48, oct_=1), choir_line, vel=0.85, pan=-0.1, rev=0.55, sex='m', vowel='a', voices=8)
    line(m, mel(HOLY_DARK, 48), choir_line, vel=0.7, pan=0.1, rev=0.55, sex='m', vowel='o', voices=8)
    sour_brass(mel(HOLY_DARK, 48), m, 'trombone', 0.6, 0.0, detune=30.0)
    pad(m, B, lambda f, d, v: organ(f, d, v, reg='organ_full'), 50, 67, nv=4, vel=0.5, rev=0.45, overlap=0.03)
    pad(m, B, lambda f, d, v: choir(f, d, v, 'f', 'a', voices=6, attack=1.5, release=1.5, vib=0.008), 65, 77, nv=2, vel=0.35, rev=0.6)
    wail = "A5:1.5 G5:0.5 F5 E5 | r:4 | Ab5:1.5 G5:0.5 F5 Eb5 | Eb5:4 | A5:1.5 G5:0.5 F5 E5 | r:4 | Bb5:1.5 Ab5:0.5 G5 Eb5 | D5:4"
    line(m, mel(wail, 48), section_line, vel=0.55, pan=0.25, rev=0.55, body='violin', vib=0.007, attack=0.3)
    line(m, mel(wail, 48, oct_=-1), section_line, vel=0.45, pan=-0.25, rev=0.55, body='viola', vib=0.007, attack=0.3)
    # drums: one heavy hit per bar, timpani on 3, gong at sections
    for bar in range(4, 20):
        b = bar * 4
        m.add(war_drum(46, hv(0.85)), b, rev=0.35)
        m.add(boom(0.45, 70, 30, 2.0), b, rev=0.3)
        m.add(timp(hz(38 if bar % 2 == 0 else 44), hv(0.5)), b + 2, rev=0.4)
        if bar >= 12:
            m.add(war_drum(58, hv(0.5)), b + 3.5, rev=0.35)
    for b in (16, 48):
        m.add(metal(98, 0.6, 5.0, decay=3.0, ratios=(1, 1.48, 2.06, 2.63, 3.47, 4.2), amps=[1, 0.7, 0.5, 0.4, 0.3, 0.2], strike=0.3), b, rev=0.6)
    m.add(timp_roll(hz(38), m.sec(4), 0.15, 0.85), 44, rev=0.45, gain=0.8)
    # coda: the original theme drifts by in glass, out of tune
    nl = mel("D4:2 G4:2 | A4 B4 C5:2 | D5:1.5 C5:0.5 B4 G4 | A4:4", 80, oct_=1)
    for i, (b, mm, d) in enumerate(nl):
        det = 1 + 0.006 * np.sin(i * 1.7)
        m.add(glass_harm(hz(mm) * det, m.sec(d) * 1.1, 0.4 - 0.02 * i, attack=0.3, release=1.5), b, pan=0.3, rev=0.75)
    pad(m, coda, lambda f, d, v: bowed(f, d, v, voices=3, attack=1.5, release=2.0, body='viola', bright=0.6), 50, 62, nv=3, vel=0.28, rev=0.6)
    for nm in ('D2', 'A2'):
        m.add(choir(hz(midi(nm)), m.sec(15), 0.4, 'm', 'u', voices=6, attack=3.0, release=3.0), 80, rev=0.6)
    return m.render()
