# 검은 성전 — boss_hagen: "권양주 하겐". G minor/locrian (Ab, Db), 128 bpm 4/4, 44 bars (loop 82.5 s), stone + hall.
# The forge foreman who rules his workers by fear. A sledge hammer falls on every beat over a low-brass 'piston'
# ostinato (G . G G Bb . Ab G); steam bursts from the valves at the phrase joints. A: the workers' chant of the Red
# Furnace (furnace_keep), bent - D -> Db, A -> Ab - and sung by the forced male choir with horns. B: Hagen's own lash,
# a trombone/tuba line with tritone kicks, over cello 16ths and whip cracks. C: the machine - anvils in 3+3+2 against
# the hammer, brass stabs - while the violins remember the chant as it was. A': the bent chant in full. D: the hammer
# alone in the steam, the furnace's low line in the tuba, and the build back to the top.
from motifs import *
from orch_ext import steam, hammer, whip, snare_roll, crash, bass_drum
from score_furnace_keep import CHANT, LOW

MELODY_GAIN = 1.5
TITLE = '권양주 하겐'
BPM = 128
EQ = [(45, -2.5, 0.7), (2800, 1.5, 0.8)]

CHANT_BENT = "G3:0.75 G3:0.25 Bb3 C4 | Db4:2 C4:1.5 r:0.5 | Bb3 Ab3 G3 Ab3 | G3:3 r:1 | " \
             "Bb3:0.75 Bb3:0.25 C4 Db4 | Eb4:2 Db4:1.5 r:0.5 | C4 Bb3 A3 F#3 | G3:3 r:1"
CHANT_CH = "Gm:4 | Db:2 Fm:2 | Eb:4 | Gm:4 | Bbm:4 | Eb:2 Db:2 | Cm:2 D:2 | Gm:4"
CHANT_CH0 = "Gm:4 | Gm:2 Cm:2 | Gm:2 D:2 | Gm:4 | Bb:4 | Eb:2 Bb:2 | Cm:2 D:2 | Gm:4"     # as the furnace sang it
LASH = "G2:1.5 Db3:0.5 C3:1 G2:1 | Bb2:1.5 A2:0.5 Ab2:2 | G2:1.5 Db3:0.5 C3:1 Eb3:1 | D3:4 | " \
       "G3:1.5 F3:0.5 Eb3:1 Db3:1 | C3:1.5 Bb2:0.5 Ab2:2 | G2:1 Ab2:1 Bb2:1 Db3:1 | C3:2 D3:2"
LASH_CH = "Gm:4 | Gm:2 Ab:2 | Cm:4 | D:4 | Eb7:4 | Ab:4 | Gm:2 Bbm:2 | Cm:2 D:2"
PISTON = [(0, 0), (1, 0), (1.5, 0), (2, 3), (3, 1), (3.5, 0)]      # (beat, semitones over the pedal) per bar


def piston(m, b0, bars, root=43, vel=0.6, bass=0.45):
    """the low-brass piston: trombones + tuba (+ basses spiccato) on a pedal"""
    for i in range(bars):
        b = b0 + i * 4
        for off, iv in PISTON:
            acc = 1.25 if off in (0, 2) else 1.0
            mm = root + iv
            m.add(brass(hz(mm + 12), m.sec(0.36), hv(vel * acc), kind='trombone', voices=3, attack=0.01, release=0.12, sfz=0.6),
                  b + off, pan=0.15, rev=0.2, send='stone')
            m.add(brass(hz(mm), m.sec(0.36), hv(vel * acc * 0.85), kind='tuba', voices=2, attack=0.012, release=0.12, sfz=0.5),
                  b + off, pan=-0.05, rev=0.15, send='stone')
            if bass:
                m.add(spicc(hz(mm), m.sec(0.25), hv(bass * acc), voices=3, body='bass'), b + off, pan=-0.2, rev=0.1, send='stone')


def hammers(m, b0, bars, beats=(0, 1, 2, 3), vel=0.75):
    for i in range(bars):
        b = b0 + i * 4
        for k in beats:
            v = vel * (1.0 if k % 2 == 0 else 0.72)
            m.add(hammer(hv(v), f=1175 * (1 + 0.004 * ((i + k) % 3))), b + k, pan=0.28, rev=0.25, send='stone', human=0.005)


