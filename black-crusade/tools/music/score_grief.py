# 검은 성전 — grief: "애도". A minor, 56 bpm, 24 bars (loop ~103 s), chapel.
# The grief motif (A-G-F-E, falling tetrachord) opens alone on solo cello over a low A pedal; the cello's lament
# grows from it (half cadence on E), the violins take the melody an octave higher while the cello sings a
# counter-line in long notes and the phrase finally resolves to A; a last motif + distant bell, back to the pedal.
from motifs import *

TITLE = '애도'
BPM = 56
COMP = (-26, 1.6, 0.1, 0.5)

MEL = "A3:1.5 G3:0.5 F3 E3 | D3:2 E3:2 | C4:1.5 B3:0.5 A3 G#3 | A3:4 | E4:1.5 D4:0.5 C4 B3 | A3:2 B3 C4 | D4:1.5 C4:0.5 B3 A3 | G#3:4"
MELCH = "Am:4 | Dm:2 E:2 | Am:2 E:2 | Am:4 | Am:2 G:2 | F:2 Am:2 | Dm:2 E7:2 | E:4"
MEL2 = MEL.rsplit('|', 1)[0] + '| A3:4'
CH2 = MELCH.rsplit('|', 1)[0] + '| Am:4'
COUNTER = "E3:4 | F3:2 E3:2 | E3:2 D3:2 | C3:4 | C3:2 B2:2 | A2:4 | F3:2 E3:2 | A2:4"


def render():
    m = Mix(BPM, 96, sends=('chapel',))
    sb = lambda f, d, v: bowed(f, d, v, voices=3, attack=1.0, release=1.5, body='viola', vib=0.0025, bright=0.7)
    intro = chseq("Am:4 | Am:4 | Fmaj7:4 | E:4", 0) if 'maj7' in CHORDS else chseq("Am:4 | Am:4 | F:4 | E:4", 0)
    A = chseq(MELCH, 16)
    B = chseq(CH2, 48)
    coda = chseq("Am:4 | F:4 | Dm:2 E:2 | Am:4", 80)
    # contrabass pedal / roots, very soft
    bassline(m, intro + A + B + coda, lambda f, d, v: drone_bass(f, d, v, attack=1.2, release=1.5), octave=1, vel=0.45, rev=0.4)
    # pads
    pad(m, intro, sb, 52, 64, nv=3, vel=0.22, rev=0.5)
    pad(m, A, sb, 52, 66, nv=3, vel=0.26, rev=0.5)
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.8, release=1.4, body='cello', vib=0.003), 48, 62, nv=3, vel=0.3, rev=0.5)
    pad(m, coda, sb, 52, 64, nv=3, vel=0.22, rev=0.5)
    # high violin harmonic shimmer (soft, glassy)
    for b, nm, d in ((0, 'E5', 8), (8, 'C5', 8), (80, 'E5', 8), (88, 'E5', 8)):
        m.add(bowed(hz(midi(nm)), m.sec(d), 0.16, voices=3, attack=2.0, release=2.0, kind='soft', vib=0.002), b, pan=0.35, rev=0.7)
    # the grief motif alone, then the lament
    line(m, mel("A3:1.5 G3:0.5 F3 E3 | r:4 | A3:1.5 G3:0.5 F3 E3 | E3:4", 0), cello, vel=0.6, pan=0.1, rev=0.45, release=1.0, attack=0.25)
    line(m, mel(MEL, 16), cello, vel=0.8, pan=0.1, rev=0.45, release=0.9, attack=0.2)
    line(m, mel(MEL2, 48, oct_=1), section_line, vel=0.6, pan=-0.15, rev=0.5, body='violin', attack=0.35, release=0.9, legato_=1.03)
    line(m, mel(COUNTER, 48), cello, vel=0.65, pan=0.2, rev=0.45, release=1.0, attack=0.3)
    line(m, mel("A4:1.5 G4:0.5 F4 E4 | r:4 | D4:2 E4:2 | E4:4", 80), section_line, vel=0.42, pan=-0.2, rev=0.55, body='violin', attack=0.5)
    line(m, mel("r:4 | A3:1.5 G3:0.5 F3 E3 | F3:2 G#3:2 | A3:4", 80), cello, vel=0.6, pan=0.1, rev=0.45, release=1.2, attack=0.25)
    # distant bell
    m.add(tubular(hz(midi('A3')), 0.28, 5.0), 0, pan=-0.4, rev=0.85, gain=0.8)
    m.add(tubular(hz(midi('E3')), 0.2, 5.0), 88, pan=-0.4, rev=0.85, gain=0.8)
    m.add(timp(hz(45), 0.25), 48, rev=0.6)
    return m.render()
