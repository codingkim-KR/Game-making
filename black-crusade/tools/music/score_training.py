# 검은 성전 — training: "로웬의 가르침". Bb major, 100 bpm, 40 bars (loop 96 s), stone hall.
# Intro: viola spiccato ostinato + frame-drum march. A: solo horn sings Rowen's theme (rising sixth F-D).
# A': violins take the theme, horn answers an octave below. B: G minor - cellos, a shadow of what is coming.
# A'': brass choir + strings + timpani, noble and steady. Outro thins back to the ostinato.
from motifs import *

MELODY_GAIN = 1.25
TITLE = '로웬의 가르침'
BPM = 100

B_MEL = "G3:2 Bb3 D4 | C4:2 Bb3 A3 | Bb3:2 G3:2 | D4:4 | Eb4:2 D4 C4 | Bb3:2 A3 G3 | A3:1.5 Bb3:0.5 C4 A3 | D4:4"
B_CH = "Gm:4 | F:4 | Eb:4 | D:4 | Cm:4 | Gm:4 | D7:4 | D:4"


def render():
    m = Mix(BPM, 160, sends=('stone', 'hall'))
    intro = chseq("Bb:4 | Gm:4 | Eb:4 | F:4", 0)
    A = chseq(ROWEN_CH, 16)
    A1 = chseq(ROWEN_CH, 48)
    B = chseq(B_CH, 80)
    A2 = chseq(ROWEN_CH, 112)
    outro = chseq("Bb:4 | Eb:4 | Bb/F:4 | F:4", 144)
    allc = intro + A + A1 + B + A2 + outro
    sp = lambda f, d, v: spicc(f, d, v, voices=3, body='viola')
    # ostinato everywhere (softer under the solo horn)
    for seg, v in ((intro, 0.5), (A, 0.38), (A1, 0.42), (B, 0.4), (A2, 0.48), (outro, 0.45)):
        arp(m, seg, sp, [1, 3, 4, 3, 2, 3, 4, 3], 0.5, octave=3, vel=v, pan=-0.25, rev=0.2, send='stone', accent=1.25)
    # bass: cello + bass on roots, half notes
    bassline(m, allc, lambda f, d, v: bowed(f, d, v, voices=3, body='cello', attack=0.05, release=0.3), octave=2, vel=0.55,
             rev=0.2, send='stone', pattern=[(0, 2, 0), (2, 2, 0)])
    bassline(m, allc, lambda f, d, v: pizz(f, d, v, body='bass'), octave=1, vel=0.6, rev=0.15, send='stone', pattern=[(0, 1, 0)])
    # string pads
    sb = lambda f, d, v: bowed(f, d, v, voices=3, attack=0.4, release=0.6, body='viola')
    pad(m, A + A1, sb, 55, 70, nv=3, vel=0.28, rev=0.35, send='hall')
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.5, release=0.8, body='cello'), 50, 65, nv=3, vel=0.32, rev=0.4, send='hall')
    pad(m, A2, sb, 58, 74, nv=3, vel=0.36, rev=0.35, send='hall')
    # melodies
    line(m, mel("F3", 15) + mel(ROWEN, 16), horn_line, vel=0.8, pan=0.1, rev=0.35, send='hall')
    line(m, mel("F4", 47) + mel(ROWEN, 48, oct_=1), section_line, vel=0.7, pan=-0.12, rev=0.35, send='hall', body='violin')
    line(m, mel("r:4 | r:2 A3 Bb3 | C4:4 | r:4 | Bb3:2 C4:2 | D4:4 | r:4 | D4:4", 48), horn_line, vel=0.5, pan=0.25, rev=0.35, send='hall')
    line(m, mel(B_MEL, 80), cello, vel=0.8, pan=0.05, rev=0.35, send='hall')
    line(m, mel("r:16 | G4:4 | F4:4 | Eb4:2 D4:2 | F#4:4", 80), section_line, vel=0.45, pan=-0.2, rev=0.4, send='hall', body='violin')
    line(m, mel("F4", 111) + mel(ROWEN, 112, oct_=1), section_line, vel=0.75, pan=-0.12, rev=0.35, send='hall', body='violin')
    line(m, mel("F3", 111) + mel(ROWEN, 112), horn_line, vel=0.85, pan=0.15, rev=0.35, send='hall')
    pad(m, A2, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.08, release=0.4), 46, 60, nv=3, vel=0.45, rev=0.35, send='hall')
    line(m, mel("D4:4 | Eb4:2 C4:2 | D4:4 | C4:4", 144), horn_line, vel=0.55, pan=0.1, rev=0.4, send='hall')
    # percussion: march
    for bar in range(40):
        b = bar * 4
        lvl = 0.8 if 28 <= bar < 36 else 0.6
        m.add(frame_drum(105, hv(0.55 * lvl / 0.6)), b, pan=0.0, rev=0.2, send='stone')
        m.add(frame_drum(105, hv(0.38 * lvl / 0.6)), b + 2, pan=0.0, rev=0.2, send='stone')
        m.add(frame_drum(190, hv(0.22), rim=True), b + 1, pan=0.2, rev=0.2, send='stone')
        m.add(frame_drum(190, hv(0.22), rim=True), b + 3, pan=0.2, rev=0.2, send='stone')
        if bar >= 4:
            m.add(frame_drum(190, hv(0.14), rim=True), b + 3.5, pan=0.25, rev=0.2, send='stone')
        if 28 <= bar < 36:
            m.add(tamb(hv(0.25)), b + 1, pan=-0.3, rev=0.2, send='stone')
            m.add(tamb(hv(0.25)), b + 3, pan=-0.3, rev=0.2, send='stone')
    for b, f in ((16, 46), (48, 46), (80, 43), (112, 46), (128, 46)):
        m.add(timp(hz(f), 0.6), b, rev=0.3, send='hall')
    m.add(timp_roll(hz(41), m.sec(4), 0.15, 0.7), 108, rev=0.3, send='hall', gain=0.8)
    return m.render()
