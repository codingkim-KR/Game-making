# 검은 성전 — dark orchestral extension of synth.py (numpy/scipy only, everything synthesized).
# Band-limited wavetable oscillators, bowed string sections + solo cello, formant choir (male/female),
# brass with brightness envelopes, pipe organ with chiff, church/tubular bells, Karplus-Strong lute/harp,
# hurdy-gurdy, membranes (war/frame drums, timpani), anvils, cathedral/hall/room IRs, a circular
# multi-send mixer (seamless loops incl. reverb tails), BS.1770 loudness + lookahead limiter.
import math, os, subprocess, re
import numpy as np
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d
import synth
from synth import SR, midi, hz, parse_line, chord, CHORDS, write_mp3

R = np.random.default_rng(11)


def seed(s):
    global R
    R = np.random.default_rng(s)
    synth.RNG.bit_generator.state = np.random.default_rng(s + 1).bit_generator.state


def M(n):
    """note name / midi -> midi number"""
    return midi(n) if isinstance(n, str) else n


# ------------------------------------------------------------------ filters / utils
def _sos(kind, f, order=2):
    if kind == 'band':
        lo, hi = f
        return signal.butter(order, [max(10, lo) / (SR / 2), min(0.98, hi / (SR / 2))], btype='band', output='sos')
    return signal.butter(order, min(0.98, f / (SR / 2)), btype=kind, output='sos')


def lp(x, fc, order=2):
    return signal.sosfilt(_sos('low', fc, order), x, axis=-1)


def hp(x, fc, order=2):
    return signal.sosfilt(_sos('high', fc, order), x, axis=-1)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(_sos('band', (lo, hi), order), x, axis=-1)


def peq(x, fc, gain_db, q=1.0):
    """RBJ peaking EQ"""
    A = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * fc / SR
    al = np.sin(w0) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w0), 1 - al * A])
    a = np.array([1 + al / A, -2 * np.cos(w0), 1 - al / A])
    return signal.lfilter(b / a[0], a / a[0], x, axis=-1)


def reson(x, fc, bw):
    """constant-peak band-pass resonator (RBJ bpf 0 dB)"""
    w0 = 2 * np.pi * min(fc, SR * 0.45) / SR
    q = max(0.3, fc / bw)
    al = np.sin(w0) / (2 * q)
    b = np.array([al, 0, -al])
    a = np.array([1 + al, -2 * np.cos(w0), 1 - al])
    return signal.lfilter(b / a[0], a / a[0], x, axis=-1)


def tv_filter(x, fc, q=0.9, kind='bp', block=64):
    """time-varying RBJ biquad (fc array per sample), state carried between blocks"""
    y = np.empty_like(x)
    zi = np.zeros(2)
    fc = np.broadcast_to(fc, x.shape)
    for i in range(0, len(x), block):
        f0 = float(np.clip(fc[i], 20, SR * 0.45))
        w0 = 2 * np.pi * f0 / SR
        al = np.sin(w0) / (2 * q)
        c = np.cos(w0)
        if kind == 'bp':
            b = np.array([al, 0, -al])
        elif kind == 'lp':
            b = np.array([(1 - c) / 2, 1 - c, (1 - c) / 2])
        else:
            b = np.array([(1 + c) / 2, -(1 + c), (1 + c) / 2])
        a = np.array([1 + al, -2 * c, 1 - al])
        y[i:i + block], zi = signal.lfilter(b / a[0], a / a[0], x[i:i + block], zi=zi)
    return y


def noise(n):
    return R.standard_normal(n)


def tailfade(x, frac=0.3, min_s=0.01):
    """raised-cosine fade over the last part of a fixed-length generator (no truncation clicks)"""
    n = x.shape[-1]
    k = max(int(n * frac), min(n, int(SR * min_s)))
    x = np.array(x, dtype=float)
    x[..., n - k:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k))
    return x


def circ_band(n, lo, hi, tilt=0.0):
    """periodic (loop-safe) band-limited noise of exactly n samples, std 1"""
    X = np.fft.rfft(R.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    m = np.convolve(m, np.ones(31) / 31, mode='same')
    if tilt:
        m *= (np.maximum(f, 20) / 1000.0) ** (-tilt)
    x = np.fft.irfft(X * m, n)
    return x / (np.std(x) + 1e-12)


def circ_mod(n, comps, base=1.0):
    """periodic slow modulation: comps = [(cycles_per_buffer, depth)]"""
    t = np.arange(n) / n
    y = np.full(n, base)
    for c, a in comps:
        y += a * np.sin(2 * np.pi * c * t + R.uniform(0, 6.28))
    return y


def pink(n):
    w = np.fft.rfft(R.standard_normal(n))
    f = np.arange(len(w)) + 1.0
    x = np.fft.irfft(w / np.sqrt(f), n)
    return x / (np.std(x) + 1e-12)


def smooth_noise(n, rate):
    """band-limited random curve, std ~1, varying at about `rate` Hz"""
    k = max(4, int(n / SR * rate * 2) + 4)
    pts = R.standard_normal(k)
    xs = np.linspace(0, n, k)
    y = np.interp(np.arange(n), xs, pts)
    return lp(y, max(rate * 1.5, 0.5), 1) * 1.4


def fade(x, a=0.002, b=0.01):
    x = np.array(x, dtype=float)
    n = x.shape[-1]
    na, nb = max(1, int(a * SR)), max(1, int(b * SR))
    x[..., :na] *= np.linspace(0, 1, na) if na < n else 1
    x[..., -nb:] *= np.linspace(1, 0, nb) ** 2 if nb < n else 1
    return x


def mixat(dst, src, at):
    i = int(round(at * SR))
    if i < 0:
        src = src[..., -i:]
        i = 0
    n = min(src.shape[-1], dst.shape[-1] - i)
    if n > 0:
        dst[..., i:i + n] += src[..., :n]
    return dst


def env(n, a, d, s, r, hold, ashape=1.0):
    """smooth ADSR. times in s, hold in samples; exponential-ish release"""
    t = np.arange(n) / SR
    a = max(a, 0.0005)
    att = np.clip(t / a, 0, 1)
    att = att ** ashape if ashape != 1.0 else att
    att = np.sin(att * np.pi / 2) ** 2 if ashape == 's' else att
    dec = s + (1 - s) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))
    e = att * dec
    th = hold / SR
    if hold < n:
        lvl = e[max(0, hold - 1)]
        rel = t >= th
        e[rel] = lvl * np.exp(-(t[rel] - th) / max(r / 3.0, 1e-4))
    return e


def env_s(n, a, r, hold, curve=2.0):
    """sine-shaped attack (slow bow / breath), exponential release"""
    t = np.arange(n) / SR
    att = np.sin(np.clip(t / max(a, 1e-4), 0, 1) * np.pi / 2) ** curve
    e = att.copy()
    th = hold / SR
    if hold < n:
        lvl = e[max(0, hold - 1)]
        rel = t >= th
        e[rel] = lvl * np.exp(-(t[rel] - th) / max(r / 3.0, 1e-4))
    return e


