# 검은 성전 — extra instruments for the second batch of tracks, built on orch.py (numpy/scipy only).
# oud (plectrum lute), darbuka strokes (dum / tek / ka), finger cymbals, field snare + rolls + brushes, bass drum,
# crash/suspended cymbal, woodblock, finger snap, clock ticks (escapement), music box / celesta, cracked bells,
# reed lines (duduk / shawm), reed drone, bandoneon (line + chord tones), solo fiddle (rebec-like viola),
# solo wordless voice, heartbeat pulse, low string clusters.
# All randomness goes through orch.R (re-seeded per track by orch.seed), so renders stay deterministic.
import math
import numpy as np
import orch
from orch import (SR, lp, hp, bp, peq, reson, tv_filter, noise, tailfade, env, env_s, osc, pan2, smooth_noise,
                  legato, ks, membrane, metal, formant, mixat, body_eq, church_bell, tubular, glassbell, bowed, choir_line)


def _t(dur):
    n = int(SR * dur)
    return n, np.arange(n) / SR


# ------------------------------------------------------------------ plucked
def oud(f, dur, vel=0.8, bright=0.62):
    """fretless short-neck lute played with a plectrum: paired courses, deep bowl, quick dark decay"""
    dec = 0.75 * (147 / f) ** 0.3
    x = ks(f, dur, vel, decay=dec, bright=bright, pick=0.09, stretch=0.4, damp=dur + 0.12)
    x2 = ks(f * 1.0025, dur, vel * 0.85, decay=dec, bright=bright * 0.9, pick=0.11, stretch=0.4, damp=dur + 0.12)
    n = min(len(x), len(x2))
    y = x[:n] + x2[:n]
    y = peq(y, 95, 5, 1.2)
    y = peq(y, 260, 3, 1.4)
    y = peq(y, 900, -3, 1.0)
    y = peq(y, 2600, 3, 1.8)
    t = np.arange(n) / SR
    y += bp(noise(n), 2000, 7000) * np.exp(-t / 0.004) * 0.12 * vel
    return lp(y, 7000) * 1.0


def kanun(f, dur, vel=0.7):
    """zither: bright, thin, ringing (smuggler market colour)"""
    x = ks(f, dur, vel, decay=1.4 * (330 / f) ** 0.4, bright=0.75, pick=0.18, stretch=0.3)
    x2 = ks(f * 0.9985, dur, vel * 0.7, decay=1.2 * (330 / f) ** 0.4, bright=0.7, pick=0.2, stretch=0.3)
    n = min(len(x), len(x2))
    return peq(lp(x[:n] + x2[:n], 8000), 3000, 3, 1.2) * 0.8


def music_box(f, dur=1.0, vel=0.6):
    """steel comb tine: bright fundamental, inharmonic 5.4x partial, tiny pluck"""
    n, t = _t(2.4 + dur * 0.2)
    x = np.zeros(n)
    for r, a, d in ((1.0, 1.0, 1.4), (2.0, 0.08, 0.7), (3.0, 0.04, 0.4), (5.43, 0.2, 0.16), (8.9, 0.07, 0.06)):
        fr = f * r
        if fr < SR * 0.45:
            x += a * np.sin(2 * np.pi * fr * t + orch.R.uniform(0, 6.28)) * np.exp(-t / d)
    x += bp(noise(n), 3000, 9000) * np.exp(-t / 0.0015) * 0.08
    return tailfade(x * (1 - np.exp(-t / 0.0007)), 0.3) * vel * 0.3


def celesta(f, dur=1.0, vel=0.6, dec=1.0):
    """hammered steel bars over wooden resonators: round, with a soft felt thump"""
    n, t = _t(1.8 * dec + dur * 0.2)
    x = np.zeros(n)
    for r, a, d in ((1.0, 1.0, 1.1), (2.0, 0.25, 0.45), (3.0, 0.08, 0.2), (4.0, 0.05, 0.1)):
        fr = f * r
        if fr < SR * 0.45:
            x += a * np.sin(2 * np.pi * fr * t + orch.R.uniform(0, 6.28)) * np.exp(-t / (d * dec))
    x += lp(noise(n), 900) * np.exp(-t / 0.006) * 0.12
    return tailfade(x * (1 - np.exp(-t / 0.001)), 0.3) * vel * 0.32


