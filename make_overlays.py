"""Draw the Fig. 4g source-data values on the published Fig. 4g and measure the published bars.

Fig. 4 is a raster image in the article PDF (2000 x 1824 pixels on page 5). This script
  1. takes the image out of sources/10.1038--s41467-023-40114-2.pdf (PyMuPDF);
  2. calibrates panel g's y axis from two of its labelled gridlines (145 and 160 min);
  3. reads off each bar's top and each error bar's two caps;
  4. recomputes mean, SD, min and max of each column of the source-data file (all 600 cells,
     every one reproduced by replay.py, so all are drawn red);
  5. writes figure_comparison.csv and overlays/figure_4g_overlay.png.

Run python replay.py first (it writes compare.csv, which this script reads).
Set CHECK_TICKS=1 to draw a short green mark at every labelled tick value (140-165), to check
the calibration; the committed image is made without it.
"""

import csv
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
import pymupdf                    # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41467-023-40114-2.pdf"
OUT = HERE / "overlays" / "figure_4g_overlay.png"

# --- calibration: centres of the light-grey gridlines drawn at the labelled ticks 145 and 160 min,
# measured in the 2000 x 1824 PDF image at x = 1470 (left of the first bar, where nothing else is drawn)
Y_AT_145 = 1672.07
Y_AT_160 = 1433.70
PX_PER_MIN = (Y_AT_145 - Y_AT_160) / 15.0
# panel g crop (pixels of the PDF image) and the bars' centre columns (the x gridlines at KiD1-KiD4)
CROP = (1360, 1335, 2000, 1830)       # x0, y0, x1, y1
BAR_X = {"KID_1": 1571, "KID_2": 1670, "KID_3": 1770, "KID_4": 1869}
TOL_MIN = 0.15                         # agreement tolerance, about 2 pixels


def y_px(v):
    return Y_AT_145 - (v - 145.0) * PX_PER_MIN


def value(y):
    return 145.0 + (Y_AT_145 - y) / PX_PER_MIN


def load_image():
    doc = pymupdf.open(PDF)
    page = doc[4]
    xref = page.get_images(full=True)[0][0]
    pix = pymupdf.Pixmap(doc, xref)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    assert img.shape[:2] == (1824, 2000), img.shape
    return img


def bar_top(img, xc):
    """Centre of the bar's dark top outline, averaged over columns away from the error bar."""
    lum = img.astype(float).mean(axis=2)
    tops = []
    for x in list(range(xc - 34, xc - 8)) + list(range(xc + 8, xc + 34)):
        col = lum[1360:1750, x]
        first = int(np.argmax(col < 235))           # first non-white row from the top of the panel
        seg = col[first:first + 4]
        w = 255.0 - seg
        tops.append(1360 + first + (np.arange(len(seg)) * w).sum() / w.sum())
    return float(np.median(tops))


def caps(img, xc):
    """Rows of the two error-bar caps: short horizontal lines darker than their surroundings."""
    g = img.astype(float).sum(axis=2)
    rows = []
    for y in range(1357, 1745):
        ref = (g[y, xc - 15] + g[y, xc + 15]) / 2
        d = ref - g[y, xc - 4:xc + 5]
        if (d > 25).all():
            rows.append((y, d.min()))
    groups = []
    for y, w in rows:
        if groups and y - groups[-1][-1][0] <= 2:
            groups[-1].append((y, w))
        else:
            groups.append([(y, w)])
    centres = [sum(y * w for y, w in grp) / sum(w for _, w in grp) for grp in groups]
    assert len(centres) == 2, centres
    return min(centres), max(centres)            # top cap (larger value), bottom cap


