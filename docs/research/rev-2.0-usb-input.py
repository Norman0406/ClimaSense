"""Check the USB input proposal and draw both views. Run from repo root with KiCad 10 Python."""
from itertools import combinations, product
from pathlib import Path
from math import hypot
import subprocess, tempfile
import wx
wx.DisableAsserts()
import pcbnew as k

# Always draw the approved comparison against the direct-input baseline.
with tempfile.TemporaryDirectory() as tmp:
    baseline = Path(tmp) / "climasense.kicad_pcb"
    baseline.write_bytes(subprocess.check_output(
        ["git", "show", "c415074:hardware/rev-2.0/climasense.kicad_pcb"]))
    board = k.LoadBoard(str(baseline))
def bounds(bb):
    return tuple(round(x/1e6 - offset, 4) for x, offset in zip(
        (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()), (100,60,100,60)))

old, pads, supply = {}, [], set()
for f in board.GetFootprints():
    if f.GetLayer() != k.F_Cu or f.GetReference() == "PNL1":
        continue
    c = f.GetCourtyard(k.F_Cu)
    old[f.GetReference()] = bounds(c.BBox() if c.OutlineCount() else f.GetBoundingBox(False,False))
    for pad in f.Pads():
        pads.append((bounds(pad.GetBoundingBox()), pad.GetNetname()))
        if pad.GetNetname() == "+5V":
            supply.add(f.GetReference())
assert supply == set("C1 C3 C34 C37 J1 U2 U3 U13".split()), supply
new = {}
def reserve(ref,x,y,w,h):
    assert ref not in old
    new[ref] = (x-w/2,y-h/2,x+w/2,y+h/2)

# Planning envelopes only. 3 mm square reserves the 2 mm package and peripheral lands.
reserve("U15",41.75,24.65,3,3)
reserve("C42",40.15,27.85,3.06,1.56)
reserve("C44",44.45,24.65,2.05,3.49)
reserve("D5",46.95,24.65,2.39,4.79)
reserve("C43",42.95,27.4,1.91,1.02)
for n,(x,y) in enumerate([(36.6,20.75),(38.8,20.75),(36.6,21.95),(38.8,21.95),
                          (36.6,23.15),(38.8,23.15),(41.65,20.75),(41.65,21.95),
                          (44.25,20.75),(44.25,21.95)],34):
    reserve(f"R{n}",x,y,1.96,1.04)

def gap(a,b):
    return hypot(max(0,a[0]-b[2],b[0]-a[2]), max(0,a[1]-b[3],b[1]-a[3]))
gaps = [(gap(a,b),r,s) for (r,a),(s,b) in combinations((old|new).items(),2) if s in new]
print("Minimum envelope gap",min(gaps),"to existing",min(g for g in gaps if g[1] in old))
assert min(gaps)[0] > 0
for r,s in [('C42','J1'),('D5','L2'),('U15','C42'),('U15','C44')]:
    print(r,s,round(gap(new[r],(old|new)[s]),3))

# TI SLVSFC9C section 6.5. kOhm, uA, V. Initial tolerance plus TCR over 60 K.
def corners(top,bottom,tol,leak,threshold):
    scale = (1-tol,1+tol)
    v = [t*(1+top*a/(bottom*b))+i*top*a/1000
         for t,a,b,i in product(threshold,scale,scale,leak)]
    return min(v),max(v)
for pin,top,bottom,tol,leak in [('UV',392,150,.0025,(-.1,.1)),('OV',43,10,.016,(-.1,.1)),
                                ('PG',26.1,10,.0025,(-.1,.3))]:
    up = corners(top,bottom,tol,leak,(1.183,1.223))
    down = corners(top,bottom,tol,leak,(1.076,1.116))
    print(pin,'rising %.3f..%.3f falling %.3f..%.3f'%(*up,*down))
    if pin=='OV':
        assert down[0]>5.5 and up[1]<20
    else:
        assert up[1]<4.5 and down[0]>3.8
# TI Eq. 4, nominal only. C42 stays on VBUS. C44 joins the four old capacitors.
print("nominal rise ms, capacitor current mA",5/(2000/10000),(32.2+4.7)*2000/10000)
print("tolerance-only bulk uF",32*1.2+4.9*1.1)
# Include both series strings, even the one behind the damping resistors.
maximum = (10 + 4.7)/2*1.10*1.15
print("Both input pairs upper screen uF", maximum, "remaining before IC and board",10-maximum)
assert maximum < 10
# Constant-power sensitivity, including cable and eFuse on resistance. No transient model.
# Inputs from rev-2.0-preorder-evidence-2026-12-14, 3.3 V and two linear branches.
for name, buck, linear in [('TX+CO2',405.5,216),('TX+CO2+5V radar',405.5,408),
                           ('TX+CO2+3V3 radar',525.5,216),('stress+CO2+5V radar',1090,521)]:
    for vs,rc,eff in [(5,.10,.90),(4.75,.5,.80)]:
        v = vs
        for _ in range(30):
            ma = linear + 3.3*buck/(v*eff)
            v = vs - ma*(rc+.045)/1000
        print(name,vs,rc,eff,round(ma),"mA at",round(v,3),"V")

