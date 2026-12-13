"""Where the radar's heat reaches the SHT45: a steady-state heat model of the revision 2.0 board.

Run with KiCad's Python:
  "C:/Program Files/KiCad/10.0/bin/python.exe" docs/images/research/rev-2.0-radar-heat-study.py OUT.json [CASES [K]]

CASES: the keys of the cases to run, with commas ("all" for every case); K: FR4's conductivity in the
plane of the board in W/mK (0.81 if left out, 1.06 for the upper case).

Reads hardware/rev-2.0/climasense.kicad_pcb, rasterises its outline and both copper layers on a
0.2 mm grid, and solves the board as a thin plate: in-plane conduction through FR4 and copper,
convection from both faces with a film coefficient each. Both layers are taken as one plate (through
the 1.6 mm FR4 the layers couple at about 190 W/m2K, K_FR4_THROUGH / T_FR4, twenty times the film
coefficient). The parts' own mass and surfaces, the case and the air rising inside it are left out,
as in the heat model of REVIEW-2026-12-10.md, whose numbers this one is checked against: for the
board before the pours were cut back this model gives +1.17 K open and +3.68 K under the panel at
the SHT45, the review's +1.1 and +3.6 K.

Corrected on 2026-12-13 (pre-order check, delta run): until then the plate conducted with 0.30 W/mK,
FR4's value through its thickness, and every rise at the sensors came out at about half.

Each option moves the radar's 0.45 W (LD2412, 90 mA at 5 V) to another place, changing the board's
outline where the option does, and reports the temperature rise at the SHT45 (U5), the SCD41 (U6)
and the radar's own pins.
"""
import json
import math
import sys

import numpy as np
import wx

wx.DisableAsserts()
import pcbnew  # noqa: E402

BOARD = "hardware/rev-2.0/climasense.kicad_pcb"
OUT = sys.argv[1] if len(sys.argv) > 1 else "radar-heat.json"
ONLY = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != "all" else None   # only the cases listed
G = 0.2                        # mm per cell
X0, Y0, X1, Y1 = -2.0, -26.0, 129.0, 36.0
NX, NY = int(round((X1 - X0) / G)), int(round((Y1 - Y0) / G))
K_CU, T_CU = 385.0, 35e-6      # W/mK, m (1 oz)
# FR4 conducts better along its glass cloth than across it.
#   In the plane of the board, the direction this plate conducts in: 0.81 W/mK (Azar and Graebner,
#   "Experimental determination of thermal conductivity of printed wiring boards", SEMI-THERM 1996;
#   Graebner, "Thermal conductivity of printed wiring boards", Electronics Cooling 1995: 0.8 for a
#   board with no copper). The upper case is 1.06 (Sarvar, Poole and Witting 1990): the third argument.
#   Through the thickness: 0.30 W/mK (0.29 and 0.34 in the same papers, 0.3 to 0.4 on laminate data
#   sheets). It only couples the two copper layers (the docstring's 190 W/m2K) and enters no conductance.
K_FR4_IN_PLANE = float(sys.argv[3]) if len(sys.argv) > 3 else 0.81
K_FR4_THROUGH = 0.30
T_FR4 = 1.6e-3                 # m
P_RADAR = 0.45                 # W
nm = 1e-6
COURTYARDS = {}
TRACKS = {}                    # tracks and pads alone, per layer, for the cases that cut the pour


def cell_centres():
    xs = X0 + (np.arange(NX) + 0.5) * G
    ys = Y0 + (np.arange(NY) + 0.5) * G
    return xs, ys


XS, YS = cell_centres()


