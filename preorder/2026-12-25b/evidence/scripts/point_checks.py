"""Checks of the prosecutor's points on the board: vias in test pads, TP32's neighbours, +5V lands, VBUS beside EPD_BUSY, screws beside the antenna."""
import wx; wx.DisableAsserts()
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
o = b.GetDesignSettings().GetAuxOrigin()
edge = b.GetBoardEdgesBoundingBox()
tps = {}
for f in b.GetFootprints():
    if f.GetReference().startswith("TP"):
        p = list(f.Pads())[0]; tps[f.GetReference()] = p
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
inside = []
for r, p in tps.items():
    c = p.GetPosition()
    d = min(math.hypot(mm(v.GetPosition().x-c.x), mm(v.GetPosition().y-c.y)) for v in vias)
    if d < mm(p.GetSize().x)/2: inside.append((int(r[2:]), round(d, 2)))
print("test pads", len(tps), "with a via centre inside:", len(inside), sorted(inside))
def near(ref, n=6):
    p = tps[ref]; c = p.GetPosition(); out = []
    for f in b.GetFootprints():
        for q in f.Pads():
            if q.IsOnLayer(pcbnew.B_Cu) and not (q is p) and q.GetNetname() != p.GetNetname():
                s = q.GetPosition(); d = math.hypot(mm(s.x-c.x), mm(s.y-c.y)) - mm(p.GetSize().x)/2 - min(mm(q.GetSize().x), mm(q.GetSize().y))/2
                out.append((round(d, 2), f.GetReference(), q.GetNumber(), q.GetNetname()))
    print(ref, p.GetNetname(), sorted(out)[:n])
near("TP32"); near("TP34"); near("TP4")
print("+5V pads:", sorted({(f.GetReference(), q.GetNumber(), "F" if q.IsOnLayer(pcbnew.F_Cu) else "B", round(mm(q.GetPosition().x-edge.GetX()), 1), round(mm(q.GetPosition().y-edge.GetY()), 1), round(mm(q.GetSize().x), 2), round(mm(q.GetSize().y), 2)) for f in b.GetFootprints() for q in f.Pads() if q.GetNetname() in ("+5V", "/+5V")}))
seg = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]
def pairs(a, c):
    for t in seg:
        if t.GetNetname().endswith(a):
            for u in seg:
                if u.GetNetname().endswith(c) and u.GetLayer() == t.GetLayer():
                    A, B = t.GetEffectiveShape(), u.GetEffectiveShape()
                    lo = 0.0
                    for g in [x/100 for x in range(5, 60)]:
                        if A.Collide(B, pcbnew.FromMM(g)): print(a, c, b.GetLayerName(t.GetLayer()), "gap <", g, "lengths", round(mm(t.GetLength()), 1), round(mm(u.GetLength()), 1)); break
pairs("VBUS", "EPD_BUSY")
for f in b.GetFootprints():
    if f.GetReference() in ("H1", "H2", "H3", "H4", "U4"):
        c = f.GetPosition(); print(f.GetReference(), round(mm(c.x-edge.GetX()), 2), round(mm(c.y-edge.GetY()), 2))
