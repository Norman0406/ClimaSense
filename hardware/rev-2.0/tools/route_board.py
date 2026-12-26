"""Route the ClimaSense board. Called by gen_pcb.py after the parts are placed.

Strategy
--------
* Every net except ground is routed as tracks by the grid router in router.py.
* The five nets that go to the sensor island cross the middle bridge on fixed,
  thin, parallel tracks, so as little copper as possible conducts heat across.
  (Revision 1.0's wording. On revision 2.0 the six signal lines to the island are
  drawn by hand in gen_pcb.py, BUNDLE, over the bottom and the middle bridge.)
* Ground on the main part of the board is two copper pours (top and bottom);
  every ground pad there gets a short track to a via.
* Ground on the sensor island is routed as tracks: no pours there, so the
  island's own warm parts do not spread their heat to the SHT45.
* Nothing is routed under the ESP32 module on the top layer, and nothing at
  all near the antenna.
* Pads of fine-pitch parts first get a short escape stub pointing away from
  the part, so later tracks cannot box a pad in between its neighbours.
* A few connections are not left to the router at all: gen_pcb.py draws them
  by hand (the buck converter's input loop, the link between the SCD41's two
  supply pins, the ESP32's supply pin to its capacitors). They are laid down
  first and the router connects to them like to any other copper.
* The supply trunk from the buck converter to the ESP32 is routed before the
  signals, as wide as it fits.

The router lays connections one after another, shortest first across all nets,
and never moves a track once it is down, so the order matters. When a
connection cannot be made, the whole board is routed again with that
connection moved earlier; the best attempt is kept.
"""

from __future__ import annotations

import hashlib
import math
import random
import time

import pcbnew
from pcbnew import FromMM, VECTOR2I

from router import BLOCK, BOT, FREE, TOP, Router

W_SIG, W_PWR, W_WIDE = 0.2, 0.4, 0.6
WIDTH = {"sig": W_SIG, "pwr": W_PWR, "wide": W_WIDE}
VIA_DIAMETER, VIA_DRILL = 0.6, 0.3
EDGE_CLEARANCE = 0.31
HOLE_CLEARANCE = 0.26
MASK_TO_COPPER = 0.09    # JLCPCB: from a solder mask opening to other copper (a via's edge here)
# A via's drill keeps 0.35 mm from every land of a leadless part (2026-12-08, the independent review's
# B2: a router via had come 0.12 mm, drill 0.27, from U12's ground land). JLCPCB's BGA design guide
# (2-layer table, "Drill to BGA pad spacing 0.35: solder mask may expand over via if subceeded") and
# its solder mask guide (tented vias "0.35 mm to pads"). The parts are audit_pcb.py's BALANCE_LEADLESS;
# the module's lands are not among them.
DRILL_TO_LEADLESS = 0.35
LEADLESS = ("D1", "U2", "U5", "U6", "U7", "U8", "U11", "U12", "U13", "U14", "U15")
WIDE_NETS = {"/VBUS", "GND", "+5V", "+3V3", "+3V3_SENS", "+3V3_QWIIC", "/BUCK_SW"}
ISLAND_GND = "GND (island)"
MAX_ATTEMPTS = 16
SEARCH_LIMIT = 300000


def _point_seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d2 = dx * dx + dy * dy
    u = 0.0 if d2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / d2))
    return math.hypot(p[0] - a[0] - u * dx, p[1] - a[1] - u * dy)


def _seg_seg(a, b, c, d):
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0:
        return 0.0
    return min(_point_seg(a, c, d), _point_seg(b, c, d), _point_seg(c, a, b), _point_seg(d, a, b))


def _seg_rect(a, b, rect):
    x0, y0, x1, y1 = rect
    if x0 <= a[0] <= x1 and y0 <= a[1] <= y1:
        return 0.0
    corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    return min(_seg_seg(a, b, corners[k], corners[(k + 1) % 4]) for k in range(4))


# Everything in `geo` that is not hand-drawn copper of one net. If any of it changes (outline, slots,
# keep-outs, holes, reserved areas, ...), the copper of the previous board is not reused.
_PER_NET_KEYS = ("prerouted", "fixed_tracks", "fixed_feeds", "free_feeds")
# Not part of the fingerprint: run options, everything about the stitching vias (they are made
# anew on every run, after routing, so a change to their rule needs no re-route), and the
# reserved areas (checked against the kept copper instead).
_RUN_KEYS = ("keep", "seed", "attempts", "debug", "via_cost", "hand_out", "timing", "stitch_avoid",
             "stitch_pitch", "stitch_subgrid", "stitch_clear", "stitch_apart", "stitch_extra", "stitch_under",
             "stitch_prefer", "stitched", "skip",
             "reserve_top", "reserve_bottom", "via_avoid", "pour_edge")


def _canonical(v):
    """repr() that does not depend on the order of sets (which changes from run to run)."""
    if isinstance(v, dict):
        return "{" + ", ".join(f"{_canonical(k)}: {_canonical(x)}" for k, x in sorted(v.items(), key=lambda kv: repr(kv[0]))) + "}"
    if isinstance(v, (set, frozenset)):
        return "{" + ", ".join(sorted(_canonical(x) for x in v)) + "}"
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_canonical(x) for x in v) + "]"
    return repr(v)


def reserved_areas(geo):
    """The reserved areas of a run, for the record --keep reads back."""
    return [(name, list(rect), layer) for key, layer in (("reserve_top", TOP), ("reserve_bottom", BOT))
            for name, rect in geo.get(key, ())]


def hand_drawn_hashes(geo):
    """A fingerprint of each net's hand-drawn copper, and of the rest of the geometry ("*")."""
    per_net = {}
    for g in geo.get("prerouted", ()):
        # ground's hand-drawn pieces each get their own fingerprint: ground is kept per pad
        key = "GND|" + ",".join(sorted(g["pads"])) if g["net"] == "GND" else g["net"]
        per_net.setdefault(key, []).append(("pre", g["pads"], g["tracks"], tuple(g.get("vias", ()))))
    for ft in geo.get("fixed_tracks", ()):
        per_net.setdefault(ft[0], []).append(("fixed", ft))
    for key in ("fixed_feeds", "free_feeds"):
        for f in geo.get(key, ()):
            per_net.setdefault(f["net"], []).append((key, f["tracks"], tuple(f.get("vias", ()))))
    out = {net: hashlib.sha1(_canonical(items).encode()).hexdigest() for net, items in per_net.items()}
    rest = {k: v for k, v in geo.items() if k not in _PER_NET_KEYS + _RUN_KEYS}
    out["*"] = hashlib.sha1(_canonical(rest).encode()).hexdigest()
    return out


def _pad_key(p):
    return (p["name"], round(p["x"], 3), round(p["y"], 3), *(round(v, 3) for v in p["rect"]), tuple(p["layers"]))


def read_previous(path, origin):
    """The copper and the pads of an existing board, for gen_pcb.py --keep: positions in mm from
    the board's corner, rounded like the router's, plus KiCad's own integers to write back."""
    board = pcbnew.LoadBoard(str(path))
    ox, oy = origin
    mm = pcbnew.ToMM
    tracks, vias, pads = [], [], {}
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            vias.append((round(mm(p.x) - ox, 4), round(mm(p.y) - oy, 4), t.GetNetname(), (p.x, p.y)))
        elif t.GetClass() == "PCB_TRACK":
            a, b = t.GetStart(), t.GetEnd()
            layer = TOP if t.GetLayer() == pcbnew.F_Cu else BOT
            tracks.append((round(mm(a.x) - ox, 4), round(mm(a.y) - oy, 4), round(mm(b.x) - ox, 4), round(mm(b.y) - oy, 4),
                           layer, round(mm(t.GetWidth()), 4), t.GetNetname(), (a.x, a.y, b.x, b.y, t.GetWidth())))
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for pad in fp.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            on = tuple(layer for layer, kicad in ((TOP, pcbnew.F_Cu), (BOT, pcbnew.B_Cu)) if pad.IsOnLayer(kicad))
            if not on:
                continue
            bb = pad.GetBoundingBox()
            pos = pad.GetPosition()
            k = sum(1 for key in pads if key[0] == ref and key[1] == pad.GetNumber())
            pads[(ref, pad.GetNumber(), k)] = _pad_key(dict(
                name=pad.GetNetname(), x=mm(pos.x) - ox, y=mm(pos.y) - oy, layers=on,
                rect=(mm(bb.GetLeft()) - ox, mm(bb.GetTop()) - oy, mm(bb.GetRight()) - ox, mm(bb.GetBottom()) - oy)))
    return dict(tracks=tracks, vias=vias, pads=pads)


def keep_previous(geo, pads, npth, R, nid, log):
    """Decide which copper of the previous board stays, and mark it in the grid.

    A net other than ground keeps all its tracks and vias when none of its pads moved, changed
    or was added or removed, its hand-drawn copper is unchanged, it is not named in --reroute,
    and its copper keeps the clearance to everything that is new (moved pads and holes, the
    hand-drawn copper of the nets that are routed). Ground is judged per piece of copper: a
    pad's stub and via, or the island's tree with the bridge track, stays when all the pads it
    touches stayed. Returns (kept net names, kept ground pads, island kept, tracks, vias)."""
    keep = geo.get("keep")
    if not keep:
        return set(), set(), False, [], []
    hashes = hand_drawn_hashes(geo)
    old_hand = keep.get("hand")
    if old_hand is None:
        log("  --keep: no record of the previous run's hand-drawn copper; assuming it is unchanged")
    elif old_hand.get("*") != hashes["*"]:
        log("  --keep: the board geometry (outline, slots, keep-outs, reserved areas, ...) changed: routing everything")
        return set(), set(), False, [], []
    reroute = set(keep.get("reroute", ()))
    new_pads = {(p["ref"], p["num"], p["k"]): _pad_key(p) for p in pads}
    old_pads = keep["pads"]
    changed = {k for k in set(new_pads) | set(old_pads) if new_pads.get(k) != old_pads.get(k)}
    changed_refs = {k[0] for k in changed}
    dirty = set(reroute)
    for k in changed:
        for d in (new_pads.get(k), old_pads.get(k)):
            if d and d[0]:
                dirty.add(d[0])
    if old_hand is not None:
        dirty |= {net for net in set(hashes) | set(old_hand) if net != "*" and hashes.get(net) != old_hand.get(net)}
    # pads of hand-drawn ground pieces that changed: their ground copper is made anew
    gnd_redo = {tuple(name.split(".", 1)) for key in dirty if key.startswith("GND|") for name in key[4:].split(",") if name}
    changed_gnd = {k for k in old_pads if (k[0], k[1]) in gnd_redo}

    island_x = geo["bridge_x"][1]
    # A changed ground pad also puts GND in dirty. Its connected copper is
    # invalidated below, without disturbing a separate sensor-island tree.
    if "GND" in reroute or (old_hand is not None and old_hand.get("GND") != hashes.get("GND")):
        # the ground track on the bridge changed (or ground is named in --reroute): the island's
        # ground, which hangs on that track, is made anew
        changed_gnd |= {k for k, d in old_pads.items() if d[0] == "GND" and d[1] > island_x}
    # the twelve thermal vias of the ESP32's ground pad are always made anew
    epads = [p for p in pads if p["ref"] == geo["module_ref"] and p["num"] == geo["module_epad"]]
    ex, ey = sum(p["x"] for p in epads) / len(epads), sum(p["y"] for p in epads) / len(epads)
    epad_vias = [(ex + a, ey + b) for a in (-1.25, 0.0, 1.25) for b in (-0.625, 0.625)] + \
                [(ex + b, ey + a) for a in (-1.25, 0.0, 1.25) for b in (-0.625, 0.625)]
    old_tracks = keep["tracks"]
    old_vias = [v for v in keep["vias"]
                if not (v[2] == "GND" and any(math.hypot(v[0] - x, v[1] - y) < 0.01 for x, y in epad_vias))]

    # units of copper that stay or go together: ("net", name) or ("gnd", piece number)
    unit_tracks, unit_vias = {}, {}
    for i, t in enumerate(old_tracks):
        if t[6] != "GND":
            unit_tracks.setdefault(("net", t[6]), []).append(i)
    for i, v in enumerate(old_vias):
        if v[2] != "GND":
            unit_vias.setdefault(("net", v[2]), []).append(i)
    # ground: pieces of copper joined through tracks, vias and pads
    g_tr = [i for i, t in enumerate(old_tracks) if t[6] == "GND"]
    g_vi = [i for i, v in enumerate(old_vias) if v[2] == "GND"]
    g_pads = [k for k, d in old_pads.items() if d[0] == "GND"]
    items = [("t", i) for i in g_tr] + [("v", i) for i in g_vi] + [("p", k) for k in g_pads]
    parent = list(range(len(items)))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def join(a, b):
        parent[root(a)] = root(b)

    tix = {i: n for n, (kind, i) in enumerate(items) if kind == "t"}
    vix = {i: n for n, (kind, i) in enumerate(items) if kind == "v"}
    pix = {k: n for n, (kind, k) in enumerate(items) if kind == "p"}
    box = {i: (min(old_tracks[i][0], old_tracks[i][2]) - 0.01, min(old_tracks[i][1], old_tracks[i][3]) - 0.01,
               max(old_tracks[i][0], old_tracks[i][2]) + 0.01, max(old_tracks[i][1], old_tracks[i][3]) + 0.01) for i in g_tr}
    for i in g_tr:
        a = old_tracks[i]
        for j in g_tr:
            if j <= i:
                continue
            b = old_tracks[j]
            if box[i][0] > box[j][2] or box[j][0] > box[i][2] or box[i][1] > box[j][3] or box[j][1] > box[i][3]:
                continue
            if a[4] == b[4] and (_point_seg(a[0:2], b[0:2], b[2:4]) < 1e-3 or _point_seg(a[2:4], b[0:2], b[2:4]) < 1e-3
                                 or _point_seg(b[0:2], a[0:2], a[2:4]) < 1e-3 or _point_seg(b[2:4], a[0:2], a[2:4]) < 1e-3):
                join(tix[i], tix[j])
        for j in g_vi:
            if _point_seg(old_vias[j][0:2], a[0:2], a[2:4]) < 1e-3:
                join(tix[i], vix[j])
        for k in g_pads:
            d = old_pads[k]
            if (a[4] in d[7] and not (box[i][0] > d[5] or d[3] > box[i][2] or box[i][1] > d[6] or d[4] > box[i][3])
                    and _seg_rect(a[0:2], a[2:4], d[3:7]) < 1e-3):
                join(tix[i], pix[k])
    for j in g_vi:
        x, y = old_vias[j][0:2]
        for k in g_pads:
            x0, y0, x1, y1 = old_pads[k][3:7]
            if x0 <= x <= x1 and y0 <= y <= y1:
                join(vix[j], pix[k])
    comp_pads = {}
    for n, (kind, i) in enumerate(items):
        r = root(n)
        if kind == "t":
            unit_tracks.setdefault(("gnd", r), []).append(i)
        elif kind == "v":
            unit_vias.setdefault(("gnd", r), []).append(i)
        else:
            comp_pads.setdefault(r, set()).add(i)

    kept = set()
    for u in set(unit_tracks) | set(unit_vias):
        if u[0] == "net":
            if u[1] not in dirty:
                kept.add(u)
        elif "GND" not in reroute and comp_pads.get(u[1]) and not (comp_pads[u[1]] & (changed | changed_gnd)):
            kept.add(u)                      # (a piece touching no pad, a stitching via, is made anew)
    island_pads = {(p["ref"], p["num"], p["k"]) for p in pads if p["name"] == "GND" and p["x"] > island_x}

    def hand_copper(kept_island, kept_gnd):
        """Hand-drawn copper of what is routed anew: (net, kind, geometry, width or radius, layer)."""
        out = []
        for g in geo.get("prerouted", ()):
            name = g["net"]
            if name == "GND":
                if all(any(key[0] == ref and key[1] == num and key in kept_gnd for key in new_pads)
                       for ref, num in (x.split(".", 1) for x in g["pads"])):
                    continue
            elif ("net", name) in kept:
                continue
            for width, pts, *side in g["tracks"]:
                layer = BOT if side == ["bottom"] else TOP
                out += [(name, "t", (a, b), width, layer) for a, b in zip(pts, pts[1:])]
            out += [(name, "v", (x, y), VIA_DIAMETER / 2, None) for x, y in g.get("vias", ())]
        for name, x_a, x_b, y in geo.get("fixed_tracks", ()):
            if kept_island if name == "GND" else ("net", name) in kept:
                continue
            out.append((name, "t", ((x_a, y), (x_b, y)), W_SIG, TOP))
        for key in ("fixed_feeds", "free_feeds"):
            for f in geo.get(key, ()):
                if kept_island if f["net"] == "GND" else ("net", f["net"]) in kept:
                    continue
                for width, pts, *side in f["tracks"]:
                    layer = BOT if side == ["bottom"] else TOP
                    out += [(f["net"], "t", (a, b), width, layer) for a, b in zip(pts, pts[1:])]
                out += [(f["net"], "v", (x, y), VIA_DIAMETER / 2, None) for x, y in f.get("vias", ())]
        return out

    moved_pads = [p for p in pads if (p["ref"], p["num"], p["k"]) in changed]
    moved_holes = [h for h in npth if h[0] in changed_refs]
    clear = 0.15 - 1e-3
    r_via = VIA_DIAMETER / 2
    while True:
        kept_gnd = set().union(*(comp_pads.get(u[1], set()) for u in kept if u[0] == "gnd"))
        kept_island = bool(island_pads) and island_pads <= kept_gnd
        if not kept_island:
            drop = {u for u in kept if u[0] == "gnd" and comp_pads.get(u[1], set()) & island_pads}
            if drop:
                kept -= drop
                continue
        new_copper = hand_copper(kept_island, kept_gnd)

        def track_clashes(name, a, b, layer, w):
            for p in moved_pads:
                if p["name"] != name and layer in p["layers"] and _seg_rect(a, b, p["rect"]) < clear + w / 2:
                    return f"pad {p['ref']}.{p['num']}"
            for ref, x, y, r in moved_holes:
                if _point_seg((x, y), a, b) < r + 0.25 + w / 2 - 1e-3:
                    return f"hole of {ref}"
            for c in new_copper:
                if c[0] != name and ((c[1] == "t" and c[4] == layer and _seg_seg(a, b, *c[2]) < clear + (w + c[3]) / 2)
                                     or (c[1] == "v" and _point_seg(c[2], a, b) < clear + w / 2 + c[3])):
                    return f"hand-drawn {c[0]} at {c[2]}"
            return None

        def via_clashes(name, v):
            for p in moved_pads:
                if p["name"] != name and _seg_rect(v, v, p["rect"]) < clear + r_via:
                    return f"pad {p['ref']}.{p['num']}"
            for ref, x, y, r in moved_holes:
                if math.hypot(v[0] - x, v[1] - y) < r + 0.5 + VIA_DRILL / 2:
                    return f"hole of {ref}"
            for c in new_copper:
                if c[0] != name and ((c[1] == "t" and _point_seg(v, *c[2]) < clear + r_via + c[3] / 2)
                                     or (c[1] == "v" and math.hypot(v[0] - c[2][0], v[1] - c[2][1]) < 0.8)):
                    return f"hand-drawn {c[0]} at {c[2]}"
            return None

        bad = {}
        # reserved areas that are new since the last run (the old ones were respected by its routing)
        before = {(name, tuple(rect), layer) for name, rect, layer in keep.get("reserved") or ()}
        reserved = [(name, rect, layer) for key, layer in (("reserve_top", TOP), ("reserve_bottom", BOT))
                    for name, rect in geo.get(key, ()) if (name, tuple(rect), layer) not in before]
        if keep.get("reserved") is None:
            reserved = []
        for u in kept:
            name = u[1] if u[0] == "net" else "GND"
            why = next((f"area reserved for {owner} at {rect}" for owner, rect, layer in reserved
                        for t in (old_tracks[i] for i in unit_tracks.get(u, ()))
                        if owner != name and t[4] == layer and _seg_rect(t[0:2], t[2:4], rect) < 0.1 + t[5] / 2), None)
            why = why or next((w for w in (track_clashes(name, old_tracks[i][0:2], old_tracks[i][2:4], old_tracks[i][4],
                                                         old_tracks[i][5]) for i in unit_tracks.get(u, ())) if w), None)
            why = why or next((w for w in (via_clashes(name, old_vias[i][0:2]) for i in unit_vias.get(u, ())) if w), None)
            why = why or next((f"a silkscreen label at {tuple(round(v, 2) for v in rect)}" for i in unit_vias.get(u, ())
                               for rect in geo.get("via_avoid", ())
                               if _seg_rect(old_vias[i][0:2], old_vias[i][0:2], rect) < r_via + 0.1), None)
            if why:
                bad[u] = why
        if not bad:
            break
        for u in sorted(bad, key=str):
            log(f"  --keep: the old copper of {u[1] if u[0] == 'net' else 'a ground stub'} clashes with {bad[u]}: routed anew")
        kept -= set(bad)

    kept_nets = {u[1] for u in kept if u[0] == "net"}
    kept_tracks, kept_vias = [], []
    for u in sorted(kept, key=str):
        for i in unit_tracks.get(u, ()):
            t = old_tracks[i]
            net = nid(t[6])
            kept_tracks.append((*t[0:6], net, t[7]))
            R.occupy_track(net, t[0:2], t[2:4], t[4], t[5])
        for i in unit_vias.get(u, ()):
            v = old_vias[i]
            net = nid(v[2])
            kept_vias.append((v[0], v[1], net, v[3]))
            R.occupy_via(net, v[0], v[1])
    routed = sorted({p["name"] for p in pads if p["name"] and not p["name"].startswith("unconnected-")
                     and p["name"] != "GND"} - kept_nets)
    n_gnd = sum(1 for p in pads if p["name"] == "GND")
    log(f"  --keep: {len(kept_nets)} nets kept, {len(routed)} routed: {', '.join(routed) or '-'}")
    log(f"  --keep: ground: {len(kept_gnd & set(new_pads))} of {n_gnd} pads keep their copper, island "
        f"{'kept' if kept_island else 'routed'}; {len(kept_tracks)} track segments and {len(kept_vias)} vias kept")
    return kept_nets, kept_gnd, kept_island, kept_tracks, kept_vias


