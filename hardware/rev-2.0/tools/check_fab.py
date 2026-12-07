#!/usr/bin/env python3
"""Verify the order files in hardware/rev-2.0/fab/ against the board file, file by file.

gen_fab.py writes the files; this script reads them back and compares them with what is on the
board (every pad, via and hole, measured by list_pads.py), so that a wrong export setting or a
stale file cannot go unnoticed. Written for the pre-order check of 2026-12-04.

  python hardware/rev-2.0/tools/check_fab.py [--jlc=<folder with JLCPCB's footprints>]

1. Paste (F_Paste): one aperture per pad that carries paste, at the pad's place and of the pad's
   paste size; none anywhere else; nothing on the back.
2. Solder mask: an opening on every pad and hole, at least as large as the pad; no opening that
   belongs to no pad (a via must stay covered), on either side.
3. Copper: a flash of the pad's size on every pad.
4. Drill files: one plated 0.3 mm hole per via, the USB connector's four plated slots, the
   unplated holes of the board, nothing else.
5. Outline: the board's size.
6. Parts list: every placed part once, each line with its JLCPCB number; no test pad, no hole.
7. Placement file: every part of the parts list once, on the top side. With --jlc, JLCPCB's own
   footprint of each part number (EasyEDA data, one <LCSC>.json per number, fetched from
   https://easyeda.com/api/products/<LCSC>/components?version=6.4.19.5) is laid at the file's
   position and rotation and every one of its pads must land on our pad of the same number.

It fails on any difference. Needs KiCad's Python for the board data (called by itself).
"""
import csv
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
NAME = "climasense-2.0"
ORIGIN = (100.0, 60.0)
TOL = 0.002                      # mm; Gerber coordinates have six decimals, the board file's are nanometres

