# 검은 성전 — sound effects, synthesized from code (no samples). Mono 44.1 kHz mp3 (~96 kbps), peaks ~-3 dBFS.
# Writes assets/sfx/<id>.mp3 (+ <id>_2.mp3, <id>_3.mp3 ... for variations) and js/data/sfx.js.
# Usage: python3 tools/sfx/make_sfx.py [id ...]
import math, os, sys, time
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'music'))
import orch as O
from orch import SR, hz, midi, lp, hp, bp, peq, reson, tv_filter, mixat, fade, osc, smooth_noise, pink
from orch import metal, glassbell, church_bell, tubular, boom, ks, choir, formant, membrane

OUT = os.path.join(ROOT, 'assets', 'sfx')
JS = os.path.join(ROOT, 'js', 'data', 'sfx.js')
PEAK = 10 ** (-3 / 20)


def N():
    return O.noise


def T(dur):
    n = int(SR * dur)
    return n, np.arange(n) / SR


def nz(n):
    return O.R.standard_normal(n)


def U(a, b):
    return O.R.uniform(a, b)


def verb(x, kind='room', mix=0.25, tail=None):
    ir = O.space(kind)[0]
    tail = tail if tail is not None else min(len(ir) / SR, O.SPACES[kind]['rt60'] * 0.9)
    m = len(x) + int(SR * tail)
    wet = signal.fftconvolve(x, ir)[:m]
    out = np.zeros(m)
    out[:len(x)] += x
    out = out * (1 - mix * 0.4) + wet * mix * 0.5
    return out


def whoosh(dur, f0, f1, f2, q=0.8, peak=0.45, body=0.4, vel=1.0, flutter=0.0):
    n, t = T(dur)
    pk = peak * dur
    fc = np.where(t < pk, f0 * (f1 / f0) ** (t / pk), f1 * (f2 / f1) ** ((t - pk) / max(1e-3, dur - pk)))
    x = tv_filter(nz(n), fc, q=q, kind='bp', block=32)
    e = np.where(t < pk, (t / pk) ** 2, np.exp(-(t - pk) / (0.28 * (dur - pk) + 1e-3)))
    y = x * e
    if body:
        y += lp(nz(n), 450) * e * body
    if flutter:
        y *= 1 + flutter * np.clip(smooth_noise(n, 40), -1.5, 1.5)
    return y * vel


def thud(f0=110, f1=45, dec=0.12, dur=0.4, vel=1.0, noise_lp=300):
    n, t = T(dur)
    fr = f1 + (f0 - f1) * np.exp(-t / 0.03)
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / dec)
    x += lp(nz(n), noise_lp) * np.exp(-t / (dec * 0.4)) * 0.8
    return x * (1 - np.exp(-t / 0.001)) * vel


def click(dur=0.006, lo=2000, hi=9000, vel=1.0):
    n, t = T(dur * 6)
    return bp(nz(n), lo, hi) * np.exp(-t / dur) * vel


def grains(dur, count, lo=800, hi=6000, gdur=(0.002, 0.012), decay=None, vel=1.0, low=False):
    n, t = T(dur)
    x = np.zeros(n)
    for i in range(count):
        st = (U(0, 1) ** 1.6) * dur * 0.95
        gd = U(*gdur)
        m = int(SR * gd * 5)
        tt = np.arange(m) / SR
        c = U(lo, hi)
        g = bp(nz(m), c * 0.7, c * 1.4) * np.exp(-tt / gd) * U(0.3, 1.0)
        if decay:
            g *= math.exp(-st / decay)
        mixat(x, g, st)
    return x * vel


def jingle(vel=0.3, f=1800, k=3, span=0.05):
    n, t = T(0.3)
    x = np.zeros(n)
    for i in range(k):
        mixat(x, metal(f * U(0.8, 1.3), U(0.5, 1.0), 0.2, decay=0.04, strike=0.2), U(0, span))
    return x * vel


def growl(dur, f0, vowel=('o', 'a'), rough=0.6, sub=0.5, rise=0.18, vel=1.0, part='bass', drive=2.0, breath=0.35):
    n, t = T(dur)
    cont = 1 + rise * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 - 0.12 * (t / dur) ** 2
    f = f0 * cont * (1 + 0.025 * smooth_noise(n, 9))
    src = osc(f, 'saw') + sub * osc(f / 2, 'saw')
    src *= 1 + rough * np.clip(smooth_noise(n, 38), -1.6, 1.6)
    src += nz(n) * breath
    a = formant(src, part, vowel[0], bwmul=2.0)
    b = formant(src, part, vowel[1], bwmul=2.0)
    k = np.clip(t / dur, 0, 1)
    y = a * (1 - k) + b * k
    y = np.tanh(y * drive * 3) / drive
    e = np.minimum(1, t / 0.08) * np.exp(-np.maximum(0, t - dur * 0.6) / (dur * 0.18))
    return hp(y, 50) * e * vel


