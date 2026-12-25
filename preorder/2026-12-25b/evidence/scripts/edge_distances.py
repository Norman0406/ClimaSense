import wx, sys; wx.DisableAsserts()
import pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); M=1e-6
o=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(o, False)
R=[]
for f in b.GetFootprints():
    s=None
    for d in f.GraphicalItems():
        if d.GetLayer()==pcbnew.F_Fab and d.GetClass()=="PCB_SHAPE":
            bb=d.GetBoundingBox()
            if s is None: s=bb
            else: s.Merge(bb)
    if s is None or f.GetReference().startswith(("TP","H","FH")): continue
    x0,y0,x1,y1=s.GetLeft(),s.GetTop(),s.GetRight(),s.GetBottom()
    m=1e9
    for i in range(o.OutlineCount()):
        L=[o.Outline(i)]+[o.Hole(i,h) for h in range(o.HoleCount(i))]
        for c in L:
            for k in range(c.SegmentCount()):
                g=c.CSegment(k)
                # distance rect to seg by sampling
                for t in range(0,51):
                    px=g.A.x+(g.B.x-g.A.x)*t/50; py=g.A.y+(g.B.y-g.A.y)*t/50
                    dx=max(x0-px,px-x1,0); dy=max(y0-py,py-y1,0); m=min(m,(dx*dx+dy*dy)**.5)
    if m*M<2.5: R.append((round(m*M,2),f.GetReference(),f.GetValue()[:24]))
for r in sorted(R): print(*r)
