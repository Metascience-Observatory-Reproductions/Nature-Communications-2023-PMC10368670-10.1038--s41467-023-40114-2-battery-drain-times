"""Consistency checks on the Fig. 4g battery drain times (Balasubramanian et al. 2023).

Observations 1-4 and 6-8 use only the published values (and the files written by replay.py and
make_overlays.py). Observation 5 uses MATLAB's default stream to find every recipe constant that
reproduces each column.
"""

import csv
import glob
import json
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
COLS = ["KID_1", "KID_2", "KID_3", "KID_4"]
rows = list(csv.DictReader(open(HERE / "PMC10368670-figure-4g-battery-drain-time.csv", encoding="utf-8")))
data = {c: np.array([int(r[c]) for r in rows]) for c in COLS}
RECIPE = {"KID_1": (4060, 144, 10, "floor"), "KID_2": (2710, 145, 16, "round"),
          "KID_3": (4360, 150, 13, "floor"), "KID_4": (4960, 148, 16, "round")}

print("1. Transcription.")
print(f"   {len(rows)} rows (file rows {rows[0]['file_row']}-{rows[-1]['file_row']}) x 4 columns, all integers.")
kit = HERE / "rngdetect_replay_kit" / "published_values.csv"
if kit.exists():
    diff = n = 0
    for r in csv.DictReader(open(kit, encoding="utf-8")):
        cell = r["location"].split()[-1]                     # e.g. B3
        col = COLS["ABCD".index(cell[0])]
        i = int(cell[1:]) - 3
        n += 1
        diff += float(r["published"]) != data[col][i]
    print(f"   The screen's replay kit lists {n} of these cells; {diff} differ from this transcription.")

print("2. Column summaries (minutes).")
for c in COLS:
    v = data[c]
    print(f"   {c}: n = {len(v)}, mean = {v.mean():.3f}, SD = {v.std(ddof=1):.3f}, min = {v.min()}, max = {v.max()}, "
          f"median = {np.median(v):g}; {np.sum(v < 150)} of {len(v)} values below 150")

print("3. Value counts: every integer of each column's range occurs.")
for c in COLS:
    start, a, b, rule = RECIPE[c]
    v = data[c]
    lo, hi = v.min(), v.max()
    counts = np.array([np.sum(v == k) for k in range(lo, hi + 1)])
    print(f"   {c}: {len(counts)} distinct values {lo}-{hi}, none missing; counts {counts.tolist()}")
    if rule == "floor":
        p = stats.chisquare(counts).pvalue
        print(f"      chi-square against equal counts: p = {p:.2f}")
    else:
        inner = counts[1:-1]
        p = stats.chisquare(inner).pvalue
        print(f"      end values {lo} and {hi} occur {counts[0]} and {counts[-1]} times, interior mean {inner.mean():.1f}; "
              f"chi-square of the interior against equal counts: p = {p:.2f}")
print("   (round(a + b*u) gives the two end values half the probability of the others; floor(a + b*u) gives "
      "all values equal probability.)")

print("4. Stream positions.")
for c in COLS:
    start = RECIPE[c][0]
    print(f"   {c}: draws {start}-{start + 149} = 10 + 150 x {(start - 10) // 150}, remainder {(start - 10) % 150}")
print("   All four blocks start 10 draws after a multiple of 150; the 150-draw blocks 0-17, 19-26, 28 and 30-32 "
      "(after the first 10 draws) are not in this file.")

print("5. Recipe constants that reproduce each column (MATLAB default stream, seed 5489).")
u = np.random.RandomState(5489).random_sample(5110)
for c in COLS:
    start, a0, b0, rule = RECIPE[c]
    x = u[start:start + 150]
    y = data[c].astype(float)
    shift = 0.0 if rule == "floor" else 0.5                     # round(z) = floor(z + 0.5)
    feasible = []
    for b in np.round(np.arange(b0 - 0.2, b0 + 0.2, 0.001), 3):
        lo = np.max(y - b * x) - shift
        hi = np.min(y + 1 - b * x) - shift
        if lo < hi:
            feasible.append((b, lo, hi))
    lo_b, hi_b = feasible[0][0], feasible[-1][0]
    at = [f for f in feasible if f[0] == b0][0]
    print(f"   {c}: {rule}(a + b*u) reproduces all 150 cells for b in [{lo_b:.3f}, {hi_b:.3f}]; at b = {b0}, "
          f"a in [{at[1]:.4f}, {at[2]:.4f}); used a = {a0}, b = {b0}")
print("   floor(a + b*u) and round(a - 0.5 + b*u) are the same numbers, so KID_1 and KID_3 can also be written "
      "round(143.5 + 10u) and round(149.5 + 13u), and KID_2 and KID_4 floor(145.5 + 16u) and floor(148.5 + 16u).")

print("6. What the paper says against the values.")
means = {c: data[c].mean() for c in COLS}
print("   Discussion: \"the KiDs, on average, work better if the experiments are within 150 min\" (see Fig. 4g).")
print("   Column means: " + ", ".join(f"{c} {m:.2f}" for c, m in means.items())
      + f"; {sum(m > 150 for m in means.values())} of 4 means are above 150 min.")
allv = np.concatenate([data[c] for c in COLS])
print(f"   All 600 values: mean {allv.mean():.2f}, min {allv.min()}, max {allv.max()}; {np.sum(allv < 150)} of 600 "
      f"below 150 min.")

print("7. Fig. 4g compared with the source data (figure_comparison.csv, from make_overlays.py).")
for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")):
    print(f"   {r['column']}: bar {r['bar_published']} vs file mean {r['file_mean']} (bar - mean {r['bar_minus_mean']}); "
          f"error bar {r['errbar_low_published']}-{r['errbar_high_published']} (half-length {r['errbar_half_length']}) "
          f"vs file SD {r['file_sd']}, SEM {r['file_sem']}, range {r['file_min']}-{r['file_max']}")
print("   Read off the 2000 x 1824 PDF image; one pixel is 0.063 min; agreement tolerance 0.15 min.")

print("8. The other source-data files (screen/, rngdetect screen on CPU).")
for f in sorted(glob.glob(str(HERE / "screen" / "*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    name = Path(d["file"]).name
    print(f"   {name}: {d['n_sequences']} sequences tested, {len(d['hits'])} hit(s)")

print("9. Does any contiguous run of rows give the published bar and error bar as its mean and SD?")
fig = {r["column"]: r for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8"))}
for c in COLS:
    v = data[c].astype(float)
    bar, half = float(fig[c]["bar_published"]), float(fig[c]["errbar_half_length"])
    hits = 0
    for n in range(3, 151):
        for s in range(0, 151 - n):
            z = v[s:s + n]
            hits += abs(z.mean() - bar) <= 0.08 and abs(z.std(ddof=1) - half) <= 0.1
    print(f"   {c}: {hits} runs (of all runs of 3-150 consecutive rows) with mean within 0.08 of {bar} and SD within 0.1 "
          f"of {half}")
