# 검은 성전 — archive: "계승원". Hexatonic (C Eb E G Ab B - the grail cycle's own scale), 72 bpm 4/4, 24 bars (loop 80 s),
# glass + room. The succession archive, where the cycle is written down. A clockwork: celesta 16ths running a 7-note
# cell over the hexatonic set against the 4/4 grid (it only realigns every 7 beats), an escapement tick-tock on the
# 8ths, a seal-stamp every eight bars. Under it, low string clusters that follow the grail cycle at half speed; above
# it, the grail chorale itself in glass harmonica, twice as slow, doubled faintly by a music box. Nothing breathes.
from motifs import *
from orch_ext import celesta, music_box, clock_tick, woodblock, cluster

MELODY_GAIN = 1.0
TITLE = '계승원'
BPM = 72
COMP = (-25, 1.5, 0.1, 0.5)
EQ = [(200, -1.5, 0.9), (420, -1.5, 1.0), (5000, 4, 0.7), (9500, 3, 0.7)]

CELL = ['C6', 'B5', 'G5', 'Ab5', 'E5', 'Eb5', 'G5']
CELL_LOW = ['E5', 'Eb5', 'C5', 'B4', 'Ab4', 'G4', 'B4']


def render():
    m = Mix(BPM, 96, sends=('glass', 'room'))
    # ---- celesta mechanism: 7-note cell on 16ths (accent every 7th, not every beat)
    for k in range(96 * 4):
        b = k * 0.25
        cell = CELL_LOW if 48 <= b < 80 else CELL
        nm = cell[k % 7]
        v = 0.36 if k % 7 == 0 else 0.22
        if b < 8:
            v *= 0.4 + 0.6 * b / 8
        m.add(celesta(hz(midi(nm)), 0.2, hv(v, 0.04), dec=0.7), b, pan=(-0.45 if (k // 7) % 2 else 0.45), rev=0.35, send='glass', human=0.0)
    # ---- escapement: tick on the beat, tock on the off-beat; a seal-stamp every eight bars
    for k in range(96 * 2):
        m.add(clock_tick(0.4 if k % 2 == 0 else 0.28, 2300, tock=(k % 2 == 1)), k * 0.5, pan=0.15, rev=0.12, send='room', human=0.0)
    for b in (0, 32, 64):
        m.add(woodblock(0.45, 420), b, pan=-0.1, rev=0.3, send='room')
        m.add(lp(membrane(70, 0.5, decay=0.15, slap=0.2, glide=0.1, length=0.8, dark=0.6), 800), b, rev=0.3, send='room')
    # ---- low string clusters on the grail cycle at half speed (root, fifth, b9 above, third)
    roots = [('Ab1', 4), ('Ab1', 3), ('E2', 4), ('E2', 3), ('C2', 4), ('C2', 3), ('Ab1', 4), ('Ab1', 4)]
    for i, (nm, third) in enumerate(roots):
        r = midi(nm)
        if r < 36:
            r += 12
        cluster(m, 16 + i * 8, [r, r + 7, r + 13, r + 12 + third], 8.6, vel=0.16, body='cello', rev=0.45, send='glass', attack=2.0,
                release=2.5, bright=0.5)
    for b, nm in ((0, 'Ab2'), (80, 'Ab2')):
        cluster(m, b, [midi(nm), midi(nm) + 1, midi(nm) + 7], 16.6, vel=0.13, body='cello', rev=0.45, send='glass',
                attack=2.5, release=2.5, bright=0.45)
    # ---- the grail chorale in glass, twice as slow, a music box doubling it an octave up (very faint)
    slow = [(16 + b * 2, mm, d * 2) for b, mm, d in mel(GRAIL, 0)]
    for i, (b, mm, d) in enumerate(slow):
        m.add(glass_harm(hz(mm), m.sec(d) * 1.02, 0.34, attack=0.5, release=1.6), b, pan=0.2, rev=0.55, send='glass')
        m.add(music_box(hz(mm + 12), 1.0, 0.2), b, pan=-0.3, rev=0.5, send='glass')
    return m.render()
