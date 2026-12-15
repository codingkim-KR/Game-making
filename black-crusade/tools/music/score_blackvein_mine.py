# 검은 성전 — blackvein_mine: "흑맥광산". C minor (phrygian Db in the deep part), 80 bpm 4/4, 32 bars (loop 96 s),
# stone + cathedral (long shafts). The black-vein mine under the Red Furnace: calm, but never safe. A loop-long low drone
# and the breath of the shafts; water dripping all around (some drops land on notes of the scale, one keeps a slow
# three-beat clock); picks and a hammer working somewhere far off. A: a marimba ostinato (C . G . Eb D . . | . G .
# C . Bb; a bass bar shadows it) fitted to each chord, low strings barely moving. B: a solo cello sings a lament that opens with a rising minor
# sixth; glassy harmonics over it. C: deeper - the strings sink to Db (phrygian), the workers' chant of the furnace
# comes whispered up a shaft, a cart rumbles past. A': the marimba with a celesta shadow, thinning back to the drips.
from motifs import *
from orch_ext import marimba, drip, rumble, celesta, cluster
from score_furnace_keep import CHANT

MELODY_GAIN = 1.15
TITLE = '흑맥광산'
BPM = 80
COMP = (-26, 1.6, 0.1, 0.5)
EQ = [(60, -2, 0.7), (150, -2.0, 0.8), (3500, 2.0, 0.8)]

OST = [(0, 48), (1.5, 43), (2.5, 51), (3, 50), (5, 43), (6, 48), (7, 46)]       # two bars: C3 G2 Eb3 D3 | G2 C3 Bb2
LAMENT = "G3:2 Eb4:2 | D4:3 C4:1 | Bb3:2 C4:1 Ab3:1 | G3:4 | Ab3:2 F4:2 | Eb4:3 D4:1 | C4:2 B3:1 D4:1 | C4:4"
LAMENT_CH = "Cm:4 | Bb:4 | Ab:4 | Cm:4 | Fm:4 | Eb:4 | G:4 | Cm:4"
MINOR = {0, 2, 3, 5, 7, 8, 10}
SCALE = {'G': {0, 2, 3, 5, 7, 8, 11}, 'Db': {0, 1, 3, 5, 7, 8, 10}, 'Bbm': {0, 1, 3, 5, 7, 8, 10}}


def fit(mm, pcs_):
    if mm % 12 in pcs_:
        return mm
    for d in (-1, 1, -2, 2):
        if (mm + d) % 12 in pcs_:
            return mm + d
    return mm


def mallets(m, chs, vel=0.55, oct_=0, fn=None, pan=-0.2, gain=1.0, send='stone', hard=0.45):
    """the two-bar ostinato, each note fitted to the scale of the chord it falls on"""
    fn = fn or (lambda f, d, v: marimba(f, d, v, hard=hard))
    start = chs[0][0]
    end = chs[-1][0] + chs[-1][2]
    b = start
    while b < end - 1e-6:
        for off, mm in OST:
            t = b + off
            if t >= end - 1e-6:
                continue
            sym = [s for bb, s, d in chs if bb <= t + 1e-6][-1]
            pcs_ = SCALE.get(sym, MINOR)
            x = fn(hz(fit(mm, pcs_) + 12 * oct_), m.sec(1.0), hv(vel * (1.15 if off in (0, 6) else 1.0)))
            m.add(x, t, pan=pan + orch.R.uniform(-0.06, 0.06), gain=gain, rev=0.3, send=send, human=0.008)
        b += 8


