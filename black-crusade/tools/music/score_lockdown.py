# 검은 성전 — lockdown: "봉쇄된 수도". F minor, 104 bpm 4/4 march, 40 bars (loop ~92 s), stone + hall. Cycle 2: the
# capital under the crown's lockdown. A field snare beats a regimental cadence (flams, a ruff every fourth bar) over
# the boots of the patrols; a muted horn calls the royal fanfare in minor; the curfew bell (F, a little out of tune, as
# thirty years on). A: the Dawn City theme as a minor march (the parade cut of return_triumph, every third and sixth
# lowered) on cold, vibrato-less violins with a fife above, over a muted oom-pah. B: the crown's own line - the grail's
# sinking chorale in Ab - in trombones and tuba, snare on the rim, ponticello tremolo. C: the minor theme in muted
# trumpets and horns, snare and cymbals full. A': the theme low in cellos and horns under held high strings, a muted
# trumpet sighing above it; the snare alone again with the fanfare, and round.
from motifs import *
from orch_ext import snare, snare_roll, bass_drum, crash, bell_detuned

MELODY_GAIN = 1.3
TITLE = '봉쇄된 수도'
BPM = 104
EQ = [(250, -1.5, 0.9), (4500, 1.0, 0.7)]

LOCK = "F4:1.5 G4:0.5 Ab4:1.5 C5:0.5 | Bb4:0.5 Ab4:0.5 G4:1 Ab4:1.5 F4:0.5 | Db4:1.5 Eb4:0.5 F4:0.5 G4:0.5 Ab4:1 | G4:2 G4:1.5 C4:0.5 | " \
       "F4:1.5 G4:0.5 Ab4:1.5 C5:0.5 | Db5:0.5 C5:0.5 Bb4:1 Ab4:1.5 F4:0.5 | Bb4:0.5 Ab4:0.5 G4:1 F4:0.5 Eb4:0.5 Db4:1 | C4:0.5 Db4:0.5 E4:1 F4:2"
LOCK_CH = "Fm:4 | Bbm:2 Fm:2 | Db:2 Bbm:2 | C:4 | Fm:4 | Bbm:2 Fm:2 | Bbm:1 C7:1 Db:2 | C:2 Fm:2"
SIGH = "C5:4 | Bb4:2 Ab4:2 | Ab4:4 | G4:4 | C5:4 | Db5:2 C5:2 | Bb4:1 G4:1 Ab4:2 | G4:2 F4:2"
CALL = "C4:0.75 C4:0.25 F4:1 Ab4:0.75 Ab4:0.25 C5:2"      # the royal fanfare, in F minor
CADENCE = [(0, .75, 1), (0.75, .3, 0), (1, .5, 0), (1.5, .42, 0), (1.75, .3, 0), (2, .68, 1), (2.75, .3, 0), (3, .5, 0),
           (3.25, .28, 0), (3.5, .45, 0), (3.75, .32, 0)]
RUFF = [(0, .75, 1), (1, .5, 0), (1.5, .42, 0), (2, .7, 1), (3.5, .6, 1)]


def muted(ln, kind='horn'):
    return peq(lp(horn_line(ln, kind=kind), 1700 if kind == 'horn' else 2600), 1100, 5, 2.0)


def snare_bar(m, b, lvl=1.0, ruff=False, rim=False):
    for off, v, flam in (RUFF if ruff else CADENCE):
        v = hv(v * lvl, 0.08)
        if flam:
            m.add(snare(v * 0.4, wires=0.3 if rim else 1.0, f=245 if rim else 205), b + off - 0.055, pan=-0.15, rev=0.2, send='stone', human=0.002)
        m.add(snare(v, wires=0.3 if rim else 1.0, f=245 if rim else 205), b + off, pan=-0.15, rev=0.2, send='stone', human=0.003)
    if ruff:
        m.add(snare_roll(m.sec(1.4), 0.2 * lvl, 0.6 * lvl, wires=0.3 if rim else 1.0), b + 2.1, pan=-0.15, rev=0.2, send='stone', human=0)


