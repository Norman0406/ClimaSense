#!/usr/bin/env python3
"""Verify the order files in hardware/rev-2.0/fab/ against the board file, file by file.

gen_fab.py writes the files; this script reads them back and compares them with what is on the
board (every pad, via and hole, measured by list_pads.py), so that a wrong export setting or a
stale file cannot go unnoticed. Written for the pre-order check of 2026-12-04.

  python hardware/rev-2.0/tools/check_fab.py [--jlc=<another folder with JLCPCB's footprints>]

1. Paste (F_Paste): one aperture per pad that carries paste, at the pad's place and of the pad's
   paste size; none anywhere else; nothing on the back.
2. Solder mask: an opening on every pad and hole, of the size the pad's mask margin gives (since
   2026-12-08 exactly: the openings are designed, and one larger than designed takes the dam
   between two lands or uncovers copper beside them); no opening that belongs to no pad (a via
   must stay covered), on either side.
3. Copper: a flash of the pad's size on every pad.
   In 1 to 3 each aperture's outline is also compared with the pad's on that layer (list_pads.py
   draws it, as KiCad plots it), not only its bounding box: a chamfer on the wrong corner or a
   mirrored ring segment has the right box (added 2026-12-08, second pre-order check).
4. Drill files: one plated 0.3 mm hole per via, one plated round hole per plated pad with a round
   hole (the radar's J6, twelve of 1.1 mm; 1.0 mm from 2026-12-09 to 2026-12-12), the USB connector's four plated
   slots, the unplated holes of the board, nothing else.
5. Outline: the board's size, BOARD_SIZE, and every line and arc of the file against the board's
   outline, slots and notches (since 2026-12-25, when the board was cut away under the antenna).
6. Parts list: every placed part once, each line with its JLCPCB number; no test pad, no hole.
7. Placement file: every part of the parts list once, on the top side. JLCPCB's own footprint
   of each part number (EasyEDA data, one <LCSC>.json per number in hardware/rev-2.0/jlc/, a
   folder that is not versioned, see fetch_jlc.py; since 2026-12-11 the script reads
   it by itself, and --jlc names another folder) is laid at the file's
   position and rotation and every one of its pads must land on our pad of the same number, its
   centre within PLACE_TOL of our pad's, and the mean of a part's offsets within SHIFT_TOL (a part
   placed off its place moves all its pads one way; a drawing with other pad spacing does not).
   Custom-shaped pads (the microphone's ring, four pieces on JLCPCB's drawing) only need to land
   on ours: their anchors are not their centres. The unplated holes of JLCPCB's drawing (a
   connector's pegs) must land on unplated holes of ours of the same part, and
   count like pads (2026-12-11). One part is judged by its holes alone, the USB connector: its
   lands are its maker's on our board and JLCPCB's own on JLCPCB's drawing (JLC_OWN_LANDS). D6's two
   lands stand further apart on ours, by the exact amount written in JLC_OWN_SPACING.

When a direct record is missing, jlc/jlcsearch/<LCSC>.json may hold the original
response from https://jlcsearch.tscircuit.com/api/easyeda_components/<LCSC>.
Check the part and package before saving. Refresh direct data on the order day.

It fails on any difference. Needs KiCad's Python for the board data (called by itself).
"""
import csv
import datetime
import json
import math
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

HW = Path(__file__).resolve().parent.parent
KICAD_PYTHON = r"C:\Program Files\KiCad\10.0\bin\python.exe"
PCB = HW / "climasense.kicad_pcb"
FAB = HW / "fab"
JLC = HW / "jlc"                 # JLCPCB's footprints, one <LCSC>.json per part number (fetch_jlc.py); not versioned
NAME = "climasense-2.0"
ORIGIN = (100.0, 60.0)
TOL = 0.002                      # mm; Gerber coordinates have six decimals, the board file's are nanometres
# An aperture's outline against the pad's (largest distance from a corner of one to the outline of
# the other): arcs are drawn as chords, by KiCad in the Gerbers and by list_pads.py (0.001 mm), so
# outlines of one shape differ by a few micrometres; a chamfer on the wrong corner, a mirrored ring
# segment or a rounded corner where a sharp one is drawn (0.05 mm radius: 0.02 mm) differ by more.
SHAPE_TOL = 0.01
# Placement: JLCPCB's pad centres against ours (added 2026-12-08, second pre-order check: the check
# passed U11 shifted by 0.25 mm). Measured on the right files of 2026-12-24: one pad up to 0.195 mm off
# (U3, 0.005 mm below the limit), a part's mean up to 0.050 mm (U1, which has its own entry below). Parts
# with an entry in JLC_OWN_LANDS or JLC_OWN_SPACING are judged by that. The limits lie above those;
# 0.05 mm is the review's limit for a change of a part's offset.
PLACE_TOL = 0.2
SHIFT_TOL = 0.05
# A part number whose pads are spread otherwise than ours and unevenly between its rows, so that the mean
# of its pads' offsets is not zero although the two origins coincide: the mean's limit for it.
# C915089 (U1, TI TPD2E2U06QDCKRQ1 in SC70-3, 2026-12-24; its plain version C1855726 before, drawn with the
# same spacing a quarter turn otherwise): JLCPCB's drawing has its rows 1.90 mm apart, TI's lands
# (DCK0003A) are 2.20 mm apart, both origins midway between the rows; with two pads in one row and one in
# the other the mean is (2 x 0.15 - 0.15) / 3 = 0.050 mm towards the single pad.
SHIFT_TOL_OF = {"C915089": 0.06}