def glock(f, dur=1.0, vel=0.6):
    n, t = _t(2.2)
    x = np.zeros(n)
    for r, a, d in ((1, 1.0, 1.4), (2.76, 0.35, 0.6), (5.40, 0.18, 0.25), (8.93, 0.08, 0.1)):
        fr = f * r
        if fr < SR * 0.45:
            x += a * np.sin(2 * np.pi * fr * t + orch.R.uniform(0, 6.28)) * np.exp(-t / d)
    x += bp(noise(n), 4000, 12000) * np.exp(-t / 0.001) * 0.1
    return tailfade(x * (1 - np.exp(-t / 0.0005)), 0.3) * vel * 0.28


# ------------------------------------------------------------------ hand drums / percussion
def dum(vel=0.8, f=92):
    """darbuka centre stroke: deep goblet boom with a pitch drop"""
    modes = [(1.0, 1.0, 1.0), (1.52, 0.35, 0.5), (2.1, 0.18, 0.35), (2.7, 0.1, 0.25)]
    x = membrane(f, vel, decay=0.2, slap=0.2, glide=0.3, length=0.9, modes=modes, dark=0.8)
    return peq(x, f * 1.1, 3, 1.0) * 0.5


def tek(vel=0.7, f=560, dark=1.0):
    """darbuka rim stroke: sharp click + ringing rim"""
    n, t = _t(0.3)
    x = bp(noise(n), 1500 * dark, 7500 * dark) * np.exp(-t / 0.005) * 0.9
    x += np.sin(2 * np.pi * f * t + orch.R.uniform(0, 6)) * np.exp(-t / 0.035) * 0.5
    x += np.sin(2 * np.pi * f * 1.61 * t + orch.R.uniform(0, 6)) * np.exp(-t / 0.022) * 0.28
    x += np.sin(2 * np.pi * f * 2.33 * t) * np.exp(-t / 0.012) * 0.15
    return tailfade(x * (1 - np.exp(-t / 0.0003)), 0.4) * vel * 0.42


def ka(vel=0.5):
    """off-hand rim tap: softer, darker tek"""
    return tek(vel * 0.75, 520, dark=0.75)


def zill(vel=0.4, f=2850):
    """finger cymbals: a pair of small bells, long shimmer"""
    x = metal(f, vel, 2.0, decay=1.6, ratios=(1, 1.53, 2.27, 2.83, 3.71), amps=[1, 0.6, 0.45, 0.3, 0.2], strike=0.25, spread=0.002)
    return hp(x, 1500) * 0.45


def snare(vel=0.7, wires=1.0, f=190, dec=1.0):
    """field / military snare drum: tight head + snare wires"""
    n, t = _t(0.7)
    modes = [(1.0, 1.0, 1.0), (1.59, 0.6, 0.7), (2.14, 0.45, 0.5), (2.65, 0.3, 0.4)]
    head = membrane(f, 1.0, decay=0.07, slap=0.45, glide=0.08, length=0.7, modes=modes, dark=2.0)[:n]
    w = bp(noise(n), 2200, 9500) * np.exp(-t / (0.11 * dec)) * 0.75
    w += bp(noise(n), 900, 2600) * np.exp(-t / (0.045 * dec)) * 0.35
    x = head * 0.9 + w * wires * (1 - np.exp(-t / 0.0015))
    return tailfade(x, 0.3) * vel * 0.36


def snare_roll(dur, v0=0.25, v1=0.7, rate=26.0, wires=1.0):
    """buzz roll: dense soft strokes with an envelope from v0 to v1"""
    n = int(SR * (dur + 0.5))
    x = np.zeros(n)
    k = int(dur * rate)
    for i in range(k):
        v = v0 + (v1 - v0) * (i / max(1, k - 1)) ** 1.3
        s = snare(v * orch.R.uniform(0.75, 1.0) * (1.0 if i % 2 == 0 else 0.85), wires=wires, dec=0.6)
        mixat(x, s * 0.55, i / rate + orch.R.uniform(-0.004, 0.004))
    return x


