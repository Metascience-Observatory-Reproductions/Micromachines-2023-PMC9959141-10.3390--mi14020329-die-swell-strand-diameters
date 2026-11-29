"""Regenerate 140 plotted values of Figure 9 from the Mersenne Twister seeded with 5489 (MATLAB's default).

Paper: "Experimental and Numerical Investigation of the Die Swell in 3D Printing Processes",
Micromachines 14(2), 329, 2023. https://doi.org/10.3390/mi14020329

The values are the heights of the markers of Figure 9 (normalised strand diameters Dh/Ddie and Dp/Ddie against
the length of the cropped image), read from the vector graphics of the article PDF by extract_figure_points.py
and written to the CSV next to this script. This script regenerates them with NumPy only. MATLAB's rand() doubles
are bit-identical to NumPy's RandomState(5489).random_sample(), so in MATLAB this is

    rng('default');                         % Mersenne Twister, seed 5489
    u = rand(1620, 1);                      % uniform draws, numbered 0..1619 below
    Dh_a = 1.5625  + (1.59091 - 1.5625)  * u(1561:1620)       % panel (a), blue, markers 1-60
    Dp_a = movmean(Dh_a, 2) - 0.01                            % panel (a), red, markers 1-60
    Dp_b = 1.57969 + (1.60201 - 1.57969) * u(1441:1460)       % panel (b), red, markers 1-20

and every marker is compared with the generated value. A marker position in a PDF has no printed digits:
its coordinates are stored as 32-bit floats (about 0.00006 pt near y = 590) and the axis tick marks themselves
are unevenly spaced by up to 0.0004 pt. The comparison therefore uses a tolerance of TOL = 1e-5 in axis units
(0.002 pt; the marker is 3.2 pt wide) instead of a printed rounding step.

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Micromachines-2023-PMC9959141-10.3390--mi14020329-die-swell-strand-diameters.csv"
TOL = 1e-5                      # axis units (Dh/Ddie); see the docstring
SEED = 5489


def generate():
    """The generated values of Figure 9, keyed by (panel, series, marker number starting at 1)."""
    u = np.random.RandomState(SEED).random_sample(1620)          # MATLAB: rng('default'); rand(1620,1)
    out = {}
    dh_a = 1.5625 + (1.59091 - 1.5625) * u[1560:1620]            # draws 1560-1619
    dp_a = dh_a.copy()                                           # movmean(dh_a, 2): mean of a value and its predecessor
    dp_a[1:] = (dh_a[1:] + dh_a[:-1]) / 2
    dp_a = dp_a - 0.01
    dp_b = 1.57969 + (1.60201 - 1.57969) * u[1440:1460]          # draws 1440-1459
    for series, panel, vals, draws in (("Dh/Ddie", "a", dh_a, "1560-1619"),
                                       ("Dp/Ddie", "a", dp_a, "1560-1619 (movmean of Dh/Ddie, minus 0.01)"),
                                       ("Dp/Ddie", "b", dp_b, "1440-1459")):
        for i, v in enumerate(vals, 1):
            out[(panel, series, i)] = (float(v), draws)
    return out


def main():
    gen = generate()
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    out, ok, worst = [], 0, 0.0
    per = {}
    for r in rows:
        key = (r["panel"], r["series"], int(r["marker"]))
        if key not in gen:
            continue                                             # markers this recipe does not claim
        pub, (g, draws) = float(r["value"]), gen[key]
        d = pub - g
        hit = abs(d) <= TOL
        ok += hit
        worst = max(worst, abs(d))
        t = per.setdefault((r["panel"], r["series"]), [0, 0])
        t[0] += hit
        t[1] += 1
        out.append({"panel": r["panel"], "series": r["series"], "marker": r["marker"], "Length_mm": r["Length_mm"],
                    "published": repr(pub), "generated": repr(g), "diff": f"{d:.2e}" if d != 0 else "0"})
    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for (panel, series), (a, b) in sorted(per.items()):
        print(f"Figure 9({panel}) {series}: {a} of {b} markers within {TOL:g}")
    n = len(out)
    assert n == len(gen), (n, len(gen))
    print(f"{ok} of {n} plotted values reproduced by RandomState(5489) within {TOL:g} (largest |published - generated| = {worst:.2e})")
    sys.exit(0 if ok == n else 1)


if __name__ == "__main__":
    main()