# JLCPCB's footprints number some pads differently from ours: (LCSC, their number) -> our number
JLC_PAD_NAMES = {
    ("C165948", "A1B12"): ("A1", "B12"), ("C165948", "B1A12"): ("A12", "B1"),
    ("C165948", "A4B9"): ("A4", "B9"), ("C165948", "B4A9"): ("A9", "B4"),
    **{("C165948", n): ("SH",) for n in "1234"},
    ("C160404", "5"): ("MP",), ("C160404", "6"): ("MP",),
    ("C3249999", "25"): ("MP",), ("C3249999", "26"): ("MP",),
    ("C127481", "3"): ("1",), ("C127481", "4"): ("SH",), ("C127481", "5"): ("SH",),
    **{("C5366877", str(n)): ("29",) for n in range(30, 38)},
}
# JLCPCB's footprint has a pad where ours has none on purpose
JLC_EXTRA_PADS = {("C5221601", "5")}    # SHT45: KiCad's footprint leaves the centre pad out (..._NoCentralPad)
# The USB connector (C165948), since 2026-12-11: our contact lands are HRO's, from 0.50 to 1.64 mm behind
# the line of the two pegs; JLCPCB's drawing has them from 0.62 to 1.92 mm. With the connector in its
# place, which is where its pegs and its shell's legs go through the board, every contact land of
# JLCPCB's therefore lies this far from ours (footprint's frame, mm; the same for all twelve), and a
# land is no measure of the part's place: the pads named here are (the shell's legs), and the pegs.
# A land of JLCPCB's must still lie on our land of its name, and off it by exactly this (0.01 mm).
JLC_OWN_LANDS = {"C165948": (("SH",), (0.0, -0.198))}
# D6 (C513108, PMEG3020EP), since 2026-12-24: our two lands are Nexperia's for SOD128, 2.20 mm from the part's
# middle; JLCPCB draws this part number with its general SMAF lands, 1.96 mm from the middle (the same package under
# C50603 has them at 2.20). Both of JLCPCB's lands lie 0.240 mm further in, one to each side, so the part's middle
# and its direction are the same. That is over PLACE_TOL, which stays: each land named here must lie off ours by
# exactly this (JLCPCB's drawing's frame, 0.01 mm), so a shifted or turned part still fails.
JLC_OWN_SPACING = {"C513108": {"1": (0.240, 0.0), "2": (-0.240, 0.0)}}
# TLV75533PDBVR (C404027) is laid over our pads like every other part since 2026-12-13: the file carries the
# rotation the EasyEDA drawing of the part number fits again (gen_fab.py's docstring). Until then a table here,
# JLC_TWO_DRAWINGS, judged it by the quarter turn JLCPCB's engineer added in the revision 1.0 order.
# That this check passes such a part says only that the file fits the published drawing: what JLCPCB places by
# is seen in the order's placement picture alone. The check says so on every run (2026-12-13, pre-order check:
# with the table gone, U3 passed without a word).
# The stencil openings at the four legs of J1's shell (option C, Norman, 2026-12-23; docs/decisions.md):
# centre x, y in the board frame, width, height (mm), corners R0.10. Looked for in the finished F_Paste
# film against these fixed values, not against the board: missing from both, they would pass every
# comparison of the two.
J1_SHELL_FILM = [(28.73, 27.30, 1.00, 3.00), (37.37, 27.30, 1.00, 3.00),
                 (28.4625, 31.875, 1.525, 1.85), (37.6375, 31.875, 1.525, 1.85)]
JLC_SECOND_DRAWING = {"C404027": "in the revision 1.0 order JLCPCB's engineer turned it a quarter turn further (its assembly "
                                 "data draws the part otherwise); look at it in the order's \"Confirm Parts Placement\" picture"}

BOARD_DATA = r'''
import json, sys
import wx
wx.DisableAsserts()
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
MM = 1e-6
vias = [(t.GetPosition().x * MM, t.GetPosition().y * MM, t.GetDrillValue() * MM, t.GetWidth(pcbnew.F_Cu) * MM,
         t.IsTented(pcbnew.F_Mask), t.IsTented(pcbnew.B_Mask)) for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
parts = [dict(ref=f.GetReference(), dnp=f.IsDNP(), no_bom=bool(f.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM),
              no_pos=bool(f.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES), board_only=bool(f.GetAttributes() & pcbnew.FP_BOARD_ONLY),
              x=f.GetPosition().x * MM, y=f.GetPosition().y * MM, rot=f.GetOrientationDegrees(), back=f.IsFlipped(),
              footprint=str(f.GetFPID().GetLibItemName())) for f in b.GetFootprints()]
bb = b.GetBoardEdgesBoundingBox()
cuts = [[d.GetShape() == pcbnew.SHAPE_T_ARC, *(v * MM for p in (d.GetStart(), d.GetEnd()) for v in (p.x, p.y))]
        for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
json.dump(dict(vias=vias, parts=parts, cuts=cuts, edge=[bb.GetLeft() * MM, bb.GetTop() * MM, bb.GetRight() * MM, bb.GetBottom() * MM]), sys.stdout)
'''

problems = []


def problem(text):
    problems.append(text)
    print("  FAIL:", text)


def board_data():
    with tempfile.TemporaryDirectory() as tmp:
        pads_file = Path(tmp) / "pads.json"
        r = subprocess.run([KICAD_PYTHON, str(HW / "tools" / "list_pads.py"), str(PCB), f"--json={pads_file}"],
                           capture_output=True, text=True)
        if not pads_file.exists():
            raise SystemExit("list_pads.py failed:\n" + r.stdout + r.stderr)
        pads = json.loads(pads_file.read_text(encoding="utf-8"))
        helper = Path(tmp) / "board_data.py"
        helper.write_text(BOARD_DATA, encoding="utf-8")
        r = subprocess.run([KICAD_PYTHON, str(helper), str(PCB)], capture_output=True, text=True)
        start = r.stdout.find("{")
        if start < 0:
            raise SystemExit("reading the board failed:\n" + r.stdout + r.stderr)
        rest = json.loads(r.stdout[start:])
    return pads, rest


# --- Gerber -------------------------------------------------------------------------------
def arc(cx, cy, r, a0, a1, step=0.005):
    """Points on a circle from angle a0 to a1 (radians), chords at most `step` mm off the arc."""
    if r <= 0:
        return [(cx, cy)]
    n = max(2, math.ceil(abs(a1 - a0) / (2 * math.acos(max(-1.0, 1 - step / r)))) + 1)
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / (n - 1)), cy + r * math.sin(a0 + (a1 - a0) * k / (n - 1))) for k in range(n)]


