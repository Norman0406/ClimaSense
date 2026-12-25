"""Compare two boards item by item: footprints, pads, tracks, vias, zone fills, drawings, texts. KiCad's Python."""
import sys, collections
import wx; wx.DisableAsserts()
import pcbnew
def load(p):
    b = pcbnew.LoadBoard(p); d = collections.defaultdict(collections.Counter); m = pcbnew.ToMM
    r = lambda v: round(m(v), 4)
    for f in b.GetFootprints():
        q = f.GetPosition()
        d["footprints"][(f.GetReference(), f.GetValue(), str(f.GetFPID().GetUniStringLibId()), r(q.x), r(q.y), round(f.GetOrientationDegrees(), 2), f.GetLayer(), f.GetAttributes())] += 1
        for p_ in f.Pads():
            q = p_.GetPosition(); s = p_.GetSize(); o = p_.GetDrillSize()
            d["pads"][(f.GetReference(), p_.GetNumber(), p_.GetNetname(), r(q.x), r(q.y), r(s.x), r(s.y), p_.GetShape(), r(o.x), r(o.y), str(p_.GetLayerSet().FmtHex()), p_.GetLocalSolderMaskMargin(), p_.GetLocalSolderPasteMargin())] += 1
        for g in f.GraphicalItems():
            bb = g.GetBoundingBox(); d["fp_graphics"][(f.GetReference(), g.GetClass(), g.GetLayer(), r(bb.GetX()), r(bb.GetY()), r(bb.GetWidth()), r(bb.GetHeight()))] += 1
    for t in b.GetTracks():
        a, e = t.GetStart(), t.GetEnd(); pts = tuple(sorted([(r(a.x), r(a.y)), (r(e.x), r(e.y))]))
        if t.GetClass() == "PCB_VIA": d["vias"][(t.GetNetname(), pts[0], r(t.GetWidth(pcbnew.F_Cu)), r(t.GetDrillValue()))] += 1
        else: d["tracks"][(t.GetNetname(), pts, r(t.GetWidth()), t.GetLayer())] += 1
    for z in b.Zones():
        for l in z.GetLayerSet().Seq():
            if z.GetIsRuleArea(): d["rule_areas"][(z.GetZoneName(), l, round(z.Outline().Area()/1e12, 3))] += 1
            else: d["zone_fill"][(z.GetNetname(), z.GetZoneName(), l, round(z.GetFilledPolysList(l).Area()/1e12, 3), z.GetFilledPolysList(l).OutlineCount())] += 1
    for g in b.GetDrawings():
        bb = g.GetBoundingBox(); d["drawings"][(g.GetClass(), g.GetLayer(), r(bb.GetX()), r(bb.GetY()), r(bb.GetWidth()), r(bb.GetHeight()), getattr(g, "GetText", lambda: "")())] += 1
    return d
A, B = load(sys.argv[1]), load(sys.argv[2]); bad = 0
for k in sorted(set(A) | set(B)):
    x, y = A[k] - B[k], B[k] - A[k]; bad += sum(x.values()) + sum(y.values())
    print(f"{k:13s} {sum(A[k].values()):5d} {sum(B[k].values()):5d}  only in first {sum(x.values())}, only in second {sum(y.values())}")
    for t in list(x)[:99]: print("     <", t)
    for t in list(y)[:99]: print("     >", t)
print("DIFFERENCES", bad)