def circ_noise(n, lo, hi, tilt=0.0):
    X = np.fft.rfft(nz(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    # soft edges
    m = np.convolve(m, np.ones(9) / 9, mode='same')
    if tilt:
        m *= (np.maximum(f, 20) / 1000.0) ** (-tilt)
    x = np.fft.irfft(X * m, n)
    return x / (np.std(x) + 1e-12)


def wrapadd(dst, src, at):
    n = len(dst)
    i = int(at * SR) % n
    m = len(src)
    idx = (np.arange(m) + i) % n
    np.add.at(dst, idx, src)


def periodic_mod(n, cycles_amps, base=1.0):
    t = np.arange(n) / n
    y = np.full(n, base)
    for c, a in cycles_amps:
        y += a * np.sin(2 * np.pi * c * t + U(0, 6.28))
    return y


# ====================================================================== effects
def swing_light(v):
    d = [0.24, 0.21, 0.27][v]
    x = whoosh(d, 380 + 60 * v, 1700 + 250 * v, 500, q=0.9, peak=0.42, body=0.35)
    x = lp(np.concatenate([x, np.zeros(int(SR * 0.05))]), 7000)
    mixat(x, metal(3100 + 250 * v, 0.12, 0.25, decay=0.06, strike=0.0), d * 0.35)
    return verb(x, 'room', 0.12, 0.2)


def swing_heavy(v):
    d = [0.46, 0.52][v]
    x = whoosh(d, 220, 1000 - 120 * v, 260, q=0.65, peak=0.5, body=0.8)
    x += whoosh(d, 1200, 3200, 900, q=1.2, peak=0.5, body=0, vel=0.25)
    return verb(x, 'room', 0.15, 0.25)


def swing_rapier(v):
    d = [0.14, 0.12, 0.16][v]
    n, t = T(d)
    pk = 0.4 * d
    fc = np.where(t < pk, 2400 + 1800 * (t / pk), 4200 - 1600 * ((t - pk) / (d - pk)))
    fc = fc * (1 + 0.1 * v)
    x = tv_filter(nz(n), fc, q=4.5, kind='bp', block=16) * 1.6
    x += whoosh(d, 900, 3500, 1500, q=1.0, peak=0.4, body=0.0, vel=0.5)
    e = np.where(t < pk, (t / pk) ** 1.5, np.exp(-(t - pk) / (0.3 * (d - pk))))
    return verb(lp(x * e, 9000), 'room', 0.1, 0.15)


def hit_flesh(v):
    n, t = T(0.32)
    x = thud(115 - 10 * v, 55, 0.07, 0.32, 1.0, 380)
    sl = bp(nz(n), 900, 3800) * np.exp(-t / 0.018) * 0.55
    wet = bp(nz(n), 280 + 60 * v, 1300) * np.exp(-t / 0.06) * (1 + 0.8 * np.clip(smooth_noise(n, 60), -1, 1)) * 0.5
    x += sl + wet
    for i in range(3):
        mixat(x, click(0.002, 1200, 5000, 0.4), U(0, 0.025))
    return verb(x, 'room', 0.12, 0.2)


def hit_armor(v):
    n, t = T(0.6)
    x = np.zeros(n)
    f = [760, 880, 690][v]
    mixat(x, metal(f, 1.0, 0.6, decay=0.22, ratios=(1, 2.11, 2.93, 4.07, 5.33, 1.43, 3.6), strike=0.9), 0)
    x += thud(140, 70, 0.05, 0.6, 0.7, 600)
    x += bp(nz(n), 2500, 10000) * np.exp(-t / 0.008) * 0.6
    return verb(x, 'stone', 0.15, 0.3)


def hit_heavy(v):
    n, t = T(1.1)
    x = boom(1.0, 130, 38, 1.1) * 1.4
    x += bp(nz(n), 180, 2200) * np.exp(-t / 0.07) * 0.9
    mixat(x, metal(420, 0.7, 0.8, decay=0.35, strike=0.5), 0.0)
    mixat(x, grains(0.6, 40, 300, 2500, (0.003, 0.015), decay=0.25, vel=0.5), 0.04)
    return verb(x, 'stone', 0.2, 0.5)


def parry(v):
    n, t = T(1.3)
    x = np.zeros(n)
    f = [2150, 2420][v]
    ring = metal(f, 1.0, 1.3, decay=0.75, ratios=(1, 1.36, 2.21, 2.93, 3.77, 5.1, 0.62),
                 amps=[1.0, 0.55, 0.5, 0.35, 0.25, 0.12, 0.3], strike=0.0, spread=0.002)
    x += ring
    x += hp(nz(n), 3000) * np.exp(-t / 0.004) * 0.6
    x += thud(220, 120, 0.03, 1.3, 0.4, 1500)
    scr = tv_filter(nz(n), 9000 - 4000 * np.minimum(1, t / 0.08), q=2.0, kind='bp') * np.exp(-t / 0.04) * 0.5
    x += scr
    return verb(x, 'stone', 0.2, 0.6)


def block(v):
    n, t = T(0.45)
    x = metal(400, 1.0, 0.45, decay=0.09, ratios=(1, 1.7, 2.6, 3.9, 0.55), amps=[1, 0.6, 0.4, 0.2, 0.4], strike=0.3)
    x += thud(170, 80, 0.06, 0.45, 0.9, 500)
    x += lp(nz(n), 1800) * np.exp(-t / 0.01) * 0.5
    return verb(x, 'stone', 0.12, 0.25)


def dodge(v):
    d = [0.34, 0.3][v]
    x = whoosh(d, 280, 800 + 150 * v, 250, q=0.55, peak=0.35, body=0.7, flutter=0.6)
    return verb(lp(x, 4000), 'room', 0.1, 0.15)


def jump(v):
    x = lp(whoosh(0.2, 400, 1100, 500, q=0.6, peak=0.3, body=0.5, flutter=0.4, vel=0.8), 4500)
    n = len(x)
    t = np.arange(n) / SR
    x += bp(nz(n), 250, 1500) * np.exp(-t / 0.012) * 0.6
    mixat(x, jingle(0.25, 2100, 2, 0.04), 0.01)
    return verb(x, 'room', 0.1, 0.12)


def land(v):
    n, t = T(0.35)
    x = thud(95, 50, 0.07, 0.35, 1.0, 260)
    x += hp(grains(0.35, 18, 1500, 6000, (0.001, 0.006), decay=0.04, vel=0.5), 800)
    mixat(x, jingle(0.25, 1700, 3, 0.05), 0.005)
    return verb(x, 'stone', 0.1, 0.2)


def land_heavy(v):
    n, t = T(0.9)
    x = boom(1.0, 100, 36, 0.9) * 1.1
    x += lp(nz(n), 500) * np.exp(-t / 0.05) * 0.8
    mixat(x, metal(560, 0.7, 0.6, decay=0.18, strike=0.5), 0.0)
    mixat(x, metal(930, 0.4, 0.4, decay=0.1, strike=0.2), 0.07)
    mixat(x, grains(0.5, 30, 400, 3000, (0.002, 0.01), decay=0.15, vel=0.4), 0.02)
    return verb(x, 'stone', 0.15, 0.4)


def step_stone(v):
    n, t = T(0.14)
    c = [1.0, 1.15, 0.9, 1.07][v]
    x = bp(nz(n), 2500 * c, 6000) * np.exp(-t / 0.003) * 0.35
    x += bp(nz(n), 450 * c, 1500 * c) * np.exp(-t / 0.018) * 1.0
    x += lp(nz(n), 260) * np.exp(-t / 0.014) * 1.2
    x += np.sin(2 * np.pi * 95 * c * t) * np.exp(-t / 0.02) * 0.4
    mixat(x, grains(0.08, 5, 1500, 4500, (0.001, 0.004), vel=0.2), 0.01)
    return verb(lp(x, 7000), 'stone', 0.12, 0.2)


def step_wood(v):
    n, t = T(0.2)
    c = [1.0, 1.1, 0.92][v]
    x = np.sin(2 * np.pi * 165 * c * t) * np.exp(-t / 0.045) + np.sin(2 * np.pi * 262 * c * t) * np.exp(-t / 0.03) * 0.6
    x += np.sin(2 * np.pi * 410 * c * t) * np.exp(-t / 0.02) * 0.3
    x += bp(nz(n), 1200, 3600) * np.exp(-t / 0.007) * 0.7
    x += lp(nz(n), 300) * np.exp(-t / 0.015) * 0.5
    return verb(x, 'room', 0.15, 0.2)


def ledge_grab(v):
    n, t = T(0.45)
    x = bp(nz(n), 500, 3200) * np.exp(-t / 0.018) * 1.0
    x += thud(140, 80, 0.04, 0.45, 0.6, 400)
    mixat(x, jingle(0.4, 1900, 4, 0.06), 0.0)
    mixat(x, whoosh(0.16, 400, 1000, 400, q=0.6, peak=0.3, body=0.2, flutter=0.5, vel=0.4), 0.02)
    return verb(x, 'stone', 0.12, 0.25)


def heal(v):
    n, t = T(2.2)
    x = np.zeros(n)
    mixat(x, glassbell(2950, 0.8, 0.5, dec=0.18), 0.0)
    mixat(x, glassbell(4120, 0.5, 0.4, dec=0.12), 0.012)
    for i in range(9):
        m, tt = T(0.05)
        f0 = U(350, 900)
        b = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.5 * tt / 0.05)) / SR) * np.exp(-tt / 0.012) * 0.25
        mixat(x, b, 0.1 + i * 0.035 + U(0, 0.02))
    for i, m_ in enumerate([74, 81, 86, 90]):
        mixat(x, glassbell(hz(m_), 0.32, 1.8, dec=1.1), 0.38 + i * 0.07)
    pad = choir(hz(74), 0.8, 0.5, 'f', 'a', voices=4, attack=0.25, release=0.6).mean(0)
    pad += choir(hz(81), 0.8, 0.4, 'f', 'a', voices=4, attack=0.25, release=0.6).mean(0)
    mixat(x, pad * 0.5, 0.35)
    return verb(x, 'chapel', 0.35, 1.2)


def _shepard(n, P, flo=20.0, K=9, fc=500.0, sig=1.0, up=True):
    t = np.arange(n) / SR
    y = np.zeros(n)
    c = U(0, 6.28)
    s = 1 if up else -1
    for k in range(K):
        fk = flo * 2 ** (k + s * t / P)
        w = np.exp(-0.5 * (np.log2(fk / fc) / sig) ** 2)
        ph = 2 * np.pi * flo * 2 ** k * P / math.log(2) * (2 ** (s * t / P) - 1) * s + c
        y += w * np.sin(ph)
        c = c + 2 * np.pi * flo * 2 ** k * P / math.log(2)
    return y


def charge_loop(v):
    n = SR  # exactly 1.0 s
    t = np.arange(n) / SR
    y = _shepard(n, 1.0, fc=420, sig=0.9) * 0.6
    hum = sum(a * np.sin(2 * np.pi * f * t + U(0, 6)) for f, a in ((98, 0.5), (196, 0.3), (294, 0.15), (392, 0.1)))
    hum *= 1 + 0.25 * np.sin(2 * np.pi * 8 * t)
    sh = circ_noise(n, 2500, 7000) * 0.06 * (1 + 0.5 * np.sin(2 * np.pi * 4 * t))
    return y + hum * 0.5 + sh


def charge_full(v):
    n, t = T(1.1)
    x = np.zeros(n)
    mixat(x, glassbell(1760, 0.9, 1.1, dec=0.7), 0)
    mixat(x, glassbell(2637, 0.6, 1.0, dec=0.55), 0.005)
    mixat(x, metal(3520, 0.3, 0.8, decay=0.3, strike=0.0), 0)
    x += tv_filter(nz(n), 2000 + 7000 * np.minimum(1, t / 0.08), q=1.5) * np.exp(-t / 0.05) * 0.35
    return verb(x, 'hall', 0.3, 0.8)


def release(v):
    x = whoosh(0.55, 160, 1200, 200, q=0.6, peak=0.45, body=1.3)
    x += whoosh(0.55, 2000, 5000, 2000, q=1.0, peak=0.45, body=0, vel=0.18)
    mixat(x, boom(0.5, 85, 40, 0.6), 0.18)
    n = len(x)
    mixat(x, metal(2800, 0.18, 0.5, decay=0.12, strike=0.0), 0.2)
    return verb(x, 'hall', 0.18, 0.5)


def posture_break(v):
    n, t = T(1.6)
    x = boom(1.0, 75, 28, 1.6) * 1.4
    for i in range(4):
        mixat(x, lp(click(0.006, 400, 6000, 1.0), 5000), 0.0 + i * 0.012 + U(0, 0.006))
    for f, d, a in ((880, 0.45, 0.7), (1310, 0.35, 0.5), (2090, 0.3, 0.35)):
        mixat(x, metal(f, a, 1.2, decay=d, strike=0.4), U(0, 0.02))
    mixat(x, grains(0.8, 50, 3000, 9000, (0.001, 0.005), decay=0.3, vel=0.4), 0.05)
    x += lp(nz(n), 900) * np.exp(-t / 0.08) * 0.7
    return verb(x, 'hall', 0.25, 0.9)


