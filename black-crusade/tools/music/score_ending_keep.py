# 검은 성전 — ending_keep: "다음 서약". D minor, 64 bpm 4/4, 24 bars (loop 90 s), chapel.
# The bitter ending: the grail is kept and the cycle goes on. A music box plays the title's Holy Sword theme, small
# and exact, over soft strings and a low D; a solo cello answers with the B phrase, quietly; then the strings walk the
# grail's hexatonic cycle in D (D-Dm-Bb-Bbm-F#-F#m) while its sinking line hangs in glass, and the music box begins the
# oath again - D, G, A - and stops on the dominant. Nothing resolves; the loop is the next oath.
from motifs import *
from orch_ext import music_box, celesta

MELODY_GAIN = 1.0
TITLE = '다음 서약'
BPM = 64
COMP = (-26, 1.5, 0.1, 0.6)
EQ = [(250, -1.5, 0.9), (4000, 2, 0.7)]


def render():
    m = Mix(BPM, 96, sends=('chapel',))
    A = chseq(HOLY_CH, 0)
    B = chseq(HOLY_B_CH, 32)
    C = tchseq(GRAIL_CH.rsplit('|', 2)[0], 64, -6) + chseq("Bb:4 | Asus4:4", 88)
    soft = lambda f, d, v: bowed(f, d, v, voices=3, attack=1.2, release=1.6, body='viola', vib=0.0025, bright=0.6)
    # ---- strings and the low D
    pad(m, A, soft, 50, 66, nv=3, vel=0.22, rev=0.5)
    pad(m, B, lambda f, d, v: bowed(f, d, v, voices=3, attack=1.0, release=1.4, body='viola', vib=0.003, bright=0.65), 53, 69, nv=3,
        vel=0.24, rev=0.5)
    pad(m, C, lambda f, d, v: bowed(f, d, v, voices=3, attack=1.6, release=2.0, body='cello', vib=0.002, bright=0.55), 46, 62, nv=4,
        vel=0.24, rev=0.55)
    bassline(m, A + B + C, lambda f, d, v: drone_bass(f, d, v, attack=1.5, release=1.8), octave=1, vel=0.32, rev=0.45)
    # ---- A: the music box plays the oath
    each(m, mel(HOLY, 0, oct_=1), lambda f, d, v: music_box(f, d, v), vel=0.62, pan=0.15, rev=0.45, human=0.004)
    each(m, mel(HOLY, 0)[::3], lambda f, d, v: celesta(f, d, v, dec=1.4), vel=0.18, pan=-0.3, rev=0.5)
    # ---- B: a solo cello, quietly, the B phrase
    line(m, mel(HOLY_B, 32, oct_=-1), lambda ln: cello(ln, vib=0.005, bright=0.7, release=1.0, attack=0.3), vel=0.7, pan=0.1, rev=0.5)
    for b, nm in ((32, 'F5'), (40, 'A5'), (48, 'A5'), (56, 'D6')):
        m.add(music_box(hz(midi(nm)), 1.0, 0.22), b, pan=0.35, rev=0.55)
    # ---- C: the grail's cycle in D under its sinking line (glass); the oath begins again and stops on A
    gl = mel(GRAIL, 64, transpose=-6, oct_=1)[:12]
    for i, (b, mm, d) in enumerate(gl):
        m.add(glass_harm(hz(mm) * (1 + 0.003 * math.sin(i * 1.3)), m.sec(d) * 1.05, 0.2, attack=0.5, release=1.5), b, pan=-0.2, rev=0.6)
    each(m, mel("D5:2 G5:2 | A5:4", 88), lambda f, d, v: music_box(f, d, v), vel=0.58, pan=0.15, rev=0.5, human=0.004)
    m.add(tubular(hz(midi('A3')), 0.16, 5.0), 92, pan=-0.4, rev=0.8, dry=0.4)
    return m.render()
