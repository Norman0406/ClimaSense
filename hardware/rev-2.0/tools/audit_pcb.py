#!/usr/bin/env python3
"""Measure the routed ClimaSense board: track lengths, widths, supply resistance, parallel runs.

KiCad's design rule check says whether the board can be manufactured and matches the
schematic. It does not say whether a track is longer or thinner than it should be.
This script measures that, so the numbers in docs/hardware/layout.md can be reproduced.

1. Per net: routed length against the shortest possible connection of its pads
   (a minimum spanning tree over the pad centres), and the length at each width.
2. Supply paths: length and resistance along the tracks between two pads.
3. Nets that run side by side on the same layer.
4. Tidiness: a net crossing itself, a net with a loop in it, a track that meets a pad
   away from the pad's centre lines, a power track continuing as a thin one, and
   right-angle corners. The first two make the script fail: each was a real defect of
   the router at some point, and neither is visible to the rule check. The others are
   listings (pad entries to within 0.01 mm since 2026-12-07).
5. Pad balance (a listing, added for the pre-order check of 2026-12-04): how the copper
   meets each pad of the small two-terminal parts and of the leadless sensors, measured on
   the filled board. A part whose two pads heat or wet unequally in the oven lifts at one end
   or is pulled sideways; the listing flags the parts whose pads differ clearly. Since the second
   pre-order check (2026-12-07) it also gives the pour's spokes, the tracks and whether gen_pcb.py
   draws them by hand, land, paste and solder mask (copper exposed beyond a land), the nearest via
   with the mask between, a large part beside the pad, U2, U6 and D1 as well, every via within
   0.5 mm of a leadless part's land, and how the ground pads of the supply paths enter the pours.
   Supply paths may end in "pour"; a pad or via counts as reaching the pours only where the filled
   pour touches it (before, every ground pad and via left of the sensor slot did, U10's too).

6. The long edges (added 2026-12-05): the two edges JLCPCB attaches its assembly rails to and,
   unless it decides otherwise, scores with a V-cut. Lists the copper nearer than 1.0 mm to them
   and the two-terminal parts within 6 mm with the way they lie; fails if a pad, pour, track or
   via is nearer than 0.4 mm (JLCPCB's figure for a V-cut).
7. Labels on the back (added 2026-12-05): every test pad's name with what lies in it or near it.
   Fails if a via or a pad lies in a label or two labels stand less than 0.4 mm apart: the
   router keeps its own vias out of labels, hand-drawn ones are only seen here.
8. Silkscreen to pads (added 2026-12-08): every silkscreen item against the solder mask openings
   on its side; fails if one is nearer than JLCPCB's 0.15 mm ("Pad to Silkscreen"). KiCad's
   rule check does not measure this; gen_pcb.py's clear_silk keeps it.
9. Vias at the leadless parts (added 2026-12-08): fails if a via's drill is nearer than 0.35 mm
   to a land of one of them (JLCPCB's BGA design guide; route_board.py keeps its own vias there,
   hand-drawn ones are only seen here).
10. Areas a maker wants free of copper (added 2026-12-25, FORBIDDEN_COPPER): fails if a track, via, pour,
   foreign pad or other copper lies in one, or if the part is not on the board. The rule check only
   sees this where a footprint carries a keep-out area, and only on that area's layers.

Needs KiCad's own Python:
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" hardware/rev-2.0/tools/audit_pcb.py
"""

from __future__ import annotations

import heapq
import math
from collections import defaultdict
import sys
from pathlib import Path

import wx
wx.DisableAsserts()          # otherwise KiCad debug alerts pop up as dialogs
import pcbnew

HW = Path(__file__).resolve().parent.parent
# the board to audit: the project's, or another one given on the command line (gen_pcb.py --seeds)
PCB = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HW / "climasense.kicad_pcb"
ORIGIN = (100.0, 60.0)       # board origin on the sheet, as in gen_pcb.py
SLOT_X = 100.0               # the sensor slot (76.0 until the radar stretched the board, 2026-12-09); right of it ground is tracks. The pours end at
                             # x 90.75 since 2026-12-12 (POUR_X1 in gen_pcb.py); which pads, vias and track ends a pour reaches is read from its fill in load()
MM = 1e-6
RHO, COPPER = 1.72e-8, 35e-6  # ohm metre; 1 oz copper thickness in metres
VIA_OHMS = 1.2e-3            # one via: 0.3 mm hole, 1.6 mm long, 25 um of plating
NEAR = 0.45                  # edge-to-edge gap counted as "side by side", mm

# pad pairs whose connection carries supply current
SUPPLY_PATHS = (
    # Copper resistance on either side of the breaker. Add its on-resistance separately.
    ("/VBUS", "J1.A9", "U15.5", "USB connector to breaker, nearer pad"),
    ("/VBUS", "J1.A4", "U15.5", "USB connector to breaker, farther pad"),
    ("/VBUS", "C42.1", "U15.5", "direct pair to breaker"),
    ("/IN_PAIR", "C42.2", "C46.1", "direct pair midpoint"),
    ("/VBUS", "C42.1", "R45.1", "bypass to damping resistor R45"),
    ("/VBUS", "C42.1", "R46.1", "bypass to damping resistor R46"),
    ("/USB_DAMP", "R45.2", "C45.1", "R45 to damped pair"),
    ("/USB_DAMP", "R46.2", "C45.1", "R46 to damped pair"),
    ("/DAMP_PAIR", "C45.2", "C47.1", "damped pair midpoint"),
    ("+5V", "U15.6", "U2.3", "breaker to buck converter input"),
    ("+5V", "U15.6", "C44.1", "breaker to local output capacitor"),
    ("+5V", "C1.1", "U2.3", "buck input capacitor to buck input"),
    ("+5V", "C37.1", "U2.3", "buck 100 nF input capacitor to buck input"),
    ("+5V", "U15.6", "U3.1", "breaker to sensor regulator input"),
    ("+3V3", "C2.1", "U4.2", "buck output capacitor to ESP32 supply pin"),
    ("+3V3", "C2.1", "D6.2", "buck output capacitor to discharge diode"),
    ("+5V", "D6.1", "U2.3", "discharge diode to buck input"),
    ("+3V3", "C7.1", "U16.3", "local bypass to reset supervisor"),
    ("+3V3", "C2.1", "U16.3", "buck output capacitor to reset supervisor"),
    ("+3V3", "C5.1", "U4.2", "ESP32 decoupling capacitor to its supply pin"),
    ("+3V3", "C6.1", "U4.2", "ESP32 100 nF capacitor to its supply pin"),
    ("+5V", "U15.6", "U13.6", "breaker to radar switch input"),
    ("/RADAR_5V", "U13.1", "J6.7", "radar switch to LD2412 supply pin"),
    ("+3V3", "C2.1", "U14.6", "buck output capacitor to LD2410S switch"),
    ("/RADAR_3V3", "U14.1", "J6.8", "LD2410S switch to LD2410S supply pin"),
    ("+3V3_SENS", "U3.5", "U6.7", "sensor regulator to SCD41 supply"),
    ("+3V3_SENS", "U3.5", "U6.19", "sensor regulator to SCD41 emitter supply"),
    ("+3V3_SENS", "U6.7", "U6.19", "SCD41 supply pin to its emitter supply pin"),
    ("+3V3_SENS", "C9.1", "U6.19", "SCD41 bulk capacitor to its emitter supply"),
    ("GND", "U6.21", "U3.2", "SCD41 ground back to sensor regulator"),
    ("+3V3_SENS", "U3.5", "U7.5", "sensor regulator to SGP41 heater supply"),
    ("GND", "U7.2", "U3.2", "SGP41 ground back to sensor regulator"),
    ("+3V3_SENS", "U3.5", "U8.10", "sensor regulator to BMP581"),
    ("+3V3_SENS", "U3.5", "U5.3", "sensor regulator to SHT45"),
    ("GND", "U5.4", "U3.2", "SHT45 ground back to sensor regulator"),
    # added for the pre-order check of 2026-12-04: the display supply and what was missing
    # since 2026-12-19 through the display fuse F1
    ("+3V3", "C2.1", "F1.1", "buck output capacitor to display fuse"),
    ("/EPD_3V3F", "F1.2", "L2.1", "display fuse to boost inductor"),
    ("/EPD_3V3F", "C25.1", "L2.1", "boost input capacitor to boost inductor"),
    ("+3V3", "C2.1", "J5.15", "buck output capacitor to panel supply pin"),
    ("+3V3", "C17.1", "J5.15", "panel supply capacitor to panel supply pin"),
    ("/EPD_SW", "L2.2", "Q1.3", "boost inductor to MOSFET drain"),
    ("/EPD_SW", "L2.2", "D2.2", "boost inductor to VGH diode"),
    ("/EPD_SW", "L2.2", "C26.1", "boost inductor to charge pump capacitor"),
    ("/EPD_RESE", "Q1.2", "R19.1", "MOSFET source to sense resistor"),
    ("/EPD_RESE", "R19.1", "J5.3", "sense resistor to panel pin RESE (no current)"),
    ("/EPD_GDR", "Q1.1", "J5.2", "MOSFET gate to panel pin GDR"),
    ("/EPD_VGH", "D2.1", "C27.1", "VGH diode to its capacitor"),
    ("/EPD_VGH", "D2.1", "J5.21", "VGH diode to panel pin"),
    ("/EPD_VGL", "D4.2", "C28.1", "VGL diode to its capacitor"),
    ("/EPD_VGL", "D4.2", "J5.23", "VGL diode to panel pin"),
    ("/EPD_PUMP", "C26.2", "D3.2", "charge pump capacitor to ground diode"),
    ("/EPD_PUMP", "C26.2", "D4.1", "charge pump capacitor to VGL diode"),
    ("/EPD_VDD", "C18.1", "J5.18", "panel core capacitor to panel pin"),
    ("+3V3", "C2.1", "D1.5", "buck output capacitor to LED anodes"),
    ("+3V3_SENS", "U3.5", "C4.1", "sensor regulator to its output capacitor"),
    ("+3V3_SENS", "C30.1", "U11.5", "microphone capacitor to its supply pin"),
    ("GND", "C30.2", "U11.3", "microphone capacitor ground to port ring"),
    ("+5V", "C3.1", "U3.1", "sensor regulator input capacitor to its input"),
    ("+5V", "C34.1", "U13.6", "radar switch input capacitor to its input"),
    ("+3V3", "C40.1", "U14.6", "LD2410S input capacitor to its switch"),
    ("/RADAR_3V3", "U14.1", "C41.1", "LD2410S switch to its output capacitor"),
    ("GND", "U14.5", "U14.7", "LD2410S switch ground pin to centre land"),
    ("GND", "U14.7", "C40.2", "LD2410S centre land to input cap. ground"),
    ("GND", "U14.7", "pour", "LD2410S switch centre land into the pours"),
    ("GND", "C41.2", "pour", "LD2410S output cap. ground into the pours"),
    ("/BUCK_SW", "U2.5", "L1.1", "buck switch pin to inductor"),
    ("+3V3", "L1.2", "C2.1", "buck inductor to output capacitor"),
    # added for the second pre-order check (2026-12-07): the protection switch's hand-drawn input,
    # output and ground, and the ground returns of the buck converter, the regulators and the
    # display's boost circuit. "pour" as the far end: the way from a ground pad into the pours
    # (a pad or via counts as reaching them only where the filled pour touches it).
    ("+5V", "U15.6", "C1.1", "breaker to buck input capacitor"),
    ("+5V", "U15.6", "C34.1", "breaker to radar switch input cap."),
    ("+5V", "U15.6", "C3.1", "breaker to sensor regulator input cap."),
    ("GND", "J1.A1", "pour", "USB connector ground pin A1 into the pours"),
    ("GND", "J1.B1", "pour", "USB connector ground pin B1 into the pours"),
    ("GND", "C46.2", "pour", "direct USB pair to pour"),
    ("GND", "C47.2", "pour", "damped USB pair to pour"),
    ("GND!", "U2.4", "C37.2", "buck ground pin to 100 nF input cap. ground, track alone"),
    ("GND", "U2.4", "C1.2", "buck ground pin to 22 uF input cap. ground"),
    ("GND", "U2.4", "pour", "buck ground pin into the pours"),
    ("GND", "C37.2", "pour", "buck 100 nF input capacitor ground into the pours"),
    ("GND", "C1.2", "pour", "buck input capacitor ground into the pours"),
    ("GND", "C2.2", "pour", "buck output capacitor ground into the pours"),
    ("GND", "C5.2", "pour", "ESP32 decoupling capacitor ground into the pours"),
    ("GND", "U3.2", "pour", "sensor regulator ground into the pours"),
    ("GND", "C3.2", "pour", "sensor regulator input cap. ground into the pours"),
    ("GND", "C4.2", "pour", "sensor regulator output cap. ground into the pours"),
    ("GND", "U13.5", "U13.7", "radar switch ground pin to its centre land"),
    ("GND", "U13.7", "C34.2", "radar switch centre land to input capacitor ground"),
    ("GND", "U13.7", "pour", "radar switch centre land into the pours"),
    ("GND", "C34.2", "pour", "radar switch input capacitor ground into the pours"),
    ("/RADAR_5V", "U13.1", "C35.1", "radar switch output to its capacitor"),
    ("GND", "C35.2", "pour", "radar output capacitor ground into the pours"),
    ("GND", "J6.6", "pour", "LD2412 ground pin into the pours"),
    ("GND", "J6.9", "pour", "LD2410S ground pin into the pours"),
    ("GND", "R19.2", "pour", "boost sense resistor ground into the pours"),
    ("GND", "C25.2", "pour", "boost input capacitor ground into the pours"),
    ("GND", "D3.1", "pour", "charge pump ground diode into the pours"),
    ("GND", "C27.2", "pour", "VGH capacitor ground into the pours"),
    ("GND", "C28.2", "pour", "VGL capacitor ground into the pours"),
)