def render():
    m = Mix(BPM, 128, sends=('stone', 'cathedral'))
    n = m.L
    intro = chseq("Cm:16", 0)
    A = chseq("Cm:8 | Ab:8 | Fm:8 | Cm:4 G:4", 16)
    B = chseq(LAMENT_CH, 48)
    C = chseq("Db:8 | Cm:8 | Db:8 | Bbm:4 G:4", 80)
    A2 = chseq("Cm:8 | Ab:4 Cm:4", 112)
    soft = lambda f, d, v: bowed(f, d, v, voices=3, attack=2.0, release=2.0, body='cello', kind='soft', bright=0.5, vib=0.0015)

    # ---- the deep: drones and the breath of the shafts (all loop-long / circular)
    m.add(drone_bass(hz(midi('C1')), m.sec(128), 0.27, attack=4.0, release=4.0), 0, rev=0.35, send='cathedral', human=0)
    m.add(drone_bass(hz(midi('G1')), m.sec(128), 0.12, attack=4.0, release=4.0), 0, rev=0.35, send='cathedral', human=0)
    air = circ_band(n, 35, 200, tilt=0.5) * circ_mod(n, [(3, 0.35), (7, 0.2), (2, 0.25)], 0.8)
    air2 = circ_band(n, 250, 1100, tilt=0.3) * np.maximum(0, circ_mod(n, [(5, 0.5), (11, 0.3), (17, 0.15)], 0.25))
    bed = air / (np.std(air) + 1e-9) * 0.032 + air2 / (np.std(air2) + 1e-9) * 0.012
    m.add(np.stack([bed, np.roll(bed, n // 3)]), 0, rev=0.25, send='cathedral', human=0)

    # ---- water: scattered drops (some on scale notes), and one slow clock of a drop every three beats
    notes_ = ['C6', 'Eb6', 'G6', 'Bb5', 'D6', 'F6', 'G5', 'C7']
    for i in range(64):
        t = orch.R.uniform(0, 128)
        if orch.R.random() < 0.55:
            f, rise, dec = hz(midi(notes_[int(orch.R.uniform(0, len(notes_)))])), orch.R.uniform(0.02, 0.06), 0.05
        else:
            f, rise, dec = orch.R.uniform(900, 2400), orch.R.uniform(0.6, 1.6), 0.028
        m.add(drip(f, hv(0.42, 0.3), rise=rise, dec=dec), t, pan=orch.R.uniform(-0.85, 0.85), rev=0.55, send='cathedral', dry=0.7, human=0)
    for k in range(43):
        m.add(drip(hz(midi('G6')), hv(0.3, 0.12), rise=0.03, dec=0.05), k * 3 + 0.5, pan=0.62, rev=0.5, send='cathedral', dry=0.6, human=0.01)

    # ---- far off: picks in pairs, a hammer that keeps working through B, one cart
    for b in (6, 13.5, 27, 38.5, 57, 70.5, 93, 101.5, 118, 124.5):
        for j in range(2 + int(orch.R.random() < 0.4)):
            x = lp(metal(orch.R.uniform(2100, 2600), 0.5, 0.6, decay=0.08, ratios=(1, 1.47, 2.3, 3.2), amps=[1, 0.5, 0.35, 0.2],
                         strike=0.7), 2600)
            m.add(x, b + j * 0.62, pan=orch.R.uniform(-0.7, 0.7), gain=0.5, rev=0.75, send='cathedral', dry=0.35)
    for bar in range(12, 20):
        m.add(lp(anvil(1175, hv(0.3), 1.3), 1600), bar * 4 + 0.02, pan=-0.6, gain=0.55, rev=0.8, send='cathedral', dry=0.3)
    m.add(rumble(m.sec(7), 0.55, 30, 180), 86, pan=0.4, rev=0.5, send='cathedral')
    for k in range(14):
        m.add(lp(metal(orch.R.uniform(500, 900), 0.3, 0.3, decay=0.05, strike=0.5), 1500), 87 + k * 0.38 + orch.R.uniform(0, 0.08),
              pan=0.5 - 0.06 * k, gain=0.5, rev=0.6, send='cathedral', dry=0.4)
    m.add(boom(0.35, 60, 28, 2.5), 100, rev=0.6, send='cathedral', gain=0.7)

    # ---- the mallet ostinato (bass marimba), low strings
    mallets(m, A, 0.5, oct_=1)
    mallets(m, B, 0.44)                                                          # low under the cello's lament
    mallets(m, C[2:], 0.4, oct_=1)
    mallets(m, A2, 0.48, oct_=1)
    mallets(m, A + C[2:] + A2, 0.2, pan=-0.3, hard=0.3)                         # a soft bass-bar shadow an octave down
    mallets(m, A2, 0.16, oct_=2, fn=lambda f, d, v: celesta(f, d, v, dec=1.6), pan=0.35, send='cathedral')
    mallets(m, B[4:], 0.13, oct_=2, fn=lambda f, d, v: celesta(f, d, v, dec=1.6), pan=0.35, send='cathedral')
    pad(m, intro + A, soft, 46, 58, nv=3, vel=0.2, rev=0.45, send='cathedral')
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=1.2, release=1.5, body='viola', kind='soft', bright=0.55, vib=0.002), 51, 63,
        nv=3, vel=0.18, rev=0.45, send='cathedral')
    bassline(m, A + B + A2, lambda f, d, v: pizz(f, d, v, body='bass'), octave=1, vel=0.42, rev=0.3, send='stone', pattern=[(0, 2, 0)])

    # ---- B: the cello's lament, harmonics above it
    line(m, mel("G2", 47) + mel(LAMENT, 48), lambda ln: cello(ln, vib=0.0055, bright=0.75, release=1.0, attack=0.25), vel=0.8, pan=0.12,
         rev=0.4, send='cathedral')
    for b, nm, d in ((48, 'G5', 8), (56, 'F5', 8), (64, 'C6', 8), (72, 'B5', 4), (76, 'C6', 4)):
        m.add(glass_harm(hz(midi(nm)), m.sec(d), 0.12, attack=1.5, release=2.0), b, pan=-0.35, rev=0.6, send='cathedral')

    # ---- C: deeper - phrygian Db in the strings, the chant whispered up a shaft
    cluster(m, 80, [37, 44, 49, 53], 8, vel=0.16, body='cello', rev=0.5, send='cathedral', attack=3.0, release=2.0, bright=0.5, kind='soft')
    cluster(m, 96, [37, 44, 49, 53], 8, vel=0.16, body='cello', rev=0.5, send='cathedral', attack=3.0, release=2.0, bright=0.5, kind='soft')
    pad(m, chseq("Cm:8", 88) + chseq("Bbm:4 G:4", 104), soft, 46, 58, nv=3, vel=0.2, rev=0.45, send='cathedral')
    def whisper(nl, vel):
        ln, b0 = to_line(nl, m.spb, vel)
        return choir_line(ln, sex='m', vowel='u', voices=7, breath=0.3, attack=0.4), b0
    x, b0 = whisper(mel(CHANT, 80, transpose=-7)[:8], 0.6)
    m.add(lp(x, 1400), b0, pan=-0.3, gain=0.9, rev=0.75, send='cathedral', dry=0.45)
    m.add(lp(x, 900), b0 + 3, pan=0.45, gain=0.35, rev=0.8, send='cathedral', dry=0.3)          # its echo down another shaft
    x, b0 = whisper([(b - 16, mm, d) for b, mm, d in mel(CHANT, 96, transpose=-7)[8:]], 0.55)
    m.add(lp(x, 1300), b0, pan=0.3, gain=0.85, rev=0.75, send='cathedral', dry=0.45)
    line(m, mel("r:4 | Db4:4 | C4:4 | r:4 | r:4 | Db4:4 | C4:2 Bb3:2 | B3:4", 80), lambda ln: cello(ln, vib=0.005, bright=0.6, release=1.2,
         attack=0.4), vel=0.55, pan=0.2, rev=0.45, send='cathedral')
    return m.render()
