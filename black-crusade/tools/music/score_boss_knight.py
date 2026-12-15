# 검은 성전 — boss_knight: "기사단장과의 결투". B minor, 152 bpm, 48 bars (loop ~76 s), hall.
# Tragic but fast: galloping cello/bass ostinato, timpani and rim drive; violins sing a long-breathed lament
# (rising sixth F#-D, Neapolitan C); horns answer with a phrase shaped like Rowen's theme (the knight's code);
# a sequence of clashing brass syncopations, then the full statement with choir, a half-time breath, and the
# dominant F# leading back.
from motifs import *

MELODY_GAIN = 1.5
TITLE = '기사단장과의 결투'
BPM = 152
EQ = [(50, -2, 0.7), (3000, 1.5, 0.8)]

MA = "F#4:2 D5:2 | C#5:2 B4:2 | A#4:2 B4 C#5 | F#4:4 | G4:2 E5:2 | D5:2 C#5:2 | B4 C#5 D5 A#4 | B4:4"
A_CH = "Bm:4 | F#:2 Bm:2 | F#:4 | Bm:4 | Em:4 | Bm:2 F#:2 | Em:2 F#:2 | Bm:4"
MB = "D4:2 C#4 B3 | C#4:2 F#3:2 | G4:1.5 F#4:0.5 E4 D4 | C#4:2 A#3:2 | B3 C#4 D4 E4 | F#4:2 G4 E4 | D4:1.5 C#4:0.5 B3 A#3 | B3:4"
B_CH = "Bm:4 | F#:4 | Em:2 Bm:2 | F#:4 | Bm:2 Em:2 | Bm:2 Em:2 | Bm:2 F#:2 | Bm:4"
C_CH = "Em:4 | A:4 | D:4 | G:4 | C#dim:4 | F#:4 | Bm:4 | F#:4"


