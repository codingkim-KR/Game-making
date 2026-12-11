# numeric check of rendered SFX: duration, peak, RMS, spectral centroid, energy timeline, loop seam
import os, sys, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'music'))
import orch as O
SR = O.SR
LOOPS = ('charge_loop', 'fire_loop', 'wind_loop', 'rain_loop', 'crowd_murmur_loop', 'grail_hum_loop')
for p in sorted(glob.glob(os.path.join(ROOT, 'assets', 'sfx', '*.mp3'))):
    x = O.decode(p, 1)[0]
    name = os.path.basename(p)[:-4]
    pk = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
    rms = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    X = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    f = np.fft.rfftfreq(len(x), 1 / SR)
    cen = np.sum(f * X) / (np.sum(X) + 1e-12)
    hi = 10 * np.log10(np.sum(X[f > 16000] ** 2) / (np.sum(X ** 2) + 1e-12) + 1e-12)
    blk = max(1, len(x) // 10)
    tl = ''.join(' .:-=+*#%@'[min(9, int(max(0, 20 * np.log10(np.sqrt(np.mean(x[i:i + blk] ** 2)) + 1e-9) + 60) / 6))] for i in range(0, blk * 10, blk))
    seam = ''
    if name in LOOPS:
        d = np.abs(np.diff(x))
        seam = f' seam_jump={abs(x[0] - x[-1]):.4f} med_step={np.median(d):.4f} p99_step={np.percentile(d, 99):.4f}'
    print(f'{name:20s} {len(x) / SR:5.2f}s peak={pk:6.2f}dB rms={rms:6.1f}dB cen={cen:6.0f}Hz >16k={hi:6.1f}dB [{tl}]{seam}')