# JLCPCB's footprints number some pads differently from ours: (LCSC, their number) -> our number
JLC_PAD_NAMES = {
    ("C165948", "A1B12"): ("A1", "B12"), ("C165948", "B1A12"): ("A12", "B1"),
    ("C165948", "A4B9"): ("A4", "B9"), ("C165948", "B4A9"): ("A9", "B4"),
    **{("C165948", n): ("SH",) for n in "1234"},
    ("C160404", "5"): ("MP",), ("C160404", "6"): ("MP",),
    ("C3249999", "25"): ("MP",), ("C3249999", "26"): ("MP",),
    ("C110293", "3"): ("1",), ("C110293", "4"): ("SH",), ("C110293", "5"): ("SH",),
    **{("C5366877", str(n)): ("29",) for n in range(30, 38)},
}
# JLCPCB's footprint has a pad where ours has none on purpose
JLC_EXTRA_PADS = {("C5221601", "5")}    # SHT45: KiCad's footprint leaves the centre pad out (..._NoCentralPad)
# TLV75533PDBVR (C404027): JLCPCB places this part by a drawing that is a quarter turn from the EasyEDA data of
# the part number (docs/hardware/ordering.md, the revision 1.0 order: the engineer changed 270 to 0 for
# U3 and U9, which sat at KiCad's 90). The EasyEDA drawing therefore fits at the file's rotation plus this:
JLC_TWO_DRAWINGS = {"C404027": 270}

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
json.dump(dict(vias=vias, parts=parts, edge=[bb.GetLeft() * MM, bb.GetTop() * MM, bb.GetRight() * MM, bb.GetBottom() * MM]), sys.stdout)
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
def gerber_flashes(path):
    """Flashed apertures of a Gerber file: (x, y, width, height) of each one's bounding box, in mm,
    and the number of region (G36) outlines."""
    text = path.read_text(encoding="utf-8")
    scale = 1e-6
    apertures, flashes, regions = {}, [], 0
    # aperture macros KiCad writes for custom and chamfered pads ("FreePoly<n>"): outline primitives
    # (code 4: exposure, vertex count, the vertices, rotation) and circles (code 1: exposure, diameter,
    # centre); the macro's bounding box, relative to the flash point, is what is compared
    macros = {}
    for mname, body in re.findall(r"%AM([A-Za-z0-9_]+)\*(.*?)%", text, re.S):
        xs, ys = [], []
        for prim in body.split("*"):
            prim = prim.strip()
            # code 0 is a comment; KiCad's FreePoly outlines end in $1, the rotation, which every flash
            # here gives as 0; a macro with other variables takes its size from the flash (RoundRect)
            prim = prim.replace("$1", "0") if prim.startswith("4,") and prim.endswith("$1") else prim
            if not prim or prim.startswith("0") or "$" in prim or not prim[0].isdigit():
                continue
            v = [float(t) for t in "".join(prim.split()).split(",") if t]
            if v[0] == 4:
                n = int(v[2])
                xs += v[3:5 + 2 * n:2][:n + 1]; ys += v[4:5 + 2 * n:2][:n + 1]
            elif v[0] == 1:
                xs += [v[3] - v[2] / 2, v[3] + v[2] / 2]; ys += [v[4] - v[2] / 2, v[4] + v[2] / 2]
        if xs:
            macros[mname] = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys))
    offsets = {}
    for name, shape, params in re.findall(r"%ADD(\d+)([A-Za-z0-9_]+),?([^*]*)\*%", text):
        v = [float(p) for p in params.split("X") if p]
        if shape == "C":
            size = (v[0], v[0])
        elif shape in ("R", "O"):
            size = (v[0], v[1])
        elif shape == "RoundRect":                  # radius, then four corners
            xs, ys = v[1:9:2], v[2:9:2]
            size = (max(xs) - min(xs) + 2 * v[0], max(ys) - min(ys) + 2 * v[0])
        elif shape.startswith("Outline"):            # a polygon: corner pairs, then the rotation
            xs, ys = v[0:-1:2], v[1:-1:2]
            size = (max(xs) - min(xs), max(ys) - min(ys))
        elif shape == "RotRect":                     # width, height, rotation
            a = math.radians(v[2])
            size = (abs(v[0] * math.cos(a)) + abs(v[1] * math.sin(a)), abs(v[0] * math.sin(a)) + abs(v[1] * math.cos(a)))
        elif shape in macros and not any(v):         # an aperture macro, not rotated by the flash
            cx, cy, w, h = macros[shape]
            size, offsets[name] = (w, h), (cx, cy)
        else:
            size = None
            problem(f"{path.name}: aperture shape {shape} is not known to this script")
        apertures[name] = size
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
                ox, oy = offsets.get(current, (0.0, 0.0))   # a macro's box need not be centred on its flash
                flashes.append((x + ox, y + oy, *apertures[current]))
    return flashes, regions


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
    """Every pad needs a flash at its place of its size; returns the flashes no pad accounts for."""
    used = set()
    box = {"paste_x": "paste_bbox", "mask_x": "mask_bbox", "size_x": "copper_bbox"}[key_x]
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
        # two pads at one place (the USB connector's A and B rows) are two flashes: each takes its own
        free = [i for i in fit if i not in used]
        used.update(fit if larger_ok else (free or fit)[:1])
    return [f for i, f in enumerate(flashes) if i not in used]