def run(board, origin, geo, log=print):
    t0 = time.time()
    ox, oy = origin
    W, H = geo["W"], geo["H"]

    def mm(v):
        return pcbnew.ToMM(v)

    R = Router(W, H, via_cost=geo.get("via_cost", 30.0), bottom_cost=geo.get("bottom_cost", 1.5))
    n = R.n

    # --- where copper may not go ------------------------------------------
    big = 9.0
    for rect in ((-big, -big, W + big, 0), (-big, H, W + big, H + big),
                 (-big, -big, 0, H + big), (W, -big, W + big, H + big), *geo["cutouts"]):
        R.block_rect(*rect, grow=EDGE_CLEARANCE)
    R.block_rect(0, 0, geo["antenna_x"], H)                          # antenna: no copper at all
    mx0, my0, mx1, my1 = geo["module_inner"]
    R.block_rect(mx0, my0, mx1, my1, layers=(TOP,))                  # no top tracks under the module
    R.block_rect(mx0, my0 - 1.0, mx1, my1 + 1.0, classes=("via",))   # and no vias under it
    for x, y in geo["holes"]:
        R.block_disc(x, y, geo["hole_keepout"])                      # room for the screw head
    bx0, bx1 = geo["bridge_x"]
    R.block_rect(bx0 - 0.8, 0, bx1 + 0.8, H, classes=("pwr", "wide"))       # only thin tracks cross the slot
    R.block_rect(bx0 - 0.4, 0, bx1 + 0.4, H, classes=("via",))
    R.block_rect(*geo["thin_only"], classes=("pwr", "wide"))                # and only thin tracks on the SHT45 tongue
    # The bridges across the slot and the neck of the tongue carry the fixed tracks laid
    # down below and nothing else, on either layer. Routes join those tracks at their ends.
    for rect in geo.get("fixed_only", ()):
        R.block_rect(*rect)

    # areas of the top layer that carry no copper at all (under the buck inductor)
    for rect in geo.get("copper_free_top", ()):
        R.block_rect(*rect[:4], layers=(TOP,))

    # areas the router keeps its own tracks and vias out of, on both layers, with vias a
    # further distance off; hand-drawn copper may enter them (the BMP581's body: its stubs
    # cross the rim, nothing else goes under it). Unlike copper_free_top, no rule area in
    # the board: the hand-drawn stubs are legal there.
    for rect, via_grow in geo.get("router_free", ()):
        R.block_rect(*rect)
        R.block_rect(*rect, grow=via_grow, classes=("via",))

    # areas of the top layer the router keeps its own tracks and vias out of, the bottom layer
    # under them stays open to it (round the microphone, where hand-drawn copper alone joins its
    # supply and ground pins to their capacitor, and its clock's via inside is reached from below)
    for rect in geo.get("router_free_top", ()):
        R.block_rect(*rect, layers=(TOP,))

    # keep-out areas that footprints bring along (antenna, underside of the SHT45)
    for fp in board.GetFootprints():
        for z in fp.Zones():
            if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
                bb = z.GetBoundingBox()
                on = tuple(layer for layer, kicad in ((TOP, pcbnew.F_Cu), (BOT, pcbnew.B_Cu)) if z.IsOnLayer(kicad))
                R.block_rect(mm(bb.GetLeft()) - ox, mm(bb.GetTop()) - oy, mm(bb.GetRight()) - ox,
                             mm(bb.GetBottom()) - oy, layers=on)

    # --- pads ---------------------------------------------------------------
    net_id, net_name = {}, {}

    def nid(name):
        if name not in net_id:
            net_id[name] = len(net_id) + 1
            net_name[net_id[name]] = name
        return net_id[name]

    pads = []
    npth = []
    centre = {}
    anonymous = 100000
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        centre[ref] = (mm(fp.GetPosition().x) - ox, mm(fp.GetPosition().y) - oy)
        for pad in fp.Pads():
            pos = pad.GetPosition()
            cx, cy = mm(pos.x) - ox, mm(pos.y) - oy
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                if not ref.startswith("H"):
                    d = pad.GetDrillSize()
                    r = max(mm(d.x), mm(d.y)) / 2
                    npth.append((ref, cx, cy, r))
                    R.block_disc(cx, cy, r, grow=HOLE_CLEARANCE)
                    # and no via drill closer than the 0.5 mm hole-to-hole rule (a part's locating pegs)
                    R.block_disc(cx, cy, r + 0.5 + VIA_DRILL / 2 + 0.02 - VIA_DIAMETER / 2, classes=("via",))
                continue
            on = tuple(layer for layer, kicad in ((TOP, pcbnew.F_Cu), (BOT, pcbnew.B_Cu)) if pad.IsOnLayer(kicad))
            if not on:
                continue                                              # paste-only aperture
            bb = pad.GetBoundingBox()
            x0, y0 = mm(bb.GetLeft()) - ox, mm(bb.GetTop()) - oy
            x1, y1 = mm(bb.GetRight()) - ox, mm(bb.GetBottom()) - oy
            name = pad.GetNetname()
            if name:
                net = nid(name)
            else:
                anonymous += 1
                net = anonymous
            R.copper_rect(net, x0, y0, x1, y1, on)
            k = sum(1 for q in pads if q["ref"] == ref and q["num"] == pad.GetNumber())
            mask_layer = pcbnew.F_Mask if TOP in on else pcbnew.B_Mask
            mask = mm(pad.GetSolderMaskExpansion(mask_layer)) if pad.IsOnLayer(mask_layer) else None
            pads.append(dict(ref=ref, num=pad.GetNumber(), k=k, net=net, name=name, x=cx, y=cy,
                             rect=(x0, y0, x1, y1), layers=on, smd=len(on) == 1,
                             narrow=min(x1 - x0, y1 - y0) < 0.5, mask=mask))
    # Small two-terminal parts (0402 and 0603: two SMD lands of at most 1.0 mm) take no track
    # wider than 0.2 mm into a ground land on the main part (its short track to a via; the pour's
    # spokes there are 0.2 mm too, at the end of this file) nor into a resistor's supply land,
    # which carries no current; and no wider track of the same net runs through such a land.
    # Until 2026-12-08 those lands took 0.4 mm tracks and 0.3 mm spokes against a 0.2 mm signal
    # track on the other land, up to 1.3 mm of copper against 0.2: the side that stays liquid
    # longer can pull the part up (second pre-order check, B19; JLCPCB's note on tombstoning asks
    # for thermal relief and the same track width at both ends). Not the lands the supply trunks
    # run through (geo["trunks"]). A wider track of the net also keeps off such a land by the land's
    # mask margin plus JLCPCB's 0.09 mm from an opening to a trace, as the vias do below: allowed to
    # touch the land's edge, the +3V3 trunk ran 0.02 mm under R8's supply land, inside its 1:1 mask
    # opening once the mask is off by that much, and the land took 0.76 mm against 0.20 (2026-12-08).
    by_ref = {}
    for p in pads:
        by_ref.setdefault(p["ref"], []).append(p)
    trunk_pads = {name for pair in geo.get("trunks", ()) for name in pair}
    for ref, ps in by_ref.items():
        if len(ps) != 2 or not all(q["smd"] and max(q["rect"][2] - q["rect"][0], q["rect"][3] - q["rect"][1]) <= 1.0 + 1e-6
                                   for q in ps):
            continue
        for p in ps:
            if f"{ref}.{p['num']}" in trunk_pads:
                continue
            if (p["name"] == "GND" and p["x"] <= bx1) or (ref.startswith("R") and p["name"] in WIDE_NETS - {"GND"}):
                p["thin"] = True
                grow = 0.0 if p["mask"] is None else p["mask"] + MASK_TO_COPPER
                R.block_rect(*p["rect"], layers=p["layers"], grow=grow, classes=("pwr", "wide"))
    for p in pads:
        if p["smd"]:
            # No via in or touching a pad, and none nearer the pad's solder mask opening than JLCPCB
            # allows between an opening and other copper (capabilities, solder mask: "at least 0.09 mm
            # clearance between soldermask openings and neighboring traces"). Until 2026-12-08 the
            # rule counted 0.05 mm from the copper, which left 14 vias 0.06 to 0.09 mm from a passive's
            # opening (second pre-order check). A tented via's mask is whole, so the dam between it and
            # the opening is what keeps solder on the land.
            grow = 0.05 if p["mask"] is None else max(0.05, p["mask"] + MASK_TO_COPPER)
            if p["ref"] in LEADLESS:      # the drill 0.35 mm from the land: its copper (0.6 - 0.3) / 2 less
                grow = max(grow, DRILL_TO_LEADLESS - (VIA_DIAMETER - VIA_DRILL) / 2)
            R.block_rect(*p["rect"], grow=grow, classes=("via",))
    # The USB connector's metal shell lies flat on the board, with only the solder mask
    # between it and the copper: no via and no track under it. That holds for the bottom
    # layer too (decided 2026-11-20): the ground under the connector stays whole.
    # (This keeps the router out. Since 2026-12-07 the six hand-drawn lines to the island,
    # BUNDLE in gen_pcb.py, pass under the connector on the bottom layer; the top layer,
    # where the shell lies, stays free.)
    R.block_rect(*geo["usb_body"], classes=("via", "sig", "pwr", "wide"))
    # no via under a silkscreen label (geo["via_avoid"]: the letters' outlines)
    for rect in geo.get("via_avoid", ()):
        R.block_rect(*rect, grow=0.1, classes=("via",))

    # --- copper of the previous board that stays (gen_pcb.py --keep) ------------------
    kept_nets, kept_gnd_pads, kept_island, kept_tracks, kept_vias = keep_previous(geo, pads, npth, R, nid, log)
    gnd_kept_pad = lambda p: p["name"] == "GND" and (p["ref"], p["num"], p["k"]) in kept_gnd_pads
    skip_pad = lambda p: p["name"] in kept_nets or gnd_kept_pad(p)
    t_setup = time.time()

    used = set()     # every node a committed path passes through

    # --- legs of one terminal that are joined inside the part ------------------
    same = {}
    for p in pads:
        if p["name"] and p["ref"] in geo.get("internally_joined", ()):
            same.setdefault((p["ref"], p["num"]), []).append(p)
    internal = [group for group in same.values() if len(group) > 1]

    # --- strips the wide supply trunk must leave free (pin escape channels) ----
    for rect in geo.get("no_trunk", ()):
        R.block_rect(*rect, layers=(TOP,), classes=("wide",))

    # --- areas whose bottom layer stays ground (under the buck converter) -----
    for name, (x0, y0, x1, y1) in geo.get("reserve_bottom", ()):
        R.reserve_rect(nid(name), x0, y0, x1, y1, layers=(BOT,))
    # and areas whose top layer belongs to one net (pockets between hand-drawn tracks)
    for name, (x0, y0, x1, y1) in geo.get("reserve_top", ()):
        R.reserve_rect(nid(name), x0, y0, x1, y1, layers=(TOP,))

    # --- hand-drawn tracks ----------------------------------------------------
    # Each group joins the listed pads of one net. The tracks follow the grid, so the
    # router can branch off them anywhere; KiCad's rule check verifies their clearances.
    # A track is (width, points) on the top layer, or (width, points, "bottom"); a group
    # may also list vias, which its tracks on the two layers have to end on.
    pad_by_name = {f"{p['ref']}.{p['num']}": p for p in pads if p["name"]}
    prejoins = []
    gnd_pre_nodes = set()  # hand-drawn ground stubs with their own via: their pads need no other
    width_at = {}          # node on a track -> width of that track (the widest, where several meet)
    for group in geo.get("prerouted", ()):
        if group["net"] in kept_nets or (group["pads"] and all(gnd_kept_pad(pad_by_name[name]) for name in group["pads"])):
            continue                                                 # its copper is kept from the last board
        net = nid(group["net"])
        nodes = set()
        for width, pts, *side in group["tracks"]:
            layer = BOT if side == ["bottom"] else TOP
            R.add_track(net, pts, layer, width)
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                steps = max(1, int(round(max(abs(xb - xa), abs(yb - ya)) / R.step)))
                piece = {R.node(xa + (xb - xa) * k / steps, ya + (yb - ya) * k / steps, layer) for k in range(steps + 1)}
                nodes.update(piece)
                for node in piece:
                    width_at[node] = max(width_at.get(node, 0.0), width)
        for x, y in group.get("vias", ()):
            R.add_via(net, x, y)
            nodes.update((R.node(x, y, TOP), R.node(x, y, BOT)))
        members = [pad_by_name[name] for name in group["pads"]]
        for q in members:
            if q["net"] != net:
                raise SystemExit(f"hand-drawn track on {group['net']} lists {q['ref']}.{q['num']}, which is on {q['name']}")
            q["pre"] = True
        prejoins.append(dict(net=net, pads=members, nodes=nodes))
        # a hand-placed way into the pours: a ground group with vias whose copper reaches them (since
        # 2026-12-12 the pours can end short of the slot, geo["pour_x1"])
        pour_reach = geo.get("pour_x1", geo["bridge_x"][0] - 0.1) - 0.3
        pre_points = list(group.get("vias", ())) + [pt for track in group["tracks"] for pt in track[1]]
        if group["net"] == "GND" and group.get("vias") and any(x <= pour_reach for x, _ in pre_points):
            gnd_pre_nodes.update(nodes)
    prejoins += [dict(net=group[0]["net"], pads=group, nodes=set()) for group in internal]

    # --- escape stubs -------------------------------------------------------
    def snap(v, sign=0):
        k = v / R.step
        k = math.ceil(k - 1e-6) if sign > 0 else math.floor(k + 1e-6) if sign < 0 else round(k)
        return round(k * R.step, 4)

    stub_width_at = {}     # node on an escape stub -> width of that stub
    # Along a row of pads every second stub is longer. A track that leaves a neighbouring
    # pad and turns sideways then has to go round the long stub's end, which stays open.
    rows = {}
    for p in pads:
        x0, y0, x1, y1 = p["rect"]
        if p["ref"] not in geo["fanout"] or not p["smd"] or min(x1 - x0, y1 - y0) > 1.0:
            continue
        dx, dy = p["x"] - centre[p["ref"]][0], p["y"] - centre[p["ref"]][1]
        horizontal = abs(dx) >= abs(dy)
        s = (1 if dx > 0 else -1) if horizontal else (1 if dy > 0 else -1)
        rows.setdefault((p["ref"], horizontal, s), {}).setdefault(round(p["y"] if horizontal else p["x"], 2), []).append(p)
    for (ref, horizontal, s), row in rows.items():
        for index, key in enumerate(sorted(row)):
            for p in row[key]:
                if not p["name"] or p["name"].startswith("unconnected-") or p.get("pre") or skip_pad(p):
                    continue
                x0, y0, x1, y1 = p["rect"]
                # a supply pin gets a stub of power width if its pad is wide enough for one
                options = [("sig", W_SIG)]
                if p["name"] in WIDE_NETS and not p["narrow"]:
                    options.insert(0, ("pwr", W_PWR))
                tries = [(extra, cls, width) for extra in ((1.2, 0.4) if index % 2 else (0.4,))
                         for cls, width in options]
                # The stub runs along the grid line nearest the pad centre (at most 0.05 mm
                # off-centre), so the track that continues it later has no kink.
                begin = (snap(p["x"]), snap(p["y"]))
                for extra, cls, width in tries:
                    if horizontal:
                        e = snap((x1 if s > 0 else x0) + s * extra, s)
                        grid_pt = (round(e + s * R.step, 4), begin[1])
                    else:
                        e = snap((y1 if s > 0 else y0) + s * extra, s)
                        grid_pt = (begin[0], round(e + s * R.step, 4))
                    steps = int(math.hypot(grid_pt[0] - begin[0], grid_pt[1] - begin[1]) / 0.05) + 1
                    line = [(begin[0] + (grid_pt[0] - begin[0]) * k / steps, begin[1] + (grid_pt[1] - begin[1]) * k / steps)
                            for k in range(steps + 1)]
                    if all(R.passable(cls, TOP, R.cell(x, y), p["net"]) for x, y in line):
                        first = len(R.tracks)
                        R.add_track(p["net"], [begin, grid_pt], TOP, width)
                        p["stub"] = R.node(*grid_pt, TOP)
                        p["stub_nodes"] = {R.node(x, y, TOP) for x, y in line}
                        p["stub_width"] = width
                        for node in p["stub_nodes"] - {R.node(*begin, TOP)}:
                            stub_width_at[node] = width
                        p["stub_tracks"] = (first, len(R.tracks))
                        break

    # A narrow pad takes no track wider than itself, whichever end of the track it is: not
    # only its stub but the pad itself bounds the width. (On 2026-11-30 a 0.4 mm ground
    # track ended on the BMP581's 0.3 mm pad: only the stub was guarded.)
    pad_width_at = {}      # node on a narrow pad -> the pad's smaller side (a thin land's: 0.2)
    for p in pads:
        if not (p["smd"] and (p["narrow"] or p.get("thin"))):
            continue
        x0, y0, x1, y1 = p["rect"]
        width = W_SIG if p.get("thin") else min(x1 - x0, y1 - y0)
        for layer in p["layers"]:
            for idx in R.cells_in_rect(x0, y0, x1, y1):
                node = layer * n + idx
                pad_width_at[node] = min(pad_width_at.get(node, 9.0), width)

    # --- centre pads --------------------------------------------------------
    # A sensor's large centre ground pad sits inside its ring of pads and is easily
    # walled in. Join it straight away to the ground pads of the same part that face it.
    for ep in pads:
        ex0, ey0, ex1, ey1 = ep["rect"]
        if not ep["smd"] or ep["ref"] not in geo["fanout"] or min(ex1 - ex0, ey1 - ey0) <= 1.0:
            continue
        for q in pads:
            if q is ep or q["ref"] != ep["ref"] or q["net"] != ep["net"] or not q["smd"] or (skip_pad(q) and skip_pad(ep)):
                continue
            if any(any(x is q for x in g["pads"]) and any(x is ep for x in g["pads"]) for g in prejoins):
                continue                                             # joined by a hand-drawn group already
            inside_x = min(max(q["x"], ex0 + 0.2), ex1 - 0.2)
            inside_y = min(max(q["y"], ey0 + 0.2), ey1 - 0.2)
            # A straight tab from inside the small pad to inside the centre pad, centred on
            # the stretch the two pads have in common and as wide as that stretch allows.
            qx0, qy0, qx1, qy1 = q["rect"]
            if not ey0 <= q["y"] <= ey1 and min(qx1, ex1) - max(qx0, ex0) >= 0.2:      # pad above or below
                lo, hi = max(qx0, ex0), min(qx1, ex1)
                jx = round(round((lo + hi) / 2 / 0.05) * 0.05, 4)
                join_width = min(W_PWR, math.floor((hi - lo) / 0.05 + 1e-6) * 0.05)
                pts = [(jx, snap(q["y"])), (jx, snap(inside_y))]
            elif not ex0 <= q["x"] <= ex1 and min(qy1, ey1) - max(qy0, ey0) >= 0.2:    # pad left or right
                lo, hi = max(qy0, ey0), min(qy1, ey1)
                jy = round(round((lo + hi) / 2 / 0.05) * 0.05, 4)
                join_width = min(W_PWR, math.floor((hi - lo) / 0.05 + 1e-6) * 0.05)
                pts = [(snap(q["x"]), jy), (snap(inside_x), jy)]
            else:
                continue
            steps = int(math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]) / 0.05) + 1
            line = [(pts[0][0] + (pts[1][0] - pts[0][0]) * k / steps, pts[0][1] + (pts[1][1] - pts[0][1]) * k / steps)
                    for k in range(steps + 1)]
            if all(R.passable("sig", TOP, R.cell(x, y), q["net"]) for x, y in line):
                R.add_track(q["net"], pts, TOP, join_width)
                prejoins.append(dict(net=q["net"], pads=[q, ep], nodes=set()))     # one piece from now on

    # --- fixed thin tracks: across the bridge and through the neck of the tongue ----
    # Laid down first, parallel and evenly spaced, so the nets that have to pass these
    # two narrow places all fit.
    fixed_tracks = []
    seeds = {}
    is_kept = lambda name: kept_island if name == "GND" else name in kept_nets
    fixed_geo = [ft for ft in geo["fixed_tracks"] if not is_kept(ft[0])]
    for name, x_a, x_b, y in fixed_geo:
        net = nid(name)
        fixed_tracks.append((len(R.tracks), x_a, x_b, y))
        R.add_track(net, [(x_a, y), (x_b, y)], TOP, W_SIG)
        steps = int(round((x_b - x_a) / R.step))
        seeds.setdefault(net, []).append(dict(
            pad=None, pts=[(x_a, y), (x_b, y)],
            nodes={R.node(x_a + k * R.step, y, TOP) for k in range(steps + 1)}))

    # --- fixed feeds: hand-drawn runs that lead to the start of a fixed track ----
    # They become part of that fixed track's copper, so the router may join the net anywhere
    # along them; what stays unused at their far end is pruned like any other spur. A feed
    # runs on the top layer unless a track says "bottom" (width, points[, "bottom"]), and may
    # carry vias (the microphone's clock lines hop under the sensor bus on the bottom layer).
    keep_x = {}            # index of a fixed track -> x on it that must survive the trimming
    for feed in geo.get("fixed_feeds", ()):
        if is_kept(feed["net"]):
            continue
        net = nid(feed["net"])
        index, x_a, x_b, y = next(f for f, (name, *_) in zip(fixed_tracks, fixed_geo) if nid(name) == net)
        seed = next(s for s in seeds[net] if (x_a, y) in s["pts"])
        for width, pts, *side in feed["tracks"]:
            layer = BOT if side == ["bottom"] else TOP
            R.add_track(net, pts, layer, width)
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                steps = max(1, int(round(max(abs(xb - xa), abs(yb - ya)) / R.step)))
                for k in range(steps + 1):
                    node = R.node(xa + (xb - xa) * k / steps, ya + (yb - ya) * k / steps, layer)
                    seed["nodes"].add(node)
                    width_at[node] = max(width_at.get(node, 0.0), width)
            seed["pts"] = seed["pts"] + list(pts)
        for x, y in feed.get("vias", ()):
            R.add_via(net, x, y)
            seed["nodes"].update((R.node(x, y, TOP), R.node(x, y, BOT)))
        keep_x.setdefault(index, []).append(x_a)

    # --- free feeds: hand-drawn runs of a net that touch no pad --------------------------
    # The router joins each end (or any point) of such a run to the net's pads, like a
    # fixed track; what stays unused is pruned. (width, points[, "bottom"]) as in prerouted.
    for feed in geo.get("free_feeds", ()):
        if is_kept(feed["net"]):
            continue
        net = nid(feed["net"])
        nodes, pts_all = set(), []
        for width, pts, *side in feed["tracks"]:
            layer = BOT if side == ["bottom"] else TOP
            R.add_track(net, pts, layer, width)
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                steps = max(1, int(round(max(abs(xb - xa), abs(yb - ya)) / R.step)))
                for k in range(steps + 1):
                    node = R.node(xa + (xb - xa) * k / steps, ya + (yb - ya) * k / steps, layer)
                    nodes.add(node)
                    width_at[node] = max(width_at.get(node, 0.0), width)
            pts_all += list(pts)
        seeds.setdefault(net, []).append(dict(pad=None, pts=pts_all, nodes=nodes))

    # --- ESP32 ground pad: the twelve thermal vias of Espressif's land pattern ---
    # The pad is nine squares on a 1.25 mm pitch. A via sits in the middle of every gap
    # between two neighbouring squares; its copper ring overlaps both and joins them, and
    # takes the pad down to the ground pour on the bottom.
    gnd = nid("GND")
    epads = [p for p in pads if p["ref"] == geo["module_ref"] and p["num"] == geo["module_epad"]]
    ex, ey = sum(p["x"] for p in epads) / len(epads), sum(p["y"] for p in epads) / len(epads)
    for a in (-1.25, 0.0, 1.25):
        for b in (-0.625, 0.625):
            R.add_via(gnd, round(ex + a, 3), round(ey + b, 3))
            R.add_via(gnd, round(ex + b, 3), round(ey + a, 3))

    # --- pads are entered, left and crossed along their centre lines only -------
    # Inside every connected pad all nodes except those on the horizontal and the vertical
    # line through its centre are closed. A track then meets a pad at the middle of an
    # edge and runs straight to the centre, never in through a corner or along an edge.
    # The same holds round the pad, as far as half a track's width: a track of the pad's own net
    # that runs beside the pad, or past one of its corners, covers part of the pad with its
    # copper as well. Without this the search took such ways freely: a supply track lay over
    # the corner of C10's pad and over the edges of two of J5's pins (2026-12-07, Norman's
    # review: "covering part of the left side of the pad"). Other nets are kept further off
    # by the clearance anyway, so only the pad's own net is affected.
    for p in pads:
        if not p["name"] or p["name"].startswith("unconnected-"):
            continue
        cx, cy = snap(p["x"]), snap(p["y"])
        x0, y0, x1, y1 = p["rect"]
        for layer in p["layers"]:
            for cls in ("sig", "pwr", "wide"):
                e = R.half[cls] - 1e-3                               # touching the edge is no overlap
                for idx in R.cells_in_rect(x0 - e, y0 - e, x1 + e, y1 + e):
                    x, y = R.xy(idx)
                    if abs(x - cx) > 1e-6 and abs(y - cy) > 1e-6:
                        R.grid[cls][layer][idx] = BLOCK

    # --- helpers that work on the current attempt -----------------------------
    def pad_cells(p, cls):
        """Where a track of this class may leave or reach the pad: at its centre (the
        nearest grid node), or anywhere along its escape stub. Never at its edge, so no
        track enters a pad off-centre."""
        out = {}
        # a wide track does not leave through a thin stub
        fits = "stub" in p and WIDTH[cls] <= p["stub_width"] + 1e-9
        for layer in p["layers"]:
            node = R.node(snap(p["x"]), snap(p["y"]), layer)
            if not R.passable(cls, layer, node % n, p["net"]):
                # The centre is not allowed (the SHT45's pads reach into the no-track area
                # under the part): take the allowed point of the pad nearest to it.
                free = [idx for idx in R.cells_in_rect(*p["rect"]) if R.passable(cls, layer, idx, p["net"])]
                if not free:
                    continue
                node = layer * n + min(free, key=lambda idx: math.hypot(R.xy(idx)[0] - p["x"], R.xy(idx)[1] - p["y"]))
            out[node] = 3.0 if fits else 0.0
        # the stub can be left (and joined) anywhere along its length; what stays unused
        # of it is cut off at the end
        for node in p["stub_nodes"] if fits else ():
            if R.passable(cls, TOP, node % n, p["net"]):
                out[node] = 0.0
        return out

    def connect(p, targets=None, goal=None, classes=None, sources=None, **kw):
        """Route pad `p` to one of `targets` (or to `goal`). Returns the path or None.

        `sources` are the nodes of the copper the pad is already connected to. The new
        track may start from any of them instead of from the pad: it then branches off
        where that is shortest, and never has to cross the copper it belongs to. A power
        track only branches off copper that is at least as wide as itself.
        """
        net, name = p["net"], p["name"]
        if classes is None:
            classes = ["sig"]
            if name in WIDE_NETS and not p["narrow"] and not p.get("thin"):
                classes.insert(0, "pwr")
        kw.setdefault("limit", SEARCH_LIMIT)
        for cls in classes:
            src = pad_cells(p, cls)
            for node in sources or ():
                if node not in src and R.passable(cls, node // n, node % n, net) and (
                        cls == "sig" or min(width_at.get(node, 9.0), stub_width_at.get(node, 9.0),
                                            pad_width_at.get(node, 9.0)) + 1e-9 >= WIDTH[cls]):
                    src[node] = 0.0
            if goal is None:
                # a wide track does not end on a thin stub or a narrow pad either
                fit = targets if cls == "sig" else {
                    t for t in targets if min(stub_width_at.get(t, 9.0), pad_width_at.get(t, 9.0)) + 1e-9 >= WIDTH[cls]}
                path = R.find(net, src, cls, targets=fit, **kw)
            else:
                path = R.find(net, src, cls, goal=lambda node, c=cls: goal(node, c), **kw)
            if path:
                path = R.straighten(net, path, cls)
                R.commit_path(net, path, WIDTH[cls])
                used.update(path)
                for node in path:
                    width_at[node] = max(width_at.get(node, 0.0), WIDTH[cls])
                return path
        return None

    # --- what has to be connected ---------------------------------------------
    # Every net is broken into single connections (a minimum spanning tree over its
    # pads). All connections of all nets are then routed shortest first, so local links
    # - a chip pin to its capacitor - are made before long buses pass by.
    by_net = {}
    for p in pads:
        if p["name"] and not p["name"].startswith("unconnected-"):
            by_net.setdefault(p["name"], []).append(p)
    island_x = bx1
    gnd_pads = by_net.pop("GND", [])
    # A ground pad on the bottom layer alone (the test pads on the back) lies in the bottom pour
    # and needs no track and no via: KiCad's fill joins it, and its check finds it if not.
    # Ground pads named in geo["pour_ground"] ("SW1.1") get no track and via of their own either: the
    # top pour joins them (the buttons' outer terminals, 2026-12-09: their own via would have to cross
    # the switch's signal line), and KiCad's check finds it if not.
    pour_ground = set(geo.get("pour_ground", ()))
    # geo["pour_x1"]: the pours end short of the slot (revision 2.0: no pour beside the radar, 2026-12-12);
    # a through-hole ground pad between that edge and the slot needs a track to a via like an SMD pad
    pour_end = geo.get("pour_x1", bx0 - 0.1)
    main_gnd = [p for p in gnd_pads if p["x"] <= island_x and (p["smd"] or p["x"] > pour_end) and not any(p is q for q in epads)
                and not gnd_kept_pad(p) and TOP in p["layers"] and f"{p['ref']}.{p['num']}" not in pour_ground]
    groups = {name: plist for name, plist in by_net.items() if name not in kept_nets}
    if not kept_island:
        groups[ISLAND_GND] = [p for p in gnd_pads if p["x"] > island_x]

    def gap(a, b):
        return min(math.hypot(ax - bx, ay - by) for ax, ay in a["pts"] for bx, by in b["pts"])

    edges = []
    items_of = {}
    for label, plist in groups.items():
        net = gnd if label == ISLAND_GND else net_id[label]
        items = [dict(pad=p, pts=[(p["x"], p["y"])]) for p in plist]
        items += seeds.get(net, [])                                  # the fixed tracks
        items_of[label] = (net, items)
        linked, rest = [items[0]], items[1:]
        while rest:                                                  # Prim's algorithm
            d, i, j = min((gap(x, y), i, j) for i, x in enumerate(linked) for j, y in enumerate(rest))
            edges.append(dict(label=label, net=net, a=linked[i], b=rest[j], length=d))
            linked.append(rest.pop(j))
    edges.sort(key=lambda e: e["length"])
    # A non-zero seed jitters the initial order (shortest first, each length scaled by up to 30 %).
    # The retries only reorder failed connections; on a crowded board a different start can be
    # what gets every connection in. Each seed is deterministic, so a good one can be kept.
    if geo.get("seed"):
        rng = random.Random(geo["seed"])
        jitter = {id(e): 1 + 0.3 * rng.random() for e in edges}
        edges.sort(key=lambda e: e["length"] * jitter[id(e)])
    # Pads named in geo["skip"] ("U4.25") are left unconnected: no connection to or from them is
    # routed, the rest of their net is (the microphone's clocks at the module, provisionally,
    # 2026-12-07: their copper on the island stays, the tidy-up below leaves those nets alone, and
    # the open connection runs from the pin to it).
    skip = set(geo.get("skip", ()))

    def skipped(item):
        p = item.get("pad")
        return p is not None and f"{p['ref']}.{p['num']}" in skip

    edges = [e for e in edges if not (skipped(e["a"]) or skipped(e["b"]))]

    def route_everything(order):
        failures = []

        # 1. ground on the main part: every pad gets a short track to a via into the pours.
        #    First, while there is still room next to every pad.
        gnd_points = set(gnd_pre_nodes)

        def to_pour(node, cls):
            idx = node % n
            if node >= n:
                return False
            if node in gnd_points:
                return True
            return R.via_allowed(idx, gnd) and R.passable(cls, BOT, idx, gnd) and R.xy(idx)[0] < pour_x1 - 0.8

        y_gnd = geo["bridge_y"]["GND"]
        # the ground track on the bridge ends, with its via, where its fixed track starts
        x_gnd = next((x_a for name, x_a, _, _ in geo["fixed_tracks"] if name == "GND"), bx0 - 1.8)
        stub_end = dict(ref="bridge", num="GND", net=gnd, name="GND", x=x_gnd, y=y_gnd,
                        rect=(x_gnd, y_gnd, x_gnd, y_gnd), layers=(TOP,), smd=True, narrow=True)
        for p in ([] if kept_island else [stub_end]) + sorted(main_gnd, key=lambda p: (p["x"], p["y"])):
            path = connect(p, goal=to_pour, allow_via=False, limit=60000)
            if path:
                if path[-1] not in gnd_points:
                    R.add_via(gnd, *R.xy(path[-1] % n))
                gnd_points.update(path)
            else:
                failures.append(dict(label="GND (via)", a=dict(pad=p), b=None, length=0))

        # 2. everything else, connection by connection
        comp = {}          # id(item) -> component number
        nodes = {}         # component number -> set of nodes (None: just the unrouted pad)
        members = {}       # component number -> items
        for label, (net, items) in items_of.items():
            for it in items:
                c = len(comp)
                comp[id(it)] = c
                nodes[c] = set(it["nodes"]) if it["pad"] is None else None
                members[c] = [it]

        def cells_of(c):
            if nodes[c] is None:
                return set(pad_cells(members[c][0]["pad"], "sig"))
            return nodes[c]

        def merge(c_keep, c_gone, extra=()):
            if c_keep == c_gone:
                nodes[c_keep] = set(cells_of(c_keep)) | set(extra)
                return
            merged = set(cells_of(c_keep)) | set(cells_of(c_gone)) | set(extra)
            for it in members[c_gone]:
                comp[id(it)] = c_keep
            members[c_keep] += members.pop(c_gone)
            nodes[c_keep] = merged
            nodes.pop(c_gone)

        item_of = {id(it["pad"]): it for _, items in items_of.values() for it in items if it["pad"] is not None}

        # pads joined by hand-drawn tracks are one piece of copper from the start
        for group in prejoins:
            its = [item_of[id(q)] for q in group["pads"] if id(q) in item_of]
            for it in its:
                merge(comp[id(its[0])], comp[id(it)], group["nodes"])
        # supply trunks: before any signal, as wide as they fit
        for name_a, name_b in geo.get("trunks", ()):
            if id(pad_by_name[name_a]) not in item_of or id(pad_by_name[name_b]) not in item_of:
                continue                                             # a kept net
            a, b = item_of[id(pad_by_name[name_a])], item_of[id(pad_by_name[name_b])]
            if comp[id(a)] == comp[id(b)]:
                continue
            path = connect(a["pad"], targets=set(cells_of(comp[id(b)])), classes=["wide", "pwr", "sig"])
            if path:
                merge(comp[id(a)], comp[id(b)], path)
            else:
                failures.append(dict(label=f"trunk {name_a}", a=a, b=b, length=0))

        def reach_out(e, src):
            """Route the pad of `src` to any other part of its net; merge what it hits."""
            _, items = items_of[e["label"]]
            c_src = comp[id(src)]
            others = {comp[id(it)] for it in items} - {c_src}
            targets = set()
            for c in others:
                targets |= cells_of(c)
            path = connect(src["pad"], targets=targets, sources=nodes[c_src])
            if not path:
                return False
            if geo.get("debug"):
                log(f"    {e['label']:14s} {src['pad']['ref']}.{src['pad']['num']:4s} len={len(path)}")
            hit = next(c for c in others if path[-1] in cells_of(c))
            merge(c_src, hit, path)
            return True

        def try_edge(e):
            """Make sure both ends of the connection are in one piece of copper."""
            a, b = e["a"], e["b"]
            for _ in range(len(items_of[e["label"]][1])):
                if comp[id(a)] == comp[id(b)]:
                    return True
                # the end in the smaller piece reaches out, a thin pad before a wide one;
                # the fixed bridge track never does
                cands = [x for x in (a, b) if x["pad"] is not None]
                cands.sort(key=lambda x: (len(members[comp[id(x)]]), not x["pad"]["narrow"]))
                if not any(reach_out(e, src) for src in cands):
                    return False
            return comp[id(a)] == comp[id(b)]

        pending = []
        for e in order:
            if not try_edge(e):
                pending.append(e)
        for e in pending:                                           # once more, now that the rest is in
            if not try_edge(e):
                failures.append(e)
        return failures

    def describe(e):
        p = e["a"]["pad"] or e["b"]["pad"]
        q = e["b"]["pad"] if e.get("b") and e["b"]["pad"] is not p else None
        if p is None:                       # a connection between two pieces of copper with no pad on either end
            return f"{e['label']} (no pad)"
        return f"{e['label']} {p['ref']}.{p['num']}" + (f"-{q['ref']}.{q['num']}" if q else "")

    # --- route, and route again with the failed connections earlier -------------
    order = list(edges)
    base = dict(grid={c: [g[:] for g in layers] for c, layers in R.grid.items()},
                tracks=list(R.tracks), vias=list(R.vias))

    base_width = dict(width_at)

    def restore():
        R.grid = {c: [g[:] for g in layers] for c, layers in base["grid"].items()}
        R.tracks, R.vias = list(base["tracks"]), list(base["vias"])
        used.clear()
        width_at.clear()
        width_at.update(base_width)

    # --- pockets of the ground pours -------------------------------------------
    # Tracks of other nets can close off part of a pour on both layers at once. KiCad then
    # counts the ground pads and vias inside as unconnected, though the router has joined
    # every pad to "the pour". Estimate the pours from the grid: wherever a thin ground track
    # could lie, inside the pours' outline, copper will be. Ground vias and through-hole pads
    # join the layers. Every piece holding ground copper beyond the largest is a pocket.
    pour_x0, pour_x1 = geo["antenna_x"] + 0.2, geo.get("pour_x1", bx0 - 0.1)

    def ground_pockets(detail=False):
        """Places of ground copper that the pours do not join to the rest. With `detail`, the
        estimate itself instead: each layer's piece number per cell (0: no pour there), the
        function that names a piece's group, the group that holds most ground copper, and the
        list the groups are kept in (joining piece a to group g: parent[find_root(a - 1)] = g)."""
        nx, ny = R.nx, R.ny
        ix0, ix1 = int(math.ceil(pour_x0 / R.step)), int(pour_x1 / R.step)
        label = [[0] * n, [0] * n]
        parent = []

        def find_root(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        for layer in (TOP, BOT):
            g, lab = R.grid["sig"][layer], label[layer]
            for iy in range(1, ny - 1):
                row = iy * nx
                for ix in range(ix0, ix1 + 1):
                    start = row + ix
                    if lab[start] or not (g[start] == FREE or g[start] == gnd):
                        continue
                    parent.append(len(parent))
                    comp = len(parent)
                    lab[start] = comp
                    stack = [start]
                    while stack:
                        i = stack.pop()
                        jx = i % nx
                        for j in ((i - 1,) if jx > ix0 else ()) + ((i + 1,) if jx < ix1 else ()) + (i - nx, i + nx):
                            if 0 <= j < n and not lab[j] and (g[j] == FREE or g[j] == gnd):
                                lab[j] = comp
                                stack.append(j)
        holders = []
        for x, y, net in list(R.vias) + [v[0:3] for v in kept_vias]:
            if net == gnd and pour_x0 <= x <= pour_x1:
                a, b = label[TOP][R.cell(x, y)], label[BOT][R.cell(x, y)]
                if a and b:
                    parent[find_root(a - 1)] = find_root(b - 1)
                holders.append(((x, y), a or b))
        legs = {}            # legs of one terminal are joined inside the part (push buttons)
        for p in pads:
            if p["net"] == gnd and pour_x0 <= p["x"] <= pour_x1:
                labs = [label[layer][R.cell(p["x"], p["y"])] for layer in p["layers"]]
                labs = [v for v in labs if v]
                if p["ref"] in geo.get("internally_joined", ()):
                    labs += legs.get((p["ref"], p["num"]), [])
                    legs.setdefault((p["ref"], p["num"]), []).extend(labs[:1])
                for v in labs[1:]:
                    parent[find_root(v - 1)] = find_root(labs[0] - 1)
                if labs:
                    holders.append(((p["x"], p["y"]), labs[0]))
        groups = {}
        for xy, v in holders:
            groups.setdefault(find_root(v - 1), []).append(xy)
        if detail:
            return label, find_root, (max(groups, key=lambda k: len(groups[k])) if groups else None), parent
        if len(groups) <= 1:
            return []
        main = max(groups.values(), key=len)
        return [g[0] for g in groups.values() if g is not main]

    best = None
    for attempt in range(1, geo.get("attempts", MAX_ATTEMPTS) + 1):
        restore()
        failures = route_everything(order)
        failures += [dict(label="GND (pour pocket)", a=dict(pad=dict(ref=f"({x:.1f}", num=f"{y:.1f})")), b=None, length=0)
                     for x, y in ground_pockets()]
        log(f"  attempt {attempt}: {len(failures)} unrouted, {len(R.tracks)} segments, {len(R.vias)} vias, "
            f"{time.time() - t0:.0f} s" + ("" if not failures else "  [" + ", ".join(describe(e) for e in failures[:8]) + "]"))
        if best is None or len(failures) < len(best["failures"]):
            best = dict(failures=failures, tracks=list(R.tracks), vias=list(R.vias), used=set(used), attempt=attempt)
        if not failures:
            break
        # move each failed connection halfway towards the front
        failed = {id(e) for e in failures}
        rank = {id(e): (i / 2 - 0.5 if id(e) in failed else i) for i, e in enumerate(order)}
        new_order = sorted(order, key=lambda e: rank[id(e)])
        # An attempt depends on nothing but the order: the same order routes the same board.
        # When the failures are already at the front, or are pour pockets, nothing moves, and
        # every further attempt would only repeat this one.
        if all(a is b for a, b in zip(new_order, order)):
            log(f"  the order did not change: further attempts would repeat attempt {attempt}")
            break
        order = new_order

    tracks, vias, used_nodes = best["tracks"], best["vias"], best["used"]
    t_routed = time.time()

    # --- tidy up ---------------------------------------------------------------
    # escape stubs nobody used, and the unused ends of the fixed tracks
    drop = set()
    for p in pads:
        if "stub" in p and not (p["stub_nodes"] & used_nodes):
            drop.update(range(*p["stub_tracks"]))
    for index, x_a, x_b, y in fixed_tracks:
        xs = [x_a + k * R.step for k in range(int(round((x_b - x_a) / R.step)) + 1)]
        hit = [x for x in xs if R.node(x, y, TOP) in used_nodes] + keep_x.get(index, [])
        if hit:
            tracks[index] = (round(min(hit), 4), y, round(max(hit), 4), y) + tracks[index][4:]
    tracks = [t for i, t in enumerate(tracks) if i not in drop and (t[0], t[1]) != (t[2], t[3])]

    # Dead ends. A connection that was made to a fixed track or a stub which then stayed
    # unused leaves a spur behind. Remove every track with an end that touches nothing,
    # and every via left with copper on one layer only, until nothing changes.
    def touches(pt, a, b):
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        return abs(math.hypot(pt[0] - a[0], pt[1] - a[1]) + math.hypot(b[0] - pt[0], b[1] - pt[1]) - length) < 1e-6

    def near(pt, a, b, tol=0.055):
        """`pt` lies on the track a-b or within half a grid step of its centre line. The router
        joins a track to a hand-drawn one at the nearest grid node; where the hand-drawn track
        follows a pin's centre line that is off the grid (the SCD41's supply link), that node is
        up to 0.05 mm beside it. The copper overlaps and KiCad counts the two as joined, so the
        tidy-up must not cut the joining track off as a dead end (2026-11-24: it did, on the
        sensor island and at the boost converter, and the router did not notice)."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        length2 = dx * dx + dy * dy
        k = 0.0 if length2 < 1e-12 else max(0.0, min(1.0, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / length2))
        return math.hypot(pt[0] - a[0] - k * dx, pt[1] - a[1] - k * dy) <= tol

    def prune(tracks, vias):
        """Cut every track back to the last point where something is attached to it."""
        while True:
            changed = False
            result = []
            # a track lying entirely on another track of its net that is at least as wide
            # adds nothing (a thin stub under a power track, for instance)
            covered = {i for i, t in enumerate(tracks) for j, o in enumerate(tracks)
                       if j != i and o[6] == t[6] and o[4] == t[4] and o[5] >= t[5]
                       and touches(t[0:2], o[0:2], o[2:4]) and touches(t[2:4], o[0:2], o[2:4])
                       and (o[5] > t[5] + 1e-9
                            or math.hypot(o[2] - o[0], o[3] - o[1]) > math.hypot(t[2] - t[0], t[3] - t[1]) + 1e-6
                            or j < i)}          # of two identical tracks one stays
            if covered:
                tracks = [t for i, t in enumerate(tracks) if i not in covered]
                changed = True
            # ... and one that such a track covers in part is cut back to where that track ends
            for i, t in enumerate(tracks):
                for j, o in enumerate(tracks):
                    if j == i or o[6] != t[6] or o[4] != t[4] or o[5] < t[5] or (o[5] == t[5] and j > i):
                        continue
                    for a, b in ((t[0:2], t[2:4]), (t[2:4], t[0:2])):
                        inner = [q for q in (o[0:2], o[2:4]) if touches(q, a, b) and q != a and q != b]
                        outer = [q for q in (o[0:2], o[2:4]) if q not in inner]
                        if len(inner) == 1 and touches(a, o[0:2], o[2:4]) and                                 abs((b[0] - a[0]) * (outer[0][1] - a[1]) - (b[1] - a[1]) * (outer[0][0] - a[0])) < 1e-6:
                            # `a` is the end lying under the wider track: the track now starts
                            # where the wider one ends
                            tracks[i] = t = (*inner[0], *b, *t[4:])
                            changed = True
                            break
            for i, t in enumerate(tracks):
                a, b, layer, net = t[0:2], t[2:4], t[4], t[6]
                length = math.hypot(b[0] - a[0], b[1] - a[1])
                # everything attached to this track, as distances from its start
                held = []
                for j, o in enumerate(tracks):
                    if j != i and o[6] == net and o[4] == layer:
                        held += [min(length, math.hypot(e[0] - a[0], e[1] - a[1])) for e in (o[0:2], o[2:4])
                                 if near(e, a, b)]
                        # the other track may also pass over one of this track's ends
                        held += [d for e, d in ((a, 0.0), (b, length)) if near(e, o[0:2], o[2:4])]
                held += [min(length, math.hypot(v[0] - a[0], v[1] - a[1])) for v in vias
                         if v[2] == net and near(v[0:2], a, b)]
                # geo["pour_ends"]: ends of hand-drawn ground tracks that the pour of their layer
                # joins, with no via there (2026-12-12: the microphone's ground link into the top pour
                # beside the radar; the five lines' bundle below leaves no room for a via)
                if net == gnd:
                    held += [min(length, math.hypot(e[0] - a[0], e[1] - a[1])) for e in geo.get("pour_ends", ())
                             if near(e, a, b)]
                steps = max(1, int(round(length / 0.05)))
                # A pad holds the track at one point, the one nearest the pad's centre. A
                # piece that only pokes into a pad and leads nowhere then counts as a dead
                # end and goes, instead of surviving as a bump on the pad's edge.
                for q in pads:
                    if q["net"] == net and layer in q["layers"]:
                        x0, y0, x1, y1 = q["rect"]
                        inside = [k for k in range(steps + 1)
                                  if x0 - 0.01 <= a[0] + (b[0] - a[0]) * k / steps <= x1 + 0.01
                                  and y0 - 0.01 <= a[1] + (b[1] - a[1]) * k / steps <= y1 + 0.01]
                        if inside:
                            k = min(inside, key=lambda k: math.hypot(a[0] + (b[0] - a[0]) * k / steps - q["x"],
                                                                     a[1] + (b[1] - a[1]) * k / steps - q["y"]))
                            held.append(length * k / steps)
                lo, hi = (min(held), max(held)) if held else (0.0, 0.0)
                if hi - lo < 1e-6:
                    changed = True                                   # attached at one point at most: a dead end
                    if geo.get("debug"):
                        log(f"    dead end removed: {net_name[net]} {a} - {b}")
                    continue
                if lo > 1e-6 or hi < length - 1e-6:
                    changed = True                                   # a loose end: cut it back
                    if geo.get("debug"):
                        log(f"    loose end cut back: {net_name[net]} {a} - {b}")
                    p = lambda d: (round(a[0] + (b[0] - a[0]) * d / length, 4), round(a[1] + (b[1] - a[1]) * d / length, 4))
                    t = (*p(lo), *p(hi), *t[4:])
                result.append(t)
            tracks = result

            def live(v):
                if v[2] == gnd and v[0] < pour_x1:
                    return True                                       # joins the two ground pours
                on = {t[4] for t in tracks if t[6] == v[2] and near(v[0:2], t[0:2], t[2:4])}
                # a pad of its net that the via stands in is copper on that layer too: the via
                # under a test pad on the back joins the pad to a track on the top layer
                on |= {layer for q in pads if q["net"] == v[2] for layer in q["layers"]
                       if q["rect"][0] - 0.01 <= v[0] <= q["rect"][2] + 0.01
                       and q["rect"][1] - 0.01 <= v[1] <= q["rect"][3] + 0.01}
                return len(on) == 2
            kept = [v for v in vias if live(v)]
            if not changed and len(kept) == len(vias):
                return tracks, vias
            vias = kept

    before = len(tracks), len(vias)
    # A net with a pad left out (geo["skip"]) keeps all its copper: its feeds and bridge rows end
    # where the left-out connection would join them, and the tidy-up would otherwise take them,
    # and with them the rest of the net's island half, as dead ends (2026-12-07: it did, and the
    # microphone's clocks had no copper at all).
    skip_nets = {p["net"] for p in pads if f"{p['ref']}.{p['num']}" in skip}
    held_tracks = [t for t in tracks if t[6] in skip_nets]
    held_vias = [v for v in vias if v[2] in skip_nets]
    tracks, vias = prune([t for t in tracks if t[6] not in skip_nets], [v for v in vias if v[2] not in skip_nets])
    tracks, vias = tracks + held_tracks, vias + held_vias
    if (len(tracks), len(vias)) != before:
        log(f"  removed {before[0] - len(tracks)} dead-end track segments and {before[1] - len(vias)} vias")

    # Joins beside a centre line. A track that the router ended on the grid node nearest to a
    # hand-drawn track which is off the grid (see near()) stops up to 0.05 mm beside that
    # track's centre line. Let it run on, or stop short, in its own direction until it meets the
    # centre line exactly: a T-junction as it should look, and one that the audit's path check
    # and the splitting at T-junctions below recognise (2026-11-24, Norman: connections should
    # be clean).
    def snap(tracks):
        ends_at = {}
        for t in tracks:
            for e in (t[0:2], t[2:4]):
                ends_at[(e, t[4], t[6])] = ends_at.get((e, t[4], t[6]), 0) + 1
        moved = 0
        for i, t in enumerate(tracks):
            for first in (True, False):
                t = tracks[i]
                e, o = (t[0:2], t[2:4]) if first else (t[2:4], t[0:2])
                layer, net = t[4], t[6]
                if ends_at.get((e, layer, net), 0) != 1 or any(v[2] == net and v[0:2] == e for v in vias):
                    continue
                if any(q["net"] == net and layer in q["layers"] and q["rect"][0] - 0.02 <= e[0] <= q["rect"][2] + 0.02
                       and q["rect"][1] - 0.02 <= e[1] <= q["rect"][3] + 0.02 for q in pads):
                    continue
                for j, u in enumerate(tracks):
                    if j == i or u[6] != net or u[4] != layer:
                        continue
                    a, b = u[0:2], u[2:4]
                    if touches(e, a, b) or not near(e, a, b):
                        continue
                    d, f = (e[0] - o[0], e[1] - o[1]), (b[0] - a[0], b[1] - a[1])
                    den = d[0] * f[1] - d[1] * f[0]
                    if abs(den) < 1e-9:
                        continue                                      # running alongside, not into it
                    k = ((a[0] - o[0]) * f[1] - (a[1] - o[1]) * f[0]) / den
                    x = (round(o[0] + k * d[0], 6), round(o[1] + k * d[1], 6))
                    if k <= 0 or math.dist(x, e) > 0.08 or not near(x, a, b, 1e-5):
                        continue
                    tracks[i] = (*x, *o, *t[4:]) if first else (*o, *x, *t[4:])
                    moved += 1
                    break
        return tracks, moved

    tracks, snapped = snap(tracks)
    if snapped:
        log(f"  {snapped} track ends moved onto the centre line of the track they join")

    # The clean-up below moves copper by a fraction of a millimetre. The grids are too
    # coarse to judge that (they are built to be safe, not exact), so these checks measure
    # the real distance to every other net's tracks, vias and pads.
    def point_seg(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        d2 = dx * dx + dy * dy
        u = 0.0 if d2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / d2))
        return math.hypot(p[0] - a[0] - u * dx, p[1] - a[1] - u * dy)

    def seg_seg(a, b, c, d):
        def side(p, q, r):
            return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        if side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0:
            return 0.0                                        # they cross
        return min(point_seg(a, c, d), point_seg(b, c, d), point_seg(c, a, b), point_seg(d, a, b))

    def seg_rect(a, b, rect):
        x0, y0, x1, y1 = rect
        if x0 <= a[0] <= x1 and y0 <= a[1] <= y1:
            return 0.0
        corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
        return min(seg_seg(a, b, corners[k], corners[(k + 1) % 4]) for k in range(4))

    reserved = ([(nid(name), rect, BOT) for name, rect in geo.get("reserve_bottom", ())]
                + [(nid(name), rect, TOP) for name, rect in geo.get("reserve_top", ())])

    def legal(a, b, width, layer, net, tracks):
        """May a track of `net` run from a to b? Measured, with the router's own margin."""
        cls = "sig" if width <= W_SIG else "pwr" if width <= W_PWR else "wide"
        steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05))
        if any(R.hard[cls][layer][R.cell(a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps)]
               for k in range(steps + 1)):
            return False                                      # board edge, slot or keep-out
        if any(rlayer == layer and rnet != net and seg_rect(a, b, rect) < width / 2 for rnet, rect, rlayer in reserved):
            return False                                      # an area kept for another net
        # a pad of its own net only along one of the pad's centre lines (or the grid line next to it)
        for q in pads:
            if q["net"] == net and layer in q["layers"] and seg_rect(a, b, q["rect"]) < width / 2 - 1e-3:
                along_x = abs(a[1] - b[1]) < 1e-6 and abs(a[1] - q["y"]) <= 0.051
                along_y = abs(a[0] - b[0]) < 1e-6 and abs(a[0] - q["x"]) <= 0.051
                if along_x or along_y:
                    continue
                # A piece that ends on one of the pad's centre lines, where the next piece runs on
                # into the pad, may touch the pad with its last 1.25 track widths (a cut corner
                # just before a pad); the rest of it may not.
                ok = False
                for p_, o_ in ((a, b), (b, a)):
                    if abs(p_[1] - q["y"]) <= 0.051 or abs(p_[0] - q["x"]) <= 0.051:
                        span = math.hypot(o_[0] - p_[0], o_[1] - p_[1])
                        k = min(1.0, 1.25 * width / span) if span > 1e-9 else 1.0
                        cut = (p_[0] + (o_[0] - p_[0]) * k, p_[1] + (o_[1] - p_[1]) * k)
                        ok = ok or seg_rect(cut, o_, q["rect"]) >= width / 2 - 1e-3
                if not ok:
                    return False
        need = 0.153 + width / 2                               # the board's 0.15 mm rule and a hair
        return (all(seg_seg(a, b, t[0:2], t[2:4]) >= need + t[5] / 2 for t in tracks + kept_tracks
                    if t[4] == layer and t[6] != net)
                and all(point_seg(v[0:2], a, b) >= need + VIA_DIAMETER / 2 for v in list(vias) + kept_vias if v[2] != net)
                and all(seg_rect(a, b, q["rect"]) >= need for q in pads if q["net"] != net and layer in q["layers"]))

    # Staircases. Squeezed along another net's diagonal track, the search cannot step
    # diagonally (the grid forbids cutting corners) and climbs in 0.1 mm steps instead.
    # Replace every run of such short pieces by one straight and one diagonal piece.
    def destair(tracks):
        def key(x, y):
            return (round(x, 4), round(y, 4))

        def length(t):
            return math.hypot(t[2] - t[0], t[3] - t[1])

        done, tried = 0, set()
        while True:
            ends = {}
            for i, t in enumerate(tracks):
                for end in (key(*t[0:2]), key(*t[2:4])):
                    ends.setdefault((end, t[4], t[6]), []).append(i)

            def inner(v, layer, net):
                """Exactly two pieces meet at v and nothing else is attached there."""
                idx = ends.get((v, layer, net), [])
                if len(idx) != 2 or any(key(x, y) == v for x, y, _ in vias):
                    return False
                if any(q["net"] == net and layer in q["layers"] and q["rect"][0] - 0.02 <= v[0] <= q["rect"][2] + 0.02
                       and q["rect"][1] - 0.02 <= v[1] <= q["rect"][3] + 0.02 for q in pads):
                    return False
                return not any(k not in idx and t[6] == net and t[4] == layer and touches(v, t[0:2], t[2:4])
                               for k, t in enumerate(tracks))

            for i, t in enumerate(tracks):
                if length(t) > 0.25:
                    continue
                layer, net = t[4], t[6]
                chain, tips = [i], [key(*t[0:2]), key(*t[2:4])]
                for side in (0, 1):                               # grow the run at both ends
                    while inner(tips[side], layer, net):
                        j = next((k for k in ends[(tips[side], layer, net)] if k not in chain), None)
                        if j is None or length(tracks[j]) > 0.25 or tracks[j][5] != t[5]:
                            break
                        chain.insert(0, j) if side == 0 else chain.append(j)
                        o = tracks[j]
                        tips[side] = key(*o[2:4]) if key(*o[0:2]) == tips[side] else key(*o[0:2])
                s, e = tips
                if len(chain) < 2 or s == e or (s, e, layer, net) in tried:
                    continue
                tried.add((s, e, layer, net))
                dx, dy = round((e[0] - s[0]) / R.step), round((e[1] - s[1]) / R.step)
                if abs(s[0] + dx * R.step - e[0]) > 1e-6 or abs(s[1] + dy * R.step - e[1]) > 1e-6:
                    continue                                      # an end is off the grid
                sx, sy, d = (dx > 0) - (dx < 0), (dy > 0) - (dy < 0), min(abs(dx), abs(dy))
                mids = {key(s[0] + sx * d * R.step, s[1] + sy * d * R.step),          # diagonal first
                        key(e[0] - sx * d * R.step, e[1] - sy * d * R.step)}          # diagonal last
                rest = [o for k, o in enumerate(tracks) if k not in chain]
                for m in mids:
                    pieces = [(p, q) for p, q in ((s, m), (m, e)) if p != q]
                    if len(pieces) < len(chain) and all(legal(p, q, t[5], layer, net, rest) for p, q in pieces):
                        tracks = rest + [(p[0], p[1], q[0], q[1], layer, t[5], net) for p, q in pieces]
                        done += 1
                        break
                else:
                    continue
                break
            else:
                return tracks, done

    tracks, straightened = destair(tracks)
    if straightened:
        log(f"  replaced {straightened} staircases by straight pieces")

    # Right angles. Where two separately routed pieces meet end to end - a connection
    # arriving at the end of a stub or of a fixed track - they often meet at 90 degrees.
    # Cut such a corner with a 45 degree piece, as large as the copper around it allows.
    # Corners that hug another net's copper stay: cutting them would break the clearance.
    def chamfer(tracks):
        def key(x, y):
            return (round(x, 4), round(y, 4))

        def grid_steps(a, b):
            """(unit step, count) if a-b runs along the grid at 0/45/90 degrees."""
            dx, dy = round((b[0] - a[0]) / R.step, 3), round((b[1] - a[1]) / R.step, 3)
            if dx != int(dx) or dy != int(dy) or (dx and dy and abs(dx) != abs(dy)) or not (dx or dy):
                return None
            count = int(max(abs(dx), abs(dy)))
            return (int(dx) // count, int(dy) // count), count

        def try_corner(v, layer, net, i, j):
            ti, tj = tracks[i], tracks[j]
            p = key(*ti[2:4]) if key(*ti[0:2]) == v else key(*ti[0:2])
            q = key(*tj[2:4]) if key(*tj[0:2]) == v else key(*tj[0:2])
            gp, gq = grid_steps(v, p), grid_steps(v, q)
            if not gp or not gq:
                return None
            (ux, uy), np_ = gp
            (wx, wy), nq = gq
            if ux * wx + uy * wy != 0:
                return None                                   # not a right angle
            if any(abs(x - v[0]) < 1e-6 and abs(y - v[1]) < 1e-6 for x, y, _ in vias):
                return None
            mine = [pd for pd in pads if pd["net"] == net and layer in pd["layers"]]
            width = min(ti[5], tj[5])
            cls = "sig" if width <= W_SIG else "pwr" if width <= W_PWR else "wide"
            others = [t for k, t in enumerate(tracks) if k not in (i, j) and t[6] == net and t[4] == layer]
            for size in range(min(np_, nq, 6 if not (ux and uy) else 4), 0, -1):
                a = key(v[0] + ux * size * R.step, v[1] + uy * size * R.step)
                b = key(v[0] + wx * size * R.step, v[1] + wy * size * R.step)
                # nothing else may hang on the two pieces that disappear
                gone = [key(v[0] + ux * k * R.step / 2, v[1] + uy * k * R.step / 2) for k in range(2 * size)] + \
                       [key(v[0] + wx * k * R.step / 2, v[1] + wy * k * R.step / 2) for k in range(2 * size)]
                if any(x0 - 0.02 <= x <= x1 + 0.02 and y0 - 0.02 <= y <= y1 + 0.02
                       for x, y in gone for x0, y0, x1, y1 in (pd["rect"] for pd in mine)):
                    continue
                if any(touches(e, v, a) or touches(e, v, b) or e == v
                       for t in others for e in (key(*t[0:2]), key(*t[2:4]))):
                    continue
                if any(net_ == net and (touches((x, y), v, a) or touches((x, y), v, b)) for x, y, net_ in vias):
                    continue
                if not legal(a, b, width, layer, net, tracks):
                    continue
                new = [(p, a, ti[5]), (a, b, width), (b, q, tj[5])]
                return [(s[0], s[1], e[0], e[1], layer, w, net) for s, e, w in new if s != e]
            return None

        done = 0
        skip = set()
        while True:
            ends = {}
            for i, t in enumerate(tracks):
                for end in (key(*t[0:2]), key(*t[2:4])):
                    ends.setdefault((end, t[4], t[6]), []).append(i)
            for (v, layer, net), idx in ends.items():
                if len(idx) != 2 or idx[0] == idx[1] or (v, layer, net) in skip:
                    continue
                new = try_corner(v, layer, net, *idx)
                if new is None:
                    skip.add((v, layer, net))
                    continue
                tracks = [t for k, t in enumerate(tracks) if k not in idx] + new
                done += 1
                break
            else:
                return tracks, done

    tracks, cut = chamfer(tracks)
    if cut:
        log(f"  cut {cut} right-angle corners")

    # One-step diagonals into the side of a track. A branch that reaches a straight track of
    # its own net with a last diagonal step of 0.1 mm starts that step inside the track's
    # copper; KiCad then reports the piece as a dangling end. Let the branch run straight
    # into the track instead, at a right angle, which is how a T-junction should look.
    def square_up(tracks):
        def key(x, y):
            return (round(x, 4), round(y, 4))
        done = 0
        for i, t in enumerate(tracks):
            if t is None:
                continue
            a, b = key(*t[0:2]), key(*t[2:4])
            if abs(abs(a[0] - b[0]) - R.step) > 1e-6 or abs(abs(a[1] - b[1]) - R.step) > 1e-6:
                continue
            for end, start in ((b, a), (a, b)):
                for o in tracks:
                    if o is None or o is t or o[6] != t[6] or o[4] != t[4] or end in (key(*o[0:2]), key(*o[2:4])):
                        continue
                    if not touches(end, o[0:2], o[2:4]):
                        continue
                    horizontal = abs(o[1] - o[3]) < 1e-6
                    if not horizontal and abs(o[0] - o[2]) > 1e-6:
                        continue                                      # only into straight tracks
                    foot = (start[0], end[1]) if horizontal else (end[0], start[1])
                    if not touches(foot, o[0:2], o[2:4]):
                        continue
                    # the piece before, if it runs in the new direction, simply gets longer
                    prev = next((k for k, q in enumerate(tracks) if q is not None and q is not t and q[6] == t[6] and q[4] == t[4]
                                 and start in (key(*q[0:2]), key(*q[2:4]))
                                 and (abs(q[0] - q[2]) < 1e-6) == horizontal and (abs(q[1] - q[3]) < 1e-6) != horizontal), None)
                    if prev is None:
                        tracks[i] = (*start, *foot, *t[4:])
                    else:
                        q = tracks[prev]
                        far = key(*q[2:4]) if key(*q[0:2]) == start else key(*q[0:2])
                        tracks[prev] = (*far, *foot, *q[4:])
                        tracks[i] = None
                    done += 1
                    break
                else:
                    continue
                break
        return [t for t in tracks if t is not None], done

    tracks, squared = square_up(tracks)
    if squared:
        log(f"  squared up {squared} one-step diagonals into a track")

    # Jogs. A single piece of 0.1 or 0.2 mm between two longer ones shows as a bump at the turn
    # (2026-11-24, Norman, on the I2C clock line: a run down, 0.1 mm sideways, then a diagonal).
    # destair() above only takes runs of two or more short pieces. Two cases:
    # - the two longer pieces meet at 45 degrees: let them run on to where their lines cross and
    #   drop the piece between them;
    # - they are parallel, 0.1 mm apart (a change of lane): move one of them onto the other's
    #   line, if the piece at its far end can follow by getting longer or shorter.
    # A short piece between two pieces at a right angle is a cut corner and stays. Every piece
    # that moves is measured against the other nets' copper first (legal()).
    # Between two parallel runs the step may be up to STEP_MAX long (2026-12-07, Norman's review:
    # the sensor bus on the tongue ran diagonally, stepped 0.5 and 0.9 mm sideways and ran on
    # diagonally, beside a ground track that went straight; "straighten them in the same angle").
    STEP_MAX = 1.0

    def dejog(tracks):
        def key(x, y):
            return (round(x, 4), round(y, 4))

        def unit(a, b):
            n = math.hypot(b[0] - a[0], b[1] - a[1])
            return ((b[0] - a[0]) / n, (b[1] - a[1]) / n)

        def cross_point(p, d, q, e):
            # where the line through p along d meets the line through q along e
            den = d[0] * e[1] - d[1] * e[0]
            if abs(den) < 1e-9:
                return None
            k = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
            pt = (p[0] + k * d[0], p[1] + k * d[1])
            on_grid = all(abs(v / R.step - round(v / R.step)) < 1e-6 for v in pt)
            return key(*pt) if on_grid else None

        def far(t, v):
            return key(*t[2:4]) if key(*t[0:2]) == v else key(*t[0:2])

        done, tried = 0, set()
        while True:
            ends = {}
            for i, t in enumerate(tracks):
                for end in (key(*t[0:2]), key(*t[2:4])):
                    ends.setdefault((end, t[4], t[6]), []).append(i)

            def inner(v, layer, net):
                # exactly two pieces meet at v and nothing else is attached there
                idx = ends.get((v, layer, net), [])
                if len(idx) != 2 or any(key(x, y) == v for x, y, _ in vias):
                    return False
                if any(q["net"] == net and layer in q["layers"] and q["rect"][0] - 0.02 <= v[0] <= q["rect"][2] + 0.02
                       and q["rect"][1] - 0.02 <= v[1] <= q["rect"][3] + 0.02 for q in pads):
                    return False
                return not any(k not in idx and t[6] == net and t[4] == layer and near(v, t[0:2], t[2:4])
                               for k, t in enumerate(tracks))

            for i, t in enumerate(tracks):
                span = math.hypot(t[2] - t[0], t[3] - t[1])
                layer, width, net = t[4], t[5], t[6]
                a, b = key(*t[0:2]), key(*t[2:4])
                if not 1e-6 < span <= STEP_MAX or (a, b, layer, net) in tried:
                    continue
                tried.add((a, b, layer, net))
                if not inner(a, layer, net) or not inner(b, layer, net):
                    continue
                i1 = next(k for k in ends[(a, layer, net)] if k != i)
                i2 = next(k for k in ends[(b, layer, net)] if k != i)
                n1, n2 = tracks[i1], tracks[i2]
                if i1 == i2 or abs(n1[5] - width) > 1e-9 or abs(n2[5] - width) > 1e-9:
                    continue
                f1, f2 = far(n1, a), far(n2, b)
                if max(math.dist(f1, a), math.dist(f2, b)) <= 0.25:
                    continue                                          # a run of short pieces: destair()'s business
                d1, d2 = unit(f1, a), unit(b, f2)                     # the way in and the way out
                turn, along = d1[0] * d2[1] - d1[1] * d2[0], d1[0] * d2[0] + d1[1] * d2[1]
                new = None
                if abs(turn) > 1e-6 and along > 0.5 and span <= 0.25 and min(math.dist(f1, a), math.dist(f2, b)) > 0.25:
                    # 45 degrees: both run on to where their lines cross
                    pt = cross_point(f1, d1, f2, d2)
                    rest = [o for k, o in enumerate(tracks) if k not in (i, i1, i2)]
                    if (pt and (pt[0] - f1[0]) * d1[0] + (pt[1] - f1[1]) * d1[1] > 0.05
                            and (f2[0] - pt[0]) * d2[0] + (f2[1] - pt[1]) * d2[1] > 0.05
                            and legal(f1, pt, width, layer, net, rest) and legal(pt, f2, width, layer, net, rest)):
                        new = rest + [(*f1, *pt, layer, width, net), (*pt, *f2, layer, width, net)]
                elif abs(turn) <= 1e-6 and along > 0:
                    # parallel: one of the two moves onto the other's line
                    for stay_far, stay_at, move_far in sorted(((f2, b, f1), (f1, a, f2)),
                                                              key=lambda c: math.dist(c[2], a if c[2] == f1 else b)):
                        i_move = i1 if move_far == f1 else i2
                        if not inner(move_far, layer, net):
                            continue
                        m = next(k for k in ends[(move_far, layer, net)] if k != i_move)
                        piece = tracks[m]
                        g = far(piece, move_far)
                        if m in (i, i1, i2) or abs(piece[5] - width) > 1e-9 or math.dist(g, move_far) < 1e-6:
                            continue
                        dm = unit(g, move_far)
                        pt = cross_point(stay_at, d1, g, dm)
                        rest = [o for k, o in enumerate(tracks) if k not in (i, i1, i2, m)]
                        # Only copper that is new is measured: the staying run's extension from
                        # its old end to pt, and the moving run's far piece where it gets longer.
                        # Where that piece only gets shorter it lies on copper that was there, which
                        # may be in an area kept for fixed tracks (the neck of the SHT45's tongue),
                        # where legal() refuses every track.
                        if (pt and (pt[0] - g[0]) * dm[0] + (pt[1] - g[1]) * dm[1] > 0.05
                                and math.dist(pt, stay_at) > 0.05
                                and ((stay_at[0] - pt[0]) * d1[0] + (stay_at[1] - pt[1]) * d1[1] > 0) == (move_far == f1)
                                and legal(pt, stay_at, width, layer, net, rest)
                                and (touches(pt, g, move_far) or legal(g, pt, width, layer, net, rest))):
                            new = rest + [(*g, *pt, layer, width, net), (*pt, *stay_far, layer, width, net)]
                            break
                if new:
                    tracks = new
                    done += 1
                    tried = set()             # a step refused before may fit now (the next line of a bundle)
                    break
            else:
                return tracks, done

    tracks, jogs = dejog(tracks)
    if jogs:
        log(f"  removed {jogs} jogs (a single short piece between two longer ones)")

    # Hand-drawn copper stays as drawn: the two rules below leave every piece of it alone.
    hand = []
    for item in [*geo.get("prerouted", ()), *geo.get("fixed_feeds", ()), *geo.get("free_feeds", ())]:
        if is_kept(item["net"]):
            continue
        for width, pts, *side in item["tracks"]:
            hand += [(pa, pb, BOT if side == ["bottom"] else TOP, nid(item["net"])) for pa, pb in zip(pts, pts[1:])]

    def drawn(t):
        return any(layer == t[4] and net == t[6] and touches(t[0:2], pa, pb) and touches(t[2:4], pa, pb)
                   for pa, pb, layer, net in hand)

    def pieces_at(v, layer, net, tracks, but=()):
        """The tracks of `net` on `layer` that end at v or pass over it, other than `but`."""
        return [k for k, t in enumerate(tracks) if k not in but and t[4] == layer and t[6] == net
                and (math.dist(v, t[0:2]) < 1e-6 or math.dist(v, t[2:4]) < 1e-6 or touches(v, t[0:2], t[2:4]))]

    def in_pad(v, layer, net):
        return [q for q in pads if q["net"] == net and layer in q["layers"]
                and q["rect"][0] - 0.02 <= v[0] <= q["rect"][2] + 0.02 and q["rect"][1] - 0.02 <= v[1] <= q["rect"][3] + 0.02]

    def via_at(v, net=None):
        return any(math.dist(v, (x, y)) < 1e-6 and (net is None or n_ == net) for x, y, n_ in vias)

    # Necks. A supply track the router joined to another of its tracks with a few thin pieces
    # narrows there for no reason (2026-12-07, Norman's review: +3V3_SENS beside the SCD41
    # went from 0.4 to 0.2 mm for 0.6 mm). A run of thin pieces, at most NECK_MAX long, that
    # joins two wider tracks of its net and ends at no pad takes the narrower of their widths,
    # where it keeps the clearance at that width.
    NECK_MAX = 2.0

    def widen_necks(tracks):
        done, tried = 0, set()
        while True:
            for i, t in enumerate(tracks):
                if t[6] not in {nid(name) for name in WIDE_NETS if name in net_id} or (i, t) in tried or drawn(t):
                    continue
                tried.add((i, t))
                layer, width, net = t[4], t[5], t[6]
                chain, tips, bound = [i], [t[0:2], t[2:4]], []
                for side in (0, 1):
                    while True:
                        v = tips[side]
                        if in_pad(v, layer, net):
                            bound = None
                            break
                        others = pieces_at(v, layer, net, tracks, chain)
                        same = [k for k in others if abs(tracks[k][5] - width) < 1e-9 and not drawn(tracks[k])]
                        if len(others) == 1 and same and not via_at(v):
                            k = same[0]
                            o = tracks[k]
                            chain.append(k)
                            tips[side] = o[2:4] if math.dist(o[0:2], v) < 1e-6 else o[0:2]
                            continue
                        wider = [tracks[k][5] for k in others if tracks[k][5] > width + 1e-9]
                        if via_at(v, net) and not others:
                            wider = [VIA_DIAMETER]
                        if not wider or len(others) > 2:
                            bound = None
                        elif bound is not None:
                            bound.append(max(wider))
                        break
                    if bound is None:
                        break
                if bound is None or len(bound) != 2:
                    continue
                if sum(math.dist(tracks[k][0:2], tracks[k][2:4]) for k in chain) > NECK_MAX:
                    continue
                new_w = min(min(bound), W_WIDE)
                rest = [o for k, o in enumerate(tracks) if k not in chain]
                if all(legal(tracks[k][0:2], tracks[k][2:4], new_w, layer, net, rest) for k in chain):
                    tracks = rest + [(*tracks[k][0:5], new_w, net) for k in chain]
                    done += 1
                    break
            else:
                return tracks, done

    tracks, necks = widen_necks(tracks)
    if necks:
        log(f"  widened {necks} thin necks between two wider tracks of their net")

    # Entries into pads off the grid. The search follows the grid line nearest a pad's centre
    # line; where the pad's centre is off the 0.1 mm grid (a 0.65 mm pitch, or a part placed on
    # its maker's own reference), the last run enters up to 0.05 mm beside the centre line
    # (2026-12-07, Norman's review: "some attachment points are not centered. Shouldn't this be
    # a rule somewhere in the router?"). Move the straight run that enters the pad onto the
    # centre line, the whole of it: over every piece it is split into, and on through the pad
    # where it crosses it. Each end of the run then has to follow: a bend slides along the piece
    # beyond it, which keeps its direction; a via with no track on the other layer (a ground
    # via into the pours) moves with the run; a second pad must have the same centre line (an
    # LED's resistor in line with the module's pin). Shifts down to 0.005 mm count (the audit
    # lists entries more than 0.01 mm off; 2026-12-07, Norman: "Fix the 76 off-centre entries").
    # Run last: the points it makes are off the grid, which the rules above cannot handle.
    WHY = {}     # why an entry stayed off its pad's centre line (CLIMASENSE_CENTRE_DEBUG=1 logs it)

    def centre_entries(tracks):
        done = 0

        def ends_at(o, pt):
            return math.dist(o[0:2], pt) < 1e-6 or math.dist(o[2:4], pt) < 1e-6

        def other_end(o, pt):
            return o[2:4] if math.dist(o[0:2], pt) < 1e-6 else o[0:2]

        def via_index(pt, net):
            return next((k for k, v in enumerate(vias) if math.dist(v[0:2], pt) < 1e-6 and v[2] == net), None)

        def straight(o, horizontal):
            return abs(o[1] - o[3]) < 1e-6 if horizontal else abs(o[0] - o[2]) < 1e-6

        def one_each(found):
            """Pads lying in the same place count as one: each ground and supply land of the USB
            connector carries two contacts and so two pad numbers. Since 2026-12-11 those lands lie
            0.05 mm off the grid (HRO's positions), and an entry into two pads was passed over."""
            out = []
            for p_ in found:
                if all(p_["rect"] != o["rect"] for o in out):
                    out.append(p_)
            return out

        def across_at(k, pt, horizontal):
            """Track k ends at pt and runs at right angles to a run: it can stretch."""
            o = tracks[k]
            return ends_at(o, pt) and not drawn(o) and straight(o, not horizontal)

        def run_through(i, q, layer, net, horizontal):
            """The straight run that track i belongs to, followed both ways as long as exactly one
            straight piece of the net goes on at a joint that is no via, and every other piece there
            leaves at right angles; a pad on the way must share q's centre line. Returns the run's
            pieces and its two terminal points."""
            run, terminals = [i], []
            line = q["y"] if horizontal else q["x"]
            for start in (tracks[i][0:2], tracks[i][2:4]):
                pt = start
                while True:
                    if via_at(pt, net):
                        break
                    here = in_pad(pt, layer, net)
                    if any(p_ is not q and abs((p_["y"] if horizontal else p_["x"]) - line) > 0.01 for p_ in here):
                        break
                    nxt = pieces_at(pt, layer, net, tracks, run)
                    on = [k for k in nxt if ends_at(tracks[k], pt) and not drawn(tracks[k]) and straight(tracks[k], horizontal)]
                    if len(on) != 1 or any(k not in on and not across_at(k, pt, horizontal) for k in nxt):
                        break
                    run.append(on[0])
                    pt = other_end(tracks[on[0]], pt)
                terminals.append(pt)
            return run, terminals

        for i in range(len(tracks)):
            t = tracks[i]
            if drawn(t):
                continue
            layer, width, net = t[4], t[5], t[6]
            horizontal, vertical = abs(t[1] - t[3]) < 1e-6, abs(t[0] - t[2]) < 1e-6
            if not (horizontal or vertical):
                continue
            for e in (t[2:4], t[0:2]):
                inside = one_each([q for q in in_pad(e, layer, net)
                                   if q["rect"][0] <= e[0] <= q["rect"][2] and q["rect"][1] <= e[1] <= q["rect"][3]])
                if len(inside) != 1:
                    continue
                q = inside[0]
                shift = (q["y"] - e[1], 0.0) if horizontal else (0.0, q["x"] - e[0])
                key = (net, q["ref"] + "." + q["num"])
                if not 0.005 <= abs(shift[0]) + abs(shift[1]) <= 0.3 + 1e-9:
                    if abs(shift[0]) + abs(shift[1]) > 0.3:
                        WHY[key] = f"{abs(shift[0]) + abs(shift[1]):.3f} mm off, more than 0.3"
                    continue
                run, terminals = run_through(i, q, layer, net, horizontal)
                if any(drawn(tracks[k]) for k in run):
                    WHY[key] = "run has hand-drawn copper"; continue
                move = lambda v: (round(v[0] + shift[1], 4), round(v[1] + shift[0], 4))
                # nothing may join the run between its two ends, but a piece at right angles that
                # ends on one of its joints, which stretches
                new_pt, bends, via_moves, ok = {}, [], [], True
                joints = [x for m in run for x in (tracks[m][0:2], tracks[m][2:4])
                          if all(math.dist(x, pt) > 1e-6 for pt in terminals)]
                for k, o in enumerate(tracks):
                    if k in run or o[4] != layer or o[6] != net:
                        continue
                    for x in (o[0:2], o[2:4]):
                        if all(math.dist(x, pt) > 1e-6 for pt in terminals) \
                                and any(touches(x, tracks[m][0:2], tracks[m][2:4]) for m in run):
                            jt = next((j for j in joints if math.dist(j, x) < 1e-6), None)
                            if jt is None or not across_at(k, jt, horizontal):
                                ok = False
                            elif all(b_[0] != k for b_ in bends):
                                g, m = other_end(o, jt), move(jt)
                                if math.dist(g, m) < 0.05 or (m[0] - g[0]) * (jt[0] - g[0]) + (m[1] - g[1]) * (jt[1] - g[1]) <= 0:
                                    ok = False
                                bends.append((k, g, m))
                if not ok:
                    WHY[key] = f"something joins the run between {terminals}"; continue
                # what happens at each end
                for pt in terminals:
                    others = [k for k in pieces_at(pt, layer, net, tracks, run)]
                    vi = via_index(pt, net)
                    here = one_each([p_ for p_ in in_pad(pt, layer, net)
                                     if p_["rect"][0] <= pt[0] <= p_["rect"][2] and p_["rect"][1] <= pt[1] <= p_["rect"][3]])
                    # a piece that leaves the pad from the same point at right angles to the run, along
                    # the shift, only grows or shrinks along its own line
                    across = [k for k in others if across_at(k, pt, horizontal)]
                    if len(here) <= 1 and vi is None and len(across) == len(others) and (here or others):
                        m = move(pt)
                        same = all(abs((p_["y"] - m[1]) if horizontal else (p_["x"] - m[0])) <= 0.01
                                   and p_["rect"][0] <= m[0] <= p_["rect"][2] and p_["rect"][1] <= m[1] <= p_["rect"][3] for p_ in here)
                        if not same:
                            ok = False; why_end = f'end {pt}: pad edge or centre'; break
                        for k in across:
                            g = other_end(tracks[k], pt)
                            if math.dist(g, m) < 0.05 or (m[0] - g[0]) * (pt[0] - g[0]) + (m[1] - g[1]) * (pt[1] - g[1]) <= 0:
                                ok = False
                            bends.append((k, g, m))
                        if not ok:
                            why_end = f"end {pt}: an across piece would vanish or turn"; break
                        new_pt[pt] = m
                    elif vi is not None and not others and not in_pad(pt, layer, net):
                        other_layer = [o for o in tracks if o[6] == net and o[4] != layer and touches(pt, o[0:2], o[2:4])]
                        if other_layer:
                            ok = False; why_end = f'end {pt}: via with other-layer track'; break                         # the via carries a track on the other side
                        new_pt[pt] = move(pt)
                        via_moves.append((vi, move(pt)))
                    elif len(others) == 1 and vi is None and ends_at(tracks[others[0]], pt) \
                            and not drawn(tracks[others[0]]):
                        j = others[0]
                        u = tracks[j]
                        g = other_end(u, pt)
                        d = ((pt[0] - g[0]) / math.dist(g, pt), (pt[1] - g[1]) / math.dist(g, pt))
                        along = d[1] if horizontal else d[0]
                        if abs(along) < 1e-9:
                            ok = False; why_end = f'end {pt}: bend along shift'; break
                        k_ = ((pt[1] + shift[0] - g[1]) if horizontal else (pt[0] + shift[1] - g[0])) / along
                        if k_ < 0.05:
                            ok = False; why_end = f'end {pt}: bend too short'; break
                        f_new = (round(g[0] + k_ * d[0], 4), round(g[1] + k_ * d[1], 4))
                        if {id(p_) for p_ in one_each(in_pad(f_new, layer, net))} != {id(p_) for p_ in here} \
                                or any(not (p_["rect"][0] <= f_new[0] <= p_["rect"][2] and p_["rect"][1] <= f_new[1] <= p_["rect"][3]) for p_ in here):
                            ok = False; why_end = f'end {pt}: bend into or out of a pad'; break
                        new_pt[pt] = f_new
                        bends.append((j, g, f_new))
                    else:
                        ok = False
                    if not ok:
                        why_end = (f"end {pt}: {len(here)} pads, via {vi is not None}, {len(others)} pieces "
                                   f"({len(across)} across), other ends {[other_end(tracks[k], pt) if ends_at(tracks[k], pt) else 'mid' for k in others]}")
                        break
                if not ok:
                    WHY[key] = f"an end cannot follow: {terminals} {why_end}"; continue
                new_run = []
                for k in run:
                    a_, b_ = tracks[k][0:2], tracks[k][2:4]
                    na = new_pt.get(next((pt for pt in terminals if math.dist(pt, a_) < 1e-6), None), None) or move(a_)
                    nb = new_pt.get(next((pt for pt in terminals if math.dist(pt, b_) < 1e-6), None), None) or move(b_)
                    # the piece keeps its direction and some length
                    if math.dist(na, nb) < 0.05 or (nb[0] - na[0]) * (b_[0] - a_[0]) + (nb[1] - na[1]) * (b_[1] - a_[1]) <= 0:
                        ok = False; break
                    new_run.append((k, (*na, *nb, *tracks[k][4:])))
                if not ok:
                    WHY[key] = "a piece would turn round or vanish"; continue
                skip = set(run) | {j for j, _, _ in bends}
                rest = [o for m_, o in enumerate(tracks) if m_ not in skip]
                ok = all(legal(nt[0:2], nt[2:4], nt[5], layer, net, rest) for _, nt in new_run)
                ok = ok and all(legal(g, f_new, tracks[j][5], layer, net, rest) for j, g, f_new in bends)
                for vi, v2 in via_moves:
                    others_v = [v for k, v in enumerate(vias) if k != vi]
                    ok = ok and all(legal(v2, v2, VIA_DIAMETER, ly, net, rest) for ly in (TOP, BOT)) \
                        and all(math.dist(v2, v[0:2]) >= VIA_DIAMETER + 0.153 for v in others_v)
                if not ok:
                    WHY[key] = f"clearance {terminals}"; continue
                WHY.pop(key, None)
                for k, nt in new_run:
                    tracks[k] = nt
                for j, g, f_new in bends:
                    u = tracks[j]
                    tracks[j] = (*g, *f_new, *u[4:]) if math.dist(u[0:2], g) < 1e-6 else (*f_new, *g, *u[4:])
                for vi, v2 in via_moves:
                    vias[vi] = (*v2, *vias[vi][2:])
                done += 1
                break
        return tracks, done

    tracks, centred = centre_entries(tracks)
    if centred:
        log(f"  moved {centred} pad entries onto the pad's centre line")
    if __import__("os").environ.get("CLIMASENSE_CENTRE_DEBUG"):
        for (n_, pad_), why in sorted(WHY.items(), key=str):
            log(f"    left off centre: net {n_} {pad_}: {why}")

    # --- T-junctions ----------------------------------------------------------------
    # A track that ends on the middle of another track of its net is joined to it, but KiCad's
    # check can still call that end unconnected (the point lies on the other track only to within
    # rounding). Split the other track at that point, so both have an end there.
    ends = {}
    for t in tracks:
        for pt in (t[0:2], t[2:4]):
            ends.setdefault((t[4], t[6]), set()).add(pt)
    cut = []
    for t in tracks:
        x0, x1 = min(t[0], t[2]) - 1e-3, max(t[0], t[2]) + 1e-3
        y0, y1 = min(t[1], t[3]) - 1e-3, max(t[1], t[3]) + 1e-3
        inner = sorted((pt for pt in ends.get((t[4], t[6]), ()) if x0 <= pt[0] <= x1 and y0 <= pt[1] <= y1
                        and min(math.dist(pt, t[0:2]), math.dist(pt, t[2:4])) > 1e-3 and touches(pt, t[0:2], t[2:4])),
                       key=lambda pt: math.dist(pt, t[0:2]))
        chain = [t[0:2], *inner, t[2:4]]
        cut += [(*a, *b, *t[4:]) for a, b in zip(chain, chain[1:])]
    if len(cut) != len(tracks):
        log(f"  split {len(cut) - len(tracks)} tracks at T-junctions")
    tracks = [t for t in cut if math.dist(t[0:2], t[2:4]) > 1e-6]

    # Loops. Two ways between the same two points of a net on one layer: a pad's escape stub
    # that a wider track later ran alongside, for instance (2026-12-07, at J5's two supply pins:
    # the audit failed on it). Take out the thinnest piece of the ring that is not hand-drawn
    # (of equal ones the shortest); what then leads nowhere goes as a dead end.
    def break_loops(tracks):
        removed = 0
        while True:
            parent = {}

            def root(v):
                while parent.setdefault(v, v) != v:
                    parent[v] = parent[parent[v]]
                    v = parent[v]
                return v
            adj, ring = {}, None
            for i, t in enumerate(tracks):
                a, b = (t[4], t[6], round(t[0], 3), round(t[1], 3)), (t[4], t[6], round(t[2], 3), round(t[3], 3))
                if root(a) == root(b):
                    # the way from a to b through the tree built so far, and this piece
                    prev, todo = {a: None}, [a]
                    while todo and b not in prev:
                        v = todo.pop(0)
                        for w, k in adj.get(v, ()):
                            if w not in prev:
                                prev[w] = (v, k)
                                todo.append(w)
                    ring, v = [i], b
                    while prev.get(v):
                        v, k = prev[v]
                        ring.append(k)
                    break
                parent[root(a)] = root(b)
                adj.setdefault(a, []).append((b, i))
                adj.setdefault(b, []).append((a, i))
            if ring is None:
                return tracks, removed
            free = [k for k in ring if not drawn(tracks[k])]
            if not free:
                return tracks, removed                                # a ring drawn by hand stays
            k = min(free, key=lambda k: (tracks[k][5], math.dist(tracks[k][0:2], tracks[k][2:4])))
            if geo.get("debug"):
                log(f"    loop broken: {net_name[tracks[k][6]]} {tracks[k][0:4]}")
            tracks = tracks[:k] + tracks[k + 1:]
            removed += 1

    tracks, loops = break_loops(tracks)
    if loops:
        log(f"  broke {loops} loops")
        before = len(tracks), len(vias)
        held_t, held_v = [t for t in tracks if t[6] in skip_nets], [v for v in vias if v[2] in skip_nets]
        tracks, vias = prune([t for t in tracks if t[6] not in skip_nets], [v for v in vias if v[2] not in skip_nets])
        tracks, vias = tracks + held_t, vias + held_v
        log(f"  then removed {before[0] - len(tracks)} dead-end track segments and {before[1] - len(vias)} vias")

    # A piece of the router's that lies wholly inside a pad of its net joins nothing the pad's
    # copper does not join already: it goes. The pruning above keeps it when two things hold it
    # inside the pad (2026-12-07, Norman's review of C15: 0.05 mm bits left in C15.2 and U9.2 once
    # their ground was drawn by hand).
    def inside_pad(t):
        return any(q["net"] == t[6] and t[4] in q["layers"]
                   and all(q["rect"][0] + 0.05 <= e[0] <= q["rect"][2] - 0.05 and q["rect"][1] + 0.05 <= e[1] <= q["rect"][3] - 0.05
                           for e in (t[0:2], t[2:4])) for q in pads)
    swallowed = [t for t in tracks if not drawn(t) and inside_pad(t)]
    if swallowed:
        tracks = [t for t in tracks if t not in swallowed]
        log(f"  removed {len(swallowed)} track pieces lying wholly inside a pad of their net")

    t_tidy = time.time()

    # --- ground stitching vias ---------------------------------------------------
    # Added last, so they never take a route's place. One via per cell of a grid over the pours
    # (geo["stitch_pitch"], 5 mm): at the cell's grid point if a via fits there, otherwise at a
    # point of a finer grid in that cell where one fits (geo["stitch_subgrid"]: one pitch or
    # several, the coarsest tried first, on each the points nearest the grid point first). So the
    # vias stand on as coarse a grid as the copper allows, and a crowded board gets about the
    # same number per area as an empty one. Before
    # 2026-11-23 only the grid points themselves were tried: 21 of 98 took a via, nearly half of
    # them in the empty area left of the FPC slot.
    # A via fits where it is inside both pours, clear of the board edge, slots and keep-outs (the
    # grid's hard blocks, which include the antenna and the USB connector's shell), keeps the
    # board's clearance to every other net's copper, keeps the drill spacing to every via, stays
    # 0.5 mm from every pad (paste and hand soldering), stands where the estimate of the pours
    # (ground_pockets) has copper on both layers, at least one of the two pieces joined to the
    # bulk of the ground (a via in a pocket that tracks close off on both layers would hang in
    # the air: three of the first 48 did), keeps geo["stitch_clear"] (2 mm) from every
    # other ground via, so that none stands in a pair with a pad's via, and, off its grid point,
    # keeps geo["stitch_apart"] (3.5 mm) from every other stitching via.
    # geo["stitch_extra"] (x0, y0, x1, y1, pitch) adds rows of candidates tried like grid points;
    # the board uses none any more.
    # geo["stitch_under"] (a rectangle, the area under the ESP32 module between its pad rows)
    # lets stitching vias stand there too. The router keeps tracks and its own vias out of that
    # area; a ground via in the ground pour is another matter. The top layer there is pour
    # throughout, so only the bottom layer's piece is looked at.
    # geo["stitch_prefer"] lists spots that are tried first for the cell they lie in when that
    # cell's own grid point is blocked, before the nearest free spot is looked for.
    stitch = []
    if geo.get("stitch_pitch"):
        p = geo["stitch_pitch"]
        sub = geo.get("stitch_subgrid")
        clear, apart = geo.get("stitch_clear", 0.0), geo.get("stitch_apart", 0.0)
        under = geo.get("stitch_under")
        # room for the pour all round the via: its 0.2 mm clearance plus a ring of at least
        # 0.25 mm, or the via stands alone in a gap of the pour (KiCad then reports it dangling)
        need_track = 0.45 + VIA_DIAMETER / 2
        spacing = max(R.via_spacing, VIA_DIAMETER + 0.153)
        other_tracks = [t for t in tracks + kept_tracks if t[6] != gnd]
        routed_vias = list(vias) + list(kept_vias)
        ground_vias = [v for v in routed_vias if v[2] == gnd]
        pour, pour_group, bulk, pour_parent = ground_pockets(detail=True)

        def in_bulk(piece):
            return bool(piece) and (bulk is None or pour_group(piece - 1) == bulk)

        def fits(x, y, off_grid=False):
            if not (pour_x0 + 0.5 <= x <= pour_x1 - 0.5 and 0.5 <= y <= H - 0.5):
                return False
            # not under a silk label, not right next to a test pad (geo["stitch_avoid"])
            if any(ax0 - VIA_DIAMETER / 2 < x < ax1 + VIA_DIAMETER / 2 and ay0 - VIA_DIAMETER / 2 < y < ay1 + VIA_DIAMETER / 2
                   for ax0, ay0, ax1, ay1 in geo.get("stitch_avoid", ())):
                return False
            idx = R.cell(x, y)
            under_module = bool(under) and under[0] <= x <= under[2] and under[1] <= y <= under[3]
            if not under_module and (R.hard["via"][TOP][idx] != FREE or R.hard["via"][BOT][idx] != FREE):
                return False
            if any(point_seg((x, y), t[0:2], t[2:4]) < need_track + t[5] / 2 for t in other_tracks):
                return False
            top, bottom = pour[TOP][idx], pour[BOT][idx]
            if under_module:
                if not bottom:
                    return False
            elif not (top and bottom) or not (in_bulk(top) or in_bulk(bottom)):
                return False
            if any(math.hypot(x - v[0], y - v[1]) < spacing for v in routed_vias + stitch):
                return False
            if clear and any(math.hypot(x - v[0], y - v[1]) < clear for v in ground_vias + stitch):
                return False
            if off_grid and apart and any(math.hypot(x - v[0], y - v[1]) < apart for v in stitch):
                return False
            if any(max(q["rect"][0] - x, 0, x - q["rect"][2]) ** 2 + max(q["rect"][1] - y, 0, y - q["rect"][3]) ** 2
                   < (VIA_DIAMETER / 2 + 0.5) ** 2 for q in pads):
                return False
            return True

        def place(x, y):
            stitch.append((x, y, gnd))
            if bulk is not None:                             # the via joins both layers' pieces to the bulk
                idx = R.cell(x, y)
                for piece in (pour[TOP][idx], pour[BOT][idx]):
                    if piece and pour_group(piece - 1) != bulk:
                        pour_parent[pour_group(piece - 1)] = bulk

        cells = []
        x = pour_x0 + 0.6
        while x <= pour_x1 - 0.6:
            y = 1.0
            while y <= H - 1.0:
                cells.append((round(x, 2), round(y, 2)))
                y += p
            x += p
        extra = []
        for x0, y0, x1, y1, pitch in geo.get("stitch_extra", ()):
            nx_, ny_ = int((x1 - x0) / pitch + 1e-6), int((y1 - y0) / pitch + 1e-6)
            extra += [(round(x0 + i * pitch, 2), round(y0 + j * pitch, 2)) for i in range(nx_ + 1) for j in range(ny_ + 1)]
        empty = []
        for x, y in cells:                                   # first every cell's own grid point
            if fits(x, y):
                place(x, y)
            else:
                empty.append((x, y))
        on_grid = len(stitch)
        for x, y in extra:
            if fits(x, y):
                place(x, y)
        in_rows = len(stitch) - on_grid
        if sub:
            # then, for the cells left empty, the points of the finer grids in the cell: the
            # coarsest grid first, on each the points nearest the cell's own grid point first
            offsets, seen = [], {(0.0, 0.0)}
            for pitch in (sub if isinstance(sub, (tuple, list)) else (sub,)):
                half = int(p / 2 / pitch + 1e-6)
                level = sorted({(round(i * pitch, 4), round(j * pitch, 4)) for i in range(-half, half + 1) for j in range(-half, half + 1)} - seen,
                               key=lambda o: (round(math.hypot(*o), 4), o[1], o[0]))
                offsets += level
                seen.update(level)
            prefer = geo.get("stitch_prefer", ())
            for x, y in empty:
                for u, v in ([q for q in prefer if abs(q[0] - x) <= p / 2 and abs(q[1] - y) <= p / 2]
                             + [(round(x + dx, 3), round(y + dy, 3)) for dx, dy in offsets]):
                    if fits(u, v, off_grid=True):
                        place(u, v)
                        break
        vias = list(vias) + stitch
        geo["stitched"] = [(x, y) for x, y, _ in stitch]
        beside = len(stitch) - on_grid - in_rows
        log(f"  {len(stitch)} ground stitching vias ({on_grid} on the {p:g} mm grid, {beside} beside a blocked grid point, "
            f"{in_rows} in extra rows; {len(cells) - on_grid - beside} of {len(cells)} cells without one)")

    # --- hand the result to KiCad ---------------------------------------------
    def P(x, y):
        return VECTOR2I(FromMM(ox + x), FromMM(oy + y))

    kicad_net = {name: board.FindNet(name) for name in net_id}
    # A piece that lies on another of the same ends, width, layer and net is written once (2026-12-24, review
    # finding F31): the router's way along a hand-drawn piece, or one split at a grid point, left up to five.
    written = set()

    def twin(a, b, layer, w, net):
        key = (layer, w, net, frozenset(((a.x, a.y), (b.x, b.y))))
        if key in written:
            return True
        written.add(key)
        return False
    for x1, y1, x2, y2, layer, width, net, (sx, sy, ex_, ey_, w) in kept_tracks:     # exactly as they were
        if twin(VECTOR2I(sx, sy), VECTOR2I(ex_, ey_), layer, w, net):
            continue
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(VECTOR2I(sx, sy))
        t.SetEnd(VECTOR2I(ex_, ey_))
        t.SetWidth(w)
        t.SetLayer(pcbnew.F_Cu if layer == TOP else pcbnew.B_Cu)
        t.SetNet(kicad_net[net_name[net]])
        board.Add(t)
    for x, y, net, (px, py) in kept_vias:
        v = pcbnew.PCB_VIA(board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetPosition(VECTOR2I(px, py))
        v.SetDrill(FromMM(VIA_DRILL))
        try:
            v.SetWidth(pcbnew.F_Cu, FromMM(VIA_DIAMETER))
        except TypeError:
            v.SetWidth(FromMM(VIA_DIAMETER))
        v.SetNet(kicad_net[net_name[net]])
        board.Add(v)
    for x1, y1, x2, y2, layer, width, net in tracks:
        if twin(P(x1, y1), P(x2, y2), layer, FromMM(width), net):
            continue
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(x1, y1))
        t.SetEnd(P(x2, y2))
        t.SetWidth(FromMM(width))
        t.SetLayer(pcbnew.F_Cu if layer == TOP else pcbnew.B_Cu)
        t.SetNet(kicad_net[net_name[net]])
        board.Add(t)
    for x, y, net in vias:
        v = pcbnew.PCB_VIA(board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetPosition(P(x, y))
        v.SetDrill(FromMM(VIA_DRILL))
        try:
            v.SetWidth(pcbnew.F_Cu, FromMM(VIA_DIAMETER))
        except TypeError:
            v.SetWidth(FromMM(VIA_DIAMETER))
        v.SetNet(kicad_net[net_name[net]])
        board.Add(v)

    # --- ground pours on the main part, keep-out at the antenna ----------------
    def zone(pts, layer=None, net=None, name=""):
        z = pcbnew.ZONE(board)
        z.SetZoneName(name)
        outline = z.Outline()
        outline.NewOutline()
        for x, y in pts:
            outline.Append(FromMM(ox + x), FromMM(oy + y))
        if net is None:
            z.SetIsRuleArea(True)
            z.SetLayerSet(pcbnew.LSET.AllCuMask())
            z.SetDoNotAllowZoneFills(True)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
        else:
            z.SetLayer(layer)
            z.SetNet(net)
            z.SetLocalClearance(FromMM(0.2))
            z.SetMinThickness(FromMM(0.2))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            z.SetThermalReliefGap(FromMM(0.25))
            z.SetThermalReliefSpokeWidth(FromMM(0.3))
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        board.Add(z)
        return z

    ax = geo["antenna_x"]
    zone([(0, 0), (ax, 0), (ax, H), (0, H)], name="Antenna keep-out")
    # The rule area leaves pads and footprints allowed, since U4 itself and the mounting holes H1 and H2 lie in
    # it. No copper pad may (2026-12-24, F34): checked here.
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            copper = pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH and (pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu))
            if copper and pcbnew.ToMM(pad.GetBoundingBox().GetLeft()) - origin[0] < ax:
                raise SystemExit(f"{fp.GetReference()}.{pad.GetNumber()} lies in the antenna's copper-free area (x below {ax} mm)")
    for x0, y0, x1, y1, *name in geo.get("copper_free_top", ()):      # an area may carry its own name
        z = zone([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], name=name[0] if name else "No copper under the inductor")
        top_only = pcbnew.LSET()
        top_only.AddLayer(pcbnew.F_Cu)
        z.SetLayerSet(top_only)
    px0, px1 = ax + 0.2, geo.get("pour_x1", bx0 - 0.1)
    # geo["pour_edge"]: how far the pours stay from the two long edges (the edges the assembly
    # rails are attached to; a V-cut there wants copper well back from its line)
    pe = geo.get("pour_edge", 0.0)
    for layer, label in ((pcbnew.F_Cu, "GND top"), (pcbnew.B_Cu, "GND bottom")):
        zone([(px0, pe), (px1, pe), (px1, H - pe), (px0, H - pe)], layer=layer, net=kicad_net["GND"], name=label)
    # Pads at the end of a tight row can only get one thermal spoke; join those solidly.
    for fp in board.GetFootprints():
        if fp.GetReference() in geo["solid_pour_pads"]:
            for pad in fp.Pads():
                if pad.GetNetname() == "GND":
                    pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        # geo["no_pour_pads"]: parts whose ground pads are not joined to the pours at all. The pour
        # keeps its clearance from them as from any other net's pad, so each stays an island of
        # copper whose own edge sets what is solderable (a copper-defined land); ground reaches
        # them by tracks only: hand-drawn ones (U10) or the router's track to a via (the small
        # parts of GROUND_OFF_POUR in gen_pcb.py).
        if fp.GetReference() in geo.get("no_pour_pads", ()):
            for pad in fp.Pads():
                if pad.GetNetname() == "GND":
                    pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)
        # A small two-terminal part's ground land (0402, 0603) joins the pour with 0.2 mm spokes, as
        # wide as its track to a via and as the signal track on its other land (B19, see "thin" above).
        small = fp.Pads()
        if len(small) == 2 and all(pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
                                   and max(mm(pad.GetSize(pcbnew.F_Cu).x), mm(pad.GetSize(pcbnew.F_Cu).y)) <= 1.0 + 1e-6
                                   for pad in small):
            for pad in small:
                if pad.GetNetname() == "GND":
                    pad.SetLocalThermalSpokeWidthOverride(FromMM(W_SIG))
    # The pours are filled afterwards by kicad-cli (see gen_pcb.py): its fill respects the
    # board edge and unplated holes, which the fill available to scripts here does not.

    t_end = time.time()
    geo.setdefault("timing", {}).update(route_setup=t_setup - t0, routing=t_routed - t_setup, tidy_up=t_tidy - t_routed,
                                        stitching_and_output=t_end - t_tidy)
    log(f"  {len(tracks) + len(kept_tracks)} track segments, {len(vias) + len(kept_vias)} vias, {t_end - t0:.0f} s in total "
        f"(set-up {t_setup - t0:.1f} s, routing {t_routed - t_setup:.1f} s, tidy-up {t_tidy - t_routed:.1f} s, "
        f"stitching and output {t_end - t_tidy:.1f} s)")
    for e in best["failures"]:
        log(f"  NOT ROUTED  {describe(e)}")
    return best["failures"]
