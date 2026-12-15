# 윤슬 — a small offline synthesizer: additive instruments, circular (seamlessly looping) tracks,
# FFT convolution reverb, and mp3 export with loop points. numpy/scipy only.
import math, os, subprocess, tempfile, wave
import numpy as np
from scipy import signal

SR = 44100
RNG = np.random.default_rng(7)
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(name):
    """'C#4' -> 61"""
    if isinstance(name, (int, float)):
        return name
    n = NOTE[name[0]]
    i = 1
    while i < len(name) and name[i] in '#b':
        n += 1 if name[i] == '#' else -1
        i += 1
    return n + 12 * (int(name[i:]) + 1)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_adsr(n, a, d, s, r, hold):
    """n samples total; hold = samples before release begins"""
    e = np.zeros(n)
    a, d, r = max(1, int(a * SR)), max(1, int(d * SR)), max(1, int(r * SR))
    hold = max(1, min(hold, n))
    t = np.arange(n)
    e = np.where(t < a, t / a, np.where(t < a + d, 1 - (1 - s) * (t - a) / d, s))
    rel = t >= hold
    lvl = e[min(hold, n - 1)]
    e[rel] = lvl * np.exp(-(t[rel] - hold) / (r / 4.0))
    return e


def partials(f, n, spec, t=None, phase_rand=True):
    """sum of decaying sinusoids. spec = [(ratio, amp, decay_s), ...]"""
    if t is None:
        t = np.arange(n) / SR
    out = np.zeros(n)
    for ratio, amp, dec in spec:
        fr = f * ratio
        if fr > SR * 0.45:
            continue
        ph = RNG.uniform(0, 2 * np.pi) if phase_rand else 0
        out += amp * np.sin(2 * np.pi * fr * t + ph) * np.exp(-t / dec)
    return out


# ------------------------------------------------------------------ instruments (mono, return array)
def musicbox(f, dur, vel=1.0):
    n = int(SR * (dur + 2.2))
    t = np.arange(n) / SR
    x = partials(f, n, [(1, 1.0, 1.5), (2.0, 0.12, 0.8), (3.01, 0.05, 0.4), (5.43, 0.16, 0.18), (8.9, 0.06, 0.07)], t)
    click = signal.lfilter(*signal.butter(1, 6000 / (SR / 2)), RNG.normal(0, 1, n)) * np.exp(-t / 0.0015) * 0.05
    x += click
    x *= np.minimum(1, t / 0.0015)
    return x * vel * 0.5


def celesta(f, dur, vel=1.0):
    n = int(SR * (dur + 1.6))
    t = np.arange(n) / SR
    x = partials(f, n, [(1, 1.0, 1.0), (2.0, 0.3, 0.5), (3.0, 0.1, 0.25), (4.0, 0.08, 0.12)], t)
    x *= np.minimum(1, t / 0.002)
    return x * vel * 0.45


def glock(f, dur, vel=1.0):
    n = int(SR * (dur + 2.0))
    t = np.arange(n) / SR
    x = partials(f, n, [(1, 1.0, 1.4), (2.76, 0.35, 0.6), (5.40, 0.18, 0.25), (8.93, 0.08, 0.1)], t)
    x *= np.minimum(1, t / 0.001)
    return x * vel * 0.4


def harp(f, dur, vel=1.0, bright=1.0):
    n = int(SR * (dur + 2.4))
    t = np.arange(n) / SR
    spec = []
    for k in range(1, 13):
        a = abs(math.sin(math.pi * k * 0.17)) / k ** (1.25 - 0.25 * bright)
        spec.append((k * (1 + 0.0002 * k * k), a, 2.6 / (1 + 0.45 * k) * (220 / max(f, 110)) ** 0.3))
    x = partials(f, n, spec, t)
    x *= np.minimum(1, t / 0.003)
    # damp after the written duration (fingers stop the string)
    stop = int(SR * (dur + 0.4))
    if stop < n:
        x[stop:] *= np.exp(-np.arange(n - stop) / (SR * 0.25))
    return x * vel * 0.32