def helpers(m, b0, bars, vel=0.28):
    """the smith's helpers: lighter anvils between the hammer blows"""
    for i in range(bars):
        b = b0 + i * 4
        for off, v in ((0.5, 1.0), (1.5, 0.8), (2.5, 1.0), (2.75, 0.6), (3.5, 0.8)):
            m.add(anvil(1568 * (1 + 0.003 * (i % 2)), hv(vel * v), 1.0), b + off, pan=-0.45, rev=0.3, send='stone', human=0.006)


def vent(m, beat, dur=1.2, vel=0.6, pan=0.5, bright=1.0, whistle=0.0):
    m.add(steam(dur, vel, bright, whistle), beat, pan=pan, rev=0.35, send='stone', human=0)


def crack(m, beat, vel=0.6, pan=-0.3):
    """whip: placed so that the crack (0.175 s in) lands on the beat"""
    m.add(whip(vel), beat - 0.175 / m.spb, pan=pan, rev=0.3, send='stone', human=0)


def tremolo(m, chs, lo, hi, vel=0.2, rate=12.0, pan=0.35, nv=3):
    for b, vs, d, sym in voicings(chs, lo, hi, nv):
        for k, mm in enumerate(vs):
            x = bowed(hz(mm), m.sec(d), vel, voices=3, attack=0.05, release=0.3, body='violin', vib=0.0, bright=1.1)
            n = x.shape[1]
            x = x * (0.55 + 0.45 * np.abs(np.sin(np.pi * np.arange(n) / SR * rate)))
            m.add(x, b, pan=pan + 0.1 * (k - 1), rev=0.25, send='hall')


def ost16(m, b0, bars, vel=0.45, seq=(43, 43, 44, 43, 46, 43, 44, 43)):
    for k in range(bars * 16):
        mm = seq[k % len(seq)]
        m.add(spicc(hz(mm), m.sec(0.25), hv(vel * (1.3 if k % 4 == 0 else 1.0)), voices=3, body='cello'), b0 + k * 0.25,
              pan=-0.25, rev=0.1, send='stone')


