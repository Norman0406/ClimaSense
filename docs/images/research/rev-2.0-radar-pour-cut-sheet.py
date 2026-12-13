"""To-scale picture of the proposed pour cut beside the radar: today against the cut, copper and heat.

  python docs/images/research/rev-2.0-radar-pour-cut-sheet.py RESULT.json OUT.png [X0]

RESULT.json / .npz from rev-2.0-radar-heat-study.py run with the cases A and X<X0> (default 91.5).
Copper: the routed board of the study's run; the cut is drawn as the pour removed from X0 to the slot
on both layers, with tracks, pads and vias kept as they are (the router would move its vias there).
"""
import base64
import json
import sys

import fitz
import numpy as np

RES, OUT = sys.argv[1], sys.argv[2]
CUT = float(sys.argv[3]) if len(sys.argv) > 3 else 91.5
data = json.load(open(RES))
F = np.load(RES.rsplit(".", 1)[0] + ".npz")
GX0, GY0, GX1, GY1, G = data["grid"]
R = data["results"]
WX0, WY0, WX1, WY1 = 69.0, -3.0, 112.0, 36.0      # window, mm: inside the model's grid (to y 36)
S = 20.0                                          # px per mm: 4 px per 0.2 mm cell, no resampling
PW, PH = (WX1 - WX0) * S, (WY1 - WY0) * S
LEFT, GAP = 30.0, 50.0
W = int(LEFT * 2 + PW * 2 + GAP)
el = []


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=13, color="#222", anchor="start", weight="normal"):
    el.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial" font-size="{size}" fill="{color}" '
              f'text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>')


def window(a):
    r0, r1 = round((WY0 - GY0) / G), round((WY1 - GY0) / G)
    c0, c1 = round((WX0 - GX0) / G), round((WX1 - GX0) / G)
    assert 0 <= r0 < r1 <= a.shape[0] and 0 <= c0 < c1 <= a.shape[1], "window outside the model's grid"
    return a[r0:r1, c0:c1]


def image(rgba, ox, oy):
    k = int(round(G * S))                         # whole pixels per cell
    rgba = np.repeat(np.repeat(rgba, k, axis=0), k, axis=1)
    h, w = rgba.shape[:2]
    pix = fitz.Pixmap(fitz.csRGB, w, h, np.ascontiguousarray(rgba.astype(np.uint8)).tobytes(), True)
    b64 = base64.b64encode(pix.tobytes("png")).decode()
    el.append(f'<image x="{ox:.1f}" y="{oy:.1f}" width="{PW:.1f}" height="{PH:.1f}" preserveAspectRatio="none" '
              f'href="data:image/png;base64,{b64}"/>')