# ------------------------------------------------------------------ band-limited wavetables
TS = 8192
_TAB = {}


def _amps(kind, K):
    k = np.arange(1, K + 1, dtype=float)
    if kind == 'saw':
        a = 1 / k
    elif kind == 'string':     # Helmholtz saw with bow-position comb (beta ~ 1/9)
        a = (0.35 + 0.65 * np.abs(np.sin(np.pi * k * 0.113))) / k
    elif kind == 'soft':
        a = 1 / k ** 1.6
    elif kind == 'glott':      # voice source
        a = 1 / k ** 1.35
    elif kind == 'reed':       # clarinet-ish / hurdy-gurdy chanter
        a = np.where(k % 2 == 1, 1 / k, 0.3 / k)
    elif kind == 'brass_dark':
        a = 1 / k ** 2.6
    elif kind == 'brass':      # bright brass: flat-ish then rolloff
        a = 1 / (1 + (k / 6.0) ** 2.2)
    elif kind == 'flute':
        a = np.where(k <= 6, np.array([1, 0.22, 0.08, 0.04, 0.015, 0.008, 0, 0, 0, 0] + [0] * max(0, K - 10))[:K], 0)
    elif kind == 'sine':
        a = np.where(k == 1, 1.0, 0.0)
    elif kind == 'glass':      # glassy: fundamental + a few odd partials
        a = np.where(k == 1, 1.0, np.where(k == 3, 0.12, np.where(k == 5, 0.03, 0.0)))
    elif kind.startswith('organ'):
        a = np.zeros(K)
        # base = 16' pitch. ranks: 16'(1) 8'(2) 4'(4) 2 2/3'(6) 2'(8) 1 3/5'(10) mixture(12,16)
        reg = {'organ_full': {1: 0.55, 2: 1.0, 4: 0.6, 6: 0.32, 8: 0.35, 12: 0.18, 16: 0.12},
               'organ_soft': {1: 0.35, 2: 1.0, 4: 0.25},
               'organ_flute': {2: 1.0, 4: 0.3},
               'organ_reed': {1: 0.4, 2: 1.0, 4: 0.5}}[kind]
        pipe = [1, 0.42, 0.22, 0.12, 0.07, 0.04, 0.025] if kind != 'organ_flute' else [1, 0.08, 0.03]
        if kind == 'organ_reed':
            pipe = [1 / h ** 0.75 for h in range(1, 25)]
        for r_, g in reg.items():
            for h, ph in enumerate(pipe, 1):
                idx = r_ * h
                if idx <= K:
                    a[idx - 1] += g * ph
    else:
        raise ValueError(kind)
    return a[:K]