def enemy_die(v):
    n, t = T(1.4)
    x = np.zeros(n)
    mixat(x, grains(1.3, 380, 300, 2600, (0.002, 0.009), decay=0.45, vel=0.8), 0)
    fc = 1200 * (150 / 1200) ** np.minimum(1, t / 0.8)
    x += tv_filter(nz(n), fc, q=0.7, kind='lp') * np.exp(-t / 0.4) * 1.2 * np.minimum(1, t / 0.03)
    x += thud(90, 45, 0.12, 1.4, 0.5, 250)
    x += bp(nz(n), 1500, 3500) * np.exp(-t / 0.5) * 0.04
    return verb(lp(x, 5000), 'room', 0.15, 0.4)


def monster_growl(v):
    d = [1.0, 0.8, 1.25][v]
    f0 = [88, 105, 72][v]
    vw = [('o', 'a'), ('a', 'u'), ('u', 'o')][v]
    x = growl(d, f0, vw, rough=0.7, sub=0.5, rise=0.2, part='bass')
    return verb(x, 'stone', 0.2, 0.4)


def beast_roar(v):
    d = 2.6
    n, t = T(d)
    x = np.zeros(n)
    for f0, g, p in ((52, 1.0, 'bass'), (78, 0.7, 'bass'), (118, 0.45, 'tenor')):
        x += growl(d, f0, ('o', 'a'), rough=0.9, sub=0.6, rise=0.35, part=p, drive=2.5, breath=0.5)[:n] * g
    roar = formant(nz(n), 'tenor', 'a', bwmul=3.0) * 1.2
    e = np.minimum(1, t / 0.25) * np.exp(-np.maximum(0, t - 1.4) / 0.4)
    x += roar * e
    x += lp(nz(n), 110) * e * 1.2
    x = np.tanh(x * 1.5)
    return verb(x, 'hall', 0.3, 1.2)


def tele_normal(v):
    n, t = T(0.5)
    x = np.zeros(n)
    mixat(x, glassbell(3520, 0.8, 0.5, dec=0.22), 0.0)
    mixat(x, glassbell(5274, 0.5, 0.45, dec=0.16), 0.01)
    x += tv_filter(nz(n), 5000 + 6000 * np.minimum(1, t / 0.05), q=2.0) * np.exp(-t / 0.03) * 0.4
    return verb(x, 'hall', 0.25, 0.4)


def tele_heavy(v):
    n, t = T(0.75)
    x = np.zeros(n)
    mixat(x, metal(1250, 0.8, 0.75, decay=0.35, ratios=(1, 1.5, 2.25, 2.98, 4.1), amps=[1, 0.6, 0.45, 0.3, 0.2], strike=0.2), 0.0)
    mixat(x, glassbell(1480, 0.5, 0.7, dec=0.35), 0.0)
    x += lp(nz(n), 400) * np.minimum(1, t / 0.12) * np.exp(-t / 0.18) * 0.5
    return verb(x, 'hall', 0.25, 0.5)


def tele_unblockable(v):
    n, t = T(0.8)
    x = np.zeros(n)
    for f in (233.1, 246.9, 329.6, 349.2):
        st = O.brass(f, 0.22, 1.0, kind='trombone', voices=2, attack=0.01, release=0.2, sfz=0.8).mean(0)
        mixat(x, st * 1.2, 0)
    for f in (2960, 3136):
        fr = f * (1 + 0.012 * np.sin(2 * np.pi * 23 * t))
        x += np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.18) * 0.18
    x += hp(nz(n), 2500) * np.exp(-t / 0.02) * 0.5
    return verb(np.tanh(x * 1.5), 'hall', 0.25, 0.5)


def hurt(v):
    n, t = T(0.5)
    x = thud(100, 48, 0.1, 0.5, 1.0, 350)
    x += bp(nz(n), 300, 2000) * np.exp(-t / 0.03) * 0.6
    mixat(x, jingle(0.6, 1150, 4, 0.06), 0.0)
    mixat(x, metal(650, 0.4, 0.3, decay=0.08, strike=0.3), 0.005)
    return verb(x, 'room', 0.12, 0.3)


def death(v):
    n, t = T(3.4)
    x = np.zeros(n)
    mixat(x, boom(1.0, 85, 34, 1.0) * 1.3, 0.22)
    mixat(x, metal(520, 0.8, 0.8, decay=0.35, strike=0.6), 0.22)
    mixat(x, metal(930, 0.5, 0.6, decay=0.2, strike=0.3), 0.24)
    mixat(x, thud(120, 60, 0.06, 0.4, 0.5, 500), 0.47)
    mixat(x, metal(700, 0.3, 0.5, decay=0.12, strike=0.3), 0.48)
    mixat(x, grains(0.5, 25, 400, 3000, (0.002, 0.01), decay=0.2, vel=0.35), 0.24)
    sw = np.zeros(n)
    for f, a in ((73.4, 1.0), (103.8, 0.6), (146.8, 0.35)):
        sw += O.drone_bass(f, 2.0, 0.8, attack=1.2, release=1.0).mean(0)[:n] * a
    swell = np.zeros(n)
    mixat(swell, sw, 0.4)
    x += lp(swell, 900) * 1.2
    return verb(x, 'hall', 0.3, 1.0)


def resonance_skill(v):
    n, t = T(1.8)
    x = np.zeros(n)
    mixat(x, lp(whoosh(0.6, 300, 2400, 600, q=0.7, peak=0.4, body=0.7), 6000) * 0.6, 0.0)
    for m_ in (74, 78, 81):
        mixat(x, choir(hz(m_), 0.5, 1.0, 'f', 'a', voices=4, attack=0.12, release=0.5).mean(0), 0.12)
    mixat(x, glassbell(hz(86), 0.5, 1.5, dec=0.9), 0.22)
    mixat(x, glassbell(hz(93), 0.35, 1.5, dec=0.7), 0.25)
    return verb(x, 'chapel', 0.35, 1.2)


def level_up(v):
    n, t = T(3.0)
    x = np.zeros(n)
    for i, m_ in enumerate([62, 66, 69, 74]):
        mixat(x, tubular(hz(m_), 0.55, 2.6), i * 0.13)
        mixat(x, glassbell(hz(m_ + 12), 0.25, 2.0, dec=0.9), i * 0.13)
    for m_ in (62, 66, 69):
        mixat(x, choir(hz(m_), 1.2, 0.45, 'f', 'a', voices=4, attack=0.4, release=0.8).mean(0), 0.45)
    return verb(x, 'cathedral', 0.3, 1.5)


def pickup_coin(v):
    n, t = T(0.45)
    x = np.zeros(n)
    for i, f in enumerate((3150, 3950)):
        mixat(x, metal(f, 0.8 - 0.2 * i, 0.4, decay=0.12, ratios=(1, 1.58, 2.4, 3.3), amps=[1, 0.5, 0.3, 0.15], strike=0.3), 0.075 * i)
    return verb(x, 'room', 0.15, 0.2)


def pickup_item(v):
    n, t = T(0.8)
    x = np.zeros(n)
    x += bp(nz(n), 1000, 4000) * np.exp(-t / 0.06) * (1 + 0.7 * np.clip(smooth_noise(n, 50), -1, 1)) * 0.4
    mixat(x, glassbell(hz(81), 0.6, 0.7, dec=0.4), 0.03)
    mixat(x, glassbell(hz(88), 0.45, 0.7, dec=0.4), 0.09)
    return verb(x, 'room', 0.2, 0.3)


def rest_bell(v):
    x = church_bell(hz(62), 0.9, 5.5)
    x += church_bell(hz(50), 0.35, 5.5) * 0.5
    return verb(x, 'cathedral', 0.35, 2.5)


def ui_move(v):
    n, t = T(0.07)
    x = bp(nz(n), 2000, 5000) * np.exp(-t / 0.002) * 0.6
    x += np.sin(2 * np.pi * 1850 * t) * np.exp(-t / 0.012) * 0.6
    return x


def ui_ok(v):
    n, t = T(0.6)
    x = np.zeros(n)
    mixat(x, glassbell(880, 0.8, 0.6, dec=0.3), 0)
    mixat(x, glassbell(1318.5, 0.5, 0.6, dec=0.25), 0.04)
    x += bp(nz(n), 1500, 5000) * np.exp(-t / 0.003) * 0.4
    return verb(x, 'room', 0.2, 0.25)


def ui_back(v):
    n, t = T(0.35)
    x = np.zeros(n)
    mixat(x, glassbell(587.3, 0.7, 0.3, dec=0.1), 0)
    mixat(x, glassbell(440, 0.7, 0.3, dec=0.12), 0.06)
    return verb(lp(x, 3000), 'room', 0.15, 0.2)


def door_heavy(v):
    n, t = T(3.2)
    x = np.zeros(n)
    k = 0.0
    while k < 1.7:
        mixat(x, metal(U(1800, 3300), U(0.15, 0.4), 0.1, decay=0.025, strike=0.4), k)
        k += 1 / 17 + U(-0.01, 0.01)
    g = bp(nz(n), 140, 900) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * t + 2 * smooth_noise(n, 3))))
    env_ = np.clip(t / 0.2, 0, 1) * np.clip((1.85 - t) / 0.15, 0, 1)
    x += g * env_ * 0.8
    x += lp(nz(n), 120) * env_ * 0.6
    mixat(x, boom(1.0, 80, 32, 1.2) * 1.3, 1.85)
    mixat(x, metal(310, 0.9, 1.2, decay=0.5, strike=0.7), 1.85)
    mixat(x, metal(530, 0.6, 1.0, decay=0.3, strike=0.3), 1.86)
    mixat(x, grains(0.5, 30, 400, 3000, (0.002, 0.01), decay=0.2, vel=0.4), 1.87)
    return verb(x, 'stone', 0.25, 0.8)


