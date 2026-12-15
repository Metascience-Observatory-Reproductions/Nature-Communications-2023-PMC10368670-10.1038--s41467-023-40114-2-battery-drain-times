"""Regenerate the Fig. 4g source data ("Battery Drain Time (min)") of Balasubramanian et al. 2023
from MATLAB's default random stream and compare every cell with the published file.

MATLAB's default generator (rng('default'), or a fresh session) is the Mersenne Twister seeded
with 5489; its rand() doubles are bit-identical to NumPy's legacy
np.random.RandomState(5489).random_sample(). One stream is drawn in order:

    draws 2710-2859  KID_2 = round(145 + 16 * u)    integers 145-161
    draws 4060-4209  KID_1 = floor(144 + 10 * u)    integers 144-153
    draws 4360-4509  KID_3 = floor(150 + 13 * u)    integers 150-162
    draws 4960-5109  KID_4 = round(148 + 16 * u)    integers 148-164

(draw numbers are 0-based). Writes compare.csv (published, generated = the exact unrounded draw
a + b * u, diff = published - generated) and exits non-zero unless every printed integer equals
round() or floor() of its generated value.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC10368670-figure-4g-battery-drain-time.csv"

# column: (first draw, a, b, rule)   value = rule(a + b * u)
RECIPE = {
    "KID_1": (4060, 144, 10, "floor"),
    "KID_2": (2710, 145, 16, "round"),
    "KID_3": (4360, 150, 13, "floor"),
    "KID_4": (4960, 148, 16, "round"),
}
N = 150

u = np.random.RandomState(5489).random_sample(5110)   # MATLAB rng('default'); rand(5110, 1)

rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
assert len(rows) == N

generated = {}
for col, (start, a, b, rule) in RECIPE.items():
    generated[col] = a + b * u[start:start + N]


def printed(x, rule):
    # MATLAB round() is half away from zero; all values here are positive
    return int(np.floor(x)) if rule == "floor" else int(np.floor(x + 0.5))


out, ok = [], {c: 0 for c in RECIPE}
for i, r in enumerate(rows):
    line = {"file_row": r["file_row"]}
    for col, (start, a, b, rule) in RECIPE.items():
        pub = int(r[col])
        gen = float(generated[col][i])
        d = pub - gen
        line[f"{col}_published"] = pub
        line[f"{col}_generated"] = repr(gen)
        line[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
        ok[col] += printed(gen, rule) == pub
    out.append(line)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for col, (start, a, b, rule) in RECIPE.items():
    print(f"{col}: draws {start}-{start + N - 1}, {rule}({a} + {b} * u): {ok[col]} of {N} cells reproduced")
total = sum(ok.values())
print(f"{total} of {N * len(RECIPE)} Fig. 4g battery drain times reproduced by MATLAB's default stream "
      f"(Mersenne Twister, seed 5489)")
sys.exit(0 if total == N * len(RECIPE) else 1)
