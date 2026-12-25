import sys, wx; wx.DisableAsserts()
import pcbnew
mm=pcbnew.ToMM
def fills(b):
    return [q.GetFilledPolysList(pcbnew.B_Cu) for q in b.Zones() if not q.GetIsRuleArea() and q.IsOnLayer(pcbnew.B_Cu)][0]
bs=[pcbnew.LoadBoard(p) for p in sys.argv[1:3]]
f=[fills(b) for b in bs]
s=pcbnew.SHAPE_POLY_SET(f[0]); s.BooleanSubtract(f[1])
for i in range(s.OutlineCount()):
    o=s.Outline(i)
    if o.Area()>5e8: print("lost patch",round(o.Area()/1e12,3),[(round(mm(o.CPoint(k).x)-100,2),round(mm(o.CPoint(k).y)-60,2)) for k in range(0,o.PointCount(),max(1,o.PointCount()//14))])
for n,b in zip(("before","after"),bs):
    print(n,"outlines on the back:",[(k,round(f[0 if n=='before' else 1].Outline(k).Area()/1e12,2)) for k in range(f[0 if n=='before' else 1].OutlineCount())])
for t in bs[1].GetTracks():
    if t.GetClass()=="PCB_VIA":
        q=t.GetPosition(); x,y=mm(q.x)-100,mm(q.y)-60
        if 30.5<x<38.5 and 18<y<23.5:
            w=[g.Contains(q,-1,int(4e5)) for g in f]
            print("via",t.GetNetname(),round(x,2),round(y,2),"touches back pour before/after",w)
    else:
        a,e=t.GetStart(),t.GetEnd(); X=[mm(a.x)-100,mm(e.x)-100]; Y=[mm(a.y)-60,mm(e.y)-60]
        if t.GetLayer()==pcbnew.B_Cu and max(X)>30.5 and min(X)<38.5 and max(Y)>18 and min(Y)<23.5: print("back track",t.GetNetname(),[round(v,2) for v in (X[0],Y[0],X[1],Y[1])],mm(t.GetWidth()))
