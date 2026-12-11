# 검은 성전 — boss_king: "왕실의 마지막 성전". Ab minor / the grail's hexatonic cycle, 120 bpm 4/4, 44 bars (loop 88 s),
# cathedral + hall. The immortal king. A full-organ toccata (16ths over the cycle Ab-Abm-E-Em-C-Cm) under the grail
# chorale in trumpets and horns; the royal fanfare turned into a decree - sequenced upward a semitone at a time over an
# Eb pedal, answered by choir stabs; the chorale sung by the whole choir over sustained full organ and timpani; a fight
# in which the horns throw the Holy Sword's head against the grail line in the low brass; the chorale crowned by
# everything, and the cycle closes on Ab.
from motifs import *
from orch_ext import crash, bass_drum

MELODY_GAIN = 1.5
TITLE = '왕실의 마지막 성전'
BPM = 120
EQ = [(45, -2.5, 0.7), (2800, 1.5, 0.8)]


def toccata(m, chs, vel=0.4, reg='organ_full'):
    pat = [4, 3, 5, 3, 6, 3, 5, 3]
    for b, sym, d in chs:
        ct = chord_tones(sym, 3)
        for k in range(int(round(d * 4))):
            mm = ct[pat[k % 8]]
            v = vel * (1.25 if k % 4 == 0 else 1.0)
            m.add(organ(hz(mm), m.sec(0.25), hv(v, 0.04), reg=reg, release=0.08, chiff=0.08), b + k * 0.25, pan=0.0, rev=0.3,
                  send='cathedral', human=0.0)


