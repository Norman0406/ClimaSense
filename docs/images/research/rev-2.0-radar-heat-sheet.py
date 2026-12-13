"""To-scale sheet of the radar positions with the heat model's results.

  python docs/images/research/rev-2.0-radar-heat-sheet.py RESULT.json OUT.png

RESULT.json (and RESULT.npz beside it) come from rev-2.0-radar-heat-study.py. Needs numpy and PyMuPDF.
"""
import base64
import json
import sys

import fitz
import numpy as np

RES, OUT = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else "positions"
data = json.load(open(RES))
F = np.load(RES.rsplit(".", 1)[0] + ".npz")
GX0, GY0, GX1, GY1, G = data["grid"]
PARTS = data["parts"]
R = data["results"]
S = 10.0                    # px per mm
LEFT = 30.0
W = 1700
VMAX = 20.0                 # K, top of the colour scale
el = []


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=13, color="#222", anchor="start", weight="normal"):
    el.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial" font-size="{size}" fill="{color}" '
              f'text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>')


def colour(t):
    """0 K white, 0.5 K pale yellow, 2 K orange, 20 K dark red: weighted to the low end."""
    stops = np.array([0.0, 0.25, 0.5, 1.0, 2.0, 6.0, 20.0])
    cols = np.array([[255, 255, 255], [255, 250, 205], [255, 236, 150], [254, 196, 79],
                     [251, 140, 50], [222, 70, 40], [150, 20, 30]], float)
    t = np.clip(t, 0, VMAX)
    out = np.zeros(t.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(t, stops, cols[:, c])
    return out


def heat_image(field, board, cu, ox, oy):
    """The field as an RGBA PNG placed at board coordinates (ox, oy) = top-left of the grid in px."""
    rgb = colour(np.nan_to_num(field))
    # FR4 without copper slightly darker, so the pours and the island read.
    rgb = np.where(board[..., None] & ~cu[..., None], rgb * 0.93, rgb)
    a = np.where(board, 255, 0)[..., None]
    img = np.concatenate([rgb, a], axis=2).astype(np.uint8)
    h, w = board.shape
    pix = fitz.Pixmap(fitz.csRGB, w, h, img.tobytes(), True)
    b64 = base64.b64encode(pix.tobytes("png")).decode()
    el.append(f'<image x="{ox:.1f}" y="{oy:.1f}" width="{w * G * S:.1f}" height="{h * G * S:.1f}" '
              f'preserveAspectRatio="none" href="data:image/png;base64,{b64}"/>')


def outline(board, ox, oy):
    """Board edge as short segments between inside and outside cells."""
    segs = []
    h, w = board.shape
    for r in range(h):
        row = board[r]
        d = np.nonzero(row[1:] != row[:-1])[0]
        for c in d:
            x = ox + (c + 1) * G * S
            segs.append(f"M{x:.1f},{oy + r * G * S:.1f}v{G * S:.1f}")
    for c in range(w):
        col = board[:, c]
        d = np.nonzero(col[1:] != col[:-1])[0]
        for r in d:
            y = oy + (r + 1) * G * S
            segs.append(f"M{ox + c * G * S:.1f},{y:.1f}h{G * S:.1f}")
    el.append(f'<path d="{"".join(segs)}" stroke="#2f5d1e" stroke-width="1.6" fill="none"/>')


def rect(x0, y0, x1, y1, ox, oy, stroke="#555", sw=0.8, fill="none", dash=None, op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    el.append(f'<rect x="{ox + (x0 - GX0) * S:.1f}" y="{oy + (y0 - GY0) * S:.1f}" width="{(x1 - x0) * S:.1f}" '
              f'height="{(y1 - y0) * S:.1f}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def circ(x, y, r, ox, oy, fill="#c8a020", stroke="#5a4500"):
    el.append(f'<circle cx="{ox + (x - GX0) * S:.1f}" cy="{oy + (y - GY0) * S:.1f}" r="{r * S:.1f}" '
              f'fill="{fill}" stroke="{stroke}" stroke-width="0.8"/>')


def label(x, y, s, ox, oy, size=12, color="#111", anchor="middle", weight="normal"):
    text(ox + (x - GX0) * S, oy + (y - GY0) * S, s, size, color, anchor, weight)


def parts(ox, oy, shifted):
    radar_strip = ("J6", "U13", "R28", "C34", "R15", "C35")
    for ref, (x0, y0, x1, y1) in PARTS.items():
        if ref.startswith(("H", "FH")):
            continue
        if shifted:
            if ref in radar_strip:
                continue
            if x0 >= 100.0:
                x0, x1 = x0 - 24.0, x1 - 24.0
        stroke, sw = ("#333", 1.2) if ref in ("U4", "U5", "U6", "J6", "J5", "J1") else ("#777", 0.6)
        rect(x0, y0, x1, y1, ox, oy, stroke=stroke, sw=sw)
    d = -24.0 if shifted else 0.0
    rect(12.5, 2.0, 71.7, 31.2, ox, oy, stroke="#3d5a99", sw=1.4, dash="7,4")
    label(42.0, 29.6, "e-paper panel (on its frame, over the board)", ox, oy, 11, "#3d5a99")
    label(13.0, 17.5, "ESP32-C6", ox, oy, 12, "#111", weight="bold")
    label(109.0 + d, 7.9, "SCD41", ox, oy, 12, "#111", weight="bold")
    label(119.5 + d, 23.2, "SHT45", ox, oy, 12, "#111", weight="bold")
    label(66.0, 33.0, "J5", ox, oy, 10, "#555")


def row(key, title, note, y_top, y_lo, y_hi, shifted, tab_h=None):
    text(LEFT, y_top, title, 17, "#111", weight="bold")
    for i, line in enumerate(note):
        text(LEFT, y_top + 19 + 16 * i, line, 13, "#333")
    oy = y_top + 22 + 16 * len(note) - (y_lo - GY0) * S + 8
    ox = LEFT
    board = F[key + "_board"]
    r0, r1 = int((y_lo - GY0) / G), int((y_hi - GY0) / G)
    sub = lambda a: a[r0:r1]
    heat_image(sub(F[key + "_open"]), sub(board), sub(F[key + "_cu"]), ox, oy + (y_lo - GY0) * S)
    outline(sub(board), ox, oy + (y_lo - GY0) * S)
    parts(ox, oy, shifted)
    if key in ("A", "P5", "MA", "MW", "MN"):
        label(88.0, 17.2, "radar J6", ox, oy, 13, "#111", weight="bold")
        label(88.0, 19.0, "LD2412 0.45 W", ox, oy, 11, "#111")
    band = {"P5": (95.0, 100.0), "MW": (93.5, 100.0), "MN": (81.0, 100.0)}.get(key)
    if band:
        rect(band[0], 0.0, band[1], 34.0, ox, oy, stroke="#2f5d1e", sw=1.4, dash="4,3")
        label((band[0] + band[1]) / 2, -0.6, "no pour, both layers", ox, oy, 11, "#2f5d1e")
    if tab_h:
        cy = -tab_h / 2
        rect(42.5, cy - 5.5, 70.5, cy + 5.5, ox, oy, stroke="#8a5a00", sw=1.6)
        for dy in (-3.9, -1.3, 1.3, 3.9):
            circ(56.5 - 13.1, cy + dy, 0.75, ox, oy)
        for dy in (-2.6, 0.0, 2.6):
            circ(56.5 + 13.1, cy + dy, 0.75, ox, oy)
        label(56.5, cy - 0.6, "LD2412 28 x 11, lying", ox, oy, 12, "#111", weight="bold")
        label(56.5, cy + 1.3, "0.45 W", ox, oy, 11, "#111")
        if tab_h >= 22:
            rect(46.5, cy - 10.0, 66.5, cy + 10.0, ox, oy, stroke="#1f5fb4", sw=1.4)
            label(56.5, cy - 8.0, "LD2410S 20 x 20 (the other footprint)", ox, oy, 11, "#1f5fb4")
        label(40.0, -tab_h + 3.0, f"tab 31 x {tab_h:.0f} mm", ox, oy, 12, "#2f5d1e", "end")
        label(40.0, -tab_h + 4.7, "x 41 to 72", ox, oy, 11, "#2f5d1e", "end")
        label(84.0, 33.0, "board 103 mm again (strip x 76-100 gone, island back 24 mm)", ox, oy, 11, "#2f5d1e")
    res = R[[k for k in R if k.split()[0] == key][0]]
    bx = ox + (130.5 - GX0) * S
    by = oy + (max(y_lo, -2.0) - GY0) * S + 20
    text(bx, by, "rise at the SHT45", 13, "#111", weight="bold")
    text(bx, by + 20, f"open: +{res['open']['sht45']:.2f} K", 14, "#111")
    text(bx, by + 40, f"under panel: +{res['under panel']['sht45']:.2f} K", 14, "#111")
    text(bx, by + 64, f"SCD41: +{res['open']['scd41']:.1f} / +{res['under panel']['scd41']:.1f} K", 12, "#444")
    if "module" in res["open"]:
        text(bx, by + 82, f"module: +{res['open']['module']:.0f} / +{res['under panel']['module']:.0f} K", 12,
             "#a01010" if res['under panel']['module'] > 50 else "#444", weight="bold")
        text(bx, by + 100, f"into the board: {100 * (1 - res['open']['air_W'] / 0.45):.0f} %", 12, "#444")
    else:
        text(bx, by + 82, f"radar pins: +{res['open']['radar']:.0f} / +{res['under panel']['radar']:.0f} K", 12, "#444")
    return oy + (y_hi - GY0) * S


y = 34
text(LEFT, y, "Revision 2.0: where else the radar could go, to scale, with the heat it puts into the board"
     if MODE != "pour" else "Revision 2.0: the radar where it is, the ground pour changed, to scale, with its heat", 22,
     "#111", weight="bold")
text(LEFT, y + 24, "Colour: the board's temperature rise from the LD2412's 0.45 W alone, both faces open (10 W/m2K); "
     "the case's air is not modelled. Copper and courtyards from the routed board of 2026-12-12.", 13, "#333")
text(LEFT, y + 41, "Steady state of both copper layers and the FR4 on a 0.2 mm grid "
     "(docs/images/research/rev-2.0-radar-heat-study.py). Under the panel: 3 W/m2K on the top face, 8 on the back.",
     13, "#333")
text(LEFT, y + 58, "Redrawn on 2026-12-13 with FR4's conductivity in the plane of the board, 0.81 W/mK; the sheet of "
     "2026-12-12 was drawn with 0.30 W/mK, the value through its thickness, and showed about half these rises.",
     13, "#333")
# colour scale
sx, sy = LEFT, y + 75


def res_of(key):
    return R[[k for k in R if k.split()[0].rstrip(":") == key][0]]


def share(key, base="A"):
    """The SHT45's rise in a case as a share of the base case's, open and under the panel."""
    a, b = sorted(100 * res_of(key)[c]["sht45"] / res_of(base)[c]["sht45"] for c in ("open", "under panel"))
    return f"{a:.0f} %" if round(a) == round(b) else f"{a:.0f} to {b:.0f} %"
TICKS = (0, 0.25, 0.5, 1, 2, 6, 20)


def scale_pos(t):
    return np.interp(t, TICKS, np.linspace(0, 300, len(TICKS)))


for i in range(120):
    t = float(np.interp(i / 119 * 300, np.linspace(0, 300, len(TICKS)), TICKS))
    c = colour(np.array(t))
    el.append(f'<rect x="{sx + i * 2.5:.1f}" y="{sy:.1f}" width="2.6" height="12" '
              f'fill="rgb({int(c[0])},{int(c[1])},{int(c[2])})"/>')
for t in TICKS:
    text(sx + scale_pos(t), sy + 27, f"{t:g}" + (" K" if t == 20 else ""), 11, "#333", "middle")
text(sx + 340, sy + 11, "FR4 without copper (the island, the tongue) is drawn a little darker.", 11, "#555")

if MODE == "pour":
    y = row("MA", "A. Today: the pour runs under the radar and up to the slot",
            ["The module as a body of its own: its pins (20 K/W), the air gap under it (15 W/m2K) and its front "
             "face to the room. Most of its 0.45 W enters the board through the ground pins."],
            y + 137, -2.0, 36.0, False) + 40
    y = row("MW", "W. The pour stays under the radar, cut back 6.5 mm from the slot (x 93.5 to 100)",
            ["The heat still spreads to the left into the main pour, but no copper carries it to the slot's edge. "
             "The LD2410S's column (x 96.5), C35, TP25 and TP16 move out of the band",
             "(the LD2410S turned 180 degrees puts its column at x 79.5); a 5 mm band (x 95 to 100) keeps them "
             "where they are, with ground tracks, for nearly the same result."],
            y, -2.0, 36.0, False) + 40
    y = row("MN", "N. No pour under the radar at all (x 81 to 100)",
            ["The heat does not go away: it reaches the board through the pins and the air gap all the same, "
             "now into bare FR4 beside the slot, and the module itself runs hot."],
            y, -2.0, 36.0, False) + 40
    text(LEFT, y, "Radar fixed on its strip: SHT45 rise from the LD2412 alone (open / under panel; A to W with the heat put in at the pins, N with the module as a body)", 15, "#111",
         weight="bold")
    g = lambda k, c: res_of(k)[c]["sht45"]
    mod = lambda k: "+{:.0f} / +{:.0f} K".format(res_of(k)["open"]["module"], res_of(k)["under panel"]["module"])
    rows = [
        ("A", "today", g("A", "open"), g("A", "under panel"), f"module about {mod('MA')} above the room"),
        ("R", "LD2412 turned 180 degrees", g("R", "open"), g("R", "under panel"), "no gain: the heat enters the same pour"),
        ("P2.5", "no pour 2.5 mm beside the slot", g("P2.5", "open"), g("P2.5", "under panel"), f"{share('P2.5')} of A"),
        ("P5", "no pour 5 mm beside the slot", g("P5", "open"), g("P5", "under panel"), f"{share('P5')} of A; LD2410S, C35, TP28 stay, ground by track"),
        ("W", "no pour 6.5 mm beside the slot", g("W", "open"), g("W", "under panel"), f"{share('W')} of A; LD2410S turned, C35, TP25, TP16 moved"),
        ("N", "no pour under the radar (x 81-100)", g("MN", "open"), g("MN", "under panel"),
         f"worse than W; the module {mod('MN')} above the room: {25 + res_of('MN')['under panel']['module']:.0f} °C at 25 °C"),
    ]
    cols = (LEFT, LEFT + 60, LEFT + 380, LEFT + 470, LEFT + 590)
    y += 26
    for i, h in enumerate(("", "copper", "open", "under panel", "")):
        text(cols[i], y, h, 13, "#555", weight="bold")
    for r in rows:
        y += 20
        for i, v in enumerate(r):
            v = f"+{v:.2f} K" if isinstance(v, float) else v
            text(cols[i], y, v, 13, "#111", weight="bold" if i == 0 else "normal")
    y += 34
    cuts = sorted(100 * (1 - g(k, c) / g("ref", c)) for k in ("Pref5", "Wref") for c in ("open", "under panel"))
    text(LEFT, y, f"The same bands also cut the ESP32's and the regulators' share at the SHT45 by {cuts[0]:.0f} to {cuts[-1]:.0f} % "
         f"(the ESP32's 0.45 W: +{g('ref', 'open'):.2f} K open today, +{g('Pref5', 'open'):.2f} with 5 mm, "
         f"+{g('Wref', 'open'):.2f} with 6.5 mm).", 13, "#333")
    text(LEFT, y + 17, "Not modelled: the warm air in the radar's vented chamber; the pins' and the gap's values "
         "are estimates (pins 15 to 25 K/W).", 13, "#333")
    y += 40
else:
    y = row("A", "A. Today: LD2412 on the strip x 76 to 100, beside the slot to the sensor island",
            ["Heat reaches the island through the slot's three bridges and, more, round the slot's ends through the "
             "main pour; the SCD41 is 6 mm across the slot."],
            y + 137, -2.0, 36.0, False) + 40
    y = row("B1", "B1. Tab above the top edge, x 41 to 72, for the LD2412 alone (the LD2410S footprint goes)",
            ["Right of the buttons, outside the panel; the strip x 76-100 goes, so the board is 103 mm long again "
             "and the island sits where it was before 2026-12-09.",
             "U13 and its four parts move beside the tab under the panel; IO18/IO19/IO3 run along the top edge. "
             "The case steps up 14 mm over the tab."],
            y, -16.0, 36.0, True, 14.0) + 40
    y = row("B2", "B2. The same tab, 22 mm high, with both footprints centred (one module fitted per board)",
            ["Keeps the choice between the two modules. The case steps up 22 mm over x 41 to 72."],
            y, -24.0, 36.0, True, 22.0) + 40
    y = row("P5", "P. Today's place, the ground pour on both layers cut back 5 mm from the slot (x 95 to 100; tracks and pads stay)",
            ["The pour no longer carries the heat up to the slot's edge and round its ends; the radar's pins run "
             f"{res_of('P5')['open']['radar'] - res_of('A')['open']['radar']:.1f} K warmer. "
             "The LD2410S's column (x 96.5), C35 and TP28 lie in the band and need tracks to ground."],
            y, -2.0, 36.0, False) + 40

    # summary table
    text(LEFT, y, "All options, SHT45 rise from the radar alone (this model; the review's model of 2026-12-10 gave "
         "+1.1 / +3.6 K for A)", 15, "#111", weight="bold")
    rows = [
        ("A", "today, strip x 76-100", f"+{R['A today, x 76-100']['open']['sht45']:.2f}",
         f"+{R['A today, x 76-100']['under panel']['sht45']:.2f}", "built, reviewed"),
        ("B1", "tab x 41-72, LD2412 only", *[f"+{R[k][c]['sht45']:.2f}" for k in R if k.startswith('B1') for c in ('open', 'under panel')],
         f"{share('B1')} of A; board, island, BUNDLE and case redrawn"),
        ("B2", "tab x 41-72, both modules", *[f"+{R[k][c]['sht45']:.2f}" for k in R if k.startswith('B2') for c in ('open', 'under panel')],
         f"{share('B2')} of A; a 22 mm step in the case"),
        ("C", "today + a slot left of the strip", f"+{R['C today + slot left of the strip']['open']['sht45']:.2f}",
         f"+{R['C today + slot left of the strip']['under panel']['sht45']:.2f}",
         "worse: the strip loses the main pour that spreads the heat"),
        ("ref", "the same 0.45 W at the ESP32 module", f"+{R['ref: at the ESP32 module']['open']['sht45']:.2f}",
         f"+{R['ref: at the ESP32 module']['under panel']['sht45']:.2f}", "the floor any on-board place can reach"),
        ("P2.5", "today, no pour 2.5 mm beside the slot", *[f"+{R[k][c]['sht45']:.2f}" for k in R if k.split()[0] == "P2.5" for c in ('open', 'under panel')],
         f"{share('P2.5')} of A"),
        ("P5", "today, no pour 5 mm beside the slot", *[f"+{R[k][c]['sht45']:.2f}" for k in R if k.split()[0] == "P5" for c in ('open', 'under panel')],
         f"{share('P5')} of A; the ESP32's share falls by a like fraction"),
        ("D", "LD2410S at today's place (0.4 mW)", "+0.00", "+0.00", "1/1000 of A; weaker on people keeping still"),
        ("E", "LD2412 off the board, on a cable", "0", "0", "a second housing; product choice"),
    ]
    cols = (LEFT, LEFT + 50, LEFT + 380, LEFT + 470, LEFT + 590)
    y += 26
    for i, h in enumerate(("", "radar", "open", "under panel", "")):
        text(cols[i], y, h, 13, "#555", weight="bold")
    for r in rows:
        y += 20
        for i, v in enumerate(r):
            text(cols[i], y, v, 13, "#111", weight="bold" if i == 0 else "normal")
    y += 34
    text(LEFT, y, "Not modelled: the warm air. On the tab the radar's air rises away from the board; today it rises in "
         "its own vented chamber beside the island, behind the case's partition.", 13, "#333")
    text(LEFT, y + 17, "Rejected without a number: the left end (the Wi-Fi antenna's keep-out), a tab below "
         "(its heat would rise across the board), a tab on a thin neck (the module would run about 50 K above the room).", 13, "#333")
    y += 40

svg = ('<?xml version="1.0" encoding="UTF-8"?>' f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{int(y)}" viewBox="0 0 {W} {int(y)}">'
       f'<rect width="100%" height="100%" fill="#fff"/>' + "".join(el) + "</svg>")
doc = fitz.open(stream=svg.encode(), filetype="svg")
doc[0].get_pixmap(dpi=96).save(OUT)
print("wrote", OUT, W, int(y))