def brush(vel=0.4, dur=0.25):
    """wire brush sweep on a snare"""
    n, t = _t(dur + 0.15)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.2 * (1 + 0.3 * np.clip(smooth_noise(n, 30), -1, 1))
    x = bp(noise(n), 1800, 9000) * e * 0.5
    return x * vel * 0.5


def bass_drum(vel=0.8, f=50, dec=0.9):
    """orchestral bass drum (gran cassa)"""
    modes = [(1.0, 1.0, 1.0), (1.58, 0.4, 0.6), (2.1, 0.22, 0.4), (2.6, 0.12, 0.3)]
    x = membrane(f, vel, decay=dec, slap=0.25, glide=0.06, length=dec * 4.0 + 0.2, modes=modes, dark=0.6)
    return lp(x, 2500) * 1.0


def crash(vel=0.6, length=3.0, f=430):
    """suspended / clash cymbal"""
    n, t = _t(length)
    x = hp(noise(n), 2500) * np.exp(-t / (length * 0.32)) * 0.55
    x += bp(noise(n), 5000, 12000) * np.exp(-t / 0.08) * 0.5
    x += metal(f, 1.0, length, decay=length * 0.5, ratios=(1, 1.47, 2.09, 2.77, 3.53, 4.61, 5.98, 7.3),
               amps=[0.4, 0.5, 0.45, 0.4, 0.35, 0.3, 0.25, 0.2], strike=0.5, spread=0.01)[:n]
    return tailfade(hp(x, 300) * (1 - np.exp(-t / 0.0008)), 0.3) * vel * 0.28


def woodblock(vel=0.6, f=1250):
    n, t = _t(0.2)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.03) + 0.4 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t / 0.012)
    x += bp(noise(n), 1500, 6000) * np.exp(-t / 0.002) * 0.4
    return tailfade(x * (1 - np.exp(-t / 0.0004)), 0.3) * vel * 0.4


def snap(vel=0.5):
    """finger snap / light clap"""
    n, t = _t(0.18)
    x = bp(noise(n), 1400, 4200) * np.exp(-t / 0.012) + bp(noise(n), 2500, 9000) * np.exp(-t / 0.004) * 0.6
    return x * (1 - np.exp(-t / 0.0005)) * vel * 0.5


def clock_tick(vel=0.5, f=2400, tock=False):
    """escapement tick (tock: lower, woodier)"""
    n, t = _t(0.12)
    fr = f * (0.62 if tock else 1.0)
    x = np.sin(2 * np.pi * fr * t) * np.exp(-t / 0.01) + 0.5 * np.sin(2 * np.pi * fr * 2.41 * t) * np.exp(-t / 0.005)
    x += bp(noise(n), 2500, 10000) * np.exp(-t / 0.0012) * 0.8
    x += lp(noise(n), 700) * np.exp(-t / 0.004) * (0.4 if tock else 0.15)
    return x * (1 - np.exp(-t / 0.0002)) * vel * 0.3


def heartbeat(vel=0.8, f=46):
    """slow low pulse: lub-dub of two muffled membranes"""
    n, t = _t(1.4)
    x = np.zeros(n)
    for at, v, ff in ((0.0, 1.0, f), (0.22, 0.65, f * 1.15)):
        mixat(x, membrane(ff, v, decay=0.18, slap=0.05, glide=0.15, length=0.9, dark=0.3), at)
    return lp(x, 400) * vel * 0.7


# ------------------------------------------------------------------ bells
def cracked_bell(f, vel=0.6, length=7.0, crack=0.5, detune=0.0):
    """a church bell that is out of tune with itself: split partials, rattle on the strike"""
    f = f * 2 ** (detune / 1200)
    x = church_bell(f, vel, length) + church_bell(f * 2 ** (orch.R.uniform(25, 45) / 1200), vel * crack, length) * 0.8
    n = len(x)
    t = np.arange(n) / SR
    x += bp(noise(n), 600, 3000) * np.exp(-t / 0.05) * 0.15 * vel * crack * (1 + np.sin(2 * np.pi * 31 * t))
    return x