def circle(cx, cy, d):
    """A circle as a polygon whose corners include its four extreme points (the box stays exact)."""
    return [q for k in range(4) for q in arc(cx, cy, d / 2, k * math.pi / 2, (k + 1) * math.pi / 2)[:-1]]


def rounded(pts, r):
    """A convex polygon grown by r on every side, its corners round (KiCad's RoundRect macro:
    the corner polygon, a circle on each corner and a line of width 2r along each side)."""
    if r <= 0:
        return pts
    pts = [q for k, q in enumerate(pts) if math.dist(q, pts[k - 1]) > 1e-9] or pts[:1]
    if len(pts) == 1:                          # all corners on one point: a circle
        return circle(pts[0][0], pts[0][1], 2 * r)
    if len(pts) == 2:                          # two: a slot (an oval)
        (ax, ay), (bx, by) = pts
        th = math.atan2(by - ay, bx - ax)
        return arc(bx, by, r, th - math.pi / 2, th + math.pi / 2) + arc(ax, ay, r, th + math.pi / 2, th + 3 * math.pi / 2)
    n, out = len(pts), []
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sign = 1 if area > 0 else -1              # outward normal of a counter-clockwise polygon is (dy, -dx)
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        n1 = math.atan2(-(b[0] - a[0]) * sign, (b[1] - a[1]) * sign)
        n2 = math.atan2(-(c[0] - b[0]) * sign, (c[1] - b[1]) * sign)
        while sign > 0 and n2 < n1:
            n2 += 2 * math.pi
        while sign < 0 and n2 > n1:
            n2 -= 2 * math.pi
        out += arc(b[0], b[1], r, n1, n2)
    return out


def turned(pts, deg):
    a = math.radians(deg)
    return [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in pts]


def evaluate(expr, params):
    """A macro parameter: a number, $n, or simple arithmetic of those (KiCad writes $1+$1)."""
    expr = re.sub(r"\$(\d+)", lambda m: repr(params[int(m.group(1)) - 1]), expr).replace("x", "*").replace("X", "*")
    if not re.fullmatch(r"[0-9.eE+\-*/() ]+", expr):
        raise ValueError(expr)
    return float(eval(expr, {"__builtins__": {}}))


def macro_rings(name, body, params):
    """The outline(s) of a flashed aperture macro, relative to the flash point (Gerber frame, y up)."""
    prims = []
    for prim in body.split("*"):
        prim = "".join(prim.split())
        if prim and prim[0].isdigit() and not prim.startswith("0"):
            prims.append([evaluate(v, params) for v in prim.split(",")])
    outlines = [v for v in prims if v[0] == 4]
    if name == "RoundRect":                     # one 4-corner outline, rounded by the circles' radius
        o, r = outlines[0], params[0]
        return [rounded([(o[3 + 2 * k], o[4 + 2 * k]) for k in range(4)], r)]
    rings = []
    for v in prims:
        if v[1] != 1:
            return None                          # a clear (negative) primitive: not drawn by KiCad here
        if v[0] == 4:                            # outline: exposure, n, n + 1 points, rotation
            n = int(v[2])
            rings.append(turned([(v[3 + 2 * k], v[4 + 2 * k]) for k in range(n)], v[5 + 2 * n]))
        elif v[0] == 1:                          # circle: exposure, diameter, centre
            rings.append(circle(v[3], v[4], v[2]))
        elif v[0] == 21:                         # centre line: exposure, width, height, centre, rotation
            w, h, cx, cy = v[2] / 2, v[3] / 2, v[4], v[5]
            rings.append(turned([(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx - w, cy + h)], v[6]))
        else:
            return None
    return rings


def aperture_rings(shape, v, macros):
    if shape == "C":
        return [circle(0, 0, v[0])]
    if shape == "R":
        w, h = v[0] / 2, v[1] / 2
        return [[(-w, -h), (w, -h), (w, h), (-w, h)]]
    if shape == "O":
        w, h = v[0] / 2, v[1] / 2
        r = min(w, h)
        return [rounded([(-w + r, -h + r), (w - r, -h + r), (w - r, h - r), (-w + r, h - r)], r)
                if w != h else circle(0, 0, v[0])]
    if shape in macros:
        return macro_rings(shape, macros[shape], v)
    return None


def gerber_flashes(path):
    """Flashed apertures of a Gerber file: (x, y, width, height) of each one's bounding box, in mm,
    and its outline(s) in the board frame (mm from the board origin, y down); and the number of
    region (G36) outlines."""
    text = path.read_text(encoding="utf-8")
    scale = 1e-6
    apertures, flashes, regions = {}, [], 0
    # aperture macros KiCad writes: RoundRect (rounded rectangles), Outline<n>P (chamfered pads),
    # RotRect, FreePoly<n> (custom shapes and grown chamfered ones)
    macros = dict(re.findall(r"%AM([A-Za-z0-9_]+)\*(.*?)%", text, re.S))
    for name, shape, params in re.findall(r"%ADD(\d+)([A-Za-z0-9_]+),?([^*]*)\*%", text):
        v = [float(p) for p in params.split("X") if p]
        rings = aperture_rings(shape, v, macros)
        if not rings:
            problem(f"{path.name}: aperture shape {shape} is not known to this script")
        apertures[name] = rings
    current, x, y, in_region = None, 0.0, 0.0, False
    for line in text.splitlines():
        if line.startswith("G36"):
            in_region, regions = True, regions + 1
        elif line.startswith("G37"):
            in_region = False
        m = re.fullmatch(r"(?:G54)?D(\d+)\*", line)
        if m and int(m.group(1)) >= 10:
            current = m.group(1)
            continue
        m = re.fullmatch(r"(?:G0?[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0?([123])\*", line)
        if m:
            if m.group(1) is not None:
                x = int(m.group(1)) * scale
            if m.group(2) is not None:
                y = int(m.group(2)) * scale
            if m.group(3) == "3" and not in_region and apertures.get(current):
                # into the board frame: y down, from the board's origin
                rings = [[(x + px - ORIGIN[0], -(y + py) - ORIGIN[1]) for px, py in ring] for ring in apertures[current]]
                xs = [q[0] for ring in rings for q in ring]
                ys = [q[1] for ring in rings for q in ring]
                # the bounding box in the Gerber frame, as the size comparisons below expect it
                flashes.append(((min(xs) + max(xs)) / 2 + ORIGIN[0], -((min(ys) + max(ys)) / 2 + ORIGIN[1]),
                                max(xs) - min(xs), max(ys) - min(ys), rings))
    return flashes, regions


