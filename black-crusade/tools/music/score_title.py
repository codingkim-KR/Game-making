# 검은 성전 — title: "성검의 서약". D minor/dorian, 66 bpm, 32 bars (loop ~116 s), cathedral.
# A: solo cello states the Holy Sword theme over a contrabass pedal, low strings and humming male choir; bells toll.
# B: violins sing the B phrase (relative major), horns and female choir join, timpani roll into
# C: full statement - female + male choir on the theme, violins an octave above, trombones, timpani, war drum, bells.
# D: horn recalls the head of the theme, everything thins back to the D pedal so the loop restarts in A.
from motifs import *

MELODY_GAIN = 1.5
TITLE = '성검의 서약'
BPM = 66
EQ = [(3500, 1.5, 0.7)]


def render():
    m = Mix(BPM, 128, sends=('cathedral',))
    sb = lambda f, d, v, **k: bowed(f, d, v, voices=3, **k)

    # ---------------- A (bars 1-8)
    A = chseq(HOLY_CH, 0)
    bassline(m, chseq("Dm:16 | Gm:4 | F:4 | Gm:2 A:2 | Dm:4", 0), drone_bass, octave=1, vel=0.55, rev=0.35)
    pad(m, A, sb, 50, 67, nv=3, vel=0.32, rev=0.5, attack=0.9, release=1.2, body='viola', vib=0.003)
    pad(m, chseq(HOLY_CH, 0)[8:], lambda f, d, v: choir(f, d, v, 'm', 'o', voices=5, attack=0.8, release=1.4),
        48, 62, nv=3, vel=0.42, rev=0.6)
    line(m, mel(HOLY, 0, oct_=-1), cello, vel=0.75, pan=0.12, rev=0.4, legato_=1.02)
    for b, nm, v in ((0, 'D4', 0.5), (8, 'A3', 0.35), (16, 'D4', 0.45), (24, 'A3', 0.35)):
        m.add(tubular(hz(midi(nm)), v, 5.0), b, pan=-0.3, rev=0.7)
    m.add(church_bell(hz(midi('D3')), 0.5, 7.0), 0, pan=0.25, rev=0.8, gain=0.8)

    # ---------------- B (bars 9-16)
    B = chseq(HOLY_B_CH, 32)
    line(m, mel(HOLY_B, 32), section_line, vel=0.72, pan=-0.1, rev=0.45, legato_=1.04, body='violin')
    pad(m, B, sb, 48, 64, nv=3, vel=0.4, rev=0.45, attack=0.5, release=1.0, body='cello')
    bassline(m, B, drone_bass, octave=1, vel=0.6, rev=0.3)
    pad(m, chseq(HOLY_B_CH, 32)[4:], lambda f, d, v: brass(f, d, v, kind='horn', attack=0.25, release=0.6),
        53, 65, nv=3, vel=0.42, rev=0.45, pan_spread=0.3)
    pad(m, chseq(HOLY_B_CH, 32)[6:], lambda f, d, v: choir(f, d, v, 'f', 'a', voices=6, attack=0.6, release=1.2),
        62, 74, nv=3, vel=0.4, rev=0.6)
    m.add(timp(hz(41), 0.45), 32, rev=0.4)
    m.add(timp(hz(41), 0.5), 48, rev=0.4)
    m.add(timp_roll(hz(45), m.sec(4), 0.15, 0.85), 60, rev=0.4, gain=0.8)
    m.add(cym_swell(m.sec(4), 0.5), 60, rev=0.5)

    # ---------------- C (bars 17-24) climax
    C = chseq(HOLY_CH, 64)
    line(m, mel(HOLY, 64), choir_line, vel=0.9, pan=0.15, rev=0.55, sex='f', vowel='a')
    line(m, mel(HOLY, 64, oct_=-1), choir_line, vel=0.75, pan=-0.15, rev=0.55, sex='m', vowel='a')
    line(m, mel(HOLY, 64, oct_=1), section_line, vel=0.5, pan=-0.25, rev=0.45, body='violin', legato_=1.04)
    pad(m, C, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.08, release=0.5), 50, 64, nv=4, vel=0.55, rev=0.4, pan_spread=0.4)
    pad(m, C, sb, 57, 72, nv=3, vel=0.45, rev=0.45, attack=0.3, release=0.8)
    bassline(m, C, lambda f, d, v: bowed(f, d, v, voices=3, body='cello', attack=0.08, release=0.5), octave=2, vel=0.7, rev=0.3,
             pattern=[(0, 2, 0), (2, 2, 0)])
    bassline(m, C, drone_bass, octave=1, vel=0.6, rev=0.25)
    for bar in range(8):
        b = 64 + bar * 4
        root = bass_of([s for bb, s, d in C if bb <= b][-1], 2)
        m.add(timp(hz(max(root, 36)), 0.7), b, rev=0.35)
        m.add(timp(hz(root + 7 if root + 7 <= 50 else root - 5), 0.45), b + 2, rev=0.35)
        m.add(war_drum(55, 0.55), b, rev=0.3, gain=0.8)
    for b, nm in ((64, 'D4'), (72, 'G4'), (80, 'D4'), (88, 'A4')):
        m.add(tubular(hz(midi(nm)), 0.55, 5.0), b, pan=-0.3, rev=0.6)
    m.add(church_bell(hz(midi('D3')), 0.7, 7.0), 64, pan=0.2, rev=0.75)
    m.add(timp_roll(hz(45), m.sec(3), 0.2, 0.7), 92, rev=0.4, gain=0.7)

    # ---------------- D (bars 25-32) recall and fade back to the pedal
    D = chseq("Dm:2 G:2 | Am:2 C:2 | G:2 Em:2 | Asus4:2 A:2 | Bb:4 | Gm:2 A:2 | Dm:4 | Dm:4", 96)
    line(m, mel("D4:2 G4:2 | A4 B4 C5:2 | D5:1.5 C5:0.5 B4 G4 | A4:4", 96), horn_line, vel=0.7, pan=0.2, rev=0.5)
    pad(m, D, sb, 50, 67, nv=3, vel=0.36, rev=0.5, attack=0.7, release=1.2, body='viola')
    bassline(m, D, drone_bass, octave=1, vel=0.5, rev=0.3)
    pad(m, D[8:], lambda f, d, v: choir(f, d, v, 'm', 'o', voices=5, attack=1.0, release=1.6), 48, 62, nv=3, vel=0.4, rev=0.65)
    line(m, mel("r:16 | F4:2 D4:2 | E4:2 C#4:2 | D4:4", 96, oct_=0), section_line, vel=0.4, pan=-0.2, rev=0.5, body='violin')
    m.add(tubular(hz(midi('D4')), 0.4, 5.0), 112, pan=-0.3, rev=0.7)
    m.add(church_bell(hz(midi('D3')), 0.35, 7.0), 120, pan=0.25, rev=0.8)
    return m.render()