def bell_detuned(f, vel=0.5, length=6.0, cents=-30):
    return tubular(f * 2 ** (cents / 1200), vel, length)


# ------------------------------------------------------------------ winds: reed lines, drone, bandoneon
def reed_line(notes, nasal=1.0, breath=0.06, vib=0.004, bright=1.0, low=False):
    """duduk / shawm-like double reed legato line -> mono"""
    x, amp, f = legato(notes, 'reed', glide=0.06, vib=vib, vib_rate=4.8, attack=0.09, release=0.28, rebow=0.2,
                       vib_delay=0.35, pitch_scoop=0.18, curve=1.3)
    n = len(x)
    y = x + 0.3 * osc(f * 1.002, 'saw')
    f1 = 420 if low else 560
    y = reson(y, f1, f1 * 0.5) * 1.3 + reson(y, 1250, 420) * nasal + reson(y, 2700, 850) * 0.35 * bright + lp(y, 330) * 0.35
    nzz = tv_filter(noise(n), np.maximum(150, f * 2.0), q=1.2, kind='bp') * breath + hp(noise(n), 2500) * breath * 0.2
    y = (y + nzz) * (1 + 0.04 * smooth_noise(n, 3))
    return y * amp * 0.34


def reed_drone(f, dur, vel=0.5, attack=0.8, release=1.0):
    """low drone reed (arghul / bagpipe drone): steady, nasal, a slow beating second reed"""
    n = int(SR * (dur + release * 2.5))
    hold = int(SR * dur)
    fr = f * (1 + 0.0008 * smooth_noise(n, 0.4))
    x = osc(fr, 'reed') + 0.6 * osc(fr * 2 ** (3 / 1200), 'reed') + 0.25 * osc(fr * 2, 'saw')
    x = reson(x, 380, 220) * 1.2 + reson(x, 1100, 380) * 0.9 + reson(x, 2400, 700) * 0.25 + lp(x, 250) * 0.5
    x += bp(noise(n), 800, 4000) * 0.015
    e = env_s(n, attack, release, hold, 1.5)
    return x * e * (1 + 0.03 * smooth_noise(n, 2)) * vel * 0.16


def _bando_tone(f, n):
    """free reeds: two slightly detuned reed banks + octave bank through a nasal box"""
    y = osc(f * 2 ** (3.5 / 1200), 'reed') + osc(f * 2 ** (-3.5 / 1200), 'saw') * 0.6 + osc(f * 2, 'reed') * 0.28
    y = reson(y, 950, 520) * 1.3 + reson(y, 1900, 900) * 0.55 + lp(y, 450) * 0.45
    return y


def bando_line(notes, breath=0.012):
    """bandoneon melody: quick reed speech, bellows swell, no vibrato -> mono"""
    x, amp, f = legato(notes, 'reed', glide=0.012, vib=0.0, vib_rate=5.0, attack=0.04, release=0.12, rebow=0.4,
                       vib_delay=0.3, curve=1.0, drift=0.0006)
    n = len(x)
    y = _bando_tone(f, n) * (1 + 0.05 * smooth_noise(n, 1.5))
    y += bp(noise(n), 1200, 5000) * breath
    return y * amp * 0.26


def bando(f, dur, vel=0.6, attack=0.05, release=0.15):
    """bandoneon chord tone (per note)"""
    n = int(SR * (dur + release * 2.5 + 0.02))
    hold = int(SR * dur)
    fr = np.full(n, f) * (1 + 0.0006 * smooth_noise(n, 0.7))
    y = _bando_tone(fr, n)
    e = env(n, attack, 0.15, 0.85, release, hold, 1.0)
    return y * e * vel * 0.16


