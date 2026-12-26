"""Is there any stencil opening over an unplated hole? args: paste gerber, NPTH drill file"""
import re,sys,math
g=open(sys.argv[1]).read(); d=open(sys.argv[2]).read()
fmt=int(re.search(r"%FSLAX\d(\d)",g).group(1)); q=10**fmt
fl=[(int(x)/q,int(y)/q) for x,y in re.findall(r"X(-?\d+)Y(-?\d+)D03\*",g)]
pts=[(int(x)/q,int(y)/q) for x,y in re.findall(r"X(-?\d+)Y(-?\d+)D0[12]\*",g)]
tools={t:float(v) for t,v in re.findall(r"^T(\d+)C([\d.]+)",d,re.M)}; cur=None; holes=[]
for ln in d.splitlines():
    m=re.fullmatch(r"T(\d+)",ln); 
    if m: cur=m.group(1)
    m=re.match(r"X(-?[\d.]+)Y(-?[\d.]+)",ln)
    if m and cur in tools: holes.append((float(m.group(1)),float(m.group(2)),tools[cur]))
print("flashes",len(fl),"region points",len(pts),"unplated holes",len(holes))
for x,y,t in holes:
    a=min(math.dist((x,y),p) for p in fl); b=min((math.dist((x,y),p) for p in pts),default=9e9)
    print(f"hole {x:.3f} {y:.3f} d{t}: nearest flash centre {a:.3f} mm, nearest region corner {b:.3f} mm")