PAD_LAYERS = {}      # pad name -> the copper layers it is on (the test pads are on the back)
POUR_PADS = set()    # ground pads the filled pour touches (spokes or solid), by name
POUR_VIAS = set()    # ground vias the filled pour touches on either layer, by rounded position
POUR_ENDS = set()    # ends of ground tracks that lie in the filled pour of their layer, by (rounded position, layer)
BOARD = []           # the loaded board, for pad_balance()

# Pad balance: the parts looked at, by footprint name, and what counts as "differs clearly"
BALANCE_TWO_PAD = ("R_0402", "R_0603", "R_0805", "C_0402", "C_0603", "C_0805", "D_SOD-123", "L_1008", "L_Sunlord")
# U11, U12: microphone, light sensor (2026-12-07); U2 (SOT-563), U6 (SCD41) and the LED D1 (2026-12-07, second pre-order check);
# U13, the radar's switch (2026-12-09, the risk review: the same TPS25200 as U10, left out when it was added)
BALANCE_LEADLESS = ("D1", "U2", "U5", "U6", "U7", "U8", "U11", "U12", "U13", "U14", "U15")
BALANCE_PASTE_APART = ("U11",)   # its stencil is drawn as pads of its own: the numbered lands carry no paste
BALANCE_RING = (0.05, 0.15)   # the ring round a pad in which the copper that enters it is measured, mm
BALANCE_NEAR = 1.0            # copper of the pad's net within this distance counts as attached, mm
BALANCE_VIA = 0.15            # a via nearer to a pad than this has no solder mask dam towards it, mm
BALANCE_RATIO, BALANCE_MIN = 2.5, 0.35   # entry widths differ clearly: by this factor and by this many mm
BALANCE_EXPOSED = 0.01      # mm2 of a pad's net exposed beyond its land in a mask opening that is listed as a difference
BALANCE_LARGE = 20.0        # mm2 of courtyard: a part this large (module, connectors, SCD41, L2, switches) can shade a pad in reflow
BALANCE_SHADE = 0.5         # a pad nearer than this to a large part's courtyard is listed, mm
BALANCE_VIA_LIST = 0.5      # every via nearer than this to a land of a leadless part is listed, mm
DRILL_TO_LEADLESS = 0.35    # mm, a via's drill to a land of those parts, at least (route_board.py, JLCPCB)


def load():
    board = pcbnew.LoadBoard(str(PCB))
    BOARD[:] = [board]
    pt = lambda v: (v.x * MM - ORIGIN[0], v.y * MM - ORIGIN[1])
    tracks, vias, pads, boxes = defaultdict(list), defaultdict(list), defaultdict(list), {}
    PAD_LAYERS.clear()
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias[t.GetNetname()].append(pt(t.GetPosition()))
        else:
            tracks[t.GetNetname()].append((pt(t.GetStart()), pt(t.GetEnd()), t.GetWidth() * MM, t.GetLayerName()))
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if not p.GetNetname():
                continue
            name = f"{fp.GetReference()}.{p.GetNumber()}"
            while name in boxes:                     # a second pad with the same number
                name += "'"
            pads[p.GetNetname()].append((name, pt(p.GetPosition())))
            bb = p.GetBoundingBox()
            boxes[name] = (*pt(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop())),
                           *pt(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom())))
            PAD_LAYERS[name] = {layer for layer, kicad in (("F.Cu", pcbnew.F_Cu), ("B.Cu", pcbnew.B_Cu)) if p.IsOnLayer(kicad)}
    # which ground pads and vias the filled pours reach (added 2026-12-07: before, every ground pad
    # and via left of SLOT_X counted as in the pour, also U10's, which is kept out of it)
    POUR_PADS.clear()
    POUR_VIAS.clear()
    fills = {layer: pcbnew.SHAPE_POLY_SET() for layer in (pcbnew.F_Cu, pcbnew.B_Cu)}
    for z in board.Zones():
        if not z.GetIsRuleArea() and z.GetNetname() == "GND" and z.IsFilled():
            for layer, fill in fills.items():
                if z.IsOnLayer(layer):
                    fill.Append(z.GetFilledPolysList(layer))
    for fill in fills.values():
        fill.Simplify()
    for fp in board.GetFootprints():
        seen = defaultdict(int)          # pads with the same number carry primes, as named above
        for p in fp.Pads():
            if not p.GetNetname():
                continue
            name = f"{fp.GetReference()}.{p.GetNumber()}" + "'" * seen[p.GetNumber()]
            seen[p.GetNumber()] += 1
            if p.GetNetname() != "GND":
                continue
            for layer, fill in fills.items():
                if not p.IsOnLayer(layer) or not fill.OutlineCount():
                    continue
                shape = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(shape, layer, pcbnew.FromMM(0.02), 2000, pcbnew.ERROR_OUTSIDE)
                shape.BooleanIntersection(fill)
                if shape.OutlineCount():
                    POUR_PADS.add(name)
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND":
            r = t.GetWidth(pcbnew.F_Cu) / 2 + pcbnew.FromMM(0.01)
            if any(fill.OutlineCount() and fill.SquaredDistance(t.GetPosition()) <= r * r for fill in fills.values()):
                x, y = pt(t.GetPosition())
                POUR_VIAS.add((round(x, 3), round(y, 3)))
    # a ground track that ends inside the filled pour of its layer is joined to it there, with no pad
    # and no via (2026-12-13: C35's and the microphone's run ends in the top pour at 89.6 / 31.7, and
    # the paths of both were read round the board's other side: 95.2 mm for C35's 10.3, of which
    # 9.1 mm lie outside the pour and the last 1.15 mm inside it)
    POUR_ENDS.clear()
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA" or t.GetNetname() != "GND":
            continue
        fill = fills.get(t.GetLayer())
        if fill is None or not fill.OutlineCount():
            continue
        for end in (t.GetStart(), t.GetEnd()):
            if fill.Contains(end):
                x, y = pt(end)
                POUR_ENDS.add(((round(x, 3), round(y, 3)), t.GetLayerName()))
    return tracks, vias, pads, boxes


