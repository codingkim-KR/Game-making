# 검은 성전 — ruins: "잔세의 폐허". C minor (no pulse), 42 bpm, 16 bars (loop ~91 s), cathedral + glass.
# The ruins of Erne's kingdom thirty years on. Over a loop-long C/G drone, wind and a faint string cluster, pieces of
# the old score come back broken and far away, each one stopping before it ends and echoing off the stones: the
# horns' siege lament from the Grey Gate, the forge-workers' chant of the Red Furnace (a whispering male choir),
# anvils and a bellows breath with nobody at the forge, bells that are out of tune with themselves, and at last the
# head of the Holy Sword in glass, as the Grey Gate once sang it in C.
from motifs import *
from orch_ext import cracked_bell, bell_detuned, cluster

MELODY_GAIN = 1.0
TITLE = '잔세의 폐허'
BPM = 42
COMP = (-26, 1.6, 0.1, 0.6)
EQ = [(60, -3, 0.7), (300, -2, 0.9), (3000, 3, 0.8), (7000, 3, 0.7)]


def echoed(m, x, beat, pan=0.0, rev=0.6, send='cathedral', gain=1.0, taps=((0.75, 0.42, 2500), (1.5, 0.22, 1800), (2.25, 0.1, 1200))):
    """a phrase and its echoes off the ruins: each tap later, quieter, darker, from the other side"""
    m.add(x, beat, pan=pan, rev=rev, send=send, gain=gain, human=0)
    for i, (d, g, fc) in enumerate(taps):
        m.add(lp(x, fc), beat + d, pan=-pan * (1 if i % 2 == 0 else -1) * 0.8, rev=rev, send=send, gain=gain * g, human=0)


def phrase(m, s, start, fn, vel, **kw):
    nl = mel(s, start)
    ln, b0 = to_line(nl, m.spb, vel)
    return fn(ln, **kw), b0


def render():
    m = Mix(BPM, 64, sends=('cathedral', 'glass'))
    n = m.L
    # ---- drones: C1 + G1 (loop-long), wind, a faint cluster
    m.add(drone_bass(hz(midi('C1')), m.sec(64), 0.22, attack=4.0, release=4.0), 0, rev=0.4, human=0)
    m.add(drone_bass(hz(midi('G1')), m.sec(64), 0.12, attack=4.0, release=4.0), 0, rev=0.4, human=0)
    w = circ_band(n, 200, 1200, tilt=0.3) * circ_mod(n, [(4, 0.4), (9, 0.3), (15, 0.15)], 0.7)
    w += circ_band(n, 1500, 6000) * np.maximum(0, circ_mod(n, [(6, 0.5), (11, 0.3)], 0.15)) * 0.35
    w = w / (np.std(w) + 1e-9) * 0.035
    m.add(np.stack([w, np.roll(w, n // 2)]), 0, rev=0.2, send='glass', human=0)
    for b, ch in ((0, [48, 49, 55]), (24, [47, 48, 53]), (40, [48, 51, 54])):
        cluster(m, b, ch, 20, vel=0.11, body='cello', rev=0.6, attack=4.0, release=4.0, bright=0.5, kind='soft')
    # ---- bells, out of tune with themselves
    m.add(lp(cracked_bell(hz(midi('C3')), 0.55, 8.0, crack=0.6, detune=-20), 3500), 0, pan=-0.3, rev=0.8, dry=0.4)
    m.add(lp(bell_detuned(hz(midi('Eb4')), 0.3, 5.0, cents=-35), 4000), 30, pan=0.5, rev=0.8, dry=0.4)
    m.add(lp(cracked_bell(hz(midi('G2')), 0.45, 8.0, crack=0.8, detune=25), 3000), 52, pan=0.35, rev=0.85, dry=0.35)
    m.add(lp(bell_detuned(hz(midi('Ab3')), 0.25, 5.0, cents=40), 3500), 60, pan=-0.5, rev=0.85, dry=0.3)
    # ---- the Grey Gate's lament, broken (horn, far away)
    x, b0 = phrase(m, "G3:1 C4:2 D4:1 | Eb4:3", 4, horn_line, 0.65)
    echoed(m, lp(x, 2200), b0, pan=0.35, gain=1.2)
    x, b0 = phrase(m, "C4:2 Bb3:1 Ab3:1 | G3:3", 34, horn_line, 0.55)
    echoed(m, lp(x, 1900), b0, pan=-0.35, gain=1.1)
    # ---- the forge-workers' chant, whispered
    x, b0 = phrase(m, "G3 G3 Bb3 C4 | D4:2 C4:2 | Bb3 A3 G3", 17, choir_line, 0.55, sex='m', vowel='u', voices=7, breath=0.35, attack=0.4)
    echoed(m, x, b0, pan=0.1, rev=0.7, gain=0.85)
    # ---- nobody at the forge: anvils, a bellows breath
    for b, f, v in ((14, 1180, 0.32), (14.75, 1560, 0.16), (15, 1560, 0.18), (57, 1180, 0.26), (57.75, 1560, 0.14)):
        echoed(m, lp(anvil(f * 0.94, v, 1.4), 2800), b, pan=0.55, rev=0.8, gain=0.8)
    m.add(bellows(m.sec(2.2), 0.35, 300), 58.2, pan=-0.5, rev=0.6)
    # ---- the Holy Sword head in glass, as the Grey Gate sang it in C - out of tune, unfinished
    for i, (b, nm, d) in enumerate(((44, 'C5', 2), (46, 'F5', 2), (48, 'G5', 1), (49, 'A5', 1), (50, 'Bb5', 2.5))):
        x = glass_harm(hz(midi(nm)) * (1 + 0.008 * math.sin(i * 2.3)), m.sec(d) * 1.1, 0.26 - 0.02 * i, attack=0.35, release=1.8)
        echoed(m, x, b, pan=0.25, rev=0.7, send='glass', gain=0.9, taps=((1.0, 0.35, 5000), (2.0, 0.15, 3500)))
    # ---- a ghost of a choir chord under the glass
    pad(m, chseq("Fm:8 | Cm:8", 44), lambda f, d, v: choir(f, d, v, 'f', 'u', voices=6, attack=3.0, release=3.0, breath=0.2), 60, 72,
        nv=3, vel=0.2, rev=0.75, send='glass')
    return m.render()
