"""Consistency checks for the reproduction of Figure 2 of Li et al. (Sensors 20(8): 2173, 2020).

Needs numpy, the points CSV, axes.csv and compare.csv (written by replay.py).  No generator is needed
except for checks 3 and 4, which import replay.py's MATLAB randn.  Run:  python checks.py
"""

import csv
import collections
from pathlib import Path

import numpy as np

import replay

HERE = Path(__file__).resolve().parent
pts = replay.read_points()
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", newline="", encoding="utf-8")))
axes = list(csv.DictReader(open(HERE / "axes.csv", newline="", encoding="utf-8")))
PANELS = "abcdef"


def val(p):
    return float(p["value"])


def grp(panel, cls):
    rr = sorted((p for p in pts if p["panel"] == panel and p["class"] == cls), key=lambda p: int(p["draw_order"]))
    return np.array([val(p) for p in rr])


print("1. Extraction (extract_figure_points.py)")
print("   marks per panel:", {k: sum(p["panel"] == k for p in pts) for k in PANELS})
once = all(collections.Counter(int(p["sample"]) for p in pts if p["panel"] == k) == collections.Counter(
    {s: 2 for s in range(1, 801)}) for k in PANELS)
print("   every panel has exactly two marks at each sample number 1..800:", once)
for k in PANELS:
    for ax in "xy":
        t = [(float(r["tick_pt"]), float(r["tick_label"])) for r in axes if r["panel"] == k and r["axis"] == ax]
        c, v = np.array([a for a, _ in t]), np.array([b for _, b in t])
        b1, a1 = np.polyfit(c, v, 1)
        print(f"   panel ({k}) {ax} axis: {len(t)} ticks, largest tick residual {np.abs(a1 + b1 * c - v).max():.4f}"
              f" ({np.abs((a1 + b1 * c - v) / b1).max():.3f} pt)")

print("   drawing order = sample order in the top panels:",
      all(np.all(np.diff([int(p["sample"]) for p in sorted((p for p in pts if p["panel"] == k and p["class"] == c),
                                                            key=lambda p: int(p["draw_order"]))]) > 0)
          for k in "abc" for c in ("Obstructed link", "Unobstructed link")))
print("2. Detection accuracy printed in the panels of Figure 2 (d)-(f), recomputed from the marks")
printed = {"d": 83.3, "e": 81.9, "f": 78.6}
for k, pr in printed.items():
    dots = sum(p["marker"] == "dot" for p in pts if p["panel"] == k)
    crosses = sum(p["marker"] == "cross" for p in pts if p["panel"] == k)
    print(f"   panel ({k}): {dots} dots, {crosses} crosses -> {100 * dots / (dots + crosses):.1f}% dots "
          f"(printed: {pr}%)")

print("3. Constants, and the reproduction is not a loose fit: shifted stream positions")
z = replay.matlab_randn(8000)
gen = replay.generate(z)
top = {"a": "Mean", "b": "Skewness"}
for (feat, name, cls, off, a, b, rule) in replay.SERIES:
    panel = "a" if feat == "Mean" else "b"
    y = grp(panel, cls)
    slope = np.polyfit([float(p["y_pt"]) for p in pts if p["panel"] == panel], [val(p) for p in pts if p["panel"] == panel], 1)[0]
    tol = replay.TOL_PT * abs(slope)
    hits = {}
    for shift in range(-60, 61):
        o = off + shift
        if o < 0:
            continue
        g = a + b * z[o:o + 800]
        hits[shift] = int((np.abs(y - g) <= tol).sum())
    wrong = max(v for s, v in hits.items() if s != 0)
    print(f"   {feat} {name}: {hits[0]} of 800 values within tolerance at stream position {off}; "
          f"at the other 120 positions within 60 draws at most {wrong} do")

print("   unconstrained fits (axis units) of the unflagged draws, value = a + b z:")
for (feat, name, cls, off, a, b, rule) in replay.SERIES:
    panel = "a" if feat == "Mean" else "b"
    y = grp(panel, cls)
    zz = z[off:off + 800]
    keep = np.ones(800, bool)
    if rule.startswith("floor"):
        keep = y > -59.999
    elif rule.startswith("cap"):
        keep = y < -45.001
    elif rule == "plus 2":
        keep[4:705:50] = False
    bb, aa = np.polyfit(zz[keep], y[keep], 1)
    print(f"   {feat} {name}: {aa:.7f} + {bb:.7f} z   (a / b = {aa / bb:.5f}; 4/15 = {4 / 15:.7f}, 2/3 = {2 / 3:.7f})")
