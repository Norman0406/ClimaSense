"""Where 5 V copper (tracks, vias, pads, pours) runs close to a line of the 3.3 V domain: python five_volt_neighbours.py <board> <limit mm>"""
import wx; wx.DisableAsserts()
import pcbnew, sys, collections
b = pcbnew.LoadBoard(sys.argv[1]); lim = float(sys.argv[2]); mm = pcbnew.ToMM
edge = b.GetBoardEdgesBoundingBox()
nets = sorted({str(n) for n in b.GetNetsByName().keys()})
five = [n for n in nets if n.strip("/") in ("VBUS", "+5V", "VBUS_RAW", "RADAR_5V", "+5V_RADAR") or "5V" in n]
print("5 V nets:", five)
items = []
for t in b.GetTracks(): items.append((t.GetNetname(), t, [l for l in (pcbnew.F_Cu, pcbnew.B_Cu) if t.IsOnLayer(l)]))
for f in b.GetFootprints():
    for p in f.Pads(): items.append((p.GetNetname(), p, [l for l in (pcbnew.F_Cu, pcbnew.B_Cu) if p.IsOnLayer(l)]))
for z in b.Zones():
    if not z.GetIsRuleArea(): items.append((z.GetNetname(), z, [l for l in (pcbnew.F_Cu, pcbnew.B_Cu) if z.IsOnLayer(l)]))
A = [i for i in items if i[0] in five and not isinstance(i[1], pcbnew.ZONE)]
Z = [i for i in items if i[0] in five and isinstance(i[1], pcbnew.ZONE)]
O = [i for i in items if i[0] not in five and i[0] not in ("GND", "/GND", "") and not isinstance(i[1], pcbnew.ZONE)]
print("5 V items", len(A), "5 V pours", len(Z), "others", len(O))
res = collections.defaultdict(float); where = {}
for n, t, ls in O:
    for l in ls:
        if t.Type() == pcbnew.PCB_TRACE_T:
            L = mm(t.GetLength()); k = max(1, int(L/0.1)); s, e = t.GetStart(), t.GetEnd(); r = t.GetWidth()//2
            pts = [(pcbnew.VECTOR2I(int(s.x+(e.x-s.x)*(i+.5)/k), int(s.y+(e.y-s.y)*(i+.5)/k)), r, L/k) for i in range(k)]
        else:
            pts = None
        for m, a, la in A + Z:
            if l not in la: continue
            sh = a.GetEffectiveShape(l)
            if pts:
                for c, r, d in pts:
                    if sh.Collide(pcbnew.SHAPE_CIRCLE(c, r), pcbnew.FromMM(lim)): res[(m, n, l)] += d; where[(m, n, l)] = c
            elif sh.Collide(t.GetEffectiveShape(l), pcbnew.FromMM(lim)):
                res[(m, n, l)] += 0.01; where.setdefault((m, n, l), t.GetPosition())
for k, v in sorted(res.items(), key=lambda x: -x[1]):
    c = where[k]; print(k[0], k[1], b.GetLayerName(k[2]), "about %.1f mm" % v, "near", round(mm(c.x-edge.GetX()), 1), round(mm(c.y-edge.GetY()), 1))
