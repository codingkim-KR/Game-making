# mix diagnostic: render a score with every line() call (melodies) routed to a separate stem and report the
# melody-vs-accompaniment level per section (dry signals, before reverb). usage: python3 stems_check.py title grief
import importlib, sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import orch as O
import motifs as MT
import build_all as BA

for tid in sys.argv[1:]:
    mod = importlib.import_module('score_' + tid)
    state = {'mel': False}
    orig_line = MT.line

    def line_tagged(*a, **k):
        state['mel'] = True
        try:
            orig_line(*a, **k)
        finally:
            state['mel'] = False
    mod.line = line_tagged
    orig_add = O.Mix.add

    def add(self, x, beat, *a, **k):
        if not hasattr(self, 'mel'):
            self.mel = np.zeros((2, self.L))
            self.acc = np.zeros((2, self.L))
        dry0 = self.dry.copy() if False else None
        before = self.dry.copy()
        orig_add(self, x, beat, *a, **k)
        delta = self.dry - before
        (self.mel if state['mel'] else self.acc)[:] += delta
    O.Mix.add = add
    captured = {}
    orig_render = O.Mix.render

    def render(self, *a, **k):
        captured['m'] = self
        return orig_render(self, *a, **k)
    O.Mix.render = render
    O.seed(BA.seed_for(tid))
    MT.MELODY_GAIN = getattr(mod, 'MELODY_GAIN', 1.0)
    mod.render()
    O.Mix.add, O.Mix.render = orig_add, orig_render
    m = captured['m']
    nb = 8
    blk = m.L // nb
    rows = []
    for i in range(nb):
        s = slice(i * blk, (i + 1) * blk)
        rm = 20 * np.log10(np.sqrt(np.mean(m.mel[:, s] ** 2)) + 1e-9)
        ra = 20 * np.log10(np.sqrt(np.mean(m.acc[:, s] ** 2)) + 1e-9)
        rows.append(f'{rm - ra:+5.1f}' if rm > -80 else '  -- ')
    print(f'{tid}: melody minus accompaniment (dry, dB) per 1/8 of loop: ' + ' '.join(rows), flush=True)
