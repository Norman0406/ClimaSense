"""Contact sheet of KiCad plots of every leadless part: copper (grey), mask opening (red tint), paste (teal). args: pdf-prefix out-dir"""
import sys, pymupdf as mu
pre,out=sys.argv[1:3]
P={"U4":(113.05,77,14),"U5":(223.8,79,1.6),"U6":(209,67.5,6.2),"U7":(220.3,69.3,2.0),"U8":(207,84.95,1.7),"U11":(212.8,88.542,2.6),
   "U12":(218.8,62.45,2.0),"U13":(177.95,90.4,1.9),"U14":(174.025,65.35,1.9),"U15":(141.75,84.65,1.8),"D1":(108.3,65.6,1.5),
   "L1":(135.26,73.2,2.8),"L2":(151.1,85,2.8),"J1":(133.05,90.8,6.2)}
pages={l:mu.open(f"{pre}{l}.pdf")[0] for l in ("F.Cu","F.Mask","F.Paste")}
k=72/25.4; TILE=560
def ink(l,cx,cy,h,bit):
    z=TILE/(2*h)/k
    c=mu.Rect((cx-h)*k,(cy-h)*k,(cx+h)*k,(cy+h)*k)
    pm=pages[l].get_pixmap(matrix=mu.Matrix(z,z),clip=c,colorspace=mu.csGRAY,alpha=False)
    t=bytes(bit if v<128 else 0 for v in range(256)); d=pm.samples; o=bytearray(TILE*TILE)
    for y in range(min(TILE,pm.height)):
        r=d[y*pm.stride:y*pm.stride+min(TILE,pm.width)].translate(t); o[y*TILE:y*TILE+len(r)]=r
    return int.from_bytes(o,"big")
def col(c):
    v=[255,255,255]
    if c&1: v=[158,158,158]
    if c&2: v=[int(.55*x+.45*y) for x,y in zip(v,(230,25,25))]
    if c&4: v=[int(.4*x+.6*y) for x,y in zip(v,(0,153,153))]
    return v
PAL=[bytes(col(c&7)[ch] for c in range(256)) for ch in range(3)]
doc=mu.open(); cols=5; names=list(P); rows=-(-len(names)//cols); G=30
pg=doc.new_page(width=cols*(TILE+10),height=rows*(TILE+G+10))
for i,n in enumerate(names):
    cx,cy,h=P[n]
    code=sum(ink(l,cx,cy,h,bit) for l,bit in zip(pages,(1,2,4))).to_bytes(TILE*TILE,"big")
    im=bytearray(3*TILE*TILE)
    for ch in range(3): im[ch::3]=code.translate(PAL[ch])
    pm=mu.Pixmap(mu.csRGB,TILE,TILE,bytes(im),False)
    x=(i%cols)*(TILE+10); y=(i//cols)*(TILE+G+10)
    pg.insert_image(mu.Rect(x,y+G,x+TILE,y+G+TILE),pixmap=pm); pg.insert_text((x+6,y+22),f"{n}  ({2*h:g} mm wide)",fontsize=20)
pg.get_pixmap(matrix=mu.Matrix(.7,.7)).save(f"{out}/leadless.png")
