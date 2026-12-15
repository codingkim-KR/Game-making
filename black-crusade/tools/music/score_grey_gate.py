# 검은 성전 — grey_gate: "회색문 공방전". C minor, 112 bpm, 40 bars (loop ~86 s), stone hall.
# Cello/bass spiccato 16th ostinato + war drums drive the siege; trombones answer with stabs; horns sing a minor
# lament, low brass hammers the phrygian Db; a breakdown (drums, anvils, humming men) builds into the climax where
# horns + violins carry the Holy Sword motif (transposed to C, dorian A natural = hope under siege).
from motifs import *

MELODY_GAIN = 1.6
TITLE = '회색문 공방전'
BPM = 112

HORN_A = "G3:1 C4:2 D4:1 | Eb4:3 D4:1 | C4:2 Bb3:1 Ab3:1 | G3:4 | G3:1 C4:2 D4:1 | Eb4:2 F4:1 G4:1 | Ab4:2 G4:1 F4:1 | G4:4"
LOW_B = "C3:2 Db3:2 | C3:1 Bb2:1 Ab2:2 | G2:3 Ab2:1 | G2:4 | C3:2 Db3:2 | Eb3:1 Db3:1 C3:2 | Bb2:2 Ab2:2 | G2:4"
HOLY_C = mel(HOLY, 0, transpose=-2)


def render():
    m = Mix(BPM, 160, sends=('stone', 'hall'))
    CH1 = "Cm:4 | Cm:4 | Ab:4 | G:4"
    intro = chseq(CH1, 0)
    A = chseq("Cm:4 | Cm:4 | Ab:4 | G:4 | Cm:4 | Eb:4 | Fm:4 | G:4", 16)
    B = chseq("Cm:2 Db:2 | Ab:4 | G:4 | G:4 | Cm:2 Db:2 | Ab:4 | Bbm:2 Fm:2 | G:4", 48)
    brk = chseq("Cm:16 | Ab:8 | G:8", 80)
    C = chseq("Cm:2 F:2 | Gm:2 Bb:2 | F:2 Dm:2 | Gsus4:2 G:2 | Cm:2 Fm:2 | Eb:4 | Fm:2 G7:2 | Cm:4", 112)
    out = chseq("Cm:4 | Ab:4 | Fm:4 | G:4", 144)
    sp = lambda f, d, v: spicc(f, d, v, voices=3, body='cello')
    pat = [0, 1, 1, 2, 1, 1, 3, 1, 0, 1, 2, 1, 3, 2, 1, 2]
    for seg, v in ((intro, 0.55), (A, 0.5), (B, 0.55), (C, 0.6), (out, 0.55)):
        arp(m, seg, sp, pat, 0.25, octave=3, vel=v, pan=-0.2, rev=0.15, send='stone', accent=1.35)
    arp(m, brk[1:], sp, [0, None, None, 0, None, None, 0, None], 0.25, octave=3, vel=0.5, pan=-0.2, rev=0.15, send='stone')
    # violins: high spiccato in B and C
    arp(m, B + C, lambda f, d, v: spicc(f, d, v, voices=3, body='violin'), [4, 5, 6, 5], 0.25, octave=4, vel=0.32, pan=0.3,
        rev=0.2, send='hall', accent=1.2)
    # basses
    bassline(m, intro + A + B + C + out, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.03, release=0.25),
             octave=1, vel=0.6, rev=0.15, send='stone', pattern=[(0, 1.5, 0), (1.5, 0.5, 0), (2, 2, 0)])
    bassline(m, brk, drone_bass, octave=1, vel=0.6, rev=0.3, send='hall')
    # trombone stabs
    tb = lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.015, release=0.25, sfz=0.6)
    for seg in (A, out):
        for b, vs, d, sym in voicings(seg, 43, 58, 3):
            for k, mm in enumerate(vs):
                for off, dd in ((0, 0.75), (1.5, 0.4)):
                    if off < d:
                        m.add(tb(hz(mm), m.sec(dd), hv(0.55)), b + off, pan=(k - 1) * 0.3, rev=0.25, send='hall')
    # horns: lament (A), low brass phrygian line (B)
    line(m, mel(HORN_A, 16), horn_line, vel=0.75, pan=0.15, rev=0.35, send='hall')
    line(m, mel(HORN_A, 16, transpose=-12), horn_line, vel=0.5, pan=0.2, rev=0.35, send='hall', kind='trombone')
    line(m, mel(LOW_B, 48), horn_line, vel=0.85, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    line(m, mel(LOW_B, 48, transpose=-12), horn_line, vel=0.7, pan=0.0, rev=0.25, send='hall', kind='tuba')
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.3, release=0.5, body='viola'), 55, 67, nv=3, vel=0.3, rev=0.35, send='hall')
    # breakdown: humming men, anvils (siege engines), drone
    pad(m, brk, lambda f, d, v: choir(f, d, v, 'm', 'o', voices=6, attack=1.2, release=1.5), 48, 60, nv=3, vel=0.5, rev=0.5, send='hall')
    for k in range(8):
        m.add(anvil(860, hv(0.35), 1.2), 80 + k * 4 + 3, pan=0.5, rev=0.4, send='stone')
    m.add(cym_swell(m.sec(8), 0.5), 104, rev=0.4, send='hall')
    # climax: Holy Sword motif (C dorian) in horns + violins, choir, brass pad
    hc = shift(HOLY_C, 112)
    line(m, hc, horn_line, vel=0.9, pan=0.15, rev=0.35, send='hall')
    line(m, [(b, mm + 12, d) for b, mm, d in hc], section_line, vel=0.7, pan=-0.15, rev=0.35, send='hall', body='violin')
    pad(m, C, lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.3, release=0.8), 50, 62, nv=3, vel=0.55, rev=0.45, send='hall')
    pad(m, C, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.06, release=0.4), 46, 58, nv=3, vel=0.5, rev=0.35, send='hall')
    # war drums
    for bar in range(40):
        b = bar * 4
        if 20 <= bar < 28:
            hits = [(0, 0.8), (2, 0.55)] if bar < 26 else [(0, 0.8), (1, 0.5), (2, 0.7), (3, 0.55), (3.5, 0.6)]
            if bar >= 26:
                for k in range(16):
                    m.add(frame_drum(200, hv(0.15 + 0.25 * k / 16 + (bar - 26) * 0.15), rim=True), b + k * 0.25, pan=0.25, rev=0.2, send='stone')
        else:
            hits = [(0, 0.9), (1.5, 0.55), (2, 0.75), (3, 0.6), (3.5, 0.5)]
        for off, v in hits:
            m.add(war_drum(52 if off in (0, 2) else 62, hv(v)), b + off, pan=-0.05, rev=0.25, send='stone')
        if not (20 <= bar < 26):
            for off in (0.5, 1, 2.5, 3.25, 3.75):
                m.add(frame_drum(140, hv(0.3)), b + off, pan=0.2, rev=0.2, send='stone')
        if bar >= 28 and bar < 36:
            m.add(timp(hz(48 if bar % 2 == 0 else 43), 0.6), b, rev=0.3, send='hall')
    return m.render()
