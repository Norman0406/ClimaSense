#!/usr/bin/env python3
"""Generate the ClimaSense project footprints.

Writes hardware/rev-2.0/lib/climasense.pretty/*.kicad_mod and hardware/rev-2.0/fp-lib-table.
Every dimension below is taken from the manufacturer's land-pattern drawing
named next to it; see docs/hardware/footprints.md for the references.

Coordinates are KiCad footprint coordinates: millimetres, origin at the part
centre, x to the right, y DOWN, seen from the top of the board.

Usage:  python hardware/rev-2.0/tools/gen_footprints.py
"""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kisch import S, Sym, dump, uid  # noqa: E402

HW = Path(__file__).resolve().parent.parent
PRETTY = HW / "lib" / "climasense.pretty"
# 3D models written by gen_models.py; KiCad has none for these parts
MODELS = "${KIPRJMOD}/lib/climasense.3dshapes"
KICAD_CLI = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli") or r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
FP_VERSION = 20260206

SILK_W, FAB_W, CRTYD_W = 0.12, 0.1, 0.05

# Paste for one stencil (second pre-order check, 2026-12-08). JLCPCB cuts one stencil for the whole board
# and publishes no thickness; the order's remark asks for 0.10 mm (its thinnest free foil) and for the
# leadless parts' apertures exactly as our paste layer. The makers do not agree on a thickness: Sensirion
# recommends 125 to 150 um for the SGP41 (datasheet 1.0, 5.3), TI's DRV0006A stencil example is "based on
# 0.125 mm thick stencil", TDK prints the ICS-43434 with 3 mils, about 75 um (AN-100 1.5), Bosch asks for
# at least 60 um and no overprint (BMP5xy handling HS000, 3.2). What a joint gets is the paste's volume,
# area times thickness, so where a maker names a thickness other than 0.10 mm its apertures are scaled in
# area by that thickness over 0.10 (JLCPCB's assembly capabilities: "each component type receives the
# appropriate solder paste volume"). At 0.12 mm, should JLCPCB cut that, the SGP41 gets 150 um's volume
# (the top of Sensirion's range) and the microphone 90 um's.
STENCIL = 0.10

# Solder mask round the lands of the parts whose terminals lie flat under them, and round the display
# connector's contact lands (2026-12-12, Norman: "Yes, check them", after the chip parts, U3, U1, Q1 and D1
# had got theirs that day). The order's remark tells JLCPCB not to modify the mask openings, so it does
# not add the 0.05 mm a side it adds by itself on a two-layer board. An opening drawn at the land's own
# size then lies on the land along one edge as soon as the mask is printed a little off, and a part
# without leads can stand on that edge (the BMP580 of revision 1.0, at the BMP581 below). None of these
# parts' makers gives a mask opening (TDK and Vishay: at their footprints; Kinghelm: drawing 8.01A0-C
# revision L, lands only). So they get JLCPCB's own 0.05 mm, drawn. gen_pcb.py does the same for the SHT45
# and the two inductors, on KiCad's footprints (PART_MASK there), and says which parts keep the land's size.
JLC_MASK = 0.05


def grow_to_area(w, h, gain, r=0.0):
    """The margin a by which a w x h rectangle with corner radius r (the margin rounds it to r + a)
    grows or shrinks to gain times its area."""
    def area(a):
        return (w + 2 * a) * (h + 2 * a) - (4 - math.pi) * max(r + a, 0) ** 2
    target, lo, hi = gain * area(0), -min(w, h) / 2 + 1e-6, min(w, h)
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if area(mid) < target else (lo, mid)
    return round((lo + hi) / 2, 4)


class Footprint:
    def __init__(self, name: str, descr: str, tags: str, ref_at, value_at, attr=("smd",)):
        self.name = name
        self._n = 0
        self.items: list = []
        self.pad_numbers: list[str] = []
        self.head = [
            Sym("footprint"), name, S("version", FP_VERSION), S("generator", "climasense_gen"),
            S("generator_version", "10.0"), S("layer", "F.Cu"), S("descr", descr), S("tags", tags),
            self._prop("Reference", "REF**", ref_at, "F.SilkS"),
            self._prop("Value", name, value_at, "F.Fab"),
            self._prop("Datasheet", "", (0, 0), "F.Fab", hide=True),
            self._prop("Description", "", (0, 0), "F.Fab", hide=True),
            S("attr", *[Sym(a) for a in attr]),
            S("duplicate_pad_numbers_are_jumpers", Sym("no")),
        ]
        self.tail: list = []

    def _uid(self):
        self._n += 1
        return uid(f"fp/{self.name}/{self._n}")

    @staticmethod
    def _font(size=1.0, thickness=0.15, width=None):
        # KiCad writes a font's size as height, then width
        return S("effects", S("font", S("size", size, width or size), S("thickness", thickness)))

    def _prop(self, key, value, at, layer, hide=False):
        p = S("property", key, value, S("at", at[0], at[1], at[2] if len(at) > 2 else 0),
              S("unlocked", Sym("yes")), S("layer", layer))
        if hide:
            p.append(S("hide", Sym("yes")))
        p += [S("uuid", self._uid()), self._font()]
        return p

    # -- graphics ---------------------------------------------------------
    def line(self, a, b, layer, width):
        self.items.append(S("fp_line", S("start", *a), S("end", *b),
                            S("stroke", S("width", width), S("type", Sym("solid"))),
                            S("layer", layer), S("uuid", self._uid())))

    def polyline(self, pts, layer, width, closed=False):
        pts = list(pts) + ([pts[0]] if closed else [])
        for a, b in zip(pts, pts[1:]):
            self.line(a, b, layer, width)

    def rect(self, x1, y1, x2, y2, layer, width):
        self.polyline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], layer, width, closed=True)

    def poly(self, pts, layer):
        self.items.append(S("fp_poly", S("pts", *[S("xy", *p) for p in pts]),
                            S("stroke", S("width", SILK_W), S("type", Sym("solid"))),
                            S("fill", Sym("yes")), S("layer", layer), S("uuid", self._uid())))

    def text(self, s, at, layer, size=1.0, thickness=0.15, justify=None, angle=0, width=None):
        font = self._font(size, thickness, width)
        if justify:
            font.append(S("justify", Sym(justify)))
        self.items.append(S("fp_text", Sym("user"), s, S("at", at[0], at[1], angle), S("unlocked", Sym("yes")),
                            S("layer", layer), S("uuid", self._uid()), font))

    def pin1_triangle(self, x, y):
        """Small filled silkscreen triangle pointing right, tip at x,y."""
        self.poly([(x, y), (x - 0.4, y - 0.3), (x - 0.4, y + 0.3)], "F.SilkS")

    def body(self, w, h, chamfer=0.0):
        """Fabrication-layer outline with an optional pin-1 chamfer (top left) and the reference text."""
        x, y = w / 2, h / 2
        pts = [(-x + chamfer, -y), (x, -y), (x, y), (-x, y), (-x, -y + chamfer)]
        self.polyline(pts, "F.Fab", FAB_W, closed=True)
        self.text("${REFERENCE}", (0, 0), "F.Fab", size=min(1.0, round(w / 4, 2)), thickness=min(0.15, round(w / 26, 2)))

    def courtyard(self, x, y):
        self.rect(-x, -y, x, y, "F.CrtYd", CRTYD_W)

    # -- pads -------------------------------------------------------------
    def pad(self, number, x, y, w, h, paste=True, chamfer_top_left=0.0, heatsink=False, mask=True, mask_margin=0.0,
            corner_r=0.0, paste_margin=0.0):
        self.pad_numbers.append(str(number))
        layers = ["F.Cu"] + (["F.Mask"] if mask else []) + (["F.Paste"] if paste else [])
        shape = "roundrect" if chamfer_top_left or corner_r else "rect"
        p = S("pad", str(number), Sym("smd"), Sym(shape), S("at", x, y), S("size", w, h))
        if heatsink:
            p.append(S("property", Sym("pad_prop_heatsink")))
        p.append(S("layers", *layers))
        if mask_margin:
            p.append(S("solder_mask_margin", mask_margin))
        if paste_margin:
            assert paste and paste_margin <= mask_margin, "paste must stay inside the land's mask opening"
            p.append(S("solder_paste_margin", paste_margin))
        if chamfer_top_left:
            p += [S("roundrect_rratio", round(corner_r / min(w, h), 6)),
                  S("chamfer_ratio", round(chamfer_top_left / min(w, h), 6)), S("chamfer", Sym("top_left"))]
        elif corner_r:
            p.append(S("roundrect_rratio", round(corner_r / min(w, h), 6)))
        p.append(S("uuid", self._uid()))
        self.items.append(p)

    def hole(self, number, x, y, pad, drill):
        """Plated through hole with a round pad on both sides."""
        self.pad_numbers.append(str(number))
        self.items.append(S("pad", str(number), Sym("thru_hole"), Sym("circle"), S("at", x, y), S("size", pad, pad),
                            S("drill", drill), S("layers", "*.Cu", "*.Mask"),
                            S("remove_unused_layers", Sym("no")), S("uuid", self._uid())))

    def slot(self, number, x, y, pad_w, pad_h, drill_w, drill_h):
        """Plated slot with an oval pad on both sides (a shell's leg)."""
        self.pad_numbers.append(str(number))
        self.items.append(S("pad", str(number), Sym("thru_hole"), Sym("oval"), S("at", x, y), S("size", pad_w, pad_h),
                            S("drill", Sym("oval"), drill_w, drill_h), S("property", Sym("pad_prop_mechanical")),
                            S("layers", "*.Cu", "*.Mask"), S("remove_unused_layers", Sym("no")), S("uuid", self._uid())))

    def npth(self, x, y, drill):
        """Unplated hole (no copper), e.g. for a part's locating pegs."""
        self.items.append(S("pad", "", Sym("np_thru_hole"), Sym("circle"), S("at", x, y), S("size", drill, drill),
                            S("drill", drill), S("layers", "*.Cu", "*.Mask"), S("uuid", self._uid())))

    def round_pad(self, number, x, y, d):
        """Round SMD pad on the top side (a test or probe pad)."""
        self.pad_numbers.append(str(number))
        self.items.append(S("pad", str(number), Sym("smd"), Sym("circle"), S("at", x, y), S("size", d, d),
                            S("layers", "F.Cu", "F.Mask"), S("uuid", self._uid())))

    def paste(self, x, y, w, h, corner_r=0.0, chamfer_top_left=0.0):
        """Stencil aperture without copper (used under exposed pads)."""
        p = S("pad", "", Sym("smd"), Sym("roundrect" if corner_r or chamfer_top_left else "rect"), S("at", x, y),
              S("size", w, h), S("layers", "F.Paste"))
        if corner_r or chamfer_top_left:
            p.append(S("roundrect_rratio", round(corner_r / min(w, h), 6)))
        if chamfer_top_left:
            p += [S("chamfer_ratio", round(chamfer_top_left / min(w, h), 6)), S("chamfer", Sym("top_left"))]
        p.append(S("uuid", self._uid()))
        self.items.append(p)

    def mask(self, x, y, w, h):
        """Solder mask opening without copper (one window over several lands)."""
        self.items.append(S("pad", "", Sym("smd"), Sym("rect"), S("at", x, y), S("size", w, h),
                            S("layers", "F.Mask"), S("uuid", self._uid())))

    def keepout(self, name, pts, layers="*.Cu"):
        self.items.append(S(
            "zone", S("layers", layers), S("uuid", self._uid()), S("name", name),
            S("hatch", Sym("full"), 0.5), S("connect_pads", S("clearance", 0)), S("min_thickness", 0.25),
            S("keepout", S("tracks", Sym("not_allowed")), S("vias", Sym("not_allowed")),
              S("pads", Sym("not_allowed")), S("copperpour", Sym("not_allowed")), S("footprints", Sym("allowed"))),
            S("placement", S("enabled", Sym("no")), S("sheetname", "")),
            S("fill", S("thermal_gap", 0.5), S("thermal_bridge_width", 0.5), S("island_removal_mode", 0)),
            S("polygon", S("pts", *[S("xy", *p) for p in pts]))))

    def model(self, path):
        self.tail.append(S("model", path, S("offset", S("xyz", 0, 0, 0)), S("scale", S("xyz", 1, 1, 1)),
                           S("rotate", S("xyz", 0, 0, 0))))

    def write(self):
        node = [*self.head, *self.items, S("embedded_fonts", Sym("no")), *self.tail]
        (PRETTY / f"{self.name}.kicad_mod").write_text(dump(node) + "\n", encoding="utf-8", newline="\n")


