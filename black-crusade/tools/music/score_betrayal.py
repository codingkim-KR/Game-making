# 검은 성전 — betrayal: "성배실". Ab major -> the hexatonic grail cycle, 50 bpm 4/4, 20 bars (loop 96 s), cathedral.
# The grail chamber. A holy rite in Ab: flute-stop organ, women humming, a hand-bell, a deep bell - and a pulse so slow
# it could be a heartbeat. Then the grail chorale (Ab-Abm-E-Em-C-Cm-Ab, top voice sinking by semitones) on organ reed
# with the women singing it and the men below. Then the same chorale again, sinister: trombones and tuba two octaves
# down and a little out of tune, the men on "u", a low D under the Ab (tritone), a cello cluster creeping upward,
# beating glass tones, the heartbeat louder with a sub boom - until the cycle closes on Ab and the rite starts over.
from motifs import *
from orch_ext import heartbeat, cracked_bell, cluster

MELODY_GAIN = 1.2
TITLE = '성배실'
BPM = 50
COMP = (-24, 1.6, 0.1, 0.5)
EQ = [(45, -2, 0.7), (3200, 1.5, 0.8)]


def sour(nl, m, kind, vel, pan, detune=22.0, oct_=0, rev=0.45):
    for b, mm, d in nl:
        x = brass(hz(mm + 12 * oct_), m.sec(d) * 1.02, hv(vel, 0.05), kind=kind, voices=4, detune=detune, attack=0.25, release=0.8)
        m.add(x, b, pan=pan, rev=rev, human=0.015)


def render():
    m = Mix(BPM, 80, sends=('cathedral',))
    intro = chseq("Ab:4 | Db/Ab:4 | Ab:4 | Eb/Ab:2 Ab:2", 0)
    G1 = chseq(GRAIL_CH, 16)
    G2 = chseq(GRAIL_CH, 48)
    allc = intro + G1 + G2
    flute = lambda f, d, v: organ(f, d, v, reg='organ_flute', release=0.4, chiff=0.05)
    # ---- organ pedal + manuals
    bassline(m, allc, lambda f, d, v: organ(f, d, v, reg='organ_soft', release=0.5), octave=1, vel=0.55, rev=0.45, overlap=0.03)
    pad(m, intro, flute, 56, 72, nv=4, vel=0.55, rev=0.5, overlap=0.05)
    pad(m, G1, lambda f, d, v: organ(f, d, v, reg='organ_soft', release=0.4), 55, 70, nv=4, vel=0.5, rev=0.5, overlap=0.04)
    pad(m, G2, lambda f, d, v: organ(f, d, v, reg='organ_full', release=0.5), 52, 70, nv=4, vel=0.48, rev=0.5, overlap=0.04)
    # ---- the rite: women humming, hand-bells, the deep bell
    pad(m, intro, lambda f, d, v: choir(f, d, v, 'f', 'o', voices=6, attack=1.2, release=1.6, vib=0.004), 63, 75, nv=3, vel=0.32, rev=0.65)
    for b, nm in ((0, 'Ab2'), (16, 'Ab2'), (48, 'Ab2')):
        m.add(lp(church_bell(hz(midi(nm)), 0.55, 8.0), 3500), b, pan=0.2, rev=0.75, dry=0.5)
    for b0 in (8, 24):
        for k, nm in enumerate(('Eb5', 'C5', 'Ab4', 'Eb4')):
            m.add(tubular(hz(midi(nm)), 0.26, 4.0), b0 + k * 0.5, pan=-0.35 + 0.15 * k, rev=0.7, dry=0.5)
    # ---- GRAIL I: organ reed melody, women sing it, men hum below
    each(m, mel(GRAIL, 16), lambda f, d, v: organ(f, d, v, reg='organ_reed', release=0.3), vel=0.55, rev=0.5, legato_=0.97)
    line(m, mel(GRAIL, 16), choir_line, vel=0.75, pan=0.1, rev=0.6, sex='f', vowel='a', voices=7, attack=0.4)
    pad(m, G1, lambda f, d, v: choir(f, d, v, 'm', 'o', voices=6, attack=0.8, release=1.2), 48, 60, nv=3, vel=0.4, rev=0.6)
    # ---- GRAIL II: sinister
    sour(mel(GRAIL, 48, oct_=-2), m, 'trombone', 0.62, -0.1)
    sour(mel(GRAIL, 48, oct_=-2), m, 'tuba', 0.5, 0.05, detune=28.0, oct_=-1)
    line(m, mel(GRAIL, 48, oct_=-1), choir_line, vel=0.82, pan=-0.1, rev=0.6, sex='m', vowel='o', vowel2='u', voices=8)
    line(m, mel(GRAIL, 48), choir_line, vel=0.5, pan=0.15, rev=0.65, sex='f', vowel='u', voices=6, attack=0.5)
    m.add(drone_bass(hz(midi('D1')), m.sec(28), 0.42, attack=6.0, release=3.0), 48, pan=0.0, rev=0.4)
    for k, b in enumerate((52, 60, 68)):      # cello cluster creeping upward
        base = 43 + 2 * k
        cluster(m, b, [base, base + 1, base + 3, base + 6], 8, vel=0.15 + 0.03 * k, body='cello', rev=0.55, attack=2.5, release=2.5)
    for b, nm in ((56, 'E5'), (64, 'G5'), (72, 'Eb5')):
        for det in (1.0, 1.006):
            m.add(glass_harm(hz(midi(nm)) * det, m.sec(7), 0.16, attack=2.0, release=2.0), b, pan=orch.R.uniform(-0.6, 0.6), rev=0.65)
    m.add(lp(cracked_bell(hz(midi('D3')), 0.45, 8.0, crack=0.7), 3000), 64, pan=-0.3, rev=0.75, dry=0.5)
    m.add(metal(92, 0.45, 5.0, decay=3.0, ratios=(1, 1.48, 2.06, 2.63, 3.47, 4.2), amps=[1, 0.7, 0.5, 0.4, 0.3, 0.2], strike=0.25), 48, rev=0.6)
    # ---- the pulse
    for b in range(80):
        if b < 16:
            v = 0.16 if b % 2 == 0 else 0.0
        elif b < 48:
            v = 0.26 if b % 4 == 0 else 0.18
        else:
            v = 0.36 + 0.18 * (b - 48) / 32 if b < 76 else 0.3
        if v:
            m.add(heartbeat(hv(v, 0.06)), b, rev=0.3)
        if b >= 48 and b % 4 == 0 and b < 76:
            m.add(boom(0.3 + 0.1 * (b - 48) / 28, 60, 28, 2.0), b, rev=0.3)
            m.add(timp(hz(44), hv(0.4)), b, rev=0.45)
    m.add(timp_roll(hz(44), m.sec(4), 0.1, 0.55), 44, rev=0.45, gain=0.7)
    return m.render()
