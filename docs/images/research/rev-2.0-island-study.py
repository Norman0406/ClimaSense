"""Placement study of the revision 2.0 sensor island: today's positions and a proposal.

Board coordinates in mm (x from the antenna end, y down from the top edge), as gen_pcb.py and
list_pads.py give them on the board of 2026-12-06. Writes an SVG and a PNG (via PyMuPDF).
"""
import sys
import fitz

OUT = sys.argv[1]
VARIANT = sys.argv[2] if len(sys.argv) > 2 else "a"   # a: SCD41 and SGP41 2 mm right; b: they stay, light sensor in the middle; c: light sensor and SGP41 swapped; d: light sensor and microphone both at the bottom; e: light sensor top left, microphone bottom right; f: light sensor above the SGP41, which gets a hood
S = 22.0                      # px per mm
X0, Y0, X1, Y1 = 73.5, -2.5, 106.0, 37.0
WPX, HPX = (X1 - X0) * S, (Y1 - Y0) * S + 150

el = []


def px(x):
    return (x - X0) * S


def py(y):
    return (y - Y0) * S


def rect(x0, y0, x1, y1, fill="none", stroke="#000", sw=1.0, dash=None, op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    el.append(f'<rect x="{px(x0):.1f}" y="{py(y0):.1f}" width="{(x1 - x0) * S:.1f}" height="{(y1 - y0) * S:.1f}" '
              f'fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def box(cx, cy, w, h, **kw):
    rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, **kw)


def circle(cx, cy, r, fill="none", stroke="#000", sw=1.0, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    el.append(f'<circle cx="{px(cx):.1f}" cy="{py(cy):.1f}" r="{r * S:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def text(x, y, s, size=11, color="#000", anchor="middle", weight="normal"):
    el.append(f'<text x="{px(x):.1f}" y="{py(y):.1f}" font-family="Arial" font-size="{size}" fill="{color}" '
              f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


# --- board: island, slot with three bridges, tongue cutouts -----------------------------------
rect(74.0, 0, 103.0, 34.0, fill="#d9ead3", stroke="#4a7a3a", sw=1.5)
for a, b in ((3.0, 14.5), (19.5, 31.0)):
    rect(76.0, a, 77.5, b, fill="#fff", stroke="#4a7a3a")
for a, b, c, d in ((92.5, 14.0, 103.0, 15.5), (92.5, 14.0, 94.0, 21.5), (94.0, 25.5, 103.0, 27.0)):
    rect(a, b, c, d, fill="#fff", stroke="#4a7a3a")
text(75.0, 36.0, "main board", 10, "#4a7a3a")
text(90.0, 36.0, "sensor island", 10, "#4a7a3a")
for x, y, n in ((99.5, 3.5, "H3"), (99.5, 30.5, "H4")):
    circle(x, y, 1.6, fill="#fff", stroke="#555")
    text(x, y + 0.4, n, 9, "#555")

# --- case: partition, SHT45 cell, keyhole pocket behind the board, vents ----------------------
rect(76.35, 0, 77.15, 34, fill="#999", stroke="none", op=0.5)
rect(91.6, 12.7, 92.4, 34, fill="#999", stroke="none", op=0.5)
rect(91.6, 12.7, 103.0, 13.5, fill="#999", stroke="none", op=0.5)
text(97.5, 33.3, "SHT45 cell", 9, "#555")
rect(79.7, 8.7, 90.3, 25.3, fill="none", stroke="#a64d79", sw=1.2, dash="6,4")
kx, ky = {"a": (85.0, 16.8), "b": (88.3, 15.2), "c": (85.0, 14.6), "d": (85.0, 14.6), "e": (85.0, 14.6), "f": (85.0, 14.6)}[VARIANT]
text(kx, ky, "keyhole pocket", 9, "#a64d79")
text(kx, ky + 1.0, "behind the board", 9, "#a64d79")
for x in (79.2, 81.6, 84.0, 86.4, 88.8, 93.6, 96.0, 98.4, 100.8):
    rect(x - 0.6, -1.6, x + 0.6, -0.4, fill="#6fa8dc", stroke="none")
    rect(x - 0.6, 34.4, x + 0.6, 35.6, fill="#6fa8dc", stroke="none")
text(74.2, -0.7, "top wall vents", 9, "#3d6f9e", "start")

# --- today's parts (grey, dashed); in variant b the SCD41 group stays ----------------------------
G = dict(fill="none", stroke="#777", sw=1.0, dash="3,3")
K = dict(fill="#cccccc", stroke="#333", sw=1.0)
scd = ((85.0, 7.5, 10.1, 10.1), (94.0, 10.0, 2.44, 2.44), (91.0, 5.625, 0.5, 1.0), (91.3, 9.68, 0.5, 1.0),
       (97.6, 8.6, 1.0, 0.5), (97.6, 10.0, 1.0, 0.5))
for i, (cx, cy, w, h) in enumerate(scd):
    stays = VARIANT in ("b", "d", "e") or (VARIANT in ("c", "f") and i in (0, 2))
    box(cx, cy, w, h, **(K if stays else G))
if VARIANT == "c":
    text(85.0, 7.9, "SCD41", 11, weight="bold")
if VARIANT in ("b", "d", "e"):
    text(85.0, 7.9, "SCD41", 11, weight="bold"); text(94.0, 12.6, "SGP41", 9, weight="bold")
if VARIANT == "f":
    text(85.0, 7.9, "SCD41", 11, weight="bold")
rect(79.6, 27.5, 95.0, 32.8, **G)        # "Up" arrow and the board name (silkscreen)
text(87.3, 30.4, "today: Up / ClimaSense Rev 2.0 (silkscreen)", 9, "#777")

# --- parts that stay (dark) -------------------------------------------------------------------
K = dict(fill="#cccccc", stroke="#333", sw=1.0)
box(78.6, 15.1, 1.25, 2.0, **K); text(78.6, 17.0, "C9", 8)
box(83.0, 24.95, 2.0, 2.0, **K); text(83.0, 23.5, "BMP580", 9)
box(86.0, 25.7, 1.0, 0.5, **K); box(86.0, 24.3, 1.0, 0.5, **K)
box(99.8, 19.0, 1.5, 1.5, **K); text(99.8, 21.3, "SHT45", 9)
box(102.0, 19.0, 0.5, 1.0, **K)

# --- proposal (colours) -----------------------------------------------------------------------
P = dict(fill="#f6b26b", stroke="#b45f06", sw=1.4, op=0.85)
N = dict(fill="#6aa84f", stroke="#274e13", sw=1.4, op=0.9)
if VARIANT == "a":
    box(87.0, 7.5, 10.1, 10.1, **P); text(87.0, 7.9, "SCD41  +2.0", 11, weight="bold")
    box(96.0, 10.0, 2.44, 2.44, **P); text(96.0, 12.6, "SGP41 +2.0", 9, weight="bold")
    for cx, cy, w, h in ((93.0, 5.625, 0.5, 1.0), (93.3, 9.68, 0.5, 1.0), (99.6, 8.6, 1.0, 0.5), (99.6, 10.0, 1.0, 0.5)):
        box(cx, cy, w, h, **P)
    lx, ly, cx, cy, cw, ch = 79.6, 4.5, 79.6, 8.4, 1.0, 0.5
elif VARIANT == "b":
    lx, ly, cx, cy, cw, ch = 84.5, 18.3, 86.7, 18.3, 0.5, 1.0
elif VARIANT == "d":
    lx, ly, cx, cy, cw, ch = 81.6, 29.6, 83.6, 29.6, 0.5, 1.0
elif VARIANT == "e":
    lx, ly, cx, cy, cw, ch = 78.75, 4.5, 78.75, 6.9, 1.0, 0.5
elif VARIANT == "f":
    lx, ly, cx, cy, cw, ch = 94.8, 2.45, 92.6, 3.2, 0.5, 1.0   # VEML6031X00: copper 1.0 mm from the edge; 100 nF at VDD (pin 6)
    # SGP41 moved into the middle of the free area above the shelf, with C11 (left), C12 and R14 (right)
    gx, gy = 96.3, 9.3           # parts at today's offsets: C11 -2.7 / -0.32, C12 +3.6 / -1.4, R14 +3.6 / 0
    box(gx, gy, 2.44, 2.44, **P); text(gx, gy + 0.35, "SGP41", 8, weight="bold")
    for cx2, cy2, w2, h2 in ((gx - 2.7, gy - 0.32, 0.5, 1.0), (gx + 3.6, gy - 1.4, 1.0, 0.5), (gx + 3.6, gy, 1.0, 0.5)):
        box(cx2, cy2, w2, h2, **P)
    # hood, hanging from the grille's solid patch: closed wall on the vent side (stepping down round H3's
    # pin), left and right sides 1.5 mm above the board (air in), the shelf below
    H = dict(stroke="#0b5394", sw=1.4)
    W = dict(fill="#0b5394", stroke="none", op=0.85)
    el.append(f'<polygon points="{px(91.4):.1f},{py(4.3):.1f} {px(97.4):.1f},{py(4.3):.1f} {px(97.4):.1f},{py(5.4):.1f} '
              f'{px(102.3):.1f},{py(5.4):.1f} {px(102.3):.1f},{py(12.7):.1f} {px(91.4):.1f},{py(12.7):.1f}" '
              f'fill="#9fc5e8" fill-opacity="0.35" stroke="#0b5394" stroke-dasharray="5,3"/>')
    rect(91.4, 4.3, 97.4, 5.1, **W); rect(96.6, 4.3, 97.4, 6.2, **W); rect(96.6, 5.4, 102.3, 6.2, **W)
    rect(91.4, 5.1, 92.2, 12.7, fill="none", **H, dash="2,2")
    rect(101.5, 6.2, 102.3, 12.7, fill="none", **H, dash="2,2")
    text(92.5, 12.2, "hood (front shell); sides 1.5 mm up: air", 8, "#0b5394", "start")
else:
    # the SGP41 with its filter capacitor (left) and heater capacitor and resistor (right) in the middle
    box(84.5, 18.3, 2.44, 2.44, **P); text(84.5, 21.0, "SGP41 (moved)", 9, weight="bold")
    for cx2, cy2, w2, h2 in ((81.8, 18.0, 0.5, 1.0), (88.1, 17.6, 1.0, 0.5), (88.1, 19.0, 1.0, 0.5)):
        box(cx2, cy2, w2, h2, **P)
    lx, ly, cx, cy, cw, ch = 95.5, 9.0, 97.8, 9.0, 1.0, 0.5
# light sensor with its light pipe's tube (about 3 mm across for a 2 mm rod) and its 100 nF
if VARIANT == "f":
    # VEML6031X00: body 2.67 x 2.45, its lands reach 3.08 x 2.86; the white 45 deg wedge in the front shell above it
    box(lx, ly, 2.67, 2.45, **N)
    box(lx, ly, 3.08, 2.86, fill="none", stroke="#274e13", sw=1.0, dash="2,2")
    rect(92.8, 0.3, 96.8, 4.3, fill="none", stroke="#e69138", sw=1.6, dash="6,3")
else:
    box(lx, ly, 2.0, 2.0, **N)
if VARIANT == "f":
    text(92.2, 1.9, "VEML6031X00", 9, anchor="end", weight="bold")
    for vx in (93.6, 96.0):
        el.append(f'<line x1="{px(vx):.1f}" y1="{py(-1.0):.1f}" x2="{px(lx + (vx - lx) * 0.3):.1f}" y2="{py(ly - 1.2):.1f}" stroke="#e69138" stroke-width="2.5" marker-end="url(#arr)"/>')
    text(80.4, 1.0, "ceiling light: top-wall vents, white 45 deg wedge (dashed)", 9, "#b45f06", "start")
elif VARIANT == "e":
    text(lx - 1.1, ly + 3.4, "VEML6030", 9, anchor="start", weight="bold")
    el.append(f'<line x1="{px(79.2):.1f}" y1="{py(-1.0):.1f}" x2="{px(lx):.1f}" y2="{py(ly - 1.2):.1f}" stroke="#e69138" stroke-width="2.5" marker-end="url(#arr)"/>')
    text(80.4, 1.8, "ceiling light: top-wall vent, 45 deg reflector in the front shell", 9, "#b45f06", "start")
else:
    text(lx, ly + 2.5, "VEML6030", 9, weight="bold")
if VARIANT not in ("d", "e", "f"):
    circle(lx, ly, 1.5, stroke="#274e13", sw=1.2, dash="4,3")
box(cx, cy, cw, ch, **N)
# microphone: body 2.65 x 3.5, port at the bottom, centre 1.04 mm from the body's lower edge
mx, my = 88.8, 28.5
box(mx, my, 2.65, 3.5, **N)
circle(mx, my + 1.75 - 1.04, 0.8125, stroke="#274e13", sw=1.2)
circle(mx, my + 1.75 - 1.04, 0.3, fill="#fff", stroke="#274e13")
text(mx - 1.6, my + 0.3, "ICS-43434", 9, anchor="end", weight="bold")
box(mx - 0.6, 25.7, 1.0, 0.5, **N); box(mx + 0.9, 25.7, 1.0, 0.5, **N)   # 100 nF, 100 k
el.append(f'<line x1="{px(mx):.1f}" y1="{py(my + 0.71):.1f}" x2="{px(mx):.1f}" y2="{py(34.6):.1f}" '
          f'stroke="#274e13" stroke-width="2" stroke-dasharray="2,3"/>')
text(mx + 0.4, 33.6, "funnel behind board", 8, "#274e13", "start")
# board name and arrow: to the free area left of the BMP580's row, below C9 (proposal)
nx, ny = {"d": (85.0, 19.0), "e": (82.6, 29.6), "f": (82.6, 29.6)}.get(VARIANT, (79.65, 21.4))
rect(nx - 1.65, ny - 1.6, nx + 1.65, ny + 1.6, fill="none", stroke="#274e13", sw=1.0, dash="2,2")
text(nx, ny + 0.3, "Up/name?", 8, "#274e13")

# legend
ly = py(37.0) + 20
items = (("#777", "none", "today (moves)"), ("#333", "#cccccc", "stays"), ("#b45f06", "#f6b26b", "moved"),
         ("#274e13", "#6aa84f", "new"), ("#999", "#999", "case walls"), ("#a64d79", "none", "keyhole pocket"))
for i, (stroke, fill, label) in enumerate(items):
    x = 20 + i * 115
    el.append(f'<rect x="{x}" y="{ly}" width="18" height="12" fill="{fill}" stroke="{stroke}"/>')
    el.append(f'<text x="{x + 24}" y="{ly + 11}" font-family="Arial" font-size="11">{label}</text>')
el.append(f'<text x="20" y="{ly + 40}" font-family="Arial" font-size="11">Revision 2.0 sensor island, '
          f'placement study 2026-12-06, variant {VARIANT}. Board coordinates in mm; up is the top edge.</text>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WPX:.0f}" height="{HPX:.0f}">'
       f'<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#e69138"/></marker></defs>'
       f'<rect width="100%" height="100%" fill="#fff"/>' + "".join(el) + "</svg>")
open(OUT + ".svg", "w", encoding="utf-8").write(svg)
doc = fitz.open(stream=svg.encode(), filetype="svg")
doc[0].get_pixmap(dpi=96).save(OUT + ".png")
print("written", OUT)