# --------------------------------------------------------------------------
# ESP32-C6-WROOM-1
# Espressif "ESP32-C6-WROOM-1 & WROOM-1U Datasheet" v1.4, Figure 11-1.
# --------------------------------------------------------------------------
def esp32_c6_wroom_1() -> Footprint:
    W, H = 18.0, 25.5                 # module outline
    PAD_W, PAD_H, PITCH = 1.5, 0.9, 1.27
    COL_X = 17.5 / 2                  # pad columns are 17.5 mm apart, so pads overhang the edge by 0.5 mm
    Y_PAD1 = -H / 2 + 7.49            # pad 1 centre is 7.49 mm below the top edge
    ANT = 6.0                         # antenna area: top 6 mm
    EP = 3.3                          # ground pad 3.3 x 3.3 mm over all,
    EP_SQUARE, EP_GAP = 0.8, 0.45     # made of 3 x 3 squares of 0.8 mm with 0.45 mm gaps
    EP_X = -W / 2 + 7.495             # 7.495 mm from the left module edge
    EP_Y = H / 2 - 12.29              # 12.29 mm above the bottom module edge

    fp = Footprint(
        "ESP32-C6-WROOM-1",
        "Espressif ESP32-C6-WROOM-1, Wi-Fi 6 / Bluetooth 5 LE / 802.15.4 module, 18x25.5 mm, PCB antenna "
        "(https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf, figure 11-1)",
        "ESP32 ESP32-C6 WiFi BLE Thread Zigbee module",
        ref_at=(-10.6, 11.2, 90), value_at=(0, 14.6))

    for i in range(14):
        fp.pad(1 + i, -COL_X, round(Y_PAD1 + i * PITCH, 4), PAD_W, PAD_H)
        fp.pad(28 - i, COL_X, round(Y_PAD1 + i * PITCH, 4), PAD_W, PAD_H)
    assert abs((Y_PAD1 + 13 * PITCH) - (H / 2 - 1.5)) < 1e-6  # pad 14 sits 1.5 mm above the bottom edge

    # Ground pad, exactly as figure 11-1 and Espressif's own KiCad footprint draw it: nine
    # copper squares of 0.8 mm with 0.45 mm gaps (3.3 mm over all), each with its own solder
    # mask opening and paste. The figure's twelve thermal vias sit in the gaps between the
    # squares and join them; they are placed by the board generator (route_board.py).
    assert abs(3 * EP_SQUARE + 2 * EP_GAP - EP) < 1e-9
    for ix in (-1, 0, 1):
        for iy in (-1, 0, 1):
            fp.pad(29, round(EP_X + ix * (EP_SQUARE + EP_GAP), 4), round(EP_Y + iy * (EP_SQUARE + EP_GAP), 4),
                   EP_SQUARE, EP_SQUARE, heatsink=True)

    fp.body(W, H)
    fp.line((-W / 2, -H / 2 + ANT), (W / 2, -H / 2 + ANT), "F.Fab", FAB_W)

    # silkscreen: around the antenna end and the bottom end, clear of the pads
    s = 0.12
    top, bot, edge = -H / 2 - s, H / 2 + s, W / 2 + s
    y_stop_top = Y_PAD1 - PAD_H / 2 - 0.3
    y_stop_bot = H / 2 - 1.5 + PAD_H / 2 + 0.3
    fp.polyline([(-edge, y_stop_top), (-edge, top), (edge, top), (edge, y_stop_top)], "F.SilkS", SILK_W)
    fp.polyline([(-edge, y_stop_bot), (-edge, bot), (edge, bot), (edge, y_stop_bot)], "F.SilkS", SILK_W)
    fp.pin1_triangle(-COL_X - PAD_W / 2 - 0.3, Y_PAD1)

    fp.courtyard(COL_X + PAD_W / 2 + 0.25, H / 2 + 0.25)

    # antenna: no copper on any layer underneath
    ant = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, -H / 2 + ANT), (-W / 2, -H / 2 + ANT)]
    fp.polyline(ant, "Cmts.User", 0.1, closed=True)
    fp.text("Antenna - no copper", (0, -H / 2 + ANT / 2), "Cmts.User")
    fp.keepout("Antenna keep-out", ant)

    # same 18 x 25.5 mm outline as the S3 module; used as a visual stand-in only
    fp.model("${KICAD10_3DMODEL_DIR}/RF_Module.3dshapes/ESP32-S3-WROOM-1.step")
    return fp


# --------------------------------------------------------------------------
# Sensirion SGP41, DFN-6 2.44 x 2.44 mm
# Sensirion "SGP41 Datasheet" v1.0, Figure 18 (land pattern), Figure 17 (package).
# --------------------------------------------------------------------------
def sgp41() -> Footprint:
    BODY = 2.44
    PAD_W, PAD_H, PITCH = 0.55, 0.4, 0.8
    X = 2.3 / 2                       # pad CENTRES are 2.3 mm apart (figure 18); pads reach 0.2 mm past the package
    EP_W, EP_H, EP_CHAMFER = 1.25, 1.7, 0.3
    # The centre land's aperture: 0.1 mm inside the land all round (1.05 x 1.5), its top left corner cut
    # parallel to the land's chamfer, as figure 18 hatches it (a plain rectangle until 2026-12-08, whose
    # corner lay 0.07 mm outside the land's chamfer; second pre-order check). The chamfer's leg shrinks
    # with the inset: 0.3 - 0.1 x (2 - sqrt 2) = 0.24 (the figure, read at 436 px/mm: 0.26 to 0.27).
    # Figure 18's apertures are for Sensirion's recommended 125 to 150 um; on the order's 0.10 mm stencil
    # each is 1.25 times its area (STENCIL above): the pins' grow by 0.027 mm a side (0.604 x 0.455, inside
    # their 0.05 mm mask margin), the centre's comes 0.026 mm inside the land instead of 0.1, its chamfer
    # still parallel to the land's.
    GAIN = 0.125 / STENCIL

    def ep_paste(inset):              # the centre land shrunk by inset all round: w, h, chamfer leg, area
        w, h, c = EP_W - 2 * inset, EP_H - 2 * inset, EP_CHAMFER - inset * (2 - 2 ** 0.5)
        return w, h, c, w * h - c * c / 2
    lo, hi = 0.0, 0.1                 # figure 18: inset 0.1
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if ep_paste(mid)[3] < GAIN * ep_paste(0.1)[3] else (mid, hi)
    PASTE_INSET = round((lo + hi) / 2, 4)
    PASTE_W, PASTE_H, PASTE_CHAMFER, _ = ep_paste(PASTE_INSET)
    PIN_PASTE = grow_to_area(PAD_W, PAD_H, GAIN)
    # Solder mask: Sensirion recommends lands not defined by the mask (SGP41 datasheet 1.0, figure 18;
    # SGPxx handling and assembly instructions 1.2). The board's own openings are the land's size, where any
    # offset of the mask lays it on the land; 0.05 mm round each land since 2026-12-07 (second pre-order
    # check), with the order's remark that JLCPCB leaves the openings as drawn (it widens them by 0.05 mm on
    # two-layer boards otherwise). Dams: 0.3 mm between pins, 0.15 mm between a pin and the centre pad.
    MASK = 0.05
    assert abs(ep_paste(PASTE_INSET)[3] / ep_paste(0.1)[3] - GAIN) < 0.005 and 0 < PASTE_INSET < 0.1
    assert 0 < PIN_PASTE < MASK
    assert (X - PAD_W / 2 - PIN_PASTE) - PASTE_W / 2 > 0.2    # paste of a pin and of the centre stay apart

    fp = Footprint(
        "Sensirion_DFN-6-1EP_2.44x2.44mm_P0.8mm_EP1.25x1.7mm",
        "Sensirion SGP41 / SGP40, DFN, 6 pin, 0.8 mm pitch, exposed pad "
        "(https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf, figure 18)",
        "Sensirion SGP41 SGP40 DFN NoLead gas sensor",
        ref_at=(0, -2.3), value_at=(0, 2.3))

    for i in range(3):                # 1-3 down the left side, 4-6 up the right side
        fp.pad(1 + i, -X, (i - 1) * PITCH, PAD_W, PAD_H, mask_margin=MASK, paste_margin=PIN_PASTE)
        fp.pad(6 - i, X, (i - 1) * PITCH, PAD_W, PAD_H, mask_margin=MASK, paste_margin=PIN_PASTE)
    fp.pad(7, 0, 0, EP_W, EP_H, paste=False, chamfer_top_left=EP_CHAMFER, mask_margin=MASK)
    assert (X - PAD_W / 2) - EP_W / 2 - 2 * MASK >= 0.1   # JLCPCB's smallest mask dam (green, 1 oz)
    assert (X - PAD_W / 2) - EP_W / 2 >= 0.2   # side pads must clear the centre pad
    fp.paste(0, 0, round(PASTE_W, 4), round(PASTE_H, 4), chamfer_top_left=PASTE_CHAMFER)

    fp.body(BODY, BODY, chamfer=0.6)
    y = BODY / 2 + 0.11
    fp.line((-BODY / 2, -y), (BODY / 2, -y), "F.SilkS", SILK_W)
    fp.line((-BODY / 2, y), (BODY / 2, y), "F.SilkS", SILK_W)
    # The pin-1 mark's tip 0.29 mm from pin 1's land (0.30 until 2026-12-12): on the board C11's land lies
    # 0.15 mm left of the mark, and since that land's solder mask opens 0.05 mm round it (CHIP_MASK in
    # gen_pcb.py) the mark stood 0.148 mm from the opening, so that gen_pcb.py moved it by 0.003 mm and the
    # board's footprint no longer matched this one. Here it keeps JLCPCB's 0.15 mm from both openings
    # (0.158 mm from C11's, 0.163 from pin 1's).
    fp.pin1_triangle(-X - PAD_W / 2 - 0.29, -PITCH)
    fp.courtyard(X + PAD_W / 2 + 0.25, BODY / 2 + 0.25)
    fp.model(f"{MODELS}/Sensirion_SGP41.wrl")
    return fp


