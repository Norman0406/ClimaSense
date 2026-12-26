"""Lead's own manufacturing checks (phase 6), from the board file through KiCad's API, not from the project's checkers.
Run with KiCad's Python: lead_mfg.py <board> <pads.json> <stencil mm>"""
import json, math, sys, collections
import wx; wx.DisableAsserts()
import pcbnew
MM = 1e-6
b = pcbnew.LoadBoard(sys.argv[1]); pads = json.load(open(sys.argv[2])); T = float(sys.argv[3])
OX, OY = 100.0, 60.0

def polyset(p, layer):
    s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, layer, 0, 5000, pcbnew.ERROR_INSIDE); return s
def area(s): return abs(s.Area()) * MM * MM
def perim(s):
    t = 0
    for i in range(s.OutlineCount()):
        o = s.Outline(i); t += o.Length() * MM
    return t
rows = []; masks = []; ep = collections.defaultdict(lambda: [0.0, 0.0, 0])
for f in b.GetFootprints():
    for p in f.Pads():
        ref = f.GetReference(); num = p.GetNumber()
        x, y = p.GetPosition().x * MM - OX, p.GetPosition().y * MM - OY
        if p.IsOnLayer(pcbnew.F_Paste):
            s = polyset(p, pcbnew.F_Paste); a, l = area(s), perim(s)
            bb = s.BBox(); w = min(bb.GetWidth(), bb.GetHeight()) * MM
            rows.append((a / (l * T), w / T, ref, num, round(x, 3), round(y, 3), a, bb.GetWidth()*MM, bb.GetHeight()*MM, str(f.GetFPID().GetLibItemName())))
        for cu, mk in ((pcbnew.F_Cu, pcbnew.F_Mask), (pcbnew.B_Cu, pcbnew.B_Mask)):
            if p.IsOnLayer(cu) and p.IsOnLayer(mk) and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                c, m = polyset(p, cu).BBox(), polyset(p, mk).BBox()
                masks.append((round((m.GetWidth() - c.GetWidth()) * MM / 2, 4), round((m.GetHeight() - c.GetHeight()) * MM / 2, 4), ref, num, "F" if cu == pcbnew.F_Cu else "B"))
print("== paste apertures:", len(rows), "stencil", T)
print("lowest area ratios (AR >= 0.66) and aspect ratios (>= 1.5)")
for r in sorted(rows)[:24]: print("  AR %.3f aspect %.2f  %s.%s  %.3f x %.3f  %s" % (r[0], r[1], r[2], r[3], r[7], r[8], r[9]))
print("AR < 0.66:", [(r[2], r[3], round(r[0], 3)) for r in rows if r[0] < .66], "aspect < 1.5:", [(r[2], r[3]) for r in rows if r[1] < 1.5])
print("== paste to copper per pad where unlike 100 %")
g = collections.defaultdict(lambda: [0.0, 0.0, 0])
for f in b.GetFootprints():
    ref = f.GetReference()
    cu, pa = {}, {}
    items = [(p, p.GetNumber()) for p in f.Pads()]
    for p, n in items:
        if p.IsOnLayer(pcbnew.F_Cu): cu.setdefault(n, pcbnew.SHAPE_POLY_SET()).Append(polyset(p, pcbnew.F_Cu))
    pastes = pcbnew.SHAPE_POLY_SET(); cnt = 0
    for p, n in items:
        if p.IsOnLayer(pcbnew.F_Paste): pastes.Append(polyset(p, pcbnew.F_Paste)); cnt += 1
    if not cnt: continue
    pastes.Simplify()
    for n, c in cu.items():
        c.Simplify(); i = pcbnew.SHAPE_POLY_SET(c); i.BooleanIntersection(pastes)
        cov = area(i) / area(c) if area(c) else 0
        if abs(cov - 1) > .02: print("  %s.%s copper %.3f mm2, paste on it %.3f mm2, %.1f %%" % (ref, n, area(c), area(i), 100 * cov))
    allcu = pcbnew.SHAPE_POLY_SET()
    for c in cu.values(): allcu.Append(c)
    allcu.Simplify(); out = pcbnew.SHAPE_POLY_SET(pastes); out.BooleanSubtract(allcu)
    if area(out) > .002: print("  %s: paste beside copper %.3f mm2 of %.3f" % (ref, area(out), area(pastes)))
print("== mask expansion per side (x, y): count")
cn = collections.Counter((m[0], m[1]) for m in masks)
for k, v in sorted(cn.items()): print("  ", k, v, sorted({"%s%s" % (m[2], "" if m[4] == "F" else "(B)") for m in masks if (m[0], m[1]) == k})[:26])
print("== copper to board edge")
bb = b.GetBoardEdgesBoundingBox()
print("  edge box", [round(v * MM, 3) for v in (bb.GetLeft() - OX/MM, bb.GetTop() - OY/MM, bb.GetRight() - OX/MM, bb.GetBottom() - OY/MM)])
L, TT, R, B = 100.0, 60.0, 227.0, 94.0
def ed(bx): return dict(left=bx.GetLeft()*MM - L, top=bx.GetTop()*MM - TT, right=R - bx.GetRight()*MM, bottom=B - bx.GetBottom()*MM)
best = collections.defaultdict(list)
for t in b.GetTracks():
    kind = "via" if t.GetClass() == "PCB_VIA" else "track"
    for k, v in ed(t.GetBoundingBox()).items(): best[kind, k].append((round(v, 3), t.GetNetname(), t.GetLayerName()))
for f in b.GetFootprints():
    for p in f.Pads():
        for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
            if p.IsOnLayer(lay) and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                for k, v in ed(polyset(p, lay).BBox()).items(): best["pad", k].append((round(v, 3), f.GetReference() + "." + p.GetNumber(), b.GetLayerName(lay)))
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for lay in z.GetLayerSet().CuStack():
        s = z.GetFilledPolysList(lay)
        for i in range(s.OutlineCount()):
            for k, v in ed(s.Outline(i).BBox()).items(): best["pour", k].append((round(v, 3), z.GetNetname(), b.GetLayerName(lay)))
for k in sorted(best): print("  ", k, sorted(set(best[k]))[:4])
print("== ceramic capacitors by distance to the long edges, connectors, screws")
holes = [(f.GetReference(), f.GetPosition().x*MM-OX, f.GetPosition().y*MM-OY) for f in b.GetFootprints() if "MountingHole" in str(f.GetFPID().GetLibItemName())]
for f in b.GetFootprints():
    if f.GetReference()[0] == "C":
        n = str(f.GetFPID().GetLibItemName()); x, y = f.GetPosition().x*MM-OX, f.GetPosition().y*MM-OY
        rot = round(f.GetOrientationDegrees()) % 180; cb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
        e = min(cb.GetTop()*MM - TT, B - cb.GetBottom()*MM)
        h = min((math.hypot(x-a, y-c), r) for r, a, c in holes)
        flag = "PERPENDICULAR to long edge" if rot == 90 else "parallel"
        if e < 3.5 or h[0] < 5 or "0805" in n or "1206" in n or "1210" in n: print("  %-4s %-18s at %.2f/%.2f %s, courtyard to long edge %.2f, screw %s %.1f" % (f.GetReference(), n, x, y, flag, e, h[1], h[0]))