def render():
    m = Mix(BPM, 176, sends=('stone', 'hall'))
    intro = chseq("Gm:8 | Db:4 | D:4", 0)
    A = chseq(CHANT_CH, 16)
    B = chseq(LASH_CH, 48)
    C = chseq(CHANT_CH0, 80)
    A2 = chseq(CHANT_CH, 112)
    D = chseq("Gm:8 | Fm:4 | D:4 | Gm:8 | Db:4 | D:4", 144)
    low_brass = lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.06, release=0.4)

    # ---- the piston (pedal G) - everywhere but B and the breakdown
    piston(m, 0, 4, vel=0.62)
    piston(m, 16, 8, vel=0.55)
    piston(m, 80, 8, vel=0.5, bass=0.4)
    piston(m, 112, 8, vel=0.6)
    piston(m, 160, 4, vel=0.42, bass=0.3)
    bassline(m, intro + A + C + A2, drone_bass, octave=1, vel=0.42, rev=0.25, send='hall')

    # ---- intro: a sforzando tritone chord, steam, the horns' pedal swelling into the chant
    for mm, kind in ((43, 'tuba'), (55, 'trombone'), (61, 'trombone'), (67, 'horn')):
        m.add(brass(hz(mm), m.sec(1.6), 0.8, kind=kind, voices=3, attack=0.01, release=0.4, sfz=0.8), 0, rev=0.3, send='hall')
    line(m, mel("G4:7 r:1 | Ab4:3.5 r:0.5 A4:3.5 r:0.5", 0), horn_line, vel=0.55, pan=0.3, rev=0.4, send='hall')
    pad(m, intro[1:], lambda f, d, v: choir(f, d, v, 'm', 'u', voices=6, attack=0.6, release=0.6), 50, 62, nv=3, vel=0.4,
        rev=0.45, send='hall')

    # ---- A: the bent chant - forced male choir + horns; strings low and a high tremolo
    line(m, mel(CHANT_BENT, 16), choir_line, vel=0.88, pan=0.0, rev=0.4, send='hall', sex='m', vowel='a', voices=8)
    line(m, mel(CHANT_BENT, 16), horn_line, vel=0.6, pan=0.25, rev=0.35, send='hall')
    pad(m, A, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.25, release=0.5, body='cello', bright=0.8), 48, 60, nv=3,
        vel=0.3, rev=0.3, send='hall')
    tremolo(m, A, 72, 84, vel=0.13)

    # ---- B: Hagen's lash - trombones/tuba (horns an octave up), cello 16ths, whips, violins hanging high
    lash = mel(LASH, 48)
    line(m, lash, horn_line, vel=0.92, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    line(m, [(b, mm - 12, d) for b, mm, d in lash], horn_line, vel=0.75, pan=0.05, rev=0.25, send='hall', kind='tuba')
    line(m, mel(LASH, 48, oct_=1), horn_line, vel=0.7, pan=0.25, rev=0.3, send='hall')
    ost16(m, 48, 8, 0.45)
    bassline(m, B, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.02, release=0.2), octave=1, vel=0.55, rev=0.12,
             send='stone', pattern=[(0, 0.75, 0), (1.5, 0.75, 0), (3, 0.75, 0)])
    tremolo(m, B, 70, 82, vel=0.16, pan=-0.3)
    for b, vs, d, sym in voicings(B, 52, 64, 3):
        for k, mm in enumerate(vs):
            m.add(choir(hz(mm), m.sec(0.8), hv(0.45), 'm', 'a', voices=5, attack=0.03, release=0.35), b + 3.5 if d >= 4 else b,
                  pan=(k - 1) * 0.3, rev=0.45, send='hall')
    for b in (54, 62, 70, 78):
        crack(m, b, 0.6, pan=-0.35 if b % 16 else 0.35)

    # ---- C: the machine - brass stabs on 3+3+2, anvils across the hammer; the violins remember the chant as it was
    line(m, mel(CHANT, 80, oct_=1), section_line, vel=0.72, pan=-0.15, rev=0.4, send='hall', body='violin', legato_=1.02)
    line(m, mel(CHANT, 80, oct_=1), choir_line, vel=0.42, pan=0.2, rev=0.5, send='hall', sex='f', vowel='u', voices=6)
    for b, vs, d, sym in voicings(C, 50, 64, 3):
        for off in (0, 1.5, 3):
            if off < d:
                for k, mm in enumerate(vs):
                    m.add(brass(hz(mm), m.sec(0.45), hv(0.5), kind='trombone', voices=2, attack=0.01, release=0.18, sfz=0.6), b + off,
                          pan=(k - 1) * 0.3, rev=0.25, send='hall')
    for bar in range(20, 28):
        for off in (0, 1.5, 3):
            m.add(anvil(1397, hv(0.32), 1.0), bar * 4 + off + 0.5, pan=-0.5, rev=0.3, send='stone')

    # ---- A2: the bent chant in full
    line(m, mel(CHANT_BENT, 112), choir_line, vel=0.9, pan=-0.05, rev=0.4, send='hall', sex='m', vowel='a', voices=8)
    line(m, mel(CHANT_BENT, 112), horn_line, vel=0.75, pan=0.2, rev=0.35, send='hall')
    line(m, mel(CHANT_BENT, 112, oct_=1), horn_line, vel=0.75, pan=0.3, rev=0.35, send='hall', kind='trumpet')
    line(m, mel(CHANT_BENT, 112, oct_=1), section_line, vel=0.55, pan=-0.25, rev=0.35, send='hall', body='violin')
    pad(m, A2, low_brass, 46, 58, nv=3, vel=0.45, rev=0.3, send='hall', pan_spread=0.35)
    tremolo(m, A2, 74, 86, vel=0.12)
    m.add(crash(0.5), 112, pan=0.3, rev=0.4, send='hall')

    # ---- D: breakdown - the hammer alone in the steam; the furnace's low line in the tuba; the build
    m.add(drone_bass(hz(31), m.sec(16), 0.5, attack=0.4, release=0.8), 144, rev=0.3, send='hall')
    line(m, mel(LOW, 144)[:8], horn_line, vel=0.85, pan=0.0, rev=0.3, send='hall', kind='tuba')
    line(m, mel(LOW, 144, oct_=1)[:8], horn_line, vel=0.6, pan=0.15, rev=0.3, send='hall', kind='trombone')
    for nm in ('G2', 'Db3', 'G3'):
        m.add(choir(hz(midi(nm)), m.sec(15), 0.35, 'm', 'u', voices=6, attack=2.5, release=1.5), 144, rev=0.6, send='hall')
    tremolo(m, chseq("Gm:8 | Db:4 | D:4", 160), 67, 79, vel=0.14)
    m.add(snare_roll(m.sec(4), 0.15, 0.65), 172, pan=-0.15, rev=0.2, send='stone')
    m.add(timp_roll(hz(43), m.sec(4), 0.2, 0.8), 172, rev=0.3, send='hall', gain=0.75)
    m.add(cym_swell(m.sec(4), 0.5), 172, rev=0.4, send='hall')

    # ---- hammer on the beat, helpers between, steam at the joints
    hammers(m, 0, 4, vel=0.75)
    hammers(m, 16, 8, vel=0.72)
    hammers(m, 48, 8, beats=(0, 2), vel=0.72)
    hammers(m, 80, 8, vel=0.7)
    hammers(m, 112, 8, vel=0.78)
    hammers(m, 144, 4, beats=(0, 2), vel=0.85)
    hammers(m, 160, 4, vel=0.7)
    helpers(m, 16, 8, 0.24)
    helpers(m, 112, 8, 0.27)
    for b, d, v, p in ((0, 1.6, 0.75, 0.5), (8, 1.0, 0.5, -0.5), (15.5, 0.6, 0.45, 0.4), (16, 1.2, 0.6, -0.5), (32, 1.2, 0.55, 0.5),
                       (47.5, 0.6, 0.45, -0.4), (48, 1.4, 0.65, 0.5), (64, 1.2, 0.55, -0.5), (79.5, 0.6, 0.5, 0.4),
                       (80, 1.2, 0.6, -0.5), (96, 1.2, 0.55, 0.5), (111.5, 0.6, 0.5, -0.4), (112, 1.6, 0.7, 0.5),
                       (128, 1.2, 0.6, -0.5), (144, 2.4, 0.75, 0.5), (148, 1.0, 0.5, -0.5), (152, 2.4, 0.7, -0.4),
                       (156, 1.0, 0.5, 0.5), (160, 1.6, 0.6, 0.45), (168, 1.0, 0.5, -0.45)):
        vent(m, b, d, v, p, whistle=0.5 if d > 2 else 0.0)

    # ---- drums
    for bar in range(44):
        b = bar * 4
        sec = 'i' if bar < 4 else 'A' if bar < 12 else 'B' if bar < 20 else 'C' if bar < 28 else 'A2' if bar < 36 else 'D'
        if sec == 'D' and bar < 40:
            m.add(war_drum(46, hv(0.8)), b, rev=0.3, send='stone')
            m.add(boom(0.45, 70, 30, 1.8), b, rev=0.3, send='stone')
            continue
        pat = [(0, 0.9), (2, 0.75), (3.5, 0.5)] if sec in ('i', 'D') else [(0, 0.95), (1.75, 0.45), (2, 0.85), (3.5, 0.55), (3.75, 0.45)]
        for off, v in pat:
            m.add(war_drum(52 if off in (0, 2) else 60, hv(v)), b + off, pan=-0.05, rev=0.2, send='stone')
        if sec in ('A', 'C', 'A2'):
            for k in range(8):
                m.add(frame_drum(230, hv(0.26 if k % 2 else 0.34), rim=True), b + k * 0.5 + 0.25, pan=0.3, rev=0.15, send='stone')
        if sec == 'A2' or (sec == 'B' and bar % 2 == 0):
            m.add(timp(hz(43 if bar % 2 == 0 else 38), hv(0.6)), b, rev=0.3, send='hall')
        if bar % 4 == 0 and sec != 'B':
            m.add(bass_drum(hv(0.5), f=46), b, rev=0.3, send='stone')
    for b in (44, 76, 108, 140):
        m.add(timp_roll(hz(43), m.sec(4), 0.15, 0.7), b, rev=0.3, send='hall', gain=0.7)
    return m.render()
