# 검은 성전 — boss_garrick: "잿빛 성채의 가릭". Bb minor (the ash fortress's key), 132 bpm 4/4, 48 bars (loop ~87 s),
# hall + cathedral. The old knight, Raul's father. Raul's lament (boss_knight: the rising sixth F#-D) is turned upside
# down - a falling sixth, a father's sigh - and slowed to half speed: cellos and horns over low male choir, the timpani
# marking each chord, a far bell (Neapolitan Cb in the cadence). A rising run and a timpani roll break into the
# desperate fast half (his awakened phase): the son's own theme, right way up, in violins and trumpets over the gallop
# Raul fought to; the father's inversion at full speed in horns, trombones and choir; then both at once - the son's line
# above, its mirror below. The horns' salute (the fortress fanfare in minor) brings it back to the grave pulse.
from motifs import *
from orch_ext import crash, bass_drum, snare_roll

MELODY_GAIN = 1.45
TITLE = '잿빛 성채의 가릭'
BPM = 132
EQ = [(45, -2.5, 0.7), (3000, 1.5, 0.8)]

RAUL = "F4:2 Db5:2 | C5:2 Bb4:2 | A4:2 Bb4 C5 | F4:4 | Gb4:2 Eb5:2 | Db5:2 C5:2 | Bb4 C5 Db5 A4 | Bb4:4"      # boss_knight, in Bb
RAUL_CH = "Bbm:4 | F:2 Bbm:2 | F:4 | Bbm:4 | Ebm:4 | Bbm:2 F:2 | Ebm:2 F:2 | Bbm:4"
INV = "Eb5:2 Gb4:2 | Ab4:2 Bb4:2 | C5:2 Bb4 Ab4 | Eb5:4 | Db5:2 F4:2 | Gb4:2 Ab4:2 | Bb4 Ab4 Gb4 C5 | Bb4:4"       # mirrored on Bb
INV_CH = "Ebm:2 Gb:2 | Db:2 Gb:2 | F:2 Bbm:1 Fm:1 | Ebm:2 Cb:2 | Gb:2 Db:2 | Ebm:2 Fm:2 | Gb:1 Fm:1 Ebm:1 F:1 | Bbm:4"
INV_SLOW = "Eb5:4 | Gb4:4 | Ab4:4 | Bb4:4 | C5:4 | Bb4:2 Ab4:2 | Eb5:8 | Db5:4 | F4:4 | Gb4:4 | Ab4:4 | Bb4:2 Ab4:2 | Gb4:2 C5:2 | Bb4:8"
INV_SLOW_CH = "Ebm:4 | Gb:4 | Db:4 | Gb:4 | F:4 | Bbm:2 Fm:2 | Ebm:4 | Cb:4 | Gb:4 | Db:4 | Ebm:4 | Fm:4 | Gb:2 Fm:2 | Ebm:2 F:2 | Bbm:8"
BOTH_CH = "F7:2 Gb:2 | Fm:2 Bbm:2 | F:2 Bbm:1 Fm:1 | F7:4 | Gb:2 F7:2 | Gb:2 Fm:2 | Bbm:1 Fm:1 Gb:1 F:1 | Bbm:4"
SALUTE = "F4:0.75 F4:0.25 Bb4:1 Db5:0.75 Db5:0.25 F5:2"     # ash_fortress: the royal call in minor
GALLOP = [0, None, 0, 0, 1, None, 1, 1, 0, None, 0, 0, 2, None, 1, 1]     # boss_knight's gallop


