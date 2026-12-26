"""Pads near each stretch left open for rail tabs, from the pad list. Board 127 x 34 mm."""
import json
P=json.load(open("evidence/lead/pads.json"))
def show(edge,a,b,lim=6.5,side=3.0):
    print(f"-- {edge} {a}-{b}")
    R={}
    for p in P:
        x0,y0,x1,y1=p.get("copper_bbox") or (p["x"]-p["size_x"]/2,p["y"]-p["size_y"]/2,p["x"]+p["size_x"]/2,p["y"]+p["size_y"]/2); d=y0 if edge=="top" else 34-y1
        dx=max(a-x1,x0-b,0)
        if d<=lim and dx<=side: r=R.setdefault(p["ref"],[9e9,9e9,p["footprint"][:26],9e9,0]); r[0]=min(r[0],d); r[1]=min(r[1],dx); r[3]=min(r[3],x0); r[4]=max(r[4],x1)
    for k,(d,dx,f,x0,x1) in sorted(R.items(),key=lambda i:i[1][3]): print(f"   {k:5} {f:26} x {x0:6.2f}..{x1:6.2f}  edge {d:.2f}  beside {dx:.2f}")
print("PROPOSED open windows"); [show("top",*w) for w in ((7,24),(40,48),(78,97))]; [show("bottom",*w) for w in ((18,28),(57,68),(85,92),(103,109))]
print("CLOSED now"); show("top",69,78,side=0); show("bottom",68,74,side=0); show("top",97,103,8); show("bottom",109,120,side=0)
