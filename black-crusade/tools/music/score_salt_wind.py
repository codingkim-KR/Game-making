# 검은 성전 — salt_wind: "소금바람". Eb minor, slow 6/8 (eighth = 120, dotted quarter = 40), 30 bars (loop 90 s),
# hall + glass. The salt fields of the abandoned world: a circular wind bed (gusting bands, a low rumble, faint salt
# crackle), hollow low strings in bare fifths (no thirds), a contrabass pedal. A lonely wordless voice sings a line that
# opens with the grief tetrachord (Eb-Db-Cb-Bb); the cellos answer in the low register under a high held voice; in
# the last part a low harp marks the dotted-quarter pulse and a second voice holds a fourth below.
from motifs import *
from orch_ext import voice_line, cracked_bell

MELODY_GAIN = 1.2
TITLE = '소금바람'
BPM = 120          # eighth notes
COMP = (-26, 1.5, 0.1, 0.5)
EQ = [(300, -2, 0.9), (2500, 3, 0.8), (6500, 5, 0.7)]

SALT_V = "Eb5:3 Db5:1 Cb5:2 | Bb4:6 | Gb4:2 Ab4:1 Bb4:3 | Cb5:4 Bb4:2 | Ab4:3 Gb4:2 F4:1 | Gb4:3 Eb4:3 | F4:2 Gb4:1 Ab4:2 F4:1 | Eb4:6"
A_ROOTS = ['Eb', 'Eb', 'Cb', 'Cb', 'Ab', 'Eb', 'Db', 'Eb']
SALT_LOW = "Eb3:3 F3:1 Gb3:2 | Ab3:6 | Gb3:3 F3:2 Eb3:1 | Db3:6 | Cb3:3 Db3:1 Eb3:2 | F3:3 Gb3:3 | F3:2 Eb3:1 Db3:2 F3:1 | Eb3:6"
B_ROOTS = ['Eb', 'Ab', 'Ab', 'Db', 'Cb', 'Bb', 'Bb', 'Eb']


def fifths(m, bar0, roots, vel=0.3):
    """hollow strings: root + fifth (+ octave root), soft bowing, one bar each, ties repeated roots"""
    i = 0
    while i < len(roots):
        j = i
        while j + 1 < len(roots) and roots[j + 1] == roots[i]:
            j += 1
        r = midi(roots[i] + '2')
        if r < midi('Bb1'):
            r += 12
        b, d = (bar0 + i) * 6, (j - i + 1) * 6
        for mm, v, body in ((r, vel, 'cello'), (r + 7, vel * 0.8, 'cello'), (r + 12, vel * 0.55, 'viola')):
            m.add(bowed(hz(mm), m.sec(d + 0.6), hv(v, 0.05), voices=3, attack=1.6, release=2.2, kind='soft', body=body, bright=0.45,
                        vib=0.0015), b, pan=orch.R.uniform(-0.4, 0.4), rev=0.5, send='hall', human=0.02)
        i = j + 1


