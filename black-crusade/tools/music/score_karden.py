# 검은 성전 — karden: "마왕 카르덴". C minor/phrygian, 126 bpm, 48 bars (loop ~91 s), cathedral.
# The demon king's chorale (C-Eb-D-Db, the phrygian Db, a Gb-major tritone chord) on full organ and low choir;
# cello/bass 16ths with the Db neighbour, war drums and timpani; a battle section where horns fling the Holy
# Sword head against Karden's line in trombones and tuba; a climax on the answer phrase with all forces.
from motifs import *

MELODY_GAIN = 1.4
TITLE = '마왕 카르덴'
BPM = 126
EQ = [(45, -2.5, 0.7), (2800, 1.5, 0.8)]

KA = "C4:2 Eb4 D4 | Db4:3 C4 | Bb3:2 Ab3 G3 | C4:4"
KB = "Eb4:2 G4 F4 | Gb4:3 F4 | Eb4:2 Db4 C4 | B3:2 C4:2"
KA_CH = "Cm:4 | Db:4 | Bbm:2 Fm:1 G:1 | Cm:4"
KB_CH = "Cm:4 | Gb:4 | Ab:2 Fm:2 | G:2 Cm:2"


def ost(m, b0, bars, vel=0.5, seq=(48, 48, 48, 49, 48, 48, 43, 44)):
    for k in range(bars * 16):
        mm = seq[k % len(seq)]
        m.add(spicc(hz(mm), m.sec(0.25), hv(vel * (1.3 if k % 4 == 0 else 1.0)), voices=3, body='cello'), b0 + k * 0.25, pan=-0.2, rev=0.1)