def piano(f, dur, vel=1.0):
    """soft felt piano"""
    n = int(SR * (dur + 1.8))
    t = np.arange(n) / SR
    B = 0.00035
    out = np.zeros(n)
    for k in range(1, 16):
        fk = f * k * math.sqrt(1 + B * k * k)
        if fk > SR * 0.45:
            break
        a = (1 / k ** 1.7) * (0.6 + 0.4 * vel) ** (k * 0.35)
        d1 = 0.35 * 3 / (k + 2) * (440 / f) ** 0.25
        d2 = 4.5 / (1 + 0.3 * k) * (440 / f) ** 0.35
        ph = RNG.uniform(0, 6.283)
        env = 0.55 * np.exp(-t / d1) + 0.45 * np.exp(-t / d2)
        det = 1 + RNG.uniform(-0.0004, 0.0004)
        out += a * env * np.sin(2 * np.pi * fk * det * t + ph)
    out *= np.minimum(1, t / 0.004)
    thump = signal.lfilter(*signal.butter(2, 300 / (SR / 2)), RNG.normal(0, 1, n)) * np.exp(-t / 0.012) * 0.25
    out += thump
    rel = int(SR * dur)
    if rel < n:
        out[rel:] *= np.exp(-np.arange(n - rel) / (SR * 0.22))
    return out * vel * 0.5


def pluck(f, dur, vel=1.0, decay=0.35, bright=0.6):
    """pizzicato / harpsichord-ish pluck"""
    n = int(SR * (dur + decay * 3 + 0.05))
    t = np.arange(n) / SR
    spec = [(k, (1 / k ** (2.2 - bright)), decay / (1 + 0.25 * k)) for k in range(1, 14)]
    x = partials(f, n, spec, t)
    x *= np.minimum(1, t / 0.002)
    return x * vel * 0.45


def marimba(f, dur, vel=1.0):
    n = int(SR * (dur + 1.0))
    t = np.arange(n) / SR
    x = partials(f, n, [(1, 1.0, 0.55 * (330 / f) ** 0.4), (3.93, 0.25, 0.12), (10.6, 0.06, 0.03)], t)
    x *= np.minimum(1, t / 0.002)
    return x * vel * 0.55


def bell(f, dur, vel=1.0):
    """big low bell (fog bell / clock chime)"""
    n = int(SR * (dur + 5.0))
    t = np.arange(n) / SR
    x = partials(f, n, [(0.5, 0.5, 4.5), (1, 1.0, 3.2), (1.19, 0.45, 2.2), (1.5, 0.35, 1.8), (2.0, 0.4, 1.4), (2.51, 0.2, 0.9), (3.01, 0.15, 0.6), (4.07, 0.1, 0.3)], t)
    x *= np.minimum(1, t / 0.002)
    return x * vel * 0.4


def tubular(f, dur, vel=1.0):
    n = int(SR * (dur + 3.0))
    t = np.arange(n) / SR
    x = partials(f, n, [(1, 1.0, 2.5), (2.76, 0.5, 1.2), (5.40, 0.25, 0.6), (8.93, 0.1, 0.3), (0.5, 0.2, 1.5)], t)
    x *= np.minimum(1, t / 0.002)
    return x * vel * 0.35


def flute(f, dur, vel=1.0, breath=0.06, vib=0.004):
    n = int(SR * (dur + 0.25))
    t = np.arange(n) / SR
    vibr = 1 + vib * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.4, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vibr) / SR
    x = np.sin(ph) + 0.32 * np.sin(2 * ph + 0.3) + 0.12 * np.sin(3 * ph + 0.9) + 0.04 * np.sin(4 * ph)
    b, a = signal.butter(2, [max(20, f * 0.8) / (SR / 2), min(0.99, f * 3.5 / (SR / 2))], btype='band')
    x += signal.lfilter(b, a, RNG.normal(0, 1, n)) * breath * 3
    env = env_adsr(n, 0.07, 0.1, 0.85, 0.12, int(SR * dur))
    return x * env * vel * 0.32


def clarinet(f, dur, vel=1.0):
    n = int(SR * (dur + 0.25))
    t = np.arange(n) / SR
    vibr = 1 + 0.003 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - 0.3) / 0.4, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vibr) / SR
    x = np.sin(ph) + 0.4 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph) + 0.08 * np.sin(7 * ph) + 0.05 * np.sin(2 * ph)
    env = env_adsr(n, 0.06, 0.1, 0.8, 0.1, int(SR * dur))
    return x * env * vel * 0.25


def saw_stack(f, n, voices=3, detune=0.006, maxh=None, t=None):
    if t is None:
        t = np.arange(n) / SR
    out = np.zeros(n)
    kmax = int(min(maxh or 60, (SR * 0.45) / (f * (1 + detune))))
    for v in range(voices):
        d = 1 + detune * (v - (voices - 1) / 2) / max(1, (voices - 1) / 2)
        ph = RNG.uniform(0, 6.283)
        for k in range(1, kmax + 1):
            out += np.sin(2 * np.pi * f * d * k * t + ph * k) / k
    return out / voices


