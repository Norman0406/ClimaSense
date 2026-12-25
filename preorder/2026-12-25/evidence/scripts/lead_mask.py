"""Mask expansion per pad (KiCad's own effective value) and mask dams between neighbouring openings, measured on the F_Mask/B_Mask Gerbers by check_fab's parser.
KiCad Python: lead_mask.py <board>"""
import sys, collections, math
import wx; wx.DisableAsserts()
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); MM = 1e-6
c = collections.defaultdict(set); boxes = []
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: continue
        for cu, mk, s in ((pcbnew.F_Cu, pcbnew.F_Mask, "F"), (pcbnew.B_Cu, pcbnew.B_Mask, "B")):
            if p.IsOnLayer(cu) and p.IsOnLayer(mk): c[round(p.GetSolderMaskExpansion(cu) * MM, 4)].add(f.GetReference() + ("" if s == "F" else "(B)"))
            if p.IsOnLayer(mk):
                poly = pcbnew.SHAPE_POLY_SET(); e = p.GetSolderMaskExpansion(cu) if p.IsOnLayer(cu) else 0
                p.TransformShapeToPolygon(poly, mk, e, 2000, pcbnew.ERROR_INSIDE); boxes.append((f.GetReference(), p.GetNumber(), s, poly, p.GetNetname()))
for k in sorted(c): print("expansion", k, len(c[k]), "parts:", " ".join(sorted(c[k])) if len(c[k]) < 45 else "%d parts" % len(c[k]))
res = []
for i in range(len(boxes)):
    for j in range(i):
        A, B = boxes[i], boxes[j]
        if A[2] != B[2]: continue
        ba, bb = A[3].BBox(), B[3].BBox()
        if ba.GetLeft() - bb.GetRight() > 2.5e5 or bb.GetLeft() - ba.GetRight() > 2.5e5 or ba.GetTop() - bb.GetBottom() > 2.5e5 or bb.GetTop() - ba.GetBottom() > 2.5e5: continue
        d = math.inf
        for oi in range(A[3].OutlineCount()):
            for v in range(A[3].Outline(oi).PointCount()):
                d = min(d, B[3].Outline(0).Distance(A[3].Outline(oi).CPoint(v)) * MM if not B[3].Contains(A[3].Outline(oi).CPoint(v)) else 0)
        for oi in range(B[3].OutlineCount()):
            for v in range(B[3].Outline(oi).PointCount()):
                d = min(d, A[3].Outline(0).Distance(B[3].Outline(oi).CPoint(v)) * MM if not A[3].Contains(B[3].Outline(oi).CPoint(v)) else 0)
        res.append((round(d, 3), A[0] + "." + A[1], B[0] + "." + B[1], A[2], "same net" if A[4] == B[4] else "OTHER NET"))
print("mask dams under 0.12 mm:")
seen = collections.defaultdict(list)
for r in sorted(res):
    if r[0] < .12: seen[(r[0], r[1].split(".")[0], r[2].split(".")[0], r[4])].append(r[1] + "/" + r[2])
for k, v in seen.items(): print("  ", k, len(v), v[:6])
