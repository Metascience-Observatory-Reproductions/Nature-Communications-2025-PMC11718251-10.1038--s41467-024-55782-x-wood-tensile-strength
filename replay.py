"""Regenerate four columns of the Source Data sheet "Fig.6" (panels a and b) with NumPy only.

The recipe (NumPy's legacy global generator, seed 834):

    np.random.seed(834)
    sf_densified   = np.random.normal(402, 30, 20)     # "SF Densified"
    sf_delignified = np.random.normal(19, 5, 20)       # "SF Delignified"
    im_densified   = 289 + 60 * (sf_densified - 402) / 30   # "IM Densified"  (same 20 draws)
    untreated      = 67 + 13 * (sf_densified - 402) / 30    # "Untreated"     (same 20 draws)

The published values have 8 decimals. A cell counts as reproduced when it equals the generated
value rounded to 8 decimals (|published - generated| <= 5e-9). Writes compare.csv and exits
non-zero if any cell fails.

Run:  python replay.py      (numpy only)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DECIMALS = 8
TOL = 0.5 * 10 ** -DECIMALS

rows = list(csv.DictReader(open(HERE / "fig6_source_data.csv", encoding="utf-8")))

np.random.seed(834)
sf_densified = np.random.normal(402, 30, 20)
sf_delignified = np.random.normal(19, 5, 20)
GEN = {
    "SF Densified": sf_densified,
    "IM Densified": 289 + 60 * (sf_densified - 402) / 30,
    "Untreated": 67 + 13 * (sf_densified - 402) / 30,
    "SF Delignified": sf_delignified,
}

out = [{"sheet_row": r["sheet_row"]} for r in rows]
tally = {}
for col, gen in GEN.items():
    n_ok = 0
    for i, r in enumerate(rows):
        pub, g = float(r[col]), float(gen[i])
        d = pub - g
        n_ok += abs(d) <= TOL
        out[i][f"{col}_published"] = r[col]
        out[i][f"{col}_generated"] = repr(g)
        out[i][f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
    tally[col] = n_ok

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for col, k in tally.items():
    print(f"{col}: {k} of {len(rows)} cells reproduced at {DECIMALS} decimals")
total, n = sum(tally.values()), len(rows) * len(GEN)
print(f"\n{total} of {n} cells reproduced (4 of the 6 columns in Fig.6 a/b; "
      f"'IM Delignified' and 'VAC Delignified' are not reproduced).")
sys.exit(0 if total == n else 1)