def harm_table(kind, K):
    key = (kind, K)
    if key not in _TAB:
        a = _amps(kind, K)
        X = np.zeros(TS // 2 + 1, complex)
        X[1:K + 1] = -1j * a * TS / 2
        tab = np.fft.irfft(X, TS)
        _TAB[key] = np.append(tab, tab[0])
    return _TAB[key]


def osc(freq, kind='saw', kmax=400, phase0=None):
    """band-limited oscillator; freq = array of instantaneous Hz (or scalar with n via tuple)"""
    fmax = float(np.max(freq))
    K = int(min(kmax, TS // 2 - 2, (SR * 0.45) / max(fmax, 1.0)))
    K = max(K, 1)
    tab = harm_table(kind, K)
    ph = np.cumsum(freq) / SR + (R.random() if phase0 is None else phase0)
    idx = (ph % 1.0) * TS
    i0 = idx.astype(np.int64)
    fr = idx - i0
    return tab[i0] * (1 - fr) + tab[i0 + 1] * fr


def vibrato(n, rate, depth, delay=0.25, ramp=0.4, jitter=0.15):
    t = np.arange(n) / SR
    r = rate * (1 + jitter * 0.3 * smooth_noise(n, 0.7))
    ph = 2 * np.pi * np.cumsum(r) / SR + R.uniform(0, 6.28)
    dep = depth * np.clip((t - delay) / ramp, 0, 1) * (1 + jitter * smooth_noise(n, 0.5))
    return dep * np.sin(ph)


def pan2(x, pan=0.0):
    th = (np.clip(pan, -1, 1) + 1) * np.pi / 4
    return np.stack([x * math.cos(th), x * math.sin(th)]) * math.sqrt(2)


# ------------------------------------------------------------------ bowed strings
BODY = {
    'violin': [(290, 3, 1.5), (520, 2, 1.2), (1100, -2, 1.0), (2800, 3, 1.0)],
    'viola': [(240, 3, 1.5), (420, 2, 1.2), (1500, -2, 1.0), (2400, 2, 1.0)],
    'cello': [(110, 3, 1.5), (220, 4, 1.4), (600, 2, 1.2), (1400, -2, 1.0), (2300, 2, 1.0)],
    'bass': [(70, 3, 1.4), (120, 3, 1.3), (450, 1, 1.0)],
}


def body_eq(x, body):
    for fc, g, q in BODY[body]:
        x = peq(x, fc, g, q)
    return x


def bowed(f, dur, vel=0.8, voices=4, attack=0.35, release=0.6, vib=0.0035, vib_rate=5.4, detune=7.0,
          body='violin', bright=1.0, bow=0.03, width=0.7, kind='string', curve=2.0, swell=0.0):
    """string section note -> stereo (2, n)"""
    n = int(SR * (dur + release * 2.2 + 0.05))
    hold = int(SR * dur)
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    for v in range(voices):
        det = 2 ** (R.uniform(-detune, detune) / 1200)
        fr = f * det * (1 + vibrato(n, vib_rate * R.uniform(0.92, 1.08), vib * R.uniform(0.7, 1.3),
                                    delay=R.uniform(0.1, 0.35)) + 0.0012 * smooth_noise(n, 1.2))
        x = osc(fr, kind)
        x *= 1 + 0.07 * smooth_noise(n, 2.5)
        p = 0.0 if voices == 1 else (v / (voices - 1) * 2 - 1) * width
        out += pan2(x, p)
    out /= math.sqrt(voices)
    cut = min(SR * 0.45, (1800 + 5200 * vel * bright) * (1 if body != 'bass' else 0.45))
    out = lp(out, cut, 2)
    out = body_eq(out, body)
    e = env_s(n, attack, release, hold, curve)
    if swell:
        e *= 1 + swell * np.clip(t / max(dur, 0.1), 0, 1)
    if bow > 0:
        bn = bp(noise(n), 1800, 7000) * bow * (0.5 + vel)
        out += np.stack([bn, np.roll(bn, 37)]) * 0.5
    return out * e * vel * 0.22


def spicc(f, dur, vel=0.8, voices=3, body='violin', bright=1.0):
    """short detached bow stroke (ostinato)"""
    d = min(dur, 0.22)
    n = int(SR * (d + 0.25))
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    for v in range(voices):
        fr = f * 2 ** (R.uniform(-8, 8) / 1200) * np.ones(n)
        x = osc(fr, 'string')
        out += pan2(x, (v / max(1, voices - 1) * 2 - 1) * 0.6 if voices > 1 else 0)
    out /= math.sqrt(voices)
    out = lp(out, min(SR * 0.45, 2500 + 6000 * vel * bright))
    out = body_eq(out, body)
    e = (1 - np.exp(-t / 0.006)) * np.exp(-t / (0.05 + d * 0.5))
    e[int(SR * d):] *= np.exp(-np.arange(n - int(SR * d)) / (SR * 0.03))
    scr = bp(noise(n), 2000, 8000) * np.exp(-t / 0.015) * 0.25
    out += np.stack([scr, scr])
    return out * e * vel * 0.3


def pizz(f, dur, vel=0.8, body='violin'):
    x = ks(f, 0.6, vel, decay=0.25 + 120 / f * 0.1, bright=0.35, pick=0.25, stretch=0.5)
    return body_eq(x, body) * 0.9


def legato(notes, kind, glide=0.06, vib=0.006, vib_rate=5.3, attack=0.12, release=0.5, rebow=0.12,
           vib_delay=0.22, pitch_scoop=0.0, drift=0.0015, curve=1.5):
    """monophonic continuous line. notes: [(t0, dur, midi, vel)] seconds relative to phrase start.
    returns (signal, amp_env, n)"""
    t_end = max(t0 + d for t0, d, m, v in notes) + release * 2.5 + 0.1
    n = int(SR * t_end)
    t = np.arange(n) / SR
    mtrack = np.full(n, float(notes[0][2]))
    amp = np.zeros(n)
    vibenv = np.zeros(n)
    for i, (t0, d, m, v) in enumerate(notes):
        a = int(SR * t0)
        nn = n - a
        hold = int(SR * d)
        tt = np.arange(nn) / SR
        leg = i > 0 and (t0 - (notes[i - 1][0] + notes[i - 1][1])) < 0.03
        if leg:
            lv = amp[a - 1] if a > 0 else 0.0
            e = v + ((1 - rebow) * lv - v) * np.exp(-tt / 0.06)
            e = np.maximum(e, 0) * env_s(nn, 0.001, release, hold, 1.0)
        else:
            e = env_s(nn, attack, release, hold, curve) * v
        carry = amp[a:] * np.exp(-tt / 0.03)
        amp[a:] = np.maximum(e, carry)
        mtrack[a:] = m
        vibenv[a:] = np.clip((tt - vib_delay) / 0.45, 0, 1)
    # glide via one-pole smoothing of the pitch track
    k = math.exp(-1 / (SR * glide / 3))
    ms = signal.lfilter([1 - k], [1, -k], mtrack, zi=[mtrack[0] * k])[0]
    if pitch_scoop:
        for (t0, d, m, v) in notes:
            a = int(SR * t0)
            sc = np.exp(-np.arange(n - a) / (SR * 0.05)) * pitch_scoop
            ms[a:] -= sc
    f = 440.0 * 2 ** ((ms - 69) / 12)
    ph = 2 * np.pi * np.cumsum(vib_rate * (1 + 0.04 * smooth_noise(n, 0.5))) / SR
    f = f * (1 + vib * vibenv * np.sin(ph) * (1 + 0.25 * smooth_noise(n, 0.6)) + drift * smooth_noise(n, 1.0))
    x = osc(f, kind)
    return x, amp, f


def cello(notes, vel=0.8, body='cello', vib=0.0065, bow=0.05, bright=1.0, release=0.6, attack=0.14):
    """solo cello/viola legato phrase -> mono"""
    x, amp, f = legato(notes, 'string', glide=0.07, vib=vib, vib_rate=5.6, attack=attack, release=release, rebow=0.18)
    n = len(x)
    x = x * (1 + 0.05 * smooth_noise(n, 4))
    x = lp(x, 4200 * bright)
    x = body_eq(x, body)
    x += bp(noise(n), 1500, 6500) * bow * (0.4 + amp)
    return x * amp * 0.19


def horn_line(notes, kind='horn', vel_scale=1.0):
    """solo brass legato phrase -> mono. kind horn | trombone | trumpet | tuba"""
    gl = {'horn': 0.05, 'trombone': 0.09, 'trumpet': 0.04, 'tuba': 0.07}[kind]
    xd, amp, f = legato(notes, 'brass_dark', glide=gl, vib=0.0015 if kind != 'trumpet' else 0.003, vib_rate=5.0,
                        attack=0.07, release=0.35, rebow=0.1, pitch_scoop=0.25, curve=1.2)
    n = len(xd)
    xb = osc(f, 'brass')
    b = np.clip(amp, 0, 1) ** 1.6
    x = xd * (1 - b) + xb * b
    cut = {'horn': 2200, 'trombone': 4500, 'trumpet': 7000, 'tuba': 1400}[kind]
    x = lp(x, cut, 2)
    if kind == 'horn':
        x = peq(x, 450, 4, 1.0)
    elif kind == 'trombone':
        x = peq(x, 650, 3, 1.0)
    br = bp(noise(n), 900, 4000) * 0.03 * amp
    return (x + br) * amp * 0.12


def brass(f, dur, vel=0.8, kind='horn', voices=3, detune=4.0, attack=0.06, release=0.35, width=0.5, sfz=0.0):
    """brass section chord tone -> stereo"""
    n = int(SR * (dur + release * 2.2 + 0.05))
    hold = int(SR * dur)
    t = np.arange(n) / SR
    e = env(n, attack, 0.25, 0.85, release, hold, 1.0)
    if sfz:
        e *= 1 + sfz * np.exp(-t / 0.12)
    b = np.clip(e * vel, 0, 1.2) ** 1.5
    out = np.zeros((2, n))
    for v in range(voices):
        det = 2 ** (R.uniform(-detune, detune) / 1200)
        scoop = 1 - 0.012 * np.exp(-t / 0.04)
        fr = f * det * scoop * (1 + 0.0012 * smooth_noise(n, 1.0))
        ph0 = R.random()
        xd = osc(fr, 'brass_dark', phase0=ph0)
        xb = osc(fr, 'brass', phase0=ph0)
        x = xd * (1 - np.clip(b, 0, 1)) + xb * np.clip(b, 0, 1)
        p = 0 if voices == 1 else (v / (voices - 1) * 2 - 1) * width
        out += pan2(x, p)
    out /= math.sqrt(voices)
    cut = {'horn': 2600, 'trombone': 5000, 'trumpet': 8000, 'tuba': 1500}[kind] * (0.6 + 0.5 * vel)
    out = lp(out, cut)
    if kind == 'horn':
        out = peq(out, 420, 4, 1.0)
    elif kind == 'trombone':
        out = peq(out, 600, 3, 1.0)
    br = bp(noise(n), 800, 3500) * np.exp(-t / 0.05) * 0.08 * vel
    out += np.stack([br, br])
    return out * e * vel * 0.14


# ------------------------------------------------------------------ choir
FORM = {
    ('bass', 'a'): ([600, 1040, 2250, 2450, 2750], [60, 70, 110, 120, 130], [0, -7, -9, -9, -20]),
    ('bass', 'o'): ([400, 750, 2400, 2600, 2900], [40, 80, 100, 120, 120], [0, -11, -21, -20, -40]),
    ('bass', 'u'): ([350, 600, 2400, 2675, 2950], [40, 80, 100, 120, 120], [0, -20, -32, -28, -36]),
    ('bass', 'e'): ([400, 1620, 2400, 2800, 3100], [40, 80, 100, 120, 120], [0, -12, -9, -12, -18]),
    ('tenor', 'a'): ([650, 1080, 2650, 2900, 3250], [80, 90, 120, 130, 140], [0, -6, -7, -8, -22]),
    ('tenor', 'o'): ([400, 800, 2600, 2800, 3000], [40, 80, 100, 120, 120], [0, -10, -12, -12, -26]),
    ('tenor', 'u'): ([350, 600, 2700, 2900, 3300], [40, 60, 100, 120, 120], [0, -20, -17, -14, -26]),
    ('tenor', 'e'): ([400, 1700, 2600, 3200, 3580], [70, 80, 100, 120, 120], [0, -14, -12, -14, -20]),
    ('alto', 'a'): ([800, 1150, 2800, 3500, 4950], [80, 90, 120, 130, 140], [0, -4, -20, -36, -60]),
    ('alto', 'o'): ([450, 800, 2830, 3500, 4950], [70, 80, 100, 130, 135], [0, -9, -16, -28, -55]),
    ('alto', 'u'): ([325, 700, 2530, 3500, 4950], [50, 60, 170, 180, 200], [0, -12, -30, -40, -64]),
    ('alto', 'e'): ([400, 1600, 2700, 3300, 4950], [60, 80, 120, 150, 200], [0, -24, -30, -35, -60]),
    ('soprano', 'a'): ([800, 1150, 2900, 3900, 4950], [80, 90, 120, 130, 140], [0, -6, -32, -20, -50]),
    ('soprano', 'o'): ([450, 800, 2830, 3800, 4950], [70, 80, 100, 130, 135], [0, -11, -22, -22, -50]),
    ('soprano', 'u'): ([325, 700, 2700, 3800, 4950], [50, 60, 170, 180, 200], [0, -16, -35, -40, -60]),
    ('soprano', 'e'): ([350, 2000, 2800, 3600, 4950], [60, 100, 120, 150, 200], [0, -20, -15, -40, -56]),
}


def voice_part(f, sex):
    if sex == 'm':
        return 'bass' if f < 160 else 'tenor'
    return 'alto' if f < 440 else 'soprano'


def formant(x, part, vowel, bwmul=1.4, tilt=True):
    fs, bws, dbs = FORM[(part, vowel)]
    y = 0
    for fc, bw, db in zip(fs, bws, dbs):
        y = y + reson(x, fc, bw * bwmul) * 10 ** (db / 20)
    return y


def choir(f, dur, vel=0.7, sex='m', vowel='a', voices=6, attack=0.5, release=1.0, detune=9.0, vib=0.0055,
          width=0.8, breath=0.05, vowel2=None):
    """ensemble choir tone -> stereo. vowel2: morph target over the note"""
    n = int(SR * (dur + release * 2.2 + 0.05))
    hold = int(SR * dur)
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    for v in range(voices):
        det = 2 ** (R.uniform(-detune, detune) / 1200)
        fr = f * det * (1 + vibrato(n, R.uniform(4.6, 5.8), vib * R.uniform(0.6, 1.4), delay=R.uniform(0.1, 0.5),
                                    jitter=0.3) + 0.002 * smooth_noise(n, 1.5))
        x = osc(fr, 'glott') * (1 + 0.1 * smooth_noise(n, 3))
        x *= env_s(n, attack * R.uniform(0.8, 1.25), release, hold, 2.0)
        p = 0 if voices == 1 else (v / (voices - 1) * 2 - 1) * width
        out += pan2(x, p)
    out /= math.sqrt(voices)
    part = voice_part(f, sex)
    nz = noise(n) * breath * env_s(n, attack, release, hold, 1.0)
    out = out + np.stack([nz, np.roll(nz, 101)])
    y = formant(out, part, vowel)
    if vowel2:
        y2 = formant(out, part, vowel2)
        k = np.clip(t / max(dur, 0.2), 0, 1)
        y = y * (1 - k) + y2 * k
    y = hp(y, 70)
    return y * vel * (0.95 if sex == 'f' else 1.35)


# ------------------------------------------------------------------ organ
def organ(f, dur, vel=0.8, reg='organ_full', release=0.18, chiff=0.12, trem=0.0):
    n = int(SR * (dur + release * 2.5 + 0.05))
    hold = int(SR * dur)
    t = np.arange(n) / SR
    base = f / 2
    fr = np.full(n, base) * (1 + 0.0004 * smooth_noise(n, 0.5))
    x = osc(fr, reg, kmax=400)
    x2 = osc(fr * 2 ** (1.1 / 1200), reg, kmax=400)   # second, slightly sharp rank pair: slow beating
    att = 0.06 if f > 150 else 0.12
    e = env(n, att, 0.1, 0.95, release, hold, 1.0)
    y = (x + 0.55 * x2) * e
    if trem:
        y *= 1 + trem * np.sin(2 * np.pi * 5.8 * t)
    ch = bp(noise(n), min(f * 3, 9000), min(f * 8, 16000)) * np.exp(-t / 0.035) * chiff
    wind_ = lp(noise(n), 2500) * 0.004 * e
    y = y + ch + wind_
    return pan2(y, 0) * vel * 0.088


# ------------------------------------------------------------------ bells / metal
def church_bell(f, vel=0.8, length=7.0, bright=1.0):
    """f = strike (nominal) pitch"""
    n = int(SR * length)
    t = np.arange(n) / SR
    P = [(0.25, 0.35, 9.0), (0.5, 0.55, 6.5), (0.6, 0.6, 4.5), (0.75, 0.22, 3.0), (1.0, 1.0, 3.5), (1.26, 0.35, 2.0),
         (1.34, 0.2, 1.5), (1.5, 0.3, 1.2), (2.0, 0.2, 0.9), (2.51, 0.12 * bright, 0.6), (2.66, 0.1 * bright, 0.5),
         (3.02, 0.08 * bright, 0.4), (4.07, 0.05 * bright, 0.25)]
    x = np.zeros(n)
    for r, a, d in P:
        fr = f * r
        if fr > SR * 0.45:
            continue
        sp = R.uniform(0.3, 1.6)
        for s in (-0.5, 0.5):
            x += a * 0.5 * np.sin(2 * np.pi * (fr + s * sp) * t + R.uniform(0, 6.28)) * np.exp(-t / (d * (220 / max(f, 80)) ** 0.25))
    strike = bp(noise(n), 1500, 8000) * np.exp(-t / 0.008) * 0.4 * bright
    x = (x + strike) * (1 - np.exp(-t / 0.0015))
    return tailfade(x, 0.4) * vel * 0.35


def tubular(f, vel=0.8, length=5.0):
    n = int(SR * length)
    t = np.arange(n) / SR
    P = [(0.617, 0.05, 1.5), (1.21, 0.25, 2.6), (2.0, 1.0, 4.0), (2.988, 0.75, 3.0), (4.17, 0.5, 2.0), (5.56, 0.22, 1.1), (7.13, 0.1, 0.6)]
    x = np.zeros(n)
    for r, a, d in P:
        fr = f * r
        if fr > SR * 0.45:
            continue
        x += a * np.sin(2 * np.pi * fr * t + R.uniform(0, 6.28)) * np.exp(-t / d)
        x += a * 0.3 * np.sin(2 * np.pi * (fr + 0.7) * t) * np.exp(-t / d)
    x += bp(noise(n), 2000, 9000) * np.exp(-t / 0.004) * 0.3
    return tailfade(x * (1 - np.exp(-t / 0.001)), 0.4) * vel * 0.3


def glassbell(f, vel=0.8, length=3.0, dec=1.6):
    n = int(SR * length)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for r, a, d in [(1, 1.0, 1.0), (2.0, 0.25, 0.6), (3.01, 0.12, 0.4), (4.2, 0.1, 0.25), (5.43, 0.08, 0.15)]:
        fr = f * r
        if fr < SR * 0.45:
            x += a * np.sin(2 * np.pi * fr * t + R.uniform(0, 6.28)) * np.exp(-t / (d * dec))
    return tailfade(x * (1 - np.exp(-t / 0.0008)), 0.35) * vel * 0.35


def metal(f, vel=0.8, length=1.2, decay=0.5, ratios=(1, 2.32, 4.25, 6.63, 9.38, 1.47, 3.1), amps=None, strike=0.4, spread=0.004):
    n = int(SR * length)
    t = np.arange(n) / SR
    amps = amps or [1.0, 0.7, 0.45, 0.3, 0.18, 0.5, 0.35]
    x = np.zeros(n)
    for r, a in zip(ratios, amps):
        fr = f * r * (1 + R.uniform(-spread, spread))
        if fr > SR * 0.45:
            continue
        d = decay * (1.6 / (1 + 0.35 * r))
        x += a * np.sin(2 * np.pi * fr * t + R.uniform(0, 6.28)) * np.exp(-t / d)
        x += a * 0.4 * np.sin(2 * np.pi * fr * (1 + 0.0025) * t) * np.exp(-t / d)
    x += bp(noise(n), 1500, 12000) * np.exp(-t / 0.004) * strike
    return tailfade(x * (1 - np.exp(-t / 0.0005)), 0.35) * vel * 0.3


def anvil(f=1250, vel=0.8, length=1.6):
    x = metal(f, vel, length, decay=0.9, ratios=(1, 1.52, 2.43, 3.17, 4.8, 0.54), amps=[1.0, 0.6, 0.5, 0.3, 0.2, 0.25], strike=0.6, spread=0.002)
    n = len(x)
    t = np.arange(n) / SR
    x += lp(noise(n), 900) * np.exp(-t / 0.01) * 0.25 * vel
    return x


# ------------------------------------------------------------------ membranes
def membrane(f, vel=0.8, decay=0.6, length=None, slap=0.3, glide=0.12, modes=None, dark=1.0):
    length = length or decay * 5 + 0.1
    n = int(SR * length)
    t = np.arange(n) / SR
    modes = modes or [(1.0, 1.0, 1.0), (1.59, 0.45, 0.55), (2.14, 0.3, 0.4), (2.30, 0.22, 0.35), (2.65, 0.16, 0.3), (2.92, 0.12, 0.25)]
    x = np.zeros(n)
    gl = 1 + glide * vel * np.exp(-t / 0.045)
    for r, a, dm in modes:
        fr = f * r * gl
        x += a * np.sin(2 * np.pi * np.cumsum(fr) / SR + R.uniform(0, 1)) * np.exp(-t / (decay * dm))
    x += lp(noise(n), 1200 * dark) * np.exp(-t / 0.02) * slap
    x += bp(noise(n), 2000, 6000) * np.exp(-t / 0.006) * slap * 0.4 * vel
    return tailfade(x * (1 - np.exp(-t / 0.0008)), 0.2) * vel * 0.5


def war_drum(f=52, vel=0.9):
    return membrane(f, vel, decay=0.55, slap=0.35, glide=0.25, length=2.2)


def frame_drum(f=125, vel=0.8, rim=False):
    x = membrane(f, vel, decay=0.18, slap=0.6 if not rim else 1.0, glide=0.1, length=0.8, dark=2.5)
    if rim:
        n = len(x)
        t = np.arange(n) / SR
        x += bp(noise(n), 2500, 8000) * np.exp(-t / 0.012) * 0.35 * vel
    return x


def timp(f=73.4, vel=0.8):
    modes = [(1.0, 1.0, 1.0), (1.50, 0.5, 0.7), (1.98, 0.3, 0.5), (2.44, 0.2, 0.4), (2.94, 0.12, 0.3)]
    return membrane(f, vel, decay=1.1, slap=0.25, glide=0.03, length=3.5, modes=modes) * 0.9


def timp_roll(f, dur, v0=0.3, v1=0.9, rate=14.0):
    n = int(SR * (dur + 3.5))
    x = np.zeros(n)
    k = int(dur * rate)
    for i in range(k):
        v = v0 + (v1 - v0) * (i / max(1, k - 1)) ** 1.5
        mixat(x, timp(f, v * R.uniform(0.85, 1.1)) * 0.55, i / rate + R.uniform(-0.006, 0.006))
    return x


def boom(vel=1.0, f0=95, f1=32, length=2.5):
    n = int(SR * length)
    t = np.arange(n) / SR
    fr = f1 + (f0 - f1) * np.exp(-t / 0.12)
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.7)
    x += lp(noise(n), 200) * np.exp(-t / 0.25) * 0.5
    return tailfade(x * (1 - np.exp(-t / 0.002)), 0.3) * vel * 0.6


def cym_swell(dur, vel=0.6, lo=3000):
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = hp(noise(n), lo) * (t / dur) ** 3
    for r in (1.0, 1.41, 2.13):
        x += np.sin(2 * np.pi * 3100 * r * t + 3 * np.sin(2 * np.pi * 7 * t)) * 0.05 * (t / dur) ** 3
    return tailfade(x, 0.0, 0.012) * vel * 0.3


def shaker(vel=0.5):
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    return hp(noise(n), 5000) * np.minimum(1, t / 0.012) * np.exp(-t / 0.03) * vel * 0.3


def tamb(vel=0.5):
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    x = hp(noise(n), 6000) * np.exp(-t / 0.08) * 0.5
    for r in (5100, 7300, 9100):
        x += np.sin(2 * np.pi * r * t + R.uniform(0, 6)) * np.exp(-t / 0.05) * 0.12
    return x * vel * 0.4


# ------------------------------------------------------------------ plucked (Karplus-Strong, block-vectorized)
def ks(f, dur, vel=0.8, decay=1.5, bright=0.5, pick=0.2, stretch=0.5, damp=None):
    n = int(SR * (dur + decay * 1.5 + 0.05))
    S = stretch
    P = SR / f
    D = int(P - S)
    p = P - S - D
    c0, c1, c2 = (1 - S) * (1 - p), (1 - S) * p + S * (1 - p), S * p
    g = math.exp(-1.0 / (decay * f))
    exc = noise(D)
    # brightness: one-pole lowpass on the excitation
    a = 1 - bright
    exc = signal.lfilter([1 - a], [1, -a], exc)
    pk = max(1, int(pick * D))
    exc = exc - np.roll(exc, pk) * 0.9
    exc -= exc.mean()
    y = np.zeros(n + D + 2)
    off = D + 2
    y[off:off + D] += exc
    pos = off
    end = n + off
    while pos < end:
        m = min(D, end - pos)
        y[pos:pos + m] += g * (c0 * y[pos - D:pos - D + m] + c1 * y[pos - D - 1:pos - D - 1 + m] + c2 * y[pos - D - 2:pos - D - 2 + m])
        pos += m
    y = tailfade(y[off:], 0.3)
    if damp is not None:
        st = int(SR * damp)
        if st < n:
            y[st:] *= np.exp(-np.arange(n - st) / (SR * 0.08))
    return y / (np.max(np.abs(y[:D * 4])) + 1e-9) * vel * 0.4


def lute(f, dur, vel=0.8, bright=0.55):
    x = ks(f, dur, vel, decay=0.9 * (196 / f) ** 0.3, bright=bright, pick=0.13, stretch=0.45, damp=dur + 0.15)
    x2 = ks(f * 1.0018, dur, vel * 0.8, decay=0.9 * (196 / f) ** 0.3, bright=bright * 0.9, pick=0.15, stretch=0.45, damp=dur + 0.15)
    n = min(len(x), len(x2))
    y = x[:n] + x2[:n]
    y = peq(y, 120, 4, 1.2)
    y = peq(y, 400, 3, 1.5)
    y = peq(y, 1600, 3, 2.0)
    y = lp(y, 6500)
    return y * 0.95


def harp(f, dur, vel=0.8):
    x = ks(f, dur, vel, decay=2.6 * (220 / f) ** 0.45, bright=0.42, pick=0.3, stretch=0.35)
    return peq(lp(x, 7000), 200, 2, 1.0) * 1.25


# ------------------------------------------------------------------ hurdy-gurdy / flute / misc
def hurdy(f, dur, vel=0.7, buzz=0.0, kind='reed'):
    n = int(SR * (dur + 0.4))
    hold = int(SR * dur)
    t = np.arange(n) / SR
    wheel = 1 + 0.04 * smooth_noise(n, 3.5)
    fr = f * (1 + 0.0015 * smooth_noise(n, 0.8))
    x = osc(fr, kind) * wheel
    x = x + 0.5 * osc(fr * 1.003, 'saw') * wheel
    x = reson(x, 650, 300) * 1.2 + reson(x, 1500, 500) * 1.0 + reson(x, 3100, 900) * 0.5 + lp(x, 400) * 0.3
    if buzz:
        x *= 1 + buzz * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7.0 * t)))
    x += bp(noise(n), 2000, 7000) * 0.02 * wheel
    e = env(n, 0.12, 0.2, 1.0, 0.25, hold)
    return x * e * vel * 0.25