def pad(f, dur, vel=1.0, attack=0.6, release=1.6, bright=10):
    n = int(SR * (dur + release * 1.5))
    t = np.arange(n) / SR
    x = saw_stack(f, n, 3, 0.007, maxh=bright, t=t)
    env = env_adsr(n, attack, 0.5, 0.85, release, int(SR * dur))
    return x * env * vel * 0.14


def strings(f, dur, vel=1.0, attack=0.18, release=0.5):
    n = int(SR * (dur + release * 1.5))
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t + RNG.uniform(0, 6))
    ph = np.cumsum(vib) / SR
    out = np.zeros(n)
    kmax = int(min(24, (SR * 0.45) / f))
    for v in range(3):
        d = 1 + 0.005 * (v - 1)
        p0 = RNG.uniform(0, 6.28)
        for k in range(1, kmax + 1):
            out += np.sin(2 * np.pi * f * d * k * ph + p0 * k) / k ** 1.15
    env = env_adsr(n, attack, 0.3, 0.9, release, int(SR * dur))
    return out / 3 * env * vel * 0.16


def choir(f, dur, vel=1.0):
    n = int(SR * (dur + 1.5))
    t = np.arange(n) / SR
    vib = 1 + 0.005 * np.sin(2 * np.pi * 5.0 * t)
    ph = np.cumsum(vib) / SR
    src = np.zeros(n)
    kmax = int(min(40, (SR * 0.45) / f))
    for k in range(1, kmax + 1):
        src += np.sin(2 * np.pi * f * k * ph) / k
    out = np.zeros(n)
    for fc, bw, g in ((730, 90, 1.0), (1090, 110, 0.5), (2440, 160, 0.25)):
        b, a = signal.iirpeak(fc / (SR / 2), fc / bw)
        out += signal.lfilter(b, a, src) * g
    env = env_adsr(n, 0.4, 0.3, 0.9, 1.0, int(SR * dur))
    return out * env * vel * 0.12


def bass(f, dur, vel=1.0):
    n = int(SR * (dur + 0.4))
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    env = env_adsr(n, 0.012, 0.3, 0.7, 0.15, int(SR * dur))
    return x * env * vel * 0.38


def pbass(f, dur, vel=1.0):
    """plucked upright bass"""
    n = int(SR * (dur + 0.6))
    t = np.arange(n) / SR
    x = partials(f, n, [(1, 1.0, 0.9), (2, 0.4, 0.5), (3, 0.15, 0.3), (4, 0.06, 0.2)], t)
    x *= np.minimum(1, t / 0.004)
    rel = int(SR * dur)
    if rel < n:
        x[rel:] *= np.exp(-np.arange(n - rel) / (SR * 0.1))
    return x * vel * 0.5


# ------------------------------------------------------------------ percussion
def noise(n):
    return RNG.normal(0, 1, n)


def tick(f=3200, dur=0.03, vel=1.0):
    n = int(SR * 0.08)
    t = np.arange(n) / SR
    b, a = signal.butter(2, [f * 0.7 / (SR / 2), min(0.99, f * 1.4 / (SR / 2))], btype='band')
    x = signal.lfilter(b, a, noise(n)) * np.exp(-t / (dur / 4))
    x += np.sin(2 * np.pi * f * 0.5 * t) * np.exp(-t / 0.006) * 0.6
    return x * vel * 0.5


def kick(vel=1.0):
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    f = 48 + 90 * np.exp(-t / 0.03)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18)
    return x * vel * 0.9


def timpani(f=73, vel=1.0):
    n = int(SR * 2.0)
    t = np.arange(n) / SR
    ff = f * (1 + 0.04 * np.exp(-t / 0.05))
    x = np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t / 0.7) + 0.3 * np.sin(2 * np.pi * np.cumsum(ff * 1.5) / SR) * np.exp(-t / 0.3)
    b, a = signal.butter(2, 900 / (SR / 2))
    x += signal.lfilter(b, a, noise(n)) * np.exp(-t / 0.04) * 0.5
    return x * vel * 0.6


def tom(f=110, vel=1.0):
    n = int(SR * 0.6)
    t = np.arange(n) / SR
    ff = f * (1 + 0.3 * np.exp(-t / 0.03))
    x = np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t / 0.2)
    x += signal.lfilter(*signal.butter(2, 2000 / (SR / 2)), noise(n)) * np.exp(-t / 0.02) * 0.3
    return x * vel * 0.6