def raster(poly):
    """Even-odd scanline fill of a SHAPE_POLY_SET (outlines and holes) onto the grid."""
    edges = []
    for i in range(poly.OutlineCount()):
        chains = [poly.Outline(i)] + [poly.Hole(i, j) for j in range(poly.HoleCount(i))]
        for ch in chains:
            n = ch.PointCount()
            pts = [(ch.CPoint(k).x * nm, ch.CPoint(k).y * nm) for k in range(n)]
            for k in range(n):
                edges.append((*pts[k], *pts[(k + 1) % n]))
    if not edges:
        return np.zeros((NY, NX), bool)
    e = np.array(edges)
    xa, ya, xb, yb = e.T
    m = np.zeros((NY, NX), bool)
    for r, y in enumerate(YS):
        sel = (ya <= y) != (yb <= y)
        if not sel.any():
            continue
        xi = xa[sel] + (y - ya[sel]) * (xb[sel] - xa[sel]) / (yb[sel] - ya[sel])
        xi.sort()
        for a, b in zip(xi[0::2], xi[1::2]):
            c0 = int(math.ceil((a - X0) / G - 0.5))
            c1 = int(math.floor((b - X0) / G - 0.5))
            c0, c1 = max(c0, 0), min(c1, NX - 1)      # clip to the grid (a span wholly outside it is empty)
            if c1 >= c0:
                m[r, c0:c1 + 1] = True
    return m


def read_board():
    b = pcbnew.LoadBoard(BOARD)
    outline = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(outline, False)
    bb = outline.BBox()
    global OX, OY
    OX, OY = bb.GetX() * nm, bb.GetY() * nm     # the board's top-left corner is 0 / 0 here
    print("board", bb.GetWidth() * nm, "x", bb.GetHeight() * nm, "origin", OX, OY, flush=True)
    outline.Move(pcbnew.VECTOR2I(-bb.GetX(), -bb.GetY()))
    board = raster(outline)
    cu = {}
    for name, layer in (("top", pcbnew.F_Cu), ("bot", pcbnew.B_Cu)):
        s = pcbnew.SHAPE_POLY_SET()      # tracks and pads
        for t in b.GetTracks():
            if t.IsOnLayer(layer):
                t.TransformShapeToPolygon(s, layer, 0, 5000, pcbnew.ERROR_INSIDE)
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.IsOnLayer(layer):
                    p.TransformShapeToPolygon(s, layer, 0, 5000, pcbnew.ERROR_INSIDE)
        s.Simplify()
        s.Move(pcbnew.VECTOR2I(-bb.GetX(), -bb.GetY()))
        TRACKS[name] = raster(s) & board
        z_set = pcbnew.SHAPE_POLY_SET()  # the pours
        for z in b.Zones():
            if z.IsOnLayer(layer) and not z.GetIsRuleArea():
                z_set.Append(z.GetFilledPolysList(layer))
        z_set.Simplify()
        z_set.Move(pcbnew.VECTOR2I(-bb.GetX(), -bb.GetY()))
        cu[name] = (raster(z_set) | TRACKS[name]) & board
    pads = {}
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        if fp.GetLayer() == pcbnew.F_Cu:
            yard = fp.GetCourtyard(pcbnew.F_CrtYd)
            if yard.OutlineCount():
                r = yard.BBox()
                COURTYARDS[ref] = [round(r.GetX() * nm - OX, 2), round(r.GetY() * nm - OY, 2),
                                   round(r.GetRight() * nm - OX, 2), round(r.GetBottom() * nm - OY, 2)]
        pads[ref] = [(p.GetNumber(), p.GetPosition().x * nm - OX, p.GetPosition().y * nm - OY) for p in fp.Pads()]
    return board, cu["top"], cu["bot"], pads


def idx(x, y):
    return int((y - Y0) / G), int((x - X0) / G)


