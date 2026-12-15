# 검은 성전 — boss_azel: "최초의 용사". A dorian/aeolian, 5/4 (3+2) at 150 bpm, 40 bars (loop 80 s), hall + cathedral.
# The final duel with the first hero. Azel's theme in full battle form, still in his limping 5/4: a spiccato 8th
# ostinato accented 3+2, war drums on the 3+2 points, timpani. A: the theme in horns and trombones. B: the wanderer
# himself - his fiddle, alone above the battle, sings the answer while women's voices hold the chords. C: the Holy
# Sword's head in trumpets (re-cut into 5/4) against Azel's head in the low brass - the same song, centuries apart.
# A': the theme with choir, strings in octaves and everything; the last bars hold the open fifth E and turn back.
from motifs import *
from orch_ext import fiddle, crash

MELODY_GAIN = 1.6
TITLE = '최초의 용사'
BPM = 150
EQ = [(50, -2, 0.7), (3000, 1.5, 0.8)]

HOLY5 = "A4:2 D5:3 | E5:1 F#5:1 G5:3 | A5:1.5 G5:0.5 F#5:1 D5:2 | E5:5 | A4:2 D5:3 | E5:1 F5:1 G5:3 | F5:1.5 E5:0.5 D5:1 B4:2 | A4:5"
HOLY5_CH = "D:5 | Em:2 G:3 | D:3 G:2 | A:5 | Dm:5 | C:2 Em:3 | Dm:3 G:2 | Am:5"
ACC = [1.0, .55, .7, .55, .8, .55, 1.0, .55, .8, .55]


def ost(m, chs, vel=0.5, body='cello', octave=3, pan=-0.2):
    """8ths, accented 3+2 (8th positions 0 and 6 of each 5/4 bar)"""
    pat = [1, 1, 3, 1, 2, 1, 1, 3, 4, 3]
    for b, sym, d in chs:
        ct = chord_tones(sym, octave)
        for k in range(int(round(d * 2))):
            pos = int(round(((b + k * 0.5) % 5) * 2))
            m.add(spicc(hz(ct[pat[pos]]), m.sec(0.4), hv(vel * ACC[pos]), voices=3, body=body), b + k * 0.5, pan=pan, rev=0.12,
                  send='hall', human=0.003)


