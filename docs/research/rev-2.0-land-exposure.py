"""Read the routed Rev 2.0 board with KiCad 10 Python. No board edits.

Measure intersections of copper outside nominal lands with the plotted mask
openings at three devices. Report the distance to other tracks, vias and
filled GND, excluding pads (checked separately by DRC). Distances in mm.
"""
from math import cos, radians, sin
from pathlib import Path
import wx

wx.DisableAsserts()
import pcbnew as pcb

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
    if ref == "U8":
        # Compare the actual opening with the previous 2.20 mm window, in memory.
        # BMP581 pp.69,71. The volume equivalent is NOT an achieved joint height.
        windows = [pad for pad in footprint.Pads() if pad.IsOnLayer(pcb.F_Mask)]
        assert len(windows) == 1 and len(pads) == 10
        width = windows[0].GetSize().x/1e6
        assert windows[0].GetSize().y == windows[0].GetSize().x
        lands = sum(poly(pad).Area() for pad in pads)/1e12
        deposits = sum(poly(pad, pcb.F_Paste).Area() for pad in pads)/1e12
        for expansion in (0, -50000):
            opening = poly(windows[0], pcb.F_Mask, expansion)
            span = width + 2*expansion/1e6
            margins = [span/2 - 1.05*(cos(radians(a))+sin(radians(a))) - .020
                       for a in (0, 1, 2)]
            wet = lands + area(opening, extra)
            print("U8 opening mm", round(span, 3), "remaining offset um at 0/1/2 deg",
                  [round(1000*m, 2) for m in margins], "exits mm2", area(opening, extra),
                  "uniform 25 um film / 100 um print", round(.025*wet/(.100*deposits), 4))
            if expansion == 0:
                # BMP5xy §7.1.7 fig. 11 omits the pad stack. Count no terminal
                # protrusion or finish. A raised local PCB surface reduces the
                # step available below the solder. These are scenarios, not specs.
                for step_um in (35, 25, 0):
                    joint_um = max(25, 50 - step_um)
                    print("U8 effective step um", step_um, "required solder um", joint_um,
                          "uniform film / nominal print", round(joint_um*wet/(100*deposits), 4))
                for retained in (.35, .40, .50):
                    print("U8 metal / nominal print", retained, "uniform film um",
                          round(100*deposits*retained/wet, 2))
    for pad in pads:
        # U8 has a combined opening. Clip each of its ten 0.225 mm exits
        # separately. The total above always uses the actual mask polygon.
        window = poly(pad, front, 225000 if ref == "U8" else pad.GetSolderMaskExpansion(front))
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