def render():
    m = Mix(BPM, 180, sends=('hall', 'glass'), bar=6)
    n = m.L
    # ---- wind bed (circular): gust bands crossfading, a low rumble, a high hiss
    w1 = circ_band(n, 220, 700, tilt=0.3) * circ_mod(n, [(11, 0.35), (17, 0.25), (5, 0.2)], 0.75)
    w2 = circ_band(n, 650, 1500, tilt=0.2) * np.maximum(0, circ_mod(n, [(13, 0.55), (23, 0.3), (7, 0.2)], 0.25))
    w3 = circ_band(n, 1400, 4200) * np.maximum(0, circ_mod(n, [(19, 0.5), (29, 0.3)], 0.1))
    rum = circ_band(n, 30, 170, tilt=0.5) * circ_mod(n, [(3, 0.3), (8, 0.2)], 0.8)
    w4 = circ_band(n, 4000, 10000) * np.maximum(0, circ_mod(n, [(13, 0.6), (31, 0.3)], 0.3))
    wind = w1 * 0.5 + w2 * 0.45 + w3 * 0.25 + w4 * 0.12 + rum * 0.3
    wind = wind / (np.std(wind) + 1e-9) * 0.06
    m.add(np.stack([wind, np.roll(wind, n // 3)]), 0, rev=0.15, send='hall', human=0)
    # salt crackle: sparse tiny grains
    cr = np.zeros(n)
    for k in range(420):
        g = int(SR * orch.R.uniform(0.0006, 0.002))
        idx = int(orch.R.uniform(0, n - 8 * g))
        cr[idx:idx + 6 * g] += hp(noise(6 * g), 3000) * np.exp(-np.arange(6 * g) / g) * orch.R.uniform(0.2, 1.0) ** 2
    m.add(np.stack([cr, np.roll(cr, 7919)]) * 0.02, 0, rev=0.3, send='glass', human=0)
    # ---- contrabass pedal Eb1 (loop-long note) and hollow fifths
    m.add(drone_bass(hz(midi('Eb1')), m.sec(180), 0.38, attack=3.0, release=3.0), 0, rev=0.35, send='hall', human=0)
    fifths(m, 0, ['Eb'] * 6, 0.26)
    fifths(m, 6, A_ROOTS, 0.3)
    fifths(m, 14, B_ROOTS, 0.24)
    fifths(m, 22, A_ROOTS, 0.3)
    # ---- intro: one held voice tone far away
    line(m, mel("Bb4:10 Ab4:2 | Bb4:6", 15), lambda ln: voice_line(ln, sex='f', vowel='u', voices=2, attack=1.2, release=1.6, breath=0.09),
         vel=0.42, pan=-0.2, rev=0.6, send='glass')
    # ---- A: the lonely voice
    line(m, mel(SALT_V, 36), lambda ln: voice_line(ln, sex='f', vowel='o', vowel2='a', voices=2, attack=0.45, release=1.3),
         vel=0.8, pan=0.08, rev=0.5, send='glass')
    # ---- B: cellos in the low register, a voice held high above, a bell somewhere far off
    line(m, mel(SALT_LOW, 84), lambda ln: cello(ln, vib=0.004, bright=0.65, release=1.0, attack=0.3), vel=0.75, pan=0.12, rev=0.45, send='hall')
    line(m, mel("Bb4:24 | Ab4:12 Bb4:12", 84), lambda ln: voice_line(ln, sex='f', vowel='u', voices=3, attack=2.0, release=2.0, breath=0.1),
         vel=0.36, pan=-0.3, rev=0.65, send='glass')
    m.add(lp(cracked_bell(hz(midi('Eb3')), 0.3, 7.0, crack=0.6), 3000), 96, pan=-0.6, rev=0.9, dry=0.2, send='hall')
    # ---- A': voice again, a second voice a fourth below on the long notes, low harp on the dotted quarters
    line(m, mel(SALT_V, 132), lambda ln: voice_line(ln, sex='f', vowel='a', vowel2='o', voices=2, attack=0.45, release=1.3),
         vel=0.82, pan=0.05, rev=0.5, send='glass')
    line(m, mel("r:6 | F4:6 | r:6 | Gb4:6 | r:6 | Db4:6 | r:6 | Bb3:6", 132), lambda ln: voice_line(ln, sex='f', vowel='u', voices=2,
         attack=0.9, release=1.4, breath=0.08), vel=0.4, pan=-0.25, rev=0.55, send='glass')
    for i, r in enumerate(A_ROOTS):
        rm = midi(r + '2')
        if rm < midi('Bb1'):
            rm += 12
        b = (22 + i) * 6
        m.add(harp(hz(rm), m.sec(3), hv(0.38)), b, pan=-0.35, rev=0.45, send='hall')
        m.add(harp(hz(rm + 7), m.sec(3), hv(0.26)), b + 3, pan=-0.3, rev=0.45, send='hall')
    # dotted-quarter breath of the drum, far away, in the last part only
    for bar in range(22, 30):
        m.add(lp(frame_drum(70, hv(0.3)), 600), bar * 6, pan=0.0, rev=0.5, send='hall')
    return m.render()
