# Reproducing data in "Bioinspired self-flowing wood chemical treatment" with a random number generator

**Summary**

- **80 cells** in the Source Data sheet `Fig.6` (tensile strength, panels a and b) equal the output of NumPy's legacy random generator, seed 834, at the 8 decimals printed: four columns of 20 values.
- Three of them ("SF Densified", "IM Densified", "Untreated") are the **same 20 draws** on three different scales (r = 1.0000000000 between all pairs). The fourth, "SF Delignified", is the next 20 draws of the same stream.
- The paper presents these as tensile-test measurements ("ASTM D1037"). It does not say that any value was simulated or generated.
- Two further columns of the same figure ("IM Delignified", "VAC Delignified") are **not** reproduced.
- The caption gives n = 20 per group; the Methods say "five replicate experiments".

## Paper

Wang X., Shi S. Q. "Bioinspired self-flowing wood chemical treatment." *Nature Communications*
2025; 16: 542. [doi:10.1038/s41467-024-55782-x](https://doi.org/10.1038/s41467-024-55782-x) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11718251). University of North Texas.

## Dataset

The Source Data workbook (`41467_2024_55782_MOESM3_ESM.xlsx`), sheet `Fig.6`, holds the values
behind Fig. 6a (delignified wood: "SF Delignified", "IM Delignified", "VAC Delignified") and
Fig. 6b (densified wood: "SF Densified", "IM Densified", "Untreated"), 20 rows each (cells
B3:D22 and G3:I22). `fig6_source_data.csv` transcribes them. The caption reads: "Comparison of
tensile strength of delignified wood processed through self-flowing method (SF Delignified),
immersion method (IM Delignified), and vacuum pressure method (VAC Delignified)." for panel a and
"Comparison of tensile strength of densified wood processed through self-flowing method (SF
Densified), immersion method (IM Densified), and untreated wood." for panel b, followed by "The
sample size (n = 20)."

The Methods ("Tests and characterizations") say: "Tensile properties of the treated samples were
tested in accordance with the procedure described in ASTM D1037." and "Each treatment method was
evaluated using five replicate experiments to ensure the reliability and accuracy of the results."
The Data availability statement says: "The data that support the findings of this study are
available within the article and its supplementary information files. Source data for Figs. are
provided in the source data file." The article's only mention of simulating concerns a liquid-flow
model, not these values.

## Finding

The four columns are one program's output (NumPy's legacy `np.random`, seed 834):

```python
import numpy as np
np.random.seed(834)
sf_densified   = np.random.normal(402, 30, 20)           # "SF Densified"
sf_delignified = np.random.normal(19, 5, 20)             # "SF Delignified"
im_densified   = 289 + 60 * (sf_densified - 402) / 30    # "IM Densified" (same 20 draws)
untreated      = 67 + 13 * (sf_densified - 402) / 30     # "Untreated"    (same 20 draws)
```

- Each column is a normal distribution with a round mean and SD: 402 ± 30, 289 ± 60, 67 ± 13 and
  19 ± 5.
- "SF Densified", "IM Densified" and "Untreated" use draws 0-19 and "SF Delignified" draws 20-39,
  so one seeding and two consecutive `normal` calls produce the stream. The two other densified
  columns equal affine maps of the first (`IM = 2·SF − 515`), whether by rescaling it or by
  reseeding for each column; the replay cannot tell which.
- The published numbers equal the generated ones rounded to 8 decimals (largest difference
  4.9 × 10⁻⁹). The two rescaled columns are computed from the unrounded draws: starting from the
  published, rounded "SF Densified" instead reproduces only 11 and 16 of their 20 cells each.
- The paper never says that these values were simulated.

Run `python replay.py` (NumPy only). It regenerates the 80 cells, writes `compare.csv` and exits
non-zero on any mismatch:

    80 of 80 cells reproduced (4 of the 6 columns in Fig.6 a/b; 'IM Delignified' and 'VAC Delignified' are not reproduced).

### Published vs generated

Sheet rows 3-6 and 22; the other rows are in `compare.csv`. Generated values are rounded to 8
decimals here and are exact in `compare.csv`.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">SF Densified<br><sub>402 + 30z, draws 0-19</sub></th><th colspan="2">IM Densified<br><sub>289 + 60z, draws 0-19</sub></th><th colspan="2">Untreated<br><sub>67 + 13z, draws 0-19</sub></th><th colspan="2">SF Delignified<br><sub>19 + 5z, draws 20-39</sub></th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>3</td><td>364.20358463</td><td>364.20358463</td><td>213.40716926</td><td>213.40716926</td><td>50.62155334</td><td>50.62155334</td><td>13.70678412</td><td>13.70678412</td></tr>
<tr><td>4</td><td>416.38975792</td><td>416.38975792</td><td>317.77951584</td><td>317.77951584</td><td>73.23556176</td><td>73.23556176</td><td>19.40838142</td><td>19.40838142</td></tr>
<tr><td>5</td><td>358.9045251</td><td>358.9045251</td><td>202.80905019</td><td>202.80905019</td><td>48.32529421</td><td>48.32529421</td><td>20.84258784</td><td>20.84258784</td></tr>
<tr><td>6</td><td>419.46946325</td><td>419.46946325</td><td>323.9389265</td><td>323.9389265</td><td>74.57010074</td><td>74.57010074</td><td>21.22846083</td><td>21.22846083</td></tr>
<tr><td colspan="9">...</td></tr>
<tr><td>22</td><td>406.56615802</td><td>406.56615802</td><td>298.13231603</td><td>298.13231603</td><td>68.97866847</td><td>68.97866847</td><td>19.7472146</td><td>19.7472146</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Three groups of "independent" specimens are one set of numbers.** "SF Densified", "IM
   Densified" and "Untreated" correlate at r = 1.0000000000 in every pair, with the same
   specimen order (the maximum is in row 20 in all three). `IM = 2·SF − 515` and
   `Untreated = 13/30·SF − 107.2`, residuals below 2 × 10⁻⁸. The other column pairs of Fig. 6a/b
   range from r = −0.22 to +0.48 (a densified column has the same r against any other column).
