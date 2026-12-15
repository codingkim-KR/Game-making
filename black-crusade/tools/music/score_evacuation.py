# 검은 성전 — evacuation: "무너지는 수도". G minor, 156 bpm 4/4, 48 bars (loop ~74 s), hall + stone. The destroy
# ending: the grail broken, the capital coming down while its people are got out. Alarm bells in clusters, masonry
# falling (booms, rumbles, debris), a 16th-note string ostinato that never stops, war drums and toms. The city is only
# heard in pieces: the Dawn City head as a minor march (lockdown's cut, in G) thrown between horns, trumpets and
# trombones, choir cries at the ends. B: the whole minor theme in high violins over brass stabs. C: the street gives
# way - drums in half time, collapses, cracked bells, choirs sinking - and far off a single trumpet plays the head as
# it was, in major (the strings turn to G major under it), until a fall cuts it off. A': the head in stretto from every
# side. D: it sinks step by step (Gm, Fm, Ebm, D) as the city does; the ostinato climbs back to the top.
from motifs import *
from orch_ext import snare_roll, crash, bass_drum, cracked_bell, rumble
from score_lockdown import LOCK, LOCK_CH

MELODY_GAIN = 2.0
TITLE = '무너지는 수도'
BPM = 156
EQ = [(45, -2.5, 0.7), (3000, 1.5, 0.8)]

HEAD = "G4:1.5 A4:0.5 Bb4:1.5 D5:0.5 | C5:0.5 Bb4:0.5 A4:1 Bb4:2"
HEAD_MAJ = "G4:1.5 A4:0.5 B4:1.5 D5:0.5 | C5:0.5 B4:0.5 A4:1 B4:1.5 r:0.5"
HEAD_V = "G4:1.5 A4:0.5 Bb4:1.5 D5:0.5 | C5:0.5 Bb4:0.5 A4:1 F#4:2"           # leaning on the dominant
OST = (55, 55, 58, 55, 57, 55, 58, 55)
ALARM = ['G5', 'F5', 'D5', 'Bb4', 'A4', 'G4']


def ost(m, b0, bars, vel=0.5, seq=OST, body='cello', pan=-0.22, k=0):
    for j in range(bars * 16):
        mm = seq[j % len(seq)] + k
        m.add(spicc(hz(mm), m.sec(0.25), hv(vel * (1.3 if j % 4 == 0 else 1.0)), voices=3, body=body), b0 + j * 0.25, pan=pan,
              rev=0.1, send='stone', human=0.003)


def fall(m, beat, vel=0.8, pan=0.0, debris=10):
    """a building giving way: a boom, a rumble, then debris raining"""
    m.add(boom(vel, 85, 26, 2.6), beat, pan=pan, rev=0.35, send='hall')
    m.add(rumble(m.sec(6), vel * 0.8, 25, 170), beat, pan=pan, rev=0.35, send='hall')
    for i in range(debris):
        f = orch.R.uniform(300, 1100)
        x = metal(f, orch.R.uniform(0.25, 0.6), 0.6, decay=orch.R.uniform(0.08, 0.2), ratios=(1, 2.11, 2.93, 4.07, 1.43),
                  amps=[1, 0.5, 0.35, 0.2, 0.4], strike=0.6)
        m.add(lp(x, 3500), beat + 0.3 + orch.R.uniform(0, 1) ** 1.5 * 3.5, pan=pan + orch.R.uniform(-0.5, 0.5), gain=0.6, rev=0.3,
              send='stone')


