import wx; wx.DisableAsserts()
import pcbnew, sys, html as H
mm=pcbnew.ToMM; F=pcbnew.F_Cu
A,B,OUT=sys.argv[1:4]
def poly(it,l):
    s=pcbnew.SHAPE_POLY_SET(); it.TransformShapeToPolygon(s,l,0,pcbnew.FromMM(.01),pcbnew.ERROR_INSIDE); return s
def view(b,box,labels,vias_hot=(),bodies=(),hotpads=()):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    X=lambda v:round(mm(v)-100-x0,2); Y=lambda v:round(mm(v)-60-y0,2)
    clip=pcbnew.SHAPE_POLY_SET(); clip.NewOutline()
    for a,c in ((x0-1,y0-1),(x1+1,y0-1),(x1+1,y1+1),(x0-1,y1+1)): clip.Append(pcbnew.FromMM(a+100),pcbnew.FromMM(c+60))
    def path(s):
        s=pcbnew.SHAPE_POLY_SET(s); s.BooleanIntersection(clip); s.Simplify(); o=[]
        for i in range(s.OutlineCount()):
            for c in [s.Outline(i)]+[s.Hole(i,k) for k in range(s.HoleCount(i))]:
                o.append("M"+" L".join(f"{X(c.CPoint(k).x)},{Y(c.CPoint(k).y)}" for k in range(c.PointCount()))+"Z")
        return " ".join(o)
    near=lambda p:x0-3<mm(p.x)-100<x1+3 and y0-3<mm(p.y)-60<y1+3
    out=[f'<rect width="{w}" height="{h}" class="air"/>']
    E=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(E,False)
    out.append(f'<path class="brd" fill-rule="evenodd" d="{path(E)}"/>')
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(F): out.append(f'<path class="p" fill-rule="evenodd" d="{path(z.GetFilledPolysList(F))}"/>')
    for t in b.GetTracks():
        if t.IsOnLayer(F) and t.GetClass()!="PCB_VIA" and (near(t.GetStart()) or near(t.GetEnd())): out.append(f'<path class="t" d="{path(poly(t,F))}"/>')
    for f in b.GetFootprints():
        for p in f.Pads():
            if near(p.GetPosition()) and p.IsOnLayer(F) and (p.IsOnLayer(pcbnew.F_Mask) or any(q.IsOnLayer(pcbnew.F_Mask) and not q.IsOnLayer(F) and q.GetBoundingBox().Contains(p.GetPosition()) for q in f.Pads())): out.append(f'<path class="{"mh" if f.GetReference() in hotpads else "m"}" d="{path(poly(p,F))}"/>')
    for r in bodies:
        f=b.FindFootprintByReference(r); bx=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_Fab and g.GetClass()=="PCB_SHAPE"]
        a,c=min(X(q.GetX()) for q in bx),min(Y(q.GetY()) for q in bx); d,e=max(X(q.GetRight()) for q in bx),max(Y(q.GetBottom()) for q in bx)
        out.append(f'<rect class="body" x="{a}" y="{c}" width="{d-a}" height="{e-c}" rx=".15"/>')
    for t in b.GetTracks():
        if t.GetClass()=="PCB_VIA" and near(t.GetPosition()):
            x,y=X(t.GetPosition().x),Y(t.GetPosition().y); hot=any(abs(x+x0-a)<.05 and abs(y+y0-c)<.05 for a,c in vias_hot)
            out.append(f'<circle class="{"vh" if hot else "v"}" cx="{x}" cy="{y}" r=".3"/><circle class="h" cx="{x}" cy="{y}" r=".15"/>')
    for x,y,t,s in labels: out.append(f'<text x="{x-x0}" y="{y-y0}" style="font-size:{s}px">{H.escape(t)}</text>')
    return f'<svg viewBox="0 0 {w} {h}" role="img">{"".join(out)}</svg>'
a,b=pcbnew.LoadBoard(A),pcbnew.LoadBoard(B)
rows=[("Holes under the two buttons","The four ground holes (red) move from under the buttons (dashed) to beside them (blue).",(23.6,-0.9,40.4,5.2),
       [(28,2.1,"BOOT",.8),(36,2.1,"RESET",.8)],[(x,1.7) for x in (26,30,34,38)],[(x,1.5) for x in (24.7,31.4,32.6,39.3)],("SW1","SW2"),()),
      ("Pads of the small capacitor C50","0.40 × 0.50 mm become 0.45 × 0.55 mm and move apart, 0.20 mm out beyond the part at each end.",(41.6,22.0,47.8,25.4),
       [(44.25,23.15,"C50",.34),(42.0,22.4,"U15",.34),(46.0,23.42,"R42",.3)],[],[],(),("C50",)),
      ("Slots at the sensors","Sharp inner corners become round (0.75 mm), so JLCPCB's cutter can make them as drawn.",(98.6,1.5,127.4,32.5),[],[],[],(),())]
fig=[]
for title,txt,box,lab,ha,hb,bod,hot in rows:
    fig.append(f'<section><h3>{title}</h3><p>{txt}</p><div class="g"><figure>{view(a,box,lab,ha,bod,hot).replace("vh","vo")}<figcaption>Now</figcaption></figure><figure>{view(b,box,lab,hb,bod,hot)}<figcaption>New</figcaption></figure></div></section>')
open(OUT,"w",encoding="utf-8").write('''<!doctype html><meta charset="utf-8"><title>Last corrections of the board</title><style>
body{margin:0;font-family:var(--font-sans,system-ui,sans-serif);color:var(--foreground,CanvasText)}
section{margin:0 0 22px} h3{font-size:15px;margin:0 0 2px} p{font-size:13.5px;line-height:1.4;margin:0 0 8px;color:var(--muted-foreground,inherit)}
.g{display:grid;grid-template-columns:1fr 1fr;gap:12px} figure{margin:0} figcaption{font-size:12.5px;margin-top:4px;text-align:center}
svg{width:100%;height:auto;display:block;border-radius:var(--radius,6px)}
.air{fill:#8f959b}.brd{fill:#174d31}.p{fill:#22653f}.t{fill:#3a8f60}.m{fill:#e3c76f}.mh{fill:#ffdf6b;stroke:#fff;stroke-width:.04}
.v{fill:#c9a74e}.vo{fill:#ff5a4d}.vh{fill:#35bfff}.h{fill:#0f2419}.body{fill:rgba(255,255,255,.10);stroke:#fff;stroke-width:.07;stroke-dasharray:.3 .2}
text{fill:#fff;font-weight:700;text-anchor:middle;font-family:system-ui,sans-serif;paint-order:stroke;stroke:#10261a;stroke-width:.08px}
@media(max-width:480px){.g{grid-template-columns:1fr}}</style>'''+"".join(fig))
