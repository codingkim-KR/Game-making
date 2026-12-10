# 윤슬 — sound effects, synthesized from scratch (mono). Writes assets/audio/sfx_*.mp3 + sfx_manifest.json
import json, os, sys
import numpy as np
from scipy import signal
from synth import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'audio')


def T(dur):
    n = int(SR * dur)
    return n, np.arange(n) / SR


def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(0.99, hi / (SR / 2))], btype='band')
    return signal.lfilter(b, a, x)


def lp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2))
    return signal.lfilter(b, a, x)


def hp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), btype='high')
    return signal.lfilter(b, a, x)


def mixat(dst, src, at):
    i = int(at * SR)
    n = min(len(src), len(dst) - i)
    if n > 0:
        dst[i:i + n] += src[:n]
    return dst


def sweep(f0, f1, dur, shape='exp'):
    n, t = T(dur)
    f = f0 * (f1 / f0) ** (t / dur) if shape == 'exp' else f0 + (f1 - f0) * t / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def small_room(x, mix=0.25, rt=0.8):
    ir = make_ir(rt, predelay=0.008, damp=7000, seed=11)[0]
    wet = signal.fftconvolve(x, ir)[:len(x) + int(SR * rt)]
    out = np.zeros(len(wet))
    out[:len(x)] += x
    return out * (1 - mix * 0.5) + wet * mix * 0.6


def fx_select():
    out = np.zeros(int(SR * 0.6))
    mixat(out, glock(hz(midi('A5')), 0.1, 0.5), 0)
    mixat(out, glock(hz(midi('E6')), 0.2, 0.5), 0.06)
    return small_room(out)


def fx_tick():
    return tick(4200, 0.02, 0.6)[:int(SR * 0.05)]


def fx_pause():
    out = np.zeros(int(SR * 1.0))
    mixat(out, celesta(hz(midi('E5')), 0.2, 0.5), 0)
    mixat(out, celesta(hz(midi('B4')), 0.3, 0.4), 0.08)
    return small_room(out, 0.4)


def fx_rewind():
    n, t = T(1.1)
    # tape-ish noise sweep that rises, plus a reversed bell chord
    nz = noise(n)
    out = np.zeros(n)
    for i in range(0, n, 1024):
        k = i / n
        fc = 300 + 3000 * k ** 1.5
        seg = bp(nz[i:i + 1024], fc * 0.7, fc * 1.4)
        out[i:i + 1024] += seg * (0.2 + 0.6 * k)
    chordx = np.zeros(int(SR * 1.6))
    for k, nm in enumerate(['D5', 'F#5', 'A5', 'D6']):
        mixat(chordx, glock(hz(midi(nm)), 0.8, 0.5), 0)
    rev = chordx[::-1][-n:]
    out = out * 0.35 + rev * 0.9
    out *= np.minimum(1, (n - np.arange(n)) / (SR * 0.03))
    tail = np.zeros(int(SR * 0.6))
    mixat(tail, glock(hz(midi('D6')), 0.3, 0.45), 0)
    return small_room(np.concatenate([out, tail]), 0.35, 1.2)


def fx_retry():
    n, t = T(0.5)
    x = bp(noise(n), 400, 2500) * np.exp(-t / 0.12) * 0.6
    x += sweep(900, 400, 0.5) * np.exp(-t / 0.15) * 0.25
    return small_room(x)


def fx_undo():
    out = np.zeros(int(SR * 0.7))
    for k, nm in enumerate(['E6', 'C6', 'A5']):
        mixat(out, pluck(hz(midi(nm)), 0.1, 0.6, decay=0.2, bright=0.9), k * 0.06)
    return small_room(out)


def fx_caught():
    n, t = T(1.6)
    out = np.zeros(n)
    for nm in ('C3', 'C#3', 'G3'):
        mixat(out, bell(hz(midi(nm)), 0.3, 0.35), 0)
    out = out[:n]
    out += lp(noise(n), 200) * np.exp(-t / 0.08) * 1.5
    out += sweep(300, 80, 1.6) * np.exp(-t / 0.4) * 0.3
    return small_room(out, 0.4, 1.4)


def fx_fall():
    n, t = T(0.9)
    out = sweep(1400, 180, 0.6, 'exp')[:n] if True else None
    x = np.zeros(n)
    x[:len(out)] = out[:n] * np.exp(-np.arange(min(n, len(out))) / SR / 0.5) * 0.4
    thud = lp(noise(int(SR * 0.3)), 180) * np.exp(-np.arange(int(SR * 0.3)) / SR / 0.06) * 2
    mixat(x, thud, 0.6)
    return small_room(x)