def alarm(m, b0, beats, vel=0.4):
    """bells rung in haste: falling changes, uneven"""
    for k in range(int(beats * 2)):
        nm = ALARM[(k * 5 + k // 6) % len(ALARM)]
        m.add(tubular(hz(midi(nm)), hv(vel, 0.15), 3.0), b0 + k * 0.5 + orch.R.uniform(-0.04, 0.04), pan=-0.5 + 0.2 * (k % 6),
              rev=0.5, send='hall', human=0)


def render():
    m = Mix(BPM, 192, sends=('hall', 'stone'))
    intro = chseq("Gm:8 | Eb:4 | D:4", 0)
    A = chseq("Gm:8 | Cm:8 | Gm:8 | Eb:4 D:4", 16)
    B = tchseq(LOCK_CH, 48, 2)
    C = chseq("Gm:8 | G:8 | Ab:8 | D:8", 80)
    A2 = chseq("Gm:4 | Cm:4 | Gm:4 | D:4", 112) + tchseq(LOCK_CH.split('|', 4)[4], 128, 2)
    D = chseq("Gm:4 | Fm:4 | Ebm:4 | Dm:4 | Gm:4 | Fm:4 | Ebm:4 | D:4", 144)
    T = chseq("Gm:8 | Eb:4 | D:4", 176)
    allc = intro + A + B + C + A2 + D + T

    # ---- the ostinato, the basses, a low pedal under the break
    ost(m, 8, 2, 0.45)
    for seg_b0, bars, v in ((16, 8, 0.5), (48, 8, 0.52), (112, 8, 0.55), (176, 4, 0.5)):
        ost(m, seg_b0, bars, v)
    for i, b0 in enumerate(range(144, 176, 4)):
        ost(m, b0, 1, 0.55, seq=(50, 50, 54, 50, 52, 50, 54, 50) if i == 7 else OST, k=0 if i == 7 else [0, -2, -4, -5][i % 4])
    for b0, seq in ((80, OST), (88, (55, 55, 59, 55, 57, 55, 59, 55)), (96, (56, 56, 60, 56, 58, 56, 60, 56)),
                    (104, (57, 57, 62, 57, 54, 57, 62, 57))):
        ost(m, b0, 2, 0.32, seq=seq, body='viola', pan=-0.35)
    bassline(m, A + B + A2 + D + T, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.02, release=0.2), octave=1, vel=0.58,
             rev=0.12, send='stone', pattern=[(0, 0.75, 0), (0.75, 0.75, 0), (2, 0.75, 0), (2.75, 0.75, 0)])
    m.add(drone_bass(hz(midi('G1')), m.sec(32), 0.55, attack=0.6, release=1.0), 80, rev=0.35, send='hall')

    # ---- intro: alarm, a fall, the first cry
    alarm(m, 0, 14, 0.42)
    m.add(lp(cracked_bell(hz(midi('G2')), 0.6, 7.0, crack=0.6), 3500), 0, pan=0.3, rev=0.7, send='hall', dry=0.5)
    fall(m, 0.5, 0.8, pan=-0.3, debris=8)
    for nm in ('G3', 'Bb3', 'D4', 'G4'):
        m.add(choir(hz(midi(nm)), m.sec(1.6), 0.55, 'f', 'a', voices=6, attack=0.05, release=0.6), 4, rev=0.5, send='hall')
    for nm in ('Eb3', 'G3', 'Bb3', 'Eb4'):
        m.add(choir(hz(midi(nm)), m.sec(1.6), 0.5, 'f', 'o', voices=6, attack=0.05, release=0.6), 10, rev=0.5, send='hall')
    for nm in ('D2', 'A2', 'D3'):
        m.add(brass(hz(midi(nm)), m.sec(1.2), 0.75, kind='trombone', attack=0.012, release=0.3, sfz=0.8), 12, rev=0.3, send='hall')
        m.add(brass(hz(midi(nm)), m.sec(0.8), 0.7, kind='trombone', attack=0.012, release=0.3, sfz=0.8), 14, rev=0.3, send='hall')

    # ---- A: the head thrown around - horns, trumpets a fourth up, horns, trombones low; choir cries at the ends
    for b0, oct_, tr, kind, pan, head, cry in ((16, 0, 0, 'horn', 0.25, HEAD, ('D4', 'G4', 'Bb4')),
                                               (24, 0, 5, 'trumpet', -0.25, HEAD, ('G4', 'C5', 'Eb5')),
                                               (32, 0, 0, 'horn', 0.3, HEAD, ('D4', 'G4', 'Bb4')),
                                               (40, -1, 0, 'trombone', -0.1, HEAD_V, ('D4', 'F#4', 'A4'))):
        line(m, mel(head, b0, transpose=tr, oct_=oct_), horn_line, vel=0.88, pan=pan, rev=0.35, send='hall', kind=kind)
        for nm in cry:
            m.add(choir(hz(midi(nm)), m.sec(0.9), hv(0.55), 'm' if kind == 'trombone' else 'f', 'a', voices=6, attack=0.03,
                        release=0.4), b0 + 6, rev=0.45, send='hall')
    pad(m, A, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.15, release=0.4, body='viola'), 55, 67, nv=3, vel=0.28, rev=0.3, send='hall')

    # ---- B: the whole minor theme, high violins, brass stabs on 3+3+2, choir pad
    line(m, mel(LOCK, 48, transpose=2, oct_=1), section_line, vel=0.82, pan=-0.15, rev=0.35, send='hall', body='violin', legato_=0.97)
    line(m, mel(LOCK, 48, transpose=2), horn_line, vel=0.62, pan=0.25, rev=0.35, send='hall')
    for b, vs, d, sym in voicings(B, 50, 62, 3):
        for off in (0, 1.5, 3):
            if off < d:
                for k, mm in enumerate(vs):
                    m.add(brass(hz(mm), m.sec(0.4), hv(0.5), kind='trombone', voices=2, attack=0.01, release=0.18, sfz=0.6), b + off,
                          pan=(k - 1) * 0.3, rev=0.25, send='hall')
    pad(m, B, lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.2, release=0.5), 50, 62, nv=3, vel=0.4, rev=0.45, send='hall')

    # ---- C: the street gives way
    for b, p in ((81, 0.4), (93, -0.5), (99, 0.2), (105.5, -0.3)):
        fall(m, b, 0.85, pan=p, debris=12)
    m.add(lp(cracked_bell(hz(midi('D3')), 0.5, 7.0, crack=0.8, detune=-30), 3000), 84, pan=-0.4, rev=0.8, send='hall', dry=0.4)
    m.add(lp(cracked_bell(hz(midi('Ab2')), 0.45, 7.0, crack=0.9, detune=20), 3000), 100, pan=0.4, rev=0.8, send='hall', dry=0.4)
    for b0, chord_, low in ((80, ('G3', 'Bb3', 'D4', 'G4'), ('G2', 'D3', 'G3')), (96, ('Ab3', 'C4', 'Eb4', 'Ab4'), ('D3', 'F#3', 'A3'))):
        for nm in chord_:
            m.add(choir(hz(midi(nm)), m.sec(6), 0.45, 'f', 'a', voices=6, attack=0.3, release=1.0, vowel2='o'), b0, rev=0.55, send='hall')
        for nm in low:
            m.add(choir(hz(midi(nm)), m.sec(6), 0.45, 'm', 'o', voices=6, attack=0.3, release=1.0, vowel2='u'), b0 + 8, rev=0.55,
                  send='hall')
    far = lp(horn_line(to_line(mel(HEAD_MAJ, 88), m.spb, 0.6)[0], kind='trumpet'), 2500)
    cut = int(m.sec(5.0) * SR)
    far[cut:] *= np.exp(-np.arange(len(far) - cut) / (SR * 0.06))          # cut off by the fall at 93
    m.add(far, 88, pan=0.45, gain=0.85, rev=0.7, send='hall', dry=0.6)
    for b, vs, d, sym in voicings(C[1:], 67, 79, 3):
        for k, mm in enumerate(vs):
            x = bowed(hz(mm), m.sec(d), 0.2, voices=3, attack=2.5, release=0.4, body='violin', vib=0.0, bright=1.2, swell=1.0)
            nn = x.shape[1]
            x = x * (0.55 + 0.45 * np.abs(np.sin(np.pi * np.arange(nn) / SR * 12)))
            m.add(x, b, pan=0.3 + 0.1 * (k - 1), rev=0.25, send='hall')

    # ---- A': stretto - the head from every side, then the theme's second half in violins + trumpets
    for b0, tr, oct_, kind, pan in ((112, 0, 0, 'horn', 0.3), (113, 0, 1, 'trumpet', -0.3), (114, 0, -1, 'trombone', 0.0),
                                    (120, 0, 1, 'trumpet', 0.3), (121, 0, 0, 'horn', -0.3), (122, 0, -1, 'trombone', 0.0)):
        line(m, mel(HEAD, b0, transpose=tr, oct_=oct_), horn_line, vel=0.85, pan=pan, rev=0.35, send='hall', kind=kind)
    second = [n for n in mel(LOCK, 112, transpose=2) if n[0] >= 128]
    line(m, [(b, mm + 12, d) for b, mm, d in second], section_line, vel=0.82, pan=-0.15, rev=0.35, send='hall', body='violin')
    line(m, second, horn_line, vel=0.85, pan=0.25, rev=0.35, send='hall', kind='trumpet')
    pad(m, A2, lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.15, release=0.4), 50, 62, nv=3, vel=0.45, rev=0.45, send='hall')
    pad(m, A2, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.04, release=0.3), 46, 58, nv=3, vel=0.42, rev=0.3, send='hall')
    m.add(crash(0.55), 112, pan=0.3, rev=0.4, send='hall')
    fall(m, 116, 0.6, pan=0.5, debris=6)

    # ---- D: it sinks step by step
    for i, (b0, tr) in enumerate(((144, 0), (148, -2), (152, -4), (156, -5), (160, 0), (164, -2), (168, -4), (172, -5))):
        nl = mel(HEAD, b0, transpose=tr)
        if i == 7:
            nl = [(b, mm + 1 if mm % 12 == 5 else mm, d) for b, mm, d in nl]       # the last one turns to D major: F -> F#
        line(m, nl, horn_line, vel=0.85, pan=0.2 if i % 2 == 0 else -0.2, rev=0.35, send='hall', kind='horn' if i < 4 else 'trumpet')
        if i >= 4:
            line(m, [(b, mm - 12, d) for b, mm, d in nl], choir_line, vel=0.75, pan=0.0, rev=0.45, send='hall', sex='m', vowel='a',
                 voices=7)
    pad(m, D, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.1, release=0.3, body='viola'), 55, 67, nv=3, vel=0.3, rev=0.3, send='hall')
    for b in (144, 148, 152, 156, 160, 164, 168, 172):
        root = bass_of([s for bb, s, d in D if bb <= b][-1], 2)
        m.add(timp(hz(root if root <= 50 else root - 12), hv(0.7)), b, rev=0.3, send='hall')

    # ---- T: back to the top
    alarm(m, 186, 6, 0.35)
    m.add(cym_swell(m.sec(6), 0.5), 186, rev=0.4, send='hall')
    m.add(snare_roll(m.sec(4), 0.15, 0.65), 188, pan=-0.2, rev=0.2, send='stone')

    # ---- drums
    for bar in range(48):
        b = bar * 4
        sec = 'i' if bar < 4 else 'A' if bar < 12 else 'B' if bar < 20 else 'C' if bar < 28 else 'A2' if bar < 36 else 'D' if bar < 44 else 'T'
        if sec == 'i':
            if bar >= 2:
                for off, v in ((0, 0.8), (2, 0.7), (3, 0.5), (3.5, 0.6)):
                    m.add(war_drum(50, hv(v)), b + off, rev=0.25, send='stone')
            continue
        if sec == 'C':
            m.add(lp(war_drum(46, hv(0.85)), 600), b, rev=0.3, send='stone')
            if bar % 2 == 1:
                m.add(lp(war_drum(52, hv(0.6)), 600), b + 2.5, rev=0.3, send='stone')
            continue
        for off, v in ((0, 0.95), (0.75, 0.5), (1.5, 0.7), (2, 0.85), (2.75, 0.5), (3.5, 0.7)):
            m.add(war_drum(50 if off in (0, 2) else 58, hv(v)), b + off, pan=-0.05, rev=0.2, send='stone')
        for k, (off, f) in enumerate(((0.5, 150), (1, 120), (2.5, 150), (3, 120), (3.25, 175), (3.75, 135))):
            m.add(membrane(f, hv(0.42), decay=0.22, slap=0.35, glide=0.22, length=1.0, dark=1.5) * 0.8, b + off, pan=0.25 - 0.12 * (k % 3),
                  rev=0.15, send='stone')
        if bar % 2 == 0:
            m.add(timp(hz(43), hv(0.6)), b, rev=0.25, send='hall')
        if bar % 4 == 0:
            m.add(bass_drum(hv(0.5), f=48), b, rev=0.25, send='stone')
    for b in (44, 76, 108, 140):
        m.add(timp_roll(hz(43), m.sec(4), 0.2, 0.8), b, rev=0.3, send='hall', gain=0.7)
        m.add(snare_roll(m.sec(4), 0.15, 0.6), b, pan=-0.2, rev=0.2, send='stone')
    m.add(crash(0.5), 48, pan=-0.3, rev=0.4, send='hall')
    m.add(crash(0.5), 144, pan=0.3, rev=0.4, send='hall')
    return m.render()