def solve(board, top, bot, power, h_top, h_bot):
    """Steady state: div(k t grad T) = h (T - T_air) - q, on the cells inside the board."""
    g = K_FR4_IN_PLANE * T_FR4 + K_CU * T_CU * (top.astype(float) + bot.astype(float))   # W/K per square
    g = np.where(board, g, 0.0)
    A = (G * 1e-3) ** 2
    hA = np.where(board, (h_top + h_bot) * A, 0.0)

    def face(a, b):
        s = a + b
        return np.where(s > 0, 2 * a * b / np.where(s > 0, s, 1), 0.0)

    gx = face(g[:, :-1], g[:, 1:])          # between (r, c) and (r, c+1)
    gy = face(g[:-1, :], g[1:, :])          # between (r, c) and (r+1, c)
    diag = hA.copy()
    diag[:, :-1] += gx
    diag[:, 1:] += gx
    diag[:-1, :] += gy
    diag[1:, :] += gy
    inside = board

    def Amul(T):
        y = diag * T
        y[:, :-1] -= gx * T[:, 1:]
        y[:, 1:] -= gx * T[:, :-1]
        y[:-1, :] -= gy * T[1:, :]
        y[1:, :] -= gy * T[:-1, :]
        return np.where(inside, y, 0.0)

    b = np.where(inside, power, 0.0)
    Minv = np.where(inside, 1.0 / np.where(diag > 0, diag, 1), 0.0)
    T = np.zeros_like(b)
    r = b - Amul(T)
    z = Minv * r
    p = z.copy()
    rz = (r * z).sum()
    bn = math.sqrt((b * b).sum())
    for it in range(20000):
        Ap = Amul(p)
        a = rz / (p * Ap).sum()
        T += a * p
        r -= a * Ap
        if math.sqrt((r * r).sum()) < 1e-9 * bn:
            break
        z = Minv * r
        rz2 = (r * z).sum()
        p = z + (rz2 / rz) * p
        rz = rz2
    return T


def at(T, pts):
    """Mean rise over a part's pads."""
    vals = [T[idx(x, y)] for _, x, y in pts]
    return float(np.mean(vals))


def spread(board, pts, total):
    q = np.zeros((NY, NX))
    for _, x, y in pts:
        r, c = idx(x, y)
        q[r - 2:r + 3, c - 2:c + 3] += 1.0
    q = np.where(board, q, 0.0)
    return q * total / q.sum()


def area(board, x0, y0, x1, y1, total):
    q = np.zeros((NY, NX))
    q[int((y0 - Y0) / G):int((y1 - Y0) / G), int((x0 - X0) / G):int((x1 - X0) / G)] = 1.0
    q = np.where(board, q, 0.0)
    return q * total / q.sum()


def shift_left(m, x_from, x_to, fill=False):
    """Remove the columns x_to..x_from and close the gap (the board shortened by x_from - x_to)."""
    c_from, c_to = int((x_from - X0) / G), int((x_to - X0) / G)
    n = c_from - c_to
    out = np.full_like(m, fill)
    out[:, :c_to] = m[:, :c_to]
    out[:, c_to:NX - n] = m[:, c_from:]
    return out


