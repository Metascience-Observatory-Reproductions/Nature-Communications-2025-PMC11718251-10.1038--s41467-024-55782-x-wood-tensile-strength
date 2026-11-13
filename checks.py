"""Checks on Source Data Fig.6 (and Fig.5) of PMC11718251 that need no random-number generator.

1. Do the three "densified" columns carry independent measurements? (They are exact linear
   functions of each other.)
2. How do the other column pairs of Fig.6 a/b relate?
3. Group sizes: caption and Methods against the sheet.
4. The tensile-strength percentages in the text against the sheet.
5. Numbers quoted in the text for Fig. 6c/d and Fig. 5 against the sheet.
6. Descriptive statistics of the two columns that are not reproduced.

Run:  python checks.py      (numpy only)
"""

import csv
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fig6_source_data.csv", encoding="utf-8")))
C = {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if k != "sheet_row"}
sf, im, un = C["SF Densified"], C["IM Densified"], C["Untreated"]

print("1. The three densified columns are one set of numbers on three scales")
for a, b in combinations(["SF Densified", "IM Densified", "Untreated"], 2):
    print(f"   Pearson r, {a} vs {b}: {np.corrcoef(C[a], C[b])[0, 1]:.10f}")
slope, icpt = np.polyfit(sf, im, 1)
print(f"   IM Densified = {slope:.6f} * SF Densified + {icpt:.4f}   (max residual "
      f"{np.abs(im - (slope * sf + icpt)).max():.1e}; the recipe gives 2 * SF - 515)")
slope, icpt = np.polyfit(sf, un, 1)
print(f"   Untreated    = {slope:.6f} * SF Densified + {icpt:.4f}   (max residual "
      f"{np.abs(un - (slope * sf + icpt)).max():.1e}; the recipe gives 13/30 * SF - 107.2)")
z = lambda x: (x - x.mean()) / x.std(ddof=1)
half = 0.5e-8
print(f"   from the PUBLISHED (rounded) 'SF Densified' the other two columns are reproduced in "
      f"{int((np.abs((2 * sf - 515) - im) <= half).sum())} and "
      f"{int((np.abs((67 + 13 * (sf - 402) / 30) - un) <= half).sum())} of 20 cells; from the unrounded draws "
      f"(replay.py) in 20 and 20")
print(f"   max |z-score difference| between the three columns: "
      f"{max(np.abs(z(sf) - z(im)).max(), np.abs(z(sf) - z(un)).max()):.1e}")
print(f"   the same specimen order: the largest SF value is row {rows[int(sf.argmax())]['sheet_row']} in all three "
      f"({int(sf.argmax()) == int(im.argmax()) == int(un.argmax())})")

print("\n2. Pearson r for the other column pairs of Fig.6 a/b")
names = list(C)
for a, b in combinations(names, 2):
    if {a, b} <= {"SF Densified", "IM Densified", "Untreated"}:
        continue
    print(f"   r, {a:15s} vs {b:15s}: {np.corrcoef(C[a], C[b])[0, 1]:+.3f}")

print("\n3. Group sizes")
print("   Fig. 6 caption: 'The sample size (n = 20)' for panels a and b.")
print("   Methods, Tests and characterizations: 'Each treatment method was evaluated using five replicate")
print("   experiments'.")
print("   Sheet 'Fig.6': " + ", ".join(f"{k} n = {len(v)}" for k, v in C.items()))

print("\n4. Tensile-strength percentages in the text, recomputed from the sheet (MPa)")
for k, v in C.items():
    print(f"   {k:15s} mean {v.mean():8.2f}  median {np.median(v):8.2f}  SD {v.std(ddof=1):7.2f}")
print("   Text: 'Compared to the samples treated from immersion method, a 30% increase in tensile")
print("   strength was demonstrated for the samples treated from self-flowing method. A remarkable 400%")
print("   increase in tensile strength was obtained when compared to untreated wood samples.'")
for stat, f in (("mean", np.mean), ("median", np.median)):
    print(f"   by {stat}: SF vs IM  +{100 * (f(sf) / f(im) - 1):.1f}%   (IM is {100 * (1 - f(im) / f(sf)):.1f}% below SF);"
          f"  SF vs Untreated +{100 * (f(sf) / f(un) - 1):.0f}%   (Untreated is {100 * (1 - f(un) / f(sf)):.1f}% below SF)")
print(f"   SF Delignified vs IM Delignified vs VAC Delignified means: "
      f"{C['SF Delignified'].mean():.2f}, {C['IM Delignified'].mean():.2f}, {C['VAC Delignified'].mean():.2f} "
      f"(text: 'the same trend')")

print("\n5. Values quoted in the text for Fig. 6c/d and Fig. 5 against the sheet")
thick_imm, thick_sf = np.array([2.6, 2.43, 2.37]), np.array([2.12, 2.02, 1.92])      # Fig.6 C27:D29
dens_imm, dens_sf = np.array([1.21, 1.26, 1.1]), np.array([1.28, 1.4, 1.2])           # Fig.6 H27:I29
print("   Text: '10 mm thick wood was pressed down to 2.43 mm ... density of 1.21 g/cm3 (immersion) vs")
print("   2.02 mm ... 1.28 g/cm3 (self-flowing)'; Fig.6c/d caption: error bars 'Mean with Standard Deviation', n = 3")
print(f"   sheet thickness, immersion {thick_imm.tolist()} mean {thick_imm.mean():.3f}; self-flowing {thick_sf.tolist()} mean {thick_sf.mean():.3f}")
print(f"   sheet density,   immersion {dens_imm.tolist()} mean {dens_imm.mean():.3f}; self-flowing {dens_sf.tolist()} mean {dens_sf.mean():.3f}")
print("   -> 2.43 and 2.02 are the second values of the thickness columns; 1.21 and 1.28 are the first values of the")
print("      density columns; only the self-flowing thickness mean (2.02) equals a quoted number.")
fig5 = {"untreated": [0.13, 0.15, 0.10], "immersion": [0.095, 0.115, 0.085],
        "vacuum": [0.083, 0.093, 0.073], "self-flowing": [0.032, 0.037, 0.027]}   # Fig.5 B3:E5
text5 = {"untreated": 0.131, "immersion": 0.095, "vacuum": 0.083, "self-flowing": 0.032}
print("   Text (Fig. 5): thermal conductivities 'were 0.131, 0.095, 0.083, and 0.032 W/m.K'")
for k, v in fig5.items():
    print(f"   sheet {k:13s} {v}  mean {np.mean(v):.4f}  text {text5[k]}")

print("\n6. The two columns that are not reproduced (descriptive only)")
for k in ("IM Delignified", "VAC Delignified"):
    v = C[k]
    print(f"   {k:15s} min {v.min():.4f} max {v.max():.4f} mean {v.mean():.3f} SD {v.std(ddof=1):.3f}; "
          f"values below 1: {int((v < 1).sum())}")