def outline_pieces(path):
    """The lines and arcs drawn in the outline file: {(is an arc, its two ends), ...}, in mm on the KiCad sheet."""
    pieces, x, y, arc = set(), 0.0, 0.0, False
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"(?:G0?([123]))?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?(?:D0?([123]))?\*", line)
        if not m or line.startswith("G04"):
            continue
        arc = arc if m[1] is None else m[1] != "1"
        to = (x if m[2] is None else int(m[2]) * 1e-6, y if m[3] is None else -int(m[3]) * 1e-6)
        if m[4] == "1":
            pieces.add(outline_piece(arc, x, y, *to))
        x, y = to
    return pieces


def outline_piece(arc, x0, y0, x1, y1):
    return bool(arc), *sorted(((round(x0, 3), round(y0, 3)), (round(x1, 3), round(y1, 3))))


def deviation(rings_a, rings_b):
    """Largest distance from a corner of one outline to the other outline, both ways (mm)."""
    def edges(rings):
        return [(r[k], r[(k + 1) % len(r)]) for r in rings for k in range(len(r))]

    def to_edges(q, es):
        best = float("inf")
        for (ax, ay), (bx, by) in es:
            dx, dy = bx - ax, by - ay
            L = dx * dx + dy * dy
            s = 0.0 if L == 0 else max(0.0, min(1.0, ((q[0] - ax) * dx + (q[1] - ay) * dy) / L))
            best = min(best, math.hypot(q[0] - ax - s * dx, q[1] - ay - s * dy))
        return best

    ea, eb = edges(rings_a), edges(rings_b)
    return max(max(to_edges(q, eb) for r in rings_a for q in r), max(to_edges(q, ea) for r in rings_b for q in r))


def pad_frame(pad, key_x, key_y):
    """A pad's size in the board frame: x and y change places when the pad stands at 90 or 270 degrees."""
    turn = round((pad["fp_rot"] + pad["pad_rot"]) % 180)
    w, h = pad[key_x], pad[key_y]
    if turn == 90:
        return h, w
    if turn != 0:
        problem(f"{pad['ref']}.{pad['pad']}: at {pad['fp_rot'] + pad['pad_rot']} degrees, not checked")
    return w, h


def match(flashes, pads, key_x, key_y, what, larger_ok=False):
    """Every pad needs a flash at its place of its size and of its outline; returns the flashes no
    pad accounts for and the largest outline deviation found on a matched pad."""
    used, worst = set(), (0.0, "")
    box = {"paste_x": "paste_bbox", "mask_x": "mask_bbox", "size_x": "copper_bbox"}[key_x]
    poly = {"paste_x": "paste_poly", "mask_x": "mask_poly", "size_x": "copper_poly"}[key_x]
    for p in pads:
        gx, gy = p["x"] + ORIGIN[0], -(p["y"] + ORIGIN[1])
        w, h = pad_frame(p, key_x, key_y)
        if p["shape"] == "custom" and p.get(box):      # a custom shape: compare its bounding box
            b = p[box]
            gx, gy, w, h = (b[0] + b[2]) / 2 + ORIGIN[0], -((b[1] + b[3]) / 2 + ORIGIN[1]), b[2] - b[0], b[3] - b[1]
        near = [i for i, f in enumerate(flashes) if abs(f[0] - gx) < TOL and abs(f[1] - gy) < TOL]
        fit = [i for i in near if (abs(flashes[i][2] - w) < TOL and abs(flashes[i][3] - h) < TOL)
               or (larger_ok and flashes[i][2] >= w - TOL and flashes[i][3] >= h - TOL)]
        if not fit:
            have = ", ".join(f"{flashes[i][2]:.3f} x {flashes[i][3]:.3f}" for i in near) or "nothing"
            problem(f"{what}: {p['ref']}.{p['pad'] or '-'} wants {w:.3f} x {h:.3f} mm at {p['x']:.3f} / {p['y']:.3f}, the file has {have}")
        # the outline: a flash of the right box may still be of another shape
        dev = {i: deviation(flashes[i][4], p[poly]) for i in fit} if p.get(poly) else {i: 0.0 for i in fit}
        if fit and min(dev.values()) > SHAPE_TOL:
            i = min(dev, key=dev.get)
            problem(f"{what}: {p['ref']}.{p['pad'] or '-'} at {p['x']:.3f} / {p['y']:.3f}: the file's outline is up to "
                    f"{dev[i]:.3f} mm off the pad's (box {flashes[i][2]:.3f} x {flashes[i][3]:.3f} mm)")
        fit = sorted(fit, key=dev.get)
        if fit and dev[fit[0]] > worst[0]:
            worst = (dev[fit[0]], f"{p['ref']}.{p['pad'] or '-'}")
        # two pads at one place (the USB connector's A and B rows) are two flashes: each takes its own
        free = [i for i in fit if i not in used]
        used.update(fit if larger_ok else (free or fit)[:1])
    return [f for i, f in enumerate(flashes) if i not in used], worst