def render():
    m = Mix(BPM, 176, sends=('cathedral', 'hall'))
    intro = chseq("Abm:8 | E:4 | Eb:4", 0)
    A = chseq(GRAIL_CH, 16)
    B = chseq("Ebm:4 | Ebm:4 | Em:4 | Em:4 | Fm:4 | Fm:4 | F#m:4 | Eb7:4", 48)
    C = chseq(GRAIL_CH, 80)
    D = chseq("Abm:4 | Fm:4 | Ab:4 | Eb:4 | Abm:4 | Ebm:4 | Ab:2 C:2 | Eb:4", 112)
    A2 = chseq(GRAIL_CH, 144)
    allc = intro + A + B + C + D + A2
    # ---- pedal (organ 32'-ish + contrabass)
    bassline(m, allc, lambda f, d, v: organ(f, d, v, reg='organ_soft'), octave=1, vel=0.65, rev=0.35, send='cathedral', overlap=0.02)
    bassline(m, allc, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.03, release=0.25), octave=1, vel=0.45, rev=0.15,
             send='hall', pattern=[(0, 1.5, 0), (2, 1.5, 0)])
    # ---- intro: full organ + choir cry, bell, fanfare as a decree, timpani roll
    pad(m, intro, lambda f, d, v: organ(f, d, v, reg='organ_full'), 56, 72, nv=4, vel=0.55, rev=0.4, send='cathedral', overlap=0.02)
    pad(m, intro[:1], lambda f, d, v: choir(f, d, v, 'm', 'a', voices=8, attack=0.1, release=1.0), 50, 66, nv=4, vel=0.55, rev=0.5, send='cathedral')
    m.add(church_bell(hz(midi('Ab2')), 0.7, 8.0), 0, rev=0.7, send='cathedral')
    line(m, mel("Eb4:0.75 Eb4:0.25 Ab4:1 Cb5:0.75 Cb5:0.25 Eb5:2", 9), horn_line, vel=0.85, pan=0.25, rev=0.4, send='hall', kind='trumpet')
    m.add(timp_roll(hz(39), m.sec(4), 0.15, 0.85), 12, rev=0.35, send='hall', gain=0.8)
    # ---- A: grail chorale in trumpets + horns over the toccata
    toccata(m, A, 0.36)
    line(m, mel(GRAIL, 16), horn_line, vel=0.9, pan=0.15, rev=0.35, send='hall', kind='trumpet')
    line(m, mel(GRAIL, 16, oct_=-1), horn_line, vel=0.85, pan=0.25, rev=0.35, send='hall')
    line(m, mel(GRAIL, 16, oct_=-2), horn_line, vel=0.7, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    m.add(crash(0.5), 16, pan=0.3, rev=0.4, send='hall')
    # ---- B: the decree - fanfare sequenced up by semitones over an Eb pedal, choir stabs
    for i, b0 in enumerate((48, 56, 64, 72)):
        k = [0, 1, 2, 3][i]
        call = "Bb4:0.75 Bb4:0.25 Eb5:1 Gb5:0.75 Gb5:0.25 Bb5:1 | Bb4:0.5 Gb4:0.5 Eb4:1 Gb4:0.5 Eb4:0.5 Bb3:1"
        line(m, mel(call, b0, transpose=k), horn_line, vel=0.9, pan=0.2, rev=0.4, send='hall', kind='trumpet')
        line(m, mel(call, b0, transpose=k - 12), horn_line, vel=0.75, pan=-0.15, rev=0.35, send='hall', kind='trombone')
    for b, vs, d, sym in voicings(B, 51, 66, 4):
        for mm in vs:
            m.add(choir(hz(mm), m.sec(0.7), hv(0.55), 'm', 'a', voices=6, attack=0.03, release=0.35), b + 2.5, rev=0.45, send='cathedral')
            m.add(choir(hz(mm), m.sec(0.5), hv(0.45), 'm', 'a', voices=6, attack=0.03, release=0.3), b + 3.5, rev=0.45, send='cathedral')
    pad(m, B, lambda f, d, v: organ(f, d, v, reg='organ_reed'), 55, 70, nv=3, vel=0.42, rev=0.4, send='cathedral', overlap=0.02)
    m.add(drone_bass(hz(midi('Eb1')), m.sec(32), 0.5, attack=0.5, release=1.0), 48, rev=0.3, send='hall')
    # ---- C: the chorale sung by everyone, full organ held, timpani heartbeats
    line(m, mel(GRAIL, 80), choir_line, vel=0.62, pan=0.1, rev=0.5, send='cathedral', sex='f', vowel='a', voices=8)
    line(m, mel(GRAIL, 80, oct_=-1), choir_line, vel=0.62, pan=-0.1, rev=0.5, send='cathedral', sex='m', vowel='a', voices=8)
    pad(m, C, lambda f, d, v: organ(f, d, v, reg='organ_full'), 55, 72, nv=4, vel=0.38, rev=0.45, send='cathedral', overlap=0.02)
    pad(m, C, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.08, release=0.4), 46, 58, nv=3, vel=0.45, rev=0.35, send='hall')
    line(m, mel(GRAIL, 80, oct_=1), section_line, vel=0.55, pan=-0.25, rev=0.4, send='hall', body='violin')
    # ---- D: the fight - Holy Sword head (horns) vs grail line (low brass), toccata, stabs
    toccata(m, D, 0.34, reg='organ_reed')
    line(m, mel("Eb4:2 Ab4:2 | Bb4 C5 Db5:2 | Eb5:1.5 Db5:0.5 C5 Ab4 | Bb4:4 | Eb4:2 Ab4:2 | Bb4 Cb5 Db5:2 | Eb5:2 E5:2 | Eb5:4", 112),
         horn_line, vel=0.9, pan=0.25, rev=0.3, send='hall')
    for b, sym, d in D:                       # low brass hammering the roots 3+3+2
        r = bass_of(sym, 2)
        for off in (0, 1.5, 3):
            if off < d:
                for o, kind in ((0, 'trombone'), (-12, 'tuba')):
                    m.add(brass(hz(r + o), m.sec(0.9), hv(0.7), kind=kind, voices=3, attack=0.012, release=0.2, sfz=0.6), b + off,
                          pan=0.1 if o == 0 else -0.05, rev=0.25, send='hall')
    for b, vs, d, sym in voicings(D, 50, 62, 3):
        for off in (0, 0.75, 2.5, 3.25):
            for kk, mm in enumerate(vs):
                m.add(brass(hz(mm), m.sec(0.4), hv(0.45), kind='trombone', voices=2, attack=0.01, release=0.18, sfz=0.6), b + off,
                      pan=(kk - 1) * 0.3, rev=0.25, send='hall')
    # ---- A2: crowned
    toccata(m, A2, 0.38)
    line(m, mel(GRAIL, 144), choir_line, vel=0.6, pan=0.1, rev=0.5, send='cathedral', sex='f', vowel='a', voices=8)
    line(m, mel(GRAIL, 144), horn_line, vel=0.9, pan=0.15, rev=0.35, send='hall', kind='trumpet')
    line(m, mel(GRAIL, 144, oct_=-1), horn_line, vel=0.85, pan=0.25, rev=0.35, send='hall')
    line(m, mel(GRAIL, 144, oct_=-2), horn_line, vel=0.75, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    pad(m, A2, lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.2, release=0.6), 50, 62, nv=3, vel=0.32, rev=0.45, send='cathedral')
    m.add(crash(0.55), 144, pan=0.3, rev=0.4, send='hall')
    m.add(church_bell(hz(midi('Ab2')), 0.6, 8.0), 144, rev=0.7, send='cathedral')
    # ---- timpani + drums
    for bar in range(44):
        b = bar * 4
        if bar < 3:
            continue
        sym = [s for bb, s, d in allc if bb <= b][-1]
        root = bass_of(sym, 2)
        root = root if root <= 50 else root - 12
        if 20 <= bar < 28:          # heartbeats under the choir
            m.add(timp(hz(root), hv(0.6)), b, rev=0.35, send='hall')
            m.add(timp(hz(root), hv(0.4)), b + 0.5, rev=0.35, send='hall')
        else:
            for off, v in ((0, 0.7), (1.5, 0.45), (2, 0.6), (3.5, 0.45)):
                m.add(timp(hz(root if off in (0, 2) else root + 7 if root + 7 <= 50 else root - 5), hv(v)), b + off, rev=0.3, send='hall')
            m.add(bass_drum(hv(0.5)), b, rev=0.3, send='hall')
            if bar >= 4:
                m.add(war_drum(56, hv(0.5)), b + 2, rev=0.25, send='hall')
    for b in (44, 108, 140, 172):
        m.add(timp_roll(hz(44), m.sec(4), 0.2, 0.75), b, rev=0.3, send='hall', gain=0.7)
    return m.render()
