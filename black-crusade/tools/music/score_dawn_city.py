# 검은 성전 — dawn_city: "새벽도의 아침". G major 3/4, 96 bpm, 48 bars (loop 90 s), warm hall.
# A: wooden flute sings the Dawn City theme over lute arpeggios, soft strings and pizzicato bass, frame drum + shaker.
# B: E minor turn - violins take a new phrase over a hurdy-gurdy drone, the flute answers.
# A': violins + flute (octave) on the theme, harp and horn warmth, ends on a pickup back to A.
from motifs import *

TITLE = '새벽도의 아침'
BPM = 96

B_MEL = "B4:2 C5 | D5:2 B4 | A4 G4 F#4 | E4:3 | C5:2 D5 | E5:2 C5 | B4 A4 G4 | F#4:3 | " \
        "B4:2 C5 | D5:2 E5 | F#5 E5 D5 | E5:2 B4 | C5:2 B4 | A4 G4 A4 | B4:3 | A4:2 D4"
B_CH = "Em:3 | G:3 | D:3 | Em:3 | C:3 | C:3 | G:3 | D:3 | Em:3 | C:3 | D:3 | Em:3 | Am:3 | D:3 | G:3 | D:3"
A2_MEL = DAWN.rsplit('|', 1)[0] + '| G4:2 D4'


def render():
    m = Mix(BPM, 144, sends=('hall',), bar=3)
    A = chseq(DAWN_CH, 0)
    Bc = chseq(B_CH, 48)
    A2 = chseq(DAWN_CH, 96)
    allch = A + Bc + A2
    # lute arpeggios throughout (lighter in B)
    arp(m, A, lute, [0, 3, 4, 5, 6, 5], 0.5, octave=3, vel=0.55, pan=-0.3, rev=0.25)
    arp(m, Bc, lute, [0, None, 4, 5, None, 5], 0.5, octave=3, vel=0.45, pan=-0.3, rev=0.25)
    arp(m, A2, lute, [0, 3, 4, 5, 6, 5], 0.5, octave=3, vel=0.5, pan=-0.35, rev=0.25)
    # pizzicato bass on 1 (and 3 in A')
    bassline(m, A + Bc, lambda f, d, v: pizz(f, d, v, body='cello'), octave=2, vel=0.7, rev=0.2, pattern=[(0, 1, 0)])
    bassline(m, A2, lambda f, d, v: pizz(f, d, v, body='cello'), octave=2, vel=0.7, rev=0.2, pattern=[(0, 1, 0), (2, 1, 7)])
    # soft strings
    pad(m, A, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.6, release=0.8, body='viola', vib=0.003), 55, 67, nv=3, vel=0.26, rev=0.4)
    pad(m, Bc, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.5, release=0.8, body='cello'), 50, 64, nv=3, vel=0.3, rev=0.4)
    pad(m, A2, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.4, release=0.8), 57, 71, nv=3, vel=0.34, rev=0.4)
    # melodies
    line(m, mel("D4", -1) + mel(DAWN, 0), flute_line, vel=0.8, pan=0.12, rev=0.35)
    line(m, mel(B_MEL, 48), section_line, vel=0.7, pan=-0.12, rev=0.4, body='violin', legato_=1.03)
    line(m, mel("r:12 | E5:3 | G5:2 E5 | r:6 | r:12 | E5:2 D5 | F#5:2 E5 | D5:3 | r:3", 48), flute_line, vel=0.55, pan=0.25, rev=0.4)
    line(m, mel(A2_MEL, 96), section_line, vel=0.66, pan=-0.15, rev=0.4, body='violin', legato_=1.03)
    line(m, mel(A2_MEL, 96, oct_=1), flute_line, vel=0.5, pan=0.2, rev=0.4)
    # hurdy-gurdy drone in B (G2 + D3), wheel noise
    for b in (48, 72):
        m.add(hurdy(hz(43), m.sec(24) + 0.2, 0.4), b, pan=0.3, rev=0.3)
        m.add(hurdy(hz(50), m.sec(24) + 0.2, 0.3), b, pan=0.35, rev=0.3)
    # harp rolls + horn warmth in A'
    arp(m, A2, harp, [1, 2, 3, 4, 5, 6], 0.5, octave=4, vel=0.35, pan=0.4, rev=0.35)
    pad(m, chseq(DAWN_CH, 96)[8:], lambda f, d, v: brass(f, d, v, kind='horn', attack=0.3, release=0.6), 52, 62, nv=2, vel=0.3, rev=0.4)
    # the city's bell, far away (G), at the top of the loop and before A'
    for b, nm, v in ((0, 'G3', 0.45), (96, 'D3', 0.35)):
        m.add(lp(church_bell(hz(midi(nm)), v, 6.0), 4000), b, pan=-0.45, rev=0.8, dry=0.35)
    # light percussion: frame drum on 1, soft rim on 3, shaker on the off-eighths
    for bar in range(48):
        b = bar * 3
        m.add(frame_drum(120, hv(0.45 if bar % 2 == 0 else 0.35)), b, pan=0.1, rev=0.2)
        if bar >= 16:
            m.add(frame_drum(180, hv(0.22), rim=True), b + 2, pan=0.15, rev=0.2)
        for k in (0.5, 1.5, 2.5):
            m.add(shaker(hv(0.25 if bar < 16 else 0.3)), b + k, pan=0.35, rev=0.15)
    return m.render()
