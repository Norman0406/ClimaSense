"""Largest distance between the outlines of the regions that differ in two Gerber copper files: region_diff.py <a.gtl> <b.gtl>"""
import sys, importlib.util
from pathlib import Path
src = (Path(__file__).with_name("compare_gerbers.py")).read_text(encoding="utf-8").split("a, b = Path(sys.argv[1])")[0]
ns = {}; exec(src, ns)
A, B = ns["parse"](Path(sys.argv[1])), ns["parse"](Path(sys.argv[2]))
x = [k[2] for k in (A - B).elements() if k[0] == "R"]; y = [k[2] for k in (B - A).elements() if k[0] == "R"]
def seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; l = dx * dx + dy * dy
    t = 0 if not l else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l))
    return ((p[0] - a[0] - t * dx) ** 2 + (p[1] - a[1] - t * dy) ** 2) ** .5
def far(P, Q): return max((min(seg(p, Q[i - 1], Q[i]) for i in range(len(Q))), p) for p in P)
area = lambda P: abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))) / 2e12
print("regions only first", len(x), "only second", len(y))
for P in sorted(x, key=lambda p: -len(p)):
    Q = min(y, key=lambda q: abs(area(q) - area(P)) + (abs(min(q)[0] - min(P)[0]) + abs(min(q)[1] - min(P)[1])) / 1e6)
    a, b = far(P, Q), far(Q, P)
    print(f"points {len(P)} / {len(Q)}  area {area(P):.4f} / {area(Q):.4f} mm2  largest distance {max(a[0], b[0]) / 1e6:.6f} mm at {max(a, b)[1][0] / 1e6 - 100:.2f}, {-max(a, b)[1][1] / 1e6 - 60:.2f}")
