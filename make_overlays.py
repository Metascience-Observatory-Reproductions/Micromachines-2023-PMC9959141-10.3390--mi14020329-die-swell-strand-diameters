"""Overlay the generated values on Figure 9 of the article PDF (page 10).

Top: the figure as published. Bottom: the same crop with
  - a red ring around every marker that replay.py reproduces,
  - a black + at the generated value (drawn at the marker's own x position and the y position of the generated value),
  - a grey ring around every extracted marker that is not reproduced,
  - each reproduced group labelled with its draws and constants.
Writes overlays/figure_9_overlay.png. Needs PyMuPDF, NumPy and matplotlib. Run replay.py first: it writes compare.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--mi14020329.pdf"
DOTS = HERE / "Micromachines-2023-PMC9959141-10.3390--mi14020329-die-swell-strand-diameters.csv"
OUT = HERE / "overlays"
ZOOM = 6          # render scale, pixels per pt
RED = "#d62728"

LABELS = {        # (panel, series) -> label of the reproduced group
    ("a", "Dh/Ddie"): "draws 1560-1619\n1.5625 + 0.02841 u",
    ("a", "Dp/Ddie"): "movmean(Dh/Ddie, 2) - 0.01",
    ("b", "Dp/Ddie"): "draws 1440-1459\n1.57969 + 0.02232 u",
}


def main():
    OUT.mkdir(exist_ok=True)
    comp = {(r["panel"], r["series"], int(r["marker"])): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    ax_rows = list(csv.DictReader(open(HERE / "axes.csv")))
    cal = {}                                    # panel -> (a, b): y_pt = a + b * value, from the y-axis ticks
    for p in "ab":
        t = [(float(r["tick_label"]), float(r["tick_pt"])) for r in ax_rows if r["panel"] == p and r["axis"] == "y"]
        b, a = np.polyfit([v for v, _ in t], [y for _, y in t], 1)
        cal[p] = (a, b)
    pts = []
    for r in csv.DictReader(open(DOTS)):
        key = (r["panel"], r["series"], int(r["marker"]))
        c = comp.get(key)
        a, b = cal[r["panel"]]
        pts.append({"panel": r["panel"], "series": r["series"], "x": float(r["x_pt"]), "y": float(r["y_pt"]),
                    "ok": c is not None and abs(float(c["diff"])) <= 1e-5,
                    "y_gen": a + b * float(c["generated"]) if c is not None else None,
                    "diff": float(c["diff"]) if c is not None else None})

    doc = fitz.open(PDF)
    page = doc[9]
    xs, ys = [p["x"] for p in pts], [p["y"] for p in pts]
    clip = fitz.Rect(min(xs) - 40, 534, max(xs) + 32, 692)      # both panels with axes, labels, legend and insets
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    ok = [p for p in pts if p["ok"]]
    other = [p for p in pts if not p["ok"]]
    xy = lambda rows, k="y": ([r["x"] for r in rows], [r[k] for r in rows])

    w_in = 11.0
    h_in = w_in * clip.height / clip.width
    fig, axes = plt.subplots(2, 1, figsize=(w_in, 2 * h_in + 1.0), dpi=200)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 9 as published", fontsize=11)
    axes[1].set_title(f"Figure 9: {len(ok)} of {len(pts)} dots reproduced by MATLAB rng('default'); rand "
                      "(Mersenne Twister, seed 5489)", fontsize=11)
    ax = axes[1]
    ax.scatter(*xy(other), s=22, facecolors="none", edgecolors="0.5", linewidths=0.5)
    ax.scatter(*xy(ok), s=26, facecolors="none", edgecolors=RED, linewidths=0.6)
    ax.scatter(*xy(ok, "y_gen"), s=11, marker="+", color="black", linewidths=0.5)
    pos = {("a", "Dh/Ddie"): (0.30, 0.18), ("a", "Dp/Ddie"): (0.30, 0.04),
           ("b", "Dp/Ddie"): (0.95, 0.04)}                      # label anchors, as fractions of the plot box
    for (panel, series), label in LABELS.items():
        grp = [p for p in ok if (p["panel"], p["series"]) == (panel, series)]
        x0 = np.mean([p["x"] for p in grp])
        ytop = min(p["y"] for p in grp)
        ypos = {"a": {"Dh/Ddie": 556, "Dp/Ddie": 570}, "b": {"Dp/Ddie": 640}}[panel][series]
        ax.annotate(label, (x0, ypos), ha="center", va="center", fontsize=6.5, color=RED,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=RED, lw=0.5, alpha=0.95))
        ax.plot([x0, x0], [ypos + 6 if ypos < ytop else ypos - 6, ytop - 3.5], color=RED, lw=0.5, alpha=0.7)
    handles = [Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published dot, reproduced"),
               Line2D([], [], ls="", marker="+", color="black", label="generated value"),
               Line2D([], [], ls="", marker="o", mfc="none", mec="0.5", label="published dot, not reproduced")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8.5, frameon=False)
    fig.text(0.5, 0.045, f"largest |published - generated| in this figure: {max(abs(p['diff']) for p in ok):.1e} (Dh/Ddie units)",
             ha="center", fontsize=8, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.09, hspace=0.12)
    fig.savefig(OUT / "figure_9_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