def lever(v):
    n, t = T(0.8)
    x = np.zeros(n)
    for i in range(3):
        mixat(x, metal(U(1400, 1900), 0.5, 0.15, decay=0.03, strike=0.5), 0.06 * i)
    cr = bp(nz(n), 400, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * t)) * np.clip((t - 0.05) / 0.05, 0, 1) * np.clip((0.33 - t) / 0.05, 0, 1)
    x += cr * 0.5
    mixat(x, thud(160, 80, 0.06, 0.4, 0.9, 600), 0.33)
    mixat(x, metal(600, 0.7, 0.4, decay=0.14, strike=0.5), 0.33)
    return verb(x, 'stone', 0.18, 0.3)


def break_wall(v):
    n, t = T(2.3)
    x = np.zeros(n)
    x += boom(1.0, 110, 38, 2.3) * 1.3
    x += lp(bp(nz(n), 150, 4000) * np.exp(-t / 0.06), 3000) * 1.0
    mixat(x, lp(grains(1.8, 260, 200, 2500, (0.004, 0.025), decay=0.6, vel=0.9), 3000), 0.03)
    mixat(x, grains(1.6, 90, 2500, 7000, (0.001, 0.004), decay=0.5, vel=0.35), 0.1)
    x += lp(nz(n), 600) * np.exp(-t / 0.6) * 0.25
    return verb(x, 'stone', 0.25, 0.8)


def fire_loop(v):
    n = int(SR * 3.0)
    t = np.arange(n) / SR
    roar = circ_noise(n, 40, 700, tilt=0.5) * periodic_mod(n, [(1, 0.15), (3, 0.1), (7, 0.08)]) * 0.35
    hiss = circ_noise(n, 2500, 9000) * periodic_mod(n, [(2, 0.3), (5, 0.2)]) * 0.04
    x = roar + hiss
    for i in range(110):
        d = U(0.0008, 0.004)
        m = int(SR * d * 6)
        tt = np.arange(m) / SR
        c = U(1500, 7000)
        g = bp(nz(m), c * 0.6, min(c * 1.6, 20000)) * np.exp(-tt / d) * U(0.1, 0.8) ** 1.5
        wrapadd(x, g * 1.4, U(0, 3.0))
    for i in range(14):
        m = int(SR * 0.05)
        tt = np.arange(m) / SR
        g = bp(nz(m), 300, 1800) * np.exp(-tt / 0.008) * U(0.3, 0.8)
        wrapadd(x, g, U(0, 3.0))
    return x


def wind_loop(v):
    n = int(SR * 6.0)
    low = circ_noise(n, 80, 450, tilt=0.6) * periodic_mod(n, [(1, 0.35), (2, 0.2), (3, 0.1)], 1.0)
    mid = circ_noise(n, 350, 1300, tilt=0.3) * periodic_mod(n, [(1, 0.4), (2, 0.25), (5, 0.1)], 0.9) * 0.6
    whis = circ_noise(n, 780, 920) * np.maximum(0, periodic_mod(n, [(1, 0.6), (3, 0.3)], 0.2)) * 0.25
    hi = circ_noise(n, 2000, 6000) * periodic_mod(n, [(2, 0.4), (4, 0.2)], 0.6) * 0.08
    return low * 0.5 + mid + whis + hi


def rain_loop(v):
    n = int(SR * 6.0)
    x = circ_noise(n, 400, 9000, tilt=0.35) * 0.12
    x += circ_noise(n, 60, 400) * 0.06
    for i in range(1500):
        d = U(0.0006, 0.003)
        m = int(SR * d * 6)
        tt = np.arange(m) / SR
        c = U(1800, 9000)
        g = bp(nz(m), c * 0.6, min(c * 1.5, 20000)) * np.exp(-tt / d) * U(0.05, 0.6) ** 1.5
        wrapadd(x, g, U(0, 6.0))
    for i in range(60):
        m = int(SR * 0.02)
        tt = np.arange(m) / SR
        f0 = U(1200, 3200)
        g = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * tt / 0.02)) / SR) * np.exp(-tt / 0.004) * U(0.05, 0.2)
        wrapadd(x, g, U(0, 6.0))
    return x


def arrow_shoot(v):
    n, t = T(0.55)
    x = np.zeros(n)
    tw = ks(118, 0.12, 1.0, decay=0.12, bright=0.7, pick=0.4)
    mixat(x, tw * 1.6, 0)
    x += lp(nz(n), 500) * np.exp(-t / 0.01) * 0.6
    w = whoosh(0.35, 2200, 2600, 700, q=1.0, peak=0.15, body=0.2, vel=0.6)
    mixat(x, w, 0.02)
    return verb(x, 'room', 0.15, 0.25)


def arrow_hit(v):
    n, t = T(0.45)
    x = lp(nz(n), 700) * np.exp(-t / 0.012) * 1.0
    x += (np.sin(2 * np.pi * 230 * t) * np.exp(-t / 0.03) + 0.5 * np.sin(2 * np.pi * 370 * t) * np.exp(-t / 0.02))
    vib = osc(np.full(n, 68.0), 'saw') * (0.6 + 0.4 * np.sin(2 * np.pi * 21 * t)) * np.exp(-t / 0.09)
    x += bp(vib, 150, 2500) * 0.5
    x += bp(nz(n), 2000, 6000) * np.exp(-t / 0.004) * 0.6
    return verb(x, 'room', 0.15, 0.25)


def magic_bolt(v):
    n, t = T(0.7)
    fc = 620 * (300 / 620) ** np.minimum(1, t / 0.5)
    idx = 4 * np.exp(-t / 0.15)
    mod = np.sin(2 * np.pi * np.cumsum(fc * 1.41) / SR)
    car = np.sin(2 * np.pi * np.cumsum(fc) / SR + idx * mod)
    x = car * np.minimum(1, t / 0.01) * np.exp(-t / 0.25) * 0.6
    x += tv_filter(nz(n), 3200 * (700 / 3200) ** np.minimum(1, t / 0.4), q=1.2) * np.exp(-t / 0.2) * 0.8
    x += thud(90, 45, 0.08, 0.7, 0.5, 300)
    return verb(x, 'hall', 0.25, 0.5)


def explosion(v):
    n, t = T(2.6)
    x = boom(1.0, 120, 26, 2.6) * 1.5
    fc = 7000 * (250 / 7000) ** np.minimum(1, t / 1.2)
    x += tv_filter(nz(n), fc, q=0.7, kind='lp', block=64) * np.exp(-t / 0.5) * 1.2 * np.minimum(1, t / 0.004)
    mixat(x, grains(1.6, 120, 400, 5000, (0.002, 0.012), decay=0.5, vel=0.5), 0.15)
    x += lp(nz(n), 90) * np.exp(-t / 0.9) * 0.6
    return verb(np.tanh(x * 1.2), 'hall', 0.25, 1.0)


# ====================================================================== second batch of effects
def _bell_partials(f, length, vel=1.0, bright=1.0, decay=1.0):
    """church-bell partial set with a slower, heavier decay (big bronze) -> mono"""
    n, t = T(length)
    P = [(0.25, 0.45, 14.0), (0.5, 0.65, 10.0), (0.6, 0.55, 7.0), (0.75, 0.25, 5.0), (1.0, 1.0, 5.5), (1.26, 0.35, 3.0),
         (1.34, 0.22, 2.2), (1.5, 0.3, 1.8), (2.0, 0.22, 1.3), (2.51, 0.14 * bright, 0.8), (2.66, 0.11 * bright, 0.7),
         (3.02, 0.08 * bright, 0.5), (4.07, 0.05 * bright, 0.3)]
    x = np.zeros(n)
    for r, a, d in P:
        fr = f * r
        if fr > SR * 0.45:
            continue
        sp = U(0.15, 0.9)
        for s in (-0.5, 0.5):
            x += a * 0.5 * np.sin(2 * np.pi * (fr + s * sp) * t + U(0, 6.28)) * np.exp(-t / (d * decay))
    return x * vel


def bell_toll(v):
    n, t = T(9.0)
    x = _bell_partials(hz(43), 9.0, 1.0, 0.9, 1.0)
    x += _bell_partials(hz(43) * 1.0035, 9.0, 0.35, 0.6, 0.8)
    x += lp(nz(n), 400) * np.exp(-t / 0.05) * 0.6 + bp(nz(n), 800, 4000) * np.exp(-t / 0.01) * 0.5     # clapper strike
    x *= 1 - np.exp(-t / 0.002)
    return verb(x, 'cathedral', 0.3, 3.0)


