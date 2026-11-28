"""Print the README's 'Published vs generated' and 'Blocks by seed' tables, built from compare.csv.

Run after replay.py:  python readme_tables.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "compare.csv", newline="", encoding="utf-8")))


def fmt(x, nd):
    return f"{float(x):.{nd}f}"


def table():
    out = ['<table>',
           '<tr><th rowspan="2">panel</th><th rowspan="2">series</th><th rowspan="2">sample</th>'
           '<th rowspan="2">stream position</th><th rowspan="2">rule</th><th colspan="3">value plotted</th></tr>',
           '<tr><th>published</th><th>generated</th><th>diff</th></tr>']
    for panel in "ab":
        for series in ("unobstructed", "obstructed"):
            feat = "Mean (dBm)" if panel in "ad" else "Skewness"
            rr = sorted((r for r in rows if r["panel"] == panel and r["series"] == series and r["marker"] in ("dot", "cross")),
                        key=lambda r: int(r["sample"]))
            if not rr:
                continue
            nd = 3 if panel in "ad" else 4
            for r in (rr[0], rr[1], rr[-1]):
                out.append(f'<tr><td>({panel}) {feat}</td><td>{series}</td><td>{r["sample"]}</td><td>{r["stream_position"]}</td>'
                           f'<td>{r["rule"]}</td><td>{fmt(r["published"], nd)}</td><td>{fmt(r["generated"], nd)}</td>'
                           f'<td>{r["diff"]}</td></tr>')
    out.append('</table>')
    return "\n".join(out)


def blocks():
    n = len(rows)
    held = sum(r["rule"].startswith("held") for r in rows)
    plus = sum(r["rule"] == "plus 2" for r in rows)
    ser = {}
    for r in rows:
        ser.setdefault(r["series"] + "/" + r["feature"], []).append(int(r["stream_position"]))
    lines = ["| seed | generator | blocks | cells | draws used (0-based) | where |", "|---|---|---|---|---|---|"]
    draws = sorted({(min(v), max(v)) for v in ser.values()})
    merged = []
    for a, b in draws:
        if merged and a == merged[-1][1] + 1:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    lines.append(f"| 5489 (`rng('default')`) | MATLAB `randn` | {len(ser)} | {n} | "
                 + ", ".join(f"{a}-{b}" for a, b in merged)
                 + " | Figure 2 panels (a), (b), (d), (e): Mean 3,200 marks, Skewness 3,200 marks |")
    lines.append(f"| **total** | | **{len(ser)}** | **{n}** | {sum(b - a + 1 for a, b in merged)} draws | of which {held} held at a bound and {plus} with +2 |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(table())
    print()
    print(blocks())
