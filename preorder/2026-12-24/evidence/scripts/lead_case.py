"""Case script's hand-copied outlines against the board's courtyards. KiCad Python: lead_case.py <board> <gen_case.py>"""
import ast, sys
import wx; wx.DisableAsserts()
import pcbnew
src = open(sys.argv[2], encoding="utf-8").read(); tree = ast.parse(src); low = None; parts = None
for n in tree.body:
    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "LOW_PARTS": low = ast.literal_eval(n.value)
print("PARTS block:"); i = src.index("PARTS = {"); print(src[i:src.index("\n}", i) + 2])
b = pcbnew.LoadBoard(sys.argv[1]); M = 1e-6; seen = set()
for f in b.GetFootprints():
    r = f.GetReference(); cy = f.GetCourtyard(pcbnew.F_CrtYd)
    if r not in low:
        if not r.startswith(("TP", "H", "FH")): print("not in LOW_PARTS:", r, f.GetFPID().GetLibItemName(), round(f.GetPosition().x*M-100, 3), round(f.GetPosition().y*M-60, 3), f.GetOrientationDegrees())
        continue
    seen.add(r); bb = cy.BBox(); q = (bb.GetLeft()*M-100, bb.GetTop()*M-60, bb.GetRight()*M-100, bb.GetBottom()*M-60)
    d = max(abs(a - c) for a, c in zip(q, low[r])); out = max(low[r][0]-q[0], low[r][1]-q[1], q[2]-low[r][2], q[3]-low[r][3])
    if d > .02: print("%s differs by %.3f, board outside the copy by %.3f" % (r, d, out), [round(v, 3) for v in q], low[r])
print("compared", len(seen), "of", len(low), "; in the copy only:", sorted(set(low) - seen))
