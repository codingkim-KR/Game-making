# 검은 성전 — boss_beast: "회색문의 거수". E phrygian/minor, 140 bpm, 48 bars (loop ~82 s), stone hall.
# Taiko-style war drums in driving 8ths/16ths, trombone+tuba riff (E-E-E-G-F, then the tritone Bb), cello 16th
# ostinato with the phrygian F, male choir stabs, anvil/chain hits; horns throw a heroic line against the beast.
from motifs import *

MELODY_GAIN = 1.8
TITLE = '회색문의 거수'
BPM = 140

RIFF = "E2:0.75 E2:0.75 E2:0.5 G2 F2 | E2:0.75 E2:0.75 E2:0.5 Bb2 A2"
HERO = "B3:2 E4:2 | F#4 G4 A4:2 | B4:3 A4 | G4:2 F#4:2 | E4:2 G4:2 | A4 B4 C5:2 | B4:2 A4 F#4 | B4:4"
HIGH = "E5:2 F5:2 | G5:3 F5 | E5:2 D5:2 | E5:4 | E5:2 F5:2 | G5:2 Bb5:2 | A5:4 | B5:4"


def riff_at(m, b0, bars, vel=0.75, octs=(0, -12)):
    nl = []
    for k in range(bars // 2):
        nl += mel(RIFF, b0 + k * 8)
    for o in octs:
        kind = 'trombone' if o == 0 else 'tuba'
        for b, mm, d in nl:
            x = brass(hz(mm + 12 + o), m.sec(d * 0.85), hv(vel), kind=kind, voices=3, attack=0.012, release=0.2, sfz=0.7)
            m.add(x, b, pan=0.1 if o == 0 else -0.05, rev=0.25, send='hall')


def ost_at(m, b0, bars, vel=0.55, notes_=(52, 52, 53, 52, 55, 52, 53, 52), body='cello'):
    for k in range(bars * 16):
        mm = notes_[k % len(notes_)]
        acc = 1.3 if k % 4 == 0 else 1.0
        m.add(spicc(hz(mm), m.sec(0.25), hv(vel * acc), voices=3, body=body), b0 + k * 0.25, pan=-0.25, rev=0.12, send='stone')


def render():
    m = Mix(BPM, 192, sends=('stone', 'hall'))
    # intro: tremolo pedal + rips
    m.add(drone_bass(hz(28), m.sec(16), 0.7, attack=0.5, release=0.5), 0, rev=0.3, send='hall')
    for b in (0, 8):
        m.add(brass(hz(40), m.sec(1.5), 0.8, kind='tuba', attack=0.15, release=0.3, sfz=0.5), b + 6, rev=0.3, send='hall')
    ost_at(m, 0, 4, 0.4, (40, 40, 40, 40))
    # A (5-12): riff + ostinato
    riff_at(m, 16, 8, 0.75)
    ost_at(m, 16, 8, 0.5)
    # B (13-20): heroic horns over riff, choir stabs
    riff_at(m, 48, 8, 0.65)
    ost_at(m, 48, 8, 0.5)
    line(m, mel(HERO, 48), horn_line, vel=0.85, pan=0.2, rev=0.3, send='hall')
    line(m, mel(HERO, 48, transpose=-12), horn_line, vel=0.6, pan=0.25, rev=0.3, send='hall', kind='trombone')
    for k in range(4):
        b = 48 + k * 8
        for mm in (52, 59, 64):
            m.add(choir(hz(mm), m.sec(0.9), hv(0.6), 'm', 'a', voices=6, attack=0.04, release=0.35), b + 7, rev=0.4, send='hall')
    # C (21-28): tense harmony, violins high 16ths, trombone chords
    Cc = chseq("C:4 | D:4 | Em:4 | Em:4 | C:4 | Bb:4 | A:4 | B:4", 80)
    arp(m, Cc, lambda f, d, v: spicc(f, d, v, voices=3, body='violin'), [4, 5, 6, 5, 7, 6, 5, 4], 0.25, octave=4, vel=0.35,
        pan=0.3, rev=0.15, send='hall')
    line(m, mel(HIGH, 80), section_line, vel=0.7, pan=-0.15, rev=0.35, send='hall', body='violin')
    pad(m, Cc, lambda f, d, v: brass(f, d, v, kind='trombone', attack=0.03, release=0.3, sfz=0.4), 47, 60, nv=3, vel=0.6, rev=0.3, send='hall')
    bassline(m, Cc, lambda f, d, v: bowed(f, d, v, voices=3, body='bass', attack=0.02, release=0.2), octave=1, vel=0.65, rev=0.15,
             send='stone', pattern=[(k * 0.5, 0.45, 0) for k in range(8)])
    # A' (29-36): riff + choir long tones + anvils
    riff_at(m, 112, 8, 0.8)
    ost_at(m, 112, 8, 0.55)
    pad(m, chseq("Em:8 | C:8 | Em:8 | B:8", 112), lambda f, d, v: choir(f, d, v, 'm', 'a', voices=6, attack=0.4, release=0.8),
        47, 62, nv=3, vel=0.55, rev=0.45, send='hall')
    for k in range(16):
        m.add(anvil(1180, hv(0.3), 1.0), 112 + k * 2 + 1.5, pan=0.5, rev=0.3, send='stone')
    # B' (37-44): heroic horns + violins octave + full drums
    riff_at(m, 144, 8, 0.7)
    ost_at(m, 144, 8, 0.5)
    line(m, mel(HERO, 144), horn_line, vel=0.9, pan=0.2, rev=0.3, send='hall')
    line(m, mel(HERO, 144, oct_=1), section_line, vel=0.7, pan=-0.2, rev=0.35, send='hall', body='violin')
    pad(m, chseq("Em:4 | Em:4 | G:4 | D:4 | C:4 | Am:4 | B:4 | B:4", 144), lambda f, d, v: bowed(f, d, v, voices=3, attack=0.2, release=0.4, body='viola'),
        55, 67, nv=3, vel=0.4, rev=0.3, send='hall')
    # transition (45-48)
    m.add(drone_bass(hz(35), m.sec(16), 0.6, attack=0.3, release=0.4), 176, rev=0.3, send='hall')
    ost_at(m, 176, 4, 0.45, (47, 47, 48, 47))
    m.add(cym_swell(m.sec(8), 0.55), 184, rev=0.4, send='hall')
    # drums
    for bar in range(48):
        b = bar * 4
        if bar < 4 or 44 <= bar:
            pat = [(0, 0.85), (2, 0.6), (3, 0.5), (3.5, 0.6)] if bar % 2 == 0 else [(0, 0.85), (1.5, 0.5), (2, 0.7), (3.5, 0.7)]
        else:
            pat = [(0, 0.95), (0.75, 0.5), (1.5, 0.7), (2, 0.85), (2.75, 0.5), (3.5, 0.7)]
        for off, v in pat:
            m.add(war_drum(50 if off in (0, 2) else 58, hv(v)), b + off, pan=-0.05, rev=0.22, send='stone')
        if 4 <= bar < 44:
            for k in range(8):
                m.add(frame_drum(150 if k % 2 else 130, hv(0.32 if k % 2 else 0.42)), b + k * 0.5 + 0.25, pan=0.25, rev=0.18, send='stone')
            m.add(frame_drum(210, hv(0.4), rim=True), b + 1, pan=-0.3, rev=0.2, send='stone')
            m.add(frame_drum(210, hv(0.45), rim=True), b + 3, pan=-0.3, rev=0.2, send='stone')
        if bar % 4 == 0:
            m.add(timp(hz(40), 0.75), b, rev=0.3, send='hall')
            m.add(boom(0.5, 80, 32, 1.5), b, rev=0.2, send='stone')
    for b in (44, 108, 140, 172):
        m.add(timp_roll(hz(40), m.sec(4), 0.2, 0.8), b, rev=0.3, send='hall', gain=0.75)
    return m.render()
