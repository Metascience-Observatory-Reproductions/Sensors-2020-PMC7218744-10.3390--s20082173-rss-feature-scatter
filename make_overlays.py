"""Overlay the generated values on Figure 2 of the article PDF (page 10).

Left: the figure as published.  Right: the same figure with
  - a red ring around every plotted mark that replay.py reproduces (panels a, b, d, e),
  - a black + at the generated value, drawn at the mark's own sample position (x) and at the position
    of the generated value on the y axis (converted with the panel's own tick marks),
  - a grey ring around every mark that is not reproduced (panels c and f, Rician K factor),
  - each reproduced series labelled with its stream positions and constants.

Writes overlays/figure_2_overlay.png.  Needs PyMuPDF, NumPy and matplotlib; reads sources/10.3390--s20082173.pdf,
the points CSV, axes.csv and compare.csv (run extract_figure_points.py and replay.py first).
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
PDF = HERE / "sources" / "10.3390--s20082173.pdf"
POINTS = HERE / "Sensors-2020-PMC7218744-10.3390--s20082173-rss-feature-scatter.csv"
OUT = HERE / "overlays"
ZOOM = 6          # render scale (pixels per pt)
PAGE = 10
RED = "#d62728"

LABELS = {        # (panel, series) -> label
    ("a", "unobstructed"): "unobstructed: draws 0-799, -50 + 4.5 z, floor -60",
    ("a", "obstructed"): "obstructed: draws 800-1599, -61.5 + 8 z, cap -45",
    ("b", "unobstructed"): "unobstructed: draws 3166-3965, -0.77333 + 0.26667 z (+2 at 15)",
    ("b", "obstructed"): "obstructed: draws 3966-4765, 0.66667 z",
}


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    cmp_ = {(r["panel"], r["draw_order"]): r for r in csv.DictReader(open(HERE / "compare.csv", newline=""))}
    marks = []
    for r in csv.DictReader(open(POINTS, newline="")):
        c = cmp_.get((r["panel"], r["draw_order"]))
        m = {"panel": r["panel"], "x": float(r["x_pt"]), "y": float(r["y_pt"]), "ok": False}
        if c is not None:
            m.update(series=c["series"], gen=float(c["generated"]), diff=float(c["published"]) - float(c["generated"]),
                     ok=abs(float(c["published"]) - float(c["generated"])) <= float(c["tolerance"]))
        marks.append(m)
    # position (pt) of a value on the y axis of each panel, from its tick marks
    ticks = {}
    for r in csv.DictReader(open(HERE / "axes.csv", newline="")):
        if r["axis"] == "y":
            ticks.setdefault(r["panel"], []).append((float(r["tick_label"]), float(r["tick_pt"])))
    cal = {k: np.polyfit([a for a, _ in v], [b for _, b in v], 1) for k, v in ticks.items()}
    for m in marks:
        if m["ok"]:
            m["y_gen"] = cal[m["panel"]][0] * m["gen"] + cal[m["panel"]][1]

    page = fitz.open(PDF)[PAGE - 1]
    xs, ys = [m["x"] for m in marks], [m["y"] for m in marks]
    clip = fitz.Rect(min(xs) - 24, min(ys) - 26, max(xs) + 8, max(ys) + 48)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    ok = [m for m in marks if m["ok"]]
    rest = [m for m in marks if not m["ok"]]
    w_in = 6.4
    h_in = w_in * clip.height / clip.width + 0.9
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=125)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 2 as published", fontsize=10)
    axes[1].set_title(f"Figure 2: {len(ok)} of {len(marks)} marks reproduced by MATLAB randn(), rng('default')",
                      fontsize=10)
    ax = axes[1]
    xy = lambda rows, k="y": ([m["x"] for m in rows], [m[k] for m in rows])
    ax.scatter(*xy(rest), s=5, facecolors="none", edgecolors="0.5", linewidths=0.25)
    ax.scatter(*xy(ok), s=6, facecolors="none", edgecolors=RED, linewidths=0.25)
    ax.scatter(*xy(ok, "y_gen"), s=3, marker="+", color="black", linewidths=0.25)
    # labels: each reproduced series above its top-row panel (panels d and e redraw the same values)
    for panel in "ab":
        pm = [m for m in marks if m["panel"] == panel]
        x0, x1 = min(m["x"] for m in pm), max(m["x"] for m in pm)
        lines = [LABELS[(panel, "unobstructed")], LABELS[(panel, "obstructed")]]
        ax.text((x0 + x1) / 2, min(m["y"] for m in pm) - 3, "\n".join(lines), ha="center", va="bottom",
                fontsize=3.3, color=RED, linespacing=1.15,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=RED, lw=0.3, alpha=0.95))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published mark, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.5", label="published mark, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    worst = max(abs(m["diff"]) for m in ok)
    fig.text(0.5, 0.045, f"largest |published - generated| in the reproduced marks: {worst:.1e} "
             "(dBm in Mean panels)  |  panels (d), (e) redraw the values of (a), (b)", ha="center", fontsize=7, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_2_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