def main():
    board, top, bot, pads = read_board()
    print("FR4 in the plane", K_FR4_IN_PLANE, "W/mK; the layers couple at", round(K_FR4_THROUGH / T_FR4),
          "W/m2K", flush=True)
    ld2412 = [p for p in pads["J6"] if int(p[0]) <= 7]
    sht, scd, module = pads["U5"], pads["U6"], pads["U4"]
    cases = {"open": (10.0, 10.0), "under panel": (3.0, 8.0)}
    res = {}
    fields = {}

    def run(name, brd, t, bo, q, s_pts, c_pts, r_pts):
        key = name.split()[0].rstrip(":")
        if ONLY and key not in ONLY:
            return
        res[name] = {}
        fields[key + "_board"] = brd
        fields[key + "_cu"] = (t | bo)
        for cname, (ht, hb) in cases.items():
            T = solve(brd, t, bo, q, ht, hb)
            fields[key + ("_open" if cname == "open" else "_panel")] = np.where(brd, T, np.nan).astype(np.float32)
            res[name][cname] = dict(sht45=round(at(T, s_pts), 2), scd41=round(at(T, c_pts), 2),
                                    radar=round(at(T, r_pts), 1))
        print(name, res[name], flush=True)

    # A: today, the LD2412 beside the slot.
    run("A today, x 76-100", board, top, bot, spread(board, ld2412, P_RADAR), sht, scd, ld2412)
    # Reference: the same 0.45 W at the ESP32 module (the review's +0.15 K).
    run("ref: at the ESP32 module", board, top, bot, spread(board, module, P_RADAR), sht, scd, module)

    # B: the strip x 76-100 removed (board 103 mm again, as before 2026-12-09), the radar on a tab above
    # the top edge at x 41-72, 2 mm right of SW1, ground pour on both layers of the tab (1 mm from its
    # edges, joined to the main pour). The LD2412 (11 x 28 mm) lies along the edge, its pins in two
    # columns 26.2 mm apart. B1: a 14 mm tab for the LD2412 alone. B2: a 22 mm tab that also takes the
    # LD2410S (20 x 20 mm), both centred, as on today's strip.
    def short(m):
        return shift_left(m, 100.0, 76.0)
    sb, tb, bb = short(board), short(top), short(bot)
    mv = lambda pts: [(n, x - 24.0, y) for n, x, y in pts]
    edge = 1.0
    for label, height in (("B1 tab 31 x 14 mm at x 41-72 above the top edge, LD2412 only", 14.0),
                          ("B2 tab 31 x 22 mm at x 41-72 above the top edge, both modules", 22.0)):
        tab = np.zeros_like(board)
        tab[int((-height - Y0) / G):int((0.0 - Y0) / G), int((41.0 - X0) / G):int((72.0 - X0) / G)] = True
        tab_cu = np.zeros_like(board)
        tab_cu[int((-height + edge - Y0) / G):int((0.5 - Y0) / G),
               int((41.0 + edge - X0) / G):int((72.0 - edge - X0) / G)] = True
        cy = -height / 2
        pins = [(str(i), 56.5 + dx, cy + dy) for i, (dx, dy) in
                enumerate([(-13.1, -3.9), (-13.1, -1.3), (-13.1, 1.3), (-13.1, 3.9),
                           (13.1, -2.6), (13.1, 0.0), (13.1, 2.6)])]
        q = spread(sb | tab, pins, P_RADAR)
        run(label, sb | tab, tb | tab_cu, bb | tab_cu, q, mv(sht), mv(scd), pins)

    # C: today's place, the strip cut off the main board by a second slot at x 74.5-76 (bridges as the
    # island's): the strip loses the main pour.
    sl = board.copy()
    for y0, y1 in ((3.0, 14.5), (19.5, 31.0)):
        sl[int((y0 - Y0) / G):int((y1 - Y0) / G), int((74.5 - X0) / G):int((76.0 - X0) / G)] = False
    run("C today + slot left of the strip", sl, top & sl, bot & sl, spread(sl, ld2412, P_RADAR), sht, scd, ld2412)

    # P: today's place, the pour on both layers cut back from the slot, so the main pour no longer
    # carries heat up to the slot's edge and round its ends. Tracks and pads in the band stay.
    def cut(x0, x1):
        band = np.zeros_like(board)
        band[:, int((x0 - X0) / G):int((x1 - X0) / G)] = True
        return np.where(band, TRACKS["top"], top), np.where(band, TRACKS["bot"], bot)
    # R: the LD2412 turned 180 degrees about its centre (88 / 17): GND pin 3 moves 2.5 mm away from the slot.
    rot = [(n, 176.0 - x, 34.0 - y) for n, x, y in ld2412]
    run("R today, LD2412 turned 180 degrees", board, top, bot, spread(board, rot, P_RADAR), sht, scd, rot)
    # W: the widest band the LD2412's pins allow (x 93.5 to 100), once the LD2410S's column (x 96.46),
    # C35, TP25 and TP16 have moved left (the LD2410S turned 180 degrees puts its column at x 79.54).
    t, bo = cut(93.5, 100.0)
    run("W today, no pour 6.5 mm beside the slot", board, t, bo, spread(board, ld2412, P_RADAR), sht, scd, ld2412)
    run("WR as W, LD2412 turned 180 degrees", board, t, bo, spread(board, rot, P_RADAR), sht, scd, rot)
    # X: the band up to 1 mm right of the LD2412's right pin column (pin 4, unconnected, at x 91.81):
    # x 93.0 to 100 and x 91.5 to 100 (the pour then ends 0.85 mm from GND pin 3's land).
    # 90.75: along the edge of the pour's 0.2 mm gap round pin 4 (land x 90.96 to 92.66), so no sliver
    # of pour stays between that gap and the cut.
    for x0 in (93.0, 91.5, 90.75):
        t2, bo2 = cut(x0, 100.0)
        run(f"X{x0:g} today, no pour x {x0:g}-100", board, t2, bo2, spread(board, ld2412, P_RADAR), sht, scd, ld2412)
    run("Wref: the ESP32 module's 0.45 W, no pour 6.5 mm beside the slot", board, t, bo,
        spread(board, module, P_RADAR), sht, scd, module)

    # M: the module as a body of its own. Its 0.45 W leave (a) through its pins into the board,
    # (b) across the air gap under it into the board, (c) from its front face to the room. The
    # cases above put all of it into the board at the pins; once the pour under the module goes,
    # the module's own temperature decides. Assumptions, ranges given:
    #   pins: 7 square 0.70 mm pins, about 2.5 mm between the two boards (Hi-Link's STEP model of the
    #         LD2412): about 46 K/W each in brass (k 110 W/mK), 73 K/W in phosphor bronze (70 W/mK);
    #         three carry the module's copper planes (two GND, 5 V), so the pins together 15 to
    #         25 K/W; 20 K/W used. The sensors' rises in the documents are the cases above, with all
    #         the module's power entering the board, spread evenly over its seven pins. That is no
    #         strict upper bound: with the module as a body (MA) the heat enters at the three pins on
    #         its copper planes and under its outline, and on the board as routed the SHT45 comes out
    #         at 2.75 K under the panel against 2.68 K (0.75 against 0.78 K open; the SCD41 lower in
    #         both). The pins' resistance sets the module's own temperature and moves the sensors by
    #         0.01 K (15 to 25 K/W).
    #   gap: 11 x 28 mm, about 3 mm of air (0.026 W/mK) plus radiation (6 W/m2K): about 15 W/m2K.
    #   front: 11 x 28 mm at the film coefficient of the board's top face (10 open, 3 under panel).
    A_mod = 11e-3 * 28e-3
    G_PINS = 1 / 20.0
    G_GAP = 15.0 * A_mod
    module_rect = (82.5, 3.0, 93.5, 31.0)

    def lumped(name, brd, t, bo, pins):
        if ONLY and name.split()[0] not in ONLY:
            return
        out = {}
        hot = [p for p in pins if p[0] in ("3", "6", "7")]          # GND, GND, 5V
        for cname, (ht, hb) in cases.items():
            qp = spread(brd, hot, 1.0)
            qg = area(brd, *module_rect, 1.0)
            Tp, Tg = solve(brd, t, bo, qp, ht, hb), solve(brd, t, bo, qg, ht, hb)
            a11, a12 = at(Tp, hot), at(Tg, hot)
            a21 = float(Tp[qg > 0].mean())
            a22 = float(Tg[qg > 0].mean())
            g_air = ht * A_mod
            # unknowns Tm, Qp, Qg:  Qp = G_PINS (Tm - a11 Qp - a12 Qg); Qg = G_GAP (Tm - a21 Qp - a22 Qg);
            #                       P = g_air Tm + Qp + Qg
            M = np.array([[G_PINS, -(1 + G_PINS * a11), -G_PINS * a12],
                          [G_GAP, -G_GAP * a21, -(1 + G_GAP * a22)],
                          [g_air, 1.0, 1.0]])
            Tm, Qp, Qg = np.linalg.solve(M, np.array([0.0, 0.0, P_RADAR]))
            T = Qp * Tp + Qg * Tg
            fields[name.split()[0] + ("_open" if cname == "open" else "_panel")] = np.where(brd, T, np.nan).astype(np.float32)
            out[cname] = dict(sht45=round(at(T, sht), 2), scd41=round(at(T, scd), 2), module=round(float(Tm), 1),
                              pins_W=round(float(Qp), 3), gap_W=round(float(Qg), 3), air_W=round(float(g_air * Tm), 3))
        fields[name.split()[0] + "_board"] = brd
        fields[name.split()[0] + "_cu"] = t | bo
        res[name] = out
        print(name, out, flush=True)

    lumped("MA today, module as a body", board, top, bot, ld2412)
    t, bo = cut(93.5, 100.0)
    lumped("MW no pour 6.5 mm beside the slot, module as a body", board, t, bo, ld2412)
    t, bo = cut(81.0, 100.0)
    lumped("MN no pour under the radar (x 81-100), module as a body", board, t, bo, ld2412)

    # Deeper cuts, with the module as a body (its own temperature decides once its pins lose copper).
    #   MX<x>: the band from x to the slot. 91.5: the pour ends 0.85 mm from GND pin 3's land;
    #          90.5: 0.38 mm from it (pin 3 keeps its spokes on the left only), 5 V pin 7 in the band.
    #   MU:    the band from 91.5, and a pocket between the two pin rows, x 84 to 91.5, y 6.5 to 27.5
    #          (2 mm from the rows' lands), so the pour reaches the GND pins only from the left and the edges.
    #   MV:    the pocket alone, from x 84 to the slot between y 6.5 and 27.5, the band only there.
    for x0 in (91.5, 90.5):
        t, bo = cut(x0, 100.0)
        lumped(f"MX{x0:g} no pour x {x0:g}-100, module as a body", board, t, bo, ld2412)

    def cut_rects(rects):
        m = np.zeros_like(board)
        for x0, y0, x1, y1 in rects:
            m[int((y0 - Y0) / G):int((y1 - Y0) / G), int((x0 - X0) / G):int((x1 - X0) / G)] = True
        return np.where(m, TRACKS["top"], top), np.where(m, TRACKS["bot"], bot)
    t, bo = cut_rects([(91.5, -1.0, 100.0, 35.0), (84.0, 6.5, 91.5, 27.5)])
    lumped("MU band from 91.5 and a pocket between the pin rows, module as a body", board, t, bo, ld2412)
    t, bo = cut_rects([(84.0, 6.5, 100.0, 27.5)])
    lumped("MV pocket between the pin rows to the slot only, module as a body", board, t, bo, ld2412)

    for w in (2.5, 5.0):
        t, bo = cut(100.0 - w, 100.0)
        run(f"P{w:g} today, no pour {w:g} mm beside the slot", board, t, bo, spread(board, ld2412, P_RADAR),
            sht, scd, ld2412)
        run(f"Pref{w:g}: the ESP32 module's 0.45 W, no pour {w:g} mm beside the slot", board, t, bo,
            spread(board, module, P_RADAR), sht, scd, module)

    fields.update(L_top=top, L_bot=bot, L_tracks_top=TRACKS["top"], L_tracks_bot=TRACKS["bot"])
    with open(OUT, "w") as f:
        json.dump(dict(results=res, grid=[X0, Y0, X1, Y1, G], parts=COURTYARDS), f, indent=1)
    np.savez_compressed(OUT.rsplit(".", 1)[0] + ".npz", **fields)


if __name__ == "__main__":
    main()
