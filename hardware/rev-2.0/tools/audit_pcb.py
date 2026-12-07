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
   or is pulled sideways; the listing flags the parts whose pads differ clearly.

6. The long edges (added 2026-12-05): the two edges JLCPCB attaches its assembly rails to and,
   unless it decides otherwise, scores with a V-cut. Lists the copper nearer than 1.0 mm to them
   and the two-terminal parts within 6 mm with the way they lie; fails if a pour, a track or a
   via is nearer than 0.4 mm (JLCPCB's figure for a V-cut).
7. Labels on the back (added 2026-12-05): every test pad's name with what lies in it or near it.
   Fails if a via or a pad lies in a label or two labels stand less than 0.4 mm apart: the
   router keeps its own vias out of labels, hand-drawn ones are only seen here.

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
SLOT_X = 76.0                # the ground pours end here (the sensor slot); right of it ground is tracks
MM = 1e-6
RHO, COPPER = 1.72e-8, 35e-6  # ohm metre; 1 oz copper thickness in metres
VIA_OHMS = 1.2e-3            # one via: 0.3 mm hole, 1.6 mm long, 25 um of plating
NEAR = 0.45                  # edge-to-edge gap counted as "side by side", mm

# pad pairs whose connection carries supply current
SUPPLY_PATHS = (
    ("VBUS", "J1.A9", "U10.6", "USB connector to protection switch, nearer pad"),
    ("VBUS", "J1.A4", "U10.6", "USB connector to protection switch, farther pad"),
    ("VBUS", "C29.1", "U10.6", "switch input capacitor to switch input"),
    ("+5V", "U10.1", "U2.3", "protection switch to buck converter input"),
    ("+5V", "C1.1", "U2.3", "buck input capacitor to buck input"),
    ("+5V", "U10.1", "U3.1", "protection switch to sensor regulator input"),
    ("+3V3", "C2.1", "U4.2", "buck output capacitor to ESP32 supply pin"),
    ("+3V3", "C5.1", "U4.2", "ESP32 decoupling capacitor to its supply pin"),
    ("+5V", "U10.1", "U9.1", "protection switch to Qwiic regulator input"),
    ("+3V3_QWIIC", "U9.5", "J2.2", "Qwiic regulator to connector"),
    ("+3V3_SENS", "U3.5", "U6.7", "sensor regulator to SCD41 supply"),
    ("+3V3_SENS", "U3.5", "U6.19", "sensor regulator to SCD41 emitter supply"),
    ("+3V3_SENS", "U6.7", "U6.19", "SCD41 supply pin to its emitter supply pin"),
    ("+3V3_SENS", "C9.1", "U6.19", "SCD41 bulk capacitor to its emitter supply"),
    ("GND", "U6.21", "U3.2", "SCD41 ground back to sensor regulator"),
    ("+3V3_SENS", "U3.5", "U7.5", "sensor regulator to SGP41 heater supply"),
    ("GND", "U7.2", "U3.2", "SGP41 ground back to sensor regulator"),
    ("+3V3_SENS", "U3.5", "U8.10", "sensor regulator to BMP580"),
    ("+3V3_SENS", "U3.5", "U5.3", "sensor regulator to SHT45"),
    ("GND", "U5.4", "U3.2", "SHT45 ground back to sensor regulator"),
    # added for the pre-order check of 2026-12-04: the display supply and what was missing
    ("+3V3", "C2.1", "L2.1", "buck output capacitor to boost inductor"),
    ("+3V3", "C25.1", "L2.1", "boost input capacitor to boost inductor"),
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
    ("+5V", "C3.1", "U3.1", "sensor regulator input capacitor to its input"),
    ("+5V", "C15.1", "U9.1", "Qwiic regulator input capacitor to its input"),
    ("+3V3_QWIIC", "U9.5", "C16.1", "Qwiic regulator to its output capacitor"),
    ("Net-(U2-SW)", "U2.2", "L1.1", "buck switch pin to inductor"),
    ("+3V3", "L1.2", "C2.1", "buck inductor to output capacitor"),
)


PAD_LAYERS = {}      # pad name -> the copper layers it is on (the test pads are on the back)
BOARD = []           # the loaded board, for pad_balance()

# Pad balance: the parts looked at, by footprint name, and what counts as "differs clearly"
BALANCE_TWO_PAD = ("R_0402", "R_0805", "C_0402", "C_0603", "C_0805", "D_SOD-123", "L_1008", "L_Sunlord")
BALANCE_LEADLESS = ("U5", "U7", "U8", "U10", "U11", "U12")   # U11, U12: microphone, light sensor (2026-12-07)
BALANCE_PASTE_APART = ("U11",)   # its stencil is drawn as pads of its own: the numbered lands carry no paste
BALANCE_RING = (0.05, 0.15)   # the ring round a pad in which the copper that enters it is measured, mm
BALANCE_NEAR = 1.0            # copper of the pad's net within this distance counts as attached, mm
BALANCE_VIA = 0.15            # a via nearer to a pad than this has no solder mask dam towards it, mm
BALANCE_RATIO, BALANCE_MIN = 2.5, 0.35   # entry widths differ clearly: by this factor and by this many mm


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
    counts nothing from there on."""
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
    for v in vias[net]:
        link((key(v), "F.Cu"), (key(v), "B.Cu"), width=-1.0)       # width -1 marks a via
        if net == "GND" and v[0] < SLOT_X:
            link((key(v), "B.Cu"), "pour")
    for name, centre in pads[net]:                       # a pad joins everything ending on it
        x0, y0, x1, y1 = boxes[name]
        for node in [n for n in graph if isinstance(n, tuple) and n[1] == "F.Cu"]:
            if x0 - 0.01 <= node[0][0] <= x1 + 0.01 and y0 - 0.01 <= node[0][1] <= y1 + 0.01:
                link(name, node)
        if net == "GND" and centre[0] < SLOT_X:          # on the main part pads sit in the pour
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
                if off > 0.01:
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


def pad_balance(board):
    """How the copper meets each pad, on the filled board. Returns the lines to print.

    Per pad: the width of same-net copper that crosses a ring 0.05 to 0.15 mm outside the pad
    (tracks, thermal spokes or solid pour alike: this is what carries heat away from the pad
    and what solder can follow under a mask opening), as a width in mm and as a share of the
    pad's perimeter; how many separate entries that is; the tracks ending on the pad; the
    same-net copper within BALANCE_NEAR; the gap to the nearest via of any net.
    """
    F, err = pcbnew.F_Cu, 2000
    mm2 = MM * MM
    net_copper = defaultdict(pcbnew.SHAPE_POLY_SET)     # tracks, pour and pads on the top layer, per net
    pour = defaultdict(pcbnew.SHAPE_POLY_SET)           # the pour alone
    track_ends = defaultdict(list)
    vias = []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias.append((t.GetPosition(), t.GetWidth(F), t.GetNetname()))
        elif t.GetLayer() == F:
            t.TransformShapeToPolygon(net_copper[t.GetNetname()], F, 0, err, pcbnew.ERROR_INSIDE)
            track_ends[t.GetNetname()].append((t.GetStart(), t.GetEnd(), t.GetWidth() * MM))
    for z in board.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(F) and z.IsFilled():
            fill = z.GetFilledPolysList(F)
            net_copper[z.GetNetname()].Append(fill)
            pour[z.GetNetname()].Append(fill)
    pads = [(fp, p) for fp in board.GetFootprints() for p in fp.Pads() if p.IsOnLayer(F) and p.GetNetname()]
    for fp, p in pads:
        p.TransformShapeToPolygon(net_copper[p.GetNetname()], F, 0, err, pcbnew.ERROR_INSIDE)
    for poly in list(net_copper.values()) + list(pour.values()):
        poly.Simplify()

    def grown(shape, by):
        out = pcbnew.SHAPE_POLY_SET(shape)
        out.Inflate(pcbnew.FromMM(by), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, err)
        return out

    def measure(fp, p):
        net = p.GetNetname()
        shape = pcbnew.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(shape, F, 0, err, pcbnew.ERROR_INSIDE)
        perimeter = sum(math.dist((o.CPoint(k).x, o.CPoint(k).y), (o.CPoint((k + 1) % o.PointCount()).x, o.CPoint((k + 1) % o.PointCount()).y))
                        for o in [shape.Outline(0)] for k in range(o.PointCount())) * MM
        ring = grown(shape, BALANCE_RING[1])
        ring.BooleanSubtract(grown(shape, BALANCE_RING[0]))
        entering = pcbnew.SHAPE_POLY_SET(net_copper[net])
        entering.BooleanIntersection(ring)
        width = entering.Area() * mm2 / (BALANCE_RING[1] - BALANCE_RING[0])
        spokes = pcbnew.SHAPE_POLY_SET(pour[net]) if net in pour else pcbnew.SHAPE_POLY_SET()
        spokes.BooleanIntersection(ring)
        near = grown(shape, BALANCE_NEAR)
        near.BooleanSubtract(shape)
        attached = pcbnew.SHAPE_POLY_SET(net_copper[net])
        attached.BooleanIntersection(near)
        bb = p.GetBoundingBox()
        ends = sorted({round(w, 2) for a, b, w in track_ends[net]
                       for q in (a, b) if bb.Contains(q)}, reverse=True)
        gap, gap_net = min(((math.sqrt(shape.SquaredDistance(pos)) * MM - dia * MM / 2, n) for pos, dia, n in vias),
                           default=(99.0, ""))
        return dict(ref=fp.GetReference(), pad=p.GetNumber(), net=net, width=width, share=width / perimeter,
                    entries=entering.OutlineCount(), pour_entries=spokes.OutlineCount(),
                    pour_width=spokes.Area() * mm2 / (BALANCE_RING[1] - BALANCE_RING[0]),
                    tracks=ends, attached=attached.Area() * mm2, via=gap, via_net=gap_net,
                    size=(p.GetSize(F).x * MM, p.GetSize(F).y * MM), paste=p.IsOnLayer(pcbnew.F_Paste),
                    custom=p.GetShape(F) == pcbnew.PAD_SHAPE_CUSTOM)

    def how(m):
        if m["share"] > 0.6:
            return "solid in copper"
        parts = []
        if m["pour_entries"]:
            parts.append(f"{m['pour_entries']} spoke(s)")
        if m["tracks"]:
            parts.append("track " + "/".join(f"{w:g}" for w in m["tracks"]))
        return ", ".join(parts) or "copper passing"

    out = ["Pad balance (top layer, filled board): copper entering each pad, in mm of width; listing only",
           f"{'pad':<9}{'net':<22}{'enters':>7}{'share':>7}  {'how':<28}{'within 1 mm':>12}{'via gap':>9}"]
    flagged = []
    by_ref = defaultdict(list)
    for fp, p in pads:
        name = str(fp.GetFPID().GetLibItemName())
        if name.startswith(BALANCE_TWO_PAD) or fp.GetReference() in BALANCE_LEADLESS:
            by_ref[fp.GetReference()].append(measure(fp, p))
    order = lambda r: (r.rstrip("0123456789"), int("0" + "".join(c for c in r if c.isdigit())))
    for ref in sorted(by_ref, key=order):
        ms = by_ref[ref]
        for m in ms:
            via = f"{m['via']:.2f}" if m["via"] < 2 else "-"
            out.append(f"{ref + '.' + m['pad']:<9}{m['net']:<22}{m['width']:>7.2f}{m['share']:>7.0%}  {how(m):<28}{m['attached']:>9.2f} mm2{via:>9}")
        reasons = []
        if ref in BALANCE_LEADLESS:
            # the small lands, not a centre pad and not the microphone's ring round its port
            ms = [m for m in ms if (m["paste"] or ref in BALANCE_PASTE_APART) and not m["custom"]
                  and max(m["size"]) < 1.0]
            widths = sorted(m["width"] for m in ms)
            median = widths[len(widths) // 2] if widths else 0.0
            for m in ms:
                if m["width"] > BALANCE_RATIO * max(median, 0.2) and m["width"] - median > BALANCE_MIN:
                    reasons.append(f"pad {m['pad']} takes {m['width']:.2f} mm of copper, the part's median is {median:.2f}")
                if m["via"] < BALANCE_VIA:
                    reasons.append(f"pad {m['pad']}: via ({m['via_net']}) {m['via']:.2f} mm from the land")
        elif len(ms) == 2:
            a, b = ms
            lo, hi = sorted((a, b), key=lambda m: m["width"])
            if hi["width"] > BALANCE_RATIO * max(lo["width"], 0.2) and hi["width"] - lo["width"] > BALANCE_MIN:
                reasons.append(f"pad {hi['pad']} takes {hi['width']:.2f} mm of copper ({how(hi)}), pad {lo['pad']} {lo['width']:.2f} mm ({how(lo)})")
            if (a["via"] < BALANCE_VIA) != (b["via"] < BALANCE_VIA):
                near = a if a["via"] < BALANCE_VIA else b
                reasons.append(f"a via {near['via']:.2f} mm from pad {near['pad']} only")
            if abs(a["size"][0] * a["size"][1] - b["size"][0] * b["size"][1]) > 1e-6:
                reasons.append("the two lands differ in size")
        if reasons:
            flagged.append(f"   {ref}: " + "; ".join(reasons))
    out.append(f"Parts whose pads differ clearly: {len(flagged) or 'none'}")
    out += flagged
    return out


EDGE_LIST, EDGE_MIN, EDGE_PARTS = 1.0, 0.4, 6.0     # mm from a long edge: listed, not allowed, parts listed
LABEL_NEAR, LABEL_APART = 0.3, 0.4                  # mm: a via this near a label is listed; labels at least this far apart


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
        bad = kind != "pad" and min(ds) < EDGE_MIN - 1e-6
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
    out += pad_balance(BOARD[0])

    out.append("")
    lines, edge_defects = long_edges(BOARD[0])
    out += lines
    out.append("")
    lines, label_defects = back_labels(BOARD[0])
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
    return 1 if defects or edge_defects or label_defects else 0


if __name__ == "__main__":
    raise SystemExit(main())