def fx_shatter():
    n, t = T(0.9)
    out = hp(noise(n), 2500) * np.exp(-t / 0.05) * 0.5
    rng = np.random.default_rng(4)
    for i in range(26):
        f = rng.uniform(2200, 7000)
        st = rng.uniform(0, 0.25)
        m, tt = T(0.25)
        ping = np.sin(2 * np.pi * f * tt) * np.exp(-tt / rng.uniform(0.02, 0.08)) * rng.uniform(0.08, 0.2)
        mixat(out, ping, st)
    return small_room(out, 0.3)


def fx_plate_on():
    n, t = T(0.7)
    out = tom(95, 0.7)[:n]
    x = np.zeros(n)
    x[:len(out)] += out
    x += lp(noise(n), 1500) * np.exp(-t / 0.015) * 0.5
    mixat(x, glock(hz(midi('A5')), 0.2, 0.25), 0.04)
    mixat(x, glock(hz(midi('E6')), 0.3, 0.2), 0.1)
    return small_room(x)


def fx_plate_off():
    n, t = T(0.3)
    x = tom(80, 0.5)[:n] + lp(noise(n), 1200) * np.exp(-t / 0.01) * 0.4
    return x


def fx_door_open():
    n, t = T(0.75)
    grind = bp(noise(n), 120, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t) ** 2) * np.minimum(1, t / 0.05) * np.exp(-t / 0.4)
    x = grind * 0.9 + np.sin(2 * np.pi * 55 * t) * np.exp(-t / 0.3) * 0.3
    clank = partials(420, int(SR * 0.4), [(1, 0.5, 0.08), (2.7, 0.4, 0.05), (5.1, 0.3, 0.03)])
    mixat(x, clank, 0.5)
    mixat(x, glock(hz(midi('B5')), 0.2, 0.2), 0.55)
    return small_room(x, 0.3)


def fx_door_close():
    n, t = T(0.6)
    x = bp(noise(n), 100, 700) * np.exp(-t / 0.15) * 0.8
    x += lp(noise(n), 300) * np.exp(-t / 0.05) * 1.2
    clank = partials(300, int(SR * 0.4), [(1, 0.6, 0.1), (2.7, 0.4, 0.06), (5.1, 0.3, 0.03)])
    mixat(x, clank, 0.02)
    return small_room(x, 0.3)


def fx_bridge():
    n, t = T(0.8)
    x = np.zeros(n)
    for k in range(3):
        th = tom(160 - k * 20, 0.5)
        mixat(x, th, k * 0.12)
    creak = bp(noise(n), 500, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 40 * t)) * np.exp(-t / 0.3) * 0.3
    return small_room(x + creak)


def fx_lever():
    n, t = T(0.45)
    x = partials(600, n, [(1, 0.5, 0.06), (2.4, 0.4, 0.04), (4.3, 0.3, 0.02)], t)
    mixat(x, partials(900, int(SR * 0.3), [(1, 0.4, 0.05), (2.9, 0.3, 0.03)]), 0.07)
    x += lp(noise(n), 2500) * np.exp(-t / 0.01) * 0.4
    return small_room(x)


def fx_mirror():
    n, t = T(0.35)
    x = sweep(1800, 2600, 0.35) * np.exp(-t / 0.12) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t)) * 0.25
    mixat(x, glock(hz(midi('C#7')), 0.1, 0.2), 0.0)
    return small_room(x)


def fx_flash():
    n, t = T(0.9)
    x = hp(noise(n), 5000) * np.minimum(1, t / 0.02) * np.exp(-t / 0.08) * 0.35
    for k, nm in enumerate(['D6', 'F#6', 'A6']):
        mixat(x, glock(hz(midi(nm)), 0.2, 0.3), 0.01 * k)
    x += sweep(600, 2400, 0.9) * np.exp(-t / 0.06) * 0.15
    return small_room(x, 0.35, 1.0)


def fx_ignite():
    n, t = T(0.8)
    x = np.zeros(n)
    nz = noise(n)
    for i in range(0, n, 512):
        k = i / n
        x[i:i + 512] = bp(nz[i:i + 512], 300 + 1500 * k, 900 + 3000 * k)
    x *= np.minimum(1, t / 0.05) * np.exp(-t / 0.3) * 0.7
    rng = np.random.default_rng(9)
    for i in range(14):
        cr = hp(noise(int(SR * 0.01)), 3000) * 0.3
        mixat(x, cr, rng.uniform(0.05, 0.7))
    return small_room(x)