def bell_small(v):
    f = [hz(74), hz(76)][v]
    x = church_bell(f, 0.9, 3.2, bright=1.1) + church_bell(f * 2.003, 0.15, 3.2) * 0.3
    return verb(x, 'hall', 0.3, 1.2)


def _voice(f0, dur, vowel, part, vel=1.0, rise=0.15, vib=0.03):
    n, t = T(dur)
    cont = 1 + rise * np.sin(np.pi * np.clip(t / dur, 0, 1)) - 0.05 * t / dur
    f = f0 * cont * (1 + vib * np.sin(2 * np.pi * U(4.5, 6.5) * t + U(0, 6)) + 0.01 * smooth_noise(n, 6))
    src = osc(f, 'glott') + nz(n) * 0.12
    y = formant(src, part, vowel, bwmul=1.6)
    e = np.minimum(1, t / U(0.04, 0.12)) * np.exp(-np.maximum(0, t - dur * 0.55) / (dur * 0.2))
    return hp(y, 90) * e * vel


def crowd_cheer(v):
    n, t = T(3.2)
    x = np.zeros(n)
    for i in range(34):
        f0 = U(105, 330)
        part = 'bass' if f0 < 150 else 'tenor' if f0 < 220 else 'alto' if f0 < 300 else 'soprano'
        vw = ['a', 'e', 'o', 'a'][i % 4]
        mixat(x, _voice(f0, U(0.7, 2.0), vw, part, U(0.4, 1.0), rise=U(0.08, 0.3)), U(0.0, 0.5) ** 1.5)
    claps = np.zeros(n)
    for i in range(260):
        st = U(0, 1) ** 1.3 * 2.8
        m, tt = T(0.03)
        g = bp(nz(m), U(900, 1600), U(2400, 4200)) * np.exp(-tt / U(0.004, 0.009)) * U(0.3, 1.0)
        mixat(claps, g * math.exp(-max(0, st - 1.4) / 0.9), st)
    for i in range(2):          # two whistles
        m, tt = T(0.6)
        fr = U(1800, 2600) * (1 + 0.25 * np.sin(np.pi * tt / 0.6)) * (1 + 0.01 * np.sin(2 * np.pi * 30 * tt))
        mixat(x, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * tt / 0.6) * 0.06, U(0.2, 0.9))
    x = x / (np.max(np.abs(x)) + 1e-9) + claps / (np.max(np.abs(claps)) + 1e-9) * 0.45
    x += lp(nz(n), 600) * np.exp(-((t - 0.9) / 0.9) ** 2) * 0.15
    return verb(x, 'hall', 0.25, 1.0)


def crowd_murmur_loop(v):
    n = int(SR * 6.0)
    x = circ_noise(n, 150, 1400, tilt=0.6) * periodic_mod(n, [(2, 0.15), (5, 0.1)]) * 0.05
    for i in range(520):
        f0 = U(95, 250)
        part = 'bass' if f0 < 140 else 'tenor' if f0 < 190 else 'alto'
        d = U(0.07, 0.24)
        m, tt = T(d)
        f = f0 * (1 + U(-0.15, 0.15) * tt / d)
        src = osc(f, 'glott') + nz(m) * 0.15
        syl = formant(src, part, ['a', 'e', 'o', 'u'][int(U(0, 4))], bwmul=1.8)
        e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 1.5
        far = U(0.15, 1.0) ** 1.5
        wrapadd(x, lp(syl * e, 2200 + 1800 * far) * far * 0.35, U(0, 6.0))
    return x


def grail_hum_loop(v):
    Tl = 6.0
    n = int(SR * Tl)
    t = np.arange(n) / SR
    q = lambda f: round(f * Tl) / Tl          # every partial completes whole cycles in the loop
    x = np.zeros(n)
    for f, a in ((55.0, 1.0), (110.0, 0.55), (82.5, 0.35), (165.0, 0.25), (220.0, 0.15), (330.0, 0.08)):
        for det in (-1, 1):
            fr = q(f + det * 0.5 / Tl * 2)
            x += a * 0.5 * np.sin(2 * np.pi * fr * t + U(0, 6.28))
    shimmer = np.zeros(n)
    for f, a in ((1760.0, 0.05), (2637.0, 0.035), (3520.0, 0.025), (2217.0, 0.03)):
        shimmer += a * np.sin(2 * np.pi * q(f) * t + U(0, 6.28)) * (0.5 + 0.5 * np.sin(2 * np.pi * int(U(1, 4)) * t / Tl + U(0, 6)))
    breath = circ_noise(n, 300, 1200, tilt=0.3) * 0.02 * periodic_mod(n, [(1, 0.4), (3, 0.2)])
    x = x * periodic_mod(n, [(2, 0.12), (3, 0.08)]) + shimmer + breath
    return x


def core_break(v):
    n, t = T(3.0)
    x = boom(1.0, 110, 30, 3.0) * 1.2
    for f, a, d in ((1870, 0.8, 0.9), (2410, 0.6, 0.7), (3290, 0.5, 0.5), (4570, 0.35, 0.35), (1290, 0.5, 1.1)):
        mixat(x, metal(f, a, 2.5, decay=d, ratios=(1, 1.41, 2.13, 2.87, 3.92), amps=[1, 0.6, 0.45, 0.3, 0.2], strike=0.6, spread=0.003), U(0, 0.01))
    mixat(x, glassbell(hz(93), 0.6, 2.0, dec=1.0), 0.0)
    x += hp(nz(n), 2500) * np.exp(-t / 0.02) * 0.9
    mixat(x, grains(2.2, 420, 2500, 11000, (0.0008, 0.004), decay=0.6, vel=0.6), 0.01)
    mixat(x, grains(1.5, 120, 600, 3000, (0.002, 0.008), decay=0.4, vel=0.5), 0.02)
    sh = np.zeros(n)
    for i, m_ in enumerate((96, 93, 89, 86, 81, 77)):
        mixat(sh, glassbell(hz(m_), 0.25, 1.2, dec=0.6), 0.25 + i * 0.09)
    x += sh
    return verb(np.tanh(x * 1.1), 'hall', 0.3, 1.2)


def chain_rattle(v):
    n, t = T(1.0)
    x = np.zeros(n)
    k = 0.0
    burst = [0.0, 0.22, 0.5][: 2 + v]
    for b0 in burst:
        for i in range(int(U(10, 16))):
            at = b0 + U(0, 0.2) ** 1.3
            mixat(x, metal(U(2200, 4800), U(0.2, 0.7), 0.12, decay=U(0.02, 0.05), ratios=(1, 1.6, 2.4, 3.1), amps=[1, 0.6, 0.4, 0.2], strike=0.5), at)
    x += bp(nz(n), 1500, 6000) * np.exp(-t / 0.3) * 0.05
    return verb(x, 'room', 0.15, 0.3)


def hook_throw(v):
    n, t = T(1.2)
    x = np.zeros(n)
    mixat(x, whoosh(0.55, 300, 1400, 400, q=0.8, peak=0.5, body=0.4, flutter=0.5, vel=0.8), 0.0)
    for i in range(14):                           # rope / chain paying out
        mixat(x, metal(U(1800, 3600), U(0.1, 0.3), 0.08, decay=0.02, strike=0.4), 0.1 + i * 0.035 + U(0, 0.01))
    mixat(x, metal(1250, 0.9, 0.5, decay=0.14, ratios=(1, 1.52, 2.43, 3.17), amps=[1, 0.6, 0.4, 0.25], strike=0.7), 0.62)   # catch
    mixat(x, thud(220, 110, 0.03, 0.3, 0.5, 900), 0.62)
    mixat(x, metal(1700, 0.4, 0.3, decay=0.06, strike=0.3), 0.7)
    return verb(x, 'stone', 0.18, 0.4)


def _bubbles(n, count, span, lo=300, hi=1200, vel=0.3, start=0.0):
    x = np.zeros(n)
    for i in range(count):
        d = U(0.01, 0.04)
        m, tt = T(d)
        f0 = U(lo, hi)
        b = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.8 * tt / d)) / SR) * np.exp(-tt / (d * 0.35)) * U(0.3, 1.0)
        mixat(x, b * vel, start + U(0, 1) ** 1.6 * span)
    return x


def water_splash(v):
    n, t = T(1.3)
    x = bp(nz(n), 300, 5000) * np.exp(-t / [0.12, 0.09][v]) * (1 - np.exp(-t / 0.004)) * 1.0
    x += lp(nz(n), 600) * np.exp(-t / 0.05) * 0.8
    x += _bubbles(n, 26, 0.5, 300, 1400, 0.35, 0.02)
    mixat(x, grains(1.0, 70, 2500, 9000, (0.001, 0.004), decay=0.35, vel=0.35), 0.08)        # droplets falling back
    return verb(x, 'stone', 0.15, 0.4)


def step_water(v):
    n, t = T(0.42)
    c = [1.0, 1.12, 0.9][v]
    x = bp(nz(n), 400 * c, 3500 * c) * np.exp(-t / 0.035) * (1 - np.exp(-t / 0.003)) * 0.8
    x += thud(90 * c, 50, 0.04, 0.42, 0.5, 300)
    x += _bubbles(n, 6, 0.15, 400, 1500, 0.25, 0.01)
    mixat(x, grains(0.25, 14, 2500, 8000, (0.001, 0.003), decay=0.1, vel=0.25), 0.03)
    return verb(x, 'stone', 0.1, 0.2)