def flute_line(notes, breath=0.08, vib=0.005):
    x, amp, f = legato(notes, 'flute', glide=0.03, vib=vib, vib_rate=5.0, attack=0.06, release=0.2, rebow=0.25,
                       vib_delay=0.3, curve=1.2)
    n = len(x)
    nz = tv_filter(noise(n), f * 1.2, q=1.5, kind='bp') * breath * 3 + hp(noise(n), 3000) * breath * 0.3
    return (x + nz) * amp * 0.22


def glass_harm(f, dur, vel=0.6, attack=0.4, release=1.2):
    """glass harmonica / bowed glass"""
    n = int(SR * (dur + release * 2.5))
    hold = int(SR * dur)
    fr = f * (1 + 0.001 * smooth_noise(n, 0.7))
    x = osc(fr, 'glass') * (1 + 0.15 * smooth_noise(n, 2))
    x += 0.15 * np.sin(2 * np.pi * np.cumsum(fr * 2.756) / SR)
    e = env_s(n, attack, release, hold, 2.0)
    return x * e * vel * 0.25


def drone_bass(f, dur, vel=0.7, attack=1.0, release=1.5):
    return bowed(f, dur, vel, voices=3, attack=attack, release=release, vib=0.0015, detune=5, body='bass', bow=0.01, width=0.3)


