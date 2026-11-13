"""Seed scan for the two Fig.6 columns that no indexed generator reproduces.

For every integer seed in [LO, HI) it draws 120 values from NumPy's legacy generator, as
random_sample and as standard_normal, and slides a 20-value window over them. It reports any
window that correlates with 'IM Delignified' or 'VAC Delignified' at |r| > 0.9999. A column
that is an affine map of 20 consecutive draws would give |r| = 1 (to rounding). Any other
seed type, generator or draw order is not covered.

Run:  python screen/seed_scan.py [LO HI]      (default 0 1100000; about 3 minutes, numpy only)
"""
import csv
import sys
import time
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE.parent / "fig6_source_data.csv")))
X = {}
for k in ("IM Delignified", "VAC Delignified"):
    v = np.array([float(r[k]) for r in rows])
    X[k] = (v - v.mean()) / np.linalg.norm(v - v.mean())
lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) == 3 else (0, 1_100_000)
t = time.time()
hits = 0
for s in range(lo, hi):
    for kind in ("random_sample", "standard_normal"):
        a = getattr(np.random.RandomState(s), kind)(120)
        W = swv(a, 20)
        W = W - W.mean(1, keepdims=True)
        W = W / np.linalg.norm(W, axis=1, keepdims=True)
        for k, x in X.items():
            c = np.abs(W @ x)
            j = int(c.argmax())
            if c[j] > 0.9999:
                hits += 1
                print(f"HIT seed {s} {kind} offset {j} {k} |r| = {c[j]:.6f}", flush=True)
print(f"seeds {lo}-{hi - 1}, {kind}/random_sample windows of 20 in the first 120 draws: {hits} hits "
      f"({time.time() - t:.0f} s)")