def check_gerbers(pads, rest):
    g = FAB / "gerbers"
    front = [p for p in pads if "F.Cu" in p["layers"] or "F.Paste" in p["layers"] or "F.Mask" in p["layers"]]
    # 1. paste
    flashes, regions = gerber_flashes(g / "climasense-F_Paste.gtp")
    # Independent of board matching: a generator regression could restore
    # centred prints on both the board and film beside the SCD41 relief.
    for pin, expected in [(10, (104.95, 10.00, 1.10, 0.625)),
                          (11, (106.50, 11.55, 0.625, 1.10))]:
        if sum((round(x - ORIGIN[0], 5), round(-y - ORIGIN[1], 5), round(w, 5), round(h, 5))
               == expected for x, y, w, h, *_ in flashes) != 1:
            problem(f"U6.{pin}: expected one relief-safe print at board x, y, width, height {expected} mm")
    found = 0
    for x, y, w, h in J1_SHELL_FILM:
        a, b = w / 2 - 0.10, h / 2 - 0.10
        shape = [rounded([(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)], 0.10)]
        near = [f for f in flashes if abs(f[0] - ORIGIN[0] - x) < (f[2] + w) / 2 and abs(-f[1] - ORIGIN[1] - y) < (f[3] + h) / 2]
        if (len(near) == 1 and abs(near[0][0] - ORIGIN[0] - x) < TOL and abs(-near[0][1] - ORIGIN[1] - y) < TOL
                and abs(near[0][2] - w) < TOL and abs(near[0][3] - h) < TOL and deviation(near[0][4], shape) < SHAPE_TOL):
            found += 1
        else:
            have = ", ".join(f"{f[2]:.3f} x {f[3]:.3f} at {f[0] - ORIGIN[0]:.3f} / {-f[1] - ORIGIN[1]:.3f}" for f in near) or "nothing"
            problem(f"J1's shell: the paste film must have one opening of {w} x {h} mm, corners R0.10, at {x} / {y}; it has {have}")
    print(f"  J1's shell: {found} of {len(J1_SHELL_FILM)} approved stencil openings in the paste film")
    want = [p for p in pads if "F.Paste" in p["layers"]]
    left, worst = match(flashes, want, "paste_x", "paste_y", "paste")
    for f in left:
        problem(f"paste: an aperture of {f[2]:.3f} x {f[3]:.3f} mm at {f[0] - ORIGIN[0]:.3f} / {-f[1] - ORIGIN[1]:.3f} belongs to no pad")
    if regions:
        problem(f"paste: {regions} drawn region(s), not checked")
    u8 = [f for f in flashes if any(p["ref"] == "U8" and abs(f[0] - p["x"] - ORIGIN[0]) < TOL and abs(f[1] + p["y"] + ORIGIN[1]) < TOL for p in pads)]
    print(f"  paste: {len(flashes)} apertures for {len(want)} pads, outlines within {worst[0]:.4f} mm of the pads' ({worst[1]}); the BMP581's: "
          + ", ".join(f"{n} of {s}" for s, n in Counter(f"{f[2]:.3f} x {f[3]:.3f}" for f in u8).items()))
    back, regions = gerber_flashes(g / "climasense-B_Paste.gbp")
    if back or regions:
        problem(f"paste on the back: {len(back)} apertures, {regions} regions; there are no parts there")
    # 2. mask
    for side, suffix, layer in (("front", "F_Mask.gts", "F.Mask"), ("back", "B_Mask.gbs", "B.Mask")):
        flashes, regions = gerber_flashes(g / f"climasense-{suffix}")
        want = [p for p in pads if layer in p["layers"]]
        left, worst = match(flashes, want, "mask_x", "mask_y", f"mask, {side}")
        for f in left:
            via = any(abs(f[0] - v[0]) < TOL and abs(f[1] + v[1]) < TOL for v in rest["vias"])
            problem(f"mask, {side}: an opening of {f[2]:.3f} x {f[3]:.3f} mm at {f[0] - ORIGIN[0]:.3f} / {-f[1] - ORIGIN[1]:.3f} "
                    + ("on a via, which must stay covered" if via else "belongs to no pad"))
        if regions:
            problem(f"mask, {side}: {regions} drawn region(s), not checked")
        print(f"  mask, {side}: {len(flashes)} openings for {len(want)} pads and holes, each of its designed size, "
              f"outlines within {worst[0]:.4f} mm ({worst[1]})"
              + (f", {sum(1 for p in want if p['ref'].startswith('TP'))} of them test pads" if side == "back" else ""))
    untented = [v for v in rest["vias"] if not (v[4] and v[5])]
    if untented:
        problem(f"{len(untented)} via(s) not covered by solder mask on both sides")
    # 3. copper
    before = len(problems)
    flashes, _ = gerber_flashes(g / "climasense-F_Cu.gtl")
    _, top = match(flashes, [p for p in pads if "F.Cu" in p["layers"] and p["type"] != "npth"],
                   "size_x", "size_y", "top copper")
    flashes, _ = gerber_flashes(g / "climasense-B_Cu.gbl")
    _, bottom = match(flashes, [p for p in pads if "B.Cu" in p["layers"] and p["type"] != "npth"],
                      "size_x", "size_y", "bottom copper")
    print(f"  copper: every pad has its flash on both layers, outlines within {max(top, bottom)[0]:.4f} mm ({max(top, bottom)[1]})"
          if len(problems) == before else "  copper: see above")
    # 5. outline
    x0, y0, x1, y1 = rest["edge"]
    print(f"  outline: {x1 - x0:.2f} x {y1 - y0:.2f} mm (with the line's width)")
    if abs((x1 - x0) - BOARD_SIZE[0]) > 0.2 or abs((y1 - y0) - BOARD_SIZE[1]) > 0.2:
        problem(f"the outline is not {BOARD_SIZE[0]} x {BOARD_SIZE[1]} mm")
    if not (g / "climasense-Edge_Cuts.gm1").exists():
        problem("no outline file")
    else:
        drawn = outline_pieces(g / "climasense-Edge_Cuts.gm1")
        want = {outline_piece(*c) for c in rest["cuts"]}
        for what, extra in (("missing in the file", want - drawn), ("not on the board", drawn - want)):
            for arc, a, b in sorted(extra):
                problem(f"outline: {'arc' if arc else 'line'} {a} to {b} is {what}")
        if drawn == want:
            print(f"  outline: all {len(want)} lines and arcs of the board's edge, slots and notches")


# 103 x 34 mm until 2026-12-09, when the board grew by 24 mm for the radar module (docs/decisions.md,
# "Revision 2.0: radar presence sensor")
BOARD_SIZE = (127, 34)


