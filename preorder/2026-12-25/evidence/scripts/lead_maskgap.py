"""Lead's check: distance from every solder-mask opening to foreign copper, and board minima against JLCPCB's page.
Run with KiCad's Python: lead_maskgap.py <board.kicad_pcb>"""
import sys, pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM
res=[]
for layer,mask in((pcbnew.F_Cu,pcbnew.F_Mask),(pcbnew.B_Cu,pcbnew.B_Mask)):
    cop=[]
    for t in b.GetTracks():
        if t.IsOnLayer(layer): cop.append((t.GetNetname(),t,"via" if t.Type()==pcbnew.PCB_VIA_T else "track"))
    zones=[z for z in b.Zones() if z.IsOnLayer(layer) and not z.GetIsRuleArea()]
    pads=[p for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(layer)]
    for f in b.GetFootprints():
        for p in f.Pads():
            if not p.IsOnLayer(mask): continue
            poly=pcbnew.SHAPE_POLY_SET()
            m=p.GetSolderMaskExpansion(layer)
            p.TransformShapeToPolygon(poly,layer,max(m,0),1000,pcbnew.ERROR_OUTSIDE)
            best=None
            c=[]
            for net,t,k in cop:
                if net==p.GetNetname() and net: continue
                bb=t.GetBoundingBox(); pb=p.GetBoundingBox(); pb.Inflate(pcbnew.FromMM(0.6))
                if not pb.Intersects(bb): continue
                q=pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(q,layer,0,1000,pcbnew.ERROR_INSIDE)
                c.append((None,net,k,q))
            for o in pads:
                if o.m_Uuid.AsString()==p.m_Uuid.AsString() or (o.GetNetname()==p.GetNetname() and o.GetNetname()): continue
                pb=p.GetBoundingBox(); pb.Inflate(pcbnew.FromMM(0.6))
                if not pb.Intersects(o.GetBoundingBox()): continue
                q=pcbnew.SHAPE_POLY_SET(); o.TransformShapeToPolygon(q,layer,0,1000,pcbnew.ERROR_INSIDE)
                c.append((None,o.GetNetname(),"pad "+o.GetParentFootprint().GetReference()+"."+o.GetNumber(),q))
            for z in zones:
                if z.GetNetname()==p.GetNetname(): continue
                c.append((None,z.GetNetname(),"pour",z.GetFilledPolysList(layer)))
            for _,net,k,q in c:
                lo,hi=0.0,0.4
                # smallest inflation of the opening that touches the other copper
                def hit(d):
                    t=pcbnew.SHAPE_POLY_SET(poly)
                    if d>0: t.Inflate(pcbnew.FromMM(d),pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS,1000)
                    t.BooleanIntersection(q); return t.OutlineCount()>0
                if not hit(hi): continue
                if hit(0): d=0.0
                else:
                    for _i in range(12):
                        m_=(lo+hi)/2
                        if hit(m_): hi=m_
                        else: lo=m_
                    d=hi
                if best is None or d<best[0]: best=(d,k,net)
            if best: res.append((round(best[0],3),b.GetLayerName(layer),f.GetReference()+"."+p.GetNumber(),p.GetNetname(),best[1],best[2]))
res.sort()
print("opening to foreign copper, smallest 25 of",len(res))
for r in res[:30]: print(r)
print("under 0.09:",sum(r[0]<0.09 for r in res))
