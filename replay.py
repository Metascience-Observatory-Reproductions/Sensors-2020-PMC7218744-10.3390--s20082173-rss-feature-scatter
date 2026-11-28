"""Regenerate the plotted values of Figure 2 (panels a, b, d, e) of Li et al., "A Rescue-Assistance
Navigation Method by Using the Underground Location of WSN after Disasters", Sensors 20(8): 2173 (2020),
https://doi.org/10.3390/s20082173, from MATLAB's default random stream.

The values are the heights of the dots and crosses of Figure 2 (page 10 of the article PDF: Mean in dBm and
Skewness of the "Obstructed link" and "Unobstructed link" RSS sample groups), read from the vector
graphics by extract_figure_points.py and written to the CSV next to this script.  This script
regenerates them with NumPy only:

    rng('default'); z = randn(4766, 1);                     % MATLAB, Mersenne Twister seed 5489
    Mean, unobstructed   = max(-50 + 4.5 * z(1:800), -60)           % draws    0 ..  799 (0-based)
    Mean, obstructed     = min(-61.5 + 8 * z(801:1600), -45)        % draws  800 .. 1599
    Skewness, unobstr.   = -0.77333 + 0.26667 * z(3167:3966)       % draws 3166 .. 3965
                           (+ 2 at samples 5, 55, ..., 705)
    Skewness, obstructed = 0.66667 * z(3967:4766)                   % draws 3966 .. 4765

Panels a and b plot these four series against the sample number 1..800.  Panels d and e plot the same
values again, coloured by the classifier's decision (a cross where the decision is wrong); every mark
there is assigned to the series whose generated value at that sample number is nearer.  Panels c and f
(Rician K factor) are not reproduced by this stream and are not read here.

A position in a PDF has no printed digits: the figure's y coordinates are stored to about 0.001 pt, and
the axis tick marks deviate from a straight line by up to about 0.0005 pt.  The comparison therefore uses a
tolerance of TOL_PT = 0.001 pt, converted to axis units with the panel's own axis calibration
(about 0.00066 dBm in Mean panels, 0.000049 in Skewness panels), instead of a printed rounding step.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit outputs of
the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those; the ziggurat transform
of 256 layers follows Marsaglia & Tsang).  checks.py prints the first draws against the values MATLAB
documents (0.5377, 1.8339, -2.2588, 0.8622); replay.m uses MATLAB's own randn.

Run:  python replay.py     (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Sensors-2020-PMC7218744-10.3390--s20082173-rss-feature-scatter.csv"
TOL_PT = 0.001
N_DRAWS = 4766            # draws 0 .. 4765 are read

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


# ---------------------------------------------------------------- the four generated series
# panel row, series name, class in the top panel, stream offset (0-based), a, b, rule
SERIES = [
    ("Mean", "unobstructed", "Unobstructed link", 0, -50.0, 4.5, "floor -60"),
    ("Mean", "obstructed", "Obstructed link", 800, -61.5, 8.0, "cap -45"),
    ("Skewness", "unobstructed", "Unobstructed link", 3166, -0.77333, 0.26667, "plus 2"),
    ("Skewness", "obstructed", "Obstructed link", 3966, 0.0, 0.66667, "plain"),
]
PLUS2 = range(4, 705, 50)          # 0-based sample indices 4, 54, ..., 704 (samples 5, 55, ..., 705)
N = 800


def generate(z):
    """Dict (feature, series) -> (800 generated values, 800 rules)."""
    out = {}
    for feat, name, _, off, a, b, rule in SERIES:
        g = a + b * z[off:off + N]
        rules = np.array(["plain"] * N, dtype=object)
        if rule == "floor -60":
            hit = g < -60.0
            g[hit] = -60.0
            rules[hit] = "held at -60"
        elif rule == "cap -45":
            hit = g > -45.0
            g[hit] = -45.0
            rules[hit] = "held at -45"
        elif rule == "plus 2":
            for i in PLUS2:
                g[i] += 2.0
                rules[i] = "plus 2"
        out[(feat, name)] = (g, rules)
    return out


def read_points():
    with open(DATA, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    z = matlab_randn(N_DRAWS)
    gen = generate(z)
    off = {(f, n): o for f, n, _, o, _, _, _ in SERIES}
    cls = {(f, c): n for f, n, c, _, _, _, _ in SERIES}
    pts = read_points()
    out_rows, bad, ambiguous = [], [], 0
    claimed_panels = {"a": "Mean", "b": "Skewness", "d": "Mean", "e": "Skewness"}
    for panel, feat in claimed_panels.items():
        pp = [p for p in pts if p["panel"] == panel]
        # axis units per pt of this panel (value = a + b * y_pt, fitted over all of its marks)
        slope = np.polyfit([float(p["y_pt"]) for p in pp], [float(p["value"]) for p in pp], 1)[0]
        tol = TOL_PT * abs(slope)
        for p in pp:
            s = int(p["sample"]) - 1
            v = float(p["value"])
            cands = {n: gen[(feat, n)][0][s] for n in ("unobstructed", "obstructed")}
            if panel in "ab":                                   # the colour is the class
                name = cls[(feat, p["class"])]
            else:                                               # nearer of the two generated values
                name = min(cands, key=lambda n: abs(v - cands[n]))
                if abs(cands["unobstructed"] - cands["obstructed"]) < 5 * tol:
                    ambiguous += 1
            g = float(cands[name])
            d = v - g
            ok = abs(d) <= tol
            if not ok:
                bad.append((panel, p["sample"], v, g))
            out_rows.append({
                "panel": panel, "feature": feat, "series": name, "sample": s + 1, "marker": p["marker"],
                "draw_order": p["draw_order"], "stream_position": off[(feat, name)] + s,
                "rule": gen[(feat, name)][1][s], "tolerance": f"{tol:.2e}",
                "published": p["value"], "generated": repr(g), "diff": "0" if d == 0 else f"{d:.2e}"})
    fields = list(out_rows[0])
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out_rows)
    n = len(out_rows)
    by_rule = {}
    for r in out_rows:
        by_rule[r["rule"]] = by_rule.get(r["rule"], 0) + 1
    print("first draws:", " ".join(f"{x:.4f}" for x in z[:4]), "(MATLAB: 0.5377 1.8339 -2.2588 0.8622)")
    print("rules:", ", ".join(f"{k}: {v}" for k, v in sorted(by_rule.items())))
    for panel in claimed_panels:
        rr = [r for r in out_rows if r["panel"] == panel]
        worst = max(abs(float(r["published"]) - float(r["generated"])) for r in rr)
        print(f"panel ({panel}): {len(rr)} marks, largest |published - generated| = {worst:.2e}")
    if ambiguous:
        print(f"{ambiguous} marks of panels d/e could belong to either series (values within 5 tolerances)")
    for b in bad[:10]:
        print("NOT reproduced:", b)
    print(f"{n - len(bad)} of {n} plotted marks of Figure 2 panels (a), (b), (d), (e) reproduced "
          f"within {TOL_PT} pt by MATLAB randn, seed 5489")
    sys.exit(0 if not bad and not ambiguous else 1)


if __name__ == "__main__":
    main()
