"""Read the routed Rev 2.0 board with KiCad 10 Python. No board edits.

Measure intersections of copper outside nominal lands with the plotted mask
openings at three devices. Report the distance to other tracks, vias and
filled GND, excluding pads (checked separately by DRC). Distances in mm.
"""
from pathlib import Path

import pcbnew as pcb
import wx

wx.DisableAsserts()
board = pcb.LoadBoard(str(Path(__file__).resolve().parents[2] / "hardware/rev-2.0/climasense.kicad_pcb"))
front = pcb.F_Cu


def poly(item, layer=front, margin=0):
    result = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(result, layer, margin, 100, pcb.ERROR_INSIDE)
    return result


def combine(items):
    result = pcb.SHAPE_POLY_SET()
    for shape in items:
        result.BooleanAdd(shape)
    return result


def area(a, b):
    result = pcb.SHAPE_POLY_SET(a)
    result.BooleanIntersection(b)
    return round(result.Area() / 1e12, 6)


tracks = [t for t in board.GetTracks() if t.IsOnLayer(front)]
zones = [z for z in board.Zones() if z.IsOnLayer(front) and not z.GetIsRuleArea()]
assert zones and all(z.GetNetname() == "GND" for z in zones)
fills = [z.GetFilledPolysList(front) for z in zones]
for ref in ("U2", "U5", "U8"):
    footprint = board.FindFootprintByReference(ref)
    pads = [pad for pad in footprint.Pads() if pad.GetNumber()]
    x, y = footprint.GetPosition()
    # Limit the expensive clipping to the part and neighbouring tracks.
    local = [t for t in tracks
             if min(t.GetStart().x, t.GetEnd().x) - 3000000 < x < max(t.GetStart().x, t.GetEnd().x) + 3000000
             and min(t.GetStart().y, t.GetEnd().y) - 3000000 < y < max(t.GetStart().y, t.GetEnd().y) + 3000000]
    mask = combine(poly(pad, pcb.F_Mask, pad.GetSolderMaskExpansion(front))
                   for pad in footprint.Pads() if pad.IsOnLayer(pcb.F_Mask))
    extra = combine(fills + [poly(t) for t in local])
    extra.BooleanSubtract(combine(poly(pad) for pad in pads))
    print(ref, "total exposed additional copper mm2", area(mask, extra))
    for pad in pads:
        # U8 has a combined opening. Clip each of its ten 0.175 mm exits
        # separately. The total above always uses the actual mask polygon.
        window = poly(pad, front, 175000 if ref == "U8" else pad.GetSolderMaskExpansion(front))
        window.BooleanIntersection(mask)
        other = combine([poly(t) for t in local if t.GetNetCode() != pad.GetNetCode()]
                        + (fills if pad.GetNetname() != "GND" else []))
        lo, hi = 0, 1000000
        while hi - lo > 100:
            mid = (lo + hi) // 2
            if area(poly(pad, front, mid), other):
                hi = mid
            else:
                lo = mid
        print(pad.GetNumber(), area(window, extra), round(lo / 1e6, 4))