2. **Group size.** The caption says n = 20, the Methods say "five replicate experiments", and the
   sheet has 20 values per column.
3. **The percentages in the text.** The text says a "30% increase" for self-flowing over
   immersion and a "400% increase" over untreated wood. From the sheet the means are 400.78
   (SF), 286.57 (IM) and 66.47 (untreated): SF is 39.9% above IM (IM is 28.5% below SF) and
   503% above untreated (untreated is 83.4% below SF). No convention tried gives exactly 30% and
   400%.
4. **Numbers quoted for Fig. 6c/d and Fig. 5.** The text's thickness "2.43 mm" and "2.02 mm" are
   the second of three values in the sheet; its densities "1.21" and "1.28 g/cm³" are the first of
   three. The panels 6c/d (mean with standard deviation, n = 3 per the caption) would give 2.47 and 2.02 mm and 1.19
   and 1.29 g/cm³. For thermal conductivity (Fig. 5), the text's 0.131 (untreated) and 0.095 W/m·K
   (immersion) do not equal the sheet's means (0.127 and 0.098); its 0.083 and 0.032 do. These panels are not reproduced
   by a generator (see below).
5. **No other sheet gives a hit.** Fig. 4, Fig.5, Fig.6c/d and Supplementary Fig. S1-S8 were
   screened (`screen/out/`). Most are short or tabulated model outputs, so the screen has little
   power there.

## Not explained

- **"IM Delignified" and "VAC Delignified"** (Fig. 6a, 20 values each, 8 decimals) are not
  reproduced. `screen/out/fig6.csv.*.json` lists only the four hits above. `screen/seed_scan.py`
  tried every seed 0-1,099,999 of the legacy generator, as `random_sample` and
  `standard_normal`, in windows of 20 within the first 120 draws, against affine maps of these two
  columns: no window correlates at |r| > 0.9999 (`screen/seed_scan_output.txt`). They may come
  from another generator, a transformation after drawing, or measurements.
- **Why three columns share their draws**, and how the five replicates became 20 values per group.
- **Why the values are in the Source Data.** A placeholder table never replaced, illustrative
  data for plotting, and padding of a small data set would each fit; none is documented.

## Open checks

- Compare with the original instrument exports or lab notebooks, which are not in the article.
- Check whether Fig. 6a/b of the published PDF is plotted from this sheet (the PDF is in
  `sources/`; the figure was not compared pixel by pixel). The caption's box plot (quartiles,
  whiskers) was not recomputed.
- No earlier version (thesis, preprint) by the authors was found; a conference abstract (TechConnect
  World 2025) exists and was not checked for data.

## Technical notes

- The generator is `numpy_legacy:normal:even` in the screen's naming: `np.random.seed(834)` then
  `np.random.normal(loc, scale, n)`, i.e. `loc + scale·z` with `z` from the polar-method standard
  normal. 20 values use 10 pairs of uniform draws, so the second call starts on a pair boundary.
- `np.random.RandomState(834).standard_normal(40)` gives the same values: `z[0:20]` for the
  densified columns, `z[20:40]` for "SF Delignified".

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the
  values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2024_55782_MOESM3_ESM.xlsx [Fig.6], column 'SF Delignified' | `np.random.seed(834)`, then `np.random.normal(19, 5, 40)` | — | 20–39 | 20 of 20 |
| F1B2 | 41467_2024_55782_MOESM3_ESM.xlsx [Fig.6], column 'SF Densified' | `np.random.seed(834)`, then `np.random.normal(402, 30, 20)` | — | 0–19 | 20 of 20 |
| F1B3 | 41467_2024_55782_MOESM3_ESM.xlsx [Fig.6], column 'IM Densified' | `np.random.seed(834)`, then `np.random.normal(289, 60, 20)` | — | 0–19 | 20 of 20 |
| F1B4 | 41467_2024_55782_MOESM3_ESM.xlsx [Fig.6], column 'Untreated' | `np.random.seed(834)`, then `np.random.normal(67, 13, 20)` | — | 0–19 | 20 of 20 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `fig6_source_data.csv` | the Source Data sheet `Fig.6`, panels a and b, transcribed (all six columns) |
| `replay.py` | regenerates four columns with NumPy and compares every cell; writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | published, generated (exact) and difference for the 80 cells |
| `checks.py` | consistency checks that need no generator |
| `screen/` | `rngdetect screen` inputs (`inputs/`) and output (`out/`) for every sheet, and `seed_scan.py` with its output |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python screen/seed_scan.py        # optional, about 3 minutes
cd rngdetect_replay_kit && python replay.py
```

**Funding stated.** None in the article.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
