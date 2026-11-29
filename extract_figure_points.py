"""Read the plotted markers of Figure 9 (page 10) out of the article PDF and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as sources/10.3390--mi14020329.pdf
(open access, not redistributed with this repository). Writes

  axes.csv      the tick marks of both panels (PDF coordinate and tick label)
  <name>.csv    one row per plotted marker: panel, series, marker number, PDF x and y coordinates (pt),
                Length [mm] read off the x axis and the value read off the y axis (Dh/Ddie or Dp/Ddie)

How it works: every marker of Figure 9 is a filled circle (eight Bezier curves, 3.2 pt wide); its centre is
the centre of its bounding box. Markers are kept in the order in which the PDF draws them, which is the order
of the plotted data. A run of fewer than 5 consecutive markers of one colour is a legend key and is not
exported. Each panel's axes are calibrated separately from its tick marks (a short line next to a numeric
label): value = a + b * coordinate, by least squares; the largest tick residual is printed.

Run:  python extract_figure_points.py
"""
import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--mi14020329.pdf"
OUT = HERE / "Micromachines-2023-PMC9959141-10.3390--mi14020329-die-swell-strand-diameters.csv"
AXES = HERE / "axes.csv"
PAGE = 10                      # 1-based page of Figure 9
SPLIT_X = 370.0                # markers left of this x belong to panel (a), the others to panel (b)
SERIES = {"blue": "Dh/Ddie", "orange": "Dp/Ddie"}


def colour(fill):
    return "blue" if fill[2] > fill[0] else "orange"


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    words = page.get_text("words")
    markers, ticks_y, ticks_x = [], [], []
    for order, d in enumerate(page.get_drawings()):
        r, ops = d["rect"], [it[0] for it in d["items"]]
        if d.get("fill") and ops == ["c"] * 8 and 3.0 < r.width < 3.4:
            markers.append({"order": order, "x": (r.x0 + r.x1) / 2, "y": (r.y0 + r.y1) / 2,
                            "colour": colour(d["fill"])})
        elif ops == ["l"] and r.height == 0 and 1 < r.width < 2 and 500 < r.y0 < 700:     # y tick
            lab = [w[4] for w in words if abs((w[1] + w[3]) / 2 - r.y0) < 3 and r.x0 - 12 < w[2] < r.x0 + 1
                   and re.fullmatch(r"\d\.\d", w[4])]
            if lab:
                ticks_y.append((r.x0, r.y0, float(lab[0])))
        elif ops == ["l"] and r.width == 0 and 1 < r.height < 2 and r.y0 > 660:            # x tick
            lab = [w[4] for w in words if abs((w[0] + w[2]) / 2 - r.x0) < 4 and 0 < w[1] - r.y1 < 10
                   and re.fullmatch(r"\d(\.\d)?", w[4])]
            if lab:
                ticks_x.append((r.x0, float(lab[0])))
    # runs of consecutive drawing numbers with one colour (legend keys are runs of length 1)
    markers.sort(key=lambda m: m["order"])
    runs = [[markers[0]]]
    for a, b in zip(markers, markers[1:]):
        (runs[-1].append(b) if b["order"] == a["order"] + 1 and b["colour"] == a["colour"] else runs.append([b]))
    runs = [r for r in runs if len(r) >= 5]

    axes_rows, cal = [], {}
    for panel, sel in (("a", lambda x: x < SPLIT_X), ("b", lambda x: x >= SPLIT_X)):
        ty = sorted((y, v) for x0, y, v in ticks_y if sel(x0))
        tx = sorted((x, v) for x, v in ticks_x if sel(x))
        by, ay = np.polyfit([t[0] for t in ty], [t[1] for t in ty], 1)
        bx, ax = np.polyfit([t[0] for t in tx], [t[1] for t in tx], 1)
        cal[panel] = (ay, by, ax, bx)
        print(f"panel ({panel}): y {len(ty)} ticks, value = {ay:.6f} + {by:.8f} * y_pt, largest tick residual "
              f"{max(abs(ay + by * y - v) for y, v in ty):.2e}; x {len(tx)} ticks, Length = {ax:.6f} + {bx:.8f} * x_pt, "
              f"largest tick residual {max(abs(ax + bx * x - v) for x, v in tx):.2e}")
        for y, v in ty:
            axes_rows.append({"panel": panel, "axis": "y", "tick_pt": f"{y:.4f}", "tick_label": f"{v:g}"})
        for x, v in tx:
            axes_rows.append({"panel": panel, "axis": "x", "tick_pt": f"{x:.4f}", "tick_label": f"{v:g}"})

    rows = []
    for run in runs:
        panel = "a" if run[0]["x"] < SPLIT_X else "b"
        ay, by, ax, bx = cal[panel]
        for i, m in enumerate(run, 1):
            rows.append({"figure": "Figure 9", "panel": panel, "series": SERIES[m["colour"]], "marker": i,
                         "draw_order": m["order"], "x_pt": f"{m['x']:.4f}", "y_pt": f"{m['y']:.4f}",
                         "Length_mm": f"{ax + bx * m['x']:.5f}", "value": f"{ay + by * m['y']:.7f}"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(axes_rows[0]))
        w.writeheader()
        w.writerows(axes_rows)
    counts = {}
    for r in rows:
        counts[(r["panel"], r["series"])] = counts.get((r["panel"], r["series"]), 0) + 1
    print(f"wrote {OUT.name}: {len(rows)} markers, {counts}; wrote {AXES.name}")


if __name__ == "__main__":
    main()