# --------------------------------------------------------------------------
# Bosch BMP581, LGA-10 2 x 2 mm (revision 1.0's BMP580 has the same package, pad drawing and pin table)
# Bosch "BST-BMP580-DS004-02", Figure 25 (bottom view): positions and the package's
# pads (0.25 x 0.275). The figure is a BOTTOM view; positions below are mirrored into
# the top view. Land size: Bosch "BST-BMP5xy-HS000-00" (handling, soldering and
# mounting, July 2021), section 3.2: "a land pattern with a size of footprint +25 um
# on each side" and "at least 200 um distance between the pads". Revision 1.0 used the
# package pads as lands, as the datasheet's section 8.2 says; on board 2 its BMP580 did
# not answer at all (2026-11-30). JLCPCB's own footprint has 0.30 x 0.30.
# --------------------------------------------------------------------------
def bmp581() -> Footprint:
    BODY = 2.0
    PITCH = 0.5
    R = 1.525 / 2                     # pad rows / columns are 1.525 mm apart centre to centre
    PKG_LONG, PKG_SHORT = 0.275, 0.25  # the package's pads, long side pointing outwards
    LONG, SHORT = PKG_LONG + 0.05, PKG_SHORT + 0.05  # lands: 0.30 x 0.325
    assert PITCH - SHORT >= 0.2 - 1e-9   # 200 um between neighbouring pads
    # corner: pad 1 (side) against pad 10 (top), the nearest pair round the corner
    assert (R - LONG / 2) - (0.25 + SHORT / 2) >= 0.2 - 1e-9
    # No solder mask under the sensor (2026-12-04, pre-order check): one mask window of 2.2 x 2.2 mm
    # instead of an opening per land. Bosch's current landing pattern for this package (BMP581
    # datasheet BST-BMP581-DS004-13, rev 1.13 of April 2025, section 8.2 and figure 32; the BMP580
    # has the same package, pad drawing and pin table): "it is recommended that there is no solder
    # mask under the sensor", "If the solder mask or other material underneath the sensor gets in
    # contact with the sensor, there may be a negative impact on performance"; the figure draws a
    # 2.2 mm square round the 2.0 mm package. Until then every land had its own opening of exactly
    # the land's size, with 0.2 mm dams between them: a mask printed 0.05 mm off lies on one side
    # of every land, and the part can stand on it. Revision 1.0's board 2 has open joints along one
    # row of this part; the mask is one of the causes that cannot be ruled out.
    # The lands are then defined by their copper alone. What leaves a land inside the window is
    # bare too: 0.225 mm of each land's track, which gen_pcb.py draws alike for all ten.
    # Deliberate departure from Fig. 32 under review. Gain 50 um per side for
    # body tolerance. Only the mask changes here, not the 1:1 paste apertures.
    WINDOW = 2.30
    assert WINDOW / 2 - (R + LONG / 2) >= 0.15       # the window clears every land's outer end

    fp = Footprint(
        "Bosch_LGA-10_2x2mm_P0.5mm_BMP581",
        "Bosch BMP581, LGA, 10 pin, 2x2 mm, 0.5 mm pitch, no solder mask under the part "
        "(https://www.bosch-sensortec.com/products/environmental-sensors/pressure-sensors/bmp581/, BST-BMP581-DS004-13 figure 32, "
        "BST-BMP580-DS004 figure 25)",
        "Bosch BMP581 LGA pressure sensor",
        ref_at=(0, -2.1), value_at=(0, 2.1),
        # the window bares lands of different nets side by side, on purpose
        attr=("smd", "allow_soldermask_bridges"))

    # counter-clockwise from the pin-1 corner (top left), seen from the top
    fp.pad(1, -R, -0.25, LONG, SHORT, mask=False)
    fp.pad(2, -R, 0.25, LONG, SHORT, mask=False)
    fp.pad(3, -0.5, R, SHORT, LONG, mask=False)
    fp.pad(4, 0.0, R, SHORT, LONG, mask=False)
    fp.pad(5, 0.5, R, SHORT, LONG, mask=False)
    fp.pad(6, R, 0.25, LONG, SHORT, mask=False)
    fp.pad(7, R, -0.25, LONG, SHORT, mask=False)
    fp.pad(8, 0.5, -R, SHORT, LONG, mask=False)
    fp.pad(9, 0.0, -R, SHORT, LONG, mask=False)
    fp.pad(10, -0.5, -R, SHORT, LONG, mask=False)
    fp.mask(0, 0, WINDOW, WINDOW)

    fp.body(BODY, BODY, chamfer=0.5)
    # pads on all four sides: silkscreen corner marks only, none at the pin-1 corner; they and the
    # pin-1 triangle stand clear of the mask window (their lines' edges 0.17 mm outside it)
    o, n = WINDOW / 2 + 0.25, 0.45
    for sx, sy in ((1, -1), (1, 1), (-1, 1)):
        # Shorten the lower left stroke beside the ground via.
        run = 0.17 if sx < 0 else n
        fp.polyline([(sx * (o - run), sy * o), (sx * o, sy * o), (sx * o, sy * (o - n))], "F.SilkS", SILK_W)
    # Keep the tip aligned with pad 1. A smaller base clears the nearby SCL via.
    tip = -o
    fp.poly([(tip, -0.25), (tip - 0.22, -0.41), (tip - 0.22, -0.09)], "F.SilkS")

    fp.courtyard(o + 0.1, o + 0.1)

    # Bosch "BST-BMP5xy-HS000-00" (handling, soldering and mounting), section 3.2: "not
    # recommended to have vias or traces under the BMP580". The area inside the ring of
    # pads is closed on both layers; tracks reach the pads from outside.
    k = R - LONG / 2 - 0.05
    fp.keepout("No tracks under the pressure sensor", [(-k, -k), (k, -k), (k, k), (-k, k)])
    fp.model(f"{MODELS}/Bosch_BMP581.wrl")
    return fp


# --------------------------------------------------------------------------
# Everlight 19-337 RGB LED, 1.6 x 1.6 mm, six pads
# Everlight "19-337/R6GHBHC-A01/2T" DSE-0002657 rev 4, page 9
# ("Recommend soldering pad", top view).
# --------------------------------------------------------------------------
def led_19_337() -> Footprint:
    BODY = 1.6
    CORNER_W, CORNER_H = 0.55, 0.4    # pads 1, 3, 4, 6
    MID_W, MID_H = 0.7, 0.5           # pads 2, 5
    CORNER_X = (1.9 - CORNER_W) / 2   # corner pads span 1.9 mm outer edge to outer edge
    MID_X = (2.2 - MID_W) / 2         # middle pads span 2.2 mm
    CORNER_Y = 0.725

    fp = Footprint(
        "LED_RGB_Everlight_19-337_1.6x1.6mm",
        "Everlight 19-337 RGB LED, 1.6x1.6 mm, 6 pads; cathodes 1 (blue), 2 (red), 3 (green), anodes 4, 5, 6 "
        "(https://en.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/19-337-R6GHBHC-A01-2T.pdf)",
        "LED RGB Everlight 19-337",
        ref_at=(0, -2.0), value_at=(0, 2.0))

    # Solder mask 0.05 mm round each land (2026-12-12, Norman, with the chip parts: CHIP_MASK in gen_pcb.py
    # says why). Everlight's page gives the pads, "for reference only", and no mask opening for the board; the
    # "solder mask" it labels is the strip on the LED's own underside. The mask between two lands of a row
    # is 0.175 mm (JLCPCB's least: 0.10).
    MASK = 0.05
    fp.pad(1, -CORNER_X, -CORNER_Y, CORNER_W, CORNER_H, mask_margin=MASK)
    fp.pad(2, -MID_X, 0, MID_W, MID_H, mask_margin=MASK)
    fp.pad(3, -CORNER_X, CORNER_Y, CORNER_W, CORNER_H, mask_margin=MASK)
    fp.pad(4, CORNER_X, -CORNER_Y, CORNER_W, CORNER_H, mask_margin=MASK)
    fp.pad(5, MID_X, 0, MID_W, MID_H, mask_margin=MASK)
    fp.pad(6, CORNER_X, CORNER_Y, CORNER_W, CORNER_H, mask_margin=MASK)
    assert (2 * CORNER_Y - CORNER_H - MID_H) / 2 - 2 * MASK >= 0.1 - 1e-9   # JLCPCB's smallest mask dam
    assert abs((CORNER_X - CORNER_W / 2) - 0.4) < 1e-9 and abs((MID_X - MID_W / 2) - 0.4) < 1e-9  # 0.8 mm gap

    fp.body(BODY, BODY, chamfer=0.3)
    y = CORNER_Y + CORNER_H / 2 + 0.26
    # The two lines 0.02 mm further out than the courtyard's reference (until 2026-12-12 on it): 0.155 mm
    # from the corner lands' mask openings at the 0.15 mm width gen_pcb.py draws them with (JLCPCB asks
    # 0.15 mm from an opening), so that gen_pcb.py does not cut them back and
    # the board's footprint stays this one. The courtyard keeps its size.
    ys = y + 0.02
    fp.line((-BODY / 2, -ys), (BODY / 2, -ys), "F.SilkS", SILK_W)
    fp.line((-BODY / 2, ys), (BODY / 2, ys), "F.SilkS", SILK_W)
    fp.pin1_triangle(-CORNER_X - CORNER_W / 2 - 0.45, -CORNER_Y)
    fp.courtyard(MID_X + MID_W / 2 + 0.25, y + 0.2)
    fp.model(f"{MODELS}/LED_RGB_Everlight_19-337.wrl")
    return fp


