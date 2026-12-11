# 검은 성전 — salt_lake: "염호 나루". D major with borrowed minor colours (Bb, Gm, C), 6/8 barcarolle (eighth = 138,
# dotted quarter = 46), 34 bars (loop ~89 s), hall + glass. The victorious company crossing the salt lake home - wide
# and bright, and already a little sad. The water laps once per dotted quarter (circular bed), a harp rocks the
# barcarolle, pizzicato cellos on the pulse, strings swelling and ebbing with each bar. A: a wooden flute sings the ferry
# song, which begins with the Dawn City's rising figure (1-2-3-5) and keeps leaning on the flattened sixth (Bb, Gm).
# B: the violins remember the city theme itself (its second half, in D, in quarter notes across the 6/8 - a lilt
# against the rocking) with a lute and a soft horn counter-line. C: the melancholy opens out - women's voices, the
# flute descending over Bm-G-Gm-D - and a two-bar turn brings the boat back to the top.
from motifs import *
from orch_ext import kanun

MELODY_GAIN = 1.2
TITLE = '염호 나루'
BPM = 138          # eighth notes
COMP = (-26, 1.5, 0.1, 0.5)
EQ = [(250, -1.5, 0.9), (4000, 2.0, 0.7), (9000, 1.5, 0.7)]

SL = "D5:2 E5:1 F#5:2 A5:1 | G5:3 F#5:2 E5:1 | D5:2 C#5:1 B4:2 A4:1 | B4:6 | D5:2 E5:1 F#5:2 A5:1 | B5:3 A5:2 G5:1 | " \
     "F#5:2 E5:1 D5:2 Bb4:1 | A4:6 | G5:2 F#5:1 E5:2 D5:1 | C#5:3 D5:2 E5:1 | F#5:2 G5:1 A5:2 F#5:1 | E5:6 | " \
     "D5:2 E5:1 F#5:2 A5:1 | G5:3 Bb5:2 A5:1 | F#5:2 E5:1 D5:2 C#5:1 | D5:6"
SL_CH = "D:6 | G:6 | Bm:6 | Em:3 G:3 | D:6 | Em:6 | D:3 Gm:3 | Asus4:3 A:3 | Em:6 | A:6 | D:6 | C:6 | D:6 | Gm:6 | D:3 A:3 | D:6"
CITY = "D5:4 E5:2 | F#5:4 A5:2 | B5:2 A5:2 G5:2 | F#5:4 D5:2 | G5:2 F#5:2 E5:2 | D5:2 C#5:2 B4:2 | A4:2 B4:2 C#5:2 | D5:6"   # Dawn 9-16
CITY_CH = "D:6 | D:6 | G:6 | D:6 | Em:6 | Bm:6 | A:6 | D:6"
HORN_C = "F#4:6 | A4:6 | G4:3 B4:3 | A4:6 | B4:3 G4:3 | F#4:3 D4:3 | E4:6 | F#4:6"
C_MEL = "F#5:6 | D5:3 B4:3 | Bb4:6 | A4:6 | G4:3 E5:3 | D5:6 | B4:6 | C#5:3 E5:3"
C_CH = "Bm:6 | G:6 | Gm:6 | D:6 | Em:3 A:3 | Bm:6 | G:6 | A:6"


