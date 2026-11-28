"""Read the plotted marks of Figure 2 (page 10) out of the article PDF and convert them to axis units.

Needs PyMuPDF and the article PDF saved as sources/10.3390--s20082173.pdf (open access, not
redistributed with this repository). Writes

  axes.csv        tick marks of every panel axis: PDF coordinate (pt) and tick label
  <name>.csv      one row per plotted mark: panel, class (colour), marker, draw order, PDF x and y (pt),
                  the sample number read off the x axis and the value read off the y axis

Figure 2 has six MATLAB scatter panels in two rows: (a) Mean (dBm), (b) Skewness, (c) Rician K factor
in the top row, and (d), (e), (f) the same three features in the bottom row, where a cross marks a
detection error of the hypothesis testing classifier and a dot a correct detection. Every mark is a
small filled circle (four Bezier curves, 1.17 pt wide) or a cross (two line segments, 1.22 pt wide).
Each dot is drawn twice (a 1.17 pt and a 1.61 pt copy); only the 1.17 pt copy is read here. Blue marks
are "Obstructed link", orange marks "Unobstructed link" (legend of the panels). The one mark per colour
and panel that sits inside the legend box is a legend key and is not exported.
Marks are kept in the order in which the PDF draws them, which is the order of the plotted data.
Axes: each tick mark is a short stroke next to its numeric label; value = a + b * coordinate is fitted by
least squares over the ticks of the axis (the largest residual is printed).

Run:  python extract_figure_points.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s20082173.pdf"
OUT = HERE / "Sensors-2020-PMC7218744-10.3390--s20082173-rss-feature-scatter.csv"
AXES = HERE / "axes.csv"
PAGE = 10
BLUE, ORANGE = (0.0, 0.45, 0.74), (0.85, 0.32, 0.1)
CLASS = {BLUE: "Obstructed link", ORANGE: "Unobstructed link"}
# panel -> (row, column, feature, y axis label)
PANELS = {"a": (0, 0, "Mean", "Mean(dBm)"), "b": (0, 1, "Skewness", "Skewness"),
          "c": (0, 2, "Rician K factor", "Rician K factor"),
          "d": (1, 0, "Mean", "Mean(dBm)"), "e": (1, 1, "Skewness", "Skewness"),
          "f": (1, 2, "Rician K factor", "Rician K factor")}
COL_BOUNDS = (237.0, 365.0)     # x (pt) separating the panel columns
ROW_BOUND = 200.0               # y (pt) separating the panel rows


def rgb(c):
    return tuple(round(float(v), 2) for v in c)


def panel_of(x, y):
    col = int(x > COL_BOUNDS[0]) + int(x > COL_BOUNDS[1])
    row = int(y > ROW_BOUND)
    return next(k for k, v in PANELS.items() if v[:2] == (row, col))


def marks_and_ticks(page):
    marks, hticks, vticks = [], [], []
    order = 0
    for d in page.get_drawings(extended=True):
        if d.get("type") in ("clip", "group"):
            continue
        order += 1
        r, ops = d["rect"], [it[0] for it in d["items"]]
        if d["type"] == "f" and ops == ["c"] * 4 and abs(r.width - 1.17) < 0.02 and rgb(d["fill"]) in CLASS:
            marks.append({"order": order, "marker": "dot", "x": (r.x0 + r.x1) / 2, "y": (r.y0 + r.y1) / 2,
                          "color": rgb(d["fill"])})
        elif d["type"] == "s" and ops == ["l", "l"] and abs(r.width - 1.22) < 0.03 and rgb(d["color"]) in CLASS:
            marks.append({"order": order, "marker": "cross", "x": (r.x0 + r.x1) / 2, "y": (r.y0 + r.y1) / 2,
                          "color": rgb(d["color"])})
        elif d["type"] == "s" and ops == ["l"] and r.height == 0 and 0.9 < r.width < 2.6:
            hticks.append((r.x0, r.y0))          # tick of a y axis: (x, y)
        elif d["type"] == "s" and ops == ["l"] and r.width == 0 and 0.9 < r.height < 2.6:
            vticks.append((r.x0, r.y0))          # tick of an x axis
    return marks, hticks, vticks


def fit_axes(page, hticks, vticks):
    """Linear calibration (value = a + b * pt) of the y axis and the x axis of each panel.

    The tick marks of an axis, sorted along the axis, are paired in order with the numeric labels
    printed beside them (the counts must agree)."""
    words = [w for w in page.get_text("words") if re.fullmatch(r"-?\d+(\.\d+)?", w[4])]
    cal, rows = {}, []
    for key, (row, col, _, _) in PANELS.items():
        def in_panel(x, y):
            return int(y > ROW_BOUND) == row and int(x > COL_BOUNDS[0]) + int(x > COL_BOUNDS[1]) == col
        ty = sorted(t for t in hticks if in_panel(*t))               # y axis ticks: (x, y)
        tx = sorted(t for t in vticks if in_panel(*t))               # x axis ticks: (x, y)
        axis_x = float(np.median([t[0] for t in ty]))
        axis_y = float(np.median([t[1] for t in tx]))
        ty = [t for t in ty if abs(t[0] - axis_x) < 0.3]          # drop strokes of the legend box
        tx = [t for t in tx if abs(t[1] - axis_y) < 0.3]
        ly = sorted((w for w in words if 0 < axis_x - w[2] < 8 and in_panel(axis_x, (w[1] + w[3]) / 2)
                     and min(t[1] for t in ty) - 3 < (w[1] + w[3]) / 2 < max(t[1] for t in ty) + 3),
                    key=lambda w: (w[1] + w[3]) / 2)
        lx = sorted((w for w in words if 0 < w[1] - axis_y < 8 and in_panel((w[0] + w[2]) / 2, axis_y)
                     and min(t[0] for t in tx) - 4 < (w[0] + w[2]) / 2 < max(t[0] for t in tx) + 4),
                    key=lambda w: (w[0] + w[2]) / 2)
        for name, ticks, labels, k in (("y", ty, ly, 1), ("x", tx, lx, 0)):
            assert len(ticks) == len(labels), (key, name, len(ticks), len(labels))
            c = np.array([t[k] for t in ticks])
            v = np.array([float(w[4]) for w in labels])
            b, a = np.polyfit(c, v, 1)
            cal[(key, name)] = (a, b)
            print(f"panel ({key}) {name} axis: {len(c)} ticks, value = {a:.5f} + {b:.6f} * pt, "
                  f"largest tick residual {np.abs(a + b * c - v).max():.4f}")
            for cc, vv in zip(c, v):
                rows.append({"panel": key, "axis": name, "tick_pt": f"{cc:.3f}", "tick_label": f"{vv:g}"})
    return cal, rows


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    marks, hticks, vticks = marks_and_ticks(page)
    cal, axes_rows = fit_axes(page, hticks, vticks)
    out = []
    for m in marks:
        m["panel"] = panel_of(m["x"], m["y"])
    for key in PANELS:
        ax, bx = cal[(key, "x")]
        ay, by = cal[(key, "y")]
        ms = sorted([m for m in marks if m["panel"] == key], key=lambda m: m["order"])
        # a legend key is a mark off the sample grid (every plotted mark sits on a whole sample number)
        legend = [m for m in ms if abs(ax + bx * m["x"] - round(ax + bx * m["x"])) > 0.02]
        if key in "abc":        # top row: one mark per colour and sample, so a repeat drawn later is a legend key
            seen = set()
            for m in ms:
                tag = (m["color"], round(ax + bx * m["x"]))
                if tag in seen and m not in legend:
                    legend.append(m)
                seen.add(tag)
        for m in ms:
            if m in legend:
                continue
            out.append({"panel": key, "feature": PANELS[key][2], "class": CLASS[m["color"]],
                        "marker": m["marker"], "draw_order": m["order"],
                        "x_pt": f"{m['x']:.4f}", "y_pt": f"{m['y']:.4f}",
                        "sample": int(round(ax + bx * m["x"])), "value": f"{ay + by * m['y']:.5f}"})
        n = len(ms) - len(legend)
        print(f"panel ({key}): {n} marks ({sum(m['marker'] == 'dot' for m in ms if m not in legend)} dots), "
              f"{len(legend)} legend keys set aside")
    out.sort(key=lambda r: ("abcdef".index(r["panel"]), int(r["draw_order"])))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(axes_rows[0]))
        w.writeheader()
        w.writerows(axes_rows)
    print(f"wrote {OUT.name}: {len(out)} marks; wrote {AXES.name}")


if __name__ == "__main__":
    main()