def step_metal(v):
    n, t = T(0.55)
    c = [1.0, 1.08, 0.94][v]
    x = thud(105 * c, 48, 0.06, 0.55, 1.0, 320)
    x += bp(nz(n), 300, 1800) * np.exp(-t / 0.02) * 0.6
    mixat(x, metal(640 * c, 0.6, 0.4, decay=0.12, ratios=(1, 2.11, 2.93, 4.07, 1.43), amps=[1, 0.5, 0.4, 0.2, 0.4], strike=0.5), 0.004)
    mixat(x, metal(1180 * c, 0.3, 0.3, decay=0.07, strike=0.3), 0.012)
    mixat(x, jingle(0.4, 2100 * c, 5, 0.06), 0.01)
    return verb(x, 'stone', 0.12, 0.25)


def stomp_giant(v):
    n, t = T(2.0)
    x = boom(1.0, [62, 55][v], [24, 22][v], 2.0) * 1.6
    x += lp(nz(n), 90) * np.exp(-t / 0.45) * 0.9 * np.minimum(1, t / 0.01)
    x += lp(bp(nz(n), 100, 900) * np.exp(-t / 0.06), 900) * 0.6
    mixat(x, lp(grains(1.2, 60, 200, 1800, (0.003, 0.015), decay=0.35, vel=0.45), 2000), 0.05)
    return verb(np.tanh(x * 1.2), 'stone', 0.18, 0.8)


def shield_bash(v):
    n, t = T(0.8)
    x = thud([210, 190][v], 95, 0.05, 0.8, 1.0, 900)
    x += bp(nz(n), 250, 2500) * np.exp(-t / 0.025) * 0.8
    mixat(x, metal([460, 510][v], 0.7, 0.6, decay=0.2, ratios=(1, 1.7, 2.6, 3.9, 0.55), amps=[1, 0.6, 0.4, 0.2, 0.4], strike=0.5), 0.003)
    mixat(x, grains(0.2, 12, 1500, 6000, (0.001, 0.004), decay=0.05, vel=0.3), 0.0)
    return verb(x, 'room', 0.15, 0.3)


def crossbow_reload(v):
    n, t = T(1.4)
    x = np.zeros(n)
    k = 0.05
    for i in range(9):                        # ratchet clicks of the crank
        mixat(x, metal(U(2600, 3200), 0.45, 0.06, decay=0.012, ratios=(1, 1.6, 2.3), amps=[1, 0.5, 0.3], strike=0.6), k)
        mixat(x, click(0.002, 1500, 7000, 0.5), k)
        k += 0.085 + U(-0.008, 0.008)
    cr = bp(nz(n), 350, 900) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 6 * t))) * np.clip((t - 0.05) / 0.05, 0, 1) * np.clip((0.85 - t) / 0.08, 0, 1)
    x += cr * 0.25                            # wood + string creak under tension
    mixat(x, metal(1500, 0.9, 0.3, decay=0.06, strike=0.7), 0.95)     # the latch
    mixat(x, thud(260, 140, 0.02, 0.3, 0.6, 1500), 0.95)
    return verb(x, 'room', 0.15, 0.25)


def crossbow_shoot(v):
    n, t = T(0.8)
    x = np.zeros(n)
    tw = ks(82, 0.2, 1.0, decay=0.16, bright=0.75, pick=0.35)
    mixat(x, tw * 2.0, 0)
    mixat(x, metal(1900, 0.5, 0.2, decay=0.03, strike=0.6), 0.0)
    x += thud(160, 70, 0.05, 0.8, 0.9, 700)
    mixat(x, whoosh(0.4, 1600, 2400, 600, q=1.0, peak=0.12, body=0.3, vel=0.7), 0.015)
    return verb(x, 'room', 0.15, 0.3)


def _bark(f0, dur=0.2, vel=1.0):
    n, t = T(dur)
    f = f0 * (1 + 0.45 * np.exp(-t / 0.03)) * (1 - 0.18 * t / dur) * (1 + 0.03 * smooth_noise(n, 30))
    src = osc(f, 'saw') + 0.4 * osc(f / 2, 'saw') + nz(n) * 0.6
    src *= 1 + 0.5 * np.clip(smooth_noise(n, 60), -1.5, 1.5)
    y = formant(src, 'alto', 'a', bwmul=2.2) + formant(src, 'tenor', 'o', bwmul=2.5) * 0.5
    y = np.tanh(y * 3) * 0.5
    e = (1 - np.exp(-t / 0.004)) * np.exp(-np.maximum(0, t - dur * 0.25) / (dur * 0.3))
    return hp(y, 120) * e * vel


def dog_bark(v):
    n, t = T(0.9)
    x = np.zeros(n)
    f0 = [330, 290, 380][v]
    mixat(x, _bark(f0, 0.2, 1.0), 0.0)
    if v != 1:
        mixat(x, _bark(f0 * 1.06, 0.17, 0.8), 0.24)
    return verb(x, 'stone', 0.15, 0.35)


def dog_snarl(v):
    d = [1.3, 1.0][v]
    x = growl(d, [118, 135][v], ('o', 'a'), rough=1.0, sub=0.3, rise=0.1, part='tenor', drive=2.5, breath=0.5)
    n, t = T(d)
    hiss = bp(nz(n), 2500, 7000) * (0.5 + 0.5 * np.clip(smooth_noise(n, 12), -1, 1)) * np.minimum(1, t / 0.1) * np.exp(-np.maximum(0, t - d * 0.7) / 0.15)
    x = x[:n] + hiss * 0.15
    return verb(x, 'stone', 0.15, 0.3)


def spear_thrust(v):
    d = [0.26, 0.22][v]
    n, t = T(d + 0.25)
    x = np.zeros(n)
    mixat(x, whoosh(d, 900, 3600, 1800, q=1.3, peak=0.25, body=0.25, vel=0.9), 0.0)
    for i in range(3):                         # shaft rattle in the grip
        mixat(x, bp(nz(int(SR * 0.03)), 600, 2400) * np.exp(-np.arange(int(SR * 0.03)) / (SR * 0.006)) * 0.3, 0.01 + i * 0.03)
    mixat(x, metal(3800 + 300 * v, 0.18, 0.25, decay=0.05, strike=0.0), d * 0.3)
    return verb(lp(x, 9000), 'room', 0.1, 0.15)


def whoosh_big(v):
    d = [0.85, 0.75][v]
    x = whoosh(d, 120, 650 - 60 * v, 150, q=0.6, peak=0.55, body=1.4, flutter=0.35)
    x += whoosh(d, 600, 2200, 500, q=0.9, peak=0.55, body=0.0, vel=0.25)
    n = len(x)
    t = np.arange(n) / SR
    x += lp(nz(n), 120) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * 0.5
    return verb(x, 'hall', 0.18, 0.5)


def ground_crack(v):
    n, t = T(1.9)
    x = np.zeros(n)
    at = 0.0
    k = 0
    while at < 0.9:                           # cracks accelerate
        mixat(x, lp(click(U(0.003, 0.008), 300, 5000, U(0.6, 1.2)), 4500), at)
        mixat(x, thud(U(120, 200), 60, 0.03, 0.2, U(0.2, 0.5), 500), at)
        at += max(0.025, 0.16 * math.exp(-k / 5)) + U(0, 0.02)
        k += 1
    x += lp(nz(n), 140) * np.clip(t / 0.4, 0, 1) * np.exp(-np.maximum(0, t - 0.9) / 0.35) * 0.7
    mixat(x, boom(0.9, 90, 30, 1.0), 0.85)
    mixat(x, grains(0.9, 90, 300, 3000, (0.002, 0.012), decay=0.3, vel=0.45), 0.85)
    return verb(x, 'stone', 0.2, 0.6)


def dark_pulse(v):
    n, t = T(1.8)
    sw = np.clip(t / 1.0, 0, 1) ** 2.2 * (t < 1.02)
    x = tv_filter(nz(n), 200 + 1800 * np.clip(t / 1.0, 0, 1) ** 2, q=0.8, kind='bp') * sw * 0.8
    for f, det in ((55, 0.0), (55 * 1.5 * 1.004, 0.0), (55 * 2 ** (6 / 12), 0.0), (110 * 1.006, 0.0)):
        fr = f * (1 + 0.02 * np.sin(2 * np.pi * 5 * t))
        x += osc(fr, 'saw') * sw * 0.12
    m, tt = T(0.8)
    whomp = np.sin(2 * np.pi * np.cumsum(30 + 90 * np.exp(-tt / 0.06)) / SR) * np.exp(-tt / 0.25) * 1.3
    whomp += lp(nz(m), 300) * np.exp(-tt / 0.06) * 0.6
    mixat(x, whomp, 1.0)
    rv = np.zeros(n)
    mixat(rv, choir(hz(38), 1.0, 0.6, 'm', 'u', voices=4, attack=0.8, release=0.3).mean(0), 0.0)
    x += lp(rv, 800) * 0.6
    return verb(np.tanh(x * 1.3), 'hall', 0.25, 0.7)