def render():
    m = Mix(BPM, 192, sends=('hall', 'cathedral'))
    intro = chseq("Bbm:8 | Gb:4 | F:4", 0)
    A = chseq(INV_SLOW_CH, 16)
    B1 = chseq(RAUL_CH, 80)
    B2 = chseq(INV_CH, 112)
    C = chseq(BOTH_CH, 144)
    T = chseq("Bbm:8 | Gb:4 | F:4", 176)
    grave = intro + A
    fast = B1 + B2 + C
    choir_m = lambda vw: (lambda f, d, v: choir(f, d, v, 'm', vw, voices=6, attack=0.9, release=1.2))

    # ---- grave half: contrabass + organ pedal, low male choir, cellos and horns on the slow inversion
    bassline(m, grave + T, drone_bass, octave=1, vel=0.55, rev=0.3, send='hall')
    bassline(m, grave + T, lambda f, d, v: organ(f, d, v, reg='organ_soft'), octave=1, vel=0.45, rev=0.45, send='cathedral', overlap=0.05)
    pad(m, intro + A[:7], choir_m('o'), 46, 58, nv=3, vel=0.5, rev=0.55, send='cathedral')
    pad(m, A[7:], choir_m('a'), 48, 62, nv=4, vel=0.5, rev=0.55, send='cathedral')
    pad(m, A[7:], lambda f, d, v: choir(f, d, v, 'f', 'o', voices=6, attack=0.8, release=1.2), 63, 72, nv=2, vel=0.3, rev=0.6,
        send='cathedral')
    pad(m, A, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.6, release=0.9, body='viola', bright=0.7, vib=0.003), 53, 65, nv=3,
        vel=0.24, rev=0.45, send='hall')
    slow = mel(INV_SLOW, 16)
    first, second = [n for n in slow if n[0] < 48], [n for n in slow if n[0] >= 48]
    line(m, mel("Bb3", 15) + [(b, mm - 12, d) for b, mm, d in first], cello, vel=0.85, pan=0.12, rev=0.45, send='hall', legato_=1.02)
    line(m, [(b, mm - 12, d) for b, mm, d in first], horn_line, vel=0.62, pan=-0.2, rev=0.45, send='hall')
    line(m, second, section_line, vel=0.75, pan=-0.12, rev=0.45, send='hall', body='violin', legato_=1.03)
    line(m, [(b, mm - 12, d) for b, mm, d in second], horn_line, vel=0.75, pan=0.2, rev=0.4, send='hall')
    line(m, [(b, mm - 12, d) for b, mm, d in second], cello, vel=0.6, pan=0.25, rev=0.45, send='hall')
    # intro: the bell, the horns' bare fifth, a roll
    m.add(lp(church_bell(hz(midi('Bb2')), 0.6, 7.0), 4000), 0, pan=-0.3, rev=0.75, send='cathedral', dry=0.5)
    m.add(lp(church_bell(hz(midi('F2')), 0.4, 7.0), 3500), 8, pan=0.3, rev=0.75, send='cathedral', dry=0.45)
    for nm in ('Bb2', 'F3', 'Bb3'):
        m.add(brass(hz(midi(nm)), m.sec(7.5), 0.42, kind='horn', voices=3, attack=1.2, release=1.0), 0, pan=0.2, rev=0.45, send='hall')
    m.add(timp_roll(hz(midi('Bb1')) * 2, m.sec(4), 0.1, 0.7), 12, rev=0.4, send='hall', gain=0.75)
    # grave pulse: timpani on each chord, a low gong at the halves, a funeral bass drum on 3
    for b, sym, d in A:
        root = bass_of(sym, 2)
        m.add(timp(hz(root if root <= 50 else root - 12), hv(0.62)), b, rev=0.4, send='hall')
        if d >= 4:
            m.add(bass_drum(hv(0.32), f=44), b + 2, rev=0.35, send='hall')
    for b in (16, 48):
        m.add(metal(98, 0.45, 5.0, decay=3.0, ratios=(1, 1.48, 2.06, 2.63, 3.47, 4.2), amps=[1, 0.7, 0.5, 0.4, 0.3, 0.2], strike=0.3),
              b, rev=0.6, send='cathedral')
    # the rise: string run, timpani roll, choir swelling into the fast half
    run = [46, 48, 49, 51, 53, 54, 57, 58, 60, 61, 63, 65, 66, 69, 70, 72, 73, 75, 77, 78, 81, 82, 84, 85]
    for j, mm in enumerate(run):
        m.add(spicc(hz(mm), m.sec(0.25), hv(0.32 + 0.012 * j), voices=3, body='violin' if mm > 57 else 'viola'), 74 + j * 0.25,
              pan=0.3, rev=0.2, send='hall')
    m.add(timp_roll(hz(midi('F2')), m.sec(8), 0.15, 0.9), 72, rev=0.35, send='hall', gain=0.8)
    m.add(cym_swell(m.sec(6), 0.55), 74, rev=0.4, send='hall')
    for nm in ('F3', 'A3', 'C4', 'Eb4'):
        m.add(choir(hz(midi(nm)), m.sec(3.9), 0.5, 'm', 'a', voices=6, attack=1.5, release=0.3), 76, rev=0.5, send='cathedral')

    # ---- fast half: the gallop, basses, war drums
    gal = lambda f, d, v: spicc(f, d, v, voices=3, body='cello')
    for seg, v in ((B1, 0.52), (B2, 0.55), (C, 0.58)):
        arp(m, seg, gal, GALLOP, 0.25, octave=3, vel=v, pan=-0.2, rev=0.12, send='hall', accent=1.3)
    bassline(m, fast, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.03, release=0.2), octave=1, vel=0.58, rev=0.12,
             send='hall', pattern=[(0, 0.75, 0), (1, 0.75, 0), (2, 0.75, 0), (3, 0.75, 0)])
    # B1: the son's theme, right way up - violins + trumpets; horns on the harmony
    line(m, mel("F4", 79) + mel(RAUL, 80), section_line, vel=0.8, pan=-0.15, rev=0.35, send='hall', body='violin', legato_=1.03)
    line(m, mel(RAUL, 80), horn_line, vel=0.75, pan=0.25, rev=0.35, send='hall', kind='trumpet')
    pad(m, B1, lambda f, d, v: brass(f, d, v, kind='horn', attack=0.08, release=0.35), 53, 65, nv=3, vel=0.42, rev=0.35, send='hall')
    for b, sym, d in B1:
        if d >= 4:
            for mm in chord_tones(sym, 3)[1:4]:
                m.add(brass(hz(mm), m.sec(0.4), hv(0.55), kind='trombone', attack=0.01, release=0.2, sfz=0.6), b + 2.5, pan=-0.1,
                      rev=0.3, send='hall')
    # B2: the father's inversion at full speed - horns, trombones, male choir; violins in runs
    inv = mel(INV, 112, oct_=-1)
    line(m, inv, horn_line, vel=0.88, pan=0.2, rev=0.35, send='hall')
    line(m, [(b, mm - 12, d) for b, mm, d in inv], horn_line, vel=0.72, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    line(m, inv, choir_line, vel=0.8, pan=0.0, rev=0.45, send='cathedral', sex='m', vowel='a', voices=8)
    arp(m, B2, lambda f, d, v: spicc(f, d, v, voices=3, body='violin'), [4, 5, 6, 5, 4, 5, 6, 7], 0.25, octave=4, vel=0.34, pan=0.3,
        rev=0.15, send='hall')
    pad(m, B2, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.15, release=0.4, body='viola'), 55, 67, nv=3, vel=0.3, rev=0.35, send='hall')
    # C: both at once - the son's line above, its mirror below
    line(m, mel(RAUL, 144, oct_=1), section_line, vel=0.82, pan=-0.15, rev=0.35, send='hall', body='violin', legato_=1.03)
    line(m, mel(RAUL, 144), horn_line, vel=0.8, pan=0.3, rev=0.35, send='hall', kind='trumpet')
    line(m, mel(INV, 144, oct_=-1), horn_line, vel=0.85, pan=0.15, rev=0.3, send='hall', kind='trombone')
    line(m, mel(INV, 144, oct_=-1), choir_line, vel=0.85, pan=-0.05, rev=0.45, send='cathedral', sex='m', vowel='a', voices=8)
    line(m, mel(INV, 144), choir_line, vel=0.55, pan=0.1, rev=0.5, send='cathedral', sex='f', vowel='a', voices=6)
    pad(m, C, lambda f, d, v: brass(f, d, v, kind='horn', attack=0.05, release=0.3), 53, 65, nv=3, vel=0.4, rev=0.3, send='hall')
    m.add(crash(0.55), 144, pan=0.3, rev=0.4, send='hall')
    m.add(crash(0.4), 160, pan=-0.3, rev=0.4, send='hall')

    # ---- T: the salute, and back to the grave pulse
    line(m, mel(SALUTE, 176, oct_=-1), horn_line, vel=0.8, pan=0.25, rev=0.5, send='hall')
    line(m, mel(SALUTE, 180, oct_=-1, transpose=-1), horn_line, vel=0.6, pan=-0.25, rev=0.5, send='hall')
    pad(m, T, choir_m('o'), 46, 58, nv=3, vel=0.45, rev=0.55, send='cathedral')
    m.add(timp(hz(midi('Bb1')) * 2, 0.75), 176, rev=0.4, send='hall')
    m.add(timp(hz(midi('F2')), 0.5), 184, rev=0.4, send='hall')
    m.add(lp(church_bell(hz(midi('Bb2')), 0.45, 7.0), 3500), 176, pan=-0.3, rev=0.75, send='cathedral', dry=0.45)

    # ---- drums in the fast half
    for bar in range(20, 44):
        b = bar * 4
        climax = bar >= 36
        pat = [(0, 0.95), (0.75, 0.45), (1.5, 0.7), (2, 0.85), (2.75, 0.45), (3.5, 0.65)] if climax else \
              [(0, 0.9), (1.5, 0.55), (2, 0.8), (3.5, 0.6)]
        for off, v in pat:
            m.add(war_drum(50 if off in (0, 2) else 58, hv(v)), b + off, pan=-0.05, rev=0.22, send='hall')
        for k in range(8):
            m.add(frame_drum(240, hv(0.28 if k % 2 else 0.38), rim=True), b + k * 0.5, pan=0.25, rev=0.15, send='hall')
        sym = [s for bb, s, d in fast if bb <= b][-1]
        root = bass_of(sym, 2)
        m.add(timp(hz(root if root <= 50 else root - 12), hv(0.62)), b, rev=0.3, send='hall')
    for b in (108, 140):
        m.add(timp_roll(hz(midi('F2')), m.sec(4), 0.2, 0.75), b, rev=0.3, send='hall', gain=0.7)
        m.add(snare_roll(m.sec(4), 0.15, 0.55), b, pan=-0.2, rev=0.25, send='hall')
    return m.render()