def shaker(vel=1.0):
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    b, a = signal.butter(2, 5000 / (SR / 2), btype='high')
    x = signal.lfilter(b, a, noise(n)) * np.minimum(1, t / 0.01) * np.exp(-t / 0.025)
    return x * vel * 0.22


def snare(vel=1.0):
    n = int(SR * 0.4)
    t = np.arange(n) / SR
    b, a = signal.butter(2, [1500 / (SR / 2), 9000 / (SR / 2)], btype='band')
    x = signal.lfilter(b, a, noise(n)) * np.exp(-t / 0.08) + np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) * 0.5
    return x * vel * 0.4


def swell(dur, vel=1.0):
    """reverse-cymbal-ish noise swell"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    b, a = signal.butter(2, 3000 / (SR / 2), btype='high')
    x = signal.lfilter(b, a, noise(n)) * (t / dur) ** 2.5
    return x * vel * 0.25


def wind(dur, vel=1.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = noise(n)
    out = np.zeros(n)
    # slowly sweeping band-pass, done in blocks
    blk = 2048
    zi = None
    fc = 620 + 300 * np.sin(2 * np.pi * 0.11 * t) + 150 * np.sin(2 * np.pi * 0.27 * t + 1)
    for i in range(0, n, blk):
        f0 = max(120.0, fc[i])
        b, a = signal.butter(2, [max(50, f0 * 0.6) / (SR / 2), f0 * 1.6 / (SR / 2)], btype='band')
        seg = x[i:i + blk]
        if zi is None or len(zi) != max(len(a), len(b)) - 1:
            zi = signal.lfilter_zi(b, a) * 0
        y, zi = signal.lfilter(b, a, seg, zi=zi)
        out[i:i + blk] = y
    amp = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t) ** 2
    return out * amp * vel * 0.5


INSTR = dict(musicbox=musicbox, celesta=celesta, glock=glock, harp=harp, piano=piano, pluck=pluck, marimba=marimba,
             bell=bell, tubular=tubular, flute=flute, clarinet=clarinet, pad=pad, strings=strings, choir=choir,
             bass=bass, pbass=pbass)


# ------------------------------------------------------------------ reverb
def make_ir(rt60=2.4, predelay=0.02, damp=6500, seed=3, length=None):
    rng = np.random.default_rng(seed)
    length = length or min(rt60 * 1.4, 4.0)
    n = int(SR * length)
    t = np.arange(n) / SR
    ir = np.zeros((2, n))
    for ch in range(2):
        x = rng.normal(0, 1, n) * np.exp(-6.9 * t / rt60)
        # darken over time: crossfade a heavily filtered copy in
        b, a = signal.butter(1, damp / (SR / 2))
        lp = signal.lfilter(b, a, x)
        b2, a2 = signal.butter(1, 1800 / (SR / 2))
        lp2 = signal.lfilter(b2, a2, x)
        k = np.clip(t / (rt60 * 0.6), 0, 1)
        ir[ch] = lp * (1 - k) + lp2 * k * 1.4
        # early reflections
        for i in range(8):
            d = int(SR * (predelay + rng.uniform(0.005, 0.06)))
            if d < n:
                ir[ch, d] += rng.uniform(0.2, 0.5) * (1 if rng.random() > 0.5 else -1)
    pd = int(SR * predelay)
    ir = np.concatenate([np.zeros((2, pd)), ir[:, :n - pd]], axis=1)
    ir /= np.sqrt(np.sum(ir ** 2) / 2) + 1e-9
    return ir


IR_CACHE = {}


def circ_reverb(x, rt60=2.4, damp=6500):
    """circular convolution so that the loop wraps seamlessly. x: (2, L)"""
    key = (rt60, damp)
    if key not in IR_CACHE:
        IR_CACHE[key] = make_ir(rt60, damp=damp)
    ir = IR_CACHE[key]
    L = x.shape[1]
    out = np.zeros_like(x)
    for ch in range(2):
        h = np.zeros(L)
        seg = ir[ch]
        # wrap IR into length L
        for i in range(0, len(seg), L):
            part = seg[i:i + L]
            h[:len(part)] += part
        out[ch] = np.fft.irfft(np.fft.rfft(x[ch]) * np.fft.rfft(h), n=L)
    return out


# ------------------------------------------------------------------ circular track
class Track:
    def __init__(self, bpm, beats, sr=SR, rt60=2.6, damp=6500):
        """beats: total length in beats (loop length)"""
        self.bpm = bpm
        self.spb = 60.0 / bpm
        self.L = int(round(beats * self.spb * SR))
        self.dry = np.zeros((2, self.L))
        self.wet = np.zeros((2, self.L))
        self.rt60 = rt60
        self.damp = damp

    def at(self, beat):
        return int(round(beat * self.spb * SR))

    def place(self, mono, beat, pan=0.0, rev=0.3, gain=1.0, human=0.006):
        start = self.at(beat) + int(RNG.uniform(-human, human) * SR)
        th = (pan + 1) * np.pi / 4
        g = np.array([math.cos(th), math.sin(th)]) * gain * math.sqrt(2)
        self._add(mono, start, g, rev)

    def _add(self, mono, start, g, rev):
        n = len(mono)
        L = self.L
        start %= L
        pos = 0
        while pos < n:
            s = (start + pos) % L
            take = min(n - pos, L - s)
            seg = mono[pos:pos + take]
            for ch in range(2):
                self.dry[ch, s:s + take] += seg * g[ch] * (1 - rev * 0.35)
                self.wet[ch, s:s + take] += seg * g[ch] * rev
            pos += take

    def note(self, inst, name, beat, dur_beats, vel=1.0, pan=0.0, rev=0.3, gain=1.0, **kw):
        f = hz(midi(name))
        x = INSTR[inst](f, dur_beats * self.spb, vel, **kw)
        self.place(x, beat, pan, rev, gain)

    def mix(self, rev_gain=1.0):
        wet = circ_reverb(self.wet, self.rt60, self.damp) * rev_gain if np.any(self.wet) else 0
        return self.dry + wet


def master(x, target_peak=0.89, drive=1.1):
    x = np.tanh(x * drive) / np.tanh(drive)
    p = np.max(np.abs(x)) + 1e-9
    return x * (target_peak / p)


def export_loop(x, path, pre=0.25, post=0.6, kbps=96, mono=False):
    """write mp3 with a little periodic padding on both sides; returns (loopStart, loopEnd) seconds"""
    L = x.shape[1]
    a, b = int(pre * SR), int(post * SR)
    y = np.concatenate([x[:, L - a:], x, x[:, :b]], axis=1)
    write_mp3(y, path, kbps, mono)
    return round(pre, 6), round(pre + L / SR, 6)


def write_mp3(y, path, kbps=96, mono=False):
    if y.ndim == 1:
        y = np.stack([y, y])
    if mono:
        y = y.mean(axis=0, keepdims=True)
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
        tmp = f.name
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(pcm.shape[0]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.T.tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-codec:a', 'libmp3lame', '-b:a', f'{kbps}k', path], check=True)
    os.unlink(tmp)


# ------------------------------------------------------------------ notation helpers
def parse_line(s, start=0.0):
    """'A4:2 F#4 | E4:2 D4 | r:3' -> [(beat, name, dur)]; default dur 1 beat; 'r' = rest; '~' ties to previous"""
    out = []
    b = start
    for tok in s.replace('|', ' ').split():
        if ':' in tok:
            name, d = tok.split(':')
            d = eval(d)
        else:
            name, d = tok, 1
        if name == '~' and out:
            bb, nn, dd = out[-1]
            out[-1] = (bb, nn, dd + d)
        elif name not in ('r', '.'):
            out.append((b, name, d))
        b += d
    return out, b


CHORDS = {
    '': [0, 4, 7], 'm': [0, 3, 7], '7': [0, 4, 7, 10], 'maj7': [0, 4, 7, 11], 'm7': [0, 3, 7, 10], 'sus4': [0, 5, 7], 'sus2': [0, 2, 7],
    'add9': [0, 4, 7, 14], 'dim': [0, 3, 6], 'aug': [0, 4, 8], '6': [0, 4, 7, 9], 'm6': [0, 3, 7, 9], 'madd9': [0, 3, 7, 14],
}


def chord(sym, octave=3):
    """'F#m/C#' -> (root midi, [midi notes], bass midi)"""
    bass_note = None
    if '/' in sym:
        sym, bass_note = sym.split('/')
    root = sym[0]
    i = 1
    if i < len(sym) and sym[i] in '#b':
        i += 1
    rname = sym[:i]
    qual = sym[i:]
    r = midi(rname + str(octave))
    notes = [r + iv for iv in CHORDS[qual]]
    b = midi(bass_note + str(octave - 1)) if bass_note else r - 12
    while b > r - 12 + 4:
        b -= 12
    return r, notes, b