# ------------------------------------------------------------------ strings / voice
def fiddle(notes, vel=0.8, vib=0.0045, bow=0.09, bright=0.9, release=0.7, attack=0.18, nasal=3.5):
    """solo rebec-like viola: nasal, scratchy bow, slow vibrato -> mono"""
    x, amp, f = legato(notes, 'string', glide=0.09, vib=vib, vib_rate=5.0, attack=attack, release=release, rebow=0.22,
                       vib_delay=0.35, drift=0.002)
    n = len(x)
    x = x * (1 + 0.07 * smooth_noise(n, 5))
    x = lp(x, 4800 * bright)
    x = body_eq(x, 'viola')
    x = peq(x, 1150, nasal, 1.6)
    x += bp(noise(n), 1500, 7000) * bow * (0.35 + amp)
    return x * amp * 0.2


def voice_line(notes, sex='f', vowel='u', vowel2=None, voices=2, breath=0.07, vib=0.006, attack=0.5, release=1.2, width=0.4):
    """lonely wordless voice (one or two singers)"""
    return choir_line(notes, sex=sex, vowel=vowel, voices=voices, vib=vib, attack=attack, release=release, width=width,
                      breath=breath, vowel2=vowel2)


def cluster(m, beat, midis, dur_beats, vel=0.25, body='cello', rev=0.5, send=None, attack=1.5, release=2.0, bright=0.6, kind='string'):
    """low string cluster: every pitch its own small section, spread across the stereo field"""
    k = len(midis)
    for i, mm in enumerate(midis):
        x = bowed(440.0 * 2 ** ((mm - 69) / 12), m.sec(dur_beats), vel, voices=3, attack=attack, release=release,
                  body=body, bright=bright, vib=0.002, kind=kind)
        m.add(x, beat, pan=(i / max(1, k - 1) * 2 - 1) * 0.6, rev=rev, send=send, human=0.02)


# ====================================================================== third batch (appended; nothing above changed)
# forge: steam hiss bursts, sledge hammer on iron, whip crack; strings: col legno battuto (section); chains as
# percussion (slap / drag); cave water drips; marimba + bass marimba bars; a grand piano (paired strings, stretched
# partials, two-stage decay, damper); a long collapse rumble.
from orch import anvil, boom


def steam(dur=1.0, vel=0.6, bright=1.0, whistle=0.0):
    """a burst of steam from a valve: hard hiss onset, the band sinking as the pressure drops, sputter, opt. whistle"""
    n, t = _t(dur + 0.35)
    att = 1 - np.exp(-t / 0.005)
    dec = np.exp(-t / (dur * 0.42))
    fc = 4800 * bright * (0.5 + 0.5 * np.exp(-t / (dur * 0.6)))
    x = tv_filter(noise(n), fc, q=0.8, kind='bp', block=128) * 1.1
    x += hp(noise(n), 6000) * 0.4 + bp(noise(n), 900, 2500) * 0.25
    x *= 1 + 0.3 * np.clip(smooth_noise(n, 22), -1.5, 1.5)
    y = x * att * dec
    if whistle:
        f = 2100 * bright * (0.93 + 0.07 * np.exp(-t / 0.25))
        y += np.sin(2 * np.pi * np.cumsum(f) / SR) * att * dec * whistle * 0.12
    return tailfade(y, 0.25) * vel * 0.22


def hammer(vel=0.8, f=980, length=1.4, thud=1.0):
    """a sledge hammer on iron over the anvil: a dull blow under the clang"""
    x = anvil(f, vel * 0.75, length)
    n = len(x)
    t = np.arange(n) / SR
    x += np.sin(2 * np.pi * np.cumsum(62 + 110 * np.exp(-t / 0.018)) / SR) * np.exp(-t / 0.1) * 0.6 * vel * thud
    x += lp(noise(n), 1100) * np.exp(-t / 0.012) * 0.45 * vel * thud
    return x * 0.75


def whip(vel=0.7):
    """a whip: the swing, then the crack of the tip"""
    n, t = _t(0.55)
    up = np.clip(t / 0.17, 0, 1)
    sw = tv_filter(noise(n), 500 + 2800 * up ** 2, q=0.9, kind='bp', block=32) * up ** 2 * (t < 0.18)
    i = int(0.175 * SR)
    m = n - i
    tt = np.arange(m) / SR
    cr = np.zeros(n)
    cr[i:] = hp(noise(m), 1800) * np.exp(-tt / 0.005) * 1.8 + bp(noise(m), 350, 2400) * np.exp(-tt / 0.03) * 0.45
    return tailfade(sw * 0.3 + cr, 0.3) * vel * 0.12


