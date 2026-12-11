# numeric check of a rendered music track: RMS timeline, band balance, stereo width, clipping
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import orch as O
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
for tid in sys.argv[1:]:
    p = os.path.join(ROOT, 'assets', 'music', tid + '.mp3')
    meta = json.load(open(os.path.join(HERE, 'meta', tid + '.json')))
    y = O.decode(p, 2)
    a, b = int(meta['loop'][0] * O.SR), int(meta['loop'][1] * O.SR)
    x = y[:, a:b]
    nb = 24
    blk = x.shape[1] // nb
    tl = []
    for i in range(nb):
        s = x[:, i * blk:(i + 1) * blk]
        tl.append(20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9))
    X = np.abs(np.fft.rfft(x.mean(0))) ** 2
    f = np.fft.rfftfreq(x.shape[1], 1 / O.SR)
    tot = X.sum()
    bands = [(20, 80), (80, 250), (250, 1000), (1000, 4000), (4000, 10000), (10000, 22050)]
    bal = ' '.join(f'{lo}-{hi}:{10 * np.log10(X[(f >= lo) & (f < hi)].sum() / tot + 1e-12):5.1f}' for lo, hi in bands)
    m, s = x.mean(0), (x[0] - x[1]) / 2
    width = 10 * np.log10(np.mean(s ** 2) / (np.mean(m ** 2) + 1e-12) + 1e-12)
    corr = np.corrcoef(x[0], x[1])[0, 1]
    print(f"{tid}: {meta['duration']}s loop={meta['loop']} lufs={meta['lufs']} tp={meta['true_peak']} gain={meta['gain']} size={meta['bytes'] / 1e6:.2f}MB")
    print('  rms/blk:', ' '.join(f'{v:.0f}' for v in tl))
    print('  bands dB:', bal)
    print(f'  side/mid={width:.1f}dB corr={corr:.2f} seam_step={meta["seam_step"]} med_step={meta["median_step"]}')