def room_tone(dur, vel=0.5, lo=60, hi=500):
    n = int(SR * dur)
    x = bp(pink(n), lo, hi) * (0.7 + 0.3 * smooth_noise(n, 0.2))
    return x * vel * 0.3


def wind(dur, vel=0.5, center=600, spread=350):
    n = int(SR * dur)
    fc = center + spread * smooth_noise(n, 0.15)
    x = tv_filter(noise(n), np.maximum(120, fc), q=1.2, kind='bp', block=256)
    gust = 0.55 + 0.45 * np.clip(smooth_noise(n, 0.12), -1, 1.5)
    return x * gust * vel * 0.5


# ------------------------------------------------------------------ impulse responses
def make_space(rt60=2.0, pre=0.02, length=None, er=10, er_span=0.06, damp=1.0, seed=5, bands=None, width=1.0):
    """stereo IR with frequency-dependent decay. damp<1 = darker"""
    rng = np.random.default_rng(seed)
    length = length or min(rt60 * 1.25 + pre, 9.0)
    n = int(SR * length)
    t = np.arange(n) / SR
    bands = bands or [(20, 250, 1.25), (250, 1000, 1.0), (1000, 3500, 0.8), (3500, 8000, 0.55 * damp), (8000, 20000, 0.3 * damp)]
    ir = np.zeros((2, n))
    for ch in range(2):
        nz = rng.standard_normal(n)
        tot = np.zeros(n)
        for lo, hi, k in bands:
            sos = signal.butter(2, [lo / (SR / 2), min(0.98, hi / (SR / 2))], btype='band', output='sos')
            tot += signal.sosfilt(sos, nz) * np.exp(-6.9 * t / (rt60 * k))
        tot *= 1 - np.exp(-t / (0.02 + rt60 * 0.01))   # diffuse build-up
        for i in range(er):
            d = int(SR * (rng.uniform(0.004, er_span)))
            if d < n:
                tot[d] += rng.uniform(0.3, 0.9) * (1 if rng.random() > 0.5 else -1) * (1 - d / (SR * er_span * 1.5))
        ir[ch] = tot
    mid = ir.mean(0)
    side = (ir[0] - ir[1]) / 2
    ir = np.stack([mid + side * width, mid - side * width])
    pd = int(SR * pre)
    ir = np.concatenate([np.zeros((2, pd)), ir[:, :n - pd]], axis=1)
    ir /= math.sqrt(np.sum(ir ** 2) / 2) + 1e-9
    return ir