def door_slam(v):
    n, t = T(1.6)
    x = boom(1.0, 120, 45, 1.6) * 1.2
    x += bp(nz(n), 120, 1500) * np.exp(-t / 0.05) * 1.0
    x += np.sin(2 * np.pi * 175 * t) * np.exp(-t / 0.08) * 0.5 + np.sin(2 * np.pi * 290 * t) * np.exp(-t / 0.05) * 0.3   # the wood
    mixat(x, metal(980, 0.6, 0.4, decay=0.08, ratios=(1, 1.6, 2.4, 3.3), amps=[1, 0.5, 0.3, 0.2], strike=0.6), 0.06)    # latch
    mixat(x, metal(1400, 0.4, 0.3, decay=0.05, strike=0.4), 0.1)
    mixat(x, grains(0.6, 20, 400, 3000, (0.002, 0.01), decay=0.2, vel=0.25), 0.02)
    return verb(x, 'stone', 0.25, 0.8)


def page_turn(v):
    d = [0.42, 0.36][v]
    n, t = T(d + 0.1)
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.3
    crinkle = 1 + 1.2 * np.clip(smooth_noise(n, 90), -1, 1.5)
    x = bp(nz(n), 1200, 7000) * e * crinkle * 0.5
    x += hp(nz(n), 4000) * e * 0.15
    for i in range(6):
        mixat(x, click(0.0015, 2000, 9000, U(0.1, 0.3)), U(0.05, d))
    mixat(x, bp(nz(int(SR * 0.05)), 300, 1500) * np.exp(-np.arange(int(SR * 0.05)) / (SR * 0.01)) * 0.3, d * 0.85)  # page lands
    return verb(lp(x, 11000), 'room', 0.12, 0.15)


def heartbeat(v):
    n, t = T(1.0)
    x = np.zeros(n)
    for at, a, f in ((0.0, 1.0, 52), (0.26, 0.7, 60)):
        m, tt = T(0.5)
        b = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-tt / 0.02))) / SR) * np.exp(-tt / 0.07) * (1 - np.exp(-tt / 0.006))
        b += lp(nz(m), 180) * np.exp(-tt / 0.02) * 0.3
        mixat(x, b * a, at)
    return lp(x, 300)


def text_blip(v):
    n, t = T(0.045)
    f = [1320, 1480, 1240][v]
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.008) * (1 - np.exp(-t / 0.0006))
    x += np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.004) * 0.15
    return x


def menu_open(v):
    n, t = T(0.7)
    x = np.zeros(n)
    mixat(x, glassbell(hz(81), 0.6, 0.6, dec=0.35), 0)
    mixat(x, glassbell(hz(88), 0.55, 0.6, dec=0.4), 0.07)
    x += lp(whoosh(0.7, 800, 3000, 1200, q=0.8, peak=0.25, body=0.0, vel=0.12), 6000)[:n]
    return verb(x, 'room', 0.2, 0.3)


def menu_close(v):
    n, t = T(0.55)
    x = np.zeros(n)
    mixat(x, glassbell(hz(84), 0.55, 0.45, dec=0.25), 0)
    mixat(x, glassbell(hz(77), 0.55, 0.45, dec=0.3), 0.06)
    x += lp(nz(n), 900) * np.exp(-t / 0.012) * 0.2
    return verb(lp(x, 5000), 'room', 0.15, 0.25)


def flag_plant(v):
    n, t = T(1.2)
    x = thud(170, 80, 0.04, 1.2, 0.9, 900)
    mixat(x, metal(1850, 0.7, 0.4, decay=0.06, ratios=(1, 1.47, 2.3, 3.2), amps=[1, 0.5, 0.35, 0.2], strike=0.8), 0.0)   # iron tip on stone
    x += bp(nz(n), 2000, 8000) * np.exp(-t / 0.006) * 0.4
    tw = ks(112, 0.6, 0.9, decay=0.5, bright=0.35, pick=0.45)                                                         # the shaft quivers
    tw = tw[:n] if len(tw) >= n else np.concatenate([tw, np.zeros(n - len(tw))])
    x += tw * (1 + 0.6 * np.sin(2 * np.pi * 14 * t)) * 0.8
    mixat(x, grains(0.4, 25, 1500, 6000, (0.001, 0.004), decay=0.12, vel=0.3), 0.005)                                 # grit
    x = np.tanh(x * 1.6 / (np.max(np.abs(x)) + 1e-9))                                                                # dense, not spiky
    return verb(x, 'stone', 0.15, 0.4)


def debris_fall(v):
    n, t = T(1.6)
    x = np.zeros(n)
    at = 0.0
    for i in range([7, 9][v]):
        f = U(280, 900)
        a = U(0.4, 1.0) * math.exp(-at / 1.2)
        mixat(x, metal(f, a, 0.6, decay=U(0.08, 0.2), ratios=(1, 2.11, 2.93, 4.07, 1.43), amps=[1, 0.5, 0.35, 0.2, 0.4], strike=0.6), at)
        mixat(x, thud(U(110, 180), 60, 0.04, 0.3, a * 0.8, 600), at)
        at += U(0.04, 0.22)
    mixat(x, grains(1.2, 40, 400, 3000, (0.002, 0.01), decay=0.4, vel=0.3), 0.0)
    return verb(x, 'stone', 0.18, 0.5)


def beast_charge(v):
    n, t = T(1.9)
    x = lp(nz(n), 110) * np.clip(t / 0.3, 0, 1) * np.exp(-np.maximum(0, t - 1.3) / 0.25) * 0.8
    at = 0.0
    k = 0
    while at < 1.3:                           # gallop: three-beat groups, accelerating
        for j, off in enumerate((0.0, 0.07, 0.15)):
            mixat(x, boom(U(0.5, 0.8) * (1.0 if j == 0 else 0.75), U(85, 105), 35, 0.5), at + off)
            mixat(x, lp(grains(0.12, 6, 300, 2000, (0.002, 0.008), vel=0.3), 2500), at + off)
        at += max(0.27, 0.42 - 0.03 * k)
        k += 1
    g = growl(1.2, 70, ('o', 'a'), rough=0.8, sub=0.6, rise=0.25, part='bass', drive=2.0)
    mixat(x, g * 0.35, 0.3)
    return verb(np.tanh(x * 1.2), 'stone', 0.15, 0.5)


def rest_ignite(v):
    n, t = T(1.8)
    fc = 300 + 2700 * np.clip(t / 0.35, 0, 1) ** 1.5
    x = tv_filter(nz(n), fc, q=0.6, kind='lp', block=64) * np.clip(t / 0.25, 0, 1) ** 2 * np.exp(-np.maximum(0, t - 0.35) / 0.5) * 1.2
    x += lp(nz(n), 160) * np.clip(t / 0.3, 0, 1) * np.exp(-np.maximum(0, t - 0.4) / 0.6) * 0.7          # the fwoomp
    for i in range(60):                       # crackle as it catches
        d = U(0.0008, 0.003)
        m, tt = T(d * 6)
        g = bp(nz(m), 1500, 7000) * np.exp(-tt / d) * U(0.1, 0.7) ** 1.5
        mixat(x, g, 0.2 + U(0, 1) ** 0.8 * 1.4)
    warm = sum(a * np.sin(2 * np.pi * f * t + U(0, 6)) for f, a in ((147, 0.3), (220, 0.18), (294, 0.1)))
    x += warm * np.clip((t - 0.25) / 0.3, 0, 1) * np.exp(-np.maximum(0, t - 0.6) / 0.5) * 0.35
    mixat(x, glassbell(hz(74), 0.25, 1.2, dec=0.7), 0.3)
    return verb(x, 'chapel', 0.25, 0.8)


