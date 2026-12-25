"""XOR area of the differing pour regions of two Gerber folders (KiCad's Python)."""
import sys, importlib.util, io, contextlib
import wx; wx.DisableAsserts()
import pcbnew
from pathlib import Path
src = Path(__file__).with_name("compare_gerbers.py").read_text(encoding="utf-8").split("a, b = Path(sys.argv[1])")[0]
ns = {}; exec(src, ns)
a, b = Path(sys.argv[1]), Path(sys.argv[2])
def polyset(items):
    s = pcbnew.SHAPE_POLY_SET()
    for k in items:
        if k[0] != "R": continue
        t = pcbnew.SHAPE_POLY_SET(); t.NewOutline()
        for q in k[2]: t.Append(int(q[0]), int(q[1]))
        t.Simplify(); s.BooleanAdd(t)
    return s
for f in ("climasense-F_Cu.gtl", "climasense-B_Cu.gbl"):
    A, B = polyset(ns["parse"](a/f)), polyset(ns["parse"](b/f))
    X = pcbnew.SHAPE_POLY_SET(A); X.BooleanXor(B)
    big = max([abs(X.Outline(i).Area()) for i in range(X.OutlineCount())] or [0])
    print(f, "area", A.Area()/1e12, B.Area()/1e12, "mm2, xor", round(X.Area()/1e12, 7), "mm2 in", X.OutlineCount(), "pieces, largest", big/1e12)