def render():
    m = Mix(BPM, 192, sends=('hall',))
    intro = chseq("Bm:4 | C:4 | Bm:4 | F#:4", 0)
    A = chseq(A_CH, 16)
    B = chseq(B_CH, 48)
    C = chseq(C_CH, 80)
    A2 = chseq(A_CH, 112)
    D = chseq("Em:4 | Bm:4 | G:4 | F#:4 | Em:4 | Bm:4 | C:4 | F#:4", 144)
    T = chseq("Bm:4 | G:4 | Em:4 | F#:4", 176)
    gal = lambda f, d, v: spicc(f, d, v, voices=3, body='cello')
    for seg, v in ((intro, 0.5), (A, 0.5), (B, 0.5), (C, 0.55), (A2, 0.58), (T, 0.5)):
        arp(m, seg, gal, [0, None, 0, 0, 1, None, 1, 1, 0, None, 0, 0, 2, None, 1, 1], 0.25, octave=3, vel=v, pan=-0.2, rev=0.12, accent=1.3)
    arp(m, D, gal, [0, None, None, None, None, None, 0, None], 0.5, octave=3, vel=0.45, pan=-0.2, rev=0.2)
    bassline(m, intro + A + B + C + A2 + T, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.03, release=0.2),
             octave=1, vel=0.55, rev=0.12, pattern=[(0, 0.75, 0), (1, 0.75, 0), (2, 0.75, 0), (3, 0.75, 0)])
    bassline(m, D, drone_bass, octave=1, vel=0.5, rev=0.3)
    # intro hits: strings + brass on Bm .. C (Neapolitan) .. Bm .. F#
    for b, sym, d in intro:
        for mm in chord_tones(sym, 3)[1:4]:
            m.add(brass(hz(mm), m.sec(0.6), 0.7, kind='trombone', attack=0.01, release=0.25, sfz=0.7), b, rev=0.3)
            m.add(brass(hz(mm), m.sec(0.4), 0.6, kind='trombone', attack=0.01, release=0.2, sfz=0.7), b + 1.5, rev=0.3)
    # A: violins lament over strings
    line(m, mel(MA, 16), section_line, vel=0.75, pan=-0.15, rev=0.35, body='violin', legato_=1.03)
    pad(m, A, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.25, release=0.5, body='viola'), 54, 66, nv=3, vel=0.3, rev=0.3)
    # B: horns with Rowen-shaped phrase, choir pad
    line(m, mel("F#3", 47) + mel(MB, 48), horn_line, vel=0.85, pan=0.15, rev=0.35)
    line(m, mel(MB, 48, oct_=1), section_line, vel=0.45, pan=-0.2, rev=0.35, body='violin')
    pad(m, B, lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.3, release=0.6), 50, 62, nv=3, vel=0.45, rev=0.4)
    # C: sequence - violin arpeggio runs, syncopated brass, horn long tones
    arp(m, C, lambda f, d, v: spicc(f, d, v, voices=3, body='violin'), [1, 2, 3, 4, 5, 6, 5, 4], 0.25, octave=4, vel=0.4, pan=0.3, rev=0.2)
    for b, vs, d, sym in voicings(C, 47, 60, 3):
        for off in (0, 0.75, 1.5, 2.5, 3):
            for k, mm in enumerate(vs):
                m.add(brass(hz(mm), m.sec(0.45), hv(0.6), kind='trombone', voices=2, attack=0.01, release=0.2, sfz=0.6), b + off, pan=(k - 1) * 0.3, rev=0.3)
    line(m, mel("B4:4 | C#5:4 | D5:4 | B4:4 | E5:4 | A#4:4 | B4:4 | C#5:4", 80), horn_line, vel=0.75, pan=0.15, rev=0.35)
    # A2: full statement
    line(m, mel(MA, 112), section_line, vel=0.8, pan=-0.15, rev=0.35, body='violin', legato_=1.03)
    line(m, mel(MA, 112, oct_=-1), horn_line, vel=0.8, pan=0.15, rev=0.35)
    pad(m, A2, lambda f, d, v: choir(f, d, v, 'f', 'a', voices=6, attack=0.25, release=0.5), 62, 74, nv=3, vel=0.4, rev=0.4)
    pad(m, A2, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.05, release=0.35), 47, 59, nv=3, vel=0.45, rev=0.3)
    # D: half-time breath - cello lament + choir, then build
    line(m, mel("B3:4 | F#3:4 | G3:2 A3:2 | A#3:4 | B3:2 C#4:2 | D4:4 | E4:2 C4:2 | C#4:4", 144), cello, vel=0.85, pan=0.1, rev=0.4)
    pad(m, D, lambda f, d, v: choir(f, d, v, 'm', 'o', voices=6, attack=0.5, release=0.8), 50, 62, nv=3, vel=0.45, rev=0.45)
    pad(m, D[4:], lambda f, d, v: bowed(f, d, v, voices=3, attack=0.4, release=0.6, body='viola', swell=0.5), 54, 68, nv=3, vel=0.32, rev=0.35)
    m.add(cym_swell(m.sec(8), 0.5), 168, rev=0.4)
    # T: transition
    line(m, mel("D5:4 | B4:4 | G4:4 | A#4:4", 176), section_line, vel=0.6, pan=-0.15, rev=0.35, body='violin')
    # percussion
    for bar in range(48):
        b = bar * 4
        half = 36 <= bar < 44
        if not half:
            m.add(timp(hz(47 if bar % 2 == 0 else 42), hv(0.6)), b, rev=0.25)
            for k in range(8):
                m.add(frame_drum(240, hv(0.3 if k % 2 else 0.4), rim=True), b + k * 0.5, pan=0.25, rev=0.15)
            m.add(war_drum(58, hv(0.6)), b + 2, rev=0.2)
            if 20 <= bar < 28:
                m.add(war_drum(52, hv(0.7)), b + 0.75, rev=0.2)
                m.add(war_drum(52, hv(0.6)), b + 1.5, rev=0.2)
        else:
            m.add(timp(hz(47), hv(0.45)), b, rev=0.35)
            if bar >= 40:
                for k in range(4):
                    m.add(frame_drum(240, hv(0.2 + 0.08 * (bar - 40) + 0.03 * k), rim=True), b + k, pan=0.25, rev=0.15)
    for b in (44, 108, 140, 172):
        m.add(timp_roll(hz(42), m.sec(4), 0.2, 0.75), b, rev=0.3, gain=0.75)
    return m.render()