def render():
    m = Mix(BPM, 200, sends=('hall', 'cathedral'), bar=5)
    intro = chseq("Am:10 | Em:5 | E:5", 0)
    A = chseq(AZEL_CH, 20)
    B = chseq(AZEL_CH, 60)
    C = chseq(HOLY5_CH, 100)
    A2 = chseq(AZEL_CH, 140)
    T = chseq("Em:10 | Am:5 | E:5", 180)
    allc = intro + A + B + C + A2 + T
    for seg, v in ((intro, 0.5), (A, 0.5), (B, 0.42), (C, 0.52), (A2, 0.55), (T, 0.5)):
        ost(m, seg, v)
    bassline(m, allc, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.02, release=0.25), octave=1, vel=0.55, rev=0.12,
             send='hall', pattern=[(0, 1.3, 0), (1.5, 1.3, 0), (3, 1.8, 0)])
    # ---- intro: brass hits on the 3+2 points, horn call of the open fifth
    for bar in range(4):
        b = bar * 5
        for off in (0, 3):
            for mm in (45, 52, 57):
                m.add(brass(hz(mm), m.sec(0.9 if off == 0 else 0.6), 0.65, kind='trombone', attack=0.012, release=0.25, sfz=0.7), b + off,
                      rev=0.3, send='hall')
    line(m, mel("A3:3 E4:2 | A4:5", 10), horn_line, vel=0.85, pan=0.2, rev=0.4, send='hall')
    # ---- A: Azel's theme in horns + trombones
    line(m, mel(AZEL, 20, oct_=1), horn_line, vel=0.9, pan=0.15, rev=0.35, send='hall')
    line(m, mel(AZEL, 20), horn_line, vel=0.75, pan=-0.1, rev=0.3, send='hall', kind='trombone')
    pad(m, A, lambda f, d, v: bowed(f, d, v, voices=3, attack=0.2, release=0.4, body='viola'), 55, 67, nv=3, vel=0.3, rev=0.3, send='hall')
    # ---- B: the fiddle alone above the battle, women hold the chords
    line(m, mel(AZEL, 60, oct_=1), lambda ln: fiddle(ln, vib=0.005, bow=0.09, bright=1.0, attack=0.12), vel=0.9, pan=0.1, rev=0.4, send='hall')
    pad(m, B, lambda f, d, v: choir(f, d, v, 'f', 'a', voices=6, attack=0.4, release=0.8), 62, 74, nv=3, vel=0.38, rev=0.5, send='cathedral')
    pad(m, B, lambda f, d, v: brass(f, d, v, kind='horn', attack=0.3, release=0.5), 50, 62, nv=3, vel=0.28, rev=0.35, send='hall')
    # ---- C: the Holy Sword's head (trumpets) against Azel's head (low brass)
    line(m, mel(HOLY5, 100), horn_line, vel=0.9, pan=0.25, rev=0.35, send='hall', kind='trumpet')
    line(m, mel(HOLY5, 100, oct_=-1), horn_line, vel=0.7, pan=0.3, rev=0.35, send='hall')
    line(m, mel("A2:3 E3:2 | D3:1 E3:1 F#3:1 E3:2 | D3:1.5 C3:0.5 B2:1 G2:2 | A2:5 | A2:3 E3:2 | D3:1 E3:1 F3:1 E3:2 | D3:1.5 C3:0.5 B2:1 G2:2 | A2:5", 100),
         horn_line, vel=0.85, pan=-0.2, rev=0.3, send='hall', kind='trombone')
    arp(m, C, lambda f, d, v: spicc(f, d, v, voices=3, body='violin'), [4, 5, 6, 5, 4, 5, 6, 7, 6, 5], 0.5, octave=4, vel=0.32, pan=0.3,
        rev=0.15, send='hall')
    # ---- A2: everything
    line(m, mel(AZEL, 140, oct_=1), choir_line, vel=0.66, pan=0.1, rev=0.5, send='cathedral', sex='f', vowel='a', voices=8)
    line(m, mel(AZEL, 140), choir_line, vel=0.66, pan=-0.1, rev=0.5, send='cathedral', sex='m', vowel='a', voices=8)
    line(m, mel(AZEL, 140, oct_=1), horn_line, vel=0.85, pan=0.15, rev=0.35, send='hall')
    line(m, mel(AZEL, 140, oct_=1), section_line, vel=0.5, pan=-0.2, rev=0.35, send='hall', body='violin')
    pad(m, A2, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.05, release=0.35), 46, 58, nv=3, vel=0.45, rev=0.3, send='hall')
    m.add(crash(0.5), 140, pan=0.3, rev=0.4, send='hall')
    # ---- T: open fifth on E, drums
    line(m, mel("E4:5 | B4:5 | A4:5 | G#4:5", 180), section_line, vel=0.6, pan=-0.15, rev=0.35, send='hall', body='violin')
    m.add(cym_swell(m.sec(5), 0.45), 195, rev=0.4, send='hall')
    # ---- drums: war drums on the 3+2 points (+pickups), rims, timpani
    for bar in range(40):
        b = bar * 5
        for off, v in ((0, 0.95), (1.5, 0.5), (3, 0.85), (4, 0.45), (4.5, 0.55)):
            m.add(war_drum(50 if off in (0, 3) else 60, hv(v)), b + off, pan=-0.05, rev=0.2, send='hall')
        if bar >= 4:
            for k in range(10):
                m.add(frame_drum(230, hv(0.36 if k in (0, 6) else 0.24), rim=True), b + k * 0.5, pan=0.25, rev=0.12, send='hall')
        sym = [s for bb, s, d in allc if bb <= b][-1]
        root = bass_of(sym, 2)
        m.add(timp(hz(root if root <= 50 else root - 12), hv(0.6)), b, rev=0.3, send='hall')
        m.add(timp(hz((root if root <= 50 else root - 12) + 7 if root + 7 <= 50 else root - 5), hv(0.45)), b + 3, rev=0.3, send='hall')
    for b in (55, 135, 175):
        m.add(timp_roll(hz(40), m.sec(5), 0.2, 0.75), b, rev=0.3, send='hall', gain=0.7)
    return m.render()