SPACES = {
    'cathedral': dict(rt60=5.2, pre=0.045, er=16, er_span=0.09, damp=0.8, seed=21),
    'chapel': dict(rt60=3.2, pre=0.03, er=12, er_span=0.06, damp=0.85, seed=22),
    'hall': dict(rt60=2.3, pre=0.025, er=12, er_span=0.05, damp=0.9, seed=23),
    'room': dict(rt60=0.9, pre=0.008, er=10, er_span=0.03, damp=1.0, seed=24),
    'stone': dict(rt60=1.6, pre=0.015, er=12, er_span=0.04, damp=0.85, seed=25),
    'glass': dict(rt60=4.0, pre=0.06, er=6, er_span=0.12, damp=1.3, seed=26),
}
_IR = {}


def space(name):
    if name not in _IR:
        _IR[name] = make_space(**SPACES[name])
    return _IR[name]


def circ_conv(x, ir):
    L = x.shape[1]
    out = np.zeros_like(x)
    for ch in range(2):
        h = np.zeros(L)
        seg = ir[ch]
        for i in range(0, len(seg), L):
            part = seg[i:i + L]
            h[:len(part)] += part
        out[ch] = np.fft.irfft(np.fft.rfft(x[ch]) * np.fft.rfft(h), n=L)
    return out