def spanning_tree(points):
    """Length of the minimum spanning tree: no routing of these points can be shorter."""
    if len(points) < 2:
        return 0.0
    dist = [math.dist(points[0], q) for q in points]
    done, total = {0}, 0.0
    while len(done) < len(points):
        i = min((k for k in range(len(points)) if k not in done), key=lambda k: dist[k])
        total += dist[i]
        done.add(i)
        dist = [min(d, math.dist(points[i], q)) for d, q in zip(dist, points)]
    return total


def on_segment(p, a, b):
    length = math.dist(a, b)
    return (length > 1e-6 and abs(math.dist(a, p) + math.dist(p, b) - length) < 1e-4
            and math.dist(a, p) > 1e-4 and math.dist(p, b) > 1e-4)


def supply_path(net, start, end, tracks, vias, pads, boxes):
    """Lowest-resistance path along the tracks: (length mm, ohms, length below 0.3 mm,
    narrowest width mm, number of vias). A via counts VIA_OHMS; ground that reaches the pour
    counts nothing from there on. "GND!" is ground along its tracks alone, the pour not used."""
    use_pour = net == "GND"
    net = net.rstrip("!")
    key = lambda p: (round(p[0], 3), round(p[1], 3))
    ends = ({(key(p), layer) for a, b, _, layer in tracks[net] for p in (a, b)}
            | {(key(v), layer) for v in vias[net] for layer in ("F.Cu", "B.Cu")})
    # a track that runs across a pad without ending on it is connected to it all the same:
    # give it a point there (the one nearest the pad's centre)
    for name, centre in pads[net]:
        x0, y0, x1, y1 = boxes[name]
        for a, b, _, layer in tracks[net]:
            if layer != "F.Cu":
                continue
            d2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
            u = 0.0 if d2 == 0 else max(0.0, min(1.0, ((centre[0] - a[0]) * (b[0] - a[0]) + (centre[1] - a[1]) * (b[1] - a[1])) / d2))
            p = (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]))
            if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
                ends.add((key(p), layer))
    graph = defaultdict(list)

    def link(m, n, length=0.0, width=1.0):
        graph[m].append((n, length, width))
        graph[n].append((m, length, width))

    for a, b, width, layer in tracks[net]:               # split at T-junctions
        cuts = sorted((p for p, l in ends if l == layer and on_segment(p, a, b)), key=lambda p: math.dist(a, p))
        chain = [key(a), *cuts, key(b)]
        for m, n in zip(chain, chain[1:]):
            link((m, layer), (n, layer), math.dist(m, n), width)
        if use_pour:
            for m in (chain[0], chain[-1]):
                if (m, layer) in POUR_ENDS:              # the track ends in the filled pour
                    link((m, layer), "pour")
    for v in vias[net]:
        link((key(v), "F.Cu"), (key(v), "B.Cu"), width=-1.0)       # width -1 marks a via
        if use_pour and key(v) in POUR_VIAS:
            link((key(v), "B.Cu"), "pour")
    for name, centre in pads[net]:                       # a pad joins everything ending on it
        x0, y0, x1, y1 = boxes[name]
        for node in [n for n in graph if isinstance(n, tuple) and n[1] == "F.Cu"]:
            if x0 - 0.01 <= node[0][0] <= x1 + 0.01 and y0 - 0.01 <= node[0][1] <= y1 + 0.01:
                link(name, node)
        if use_pour and name in POUR_PADS:               # a pad the pour reaches (spokes or solid)
            link(name, "pour")
    if start not in graph or end not in graph:
        return None
    best = {start: (0.0, 0.0, 0.0, 9.0, 0)}              # ohms, length, thin length, narrowest, vias
    heap, count = [(0.0, 0, start)], 0
    while heap:
        ohms, _, node = heapq.heappop(heap)
        if node == end:
            return best[node][1], ohms, best[node][2], best[node][3], best[node][4]
        if ohms > best[node][0] + 1e-12:
            continue
        for other, length, width in graph[node]:
            via = width < 0
            r = ohms + (VIA_OHMS if via else RHO * (length / 1000) / (width / 1000 * COPPER) if length else 0.0)
            if other not in best or r < best[other][0] - 1e-12:
                here = best[node]
                best[other] = (r, here[1] + length, here[2] + (length if 0 < width < 0.3 else 0.0),
                               min(here[3], width) if length and not via else here[3], here[4] + (1 if via else 0))
                count += 1
                heapq.heappush(heap, (r, count, other))
    return None


def tidiness(tracks, vias, pads, boxes):
    """Things the rule check cannot see. Returns (lines to print, number of defects)."""
    key = lambda p: (round(p[0], 3), round(p[1], 3))
    out, defects = [], 0

    def pad_at(net, p, layer):
        for name, _ in pads[net]:
            x0, y0, x1, y1 = boxes[name]
            if layer == "F.Cu" and x0 - 0.02 <= p[0] <= x1 + 0.02 and y0 - 0.02 <= p[1] <= y1 + 0.02:
                return name
        return None

    def cross(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    def touches(p, a, b):
        return abs(math.dist(a, p) + math.dist(p, b) - math.dist(a, b)) < 1e-6

    # 1. a net crossing itself
    found = []
    for net, segs in tracks.items():
        for i, (a, b, _, la) in enumerate(segs):
            for c, d, _, lb in segs[i + 1:]:
                if la == lb and cross(a, b, c) * cross(a, b, d) < -1e-9 and cross(c, d, a) * cross(c, d, b) < -1e-9:
                    den = (a[0] - b[0]) * (c[1] - d[1]) - (a[1] - b[1]) * (c[0] - d[0])
                    u = ((a[0] - c[0]) * (c[1] - d[1]) - (a[1] - c[1]) * (c[0] - d[0])) / den
                    x = (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]))
                    # a branch that starts on a diagonal track is a T, not a crossing: its end
                    # lies on the other track only to within the rounding of KiCad's coordinates
                    if min(math.dist(x, e) for e in (a, b, c, d)) < 1e-3:
                        continue
                    if not pad_at(net, x, la):
                        found.append(f"   {net} on {la} at ({x[0]:.1f}, {x[1]:.1f})")
    out.append(f"A net crossing itself: {len(found) or 'none'}")
    out += found
    defects += len(found)

    # 2. a net with a loop: two ways round between the same points (ground has its pours)
    found = []
    for net, segs in tracks.items():
        if net == "GND":
            continue
        points = defaultdict(set)
        for a, b, _, layer in segs:
            points[layer] |= {key(a), key(b)}
        for v in vias[net]:
            points["F.Cu"].add(key(v))
            points["B.Cu"].add(key(v))
        parent = {}

        def find(x):
            while parent.setdefault(x, x) != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b, _, layer in segs:
            chain = sorted((p for p in points[layer] if touches(p, a, b)), key=lambda p: math.dist(a, p))
            for m, n in zip(chain, chain[1:]):
                u = ("pad", pad_at(net, m, layer)) if pad_at(net, m, layer) else (m, layer)
                w = ("pad", pad_at(net, n, layer)) if pad_at(net, n, layer) else (n, layer)
                if u == w:
                    continue
                if find(u) == find(w):
                    found.append(f"   {net} on {layer}, closed by the piece ({m[0]:.1f}, {m[1]:.1f}) - ({n[0]:.1f}, {n[1]:.1f})")
                else:
                    parent[find(u)] = find(w)
        for v in vias[net]:
            parent[find((key(v), "F.Cu"))] = find((key(v), "B.Cu"))
    out.append(f"A net with a loop in it: {len(found) or 'none'}")
    out += found
    defects += len(found)

    # 3. a track meeting a pad away from its centre lines. A straight piece into a pad must run
    #    along the pad's centre line in its own direction (a horizontal one on the horizontal
    #    line, a vertical one on the vertical line), a diagonal must end on one of them; 0.01 mm
    #    allowed. Until 2026-12-07 0.06 mm was allowed on either line, because pads are not all
    #    on the routing grid; the router now moves its entries onto the centre lines, and
    #    Norman's review found hand-drawn tracks 0.025 to 0.05 mm beside them ("Can we include a
    #    general 'centered' rule?"). A listing for now: the board had 89 such entries then, router
    #    and hand-drawn, most of them 0.01 to 0.05 mm. The SHT45's pads are exempt: tracks may not
    #    reach their centres.
    found = []
    for net, segs in tracks.items():
        for a, b, width, layer in segs:
            for name, centre in pads[net]:
                if name.startswith("U5.") or layer != "F.Cu" or layer not in PAD_LAYERS.get(name, {"F.Cu"}):
                    continue
                x0, y0, x1, y1 = boxes[name]
                inside = [p for p in (a, b) if x0 <= p[0] <= x1 and y0 <= p[1] <= y1]
                if len(inside) != 1 or min(x1 - x0, y1 - y0) >= 1.2:
                    continue
                q = inside[0]
                if abs(a[1] - b[1]) < 1e-6:
                    off = abs(q[1] - centre[1])
                elif abs(a[0] - b[0]) < 1e-6:
                    off = abs(q[0] - centre[0])
                else:
                    off = min(abs(q[0] - centre[0]), abs(q[1] - centre[1]))
                if off > 0.01 + 1e-6:        # 0.01 mm itself is allowed: a land 0.01 mm beside a grid line is not listed
                    found.append(f"   {net} at {name}: {off:.3f} mm off, piece ({a[0]:.3f}, {a[1]:.3f}) - ({b[0]:.3f}, {b[1]:.3f})")
    off_centre = sorted(set(found))
    out.append(f"Tracks meeting a pad off its centre lines: {len(off_centre) or 'none'}")
    out += off_centre

    # 4. right angles between two pieces of one track, outside pads
    ends = defaultdict(list)
    for net, segs in tracks.items():
        for a, b, _, layer in segs:
            ends[(key(a), layer, net)].append(key(b))
            ends[(key(b), layer, net)].append(key(a))
    via_points = {key(v) for vs in vias.values() for v in vs}
    corners = []
    for (v, layer, net), others in ends.items():
        if len(others) == 2 and v not in via_points and not pad_at(net, v, layer):
            p, q = others
            turn = abs(math.degrees(math.atan2(p[1] - v[1], p[0] - v[0]) - math.atan2(q[1] - v[1], q[0] - v[0]))) % 360
            if min(turn, 360 - turn) < 100:
                corners.append(f"   {net} on {layer} at ({v[0]:.1f}, {v[1]:.1f})")
    out.append(f"Right-angle or sharper corners outside pads: {len(corners) or 'none'}")
    out += corners

    # 5. jogs: a piece of 0.25 mm or less between two pieces that meet at 45 degrees or run
    #    parallel shows as a bump at the turn (2026-11-24, Norman). A short piece between two at
    #    a right angle is a cut corner and does not count. route_board.py removes them (dejog);
    #    what is listed here it could not remove without coming too close to other copper.
    def plain(v, layer, net):
        return len(ends[(v, layer, net)]) == 2 and v not in via_points and not pad_at(net, v, layer)

    width_of = {}
    for net, segs in tracks.items():
        for a, b, width, layer in segs:
            width_of[(key(a), key(b), layer, net)] = width_of[(key(b), key(a), layer, net)] = width
    jogs = []
    for net, segs in tracks.items():
        for a, b, width, layer in segs:
            a, b = key(a), key(b)
            if not 1e-6 < math.dist(a, b) <= 0.25 or not plain(a, layer, net) or not plain(b, layer, net):
                continue
            p = next((q for q in ends[(a, layer, net)] if q != b), None)
            q = next((r for r in ends[(b, layer, net)] if r != a), None)
            if p is None or q is None or math.dist(p, a) < 1e-6 or math.dist(q, b) < 1e-6:
                continue
            # where the track changes its width the short piece is the change (the SCD41's supply
            # link is thin for 0.8 mm past the sensor's vent hole)
            if abs(width_of[(p, a, layer, net)] - width) > 1e-6 or abs(width_of[(b, q, layer, net)] - width) > 1e-6:
                continue
            d1 = ((a[0] - p[0]) / math.dist(p, a), (a[1] - p[1]) / math.dist(p, a))
            d2 = ((q[0] - b[0]) / math.dist(q, b), (q[1] - b[1]) / math.dist(q, b))
            if d1[0] * d2[0] + d1[1] * d2[1] > 0.5:
                jogs.append(f"   {net} on {layer} at ({a[0]:.1f}, {a[1]:.1f}): {math.dist(a, b):.2f} mm")
    out.append(f"Jogs (a short piece between two that meet at 45 degrees or run parallel): {len(jogs) or 'none'}")
    out += jogs
    return out, defects