# --------------------------------------------------------------------------
# Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF, 0.5 mm FFC/FPC connector, 24 pins, dual contact,
# 2.0 mm high, flip lock at the back (LCSC C3249999)
# Kinghelm customer drawing 8.01A0-C rev L (2019-01-16), single page: "RECOMMENDED PCB LAYOUT",
# top view, bottom view and side view; the table gives DIM A to G for 24 pins.
# Origin: middle of the housing (15.50 x 4.90 mm). Seen from the top, with the solder tails at
# the top (y < 0) and the FPC opening at the bottom (y > 0), pin 1 is on the LEFT: the top view
# marks it with the "refer pin" triangle at the left end, the pin count "XX" stands at the right.
# JLCPCB's own footprint of C3249999 (EasyEDA) agrees: pin 1 at the left, same pad sizes.
# --------------------------------------------------------------------------
def kinghelm_fpc_24() -> Footprint:
    PINS, PITCH = 24, 0.50
    DIM_A, DIM_C, DIM_F, DIM_G = 15.50, 11.50, 13.90, 17.10    # table, 24-pin row
    assert abs((PINS - 1) * PITCH - DIM_C) < 1e-9               # C: pin 1 to pin 24, centre to centre
    DEPTH = 4.90                      # bottom view: front edge to the back of the housing
    TAIL_TIP = 5.32                   # bottom view: front edge to the ends of the solder tails
    TAB_FRONT, TAB_BACK = 2.85 - 1.60, 2.85   # bottom view: metal holding tab, from the front edge
    PAD_W, PAD_L = 0.25, 1.30         # layout: signal pad 0.25 wide, 1.30 long
    PAD_BEYOND_TAIL = 0.45            # layout: "0.45 Ref" from the pad's outer end to the tail's end
    GAP = 1.03                        # layout: signal pads' inner end to the holding pads
    MP_L = 2.80                       # layout: holding pads 2.80 long
    MP_W = (DIM_G - DIM_F) / 2        # layout: DIM F (inner) and DIM G (outer) span the holding pads
    MP_X = (DIM_F + DIM_G) / 4
    FRONT = DEPTH / 2                 # front edge (the FPC opening) at y = +2.45

    pad_outer = FRONT - TAIL_TIP - PAD_BEYOND_TAIL     # -3.32
    pad_y = round(pad_outer + PAD_L / 2, 4)
    mp_top = pad_outer + PAD_L + GAP                   # holding pads begin 1.03 below the signal pads
    mp_y = round(mp_top + MP_L / 2, 4)
    # the metal tab (bottom view: 1.25 to 2.85 mm behind the front edge) sits inside its pad
    assert mp_top < FRONT - TAB_BACK and mp_top + MP_L > FRONT - TAB_FRONT

    fp = Footprint(
        "Kinghelm_KH-FPC0.5-H2.0SMT-24P-QCHF_1x24-1MP_P0.50mm",
        "Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF, FFC/FPC connector, 24 pins, 0.5 mm pitch, dual contact, "
        "2.0 mm high, flip lock (LCSC C3249999; Kinghelm drawing 8.01A0-C rev L, recommended PCB layout)",
        "FPC FFC connector 0.5mm 24 pin dual contact Kinghelm",
        ref_at=(0, -4.5), value_at=(0, 4.0))
    # Solder mask 0.05 mm round each of the 24 contact lands since 2026-12-12 (JLC_MASK above says
    # why; the drawing gives the lands, 0.25 +/-0.03 wide, and nothing on the mask): at the land's own
    # size, a mask printed 0.05 mm off covers a fifth of a land's width and ends at the edge of a
    # tail 0.15 mm wide. 0.15 mm of mask stays between two openings (JLCPCB's least: 0.10). The two
    # holding lands keep their size: 1.6 mm wide, and a ground via stands 0.10 mm from each.
    MASK = JLC_MASK
    assert PITCH - PAD_W - 2 * MASK >= 0.15 - 1e-9
    for i in range(PINS):
        fp.pad(1 + i, round((i - (PINS - 1) / 2) * PITCH, 4), pad_y, PAD_W, PAD_L, mask_margin=MASK)
    for x in (-MP_X, MP_X):
        fp.pad("MP", round(x, 4), mp_y, MP_W, MP_L)

    x, y0, y1 = DIM_A / 2, -DEPTH / 2, FRONT
    fp.polyline([(-x, y0), (x, y0), (x, y1), (-x, y1)], "F.Fab", FAB_W, closed=True)
    fp.text("${REFERENCE}", (0, 0), "F.Fab", size=1.0, thickness=0.15)
    # silkscreen: the two ends of the housing between the pads, and the pin-1 mark
    s = x + 0.15
    for sx in (-1, 1):
        fp.line((sx * s, round(mp_y + MP_L / 2 + 0.3, 3)), (sx * s, FRONT), "F.SilkS", SILK_W)
    fp.line((-x, FRONT + 0.15), (x, FRONT + 0.15), "F.SilkS", SILK_W)
    fp.pin1_triangle(-DIM_C / 2 - 0.45, round(pad_y, 3))
    # courtyard: pads, housing, and the flip lock, which opens backwards over the tails
    # (side view: 5.9 mm from the front edge when open)
    cx = MP_X + MP_W / 2 + 0.25
    fp.rect(-cx, round(FRONT - 5.9 - 0.25, 3), cx, round(FRONT + 0.25, 3), "F.CrtYd", CRTYD_W)
    fp.model(f"{MODELS}/Kinghelm_KH-FPC0.5-H2.0SMT-24P.wrl")
    return fp


# --------------------------------------------------------------------------
# Alps SKRT catalogue 2510 drawing 2, viewed from the mounting face.
# No guide bosses. Origin on the front of the three terminals, button towards +y.
# Terminals 1 and 3 are common. The two frame lands SH also go to ground.
def alps_skrtlbe010() -> Footprint:
    HOLD_W, HOLD_SPAN, HOLD_BACK, HOLD_FRONT = 1.30, 5.0, 0.60, 1.50
    KEEP_FRONT, KEEP_BACK, KEEP_W = 1.50, 0.30, 2.0
    BODY_W, BODY_FRONT, BODY_BACK = 4.5, 2.05 - 0.84, -(3.4 - 2.05)
    BUTTON_D, BUTTON_TIP, TERM_BACK = 2.0, 2.05, -1.80
    fp = Footprint(
        "Alps_SKRTLBE010_SidePush",
        "Alps Alpine SKRTLBE010 side-push tact switch without bosses, SKRT drawing 2 (LCSC C127481)",
        "switch tact side push Alps SKRT",
        ref_at=(0, -2.6), value_at=(0, 3.2))
    fp.pad(1, -1.225, -0.9, 0.75, 1.8)
    fp.pad(2, 0, -0.9, 0.60, 1.8)
    fp.pad(1, 1.225, -0.9, 0.75, 1.8)
    hx = (HOLD_SPAN - HOLD_W) / 2
    hy, hl = round((HOLD_FRONT + HOLD_BACK) / 2, 4), round(HOLD_FRONT - HOLD_BACK, 4)
    for sx in (-1, 1):
        fp.items.append(S("pad", "SH", Sym("smd"), Sym("rect"), S("at", round(sx * hx, 4), hy), S("size", HOLD_W, hl),
                          S("layers", "F.Cu", "F.Mask", "F.Paste"), S("uuid", fp._uid())))
    k = KEEP_W / 2
    fp.keepout("No tracks under the button", [(-k, KEEP_BACK), (k, KEEP_BACK), (k, KEEP_FRONT), (-k, KEEP_FRONT)])
    x = BODY_W / 2
    fp.polyline([(-x, BODY_BACK), (x, BODY_BACK), (x, BODY_FRONT), (-x, BODY_FRONT)], "F.Fab", FAB_W, closed=True)
    b = BUTTON_D / 2
    fp.polyline([(-b, BODY_FRONT), (-b, BUTTON_TIP), (b, BUTTON_TIP), (b, BODY_FRONT)], "F.Fab", FAB_W)
    fp.text("${REFERENCE}", (0, -0.6), "F.Fab", size=0.8, thickness=0.12)
    fp.courtyard(HOLD_SPAN / 2 + 0.25, max(-TERM_BACK, BUTTON_TIP) + 0.25)
    fp.model(f"{MODELS}/Alps_SKRTLBE010.wrl")
    return fp