def render():
    m = Mix(BPM, 204, sends=('hall', 'glass'), bar=6)
    n = m.L
    intro = chseq("D:6 | Dsus2:6", 0)
    A = chseq(SL_CH, 12)
    B = chseq(CITY_CH, 108)
    C = chseq(C_CH, 156)
    allc = intro + A + B + C

    # ---- the lake: a lap on every dotted quarter, a slow swell, a high salt-wind air (circular)
    lap = circ_band(n, 180, 1100, tilt=0.4) * np.maximum(0.05, circ_mod(n, [(68, 0.55), (3, 0.2), (7, 0.12)], 0.45)) ** 1.5
    hiss = circ_band(n, 2500, 8000) * np.maximum(0, circ_mod(n, [(5, 0.4), (13, 0.25)], 0.2))
    low = circ_band(n, 40, 160, tilt=0.4) * circ_mod(n, [(2, 0.3), (5, 0.15)], 0.8)
    bed = lap / (np.std(lap) + 1e-9) * 0.03 + hiss / (np.std(hiss) + 1e-9) * 0.006 + low / (np.std(low) + 1e-9) * 0.018
    m.add(np.stack([bed, np.roll(bed, n // 2)]), 0, rev=0.2, send='glass', human=0)

    # ---- the barcarolle: harp rocking in eighths (lute takes over in B), pizzicato on the dotted quarters
    rock = [0, 3, 4, 5, 4, 3]
    arp(m, intro + A, harp, rock, 1, octave=3, vel=0.42, pan=-0.3, rev=0.35, send='hall', accent=1.2)
    arp(m, B, lute, rock, 1, octave=3, vel=0.4, pan=-0.3, rev=0.3, send='hall', accent=1.2)
    arp(m, B, harp, [None, None, 6, None, None, 7], 1, octave=3, vel=0.28, pan=0.35, rev=0.4, send='hall')
    arp(m, C, harp, rock, 1, octave=3, vel=0.4, pan=-0.3, rev=0.4, send='hall', accent=1.2)
    bassline(m, A + B + C, lambda f, d, v: pizz(f, d, v, body='cello'), octave=2, vel=0.62, rev=0.25, send='hall',
             pattern=[(0, 3, 0), (3, 3, 7)])
    bassline(m, intro + C, lambda f, d, v: bowed(f, d, v, voices=3, attack=1.0, release=1.4, body='bass', bright=0.5), octave=1,
             vel=0.32, rev=0.35, send='hall')
    # kanun glints at the ends of the flute's long notes
    for b, chord_ in ((33, ('G6', 'D6', 'B5')), (57, ('A6', 'E6', 'C#6')), (81, ('G6', 'E6', 'C6')), (105, ('F#6', 'D6', 'A5')),
                      (177, ('A6', 'F#6', 'D6')), (189, ('F#6', 'D6', 'B5'))):
        for j, nm in enumerate(chord_):
            m.add(kanun(hz(midi(nm)), m.sec(1), hv(0.34)), b + j * 0.5, pan=0.4, rev=0.45, send='glass', human=0.003)

    # ---- strings: each chord swells and ebbs
    swellstr = lambda f, d, v: bowed(f, d, v, voices=3, attack=m.sec(2.5), release=1.6, body='viola', vib=0.0035, bright=0.7, swell=0.5)
    pad(m, intro + A, swellstr, 57, 71, nv=3, vel=0.22, rev=0.45, send='hall', tie=False)
    pad(m, B, swellstr, 57, 71, nv=3, vel=0.2, rev=0.45, send='hall', tie=False)
    pad(m, C, lambda f, d, v: bowed(f, d, v, voices=3, attack=m.sec(3), release=1.8, body='violin', vib=0.004, bright=0.75, swell=0.6),
        62, 76, nv=3, vel=0.25, rev=0.5, send='hall', tie=False)
    pad(m, C, lambda f, d, v: bowed(f, d, v, voices=3, attack=m.sec(3), release=1.8, body='cello', vib=0.003, bright=0.6, swell=0.5),
        47, 59, nv=2, vel=0.24, rev=0.45, send='hall', tie=False)

    # ---- A: the ferry song on the flute
    line(m, mel(SL, 12), lambda ln: flute_line(ln, breath=0.08, vib=0.0045), vel=0.8, pan=0.1, rev=0.4, send='hall')
    for b, nm, d in ((30, 'F#6', 6), (54, 'E6', 6), (90, 'A5', 6), (102, 'F#6', 6)):
        m.add(glass_harm(hz(midi(nm)), m.sec(d), 0.12, attack=1.0, release=2.0), b, pan=-0.4, rev=0.6, send='glass')

    # ---- B: the city theme across the 6/8 (violins), a horn counter-line, the flute's echo at the end
    line(m, mel(CITY, 108), section_line, vel=0.66, pan=-0.12, rev=0.45, send='hall', body='violin', legato_=1.02)
    line(m, mel(HORN_C, 108), horn_line, vel=0.5, pan=0.3, rev=0.5, send='hall')
    line(m, mel("r:36 | A5:3 C#6:3 | D6:6", 108), lambda ln: flute_line(ln, breath=0.08, vib=0.004), vel=0.5, pan=0.25,
         rev=0.45, send='glass')

    # ---- C: the melancholy opens - women's voices, the flute descending; the turn home
    line(m, mel(C_MEL, 156), lambda ln: flute_line(ln, breath=0.09, vib=0.0045), vel=0.78, pan=0.1, rev=0.45, send='hall')
    pad(m, C[:6], lambda f, d, v: choir(f, d, v, 'f', 'a', voices=6, attack=1.5, release=1.8), 62, 74, nv=3, vel=0.32, rev=0.6,
        send='glass', tie=False)
    line(m, mel(C_MEL, 156, oct_=-1)[:6], lambda ln: cello(ln, vib=0.005, bright=0.7, release=1.0, attack=0.4), vel=0.55, pan=0.25,
         rev=0.45, send='hall')
    m.add(lp(church_bell(hz(midi('D3')), 0.22, 6.0), 3500), 156, pan=-0.5, rev=0.85, send='hall', dry=0.3)
    m.add(cym_swell(m.sec(6), 0.25, lo=5000), 198, rev=0.5, send='glass')
    return m.render()