def col_legno(f, dur=0.2, vel=0.6, voices=3, body='violin', width=0.5):
    """col legno battuto (section): the wood of the bow strikes the string - dry knock + a short pitched ring -> stereo"""
    n, t = _t(0.4)
    out = np.zeros((2, n))
    for v in range(voices):
        fr0 = f * 2 ** (orch.R.uniform(-10, 10) / 1200)
        x = np.zeros(n)
        for k, a in ((1, 1.0), (2, 0.6), (3, 0.42), (4, 0.3), (5, 0.2), (6, 0.14), (7, 0.08)):
            fr = fr0 * k * (1 + 0.0006 * k * k)
            if fr < SR * 0.45:
                x += a * np.sin(2 * np.pi * fr * t + orch.R.uniform(0, 6.28)) * np.exp(-t / (0.07 / (1 + 0.35 * k)))
        x += bp(noise(n), 1800, 8000) * np.exp(-t / 0.0035) * 0.9 + lp(noise(n), 900) * np.exp(-t / 0.006) * 0.45
        x = np.roll(x * (1 - np.exp(-t / 0.0004)), int(orch.R.uniform(0, 0.012) * SR))
        p = 0 if voices == 1 else (v / (voices - 1) * 2 - 1) * width
        out += pan2(x, p)
    out = body_eq(out / math.sqrt(voices), body)
    return tailfade(out, 0.3) * vel * 0.25


def chain_hit(vel=0.7, heavy=1.0, length=0.7):
    """a length of chain slapped down as percussion: a dull thud and a spray of link jingles"""
    n, t = _t(length)
    x = np.zeros(n)
    for i in range(int(9 + 9 * heavy)):
        at = orch.R.uniform(0, 1) ** 1.7 * 0.06 * (1 + heavy)
        mixat(x, metal(orch.R.uniform(1700, 4300), orch.R.uniform(0.25, 0.85), 0.16, decay=orch.R.uniform(0.015, 0.045),
                       ratios=(1, 1.6, 2.4, 3.1), amps=[1, 0.6, 0.4, 0.2], strike=0.5), at)
    x += lp(noise(n), 650) * np.exp(-t / 0.02) * 0.9 * heavy
    x += np.sin(2 * np.pi * np.cumsum(85 + 90 * np.exp(-t / 0.012)) / SR) * np.exp(-t / 0.05) * 0.55 * heavy
    return tailfade(x * (1 - np.exp(-t / 0.0005)), 0.3) * vel * 0.4


def chain_drag(dur=2.0, vel=0.5, density=28.0):
    """a chain dragged over stone: an irregular stream of link clinks over a scrape"""
    n, t = _t(dur + 0.2)
    x = np.zeros(n)
    k = int(dur * density)
    for i in range(k):
        at = orch.R.uniform(0, dur)
        mixat(x, metal(orch.R.uniform(1900, 4000), orch.R.uniform(0.1, 0.5), 0.12, decay=orch.R.uniform(0.01, 0.03),
                       ratios=(1, 1.6, 2.4), amps=[1, 0.5, 0.3], strike=0.6), at)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.6
    x += bp(noise(n), 300, 1800) * (0.5 + 0.5 * np.clip(smooth_noise(n, 9), -1, 1)) * 0.12
    return tailfade(x * e, 0.2) * vel * 0.6


def drip(f=1300, vel=0.5, rise=1.2, dec=0.03):
    """a water drop falling into a pool: a tiny tick, then the bubble's rising 'plink'"""
    n, t = _t(0.4)
    fr = f * (1 + rise * (1 - np.exp(-t / 0.03)))
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / dec) * (1 - np.exp(-t / 0.0012))
    x += bp(noise(n), 2500, 9000) * np.exp(-t / 0.001) * 0.2
    return tailfade(x, 0.3) * vel * 0.5