def hand_drawn_segments():
    """The tracks gen_pcb.py draws by hand (PREROUTED and the feeds), per (net, layer), as
    (start, end, width) in mm from the board's corner; None if gen_pcb.py cannot be read.
    Not among them: the two rows the bridge over the sensor slot starts with (fixed_tracks,
    set up inside gen_pcb's main())."""
    argv = sys.argv[:]
    sys.argv[:] = sys.argv[:1]          # gen_pcb.py reads its options when it is imported
    try:
        import gen_pcb
    except Exception:                   # noqa: BLE001 - the listing then says "hand-drawn: unknown"
        return None
    finally:
        sys.argv[:] = argv
    segs = defaultdict(list)
    groups = list(gen_pcb.PREROUTED)
    for name in ("SENSOR_BUS_FEEDS", "MIC_FEEDS", "SENS_EN_FEED", "TONGUE_SUPPLY_FEED", "PLUS5_FEED"):
        groups += list(getattr(gen_pcb, name, ()))
    for g in groups:
        for t in g["tracks"]:
            layer = "B.Cu" if len(t) > 2 and t[2] == "bottom" else "F.Cu"
            for a, b in zip(t[1], t[1][1:]):
                segs[(g["net"].lstrip("/"), layer)].append((a, b, t[0]))
    return segs


def _point_to_segment(p, a, b):
    d2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    u = 0.0 if d2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / d2))
    return math.dist(p, (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])))


def is_hand_drawn(hand, net, layer, a, b, width):
    """Whether a track of the board lies on a hand-drawn track of gen_pcb.py (same net, layer, width)."""
    if hand is None:
        return None
    return any(abs(w - width) < 0.011 and _point_to_segment(a, p, q) < 0.006 and _point_to_segment(b, p, q) < 0.006
               for p, q, w in hand.get((net.lstrip("/"), layer), ()))