def render():
    m = Mix(BPM, 192, sends=('cathedral',))
    og = lambda f, d, v: organ(f, d, v, reg='organ_full')
    intro = chseq("Cm:16", 0)
    A = chseq(KA_CH + ' | ' + KB_CH, 16)
    B = chseq("Cm:4 | Db:4 | Cm:4 | G:4 | Cm:4 | Db:4 | Ab:4 | G:4", 48)
    A2 = chseq(KA_CH + ' | ' + KB_CH, 80)
    C = chseq("Cm:4 | Db:4 | Bbm:4 | G:4 | Cm:4 | Db:4 | Gb:4 | G:4", 112)
    D = chseq(KB_CH + ' | ' + KB_CH, 144)
    T = chseq("Cm:8 | Db:4 | G:4", 176)
    allc = intro + A + B + A2 + C + D + T
    # organ pedal throughout, organ chords in A / A2 / D
    bassline(m, allc, lambda f, d, v: organ(f, d, v, reg='organ_soft'), octave=1, vel=0.7, rev=0.4, overlap=0.02)
    pad(m, A + A2 + D, og, 55, 72, nv=4, vel=0.55, rev=0.4, overlap=0.02)
    # intro: low bell, choir cluster, timpani roll
    m.add(church_bell(hz(midi('C3')), 0.7, 7.0), 0, rev=0.7)
    m.add(church_bell(hz(midi('F#3')), 0.4, 7.0), 8, rev=0.7)
    for nm in ('C3', 'Db3', 'G3'):
        m.add(choir(hz(midi(nm)), m.sec(15), 0.45, 'm', 'o', voices=6, attack=3.0, release=1.5), 0, rev=0.6)
    m.add(timp_roll(hz(36), m.sec(8), 0.1, 0.8), 8, rev=0.4, gain=0.85)
    # A: chorale in organ reed + low choir
    each(m, mel(KA + ' | ' + KB, 16), lambda f, d, v: organ(f, d, v, reg='organ_reed'), vel=0.6, rev=0.4, legato_=0.97)
    line(m, mel(KA + ' | ' + KB, 16, oct_=-1), choir_line, vel=0.85, rev=0.5, sex='m', vowel='o', voices=8)
    ost(m, 16, 8, 0.42)
    # B: driving - ostinato, brass riff, choir stabs
    ost(m, 48, 8, 0.55)
    riff = "C3:0.75 C3:0.75 Db3:0.5 C3:1 G2:1 | C3:0.75 C3:0.75 Db3:0.5 Eb3:1 D3:1"
    for k in range(4):
        for b, mm, d in mel(riff, 48 + k * 8):
            for o, kind in ((0, 'trombone'), (-12, 'tuba')):
                m.add(brass(hz(mm + o), m.sec(d * 0.85), hv(0.75), kind=kind, voices=3, attack=0.012, release=0.2, sfz=0.6), b, pan=0.1, rev=0.3)
    for b, vs, d, sym in voicings(B, 52, 67, 4):
        for mm in vs:
            m.add(choir(hz(mm), m.sec(0.8), hv(0.6), 'm', 'a', voices=5, attack=0.03, release=0.4), b + 2.5, rev=0.45)
            m.add(organ(hz(mm), m.sec(0.9), 0.5, reg='organ_reed'), b, rev=0.4)
    # A2: full choir (female melody, male octave below), brass pad, bells
    line(m, mel(KA + ' | ' + KB, 80, oct_=1), choir_line, vel=0.85, pan=0.1, rev=0.5, sex='f', vowel='a', voices=8)
    line(m, mel(KA + ' | ' + KB, 80), choir_line, vel=0.85, pan=-0.1, rev=0.5, sex='m', vowel='a', voices=8)
    pad(m, A2, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.05, release=0.35), 46, 58, nv=3, vel=0.5, rev=0.35)
    ost(m, 80, 8, 0.5)
    m.add(church_bell(hz(midi('C3')), 0.6, 7.0), 80, rev=0.7)
    m.add(church_bell(hz(midi('Gb2')), 0.5, 7.0), 100, rev=0.7)
    # C: battle - Holy Sword head (horns, C) against Karden (low brass)
    line(m, mel("C4:2 F4:2 | G4 A4 Bb4:2 | C5:1.5 Bb4:0.5 A4 F4 | G4:4 | C4:2 F4:2 | G4 Ab4 Bb4:2 | Db5:1.5 C5:0.5 Bb4 Ab4 | G4:4", 112),
         horn_line, vel=0.9, pan=0.2, rev=0.35)
    line(m, mel(KA + ' | ' + KA, 112, oct_=-1), horn_line, vel=0.85, pan=-0.15, rev=0.3, kind='trombone')
    line(m, mel(KA + ' | ' + KA, 112, oct_=-2), horn_line, vel=0.75, pan=0.0, rev=0.25, kind='tuba')
    arp(m, C, lambda f, d, v: spicc(f, d, v, voices=3, body='violin'), [4, 5, 6, 5, 4, 3, 4, 5], 0.25, octave=4, vel=0.35, pan=0.3, rev=0.15)
    ost(m, 112, 8, 0.5)
    # D: climax on the answer phrase, everything
    line(m, mel(KB + ' | ' + KB, 144, oct_=1), choir_line, vel=0.9, pan=0.1, rev=0.5, sex='f', vowel='a', voices=8)
    line(m, mel(KB + ' | ' + KB, 144), choir_line, vel=0.85, pan=-0.1, rev=0.5, sex='m', vowel='a', voices=8)
    line(m, mel(KB + ' | ' + KB, 144, oct_=1), section_line, vel=0.6, pan=-0.25, rev=0.4, body='violin')
    each(m, mel(KB + ' | ' + KB, 144), lambda f, d, v: organ(f, d, v, reg='organ_reed'), vel=0.6, rev=0.4, legato_=0.97)
    pad(m, D, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.05, release=0.35), 46, 58, nv=3, vel=0.55, rev=0.35)
    ost(m, 144, 8, 0.55)
    # T: back to the pedal
    for nm in ('C3', 'G3'):
        m.add(choir(hz(midi(nm)), m.sec(15), 0.4, 'm', 'o', voices=6, attack=2.0, release=1.5), 176, rev=0.6)
    m.add(cym_swell(m.sec(8), 0.5), 184, rev=0.4)
    # drums
    for bar in range(48):
        b = bar * 4
        if bar < 4:
            continue
        if bar >= 44:
            pat = [(0, 0.7), (2, 0.6), (3, 0.5), (3.5, 0.6)]
        else:
            pat = [(0, 0.9), (1, 0.5), (1.5, 0.6), (2, 0.85), (3, 0.5), (3.5, 0.65)]
        for off, v in pat:
            m.add(war_drum(52 if off in (0, 2) else 60, hv(v)), b + off, rev=0.2)
        m.add(timp(hz(36 if bar % 2 == 0 else 43), hv(0.6)), b, rev=0.3)
        if 12 <= bar < 44:
            for k in range(8):
                m.add(frame_drum(220, hv(0.28 if k % 2 else 0.38), rim=True), b + k * 0.5, pan=0.25, rev=0.15)
        if bar % 8 == 4:
            m.add(metal(110, 0.5, 4.0, decay=2.5, ratios=(1, 1.48, 2.06, 2.63, 3.47, 4.2), amps=[1, 0.7, 0.5, 0.4, 0.3, 0.2], strike=0.3), b, rev=0.5)
    return m.render()