# --- drill files ----------------------------------------------------------------------------
def drill_file(path):
    tools, holes, slots, current = {}, [], [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"T(\d+)C([\d.]+)", line)
        if m:
            tools[m.group(1)] = float(m.group(2))
            continue
        m = re.fullmatch(r"T(\d+)", line)
        if m:
            current = m.group(1)
            continue
        m = re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)G85X(-?[\d.]+)Y(-?[\d.]+)", line)
        if m:
            a, b, c, d = map(float, m.groups())
            slots.append(((a + c) / 2, (b + d) / 2, tools[current], math.hypot(c - a, d - b) + tools[current]))
            continue
        m = re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
        if m:
            holes.append((float(m.group(1)), float(m.group(2)), tools[current]))
    return holes, slots


def check_drills(pads, rest):
    g = FAB / "gerbers"
    holes, slots = drill_file(g / "climasense-PTH.drl")
    vias = rest["vias"]
    left = list(holes)
    for v in vias:
        hit = next((h for h in left if abs(h[0] - v[0]) < TOL and abs(h[1] + v[1]) < TOL and abs(h[2] - v[2]) < TOL), None)
        if hit is None:
            problem(f"drill: no plated hole for the via at {v[0] - ORIGIN[0]:.2f} / {v[1] - ORIGIN[1]:.2f}")
        else:
            left.remove(hit)
    pth = [p for p in pads if p["type"] == "pth"]
    round_pth = [p for p in pth if abs(p["drill"][0] - p["drill"][1]) < TOL]
    for p in round_pth:
        hit = next((h for h in left if abs(h[0] - p["x"] - ORIGIN[0]) < TOL and abs(h[1] + p["y"] + ORIGIN[1]) < TOL
                    and abs(h[2] - p["drill"][0]) < TOL), None)
        if hit is None:
            problem(f"drill: no plated hole for {p['ref']}.{p['pad']} ({p['drill'][0]} mm)")
        else:
            left.remove(hit)
    if left:
        problem(f"drill: {len(left)} plated hole(s) that are no via and no pad: {left[:5]}")
    pth = [p for p in pth if p not in round_pth]
    for p in pth:
        long_side = max(p["drill"])
        if not any(abs(s[0] - p["x"] - ORIGIN[0]) < TOL and abs(s[1] + p["y"] + ORIGIN[1]) < TOL
                   and abs(s[2] - min(p["drill"])) < TOL and abs(s[3] - long_side) < TOL for s in slots):
            problem(f"drill: no plated slot for {p['ref']}.{p['pad']} ({p['drill'][0]} x {p['drill'][1]} mm)")
    if len(slots) != len(pth):
        problem(f"drill: {len(slots)} plated slots for {len(pth)} plated pads")
    print(f"  plated: {len(holes)} holes for {len(vias)} vias and {len(round_pth)} round pad holes ({', '.join(f'{n} of {d} mm' for d, n in sorted(Counter(h[2] for h in holes).items()))}), "
          f"{len(slots)} slots ({', '.join(sorted({f'{s[2]} x {s[3]:.1f}' for s in slots}))})")
    holes, slots = drill_file(g / "climasense-NPTH.drl")
    npth = [p for p in pads if p["type"] == "npth"]
    left = list(holes)
    for p in npth:
        hit = next((h for h in left if abs(h[0] - p["x"] - ORIGIN[0]) < TOL and abs(h[1] + p["y"] + ORIGIN[1]) < TOL
                    and abs(h[2] - p["drill"][0]) < TOL), None)
        if hit is None:
            problem(f"drill: no unplated hole for {p['ref']} at {p['x']:.2f} / {p['y']:.2f}")
        else:
            left.remove(hit)
    if left or slots:
        problem(f"drill: unplated holes or slots that belong to no part: {left} {slots}")
    print(f"  unplated: {', '.join(f'{n} of {d} mm' for d, n in sorted(Counter(h[2] for h in holes).items()))}")


# --- parts list and placement ---------------------------------------------------------------
def turn(p, deg):
    """Counter-clockwise as seen on screen, y pointing down."""
    a = math.radians(deg)
    return (p[0] * math.cos(a) + p[1] * math.sin(a), -p[0] * math.sin(a) + p[1] * math.cos(a))


def jlc_footprint(folder, lcsc, mpn):
    """JLCPCB's drawing of a part number: its title, its pads (number, x, y) and its unplated holes
    (x, y, diameter), from the drawing's origin in mm. None if the folder has no file of the number."""
    path = Path(folder) / f"{lcsc}.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))["result"]["packageDetail"]
    else:
        # A direct download always takes priority. Keep the original JLC Search
        # response separate so fetch_jlc.py --missing still retries EasyEDA.
        cached = Path(folder) / "jlcsearch" / path.name
        if not cached.exists():
            return None
        record = json.loads(cached.read_text(encoding="utf-8"))["easyeda_component_details"]
        component = record["easyeda_json"]
        if (f"C{record['lcsc']}" != lcsc or component["lcsc"]["number"] != lcsc
                or component["title"] != mpn or component["uuid"] != record["easyeda_uuid"]):
            raise ValueError(f"{cached}: cached EasyEDA identity does not match {lcsc} / {mpn}")
        print(f"  placement: {lcsc} ({mpn}) via JLC Search, EasyEDA record fetched {record['fetched_at']}")
        data = component["packageDetail"]
    ox, oy = float(data["dataStr"]["head"]["x"]), float(data["dataStr"]["head"]["y"])
    out, holes = [], []
    for s in data["dataStr"]["shape"]:
        f = s.split("~")
        if f[0] == "PAD":
            out.append((f[8], (float(f[2]) - ox) * 0.254, (float(f[3]) - oy) * 0.254))
        elif f[0] == "HOLE":
            holes.append(((float(f[1]) - ox) * 0.254, (float(f[2]) - oy) * 0.254, float(f[3]) * 0.508))
    return data["title"], out, holes