def colour(t):
    stops = np.array([0.0, 0.25, 0.5, 1.0, 2.0, 6.0, 20.0])
    cols = np.array([[255, 255, 255], [255, 250, 205], [255, 236, 150], [254, 196, 79],
                     [251, 140, 50], [222, 70, 40], [150, 20, 30]], float)
    t = np.clip(t, 0, 20.0)
    out = np.zeros(t.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(t, stops, cols[:, c])
    return out


def copper_image(board, top, bot):
    b, t, o = window(board), window(top), window(bot)
    rgb = np.zeros(b.shape + (3,))
    rgb[:] = (205, 225, 195)                                   # FR4 with mask
    rgb[o] = (120, 150, 215)                                   # bottom copper
    rgb[t] = (215, 110, 100)                                   # top copper
    rgb[t & o] = (165, 105, 165)                               # both
    a = np.where(b, 255, 0)[..., None]
    return np.concatenate([rgb, a], axis=2)


def heat_image(board, field):
    b = window(board)
    rgb = colour(np.nan_to_num(window(field)))
    a = np.where(b, 255, 0)[..., None]
    return np.concatenate([rgb, a], axis=2)


def P(x, y, ox, oy):
    return ox + (x - WX0) * S, oy + (y - WY0) * S


def rect(x0, y0, x1, y1, ox, oy, stroke="#333", sw=1.2, dash=None, fill="none", op=1.0):
    a, b = P(x0, y0, ox, oy)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    el.append(f'<rect x="{a:.1f}" y="{b:.1f}" width="{(x1 - x0) * S:.1f}" height="{(y1 - y0) * S:.1f}" '
              f'fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def line(pts, ox, oy, stroke="#1a7a1a", sw=2.0, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    s = " ".join(f"{P(x, y, ox, oy)[0]:.1f},{P(x, y, ox, oy)[1]:.1f}" for x, y in pts)
    el.append(f'<polyline points="{s}" fill="none" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def lab(x, y, s, ox, oy, size=11, color="#111", anchor="middle", weight="normal"):
    a, b = P(x, y, ox, oy)
    text(a, b, s, size, color, anchor, weight)


J6 = {1: (84.19, 3.9, "TX"), 2: (86.73, 3.9, "RX"), 3: (89.27, 3.9, "GND"), 4: (91.81, 3.9, "3V3 n.c."),
      5: (85.46, 30.1, "OUT n.c."), 6: (88.0, 30.1, "GND"), 7: (90.54, 30.1, "5V"),
      8: (96.46, 18.78, "3V3"), 9: (96.46, 16.24, "GND"), 10: (96.46, 13.7, "TX"), 11: (96.46, 11.16, "RX"),
      12: (96.46, 8.62, "OT2 n.c.")}


def annotate(ox, oy, cut, heat):
    ink = "#111" if not heat else "#222"
    rect(82.5, 3.0, 93.5, 31.0, ox, oy, stroke="#8a5a00", sw=1.6)
    lab(88.0, 17.0, "LD2412", ox, oy, 13, "#8a5a00", weight="bold")
    lab(88.0, 18.6, "11 x 28, 0.45 W", ox, oy, 11, "#8a5a00")
    rect(78.0, 7.0, 98.0, 27.0, ox, oy, stroke="#1f5fb4", sw=1.2, dash="6,3")
    lab(80.0, 26.2, "LD2410S", ox, oy, 11, "#1f5fb4", "start")
    for n, (x, y, name) in J6.items():
        a, b = P(x, y, ox, oy)
        gnd = name == "GND"
        el.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{0.85 * S:.1f}" fill="none" '
                  f'stroke="{"#0a6a0a" if gnd else "#333"}" stroke-width="{2.2 if gnd else 1.0}"/>')
        if n <= 7:
            lab(x, y + (2.4 if y < 17 else -1.6), name, ox, oy, 9, "#0a6a0a" if gnd else ink)
        else:
            lab(x + 1.3, y + 0.35, name, ox, oy, 9, "#0a6a0a" if gnd else ink, "start")
    for ref, x, y, w, h in (("C35", 95.75, 28.5, 2.76, 1.35), ("TP25", 94.1, 8.6, 1.0, 1.0),
                            ("TP16", 92.5, 11.4, 1.0, 1.0), ("TP28", 92.4, 28.5, 1.0, 1.0)):
        rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, ox, oy, stroke="#555", sw=0.8)
        lab(x, y - h / 2 - 0.3, ref, ox, oy, 9, "#444")
    lab(110.0, 1.6, "sensor island", ox, oy, 11, "#555", "end")
    lab(107.5, 8.0, "SCD41", ox, oy, 11, "#555")
    lab(100.75, 35.6, "slot", ox, oy, 10, "#555")
    if cut:
        rect(CUT, 0.0, 100.0, 34.0, ox, oy, stroke="#0a6a0a", sw=2.0, dash="7,4")
        lab((CUT + 100) / 2, -0.8, f"no pour, x {CUT:g} to 100", ox, oy, 12, "#0a6a0a", weight="bold")
        if not heat:
            # ground by track, indicative only: the router draws them
            line([(96.46, 16.24), (CUT - 0.6, 16.24)], ox, oy, dash="5,3")
            line([(96.655, 28.5), (96.655, 26.6), (CUT - 0.6, 26.6)], ox, oy, dash="5,3")
            lab(94.0, 15.5, "GND by track", ox, oy, 10, "#0a6a0a")
            lab(94.0, 25.9, "GND by track", ox, oy, 10, "#0a6a0a")


def panel(ox, oy, title, img, cut, heat):
    text(ox, oy - 10, title, 15, "#111", weight="bold")
    image(img, ox, oy)
    el.append(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{PW:.1f}" height="{PH:.1f}" fill="none" stroke="#999"/>')
    annotate(ox, oy, cut, heat)
    # scale bar
    a, b = P(70.0, 35.2, ox, oy)
    el.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{a + 5 * S:.1f}" y2="{b:.1f}" stroke="#111" stroke-width="3"/>')
    text(a + 2.5 * S, b - 5, "5 mm", 11, "#111", "middle")


board = F["A_board"]
top, bot = F["L_top"], F["L_bot"]
band = np.zeros_like(board)
band[:, int((CUT - GX0) / G):int((100.0 - GX0) / G)] = True
top_c = np.where(band, F["L_tracks_top"], top)
bot_c = np.where(band, F["L_tracks_bot"], bot)
kA = [k for k in R if k.split()[0] == "A"][0]
kX = [k for k in R if k.split()[0] == f"X{CUT:g}"][0]
rA, rX = R[kA], R[kX]

y = 34
text(LEFT, y, f"Revision 2.0, proposal: the ground pour cut back from the slot to x {CUT:g}, to scale", 22, "#111",
     weight="bold")
text(LEFT, y + 24, "Left today, right the proposal. The radar, the parts and every track stay; only the pour "
     "between the LD2412's right pin column and the slot goes, on both layers.", 13, "#333")
text(LEFT, y + 41, "Both LD2412 ground pins (green rings) keep the pour; the LD2410S's ground pin and C35's ground "
     "land get a track to it (dashed: indicative, the router draws them).", 13, "#333")
y += 80
oy = y + 20
panel(LEFT, oy, "Today: copper (top red, bottom blue, both purple)", copper_image(board, top, bot), False, False)
panel(LEFT + PW + GAP, oy, f"Proposal: no pour from x {CUT:g} to the slot",
      copper_image(board, top_c, bot_c), True, False)
y = oy + PH + 50
oy = y + 20
panel(LEFT, oy, "Today: heat from the LD2412's 0.45 W, case open", heat_image(board, F["A_open"]), False, True)
panel(LEFT + PW + GAP, oy, "Proposal: the same 0.45 W", heat_image(board, F[f"X{CUT:g}_open"]), True, True)
y = oy + PH + 30
# colour scale
ticks = (0, 0.25, 0.5, 1, 2, 6, 20)
for i in range(120):
    t = float(np.interp(i / 119 * 300, np.linspace(0, 300, len(ticks)), ticks))
    c = colour(np.array(t))
    el.append(f'<rect x="{LEFT + i * 2.5:.1f}" y="{y:.1f}" width="2.6" height="12" '
              f'fill="rgb({int(c[0])},{int(c[1])},{int(c[2])})"/>')
for t in ticks:
    text(LEFT + float(np.interp(t, ticks, np.linspace(0, 300, len(ticks)))), y + 27, f"{t:g}" + (" K" if t == 20 else ""),
         11, "#333", "middle")
y += 60
text(LEFT, y, "Rise from the radar alone (this model; the review's model of 2026-12-10 gave +1.1 K open and +3.6 K "
     "under the panel at the SHT45 for today's board)", 15, "#111", weight="bold")
y += 19
text(LEFT, y, "Redrawn on 2026-12-13 with FR4's conductivity in the plane of the board, 0.81 W/mK; the sheet of 2026-12-12 "
     "was drawn with 0.30 W/mK, the value through its thickness, and showed about half these rises.", 13, "#333")
rows = [("", "today", f"x {CUT:g} to 100", "change"),
        ("SHT45, open", rA["open"]["sht45"], rX["open"]["sht45"]),
        ("SHT45, under panel", rA["under panel"]["sht45"], rX["under panel"]["sht45"]),
        ("SCD41, open", rA["open"]["scd41"], rX["open"]["scd41"]),
        ("SCD41, under panel", rA["under panel"]["scd41"], rX["under panel"]["scd41"]),
        ("radar pins, open", rA["open"]["radar"], rX["open"]["radar"])]
cols = (LEFT, LEFT + 200, LEFT + 300, LEFT + 420)
for i, r in enumerate(rows):
    y += 21
    if i == 0:
        for j, v in enumerate(r):
            text(cols[j], y, v, 13, "#555", weight="bold")
        continue
    a, b = r[1], r[2]
    for j, v in enumerate((r[0], f"+{a:.2f} K", f"+{b:.2f} K", f"{100 * (b - a) / a:+.0f} %")):
        text(cols[j], y, v, 13, "#111")
y += 34
for line_ in ("What changes on the board: the pour's outline in gen_pcb.py / route_board.py (a keep-out for the "
              "pours from x " + f"{CUT:g}" + " to the slot); J6.9 and C35.2 reach the pour by track;",
              "the router's vias in the band move or go; the RX/TX lines and the lines to the island cross "
              f"{100 - CUT:g} mm without a ground plane under them (the island has none either).",
              "Then a full routing run, the board check, the audit, the order files and their check, as for any "
              "board change."):
    text(LEFT, y, line_, 13, "#333")
    y += 17
y += 20

# --- close-up of the two pin rows at the cut's edge (fine raster from rev-2.0-radar-pour-cut-closeup.py) ---
if len(sys.argv) > 4:
    C = np.load(sys.argv[4])
    S2 = 50.0                                   # 1 px per 0.02 mm cell
    text(LEFT, y + 10, f"Close-up at the cut's edge, x {CUT:g}: the pin rows as the board file has them "
         "(0.02 mm raster), today and with the pour removed from the cut to the slot", 15, "#111", weight="bold")
    y += 34
    for name, pins, note in (
            ("top", ((89.27, 3.9, "3 GND"), (91.81, 3.9, "4 3V3, n.c.")),
             "Pin 3 keeps all four spokes, its land 0.63 mm from the cut; pin 4 has no net and was never on the pour: the cut runs along the edge of its 0.2 mm gap, so no sliver stays."),
            ("bottom", ((88.0, 30.1, "6 GND"), (90.54, 30.1, "7 5V")),
             "Pin 6 keeps all four spokes, 1.9 mm from the cut; pin 7 (5 V, by track) keeps its 0.2 mm gap, which the cut crosses: the pour ends in a blunt corner above and below it, no sliver.")):
        wx0, wy0, wx1, wy1 = C[f"{name}_win"]
        pw, ph = (wx1 - wx0) * S2, (wy1 - wy0) * S2
        b = C[f"{name}_board"]
        for k, (label_, cut) in enumerate((("today", False), (f"cut from x {CUT:g}", True))):
            ox = LEFT + k * (pw + GAP)
            oy = y + 22
            t, o = C[f"{name}_top"], C[f"{name}_bot"]
            if cut:
                xs = wx0 + (np.arange(b.shape[1]) + 0.5) * 0.02
                m = np.broadcast_to(xs >= CUT, b.shape)
                t = np.where(m, C[f"{name}_ttop"], t)
                o = np.where(m, C[f"{name}_tbot"], o)
            rgb = np.zeros(b.shape + (3,))
            rgb[:] = (205, 225, 195)
            rgb[o] = (120, 150, 215)
            rgb[t] = (215, 110, 100)
            rgb[t & o] = (165, 105, 165)
            img = np.concatenate([rgb, np.where(b, 255, 0)[..., None]], axis=2)
            h, w = b.shape
            pix = fitz.Pixmap(fitz.csRGB, w, h, np.ascontiguousarray(img.astype(np.uint8)).tobytes(), True)
            b64 = base64.b64encode(pix.tobytes("png")).decode()
            text(ox, oy - 8, f"{'Top' if name == 'top' else 'Bottom'} pin row, {label_}", 13, "#111", weight="bold")
            el.append(f'<image x="{ox:.1f}" y="{oy:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
                      f'preserveAspectRatio="none" href="data:image/png;base64,{b64}"/>')
            el.append(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="none" stroke="#999"/>')
            Q = lambda x, yy: (ox + (x - wx0) * S2, oy + (yy - wy0) * S2)
            for px_, py_, nm_ in pins:
                a, c = Q(px_, py_ + (1.45 if name == "top" else -1.2))
                text(a, c, nm_, 12, "#0a6a0a" if "GND" in nm_ else "#111", "middle", "bold")
            if cut:
                a, c = Q(CUT, wy0)
                el.append(f'<line x1="{a:.1f}" y1="{c:.1f}" x2="{a:.1f}" y2="{c + ph:.1f}" stroke="#0a6a0a" '
                          f'stroke-width="2" stroke-dasharray="7,4"/>')
                text(a + 4, c + 14, f"x {CUT:g}", 11, "#0a6a0a")
                gnd = pins[0][0]
                a1, c1 = Q(gnd + 0.85, pins[0][1] + (-1.3 if name == "top" else 1.5))
                a2, _ = Q(CUT, 0)
                el.append(f'<line x1="{a1:.1f}" y1="{c1:.1f}" x2="{a2:.1f}" y2="{c1:.1f}" stroke="#111" stroke-width="1.2"/>')
                text((a1 + a2) / 2, c1 - 4, f"{CUT - gnd - 0.85:.2f} mm", 11, "#111", "middle")
            a, c = Q(wx0 + 0.5, wy1 - 0.3)
            el.append(f'<line x1="{a:.1f}" y1="{c:.1f}" x2="{a + S2:.1f}" y2="{c:.1f}" stroke="#111" stroke-width="3"/>')
            text(a + S2 / 2, c - 5, "1 mm", 11, "#111", "middle")
        y += 22 + ph + 18
        text(LEFT, y, note, 13, "#333")
        y += 30
svg = ('<?xml version="1.0" encoding="UTF-8"?>'
       f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{int(y)}" viewBox="0 0 {W} {int(y)}">'
       '<rect width="100%" height="100%" fill="#fff"/>' + "".join(el) + "</svg>")
doc = fitz.open(stream=svg.encode(), filetype="svg")
doc[0].get_pixmap(dpi=96).save(OUT)
print("wrote", OUT, W, int(y))
