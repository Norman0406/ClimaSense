#!/usr/bin/env python3
"""List every pad of a ClimaSense board as it is in the board file.

Measures the file, not the generator's intent: for each pad its number, net, position (board
frame and footprint frame), size, shape, solder mask opening, paste aperture, the paste
aperture's area ratio for a given stencil, and its drill. Written for the pre-order check of
revision 2.0 (docs/hardware/rev-2.0-preorder-check.md); it only reads the board.

Needs KiCad's own Python:
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" hardware/rev-2.0/tools/list_pads.py [board] [--json=file] [--ref=U8,U5]

Board frame: millimetres from the board's top-left corner, x right, y down, seen from the
component side. Footprint frame: the footprint's own, not rotated, x right, y down (the frame
a datasheet's top view is compared in).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import wx
wx.DisableAsserts()          # otherwise KiCad debug alerts pop up as dialogs
import pcbnew

HW = Path(__file__).resolve().parent.parent
ORIGIN = (100.0, 60.0)       # board origin on the sheet, as in gen_pcb.py
MM = 1e-6
STENCIL = 0.12               # mm; JLCPCB's default stencil thickness, for the area ratio

SHAPES = {pcbnew.PAD_SHAPE_CIRCLE: "circle", pcbnew.PAD_SHAPE_RECT: "rect", pcbnew.PAD_SHAPE_OVAL: "oval",
          pcbnew.PAD_SHAPE_ROUNDRECT: "roundrect", pcbnew.PAD_SHAPE_TRAPEZOID: "trapezoid",
          pcbnew.PAD_SHAPE_CHAMFERED_RECT: "chamfered", pcbnew.PAD_SHAPE_CUSTOM: "custom"}
ATTRS = {pcbnew.PAD_ATTRIB_SMD: "smd", pcbnew.PAD_ATTRIB_PTH: "pth", pcbnew.PAD_ATTRIB_NPTH: "npth",
         pcbnew.PAD_ATTRIB_CONN: "conn"}


def poly_area_bbox(poly):
    """Area (mm2), perimeter (mm) and bounding box (mm, sheet frame) of a SHAPE_POLY_SET."""
    if poly.OutlineCount() == 0:
        return 0.0, 0.0, None
    area = poly.Area() * MM * MM
    perimeter = 0.0
    for i in range(poly.OutlineCount()):
        o = poly.Outline(i)
        n = o.PointCount()
        pts = [(o.CPoint(k).x * MM, o.CPoint(k).y * MM) for k in range(n)]
        perimeter += sum(math.dist(pts[k], pts[(k + 1) % n]) for k in range(n))
    bb = poly.BBox()
    return area, perimeter, (bb.GetLeft() * MM, bb.GetTop() * MM, bb.GetRight() * MM, bb.GetBottom() * MM)


def layer_shape(pad, copper, layer, grow_xy):
    """The pad's shape on a technical layer: the copper shape grown by (dx, dy), as KiCad plots it."""
    poly = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(poly, copper, 0, 1000, pcbnew.ERROR_INSIDE)
    if grow_xy == (0, 0):
        return poly
    # KiCad plots mask and paste by changing the pad's size (rect, oval, roundrect) or by
    # inflating the outline (custom shapes); for the listing the size change is what counts
    size = pad.GetSize(copper)
    if pad.GetShape(copper) == pcbnew.PAD_SHAPE_CUSTOM or grow_xy[0] != grow_xy[1]:
        clone = pcbnew.PAD(pad)
        clone.SetSize(copper, pcbnew.VECTOR2I(size.x + 2 * grow_xy[0], size.y + 2 * grow_xy[1]))
        poly = pcbnew.SHAPE_POLY_SET()
        clone.TransformShapeToPolygon(poly, copper, 0, 1000, pcbnew.ERROR_INSIDE)
        return poly
    poly = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(poly, copper, grow_xy[0], 1000, pcbnew.ERROR_INSIDE)
    return poly