def pad_balance(board, hand="gen_pcb", extra_pads=()):
    """How the copper meets each pad, on the filled board. Returns (lines to print, measures by pad name).

    Per pad: the width of same-net copper that crosses a ring 0.05 to 0.15 mm outside the pad
    (tracks, thermal spokes or solid pour alike: this is what carries heat away from the pad
    and what solder can follow under a mask opening), as a width in mm and as a share of the
    pad's perimeter; the pour's spokes (count and width) or a solid joint; the tracks that touch
    the pad, their widths and whether gen_pcb.py draws them by hand ("h"); the same-net copper
    within BALANCE_NEAR; the land, the paste on it (as a share of the land) and the solder mask
    (the opening set by the pad, or copper of the pad's net exposed beyond the land, or mask over
    the land); the gap to the nearest via of any net and the mask between them; the nearest large
    part (BALANCE_LARGE) whose courtyard comes within BALANCE_SHADE of the pad.
    (Extended for the pre-order check of 2026-12-07: spokes, tracks, mask, paste, shading,
    the parts U2, U6 and D1, and the list of vias near the lands of the leadless parts.)
    """
    F, err = pcbnew.F_Cu, 2000
    mm2 = MM * MM
    from list_pads import layer_shape                   # the mask and paste shapes as KiCad plots them
    if hand == "gen_pcb":
        hand = hand_drawn_segments()
    pt = lambda v: (v.x * MM - ORIGIN[0], v.y * MM - ORIGIN[1])
    net_copper = defaultdict(pcbnew.SHAPE_POLY_SET)     # tracks, pour and pads on the top layer, per net
    pour = defaultdict(pcbnew.SHAPE_POLY_SET)           # the pour alone
    tracks_f = defaultdict(list)                        # (start, end, width, hand-drawn) on the top layer
    vias = []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias.append((t.GetPosition(), t.GetWidth(F), t.GetNetname()))
        elif t.GetLayer() == F:
            t.TransformShapeToPolygon(net_copper[t.GetNetname()], F, 0, err, pcbnew.ERROR_INSIDE)
            a, b, w = pt(t.GetStart()), pt(t.GetEnd()), t.GetWidth() * MM
            tracks_f[t.GetNetname()].append((t.GetStart(), t.GetEnd(), w, is_hand_drawn(hand, t.GetNetname(), "F.Cu", a, b, w)))
    for z in board.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(F) and z.IsFilled():
            fill = z.GetFilledPolysList(F)
            net_copper[z.GetNetname()].Append(fill)
            pour[z.GetNetname()].Append(fill)
    pads = [(fp, p) for fp in board.GetFootprints() for p in fp.Pads() if p.IsOnLayer(F) and p.GetNetname()]
    net_pads = defaultdict(pcbnew.SHAPE_POLY_SET)       # the pads alone, per net
    for fp, p in pads:
        p.TransformShapeToPolygon(net_copper[p.GetNetname()], F, 0, err, pcbnew.ERROR_INSIDE)
        p.TransformShapeToPolygon(net_pads[p.GetNetname()], F, 0, err, pcbnew.ERROR_INSIDE)
    # the solder mask openings and the paste on the top: every pad's own and the footprints' mask shapes
    openings, paste, large = pcbnew.SHAPE_POLY_SET(), pcbnew.SHAPE_POLY_SET(), []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(pcbnew.F_Mask):
                m = p.GetSolderMaskExpansion(pcbnew.F_Mask)
                openings.Append(layer_shape(p, F, pcbnew.F_Mask, (m, m)))
            if p.IsOnLayer(pcbnew.F_Paste):
                m = p.GetSolderPasteMargin(pcbnew.F_Paste)
                paste.Append(layer_shape(p, F, pcbnew.F_Paste, (m.x, m.y)))
        for item in fp.GraphicalItems():
            if item.GetLayer() == pcbnew.F_Mask:
                item.TransformShapeToPolygon(openings, pcbnew.F_Mask, 0, err, pcbnew.ERROR_INSIDE)
        if not fp.GetReference().startswith(("H", "FH", "TP")):
            fp.BuildCourtyardCaches()
            yard = fp.GetCourtyard(pcbnew.F_CrtYd)
            if yard.OutlineCount() and yard.Area() * mm2 >= BALANCE_LARGE:
                large.append((fp.GetReference(), yard))
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_Mask:
            d.TransformShapeToPolygon(openings, pcbnew.F_Mask, 0, err, pcbnew.ERROR_INSIDE)
    for poly in [*net_copper.values(), *pour.values(), *net_pads.values(), openings, paste]:
        poly.Simplify()

    def grown(shape, by):
        out = pcbnew.SHAPE_POLY_SET(shape)
        out.Inflate(pcbnew.FromMM(by), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, err)
        return out

    def clipped(a, b):
        out = pcbnew.SHAPE_POLY_SET(a)
        out.BooleanIntersection(b)
        return out

    def measure(fp, p):
        net = p.GetNetname()
        shape = pcbnew.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(shape, F, 0, err, pcbnew.ERROR_INSIDE)
        outline = shape.Outline(0)
        corners = [outline.CPoint(k) for k in range(outline.PointCount())]
        perimeter = sum(math.dist((corners[k].x, corners[k].y), (corners[k - 1].x, corners[k - 1].y)) for k in range(len(corners))) * MM
        ring = grown(shape, BALANCE_RING[1])
        ring.BooleanSubtract(grown(shape, BALANCE_RING[0]))
        span = BALANCE_RING[1] - BALANCE_RING[0]
        entering = clipped(net_copper[net], ring)
        width = entering.Area() * mm2 / span
        spokes = clipped(pour[net], ring) if net in pour else pcbnew.SHAPE_POLY_SET()
        spoke_widths = sorted((spokes.Outline(k).Area() * mm2 / span for k in range(spokes.OutlineCount())), reverse=True)
        near = grown(shape, BALANCE_NEAR)
        near.BooleanSubtract(shape)
        attached = clipped(net_copper[net], near)
        # the tracks that touch the pad (ending on it or crossing it)
        box = shape.BBox()
        reach = pcbnew.FromMM(1.0)
        touching = []
        for a, b, w, drawn in tracks_f[net]:
            if (max(a.x, b.x) < box.GetLeft() - reach or min(a.x, b.x) > box.GetRight() + reach
                    or max(a.y, b.y) < box.GetTop() - reach or min(a.y, b.y) > box.GetBottom() + reach):
                continue
            if math.sqrt(shape.SquaredDistanceToSeg(pcbnew.SEG(a, b))) * MM <= w / 2 + 0.001:
                touching.append((round(w, 2), drawn))
        # solder mask: same-net copper exposed beyond the land, and mask over the land
        exposed = clipped(net_copper[net], clipped(openings, grown(shape, BALANCE_NEAR)))
        exposed.BooleanSubtract(net_pads[net])          # not the lands themselves, this one's or a neighbour's
        touch = grown(shape, 0.01)
        exposed_area = 0.0                              # only the exposed pieces that adjoin this land
        for k in range(exposed.OutlineCount()):
            piece = pcbnew.SHAPE_POLY_SET()
            piece.AddOutline(exposed.Outline(k))
            for h in range(exposed.HoleCount(k)):
                piece.AddHole(exposed.Hole(k, h))
            if clipped(piece, touch).OutlineCount():
                exposed_area += piece.Area() * mm2
        covered = pcbnew.SHAPE_POLY_SET(shape)
        covered.BooleanSubtract(openings)
        on_land = clipped(paste, shape)
        land = shape.Area() * mm2
        gap, gap_net, dam = 99.0, "", 99.0
        for pos, dia, n in vias:
            g = math.sqrt(shape.SquaredDistance(pos)) * MM - dia * MM / 2
            if g < gap:
                gap, gap_net, dam = g, n, math.sqrt(openings.SquaredDistance(pos)) * MM - dia * MM / 2
        shade_ref, shade_gap = "", 99.0
        for ref, yard in large:
            if ref == fp.GetReference():
                continue
            g = min(math.sqrt(yard.SquaredDistance(c)) * MM for c in corners + [p.GetPosition()])
            if g < shade_gap:
                shade_ref, shade_gap = ref, g
        size = p.GetSize(F)
        return dict(ref=fp.GetReference(), pad=p.GetNumber(), net=net, width=width, share=width / perimeter,
                    entries=entering.OutlineCount(), pour_entries=len(spoke_widths), spoke_widths=spoke_widths,
                    pour_width=sum(spoke_widths), solid=sum(spoke_widths) > 0.5 * perimeter,
                    tracks=sorted(touching, key=lambda t: -t[0]), attached=attached.Area() * mm2,
                    via=gap, via_net=gap_net, dam=dam, land=land,
                    exposed=exposed_area, covered=covered.Area() * mm2,
                    paste_area=on_land.Area() * mm2, paste_count=on_land.OutlineCount(),
                    size=(size.x * MM, size.y * MM), paste=on_land.OutlineCount() > 0 or p.IsOnLayer(pcbnew.F_Paste),
                    custom=p.GetShape(F) == pcbnew.PAD_SHAPE_CUSTOM,
                    shade=(shade_ref, shade_gap) if shade_gap < BALANCE_SHADE else None)

    def how(m):
        parts = []
        if m["solid"]:
            parts.append("solid pour")
        elif m["pour_entries"]:
            parts.append(f"{m['pour_entries']} spoke{'s' if m['pour_entries'] > 1 else ''} "
                         + "/".join(f"{w:.2f}" for w in m["spoke_widths"]))
        if m["tracks"]:
            parts.append("tr " + "/".join(f"{w:g}" + ("h" if drawn else "") for w, drawn in m["tracks"]))
        return ", ".join(parts) or ("copper passing" if m["width"] > 0.01 else "nothing")

    def mask(m):
        if m["covered"] > 0.001:
            return f"over {m['covered']:.2f}"
        return f"+{m['exposed']:.2f}" if m["exposed"] > 0.005 else "pad"

    def paste_text(m):
        if not m["paste_area"]:
            return "none"
        n = f"{m['paste_count']}x " if m["paste_count"] > 1 else ""
        return f"{n}{m['paste_area'] / m['land']:.0%}"

    out = ["Pad balance (top layer, filled board): copper entering each pad, in mm of width; listing only",
           "  how: 'solid pour', the pour's spokes (count, width at the pad), 'tr' the tracks touching the pad,",
           "  'h' drawn by hand in gen_pcb.py; mask: 'pad' = opening set by the pad's own edge, '+a' = a mm2 of",
           "  the pad's net exposed beyond the land, 'over a' = a mm2 of the land under mask; paste: share of",
           f"  the land; via: gap to the nearest via of any net / its net / mask between it and any opening;",
           f"  shade: a large part's courtyard (>= {BALANCE_LARGE:g} mm2) within {BALANCE_SHADE} mm",
           f"{'pad':<9}{'net':<17}{'land':>10}{'paste':>7}{'mask':>8}  {'how':<34}{'enters':>7}{'1 mm':>6}"
           f"{'via gap':>9}  {'via net':<13}{'dam':>5}  shade"]
    flagged = []
    by_ref, measures = defaultdict(list), {}
    for fp, p in pads:
        name = str(fp.GetFPID().GetLibItemName())
        ref = fp.GetReference()
        if name.startswith(BALANCE_TWO_PAD) or ref in BALANCE_LEADLESS:
            m = measure(fp, p)
            by_ref[ref].append(m)
            measures[f"{ref}.{p.GetNumber()}"] = m
        elif f"{ref}.{p.GetNumber()}" in extra_pads:
            measures[f"{ref}.{p.GetNumber()}"] = measure(fp, p)
    order = lambda r: (r.rstrip("0123456789"), int("0" + "".join(c for c in r if c.isdigit())))
    for ref in sorted(by_ref, key=order):
        ms = by_ref[ref]
        for m in ms:
            via = f"{m['via']:.2f}" if m["via"] < 2 else "-"
            vnet = (m["via_net"][-12:] if m["via"] < 2 else "")
            dam = ("open" if m["dam"] <= 0 else f"{m['dam']:.2f}") if m["via"] < 2 else ""
            shade = f"{m['shade'][0]} {m['shade'][1]:.2f}" if m["shade"] else ""
            out.append(f"{ref + '.' + m['pad']:<9}{m['net'][-16:]:<17}{m['size'][0]:>5.2f}x{m['size'][1]:<4.2f}"
                       f"{paste_text(m):>7}{mask(m):>8}  {how(m):<34}{m['width']:>7.2f}{m['attached']:>6.2f}"
                       f"{via:>9}  {vnet:<13}{dam:>5}  {shade}")
        reasons = []
        if ref in BALANCE_LEADLESS:
            # the small lands: not a centre pad (more than twice the median land) and not the
            # microphone's ring round its port
            ms = [m for m in ms if (m["paste"] or ref in BALANCE_PASTE_APART) and not m["custom"]]
            areas = sorted(m["land"] for m in ms)
            ms = [m for m in ms if m["land"] <= 2 * areas[len(areas) // 2]] if areas else ms
            widths = sorted(m["width"] for m in ms)
            median = widths[len(widths) // 2] if widths else 0.0
            ratios = sorted(m["paste_area"] / m["land"] for m in ms)
            paste_median = ratios[len(ratios) // 2] if ratios else 0.0
            exposures = sorted(m["exposed"] for m in ms)
            exposed_median = exposures[len(exposures) // 2] if exposures else 0.0
            for m in ms:
                if m["width"] > BALANCE_RATIO * max(median, 0.2) and m["width"] - median > BALANCE_MIN:
                    reasons.append(f"pad {m['pad']} takes {m['width']:.2f} mm of copper, the part's median is {median:.2f}")
                if m["via"] < BALANCE_VIA:
                    reasons.append(f"pad {m['pad']}: via ({m['via_net']}) {m['via']:.2f} mm from the land")
                if m["solid"] or m["pour_entries"]:
                    reasons.append(f"pad {m['pad']} joins the pour ({how(m)})")
                if m["covered"] > 0.001:
                    reasons.append(f"pad {m['pad']}: {m['covered']:.3f} mm2 of the land under mask")
                if abs(m["exposed"] - exposed_median) > BALANCE_EXPOSED:
                    reasons.append(f"pad {m['pad']}: {m['exposed']:.3f} mm2 of its net's copper exposed beyond the land, "
                                   f"the part's median {exposed_median:.3f}")
                if abs(m["paste_area"] / m["land"] - paste_median) > 0.1:
                    reasons.append(f"pad {m['pad']}: paste {m['paste_area'] / m['land']:.0%} of the land, the part's median {paste_median:.0%}")
        elif len(ms) == 2:
            a, b = ms
            lo, hi = sorted((a, b), key=lambda m: m["width"])
            if hi["width"] > BALANCE_RATIO * max(lo["width"], 0.2) and hi["width"] - lo["width"] > BALANCE_MIN:
                reasons.append(f"pad {hi['pad']} takes {hi['width']:.2f} mm of copper ({how(hi)}), pad {lo['pad']} {lo['width']:.2f} mm ({how(lo)})")
            if a["solid"] != b["solid"]:
                s, o = (a, b) if a["solid"] else (b, a)
                reasons.append(f"pad {s['pad']} solid in the pour, pad {o['pad']} {how(o)}")
            elif min(a["pour_entries"], b["pour_entries"]) == 1 and max(a["pour_entries"], b["pour_entries"]) >= 3:
                reasons.append(f"spokes: pad {a['pad']} {a['pour_entries']}, pad {b['pad']} {b['pour_entries']}")
            if (a["via"] < BALANCE_VIA) != (b["via"] < BALANCE_VIA):
                near = a if a["via"] < BALANCE_VIA else b
                reasons.append(f"a via {near['via']:.2f} mm from pad {near['pad']} only")
            if abs(a["land"] - b["land"]) > 1e-4:
                reasons.append("the two lands differ in size")
            if abs(a["paste_area"] - b["paste_area"]) > 0.05 * max(a["paste_area"], b["paste_area"], 1e-6):
                reasons.append("the two paste apertures differ")
            if max(a["exposed"], b["exposed"]) > BALANCE_EXPOSED and min(a["exposed"], b["exposed"]) < 0.5 * max(a["exposed"], b["exposed"]):
                e = a if a["exposed"] > b["exposed"] else b
                reasons.append(f"pad {e['pad']} has {e['exposed']:.3f} mm2 of copper exposed beyond the land, the other not")
            if max(a["covered"], b["covered"]) > 0.001:
                reasons.append("mask over a land")
            if bool(a["shade"]) != bool(b["shade"]):
                s = a if a["shade"] else b
                reasons.append(f"pad {s['pad']} only is {s['shade'][1]:.2f} mm from {s['shade'][0]}'s courtyard")
        if reasons:
            flagged.append(f"   {ref}: " + "; ".join(reasons))
    out.append(f"Parts whose pads differ clearly: {len(flagged) or 'none'}")
    out += flagged

    # every via near a land of the leadless parts, any net (tented: the 'dam' is the mask between
    # the via's copper and the nearest opening)
    out.append("")
    out.append(f"Vias within {BALANCE_VIA_LIST} mm of a land of the leadless parts (gap copper to copper, mm)")
    out.append(f"{'pad':<9}{'pad net':<17}{'via at':>14}  {'via net':<17}{'gap':>6}{'dam':>6}")
    near_vias = []
    for fp, p in pads:
        if fp.GetReference() not in BALANCE_LEADLESS:
            continue
        shape = pcbnew.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(shape, F, 0, err, pcbnew.ERROR_INSIDE)
        for pos, dia, n in vias:
            g = math.sqrt(shape.SquaredDistance(pos)) * MM - dia * MM / 2
            if g < BALANCE_VIA_LIST:
                dam = math.sqrt(openings.SquaredDistance(pos)) * MM - dia * MM / 2
                x, y = pt(pos)
                near_vias.append((fp.GetReference(), p.GetNumber(), p.GetNetname(), x, y, n, g, dam))
    for ref, num, net, x, y, n, g, dam in sorted(near_vias, key=lambda v: (order(v[0]), v[6])):
        out.append(f"{ref + '.' + num:<9}{net[-16:]:<17}{x:>7.2f},{y:>6.2f}  {n[-16:]:<17}{g:>6.2f}"
                   f"{('open' if dam <= 0 else f'{dam:.2f}'):>6}")
    if not near_vias:
        out.append("   none")
    return out, measures


EDGE_LIST, EDGE_MIN, EDGE_PARTS = 1.0, 0.4, 6.0     # mm from a long edge: listed, not allowed, parts listed
LABEL_NEAR, LABEL_APART = 0.3, 0.4                  # mm: a via this near a label is listed; labels at least this far apart


def leadless_drill(board):
    """Vias whose drill is nearer than DRILL_TO_LEADLESS to a land of the leadless parts:
    (lines, defects). JLCPCB's BGA design guide: "Drill to BGA pad spacing 0.35: solder mask may
    expand over via if subceeded"; route_board.py keeps its vias there (2026-12-08)."""
    err = pcbnew.FromMM(0.001)
    lands = []
    for fp in board.GetFootprints():
        if fp.GetReference() not in BALANCE_LEADLESS:
            continue
        for p in fp.Pads():
            for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                if p.IsOnLayer(layer) and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
                    shape = pcbnew.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(shape, layer, 0, err, pcbnew.ERROR_INSIDE)
                    lands.append((f"{fp.GetReference()}.{p.GetNumber()}", shape))
    found = []
    for t in board.GetTracks():
        if t.GetClass() != "PCB_VIA":
            continue
        pos = t.GetPosition()
        for name, shape in lands:
            d = math.sqrt(shape.SquaredDistance(pos)) * MM - t.GetDrillValue() * MM / 2
            if d < DRILL_TO_LEADLESS - 0.0005:
                found.append((d, name, pos.x * MM - ORIGIN[0], pos.y * MM - ORIGIN[1], t.GetNetname()))
    out = [f"Via drills nearer than {DRILL_TO_LEADLESS} mm to a land of the leadless parts: {len(found) or 'none'}"]
    out += [f"   {name:<8} via {net[-16:]:<16} at {x:6.2f}, {y:5.2f}: drill {d:.3f} mm from the land"
            for d, name, x, y, net in sorted(found)]
    return out, len(found)


# Areas a maker wants free of copper: part, area (x0, y0, x1, y1 in mm from the part's origin, unrotated), layers
# ("part side" or "all"), the maker's words and where they stand. The part's own lands are allowed in it. The areas
# stand here once more, apart from the footprints' keep-outs, so that a keep-out which is missing, too small or on one
# layer only is noticed (2026-12-25, Norman).
FORBIDDEN_COPPER = (
    ("U4", (-9.0, -12.75, 9.0, -6.75), "all", "antenna: keepout zone (Espressif, ESP32-C6-WROOM-1 datasheet, pin layout and land pattern)"),
    ("U5", (-0.75, -0.75, 0.75, 0.75), "all", "humidity sensor: \"There shall be no copper under the sensor other than at the pin pads\" (Sensirion, SHT4x datasheet 7.3, figure 17)"),
    ("U8", (-1.0, -1.0, 1.0, 1.0), "all", "pressure sensor: \"We do not recommend vias or traces under the BMP581\" (Bosch, BST-BMP581-DS004, section 8.2)"),
    ("U12", (-0.70, -0.59, 0.70, 0.59), "part side", "light sensor: metal strip between its lands (Vishay, VEML6031X00 datasheet, page 12)"),
    ("SW1", (-1.0, 0.30, 1.0, 1.50), "part side", "button: area without pattern (Alps Alpine, SKRT drawing 2)"),
    ("SW2", (-1.0, 0.30, 1.0, 1.50), "part side", "button: area without pattern (Alps Alpine, SKRT drawing 2)"),
)
FORBIDDEN_LEAST = 0.0005     # mm2: less than this is rounding
LAND_EXIT = 0.1              # mm: a land may be left outwards by a track no wider than itself; U8's end 0.055 mm inside its package's edge


def forbidden_copper(board):
    """Copper in the areas of FORBIDDEN_COPPER, measured on the filled board: (lines, defects)."""
    err = pcbnew.FromMM(0.001)
    parts = {fp.GetReference(): fp for fp in board.GetFootprints()}
    copper = [layer for layer in board.GetEnabledLayers().CuStack()]
    out, defects = ["Areas a maker wants free of copper (the part's own lands are allowed)"], 0

    def shape_of(item, layer):
        shape = pcbnew.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(shape, layer, 0, err, pcbnew.ERROR_INSIDE)
        return shape

    def everything(layer):
        """(what it is, its shape) for all copper on a layer."""
        for t in board.GetTracks():
            if t.IsOnLayer(layer):
                yield ("via " if t.GetClass() == "PCB_VIA" else "track ") + t.GetNetname(), shape_of(t, layer)
        for z in board.Zones():
            if not z.GetIsRuleArea() and z.IsOnLayer(layer):
                yield f"pour {z.GetZoneName() or z.GetNetname()}", pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(layer))
        for d in board.GetDrawings():
            if d.IsOnLayer(layer):
                yield "drawing", shape_of(d, layer)
        for ref, fp in parts.items():
            for p in fp.Pads():
                if p.IsOnLayer(layer) and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                    yield f"pad {ref}.{p.GetNumber()}", shape_of(p, layer)
            for g in fp.GraphicalItems():
                if g.IsOnLayer(layer):
                    yield f"drawing of {ref}", shape_of(g, layer)

    for ref, (x0, y0, x1, y1), layers, why in FORBIDDEN_COPPER:
        fp = parts.get(ref)
        if fp is None:
            out.append(f"   {ref:<4} not on the board: check the table   <-- {why}")
            defects += 1
            continue
        turn, at = fp.GetOrientation().AsRadians(), fp.GetPosition()
        flip = -1 if fp.IsFlipped() else 1
        found = []
        for layer in copper if layers == "all" else [fp.GetLayer()]:
            area = pcbnew.SHAPE_POLY_SET()
            area.NewOutline()
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                x *= flip
                area.Append(at.x + pcbnew.FromMM(x * math.cos(turn) + y * math.sin(turn)),
                            at.y + pcbnew.FromMM(-x * math.sin(turn) + y * math.cos(turn)))
            for p in fp.Pads():
                if p.IsOnLayer(layer):
                    land = pcbnew.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(land, layer, pcbnew.FromMM(0.002), err, pcbnew.ERROR_OUTSIDE)
                    area.BooleanSubtract(land)
                    away = p.GetPosition() - at
                    along_x = abs(away.x) > abs(away.y)
                    step = math.copysign(pcbnew.FromMM(LAND_EXIT), away.x if along_x else away.y)
                    land.Move(pcbnew.VECTOR2I(int(step), 0) if along_x else pcbnew.VECTOR2I(0, int(step)))
                    area.BooleanSubtract(land)
            for what, shape in everything(layer):
                if what.startswith(f"pad {ref}."):
                    continue
                shape.BooleanIntersection(area)
                size = shape.Area() * MM * MM
                if size > FORBIDDEN_LEAST:
                    found.append((size, board.GetLayerName(layer), what))
        out.append(f"   {ref:<4} {'free' if not found else f'{len(found)} in it'}   {why}")
        out += [f"        {layer}: {what}, {size:.3f} mm2   <--" for size, layer, what in sorted(found, reverse=True)]
        defects += len(found)
    return out, defects


def long_edges(board):
    """What stands near the two long edges: (lines, defects)."""
    box = board.GetBoardEdgesBoundingBox()
    top = min(box.GetTop(), box.GetBottom()) * MM + 0.05 - ORIGIN[1]          # the outline is drawn 0.1 mm wide
    height = box.GetHeight() * MM - 0.1
    off = lambda y0, y1: min(y0 - top, top + height - y1)
    found, defects = {}, 0
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            y, r = t.GetPosition().y * MM - ORIGIN[1], t.GetWidth(pcbnew.F_Cu) * MM / 2
            d, kind = off(y - r, y + r), "via"
        else:
            ys, w = (t.GetStart().y * MM - ORIGIN[1], t.GetEnd().y * MM - ORIGIN[1]), t.GetWidth() * MM / 2
            d, kind = off(min(ys) - w, max(ys) + w), "track"
        if d < EDGE_LIST:
            found.setdefault((kind, t.GetNetname()), []).append(d)
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu):
                bb = pad.GetBoundingBox()
                d = off(bb.GetTop() * MM - ORIGIN[1], bb.GetBottom() * MM - ORIGIN[1])
                if d < EDGE_LIST:
                    found.setdefault(("pad", f"{fp.GetReference()}.{pad.GetNumber()} {pad.GetNetname()}"), []).append(d)
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            if z.IsOnLayer(layer) and z.GetFilledPolysList(layer).OutlineCount():
                bb = z.GetFilledPolysList(layer).BBox()
                found.setdefault(("pour", f"{z.GetNetname()} {board.GetLayerName(layer)}"), []).append(
                    off(bb.GetTop() * MM - ORIGIN[1], bb.GetBottom() * MM - ORIGIN[1]))
    out = [f"The long edges (the assembly rails' edges): copper nearer than {EDGE_LIST} mm"]
    for (kind, name), ds in sorted(found.items()):
        bad = min(ds) < EDGE_MIN - 1e-6
        defects += bad
        out.append(f"  {kind:<6}{name:<34}{min(ds):>6.2f} mm ({len(ds)})" + ("   NEARER THAN A V-CUT ALLOWS" if bad else ""))
    if not found:
        out.append("  none")
    out.append(f"Two-terminal parts within {EDGE_PARTS} mm of a long edge, nearest first (a part lying across the edge")
    out.append(" is bent along its length when a rail is snapped off; one lying along it is not)")
    rows = []
    for fp in board.GetFootprints():
        pads = [pad for pad in fp.Pads() if pad.IsOnLayer(pcbnew.F_Cu) and pad.GetNumber()]
        if len(pads) != 2 or fp.GetReference().startswith("TP"):
            continue
        boxes = [pad.GetBoundingBox() for pad in pads]
        d = off(min(b.GetTop() for b in boxes) * MM - ORIGIN[1], max(b.GetBottom() for b in boxes) * MM - ORIGIN[1])
        if d <= EDGE_PARTS:
            dx = abs(pads[0].GetPosition().x - pads[1].GetPosition().x)
            dy = abs(pads[0].GetPosition().y - pads[1].GetPosition().y)
            rows.append((d, f"  {fp.GetReference():<5}{str(fp.GetFPID().GetLibItemName()):<22}{d:>6.2f} mm   "
                            + ("along the edge" if dx > dy else "across")))
    out += [row for _, row in sorted(rows)]
    return out, defects


def back_labels(board):
    """Every label on the back with what lies in it or near it: (lines, defects)."""
    def box(shape):
        return (shape.GetLeft() * MM - ORIGIN[0], shape.GetTop() * MM - ORIGIN[1],
                shape.GetRight() * MM - ORIGIN[0], shape.GetBottom() * MM - ORIGIN[1])

    def disc_gap(b, x, y, r):
        return math.hypot(max(b[0] - x, 0, x - b[2]), max(b[1] - y, 0, y - b[3])) - r

    def box_gap(a, b):
        return math.hypot(max(b[0] - a[2], a[0] - b[2], 0), max(b[1] - a[3], a[1] - b[3], 0))

    labels = [(t.GetText(), box(t.GetEffectiveTextShape().BBox())) for t in board.GetDrawings()
              if t.GetClass() == "PCB_TEXT" and t.GetLayer() == pcbnew.B_SilkS]
    # the serial number's field (gen_pcb.py's SERIAL_FIELD), a filled rectangle JLCPCB prints the number into
    labels += [("S/N", box(g.GetBoundingBox())) for g in board.GetDrawings()
               if g.GetClass() == "PCB_SHAPE" and g.GetLayer() == pcbnew.B_SilkS
               and g.GetShape() == pcbnew.SHAPE_T_RECT and g.IsSolidFill()]
    vias = [(v.GetPosition().x * MM - ORIGIN[0], v.GetPosition().y * MM - ORIGIN[1], v.GetWidth(pcbnew.B_Cu) * MM / 2,
             v.GetNetname()) for v in board.GetTracks() if v.GetClass() == "PCB_VIA"]
    pads = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.IsOnLayer(pcbnew.B_Mask) or pad.GetDrillSize().x > 0:
                r = max(pad.GetSize(pcbnew.B_Cu).x, pad.GetSize(pcbnew.B_Cu).y, pad.GetDrillSize().x, pad.GetDrillSize().y) * MM / 2
                pads.append((pad.GetPosition().x * MM - ORIGIN[0], pad.GetPosition().y * MM - ORIGIN[1], r,
                             f"{fp.GetReference()}.{pad.GetNumber()}"))
    out, defects = [f"Labels on the back ({len(labels)}): what lies in each or within {LABEL_NEAR} mm of it"], 0
    for text, b in sorted(labels, key=lambda item: (item[1][0], item[1][1])):
        notes = []
        for x, y, r, net in vias:
            gap = disc_gap(b, x, y, r)
            if gap < 0:
                notes.append(f"VIA IN IT ({net}, {x:.1f} / {y:.1f})")
                defects += 1
            elif gap < LABEL_NEAR:
                notes.append(f"via {gap:.2f} mm ({net})")
        for x, y, r, name in pads:
            if disc_gap(b, x, y, r) < 0:
                notes.append(f"PAD IN IT ({name})")
                defects += 1
        for other, b2 in labels:
            if (other, b2) != (text, b) and box_gap(b, b2) < LABEL_APART - 1e-6:
                notes.append(f"{other} ONLY {box_gap(b, b2):.2f} mm AWAY")
                defects += 1
        out.append(f"  {text:<5} at {b[0]:6.2f} / {b[1]:5.2f}   " + ("; ".join(notes) or "clear"))
    return out, defects


SILK_TO_PAD = 0.15     # mm, JLCPCB's "Pad to Silkscreen" (gen_pcb.py's clear_silk keeps it)
SILK_ERR = 0.001       # mm: round shapes are measured as straight pieces this far outside them
SILK_LIST = 5          # the nearest items listed


def silk_to_pads(board):
    """Every silkscreen item (outlines, marks, rings, labels) against the solder mask openings on its
    side: (lines, defects). An item nearer than SILK_TO_PAD to an opening is a defect. Both shapes
    are measured as KiCad cuts them into straight pieces, SILK_ERR outside the true outline, so the
    distance found is at most 2 * SILK_ERR short of the true one, never above it."""
    err = pcbnew.FromMM(SILK_ERR)
    sides = {pcbnew.F_SilkS: (pcbnew.F_Mask, pcbnew.F_Cu), pcbnew.B_SilkS: (pcbnew.B_Mask, pcbnew.B_Cu)}

    def polygon(item, layer, grow=0):
        ps = pcbnew.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(ps, layer, grow, err, pcbnew.ERROR_OUTSIDE)
        return ps

    def points(ps):
        for o in range(ps.OutlineCount()):
            for chain in [ps.Outline(o)] + [ps.Hole(o, h) for h in range(ps.HoleCount(o))]:
                for i in range(chain.PointCount()):
                    yield chain.CPoint(i)

    def distance(a, b):
        both = pcbnew.SHAPE_POLY_SET(a)
        both.BooleanIntersection(b)
        if both.OutlineCount():
            return 0.0
        return math.sqrt(min(min(b.SquaredDistance(p) for p in points(a)),
                             min(a.SquaredDistance(p) for p in points(b)))) * MM

    openings = {layer: [] for layer in sides}
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            for silk, (mask, cu) in sides.items():
                if pad.IsOnLayer(mask):
                    ps = polygon(pad, cu, pad.GetSolderMaskExpansion(mask))
                    openings[silk].append((f"{fp.GetReference()}.{pad.GetNumber()}", ps, ps.BBox()))
        for g in fp.GraphicalItems():
            for silk, (mask, _) in sides.items():
                if g.GetLayer() == mask:
                    ps = polygon(g, mask)
                    openings[silk].append((f"{fp.GetReference()} (mask)", ps, ps.BBox()))
    items = []
    for fp in board.GetFootprints():
        for g in list(fp.GraphicalItems()) + [fp.Reference(), fp.Value()]:
            if g.GetLayer() in sides and (g.GetClass() == "PCB_SHAPE" or g.IsVisible()):
                items.append((fp.GetReference(), g))
    items += [("board", g) for g in board.GetDrawings() if g.GetLayer() in sides]
    found = []
    for owner, g in items:
        body = polygon(g, g.GetLayer())
        box = body.BBox()
        box.Inflate(pcbnew.FromMM(1.0))
        near = [(d, name) for name, ps, pb in openings[g.GetLayer()] if box.Intersects(pb)
                for d in [distance(body, ps)]]
        if not near:
            continue
        d, name = min(near)
        what = g.GetText() if g.GetClass() == "PCB_TEXT" or g.GetClass() == "PCB_FIELD" else g.GetShapeStr()
        c = g.GetBoundingBox().GetCenter()
        found.append((d, owner, what, c.x * MM - ORIGIN[0], c.y * MM - ORIGIN[1], name))
    found.sort()
    bad = [f for f in found if f[0] < SILK_TO_PAD]
    out = [f"Silkscreen to the solder mask openings ({len(items)} items; JLCPCB: at least {SILK_TO_PAD} mm): "
           + (f"{len(bad)} item(s) nearer" if bad else f"the {SILK_LIST} nearest")]
    for d, owner, what, x, y, name in bad or found[:SILK_LIST]:
        flag = "   TOO NEAR" if d < SILK_TO_PAD else ""
        out.append(f"  {d:6.3f} mm  {owner:<6} {what:<12} at {x:6.2f} / {y:5.2f}   nearest {name}{flag}")
    return out, len(bad)


def side_by_side(tracks):
    """Length over which two different nets run within NEAR of each other on one layer."""
    points = defaultdict(list)
    for net, segments in tracks.items():
        for a, b, width, layer in segments:
            n = max(1, int(math.dist(a, b) / 0.1))
            for k in range(n + 1):
                p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                points[(layer, int(p[0]), int(p[1]))].append((net, p, width))
    pairs = defaultdict(float)
    for (layer, cx, cy), here in points.items():
        around = [q for dx in (-1, 0, 1) for dy in (-1, 0, 1) for q in points.get((layer, cx + dx, cy + dy), ())]
        for net, p, width in here:
            close = {other for other, q, w in around if other != net and math.dist(p, q) - (width + w) / 2 < NEAR}
            for other in close:
                pairs[tuple(sorted((net, other)))] += 0.05      # each stretch is seen from both nets
    return pairs


def main() -> int:
    tracks, vias, pads, boxes = load()
    out = []
    out.append("Routed length against the shortest possible connection of the pads")
    out.append(f"{'net':<16}{'pads':>5}{'routed':>8}{'shortest':>9}{'ratio':>7}{'vias':>5}   length at each width, mm")
    rows = []
    for net in tracks:
        if net == "GND":
            continue
        length = sum(math.dist(a, b) for a, b, _, _ in tracks[net])
        widths = defaultdict(float)
        for a, b, width, _ in tracks[net]:
            widths[round(width, 2)] += math.dist(a, b)
        rows.append((net, len(pads[net]), length, spanning_tree([p for _, p in pads[net]]), widths, len(vias[net])))
    for net, n, length, low, widths, nv in sorted(rows, key=lambda r: -r[2] / max(r[3], 0.5)):
        text = ", ".join(f"{w:.2f}: {l:.1f}" for w, l in sorted(widths.items()))
        out.append(f"{net:<16}{n:>5}{length:>8.1f}{low:>9.1f}{length / max(low, 0.5):>7.2f}{nv:>5}   {text}")
    out.append("(pads have a size, so short nets can come out slightly below 1.00)")

    out.append("")
    out.append("Supply paths along the tracks (1 oz copper)")
    out.append(f"{'path':<50}{'mm':>7}{'mOhm':>7}{'thin mm':>9}{'narrowest':>11}{'vias':>6}")
    for net, a, b, what in SUPPLY_PATHS:
        found = supply_path(net, a, b, tracks, vias, pads, boxes)
        if found is None:
            out.append(f"{what:<50}  no path found ({net} {a} -> {b})")
        else:
            narrow = f"{found[3]:.2f}" if found[3] < 9 else "pour"
            out.append(f"{what:<50}{found[0]:>7.1f}{found[1] * 1000:>7.1f}{found[2]:>9.1f}{narrow:>11}{found[4]:>6}")
    out.append("('thin' is the part of the path narrower than 0.3 mm; a via counts 1.2 mOhm; ground paths end where")
    out.append(" they reach the pour, whose resistance is not counted)")

    out.append("")
    out.append(f"Nets running side by side on one layer (gap under {NEAR} mm), longest first")
    for (a, b), length in sorted(side_by_side(tracks).items(), key=lambda kv: -kv[1])[:15]:
        out.append(f"{length:>6.1f} mm   {a}  |  {b}")

    out.append("")
    out.append("Tidiness")
    lines, defects = tidiness(tracks, vias, pads, boxes)
    out += lines

    out.append("")
    ground_ends = [x for net, a, b, _ in SUPPLY_PATHS if net.startswith("GND") for x in (a, b) if x != "pour"]
    lines, measures = pad_balance(BOARD[0], extra_pads=set(ground_ends))
    out += lines
    # how the ground pads of the supply paths enter the pours: the top pour's spokes or a solid
    # joint, the tracks, and the ground vias the pour reaches within 1 mm of the pad
    out.append("")
    out.append("Ground pads of the supply paths: how each enters the pours (top layer; vias: pour-joined ground vias")
    out.append(" whose copper lies within 1 mm of the pad)")
    for name in dict.fromkeys(ground_ends):
        m = measures.get(name)
        if m is None:
            out.append(f"  {name:<8} not measured")
            continue
        x0, y0, x1, y1 = boxes[name]
        near = [v for v in vias["GND"] if (round(v[0], 3), round(v[1], 3)) in POUR_VIAS
                and math.hypot(max(x0 - v[0], 0, v[0] - x1), max(y0 - v[1], 0, v[1] - y1)) - 0.3 < 1.0]
        how = ("solid pour" if m["solid"] else f"{m['pour_entries']} spoke(s) " + "/".join(f"{w:.2f}" for w in m["spoke_widths"])
               if m["pour_entries"] else "no pour")
        tracks_text = "/".join(f"{w:g}" + ("h" if d else "") for w, d in m["tracks"]) or "-"
        out.append(f"  {name:<8} {how:<34} tracks {tracks_text:<18} {len(near)} via(s)"
                   + ("" if name in POUR_PADS else "   (the pour does not touch this pad)"))

    out.append("")
    lines, edge_defects = long_edges(BOARD[0])
    out += lines
    out.append("")
    lines, label_defects = back_labels(BOARD[0])
    out += lines
    out.append("")
    lines, silk_defects = silk_to_pads(BOARD[0])
    out += lines
    out.append("")
    lines, drill_defects = leadless_drill(BOARD[0])
    out += lines
    out.append("")
    lines, forbidden_defects = forbidden_copper(BOARD[0])
    out += lines

    text = "\n".join(out)
    print(text)
    (HW / "build").mkdir(exist_ok=True)
    (HW / "build" / "audit.txt").write_text(text + "\n", encoding="utf-8")
    if defects:
        print(f"\n{defects} defect(s): a net crosses itself or has a loop")
    if edge_defects:
        print(f"\n{edge_defects} defect(s): copper nearer to a long edge than a V-cut allows")
    if label_defects:
        print(f"\n{label_defects} defect(s): a via or a pad in a label on the back, or two labels too close")
    if silk_defects:
        print(f"\n{silk_defects} defect(s): silkscreen nearer than {SILK_TO_PAD} mm to a pad's solder mask opening")
    if drill_defects:
        print(f"\n{drill_defects} defect(s): a via's drill nearer than {DRILL_TO_LEADLESS} mm to a land of a leadless part")
    if forbidden_defects:
        print(f"\n{forbidden_defects} defect(s): copper in an area a maker wants free of it, or such a part is missing")
    return 1 if defects or edge_defects or label_defects or silk_defects or drill_defects or forbidden_defects else 0


if __name__ == "__main__":
    raise SystemExit(main())
