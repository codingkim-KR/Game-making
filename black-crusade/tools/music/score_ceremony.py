# 검은 성전 — ceremony: "성검 수여식". D major/mixolydian, 72 bpm, 32 bars (loop ~107 s), cathedral.
# Organ intro with a peal of tubular bells and a trumpet call; the organ states the Holy Sword theme in major
# (mixolydian C natural, then C# and a rise to F#), the choir takes it with timpani, brass + strings + choir crown
# the B phrase with church bells, plagal "amen" cadence back into the bells of the intro.
from motifs import *

MELODY_GAIN = 1.25
TITLE = '성검 수여식'
BPM = 72
EQ = [(4000, 1.5, 0.7)]

CER = "D4:2 G4:2 | A4 B4 C5:2 | D5:1.5 C5:0.5 B4 G4 | A4:4 | D4:2 G4:2 | A4 B4 C#5:2 | B4:1.5 C#5:0.5 D5 E5 | F#5:4"
CER_CH = "D:2 G:2 | F:2 C:2 | G:4 | Asus4:2 A:2 | D:2 G:2 | F#m:2 A:2 | G:2 A:2 | D:4"
CB = "F#4:2 A4:2 | D5:2 C#5:2 | B4:2 A4 G4 | A4:4 | B4:2 D5:2 | G5:2 F#5:2 | E5:2 D5 C#5 | D5:4"
CB_CH = "D:4 | Bm:2 F#m:2 | G:2 Em:2 | A:4 | G:2 Bm:2 | G:2 D:2 | A:2 A7:2 | D:4"


def render():
    m = Mix(BPM, 128, sends=('cathedral',))
    og = lambda f, d, v: organ(f, d, v, reg='organ_full')
    intro = chseq("D:4 | G:4 | D:4 | Asus4:2 A:2", 0)
    A = chseq(CER_CH, 16)
    B = chseq(CER_CH, 48)
    C = chseq(CB_CH, 80)
    coda = chseq("G:4 | D:4 | G:2 A:2 | D:4", 112)
    allc = intro + A + B + C + coda
    # organ: manual chords + pedal
    pad(m, intro + coda, og, 54, 71, nv=4, vel=0.6, rev=0.45, overlap=0.02)
    pad(m, A, og, 54, 71, nv=4, vel=0.75, rev=0.45, overlap=0.02)
    pad(m, B + C, lambda f, d, v: organ(f, d, v, reg='organ_soft'), 54, 71, nv=4, vel=0.5, rev=0.45, overlap=0.02)
    bassline(m, allc, lambda f, d, v: organ(f, d, v, reg='organ_soft'), octave=1, vel=0.65, rev=0.4, overlap=0.02)
    # organ melody (A), choir melody (B), brass + strings + choir (C)
    each(m, mel(CER, 16, oct_=0), lambda f, d, v: organ(f * 2, d, v, reg='organ_reed'), vel=0.8, rev=0.45, legato_=0.97)
    line(m, mel(CER, 16, oct_=-1), horn_line, vel=0.55, pan=0.2, rev=0.45)
    line(m, mel(CER, 48), choir_line, vel=0.9, pan=0.15, rev=0.5, sex='f', vowel='a')
    line(m, mel(CER, 48, oct_=-1), choir_line, vel=0.75, pan=-0.15, rev=0.5, sex='m', vowel='a')
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.4, release=0.8, body='viola'), 55, 69, nv=3, vel=0.3, rev=0.45)
    line(m, mel(CB, 80), horn_line, vel=0.85, pan=0.15, rev=0.45, kind='trumpet')
    line(m, mel(CB, 80, oct_=-1), horn_line, vel=0.75, pan=0.25, rev=0.45, kind='horn')
    line(m, mel(CB, 80, oct_=1), section_line, vel=0.55, pan=-0.2, rev=0.45, body='violin')
    pad(m, C, lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.4, release=0.9), 50, 64, nv=3, vel=0.5, rev=0.5)
    pad(m, C, lambda f, d, v: choir(f, d, v, 'f', 'a', voices=6, attack=0.4, release=0.9), 64, 76, nv=2, vel=0.4, rev=0.5)
    pad(m, C, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.08, release=0.5), 47, 60, nv=3, vel=0.5, rev=0.4)
    bassline(m, C, lambda f, d, v: bowed(f, d, v, voices=3, body='cello', attack=0.06, release=0.4), octave=2, vel=0.6, rev=0.35,
             pattern=[(0, 2, 0), (2, 2, 0)])
    # trumpet call in the intro and coda: D5 . F#5 A5 . D6
    for b0 in (2, 114):
        for off, nm, d in ((0, 'A4', 0.75), (0.75, 'A4', 0.25), (1, 'D5', 1), (2, 'F#5', 0.75), (2.75, 'F#5', 0.25), (3, 'A5', 2)):
            m.add(brass(hz(midi(nm)), m.sec(d * 0.9), hv(0.65), kind='trumpet', voices=2, attack=0.02, release=0.3, sfz=0.3), b0 + off, pan=0.3, rev=0.45)
    # bells: peal (descending D major scale, change ringing) + big bell
    peal = ['D5', 'C#5', 'B4', 'A4', 'G4', 'F#4', 'E4', 'D4']
    for rnd, b0 in enumerate((0, 112)):
        for k in range(16):
            nm = peal[(k + (k // 8) * 2) % 8]
            m.add(tubular(hz(midi(nm)), hv(0.42), 4.0), b0 + k * 0.5, pan=-0.35 + 0.1 * (k % 3), rev=0.6, human=0.01)
    for b in (0, 48, 80, 112):
        m.add(church_bell(hz(midi('D3')), 0.6, 7.0), b, pan=0.2, rev=0.7)
    m.add(church_bell(hz(midi('A2')), 0.45, 7.0), 96, pan=-0.2, rev=0.7)
    # timpani
    for b in range(48, 112, 4):
        m.add(timp(hz(38 if (b // 4) % 2 == 0 else 45), 0.5 if b < 80 else 0.65), b, rev=0.4)
    m.add(timp_roll(hz(45), m.sec(4), 0.2, 0.75), 76, rev=0.4, gain=0.8)
    m.add(cym_swell(m.sec(4), 0.45), 76, rev=0.5)
    return m.render()
