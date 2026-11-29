"""Consistency checks on the plotted values of Figure 9 that need no random-number generator, plus the searches
that support the "Not explained" section. Run:  python checks.py   (needs numpy; PyMuPDF for checks 8 and 9)

Values are read from the points CSV written by extract_figure_points.py (value = Dh/Ddie or Dp/Ddie).
"""
import csv
import re
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as windows

HERE = Path(__file__).resolve().parent
DATA = HERE / "Micromachines-2023-PMC9959141-10.3390--mi14020329-die-swell-strand-diameters.csv"
PDF = HERE / "sources" / "10.3390--mi14020329.pdf"
rows = list(csv.DictReader(open(DATA, encoding="utf-8")))


def col(panel, series):
    return np.array([float(r["value"]) for r in rows if r["panel"] == panel and r["series"] == series])


a_h, a_p, b_h, b_p = col("a", "Dh/Ddie"), col("a", "Dp/Ddie"), col("b", "Dh/Ddie"), col("b", "Dp/Ddie")
x = lambda panel, series: np.array([float(r["Length_mm"]) for r in rows if r["panel"] == panel and r["series"] == series])
u = np.random.RandomState(5489).random_sample(1620)              # MATLAB rng('default'); rand(1620,1)

print("1. Markers per series: (a) Dh %d, Dp %d; (b) Dh %d, Dp %d" % (len(a_h), len(a_p), len(b_h), len(b_p)))
print("   Length steps (mm), all series: min %.5f, max %.5f; first Length (a) %.5f, (b) Dh %.5f / Dp %.5f"
      % (min(np.diff(x(p, s)).min() for p, s in (("a", "Dh/Ddie"), ("a", "Dp/Ddie"), ("b", "Dp/Ddie"))),
         max(np.diff(x(p, s)).max() for p, s in (("a", "Dh/Ddie"), ("a", "Dp/Ddie"), ("b", "Dp/Ddie"))),
         x("a", "Dh/Ddie")[0], x("b", "Dh/Ddie")[0], x("b", "Dp/Ddie")[0]))

# 2. Panel (a): the red series is a two-point moving mean of the blue series, shifted down by 0.01 (no generator needed)
mm = np.r_[a_h[0], (a_h[1:] + a_h[:-1]) / 2]
d = a_p - mm
print("2. Panel (a): Dp/Ddie - movmean(Dh/Ddie, 2) over 60 markers: mean %.6f, SD %.1e, largest |deviation from -0.01| %.1e"
      % (d.mean(), d.std(), np.abs(d + 0.01).max()))
print("   (first marker: Dp - Dh = %.6f; the same difference over the 59 later markers varies by SD %.4f)"
      % (a_p[0] - a_h[0], (a_p - a_h)[1:].std()))

# 3. Panel (b), red: markers 21-60 against the draws that continue the block (1460-1499)
base = 1.57969 + (1.60201 - 1.57969) * u[1440:1500]
r = b_p - base
print("3. Panel (b) Dp/Ddie minus the generated draws 1440-1499 (same constants as markers 1-20): markers 1-20 max |diff| %.1e;"
      % np.abs(r[:20]).max())
print("   markers 21-60: diff runs smoothly from %.5f to a minimum of %.5f (marker %d) and back to %.5f; max |diff| %.5f"
      % (r[20], r[20:].min(), 21 + int(np.argmin(r[20:])), r[-1], np.abs(r[20:]).max()))
tail = b_p[20:]
t = (tail - tail.mean()) / tail.std()
w = windows(u, 40)
c = ((w - w.mean(1, keepdims=True)) / w.std(1, keepdims=True)) @ t / 40
print("   markers 21-60 correlate with the draws starting at 1460: r = %.3f (1 = exact line, not reproduced at printed precision)"
      % c[1460])

# 4. Panel (b), blue: quantised, monotone ramp
steps = np.unique(np.round(np.diff(b_h), 4))
print("4. Panel (b) Dh/Ddie: successive differences take the values %s; %d of %d differences are zero; it rises from %.4f to %.4f"
      % (steps.tolist(), int((np.abs(np.diff(b_h)) < 1e-4).sum()), len(b_h) - 1, b_h[0], b_h[-1]))
big = np.random.RandomState(5489).random_sample(30000)
w = windows(big, len(b_h))
best = 0.0
for deg in (1, 3):
    v = b_h - np.polyval(np.polyfit(np.arange(len(b_h)), b_h, deg), np.arange(len(b_h)))
    cc = ((w - w.mean(1, keepdims=True)) / w.std(1, keepdims=True)) @ ((v - v.mean()) / v.std()) / len(b_h)
    best = max(best, np.abs(cc).max())
print("   after removing a line or a cubic, its best correlation with any 59 consecutive draws of the first 30000 is %.2f (chance level)"
      % best)