# Same top view and scale. Draw actual 5 V copper before, functional links after.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="532" viewBox="0 0 1040 532">',
     '<rect width="1040" height="532" rx="14" fill="#102132"/>']
def label(x,y,t,size=15,color='#edf6ff',align='middle'):
    svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" font-family="Segoe UI,Arial" font-weight="600" font-size="{size}">{t}</text>')
red,green,blue='#ff9476','#56e1bd','#9fbaff'
for index in (0,1):
    left=18+510*index
    label(left,32,['BASELINE    /    Direct USB supply','PROPOSAL    /    Protected supply'][index],20,[red,green][index],'start')
    svg.append(f'<svg x="{left}" y="48" width="494" height="380" viewBox="27 15 26 20" overflow="hidden">')
    svg.append('<rect x="27" y="15" width="26" height="19" fill="#20394a"/>')
    for x in range(28,53,2):
        for y in range(16,34,2):
            svg.append(f'<circle cx="{x}" cy="{y}" r=".04" fill="#5d798a"/>')
    def rect(b,fill,edge='none'):
        x,y,u,v=b
        svg.append(f'<rect x="{x}" y="{y}" width="{u-x}" height="{v-y}" rx=".09" fill="{fill}" stroke="{edge}" stroke-width=".045"/>')
    for b in old.values():
        rect(b,'#304e62','#698699')
    for b,n in pads:
        rect(b,red if n=='+5V' and (not index or b[0]<36) else green if n=='+5V' else '#506d80')
    def path(points,color,width=.17,dash=''):
        svg.append(f'<polyline points="{points}" stroke="{color}" stroke-width="{width}" stroke-linecap="round" fill="none" stroke-dasharray="{dash or "none"}"/>')
    if not index:
        for t in board.GetTracks():
            if t.GetNetname()!='+5V': continue
            if isinstance(t,k.PCB_VIA):
                p=t.GetPosition()
                svg.append(f'<circle cx="{p.x/1e6-100}" cy="{p.y/1e6-60}" r=".29" fill="{red}"/>')
            else:
                path(' '.join(f'{p.x/1e6-100},{p.y/1e6-60}' for p in (t.GetStart(),t.GetEnd())),red,t.GetWidth()/1e6)
    else:
        for r,b in new.items():
            rect(b,'#136154' if r=='U15' else '#214a50',green)
        path('30.65,27.13 30.65,24.75 30.1,24.2 30.1,19 37,19 39.6,21.6 39.6,26.4 39.4,27.85',red,.18,'.4 .2')
        path('44.45,25.5 46.95,26.25',green,.2,'.4 .2')
        path('35.45,27.13 35.45,24.85 35.85,24.45 37.65,24.45 39.6,26.4 40.8,25.5',red,.24,'.4 .2')
        path('42.6,25.5 44.45,25.5 44.45,28.45 46,30 53,30',green,.22,'.4 .2')
        path('42.6,25.5 43.3,24.8 43.3,18 42.4,17.1 36.74,17.1',green,.22,'.4 .2')
        path('40.4,17.1 40.4,18.7',green,.22,'.4 .2')
        path('40.4,23.8 40,23.4 40,20.2 37.55,20.2 37.55,17.6 36.74,17.6',blue,.13,'.26 .15')
    for r,b in (old|(new if index else {})).items():
        x,y,u,v=b
        if r not in ['U2','C1','U1','L2','C28','J1','R1','R2','D4'] and r not in new:continue
        label((x+u)/2,(y+v)/2+.2,{'U15':'U15','J1':'USB-C   J1'}.get(r,r),.85 if r in ('J1','U15') else .57)
    path('27,34 53,34','#c4deea',.07)
    path('28,16 28,16.3 33,16.3 33,16','#d6e4ef',.08)
    label(30.5,16,'5 mm',.62)
    svg.append('</svg>')
label(20,453,'USB input',17,red,'start')
label(150,453,'Protected 5 V',17,green,'start')
label(316,453,'Converter enable',17,blue,'start')
label(1020,453,'Dashed links show intent, not routed tracks',15,'#b9cfdd','end')
label(20,485,'J1 to C42   0.205 mm     /     D5 to display coil L2   0.610 mm     /     Gaps between planning envelopes',16,'#e4eef3','start')
label(20,513,'Same scale  ·  top view  ·  existing parts stay in place  ·  outgoing 5 V continues to sensors and radar',15,'#b9cfdd','start')
svg.append('</svg>')
Path('docs/images/rev-2.0/usb-input-proposal.svg').write_text('\n'.join(svg),encoding='utf8')

