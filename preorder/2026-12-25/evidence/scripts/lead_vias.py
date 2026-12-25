"""Distance from each pad's mask opening to the nearest via hole edge, for given references. KiCad Python: lead_vias.py <board> R22,R42,..."""
import sys, math
import wx; wx.DisableAsserts()
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); M = 1e-6
V = [(t.GetPosition().x*M, t.GetPosition().y*M, t.GetDrillValue()*M/2, t.GetWidth(pcbnew.F_Cu)*M/2, t.GetNetname()) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
for r in sys.argv[2].split(","):
    for p in b.FindFootprintByReference(r).Pads():
        e = p.GetSolderMaskExpansion(pcbnew.F_Cu)*M; q = p.GetBoundingBox(); x0, y0, x1, y1 = q.GetLeft()*M-e, q.GetTop()*M-e, q.GetRight()*M+e, q.GetBottom()*M+e
        d = min((math.hypot(max(x0-x, x-x1, 0), max(y0-y, y-y1, 0)) - h, round(c-h, 2), n) for x, y, h, c, n in V)
        print(r, p.GetNumber(), p.GetNetname(), "opening to nearest hole edge %.3f mm, ring %.2f, via net %s" % d)