def fx_fizzle():
    n, t = T(0.5)
    return hp(noise(n), 4000) * np.exp(-t / 0.15) * 0.3 * (0.6 + 0.4 * np.sin(2 * np.pi * 50 * t))


def fx_bell():
    return small_room(bell(hz(midi('D4')), 0.5, 0.7)[:int(SR * 3)], 0.4, 2.0)


def fx_chime():
    return small_room(bell(hz(midi('G3')), 0.5, 0.8)[:int(SR * 3.2)], 0.5, 2.4)


def fx_stun():
    n, t = T(0.7)
    x = np.zeros(n)
    for k in range(3):
        m, tt = T(0.25)
        f = 1600 - k * 300
        s = np.sin(2 * np.pi * (f + 80 * np.sin(2 * np.pi * 18 * tt)) * tt) * np.exp(-tt / 0.08) * 0.3
        mixat(x, s, k * 0.12)
    return small_room(x)


def fx_alert():
    out = np.zeros(int(SR * 0.5))
    mixat(out, pluck(hz(midi('B5')), 0.15, 0.7, decay=0.2, bright=1.0), 0)
    mixat(out, pluck(hz(midi('C6')), 0.15, 0.7, decay=0.2, bright=1.0), 0)
    mixat(out, pluck(hz(midi('F6')), 0.2, 0.5, decay=0.25, bright=1.0), 0.08)
    return small_room(out)


def fx_crack():
    n, t = T(0.25)
    x = bp(noise(n), 800, 5000) * np.exp(-t / 0.02) * 0.8
    x += partials(220, n, [(1, 0.3, 0.04), (2.3, 0.2, 0.03)], t)
    return x


def fx_crumble():
    n, t = T(1.0)
    x = np.zeros(n)
    rng = np.random.default_rng(12)
    for i in range(10):
        th = lp(noise(int(SR * 0.15)), rng.uniform(200, 600)) * np.exp(-np.arange(int(SR * 0.15)) / SR / 0.03) * rng.uniform(0.4, 1.0)
        mixat(x, th, rng.uniform(0, 0.6))
    x += lp(noise(n), 400) * np.exp(-t / 0.3) * 0.3
    return small_room(x)


def fx_step():
    n, t = T(0.08)
    return lp(noise(n), 900) * np.exp(-t / 0.015) * 0.5


def fx_step_grass():
    # a soft brush of leaves and a little weight
    n, t = T(0.12)
    rs = np.random.RandomState(21)
    brush = bp(rs.randn(n), 1400, 5200) * np.exp(-t / 0.028) * (1 - np.exp(-t / 0.004))
    thump = lp(rs.randn(n), 260) * np.exp(-t / 0.02) * 1.6
    return brush * 0.55 + thump * 0.5


def fx_step_stone():
    # a light tap on cobbles
    n, t = T(0.14)
    rs = np.random.RandomState(22)
    click = hp(rs.randn(n), 2500) * np.exp(-t / 0.006)
    body = bp(rs.randn(n), 700, 1900) * np.exp(-t / 0.018)
    return small_room(click * 0.5 + body * 0.7, 0.18, 0.35)


def fx_step_wood():
    # a hollow knock on planks
    n, t = T(0.2)
    rs = np.random.RandomState(23)
    knock = np.sin(2 * np.pi * 170 * t) * np.exp(-t / 0.045) + np.sin(2 * np.pi * 262 * t) * np.exp(-t / 0.03) * 0.6
    click = bp(rs.randn(n), 1200, 3600) * np.exp(-t / 0.008) * 0.6
    return small_room(knock * 0.7 + click, 0.2, 0.4)


def fx_bandi():
    out = np.zeros(int(SR * 0.9))
    for k, nm in enumerate(['C6', 'E6', 'G6', 'C7']):
        mixat(out, glock(hz(midi(nm)), 0.15, 0.35), k * 0.06)
    return small_room(out, 0.4, 1.0)


def fx_splash():
    n, t = T(1.0)
    x = bp(noise(n), 700, 5000) * np.minimum(1, t / 0.03) * np.exp(-t / 0.25) * 0.8
    rng = np.random.default_rng(14)
    for i in range(18):
        f = rng.uniform(900, 3000)
        m, tt = T(0.08)
        drop = np.sin(2 * np.pi * (f + 2000 * tt) * tt) * np.exp(-tt / 0.02) * 0.12
        mixat(x, drop, rng.uniform(0.1, 0.8))
    return small_room(x, 0.3)