# --------------------------------------------------------------------------
# TI TPS25200, DRV package (WSON-6, 2 x 2 mm, 0.65 mm pitch, exposed pad), since 2026-12-06
# TI datasheet SLVSCJ0F (July 2025), mechanical drawing DRV0006A (4222173/D), three sheets:
# - Package outline: body 2.0 x 2.0 mm (1.9 to 2.1), 0.8 mm high at most; terminals 0.25 to
#   0.35 mm long and 0.2 to 0.3 mm wide at 0.65 mm pitch; exposed pad 1.0 x 1.6 mm (+-0.1).
#   Pin 1 at the top left, pins 1 to 3 down the left side, 4 to 6 up the right side (top view).
# - Land pattern example: six lands 0.45 x 0.3 mm, the two columns' centres 1.95 mm apart; the
#   exposed pad's land 1.0 x 1.6 mm; solder mask not defined by the mask (preferred), opened
#   0.07 mm at most round a land. Until 2026-12-07 the board opened the mask to the land's own size, as
#   for every other part, where any offset of the mask lays it on the land; since then 0.05 mm round
#   each land (second pre-order check), with the order's remark that JLCPCB leaves the openings as drawn
#   (otherwise it adds 0.05 mm itself on two-layer boards, 0.10 in all, past TI's 0.07). Every land's
#   corners are rounded, "(R0.05) TYP" (sharp until 2026-12-08: 0.002 mm2 a land; second pre-order check).
# - Solder paste example (for a 0.125 mm stencil): the six lands in full; the exposed pad in two
#   apertures of 1.0 x 0.7 mm, 0.2 mm apart, 88 % of the pad; R0.05 corners on all of them.
# The two vias TI draws in the exposed pad's land are optional ("depending on application") and
# are left out: an open via under a part draws the solder away (JLCPCB's standard process does
# not plug them), and the part turns 36 mW into heat at the board's peak current. The pad is
# grounded on the top layer, through pin 5's land and a track out of its side (gen_pcb.py).
# KiCad's Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm has lands of 0.375 x 0.4 mm, not TI's.
# --------------------------------------------------------------------------
def ti_drv_wson6() -> Footprint:
    BODY = 2.0
    PAD_L, PAD_W, PITCH = 0.45, 0.3, 0.65
    X = 1.95 / 2                      # the land columns' centres
    EP_W, EP_H = 1.0, 1.6
    PASTE_H, PASTE_Y = 0.7, 0.45      # the exposed pad's two paste apertures and their centres
    MASK = 0.05                       # solder mask opening round each land (TI: 0.07 at most)
    R = 0.05                          # every land's and aperture's corners (TI: "(R0.05) TYP")
    # TI's example is for a 0.125 mm stencil; on the order's 0.10 mm (STENCIL above) each pin's aperture
    # has 1.25 times the land's area, 0.022 mm larger a side, inside the 0.05 mm mask margin. The centre's
    # two apertures stay as TI draws them: they fill the land but for TI's 0.2 mm web, so they cannot grow
    # inside it; the centre land gets 80 % of TI's volume (reported in the second pre-order check).
    PIN_PASTE = grow_to_area(PAD_L, PAD_W, 0.125 / STENCIL, r=R)
    assert 0 < PIN_PASTE < MASK
    assert (X - PAD_L / 2 - PIN_PASTE) - EP_W / 2 > 0.2      # paste of a pin and of the centre stay apart
    # TI's land reaches 0.2 mm past the package's edge and begins 0.75 mm from the middle, where
    # the shortest terminal ends (a terminal at its longest reaches 0.1 mm further in).
    assert X + PAD_L / 2 >= BODY / 2 + 0.1
    assert (X - PAD_L / 2) - EP_W / 2 >= 0.2        # side lands clear the centre land

    fp = Footprint(
        "TI_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm_DRV",
        "TI DRV package (DRV0006A): WSON, 6 pin, 2 x 2 mm, 0.65 mm pitch, exposed pad; lands and paste as in "
        "TI's drawing 4222173/D (https://www.ti.com/lit/ds/symlink/tps25200.pdf)",
        "TI DRV WSON NoLead TPS25200",
        ref_at=(0, -2.1), value_at=(0, 2.1))
    for i in range(3):                # 1-3 down the left side, 4-6 up the right side
        fp.pad(1 + i, -X, (i - 1) * PITCH, PAD_L, PAD_W, mask_margin=MASK, corner_r=R, paste_margin=PIN_PASTE)
        fp.pad(6 - i, X, (i - 1) * PITCH, PAD_L, PAD_W, mask_margin=MASK, corner_r=R, paste_margin=PIN_PASTE)
    fp.pad(7, 0, 0, EP_W, EP_H, paste=False, mask_margin=MASK, corner_r=R)
    assert (X - PAD_L / 2) - EP_W / 2 - 2 * MASK >= 0.1       # JLCPCB's smallest mask dam (green, 1 oz)
    assert PITCH - PAD_W - 2 * MASK >= 0.1
    for side in (-1, 1):
        fp.paste(0, side * PASTE_Y, EP_W, PASTE_H, corner_r=R)

    fp.body(BODY, BODY, chamfer=0.5)
    y = BODY / 2 + 0.11
    fp.line((-BODY / 2, -y), (BODY / 2, -y), "F.SilkS", SILK_W)
    fp.line((-BODY / 2, y), (BODY / 2, y), "F.SilkS", SILK_W)
    fp.pin1_triangle(-X - PAD_L / 2 - 0.3, -PITCH)
    fp.courtyard(X + PAD_L / 2 + 0.25, BODY / 2 + 0.25)
    fp.model("${KICAD10_3DMODEL_DIR}/Package_SON.3dshapes/WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm.step")
    return fp


# --------------------------------------------------------------------------
# Vishay VEML6031X00, 2.67 x 2.45 x 0.6 mm, six lands (LCSC C3678616), since 2026-12-06
# Vishay datasheet 80007 rev 1.4 (18 Dec 2025), page 12 (drawing 6.550-5357.01-4):
# - "Recommended footprint": side lands 0.79 (along the 2.67 mm side) x 0.85 mm on a 1.2 mm pitch,
#   their inner edges 1.5 mm apart, (0.35) between upper and lower; centre lands 0.85 x 0.79 mm,
#   their inner edges 1.28 mm apart, (0.33) from a side land's inner edge. Both bracketed values
#   follow from the others (checked below). The VEML6046X00 (datasheet 80173 rev 1.3), in the same
#   package, has the same footprint.
# - "Pinning top view": pin 4 (GND) at the top in the middle, pin 1 (GND) at the bottom; pins 5
#   (SCL, upper) and 6 (VDD, lower) on the left, 3 (INT, upper) and 2 (SDA, lower) on the right.
# - Bottom view: a metal strip runs between pins 4 and 1 under the middle of the package, about
#   1.0 mm wide in its middle (not dimensioned; its offset is the pin-1 mark). The recommended
#   footprint has no land under it; the board keeps tracks and vias out from under it on the top
#   layer (keep-out below), since only solder mask would lie between a track and that metal.
# Solder mask and paste: no Vishay document gives any (datasheet 80007, application note 80201,
# sensor board guide 80303, assembly instructions 80080 checked on 2026-12-06; research note). The
# paste covers each land. The mask opened to each land's own size until 2026-12-12 and opens 0.05 mm
# round each land since (JLC_MASK above says why).
# Area ratio at JLCPCB's 0.12 mm stencil: 0.79 x 0.85 / (2 x (0.79 + 0.85) x 0.12) = 1.7; at the
# 0.10 mm the order asks for (STENCIL), 2.0.
# --------------------------------------------------------------------------
def vishay_veml6031x00() -> Footprint:
    BODY_W, BODY_H = 2.67, 2.45
    SIDE_W, SIDE_H, PITCH = 0.79, 0.85, 1.2
    SIDE_GAP = 1.5                         # inner edges of the left and right lands
    MID_W, MID_H, MID_GAP = 0.85, 0.79, 1.28
    sx = SIDE_GAP / 2 + SIDE_W / 2         # 1.145
    my = MID_GAP / 2 + MID_H / 2           # 1.035
    assert abs((PITCH - SIDE_H) - 0.35) < 1e-9                       # (0.35)
    assert abs((SIDE_GAP / 2 - MID_W / 2) - 0.325) < 1e-9            # (0.33)

    fp = Footprint(
        "Vishay_VEML6031X00_2.67x2.45mm",
        "Vishay VEML6031X00 ambient light sensor, 2.67 x 2.45 mm, 6 lands as the datasheet's recommended "
        "footprint (https://www.vishay.com/docs/80007/veml6031x00.pdf, page 12)",
        "Vishay VEML6031X00 VEML6046X00 ambient light sensor",
        ref_at=(0, -2.3), value_at=(0, 2.3))
    MASK = JLC_MASK
    fp.pad(5, -sx, -PITCH / 2, SIDE_W, SIDE_H, mask_margin=MASK)
    fp.pad(6, -sx, PITCH / 2, SIDE_W, SIDE_H, mask_margin=MASK)
    fp.pad(3, sx, -PITCH / 2, SIDE_W, SIDE_H, mask_margin=MASK)
    fp.pad(2, sx, PITCH / 2, SIDE_W, SIDE_H, mask_margin=MASK)
    fp.pad(4, 0, -my, MID_W, MID_H, mask_margin=MASK)
    fp.pad(1, 0, my, MID_W, MID_H, mask_margin=MASK)
    # mask between a side land's opening and a middle land's, the nearest pair (JLCPCB's least: 0.10)
    assert min(PITCH - SIDE_H, SIDE_GAP / 2 - MID_W / 2) - 2 * MASK >= 0.2 - 1e-9

    fp.body(BODY_W, BODY_H)
    # silkscreen: the package's top and bottom edges, 0.11 outside it as on the SGP41, each in two
    # pieces that end 0.2 mm short of the middle land's mask opening (the middle lands reach past the package; the
    # side lands reach past its left and right edges, so those get no line), and the pin-1 dot below
    # pin 1, as the sensor board guide's assembly drawing (80303, page 6) has it
    y = BODY_H / 2 + 0.11
    x_in = MID_W / 2 + MASK + 0.2 + SILK_W / 2
    for sy in (-1, 1):
        for sx_ in (-1, 1):
            fp.line((sx_ * x_in, sy * y), (sx_ * BODY_W / 2, sy * y), "F.SilkS", SILK_W)
    fp.poly([(x, my + MID_H / 2 + 0.35 + y) for x, y in ((-0.15, 0), (0.15, 0), (0.15, 0.3), (-0.15, 0.3))], "F.SilkS")
    fp.courtyard(sx + SIDE_W / 2 + 0.25, my + MID_H / 2 + 0.25)
    k_x, k_y = sx - SIDE_W / 2 - 0.05, my - MID_H / 2 - 0.05
    fp.keepout("No copper under the sensor's centre strip", [(-k_x, -k_y), (k_x, -k_y), (k_x, k_y), (-k_x, k_y)], "F.Cu")
    fp.model(f"{MODELS}/Vishay_VEML6031X00.wrl")
    return fp