# id -> (function, variations, manifest gain, loop)
SFX = {
    'swing_light': (swing_light, 3, 0.8, False), 'swing_heavy': (swing_heavy, 2, 0.9, False),
    'swing_rapier': (swing_rapier, 3, 0.75, False), 'hit_flesh': (hit_flesh, 3, 0.9, False),
    'hit_armor': (hit_armor, 3, 0.85, False), 'hit_heavy': (hit_heavy, 1, 1.0, False),
    'parry': (parry, 2, 0.9, False), 'block': (block, 1, 0.85, False), 'dodge': (dodge, 2, 0.7, False),
    'jump': (jump, 1, 0.6, False), 'land': (land, 1, 0.65, False), 'land_heavy': (land_heavy, 1, 0.85, False),
    'step_stone': (step_stone, 4, 0.45, False), 'step_wood': (step_wood, 3, 0.45, False),
    'ledge_grab': (ledge_grab, 1, 0.7, False), 'heal': (heal, 1, 0.8, False),
    'charge_loop': (charge_loop, 1, 0.6, True), 'charge_full': (charge_full, 1, 0.8, False),
    'release': (release, 1, 1.0, False), 'posture_break': (posture_break, 1, 1.0, False),
    'enemy_die': (enemy_die, 1, 0.85, False), 'monster_growl': (monster_growl, 3, 0.85, False),
    'beast_roar': (beast_roar, 1, 1.0, False), 'tele_normal': (tele_normal, 1, 0.75, False),
    'tele_heavy': (tele_heavy, 1, 0.8, False), 'tele_unblockable': (tele_unblockable, 1, 0.85, False),
    'hurt': (hurt, 1, 0.9, False), 'death': (death, 1, 1.0, False), 'resonance_skill': (resonance_skill, 1, 0.9, False),
    'level_up': (level_up, 1, 0.8, False), 'pickup_coin': (pickup_coin, 1, 0.6, False),
    'pickup_item': (pickup_item, 1, 0.7, False), 'rest_bell': (rest_bell, 1, 0.8, False),
    'ui_move': (ui_move, 1, 0.5, False), 'ui_ok': (ui_ok, 1, 0.6, False), 'ui_back': (ui_back, 1, 0.6, False),
    'door_heavy': (door_heavy, 1, 0.9, False), 'lever': (lever, 1, 0.8, False), 'break_wall': (break_wall, 1, 1.0, False),
    'fire_loop': (fire_loop, 1, 0.6, True), 'wind_loop': (wind_loop, 1, 0.55, True), 'rain_loop': (rain_loop, 1, 0.55, True),
    'arrow_shoot': (arrow_shoot, 1, 0.8, False), 'arrow_hit': (arrow_hit, 1, 0.8, False),
    'magic_bolt': (magic_bolt, 1, 0.85, False), 'explosion': (explosion, 1, 1.0, False),
    # second batch
    'bell_toll': (bell_toll, 1, 0.9, False), 'bell_small': (bell_small, 2, 0.7, False),
    'crowd_cheer': (crowd_cheer, 2, 0.8, False), 'crowd_murmur_loop': (crowd_murmur_loop, 1, 0.4, True),
    'grail_hum_loop': (grail_hum_loop, 1, 0.5, True), 'core_break': (core_break, 1, 1.0, False),
    'chain_rattle': (chain_rattle, 2, 0.7, False), 'hook_throw': (hook_throw, 1, 0.8, False),
    'water_splash': (water_splash, 2, 0.8, False), 'step_water': (step_water, 3, 0.45, False),
    'step_metal': (step_metal, 3, 0.55, False), 'stomp_giant': (stomp_giant, 2, 1.0, False),
    'shield_bash': (shield_bash, 2, 0.9, False), 'crossbow_reload': (crossbow_reload, 1, 0.6, False),
    'crossbow_shoot': (crossbow_shoot, 1, 0.85, False), 'dog_bark': (dog_bark, 3, 0.8, False),
    'dog_snarl': (dog_snarl, 2, 0.8, False), 'spear_thrust': (spear_thrust, 2, 0.8, False),
    'whoosh_big': (whoosh_big, 2, 0.8, False), 'ground_crack': (ground_crack, 1, 0.9, False),
    'dark_pulse': (dark_pulse, 1, 0.9, False), 'door_slam': (door_slam, 1, 0.9, False),
    'page_turn': (page_turn, 2, 0.5, False), 'heartbeat': (heartbeat, 1, 0.6, False),
    'text_blip': (text_blip, 3, 0.25, False), 'menu_open': (menu_open, 1, 0.5, False),
    'menu_close': (menu_close, 1, 0.5, False), 'flag_plant': (flag_plant, 1, 0.85, False),
    'debris_fall': (debris_fall, 2, 0.85, False), 'beast_charge': (beast_charge, 1, 0.95, False),
    'rest_ignite': (rest_ignite, 1, 0.7, False),
}


def fname(sid, v):
    return f'{sid}.mp3' if v == 0 else f'{sid}_{v + 1}.mp3'


def trim_tail(x, thresh_db=-60):
    a = np.abs(x)
    th = np.max(a) * 10 ** (thresh_db / 20)
    idx = np.nonzero(a > th)[0]
    end = min(len(x), (idx[-1] if len(idx) else len(x)) + int(SR * 0.02))
    return x[:end]


def render(sid, v):
    fn, nv, gain, loop = SFX[sid]
    O.seed(sum(ord(c) * (i + 3) for i, c in enumerate(sid)) * 10 + v)
    x = np.asarray(fn(v), dtype=float)
    if x.ndim > 1:
        x = x.mean(0)
    if loop:
        x = x - x.mean()
        x = x / (np.max(np.abs(x)) + 1e-12) * PEAK
        return x
    x = hp(x, 25)
    x = trim_tail(x)
    x = fade(x, 0.001, min(0.04, len(x) / SR * 0.2))
    return x / (np.max(np.abs(x)) + 1e-12) * PEAK


# perceived-loudness targets (max momentary loudness, LUFS) per group -> manifest gain (files all peak at -3 dBFS)
GROUP = {   # (150 ms window loudness)
    -15: ['hit_heavy', 'posture_break', 'explosion', 'beast_roar', 'break_wall', 'death', 'release'],
    -17: ['hit_flesh', 'hit_armor', 'parry', 'block', 'hurt', 'tele_unblockable', 'monster_growl', 'magic_bolt'],
    -18: ['tele_normal', 'tele_heavy', 'land_heavy', 'door_heavy', 'enemy_die', 'arrow_hit', 'arrow_shoot', 'resonance_skill'],
    -20: ['swing_light', 'swing_heavy', 'swing_rapier', 'heal', 'level_up', 'rest_bell', 'charge_full', 'lever', 'pickup_item'],
    -22: ['dodge', 'jump', 'land', 'ledge_grab', 'pickup_coin', 'ui_ok', 'ui_back'],
    -24: ['ui_move', 'charge_loop'],
    -27: ['step_stone', 'step_wood', 'fire_loop'],
    -30: ['wind_loop', 'rain_loop'],
}
for _tgt, _ids in {   # second batch
    -15: ['core_break'],
    -17: ['shield_bash', 'crossbow_shoot', 'door_slam', 'stomp_giant', 'ground_crack', 'beast_charge', 'dark_pulse'],
    -18: ['bell_toll', 'crowd_cheer', 'water_splash', 'chain_rattle', 'hook_throw', 'debris_fall', 'flag_plant', 'dog_snarl',
          'whoosh_big', 'spear_thrust', 'dog_bark', 'rest_ignite'],
    -20: ['bell_small', 'crossbow_reload', 'step_metal'],
    -22: ['menu_open', 'menu_close', 'heartbeat'],
    -24: ['page_turn', 'step_water'],
    -27: ['crowd_murmur_loop', 'grail_hum_loop'],
    -30: ['text_blip'],
}.items():
    GROUP.setdefault(_tgt, []).extend(_ids)
TARGET_OF = {sid: tgt for tgt, ids in GROUP.items() for sid in ids}


def momentary_max(x):
    """max K-weighted loudness over 150 ms blocks (short sounds are not averaged away), mono"""
    y = O._kw(np.asarray(x)[None])[0]
    blk, hop = int(0.15 * SR), int(0.02 * SR)
    if len(y) < blk:
        y = np.concatenate([y, np.zeros(blk - len(y))])
    ms = [np.mean(y[i:i + blk] ** 2) for i in range(0, len(y) - blk + 1, hop)]
    return float(-0.691 + 10 * np.log10(max(ms) + 1e-12))


def auto_gains():
    gains = {}
    for sid, (fn, nv, gain, loop) in SFX.items():
        p = os.path.join(OUT, fname(sid, 0))
        if not os.path.exists(p):
            gains[sid] = gain
            continue
        L = momentary_max(O.decode(p, 1)[0])
        gains[sid] = float(np.clip(10 ** ((TARGET_OF.get(sid, -18) - L) / 20), 0.1, 1.0))
    return gains


def write_manifest():
    gains = auto_gains()
    lines = ['// 검은 성전 — sound effect manifest (generated by tools/sfx/make_sfx.py; do not edit by hand).',
             '// vars = number of variations: <id>.mp3, <id>_2.mp3, <id>_3.mp3 ... pick one at random.',
             '// gain = playback gain that brings each effect to its group loudness (files peak at about -3 dBFS).',
             '// Loopable (whole file loops seamlessly): ' + ', '.join(k for k, v in SFX.items() if v[3]) + '.',
             'BC.SFX_FILES = {']
    items = list(SFX.items())
    for i, (sid, (fn, nv, gain, loop)) in enumerate(items):
        comma = ',' if i < len(items) - 1 else ''
        lines.append(f"  {sid}: {{ file: 'assets/sfx/{sid}.mp3', vars: {nv}, gain: {gains[sid]:.2f} }}{comma}")
    lines.append('};')
    with open(JS, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


def build(only=None):
    os.makedirs(OUT, exist_ok=True)
    for sid, (fn, nv, gain, loop) in SFX.items():
        if only and sid not in only:
            continue
        t0 = time.time()
        for v in range(nv):
            x = render(sid, v)
            O.write_mp3(x, os.path.join(OUT, fname(sid, v)), kbps=96, mono=True)
        print(f'{sid}: {nv} var, {len(x) / SR:.2f}s, {time.time() - t0:.1f}s', flush=True)
    write_manifest()


if __name__ == '__main__':
    if sys.argv[1:] == ['--manifest']:
        write_manifest()
    else:
        build(sys.argv[1:] or None)