def oompah(m, chs, tuba=0.45, horns=0.28):
    """a muted band: tuba on 1 and 3, muted horn chords on 2 and 4"""
    for b, vs, d, sym in voicings(chs, 55, 67, 3):
        root = bass_of(sym.split('/')[0], 2)
        for off, iv in ((0, 0), (2, 7)):
            if off < d:
                m.add(brass(hz(root + iv - 12 if root + iv > 50 else root + iv), m.sec(0.7), hv(tuba), kind='tuba', voices=2,
                            attack=0.02, release=0.18), b + off, rev=0.2, send='hall')
        for off in (1, 3):
            if off < d:
                for k, mm in enumerate(vs):
                    x = lp(brass(hz(mm), m.sec(0.42), hv(horns), kind='horn', voices=2, attack=0.015, release=0.14), 1500)
                    m.add(x, b + off, pan=(k - 1) * 0.3, rev=0.25, send='hall')


def render():
    m = Mix(BPM, 160, sends=('stone', 'hall'))
    intro = chseq("Fm:8 | Db:4 | C:4", 0)
    A = chseq(LOCK_CH, 16)
    B = chseq(GRAIL_CH, 48)
    C = chseq(LOCK_CH, 80)
    A2 = chseq(LOCK_CH, 112)
    T = chseq("Fm:8 | Db:4 | C:4", 144)
    cold = lambda f, d, v: bowed(f, d, v, voices=3, attack=0.7, release=0.9, body='violin', vib=0.0005, bright=0.45, kind='soft')

    # ---- the curfew bell, out of tune, at the top; a low F under the intro and the end
    m.add(lp(bell_detuned(hz(midi('F3')), 0.45, 6.0, cents=-20), 3500), 0, pan=-0.45, rev=0.8, dry=0.4, send='hall')
    m.add(lp(church_bell(hz(midi('C3')) * 2 ** (-16 / 1200), 0.3, 6.0), 3500), 80, pan=-0.45, rev=0.8, dry=0.3, send='hall')
    bassline(m, intro + T, drone_bass, octave=1, vel=0.42, rev=0.3, send='hall')
    pad(m, intro + T, cold, 65, 77, nv=2, vel=0.18, rev=0.45, send='hall')

    # ---- intro / T: the muted call
    line(m, mel(CALL, 8), muted, vel=0.75, pan=0.3, rev=0.5, send='hall')
    line(m, mel(CALL, 12, transpose=-1), muted, vel=0.6, pan=-0.3, rev=0.5, send='hall')
    line(m, mel(CALL, 152), muted, vel=0.72, pan=0.3, rev=0.5, send='hall')

    # ---- A: the minor theme on cold violins, a fife above, a muted oom-pah
    line(m, mel("C4", 15) + mel(LOCK, 16), section_line, vel=0.72, pan=-0.12, rev=0.35, send='hall', body='violin', vib=0.0012,
         bright=0.6, legato_=0.96)
    line(m, mel(LOCK, 16, oct_=1), lambda ln: flute_line(ln, breath=0.05, vib=0.0015), vel=0.48, pan=0.25, rev=0.3, send='hall',
         legato_=0.9)
    oompah(m, A)
    pad(m, A, cold, 62, 74, nv=3, vel=0.14, rev=0.4, send='hall')

    # ---- B: the crown's line - the grail chorale in low brass, rim snare, ponticello tremolo
    gl = mel(GRAIL, 48, oct_=-1)
    line(m, gl, horn_line, vel=0.85, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    line(m, [(b, mm - 12, d) for b, mm, d in gl], horn_line, vel=0.7, pan=0.05, rev=0.25, send='hall', kind='tuba')
    pad(m, B, lambda f, d, v: brass(f, d, v, kind='horn', attack=0.4, release=0.6), 56, 68, nv=3, vel=0.26, rev=0.4, send='hall')
    for b, vs, d, sym in voicings(B, 72, 84, 3):
        for k, mm in enumerate(vs):
            x = bowed(hz(mm), m.sec(d), 0.17, voices=3, attack=0.05, release=0.3, body='violin', vib=0.0, bright=1.4)
            nn = x.shape[1]
            x = peq(x * (0.55 + 0.45 * np.abs(np.sin(np.pi * np.arange(nn) / SR * 11))), 3500, 4, 1.2)
            m.add(x, b, pan=0.3 + 0.1 * (k - 1), rev=0.25, send='hall')
    bassline(m, B, lambda f, d, v: pizz(f, d, v, body='bass'), octave=1, vel=0.6, rev=0.2, send='stone', pattern=[(0, 1, 0), (2, 1, 0)])

    # ---- C: the minor theme in muted trumpets + horns, full snare and cymbals; strings stab the off-beats
    line(m, mel(LOCK, 80, oct_=1), lambda ln: muted(ln, 'trumpet'), vel=0.85, pan=0.15, rev=0.35, send='hall')
    line(m, mel(LOCK, 80), muted, vel=0.8, pan=0.25, rev=0.35, send='hall')
    line(m, mel(LOCK, 80), section_line, vel=0.5, pan=-0.2, rev=0.35, send='hall', body='violin', vib=0.0012, bright=0.6, legato_=0.96)
    oompah(m, C, 0.5, 0.3)
    for b, vs, d, sym in voicings(C, 62, 74, 3):
        for off in range(int(d)):
            for j, mm in enumerate(vs):
                m.add(spicc(hz(mm), m.sec(0.2), hv(0.3), voices=3, body='violin'), b + off + 0.5, pan=-0.35 + 0.05 * j, rev=0.15, send='hall')
    m.add(crash(0.45), 80, pan=0.3, rev=0.4, send='hall')
    m.add(crash(0.35), 96, pan=-0.3, rev=0.4, send='hall')

    # ---- A': the theme low (cellos + horns), high strings held, a muted trumpet sighing above
    line(m, mel("C3", 111) + mel(LOCK, 112, oct_=-1), lambda ln: cello(ln, vib=0.003, bright=0.75, release=0.6, attack=0.12), vel=0.85,
         pan=0.12, rev=0.35, send='hall')
    line(m, mel(LOCK, 112, oct_=-1), horn_line, vel=0.62, pan=-0.2, rev=0.35, send='hall')
    line(m, mel(SIGH, 112), lambda ln: muted(ln, 'trumpet'), vel=0.62, pan=0.3, rev=0.45, send='hall')
    pad(m, A2, cold, 67, 79, nv=3, vel=0.16, rev=0.45, send='hall')
    bassline(m, A2, lambda f, d, v: pizz(f, d, v, body='bass'), octave=1, vel=0.62, rev=0.2, send='stone',
             pattern=[(0, 1, 0), (1, 1, 7), (2, 1, 0), (3, 1, 7)])

    # ---- percussion: the cadence everywhere (rim in B), boots on the beat, bass drum on 1 and 3
    for bar in range(40):
        b = bar * 4
        sec = 'i' if bar < 4 else 'A' if bar < 12 else 'B' if bar < 20 else 'C' if bar < 28 else 'A2' if bar < 36 else 'T'
        lvl = {'i': 0.8, 'A': 0.78, 'B': 0.6, 'C': 0.95, 'A2': 0.62, 'T': 0.8}[sec]
        snare_bar(m, b, lvl, ruff=(bar % 4 == 3), rim=(sec == 'B'))
        m.add(bass_drum(hv(0.5 if sec in ('A', 'C') else 0.4), f=52), b, rev=0.25, send='stone')
        if sec in ('A', 'C', 'A2'):
            m.add(bass_drum(hv(0.34), f=52), b + 2, rev=0.25, send='stone')
        for k in range(4):
            m.add(lp(membrane(62, hv(0.32), decay=0.12, slap=0.1, glide=0.1, length=0.5, dark=0.4), 300), b + k, pan=0.1, rev=0.2,
                  send='stone', human=0.01)
        if sec == 'C' and bar % 2 == 0:
            m.add(crash(hv(0.2), 1.5, f=520), b, pan=0.35, rev=0.3, send='hall')
    for b in (76, 140):
        m.add(timp_roll(hz(41), m.sec(4), 0.15, 0.7), b, rev=0.35, send='hall', gain=0.7)
    for b in (48, 64, 112):
        m.add(timp(hz(41), 0.5), b, rev=0.35, send='hall')
    return m.render()