# --------------------------------------------------------------------------
# TDK InvenSense ICS-43434: I2S MEMS microphone, 3.50 x 2.65 x 0.98 mm, port in the bottom
# Datasheet DS-000069 revision 1.2 (2016-08-29; the newest, as TDK's product page lists it):
#   figure 13 "PCB Land Pattern Layout": five lands of 0.522 x 0.600 mm (0.522 along the line through
#     the port), three in the row farthest from the port and two in the row next to it, the rows 0.822
#     apart, the lands 0.900 apart across, the near row 1.252 from the port's centre; and a ring round
#     the port, 1.025 inside and 1.625 outside, with the middle land of the far row on its axis.
#     "The recommended PCB land pattern ... should be laid out to a 1:1 ratio to the solder pads on
#     the microphone package." The package outline (figure 15, bottom view) has the same pads and ring,
#     and the port's centre 1.040 from the near short edge, centred across: the far row then lies
#     0.125 inside the other short edge, the side lands 0.125 inside the long edges.
#   figure 3 "Pin Configuration (top view, terminal side down)": the ring is pin 3 (GND); in the row
#     next to it 4 (SCK) and 2 (LR); in the far row 5 (VDD), 6 (SD), 1 (WS), pin 1 below pin 2.
#     KiCad's own InvenSense_ICS-43434-6_3.5x2.65mm has every pad at the same place.
#   figure 14 "Suggested Solder Paste Stencil Pattern Layout": 0.422 x 0.500 mm apertures on the
#     lands' centres, and the ring 1.125 inside and 1.625 outside, cut by four gaps of 0.10 mm on the
#     two axes. "Take care to avoid applying solder paste to the sound hole in the PCB."
#   page 17: "The diameter of the sound hole in the PCB should be larger than the diameter of the
#     sound port of the microphone [0.375 mm]. A minimum diameter of 0.5 mm is recommended."
#     AN-1003 (revision 1.0, page 2): no effect "as long as the hole is not smaller than 0.25 mm";
#     0.5 to 1 mm is typical. 0.5 mm here: the datasheet's figure, JLCPCB's smallest unplated hole
#     (0.50 mm), and 0.26 mm of laminate left between the hole and the ring (JLCPCB keeps 0.2 mm of
#     copper back from an unplated hole). Plated or not: no TDK document says; unplated, so that no
#     copper and no solder can reach into the port.
# Solder mask: no TDK document (datasheet, AN-1003, AN-100 revision 1.5, AN-1124) gives a mask
# opening; AN-100 only says to follow the fab's rules. The mask opens over each land, over the ring
# as a ring, and over the hole; between the ring's inside and the hole the laminate stays under
# mask, so that no solder runs towards the port. Until 2026-12-12 the openings were the lands' and
# the ring's own size; since then 0.05 mm round each (JLC_MASK above says why): 0.2 mm of mask
# between two lands, 0.25 between a land and the ring, 0.21 between the ring and the hole.
# Origin: the package's centre. At rotation 0 the port is at the bottom (+y).
# --------------------------------------------------------------------------
def tdk_ics43434() -> Footprint:
    import math
    BODY_W, BODY_H = 2.65, 3.50
    LAND_W, LAND_H = 0.600, 0.522            # across, along the line through the port
    ACROSS, ROWS, TO_PORT = 0.900, 0.822, 1.252
    RING_IN, RING_OUT = 1.025, 1.625
    # Figure 14's apertures are for TDK's 3 mil (75 um) stencil (AN-100); on the order's 0.10 mm
    # (STENCIL above) each has 0.75 times figure 14's area: the lands' 0.031 mm smaller a side
    # (0.439 x 0.361 for 0.500 x 0.422); the ring keeps figure 14's edges, 1.125 and 1.625 across, and
    # its four gaps on the axes widen from 0.10 to 0.34 mm. Narrowing the ring instead (its inner
    # edge out to 1.27) would leave an area ratio of 0.63 should JLCPCB cut 0.12 mm (0.66 is where paste
    # starts to stay in the stencil, ordering.md); this way the segments keep 0.78 there.
    GAIN = 0.075 / STENCIL
    FIG14_W, FIG14_H, PASTE_RING_IN, FIG14_GAP = 0.500, 0.422, 1.125, 0.10
    shrink = grow_to_area(FIG14_W, FIG14_H, GAIN)
    PASTE_W, PASTE_H = round(FIG14_W + 2 * shrink, 4), round(FIG14_H + 2 * shrink, 4)
    assert abs(PASTE_W * PASTE_H / (FIG14_W * FIG14_H) - GAIN) < 0.005
    HOLE = 0.5
    PORT_FROM_EDGE = 1.040
    port_y = round(BODY_H / 2 - PORT_FROM_EDGE, 3)           # 0.710
    near_y = round(port_y - TO_PORT, 3)                      # -0.542
    far_y = round(near_y - ROWS, 3)                          # -1.364
    assert abs((far_y - LAND_H / 2) - (-BODY_H / 2 + 0.125)) < 1e-9          # figure 15: 0.125 to the edge
    assert abs((ACROSS + LAND_W / 2) - (BODY_W / 2 - 0.125)) < 1e-9

    fp = Footprint(
        "TDK_InvenSense_LGA-6_3.5x2.65mm_ICS-43434",
        "TDK InvenSense ICS-43434 I2S MEMS microphone, bottom port, 3.50 x 2.65 mm, lands as figure 13 and stencil as "
        "figure 14 of datasheet DS-000069 rev 1.2 scaled to a 0.10 mm stencil, 0.5 mm unplated sound hole",
        "TDK InvenSense ICS-43434 MEMS microphone I2S bottom port",
        ref_at=(0, -2.6), value_at=(0, 2.7))
    lands = ((1, -ACROSS, far_y), (6, 0.0, far_y), (5, ACROSS, far_y), (2, -ACROSS, near_y), (4, ACROSS, near_y))
    MASK = JLC_MASK
    for number, x, y in lands:
        fp.pad(number, x, y, LAND_W, LAND_H, paste=False, mask_margin=MASK)
        fp.paste(x, y, PASTE_W, PASTE_H)
    # ground ring (pin 3): a custom pad whose anchor is a small circle on the ring's right side
    r_mid, ring_w = (RING_IN + RING_OUT) / 4, (RING_OUT - RING_IN) / 2   # 0.6625, 0.300
    fp.pad_numbers.append("3")
    fp.items.append(S(
        "pad", "3", Sym("smd"), Sym("custom"), S("at", round(r_mid, 4), port_y), S("size", ring_w, ring_w),
        S("layers", "F.Cu", "F.Mask"), S("solder_mask_margin", MASK),
        S("options", S("clearance", Sym("outline")), S("anchor", Sym("circle"))),
        S("primitives", S("gr_circle", S("center", round(-r_mid, 4), 0), S("end", 0, 0),
                          S("width", round(ring_w, 4)), S("fill", Sym("no")))),
        S("uuid", fp._uid())))
    # the ring's stencil: four segments, the gaps on the axes
    ri, ro = PASTE_RING_IN / 2, RING_OUT / 2

    def segment(g, n=8):              # one quarter's outline, outer arc then inner arc back; g: half the gap
        a_out = (math.asin(g / ro), math.pi / 2 - math.asin(g / ro))
        a_in = (math.asin(g / ri), math.pi / 2 - math.asin(g / ri))
        pts = [(ro * math.cos(a_out[0] + (a_out[1] - a_out[0]) * i / n), ro * math.sin(a_out[0] + (a_out[1] - a_out[0]) * i / n))
               for i in range(n + 1)]
        pts += [(ri * math.cos(a_in[1] - (a_in[1] - a_in[0]) * i / n), ri * math.sin(a_in[1] - (a_in[1] - a_in[0]) * i / n))
                for i in range(n + 1)]
        return pts

    def poly_area(pts):
        return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2
    target = GAIN * poly_area(segment(FIG14_GAP / 2))
    lo, hi = FIG14_GAP / 2, ri * 0.5
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if poly_area(segment(mid)) < target else (mid, hi)
    g = round((lo + hi) / 2, 4)
    assert abs(poly_area(segment(g)) / poly_area(segment(FIG14_GAP / 2)) - GAIN) < 0.005
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        pts = segment(g)
        ax = ay = (ri + ro) / 2 * math.cos(math.pi / 4)          # anchor in the segment's middle
        rel = [S("xy", round(sx * (x - ax), 4), round(sy * (y - ay), 4)) for x, y in pts]
        fp.items.append(S(
            "pad", "", Sym("smd"), Sym("custom"), S("at", round(sx * ax, 4), round(port_y + sy * ay, 4)),
            S("size", 0.1, 0.1), S("layers", "F.Paste"),
            S("options", S("clearance", Sym("outline")), S("anchor", Sym("circle"))),
            S("primitives", S("gr_poly", S("pts", *rel), S("width", 0), S("fill", Sym("yes")))),
            S("uuid", fp._uid())))
    fp.npth(0, port_y, HOLE)
    # the mask that is left: between two lands, between a near-row land's corner and the ring, between
    # the ring and the hole's own opening (JLCPCB's least: 0.10)
    corner = math.hypot(ACROSS - LAND_W / 2, port_y - (near_y + LAND_H / 2)) - RING_OUT / 2
    assert min(ROWS - LAND_H, ACROSS - LAND_W, corner) - 2 * MASK >= 0.2 - 1e-9
    assert RING_IN / 2 - MASK - HOLE / 2 >= 0.2

    fp.body(BODY_W, BODY_H)
    # silkscreen: the package's top and bottom edges, 0.11 outside it as on the SGP41 (no side lines:
    # the WS and SCK vias sit beside the package), and a pin-1 dot left of pin 1, outside the package.
    # The line at the far row stands MASK further out since 2026-12-12 (0.16 outside the package): the
    # row's openings reach 0.075 mm from the package's edge, and the line, 0.15 mm wide on the board,
    # keeps 0.16 mm from them (JLCPCB: 0.15).
    y = BODY_H / 2 + 0.11
    for sy in (-1, 1):
        ys = sy * (y + (MASK if sy < 0 else 0))
        fp.line((-BODY_W / 2, ys), (BODY_W / 2, ys), "F.SilkS", SILK_W)
    x1 = -BODY_W / 2 - 0.35
    fp.poly([(x1 - 0.15, far_y - 0.15), (x1 + 0.15, far_y - 0.15), (x1 + 0.15, far_y + 0.15), (x1 - 0.15, far_y + 0.15)],
            "F.SilkS")
    fp.courtyard(BODY_W / 2 + 0.25, BODY_H / 2 + 0.25)
    fp.model(f"{MODELS}/TDK_InvenSense_ICS-43434.wrl")
    return fp