def circ_sos(x, sos):
    L = x.shape[-1]
    y = signal.sosfilt(sos, np.concatenate([x, x], axis=-1), axis=-1)
    return y[..., L:]


# ------------------------------------------------------------------ circular mixer
class Mix:
    """circular stereo mix of length `beats`; any number of reverb sends; everything wraps"""

    def __init__(self, bpm, beats, sends=('hall',), bar=4):
        self.bpm = bpm
        self.spb = 60.0 / bpm
        self.bar = bar
        self.L = int(round(beats * self.spb * SR))
        self.dry = np.zeros((2, self.L))
        self.send = {s: np.zeros((2, self.L)) for s in sends}
        self.main = sends[0]

    def at(self, beat):
        return int(round(beat * self.spb * SR))

    def sec(self, beats):
        return beats * self.spb

    def add(self, x, beat, pan=0.0, gain=1.0, rev=0.3, send=None, human=0.004, width=1.0, dry=1.0):
        if x.ndim == 1:
            x = pan2(x, pan)
        else:
            if width != 1.0:
                m = x.mean(0)
                s = (x[0] - x[1]) / 2 * width
                x = np.stack([m + s, m - s])
            if pan:
                th = (np.clip(pan, -1, 1) + 1) * np.pi / 4
                x = np.stack([x[0] * math.cos(th), x[1] * math.sin(th)]) * math.sqrt(2)
        start = (self.at(beat) + int(R.uniform(-human, human) * SR)) % self.L
        sb = self.send[send or self.main]
        n = x.shape[1]
        pos = 0
        while pos < n:
            s = (start + pos) % self.L
            take = min(n - pos, self.L - s)
            seg = x[:, pos:pos + take] * gain
            if dry:
                self.dry[:, s:s + take] += seg * dry
            if rev:
                sb[:, s:s + take] += seg * rev
            pos += take

    def render(self, rev_gain=1.0):
        out = self.dry.copy()
        for name, buf in self.send.items():
            if np.any(buf):
                out += circ_conv(buf, space(name)) * rev_gain
        return out


# ------------------------------------------------------------------ notation helpers
def notes(s, start=0.0, transpose=0, oct_=0):
    """parse_line -> [(beat, midi, dur_beats)]"""
    out, end = parse_line(s, start)
    return [(b, midi(nm) + transpose + 12 * oct_, d) for b, nm, d in out], end


def to_line(nl, spb, vel=0.8, legato_=1.0, accent=None):
    """[(beat, midi, dur)] -> [(t_sec, dur_sec, midi, vel)] relative to first note"""
    b0 = nl[0][0]
    out = []
    for i, (b, m, d) in enumerate(nl):
        v = vel * R.uniform(0.92, 1.05)
        if accent and i in accent:
            v *= accent[i]
        out.append(((b - b0) * spb, d * spb * legato_, m, v))
    return out, b0


def hv(v, amt=0.08):
    return v * (1 + R.uniform(-amt, amt))


def chord_notes(sym, octave=3):
    """'Dm' -> midi list (root position triad/7th) plus bass"""
    r, ns, b = chord(sym, octave)
    return ns, b


def voice_lead(prev, target_pcs, lo, hi):
    """choose for each previous voice the nearest pitch whose pitch class is in target_pcs"""
    out = []
    used = []
    for p in prev:
        best = None
        for c in range(lo, hi + 1):
            if c % 12 in target_pcs:
                if best is None or abs(c - p) < abs(best - p) or (abs(c - p) == abs(best - p) and c not in used):
                    best = c
        out.append(best)
        used.append(best)
    # make sure every chord tone appears at least once (if voices allow)
    missing = [pc for pc in target_pcs if pc not in [o % 12 for o in out]]
    if missing and len(out) >= len(target_pcs):
        cnt = {}
        for o in out:
            cnt[o % 12] = cnt.get(o % 12, 0) + 1
        for pc in missing:
            dup = [i for i, o in enumerate(out) if cnt[o % 12] > 1]
            if not dup:
                break
            i = dup[-1]
            cnt[out[i] % 12] -= 1
            cands = [c for c in range(lo, hi + 1) if c % 12 == pc]
            out[i] = min(cands, key=lambda c: abs(c - out[i]))
            cnt[pc] = 1
    return sorted(out)


def pcs(sym):
    ns, b = chord_notes(sym, 4)
    return sorted(set(n % 12 for n in ns))