def outlines(poly):
    """The rings of a SHAPE_POLY_SET (outlines and holes) as point lists in the board frame (mm),
    for check_fab.py, which compares them with the Gerber apertures."""
    rings = []
    for i in range(poly.OutlineCount()):
        for k in range(-1, poly.HoleCount(i)):
            ring = poly.Outline(i) if k < 0 else poly.Hole(i, k)
            rings.append([[round(ring.CPoint(j).x * MM - ORIGIN[0], 4), round(ring.CPoint(j).y * MM - ORIGIN[1], 4)]
                          for j in range(ring.PointCount())])
    return rings


def mask_shape(pad, copper, margin):
    """The pad's solder mask opening as KiCad plots it: the copper shape grown by the margin on
    every side, its corners rounded by the margin (a rectangle becomes a RoundRect aperture of that
    radius, a chamfered or custom shape a polygon with arcs at its corners; seen in KiCad 10's
    Gerbers of this board, 2026-12-08)."""
    poly = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(poly, copper, margin, 1000, pcbnew.ERROR_INSIDE)
    return poly


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "") for a in sys.argv[1:] if a.startswith("--"))
    pcb = Path(args[0]).resolve() if args else HW / "climasense.kicad_pcb"
    only = set(opts["ref"].split(",")) if opts.get("ref") else None
    board = pcbnew.LoadBoard(str(pcb))
    rows = []
    for fp in sorted(board.GetFootprints(), key=lambda f: (f.GetReference().rstrip("0123456789"), int("0" + "".join(c for c in f.GetReference() if c.isdigit())))):
        ref = fp.GetReference()
        if only and ref not in only:
            continue
        fx, fy = fp.GetPosition().x * MM - ORIGIN[0], fp.GetPosition().y * MM - ORIGIN[1]
        rot = fp.GetOrientationDegrees()
        a = math.radians(rot)
        for pad in fp.Pads():
            copper = pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
            front = any(pad.IsOnLayer(l) for l in (pcbnew.F_Cu, pcbnew.F_Mask, pcbnew.F_Paste))
            back = not front
            if not pad.IsOnCopperLayer():            # a paste-only or mask-only aperture
                copper = pcbnew.B_Cu if back else pcbnew.F_Cu
            mask_layer, paste_layer = (pcbnew.B_Mask, pcbnew.B_Paste) if back else (pcbnew.F_Mask, pcbnew.F_Paste)
            px, py = pad.GetPosition().x * MM - ORIGIN[0], pad.GetPosition().y * MM - ORIGIN[1]
            # into the footprint's own frame: undo the footprint's rotation (counter-clockwise on screen, y down)
            dx, dy = px - fx, py - fy
            lx, ly = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
            size = pad.GetSize(copper)
            row = dict(ref=ref, footprint=str(fp.GetFPID().GetLibItemName()), value=fp.GetValue(),
                       fp_x=round(fx, 4), fp_y=round(fy, 4), fp_rot=rot, side="back" if fp.IsFlipped() else "front",
                       pad=pad.GetNumber(), net=pad.GetNetname(), type=ATTRS.get(pad.GetAttribute(), "?"),
                       shape=SHAPES.get(pad.GetShape(copper), "?"),
                       x=round(px, 4), y=round(py, 4), local_x=round(lx, 4), local_y=round(ly, 4),
                       size_x=round(size.x * MM, 4), size_y=round(size.y * MM, 4),
                       pad_rot=round((pad.GetOrientationDegrees() - rot) % 360, 2),
                       drill=(round(pad.GetDrillSizeX() * MM, 3), round(pad.GetDrillSizeY() * MM, 3)) if pad.HasHole() else None,
                       layers=[n for n, l in (("F.Cu", pcbnew.F_Cu), ("B.Cu", pcbnew.B_Cu), ("F.Mask", pcbnew.F_Mask),
                                              ("B.Mask", pcbnew.B_Mask), ("F.Paste", pcbnew.F_Paste), ("B.Paste", pcbnew.B_Paste))
                               if pad.IsOnLayer(l)])
            if pad.IsOnCopperLayer():
                shape = layer_shape(pad, copper, copper, (0, 0))
                area, _, bb = poly_area_bbox(shape)
                row["copper_area"] = round(area, 5)
                row["copper_poly"] = outlines(shape)
                row["copper_bbox"] = [round(bb[0] - ORIGIN[0], 4), round(bb[1] - ORIGIN[1], 4), round(bb[2] - ORIGIN[0], 4), round(bb[3] - ORIGIN[1], 4)]
            if pad.IsOnLayer(mask_layer):
                m = pad.GetSolderMaskExpansion(mask_layer)
                row["mask_margin"] = round(m * MM, 4)
                row["mask_x"], row["mask_y"] = round(size.x * MM + 2 * m * MM, 4), round(size.y * MM + 2 * m * MM, 4)
                row["mask_poly"] = outlines(mask_shape(pad, copper, m))
                # the opening's bounding box: for a custom shape (a ring) its size is not the anchor's
                if row.get("copper_bbox"):
                    cb = row["copper_bbox"]
                    row["mask_bbox"] = [round(cb[0] - m * MM, 4), round(cb[1] - m * MM, 4), round(cb[2] + m * MM, 4), round(cb[3] + m * MM, 4)]
            if pad.IsOnLayer(paste_layer):
                pm = pad.GetSolderPasteMargin(paste_layer)
                sx, sy = size.x * MM + 2 * pm.x * MM, size.y * MM + 2 * pm.y * MM
                row["paste_margin"] = (round(pm.x * MM, 4), round(pm.y * MM, 4))
                row["paste_x"], row["paste_y"] = round(sx, 4), round(sy, 4)
                shape = layer_shape(pad, copper, paste_layer, (pm.x, pm.y))
                area, perimeter, pb = poly_area_bbox(shape)
                row["paste_area"] = round(area, 5)
                row["paste_poly"] = outlines(shape)
                if pb:
                    row["paste_bbox"] = [round(pb[0] - ORIGIN[0], 4), round(pb[1] - ORIGIN[1], 4), round(pb[2] - ORIGIN[0], 4), round(pb[3] - ORIGIN[1], 4)]
                # area ratio: aperture area over the area of its walls
                row["area_ratio"] = round(area / (perimeter * STENCIL), 3) if perimeter else None
            rows.append(row)

    if "json" in opts:
        Path(opts["json"]).write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(f"{pcb.name}: {len(rows)} pads; stencil {STENCIL} mm for the area ratio")
    print(f"{'ref':<5}{'pad':<5}{'type':<5}{'shape':<10}{'board x':>8}{'board y':>8}{'local x':>9}{'local y':>9}"
          f"{'size x':>8}{'size y':>8}{'rot':>5}{'mask x':>8}{'mask y':>8}{'paste x':>8}{'paste y':>8}{'AR':>6}  net")
    last = None
    for r in rows:
        if r["ref"] != last:
            print(f"-- {r['ref']}  {r['footprint']}  ({r['value']})  at {r['fp_x']:.3f} / {r['fp_y']:.3f}, {r['fp_rot']:g} deg, {r['side']}")
            last = r["ref"]
        f = lambda k: f"{r[k]:>8.3f}" if r.get(k) is not None else f"{'-':>8}"
        ar = f"{r['area_ratio']:>6.2f}" if r.get("area_ratio") else f"{'-':>6}"
        print(f"{r['ref']:<5}{r['pad']:<5}{r['type']:<5}{r['shape']:<10}{r['x']:>8.3f}{r['y']:>8.3f}{r['local_x']:>9.3f}{r['local_y']:>9.3f}"
              f"{r['size_x']:>8.3f}{r['size_y']:>8.3f}{r['pad_rot']:>5.0f}{f('mask_x')}{f('mask_y')}{f('paste_x')}{f('paste_y')}{ar}  {r['net']}"
              + (f"  drill {r['drill'][0]}x{r['drill'][1]}" if r["drill"] else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
