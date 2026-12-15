# loop-seam verification on the decoded mp3s: the audio around loopEnd must equal the audio around loopStart
# (periodic padding), and the jump across the seam must look like any other sample step.
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import orch as O
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
ids = sys.argv[1:] or [f[:-5] for f in sorted(os.listdir(os.path.join(HERE, 'meta')))]
for tid in ids:
    meta = json.load(open(os.path.join(HERE, 'meta', tid + '.json')))
    y = O.decode(os.path.join(ROOT, 'assets', 'music', tid + '.mp3'), 2)
    a, b = int(round(meta['loop'][0] * O.SR)), int(round(meta['loop'][1] * O.SR))
    k = 8192
    A_ = y[:, a - k:a + k]
    B_ = y[:, b - k:b + k]
    snr = 10 * np.log10(np.sum(A_ ** 2) / (np.sum((A_ - B_) ** 2) + 1e-15))
    # spliced playback: ...y[b-k:b] then y[a:a+k]; compare the step at the splice with local steps
    sp = np.concatenate([y[:, b - k:b], y[:, a:a + k]], axis=1)
    d = np.abs(np.diff(sp, axis=1)).max(0)
    local = np.percentile(d[k - 2000:k + 2000], 99)
    print(f'{tid:13s} seam SNR={snr:5.1f} dB  splice step={d[k - 1]:.4f}  local p99 step={local:.4f}  '
          f'{"OK" if d[k - 1] <= local * 1.5 + 1e-4 else "CHECK"}  dur={y.shape[1] / O.SR:.2f}s')