# 5. Stream layout implied by the three reproduced blocks
print("5. Draws 1440-1459 -> panel (b) Dp markers 1-20; 1460-1499 -> panel (b) Dp markers 21-60 (with the smooth offset of check 3);")
print("   1500-1559 (60 draws) -> not matched to any plotted series; 1560-1619 -> panel (a) Dh (and, through the moving mean, Dp).")
print("   1440 = 24 x 60: the first 1440 draws precede a series of 60 markers, if blocks of 60 were drawn one after another.")

# 6. Range of each series
for name, v in (("(a) Dh", a_h), ("(a) Dp", a_p), ("(b) Dh", b_h), ("(b) Dp", b_p)):
    print("6. Panel %s: mean %.4f, SD %.4f, min %.4f, max %.4f" % (name, v.mean(), v.std(ddof=1), v.min(), v.max()))

# 7. Alternative reading of the constants
print("7. The fitted constants are also 1.5625 * (1 + u/55) for panel (a) Dh (max |diff| %.1e) and 1.5625 * (1.011 + u/70) for"
      % np.abs(a_h - 1.5625 * (1 + u[1560:1620] / 55)).max())
print("   panel (b) Dp markers 1-20 (max |diff| %.1e)." % np.abs(b_p[:20] - 1.5625 * (1.011 + u[1440:1460] / 70)).max())

if PDF.exists():
    import fitz
    doc = fitz.open(str(PDF))
    page = doc[10]                                               # page 11: Figure 10, 192 markers per series
    words = page.get_text("words")
    ys, mk = [], []
    for order, dr in enumerate(page.get_drawings()):
        rc, ops = dr["rect"], [it[0] for it in dr["items"]]
        if dr.get("fill") and ops == ["c"] * 4 and 2.5 < rc.width < 3.3 and rc.y0 > 150:
            mk.append((order, "blue" if dr["fill"][2] > dr["fill"][0] else "orange", (rc.y0 + rc.y1) / 2))
        elif ops == ["l"] and rc.height == 0 and 1 < rc.width < 6:
            lab = [wd[4] for wd in words if abs((wd[1] + wd[3]) / 2 - rc.y0) < 3 and rc.x0 - 14 < wd[2] < rc.x0 + 1
                   and re.fullmatch(r"\d\.\d", wd[4])]
            if lab:
                ys.append((rc.y0, float(lab[0])))
    ys = sorted(set(ys))
    bco, aco = np.polyfit([p[0] for p in ys], [p[1] for p in ys], 1)
    runs = [[mk[0]]]                      # runs of consecutive drawings of one colour; the two legend keys are runs of 1
    for p, q in zip(mk, mk[1:]):
        (runs[-1].append(q) if q[0] == p[0] + 1 and q[1] == p[1] else runs.append([q]))
    f10 = {run[0][1]: aco + bco * np.array([m[2] for m in run]) for run in runs if len(run) >= 5}
    print("8. Figure 10 (page 11, time series, 'each point ... is the average ... over the length of the cropped image (as shown in Figure 9)'):")
    for k, name in (("blue", "Dh/Ddie"), ("orange", "Dp/Ddie")):
        v = f10[k]
        print("   %s: %d markers, mean %.4f, min %.4f, max %.4f" % (name, len(v), v.mean(), v.min(), v.max()))
    print("   Figure 9 series means: (a) Dh %.4f, Dp %.4f; (b) Dh %.4f, Dp %.4f"
          % (a_h.mean(), a_p.mean(), b_h.mean(), b_p.mean()))
    print("   Figure 9 Dp means (a) %.4f and (b) %.4f lie above the largest Dp/Ddie of Figure 10 (%.4f)"
          % (a_p.mean(), b_p.mean(), f10["orange"].max()))
    # 9. any run of 16 consecutive Figure 10 markers equal to an affine image of consecutive draws of the first 30000
    nrm = np.random.RandomState(5489).standard_normal(30000)
    best = 0.0
    for stream in (big, nrm):
        w = windows(stream, 16)
        wn = (w - w.mean(1, keepdims=True)) / w.std(1, keepdims=True)
        for v in f10.values():
            for st in range(0, len(v) - 15):
                seg = v[st:st + 16]
                if seg.std() < 1e-9:
                    continue
                best = max(best, np.abs(wn @ ((seg - seg.mean()) / seg.std()) / 16).max())
    print("9. Figure 10: best correlation of any 16 consecutive markers (either series) with 16 consecutive uniform or normal draws "
          "of RandomState(5489), first 30000 draws: %.3f (a reproduced run of 16 reaches 0.9999; this is the level of two smooth trends)" % best)
else:
    print("8-9. sources/%s missing: Figure 10 checks skipped" % PDF.name)