# --------------------------------------------------------------------------
# Unpopulated pin headers: a straight row of holes for a 2.54 mm pin header
# Hole and pad as in KiCad's PinHeader_1xNN_P2.54mm_Vertical: 1.0 mm hole, 1.7 mm pad.
# (Revision 2.0 uses none: the serial port is on standard test pads, and the sensor-side header is gone.)
# --------------------------------------------------------------------------
def header(pins: int) -> Footprint:
    PITCH, HOLE, PAD = 2.54, 1.0, 1.7
    fp = Footprint(
        f"PinHeader_1x{pins:02d}_P2.54mm_NotFitted",
        f"{pins} holes for a 2.54 mm pin header, not populated",
        f"pin header 1x{pins:02d} 2.54mm",
        ref_at=(0, -2.3), value_at=(0, 2.4),
        attr=("through_hole", "exclude_from_pos_files", "exclude_from_bom", "dnp"))
    half = (pins - 1) / 2 * PITCH
    for i in range(pins):
        fp.hole(i + 1, round(i * PITCH - half, 3), 0, PAD, HOLE)
    fp.rect(-half - PITCH / 2, -PITCH / 2, half + PITCH / 2, PITCH / 2, "F.Fab", FAB_W)
    fp.text("${REFERENCE}", (0, 0), "F.Fab", size=0.8, thickness=0.12)
    # The courtyard is the envelope of the pads, not of a fitted header: the board is made
    # with the holes empty.
    fp.courtyard(half + PAD / 2 + 0.1, PAD / 2 + 0.1)
    return fp


# --------------------------------------------------------------------------
# Radar: Hi-Link HLK-LD2412 or HLK-LD2410S, one of the two fitted by hand (2026-12-09, Norman;
# docs/research/radar-presence.md). One footprint for both, since the two modules share a centre (the
# footprint's origin) and their outlines overlap; the courtyard is the union of both. The view is from
# the board's top side, which is the modules' antenna side: both are fitted with their antennas facing
# the room and their pins leaving the back.
# - LD2412, 11 x 28 mm, upright: Hi-Link manual V1.01, figure 5 (each row 0.9 mm in from its end;
#   TX, RX, GND, 3V3 with 1.69 mm to the long edges, OUT, G, 5V with 2.96 mm; 2.54 mm pitch) and
#   figure 6, a photo of the antenna side with the solder joints on it and the pin spacer behind:
#   the pins leave the back, and figure 5 is the view from the antenna side. Pins 1 to 7.
# - LD2410S, 20 x 20 mm: its manual V1.2, figure 7-1, "TOP" (the antenna side, figure 3-1 a): J2's
#   five holes along the right edge, the first 1.62 mm below the top, 2.54 mm pitch, from the top
#   OT2, RX, OT1, GND, 3V3 (figure 3-1 a numbers them 5 to 1 from the top; OT1 is the module's serial
#   output, which the silkscreen and the net call TX). The column's distance
#   from the right edge is not dimensioned: 1.54 mm measured on the drawing (its 20 mm is 1078 px at
#   6x). Which side its factory pins leave is not known: the footprint assumes the back, as on the
#   LD2412; the silkscreen names every pin, so a module whose pins leave the antenna side is caught
#   before it is soldered. Pins 8 to 12 (J2's 1 to 5).
# Pads as KiCad's PinHeader_1xNN_P2.54mm_Vertical (1.7 mm), holes 1.1 mm since the pre-order check of
# 2026-12-12 (KiCad's 1.0 mm before). No Hi-Link manual dimensions the pins. Hi-Link's 3D models of both
# modules (HLK-LD2412-3D.step, HLK-LD2410S-3D.step, the header "HDR2.54-1P") draw them 0.70 mm square,
# 0.99 mm across the corners; the common header pin is 0.64 mm square, 0.905 mm across. JLCPCB finishes
# a plated hole +0.13 / -0.08 mm (PCB capabilities, read 2026-12-12): a 1.0 mm hole may come out at
# 0.92 mm, which the model's pin does not enter and the common one by 0.015 mm; a 1.1 mm hole is 1.02 mm
# at the least. The ring is 0.30 mm (JLCPCB recommends 0.25 or more, 0.35 before).
# --------------------------------------------------------------------------
def hilink_ld2412_ld2410s() -> Footprint:
    HOLE, PAD, P = 1.1, 1.7, 2.54
    # Silkscreen names 1.0 mm high, JLCPCB's least height for legend text (PCB capabilities, "Minimum
    # character height 40 mil (1.0 mm)", read 2026-12-12; they were 0.8 mm), with the characters still
    # 0.8 mm wide: three-letter names of neighbouring pins, 2.54 mm apart, would touch at 1.0 mm.
    SILK_H, SILK_CHAR_W = 1.0, 0.8
    fp = Footprint(
        "HiLink_LD2412_LD2410S",
        "Hi-Link HLK-LD2412 (pins 1-7, 11 x 28 mm) or HLK-LD2410S (pins 8-12, 20 x 20 mm) on one centre; "
        "one module fitted by hand, antenna side up",
        "radar Hi-Link LD2412 LD2410S",
        ref_at=(-7.5, -12.5), value_at=(0, 15.2),
        attr=("through_hole", "exclude_from_pos_files", "exclude_from_bom"))
    W, H = 11.0, 28.0                      # LD2412, upright
    yt, yb = -H / 2 + 0.9, H / 2 - 0.9     # its rows, 0.9 mm in from the short ends
    top = [(1, "TX"), (2, "RX"), (3, "GND"), (4, "3V3")]
    # The upper row's names 1.75 mm from the pads' centres (1.65 until the pre-order check's red team,
    # 2026-12-12): at 1.0 mm height they stood 0.18 to 0.21 mm from the pads' openings (0.29 at 0.8 mm);
    # JLCPCB removes silkscreen within 0.15 mm of an opening and recommends 0.25 ("Technical Guidance:
    # Character Design Specifications", read 2026-12-12). Now 0.28 to 0.31 mm, as the lower row has.
    for i, (n, name) in enumerate(top):
        x = round(-W / 2 + 1.69 + i * P, 3)
        fp.hole(n, x, yt, PAD, HOLE)
        fp.text(name, (x, round(yt + 1.75, 3)), "F.SilkS", size=SILK_H, width=SILK_CHAR_W, thickness=0.15)
    for i, (n, name) in enumerate([(5, "OUT"), (6, "GND"), (7, "5V")]):
        x = round(-W / 2 + 2.96 + i * P, 3)
        fp.hole(n, x, yb, PAD, HOLE)
        fp.text(name, (x, round(yb - 1.65, 3)), "F.SilkS", size=SILK_H, width=SILK_CHAR_W, thickness=0.15)
    S2 = 10.0                              # LD2410S, 20 x 20, half side
    xs = round(S2 - 1.54, 3)
    for i, (n, name) in enumerate([(12, "OT2"), (11, "RX"), (10, "TX"), (9, "GND"), (8, "3V3")]):
        y = round(-S2 + 1.62 + i * P, 3)
        fp.hole(n, xs, y, PAD, HOLE)
        fp.text(name, (round(xs - PAD / 2 - 0.2, 3), y), "F.SilkS", size=SILK_H, width=SILK_CHAR_W, thickness=0.15, justify="right")
    fp.rect(-W / 2, -H / 2, W / 2, H / 2, "F.Fab", FAB_W)
    fp.rect(-S2, -S2, S2, S2, "F.Fab", FAB_W)
    fp.text("LD2412", (0, -H / 2 + 3.6), "F.Fab", size=0.8, thickness=0.12)
    fp.text("LD2410S", (-S2 + 3.0, S2 - 1.0), "F.Fab", size=0.8, thickness=0.12)
    fp.text("${REFERENCE}", (0, 0), "F.Fab", size=1.0, thickness=0.15)
    # Both modules' outlines and names on the silkscreen as well (Norman, 2026-12-09), to place the
    # one fitted by hand; gen_pcb's clear_silk cuts the lines back from the pads.
    # the LD2412's right side gives way to the LD2410S's pin names
    # (0.90 mm beyond the first and last name's centre: 0.75 mm while the names were 0.8 mm high; at
    # 1.0 mm KiCad's rule check measured 0.06 mm from the line's end to "OT2", under its 0.10 mm, so
    # 0.85, which left 0.156 mm, on JLCPCB's least gap between two silkscreen strokes, 0.15 mm (same
    # page); 0.90 since the red team of 2026-12-12)
    gap = (round(-S2 + 1.62 - 0.90, 3), round(-S2 + 1.62 + 4 * P + 0.90, 3))
    fp.line((W / 2, gap[0]), (W / 2, -H / 2), "F.SilkS", SILK_W)
    fp.line((-W / 2, -H / 2), (-W / 2, H / 2), "F.SilkS", SILK_W)
    fp.line((W / 2, H / 2), (W / 2, gap[1]), "F.SilkS", SILK_W)
    # The short ends pass 0.9 mm from the rows' centres, through the pads: drawn broken where
    # gen_pcb's clear_silk would cut them (SILK_TO_PAD, JLCPCB's pad to silkscreen, 0.15 mm, from
    # each pad's mask opening, which is the pad), each end rounded out to 0.05 mm, so that the
    # board's copy stays the library's (KiCad's DRC compares the two; 2026-12-10).
    reach = PAD / 2 + 0.15 + SILK_W / 2
    for y_line, y_row, xs_row in ((-H / 2, yt, [-W / 2 + 1.69 + i * P for i in range(4)]),
                                  (H / 2, yb, [-W / 2 + 2.96 + i * P for i in range(3)])):
        half = math.ceil(math.sqrt(reach ** 2 - (y_line - y_row) ** 2) / 0.05 - 1e-9) * 0.05
        ends = [-W / 2] + [e for x in xs_row for e in (x - half, x + half)] + [W / 2]
        for a, b in zip(ends[::2], ends[1::2]):
            fp.line((round(a, 3), y_line), (round(b, 3), y_line), "F.SilkS", SILK_W)
    fp.rect(-S2, -S2, S2, S2, "F.SilkS", SILK_W)
    fp.text("LD2412", (0, -S2 + 1.2), "F.SilkS", size=SILK_H, width=SILK_CHAR_W, thickness=0.15)
    fp.text("LD2410S", (-(S2 + W / 2) / 2, 0), "F.SilkS", size=SILK_H, width=SILK_CHAR_W, thickness=0.15, angle=90)
    c, a, b = 0.25, W / 2 + 0.25, H / 2 + 0.25
    s = S2 + c
    fp.polyline([(-a, -b), (a, -b), (a, -s), (s, -s), (s, s), (a, s), (a, b), (-a, b), (-a, s), (-s, s),
                 (-s, -s), (-a, -s)], "F.CrtYd", CRTYD_W, closed=True)
    return fp