print("4. Panels c and f (Rician K factor): no window of the seed-5489 stream fits (panels a and b shown for reference)")


def best_r(y, zz):
    n = len(y)
    yc = (y - y.mean()) / y.std()
    cs = np.concatenate([[0], np.cumsum(zz)])
    cs2 = np.concatenate([[0], np.cumsum(zz ** 2)])
    L = len(zz) - n + 1
    dot = np.correlate(zz, yc, "valid")
    m = (cs[n:n + L] - cs[:L]) / n
    v = (cs2[n:n + L] - cs2[:L]) / n - m ** 2
    r = dot / n / np.sqrt(v)
    i = int(np.argmax(np.abs(r)))
    return i, float(r[i])


for panel in "abc":
    for cls in ("Unobstructed link", "Obstructed link"):
        y = grp(panel, cls)
        i, r = best_r(y, z)
        print(f"   panel ({panel}) {cls}: best window |r| = {abs(r):.4f} at draw {i} (draws 0-7999)")
print("   (the screen of panel c's 1,600 values against every seed of the index found no match: screen/panel_c)")

print("5. Values held at a bound (panel a, Mean in dBm)")
for feat, name, cls, off, a, b, rule in replay.SERIES[:2]:
    y = grp("a", cls)
    bound = -60.0 if name == "unobstructed" else -45.0
    held = np.abs(y - bound) < 0.001
    raw = a + b * z[off:off + 800]
    beyond = raw < bound if name == "unobstructed" else raw > bound
    print(f"   {name}: {int(held.sum())} dots at {bound} dBm; {int(beyond.sum())} draws would fall beyond it "
          f"(same dots: {bool((held == beyond).all())}); next value inside the bound: "
          f"{(y[~held].min() if name == 'unobstructed' else y[~held].max()):.3f}")
print("   skewness, unobstructed: the 15 values plus 2 are samples", list(range(5, 706, 50)),
      "- sample 755 (the next in the pattern) is not shifted:",
      abs(grp("b", "Unobstructed link")[754] - (-0.77333 + 0.26667 * z[3166 + 754])) < 1e-4)

print("6. Panels d-f redraw the values of panels a-c")
for t, b in (("a", "d"), ("b", "e"), ("c", "f")):
    worst = 0.0
    for s in range(1, 801):
        tv = sorted(val(p) for p in pts if p["panel"] == t and int(p["sample"]) == s)
        bv = sorted(val(p) for p in pts if p["panel"] == b and int(p["sample"]) == s)
        worst = max(worst, max(abs(np.array(tv) - np.array(bv))))
    print(f"   panel ({t}) vs ({b}): the two values at every sample number agree within {worst:.1e}")

print("7. Colour and marker of panels d and e against the generated series")
for panel in "de":
    rr = [r for r in cmp_rows if r["panel"] == panel]
    pp = {p["draw_order"]: p for p in pts if p["panel"] == panel}
    cross_iff = sum((r["marker"] == "cross") == (pp[r["draw_order"]]["class"].split()[0].lower()
                                                 != r["series"]) for r in rr)
    vals = np.array([float(r["published"]) for r in rr])
    col = np.array([pp[r["draw_order"]]["class"] == "Unobstructed link" for r in rr])
    best = max((max(np.mean((vals > t) == col), np.mean((vals < t) == col)), t) for t in np.unique(vals))
    print(f"   panel ({panel}): a cross marks exactly the colour that differs from the generating series "
          f"in {cross_iff} of {len(rr)} marks; one threshold on the value gives the colour of "
          f"{100 * best[0]:.1f}% of the marks (threshold {best[1]:.3f})")

print("8. Claims of the paper")
print("   'The final sample set is 1600 groups (800 groups with obstacles)': the figure has 800 samples of each class,"
      f" {sum(p['panel'] == 'a' for p in pts)} marks per panel")