def check_parts(pads, rest, jlc):
    with open(FAB / f"{NAME}-bom.csv", newline="", encoding="utf-8") as f:
        bom = list(csv.DictReader(f))
    refs = [r for row in bom for r in row["Designator"].split(",")]
    lcsc = {r: row["LCSC Part #"].strip() for row in bom for r in row["Designator"].split(",")}
    mpns = {r: row["Comment"].strip() for row in bom for r in row["Designator"].split(",")}
    placed = {p["ref"] for p in rest["parts"] if not (p["dnp"] or p["no_bom"] or p["board_only"])}
    for ref, n in Counter(refs).items():
        if n > 1:
            problem(f"parts list: {ref} appears {n} times")
    if set(refs) != placed:
        problem(f"parts list: only in the list {sorted(set(refs) - placed)}, only on the board {sorted(placed - set(refs))}")
    for row in bom:
        if not re.fullmatch(r"C\d+", row["LCSC Part #"].strip()):
            problem(f"parts list: {row['Designator']} has no JLCPCB number")
    stray = [r for r in refs if re.match(r"(TP|H|FH)\d", r)]
    if stray:
        problem(f"parts list: test pads or holes in it: {stray}")
    print(f"  parts list: {len(bom)} lines, {len(refs)} parts; the board has {len(placed)} parts to place")

    with open(FAB / f"{NAME}-cpl.csv", newline="", encoding="utf-8") as f:
        cpl = list(csv.DictReader(f))
    if Counter(r["Designator"] for r in cpl) != Counter(refs):
        problem("placement: not the parts of the parts list, each once")
    if any(r["Layer"] != "Top" for r in cpl):
        problem("placement: a part not on the top side")
    by_ref, holes_of = defaultdict(list), defaultdict(list)
    for p in pads:
        if p["pad"] and p["type"] in ("smd", "pth"):
            by_ref[p["ref"]].append(p)
        elif p["type"] == "npth":
            holes_of[p["ref"]].append(p)
    if not jlc:
        print(f"  placement: {len(cpl)} parts, all on top (JLCPCB's footprints not laid over them: {JLC} holds none, "
              "see fetch_jlc.py, and no --jlc folder is given)")
        return
    days = sorted({datetime.date.fromtimestamp(f.stat().st_mtime).isoformat() for f in Path(jlc).glob("C*.json")})
    print(f"  placement: JLCPCB's footprints from {jlc}" + (f", files of {days[0]}" + (f" to {days[-1]}" if len(days) > 1 else "") if days else ""))
    worst, worst_ref, offsets, shifts, no_file, holes_seen = 0.0, "", {}, {}, defaultdict(list), 0
    for row in cpl:
        ref, number = row["Designator"], lcsc[row["Designator"]]
        x, y = float(row["Mid X"].rstrip("m")) - ORIGIN[0], -float(row["Mid Y"].rstrip("m")) - ORIGIN[1]
        rot = float(row["Rotation"])
        drawing = jlc_footprint(jlc, number, mpns[ref])
        if drawing is None:
            no_file[number].append(ref)
            continue
        title, theirs, their_holes = drawing
        own = JLC_OWN_LANDS.get(number)
        seen = set()
        for num, px, py in theirs:
            dx, dy = turn((px, py), rot)
            bx, by = x + dx, y + dy
            # the pad whose copper holds the point; else the nearest by centre (a ring's centre is its anchor)
            inside = [q for q in by_ref[ref] if q["copper_bbox"][0] <= bx <= q["copper_bbox"][2] and q["copper_bbox"][1] <= by <= q["copper_bbox"][3]]
            near = min(inside or by_ref[ref], key=lambda q: math.hypot(q["x"] - bx, q["y"] - by))
            d = math.hypot(near["x"] - bx, near["y"] - by)
            x0, y0, x1, y1 = near["copper_bbox"]
            if not (x0 <= bx <= x1 and y0 <= by <= y1):
                if (number, num) not in JLC_EXTRA_PADS:
                    problem(f"placement: {ref} ({number}, {title}): JLCPCB's pad {num} lands on no pad of ours (nearest: {near['pad']}, {d:.2f} mm)")
                continue
            names = JLC_PAD_NAMES.get((number, num), (num,))
            if near["pad"] not in names and len(theirs) > 2:
                problem(f"placement: {ref} ({number}): JLCPCB's pad {num} lands on our pad {near['pad']}")
            elif near["pad"] not in names:
                problem(f"placement: {ref} ({number}) is turned by 180 degrees (harmless for a part without polarity; check)")
            if own and near["pad"] not in own[0]:
                # a land drawn by the maker's drawing on our board and otherwise on JLCPCB's
                ex, ey = turn(own[1], rot)
                if math.hypot(bx - near["x"] - ex, by - near["y"] - ey) > 0.01:
                    problem(f"placement: {ref} ({number}): JLCPCB's land {num} lies {bx - near['x']:+.3f} / {by - near['y']:+.3f} mm "
                            f"from ours; {ex:+.3f} / {ey:+.3f} with the part in its place (JLC_OWN_LANDS)")
            elif num in JLC_OWN_SPACING.get(number, {}):
                ex, ey = turn(JLC_OWN_SPACING[number][num], rot)
                if math.hypot(bx - near["x"] - ex, by - near["y"] - ey) > 0.01:
                    problem(f"placement: {ref} ({number}): JLCPCB's land {num} lies {bx - near['x']:+.3f} / {by - near['y']:+.3f} mm "
                            f"from ours; {ex:+.3f} / {ey:+.3f} with the part in its place (JLC_OWN_SPACING)")
                shifts.setdefault(ref, []).append((bx - near["x"], by - near["y"]))     # the part's mean is judged as always
            # a ring's pieces lie off its anchor on purpose, on JLCPCB's drawing as on ours
            elif near["shape"] != "custom":
                offsets[ref] = max(offsets.get(ref, 0.0), d)
                shifts.setdefault(ref, []).append((bx - near["x"], by - near["y"]))
                if d > worst:
                    worst, worst_ref = d, ref
            # pads of ours that lie on one another (the USB connector's A and B rows) are one pad of theirs
            seen.update(id(q) for q in by_ref[ref] if math.hypot(q["x"] - near["x"], q["y"] - near["y"]) < 0.01)
            # so is a pad of ours made of two overlapping rectangles with one number (when a footprint uses composite lands)
            seen.update(id(q) for q in by_ref[ref] if q["pad"] == near["pad"]
                        and q["copper_bbox"][0] <= bx <= q["copper_bbox"][2] and q["copper_bbox"][1] <= by <= q["copper_bbox"][3])
        missing = [q["pad"] for q in by_ref[ref] if id(q) not in seen]
        if missing:
            problem(f"placement: {ref} ({number}): our pads {missing} have no pad of JLCPCB's on them")
        # the unplated holes of JLCPCB's drawing: the part's pegs or bosses, which go into holes of ours
        for hx, hy, dia in their_holes:
            dx, dy = turn((hx, hy), rot)
            bx, by = x + dx, y + dy
            near = min(holes_of[ref], key=lambda q: math.hypot(q["x"] - bx, q["y"] - by), default=None)
            if near is None:
                problem(f"placement: {ref} ({number}): JLCPCB's drawing has an unplated hole of {dia:.2f} mm, our footprint none")
                continue
            d = math.hypot(near["x"] - bx, near["y"] - by)
            holes_seen += 1
            offsets[ref] = max(offsets.get(ref, 0.0), d)
            shifts.setdefault(ref, []).append((bx - near["x"], by - near["y"]))
            if d > worst:
                worst, worst_ref = d, ref
        # the part as a whole: the mean of its pads' offsets (a footprint drawn with other pad spacing
        # has its offsets cancel; a part placed off its place has all of them point one way)
        sx = sum(v[0] for v in shifts.get(ref, [])) / max(1, len(shifts.get(ref, [])))
        sy = sum(v[1] for v in shifts.get(ref, [])) / max(1, len(shifts.get(ref, [])))
        shift = math.hypot(sx, sy)
        if shift > SHIFT_TOL_OF.get(number, SHIFT_TOL):
            problem(f"placement: {ref} ({number}): JLCPCB's pads lie {shift:.3f} mm off ours on average "
                    f"({sx:+.3f} / {sy:+.3f}; limit {SHIFT_TOL_OF.get(number, SHIFT_TOL)} mm)")
        limit = PLACE_TOL
        if offsets.get(ref, 0.0) > limit:
            problem(f"placement: {ref} ({number}): a pad of JLCPCB's lies {offsets[ref]:.3f} mm off ours (limit {limit} mm)")
        shifts[ref] = shift
    if "--offsets" in sys.argv:
        print("  largest pad offset: " + ", ".join(f"{r} {d:.3f}" for r, d in sorted(offsets.items(), key=lambda kv: -kv[1]) if d > 0.01))
        print("  part offset: " + ", ".join(f"{r} {d:.3f}" for r, d in sorted(shifts.items(), key=lambda kv: -kv[1]) if d > 0.001))
    for number, refs_ in no_file.items():
        problem(f"placement: {', '.join(refs_)} ({number}): JLCPCB's footprint is not in the folder ({number}.json), not compared (fetch_jlc.py --missing asks EasyEDA for it, --urls gives its address)")
    most = max(shifts, key=shifts.get) if shifts else ""
    print(f"  placement: {len(cpl)} parts, all on top; JLCPCB's footprint of every part number lands pad for pad on ours "
          f"(largest offset between pad centres {worst:.3f} mm, {worst_ref}; of a part's mean {shifts.get(most, 0.0):.3f} mm, {most}; "
          f"custom-shaped pads not counted; {holes_seen} unplated holes of JLCPCB's drawings counted like pads)"
          if not any(p.startswith("placement") for p in problems) else "  placement: see above")
    for number, (seat, (ex, ey)) in JLC_OWN_LANDS.items():
        there = [r for r in refs if lcsc[r] == number and number not in no_file]
        if there:
            print(f"  placement: {', '.join(there)} ({number}) judged by its pegs and the pads {', '.join(seat)}; its lands are the maker's, "
                  f"{math.hypot(ex, ey):.3f} mm from those of JLCPCB's drawing, as stated in JLC_OWN_LANDS")
    for number, lands in JLC_OWN_SPACING.items():
        there = [r for r in refs if lcsc[r] == number and number not in no_file]
        if there:
            print(f"  placement: {', '.join(there)} ({number}): JLCPCB's lands stand closer together than the maker's on our board, "
                  f"{', '.join(f'{n}: {math.hypot(*v):.3f} mm' for n, v in lands.items())}, as stated in JLC_OWN_SPACING")
    for number, note in JLC_SECOND_DRAWING.items():
        there = sorted(r["Designator"] for r in cpl if lcsc[r["Designator"]] == number)
        failed = number in no_file or any(p.startswith("placement") and f"({number}" in p for p in problems)
        if there and not failed:
            print(f"  placement: NOTE {', '.join(there)} ({number}) fits JLCPCB's published drawing at the file's rotation; {note}")
        elif there:
            print(f"  placement: NOTE {', '.join(there)} ({number}): not shown to fit JLCPCB's published drawing (see above); {note}")