def marimba(f, dur=1.0, vel=0.6, hard=0.5):
    """rosewood bar over a tube resonator: fundamental + tuned 4th and 10th partials, soft yarn mallet"""
    dec = 0.75 * (262.0 / max(f, 50.0)) ** 0.55
    n, t = _t(min(4.0, dec * 4.5 + 0.1))
    ph = orch.R.uniform(0, 6.28)
    x = np.sin(2 * np.pi * f * t + ph) * (0.75 * np.exp(-t / dec) + 0.25 * np.exp(-t / (dec * 1.8)) * (1 - np.exp(-t / 0.03)))
    if f * 3.99 < SR * 0.45:
        x += 0.32 * hard * np.sin(2 * np.pi * f * 3.99 * t + orch.R.uniform(0, 6.28)) * np.exp(-t / (dec * 0.16))
    if f * 9.8 < SR * 0.45:
        x += 0.1 * hard * np.sin(2 * np.pi * f * 9.8 * t + orch.R.uniform(0, 6.28)) * np.exp(-t / (dec * 0.05))
    x += lp(noise(n), 1200 + 3500 * hard) * np.exp(-t / 0.003) * 0.12 * (0.4 + hard)
    return tailfade(x * (1 - np.exp(-t / 0.0012)), 0.3) * vel * 0.42


def grand(f, dur, vel=0.6, bright=1.0, pedal=0.0):
    """grand piano: two slightly detuned strings with stretched partials, prompt + after-sound decay, hammer knock,
    damper at the key release (pedal = extra seconds of ring) -> stereo (bass left, treble right)"""
    m = 69 + 12 * math.log2(f / 440.0)
    B = 0.00012 * 2 ** ((m - 48) / 18)
    d_after = 9.0 * (261.6 / f) ** 0.62
    d_prompt = 1.1 * (261.6 / f) ** 0.5
    hold = dur + pedal
    n, t = _t(min(hold + 1.2, d_after * 1.2 + 0.2))
    p_ = 1.9 - 0.7 * vel * bright
    out = np.zeros(n)
    K = int(min(24, (SR * 0.42) / f))
    for k in range(1, K + 1):
        fk = f * k * math.sqrt(1 + B * k * k)
        if fk > 9000 * (0.6 + 0.6 * bright):
            break
        a = 1 / k ** p_ * (1 if k % 8 else 0.3)
        dp = d_prompt / (1 + 0.35 * (k - 1))
        da = d_after / (1 + 0.5 * (k - 1))
        e = 0.62 * np.exp(-t / dp) + 0.38 * np.exp(-t / da)
        ph = orch.R.uniform(0, 6.28)                       # both strings struck together: same phase, slow beating
        for s in (-1, 1):
            out += 0.5 * a * e * np.sin(2 * np.pi * fk * (1 + s * 0.00025) * t + ph)
    out *= 1 - np.exp(-t / 0.0015)
    out += lp(noise(n), 500 + 1500 * vel) * np.exp(-t / 0.008) * 0.06 * vel                 # hammer knock
    out += bp(noise(n), 2000, 6000) * np.exp(-t / 0.002) * 0.02 * vel * bright
    if m < 89:
        rel = int(SR * hold)
        if rel < n:
            out[rel:] *= np.exp(-np.arange(n - rel) / (SR * 0.11))
    out = tailfade(out, 0.15)
    pan = float(np.clip((m - 64) / 40.0, -0.5, 0.5))
    return pan2(out, pan) * vel * 0.3


def rumble(dur, vel=0.6, lo=25, hi=160):
    """a long low rumble (masonry giving way far off): swelling sub noise with slow surges"""
    n, t = _t(dur)
    x = bp(noise(n), lo, hi, 2) * (0.6 + 0.4 * np.clip(smooth_noise(n, 1.5), -1, 1.5))
    x += bp(noise(n), 150, 900) * 0.25 * np.clip(smooth_noise(n, 4), 0, 2)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.8
    return tailfade(x * e, 0.2) * vel * 0.9