def ti_rpw0010a() -> Footprint:
    """TI TPS259474L, SLVSFC9C pp.73-74, drawing 4225183/A (RPW0010A)."""
    assert STENCIL == 0.10
    # Mask 0.025 mm a side (TI 4225183/A: 0.05 MAX all around), webs 0.15 mm between the lands and between
    # IN (5) and OUT (6). At 0.05 mm the webs were 0.10 mm, JLCPCB's minimum for green mask (as at U2, 2026-12-12).
    U15_MASK = .025
    fp = Footprint("TI_RPW0010A", "TPS259474L VQFN-HR, TI 4225183/A, 0.10 mm stencil",
                   "TI TPS259474L eFuse", ref_at=(0,-2.1), value_at=(0,2.1))
    # Corner toes are L-shaped. Stroke the inset polygon with 0.1 mm for R0.05.
    # Copper toe ends at y=.85, paste at .825. The vertical legs share the inner edge.
    for n, sx, sy in ((1,-1,-1),(4,-1,1),(7,1,1),(10,1,-1)):
        fp.pad_numbers.append(str(n))
        for paste in (False,True):
            outer = .825 if paste else .85
            points = [(.65,.60),(1.15,.60),(1.15,outer-.05),
                      (outer-.05,outer-.05),(outer-.05,1.15),(.65,1.15)]
            xy = [S("xy",round(sx*(x-.9),5),round(sy*(y-.7),5)) for x,y in points]
            pad = S("pad", "" if paste else str(n), Sym("smd"), Sym("custom"),
                    S("at",sx*.9,sy*.7), S("size",.15,.15),
                    S("layers","F.Paste") if paste else S("layers","F.Cu","F.Mask"),
                    S("options", S("clearance",Sym("outline")), S("anchor",Sym("circle"))),
                    S("primitives", S("gr_poly", S("pts",*xy), S("width",.1), S("fill",Sym("yes")))))
            if not paste:
                pad.append(S("solder_mask_margin",U15_MASK))
            fp.items.append(pad+[S("uuid",fp._uid())])
    for n,x,y in ((2,-.9,-.225),(3,-.9,.225),(8,.9,.225),(9,.9,-.225)):
        fp.pad(n,x,y,.6,.25,corner_r=.05,mask_margin=U15_MASK)
    for n,x in ((5,-.25),(6,.25)):
        fp.pad(n,x,0,.30,2.40,paste=False,corner_r=.05,mask_margin=U15_MASK)
        for y in (-.63,.63):
            fp.paste(x,y,.28,1.06,corner_r=.05)
    fp.body(2,2,chamfer=.4)
    fp.courtyard(1.45,1.45)
    fp.pin1_triangle(-1.5,-.7)
    fp.model(f"{MODELS}/TI_RPW0010A.wrl")
    return fp


def discharge_bypass() -> Footprint:
    """D6, a Nexperia Schottky diode in SOD128 (PMEG3020EP since 2026-12-24), drawing SOD128 p. 3. Cathode toward USB."""
    fp = Footprint("Nexperia_SOD128", "Schottky bypass D6, Nexperia SOD128 (CFP5)", "Nexperia SOD128",
                   ref_at=(0, -3.7), value_at=(0, 3.7))
    for pin, y in ((1, 2.2), (2, -2.2)):
        fp.pad(pin, 0, y, 2.1, 1.4, mask_margin=.10, paste_margin=-.10)
    fp.model(f"{MODELS}/Nexperia_SOD128.wrl")
    fp.body(2.5, 3.7)
    fp.courtyard(1.7, 3.1)
    for side in (-1, 1):
        fp.line((side*.45, 3.35), (side*1.05, 3.35), "F.SilkS", .15)
    return fp


def reset_supervisor() -> Footprint:
    """TI TLV803E, DBZ0003A drawing 4214838/F. Pin 1 is upper right."""
    fp = Footprint("TI_DBZ0003A_Reset", "TLV803E reset supervisor", "TI DBZ0003A",
                   ref_at=(0, -2.4), value_at=(0, 2.4))
    for pin, x, y in ((1, .95, -1.05), (2, -.95, -1.05), (3, 0, 1.05)):
        fp.pad(pin, x, y, .6, 1.3, mask_margin=.07, corner_r=.05)
    fp.model(f"{MODELS}/TI_DBZ0003A_Reset.wrl")
    fp.body(2.9, 1.3)
    fp.courtyard(1.65, 1.95)
    fp.line((1.7, -1.55), (1.7, -1.15), "F.SilkS", .15)
    return fp


def hro_type_c_31_m_12() -> Footprint:
    """J1, HRO TYPE-C-31-M-12 (C165948). Copper, holes and mask are what the board has had since
    2026-12-11 (gen_pcb.py changed KiCad's footprint until 2026-12-23); the four stencil openings at
    the shell's legs are new. Origin and outlines are KiCad's, so the placement value stays.

    Land pattern: HRO drawing rev A, 2020-12-08, "Recommend P.C.B layout", measured from the line
    through the two pegs. Its reasons and the two places that are not HRO's nominal: gen_pcb.py at
    J1_PEG_Y, docs/hardware/footprints.md.

    Stencil openings at the shell's legs (option C, Norman, 2026-12-23). HRO gives none. JLCPCB's
    stencil standard (section 5) does not cut openings at through holes that the paste layer lacks,
    so they are drawn here. The paste lies over the slot and on the solder mask round the land and
    draws into the slot in reflow. Rear 1.00 x 3.00, front 1.525 x 1.85 mm, corners R0.10: at the
    0.10 mm stencil 0.299 and 0.281 mm3 of paste. The sizes are ours, not a maker's: the largest
    that keep 0.3 mm to J1's contact paste and to the nearest foreign copper. gen_fab.py and
    check_fab.py hold the same four openings as fixed values: change all three together.
    """
    assert STENCIL == 0.10
    peg_y = -2.60
    fp = Footprint("USB_C_Receptacle_HRO_TYPE-C-31-M-12",
                   "USB-C receptacle HRO TYPE-C-31-M-12, stencil openings at the shell's legs, 0.10 mm stencil",
                   "USB Type-C HRO TYPE-C-31-M-12", ref_at=(0, -5.645), value_at=(0, 5.1))
    for x, a, b in ((-4.7, -1.9, .1), (-4.7, 2, 3.9), (4.7, -1.9, .1), (4.7, 2, 3.9)):
        fp.line((x, a), (x, b), "F.SilkS", SILK_W)
    fp.line((-4.7, 3.9), (4.7, 3.9), "F.SilkS", SILK_W)
    fp.rect(-5.32, -5.27, 5.32, 4.15, "F.CrtYd", CRTYD_W)
    fp.rect(-4.47, -3.65, 4.47, 3.65, "F.Fab", FAB_W)
    fp.text("${REFERENCE}", (0, 0), "F.Fab")
    for sx in (-1, 1):
        fp.npth(sx * 2.89, peg_y, 0.60)
    # contacts from 0.50 to 1.64 mm behind the peg line, corners a quarter of the width
    y, length = round(peg_y - (0.50 + 1.64) / 2, 3), 1.14
    for name, x in (("A1", -3.20), ("A4", -2.40), ("A5", -1.25), ("A6", -.25), ("A7", .25), ("A8", 1.25),
                    ("A9", 2.40), ("A12", 3.20), ("B1", 3.20), ("B4", 2.40), ("B5", 1.75), ("B6", .75),
                    ("B7", -.75), ("B8", -1.75), ("B9", -2.40), ("B12", -3.20)):
        w = 0.60 if abs(x) > 2 else 0.30
        fp.pad(name, x, y, w, length, corner_r=w / 4)
    # shell slots: rear 0.60 x 1.70 (KiCad's place), front 0.60 x 1.40, 3.68 mm in front of the peg line,
    # 8.65 mm apart (HRO); 0.20 mm ring
    for sx in (-1, 1):
        fp.slot("SH", sx * 4.32, -3.13, 1.00, 2.10, 0.60, 1.70)
        fp.slot("SH", sx * 8.65 / 2, round(peg_y + 3.68, 3), 1.00, 1.80, 0.60, 1.40)
    for sx in (-1, 1):
        fp.paste(sx * 4.32, -3.50, 1.00, 3.00, corner_r=0.10)
        fp.paste(sx * 4.5875, 1.075, 1.525, 1.85, corner_r=0.10)
    fp.model(f"{MODELS}/USB_C_Receptacle_HRO_TYPE-C-31-M-12.wrl")
    return fp


FOOTPRINTS = (hro_type_c_31_m_12, discharge_bypass, reset_supervisor, ti_rpw0010a, esp32_c6_wroom_1, sgp41, bmp581, led_19_337, kinghelm_fpc_24, alps_skrtlbe010, ti_drv_wson6,
              vishay_veml6031x00, tdk_ics43434, hilink_ld2412_ld2410s)


def main():
    PRETTY.mkdir(parents=True, exist_ok=True)
    for build in FOOTPRINTS:
        fp = build()
        fp.write()
        print(f"{fp.name}: {len(fp.pad_numbers)} pads ({', '.join(sorted(set(fp.pad_numbers), key=lambda s: (not s.isdigit(), int(s) if s.isdigit() else 0, s)))})")
    (HW / "fp-lib-table").write_text(
        '(fp_lib_table\n\t(version 7)\n\t(lib (name "climasense") (type "KiCad") '
        '(uri "${KIPRJMOD}/lib/climasense.pretty") (options "") (descr "ClimaSense project footprints"))\n)\n',
        encoding="utf-8", newline="\n")
    # let KiCad re-save the library so the files are in its own formatting
    if Path(KICAD_CLI).exists():
        subprocess.run([KICAD_CLI, "fp", "upgrade", "--force", str(PRETTY)], check=True, capture_output=True)
    else:
        print(f"note: kicad-cli not found at {KICAD_CLI}; footprints left in generator formatting")


if __name__ == "__main__":
    main()