def fx_wind():
    n, t = T(1.3)
    w = wind(1.3, 1.0)
    return w * np.sin(np.pi * t / 1.3) ** 1.5 * 1.2


def fx_owl():
    n, t = T(1.2)
    x = np.zeros(n)
    for st, f, d in ((0, 330, 0.25), (0.35, 300, 0.6)):
        m, tt = T(d)
        s = np.sin(2 * np.pi * f * tt * (1 - 0.06 * tt / d)) * np.sin(np.pi * tt / d) ** 0.8
        s = s + 0.2 * np.sin(4 * np.pi * f * tt)
        mixat(x, s * 0.5, st)
    return small_room(lp(x, 1500), 0.4, 1.5)


def fx_shadow():
    n, t = T(2.2)
    x = np.zeros(n)
    for f in (55, 58.3, 82.4):
        x += np.sin(2 * np.pi * f * t) * 0.25
    x += lp(noise(n), 300) * 0.2
    x *= np.sin(np.pi * t / 2.2) ** 2
    return small_room(x, 0.5, 2.0)


def fx_wave():
    n, t = T(1.8)
    x = lp(noise(n), 1200) * np.minimum(1, t / 0.4) * np.exp(-np.maximum(0, t - 0.4) / 0.5) * 0.9
    x += hp(noise(n), 3000) * np.exp(-np.abs(t - 0.5) / 0.15) * 0.3
    x += np.sin(2 * np.pi * 40 * t) * np.exp(-t / 0.8) * 0.3
    return small_room(x, 0.3, 1.5)


def fx_crystal():
    out = np.zeros(int(SR * 1.2))
    for k, nm in enumerate(['A6', 'E7']):
        mixat(out, glock(hz(midi(nm)), 0.4, 0.3), k * 0.04)
    return small_room(out, 0.45, 1.2)


def fx_clock():
    # grandfather-clock "tock": a short click, a hollow wooden body and a little room
    out = np.zeros(int(SR * 0.6))
    mixat(out, tick(2600, 0.012, 0.7)[:int(SR * 0.04)], 0)
    n, t = T(0.3)
    body = np.sin(2 * np.pi * 330 * t) * np.exp(-t * 26) * 0.6 + np.sin(2 * np.pi * 495 * t) * np.exp(-t * 38) * 0.3
    mixat(out, body, 0.002)
    m = int(SR * 0.06)
    nz = np.random.RandomState(3).randn(m) * np.exp(-np.arange(m) / SR * 80)
    mixat(out, bp(nz, 900, 2400) * 0.5, 0)
    return small_room(out, 0.35, 0.9)


def fx_heal():
    out = np.zeros(int(SR * 2.0))
    for k, nm in enumerate(['D5', 'A5', 'D6', 'F#6', 'A6', 'D7']):
        mixat(out, glock(hz(midi(nm)), 0.4, 0.3), k * 0.09)
    return small_room(out, 0.5, 1.8)


ALL = {k[3:]: v for k, v in globals().items() if k.startswith('fx_')}


def build():
    os.makedirs(OUT, exist_ok=True)
    man = {}
    for k, fn in ALL.items():
        x = fn()
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.85
        write_mp3(x, os.path.join(OUT, f'sfx_{k}.mp3'), kbps=64, mono=True)
        man['sfx:' + k] = {'url': f'assets/audio/sfx_{k}.mp3'}
    for k in ('solve', 'card'):
        if os.path.exists(os.path.join(OUT, f'sfx_{k}.mp3')):
            man['sfx:' + k] = {'url': f'assets/audio/sfx_{k}.mp3'}
    json.dump(man, open(os.path.join(OUT, 'sfx_manifest.json'), 'w'), indent=1)
    write_manifest_js()
    print(len(man), 'sfx')


def write_manifest_js():
    man = {}
    for f in ('manifest.json', 'sfx_manifest.json'):
        p = os.path.join(OUT, f)
        if os.path.exists(p):
            man.update(json.load(open(p)))
    js = os.path.join(OUT, '..', '..', 'js', 'music_manifest.js')
    open(js, 'w').write('window.MUSIC_MANIFEST = ' + json.dumps(man, separators=(',', ':')) + ';\n')


if __name__ == '__main__':
    build()