# Read the final project independently of the planning envelopes.
board = k.LoadBoard(str(Path("hardware/rev-2.0/climasense.kicad_pcb").resolve()))
parts = {f.GetReference(): f for f in board.GetFootprints()}
# Check the actual board against the assumptions of the input study. The two
# dampers must be parallel, with no DC path through them to the regulator.
for ref, value, nets in (
        ('R34','196k',('/UV_MID','/IN_UV')), ('R44','196k',('/VBUS','/UV_MID')),
        ('R35','150k',('/IN_UV','GND')), ('C42','10uF/25V',('/VBUS','/IN_PAIR')),
        ('C46','10uF/25V',('/IN_PAIR','GND')),
        ('R45','1R',('/VBUS','/USB_DAMP')), ('R46','1R',('/VBUS','/USB_DAMP')),
        ('C45','4.7uF/50V',('/USB_DAMP','/DAMP_PAIR')),
        ('C47','4.7uF/50V',('/DAMP_PAIR','GND'))):
    f = parts[ref]
    assert f.GetValue() == value, (ref, f.GetValue())
    assert {p.GetNumber(): p.GetNetname() for p in f.Pads()} == dict(zip(('1','2'),nets)), ref
for net, expected in [('/VBUS', 'J1 TP1 U15 R36 R44 C42 R45 R46'),
                      ('/IN_PAIR','C42 C46'), ('/DAMP_PAIR','C45 C47'),
                      ('/USB_DAMP','R45 R46 C45'), ('/UV_MID','R34 R44')]:
    refs = {ref for ref,f in parts.items() for pad in f.Pads() if pad.GetNetname()==net}
    assert refs == set(expected.split()), (net, refs)
print('Board input network matches the transient model')
gold = '#ffce6c'
colors = {"/VBUS": red, "+5V": green, "/BUCK_EN": blue, "/IN_PAIR": red, "/DAMP_PAIR": gold, "/USB_DAMP": gold, "/UV_MID": red}
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="520" viewBox="0 0 1050 520">',
       '<rect width="1050" height="520" fill="#102132"/>']
label(20,33,'Rev 2.0   /   USB input   ·   top view',21,green,'start')
svg.append('<svg x="20" y="50" width="616" height="440" viewBox="25 14 30 21.43" overflow="hidden">')
rect((25,14,55,34),'#20394a')
shown = set(new) | {'R44','R45','R46','C45','C46','C47','U2','C1','J1','U1','L2','R1','R2','C28'}
boxes = {}
for r in shown:
    c = parts[r].GetCourtyard(k.F_Cu)
    boxes[r] = bounds(c.BBox() if c.OutlineCount() else parts[r].GetBoundingBox(False,False))
for r in sorted(shown):
    rect(boxes[r],'#36556b','#7999ad')
    for pad in parts[r].Pads():
        if pad.GetNumber():
            color = colors.get(pad.GetNetname(),'#577489')
            if r == 'C47' and pad.GetNetname() == 'GND':
                color = gold
            rect(bounds(pad.GetBoundingBox()),color)
for t in board.GetTracks():
    color = colors.get(t.GetNetname())
    x,y = t.GetStart()
    u,v = t.GetEnd()
    x,y,u,v = [round(n/1e6-o,4) for n,o in zip((x,y,u,v),(100,60,100,60))]
    if t.GetNetname() == 'GND' and (53.7,31.5) in ((x,y),(u,v)):
        color = gold
    if not color:
        continue
    # Keep off-board continuations out of the legend in viewers that ignore
    # a nested SVG viewport. The only long feed crossing this edge is horizontal.
    if min(x,u) >= 55:
        continue
    if max(x,u) > 55:
        assert y == v
        x,u = min(x,55), min(u,55)
    if t.GetClass() == 'PCB_VIA':
        svg.append(f'<circle cx="{x}" cy="{y}" r=".3" fill="{color}"/>')
    else:
        path(f'{x},{y} {u},{v}',color,t.GetWidth()/1e6,'.32 .24' if t.GetLayer()==k.B_Cu else '')
for r in sorted(shown):
    x,y,u,v = boxes[r]
    a,b = (x+u)/2,(y+v)/2
    size = .55 if r.startswith('R') or r=='C43' else .76
    rect((a-size*1.1,b-size*.55,a+size*1.1,b+size*.55),'#102132')
    label(a,b+size*.34,r,size)
svg.append('</svg>')
for i,(title,detail,color) in enumerate([
    ('USB socket (J1)','Raw 5 V feeds the C42/C46 series pair.',red),
    ('Electronic breaker (U15)','Cuts power after a sustained overload.',green),
    ('Startup resistors (R44, R34, R35)','Set the minimum input voltage.',red),
    ('Main converter (U2)','Waits for power good, then makes 3.3 V.',blue),
    ('Clamp diode (D5)','Limits negative spikes on the output.',green),
    ('Damping branch (R45, R46, C45, C47)','Reduces ringing when USB is plugged in.',gold)]):
    label(660,75+70*i,title,18,color,'start')
    label(660,99+70*i,detail,15,'#d6e4ef','start')
label(660,485,'Solid tracks on front   /   dashed on back',15,'#d6e4ef','start')
svg.append('</svg>')
Path('docs/images/rev-2.0/usb-input-routed.svg').write_text('\n'.join(svg),encoding='utf8')