# ------------------------------------------------------------------ loudness / mastering
def _kw(x):
    def shelf(fc=1500.0, G=4.0, Q=1 / math.sqrt(2)):
        A = 10 ** (G / 40)
        w0 = 2 * math.pi * fc / SR
        al = math.sin(w0) / (2 * Q)
        c = math.cos(w0)
        b = [A * ((A + 1) + (A - 1) * c + 2 * math.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - 2 * math.sqrt(A) * al)]
        a = [(A + 1) - (A - 1) * c + 2 * math.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - 2 * math.sqrt(A) * al]
        return np.array(b) / a[0], np.array(a) / a[0]

    def hpf(fc=38.0, Q=0.5):
        w0 = 2 * math.pi * fc / SR
        al = math.sin(w0) / (2 * Q)
        c = math.cos(w0)
        b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
        a = [1 + al, -2 * c, 1 - al]
        return np.array(b) / a[0], np.array(a) / a[0]

    b1, a1 = shelf()
    b2, a2 = hpf()
    return signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=-1), axis=-1)


def lufs(x):
    if x.ndim == 1:
        x = x[None]
    y = _kw(x)
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    ms = []
    for i in range(0, y.shape[1] - blk + 1, hop):
        ms.append(np.sum(np.mean(y[:, i:i + blk] ** 2, axis=1)))
    ms = np.array(ms) + 1e-12
    l = -0.691 + 10 * np.log10(ms)
    g = ms[l > -70]
    if len(g) == 0:
        return -70.0
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g2 = ms[(l > -70) & (l > rel)]
    return float(-0.691 + 10 * np.log10(g2.mean()))


def limit(x, ceiling=0.84, win=0.006, circular=True):
    W = max(8, int(win * SR))
    pk = np.max(np.abs(x), axis=0)
    g = np.minimum(1.0, ceiling / (pk + 1e-12))
    mode = 'wrap' if circular else 'nearest'
    h = minimum_filter1d(g, 2 * W + 1, mode=mode)
    gs = uniform_filter1d(h, W + 1, mode=mode)
    gs = uniform_filter1d(gs, W // 2 * 2 + 1, mode=mode)
    y = x * gs
    return np.clip(y, -ceiling, ceiling)


def glue(x, thresh_db=-20, ratio=2.0, win=0.08, smooth=0.3, circular=True):
    """slow RMS compressor (symmetric smoothing = lookahead)"""
    mode = 'wrap' if circular else 'nearest'
    ms = uniform_filter1d(np.mean(x ** 2, axis=0), int(win * SR), mode=mode)
    lvl = 10 * np.log10(ms + 1e-12)
    gr = np.minimum(0, -(lvl - thresh_db) * (1 - 1 / ratio))
    gr = uniform_filter1d(gr, int(smooth * SR), mode=mode)
    gr = uniform_filter1d(gr, int(smooth * SR), mode=mode)
    return x * 10 ** (gr / 20)


def master_loop(x, target=-16.0, ceiling_db=-1.6, hpf=28, comp=None):
    x = circ_sos(x, signal.butter(2, hpf / (SR / 2), btype='high', output='sos'))
    if comp:
        x = glue(x, *comp)
    ceil = 10 ** (ceiling_db / 20)
    for it in range(4):
        L = lufs(x)
        x = x * 10 ** ((target - L) / 20)
        x = limit(x, ceil)
    return x


def ffmpeg_lufs(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    txt = r.stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', txt)
    P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', txt)
    return float(I[-1]) if I else None, float(P[-1]) if P else None


def decode(path, ch=2):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True)
    y = np.frombuffer(r.stdout, dtype=np.float32)
    return y.reshape(-1, ch).T


def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True)
    return float(r.stdout.strip())


# ------------------------------------------------------------------ ensemble legato lines
def _jitter(notes, dt=0.012, dc=0.06):
    out = []
    for i, (t0, d, m, v) in enumerate(notes):
        j = R.uniform(-dt, dt) if i else R.uniform(0, dt)
        out.append((max(0.0, t0 + j), max(0.05, d - j), m + R.uniform(-dc, dc), v * R.uniform(0.94, 1.06)))
    return out


def section_line(notes, voices=4, body='violin', vib=0.004, bright=1.0, attack=0.16, release=0.5, width=0.6, bow=0.02):
    """string section playing a legato melody (independent players) -> stereo"""
    ys = []
    for v in range(voices):
        x, amp, f = legato(_jitter(notes), 'string', glide=0.08, vib=vib * R.uniform(0.7, 1.3), vib_rate=R.uniform(5.0, 6.0),
                           attack=attack, release=release, rebow=0.1, curve=2.0)
        p = 0 if voices == 1 else (v / (voices - 1) * 2 - 1) * width
        ys.append(pan2(x * amp * (1 + 0.06 * smooth_noise(len(x), 2.5)), p))
    n = max(y.shape[1] for y in ys)
    out = np.zeros((2, n))
    for y in ys:
        out[:, :y.shape[1]] += y
    out /= math.sqrt(voices)
    out = lp(out, min(SR * 0.45, 7000 * bright))
    out = body_eq(out, body)
    if bow:
        bn = bp(noise(n), 1800, 7000) * bow
        env_ = np.abs(out).mean(0)
        env_ = uniform_filter1d(env_, 2000)
        out += np.stack([bn, np.roll(bn, 41)]) * env_ * 2
    return out * 0.22


def choir_line(notes, sex='f', vowel='a', voices=6, vib=0.0055, attack=0.25, release=0.8, width=0.8, breath=0.04, vowel2=None):
    """choir section singing a legato melody -> stereo"""
    ys = []
    for v in range(voices):
        x, amp, f = legato(_jitter(notes, 0.02, 0.1), 'glott', glide=0.07, vib=vib * R.uniform(0.6, 1.4), vib_rate=R.uniform(4.6, 5.8),
                           attack=attack, release=release, rebow=0.15, curve=2.0)
        p = 0 if voices == 1 else (v / (voices - 1) * 2 - 1) * width
        ys.append(pan2(x * amp * (1 + 0.08 * smooth_noise(len(x), 3)), p))
    n = max(y.shape[1] for y in ys)
    out = np.zeros((2, n))
    for y in ys:
        out[:, :y.shape[1]] += y
    out /= math.sqrt(voices)
    env_ = uniform_filter1d(np.abs(out).mean(0), 4000)
    nz = noise(n) * breath * env_ * 3
    out += np.stack([nz, np.roll(nz, 77)])
    fmid = 440.0 * 2 ** ((np.median([m for _, _, m, _ in notes]) - 69) / 12)
    part = voice_part(fmid, sex)
    y = formant(out, part, vowel)
    if vowel2:
        y2 = formant(out, part, vowel2)
        k = np.linspace(0, 1, n)
        y = y * (1 - k) + y2 * k
    return hp(y, 70) * (0.85 if sex == 'f' else 1.2)


def bellows(dur, vel=0.6, tone=380):
    """one bellows stroke: breathy noise swell through a leathery resonance"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = lp(noise(n), 1400) * 0.6 + reson(noise(n), tone, tone * 0.8) * 0.8
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    e *= 1 - 0.3 * np.clip((t - dur * 0.55) / (dur * 0.1), 0, 1) * np.clip((dur * 0.75 - t) / (dur * 0.1), 0, 1)
    return x * e * vel * 0.35