def main():
    img = load_image()
    data = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    rows = []
    for col, xc in BAR_X.items():
        v = np.array([float(r[f"{col}_published"]) for r in data])
        top_px = bar_top(img, xc)
        cap_hi_px, cap_lo_px = caps(img, xc)
        bar, hi, lo = value(top_px), value(cap_hi_px), value(cap_lo_px)
        rows.append({
            "panel": "4g", "column": col, "n_file": len(v), "n_reproduced": len(v),
            "bar_published": round(bar, 2), "file_mean": round(v.mean(), 3),
            "bar_minus_mean": round(bar - v.mean(), 2),
            "bar_equals_mean": abs(bar - v.mean()) <= TOL_MIN,
            "errbar_low_published": round(lo, 2), "errbar_high_published": round(hi, 2),
            "errbar_half_length": round((hi - lo) / 2, 2),
            "file_sd": round(v.std(ddof=1), 3),
            "errbar_equals_sd": abs((hi - lo) / 2 - v.std(ddof=1)) <= TOL_MIN, "file_sem": round(v.std(ddof=1) / np.sqrt(len(v)), 3),
            "file_min": int(v.min()), "file_max": int(v.max()),
            "tolerance_min": TOL_MIN,
        })
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    x0, y0, x1, y1 = CROP
    crop = img[y0:y1, x0:x1]
    n_eq = sum(r["bar_equals_mean"] for r in rows)
    n_sd = sum(r["errbar_equals_sd"] for r in rows)
    fig, axes = plt.subplots(1, 2, figsize=(2 * (x1 - x0) / 100, (y1 - y0) / 100 + 1.3), dpi=100)
    for ax in axes:
        ax.imshow(crop, extent=(x0 - 0.5, x1 - 0.5, y1 - 0.5, y0 - 0.5), interpolation="lanczos")   # pixel centres at integer indices
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.axis("off")
    axes[0].set_title("Fig. 4g as published", fontsize=11)
    ax = axes[1]
    recipe = {"KID_1": "draws\n4060-4209\nfloor(144\n+ 10u)", "KID_2": "draws\n2710-2859\nround(145\n+ 16u)",
              "KID_3": "draws\n4360-4509\nfloor(150\n+ 13u)", "KID_4": "draws\n4960-5109\nround(148\n+ 16u)"}
    for r in rows:
        xc = BAR_X[r["column"]] + 14         # drawn just right of the published error bar
        m, s = r["file_mean"], r["file_sd"]
        ax.plot([xc, xc], [y_px(m - s), y_px(m + s)], color="red", lw=1.6)
        for yy in (m - s, m + s):
            ax.plot([xc - 7, xc + 7], [y_px(yy), y_px(yy)], color="red", lw=1.6)
        ax.plot([BAR_X[r["column"]] - 38, BAR_X[r["column"]] + 38], [y_px(m), y_px(m)], color="red", lw=1.3,
                ls="--")
        ax.plot(xc, y_px(m), "o", mfc="white", mec="red", ms=7, mew=1.6)
        for yy in (r["file_min"], r["file_max"]):
            ax.plot(xc + 20, y_px(yy), marker="<", color="red", ms=5)
        ax.text(BAR_X[r["column"]], y_px(140.9), recipe[r["column"]], ha="center", va="bottom",
                fontsize=6, color="white", fontweight="bold", linespacing=1.0)
    if os.environ.get("CHECK_TICKS"):
        for t in range(140, 166, 5):
            ax.plot([1440, 1465], [y_px(t), y_px(t)], color="lime", lw=1)
    from matplotlib.lines import Line2D
    handles = [
        Line2D([], [], color="red", ls="--", lw=1.3, label="file mean (dashed line, open circle)"),
        Line2D([], [], color="red", marker="o", mfc="white", mec="red", lw=1.6,
               label="file mean ± SD (150 values per column)"),
        Line2D([], [], color="red", marker="<", ls="none", ms=5, label="file min and max"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=7.5, frameon=False,
               title="red: Figure_4g.csv, all 600 values reproduced by replay.py, recomputed", title_fontsize=7.5)
    ax.set_title(f"Fig. 4g: {n_eq} of 4 bar heights equal the file's column mean (±{TOL_MIN} min);\n"
                 f"{n_sd} of 4 error bars equal ±SD of the file's column", fontsize=10)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=150)
    for r in rows:
        print({k: (round(float(x), 3) if isinstance(x, np.floating) else x) for k, x in r.items()})
    print(f"wrote {OUT.relative_to(HERE)} and figure_comparison.csv")


if __name__ == "__main__":
    main()
