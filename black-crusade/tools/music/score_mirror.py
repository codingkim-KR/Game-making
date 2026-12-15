# 검은 성전 — mirror: "경면회랑". Whole-tone / tritone around D, 60 bpm, 24 bars (loop 96 s), glass space.
# A 7-step whole-tone glass ostinato against 8th-note time (it never lines up), beating glass-harmonica tritones,
# reversed bells swelling into downbeats, a low D drone. The Holy Sword head is played together with its mirror
# inversion (up a fourth / down a fourth, in contrary motion); later the Karden motif surfaces in low glass under
# whispering voices - a foreshadowing.
from motifs import *

MELODY_GAIN = 1.25
TITLE = '경면회랑'
BPM = 60
COMP = (-24, 1.5, 0.1, 0.5)
EQ = [(250, -2, 1.0), (5000, 4, 0.7), (9000, 3, 0.7)]

HEAD = "D4:2 G4:2 | A4 B4 C5:2 | D5:1.5 C5:0.5 B4 G4 | A4:4"
WT = ['D5', 'E5', 'F#5', 'G#5', 'A#5', 'C6', 'G#5']


def inverted(nl, axis):
    return [(b, 2 * axis - mm, d) for b, mm, d in nl]


def render():
    m = Mix(BPM, 96, sends=('glass', 'hall'))
    # glass ostinato: 7-note cycle on 8ths
    for k in range(192):
        nm = WT[k % 7]
        v = 0.38 if k % 7 == 0 else 0.26
        x = glassbell(hz(midi(nm)), hv(v), 1.6, dec=0.9)
        m.add(x, k * 0.5, pan=(-0.6 if k % 2 == 0 else 0.6), rev=0.5, send='glass', human=0.004)
        if k % 7 in (0, 3):   # mirrored sparkle an octave up, opposite side
            m.add(glassbell(hz(midi(nm)) * 2, hv(v * 0.45), 1.2, dec=0.6), k * 0.5 + 0.25, pan=(0.7 if k % 2 == 0 else -0.7), rev=0.6, send='glass', human=0.004)
    # beating glass tritones (detuned pairs)
    pairs = [('D4', 'G#4'), ('C4', 'F#4'), ('E4', 'A#4'), ('D4', 'A4'), ('D4', 'G#4'), ('Bb3', 'E4')]
    for i, (a, b_) in enumerate(pairs * 2):
        b = i * 8
        if b >= 96:
            break
        for nm, det in ((a, 1.0), (a, 1.004), (b_, 1.0), (b_, 0.996)):
            m.add(glass_harm(hz(midi(nm)) * det, m.sec(8.5), 0.3, attack=2.0, release=2.0), b, pan=orch.R.uniform(-0.7, 0.7), rev=0.6, send='glass')
    # reversed bells swelling into every 4th bar
    for b in (16, 32, 48, 64, 80, 96):
        x = tubular(hz(midi('D5') if b % 32 else midi('G#4')), 0.5, 3.0)[::-1]
        x = x[-int(SR * 3.0):]
        m.add(x * np.linspace(0.2, 1, len(x)), b - 3.0 / m.spb, pan=0.0, rev=0.5, send='glass', human=0)
    # low drone with a slow tritone shadow
    m.add(drone_bass(hz(midi('D1')), m.sec(96), 0.45, attack=3.0, release=3.0), 0, rev=0.4, send='hall', human=0)
    for b in (24, 72):
        m.add(drone_bass(hz(midi('G#1')), m.sec(16), 0.3, attack=4.0, release=3.0), b, rev=0.4, send='hall')
    # mirror pair: Holy Sword head (glass, up) + inversion (violas, down) in contrary motion
    up = mel(HEAD, 32, oct_=1)
    dn = inverted(mel(HEAD, 32), midi('D4'))
    line(m, up, lambda ln: glass_line(ln), vel=0.8, pan=0.3, rev=0.6, send='glass')
    line(m, dn, section_line, vel=0.55, pan=-0.3, rev=0.55, send='glass', body='viola', attack=0.4, release=0.9)
    up2 = mel(HEAD, 48, oct_=0, transpose=1)
    dn2 = inverted(mel(HEAD, 48, transpose=1), 69)
    line(m, up2, section_line, vel=0.5, pan=0.3, rev=0.55, send='glass', body='violin', attack=0.4, release=0.9)
    line(m, dn2, lambda ln: glass_line(ln), vel=0.7, pan=-0.3, rev=0.6, send='glass')
    # Karden surfaces under whispering voices
    line(m, mel("C4:2 Eb4 D4 | Db4:3 C4 | Bb3:2 Ab3 G3 | C4:4", 64, oct_=-1), lambda ln: glass_line(ln), vel=0.9, pan=0.0, rev=0.6, send='glass')
    pad(m, chseq("Cm:8 | Db:8 | Gb:8 | Cm:8", 64), lambda f, d, v: choir(f, d, v, 'f', 'u', voices=6, attack=2.5, release=2.5, breath=0.25),
        60, 72, nv=3, vel=0.28, rev=0.7, send='glass')
    # high strings, very soft, sliding a semitone
    for b, a_, b2 in ((8, 'A5', 'G#5'), (40, 'F#5', 'G5'), (88, 'A5', 'A#5')):
        m.add(bowed(hz(midi(a_)), m.sec(6), 0.15, voices=3, attack=2.0, release=2.0, kind='soft', vib=0.002, bright=0.6), b, pan=0.5, rev=0.6, send='glass')
    return m.render()


def glass_line(ln):
    out = None
    for t0, d, mm, v in ln:
        x = glass_harm(hz(mm), d, v, attack=0.25, release=1.2)
        n = int(SR * t0) + len(x)
        if out is None or len(out) < n:
            o2 = np.zeros(n)
            if out is not None:
                o2[:len(out)] = out
            out = o2
        out[int(SR * t0):int(SR * t0) + len(x)] += x
    return out