def main():
    jlc = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--jlc=")), None)
    if jlc is None and (any(JLC.glob("C*.json")) or any((JLC / "jlcsearch").glob("C*.json"))):
        jlc = JLC
    if not FAB.exists():
        raise SystemExit("no fab/ folder: run gen_fab.py first")
    pads, rest = board_data()
    print(f"Board: {len(pads)} pads, {len(rest['vias'])} vias, {len(rest['parts'])} footprints")
    check_gerbers(pads, rest)
    check_drills(pads, rest)
    check_parts(pads, rest, jlc)
    archive = FAB / f"{NAME}-gerbers.zip"
    if archive.exists():
        import zipfile
        with zipfile.ZipFile(archive) as z:
            inside = {i.filename: i.CRC for i in z.infolist()}
        import zlib
        loose = {f.name: zlib.crc32(f.read_bytes()) for f in (FAB / "gerbers").iterdir()}
        if inside != loose:
            problem("the zip archive does not hold the files of fab/gerbers/")
        print(f"  archive: {len(inside)} files, the same as in fab/gerbers/" if inside == loose else "  archive: differs")
    else:
        problem("no Gerber archive")
    if problems:
        print(f"\n{len(problems)} problem(s) in the order files")
        return 1
    print("\nThe order files agree with the board.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