def check_gerbers(pads, rest):
    g = FAB / "gerbers"
    front = [p for p in pads if "F.Cu" in p["layers"] or "F.Paste" in p["layers"] or "F.Mask" in p["layers"]]
    # 1. paste
    flashes, regions = gerber_flashes(g / "climasense-F_Paste.gtp")
    want = [p for p in pads if "F.Paste" in p["layers"]]
    left = match(flashes, want, "paste_x", "paste_y", "paste")
    for f in left:
        problem(f"paste: an aperture of {f[2]:.3f} x {f[3]:.3f} mm at {f[0] - ORIGIN[0]:.3f} / {-f[1] - ORIGIN[1]:.3f} belongs to no pad")
    if regions:
        problem(f"paste: {regions} drawn region(s), not checked")
    u8 = [f for f in flashes if any(p["ref"] == "U8" and abs(f[0] - p["x"] - ORIGIN[0]) < TOL and abs(f[1] + p["y"] + ORIGIN[1]) < TOL for p in pads)]
    print(f"  paste: {len(flashes)} apertures for {len(want)} pads; the BMP580's: "
          + ", ".join(f"{n} of {s}" for s, n in Counter(f"{f[2]:.3f} x {f[3]:.3f}" for f in u8).items()))
    back, regions = gerber_flashes(g / "climasense-B_Paste.gbp")
    if back or regions:
        problem(f"paste on the back: {len(back)} apertures, {regions} regions; there are no parts there")
    # 2. mask
    for side, suffix, layer in (("front", "F_Mask.gts", "F.Mask"), ("back", "B_Mask.gbs", "B.Mask")):
        flashes, regions = gerber_flashes(g / f"climasense-{suffix}")
        want = [p for p in pads if layer in p["layers"]]
        left = match(flashes, want, "mask_x", "mask_y", f"mask, {side}", larger_ok=True)
        for f in left:
            via = any(abs(f[0] - v[0]) < TOL and abs(f[1] + v[1]) < TOL for v in rest["vias"])
            problem(f"mask, {side}: an opening of {f[2]:.3f} x {f[3]:.3f} mm at {f[0] - ORIGIN[0]:.3f} / {-f[1] - ORIGIN[1]:.3f} "
                    + ("on a via, which must stay covered" if via else "belongs to no pad"))
        if regions:
            problem(f"mask, {side}: {regions} drawn region(s), not checked")
        print(f"  mask, {side}: {len(flashes)} openings for {len(want)} pads and holes"
              + (f", {sum(1 for p in want if p['ref'].startswith('TP'))} of them test pads" if side == "back" else ""))
    untented = [v for v in rest["vias"] if not (v[4] and v[5])]
    if untented:
        problem(f"{len(untented)} via(s) not covered by solder mask on both sides")
    # 3. copper
    flashes, _ = gerber_flashes(g / "climasense-F_Cu.gtl")
    match(flashes, [p for p in pads if "F.Cu" in p["layers"] and p["shape"] != "custom" and p["type"] != "npth"],
          "size_x", "size_y", "top copper")
    flashes, _ = gerber_flashes(g / "climasense-B_Cu.gbl")
    match(flashes, [p for p in pads if "B.Cu" in p["layers"] and p["shape"] != "custom" and p["type"] != "npth"],
          "size_x", "size_y", "bottom copper")
    print(f"  copper: every pad has its flash on both layers" if not problems else "  copper: see above")
    # 5. outline
    x0, y0, x1, y1 = rest["edge"]
    print(f"  outline: {x1 - x0:.2f} x {y1 - y0:.2f} mm (with the line's width)")
    if abs((x1 - x0) - 103) > 0.2 or abs((y1 - y0) - 34) > 0.2:
        problem("the outline is not 103 x 34 mm")
    if not (g / "climasense-Edge_Cuts.gm1").exists():
        problem("no outline file")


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
    if left:
        problem(f"drill: {len(left)} plated hole(s) that are no via: {left[:5]}")
    pth = [p for p in pads if p["type"] == "pth"]
    for p in pth:
        long_side = max(p["drill"])
        if not any(abs(s[0] - p["x"] - ORIGIN[0]) < TOL and abs(s[1] + p["y"] + ORIGIN[1]) < TOL
                   and abs(s[2] - min(p["drill"])) < TOL and abs(s[3] - long_side) < TOL for s in slots):
            problem(f"drill: no plated slot for {p['ref']}.{p['pad']} ({p['drill'][0]} x {p['drill'][1]} mm)")
    if len(slots) != len(pth):
        problem(f"drill: {len(slots)} plated slots for {len(pth)} plated pads")
    print(f"  plated: {len(holes)} holes for {len(vias)} vias ({', '.join(f'{n} of {d} mm' for d, n in sorted(Counter(h[2] for h in holes).items()))}), "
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


def jlc_footprint(folder, lcsc):
    data = json.loads((Path(folder) / f"{lcsc}.json").read_text(encoding="utf-8"))["result"]["packageDetail"]
    ox, oy = float(data["dataStr"]["head"]["x"]), float(data["dataStr"]["head"]["y"])
    out = []
    for s in data["dataStr"]["shape"]:
        f = s.split("~")
        if f[0] == "PAD":
            out.append((f[8], (float(f[2]) - ox) * 0.254, (float(f[3]) - oy) * 0.254))
    return data["title"], out


def check_parts(pads, rest, jlc):
    with open(FAB / f"{NAME}-bom.csv", newline="", encoding="utf-8") as f:
        bom = list(csv.DictReader(f))
    refs = [r for row in bom for r in row["Designator"].split(",")]
    lcsc = {r: row["LCSC Part #"].strip() for row in bom for r in row["Designator"].split(",")}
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
    on_board = {p["ref"]: p for p in rest["parts"]}
    by_ref = defaultdict(list)
    for p in pads:
        if p["pad"] and p["type"] in ("smd", "pth"):
            by_ref[p["ref"]].append(p)
    if not jlc:
        print(f"  placement: {len(cpl)} parts, all on top (JLCPCB's footprints not laid over them: no --jlc folder given)")
        return
    worst, worst_ref, two = 0.0, "", []
    for row in cpl:
        ref, number = row["Designator"], lcsc[row["Designator"]]
        x, y = float(row["Mid X"].rstrip("m")) - ORIGIN[0], -float(row["Mid Y"].rstrip("m")) - ORIGIN[1]
        rot = float(row["Rotation"])
        if number in JLC_TWO_DRAWINGS:
            # the part is placed by JLCPCB's other drawing; in terms of the EasyEDA one the rule is fixed
            want = (on_board[ref]["rot"] + JLC_TWO_DRAWINGS[number]) % 360
            if abs((rot - want) % 360) > 1e-6:
                problem(f"placement: {ref} has rotation {rot:g}, KiCad's {on_board[ref]['rot']:g} + {JLC_TWO_DRAWINGS[number]} is {want:g}")
            rot = (rot - 90) % 360          # where the EasyEDA drawing fits: checked below, pad by pad
            two.append(ref)
        title, theirs = jlc_footprint(jlc, number)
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
            if near["shape"] != "custom" and d > worst:   # a ring's pieces lie off its anchor on purpose
                worst, worst_ref = d, ref
            # pads of ours that lie on one another (the USB connector's A and B rows) are one pad of theirs
            seen.update(id(q) for q in by_ref[ref] if math.hypot(q["x"] - near["x"], q["y"] - near["y"]) < 0.01)
            # so is a pad of ours made of two overlapping rectangles with one number (the switches' outer pads)
            seen.update(id(q) for q in by_ref[ref] if q["pad"] == near["pad"]
                        and q["copper_bbox"][0] <= bx <= q["copper_bbox"][2] and q["copper_bbox"][1] <= by <= q["copper_bbox"][3])
        missing = [q["pad"] for q in by_ref[ref] if id(q) not in seen]
        if missing:
            problem(f"placement: {ref} ({number}): our pads {missing} have no pad of JLCPCB's on them")
    print(f"  placement: {len(cpl)} parts, all on top; JLCPCB's footprint of every part number lands pad for pad on ours "
          f"(largest offset between pad centres {worst:.3f} mm, {worst_ref}; custom-shaped pads not counted)" if not any(p.startswith("placement") for p in problems)
          else "  placement: see above")
    if two:
        print(f"  placement: {', '.join(two)} are judged by JLCPCB's second drawing of the part "
              f"(rotation = KiCad's + {JLC_TWO_DRAWINGS[lcsc[two[0]]]}); the order page's first preview may show them a quarter turn off")


def main():
    jlc = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--jlc=")), None)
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
