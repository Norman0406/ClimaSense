#!/usr/bin/env python3
"""Create the ClimaSense revision 2.0 board: outline, slots, part placement, nets.

Revision 2.0 is revision 1.0 with the sensor island moved right by DX and an e-paper
display added above the components (see the block "Revision 2.0" below and docs/hardware/rev-2.0.md).

How to read this file: it grew by dated blocks. A block places, draws and comments the board as
it was on the block's date, and later blocks move, replace or remove what earlier ones set
(PLACEMENT, PREROUTED, SILK_LABELS, the test pads). A comment is true for its block's date only.
Examples of earlier blocks that are taken back further down: the Qwiic port's parts and copper (U9,
R15, L1_HOP), R5 as SENS_EN's pull-up, the display lines of EPD_LINES, PANEL_X0 = 10.8 and J5_X =
64.55, MIC_SD on IO0, the note that the microphone's clocks are not routed, "all sixteen test pads".
What the board has today is what list_pads.py prints from the board file (2026-12-12, pre-order
check: its claim audit read several of these comments as statements about today's board).

This must run with the Python that ships with KiCad (it needs the `pcbnew`
module):

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" hardware/rev-2.0/tools/gen_pcb.py

It reads build/netlist.net (written by check_schematic.py), loads every
footprint, assigns the nets to the pads, places the parts and routes the board
(route_board.py; pass --no-route to skip that). It overwrites
hardware/rev-2.0/climasense.kicad_pcb, so do not re-run it once the board has been
edited by hand in KiCad.

Options:
  --keep[=board]     reuse the copper of the previous board (default: the one about to be
                     overwritten) for every net whose pads did not move and whose hand-drawn
                     copper did not change; only the rest is routed. Ground is judged per pad.
  --reroute=A,B      with --keep: route these nets anew all the same.
  --seed=N           start order of the router (default ROUTE_SEED).
  --seeds=A-B        route with each of these seeds in parallel processes and keep the best
                     clean result (no open connection, audit_pcb.py passed, then no +3V3 track in the display
                     bundle, then fewest vias, then shortest tracks).
  --attempts=N       routing retries per seed.   --no-route: stop after placement.
  --out=file, --summary=file, --no-fill: used by --seeds for its worker processes.

Board coordinates below are millimetres from the top-left board corner,
x to the right, y down, seen from the component side, with the board in
landscape (antenna on the left, sensors on the right).
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

try:  # keep KiCad's debug alerts from popping up as dialogs
    import wx
    wx.DisableAsserts()
except Exception:
    pass

import numpy
import pcbnew
from pcbnew import FromMM, VECTOR2I

HW = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kisch import find, first, parse  # noqa: E402

KICAD_FOOTPRINTS = Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints")
PROJECT_FOOTPRINTS = {"climasense": HW / "lib" / "climasense.pretty"}
# KiCad's footprints for these parts name a 3D model that KiCad does not ship. They get the
# project's own model instead (written by gen_models.py), so that the 3D view shows every part.
PROJECT_MODELS = {
    "SW_Push_1P1T_XKB_TS-1187A": "SW_Push_XKB_TS-1187A",     # (1.0's buttons)
    "USB_C_Receptacle_HRO_TYPE-C-31-M-12": "USB_C_Receptacle_HRO_TYPE-C-31-M-12",
    "Sensirion_SCD4x-1EP_10.1x10.1mm_P1.25mm_EP4.8x4.8mm": "Sensirion_SCD4x",
    "Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad": "Sensirion_SHT4x",
}
BOARD_FILE = HW / "climasense.kicad_pcb"
NETLIST = HW / "build" / "netlist.net"
KICAD_CLI = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"

# --------------------------------------------------------------------------
# Board geometry
# --------------------------------------------------------------------------
ORIGIN = (100.0, 60.0)        # where the board's top-left corner sits on the KiCad sheet
W, H = 75.0, 34.0             # board size, landscape

# The board hangs on a wall in landscape: antenna to the left, USB cable down, so the top
# edge of this drawing is up. Zones, left to right:
#   0.0 - 26.0   ESP32 module turned 90 degrees, antenna at the left edge
#   26.5 - 48.0  USB-C on the bottom edge, power, buttons, Qwiic on the top edge
#   48.0 - 49.5  milled slot (three bridges)
#   49.5 - 75.0  sensor island. The two warm sensors (SCD41, SGP41) sit at the top, so
#                 their heat rises away; the SHT45 sits below them, on a tongue at the right
#                 edge, with nothing underneath it. The BMP581 is lower still, but far to
#                 the left, and gives off practically no heat
SLOT_X = (48.0, 49.5)
SLOTS_Y = ((3.0, 14.5), (19.5, 31.0))            # bridges remain at 0-3, 14.5-19.5 and 31-34

# SHT45 tongue: x 66-75, y 15.5-25.5. An L-shaped notch above and to its left and a
# straight notch below cut it free; a 4 mm neck at its lower-left corner (the side away
# from the CO2 sensor) holds it and carries its four tracks. Board outline along the
# right edge, top to bottom:
TONGUE_OUTLINE = ((W, 14.0), (64.5, 14.0), (64.5, 21.5), (66.0, 21.5), (66.0, 15.5), (W, 15.5),
                  (W, 25.5), (66.0, 25.5), (66.0, 27.0), (W, 27.0))
TONGUE_CUTOUTS = ((64.5, 14.0, W + 9, 15.5), (64.5, 14.0, 66.0, 21.5), (66.0, 25.5, W + 9, 27.0))
CUT_R = 0.75                                     # inner corners of the slots and cuts, all 1.5 mm wide
TONGUE_AREA = (63.2, 13.0, W, 28.0)              # only thin tracks in here
TONGUE_NECK_X = (64.5, 66.0)
# top to bottom in the order the tracks reach the sensor: ground goes round above it,
# the two I2C lines straight in, the supply round below it - so nothing has to cross
TONGUE_NECK_TRACKS = (("GND", 22.4), ("/I2C_SDA", 23.0), ("/I2C_SCL", 23.6), ("+3V3_SENS", 24.2))

MOUNTING_HOLES = ((3.5, 3.5), (3.5, 30.5), (71.5, 3.5), (71.5, 30.5))   # M3, in the corners

# The board is cut away under the module's antenna (2026-12-25, Norman), as Espressif's ESP32-C6 hardware design
# guidelines ask where the antenna does not stand past the board's edge: a notch in the left edge, x0, y0, x1, y1.
# It ends at the antenna's foot (x 6.3, 6 mm of the module) and reaches 1 mm past the module on both sides
# (y 8 to 26). The two ears that stay, 7 mm high, carry H1 and H2 for the case's screws: 1.9 mm of board beside
# each hole. Nearest copper: the pours at x 7.1, 0.8 mm away. The router needs no word of it: the antenna's
# keep-out (x 0 to 6.9) already covers the notch and its margin.
ANTENNA_NOTCH = (0.0, 7.0, 6.3, 27.0)
ANTENNA_NOTCH_R = 1.0          # inner corners, drawn round: a milling bit cannot cut them square

MODULE = (13.05, 17.0)         # ESP32 module centre; its antenna end is 0.3 mm inside the left edge
ROW_BOTTOM, ROW_TOP = 25.75, 8.25   # y of the two pad rows of the turned module


def pin_x(pin: int) -> float:
    """Board x of an ESP32 module pad. Pins 1-14 run left to right along the
    bottom row, pins 28 down to 15 run left to right along the top row."""
    col = pin - 1 if pin <= 14 else 28 - pin
    return round(MODULE[0] - 5.26 + col * 1.27, 3)


# ref: (x, y, rotation in degrees counter-clockwise)
PLACEMENT = {
    # --- MCU ---------------------------------------------------------------
    "U4": (*MODULE, 90),                     # module, antenna at the left edge
    # The two capacitors hang below the 3V3 pin with their supply pads on one vertical
    # line; the supply pad of the 10 uF is level with those of R6 and R8. The supply trunk ran
    # through all three pad centres in one straight line until 2026-12-08; now it passes below the
    # two resistors' lands (TRUNKS).
    "C5": (8.80, 29.55, 180),                # 22 uF at the 3V3 pin (lower since 2026-12-24, for C6 and C48)
    "C6": (8.785, 27.75, 180),               # 100 nF, between the pin and C5 (2026-12-24; behind C5 before)
    "C48": (10.2, 27.655, 270),              # 10 nF from EN to ground under the EN pin, EN land up (2026-12-24)
    "R6": (pin_x(3) + 1.2, 28.7, 90),        # EN pull-up
    # EN capacitor, its long side along the bottom edge, 2.9 mm from it: EN pad left, ground pad right
    # (2026-12-08, Norman; second pre-order check, B12: across the edge, a chip capacitor this close to the
    # rail takes the board's bending at depaneling along its length, which is how they crack)
    "C7": (pin_x(3) + 1.2, 31.1, 0),
    "R8": (pin_x(10), 28.7, 90),             # IO8 pull-up
    # The three LED resistors stand in the order of the LED's cathode pads above them
    # (blue, red, green), each between its pad and its module pin.
    "R9": (pin_x(20), 5.4, 90),              # LED red
    "R10": (pin_x(19), 5.4, 90),             # LED green
    "R11": (pin_x(21), 5.4, 90),             # LED blue
    "D1": (pin_x(20), 2.1, 90),              # status LED
    "R7": (pin_x(15), 5.4, 270),             # BOOT pull-up, its signal pad towards the pin
    # Fallback serial port: three holes in the corner above the module's serial pins (TXD0 is
    # pin 25, RXD0 pin 24), clear of the antenna keep-out on the left and the LED on the right.
    # From the left: GND, TX, RX; TX stands straight above its module pin.
    "J3": (pin_x(25), 4.0, 0),
    # Test pads for a multimeter, each next to its supply: 5 V below the buck converter (label beside it); the others have theirs below:
    # 3.3 V between the module and the USB connector, sensor 3.3 V at the I2C pull-ups, and ground.
    "TP1": (36.0, 19.1, 0), "TP2": (27.6, 24.2, 0), "TP3": (44.6, 19.0, 0), "TP4": (44.6, 23.4, 0),
    "SW2": (29.6, 4.5, 90),                  # BOOT / USER
    "SW1": (29.6, 13.5, 90),                 # RESET
    # --- USB input ---------------------------------------------------------
    # x ends in .05 so that the connector's pads, which sit on quarter millimetres, fall
    # on the 0.1 mm routing grid and their tracks leave them exactly centred
    "J1": (33.05, 30.8, 0),      # USB-C, opening to the bottom edge
    # The CC resistors sit straight above their connector pads and the ESD part straight
    # above the data pads, so every USB track can leave the connector without crossing.
    "U1": (32.5, 21.2, 90),      # ESD protection
    "R1": (31.8, 24.5, 90),      # CC1, centred over pad A5
    "R2": (34.8, 24.5, 90),      # CC2, centred over pad B5
    # --- regulators --------------------------------------------------------
    # The buck converter is turned so that its switch pin faces the inductor above it.
    # The input capacitor sits on its left as in TI's layout example: its supply pad
    # level with the converter's input pin, its ground pad below (see PREROUTED).
    "C1": (33.9, 16.4, 270),     # buck input
    "U2": (36.0, 16.4, 270),     # buck converter
    "L1": (36.0, 12.5, 90),      # inductor, centred over the switch pin
    "C2": (35.05, 9.0, 180),     # buck output, its supply pad centred over the inductor
    "R3": (38.0, 14.9, 270),     # feedback top
    "R4": (38.0, 17.3, 270),     # feedback bottom
    # SENS_EN pull-up: its supply pad on the 3.3 V line that runs down to the feedback
    # divider, its signal pad on the SENS_EN track that comes down beside it.
    "R5": (38.48, 13.2, 0),
    # The regulator's capacitors stand in line with its pins: input below the input and
    # ground pins, output above the output pin.
    "C3": (40.68, 18.6, 0),      # LDO input
    "U3": (41.2, 15.7, 90),      # sensor LDO
    "C4": (40.68, 12.8, 0),      # LDO output
    # --- I2C / Qwiic -------------------------------------------------------
    # --- Qwiic: connector, its own regulator, its pull-ups ------------------
    # Everything hangs on one vertical line below the connector's supply pin (x = 44.0):
    # pull-up, output capacitor, regulator output. The pull-ups lie directly below the
    # connector pads they serve.
    "J2": (43.5, 3.3, 180),      # Qwiic, opening to the top edge; pads SCL, SDA, 3V3, GND from the left
    "R17": (41.49, 7.3, 0),      # SCL pull-up: signal pad below the SCL pad
    "R16": (43.5, 7.3, 180),     # SDA pull-up: between the SDA pad and the supply pad
    "C16": (44.48, 8.6, 0),      # regulator output, on the supply line
    "U9": (44.95, 11.5, 90),     # Qwiic regulator, output pin on the supply line
    "C15": (44.775, 14.45, 0),   # regulator input (0603 since 2026-11-24): supply pad below the input pin
    "R15": (42.3, 12.01, 270),   # enable pull-down, left of the regulator, its signal pad on the enable track
    # Both pull-ups hang from the sensor supply where it runs to the bridge (y = 16.1):
    # supply pad on that line, signal pad below it. (Revision 2.0 moves them, see below.)
    "R12": (43.5, 16.61, 270),   # SDA pull-up
    "R13": (44.7, 16.61, 270),   # SCL pull-up
    # --- sensor island -----------------------------------------------------
    # SCD41, at the top. Turned a quarter turn clockwise on 2026-12-05 (Norman): its left and right
    # pin rows carry nothing, and they now face the top and bottom edges. The pins that are wired
    # (6, 7, 9, 10: ground, supply, SCL, SDA; 19, 20: emitter supply and its ground) are on the left
    # and right sides, 4.6 mm or more from the top edge, the edge an assembly rail is snapped off at
    # (pins 19 and 20 stood 2.4 mm from it), and the bus, which comes over the bridge at the lower
    # left, runs straight into the left side.
    "U6": (57.0, 7.5, 270),
    # Both capacitors are centred on the pair of pins they serve (ground 6 / supply 7 at
    # the bottom, ground 20 / emitter supply 19 at the top).
    # 10 uF. Upright where the bus comes over the middle bridge (2026-12-05): ground runs into its
    # upper pad, the supply into its lower pad, and both go on from the pads up the strip to pins 6
    # and 7, 11.6 mm of track for the supply and 10.3 mm for ground (it lay below the sensor, 3 mm from
    # those pins, while they were in the bottom row). At the sensor's 205 mA peak the island's supply
    # and ground tracks drop about 19 mV, 15 mV before.
    # Upright it lies along the slot, so the island flexing on its bridges does not bend it along
    # its length.
    # 1.5 mm right of where the bridge's supply row ends since the risk review of 2026-12-09
    # (Norman, after a to-scale picture): its ground land stood 0.38 mm from the end of the upper
    # slot, where the middle bridge leaves the island and the stress concentrates when the island
    # bends (Murata: keep MLCCs away from such places); now 1.88 mm. Its courtyard clears the
    # SCD41's by 0.47 mm. The bridge's rows and the lanes up the strip are drawn on to it.
    "C9": (52.1, 15.1, 90),
    # 100 nF of the emitter supply: right of the sensor beside pins 20 and 19, upright, each pad level
    # with its pin, 4.8 mm from the top edge (2026-12-05, with the sensor's turn; it stood above the
    # pins 1.1 mm from the top edge, then for some hours left of the sensor with two tracks of
    # 10.8 mm along the sensor's top).
    "C10": (63.0, 5.725, 90),               # 0.1 mm lower since 2026-12-09 (Norman): its supply pad on pin 19's line
    # SGP41, next to the SCD41. Since 2026-12-06 (placement variant F, docs/research/
    # microphone-and-light-sensor.md) 2.3 mm further right and 0.7 mm higher, with its three parts
    # at the same offsets: the light sensor takes the top edge above it, and a hood of the case
    # covers it. (It stood at 66.0 / 10.0, its parts at 69.6 / 8.6, 69.6 / 10.0 and 63.3 / 9.68.)
    "U7": (68.3, 9.3, 0),
    # Heater supply capacitor and filter resistor on the right, one above the other, so that
    # their 3.3 V pads are neighbours.
    "C12": (71.9, 7.9, 0),       # heater supply capacitor
    "R14": (71.9, 9.3, 0),       # filter resistor
    # The filter capacitor stands on the other side, in the gap towards the SCD41, right
    # beside the supply pin (1) and the ground pin (2) it works for.
    "C11": (65.6, 8.98, 270),
    # BMP581: placed so that every pad's centre line is on the 0.1 mm grid (its pads sit
    # 0.5 mm apart along the rows, 0.25 mm off the centre on the sides), and its stubs
    # (drawn by hand in PREROUTED) leave them straight and centred. At 55.05 / 25.0, as on 1.0, every track
    # met its pad 0.05 mm off centre.
    "U8": (55.0, 24.95, 0),
    "C13": (58.0, 25.7, 0),
    "C14": (58.0, 24.3, 0),
    "U5": (71.8, 19.0, 0),       # SHT45 on its tongue, below the two warm sensors
    "C8": (74.0, 19.0, 90),      # beyond the sensor, level with its supply and ground pads
    # Microphone and light sensor (2026-12-06, placement variant F, docs/research/
    # microphone-and-light-sensor.md; x here is in revision 1.0's frame, +28 on the board).
    # ICS-43434 in the island's bottom strip, where the board name stood, its sound hole down at
    # 88.8 / 29.25 over the case's funnel. y puts its row of SCK and L/R on the 0.1 mm grid (28.0),
    # so the router can reach SCK's via; the other row is at 27.18, the port at 29.25.
    "U11": (60.8, 28.542, 0),
    # its 100 nF on the right, upright, pad 1 (3.3 V) up at 28.72, pad 2 (ground) down at 29.68 level
    # with the sound port's ring: TDK wants it close to the ground pin (the ring), on the same layer,
    # with no vias between (DS-000069, 9 and fig. 12). Beside the ring and not above the part, because
    # above it the three signal pins leave.
    "C30": (62.9, 29.4, 270),     # upright right of the microphone, outside its courtyard (2026-12-24, MIC_LOCAL)
    # SD's 100 kOhm pull-down right above the SD pin (pad 1 at 88.8 / 25.7, straight above it)
    "R25": (61.31, 25.7, 0),
    # VEML6031X00 at the top edge above the SGP41, its copper 1.0 mm from the edge, its 100 nF
    # left of it on the supply pin's (6) line, lying along the edge since 2026-12-09 (Norman, after a
    # to-scale picture: upright it stood across the edge, its land 2.4 mm from it, bent along its length
    # when the rail comes off; now 2.7 mm and along it); its supply land (pad 1) on the right, on a grid
    # line, the ground land on the left at the end of the island ground's diagonal.
    "U12": (66.8, 2.45, 0),
    "C31": (63.92, 3.05, 180),
}

# The board hangs with the USB cable down. Arrow on the silkscreen, right of the USB connector:
# x, y of the tip, length of the head, y of the tail. "Up" is printed below the tail, in the
# size and on the line of the board name.
UP_ARROW = (43.5, 28.0, 0.9, 30.4)

# the board name and the "Up" under the arrow stand on one line, in one size
NAME_Y = 32.2
# JLCPCB's smallest silkscreen (capabilities page, read 2026-11-24): letters 1.0 mm high, lines
# 0.15 mm wide. Labels are drawn at least that high, and the outlines that library footprints
# bring along (0.12 mm) are widened when a part is placed.
SILK_TEXT_MIN, SILK_LINE_MIN = 1.0, 0.15
# The lettering is drawn 0.1 mm higher and 0.04 mm bolder than those limits, so that it does not stand
# on them (2026-12-14, review-fix: every letter was exactly at JLCPCB's minimum); the stroke keeps
# JLCPCB's preferred 1:6 of the height or better. The test pads' labels on the back and the outlines stay at 0.15 mm: the labels have no room
# (TP_LABELS below), at 0.18 the SGP41's pin-1 mark has no room between its lands, and the project's own footprints would differ from their
# library.
SILK_TEXT, SILK_STROKE = 1.1, 0.19
NAME_SIZE = SILK_TEXT
# JLCPCB's least distance from silkscreen to a pad (capabilities page, "Pad to Silkscreen"): the
# library outlines come to 0.08 mm of the pads once they are 0.15 mm wide, so every footprint's
# outline is cut back where it comes nearer than this to a solder mask opening on its side, a test
# pad's ring is drawn that much wider, and a pin-1 mark is moved off (clear_silk; 2026-12-08,
# second pre-order check). A piece of outline shorter than its own width is left out: it would
# print as a dot.
SILK_TO_PAD = 0.15
# The footprints' outlines end this far inside the board's edge (clip_silk_to_board, 2026-12-24, F17).
SILK_TO_EDGE = 0.1
# C11's outline gives way to the SGP41's (U7) beside it, by KiCad's 0.1 mm between silkscreen
# items (m_SilkClearance below); until 2026-12-08 both kept their library's 0.12 mm lines for it.
SILK_YIELDS = {"C11": ("U7",)}
# text, x, y, height - each button label sits directly below its button
SILK_LABELS = (
    # numbering: see "Revision naming" in docs/decisions.md. In the strip below the module.
    ("ClimaSense Rev 2.0", 19.8, NAME_Y, NAME_SIZE),
    # (1.0's sensor header J4 and its labels are gone in revision 2.0)
    ("BOOT", 29.6, 9.0, 0.8),
    ("RESET", 29.6, 17.95, 0.8),
    ("QWIIC", 37.3, 3.3, 0.8),
    # the pins of the fallback serial port, each above its hole
    ("GND", 9.06, 2.3, 0.8),
    ("TX", 11.6, 2.3, 0.8),
    ("RX", 14.14, 2.3, 0.8),
    # the test pads, each below its pad (3VS: the sensors' 3.3 V)
    ("5V", 37.7, 19.1, 0.8),
    ("3V3", 27.6, 22.6, 0.8),
    ("3VS", 44.6, 20.7, 0.8),      # moved with TP3 in revision 2.0 (below)
    ("GND", 44.6, 25.1, 0.8),
    # sensor names: below the part, like the button labels; the SCD41's centred under it (since
    # 2026-12-07; it stood right of its 10 uF capacitor). The SGP41's is replaced further down.
    ("SCD41", 57.0, 13.9, 0.8),
    ("SGP41", 68.3, 6.9, 0.8),
    ("BMP581", 55.0, 22.9, 0.8),
    ("SHT45", 71.8, 21.1, 0.8),
)

POWER_NETS = ("GND", "VBUS", "+5V", "+3V3", "+3V3_SENS", "+3V3_QWIIC")
# Push buttons have two legs per terminal, joined inside the part. KiCad is told so, and
# the router does not draw a track between them: that track would wall off the space
# under the button, which other tracks need.
INTERNALLY_JOINED = ("SW1", "SW2")

# --------------------------------------------------------------------------
# Tracks drawn by hand
# --------------------------------------------------------------------------
# The router finds legal paths, not good ones. These few connections matter too much
# to leave to it. Each group joins the listed pads of one net; the tracks are
# (width, points) on the top layer, points on the 0.1 mm grid, segments at 0/45/90
# degrees. (width, points, "bottom") puts a track on the bottom layer, and `vias` lists
# the vias such tracks end on. KiCad's rule check verifies clearances and that the pads
# really end up connected.
# The Qwiic supply's test pad (TP25), on the back, under the regulator between its output pin and its
# unused pin, 0.3 and 0.4 mm from their pads. (Tried first: left of the output pin, at 42.9. There the
# pad stood in the strip the sensor bus and SENS_EN come down on the bottom layer, and I2C_SCL stayed
# open in three of eight seeds.)
QWIIC_PAD = (44.9, 10.4)
USB_PAD = (35.4, 22.1)         # VBUS's test pad (TP23), on the back, on the via where VBUS comes up (beside the fuse, while there was one)
# Protection switch U10 (TPS25200, 2026-12-06; gen_schematic.py has what it does and why), where the
# series resistor R23 of 2026-12-05 stood, with its three small parts round it. Turned so that its
# input pin (6) faces the connector and its output pin (1) the regulators: from the left, the upper
# row is fault (3, open), limit (2), output (1), the lower row enable (4), ground (5), input (6).
# At 42.85 its outer pins stand on the 0.1 mm grid at 42.2 and 43.5, and the tracks into the middle
# pins, at 42.9, lie inside their 0.3 mm lands.
#   VBUS comes along its old diagonal from where the connector's two supply pads meet, passes the
#   lower pad of R24 (the enable pull-up, upright below the enable pin), turns up into the input
#   pin, and a branch goes right into C29's lower pad: the capacitor stands upright beside the
#   chip, 0.9 mm of track from the input pin.
#   Ground: pin 5 into the exposed pad's land, and from that land out of the chip's right side
#   into C29's upper pad, 0.5 mm wide (TI: the pad to ground "using wide and short copper"), with
#   two vias, one above the capacitor and one right of it. No via in the pad (gen_footprints.py).
#   R23 (limit, 60.4 k since 2026-12-09; 71.5 k the day before) lies above the limit pin, its pad 1 over the pin and its ground pad to the
#   left of it: 1.0 mm of track between its pad and the pin's land (TI: as short as possible).
#   It lies, and to the left, to keep the chip's pin-1 mark free: the mark is a triangle above the
#   output pin, its base from 43.2 to 43.8 at y 22.5, its tip at 43.5 / 22.9 (Norman, 2026-12-06;
#   R23 stood upright at first, its lower pad 0.02 mm from the mark, then 0.4 mm higher).
#   The output cannot reach the regulators on the top layer: the display's RST line runs between
#   them, and the fuse used to bridge it. It goes up under the mark and right to a via 0.4 mm
#   clear of the mark's corner (at 44.0 at first: its copper lay 0.1 mm into the mark; Norman,
#   2026-12-06), and on the bottom layer
#   under the RST line: 0.4 mm wide, up at x 44.5, on a diagonal to x 44.0 and along exactly the
#   lane the router had used for the regulators' 5 V on the board of 2026-12-05 (the diagonal into
#   x 42.7 at y 19.5 and up). Tried first: 0.6 mm wide and at x 42.7 from y 21.2 on. That closed
#   the lane beside it, at x 42.1, to the sensor lines that come down there on the bottom layer
#   (BMP_INT, SDA, SENS_EN), and none of twelve seeds routed the board. Up through one more via
#   and on the top layer to the via of the 5 V test pad, where the buck converter's feed begins.
#   One via at each end, as everywhere else on the board (two side by side at first, "so that no
#   single via carries the board": no document asks for that, the board's other supplies and all
#   its signals go through single vias, and JLCPCB tests every net; taken out again, Norman,
#   2026-12-06). A 0.3 mm via has the copper of a 0.5 mm track. The bottom-layer run is 6.2 mm
#   long, about 7.5 mOhm: 7.5 mV and 7.5 mW at 1 A. (Its first 1.9 mm were
#   0.6 mm wide until 2026-12-07, when Norman's review asked why it narrows: 0.6 mm all the way
#   does not fit, a +3V3 track and via run 0.4 mm from the narrow part's centre line, and the
#   wider start bought less than 1 mOhm.)
SWITCH = (42.85, 24.4)
TP1_VIA = (40.0, 19.6)
SWITCH_OUT_VIAS = ((44.5, 22.5), (42.7, 17.1))
SWITCH_OUT_TRACKS = (
    (0.3, ((43.5, 23.4), (43.5, 23.0))),                                   # out of the pin, as wide as its land
    (0.4, ((43.5, 23.0), (44.0, 22.5), (44.5, 22.5))),
    # On to the start of the sensor regulator's feed (PLUS5_FEED), round C29 on the right, 0.4 mm
    # (2026-12-08, Norman): drawn so that the copper never sets the switch's limit, up to R23
    # 45.3 k (2.33 A at most). Left to the router this was 0.2 mm, which a fault held just under
    # that limit would warm by 118 K (IPC-2152 figure 5-2, still air, no planes); 0.4 mm rises
    # 42 K, under the 45 K that keeps it at 85 C in 40 C air.
    (0.4, ((44.5, 22.5), (45.5, 22.5), (47.0, 24.0), (47.0, 26.2), (45.7, 27.5))),
    (0.4, ((44.5, 22.5), (44.5, 21.3), (44.0, 20.8), (42.7, 19.5), (42.7, 17.1)), "bottom"),  # under the RST line,
                                                                                            # in the router's old lane
    (0.4, ((42.7, 17.1), (42.5, 17.1), TP1_VIA)),                          # to the 5 V test pad's via
)
PREROUTED = (
    # Buck converter, following TI's layout example for the TPS62A01 (datasheet fig. 8-24).
    # Top row of U2 from the left: input, switch, ground. Bottom row: enable, feedback, n.c.
    # (The feed and the 5 V test pad are part of the protection switch's output since 2026-12-06,
    # one group with it: see SWITCH below. Until then the feed began on the fuse's pad at 38.9 / 20.5.)
    dict(net="+5V", pads=("C1.1", "U2.3", "U2.4", "TP1.1", "U10.1"), vias=SWITCH_OUT_VIAS + (TP1_VIA,), tracks=(
        (0.4, ((33.9, 15.7), (35.4, 15.7))),                     # input capacitor straight into the input pin
        # feed from the 5 V test pad's via, round the capacitor. It turns up at x 33.3, on a 45 degree line
        # between C1's ground pad (0.20 mm) and C33's 5 V land (0.22 mm), so that it passes that land and
        # does not run through it (2026-12-08, Norman: pad balance; it turned at 32.9, on C33's land)
        (0.4, (TP1_VIA, (38.0, 19.6), (36.8, 18.4), (33.3, 18.4), (32.5, 17.6), (32.5, 15.9), (32.9, 15.5),
               (33.9, 15.5))),
        (0.2, ((35.5, 17.1), (35.5, 18.4))),                     # enable pin onto the feed (no current)
        *SWITCH_OUT_TRACKS,
    )),
    dict(net="GND", pads=("U2.1", "C1.2"), tracks=(
        # ground pin to the capacitor: between the pad rows, then into the middle of the pad's edge
        (0.3, ((36.5, 15.7), (36.5, 16.2), (36.3, 16.4), (35.2, 16.4), (35.0, 16.6), (35.0, 16.9), (34.6, 17.3),
               (33.9, 17.3))),
    )),
    # feedback: out below the pin, round the unused pin 6, into the divider from its left;
    # short, and on the far side of the converter from the switch node
    dict(net="Net-(U2-FB)", pads=("U2.5", "R4.1", "R3.2"), tracks=(
        (0.2, ((36.0, 17.1), (36.0, 17.6), (36.2, 17.8), (37.0, 17.8), (37.3, 17.5), (37.3, 17.1), (37.6, 16.8),
               (38.0, 16.8))),
        (0.2, ((38.0, 16.8), (38.0, 15.4))),
    )),
    # switch pin, inductor and output capacitor stand in one line above the converter
    dict(net="Net-(U2-SW)", pads=("U2.2", "L1.1"), tracks=(
        (0.3, ((36.0, 15.7), (36.0, 13.5))),                     # switch node, as wide as the pin allows
    )),
    dict(net="+3V3", pads=("L1.2", "C2.1"), tracks=(
        (0.6, ((36.0, 11.5), (36.0, 9.0))),                      # inductor straight into the output capacitor
    )),
    # SCD41: its datasheet wants the two supply pins joined close to the sensor. One track runs
    # from the supply pin (7, left side) under the package between the centre pad and the unused
    # pads to the emitter supply pin (19, right side) and its 100 nF capacitor. It follows the pins'
    # centre lines, which are off the grid. The points are those of revision 1.0's link, turned a
    # quarter turn clockwise with the sensor about its centre (57.0 / 7.5): (x, y) -> (64.5 - y, x - 49.5).
    # At a corner of the centre pad it passes the sensor's vent ("thermal relief hole", 0.25 mm,
    # now at 54.06 / 10.44). The datasheet keeps a circle of 0.6 mm round that hole free of solder and
    # flux (SCD4x datasheet v1.7, figure 4b). The track is therefore thin there and cuts the corner.
    # Since 2026-12-08 (the independent review's B1) the link is 0.3 mm wide, 0.4 before, so that the
    # centre land's solder mask opening can be Sensirion's 5.0 mm: 0.15 mm of mask between the link and
    # that opening, 0.2 to the pins' openings. The corner is 0.15 mm wide (0.2 before) and its diagonal
    # 0.07 mm nearer the hole: 0.18 mm from the opening's rounded corner (0.14 from a sharp one), its
    # copper 0.335 mm from the centre of the hole (0.38 before).
    # The strip left of the sensor, between the slot and the sensor's lands, carries four tracks
    # side by side in the order they have on the bridge, so that none crosses another: ground
    # outermost into pin 6 (the top one), the supply into pin 7, SCL into pin 9; SDA enters pin 10
    # from below. No via stands beside the sensor's lands.
    # Every point of these that the router can attach to lies on the 0.1 mm grid (the first drawing
    # had SDA at x 52.85 and the supply at 51.65: where the router joined them, KiCad saw no
    # connection). Only the link under the package and the track ends inside the pins' lands are
    # off it; the pins lie on quarter millimetres.
    dict(net="+3V3_SENS", pads=("C9.1", "U6.7", "U6.19", "C10.1"), vias=((63.0, 7.3),), tracks=(
        # from the 10 uF's lower pad, where the bridge's row ends, round its right side, into the strip
        # and up to pin 7 (since 2026-12-09 with C9 1.5 mm right: the same shape, the diagonal 1.5 mm
        # longer, the bridge's row 1.5 mm longer; its corner 0.18 mm clear of the pad, so that only the
        # row and this track touch the pad, as many as its ground pad has)
        (0.3, ((52.1, 16.1), (53.0, 16.1), (53.2, 15.9), (53.2, 13.5), (50.6, 10.9), (50.6, 6.6), (50.95, 6.25),
               (53.0, 6.25))),
        (0.3, ((53.0, 6.25), (54.0, 6.25), (54.2, 6.45), (54.2, 9.8))),
        (0.15, ((54.2, 9.8), (54.2, 10.0), (54.5, 10.3), (54.7, 10.3))),
        (0.3, ((54.7, 10.3), (59.6, 10.3), (59.8, 10.1), (59.8, 6.45), (60.0, 6.25), (61.0, 6.25))),
        (0.3, ((61.0, 6.2), (63.0, 6.2))),             # pin 19 straight into the 100 nF's lower pad (a step of 0.1 mm until 2026-12-09)
        # and on down to a via 0.9 mm below that pad: the SGP41's supply leaves from here on the bottom
        # layer, because the island's ground runs between the two parts on the top (left to the router,
        # this via stood 0.1 mm from the capacitor's pad)
        # 0.2 mm since 2026-12-13, as wide as the SGP41's supply that the router joins to it: the step from
        # the link's 0.3 mm lies in the capacitor's land (Norman: no knobs)
        (0.2, ((63.0, 6.2), (63.0, 7.3))),
    )),
    dict(net="GND", pads=("C9.2", "U6.6"), tracks=(
        # from the bridge into the 4.7 uF's upper pad, at 0.4 mm like the bridge's ground row, on its centre
        # line (2026-12-13, Norman: the island's inputs as wide as its supply; 0.2 mm before)
        (0.4, ((50.0, 15.0), (50.71, 14.29), (52.1, 14.29))),
        # from that pad up the strip into pin 6, on the diagonal where the supply's lies, 1.06 mm from it
        (0.3, ((52.1, 14.29), (51.6, 13.79), (51.6, 13.4), (50.1, 11.9), (50.1, 5.3), (50.4, 5.0), (53.0, 5.0))),   # from the land's centre (2026-12-13)
    )),
    # pin 20 into the 100 nF's upper pad; the router takes the island's ground on from that pad on the top layer
    dict(net="GND", pads=("U6.20", "C10.2"), tracks=(
        (0.3, ((61.0, 5.0), (62.3, 5.0), (62.5, 5.2), (63.0, 5.2))),
    )),
    dict(net="I2C_SCL", pads=("U6.9",), tracks=(
        (0.2, ((52.2, 16.7), (52.2, 12.9), (51.1, 11.8), (51.1, 9.1), (51.4, 8.8), (53.0, 8.8))),)),
    dict(net="I2C_SDA", pads=("U6.10",), tracks=(
        (0.2, ((52.8, 17.2), (52.8, 10.0))),)),
    # SGP41 filter capacitor: straight across into the supply pin and the ground pin
    # (moved with the SGP41 by 2.3 / -0.7 on 2026-12-06)
    dict(net="SGP_VDD", pads=("C11.1", "U7.1"), tracks=(
        (0.3, ((65.6, 8.5), (67.1, 8.5))),
    )),
    # and on from pin 2 into the centre land, 0.25 mm wide as the router's tab from pin 4 (2026-12-08, second
    # pre-order check, B4: the router's tab took pin 2's whole 0.4 mm height, which with this link gave pin 2
    # 0.7 mm of copper against 0.3 on the other pins; route_board.py draws no tab where one is drawn by hand)
    # Follow the island return through the bend so the two widths share one centre line.
    dict(net="GND", pads=("C11.2", "U7.2", "U7.7"), tracks=(
        (0.3, ((65.6, 9.5), (66.1, 9.5), (66.3, 9.3), (67.1, 9.3))),
        (0.25, ((67.1, 9.3), (67.9, 9.3))),
    )),
    # BMP581 (U8, centre 55.0 / 24.95, pads 0.30 x 0.325 mm on 0.5 mm pitch): a stub of
    # 0.15 mm after final trimming, narrower than the pad, leaves every pad straight out from its centre. Pads of
    # one net side by side are joined out there: the two ground pads at the top, the two
    # supply pads in each corner round the corner. Bosch (BST-BMP5xy-HS000-00, section 3.2):
    # no traces under the sensor; the stubs only cross the 0.075 mm between a pad's outer end
    # and the package's edge.
    # Pads, counter-clockwise from pin 1 at the top left: 1 supply, 2 SCL (left side);
    # 3 GND, 4 SDA, 5 supply (bottom); 6 supply, 7 INT (right side); 8 GND, 9 GND,
    # 10 supply (top). Drawn on 2026-11-30; the router had joined pad 8 to pad 9 by a
    # dog-leg, run SCL and a supply join under the package's rim, and ended a 0.4 mm
    # ground track on pad 9.
    # Keep the routing envelope at 0.2 mm. narrow_pressure_exits trims
    # the ten straight segments before filling, leaving 0.225 mm exposed
    # per exit in the 2.30 mm mask opening.
    dict(net="+3V3_SENS", pads=("U8.1", "U8.10"), tracks=(
        (0.2, ((54.2375, 24.7), (53.6, 24.7), (53.6, 23.7), (53.8, 23.5), (54.5, 23.5), (54.5, 24.1875))),
    )),
    dict(net="I2C_SCL", pads=("U8.2",), tracks=(
        (0.2, ((54.2375, 25.2), (53.3, 25.2))),      # ends 0.4 mm outside the area the router keeps out of
    )),
    # SDA runs straight down into the open space below the package, past the ground via
    # beside it, so that nothing can wall it in; it needs no via
    dict(net="I2C_SDA", pads=("U8.4",), tracks=(
        (0.2, ((55.0, 25.7125), (55.0, 27.2))),
    )),
    dict(net="+3V3_SENS", pads=("U8.5", "U8.6"), tracks=(
        (0.2, ((55.5, 25.7125), (55.5, 26.4), (56.2, 26.4), (56.4, 26.2), (56.4, 25.2), (55.7625, 25.2))),
    )),
    # (Pin 7, the interrupt, is not wired to the module since 2026-12-06: its line IO0 carries the
    # microphone's data. Until then a stub left it through a via at 56.7 / 24.3.)
    # (2026-12-12: C14 left this group's side of the sensor for the supply pins; the block after _moved,
    # further down, moves it and redraws its two links. What follows describes the copper before that.)
    # Ground of the sensor and its two capacitors, all drawn here: left to the router, the
    # pads were walled in by the supply line in every seed. The top pair runs along y 23.5
    # (0.39 mm above C14's supply pad); C14's ground pad takes a stub down from it, and the run
    # goes on right of both capacitors and into C13's ground pad from the right (2026-12-09,
    # Norman: pad balance). Until then it ran straight down through C14's ground pad, which took
    # 0.4 mm of copper against the 0.2 mm supply track ending in its other pad (JLCPCB's note on
    # tombstoning asks for the same width at both ends); C13's two pads each take a line in and
    # out. Pad 3, boxed in between the SCL and SDA stubs, drops through a via and comes back up
    # under C13's ground pad along the bottom layer, below the package; SDA crosses it on the top.
    dict(net="GND", pads=("U8.3", "U8.7", "U8.8", "U8.9", "C14.2", "C13.2"), vias=((54.2, 26.6), (58.5, 26.6)), tracks=(
        (0.2, ((55.0, 24.1875), (55.0, 23.5), (58.7, 23.5), (59.2, 24.0), (59.2, 25.5), (59.0, 25.7), (58.5, 25.7),
               (58.5, 26.6))),
        (0.2, ((58.5, 23.5), (58.5, 24.3))),
        (0.2, ((55.5, 23.5), (55.5, 24.1875))),
        # Pin 7 (INT) to ground since 2026-12-07 (second pre-order check): Bosch, BST-BMP581-DS004-13
        # section 6.2, "if the INT pin is not used, it is recommended to connect it to GND", with
        # INT_CONFIG.int_en kept disabled (its reset value; the firmware never writes the register).
        # Its stub leaves the land like the other nine, 0.225 mm bare in the window, and turns up
        # to the ground run at y 23.5, 0.3 mm clear of the supply corner at 56.4 / 25.2.
        (0.2, ((55.7625, 24.7), (56.4, 24.7), (56.4, 23.5))),
        (0.2, ((54.5, 25.7125), (54.5, 26.3), (54.2, 26.6))),
        (0.2, ((54.2, 26.6), (58.5, 26.6)), "bottom"),
    )),
    # SHT45: its capacitor sits beyond the sensor, level with the two supply pads. The
    # links start at the outer end of the pads, clear of the no-track area under the part.
    dict(net="+3V3_SENS", pads=("U5.3", "C8.1"), tracks=(
        (0.2, ((72.7, 19.4), (74.0, 19.4))),
    )),
    dict(net="GND", pads=("U5.4", "C8.2"), tracks=(
        (0.2, ((72.7, 18.6), (74.0, 18.6))),
    )),
    # Qwiic: the supply runs in one line from the regulator's output up through the output
    # capacitor and the SDA pull-up into the connector's supply pad, and on over the top of
    # the connector's pads to the SCL pull-up. Each signal pad is joined straight down to
    # its pull-up; the module's tracks arrive from below.
    # (2026-12-05: a stub from the regulator's output pin to a via under the regulator carries the
    # supply's test pad on the back, TP25)
    dict(net="+3V3_QWIIC", pads=("U9.5", "C16.1", "R16.1", "J2.2", "R17.1", "TP25.1"), vias=(QWIIC_PAD,), tracks=(
        (0.4, ((44.0, 10.4), (44.0, 5.3))),
        (0.4, ((44.0, 10.4), QWIIC_PAD)),
        (0.2, ((44.0, 5.3), (44.0, 3.9), (43.8, 3.7), (41.2, 3.7), (41.0, 3.9), (41.0, 7.3))),
    )),
    # The three Qwiic signals run side by side from the module's corner pins to the
    # connector block without changing layer: up past the BOOT pull-up, under the BOOT
    # button between its pad rows, down in front of the connector, and into the pull-ups
    # from below. Left to the router they dived under the 3.3 V branch and the BOOT track.
    dict(net="QWIIC_SCL", pads=("U4.18", "R17.2", "J2.4"), tracks=(
        (0.2, ((20.5, 8.2), (20.5, 3.7), (21.0, 3.2), (39.2, 3.2), (40.2, 4.2), (40.2, 7.6), (40.6, 8.0), (42.0, 8.0),
               (42.0, 7.3))),
        (0.2, ((42.0, 7.3), (42.0, 5.3))),
    )),
    dict(net="QWIIC_SDA", pads=("U4.17", "R16.2", "J2.3"), tracks=(
        (0.2, ((21.8, 8.2), (21.8, 4.2), (22.3, 3.7), (38.2, 3.7), (39.7, 5.2), (39.7, 8.1), (40.1, 8.5), (43.0, 8.5),
               (43.0, 7.3))),
        (0.2, ((43.0, 7.3), (43.0, 5.3))),
    )),
    # SENS_EN shares that run (it comes from the fourth corner pin) and then drops down
    # between the buck converter and the sensor regulator to its pull-up.
    dict(net="SENS_EN", pads=("U4.16", "R5.2"), tracks=(
        (0.2, ((23.0, 8.2), (23.0, 4.7), (23.5, 4.2), (37.0, 4.2), (39.0, 6.2), (39.0, 13.2))),
    )),
    dict(net="+3V3", pads=("R5.1", "R3.1"), tracks=(
        (0.2, ((38.0, 13.2), (38.0, 14.4))),
    )),
    # Qwiic enable: pull-down and regulator pin joined above the regulator; the track from
    # the module (pin 12, on the far side) is left to the router.
    dict(net="QWIIC_EN", pads=("R15.1", "U9.3"), tracks=(
        (0.2, ((42.3, 11.5), (45.9, 11.5), (45.9, 12.6))),
    )),
    # USB data lines at the connector. It has two pads for each line, in the order D-, D+,
    # D-, D+ from the left, so one line has to change layer to join its pair, and nothing
    # may run on the top layer under the connector's metal shell. Both pairs are therefore
    # joined above the pads. D- stays on the top layer: a loop round the inner D+ pad, and
    # from the loop straight up into the protection part U1. D+ leaves that loop through a
    # via inside it. On the bottom layer one short link takes it to a second via, where the
    # track from the outer D+ pad ends, and another to a third via next to U1's D+ pin.
    # The router connects the ESP32 to this copper.
    dict(net="USB_DN", pads=("J1.B7", "J1.A7", "U1.3"), tracks=(
        (0.2, ((32.3, 26.8), (32.3, 25.8), (32.4, 25.7), (32.4, 24.7), (32.5, 24.6), (33.5, 24.6), (33.6, 24.7),
               (33.6, 25.6), (33.3, 25.9), (33.3, 26.8))),
        (0.2, ((33.45, 24.6), (33.45, 22.337))),             # along pin 3's centre line
    )),
    dict(net="USB_DP", pads=("J1.A6", "J1.B6", "U1.1"), vias=((33.0, 25.3), (34.0, 23.8), (30.8, 22.8)), tracks=(
        (0.2, ((32.8, 26.8), (32.8, 25.6), (33.0, 25.4), (33.0, 25.3))),
        (0.2, ((33.8, 26.8), (33.8, 26.0), (34.0, 25.8), (34.0, 23.8))),
        (0.2, ((30.8, 22.8), (30.8, 22.7), (31.2, 22.3), (31.55, 22.3))),
        (0.2, ((33.0, 25.3), (33.0, 24.8), (34.0, 23.8)), "bottom"),
        (0.2, ((33.0, 24.8), (31.0, 22.8), (30.8, 22.8)), "bottom"),
    )),
    # ESP32 supply pin to its two capacitors. Since 2026-12-24 (review finding F30) the 100 nF C6 stands
    # first, 2.0 mm from the pin, and C5 behind it; until then C6 hung behind C5, 5.9 mm from the pin.
    # The track is 0.4 mm wide through C6's land, narrower than the land (0.53 mm), so that the land keeps
    # its own outline and takes no more copper than the ground land; 2 mm of it add under 1 mOhm.
    # Higher up C6 would lie on the module's pin 1 mark. Each capacitor's ground land has its own via.
    dict(net="+3V3", pads=("U4.2", "C5.1", "C6.1"), tracks=(
        (0.6, ((9.1, 25.8), (9.1, 26.5))),
        (0.4, ((9.1, 26.5), (9.25, 26.65), (9.25, 29.05), (9.75, 29.55))),
    )),
    dict(net="GND", pads=("C6.2",), vias=((7.5, 27.95),), tracks=(
        (0.3, ((8.32, 27.75), (7.7, 27.75), (7.5, 27.95))),)),
    dict(net="GND", pads=("C5.2",), vias=((7.9, 30.65),), tracks=((0.4, ((7.9, 29.55), (7.9, 30.65))),)),
    # C48's ground land takes its own short track to its own via
    dict(net="GND", pads=("C48.2",), vias=((10.75, 28.72),), tracks=((0.3, ((10.2, 28.12), (10.2, 28.17), (10.75, 28.72))),)),
)
# Small parts whose ground land is kept out of the pour (2026-12-08, Norman: pad balance). Each takes
# its 0.2 mm track to its via and no spokes, as the land on its other end takes one 0.2 mm track: with
# the pour's three or four 0.2 mm spokes they took 0.6 to 0.8 mm of copper against 0.2 (audit_pcb.py,
# pad balance; JLCPCB's note on tombstoning asks for thermal relief and the same width at both ends).
# C32 joined them in the same round: its ground land keeps its hand-drawn 0.3 mm track to its via, and
# once the +3V3 trunk passed R8 lower, the pour reached it with three spokes (0.70 mm against 0.20).
# R22 joined them on 2026-12-09 (Norman: pad balance), with its hand-drawn track narrowed to 0.2 mm;
# C49 took its place and its track on 2026-12-25.
GROUND_OFF_POUR = ("C7", "C18", "C20", "C21", "C22", "C23", "C24", "C32", "R15", "C49", "R23")
# The supply from the buck converter's output capacitor to the ESP32's capacitor is
# routed before any signal, 0.6 mm wide where that fits.
# It starts at the inductor's output pad, where the output capacitor is attached too.
# Until 2026-12-08 it passed through the centres of two pull-up resistors' supply lands (R8, R6),
# which then took 1.28 mm of copper against 0.20 on their signal lands. Now it passes beside them,
# and the router joins each with 0.2 mm, as every resistor's supply land (Norman: pad balance).
TRUNKS = (("L1.2", "C5.1"),)
# No tracks on the bottom layer under the buck converter: its ground stays unbroken.
BUCK_AREA = (33.0, 8.2, 38.6, 18.2)
# The top layer under the buck inductor L1, between its two pads, carries no copper at all
# (2026-11-24): no track, no via, no pour. Murata's specification for the DFE252012F
# (J(E)TE243A-0017D-01, notice 2) forbids copper under the coil other than the pattern to its
# electrodes, because the core has a low insulation resistance. Until then the router took one
# signal through there (QWIIC_EN on the board of 2026-11-24, held only by its 100 k pull-down,
# 0.45 mm from the pad of the switch node). Keeping the strip free had been tried on the board
# of 2026-11-23 and no seed routed; see docs/hardware/rev-2.0.md for how it went this time.
# Since 2026-12-08 the lands are Murata's (0.8 mm, 1.2 mm apart), and the strip is that gap.
L1_UNDER = (34.9, 11.9, 37.1, 13.1)
# The same behind the USB connector. The ground vias of the protection part U1 and of the
# two configuration resistors sit in a pocket walled in by USB and supply tracks on the top
# layer. On the bottom layer the strip from those vias down past the connector's pads to its
# two rear shield legs stays ground (apart from the hand-drawn D+ link), so that pocket
# cannot be cut off from the rest of the ground. Without this the router has done exactly
# that: it reported the board as routed while KiCad counted two open ground connections.
USB_GROUND_AREAS = ((31.0, 22.6, 35.4, 26.0), (28.3, 26.0, 37.8, 28.8))
# (1.0 kept the bottom layer below the sensor regulator U3 ground as well; in revision 2.0 the
# regulator sits on the ground kept in the FPC area, see DISPLAY_GROUND_AREAS.)


# --------------------------------------------------------------------------
# Revision 2.0: a longer board with an e-paper panel above the parts
# --------------------------------------------------------------------------
# Everything above is the 1.0 geometry. Revision 2.0 keeps the controller side as it was,
# moves the sensor island (everything from the 1.0 slot at x = 48 rightwards) by DX, and
# puts the display electronics into the gap.
# Since 2026-11-24 (Norman) the component side faces the room again, as on 1.0, and the panel
# lies on that side too: on a printed frame that stands on the board, FRAME_HEIGHT above it, over
# x = PANEL[0]..PANEL[2]. Its FPC tail leaves the glass towards the sensor side, folds back in a
# pair of quarter bends under the panel and enters the connector J5 from the right. No slot goes through
# the board for it any more. The sensor bus runs along the bottom edge and up the strip in front
# of the sensor slot to the bridge, as before. (Until then the board was turned round: the parts
# faced the wall, the panel was stuck to the bare back, and the tail came through a slot,
# FPC_SLOT, at x 71.8 to 73.0. docs/hardware/rev-2.0.md has both.)
DX = 28.0
ISLAND_X = 48.0               # 1.0 coordinates at or right of this belong to the sensor island


def _sx(x: float) -> float:
    return round(x + DX, 3) if x >= ISLAND_X else x


def _shift_pts(pts):
    return tuple((_sx(x), y) for x, y in pts)


W = W + DX
SLOT_X = tuple(_sx(x) for x in SLOT_X)
TONGUE_OUTLINE = _shift_pts(TONGUE_OUTLINE)
TONGUE_CUTOUTS = tuple((_sx(a), b, _sx(c), d) for a, b, c, d in TONGUE_CUTOUTS)
TONGUE_AREA = (_sx(TONGUE_AREA[0]), TONGUE_AREA[1], _sx(TONGUE_AREA[2]), TONGUE_AREA[3])
TONGUE_NECK_X = tuple(_sx(x) for x in TONGUE_NECK_X)
# The four rows through the neck end 0.2, 0.3, 0.5 and 0.7 mm past it, and each turns up there on a
# diagonal (2026-12-07, Norman's review: the supply should "follow the three traces above it in the
# same distance"). The rows used to reach 0.9 to 2.7 mm past the neck and the router chose the turns;
# they changed with the seed, and the supply turned 2.2 mm after SCL. The bus lines' diagonals are the
# router's, from the rows' ends straight to the sensor's pins: SDA's and SCL's end 0.4 mm before their
# pins, which fixes where they run, and they lie 0.57 mm apart centre to centre. The supply's is drawn
# by hand, 0.57 mm beside SCL's, and right 0.35 mm below the sensor's pads to the point where the
# router joins pin 3 and C8. End with a 0.2 mm turn to leave at least the straight run's 0.1 mm
# clearance to U5's maximum body (SHT4x v7.3, figures 15 and 17). The diagonal clears its corner by
# 0.3 / sqrt(2) - 0.1 = 0.112 mm. Ground cannot turn any earlier because
# 0.1 mm past the neck the router finds no point to join its row (the neck's fixed area takes it).
TONGUE_TURNS = (0.2, 0.3, 0.5, 0.7)                          # past the neck: GND, SDA, SCL, supply
TONGUE_SUPPLY_X = round(TONGUE_NECK_X[1] + TONGUE_TURNS[3], 2)   # 94.7
TONGUE_SUPPLY_FEED = (dict(net="+3V3_SENS", tracks=(
    (0.2, ((TONGUE_SUPPLY_X, 24.2), (round(TONGUE_SUPPLY_X + 4.2, 2), 20.0), (100.7, 20.0), (100.9, 19.8))),
    # its way in from the microphone's supply via over the bottom bridge, as the router drew it on
    # every board before the radar's stretch; since then it tried a way up through the island and
    # failed in every seed (2026-12-09)
    (0.2, ((89.8, 31.8), (91.9, 31.8), (92.0, 31.7), (92.0, 24.5), (92.3, 24.2), (TONGUE_SUPPLY_X, 24.2))),)),)
MOUNTING_HOLES = _shift_pts(MOUNTING_HOLES)
ISLAND_PIN_HOLES = (3, 4)     # H3 and H4, on the sensor island: the back shell's pins, no screws
PLACEMENT = {ref: (_sx(x), y, rot) for ref, (x, y, rot) in PLACEMENT.items()}
SILK_LABELS = tuple((text, _sx(x), y, *rest) for text, x, y, *rest in SILK_LABELS)


def _shift_group(g):
    if not all(x >= ISLAND_X for t in g["tracks"] for x, _ in t[1]):
        return g
    out = dict(g)
    out["tracks"] = tuple((t[0], _shift_pts(t[1]), *t[2:]) for t in g["tracks"])
    if "vias" in g:
        out["vias"] = _shift_pts(g["vias"])
    return out


PREROUTED = tuple(_shift_group(g) for g in PREROUTED)

# The panel (GDEY0213B74, 59.2 x 29.2 mm; specification page 7), above the parts: x0, y0, x1, y1.
# Its left edge keeps 3.9 mm from the antenna keep-out (x = 6.9). Its tail is centred on the short
# edge (to 0.2 mm), 12.5 mm wide, 14.3 mm long, the last 6 mm stiffened.
# The display faces the room and the tail leaves to the right, so the panel is turned by 180
# degrees against the drawing's main view: its pin 1, and the 8.15 mm from the long edge to the
# tail, are at the bottom. The panel sits 0.4 mm higher on the board than it did on the back
# (y 2.0 to 31.2; before 2.4 to 31.6), so that the tail's centre line stays on y 16.8, J5's.
PANEL_X0 = 10.8
# Moved 1.7 mm to the right on 2026-12-04 (Norman), so that the LED's light in the case keeps more room
# from the picture: its left edge now keeps 5.6 mm from the antenna keep-out. 1.7 mm is as far as it goes:
# the tail's fold (FOLD_ROOM) then ends over the board at x 76.0, where the island's slot starts, 0.35 mm
# short of the case's sensor partition. J5 and the lines into it move with it (J5_X, _J5).
PANEL_X0 = 12.5
PANEL = (PANEL_X0, 2.0, PANEL_X0 + 59.2, 31.2)
PANEL_TAIL_Y = round(PANEL[3] - 8.15 - 12.5 / 2, 2)   # centre line of the tail: 16.8
# How high the frame carries the panel: the panel's back, above the board. The parts under it are
# 3.3 mm at most (the side switches); the tail's fold allows 4.75 mm at most
# (docs/hardware/next-revision.md, "The tail's fold"). 4.75 mm since 2026-11-24 (Norman: raise
# the panel a bit, for a shallower bezel; 4.6 mm before). gen_models.py
# checks the stiffener and tail lengths with unequal quarter bends
# joined by a vertical tangent at the nominal 4.10 mm drop. The fold
# hangs free, so the height changes nothing on the board.
FRAME_HEIGHT = 4.75
# Where it leaves the glass the tail is wider than the 12.5 mm of its contact end (specification
# page 7): a shoulder that starts 6.77 mm from the panel's long edge on the pin 1 side
# (dimensioned; 1.38 mm outside the tail's edge) and ends about 0.4 mm outside the tail's other
# edge (measured off the drawing), 14.3 mm in all. It runs 4.1 mm out from the glass at that width
# and has narrowed to 12.5 mm at 4.9 mm. Board y of its two edges (pin 1 side at the bottom):
FPC_SHOULDER = (round(PANEL[3] - (8.15 + 12.5 + 0.4), 2), round(PANEL[3] - 6.77, 2))     # 10.15 to 24.43
# Room the tail's fold needs above the board: from the glass edge to 4.3 mm beyond it,
# 1.5 mm wider than the shoulder at both
# ends, from the board up to the panel. Nothing higher than the tracks may stand there; in front
# of J5, under the tail's stiff end, nothing higher than about 0.5 mm. Drawn on the fabrication
# layer; the frame is open on this side.
FOLD_ROOM = (PANEL[2], round(FPC_SHOULDER[0] - 1.5, 2), round(PANEL[2] + 4.3, 2), round(FPC_SHOULDER[1] + 1.5, 2))
# Centre line of the 3 mm strip in front of the island's slots (it lay between the FPC slot and
# those slots while the board had one). The two ground vias in that strip stand on it, one above
# the other (2026-11-23, Norman): the via of the ground track that crosses the bridge, and the
# strip's stitching via (STITCH_PREFER).
STRIP_X = 74.5

# Display parts. J5 (24-pin, 0.5 mm, dual contact) with its opening to the right, towards the
# tail's fold; pin 1 is then at the bottom, like the panel's pin 1, and the fold keeps each
# contact's height: panel pin N on connector pin N (gen_schematic.py, FPC_REVERSED false).
# Footprint: Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF (gen_footprints.py), origin in the middle of
# its 4.90 mm deep housing, opening 2.45 mm in front of it.
# Its front edge lies 3.0 mm inside the glass edge (2026-11-24). The tail leaves the glass 0.5 mm
# above the panel's back and J5 takes it 1.15 mm above the board (measured off Kinghelm's side
# view). The revised nominal path leaves 1.75 mm flat from the glass
# before the first bend and 0.85 mm flat before the stiffener.
# (With the panel on the back, J5's front edge was 6.8 mm from the FPC slot, 5.0 mm inside the
# glass edge.)
J5_FRONT_INSIDE_GLASS = 3.0
J5_X = round(PANEL[2] - J5_FRONT_INSIDE_GLASS - 4.90 / 2, 3)        # 64.55
# Across, J5 sits 0.05 mm above the tail's centre line (2026-11-24, Norman: the tracks entered the
# pads beside their middle). Its pads are 0.5 mm apart with the connector's middle between two of
# them, so on the centre line (y 16.8) they lie on quarter millimetres, 0.05 mm off the 0.1 mm grid
# all tracks are on; at y 16.75 pin p lies on y = 23.0 - 0.5 p, on the grid. The tail has more play
# in the connector than that. (The USB connector and the BMP581 are placed like this too.)
J5_Y = round(PANEL_TAIL_Y - 0.05, 2)
DRIVE_CAP_Y = 6.6      # the row of 1 uF capacitors of J5's upper pins (4.1 until 2026-12-05)
PLACEMENT.update({
    "J5": (J5_X, J5_Y, 90),
    # The panel's pin 1 is at the bottom now: the gate-drive pins (GDR, RESE: 2, 3) are at the
    # lower end of J5, the supply and driving-voltage pins (15-24) at its upper end. So the two
    # groups of parts changed places (2026-11-24, Norman), the mirror image of the board of
    # 2026-11-23: the boost converter and the charge pump below the display lines, next to pins 2
    # and 3, the capacitors of the supply and driving voltages in a row along the top, with the
    # open area between them and J5's upper pins for their lines. (Tried first, the same day: the
    # boost converter left at the top and the capacitors beside it. Their lines did not fit into
    # the 3.8 mm between the diodes and J5's pad row; none of eight router seeds finished.)
    #
    # Boost converter, drawn again for its new place (see BOOST): everything on one line, y 25.0.
    # The inductor on the left, the switch node straight to the right into the MOSFET's drain,
    # 4.3 mm; the diode to VGH above that line and the charge pump capacitor below it, each a stub
    # of half a millimetre. The MOSFET is turned by 180 degrees: drain towards the inductor, source
    # and gate towards J5, the source (to pin 3) above the gate (to pin 2), as the pins lie.
    "L2": (51.1, 25.0, 0),        # 47 uH, 4 x 4 mm: +3V3 on the left, switch node on the right
    "C25": (51.1, 21.4, 0),       # 4.7 uF at the inductor's input, above it: supply pad over the inductor's
    "D2": (54.9, 22.4, 270),      # switch node to VGH, upright: anode down on the switch node, cathode up
    "C26": (54.9, 27.0, 270),     # 4.7 uF charge pump capacitor, upright: switch node up, pump node down
    "Q1": (57.8, 25.0, 180),      # MOSFET: drain left, source top right, gate bottom right
    # Larger display booster lands clear the bracket post and the two ground vias.
    "R19": (61.075, 22.875, 90),
    "R18": (60.90, 25.50, 0),
    # VGL to the charge pump, under the inductor: pump node right, VGL left. At y 28.8 since 2026-12-08
    # (Norman), with D3 and C28: their lands 0.4 mm from +5V's straight run at y 30.0 (0.2 at y 29.0);
    # its courtyard stays 0.32 mm clear of L2's.
    "D4": (51.2, 28.8, 180),
    # Charge pump to ground, lying like D4 and level with it, above +5V's straight run at y 30.0:
    # pump node left, ground right, straight up into R18's ground via
    # (2026-12-08, Norman, open point 12 of the review). Upright under the MOSFET until then, it straddled
    # +5V: its ground land lay below +5V on the top layer and its via below the six lines to the island
    # on the bottom, and its ground reached the converter's input capacitor C25 only by 31 mm round +5V's
    # corner (13.7 mm since). x 58.35 keeps its courtyard 0.03 mm clear of C26's; that puts the ground
    # land at x 60.0, directly below the shared ground via.
    "D3": (58.35, 28.8, 180),
    # The seven 1 uF capacitors of J5's upper pins in a row along the top, 1.6 mm apart, the pad
    # that carries the voltage towards the pins. From the left in the order of their pins from the
    # bottom, so that their lines need not cross: +3V3 (pins 15, 16), VDD (18), VSH1 (20), VGH (21),
    # VSL (22), VGL (23), VCOM (24).
    # (2026-12-05: the row stands 2.5 mm further in. The capacitors lie across the top edge, the
    # edge the assembly rail is snapped off at, and their ground pads were 2.9 mm from it; now 5.4 mm.)
    **{f"C{n}": (55.2 + 1.6 * i, DRIVE_CAP_Y, 90) for i, n in enumerate((22, 21, 23, 24))},
    # C17 to C19 stood at the row's left end until 2026-12-24, 11 to 15 mm of track from J5 (review
    # finding F70). Now they lie left of J5's pins 15 to 20, between VSH1's line and MOSI's: C18 (VDD)
    # 3 mm of track from its pin, C17 (the panel's 3.3 V) 6 mm, C19 (VSH1) 8 mm.
    "C17": (56.5, 13.8, 180), "C18": (60.2, 13.8, 180), "C19": (55.0, 12.2, 180),
    # VSH2 is the panel's pin 5, among the lower pins: its capacitor lies left of that pin, the
    # voltage pad towards it.
    "C20": (59.2, 20.0, 180),
    # The sensor regulator moves to where the sensor bus turns up into the strip to the bridge,
    # below the FPC slot (1.0 had it next to the buck converter, about 30 mm further left): the
    # sensors' supply current then runs a few millimetres to the strip instead of the length of
    # the display area. The 5 V feed and SENS_EN travel instead. Turned by 270 degrees: input,
    # ground and enable along the top, output at the bottom right above the bus's supply run.
    # Its capacitors stand in line with its pins as before: input above, output below.
    "U3": (69.7, 28.4, 270),     # (moved 1.7 mm right with J5 on 2026-12-04, as are C3, C4, TP3, R5)
    "C3": (70.475, 25.5, 180),    # LDO input (0603 since 2026-11-24): ground pad over the ground pin, clear of J5
    "C4": (73.205, 29.4, 0),      # C98192 like C9, positive land on the island feed at x 72.3
    "TP3": (72.3, 30.6, 0),       # test pad for the sensors' 3.3 V, on the back, on a via beside the output capacitor
    "R5": (67.0, 28.4, 90),       # SENS_EN pull-up, next to the regulator's enable pin (1.0: by the buck converter)
})
# Everything that is probed goes to the back (2026-11-24, Norman): the panel on its frame covers
# the component side. All sixteen test and probe pads are bare copper pads on the bottom layer,
# with their labels on the back silkscreen. A pad on a hand-drawn line stands on a via of that
# line (EPD_LINES); the others are reached by the router on the bottom layer; the ground pads lie
# in the bottom pour.
BACK_SIDE = {f"TP{n}" for n in range(1, 26)} - {"TP16"}   # (TP16 gone 2026-12-06; TP12, TP14, TP15 back on 2026-12-07 for the microphone)
# Where the frame that carries the panel stands on the board (x0, y0, x1, y1): spots kept free of
# parts (tracks and vias may run under them; the feet stand on the solder mask), drawn on the
# comments layer. Proposed 2026-11-24, not yet agreed: one under each corner of the panel, as far
# as the parts allow, one in the open area between the module and the buck converter, one below
# the display lines, and a small one on the top edge between the LED resistors and the BOOT switch.
FRAME_FEET = ((10.7, 0.6, 14.6, 5.6),      # top left, under the panel's corner (from x 8.8 until the LED moved there, 2026-12-03; 10.4 until it moved beside it, 2026-12-04)
              (12.6, 28.6, 18.2, 33.4),    # bottom left
              (63.8, 0.6, 69.6, 7.4),      # top right, above J5
              (60.8, 26.4, 64.4, 31.4),    # bottom right, below J5 (the sensor regulator has the corner; from x 60.7 until D3 lay down, 2026-12-08)
              (27.0, 9.0, 32.4, 17.0),     # middle, between the module and the buck converter
              (46.5, 17.7, 49.1, 21.9),    # above the USB clamp D5, aligned with rear support
              (19.8, 0.6, 23.4, 3.9))      # top edge, between the LED resistors and the BOOT switch
# Two 2.2 mm holes locate the frame, one in the bottom left foot and one in the top right one,
# far apart and on a diagonal: the bracket's 2.0 mm pins go into them (docs/hardware/rev-2.0-case.md).
# No screw: at FH1 three of the lines to the island pass 1.4 mm from the hole on the bottom layer,
# and a screw head from the back would press on them (second pre-order check, 2026-12-08).
FRAME_HOLES = ((15.5, 30.8), (66.5, 4.0))
POWER_NETS = POWER_NETS + ("/EPD_SW", "/EPD_RESE")
# Bottom-layer ground that no signal may cut. The sensor island's ground reaches the main pours
# only through the strip between the FPC slot and the sensor slot; the bottom layer of that
# strip, and of the FPC landing area between J5 and the slot round both ends of the slot, stays
# ground, so the sensor bus crosses there on the top layer. In the first generated board the bus
# ran on the bottom layer there and walled off pockets of the pours. The boost converter gets
# an unbroken ground under it, like the buck converter.
DISPLAY_GROUND_AREAS = ((round(J5_X + 2.15, 2), 0.3, 75.9, 33.7),       # in front of J5 and the strip, full height
                        (round(J5_X - 4.75, 2), 7.5, round(J5_X + 2.15, 2), 26.0),   # behind J5: its ground pins' vias land here
                        (52.0, 23.0, 59.3, 26.3),      # under the boost converter's switching loop
                        # Along the bottom edge below the module, to under the USB connector: tracks
                        # from the module's corner pins ran round the ESP32's capacitors on both layers
                        # and closed in the ground via of the EN capacitor C7.
                        (9.6, 29.8, 12.6, 33.7),        # (shrunk to a patch round C7's ground via)
                        # below the RESET switch's middle (ground) pad down to the buck converter's
                        # ground: its via was closed in on both layers in the first run with the switches
                        (35.2, 3.7, 36.8, 8.2))
# The sensor bus to the bridge, drawn by hand on the top layer: along the bottom edge below the
# display capacitors (nothing else runs there), then up the strip right of the FPC slot to the
# fixed tracks across the bridge. Left to the router, it crossed the display area diagonally and
# walled off pockets of the ground pours, and BMP_INT found no way through at all. (Since 2026-12-06
# the fourth run is the microphone's data line MIC_SD, on IO0 where BMP_INT was; the runs up the strip
# moved 0.3 mm left and the rows on the bridge closed up, to make room for the microphone's clock
# lines below them, MIC_FEEDS.)
# name, x where it starts (left), x of the run up the strip, y along the bottom edge. The run
# that ends highest on the bridge turns up first, so that no two cross; 0.2 mm gaps, the supply
# 0.4 mm wide. The left ends are staggered like steps, the lowest run the longest, so that the
# router can reach each run's end from above (between parallel runs there is no room for a via).
SENSOR_BUS = (("+3V3_SENS", 44.0, 73.3, 31.9), ("/I2C_SCL", 42.4, 73.8, 32.4), ("/I2C_SDA", 40.8, 74.2, 32.8),
              ("/MIC_SD", 38.4, 74.6, 33.2))
SENSOR_BUS_BRIDGE_Y = {"+3V3_SENS": 16.1, "/I2C_SCL": 16.9, "/I2C_SDA": 17.3, "/MIC_SD": 17.7}   # as `bridge` below
SENSOR_BUS_FEEDS = tuple(
    dict(net=name, tracks=((0.4 if name == "+3V3_SENS" else 0.2,
                            ((x0, y), (x - 1.0, y), (x, y - 1.0), (x, SENSOR_BUS_BRIDGE_Y[name]))),))
    for name, x0, x, y in SENSOR_BUS)
# The microphone's clock (SCK, IO16) and word select (WS, IO17) cross the bridge below the bus, in its two
# lowest rows (2026-12-06). They come from the module's top row, so they reach the strip from above,
# left of the bus's runs up the strip; each drops through a via and hops under those runs on the
# bottom layer to a via at the start of its row on the bridge. Along the bottom edge there is room
# for no fifth run (the lowest run's left end already stops at the USB connector's shell), and on the
# top layer the bus's runs stand in the way. The hops cut 2.7 mm into the ground kept on the
# strip's bottom layer (DISPLAY_GROUND_AREAS), below the bridge's ground via, so the island's ground
# return past them is untouched. x of the via on the left, y of the row.
MIC_HOPS = (("/MIC_SCK", 72.6, 18.3), ("/MIC_WS", 72.0, 19.1))
MIC_HOP_END_X = 75.3          # the second via, where the row on the bridge starts
MIC_FEEDS = tuple(dict(net=name, vias=((x, y), (MIC_HOP_END_X, y)),
                       tracks=((0.2, ((x, y), (MIC_HOP_END_X, y)), "bottom"),))
                  for name, x, y in MIC_HOPS)
# Around the microphone (TDK, DS-000069 rev 1.2, section 9 and fig. 12): the 100 nF from the supply
# pin (5) to the sound port's ground ring on the top layer, no via between; L/R (pin 2) to the ring
# (left channel); SD (pin 6) straight up to its pull-down R25; SCK (pin 4) out to the right to a via,
# because the supply and ground tracks to the capacitor close the way on the top layer. The router
# joins WS at pin 1 and the far ends of SCK and SD.
MIC_LOCAL = (
    # The 100 nF C30 as TDK draws it (DS-000069 rev 1.2, figure 12): supply and ground reach the
    # capacitor first, and the microphone is fed from it, with no via between the capacitor and the
    # pins (2026-12-07, after the review of the night: before, the supply reached pin 5 by a via of
    # the router's above it and ground reached the ring through L/R, both past the capacitor; and
    # C30's body stood 0.25 mm from the SHT45 cell's wall in the case, x 91.6). C30 lies crosswise
    # below the microphone, just outside its courtyard, 1.4 mm from that wall: its ground land
    # under the port's ring, where ground comes up from a via below it and runs on straight up
    # into the ring (pin 3); its supply land on the right, where +3V3_SENS comes up from a via
    # below it and runs on round the right of SCK's via and along the top to pin 5. Every way on
    # one layer from C30 to both pin 5 and the ring closes pin 4 (SCK) in on the right, so SCK's
    # via stands inside, between the pins and the supply's run. MIC_ROUTER_FREE_TOP keeps the
    # router's copper off the top layer round the part, so that nothing else joins the
    # microphone's supply or ground pins.
    # 2026-12-24 (review finding F108): C30 stands upright beside the microphone, right of it and below
    # SCK's via, 3 mm of track from pin 5 instead of 6.5 mm. Supply still reaches the capacitor first, from
    # below on its right, and runs on up between SCK's via and the case's wall to pin 5; its ground
    # land joins the port's ring by 1.5 mm. Its body ends at x 115.2, 0.4 mm from the SHT45 cell's wall
    # (x 115.6), its courtyard 0.2 mm from it.
    dict(net="+3V3_SENS", pads=("U11.5", "C30.1"), vias=((89.8, 32.1),),
         tracks=((0.2, ((89.8, 32.1), (89.8, 31.8), (91.0, 31.8), (91.5, 31.3), (91.5, 29.3), (91.135, 28.935),
                        (90.9, 28.935))),
                 (0.3, ((90.9, 28.935), (90.9, 28.8), (91.2, 28.5), (91.2, 27.5), (90.878, 27.178),
                        (89.7, 27.178))),)),
    # The microphone's ground feed runs through R25's ground pad, drawn here at 0.2 mm on the path the
    # router took at 0.4 (2026-12-09, Norman: pad balance; R25's pad took 0.8 mm of copper against the
    # 0.4 of SD running through its other pad): into the pad from above, where the router joins the
    # island's ground at the stub's end, out to the right to a via and on the bottom layer down to C30's
    # ground via. 0.2 mm adds about 20 mOhm to a feed that carries the microphone's 0.5 mA.
    dict(net="GND", pads=("C30.2", "U11.3", "U11.2", "R25.2"), vias=((88.8, 32.1), (90.5, 26.4)),
         tracks=((0.3, ((88.8, 32.1), (88.8, 30.0))),     # ends in the ring, 0.35 mm from the hole
                 (0.3, ((90.9, 29.865), (90.165, 29.865), (89.55, 29.25))),     # C30 into the ring, on its middle line
                 (0.2, ((87.9, 28.0), (87.9, 28.35), (88.3, 28.75))),     # L/R into the ring, 0.36 mm from the hole
                 (0.2, ((88.5, 23.9), (89.3, 23.9), (89.8, 24.4), (89.8, 25.7), (90.3, 25.7), (90.5, 25.9), (90.5, 26.4))),
                 (0.2, ((90.5, 26.4), (89.6, 27.3), (89.6, 31.3), (88.8, 32.1)), "bottom"))),
    dict(net="/MIC_SCK", pads=("U11.4",), vias=((90.5, 28.0),), tracks=((0.2, ((89.7, 28.0), (90.5, 28.0))),)),
    # R47 damps SD at the microphone. Keep the pull-down on its source side.
    dict(net="/MIC_SD_SRC", pads=("U11.6", "R25.1", "R47.2"),
         tracks=((0.2, ((88.8, 24.55), (88.8, 25.7), (88.8, 27.178))),)),
)
# The router keeps off the top layer here (both rectangles leave WS's pin 1, R25 and the two vias
# below C30 open to it): the ring, L/R, C30 and the supply's run; pin 5.
MIC_ROUTER_FREE_TOP = ((87.3, 27.6, 91.7, 31.6), (89.3, 26.8, 91.7, 27.6))
PREROUTED = PREROUTED + MIC_LOCAL
# --- Buttons and LED along the top edge (decided 2026-11-22) ---------------------------------
# SKRTLBE010 drawing 2 has full lands without boss holes. The frame lands
# reach 1.50 mm towards the edge. Leave 0.40 mm, with 0.15 mm tip overhang.
SWITCH_Y = 1.90
PLACEMENT.update({
    "SW2": (28.0, SWITCH_Y, 180),     # BOOT / USER
    "SW1": (36.0, SWITCH_Y, 180),     # RESET
    "D1": (PLACEMENT["D1"][0], 1.4, 90),   # its pads keep the 0.3 mm edge clearance
})
# The Qwiic lines and SENS_EN ran along y = 3.2-4.2 under 1.0's BOOT button; the new switches'
# terminal pads reach down to y = 3.6 there, and each switch's middle pad needs room below it for
# its line (the signal since 2026-12-09; until then ground, with a via). SCL and SDA pass above the BOOT pull-up R7 as before, then drop below the
# switches; SENS_EN goes along y = 6.9, below R7.
_MOVED = {
    "QWIIC_SCL": dict(net="QWIIC_SCL", pads=("U4.18", "R17.2", "J2.4"), tracks=(
        (0.2, ((20.5, 8.2), (20.5, 4.4), (21.0, 3.9), (25.45, 3.9), (26.95, 5.4), (38.9, 5.4), (40.2, 6.7),
               (40.2, 7.6), (40.6, 8.0), (42.0, 8.0), (42.0, 7.3))),
        (0.2, ((42.0, 7.3), (42.0, 5.3))),
    )),
    "QWIIC_SDA": dict(net="QWIIC_SDA", pads=("U4.17", "R16.2", "J2.3"), tracks=(
        (0.2, ((21.8, 8.2), (21.8, 4.85), (22.3, 4.35), (25.0, 4.35), (26.5, 5.85), (38.2, 5.85), (39.7, 7.35),
               (39.7, 8.1), (40.1, 8.5), (43.0, 8.5), (43.0, 7.3))),
        (0.2, ((43.0, 7.3), (43.0, 5.3))),
    )),
    "SENS_EN": dict(net="SENS_EN", pads=("U4.16", "R5.2"), tracks=(
        (0.2, ((23.0, 8.2), (23.0, 7.4), (23.5, 6.9), (38.3, 6.9), (39.0, 7.6), (39.0, 13.2))),
    )),
}
PREROUTED = tuple(_MOVED.get(g["net"], g) for g in PREROUTED)
# Revision 2.0 (decided 2026-11-22): SENS_EN moved to IO10 on the module's lower row and its pull-up R5
# next to the regulator, so 1.0's hand-drawn SENS_EN run and R5's link to the feedback divider go.
PREROUTED = tuple(g for g in PREROUTED if g["net"] != "SENS_EN" and not (g["net"] == "+3V3" and "R5.1" in g["pads"]))
SILK_LABELS = tuple(lab for lab in SILK_LABELS if lab[0] not in ("BOOT", "RESET", "QWIIC")) + (
    ("BOOT", 27.0, 5.5, 1.0), ("RESET", 36.0, 5.6, 0.8), ("QWIIC", 39.5, 2.6, 0.8, 90))   # upright, between RESET and the Qwiic connector

SILK_LABELS = tuple(lab for lab in SILK_LABELS if lab[0] != "3VS") + (
    ("DISPLAY", J5_X + 4.0, 16.8, 0.8, 90),)
# The SGM2210 needs its own local 1.5 uF effective at OUT (rev. B.2, pp. 3, 11).
# The 0805 fits to its right, above TP3. The bus runs through the centre of C4.1.
PREROUTED = PREROUTED + (
    dict(net="+3V3_SENS", pads=("U3.5", "C4.1", "TP3.1"), vias=((72.3, 30.6),),
         tracks=((0.4, ((70.65, 29.7), (71.4, 29.7), (71.7, 29.4), (72.3, 29.4), (72.3, 30.6))),)),
    # USB supply, as the router drew it on revision 1.0 (25 mOhm from the farther pad): the
    # farther supply pad (A4/B9, left) up past the CC resistor to the protection part's VBUS pin,
    # under the ESD part on the bottom layer to beside the fuse, and the nearer pad (A9/B4)
    # straight up into the same point. Nothing runs under the connector's shell (it starts at
    # y = 27.5); the bottom-layer link stays above the ground kept behind the connector. Left to
    # the router on revision 2.0 the farther pad took a 73 mm detour round the Qwiic connector.
    # (2026-12-05: it ended on the series resistor R23 instead of the fuse, on a diagonal from where
    # the two pads' tracks meet. 2026-12-06: the same diagonal ends at the protection switch, SWITCH:
    # past R24's lower pad, up into the input pin, a branch into C29.)
    dict(net="VBUS", pads=("J1.A4", "J1.B9", "U1.5", "J1.A9", "J1.B4", "U10.6", "C29.1", "R24.1", "TP23.1"),
         vias=((32.6, 19.0), USB_PAD),
         tracks=(
             (0.4, ((30.6, 26.75), (30.6, 24.7), (30.1, 24.2), (30.1, 19.6), (31.3, 18.4), (32.0, 18.4), (32.5, 18.9),
                    (32.5, 20.05))),
             (0.4, ((32.5, 19.0), (32.6, 19.0))),
             (0.4, ((32.6, 19.0), (32.9, 19.0), (35.4, 21.5), (35.4, 22.1)), "bottom"),
             (0.4, ((35.4, 22.1), (36.6, 23.3))),
             (0.6, ((36.6, 23.3), (40.7, 27.4), (43.5, 27.4))),
             (0.5, ((43.5, 27.4), (43.5, 26.2))),
             (0.3, ((43.5, 26.2), (43.5, 25.4))),                # into the input pin, as wide as its land
             (0.5, ((43.5, 26.2), (45.0, 26.2))),                # the input capacitor
             (0.4, ((35.5, 26.75), (35.5, 24.4), (36.6, 23.3))),
         )),
)

# The six display lines, drawn by hand from the module to J5 (revision 2.0). Their paths are the
# ones the router found for the clean board of 2026-11-22 (commit e8b8ee3, ROUTE_SEED 5). Left of
# J5 three of them run as a staircase (2026-11-22, Norman), 1.2 mm apart.
# 2026-11-24: the panel moved to the component side, which reverses the pin order at J5. The six
# tracks stayed where they were and changed their signals instead (gen_schematic.py): from the
# top, the track from the module's pin 26 (IO3) is MOSI, pin 16 (IO18) SCK, pin 23 (IO15) CS,
# pin 4 (IO4) DC, pin 5 (IO5) RST; they enter J5's pins 14 to 10 from the left, each stepping
# down to its pin in the last 5 mm. The track from pin 9 (IO1), BUSY, comes along the top edge
# and down the right of J5's pad row, between the pads and the upper holding pad, into pin 9.
# The probe pads are on the back, each on a via of its line (a bare 1.0 mm pad with the via in
# its middle, so that a pad still adds no branch): CS, SCK, DC in the staircase, MOSI on its run
# down past C26, BUSY above J5. RST has no pad. The pull-up R20 on CS sits on CS's run down from
# its via at x 40, R21 on RST's run at y 18.9; the router joins their +3V3 pads.
# RST's pad (TP22, 2026-11-25) stands on a via of its own on the line's straight run below the
# bundle. On the line's second via, at 33.8 / 21.2, a 1 mm pad took a lane of the bottom layer
# between the USB connector and the buck converter, and I2C_SCL or BMP_INT stayed open in every
# one of twelve seeds.
RST_PAD = (52.5, 18.9)
EPD_PADS = {"TP7": (45.4, 16.5), "TP5": (47.6, 15.5), "TP11": (49.8, 17.5), "TP6": (50.2, 13.3),
            "TP8": (round(J5_X - 1.65, 2), 6.6)}
R20_AT = (39.49, 15.0)        # EPD_CS pull-up, horizontal: +3V3 pad at x 38.98, CS pad at x 40.0
# (R21 stood at x 46.0 until 2026-12-05: there its +3V3 pad was 0.5 mm from the corner of R23's upper land,
# once R23 had its larger lands. 2 mm further along the RST line it is clear of R23 and nearer to C25, whose
# +3V3 it takes.)
R21_AT = (48.0, 19.41)        # (until 2026-12-09; SENS_EN pull-down below pin 11 since) EPD_RST pull-up, upright: RST pad on the line at y 18.9, +3V3 pad below
_J5 = round(J5_X - 2.65, 2)   # where a line ends on J5's pads: 61.9
_UP = round(J5_X - 1.65, 2)   # the lane between J5's pad row and its upper holding pad: 62.9
EPD_LINES = (
    dict(net="EPD_DC", pads=("U4.4", "TP11.1", "J5.11"), vias=((11.6, 26.9), (43.7, 17.1), EPD_PADS["TP11"]), tracks=(
        (0.2, ((11.6, 25.8), (11.6, 26.9))),
        # under the module on the bottom layer, down to J5's row
        (0.2, ((11.6, 26.9), (15.4, 23.1), (15.4, 14.7), (26.7, 3.4), (29.8, 3.4), (32.3, 0.9), (34.3, 0.9),
               (34.8, 1.4), (34.8, 1.7), (34.9, 1.8), (37.1, 1.8), (37.2, 1.7), (37.2, 1.4), (37.7, 0.9),
               (38.5, 0.9), (38.9, 1.3), (38.9, 1.5), (43.7, 6.3), (43.7, 17.1)), "bottom"),
        (0.2, ((43.7, 17.1), (44.1, 17.5), EPD_PADS["TP11"], (_J5, 17.5))),
    )),
    dict(net="EPD_RST", pads=("U4.5", "R21.2", "TP22.1", "J5.10"), vias=((22.4, 27.8), (33.8, 21.2), RST_PAD), tracks=(
        # (The step up between x 18.2 and 20.3 goes round a resistor's pad, with a wiggle of 0.1 mm
        # on either side, as the router found it. Drawn as two straight diagonals on 2026-11-24, it
        # cost the module's lower pin row its way out: with it, and with the BUSY line's bottom run
        # 0.1 mm lower, none of twelve seeds routed I2C_SDA, I2C_SCL, BMP_INT and QWIIC_EN all at
        # once; without, five of twelve did. So it stays as it was.)
        (0.2, ((12.9, 25.8), (12.9, 27.8), (13.3, 28.2), (18.2, 28.2), (18.4, 28.0), (18.4, 27.8), (18.6, 27.6),
               (19.8, 27.6), (19.9, 27.7), (19.9, 27.8), (20.3, 28.2), (22.0, 28.2), (22.4, 27.8))),
        (0.2, ((22.4, 27.8), (30.5, 19.7), (32.3, 19.7), (33.8, 21.2)), "bottom"),
        (0.2, ((33.8, 21.2), (33.9, 21.2), (34.2, 21.5), (40.1, 21.5), (42.7, 18.9), RST_PAD)),
        (0.2, (RST_PAD, (54.8, 18.9), (55.7, 18.0), (_J5, 18.0))),
    )),
    dict(net="EPD_CS", pads=("U4.23", "R20.2", "TP7.1", "J5.12"),
         vias=((16.1, 6.8), (22.4, 6.8), (40.0, 10.4), (40.0, 13.0), EPD_PADS["TP7"]), tracks=(
        (0.2, ((14.1, 8.2), (14.1, 7.4), (14.7, 6.8), (16.1, 6.8))),
        (0.2, ((16.1, 6.8), (22.4, 6.8)), "bottom"),
        (0.2, ((22.4, 6.8), (36.4, 6.8), (40.0, 10.4))),
        (0.2, ((40.0, 10.4), (40.0, 13.0)), "bottom"),
        (0.2, ((40.0, 13.0), (40.0, 16.0), (40.5, 16.5), EPD_PADS["TP7"])),
        (0.2, (EPD_PADS["TP7"], (56.9, 16.5), (57.4, 17.0), (_J5, 17.0))),
    )),
    dict(net="EPD_SCK", pads=("U4.16", "TP5.1", "J5.13"), vias=((40.6, 11.8), (40.9, 13.0), EPD_PADS["TP5"]), tracks=(
        (0.2, ((23.0, 8.2), (23.0, 7.4), (23.2, 7.2), (36.0, 7.2), (40.6, 11.8))),
        (0.2, ((40.6, 11.8), (40.9, 12.1), (40.9, 13.0)), "bottom"),
        (0.2, ((40.9, 13.0), (43.4, 15.5), EPD_PADS["TP5"])),
        (0.2, (EPD_PADS["TP5"], (57.9, 15.5), (58.9, 16.5), (_J5, 16.5))),
    )),
    dict(net="EPD_MOSI", pads=("U4.26", "TP6.1", "J5.14"), vias=(EPD_PADS["TP6"],), tracks=(
        (0.2, ((10.3, 8.2), (10.3, 6.9), (11.4, 5.8), (14.0, 5.8), (16.3, 3.5), (25.7, 3.5), (26.8, 4.6), (37.1, 4.6),
               (38.4, 3.3), (44.7, 3.3), (45.6, 4.2), (45.6, 5.7), (48.5, 8.6), (48.8, 8.6), (50.2, 10.0),
               EPD_PADS["TP6"])),
        (0.2, (EPD_PADS["TP6"], (50.2, 13.4), (51.8, 15.0), (58.4, 15.0), (59.4, 16.0), (_J5, 16.0))),
    )),
    dict(net="EPD_BUSY", pads=("U4.9", "TP8.1", "J5.9"),
         vias=((16.7, 27.6), (26.2, 17.3), (32.0, 7.8), (38.8, 2.7), EPD_PADS["TP8"]), tracks=(
        (0.2, ((18.0, 25.8), (18.0, 27.2), (17.6, 27.6), (16.7, 27.6))),
        (0.2, ((16.7, 27.6), (16.7, 26.8), (26.2, 17.3)), "bottom"),
        (0.2, ((26.2, 17.3), (32.0, 11.5), (32.0, 7.8))),
        (0.2, ((32.0, 7.8), (32.0, 5.4), (34.8, 2.6), (37.1, 2.6), (37.2, 2.7), (38.8, 2.7)), "bottom"),
        # along the top edge over the boost converter and the capacitors, then down the right of
        # J5's pad row into pin 9
        (0.2, ((38.8, 2.7), (47.0, 2.7), (47.9, 1.8), (round(_UP - 1.0, 2), 1.8), (_UP, 2.8),
               EPD_PADS["TP8"])),
        (0.2, (EPD_PADS["TP8"], (_UP, 18.4), (round(_UP - 0.1, 2), 18.5), (_J5, 18.5))),
    )),
)
# The pocket closed in by the SCK line above and the CS line below (their runs down at x 40 and
# 41) is kept ground on the top layer, and so are the gaps between the lines of the staircase,
# clear of the probe pads' vias. Otherwise the router threads +3V3 through there between two
# vias, sandwiched between two display lines.
EPD_POCKETS = ((40.25, 13.4, 41.0, 16.3), (41.0, 14.2, 41.8, 16.3), (41.8, 15.0, 42.6, 16.3),
               # between SCK (y 15.5) and CS (16.5)
               (42.6, 15.7, 44.7, 16.3), (46.1, 15.7, 46.9, 16.3), (48.3, 15.7, 56.7, 16.3),
               # between CS (16.5) and DC (17.7, then 17.5)
               (46.1, 16.7, 49.1, 17.5), (51.6, 16.7, 56.7, 17.3),
               # between DC and RST (18.9)
               (44.5, 17.9, 45.3, 18.7), (46.7, 17.9, 49.1, 18.7), (51.6, 17.7, 54.6, 18.7))
PREROUTED = PREROUTED + EPD_LINES
# The boost converter, drawn by hand like the buck converter (first 2026-11-23, at the top of the
# board; drawn again on 2026-11-24 for its place below the display lines).
# Input: C25's supply pad drops straight into the inductor's. Switch node: 0.3 mm wide, straight
# from the inductor into the MOSFET's drain along y 25.0, with a stub of 0.95 mm up into the
# diode D2 and one of 1.05 mm down into the charge pump capacitor C26. Source: 2.59 mm into the
# sense resistor R19, whose ground via is to its left; C25's ground pad has its via
# beside it. The bottom layer under the switch node, the MOSFET and R19 stays ground
# (DISPLAY_GROUND_AREAS).
# Sense line (no current) and gate line run from R19 and from the gate pin to the right, then up
# side by side, 0.4 mm apart, between R19 and J5's pad row into pins 3 and 2: the sense line on
# the left, since its pin is the upper one. Nothing crosses them. The gate pull-down R18 sits on
# the gate line.
# Charge pump: from C26's lower pad straight down onto one line at y 28.8 from D4's pump pad to D3's,
# like the switch node's stub into its line (since 2026-12-08: D3 lies level with D4). D3's ground
# land goes straight up into R18's ground via.
# VGH (from D2's upper pad) and VGL (from D4's left pad) have their pins and capacitors at the top
# of J5, beyond the display lines: VGH goes there on the bottom layer, VGL round the converter by
# hand (see VGL_ROUND, 2026-12-08).
BOOST = (
    # with the 3V3 test pad on the back, on a via of this link
    # (Every point the router may attach to is on the 0.1 mm grid: it attaches on the grid, and its
    # tidy-up cuts off as a dead end whatever does not end exactly on a track. A diagonal from the
    # capacitor's pad centre, which is off the grid, cost the board its +3V3 feed here at first.)
    # 2026-12-19 (Norman: "Fuse + firmware check"): the fuse F1 stands in this feed, upright left of R19,
    # where the router's 0.4 mm feed came down from its via at (60.0, 20.9) to the converter. Its rail
    # land takes that via by a 45 degree step; from its other land the fused feed EPD_3V3F runs where the
    # router's did, 0.2 mm lower left of the fuse (y 23.2, the land's centre line), under D2 and between
    # C25 and L2 at y 22.7 onto the link. The link's via and its back pad are on the fused side now (TP31);
    # the rail's back pad TP2 stands beside the feed's drop before the fuse (below).
    # The feed's drop on the bottom layer from the panel's supply line (y 15.0) to that via is drawn too,
    # point for point where the router had it on the board before the fuse: left to the router it came
    # down 0.4 mm further left, and VGH, VDD and VSH1 beside it went other ways.
    # (Drawn in one piece with the panel's supply line since 2026-12-24: C17_FEED.)
    dict(net="EPD_3V3F", pads=("F1.2", "C25.1", "L2.1", "TP31.1"), vias=((49.6, 22.6),), tracks=(
        (0.4, ((50.15, 21.4), (49.6, 21.4), (49.6, 22.6))),
        (0.4, ((49.6, 22.6), (49.6, 25.0))),
        (0.4, ((58.8, 23.2), (56.3, 23.2), (55.8, 22.7), (49.6, 22.7))),
    )),
    # Two vias at each end of the switching loop's ground, C25's and R19's (below), since 2026-12-24
    # (review finding F33): the loop closes on the bottom layer, and one via at each end carried it.
    dict(net="GND", pads=("C25.2",), vias=((53.0, 21.2), (53.0, 22.0)), tracks=(
        (0.4, ((52.05, 21.4), (52.8, 21.4), (53.0, 21.2))),
        (0.4, ((52.05, 21.4), (52.4, 21.4), (53.0, 22.0))))),
    dict(net="EPD_SW", pads=("L2.2", "Q1.3", "D2.2", "C26.1"), tracks=(
        (0.3, ((52.6, 25.0), (54.9, 25.0))),
        (0.3, ((54.9, 25.0), (56.91, 25.0))),
        (0.3, ((54.9, 25.0), (54.9, 24.05))),
        (0.3, ((54.9, 25.0), (54.9, 26.05))),
    )),
    # Probe R19 on the existing diagonal. Keep the 2.54 mm pair beside the ground return.
    dict(net="EPD_RESE", pads=("Q1.2", "R19.1", "J5.3", "TP29.1"), vias=((59.8, 23.95),), tracks=(
        (0.2, ((59.8, 23.95), (60.7, 24.85), (60.7, 25.34)), "bottom"),
        (0.3, ((58.69, 24.35), (59.4, 24.35), (59.8, 23.95), (59.9, 23.85), (61.075, 23.85))),
        (0.2, ((61.075, 23.85), (61.8, 23.85), (62.1, 23.55), (62.1, 21.8), (62.4, 21.5), (_J5, 21.5))),
    )),
    # (Since 2026-12-19 its via stands level with the gap between the fuse's two lands, 0.2 mm right of
    # them, and its track enters R19's land on the land's centre line, 1.3 mm long. Until then the via
    # stood at (59.6, 22.8), where the fuse's lower land is now, and the track ran 1.9 mm below the land
    # and up into it. The place is set by the rings printed round the back pads: a via keeps 0.1 mm from
    # a ring, here 0.05 mm more from GND's (TP30) and 0.11 mm more from 3V3's (TP2).)
    # (The second via, 2026-12-24, in the back pad TP30, midway between R19's lands.)
    dict(net="GND", pads=("R19.2", "TP30.1"), vias=((59.8, 22.2), (60.9, 22.88)), tracks=(
        (0.3, ((59.8, 22.2), (60.1, 21.9), (61.075, 21.9))),
        (0.3, ((61.075, 21.9), (61.075, 22.705), (60.9, 22.88))),
    )),
    dict(net="EPD_GDR", pads=("Q1.1", "R18.1", "J5.2"), tracks=(
        (0.2, ((58.69, 25.65), (59.45, 25.65), (59.6, 25.5), (60.05, 25.5))),
        (0.2, ((60.05, 25.5), (60.05, 25.1), (60.35, 24.8), (62.1, 24.8),
               (62.5, 24.4), (62.5, 22.3), (62.8, 22.0), (_J5, 22.0))),
    )),
    # R18's ground via, which D3's ground land joins from below (2026-12-08)
    dict(net="GND", pads=("R18.2", "D3.1"), vias=((60.0, 27.6),), tracks=(
        (0.3, ((61.75, 25.5), (61.75, 26.95), (61.1, 27.6), (60.0, 27.6))),
        (0.4, ((60.0, 28.8), (60.0, 27.6))),
    )),
    dict(net="EPD_PUMP", pads=("C26.2", "D3.2", "D4.1"), tracks=(
        (0.3, ((54.9, 27.95), (54.9, 28.8))),
        (0.3, ((52.85, 28.8), (54.9, 28.8))),
        (0.3, ((54.9, 28.8), (56.7, 28.8))),
    )),
)
# +5V's run along the bottom of the converter, from the switch's side to the sensor regulator, drawn by
# hand (2026-12-07, Norman's review: "straighten the trace around it perfectly"). Straight at y 30.0
# from x 46.0 to 67.3: 0.4 mm from D4's and D3's pads above since 2026-12-08 (both lie at y 28.8);
# 0.2 mm from D4's pads above and from D3's ground land below before that, once D3 stood
# 0.3 mm lower than it did (it stood at y 28.9, and the router's run stepped up to y 29.7 beside its
# land). The router joins both ends. Left to the router after D3 moved it went round D3 along y 31.7.
PLUS5_FEED = (dict(net="+5V", tracks=(
    (0.4, ((45.7, 27.5), (45.7, 29.7), (46.0, 30.0), (67.3, 30.0), (67.7, 29.6), (67.7, 28.8))),
    # the branch into R31, the damping resistor of C36 (2026-12-13; PLUS5_DAMP below): from the feed's
    # corner down its own diagonal to the resistor's land, 1.5 mm
    (0.4, ((46.0, 30.0), (45.4, 30.6), (44.8, 30.6))),)),)
PREROUTED = PREROUTED + BOOST
# Three driving-voltage lines from their back pads to J5, drawn where the router had them on the board
# before the fuse (2026-12-19; seed 1, point for point): with F1 in the board the router laid them in
# another order, VDD on VSH1's way on the top layer and VSH1 on the bottom layer round J5's upper end into
# its pin from the right. Drawn, the board's copper outside the converter's feed stays the reviewed one.
# VGH: from TP18's via on the bottom layer to the via above the converter, and on the top layer to pin 21.
# VSH1: on the top layer from TP17's via to pin 20, past C19 (2026-12-24). VDD is drawn with J5_UPPER.
DRIVE_LINES = (
    dict(net="EPD_VGH", pads=("TP18.1", "J5.21"), vias=((59.7, 19.1),), tracks=(
        (0.2, ((55.2, 10.0), (55.8, 10.0), (56.6, 9.2), (59.2, 9.2), (59.7, 9.7), (59.7, 19.1)), "bottom"),
        (0.2, ((55.2, 10.0), (57.7, 12.5), (_J5, 12.5))),
    )),
    dict(net="EPD_VSH1", pads=("TP17.1", "J5.20", "C19.1"), tracks=(
        (0.2, ((53.6, 8.4), (53.6, 9.3), (54.9, 10.6), (55.2, 10.6), (57.6, 13.0), (_J5, 13.0))),
        (0.2, ((55.72, 12.2), (56.8, 12.2))),
    )),
    dict(net="GND", pads=("C19.2",), vias=((53.2, 12.2),), tracks=((0.2, ((54.28, 12.2), (53.2, 12.2))),)),
)
PREROUTED = PREROUTED + DRIVE_LINES
# The top layer between the MOSFET's drain pad and its source and gate pads is kept for ground:
# it is the one gap through the converter that the switch node does not close, and the router
# took a +3V3 track through it, under the MOSFET, on its way to the sensor regulator's pull-up.
BOOST_KEEP_TOP = ((57.5, 23.6, 58.1, 26.4),)
# J5's pins 17 (VSS) and 18 (VDD), drawn by hand (2026-11-24). Left to the router, pin 17's
# ground via stood right beside the pads, 0.4 mm below pin 18's line: pin 18 could not get out
# in any of sixteen runs. Now both leave to the left side by side, and pin 17's via stands
# 2.7 mm from the pads, where the lines above have fanned out; the router takes VDD on from
# the end of its stub.
# 2026-12-11 (evening): pin 17's via 0.2 mm higher, at the end of a diagonal, as J5_GND does it for
# pin 8. On the pin's own line it stood 0.1 mm too near the line of pin 16 below (y 15.0) for a track
# to pass: with the lands of that day the router took +3V3 past it on the top layer, 0.1 mm lower,
# and stepped back up beside it (a jog of 0.14 mm in the audit).
# 2026-12-24 (review finding F70): C18 lies 2 mm left of the pads, its supply land on pin 18's line and
# its ground land on pin 17's, which runs on below it; both ground ends have a via. VDD's back pad TP24
# moved with it, from below the capacitor row to 1.7 mm above a via between C18 and the pads.
J5_UPPER = (
    dict(net="EPD_VDD", pads=("J5.18", "C18.1", "TP24.1"), vias=((62.2, 13.9),), tracks=(
        (0.2, ((_J5, 14.0), (62.3, 14.0), (62.2, 13.9), (62.1, 13.8), (60.92, 13.8))),
        (0.2, ((62.2, 13.9), (62.2, 12.2)), "bottom"),
    )),
    dict(net="GND", pads=("J5.17", "C18.2"), vias=((62.1, 14.75), (58.35, 13.9)), tracks=(
        (0.2, ((_J5, 14.5), (62.35, 14.5), (62.1, 14.75))),
        (0.2, ((62.35, 14.5), (59.9, 14.5), (59.48, 14.08), (59.48, 13.8), (58.45, 13.8), (58.35, 13.9))),
    )),
)
PREROUTED = PREROUTED + J5_UPPER
# Five pads on the back that stood in the bottom layer's busiest stretch, between the USB
# connector and the buck converter and at the start of the sensor bus, get a short stub on the
# top layer to a via in the pad instead (2026-11-24): the router no longer has to reach them on
# the bottom layer, and three of them move to where that layer is quiet.
#   5V: from the fuse's output pad to the right, clear of the RST line (until 2026-12-06).
#   3V3: on the link from the boost converter's input capacitor to its inductor (in BOOST).
#   SDA, SCL: beside their pull-ups, each from its pull-up's signal pad.
#   (INT: straight up from the free end of the BMP_INT run, until that line became the
#   microphone's data line on 2026-12-06 and its pad TP12 went.)
BACK_PAD_STUBS = (
    # (5V's pad stands on a via of the protection switch's output since 2026-12-06: SWITCH)
    dict(net="I2C_SDA", pads=("TP9.1", "R12.2"), vias=((40.3, 29.4),),
         tracks=((0.2, ((41.6, 30.1), (41.2, 30.1), (40.5, 29.4), (40.3, 29.4))),)),
    dict(net="I2C_SCL", pads=("TP10.1", "R13.2"), vias=((44.6, 30.5),),
         tracks=((0.2, ((43.2, 30.1), (43.5, 30.1), (43.9, 30.5), (44.6, 30.5))),)),
)
PREROUTED = PREROUTED + BACK_PAD_STUBS
# SCL from the module to the start of the sensor bus, drawn by hand (2026-12-05). Left to the
# router, this one connection (pin 7 of the module) stayed open in most seeds: it has to pass the
# stretch between the USB connector and the buck converter, where VBUS, the USB data lines, the RST
# line, SDA and the interrupt line pass as well. The way drawn here is the one the router found on
# the board of that morning (seed 11), point for point: down from the pin to a via below the pad
# row, on the bottom layer under the module's lower right corner and up to y 18.4, round the USB
# protection part, to a via left of the fuse, and on the top layer below the fuse's VBUS diagonal
# to where the bus's SCL run begins.
SCL_FEED = (
    dict(net="I2C_SCL", pads=("U4.7",), vias=((15.8, 27.6), (37.1, 25.0)), tracks=(
        (0.2, ((15.4, 25.8), (15.4, 27.3), (15.7, 27.6), (15.8, 27.6))),
        (0.2, ((15.8, 27.6), (16.4, 28.2), (21.1, 28.2), (30.9, 18.4), (33.3, 18.4), (37.1, 22.2), (37.1, 25.0)), "bottom"),
        (0.2, ((37.1, 25.0), (39.7, 27.6), (39.7, 29.7), (42.4, 32.4))),
    )),
)
PREROUTED = PREROUTED + SCL_FEED
# Back pads for five of the display's driving voltages (2026-11-25, Norman): with the panel above
# the parts, the capacitors they were measured on are covered. Each stands on a via below its
# capacitor's signal pad, in two rows (1.0 and 2.6 mm below the pads), since the capacitors stand
# at 1.6 mm pitch and two pads side by side need 2 mm; the router takes each line on to J5 from
# its via. VDD and VSH2 had none (1.8 V and 5 V, not needed to find a fault in the boost
# circuit); VDD's TP24 came on 2026-12-05 (below), VSH2's TP27 on 2026-12-09 on its line to J5
# (VSH2_PAD). RST's pad stands on a via of its hand-drawn line (RST_PAD).
_ROW = (round(DRIVE_CAP_Y + 1.8, 3), round(DRIVE_CAP_Y + 3.4, 3))     # 1.0 and 2.6 mm below the capacitors' signal pads
DRIVE_PADS = {"TP17": ("EPD_VSH1", None, 53.6, _ROW[0]), "TP18": ("EPD_VGH", "C22", 55.2, _ROW[1]),
              "TP19": ("EPD_VSL", "C21", 56.8, _ROW[0]), "TP20": ("EPD_VGL", "C23", 58.4, _ROW[1]),
              "TP21": ("EPD_VCOM", "C24", 60.0, _ROW[0])}
# (TP17 kept its place when C19 went to J5 on 2026-12-24. The panel's 1.8 V on TP24, added 2026-12-05
# (Norman), stood at the row's left end until then: J5_UPPER.)
PLACEMENT.update({"TP23": (*USB_PAD, 0), "TP25": (*QWIIC_PAD, 0)})
PREROUTED = PREROUTED + tuple(
    dict(net=name, pads=(f"{cap}.1", f"{ref}.1") if cap else (f"{ref}.1",), vias=((x, y),),
         tracks=((0.2, ((x, round(DRIVE_CAP_Y + 0.775, 3)), (x, y))),) if cap else ())
    for ref, (name, cap, x, y) in DRIVE_PADS.items())
PLACEMENT.update({ref: (x, y, 0) for ref, (name, cap, x, y) in DRIVE_PADS.items()})
PLACEMENT["TP24"] = (62.2, 12.2, 0)
# VGL from TP20's via to D4 and C28, drawn by hand round the boost converter (2026-12-08, Norman; review,
# open point 12): on the bottom layer down x 59.1 as before, to above the converter, left at y 20.6 above
# C25 (0.4 mm from BUSY's run at y 20.0 and from C25's ground via), down x 48.8 outside L2 (0.2 mm from
# the 3V3 test pad TP2) to a via, and on the top layer straight down onto the link from D4 to C28.
# Proposal: docs/images/rev-2.0/vgl-round-proposal.png. Until then VGL ran on down x 59.1 to a via at
# y 26.4, inside the bottom area kept for ground under the switching loop (DISPLAY_GROUND_AREAS) and
# between R19's ground via and the rest of that area, and on the top layer back between C26's pads
# (0.25 mm from the switch node's pad) to D4: R19's ground via reached C25's on the bottom layer only
# by 16 mm round VGL's end (7.3 mm now, the straight line is 7.0). (Straight at x 59.1 since Norman's
# review of 2026-12-07, "This via is not centered"; at x 59.3 with a diagonal step before that.)
VGL_ROUND = (
    dict(net="EPD_VGL", pads=("TP20.1", "D4.2", "C28.1"), vias=((48.8, 27.7),), tracks=(
        (0.2, ((58.4, 10.0), (58.4, 10.6), (59.1, 11.3), (59.1, 20.1), (58.6, 20.6), (49.3, 20.6), (48.8, 21.1),
               (48.8, 27.7)), "bottom"),
        (0.2, ((48.8, 27.7), (48.8, 28.8))),
        (0.3, ((49.55, 28.8), (48.8, 28.8))),
        (0.3, ((48.8, 28.8), (48.075, 28.8))),
    )),
)
PREROUTED = PREROUTED + VGL_ROUND
PLACEMENT["TP22"] = (*RST_PAD, 0)
# A second capacitor on VGH and on VGL, at the diodes (2026-11-25, Norman), as the reference circuit
# draws the one on VGH: C27 upright beside D2, its VGH pad level with D2's cathode, 2 mm away;
# C28 left of D4's anode, 1.5 mm away. Each on a 0.3 mm link, each with its own ground via. The
# first ones stay at J5.
PLACEMENT["C27"] = (56.9, 21.525, 270)    # VGH pad at the top, level with D2's cathode; ground pad below
PLACEMENT["C28"] = (47.3, 28.8, 180)      # VGL pad on the right, towards D4 (level with D4: y 29.0 until 2026-12-08)
PREROUTED = PREROUTED + (
    dict(net="EPD_VGH", pads=("D2.1", "C27.1"), tracks=((0.3, ((54.9, 20.75), (56.9, 20.75))),)),
    # (its via 0.1 mm nearer the capacitor since 2026-12-19, x 57.8: 0.2 mm from the fuse F1's lands)
    dict(net="GND", pads=("C27.2",), vias=((57.8, 22.3),), tracks=((0.3, ((56.9, 22.3), (57.8, 22.3))),)),
    # (the link from D4 to C28 is in VGL's own group since 2026-12-08: VGL_ROUND)
    dict(net="GND", pads=("C28.2",), vias=((45.6, 29.0),), tracks=((0.3, ((46.525, 29.0), (45.6, 29.0))),)),
)
# The top layer between the boost inductor's pads is kept for ground too (2026-11-25): the router
# took VGL (-20 V) through there, 0.25 mm from the pad of the switch node.
BOOST_KEEP_TOP = BOOST_KEEP_TOP + ((50.3, 23.3, 51.9, 26.7),)
PLACEMENT.update({"TP1": (40.0, 19.6, 0), "TP2": (61.0, 17.0, 0)})
# The display fuse (2026-12-19; BOOST has the reason and the tracks): upright, rail land up, 1.05 mm left
# of R19's lands, 3.5 mm from the frame's nearest post, its rail land 0.3 mm below VGH's line from C27 (the
# router keeps 0.25 mm there; 0.1 mm higher it stepped that line up by 0.05 mm beside the land). TP31, its far side, where TP2 stood until then.
PLACEMENT.update({"F1": (58.8, 22.35, 270), "TP31": (49.6, 22.6, 0)})
BACK_SIDE = BACK_SIDE | {"TP31"}
# No top copper under the fuse's body between its lands (2026-12-19, both independent reviews of the fuse):
# the ground pour ran through there, 0.2 mm from each land, and joined two vias into the back pour under a
# part that works by heating itself; Bourns gives the terminal's length under the body only as a minimum
# (0.20 mm) and warns that excess solder may short. From 0.15 mm left of the lands to 0.15 mm right of them,
# from land to land; C27's and R19's ground vias stand outside it and reach the back pour as before.
F1_UNDER = (58.15, 21.85, 59.45, 22.85, "No copper under the fuse")
# The buck converter's two ground connections get one via each, drawn by hand where revision
# 1.0's board has them: at the converter's ground pin (with the input capacitor C1) and at the
# output capacitor C2. (From 2026-11-23 to 2026-12-06 each had a second one beside it, against "a
# single point of failure"; TI's layout drawing, figure 8-24, has none such, revision 1.0's board
# has one via at each pad, and the second one at the ground pin lay 0.03 mm into the converter's
# pin-1 mark. Taken out, Norman, 2026-12-06.) The link from the ground pin to C1 is the one from
# PREROUTED above.
BUCK_GND = (
    dict(net="GND", pads=("U2.1", "C1.2"), vias=((37.1, 16.3),), tracks=(
        (0.3, ((36.5, 15.7), (36.5, 16.2), (36.3, 16.4), (35.2, 16.4), (35.0, 16.6), (35.0, 16.9), (34.6, 17.3),
               (33.9, 17.3))),
        (0.3, ((36.5, 16.2), (36.6, 16.3), (37.1, 16.3))),
    )),
    dict(net="GND", pads=("C2.2",), vias=((33.2, 9.0),), tracks=(
        (0.4, ((34.1, 9.0), (33.2, 9.0))),
    )),
)
PREROUTED = tuple(g for g in PREROUTED if not (g["net"] == "GND" and g["pads"] == ("U2.1", "C1.2"))) + BUCK_GND
# R15, the pull-down on QWIIC_EN, stands right of the Qwiic regulator U9, beside the enable pin it
# holds low (2026-11-24; it stood left of U9 at 42.3 / 12.0). Its ground pad has its via drawn by
# hand, to the right, in the open bottom pour. Where it stood, its via was in the channel between
# the CS and SCK lines' vias and the DC line's run on the bottom layer, down which the router
# takes I2C_SDA and I2C_SCL: in ten of twelve seeds those two closed the via in on both layers,
# and R15 had no ground. A strip of the bottom layer kept for ground beside the via cured that
# and cost the two bus lines their way. (The ground test pads TP4, TP13 and TP14 had hand-drawn
# stubs while they were on the component side; on the back they lie in the bottom pour.)
PLACEMENT["R15"] = (47.6, 13.4, 270)       # QWIIC_EN pad up, level with U9's enable pin; ground pad down
# The enable line still comes through under U9, between its pads, as on 1.0, and now runs on from
# the enable pin to R15 on the right; its free end on the left is where the router joins it.
# Left of U9 the line passes the buck inductor L1 on the bottom layer (2026-11-24, Norman): a via
# on either side of L1, 3.5 mm on the bottom between them, under the gap between L1's pads. On the
# top layer nothing may lie under the coil (L1_UNDER), and with that strip simply closed no seed
# routed the board: the line needs this way through. It costs the bottom ground under the buck
# converter (BUCK_AREA) a slit under the inductor, 5 mm from the input loop at C1 and U2. The
# left via's place is fixed by the 3.3 V trunk that runs down beside it and by L1's pad; from
# there the router takes the line on to the module.
L1_HOP = ((34.2, 13.1), (37.7, 12.5))
PREROUTED = tuple(
    dict(net="QWIIC_EN", pads=("R15.1", "U9.3"), vias=L1_HOP, tracks=(
        (0.2, (L1_HOP[0], (34.8, 12.5), L1_HOP[1]), "bottom"),
        (0.2, (L1_HOP[1], (37.8, 12.4), (42.1, 12.4), (43.0, 11.5), (45.9, 11.5), (45.9, 12.6))),
        (0.2, ((45.9, 12.6), (46.6, 12.6), (46.9, 12.9), (47.6, 12.9))),
    )) if g["net"] == "QWIIC_EN" and "R15.1" in g["pads"] else g for g in PREROUTED)
# (width, pad, via). R15 had an entry here while it stood at the Qwiic regulator, (47.6, 13.9) to a via at
# (48.4, 13.9). It became the radar switch's pull-down at U13 on 2026-12-09, with its ground track in
# RADAR_LINES, and the entry stayed: its track, ending on no pad, was pruned as a dead end, and its via
# stood alone in the pour under the panel, named for a part 28 mm away. Taken out on 2026-12-12; the
# stitching sets that area's vias like any other's.
GND_PAD_VIAS = {
                # the module's ground pin 28: since R22's line runs just above it (2026-12-04) the top pour
                # reaches it with one thermal spoke only; a via of its own below the pad row, under the module
                "U4.28": (0.4, (7.8, 8.2), (7.8, 9.8))}
PREROUTED = PREROUTED + tuple(dict(net="GND", pads=(pad_name,), vias=(via,), tracks=((width, (pad, via)),))
                              for pad_name, (width, pad, via) in GND_PAD_VIAS.items())
PLACEMENT.update({ref: (x, y, 0) for ref, (x, y) in EPD_PADS.items()})
PLACEMENT["R20"] = (*R20_AT, 0)
PLACEMENT["R21"] = (*R21_AT, 90)
# R22, the board ID's pull-down on IO2 (2026-12-01, Norman). IO2 is module pin 27, the second pad
# of the top row, next to the ground pin 28. The only room by it is the strip between the top left
# mounting hole's keep-out (x 6.8) and the frame foot above the module (x 8.8, down to y 5.6):
# upright, its IO2 pad (pad 1) at the bottom towards the module, its ground pad at the top. It
# carries no current, so where it sits does not matter for the sensors.
PLACEMENT["R22"] = (7.9, 5.5, 90)
# Moved on 2026-12-04 (Norman), when the LED went down beside the panel into R22's place (below): up into
# the corner where the LED was, upright as before, its IO2 pad at the bottom. Its line runs down the LED's
# left side and into pin 27 from above, between the LED's pads and the module's. (Tried first: lying at
# 12.6 / 6.4, right of the LED. It sat across the LED's three colour lines and the RX line to TP16, and
# those, with R22's own, stayed open in twelve attempts.)
PLACEMENT["R22"] = (8.4, 2.6, 90)
# The status LED moves to the top left corner, above R22 and left of the panel (2026-12-03, Norman).
# At x 17.95 it sat 0.6 mm from the panel's top edge in plan view, so the case's light pipe would
# have passed 0.05 to 0.5 mm from the glass, where the bezel clamps it. Here the light pipe (1.5 mm
# across, straight up from the LED) keeps 1.15 mm from the glass's left edge (x 10.8) and 2 mm
# from the front shell's boss at H1; the LED's pads keep about 1 mm from the antenna keep-out
# (x 6.9). R9 to R11 stay by the module's pins; the router runs their lines along the top edge.
PLACEMENT["D1"] = (8.9, 2.0, 90)
# 2026-12-04 (Norman): the LED as far right and down as it goes, so its light sits beside the picture
# rather than off its corner. Right: the case's light channel (1.8 mm, in a 2.8 mm tube) has to rise past
# the glass's left edge (x 10.8), which puts the LED's centre at x 9.2 at most. Down: the module's top
# pad row starts at y 7.6; at y 5.6 the LED's pads end at 6.7 and leave room for the IO2 line into pin 27,
# right below the LED. R22 had this spot and moves up into the corner (above). Turned by 180 degrees, so that
# its three colour pads face up, level with R9 to R11 whose lines they take, and its supply pads face the module.
PLACEMENT["D1"] = (9.2, 5.6, 270)
# R22's line to pin 27, drawn by hand: down the LED's left side, then through the 0.9 mm between the LED's
# lower pads and the module's pads, into pin 27 from above, 0.3 mm from every pad. Left to the router it
# found no way: pin 28's ground via and an LED line round the LED's left side closed the gap.
PREROUTED = PREROUTED + (
    dict(net="BOARD_ID", pads=("R22.1", "U4.27"), tracks=(
        (0.2, ((8.4, 3.1), (7.7, 3.8), (7.7, 6.8), (8.0, 7.1), (8.8, 7.1), (9.1, 7.4), (9.1, 8.2))),)),
    # The ways out of the LED's top row for green (left pad) and red (middle pad), nested so they need not
    # cross: green up and over the LED to a via clear of the serial pads TP14 and TP15 on the back, red up
    # and right below it. The LED's colours run green, red, blue from the left, the resistors blue, red,
    # green, so the lines must nest; left to the router, green or red always stayed boxed in. The router
    # takes both on from here (they pass under EPD_MOSI like the blue line).
    dict(net="Net-(D1-GK)", pads=("D1.3",), vias=((10.2, 3.7),), tracks=(
        (0.2, ((8.5, 4.9), (8.5, 4.2), (9.0, 3.7), (10.2, 3.7))),)),
    dict(net="Net-(D1-RK)", pads=("D1.2",), tracks=(
        (0.2, ((9.2, 4.8), (9.2, 4.6), (9.5, 4.3), (10.8, 4.3))),)),
)
# (2026-12-05 to 2026-12-06 the series resistor R23, 1 ohm in a 2512 package, stood here upright at
# 43.5 / 24.5 between VBUS and the fuse; for its lands the frame foot below the display lines was
# cut back from x 44.6 to 45.8 and R21 moved 2 mm along the RST line. Both stay as they are: the
# protection switch's capacitor C29 reaches x 45.8 as well.)
# The protection switch and its parts (SWITCH, above PREROUTED). Courtyards: 0.5 mm between the
# chip and R23, 0.03 mm to R24, 0.09 mm to C29, and 0.03 mm from C29 to the frame foot.
PLACEMENT["U10"] = (*SWITCH, 270)
PLACEMENT["R23"] = (42.34, 21.9, 180)     # limit, lying: pad 1 (to the limit pin) on the right at 42.85, above the pin; pad 2
                                          # (ground) on the left at 41.83. Its pad 1 is 0.29 mm from the pin-1 mark's corner
# (2026-12-07, late, Norman: VBUS straightened. It runs straight along y 26.4 under the chip, so R24 went
# left of it and C29 0.25 mm down. They stood at 42.2 / 26.89, below the enable pin, and 45.0 / 25.375,
# and VBUS dipped to y 27.4 for R24's pad.)
PLACEMENT["R24"] = (41.0, 25.89, 90)      # enable pull-up: pad 1 (VBUS) above the VBUS track's dip; pad 2 level with the enable pin
PLACEMENT["C29"] = (45.0, 25.625, 90)     # input: pad 1 (VBUS) on the VBUS track at y 26.4, pad 2 (ground) up at y 24.85
PREROUTED = PREROUTED + (
    # Every track here meets its pins on their centre lines (2026-12-07, Norman's review: they ran
    # 0.025 to 0.05 mm beside them, on the 0.1 mm grid; the pins lie on 0.025 mm).
    dict(net="USB_EN", pads=("R24.2", "U10.4"), tracks=((0.2, ((41.0, 25.375), (42.2, 25.375))),)),
    dict(net="USB_ILIM", pads=("U10.2", "R23.1"), tracks=((0.2, ((42.85, 23.425), (42.85, 21.9))),)),
    dict(net="GND", pads=("U10.5", "U10.7", "C29.2"), vias=((45.0, 23.5), (46.1, 24.4)), tracks=(
        (0.2, ((42.85, 25.375), (42.85, 24.6))),                 # pin 5 into the exposed pad's land
        # the land out of the chip's side, down into the capacitor's pad from the left along its centre
        # line; the two vias join that pad from above and from the right (until 2026-12-07 the land ran
        # on at y 24.4 over the pad's upper edge, and the pieces into the pad lay on top of each other)
        (0.5, ((43.2, 24.4), (44.1, 24.4), (44.55, 24.85), (45.0, 24.85))),
        (0.4, ((45.0, 23.5), (45.0, 24.85))),
        (0.4, ((45.0, 24.85), (45.65, 24.85), (46.1, 24.4))),
    )),
)
PLACEMENT["TP4"] = (44.6, 24.2, 0)
SILK_LABELS = tuple(lab for lab in SILK_LABELS if lab[:3] != ("GND", 44.6, 25.1)) + (("GND", 44.6, 25.9, 0.8),)
# The I2C pull-ups move to where the hand-drawn bus starts at the bottom edge (in 1.0 they sat
# on the bus's straight run to the bridge, which revision 2.0 no longer passes): each signal pad
# drops straight onto its bus run's free end, the supply pads join the supply run to the right.
# The two probe pads sit beside them, each on its line (decided 2026-11-22).
PLACEMENT.pop("J3")
PLACEMENT.update({
    "R12": (41.6, 29.6, 270),    # SDA pull-up: above the free end of the SDA run (x 40.8-42.4)
    "R13": (43.2, 29.6, 270),    # SCL pull-up: above the free end of the SCL run (x 42.4-44.0)
    "TP9": (40.3, 29.4, 0),      # SDA probe, left of its pull-up (on the back, see BACK_PAD_STUBS)
    "TP10": (44.6, 30.5, 0),     # SCL probe, right of its pull-up
    # a second ground pad for a scope's ground clip, by the boost converter
    "TP13": (60.0, 2.4, 0),
    # (The fallback serial port's three pads TP14 to TP16, GND, TX and RX, stood here at y 4.0 above
    # module pin 25 until 2026-12-06: IO16 and IO17 now carry the microphone's clock and word select.)
})
# the "Up" arrow and its text make room for them, further right on the same line
UP_ARROW = (47.6, UP_ARROW[1], UP_ARROW[2], UP_ARROW[3])
# The board name and the "Up" arrow stood on the sensor island, below the BMP581, from 2026-11-22 to
# 2026-12-06 (NAME_AREA, x 78-96, y 28.4-33.7). The microphone took that strip, and they went onto the
# back (Norman, 2026-12-06; docs/research/microphone-and-light-sensor.md): into the antenna's strip
# left of the module, between its two mounting holes, where no copper is, so no via or pad can come
# into them and they cost the router nothing. A column on BACK_MARK_X: the arrow towards the top
# edge, "Up" below it, and the name below that on two lines, turned to read upwards from the back.
# Since 2026-12-25 that strip is cut away (ANTENNA_NOTCH), and the same column stands on the back of the sensor
# island, behind the SCD41: bare board there too, no copper, via, pad or other name in x 107.6 to 112.6, y 1.9 to 22.8.
BACK_MARK_X = 109.0
BACK_MARK_Y = (1.9, 22.8)
BACK_ARROW_LEN = 2.6          # tip to tail
BACK_UP_GAP = 0.4             # tail of the arrow to the top of "Up"
BACK_NAME_GAP = 1.2           # "Up" to the start of the name
NAME_LINES = ("ClimaSense", "Rev 2.0")
NAME_LINE_GAP = 0.7           # from the foot of the upper line to the top of the lower one
# Each board's serial number (2026-12-08, Norman), printed by JLCPCB: order option "2D barcode (serial
# number)", serial number only, prefix "S/N ", no unique string, four digits from 0001
# (docs/hardware/ordering.md). JLCPCB sets it in one line into a filled rectangle of 2 x 10 mm on the
# silkscreen, the size its help page asks for ("How to remove order number from your PCB", 2025-05-28),
# and replaces the rectangle; without the option on the order page the rectangle is printed as it is.
# On the back behind the module, beside the board's name, on ground pour with no track (JLCPCB: reads
# best over large copper, not over tracks, holes or other silkscreen); it keeps the vias out like a
# label (on the board of 2026-12-08 the nearest stood 0.7 mm from it).
SERIAL_FIELD = (8.2, 3.0, 18.2, 5.0)     # x0, y0, x1, y1, board frame
SILK_LABELS = tuple(lab for lab in SILK_LABELS if lab[0] != "ClimaSense Rev 2.0")
# Every test pad's label, and on which side of the pad it stands (a third entry moves it from there, in mm). Its position is worked out when the
# board is drawn (pad_label_position): the gap between the outer edge of the pad's silkscreen circle
# and the nearest edge of the letters, as KiCad draws them, is TP_LABEL_GAP, and the letters are
# centred on the pad across that direction (2026-11-22, Norman: the labels sat at different
# distances, SCK almost on its circle).
TP_LABEL_GAP = 0.4
TP_LABELS = {
    # (5V above its pad since 2026-12-05: below it, it met USB's name, which stands right of its own pad)
    "TP1": ("5V", "above"), "TP2": ("3V3", "right"), "TP3": ("3VS", "left"), "TP4": ("GND", "left"),
    # 2026-12-05 (Norman: labels clearly readable, no via in one). CS above its pad and SCK right of its
    # pad: below them, the two names touched each other, and SCK's ended at the DC pad's circle. 3V3 and
    # RST right of their pads: 3V3 stood above its pad, 0.25 mm under DC's name, and RST's name below
    # its pad had the ground via of C25 in it.
    # 2026-12-07 (TP8 and TP23 moved for the re-assigned pins): GND left of its pad and BSY below its
    # pad; GND below met USB's name, right and above it had a via in it, and BSY right of its pad met DC's.
    # SDI 0.03 mm below its pad's centre since 2026-12-08: the rings grew by that much (clear_silk),
    # and VDD's name above it came to 0.37 mm.
    "TP5": ("SCK", "right"), "TP6": ("SDI", "right", (0.0, 0.03)), "TP7": ("CS", "above"), "TP8": ("BSY", "below"),
    # 2026-12-07, late (the five pads of the island's lines in a row in the centre): all names above.
    "TP9": ("SDA", "above"), "TP10": ("SCL", "above"), "TP11": ("DC", "below"),
    "TP12": ("BCK", "above"), "TP14": ("SD", "above"), "TP15": ("WS", "above"),
    # (The serial pads TP14 to TP16 and their labels GND, TX and RX went on 2026-12-06.)
    "TP13": ("GND", "right"),
    # the driving voltages, in two rows: names above the upper row and below the lower one
    "TP17": ("SH1", "above"), "TP18": ("VGH", "below"), "TP19": ("VSL", "above"), "TP20": ("VGL", "below"),
    "TP21": ("COM", "above"), "TP22": ("RST", "right"),
    # USB right of its pad, under the fuse, where the RST line and the fuse's pads leave no room for a
    # via anyway. (Left of the pad the name touched the RST line's via and lay over the protection part
    # U1; below it, it had a via of the USB data line in it. Both vias are drawn by hand.)
    "TP23": ("USB", "below", (0.7, 0.0)), "TP24": ("VDD", "above"), "TP25": ("3VQ", "right"),
}
# their hand-placed labels from before go: every test pad is on the back now, so no label on the
# component side names one (the 3V3 and 5V pads moved, and their old labels had stayed behind)
SILK_LABELS = tuple(lab for lab in SILK_LABELS if lab[0] not in {entry[0] for entry in TP_LABELS.values()} | {"TX", "RX"})
# SENS_EN (IO10, lower pin row) runs with the sensor bus to the regulator's pull-up R5 by U3:
# drawn by hand on the bottom layer under the bus along the bottom edge, from right of the USB
# connector to below R5; the router joins its ends. Left to the router it found no way through.
SENS_EN_FEED = (dict(net="/SENS_EN", tracks=((0.2, ((38.6, 32.6), (64.6, 32.6)), "bottom"),)),)

# --------------------------------------------------------------------------
# 2026-12-07: the module's pins re-assigned so that every line has a way (Norman; drawn as a
# proposal, docs/hardware/rev-2.0-mic-light-check.md). The six lines to the sensor island leave
# the lower pin row (4 to 9) beside each other and run as one bundle along the bottom edge on the
# bottom layer, under the USB connector, to the bus; the display's four data lines and the Qwiic
# lines leave the upper row through vias inside the module and run east under it on the bottom
# layer, then along a band below the switches; RST, BUSY and the module's side of the USB pair
# leave the lower row's pins 11 to 14 the same way and pass the protection part U1. Every line of
# the module is drawn here; the router only joins the short local ones (EN to R6, BOOT,
# the LED's resistors, the supplies). Each via inside the module stands 0.7 mm in from its pad,
# tented. The groups this replaces are taken out first.
_REDRAWN_NETS = {"QWIIC_SCL", "QWIIC_SDA", "QWIIC_EN", "EPD_DC", "EPD_RST", "EPD_CS", "EPD_SCK", "EPD_MOSI",
                 "EPD_BUSY", "BOARD_ID", "Net-(D1-GK)", "Net-(D1-RK)", "+3V3_QWIIC"}
_REDRAWN_GROUPS = {("I2C_SDA", "TP9.1"), ("I2C_SCL", "TP10.1"), ("I2C_SCL", "U4.7"), ("GND", "C28.2")}
PREROUTED = tuple(g for g in PREROUTED if g["net"].lstrip("/") not in _REDRAWN_NETS
                  and (g["net"].lstrip("/"), g["pads"][0] if g["pads"] else None) not in _REDRAWN_GROUPS)
_LOW = {n: round(11.6 + (n - 4) * 1.27, 2) for n in range(3, 15)}       # lower pin row: x of pin n
_UP = {n: round(24.3 - (n - 15) * 1.27, 2) for n in range(15, 28)}      # upper pin row
_LOW_PAD, _UP_PAD = 25.75, 8.25          # centre of the pads' rows
_LOW_VIA, _UP_VIA = 24.3, 9.7            # the vias inside the module, 0.7 mm in from the pads

# Lower row, pins 4 to 9, and the sensor island (2026-12-07, evening, Norman: "all signal traces on the
# bottom side", "drop to the bottom layer in the sensor island where the traces exit the components";
# picture docs/images/rev-2.0/mic-bundle-bottom.png): each of the six lines drops through one via right
# below its pin and runs on the bottom layer, the six side by side 0.4 mm apart, to the parts it
# serves, where it comes up through one via beside each pin. Nothing between runs on the top layer.
# The lanes' order is the vias' order (the leftmost via takes the lowest lane), and the microphone's
# three lines have to lie below the I2C pair; only pins 4 and 5 lie left of SDA, so WS (pin 8) crosses
# under SDA's and SCL's vias on the top layer to a via of its own left of them. (Straight down from
# its pin to a via between SDA's lane and SD's was drawn too, docs/images/rev-2.0/mic-ws-straight-
# proposal.png: the via pushes SD and SCK 0.4 mm lower and FH1 0.4 mm further down; not taken.) The microphone's lines
# run on along the bottom edge and across the island's bottom bridge, SCK lowest (below the USB
# connector's front shield legs, the other five between its legs); the I2C pair turns up the strip in
# front of J5 and crosses the middle bridge, then runs from part to part: SCD41, VEML6031, SGP41, the
# SHT45's rows through the tongue's neck, BMP581. The bus's pull-ups R12 / R13 sit at the BMP581's two
# vias (where they stood, each would have needed a via in the bundle).
# Test pads (2026-12-07, late, Norman: SDA and SCL in the centre, outside the island, and pads for the
# microphone's lines; docs/images/rev-2.0/testpads-labels-vbus-proposal.png): five pads on the back, each
# on its own lane, in a diagonal row right of the USB connector, x 41.6 to 55.2 (BCK, SD, WS, SDA, SCL,
# from bottom left), names above them. Where a pad sits, its neighbouring lanes are 0.8 mm from it
# instead of 0.4 mm: the microphone's three rise to 31.0 / 31.8 / 32.6 behind the USB connector and
# each drops back after its own pad, SDA steps down to 30.2 for its pad and SCL's, SENS_EN up to 28.6
# for SCL's and on to its via. Further right the boost converter's vias (x 58 to 60) are in the way.
# The frame's hole FH1 moves 0.5 mm down so that the six run together above it. SENS_EN leaves the
# bundle through a via left of R5. Under the USB connector the five lanes keep 0.18 mm from its rear
# shield legs and 0.35 mm from the front ones; SCK keeps 0.25 mm below the front ones.
_BUNDLE_VIA = {4: (11.6, 26.95), 5: (12.87, 26.95), 6: (14.14, 26.95), 7: (15.41, 26.95), 9: (17.95, 26.95)}
_WS_VIA = (13.5, 27.9)
def _stub(pin):
    x, y = _BUNDLE_VIA[pin]
    return (0.2, ((_LOW[pin], _LOW_PAD), (x, y)))
FRAME_HOLES = ((15.5, 31.3),) + FRAME_HOLES[1:]
BUNDLE = (
    # Series resistors (2026-12-09, Norman, after a to-scale picture; gen_schematic.py has why): SCK
    # comes up after its first diagonal through a via into R29 on the top layer, where nothing else
    # runs, and drops back through a second via into its lane along the bottom edge; WS's own top-layer
    # piece from pin 8 to its via holds R30, below the I2C pair's vias.
    dict(net="MIC_SCK_MCU", pads=("U4.4", "R29.1"), vias=(_BUNDLE_VIA[4], (19.3, 31.3)), tracks=(
        _stub(4),
        (0.2, (_BUNDLE_VIA[4], (11.6, 28.8), (12.6, 29.8), (17.8, 29.8), (19.3, 31.3)), "bottom"),
        (0.2, ((19.3, 31.3), (20.29, 31.3))),)),
    dict(net="MIC_SCK", pads=("R29.2", "TP12.1"), vias=((22.3, 31.3),), tracks=(
        (0.2, ((21.31, 31.3), (22.3, 31.3))),
        (0.2, ((22.3, 31.3), (24.2, 33.2), (39.4, 33.2), (40.0, 32.6),
               (43.0, 32.6), (43.6, 33.2), (90.1, 33.2), (90.5, 32.8), (90.5, 28.0)), "bottom"),)),            # ends in the via of the microphone's SCK pin (MIC_LOCAL)
    dict(net="MIC_SD", pads=("U4.5", "TP14.1", "R47.1"), vias=(_BUNDLE_VIA[5], (87.8, 25.7)), tracks=(
        _stub(5),
        (0.2, (_BUNDLE_VIA[5], (12.87, 29.0), (13.27, 29.4), (18.0, 29.4), (19.2, 30.6), (38.4, 30.6), (39.6, 31.8),
               (46.4, 31.8), (47.4, 32.8), (87.4, 32.8), (87.8, 32.4), (87.8, 25.7)), "bottom"),
        (0.2, ((87.8, 25.7), (87.8, 24.55))),)),      # existing via to R47
    dict(net="MIC_WS_MCU", pads=("U4.8", "R30.1"), tracks=(
        (0.2, ((_LOW[8], _LOW_PAD), (_LOW[8], 27.1), (15.68, 28.1), (15.41, 28.1))),)),
    dict(net="MIC_WS", pads=("R30.2", "U11.1", "TP15.1"), vias=(_WS_VIA, (87.1, 27.2)), tracks=(
        (0.2, ((14.39, 28.1), (13.7, 28.1), _WS_VIA)),
        (0.2, (_WS_VIA, (13.5, 28.6), (13.9, 29.0), (18.2, 29.0), (19.4, 30.2), (38.6, 30.2), (39.4, 31.0),
               (49.8, 31.0), (51.2, 32.4), (86.7, 32.4), (87.1, 32.0), (87.1, 27.2)), "bottom"),
        # from the via's centre 0.022 mm at 45 degrees onto pin 1's centre line, then straight (2026-12-14,
        # review-fix: a 1.6-degree slant over 0.8 mm before)
        (0.2, ((87.1, 27.2), (87.122, 27.178), (87.9, 27.178))),)),
    # Take IO11 above the reset via to the old SDA lane. IO6 now carries BUSY.
    # Both signals change layers once under the module, clear of its thermal pad.
    dict(net="I2C_SDA", pads=("U4.12", "U6.10", "U12.2", "U7.3", "U8.4", "R12.2", "TP9.1"),
         vias=((13.4, 23.5), (81.0, 11.0), (96.85, 3.05), (94.35, 10.6), (90.3, 23.0), (83.0, 27.4)), tracks=(
        (0.2, ((21.76, 25.75), (21.76, 24.3), (20.96, 23.5), (13.4, 23.5))),
        (0.2, ((13.4, 23.5), (13.4, 25.4), (14.14, 26.14), (14.14, 28.2), (14.54, 28.6), (18.4, 28.6), (19.6, 29.8), (50.4, 29.8), (50.8, 30.2),
               (56.6, 30.2), (57.0, 29.8), (74.6, 29.8), (75.0, 29.4),
               (75.0, 17.7), (75.4, 17.3), (80.4, 17.3), (80.8, 16.9), (80.8, 2.0), (81.2, 1.6), (96.45, 1.6),
               (96.85, 2.0), (96.85, 10.2), (96.45, 10.6), (90.7, 10.6), (90.3, 11.0), (90.3, 23.0), (80.5, 23.0),
               (80.1, 23.4), (80.1, 27.0), (80.5, 27.4), (83.0, 27.4)), "bottom"),
        (0.2, ((80.8, 11.0), (81.0, 11.0)), "bottom"),             # SCD41 pin 10, from a via on its centre line
        (0.2, ((81.0, 11.0), (81.0, 10.0))),                       # (x 80.8, the lane's, until 2026-12-08)
        (0.2, ((96.85, 3.05), (95.945, 3.05))),                    # VEML6031 pin 2
        (0.2, ((94.35, 10.6), (94.65, 10.6), (95.15, 10.1))),       # SGP41 pin 3 (via 0.3 mm left since 2026-12-07: it stood 0.08 mm from the land, JLCPCB asks 0.09 from a mask opening)
        (0.2, ((90.3, 23.0), (91.6, 23.0))),                       # the SHT45's row through the tongue's neck
        (0.2, ((83.0, 27.4), (83.0, 25.7125))),                    # BMP581 pin 4
        (0.2, ((83.0, 27.4), (83.79, 27.4))),)),                   # pull-up R12
    # SCL's run past the BMP581 lies at y 23.6, not 23.9 (2026-12-07, second pre-order check): at 23.9 its
    # copper reached 0.05 mm under the package's top edge (y 23.95), and Bosch asks for no traces under the
    # part (BST-BMP581-DS004-13 section 8.2, BST-BMP5xy-HS000-00 section 3.2); now 0.25 mm outside it.
    dict(net="I2C_SCL", pads=("U4.7", "U6.9", "U12.5", "U7.6", "U8.2", "R13.2", "TP10.1"),
         vias=(_BUNDLE_VIA[7], (79.35, 8.75), (92.6, 1.0), (97.45, 7.6), (90.9, 23.6), (81.0, 25.2)), tracks=(
        _stub(7),
        (0.2, (_BUNDLE_VIA[7], (15.41, 27.8), (15.81, 28.2), (18.6, 28.2), (19.8, 29.4), (74.2, 29.4), (74.6, 29.0),
               (74.6, 17.3), (75.0, 16.9), (78.95, 16.9), (79.35, 16.5), (79.35, 1.4), (79.75, 1.0), (97.05, 1.0),
               (97.45, 1.4), (97.45, 10.8), (97.05, 11.2), (91.3, 11.2), (90.9, 11.6), (90.9, 23.6), (81.4, 23.6),
               (81.0, 24.0), (81.0, 25.2)), "bottom"),
        (0.2, ((79.35, 8.75), (81.0, 8.75))),                      # SCD41 pin 9
        (0.2, ((92.6, 1.0), (93.45, 1.85), (93.655, 1.85))),       # VEML6031 pin 5
        (0.2, ((97.45, 7.6), (97.45, 8.5))),                       # SGP41 pin 6
        (0.2, ((90.9, 23.6), (91.6, 23.6))),                       # the SHT45's row through the tongue's neck
        (0.2, ((81.0, 25.2), (82.237, 25.2))),                     # BMP581 pin 2
        (0.2, ((81.0, 25.2), (80.11, 25.2))),)),                   # pull-up R13
    # SENS_EN leaves the bundle through a via left of R5; the router takes it on to R5 and U3
    dict(net="SENS_EN", pads=("U4.9",), vias=(_BUNDLE_VIA[9], (65.8, 28.6)), tracks=(
        _stub(9),
        (0.2, (_BUNDLE_VIA[9], (17.95, 27.4), (18.35, 27.8), (18.8, 27.8), (20.0, 29.0), (53.4, 29.0), (53.8, 28.6),
               (65.8, 28.6)),
         "bottom"),)),
    # (The pull-ups' supply, pad 1 of R12 and R13, the router takes from the island's 3.3 V.)
    # IO8's pull-up R8 straight below its pin
    dict(net="IO8", pads=("U4.10", "R8.2"), tracks=((0.2, ((_LOW[10], _LOW_PAD), (_LOW[10], 28.19))),)),
    # C28's ground via moves up, off the bundle's lanes (0.2 mm higher with C28 since 2026-12-08)
    dict(net="GND", pads=("C28.2",), vias=((46.5, 27.7),), tracks=((0.3, ((46.5, 27.7), (46.5, 28.4))),)),
    # The light sensor's ground pin 4 at the top edge: the I2C pair's lanes run under it on the bottom
    # layer, so it has no via of its own, and the island has no pour. It goes round the part's right
    # side on the top layer to the other ground pin, 1: along the top edge (0.7 mm from it), down
    # between SDA's via and the mounting hole H3, and up into pin 1 from below, where the router
    # joins the island's ground.
    dict(net="GND", pads=("U12.4", "U12.1"),
         tracks=((0.2, ((94.8, 1.415), (94.8, 1.4), (95.4, 0.8), (97.0, 0.8), (97.5, 1.3), (97.5, 3.9), (97.1, 4.3),
                        (95.2, 4.3), (94.8, 3.9), (94.8, 3.485))),)),
    # The light sensor's supply pin 6 from its 100 nF C31, 0.2 mm as its other pins (2026-12-08, second
    # pre-order check: the router had drawn it 0.4 mm, 0.75 mm of copper into pin 6 against 0.2 to 0.4)
    dict(net="+3V3_SENS", pads=("C31.1", "U12.6"),
         tracks=((0.2, ((92.4, 3.05), (93.6, 3.05))),)),     # straight since C31 lies along the edge
)
PLACEMENT["R12"] = (84.3, 27.4, 180)      # SDA pull-up, beside the BMP581's SDA via
PLACEMENT["R13"] = (79.6, 25.2, 0)        # SCL pull-up, beside the BMP581's SCL via
PLACEMENT.update({"R29": (20.8, 31.3, 0),    # 100 ohm (33 until 2026-12-12) in MIC_SCK, right of the frame's bottom-left foot
                  "R30": (14.9, 28.1, 180),  # 100 ohm (33 until 2026-12-12) in MIC_WS, below the I2C pair's vias, above that foot
                  "TP12": (41.6, 32.6, 0),   # MIC_SCK ("BCK": the display's clock pad is SCK)
                  "TP14": (45.0, 31.8, 0),   # MIC_SD
                  "TP15": (48.4, 31.0, 0),   # MIC_WS
                  "TP9": (51.8, 30.2, 0),    # I2C_SDA
                  "TP10": (55.2, 29.4, 0)})  # I2C_SCL
# names of the new sensors, and the Qwiic connector's to its right (2026-12-07, late, Norman); the
# SGP41's moves below its part to make room for the light sensor's
SILK_LABELS = tuple(lab for lab in SILK_LABELS if lab[0] not in ("QWIIC", "SGP41")) + (
    ("QWIIC", 49.8, 3.3, 0.8),            # lying, 0.4 mm right of J2's courtyard
    ("VEML6031", 95.7, 6.2, 0.8),         # between the light sensor and the SGP41 (0.1 mm right since its letters are 1.1 mm high, 2026-12-14)
    ("SGP41", 96.3, 12.0, 0.8),           # below its part, above the cut-out
    ("ICS-43434", 82.6, 31.3, 0.8))       # left of the microphone (2026-12-07, Norman; below it,
                                          # C30's ground via lay under the letters). 1.5 mm lower
                                          # since 2026-12-14 (review and fix, L8): the ground via at
                                          # 110.3 / 30.0 of MIC_GND_LINK (2026-12-13) lay under its
                                          # last letter; further left it reaches the slot's edge
# The island's earlier hand-drawn I2C stubs (SCD41, BMP581) are replaced by the lines above; the
# microphone's own copper (R25 to pin 6, pin 4 to its via) stays.
BOOT_PAD = (28.0, 4.2)      # TP36, clear of the word BOOT on the front, on BOOT's line between R7 and the button (2026-12-25)
PG_PAD = (39.6, 14.2)       # TP38, off BUCK_EN's via at 39.6 / 16.4 (2026-12-25)
PREROUTED = tuple(g for g in PREROUTED if not (
    g["net"].lstrip("/") in ("I2C_SDA", "I2C_SCL", "MIC_SD", "MIC_WS", "MIC_SCK", "SENS_EN")
    and not any(p.startswith(("U11.", "R25.")) for p in g["pads"])))
# The island's 3.3 V runs up the strip in front of J5 on the top layer, from the regulator's test pad
# via (TP3) to where its row across the middle bridge starts. The bridge carries only ground and 3.3 V
# on the top layer now; the strip keeps its top layer as ground (the fold room has no parts) instead
# of its bottom layer, which the I2C pair and the microphone's lines cross.
SENSOR_BUS = ()
SENSOR_BUS_PLUS_X = 73.3                  # where the 3.3 V row across the bridge starts
SENSOR_BUS_FEEDS = (dict(net="+3V3_SENS", tracks=((0.4, ((72.3, 30.6), (72.3, 17.1), (SENSOR_BUS_PLUS_X, 16.1))),)),)
MIC_HOPS = ()
MIC_FEEDS = ()
SENS_EN_FEED = ()
STRIP_TOP_GROUND = ((71.7, 0.3, 75.9, 33.7),)
DISPLAY_GROUND_AREAS = tuple(a for a in DISPLAY_GROUND_AREAS if a[0] != round(J5_X + 2.15, 2))

# Upper row: a via 1.45 mm below each pad's centre; lanes east under the module on the bottom
# layer, each 0.4 mm apart (the first two 0.6), out past the module's right edge and up into a band
# below the two switches, y 4.7 to 7.1, clear of their ground vias at y 4.1. SCL's lane is the 0.6:
# it leaves its via on the via's centre line, and SDA's lane below needs 0.55 mm from that via. Its
# turn stands above SDA's (x 26.2, Norman's review of 2026-12-07; it was at 26.0), so that all the
# diagonals are 0.42 mm apart and their ends in the band 0.2 mm along x.
# pin: (net, lane under the module, x where it turns up, row in the band)
_UPPER = {16: ("QWIIC_SCL", 9.7, 26.2, 4.7), 17: ("QWIIC_SDA", 10.3, 26.2, 5.1), 18: ("EPD_MOSI", 10.7, 26.4, 5.5),
          23: ("EPD_SCK", 11.1, 26.6, 5.9), 24: ("EPD_CS", 11.5, 26.8, 6.3), 25: ("EPD_DC", 11.9, 27.0, 6.7),
          26: ("QWIIC_EN", 12.3, 27.2, 7.1)}
def _upper(pin, *rest):
    net, lane, xr, band = _UPPER[pin]
    x = _UP[pin]
    pts = [(x, _UP_VIA)] + ([(round(x + lane - _UP_VIA, 2), lane)] if lane > _UP_VIA else [])
    return [(0.2, ((x, _UP_PAD), (x, _UP_VIA))),
            (0.2, tuple(pts + [(xr, lane), (round(xr + lane - band, 2), band)] + list(rest[0])), "bottom")] + list(rest[1:])
# The Qwiic lines come up through vias above the connector, into its pads from above; the pull-ups
# are joined to the pads below them as before. The connector's supply now reaches the SCL pull-up
# below the pull-ups (it ran over the top of the connector's pads); its ground pad keeps one via.
QWIIC_LINES = (
    dict(net="QWIIC_SCL", pads=("U4.16", "R17.2", "J2.4"), vias=((_UP[16], _UP_VIA), (42.0, 3.9)), tracks=tuple(_upper(
        16, ((41.2, 4.7), (42.0, 3.9)), (0.2, ((42.0, 3.9), (42.0, 4.6))), (0.2, ((42.0, 7.3), (42.0, 5.3)))))),
    dict(net="QWIIC_SDA", pads=("U4.17", "R16.2", "J2.3"), vias=((_UP[17], _UP_VIA), (43.0, 3.9)), tracks=tuple(_upper(
        17, ((41.8, 5.1), (43.0, 3.9)), (0.2, ((43.0, 3.9), (43.0, 4.6))), (0.2, ((43.0, 7.3), (43.0, 5.3)))))),
    # From C16 on 0.2 mm wide (2026-12-08, Norman: pad balance): R16's supply land, which the line runs
    # through, took 0.80 mm of copper against 0.20 on its SDA land; now 0.40. There is no room to pass it:
    # it stands in J2's pin column, between the SDA line and C16's ground via.
    dict(net="+3V3_QWIIC", pads=("U9.5", "C16.1", "R16.1", "J2.2", "R17.1", "TP25.1"), vias=(QWIIC_PAD,), tracks=(
        (0.4, ((44.0, 10.4), (44.0, 8.0))),
        (0.2, ((44.0, 8.0), (44.0, 5.3))),
        (0.4, ((44.0, 10.4), QWIIC_PAD)),
        (0.2, ((44.0, 8.0), (41.4, 8.0), (41.0, 7.6), (41.0, 7.3))),
    )),
    dict(net="GND", pads=("J2.1",), vias=((45.0, 3.9),), tracks=((0.4, ((45.0, 4.6), (45.0, 3.9))),)),
    # QWIIC_EN turns down first, left of the display lines, and comes up beside the buck converter's
    # bottom-layer ground; on the top layer it runs between the Qwiic regulator's pad rows into its
    # enable pin and on to the pull-down R15, as before.
    dict(net="QWIIC_EN", pads=("U4.26", "U9.3", "R15.1"), vias=((_UP[26], _UP_VIA), (38.9, 11.0)), tracks=tuple(_upper(
        26, ((38.5, 7.1), (38.9, 7.5), (38.9, 11.0)),
        (0.2, ((38.9, 11.0), (39.4, 11.5), (45.9, 11.5), (45.9, 12.6))),
        (0.2, ((45.9, 12.6), (46.6, 12.6), (46.9, 12.9), (47.6, 12.9)))))),
)
# The display's four data lines stay on the bottom layer from the band to their test pads, where
# they come up to the runs into J5 that they had (EPD_LINES). DC turns down first, beside the
# Qwiic regulator, CS and SCK right of it, MOSI last, so that none crosses another.
EPD_DATA = (
    dict(net="EPD_DC", pads=("U4.25", "TP11.1", "J5.11"), vias=((_UP[25], _UP_VIA), (43.7, 17.1), EPD_PADS["TP11"]),
         tracks=tuple(_upper(25, ((43.3, 6.7), (43.7, 7.1), (43.7, 17.1)),
                             (0.2, ((43.7, 17.1), (44.1, 17.5), EPD_PADS["TP11"], (_J5, 17.5)))))),
    dict(net="EPD_CS", pads=("U4.24", "R20.2", "TP7.1", "J5.12"), vias=((_UP[24], _UP_VIA), EPD_PADS["TP7"]),
         tracks=tuple(_upper(24, ((45.6, 6.3), (46.0, 6.7), (46.0, 15.9), EPD_PADS["TP7"]),
                             (0.2, (EPD_PADS["TP7"], (45.4, 13.6), (43.7, 11.9), (40.7, 11.9),
                                    (39.6, 13.0), (39.6, 14.6), (40.0, 15.0))),   # to its pull-up R20
                             (0.2, (EPD_PADS["TP7"], (56.9, 16.5), (57.4, 17.0), (_J5, 17.0)))))),
    dict(net="EPD_SCK", pads=("U4.23", "TP5.1", "J5.13"), vias=((_UP[23], _UP_VIA), EPD_PADS["TP5"]),
         tracks=tuple(_upper(23, ((46.0, 5.9), (46.4, 6.3), (46.4, 14.3), EPD_PADS["TP5"]),
                             (0.2, (EPD_PADS["TP5"], (57.9, 15.5), (58.9, 16.5), (_J5, 16.5)))))),
    dict(net="EPD_MOSI", pads=("U4.18", "TP6.1", "J5.14"), vias=((_UP[18], _UP_VIA), EPD_PADS["TP6"]),
         tracks=tuple(_upper(18, ((49.5, 5.5), (50.2, 6.2), EPD_PADS["TP6"]),
                             (0.2, (EPD_PADS["TP6"], (50.2, 13.4), (51.8, 15.0), (58.4, 15.0), (59.4, 16.0), (_J5, 16.0)))))),
)
# RST, BUSY and the USB pair: vias 1.45 mm above pins 11 to 14, inside the module, and north-east on
# the bottom layer side by side, under U1. The pair comes up at U1's module-side pins (D+ left of
# it, D- between its pad rows); RST and BUSY come up right of U1 and run on on the top layer, RST
# into its old run past R21 and TP22, BUSY beside it, then down to the bottom layer again past
# R21 and C25 and up into J5 from the left. For that the VBUS hop under U1 is redrawn: from its
# via above U1 along y 19.0 and down to a via on the VBUS track to U10, which carries TP23.
TP8_AT, TP23_AT = (45.6, 19.6), (39.6, 26.4)
CORNER = (
    dict(net="EPD_RST", pads=("U4.11", "R21.2", "TP22.1", "J5.10"), vias=((_LOW[11], _LOW_VIA), (36.9, 20.3), RST_PAD),
         tracks=((0.2, ((_LOW[11], _LOW_PAD), (_LOW[11], _LOW_VIA))),
                 (0.2, ((_LOW[11], _LOW_VIA), (25.09, 19.7), (36.3, 19.7), (36.9, 20.3)), "bottom"),
                 (0.2, ((36.9, 20.3), (38.1, 21.5), (40.1, 21.5), (42.7, 18.9), RST_PAD)),
                 (0.2, (RST_PAD, (54.8, 18.9), (55.7, 18.0), (_J5, 18.0))))),
    dict(net="EPD_BUSY", pads=("U4.6", "TP8.1", "J5.9"), vias=((14.14, 24.3), (35.8, 20.9), TP8_AT, (57.4, 18.9)),
         tracks=((0.2, ((14.14, 25.75), (14.14, 24.3))),
                 (0.2, ((14.14, 24.3), (18.0, 24.3), (18.65, 24.95), (21.11, 24.95), (25.96, 20.1), (35.0, 20.1), (35.8, 20.9)), "bottom"),
                 (0.2, ((35.8, 20.9), (36.8, 21.9), (40.3, 21.9), (42.6, 19.6), TP8_AT)),
                 (0.2, (TP8_AT, (46.0, 20.0), (56.3, 20.0), (57.4, 18.9)), "bottom"),
                 (0.2, ((57.4, 18.9), (57.8, 18.5), (_J5, 18.5))))),
    dict(net="USB_DN", pads=("U4.13", "U1.4", "U1.3"), vias=((_LOW[13], _LOW_VIA), (34.3, 20.9)),
         tracks=((0.2, ((_LOW[13], _LOW_PAD), (_LOW[13], _LOW_VIA))),
                 (0.2, ((_LOW[13], _LOW_VIA), (26.83, 20.5), (33.9, 20.5), (34.3, 20.9)), "bottom"),
                 (0.2, ((34.3, 20.9), (33.65, 20.25))),
                 (0.2, ((33.45, 20.4), (33.45, 22.3))))),           # U1's two D- pins joined (KiCad does not join them)
    dict(net="USB_DP", pads=("U4.14", "U1.6"), vias=((_LOW[14], _LOW_VIA), (30.8, 21.3)),
         tracks=((0.2, ((_LOW[14], _LOW_PAD), (_LOW[14], _LOW_VIA))),
                 (0.2, ((_LOW[14], _LOW_VIA), (27.7, 20.9), (30.4, 20.9), (30.8, 21.3)), "bottom"),
                 (0.2, ((30.8, 21.3), (31.55, 20.55))),
                 # U1's two D+ pins joined on the top layer, as D-'s: the line from the connector
                 # comes up at the via left of pin 1, crosses both of U1's lands and leaves at pin 6.
                 # Until 2026-12-08 a bottom-layer piece joined the two vias directly and U1 sat on
                 # 1 mm stubs beside the line (second pre-order check, B1; ST DS4260 figure 17).
                 (0.2, ((31.55, 20.4), (31.55, 22.3))))),
    # EN: from a via inside the module by pin 3, under the module and up on the top layer to the
    # reset switch, crossing the band (the router joins pin 3 to R6 beside it)
    dict(net="EN", pads=("U4.3", "TP33.1", "C48.1", "R6.2", "R53.1"), vias=((_LOW[3], _LOW_VIA), (28.0, 12.8)),
         tracks=((0.2, ((_LOW[3], _LOW_PAD), (_LOW[3], _LOW_VIA))),
                 # from the pin through C48's land to the pull-up R6 (2026-12-24)
                 (0.2, ((_LOW[3], _LOW_PAD), (_LOW[3], 27.06), (10.2, 27.19))),
                 (0.2, ((10.2, 27.19), (10.6, 27.19), (11.53, 28.12), (11.53, 28.25))),
                 # The turn is 16.6 - 14.5 mm to the right of the pin row, off the router grid.
                 (0.2, ((_LOW[3], _LOW_VIA), (_LOW[3], 16.6), (round(_LOW[3] + 2.1, 2), 14.5), (26.3, 14.5), (28.0, 12.8)), "bottom"),
                 (0.2, ((28.0, 12.8), (28.0, 7.98))))),
    # behind R53 (2026-12-24): the supervisor's output and the switch
    # into the switch's middle terminal from below since 2026-12-09 (REVIEW.md, finding 9; Norman):
    # the two outer ones are ground and join the pour
    dict(net="RESET", pads=("R53.2", "SW1.2", "U16.2"),
         tracks=((0.2, ((29.65, 5.6), (29.65, 4.1))),
                 (0.2, ((28.0, 7.02), (28.0, 5.5), (29.4, 4.1), (35.6, 4.1), (36.0, 3.7), (36.0, 2.8))))),
    # BOOT from its pull-up R7 into the BOOT switch's middle terminal from below, as EN's (left to the
    # router, it climbed between the left ground terminal and the middle one and entered from the side)
    dict(net="BOOT", pads=("R7.2", "SW2.2", "TP36.1"), vias=(BOOT_PAD,),
         tracks=((0.2, ((24.3, 5.91), (26.29, 5.91), BOOT_PAD, (28.0, 2.8))),)),
    # (Until 2026-12-09 the middle terminals were ground, SW1's with a via at 36.0 / 4.1, and EN and
    # BOOT ended in the left outer terminals, at 34.8 and 26.8.)
)
PLACEMENT["TP8"] = (*TP8_AT, 0)
PLACEMENT["TP23"] = (*TP23_AT, 0)
PREROUTED = tuple(dict(g, vias=((32.6, 19.0), TP23_AT), tracks=tuple(
    t for t in g["tracks"] if len(t) == 2 and t[1] != ((35.4, 22.1), (36.6, 23.3))) + (
    (0.4, ((32.6, 19.0), (37.0, 19.0), (39.6, 21.6), TP23_AT), "bottom"),))
    if g["net"] == "VBUS" else g for g in PREROUTED)
DISPLAY_GROUND_AREAS = tuple(a for a in DISPLAY_GROUND_AREAS if a != (35.2, 3.7, 36.8, 8.2))
# VBUS into the protection switch, straightened (2026-12-07, late, Norman): from J1's nearer supply pad
# up past its ground via, on a 45 degree line down to TP23's via, then straight along y 26.4 to C29, and
# up into the input pin. (It ran down to y 27.4 for R24's pad below the chip and back up into the pin.)
# Since 2026-12-08 (Norman: pad balance) it dips to y 27.2 under R24's lower land, which it ran through,
# and a 0.2 mm tap joins the land: it took 1.02 mm of copper against 0.20 on the enable land.
_VBUS_OLD = {((36.6, 23.3), (40.7, 27.4), (43.5, 27.4)), ((43.5, 27.4), (43.5, 26.2)), ((43.5, 26.2), (43.5, 25.4)),
             ((43.5, 26.2), (45.0, 26.2)), ((35.5, 26.75), (35.5, 24.4), (36.6, 23.3))}
PREROUTED = tuple(dict(g, tracks=tuple(t for t in g["tracks"] if t[1] not in _VBUS_OLD) + (
    (0.4, ((35.5, 26.75), (35.5, 24.4), (36.2, 23.7), (36.9, 23.7))),
    (0.5, ((36.9, 23.7), TP23_AT, (40.4, 27.2), (41.8, 27.2), (42.6, 26.4), (43.5, 26.4), (45.0, 26.4))),
    (0.2, ((41.0, 26.4), (41.0, 27.2))),                         # R24's lower land onto VBUS
    (0.5, ((43.5, 26.4), (43.5, 25.9))),
    (0.3, ((43.5, 25.9), (43.5, 25.4))),                         # into the input pin, as wide as its land
    )) if g["net"] == "VBUS" else g for g in PREROUTED)
assert sum(len(g["tracks"]) for g in PREROUTED if g["net"] == "VBUS") == 8
# U1's supply pin (pin 5) on +5V behind the protection switch (2026-12-08, independent review C2,
# Norman; gen_schematic.py says why). VBUS's left run now ends in a via at its corner at 31.3 / 18.4
# (at 30.1 / 19.0 since C33 came, below) and goes on along y 19.0 on the bottom layer as before (1.3 mm
# longer there); the pin takes a 0.4 mm
# stub straight up and into the corner of the buck converter's feed at 32.9 / 18.4, which passes
# 1 mm above it.
_U1_VIA = (30.1, 19.0)       # 31.3 / 18.4 until C33 came (below)
_VBUS_U1 = {((30.6, 26.75), (30.6, 24.7), (30.1, 24.2), (30.1, 19.6), (31.3, 18.4), (32.0, 18.4), (32.5, 18.9),
             (32.5, 20.05)): ((30.6, 26.75), (30.6, 24.7), (30.1, 24.2), _U1_VIA),
            ((32.5, 19.0), (32.6, 19.0)): None,
            ((32.6, 19.0), (37.0, 19.0), (39.6, 21.6), TP23_AT): (_U1_VIA, (37.0, 19.0), (39.6, 21.6), TP23_AT)}
PREROUTED = tuple(dict(g, pads=tuple(p for p in g["pads"] if p != "U1.5"), vias=(_U1_VIA, TP23_AT), tracks=tuple(
    (t[0], _VBUS_U1[t[1]], *t[2:]) if t[1] in _VBUS_U1 else t for t in g["tracks"]
    if _VBUS_U1.get(t[1], 1) is not None)) if g["net"] == "VBUS" else g for g in PREROUTED)
# U1's pin into C33's 5 V land and that land onto the feed, 0.2 mm each (2026-12-08, Norman: pad
# balance; the land took 1.35 mm of copper against 0.40 on its ground land, with the 0.4 mm stub and the
# feed's corner on it). The pin draws no current but an ESD pulse's, which C33 takes. Both are part of the
# feed's group: the diagonal meets the feed off the 0.1 mm grid, and as a group of their own the router
# did not count them joined and laid a 0.4 mm track of its own from C33's land to the feed.
PREROUTED = tuple(dict(g, pads=g["pads"] + ("U1.5", "C33.1"), tracks=g["tracks"] + (
    (0.2, ((32.5, 20.05), (32.5, 18.8))), (0.2, ((32.38, 18.58), (32.93, 18.03))))) if "C1.1" in g["pads"] else g
    for g in PREROUTED)
assert sum("U1.5" in g["pads"] for g in PREROUTED) == 1
# C33, 100 nF at U1's supply pin (2026-12-08, Norman; ST DS4260 rev 7, figure 17, C_BUS, and section
# 2.3): lying left of the pin's stub, its +5V pad (1) on the stub's end and joined to the buck
# converter's feed (above), 0.5 mm above the pin's land; its ground pad (2) in the top pour. It stands between U1's and
# C1's courtyards (0.02 mm to spare from U1's, clear of C1's in x by 0.02 mm). VBUS's via moved out of
# its way, from 31.3 / 18.4 to the end of the left run at 30.1 / 19.0, whose bottom run now goes
# straight along y 19.0.
PLACEMENT["C33"] = (31.9, 18.58, 180)
assert sum(len(g["tracks"]) for g in PREROUTED if g["net"] == "VBUS") == 7

# The status LED 0.9 mm further left and R22 lying right of it below the frame foot (2026-12-07,
# Norman): the three colour lines run on the top layer straight to their resistors, the LED's
# supply drops through a via beside it, R22's line runs into pin 27 from above and its ground pad
# has a via of its own. (Agreed at x 8.1; there the LED's courtyard lay 0.14 mm into the mounting
# hole H1's and 0.18 mm into the antenna keep-out, x 6.9. At 8.3 it clears both.)
PLACEMENT["D1"] = (8.3, 5.6, 270)
# Since 2026-12-25 R22 stands at U15 (INPUT_SENSE, below) and C49, IO2's ADC capacitor, in its place here.
PLACEMENT["C49"] = (10.975, 6.6, 0)
LED_CORNER = (
    dict(net="+3V3", pads=("D1.6", "D1.5", "D1.4"), vias=((9.7, 5.7),), tracks=(
        (0.2, ((7.6, 6.3), (9.0, 6.3))),
        # 0.2 mm, as the row and the LED's other pins (0.4 until 2026-12-08: pad 4 took 0.7 mm of copper
        # against 0.26 on the others, second pre-order check, B3)
        (0.2, ((9.0, 6.3), (9.3, 6.3), (9.7, 5.9), (9.7, 5.7))))),
    dict(net="Net-(D1-BK)", pads=("D1.1", "R11.2"), tracks=((0.2, ((9.0, 4.9), (16.7, 4.9))),)),
    dict(net="Net-(D1-RK)", pads=("D1.2", "R9.2"), tracks=((0.2, ((8.3, 4.6), (8.7, 4.2), (17.3, 4.2), (17.9, 4.8))),)),
    dict(net="Net-(D1-GK)", pads=("D1.3", "R10.2"), tracks=(
        (0.2, ((7.6, 4.9), (7.6, 4.1), (8.1, 3.6), (18.7, 3.6), (19.2, 4.1), (19.2, 4.9))),)),
    dict(net="BOARD_ID", pads=("C49.1", "U4.27"), tracks=(
        (0.2, ((10.5, 6.6), (10.5, 6.9), (10.3, 7.1), (9.4, 7.1), (9.1, 7.4), (9.1, 8.2))),)),
    # C49's ground pad (R22's until 2026-12-25): 0.2 mm to its via and out of the pour (GROUND_OFF_POUR), as the 0.2 mm board ID
    # line on its other pad (2026-12-09, Norman: pad balance; with 0.4 mm and two spokes it took 0.60 mm
    # of copper against 0.28).
    dict(net="GND", pads=("C49.2",), vias=((12.3, 6.6),), tracks=((0.2, ((11.45, 6.6), (12.3, 6.6))),)),
)
PREROUTED = PREROUTED + BUNDLE + QWIIC_LINES + EPD_DATA + CORNER + LED_CORNER
# The Qwiic regulator's ground, drawn by hand (2026-12-07, Norman's review: "Where does this vertical
# line come from?"). The router ran a line at x 44.9 from U9.2 between C15's two pads, 0.25 mm from
# the 5 V pad, to its via at (44.4, 15.9), with C15.2 joining from the side, both entries 0.05 mm off
# centre. Now one path from the middle of U9.2 to the middle of C15.2, out of its bottom and on to
# the same via, which keeps its place (moved under C15.2 it stood in TP7's label on the back):
# 0.33 mm from U9.3, 0.55 mm from the 5 V track, 0.24 mm from TP7's via. The ground pour joins the
# two pads as well; the track is the rule's short way from each ground pad to a via (layout.md).
U9_GND = (dict(net="GND", pads=("U9.2", "C15.2"), vias=((44.4, 15.9),), tracks=(
    (0.4, ((44.95, 12.638), (44.95, 13.4), (45.55, 14.0), (45.55, 14.45), (45.55, 15.3), (44.95, 15.9), (44.4, 15.9))),)),)
PREROUTED = PREROUTED + U9_GND

# USB-C source current (2026-12-08, Norman; docs/decisions.md, "Reading the USB-C source's current").
# IO1 (pin 9, ADC1 channel 1) reads CC1 and CC2 through 100 kOhm each (R26, R27) with 100 nF (C32) at
# the pin; SENS_EN moves to IO8 (pin 10), whose 10 k R8 is its pull-up now (R5 goes). (A day later,
# 2026-12-09, SENS_EN moved on to IO10, pin 11, with R21 as its pull-down, and IO8 with R8 became the
# panel's reset: docs/decisions.md, "Revision 2.0: sensor rail off by default".)
# - CC1 is walled in on the top layer by VBUS, the D- loop, U1 and D+'s via. It leaves R1's land
#   westwards, passes R1's ground land 0.24 mm off and drops through a via at (30.8, 23.7), where R1's
#   ground via stood (its ring reaches 0.1 mm into the ground strip USB_GROUND_AREAS at the strip's
#   west edge; the line leaves westwards and cuts nothing). R1's ground joins U1's ground via instead.
# - CC2 was walled in by D+, VBUS and R2 itself: R2 moves 1.9 mm up into the free pocket right of U1,
#   CC2 runs straight up to it and on to a via at (35.7, 22.5), above the ground strip, and along
#   y 22.0 on the bottom layer under U1, between D+'s two vias.
# - Both come up in the strip between the 3.3 V line and VBUS's left run, where R26 and R27 stand in a
#   column 0.2 mm from the 3.3 V line, their vias 0.2 mm from VBUS. The node drops through a via
#   between them and runs on the bottom layer to pin 9's via, under the module's pad row and above
#   SENS_EN's new via. C32 stands below pins 11 and 12, on a via of a short branch of that run (below
#   pin 9 its ground stub pushed the 3.3 V trunk off y 29.2), with a ground via of its own.
PLACEMENT["R2"] = (34.8, 22.6, 90)        # CC2's Rd, 1.9 mm up
PLACEMENT["R26"] = (28.45, 23.99, 90)     # CC1 to CC_SENSE, pad 1 (CC1) below
PLACEMENT["R27"] = (28.45, 22.11, 270)    # CC2 to CC_SENSE, pad 1 (CC2) above
PLACEMENT["C32"] = (20.7, 27.95, 0)       # 100 nF on CC_SENSE below pins 11 / 12, pad 1 (CC_SENSE) left
del PLACEMENT["R5"]
_SENSE_VIA = (29.4, 23.04)
PREROUTED = tuple(g for g in PREROUTED if g["net"] not in ("SENS_EN", "IO8")) + (
    # SENS_EN from pin 10 down to R8 on the top layer, and through a via on that line into the bundle's
    # top lane (the lane is unchanged from x 20.6 on)
    dict(net="SENS_EN", pads=("U4.10", "R8.2"), vias=((_LOW[10], 26.95), (65.8, 28.6)), tracks=(
        (0.2, ((_LOW[10], _LOW_PAD), (_LOW[10], 28.19))),
        (0.2, ((_LOW[10], 26.95), (_LOW[10], 27.62), (20.6, 29.0), (53.4, 29.0), (53.8, 28.6), (65.8, 28.6)),
         "bottom"))),
    dict(net="CC_SENSE", pads=("U4.9", "C32.1", "R26.2", "R27.2"), vias=(_BUNDLE_VIA[9], _SENSE_VIA, (20.22, 27.0)),
         tracks=(
        _stub(9),
        (0.2, (_BUNDLE_VIA[9], (17.95, 25.8), (18.35, 25.4), (27.04, 25.4), _SENSE_VIA), "bottom"),
        (0.2, ((20.22, 25.4), (20.22, 27.0)), "bottom"),
        (0.2, ((20.22, 27.0), (20.22, 27.95))),
        (0.2, ((28.45, 22.62), (28.45, 23.48))),
        (0.2, ((28.45, 23.04), _SENSE_VIA)))),
    dict(net="CC1", pads=("J1.A5", "R1.1", "R26.1"), vias=((30.8, 23.7), (29.4, 24.5)), tracks=(
        (0.2, ((31.8, 26.75), (31.8, 25.01), (31.45, 25.01), (31.15, 24.71), (31.15, 24.35), (30.8, 24.0), (30.8, 23.7))),
        (0.2, ((30.8, 23.7), (30.0, 24.5), (29.4, 24.5)), "bottom"),
        (0.2, ((29.4, 24.5), (28.45, 24.5))))),
    dict(net="CC2", pads=("J1.B5", "R2.1", "R27.1"), vias=((35.7, 22.5), (29.4, 21.6)), tracks=(
        (0.2, ((34.8, 26.75), (34.8, 23.11), (35.39, 23.11), (35.7, 22.8), (35.7, 22.5))),
        (0.2, ((35.7, 22.5), (35.2, 22.0), (29.8, 22.0), (29.4, 21.6)), "bottom"),
        (0.2, ((29.4, 21.6), (28.45, 21.6))))),
    dict(net="GND", pads=("C32.2",), vias=((22.0, 27.95),), tracks=((0.3, ((21.18, 27.95), (22.0, 27.95))),)),
    # R1's ground to U1's ground via (its own via made room for CC1's)
    dict(net="GND", pads=("U1.2", "R1.2"), vias=((32.5, 23.4),), tracks=(
        (0.4, ((32.5, 22.34), (32.5, 23.4))),
        (0.2, ((31.8, 23.99), (31.91, 23.99), (32.5, 23.4))))),
)

# Sensor rail off by default (2026-12-09, Norman; docs/decisions.md, "Revision 2.0: sensor rail off by
# default"; drawn as a proposal, docs/images/rev-2.0/sens-en-swap-proposal.png). SENS_EN moves to IO10
# (pin 11), which floats in reset: R21 (100 k, the panel reset's pull-up until now) holds it low, so U3
# stays off until the firmware switches it on. The panel's reset moves to IO8 (pin 10), whose 10 k R8
# holds it high, as the start-up configuration needs. Both lines keep their ways and only change pins:
# RST leaves pin 10 through a via above it and its diagonal joins its lane at y 19.7 1.27 mm further
# west; SENS_EN runs from pin 11 down to R21 on the top layer and through a via on that line into the
# bundle's top lane at y 29.0. C32 makes room by moving two pins east (below pins 13 / 14), its branch
# of the CC_SENSE run with it; R21's and C32's ground lands share one via between them.
PLACEMENT["R21"] = (21.0, 27.95, 0)       # SENS_EN pull-down below pin 11, pad 1 (SENS_EN) left
PLACEMENT["C32"] = (23.57, 27.95, 180)    # 100 nF on CC_SENSE below pins 13 / 14, pad 1 (CC_SENSE) right
_SWAP_GND = (22.3, 27.95)
_CC_BRANCH = (24.05, 27.1)
_g = {g["net"]: g for g in PREROUTED if g["net"] in ("SENS_EN", "EPD_RST", "CC_SENSE")}
_rst, _sen, _cc = _g["EPD_RST"], _g["SENS_EN"], _g["CC_SENSE"]
assert _rst["tracks"][1][1][:2] == ((_LOW[11], _LOW_VIA), (25.09, 19.7)) and _sen["tracks"][1][1][2] == (20.6, 29.0)
PREROUTED = tuple(g for g in PREROUTED if g["net"] not in ("SENS_EN", "EPD_RST", "CC_SENSE")
                  and not (g["net"] == "GND" and "C32.2" in g["pads"])) + (
    dict(_rst, pads=("U4.10", "R8.2") + _rst["pads"][2:], vias=((_LOW[10], _LOW_VIA),) + _rst["vias"][1:], tracks=(
        (0.2, ((_LOW[10], _LOW_VIA), (_LOW[10], _LOW_PAD), (_LOW[10], 28.19))),
        (0.2, ((_LOW[10], _LOW_VIA), (23.82, 19.7)) + _rst["tracks"][1][1][2:], "bottom")) + _rst["tracks"][2:]),
    dict(_sen, pads=("U4.11", "R21.1", "TP37.1"), vias=((_LOW[11], 27.1),) + _sen["vias"][1:], tracks=(
        (0.2, ((_LOW[11], _LOW_PAD), (_LOW[11], 27.95))),
        (0.2, ((_LOW[11], 27.1), (_LOW[11], 28.4), (21.09, 29.0)) + _sen["tracks"][1][1][3:], "bottom"))),
    dict(_cc, pads=_cc["pads"] + ("TP35.1",), vias=tuple(_CC_BRANCH if v == (20.22, 27.0) else v for v in _cc["vias"]), tracks=tuple(
        {((20.22, 25.4), (20.22, 27.0)): (0.2, ((24.05, 25.4), _CC_BRANCH), "bottom"),
         ((20.22, 27.0), (20.22, 27.95)): (0.2, (_CC_BRANCH, (24.05, 27.95)))}.get(t[1], t) for t in _cc["tracks"])),
    dict(net="GND", pads=("R21.2", "C32.2"), vias=(_SWAP_GND,), tracks=(
        (0.3, ((21.51, 27.95), _SWAP_GND)), (0.3, ((23.09, 27.95), _SWAP_GND)))),
)
assert sum(1 for g in PREROUTED if g["net"] == "CC_SENSE" and _CC_BRANCH in g["vias"]) == 1

# Ground stitching vias (route_board.py adds them after routing, so they never block a track):
# one per 5 mm cell over the pours, at the cell's grid point if a via fits there, otherwise at the
# free spot nearest to it in that cell, looked for on a 0.5 mm raster (2026-11-23, Norman: a
# stitching pass over the whole board). Before that only the 5 mm grid points were tried, with
# extra rows at 1.5 to 2.5 mm pitch in four places; a crowded board left 77 of 98 grid points
# empty, so the vias stood in a block in the empty area left of the FPC slot and hardly anywhere
# else. Tried on the routed board: falling back to a 2.5 mm grid only gave 30 vias, with 1.25 mm
# added 35, the nearest free spot on a 0.5 mm raster 48 (0.25 mm: 53, not worth the odd positions).
# No stitching via stands within 2 mm of another ground via, and none off its grid point within
# 3.5 mm of another stitching via. The cells that stay empty lie under the ESP32 module and the
# USB connector, where no via may go, and where both layers are full of tracks. The strip between
# the slots, which carries the sensor island's ground return, gets its vias by the same rule.
STITCH_PITCH = 5.0
STITCH_SUBGRID = 0.5          # raster on which a blocked grid point's nearest free spot is looked for
STITCH_CLEAR = 2.0            # from every other ground via
STITCH_APART = 3.5            # between a via off its grid point and any other stitching via
STITCH_EXTRA = ()             # no extra rows any more
# Spots tried first for the cell they lie in when the cell's own grid point is blocked. One: the
# strip's stitching via, on the strip's centre line above the bridge's ground via.
STITCH_PREFER = ((STRIP_X, 11.0),)
# Stitching vias also stand under the ESP32 module, between its pad rows (2026-11-23, Norman):
# the router keeps tracks and its own vias out from under the module, but the top layer there
# is ground pour throughout and until now only the twelve vias of the module's ground pad tied
# it to the bottom layer, all in one spot. The antenna keep-out stays as it is.
STITCH_UNDER_MODULE = True
# Patches of pour that tracks close off and that hold no ground copper are left out of the pour by
# KiCad (island removal): 78 on the top layer and 15 on the bottom of the board of 2026-11-23,
# 206 mm2 together, among them the strips kept for ground between the display lines. After
# KiCad's fill, tie_patches() gives every such patch of at least PATCH_MIN_AREA (mm2) one via
# where it lies over connected pour of the other layer, so the copper stays (2026-11-23, Norman:
# connect them instead of dropping them). 0 switches that off. Patches where no via fits stay
# left out: those narrower than a via, and those with no connected ground on the other layer.
# A long patch tied at one spot only is a stub of ground. So a patch then gets further vias until
# no spot of it where a via fits lies more than PATCH_REACH from one of its vias (0: one via per
# patch only). Since 2026-12-09 (Norman, after a look at the stitching per piece of pour) the same
# holds for every piece of pour KiCad keeps, not only for the patches: a via ties only the piece it
# stands in, and tracks cut the top layer into many pieces, so the stitching grid left some of them
# held at one end, among them the top layer's strip between the display lines (14.8 mm from its
# vias). M. K. Armstrong, "PCB design techniques for lowest-cost EMC compliance, part 1", IEE
# Electronics & Communication Engineering Journal, August 1999, as quoted in Altium's notes on via
# stitching: stitch ground fill at no more than lambda/20, with stubs no longer than that, lambda being
# that of the highest significant frequency; at 2.484 GHz (the radio's band edge) that is 6.0 mm in
# air. Five vias on the board of 2026-12-09. Two strips stay as they are because no via fits in them:
# the ground between the island's lanes where they spread for the test pads (14.7 mm from its via)
# and the 0.8 mm strip between those lanes and the slot (14.2 mm); their first resonance, estimated
# as a quarter wave over the other layer's ground, lies near 3 GHz, above the radio's band.
PATCH_MIN_AREA = 1.0
PATCH_REACH = 5.0
# The ground pours keep 1.0 mm from the two long edges (2026-12-05, Norman; 0.3 mm until then, the
# board's rule for copper to an edge). JLCPCB attaches its assembly rails to those edges and joins
# them by a V-cut unless it decides otherwise (revision 1.0's were); a V-cut wants copper 0.4 mm
# from its line, "recommended 1.0 mm", and the line is placed to +-0.4 mm. Tracks and pads are not
# moved by this: audit_pcb.py lists whatever copper is nearer than 1.0 mm to those edges.
POUR_EDGE = 1.0
PATCH_VIA_EDGE = 0.3          # from the via's centre to the edge of the copper it stands in, both layers: the via lies wholly in ground copper
PATCH_VIA_SPACING = 0.9       # between the centres of a patch via and any other via
PATCH_VIA_PAD = 0.5           # from the via's edge to any pad, as for the stitching vias
# Start order of the router (route_board.py, `seed`): 0 = shortest connection first. Found by
# trying several with --seed=N; the one kept routes this board completely (seed 3 since R22 was
# added on 2026-12-01: seeds 3 and 4 of 1-6 route it, seed 2, the one before, leaves one open;
# of 7-12, 11 and 12 route it too, but leave as much or more pour unconnected than seed 3).
# PROVISIONAL (2026-12-07, night): the microphone's two clock lines are not routed between the
# module and the island. They start at the module's upper pin row (pins 24 and 25), closed in by
# EPD_DC's bottom track under the module, and with the four sensor lines of the lower row (I2C_SDA,
# I2C_SCL, MIC_SD, SENS_EN) six lines must reach the island past the buck converter, the display's
# lines to J5 and the protection switch, where four fit. Five full runs of twelve seeds (clocks in
# their turn, first, last; the Qwiic lines moved; DC and SCK swapped so that SCK starts on the lower
# row) never routed all six: two stayed open at best. Until a way is decided
# (docs/hardware/rev-2.0-mic-light-check.md), the router leaves the two module pads out, so that every
# other connection is made; the rest of the two nets is routed (the hops at x 72.6 and 72.0,
# MIC_FEEDS, their bridge rows and the legs to the microphone; the tidy-up keeps them), and the open
# connections run from the two pins to the hops.
ROUTE_SKIP = ()          # (2026-12-07: the clocks have their way, BUNDLE)
ROUTE_SEED = 4  # 2026-12-25, with TP34 to TP38: full routes 2 and 4 pass, 1 draws a second ground link beside U11 (audit: a net crossing itself).
# Previous seed 1: C45/C47 parallel to edge. Full routes 1 and 4 passed, 6 put a via on TP8 silk.
# Previous seed 6, 2026-12-14, C17 in the panel supply's feed (C17_FEED, Norman, after a to-scale picture): every seed of 1-36 routes the board (the router counts one open on each, KiCad none on the eight it was given, 5, 6, 9, 11, 17, 18, 32 and 1, and the audit passes); 6 has the fewest vias (235) and, of those, the shortest track (2480.9 mm), as 5 and 18. Before that, ROUTE_SEED = 18  # 2026-12-13 (evening), the USB input like Espressif's DevKit: of seeds 1-36 the eight KiCad counted had nothing open; 18 has the fewest vias (237). Before: 2026-12-13, C36 and R31 (the damped capacitor on +5V; PLUS5_DAMP). Every seed of 1-36 routes the board (KiCad counted nothing open on the eight it was given of 1-12, and the audit passes). Seed 10, the seed until then, now takes +3V3 from C17 to the panel's supply pin J5.15 over 49.4 mm and four vias like 31 others; 2, 4, 14 and 21 take it and EPD_VDD on the top layer alone, as the board before did (17.7 and 15.9 mm, no via; EPD_VGH 16.0 mm, two vias), and 14 has the fewest vias of the four (240 routed), the least track (2493.7 mm) and no pour pocket in the router's own estimate. Before that, ROUTE_SEED = 10  # 2026-12-12, the chip parts' solder mask opening 0.05 mm round each land (CHIP_MASK), which keeps the router's vias 0.14 mm from those lands instead of 0.09; seeds 1-12: every board routes completely and has the same tidiness in the audit (30 pad entries off a centre line, the six accepted corners, the one jog on USB_DN); 11 of them take +3V3 from C17 to the panel's supply pin J5.15 over 49.4 mm and four vias and EPD_VDD from C18 to J5.18 through two vias, as the boards before 2026-12-12 did; 10 takes both on the top layer alone (17.7 mm and 15.9 mm, no via), as seed 12 did on the board without the margin, has the shortest EPD_VGH (16.0 mm, two vias) and the fewest vias (255 routed). Before that, ROUTE_SEED = 12  # 2026-12-09, test pads TP27 (VSH2, on a via of its line from C20, now drawn by hand) and TP28 (RADAR_5V, on a via of its run into C35), Norman, after a to-scale picture; seeds 1-12: on all eight boards KiCad counted (2, 3, 4, 5, 8, 9, 10, 11) nothing is open and the audit passes; the run kept 10 (fewest vias, 256, 2451.6 mm), whose +3V3 step lies at 61.6 / 15.0 again; 12 (258 vias, 2455.0 mm of track) has only the accepted corners and steps, and feeds C13's supply land with two 0.4 mm tracks (0.80 against 0.40 mm on its ground land, under the audit's factor of 2.5). Before that, ROUTE_SEED = 12: 2026-12-09, C31 along the top edge (Norman, after a to-scale picture), seeds 1-12: on all eight boards KiCad counted (1, 4, 6, 8, 9, 10, 11, 12) nothing is open and the audit passes; the run kept 9 (fewest vias, 250), whose +3V3 step lies at 61.6 / 15.0 instead of the accepted one at 57.8 / 21.6; 12, the board of the picture (256 vias, 2454.9 mm of track), has only the accepted corners and steps. Before that, ROUTE_SEED = 12: 2026-12-09, minor points (Norman, after a to-scale picture: R29 and R30, 33 ohm, in the microphone's SCK and WS; EN and BOOT into the buttons' middle terminals, their outer ones on the pour, pour_ground; C10 0.1 mm lower; U12's ground ring at 45 degrees; J5's ground pin by hand), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 4, 5, 6, 8, 9) nothing is open and the audit passes; the run kept 9 (fewest vias, 251), but its tidy-up leaves a right angle in +3V3_SENS at 117.6 / 3.7 and a step of +3V3 at 61.6 / 15.0; 12, the board of the picture (from a single run: nothing open, the audit passes; 256 vias, 2463.6 mm of track), has only the BMP581's six corners and the two steps that are accepted (docs/hardware/layout.md). Before that, ROUTE_SEED = 12: 2026-12-09, sensor rail off by default (Norman, after a to-scale picture: SENS_EN on IO10, pin 11, with R21 as its pull-down below the pin; EPD_RST on IO8, pin 10, with R8; C32 two pins east), seeds 1-12: on all eight boards KiCad counted (1, 2, 5, 6, 7, 8, 9, 12) nothing is open and the audit passes; 12 is the one the run kept (254 vias, 2433.9 mm of track). Before that, the radar (2026-12-09: J6, U13, the board 24 mm longer, RADAR_EN by hand) kept seed 4 of seeds 1-12, not written here. Before that, ROUTE_SEED = 2: 2026-12-09, pad balance of R22, C14 and R25 (Norman, after a to-scale picture: R22's ground 0.2 mm and out of the pour, the BMP581's ground past C14 and into C13 from the right, the microphone's ground feed through R25 drawn at 0.2 mm), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 4, 5, 8, 10, 11) nothing is open and the audit passes; 2 is the one the run kept (222 vias, 2091.1 mm of track). Before that, ROUTE_SEED = 2: 2026-12-08, pad balance as a rule (balance_ground_lands, Norman: the audit's criterion), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 4, 6, 8, 10, 12) nothing is open and the audit passes; 2 is the one the run kept (222 vias, 2089.6 mm of track), its tracks and vias those of the run before; the rule takes D3's ground land out of the pour (on 1, 4 and 12 also C19's, on 4 C17's). Before that, ROUTE_SEED = 2: 2026-12-08, the boost converter's ground (Norman: D3 flat with its ground straight up into R18's via, R18 at x 60.0, VGL round the converter, D3, D4 and C28 at y 28.8), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 4, 5, 7, 9, 10) nothing is open and the audit passes; 2 is the one the run kept (222 vias, 2089.6 mm of track). The router's own count says 4 open on every seed (+3V3_SENS in the island), as in every run since the C2 round. Before that, ROUTE_SEED = 2: 2026-12-08, pad balance (Norman: the ground lands of C7, C18, C20 to C24, C32, R15 and R23 out of the pour; the +3V3 trunk past R8 and R6, wide tracks kept the mask margin plus 0.09 mm off a thin land; VBUS under R24; the Qwiic supply 0.2 mm past R16; C33 at 0.2 mm in the feed's group), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 5, 7, 9, 10, 11) nothing is open and the audit passes; 2 is the one the run kept (221 vias, 2088.8 mm of track). Before that, ROUTE_SEED = 2: 2026-12-08, U2's mask 0.05 mm a side (the third independent review's B1, Norman), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 5, 7, 8, 9, 10) nothing is open and the audit passes; 2 is the one the run kept (221 vias, 2085.2 mm of track), its copper the same as the run before's. Before that, 2026-12-08, C33 at U1's supply pin and VBUS's via at 30.1 / 19.0 (Norman), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 4, 5, 8, 10, 12) nothing is open and the audit passes; 2 is the one the run kept (221 vias, 2085.2 mm of track). Before that, ROUTE_SEED = 6: 2026-12-08, CC sensing (R26, R27 and C32 on IO1, SENS_EN on IO8, R5 gone; Norman), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 4, 6, 7, 8, 12) nothing is open and the audit passes; 6 is the one the run kept (222 vias, 2091.7 mm of track). Every seed has 0.4 mm of +3V3 in the display bundle: the router's way into a via at 41.4 / 17.2, west of the first display line, since R5's 3.3 V land is gone. Before that, ROUTE_SEED = 4: 2026-12-08, R23 71.5 k (Norman's power budget of 1.0 A), seeds 1-12: on all eight boards KiCad counted (1, 3, 4, 6, 7, 9, 10, 12) nothing is open and the audit passes; 4 is the one the run kept (214 vias, 2071.6 mm of track), with the copper of the run before. Before that, ROUTE_SEED = 4: 2026-12-08, the 0.4 mm feed to U3 (SWITCH_OUT_TRACKS, Norman), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 4, 5, 7, 9, 10) nothing is open and the audit passes; 4 is the one the run kept (214 vias, 2071.6 mm of track). Before that, ROUTE_SEED = 4: 2026-12-08, U1's supply pin on +5V (review C2) and R23 80.6 k (power budget), seeds 1-12: on all eight boards KiCad counted (1, 3, 4, 6, 7, 9, 10, 12) nothing is open and the audit passes; 4 is the one the run kept (215 vias, 2071.2 mm of track). Before that, ROUTE_SEED = 4: 2026-12-08, second pre-order check, closing run after the review's B findings (silkscreen 0.15 mm off the pads, the test pads' rings wider, FH1 and FH2 without screws, C7 turned, the necks, the capacitor swaps), seeds 1-12: on all eight boards KiCad counted (1, 3, 4, 5, 6, 7, 9, 10) nothing is open and the audit passes; 4 is the one the run kept (215 vias, 2070.5 mm of track, 53.2 mm2 of pour left unconnected, as on 7). Before that, ROUTE_SEED = 7: 2026-12-08, second pre-order check, after the review's B findings (U2, L1 and Q1 on their makers' lands; small two-terminal parts' ground and resistor supply lands at 0.2 mm, B19), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 4, 6, 7, 9, 10) nothing is open and the audit passes; 7 is the one the run kept (217 vias, 2070.0 mm of track). Before that, ROUTE_SEED = 4: 2026-12-08, second pre-order check (router vias kept 0.09 mm plus the land's mask margin from every land, MASK_TO_COPPER in route_board.py; SW1.2's via at y 4.1; SCD41, TPS25200, SGP41 and ICS-43434 apertures), seeds 1-12: on the eight boards KiCad counted (1, 3, 4, 7, 9, 10, 11, 12) nothing is open on 3, 4 and 9 and the audit passes on all three; 4 is the one the run kept again (215 vias against 216 on 3 and 218 on 9; 38.6 mm2 of pour left unconnected, as on 3, against 62.8 on 9). Before that, ROUTE_SEED = 4: 2026-12-07, second pre-order check, closing run (U8 INT to ground, SCL past U8 at y 23.6, U7's SDA via moved, U7/U10 mask margins, SCD41 lands as Sensirion's), seeds 1-12: on the eight boards KiCad counted (1, 3, 4, 7, 9, 10, 11, 12) nothing is open on 3, 4 and 9 and the audit passes on all three; 4 is the one the run kept (215 vias, 38.6 mm2 of pour left unconnected against 62.8 and 62.4). Before that, ROUTE_SEED = 1: 2026-12-07, night (the hand-drawn fixes from Norman's review: the protection switch's tracks on its pins' centre lines, D3 0.3 mm down with +5V drawn straight past it, EPD_DC straight, SCL's turn, the tongue's turns set and its supply drawn by hand, +5V one width on the bottom), seeds 1-12: on all eight boards KiCad counted (1, 2, 5, 6, 7, 8, 11, 12) nothing is open and the audit passes; 1 is the one the run kept (215 vias). Before that, ROUTE_SEED = 3: 2026-12-07, evening (the router's tidy-up rules from Norman's review: no copper over a pad of its own net off its centre lines, steps of up to 1 mm between parallel runs, thin necks, entries into off-grid pads, loops): seed 3 passed the board check and the audit (217 vias). Before that, 2026-12-07, late (test pads in the centre, sensor names, VBUS straightened), seeds 1-12: on all eight boards KiCad counted (1, 2, 3, 4, 7, 8, 11, 12) nothing is open; the audit passes on 3 and 7 and fails on the others with a loop of +3V3_SENS by R14 (a via with two short stubs); 3 is the one the run kept (216 vias). Before that, ROUTE_SEED = 4: 2026-12-07, night, closing run (the two clocks left out at the module, ROUTE_SKIP; C30 redrawn), seeds 1-12: on all eight boards KiCad counted (1 to 7, 11) exactly the two left-out connections are open; 4 is the one the run kept (239 vias). Before that, the closing run of 2026-12-06 (protection switch U10 in place of the series resistor and the fuse; single vias at its output and at the buck converter's grounds), seeds 1-12: on four of the eight boards it was given (4, 7, 8, 10) KiCad counts no open connection and the audit passes; on the other four one connection is open; 4 is the one the run kept, and it passes the whole rule check (the run itself counts open connections only). Earlier that day, with doubled vias: four of eight as well (1, 4, 7, 12), seed 7; with R23 upright and 0.4 mm lower (its pad then touched U10's pin-1 mark) all eight were clean. (2026-12-05, before the switch: nine of twelve, seed 6.)


# --------------------------------------------------------------------------
# 2026-12-09: the radar presence sensor (docs/decisions.md, "Revision 2.0: radar presence sensor";
# docs/research/radar-presence.md, where the placement study and its pictures are). The Qwiic port
# goes (J2, its regulator U9, C15, C16, R16, R17 and TP25); its two serial lines and its enable line
# (IO18, IO19, IO3) now serve the radar. The board grows by 24 mm right of the strip in front of J5:
# everything at or right of x 76.0 (the island's slot, the island and its tongue, the mounting holes
# there) moves right by RADAR_DX, and the 24 mm between the strip and the slot hold the radar module
# J6, an HLK-LD2412 or an HLK-LD2410S on one footprint, centred on the board, and the LD2412's switch
# U13 below its left end (gen_schematic.py has the circuit and why).
RADAR_X = 76.0
RADAR_DX = 24.0
_QWIIC_REFS = {"J2", "U9", "C15", "C16", "R16", "R17", "TP25"}
_QWIIC_NETS = {"QWIIC_SCL", "QWIIC_SDA", "QWIIC_EN", "+3V3_QWIIC"}
PREROUTED = tuple(g for g in PREROUTED if g["net"].lstrip("/") not in _QWIIC_NETS
                  and not any(p.split(".")[0] in _QWIIC_REFS for p in g.get("pads", ())))
for _ref in _QWIIC_REFS:
    PLACEMENT.pop(_ref, None)
    TP_LABELS.pop(_ref, None)
BACK_SIDE = BACK_SIDE - _QWIIC_REFS
SILK_LABELS = tuple(lab for lab in SILK_LABELS if lab[0] != "QWIIC")
POWER_NETS = tuple(n for n in POWER_NETS if n != "+3V3_QWIIC") + ("/RADAR_5V",)


def _rx(x: float) -> float:
    return round(x + RADAR_DX, 3) if x >= RADAR_X else x


def _rpts(pts):
    return tuple((_rx(x), y) for x, y in pts)


def _rgroup(g):
    out = dict(g)
    out["tracks"] = tuple((t[0], _rpts(t[1]), *t[2:]) for t in g["tracks"])
    if "vias" in g:
        out["vias"] = _rpts(g["vias"])
    return out


W = W + RADAR_DX
SLOT_X = tuple(_rx(x) for x in SLOT_X)
TONGUE_OUTLINE = _rpts(TONGUE_OUTLINE)
TONGUE_CUTOUTS = tuple((_rx(a), b, _rx(c), d) for a, b, c, d in TONGUE_CUTOUTS)
TONGUE_AREA = (_rx(TONGUE_AREA[0]), TONGUE_AREA[1], _rx(TONGUE_AREA[2]), TONGUE_AREA[3])
TONGUE_NECK_X = tuple(_rx(x) for x in TONGUE_NECK_X)
TONGUE_SUPPLY_FEED = tuple(_rgroup(g) for g in TONGUE_SUPPLY_FEED)
MOUNTING_HOLES = _rpts(MOUNTING_HOLES)
MIC_ROUTER_FREE_TOP = tuple((_rx(a), b, _rx(c), d) for a, b, c, d in MIC_ROUTER_FREE_TOP)
PLACEMENT = {ref: (_rx(x), y, rot) for ref, (x, y, rot) in PLACEMENT.items()}
SILK_LABELS = tuple((text, _rx(x), y, *rest) for text, x, y, *rest in SILK_LABELS)
PREROUTED = tuple(_rgroup(g) for g in PREROUTED)


# The I2C pair no longer turns up the strip in front of J5 at x 74.6 / 75.0: the LD2412's lower pins
# (y 30.1) stand in its old lanes along y 29.4 / 29.8. Right of their test pads both lines drop to
# the bottom edge, SCL at y 31.6 and SDA at 32.0, above the microphone's three (32.4 to 33.2), and
# turn up between the LD2410S's pins and the slot, at the strip's old x + 24 mm, into their rows
# across the bridge as before. Their diagonals lie 0.42 mm apart, as the bundle's do.
def _splice(group_net, first, last, new):
    global PREROUTED
    out = []
    for g in PREROUTED:
        if g["net"] == group_net:
            tracks = []
            for t in g["tracks"]:
                pts = list(t[1])
                if first in pts and last in pts:
                    i, j = pts.index(first), pts.index(last)
                    pts = pts[:i] + list(new) + pts[j + 1:]
                tracks.append((t[0], tuple(pts), *t[2:]))
            g = dict(g, tracks=tuple(tracks))
        out.append(g)
    PREROUTED = tuple(out)


_splice("I2C_SDA", (57.0, 29.8), (75.4, 17.3),
        ((58.4, 32.0), (98.6, 32.0), (99.0, 31.6), (99.0, 17.7), (99.4, 17.3)))
_splice("I2C_SCL", (74.2, 29.4), (75.0, 16.9),
        ((56.4, 29.4), (58.6, 31.6), (98.2, 31.6), (98.6, 31.2), (98.6, 17.3), (99.0, 16.9)))

# The island's 3.3 V: up the strip as before, but only to y 21, then right on the top layer below
# the LD2410S's pins, now without the branch to J6.8, and up between its
# pins and the slot into its row across the bridge. Ground's row starts with its via in that gap.
STRIP_X = 98.9
STITCH_PREFER = ((STRIP_X, 11.0),)
SENSOR_BUS_PLUS_X = 98.8
SENSOR_BUS_FEEDS = (dict(net="+3V3_SENS", tracks=((0.4, (
    (72.3, 29.4), (72.3, 21.4), (72.7, 21.0), (98.0, 21.0), (98.4, 20.6), (98.4, 16.5),
    (SENSOR_BUS_PLUS_X, 16.1), (104.1, 16.1))),)),)
# (on across the bridge to C9's centre, 0.4 mm as the bus's notes want the supply: the router drew that row
# at 0.2 mm, a step in open copper at the strip, until 2026-12-13; 0.5 mm from SCL's row below it)

# The radar's serial lines take the Qwiic lines' way out of the module's upper row (pins 16 and 17)
# and their band below the switches, rise straight to the top edge where the Qwiic connector stood
# (Norman, 2026-12-09: nothing blocks them there now), run along y 1.0 / 1.4 above the display
# capacitors' ground vias, the ground test pad TP13 (0.4 mm off) and the frame's hole FH2 (the pours
# keep 1.0 mm from the edge, the audit 0.4 mm), and drop into the LD2412's TX and RX pins from above. From there they go on, on
# the bottom layer, side by side just below the LD2412's upper row (Norman, 2026-12-09: not across
# under the modules), RX at y 5.5 and TX at 5.9, and down together beside the LD2410S's pins into
# its RX and TX pins from the left. RX (the module's input, IO18) is the upper lane on the edge and
# below the row: the LD2412 has TX left of RX and the LD2410S RX above TX, and in this order the
# two never cross.
# Their test pads (2026-12-10, Norman: test points for the radar lines) sit on the two drops beside
# the LD2410S's pins, on the back under the LD2412's body: the drops moved left, RX's to x 94.1 and
# TX's to 92.5, 1.6 mm apart, so that a 1.0 mm pad fits on each with 1.0 mm to the other line; the
# pads stand 3.2 mm apart, RX's at y 8.6 and TX's at 11.4 (side by side their courtyards overlap),
# RX's name above its pad (right of it stand the LD2410S's pins) and TX's left of its pad.
# RX's run along the top edge is on the top layer since 2026-12-10 (Norman, after the review's
# crosstalk finding XT-001): it leaves the band at x 40.0 through a via at 40.6 / 4.1, rises to the
# edge and runs along y 1.0 above TX, which stays on the bottom at y 1.4, into the LD2412's RX pin
# from above; from that pin on it is on the bottom layer as before. A 2D field solve of the edge
# run's cross-section (1.5 mm FR4, both pours) puts the coupling of RX into TX at 0.06 inductive and
# 0.12 capacitive against 0.43 and 0.37 with both on the bottom 0.2 mm apart (TX moved down to y 1.8
# instead: 0.26 and 0.20); over the whole pair, which also runs side by side for 21 mm at the module
# and 5 mm under the LD2412, the coupling falls to about 45 % (REVIEW-2026-12-10.md, "After the review").
# Since 2026-12-24 each line passes a 330 ohm resistor above its pin (R51 in RX, R52 in TX; review
# finding F76): from the pin up on the top layer through the resistor to a via beside its outer land, and
# on the bottom layer down between the pins into the lane as before, 5 mm more on each. The two stand
# in the row of R9 to R11, clear of BOOT's via at 23.5 / 5.2.
# IO3, the LD2412's enable line, keeps the Qwiic enable line's way to R15, now straight past where
# the Qwiic regulator stood; the router takes it on from R15 to the switch.
_UPPER[16] = ("RADAR_RX",) + _UPPER[16][1:]
RADAR_RX_VIA = (40.6, 4.1)      # RX onto the top layer for the edge run (2026-12-10)
_UPPER[17] = ("RADAR_TX",) + _UPPER[17][1:]
_UPPER[26] = ("RADAR_EN",) + _UPPER[26][1:]
RADAR_LINES = (
    dict(net="RADAR_RX_MCU", pads=("U4.16", "R51.1"), tracks=(
        (0.2, ((_UP[16], _UP_PAD), (_UP[16], 7.13), (22.6, 6.7), (22.6, 6.28))),)),
    dict(net="RADAR_TX_MCU", pads=("U4.17", "R52.1"), tracks=(
        (0.2, ((_UP[17], _UP_PAD), (_UP[17], 7.56), (20.9, 6.7), (20.9, 6.28))),)),
    dict(net="RADAR_RX", pads=("R51.2", "J6.2", "J6.11", "TP25.1"), vias=((21.85, 5.0), RADAR_RX_VIA), tracks=(
        (0.2, ((22.6, 5.32), (22.17, 5.32), (21.85, 5.0))),
        (0.2, ((21.85, 5.0), (_UP[16], 6.18), (_UP[16], 9.3), (23.43, 9.7), (26.2, 9.7), (31.2, 4.7), (40.0, 4.7),
               RADAR_RX_VIA), "bottom"),
        (0.2, (RADAR_RX_VIA, (40.6, 1.4), (41.0, 1.0), (86.33, 1.0), (86.73, 1.4), (86.73, 3.9))),
        (0.2, ((86.73, 3.9), (86.73, 5.1), (87.13, 5.5), (93.7, 5.5), (94.1, 5.9), (94.1, 10.76), (94.5, 11.16),
               (96.46, 11.16)), "bottom"))),

    dict(net="RADAR_TX", pads=("R52.2", "J6.1", "J6.10", "TP16.1"), vias=((20.9, 4.55),), tracks=(
        (0.2, ((20.9, 5.32), (20.9, 4.55))),
        (0.2, ((20.9, 4.55), (20.9, 8.9), (22.3, 10.3), (26.2, 10.3), (31.4, 5.1), (41.2, 5.1),
             (44.9, 1.4), (83.79, 1.4), (84.19, 1.8), (84.19, 3.9), (84.19, 5.5), (84.59, 5.9),
             (92.1, 5.9), (92.5, 6.3), (92.5, 13.3), (92.9, 13.7), (96.46, 13.7)), "bottom"))),
    # RADAR_EN by hand (Norman, 2026-12-09: the router's way was 100 mm with 6 vias): up at x 38.9,
    # right at y 6.6 above the display lines and between the display's capacitor rows,
    # down at x 71.6, over to U13 on the bottom layer as the router had it; its pull-down R15 beside
    # U13 (it stood where the Qwiic regulator was, boxed in by the display lines on the bottom layer).
    dict(net="RADAR_EN", pads=("U4.26", "U13.4", "R15.1", "TP26.1"),
         vias=((_UP[26], _UP_VIA), (38.9, 7.6), (71.6, 20.9), (76.8, 28.7)), tracks=tuple(_upper(
        26, ((38.5, 7.1), (38.9, 7.5), (38.9, 7.6)),
        (0.2, ((38.9, 7.6), (39.9, 6.6), (67.1, 6.6), (71.6, 11.1), (71.6, 20.9))),
        (0.2, ((71.6, 20.9), (76.8, 26.1), (76.8, 28.7)), "bottom"),
        (0.2, ((76.8, 28.7), (76.8, 31.2), (76.975, 31.375), (77.3, 31.375))),
        (0.2, ((75.9, 30.01), (76.8, 30.01)))))),
    dict(net="GND", pads=("R15.2", "R28.2"), vias=((76.2, 27.9),), tracks=(
        (0.2, ((76.93, 27.9), (76.2, 27.9), (75.9, 28.2), (75.9, 28.99))),)),
)
PLACEMENT["R53"] = (28.0, 7.5, 90)        # in EN's way to U16 and SW1, the module's side down (2026-12-24)
PLACEMENT.update({"R51": (22.6, 5.8, 90), "R52": (20.9, 5.8, 90)})     # the pins' lands down, towards the module
PLACEMENT["R15"] = (75.9, 29.5, 90)       # RADAR_EN's pull-down beside U13: enable pad down, ground pad up,
                                          # 0.33 mm from the via at (76.8, 28.7)
# the three radar lines' test pads (2026-12-10): TX's and RX's on their drops (above), RADAR_EN's on
# its via where it goes down to the bottom layer, under the panel's right end, its name left of it
PLACEMENT.update({"TP16": (92.5, 11.4, 0), "TP25": (94.1, 8.6, 0), "TP26": (71.6, 20.9, 0)})
BACK_SIDE = BACK_SIDE | {"TP16", "TP25", "TP26"}
TP_LABELS.update({"TP16": ("RTX", "left"), "TP25": ("RRX", "above"), "TP26": ("REN", "left")})
# 2026-12-09 (Norman): VSH2's pad TP27, the last driving voltage without one, on a via of its line
# from C20 to J5's pin 5, drawn by hand (until then the router's): along C20's centre line, down
# at 45 degrees to the pin's line and on it to the via, 1.9 mm left of the pin; the router joins the
# rest. Under C20 the bottom layer carries +3V3, VGH and VGL, so the pad is not below the capacitor
# as the other driving voltages' are. And the radar's 5 V on TP28 (RADAR_GROUPS, below).
VSH2_PAD = (62.0, 20.5)
PREROUTED = PREROUTED + (
    dict(net="EPD_VSH2", pads=("C20.1", "TP27.1"), vias=(VSH2_PAD,), tracks=(
        (0.2, ((59.975, 20.0), (60.6, 20.0), (61.1, 20.5), VSH2_PAD)),)),
)
PLACEMENT.update({"TP27": (*VSH2_PAD, 0), "TP28": (92.4, 28.5, 0)})
BACK_SIDE = BACK_SIDE | {"TP27", "TP28"}
TP_LABELS.update({"TP27": ("SH2", "right"), "TP28": ("R5V", "above")})
PLACEMENT.update({"TP29": (60.7, 25.34, 0), "TP30": (60.9, 22.807886, 0)})
BACK_SIDE = BACK_SIDE | {"TP29", "TP30"}
TP_LABELS.update({"TP29": ("SNS", "left"), "TP30": ("GND", "right")})
# 5 V behind the USB breaker and the module's reset line, each on its own line's bottom track (2026-12-24, F32).
PLACEMENT.update({"TP32": (42.7, 19.5, 0), "TP33": (24.0, 14.5, 0)})
BACK_SIDE = BACK_SIDE | {"TP32", "TP33"}
TP_LABELS.update({"TP32": ("5V", "left"), "TP33": ("EN", "above")})
# For bring-up from the back alone (2026-12-25, Norman): the board's current, the USB source's advertisement and the sensor supply's
# enable on their lines' bottom tracks, BOOT on a new via in its line (it ran on top alone), the converter's enable
# at the end of a 2.2 mm branch, because its line has no room for a name. CUR stands 1.7 mm
# from any other track, via or pad on the back, so that a probe or the wire of the cut-off test meets nothing else. No part
# moves; the router redraws a short piece of SENS_EN near 66 / 27. Ground stitching vias keep 1 mm from a test pad (stitch_avoid), so one or the other goes.
PLACEMENT.update({"TP34": (36.0, 10.8, 0), "TP35": (25.3, 25.4, 0), "TP36": (*BOOT_PAD, 0), "TP37": (58.7, 28.6, 0),
                  "TP38": (*PG_PAD, 0)})
BACK_SIDE = BACK_SIDE | {"TP34", "TP35", "TP36", "TP37", "TP38"}
TP_LABELS.update({"TP34": ("CUR", "above"), "TP35": ("CC", "right"), "TP36": ("BOOT", "right"), "TP37": ("SEN", "below"),
                  "TP38": ("PG", "right")})
TP_LABELS.update({"TP31": ("3VF", "below", (0.9, 0.0))})      # the display converter's 3.3 V behind the fuse F1 (2026-12-19;
                                                 # right of the pad stands C25's second ground via, 2026-12-24)

# The LD2412's switch U13 (TPS25200) with its limit resistor R28 and input capacitor C34: U10's group
# moved by (35.1, 6.0), every track as there (SWITCH), below the LD2410S's body and left of the
# LD2412's. +5V branches off the sensor regulator's feed (PLUS5_FEED) at its corner and runs along
# y 32.4 below C4, under the chip and into its input pin from below, on into C34; the output goes up
# under the pin-1 mark and right along y 28.5, past the module's OUT and ground pins, into its 5 V pin
# (the lower row's right one) from above.
RADAR_SWITCH = (77.95, 30.4)
PLACEMENT.update({
    "J6": (88.0, 17.0, 0),
    "U13": (*RADAR_SWITCH, 270),
    "R28": (77.44, 27.9, 180),     # limit, lying above the limit pin, as R23 at U10
    # input, 0402 (C29 at U10 is 0603), along the bottom edge right of the input pin since the risk
    # review of 2026-12-09 (Norman, after a to-scale picture): its land stood 1.32 mm from the edge
    # with its axis across it, under JLCPCB's 2.0 mm for stress-sensitive parts (V-cut FAQ), and
    # Murata and Vishay put a capacitor's axis parallel to the break line; now 2.29 mm, parallel.
    "C34": (80.3, 31.4, 0),
    # 22 uF at OUT, as TI draws it (SLVSCJ0F figure 8-2), at the end of RADAR_5V past J6's pin 7, along
    # the bottom edge 4.8 mm from it and outside both modules' outlines (risk review of 2026-12-09,
    # Norman): the LD2412's measured peak is 7 % under U13's lowest limit (gen_schematic.py)
    "C35": (95.75, 28.5, 0),
})
# A damped capacitor on +5V (2026-12-13, Norman, after four to-scale sheets, docs/images/rev-2.0/
# plus5v-capacitors-proposal*.png, the last one built): C36, 22 uF, behind R31, 0.5 ohm, for a plug
# contact that opens and closes while the board runs (gen_schematic.py; docs/hardware/layout.md).
# Both lie along the bottom edge (Murata and Vishay put a capacitor's axis parallel to a break
# line) in the pocket between the USB connector and the start of the sensor regulator's feed:
# C36's lands 4.8 mm from the edge, R31's 3.0 mm (JLCPCB's V-cut FAQ asks 2.0 mm for
# stress-sensitive parts; the first sheet had two capacitors at 2.0 mm). The board has no place for a
# lying 0805 within 3 mm of +5V that is further from the edges and free (a search of every 0.2 mm:
# one spot at the 5 V test pad's track between the display lines, one across the feed at U3).
# C36's ground land is the left one, 2.4 mm from the USB connector's courtyard; its other land and
# R31's left land stand on x 43.1, joined by 2.1 mm of 0.4 mm track from centre to centre, and R31's
# right land is on the feed's branch (PLUS5_FEED). The parts' middles are 0.005 and 0.05 mm off the
# grid, so that these three lands' centres are on it.
# C36's ground land is fed by its own 0.4 mm track from a via, like its other land by one track,
# and is kept out of the pour (GROUND_OFF_POUR): in the pour it took three 0.30 mm spokes and the
# router's 0.4 mm track, 1.00 mm of copper against 0.40 mm at the other land, which is the audit's
# limit for lands that differ clearly itself (2.5 times; JLCPCB's note on tombstoning asks for the
# same width at both ends), so balance_ground_lands left it in. The track enters the land on its
# centre line; the via stands 0.3 mm above that line and 0.3 mm left of where the track turns
# into it, because SENS_EN runs along y 29.0 on the back (a via on the line at 40.3 / 28.5 stood
# 0.10 mm from it, KiCad's rule check, 0.15 needed; VBUS's track above leaves the via 0.45 mm).
# It stands 0.315 mm from the land (0.265 mm of mask between; MASK_TO_COPPER asks 0.09).
PLACEMENT.update({"C36": (42.195, 28.5, 180), "R31": (43.95, 30.6, 180)})
PLUS5_DAMP = (dict(net="5V_DAMP", pads=("C36.1", "R31.2"), tracks=((0.4, ((43.1, 28.5), (43.1, 30.6))),)),
              dict(net="GND", pads=("C36.2",), vias=((40.2, 28.2),),
                   tracks=((0.4, ((40.2, 28.2), (40.5, 28.5), (41.29, 28.5))),)))
PREROUTED = PREROUTED + PLUS5_DAMP
POWER_NETS = POWER_NETS + ("/5V_DAMP",)
GROUND_OFF_POUR = GROUND_OFF_POUR + ("C36",)
# C34 since the risk review of 2026-12-09: turned along the edge, its ground land is fed by its own
# 0.3 mm track from U13's ground, like its +5V land; in the pour it took three spokes as well (0.70
# against 0.30 mm), and its track leads to the via through the 0.5 mm one, not straight, so
# balance_ground_lands does not take it out by itself.
GROUND_OFF_POUR = GROUND_OFF_POUR + ("R28", "R21", "C34")
RADAR_5V_PAD = (92.4, 28.5)
RADAR_GROUPS = (
    dict(net="RADAR_ILIM", pads=("U13.2", "R28.1"), tracks=((0.2, ((77.95, 29.425), (77.95, 27.9))),)),
    dict(net="GND", pads=("U13.5", "U13.7", "C34.2"), vias=((80.1, 29.5), (81.2, 30.4)), tracks=(
        (0.2, ((77.95, 31.375), (77.95, 30.6))),
        (0.5, ((78.3, 30.4), (81.2, 30.4))),             # the centre land straight to its via
        (0.4, ((80.1, 29.5), (80.1, 30.4))),
        (0.3, ((80.8, 30.4), (80.8, 31.4))),             # into C34's ground pad from above
    )),
    dict(net="+5V", pads=("U13.6", "C34.1"), tracks=(
        # 0.4 mm into C34's land, 0.3 mm on from there into the input pin, as wide as its land: the step in
        # width lies inside the capacitor's land, not in open copper (2026-12-13, Norman: no knobs)
        (0.4, ((67.3, 30.0), (69.7, 32.4), (78.8, 32.4), (79.8, 31.4))),
        (0.3, ((79.8, 31.4), (78.6, 31.4))),
    )),
    # TP28 (2026-12-09, Norman) on a via of the run into C35, right of J6's pin 7: the switch's output
    dict(net="RADAR_5V", pads=("U13.1", "J6.7", "C35.1", "TP28.1"), vias=(RADAR_5V_PAD,), tracks=(
        # one width, 0.3 mm, as wide as U13's output land (0.4 mm from the pin's end until 2026-12-13: a step
        # in open copper, Norman); at the switch's 353 mA at most, 13 mm of it drop about 8 mV
        (0.3, ((78.6, 29.4), (78.6, 29.0), (79.1, 28.5), (90.14, 28.5), (90.54, 28.9), (90.54, 30.1))),   # J6.7, the lower row's right pin
        (0.3, ((90.14, 28.5), RADAR_5V_PAD, (94.8, 28.5))),   # on into C35
    )),
    # (C35's ground land had its own via into the pours at x 97.8 until 2026-12-12; with no pour right
    # of POUR_X1 it reaches them by a track drawn with MIC_GND_LINK.)
    # J6.9, the LD2410S's ground (2026-12-13, Norman, after a to-scale sheet): 0.4 mm from the pin's
    # centre up to y 15 and left to the via in the pour at x 89.9, as wide as its supply J6.8; the
    # island's ground link goes on at 0.2 mm over the middle bridge to x 102.0, where the router takes
    # it to C9. The router's stub had entered the pin 0.04 mm off its centre, x 96.5 on its grid, and
    # put the module's return current on 6.6 mm of the link's 0.2 mm.
    dict(net="GND", pads=("J6.9",), vias=((89.9, 15.0),), tracks=(
        (0.4, ((96.46, 16.24), (96.46, 15.0), (89.9, 15.0))),
        # (0.4 mm since 2026-12-13, Norman: as wide as the island's supply row beside it; 0.3 mm from the
        # slot's end at y 14.5, 0.7 from the supply row)
        (0.4, ((96.46, 15.0), (102.0, 15.0))),
    )),
    # The light sensor's capacitor C31 from the SCD41's C10, where the router had it on every board
    # before the stretch: on the stretched board it laid a ground track between the two on the top
    # layer instead of on the bottom, and C31 lost its supply in every seed.
    dict(net="+3V3_SENS", pads=("C10.1", "C31.1"), tracks=(
        (0.2, ((115.0, 6.2), (115.5, 6.2), (116.4, 5.3), (116.4, 3.05))),)),
)
PREROUTED = PREROUTED + RADAR_LINES + RADAR_GROUPS

# No ground pour from x 90.75 to the slot, on both layers (2026-12-12, Norman, after a to-scale sheet,
# docs/images/rev-2.0/radar-pour-cut-proposal.png): the radar module's 0.45 W reached the slot's
# bridges through the pours, and the SHT45 rose 1.17 K over the room with the case open, 3.68 K under
# the panel. On the board as routed with the band free of pour the model gives 0.78 K and 2.68 K
# (SCD41 3.18 K and 6.88 K before, 1.85 K and 4.63 K after; the ground tracks that now cross the band,
# with the 0.4 mm runs from C35 and J6.9 since 2026-12-13, take back a little of the 0.73 K and 2.56 K
# the band alone gave); the module, as a body on its pins, runs about 2 K warmer (23.6 against 22.0 K
# over the room open, 32.0 against 29.8 K under the panel; Hi-Link's -40 to 85 °C, LD2412 manual
# V1.01, table 2, is given for the air round the module, not for its body). (Figures corrected on
# 2026-12-13: FR4 conducts 0.81 W/mK in the plane of the board, not the 0.30 W/mK the study had
# taken; the earlier figures were about half.) The edge lies on the far side of the 0.2 mm gap round J6's
# pin 4 (3V3, not connected; its land x 90.96 to 92.66), 0.63 mm from GND pin 3's land, so pins 3
# and 6 keep all four spokes; cutting further left takes copper from the pins the heat leaves by,
# and the module grows warmer while the sensors gain nothing (board before the cut, module as a body:
# x 90.75 0.70 K and 2.62 K with the module at 23.8 and 32.3 K, x 90.5 the same with the module at
# 24.0 and 32.5 K). The study and its sheets: docs/images/research/rev-2.0-radar-heat-study.py and
# rev-2.0-radar-pour-cut-sheet.py.
POUR_X1 = 90.75

# The microphone's ground straight to the main board over the bottom bridge (risk review of
# 2026-12-09, question 2; Norman, 2026-12-09, after two to-scale sheets): the three I2S lines cross
# that bridge with no ground near them, and their return current went round the island to its
# ground link at the middle bridge, 73 mm, a loop of about 370 mm2 round the clock line. This run
# brings it back beside them: from the ground via at the bridge's main end (before, a via
# tie_patches() put there; the top layer's pour is solid round it) along y 31.7 on the bottom
# layer, 0.5 mm above MIC_WS, across the bridge, up at 45 degrees to one via inside the router's
# +3V3_SENS run to C30, and on the top layer into C30's ground via of MIC_LOCAL. One change of layer
# is the least: the I2S lines close C30's ground off on the bottom layer, and the 3.3 V run, which
# must cross them on the top layer below U11, on the top. Return path 20 mm, loop about 30 mm2;
# the island now joins the main ground at two points (layout.md, "Sensor island").
# (2026-12-12: the pours end at POUR_X1, so the via at the bridge reaches them on the top layer, along
# y 31.7 into the top pour, above SCL's bottom track at y 31.6; the bottom layer there is the five
# lines' bundle, which leaves no room for a via in the pour below y 31; the end at x 89.6 is held by
# the pour, MIC_POUR_END, or the router's tidy-up would cut it back as a dead end.)
# (2026-12-13, Norman, after a to-scale sheet: C35's ground land joins this run by hand, from the
# land's centre straight down, and the run is 0.4 mm from there to the pour, as wide as C35's supply
# side; the router's stub had entered the land 0.045 mm off its centre, x 96.7 on its grid, and put
# C35's return current on 7 mm of 0.2 mm. Right of C35 the run stays 0.2 mm, the microphone's alone.)
C35_GND = (96.655, 28.5)     # C35.2's centre: C35 sits so that C35.1's lies on RADAR_5V's track end
MIC_GND_LINK = (
    dict(net="GND", pads=("C35.2",), vias=((99.6, 31.7), (110.3, 30.0)), tracks=(
        (0.4, (C35_GND, (C35_GND[0], 31.7), (89.6, 31.7))),
        # 0.4 mm on to C30 since 2026-12-13 (Norman: the island's second ground link as wide as its
        # supply; 0.2 mm before, the microphone's alone): 0.45 mm from the slot's end, 0.4 from MIC_WS
        (0.4, ((C35_GND[0], 31.7), (99.6, 31.7))),
        (0.4, ((99.6, 31.7), (108.6, 31.7), (110.3, 30.0)), "bottom"),
        (0.4, ((110.3, 30.0), (112.4, 32.1), (112.8, 32.1))),
    )),
)
MIC_POUR_END = (89.6, 31.7)
PREROUTED = PREROUTED + MIC_GND_LINK

# J5's ground pin (pin 8) to a via left of the connector (2026-12-09, Norman, after a to-scale picture):
# the router's run ended in a step of 0.1 mm at a right angle, because its via cannot stand on the
# run's line, 0.1 mm from EPD_BUSY's track above; drawn here with a diagonal into a via 0.2 mm lower.
J5_GND = (dict(net="GND", pads=("J5.8",), vias=((61.6, 19.2),), tracks=((0.2, ((63.6, 19.0), (61.8, 19.0), (61.6, 19.2))),)),)
PREROUTED = PREROUTED + J5_GND

# The panel's supply pins J5.15 (VCI) and J5.16 (VDDIO) through C17 (2026-12-14, Norman, after a
# to-scale picture, docs/images/rev-2.0/c17-panel-supply-proposal.png): Good Display's reference
# circuit puts 1 uF at those pins (GDEY0213B74 specification, p. 29). Seed 18 fed them from the boost
# inductor's side through a via below J5 and left C17 on a branch of its own, about 50 mm of copper
# from the pins (independent review of 2026-12-14, docs/hardware/rev-2.0-review-2026-12-14.md, N2).
# Drawn on the path seed 10 found on 2026-12-13: down from C17's land, on a 45 degree line past TP24,
# along y 13.3 and into J5.16, with J5.15 on a branch below.
# 2026-12-24: with C17 to C19 beside J5 (review finding F70) the line starts at the end of its 0.6 mm trunk,
# runs left of the three parts and below C17, and is 0.3 mm wide up to the pins: it also carries the
# display converter's current to the via at 60.4 / 15.4. C17 hangs on it, 6 mm before the pins.
# The trunk itself, from C2, is drawn too, where the router had it.
C17_FEED = (dict(net="+3V3", pads=("C2.1", "C17.1", "J5.16", "J5.15", "F1.1", "TP2.1"),
                 vias=((60.4, 15.4), (60.0, 20.9)), tracks=(
    (0.6, ((35.26, 9.0), (38.7, 9.0), (40.4, 7.3), (50.4, 7.3))),
    (0.3, ((50.4, 7.3), (50.4, 8.5), (51.2, 9.3), (51.2, 13.05), (52.7, 14.55), (58.6, 14.55), (59.45, 15.4),
           (60.4, 15.4), (62.3, 15.4))),
    (0.2, ((62.3, 15.4), (62.4, 15.5), (63.6, 15.5))),
    (0.2, ((62.3, 15.4), (62.7, 15.0), (63.6, 15.0))),
    (0.3, ((57.22, 14.55), (57.22, 13.8))),
    # the drop to the display fuse F1 (BOOST has the reasons), its via on the line itself
    (0.4, ((60.4, 15.4), (60.4, 20.5), (60.0, 20.9)), "bottom"),
    (0.4, ((60.0, 20.9), (59.4, 21.5), (58.8, 21.5))),
    # TP2 beside the drop, 0.6 mm right of it (2026-12-19, after the independent check of the fuse's commit:
    # on the via at 60.0 / 20.9 it stood 1.04 mm from TP27 and 1.11 mm from TP30, where a probe bridges two
    # pads). Here its nearest pad is TP27, 2.6 mm away, and VGH's line at x 59.7 is 0.7 mm from its edge.
    (0.4, ((60.4, 17.0), (61.0, 17.0)), "bottom"),
)), dict(net="GND", pads=("C17.2",), vias=((54.75, 13.8),), tracks=((0.3, ((55.78, 13.8), (54.75, 13.8))),)))
PREROUTED = PREROUTED + C17_FEED

# Lands by their makers' drawings (2026-12-11, Norman, after a report of every deviation and two to-scale
# sheets; docs/hardware/footprints.md, "Lands by the makers' drawings"). Until then the chip parts, U1,
# U3 and J1 carried the lands of KiCad's library footprints, which revision 1.0 soldered; a maker's
# land is followed, by the rule of 2026-12-04, and now for these parts too. A land keeps the corner
# rounding KiCad gives it, a quarter of its shorter side: the makers draw plain rectangles and give no
# radius (TI does for U3). main() changes the pads; the tables say what to.
#
# Chip parts and the three diodes: JLCPCB's part number -> KiCad's land centre from the part's middle,
# which the script asserts; the centre now; the land's length along the part; its width. By part
# number, because two size tolerances of one case size have rows of their own in Samsung's table.
# Where a maker gives a range or a tolerance, the land is its middle (2026-12-11, evening, Norman after
# the blind review: "If we are just at margins, and we should keep a bit of space, it's better to do it
# now"; that morning the lands were set at the top of the ranges, which kept KiCad's land centres).
# - Samsung, each part's specification sheet, section 5-4 "Land Dimension", table "Reflow Footprint" (a gap,
#   b land length, c land width, each a range; a row per chip size and size tolerance; the catalogues of
#   January 2024 and December 2025 carry the same table). The middle of each range:
#     1005 +-0.05 (a 0.36-0.44, b 0.49-0.57, c 0.51-0.59): 0.53 x 0.55, gap 0.40
#     1005 +-0.10 (0.38-0.46, 0.50-0.58, 0.56-0.64):        0.54 x 0.60, gap 0.42
#     1608 +-0.10 (0.63-0.73, 0.71-0.81, 0.80-0.90):        0.76 x 0.85, gap 0.68
#     1608 +-0.20 (0.67-0.77, 0.74-0.84, 0.95-1.05):        0.79 x 1.00, gap 0.72
#     2012 +-0.15 (0.81-0.91, 0.90-1.00, 1.30-1.40):        0.95 x 1.35, gap 0.86
#     2012 +-0.20 (0.83-0.93, 0.91-1.01, 1.35-1.45):        0.96 x 1.40, gap 0.88
#   KiCad's: 0.56 x 0.62, gap 0.40; 0.90 x 0.95, gap 0.65; 1.00 x 1.45, gap 0.90. Samsung's catalogue of
#   November 2015, which LCSC links as the data sheet of eight of the nine numbers, has an older rule
#   (land narrower than the chip: 2/3 W < b < W); it is no longer on Samsung's site, and the current
#   sheets and catalogues carry the table.
# - onsemi, MBR0530T1G, case 425 (SOD-123) issue H, "Recommended mounting footprint": 0.91 x 1.22, the
#   centres 3.27 mm apart; KiCad's 0.90 x 1.20, 3.30 apart.
# - Yageo RC0603 (R18), "Chip resistors mounting", table 1: 0.90 x 0.80, gap 0.80.
# - Yageo, PT0603 (R31, 2026-12-13), the same table (V.10 of 2018-02-13, reflow; the PT series' data
#   sheet V.3 refers to it): 0603 A 2.6 over all, B 0.8 gap, C 0.9 land length, D 0.8 width: 0.90 x
#   0.80, centres 1.70 mm apart; KiCad's 0.80 x 0.95, gap 0.85, 2.45 over all.
# - UNI-ROYAL, every other 0402 resistor (the script asserts the part numbers): "Thick Film Chip
#   Resistors" data sheet, "Recommend the size of welding plate" (V.3 of 2019, section 8, LCSC's copy;
#   V.11 of 2026-03-17, section 11.3, the same values; 0402: A gap 0.50 +-0.05, B land 0.45 +-0.05,
#   C width 0.5 +-0.05, D over all 1.4 +-0.05): the nominal values, 0.45 x 0.50, gap 0.50, 1.40 over
#   all, centres 0.95 mm apart; KiCad's 0.54 x 0.64, gap 0.48, 1.56 over all.
LANDS = {
    "C1525": (0.48, 0.465, 0.53, 0.55), "C52923": (0.48, 0.48, 0.54, 0.60),                   # Samsung 1005: +-0.05, +-0.10
    # C34, C37 (100 nF 50 V) and C39, C43 (10 nF 50 V) since 2026-12-24: Samsung's product pages give both
    # 1.00 x 0.50 x 0.50 mm, each +-0.05, as C1525 and as the 25 V parts before them
    "C307331": (0.48, 0.465, 0.53, 0.55), "C15195": (0.48, 0.465, 0.53, 0.55),
    # C50 (2026-12-25), Fenghua 0402B102K500NT, size code CA, 1.00 x 0.50 mm, each +-0.05. Its general MLCC
    # specification, "Recommended reflow pad size": gap A 0.30-0.50, land length B 0.35-0.45, width C 0.40-0.60.
    # 0.45 x 0.55, gap 0.50, 1.40 over all: inside all three, and 0.20 mm of land beyond the part like the board's
    # other 0402 parts (Norman, the same day, "this should be fixable"). The middle of the ranges, 0.40 x 0.50 with
    # gap 0.40, left 0.10 mm; JLCPCB's assembly terms (2.1) want no "high density" lands (IPC-7351B).
    "C1523": (0.48, 0.475, 0.45, 0.55),
    "C15849": (0.775, 0.72, 0.76, 0.85), "C913904": (0.775, 0.72, 0.76, 0.85),                # 1608 +-0.10
    "C96446": (0.775, 0.755, 0.79, 1.00),                                                     # 1608 +-0.20 (C3)
    "C377773": (0.95, 0.905, 0.95, 1.35),  # Samsung 2012 +-0.15 like C98192
    "C45783": (0.95, 0.905, 0.95, 1.35), "C1779": (0.95, 0.905, 0.95, 1.35), "C98192": (0.95, 0.905, 0.95, 1.35),   # 2012 +-0.15
    # C42, C46, C45, C47 (2026-12-24): TDK's C2012 for reflow, gap 0.9-1.2, land 0.7-0.9 long and 0.9-1.2 wide
    # (TDK "MLCC US Catalog", recommended soldering land pattern; no other value for the soft termination)
    "C49296963": (0.95, 0.93, 0.88, 1.20),
    "C82046": (1.65, 1.635, 0.91, 1.22),                                                      # onsemi MBR0530T1G
    # Yageo RT0402 (mounting table 1).
    **{code: (0.51, 0.50, 0.50, 0.60) for code in ("C852585", "C852538", "C728557", "C190095", "C852748", "C852502")},
    "C105578": (0.825, 0.85, 0.90, 0.80),    # Yageo RC0603, mounting table 1
    "C2078808": (0.9125, 0.975, 0.95, 1.45),  # Vishay 20043 p.9, CRCW0805-HP e3
    "C313850": (0.9125, 0.975, 0.95, 1.45),  # Vishay 20043 p.9, CRCW0805-HP e3 reflow
    "C858654": (0.825, 0.85, 0.90, 0.80),                                                     # Yageo PT0603 (R31)
    # F1 (2026-12-19): Bourns MF-FSMF, rev. K 09/26, "Recommended Pad Layout": lands 0.70 +-0.05 long and
    # 1.00 +-0.05 wide, 1.00 +-0.05 apart (2.40 over all, centres 1.70 apart); KiCad's Fuse_0603: 0.875 x
    # 0.95, gap 0.70. The data sheet gives no mask opening: the chip parts' margin. It warns that "excess
    # solder may cause a short circuit" and against hand soldering; the paste stays the land's size.
    "C210355": (0.7875, 0.85, 0.70, 1.00),
}
UNI_ROYAL_0402 = (0.51, 0.475, 0.45, 0.50)
# Their solder mask opens 0.05 mm round each land (2026-12-12, Norman, after the independent check of the
# finished lands). None of these makers gives a mask opening. Until then the openings were the lands' own
# size, and the order's remark asks JLCPCB not to modify the openings, for the leadless parts' sake, which
# also takes the 0.05 mm a side JLCPCB adds by itself on a two-layer board (docs/hardware/
# rev-2.0-preorder-check-2.md, "U7 and U10 masks"): a mask printed off by a few hundredths then lies on
# one edge of every land, as much as the 0.04 to 0.05 mm these lands keep from their makers' limits. With
# the margin the copper's edge sets the land, as on U2, U7, U10 and U13. What it costs: the first 0.05 mm of
# every track into a land lies bare; the dam between the two lands of a part is 0.30 mm at the least (1005,
# gap 0.40; JLCPCB's least dam is 0.10); a track of another net at the board's least clearance of 0.15 mm
# keeps 0.10 mm from the opening (JLCPCB asks 0.09), and the router keeps its vias 0.09 mm from the opening,
# 0.14 mm from the land (MASK_TO_COPPER in route_board.py reads the margin from the pad). The paste
# stays the land's size.
CHIP_MASK = 0.05
# A land that lies inside a wider track of its own net would need the exception below: the opening itself
# then forms the land. C6's supply land was one until 2026-12-24, on the end of the 0.6 mm +3V3 trunk;
# since then a 0.4 mm track runs through it, narrower than the land, and it takes the margin as every
# other. audit_pcb.py lists such a land under "Pad balance" (copper exposed beyond the land) if routing
# ever puts another one inside a wider track.
# U3's ground land (ROW_LANDS below) lies in the ground pour on every side, joined solidly: all of the 0.05 mm
# round it is ground copper, and an opening that much larger would bare a quarter more than TI's land (0.17 mm2
# on 0.66). TI's drawing has this case too, "solder mask defined": the opening is the land's size, with metal
# under the mask round it. It keeps the land's size. U1's ground land lies in the pour in the same way.
MASK_DEFINED = {"U3.2", "U1.3"}
# The same 0.05 mm on three parts with KiCad's footprints whose terminals lie flat under them (2026-12-12,
# Norman: "Yes, check them"): their makers give lands and no mask opening, and at the land's own size a mask
# printed a little off lies on one edge of every land, where a part without leads can stand on it
# (gen_footprints.py, JLC_MASK, has the reason and the project footprints that got it the same day: U11, U12
# and J5's contact lands).
#   U5, SHT45: Sensirion's datasheet 7.3 (June 2026), 5.3 and figure 17, gives the four lands, "designed
#     according to the used PCB and soldering process"; Handling Instructions SHTxx 9 (June 2025) send to the
#     datasheet for the land pattern and ask for a stand-off of 50 to 75 um; the design guide 2 (March 2024)
#     has nothing on the lands. 0.4 mm of mask stays between two openings.
#   L1: Murata's specification J(E)TE243A-0017D-01, page 5, "Recommended PCB pattern": the lands only.
#   L2: Sunlord's SWPA series specification (revised 2019/04/01), page 2, "Recommended Land Pattern": the
#     lands only.
# Three parts keep the land's size, and none of their makers gives a mask opening either (HRO's drawing of
# 2020-12-08, Alps' specification and catalogue sheet, Espressif's datasheet 1.4, 11.1):
#   J1: 0.20 mm lie between two of its lands (0.30 mm wide at 0.5 mm pitch, the wide ones likewise); 0.05 mm
#     round each would leave 0.10 mm of mask, JLCPCB's least with nothing to spare, between pins that
#     include VBUS beside ground. Its tails stand in paste on leads.
#   SW1, SW2: leaded, SKRT drawing 2. Preserve the drawn metal at each anchor.
#   U4: lands of 0.9 x 1.5 mm that reach out from under the module; the twelve thermal vias between the
#     squares of its centre land reach into the squares, as Espressif draws them, and a ground via stands
#     0.10 mm from pin 1's land: a wider opening would bare their rims.
PART_MASK = {"U5": "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad",
             "L1": "Inductor_SMD:L_Coilcraft_XAL4020-XXX", "L2": "Inductor_SMD:L_Sunlord_SWPA4030S"}
LAND_FOOTPRINTS = {"Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric",
                   "Resistor_SMD:R_0402_1005Metric", "Resistor_SMD:R_0603_1608Metric",
                   "Resistor_SMD:R_0805_2012Metric", "Diode_SMD:D_SOD-123", "Fuse:Fuse_0603_1608Metric"}
# The two SOT-23 parts: KiCad's row centre from the part's middle, the row now, land length and width,
# corner radius (None: KiCad's quarter). U3: TI's DBV0005A land pattern example, 1.1 x 0.6 with
# R0.05, rows 2.6 mm apart. U1: ST's SOT23-6L footprint (DS4260), 1.20 x 0.60, rows 2.30 mm apart.
# KiCad's lands for both: 1.325 x 0.60, rows 2.275 mm apart.
# The last value is the solder mask's margin round each land (None: the land's size). U3: the same drawing's
# solder mask details prefer a land that the mask does not define, its opening at most 0.07 mm larger all
# round. Until 2026-12-12 the opening was the land's size, the lower end of that range, and with the order's
# remark not to modify the openings a mask printed a few hundredths off would have defined one edge of each
# land; 0.05 mm is the margin of the chip parts (CHIP_MASK) and was U2's until the pre-order check of
# 2026-12-12 (0.025 mm since, for a mask dam of 0.15 mm: the block at U2's margin), TI's preferred land there too,
# and keeps 0.02 mm from TI's limit. The dam between two of its lands is 0.25 mm. Not its ground land, which
# lies in the pour (MASK_DEFINED above). ST's figure for U1 (DS4260 revision 7, figure 19) gives lands and no
# mask opening: U1 has the chip parts' margin for the chip parts' reason (CHIP_MASK; Norman, 2026-12-12, in a
# second answer the same day: U1, Q1 and D1 too), its ground land excepted like U3's.
# Since 2026-12-13 (the USB input like Espressif's DevKit) U3 is SG Micro's SGM2211-3.3 in the same SOT-23-5,
# since 2026-12-14 its sister SGM2210-3.3 (the same land pattern, rev. B.2, October 2025, p. 13):
# its data sheet's "Recommended land pattern" (rev. B, May 2024, package outline SOT-23-5) has 0.69 x 0.99
# lands, rows 2.59 mm apart, square corners (KiCad's quarter kept); the mask as before. U1 is TI's
# TPD2E2U06 in SC70-3 (DCK0003A, "Example board layout" in SLLSEG9C; the automotive version there since
# 2026-12-24 has the same drawing 4220745/F in SLLSEJ9E): 0.95 x 0.40 with R0.05, rows 2.2 mm
# apart, pins 1 and 2 1.3 mm apart, mask NSMD 0.07 at most (0.05 here, CHIP_MASK); KiCad's SOT-323 has 0.925
# x 0.45, rows 1.775 apart. Their ground lands lie in the pour (MASK_DEFINED).
ROW_LANDS = {"U3": (1.1375, 1.295, 0.99, 0.69, None, 0.05), "U1": (0.8875, 1.10, 0.95, 0.40, 0.05, CHIP_MASK)}
# J1: HRO's layout drawing of TYPE-C-31-M-12 (2020-12-08), measured from the line through the two pegs,
# which lies J1_PEG_Y from the footprint's origin: contact lands from 0.50 to 1.64 mm behind that line
# (KiCad: 0.72 to 2.17), the eight narrow ones 0.30 wide, the four wide ones 0.60 at 2.40 and 3.20 mm
# from the middle (KiCad: 2.45 and 3.25), the middle of the two contacts each of them carries; peg
# holes 0.60 mm (KiCad: 0.65), then 0.22 mm from the nearest land (a rule of its own in the .kicad_dru);
# front shell slots 0.60 x 1.40 mm, 3.68 mm in front of the peg line and 8.65 apart (KiCad: 0.6 x 1.2
# at 3.65). Two things are not HRO's nominal: the shell lands keep a 0.20 mm ring round their slots,
# JLCPCB's least (HRO draws them 0.90 wide, a 0.15 mm ring), and the rear slots stay where KiCad has
# them, 0.03 mm from HRO's position and inside the +-0.05 the drawing allows: at HRO's their lands
# would come within 0.15 mm of SENS_EN's line on the bottom layer (0.18 as they are). The connector
# sits where its pegs and slots put it, and those stay; the lands moved under its contacts. HRO's
# contact lands are not proven on a board of ours.
# Since 2026-12-23 the footprint itself holds all this (climasense:USB_C_Receptacle_HRO_TYPE-C-31-M-12,
# gen_footprints.py), with the stencil openings at the shell's legs; the two values below place the tracks.
J1_PEG_Y, J1_LAND = -2.60, (0.50, 1.64)
J1_Y = round(PLACEMENT["J1"][1] + J1_PEG_Y - sum(J1_LAND) / 2, 3)       # the contact lands' centre, 27.13


def _moved(net, pad, moves):
    """Points of one hand-drawn group (its net and a pad it lists, or None for every group of the net)
    moved: {old: new}, in its tracks and its vias. Every old point must be there. Two neighbouring
    points moved onto one become one."""
    global PREROUTED
    found, out = set(), []
    for g in PREROUTED:
        if g["net"].lstrip("/") == net and (pad is None or pad in g["pads"]):
            found.update(p for t in g["tracks"] for p in t[1] if p in moves)
            found.update(v for v in g.get("vias") or () if v in moves)
            tracks = []
            for t in g["tracks"]:
                pts = [moves.get(p, p) for p in t[1]]
                pts = tuple(p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1])
                assert len(pts) > 1, (net, t)
                tracks.append((t[0], pts, *t[2:]))
            g = dict(g, tracks=tuple(tracks))
            if g.get("vias"):
                g["vias"] = tuple(moves.get(v, v) for v in g["vias"])
        out.append(g)
    assert found == set(moves), (net, sorted(set(moves) - found))
    PREROUTED = tuple(out)


# The land centres lie nearer the part's middle than KiCad's (the resistors' 0.95 mm apart instead of
# 1.02, the 0603 capacitors' 1.44 (C3, a +-0.20 mm part: 1.51) instead of 1.55, the 0805s' 1.81 or 1.84 instead of 1.90, the diodes'
# 3.27 instead of 3.30), and the hand-drawn tracks were drawn to KiCad's. Three rules, so that a track
# still meets its land on the land's centre line (audit_pcb.py lists the others):
# - A part with a hand-drawn track that crosses one of its lands moves along its own axis, so that
#   this land keeps its centre and the track stays on it (0.01 to 0.08 mm). C13, C14, C28 and C34 stood
#   0.02 to 0.03 mm beside their ground tracks until now, C9 0.05 mm below the bridge's supply row.
# - A track that runs along the part into a land ends at the land's new centre (below, _moved).
# - Where tracks cross both lands, one of them moved 0.1 mm if it was free to: C27's ground stub and its
#   via (y 22.3 to 22.2), the ground node at C29 (y 24.85 to 24.95, its two diagonals longer on their
#   own lines), the ground stub into C10 (y 5.2 to 5.3); each is then within 0.03 mm of its land's centre
#   line. Not free: C8's two (the SHT45's lands fix them 0.8 mm apart, the lands are 0.93: 0.065 mm
#   each, 0.08 before) and R25's (SD's line at x 112.8 and the ground feed at 113.8: 0.025 mm each; R25
#   stays in the middle between them). R24 keeps its enable land on the enable pin's line (y 25.375).
# R9, R10 and R11 stand in a row and move together, though only R11's track crosses its land.
# The same for three lands the router enters across the part from a line of its grid, where its own
# centring could not follow the land (0.02 to 0.025 mm): R3's and R6's supply land and C3's ground land
# keep their centres on the 0.1 mm grid.
for _ref, _was, _now in (("R1", (31.8, 24.5), (31.8, 24.535)), ("R2", (34.8, 22.6), (34.8, 22.635)),
                         ("R3", (38.0, 14.9), (38.0, 14.875)), ("R6", (11.53, 28.7), (11.53, 28.725)),
                         ("C3", (70.475, 25.5), (70.455, 25.5)),
                         ("R4", (38.0, 17.3), (38.0, 17.275)), ("R7", (24.3, 5.4), (24.3, 5.435)),
                         ("R9", (17.95, 5.4), (17.95, 5.375)), ("R10", (19.22, 5.4), (19.22, 5.375)),
                         ("R11", (16.68, 5.4), (16.68, 5.375)), ("R15", (75.9, 29.5), (75.9, 29.535)),
                         ("R20", (39.49, 15.0), (39.525, 15.0)), ("R21", (21.0, 27.95), (20.965, 27.95)),
                         ("R23", (42.34, 21.9), (42.375, 21.9)),
                         ("R24", (41.0, 25.89), (41.0, 25.85)), ("R25", (113.31, 25.7), (113.3, 25.7)),
                         ("R26", (28.45, 23.99), (28.45, 24.025)), ("R27", (28.45, 22.11), (28.45, 22.075)),
                         ("R28", (77.44, 27.9), (77.475, 27.9)),
                         ("C2", (35.05, 9.0), (35.095, 9.0)), ("C5", (8.80, 29.55), (8.845, 29.55)),
                         ("C9", (104.1, 15.1), (104.1, 15.195)),
                         ("C10", (115.0, 5.725), (115.0, 5.735)), ("C13", (110.0, 25.7), (110.035, 25.7)),
                         ("C14", (110.0, 24.3), (110.035, 24.3)), ("C27", (56.9, 21.525), (56.9, 21.47)),
                         ("C28", (47.3, 28.8), (47.22, 28.8)), ("C29", (45.0, 25.625), (45.0, 25.68)),
                         ("C31", (115.92, 3.05), (115.935, 3.05)),
                         ("C32", (23.57, 27.95), (23.585, 27.95)), ("C33", (31.9, 18.58), (31.915, 18.58)),
                         ("C34", (80.3, 31.4), (80.335, 31.4)),
                         ("D2", (54.9, 22.4), (54.9, 22.385)), ("D3", (58.35, 28.8), (58.365, 28.8))):
    assert all(abs(a - b) < 1e-6 for a, b in zip(PLACEMENT[_ref][:2], _was)), (_ref, PLACEMENT[_ref])
    PLACEMENT[_ref] = (*_now, PLACEMENT[_ref][2])
# Tracks that cross a land and moved with it (the third rule)
_moved("GND", "C27.2", {(56.9, 22.3): (56.9, 22.2), (57.8, 22.3): (57.8, 22.2)})
_moved("GND", "C29.2", {(44.55, 24.85): (44.65, 24.95), (45.0, 24.85): (45.0, 24.95), (45.65, 24.85): (45.55, 24.95)})
_moved("GND", "C10.2", {(114.5, 5.2): (114.6, 5.3), (115.0, 5.2): (115.0, 5.3)})
# R1's ground land lies 0.07 mm lower than KiCad's: the diagonal from U1's ground via ends on the land's
# centre line (x 31.8), 0.04 mm below its centre, with no piece along y left (0.09 mm of it until now).
# R9: the diagonal ended 0.05 mm left of the land's centre line and now ends on it. C28: the ground
# via's track ends at the land's centre (it ended 0.075 mm inside the land's edge, 0.025 with the
# narrower land).
_moved("GND", "R1.2", {(31.8, 23.99): (31.8, 24.1), (31.91, 23.99): (31.8, 24.1)})
_moved("Net-(D1-RK)", "R9.2", {(17.9, 4.8): (17.95, 4.85)})
# R10 and R11 stand on the module's pin columns (x 19.22 and 16.68), their tracks stood on the grid beside
# them: the green LED's last two pieces now run on R10's centre line (0.02 mm right; no other part is on
# this net, so the router attaches nowhere), the blue one's ends at R11's centre.
_moved("Net-(D1-GK)", "R10.2", {(18.7, 3.6): (18.72, 3.6), (19.2, 4.1): (19.22, 4.1), (19.2, 4.9): (19.22, 4.9)})
_moved("Net-(D1-BK)", "R11.2", {(16.7, 4.9): (16.68, 4.9)})
_moved("GND", "C28.2", {(46.5, 28.4): (46.5, 28.8)})
# Tracks along a part that end in a land: the end at the land's centre (the second rule)
for _net, _pad, _a, _b in (
        ("GND", "C2.2", (34.1, 9.0), (34.19, 9.0)),
        ("EPD_VSH2", "C20.1", (59.975, 20.0), (59.92, 20.0)), ("EPD_VSL", "C21.1", (56.8, 7.375), (56.8, 7.32)),
        ("EPD_VGH", "C22.1", (55.2, 7.375), (55.2, 7.32)), ("EPD_VGL", "C23.1", (58.4, 7.375), (58.4, 7.32)),
        ("EPD_VCOM", "C24.1", (60.0, 7.375), (60.0, 7.32)),
        ("EPD_3V3F", "C25.1", (50.15, 21.4), (50.195, 21.4)), ("GND", "C25.2", (52.05, 21.4), (52.005, 21.4)),
        ("EPD_SW", "C26.1", (54.9, 26.05), (54.9, 26.095)), ("EPD_PUMP", "C26.2", (54.9, 27.95), (54.9, 27.905)),
        ("EPD_VGL", "C28.1", (48.075, 28.8), (47.94, 28.8)),
        ("GND", "C32.2", (23.09, 27.95), (23.12, 27.95)),
        ("RADAR_5V", "C35.1", (94.8, 28.5), (94.845, 28.5)),
        ("EPD_SW", "D2.2", (54.9, 24.05), (54.9, 24.02)), ("EPD_PUMP", "D3.2", (56.7, 28.8), (56.73, 28.8)),
        ("EPD_PUMP", "D4.1", (52.85, 28.8), (52.835, 28.8)), ("EPD_VGL", "D4.2", (49.55, 28.8), (49.565, 28.8)),
        ("Net-(U2-FB)", "R3.2", (38.0, 15.4), (38.0, 15.35)), ("EPD_RST", "R8.2", (19.22, 28.19), (19.22, 28.225)),
        ("I2C_SDA", "R12.2", (107.79, 27.4), (107.825, 27.4)), ("I2C_SCL", "R13.2", (104.11, 25.2), (104.075, 25.2)),
        ("GND", "R15.2", (75.9, 28.99), (75.9, 29.06)), ("GND", "R21.2", (21.51, 27.95), (21.44, 27.95)),
        ("VBUS", "R24.1", (41.0, 26.4), (41.0, 26.325)),
        ("CC_SENSE", "R26.2", (28.45, 23.48), (28.45, 23.55)), ("CC_SENSE", "R27.2", (28.45, 22.62), (28.45, 22.55)),
        ("GND", "R28.2", (76.93, 27.9), (77.0, 27.9)),
        ("MIC_SCK_MCU", "R29.1", (20.29, 31.3), (20.325, 31.3)), ("MIC_SCK", "R29.2", (21.31, 31.3), (21.275, 31.3)),
        ("MIC_WS_MCU", "R30.1", (15.41, 28.1), (15.375, 28.1)), ("MIC_WS", "R30.2", (14.39, 28.1), (14.425, 28.1))):
    _moved(_net, _pad, {_a: _b})
# C34: the diagonal into the land keeps its 45 degrees and ends at the land's centre, its horizontal run
# 0.07 mm longer (2026-12-14, review-fix: only the end moved before, a 137-degree corner)
_moved("+5V", "C34.1", {(78.8, 32.4): (78.87, 32.4), (79.8, 31.4): (79.87, 31.4)})
# J1: the tracks into the contact lands end at the lands' new centre, 0.38 mm further on; VBUS's two
# run 0.05 mm nearer the middle with their lands and meet their diagonals 0.05 mm later, on the same lines
_moved("CC1", "J1.A5", {(31.8, 26.75): (31.8, J1_Y)})
_moved("CC2", "J1.B5", {(34.8, 26.75): (34.8, J1_Y)})
_moved("USB_DN", "J1.B7", {(32.3, 26.8): (32.3, J1_Y), (33.3, 26.8): (33.3, J1_Y)})
_moved("USB_DP", "J1.A6", {(32.8, 26.8): (32.8, J1_Y), (33.8, 26.8): (33.8, J1_Y)})
_moved("VBUS", "J1.A4", {(30.6, 26.75): (30.65, J1_Y), (30.6, 24.7): (30.65, 24.75),
                          (35.5, 26.75): (35.45, J1_Y), (35.5, 24.4): (35.45, 24.45)})
# 2026-12-12 (pre-order check; blind layout review, B1, confirmed by its verifier as a quality point):
# the BMP581's 100 nF C14 moves from beside C13, right of the sensor, to above the sensor's top left
# corner, at its supply pins. Bosch draws one 100 nF at VDD (pin 10) and one at VDDIO (pin 1) in every
# connection diagram (BST-BMP581-DS004-13, figures 24 to 28); on this board both stood at pins 5 and 6
# (SDO and CSB, inputs tied to the supply), and the feed reached pins 10 and 1 first: 15 mm of 0.2 mm
# track from either capacitor to pin 10, a loop of about 25 mm2 round the package (revision 1.0 fed the
# capacitors first and had 5.3 mm). Now the feed comes down x 104.9 as before, C14's supply land hangs
# on it by a 0.5 mm stub at y 22.7, 0.8 mm above the corner where the feed turns to the two pins, and
# its ground land joins the ground run of pins 8 and 9 where that run starts, at 107.0 / 23.5: 3.6 mm
# of track to pin 10, 2.0 mm to pin 9, one 0.2 mm track into each land (pad balance). C13 stays at
# pins 5 and 6. Nothing changes inside the sensor's solder mask window or within 0.2 mm of it: the new
# ground link meets the run at y 23.5, where the joins of the stubs lie. All on the top layer; no via.
assert PLACEMENT["C14"] == (110.035, 24.3, 0), PLACEMENT["C14"]
PLACEMENT["C14"] = (105.865, 22.7, 0)          # its lands at x 105.4 (supply) and 106.33 (ground)
# The sensor's name stood where the capacitor is now (107.0 / 22.9): 1.5 mm further up, above the capacitor.
assert ("BMP581", 107.0, 22.9, 0.8) in SILK_LABELS
SILK_LABELS = tuple(lab for lab in SILK_LABELS if lab[0] != "BMP581") + (("BMP581", 107.0, 21.4, 0.8),)


def _regrouped(net, pad, pads=(), add=(), drop=()):
    """One hand-drawn group (its net and a pad it lists) with pads and tracks added and tracks dropped;
    every track to drop must be there."""
    global PREROUTED
    out, hit = [], 0
    for g in PREROUTED:
        if g["net"].lstrip("/") == net and pad in g["pads"]:
            hit += 1
            assert all(any(t[1] == d for t in g["tracks"]) for d in drop), (net, pad, drop)
            g = dict(g, pads=tuple(g["pads"]) + tuple(pads),
                     tracks=tuple(t for t in g["tracks"] if t[1] not in drop) + tuple(add))
        out.append(g)
    assert hit == 1, (net, pad, hit)
    PREROUTED = tuple(out)


_regrouped("+3V3_SENS", "U8.10", pads=("C14.1",), add=(
    (0.2, ((104.9, 22.7), (104.9, 23.5), (105.8, 23.5))),     # the feed's last piece, into the corner of the two pins' join
    (0.2, ((104.9, 22.7), (105.4, 22.7))),                    # and the capacitor on it
))
_regrouped("GND", "U8.9", drop=(((110.5, 23.5), (110.5, 24.3)),), add=(
    (0.2, ((106.33, 22.7), (106.8, 22.7), (107.0, 22.9), (107.0, 23.5))),
))


# --------------------------------------------------------------------------
# The USB input like Espressif's ESP32-C6-DevKitC-1 (2026-12-13, Norman, after a to-scale sheet:
# docs/research/usb-input-simple.md and docs/images/rev-2.0/usb-input-simple-proposal.png). The
# connector's VBUS is +5V itself: U10 with R23, R24 and C29, the damped capacitor C36 with R31, C33
# and TP23 are gone, and every part on +5V is rated 20 V or more. U1 is TI's TPD2E2U06 (no supply
# pin), U2 the TPS62932 with the Coilcraft XAL4020 as L1, C37 (100 nF at VIN), C38 (bootstrap) and
# C39 (soft start); the divider R3 / R4 is now 383 / 120 ohms. Everything here is drawn on top of the board
# of the morning of 2026-12-13 and replaces its groups and places in this corner.
# --------------------------------------------------------------------------
for _ref in ("U10", "R23", "R24", "C29", "C33", "C36", "R31", "TP23"):
    del PLACEMENT[_ref]
POWER_NETS = tuple(n for n in POWER_NETS if n not in ("VBUS", "/5V_DAMP"))
GROUND_OFF_POUR = tuple(r for r in GROUND_OFF_POUR if r not in ("R23", "C36"))
PLUS5_DAMP = ()
_GONE = {"U10", "R23", "R24", "C29", "C33", "C36", "R31", "TP23", "U2", "C1", "L1", "R3", "R4"}
_DROP_NETS = {"VBUS", "USB_EN", "USB_ILIM", "5V_DAMP", "Net-(U2-SW)", "Net-(U2-FB)"}
_dropped = [g for g in PREROUTED if g["net"].lstrip("/") in _DROP_NETS
            or any(pad.split(".")[0] in _GONE for pad in g["pads"])
            or (g["net"] == "+5V" and "U1.5" in g["pads"]) or tuple(g["pads"]) == ("C2.2",)]
assert len(_dropped) == 12, [(g["net"], g["pads"]) for g in _dropped]
PREROUTED = tuple(g for g in PREROUTED if not any(g is d for d in _dropped))
# PLUS5_FEED starts where the +5V group below turns down to it (it began at U10's output and had the
# branch into R31)
assert PLUS5_FEED[0]["tracks"][0][1][:3] == ((45.7, 27.5), (45.7, 29.7), (46.0, 30.0)), PLUS5_FEED
PLUS5_FEED = (dict(PLUS5_FEED[0], tracks=((0.4, PLUS5_FEED[0]["tracks"][0][1][2:]),)),)

# U1, TI's TPD2E2U06 in SC70-3 (DCK), where ST's SOT-23-6 stood, turned so that its two data pins face
# the module (pin 1 D-, pin 2 D+, both at y 20.1) and its ground pin the connector (32.5 / 22.3, on
# the ground via that served ST's ground pin). Each data line comes up from the connector and goes on
# to the module from the same land, as through ST's pins before.
PLACEMENT["U1"] = (32.5, 21.2, 270)
_regrouped("USB_DP", "U1.1", drop=(((30.8, 22.8), (30.8, 22.7), (31.2, 22.3), (31.55, 22.3)),),
           add=((0.2, ((30.8, 22.8), (31.85, 21.75), (31.85, 20.1))),))
_regrouped("USB_DN", "J1.A7", drop=(((33.45, 24.6), (33.45, 22.337)),),
           add=((0.2, ((33.45, 24.6), (33.45, 22.4), (33.15, 22.1), (33.15, 20.1))),))
_regrouped("USB_DP", "U1.6", drop=(((30.8, 21.3), (31.55, 20.55)), ((31.55, 20.4), (31.55, 22.3))),
           add=((0.2, ((30.8, 21.3), (30.8, 20.5), (31.2, 20.1), (31.85, 20.1))),))
_regrouped("USB_DN", "U4.13", drop=(((34.3, 20.9), (33.65, 20.25)), ((33.45, 20.4), (33.45, 22.3))),
           add=((0.2, ((34.3, 20.9), (33.5, 20.1), (33.15, 20.1))),))
_regrouped("GND", "U1.2", drop=(((32.5, 22.34), (32.5, 23.4)),), add=((0.4, ((32.5, 22.3), (32.5, 23.4))),))
PREROUTED = tuple(dict(g, pads=tuple({"U1.1": "U1.2", "U1.3": "U1.1", "U1.4": "U1.1", "U1.6": "U1.2", "U1.2": "U1.3"}
                                     .get(pad, pad) for pad in dict.fromkeys(
                                         {"U1.4": "U1.3", "U1.6": "U1.1"}.get(q, q) for q in g["pads"])))
                  for g in PREROUTED)
assert sum(pad.startswith("U1.") for g in PREROUTED for pad in g["pads"]) == 5

# The buck converter. U2 sits with its pins 0.5 mm apart on the 0.1 mm grid (rows at x 35.26 and
# 36.74): SW, BST, SS and FB down the left, GND, VIN, EN and RT down the right. L1 stands above with
# its switch land on SW's column; C38 left of the pins between SW and BST; C39 below it on SS; the
# divider R3 / R4 below the part on FB's column; C37 right of VIN, C1 below it. TI's layout guidelines
# (SLUSEA4D, 12.1): the 0.1 uF at VIN and GND as close as possible, the SW trace short, the BST
# capacitor close to BST and SW, the divider close to FB with its upper resistor on a separate VOUT
# trace, the SS capacitor close with short traces, at least 10 mil (0.25 mm) where TI asks it.
U2_AT = (36.0, 17.35)
PLACEMENT.update({
    "U2": (*U2_AT, 180),
    "L1": (35.26, 13.2, 90),        # its lands at y 12.015 (+3V3) and 14.385 (switch node)
    "C38": (34.1, 16.85, 90),       # bootstrap: lands at y 16.385 (SW) and 17.315 (BST)
    "C39": (33.635, 18.35, 180),    # soft start: lands at x 34.1 (SS) and 33.17 (ground)
    "R3": (34.735, 19.5, 0),        # lands at x 34.21 (+3V3) and 35.26 (FB)
    "R4": (36.685, 19.5, 0),        # lands at x 36.16 (FB) and 37.21 (ground)
    "C37": (37.9, 16.635, 90),      # 100 nF at VIN: lands at y 17.1 (+5V) and 16.17 (ground)
    "C1": (39.495, 18.7, 180),      # 22 uF at VIN: lands at x 40.4 (+5V) and 38.59 (ground)
    "C2": (34.355, 9.0, 180),       # output: its +3V3 land (35.26) under L1's +3V3 land
    "TP1": (32.6, 19.4, 0),         # at the 5 V track on the back, 7.6 mm from any other bare metal; until 2026-12-25 on the
                                    # via at 39.6 / 26.4, 1.3 mm from a grounded leg of J1, where a slipping probe shorts the source
})
# +3V3 from L1 to the branch that runs up to the display's supply (2026-12-13, Norman: the router fed that
# 0.4 mm branch through a 0.2 mm track under the coil, from the middle of L1's land, and ended the branch
# where R20's 0.2 mm began, a knob). 0.4 mm along the land's centre line out of its end, on a 45 degree
# line past the ground via at 38.2 / 11.5 to 38.6 / 12.9, on the grid, where the router joins the branch.
# On at 0.4 mm to 38.8 / 14.3, where the router's via takes +3V3 down to the boost inductor L2 (at 0.2 mm
# before, a neck in that supply); R20's pull-up leaves the via at 0.2 mm and enters its land from above at the centre, like the 0.2 mm track
# into its other land: equal copper on both lands of the 0402 against tombstoning.
L1_FEED = (dict(net="+3V3", tracks=((0.4, ((35.26, 12.015), (37.715, 12.015), (38.6, 12.9))),
                                     (0.4, ((38.6, 12.9), (38.6, 14.1), (38.8, 14.3))),
                                     (0.2, ((38.8, 14.3), (39.05, 14.55), (39.05, 15.0))))),)
del TP_LABELS["TP23"]
TP_LABELS["TP1"] = ("USB", "right")
TP_LABELS["TP12"] = ("BCK", "above", (-1.95, 0.0))  # clear C46's return via
TP_LABELS["TP4"] = ("GND", "right")
# One rule for all names (2026-12-25, Norman), three letters at most but for BOOT. BOOT and RST (was EN) are the words beside the two buttons. A supply is its voltage and an enable is EN, with the block's letter in front if it is not
# the whole board's (S sensors, D display, R radar): S3V was 3VS, D3V was 3VF. Every other line has its pin's name from the part's data
# sheet, with the block's letter where it could be taken for another block's: DRS, the display's reset, was RST; DSN, its switch current, was SNS. D1V, the panel's own 1.8 V, was VDD.
for _ref, _name in {"TP3": "S3V", "TP22": "DRS", "TP24": "D1V", "TP29": "DSN", "TP31": "D3V", "TP33": "RST"}.items():
    TP_LABELS[_ref] = (_name, *TP_LABELS[_ref][1:])
GROUND_OFF_POUR += ("R35", "R37", "R39", "R41", "R42", "C43", "C50")
POWER_NETS += ("/VBUS",)
# Protected input. Keep J1 contact feed and U2's local bypass loop, cut the
# old through path at TP1. TI RPW0010A centre strips face the two rails.
# 2026-12-24 (F111, F62), as TI's layout guidelines for U15 ask (SLVSFC9C 8.4.1): the output capacitor C44
# stands at the lower end of the OUT strip and the clamp D5 at its upper end (7 to 9 mm of track before); the
# limit resistor R42 and the slew parts R43 and C43 stand beside their pins, grounded at pin 8, all on the
# top layer (their nets ran round the chip on the bottom before); the supply is 0.6 to 0.7 mm wide, only the
# last 0.3 mm to each strip as narrow as the strip. TI's 0.1 uF or more between IN and GND is the pair C42/C46.
# 2026-12-25 (Norman, after a to-scale picture): the timer capacitor C50 takes R42's place beside pin 10. R42
# moves 1.8 mm to the right and stands upright, R22 beside it, so that only 4.7 mm of track hang on the ILM pin
# (TI: under 50 pF); C43 goes 0.16 mm down for the ILM track.
PLACEMENT.update({
    "U15": (41.75,24.65,0), "C42": (40.15,27.5,180), "C46": (40.15,29.7,0),
    "C43": (46.1,25.42,90), "C50": (44.25,23.67,0), "C44": (43.65,27.2,0), "D5": (44.1,20.75,90),
    "R34": (36.7,20.75,0), "R35": (38.8,20.75,0),
    "R36": (36.6,21.95,0), "R37": (38.8,21.95,0),
    "R38": (36.6,23.15,0), "R39": (38.8,23.15,0),
    "R40": (41.65,20.75,0), "R41": (41.65,21.95,0),
    "R44": (34.72,20.8,0),
    # Both pairs parallel to the edge. Nearest pads 1.775 mm (R46) and 1.90 mm (C45/C47).
    "R45": (43.925,29.45,0), "R46": (43.925,31.50,0),
    "C45": (48.20,31.50,0), "C47": (51.80,31.50,0),
    "R42": (46.0,23.35,90), "R22": (47.05,23.35,270), "R43": (44.3,25.55,0),
})
PREROUTED = PREROUTED + (
    dict(net="VBUS", pads=("J1.A4","J1.B9","J1.A9","J1.B4","TP1.1","U15.5","C42.1","R45.1","R46.1"),
         vias=((30.1,19.0),(39.6,26.4)), tracks=(
        (0.4, ((30.65,27.13),(30.65,24.75),(30.1,24.2),(30.1,19.0))),
        (0.4, ((30.1,19.0),(39.6,19.0),(40.9,20.3),(40.9,25.1),(39.6,26.4)), "bottom"),
        (0.4, ((32.6,19.0),(32.6,19.4)), "bottom"),             # TP1 beside it
        (0.6, ((35.45,27.13),(35.45,24.95),(35.8,24.6),(37.8,24.6),(39.6,26.4))),
        # Tap the direct pair beside the breaker.
        (0.7, ((39.6,26.4),(41.08,26.4),(41.3,26.4))),
        (0.6, ((41.08,26.4),(41.08,27.5))),
        (0.4, ((41.08,27.5),(41.08,28.0),(42.53,29.45),(42.95,29.45),(42.95,31.50))),
        (0.3, ((41.3,26.4),(41.5,26.2),(41.5,24.65))),)),
    dict(net="+5V", pads=("U15.6","C37.1","C1.1","U2.3","D5.1","C44.1","D6.1","TP32.1"),
         vias=((42.0,22.7),(42.7,17.1)), tracks=(
        (0.3, ((42.0,22.7),(42.0,26.2),(42.1,26.3))),           # through the OUT strip
        (0.5, ((42.1,26.3),(42.1,26.555),(42.745,27.2))),       # and into C44's land
        (0.5, ((42.0,22.7),(42.6,22.7),(42.915,22.385),(44.1,22.385))),   # D5 at the strip's upper end
        (0.4, ((42.745,27.2),(42.745,28.0),(43.045,28.3),(43.65,28.3),(44.9,28.3))),
        # Between R45 and C28 with 0.175 and 0.170 mm copper clearance.
        (0.4, ((44.9,28.3),(45.4,28.3),(45.75,28.65),(45.75,29.75),(46.0,30.0))),
        (0.4, ((42.0,22.7),(42.7,22.0),(42.7,17.1)), "bottom"),
        (0.6, ((42.1, 13.4), (42.1, 17.1))),
        (0.4, ((42.7, 17.1), (37.9, 17.1))),                     # through C37's land
        (0.3, ((37.9, 17.1), (36.74, 17.1))),                    # into VIN
        (0.4, ((40.4, 17.1), (40.4, 18.7))),                     # C1 on its branch
    )),
    dict(net="BUCK_SW", pads=("U2.5", "L1.1", "C38.2"), tracks=(
        # 0.5 mm from L1 into the pin's land (0.67 mm wide, from y 16.45), 0.3 mm on to its centre: the step
        # in width lies inside the land, and the 0.5 mm piece's end keeps 0.20 mm from pin 6
        (0.5, ((35.26, 14.385), (35.26, 16.5))),
        (0.3, ((35.26, 16.5), (35.26, 16.6))),
        (0.25, ((35.26, 16.6), (34.315, 16.6), (34.1, 16.385))),
    )),
    dict(net="BUCK_BST", pads=("U2.6", "C38.1"), tracks=((0.25, ((35.26, 17.1), (34.315, 17.1), (34.1, 17.315))),)),
    dict(net="BUCK_SS", pads=("U2.7", "C39.1"), tracks=((0.25, ((35.26, 17.6), (34.85, 17.6), (34.1, 18.35))),)),
    dict(net="BUCK_FB", pads=("U2.8", "R3.2", "R4.1"), tracks=((0.25, ((35.26, 18.1), (35.26, 19.5), (36.16, 19.5))),)),
    dict(net="+3V3", pads=("L1.2", "C2.1"), tracks=((0.6, ((35.26, 9.0), (35.26, 12.015))),)),
    # ground: pin 4 to C37 and its via, RT (pin 1) and R4 to C1 and its via, C2 to its via
    # A second via (37.2, 15.95) stands above the corner between pin 4 and C37 since 2026-12-24 (F06): with one,
    # the converter's ground pin hung on a single plated hole. 0.20 mm to BUCK_EN's track, 0.65 mm between the
    # holes, its hole 0.365 mm from pin 4's land (0.33 at y 16.0, under audit_pcb.py's 0.35). Above C37 or on
    # its other side (37.2 / 15.3, 38.5 / 15.6) a via would stand on BUCK_EN.
    dict(net="GND", pads=("U2.4", "C37.2"), vias=((37.9, 15.3), (37.2, 15.95)), tracks=(
        (0.3, ((36.74, 16.6), (37.17, 16.17), (37.2, 16.17), (37.9, 16.17), (37.9, 15.3))),
        (0.3, ((37.2, 16.17), (37.2, 15.95))))),
    # Preserve the existing USB-area stitch when rebuilding the C1 return.
    dict(net="GND", pads=(), vias=((28.5, 19.5),), tracks=()),
    # C1's second ground via (39.5, 17.8) lands on the bottom pour that pin 4's via (37.9, 15.3) uses.
    # The via at (39.5, 20.0) alone lands on the other bottom pour (EPD_BUSY and VBUS run between them),
    # which left the return from C1 to pin 4 54 mm long over six layer changes. TI SLUSEA4D, pin table,
    # GND: "The path to CIN must be as short as possible"; 12.1: input capacitors and ground wide and
    # short (review of 2026-12-18, finding LAY-B1).
    dict(net="GND", pads=("U2.1", "R4.2", "C1.2"), vias=((39.5, 20.0), (39.5, 17.8)), tracks=(
        (0.25, ((36.74, 18.1), (37.99, 18.1), (38.59, 18.7))),
        (0.25, ((37.21, 19.5), (37.79, 19.5), (38.59, 18.7))),
        (0.3, ((38.59, 18.7), (38.59, 19.4), (39.19, 20.0), (39.5, 20.0))),
        (0.3, ((38.59, 18.7), (38.59, 17.8), (39.5, 17.8))),
    )),
    dict(net="GND", pads=("C2.2",), vias=((32.4, 9.0),), tracks=((0.4, ((33.45, 9.0), (32.4, 9.0))),)),
)


# The LD2410S supply (Norman, 2026-12-14). Use U13's switch and layout rules above
# the fold, clear of both modules. U14.1 faces J6.8. Its 0.30 mm track widens at
# C41 to the existing 0.40 mm supply width, matching the J6.9 return. The diagonal
# passes to the left of that return's via. See docs/hardware/rev-2.0-sensor-supply.md.
PLACEMENT.update({
    "U14": (74.025, 5.35, 180),
    "C40": (72.0, 5.52, 90), "C41": (76.6, 7.08, 270),
    # Offset the pair by 0.35 mm to clear U14's pin-one triangle.
    "R32": (76.05, 4.525, 90), "R33": (77.15, 4.525, 90),
})
POWER_NETS += ("/RADAR_3V3",)
# C17's trunk first, to keep it in the panel feed (drawn by hand since 2026-12-24, C17_FEED), then
# directly from the buck to C40. Without a separate path, J5's feed also
# carries the LD2410S load and couples its steps to the panel.
TRUNKS += (("C17.1", "C2.1"), ("C2.1", "C40.1"))
GROUND_OFF_POUR += ("C40", "C41", "R32", "R33")
PREROUTED += (
    dict(net="ILIM_3V3", pads=("U14.2", "R32.1", "R33.1"), tracks=(
        (0.2, ((75.0, 5.35), (75.45, 5.35), (75.8, 5.0), (76.05, 5.0), (77.15, 5.0))),)),
    dict(net="GND", pads=("R32.2", "R33.2"), vias=((76.6, 3.1),), tracks=(
        (0.2, ((76.05, 4.05), (76.6, 4.05), (77.15, 4.05))),
        (0.2, ((76.6, 4.05), (76.6, 3.1))),)),
    dict(net="GND", pads=("U14.5", "U14.7", "C40.2"), vias=((74.025, 3.6), (71.0, 5.04)), tracks=(
        (0.5, ((74.025, 5.35), (74.025, 3.6))),
        (0.2, ((74.025, 5.35), (73.05, 5.35), (72.65, 5.35), (72.34, 5.04), (72.0, 5.04))),
        (0.3, ((72.0, 5.04), (71.0, 5.04))),)),
    # Escape the strip reserved for ground on top. Keep the enable on the back
    # and put the width change at C40, as at U13. The router joins the free ends.
    dict(net="SENS_EN", pads=("U14.4",), vias=((72.4, 3.5),), tracks=(
        (0.2, ((73.05, 4.7), (72.75, 4.7), (72.4, 4.35), (72.4, 3.5))),
        (0.2, ((72.4, 3.5), (71.0, 3.5)), "bottom"))),
    dict(net="+3V3", pads=("U14.6", "C40.1"), tracks=(
        (0.4, ((70.5, 6.0), (72.0, 6.0))),
        (0.3, ((72.0, 6.0), (73.05, 6.0))),)),
    dict(net="RADAR_3V3", pads=("U14.1", "C41.1", "J6.8"), tracks=(
        (0.3, ((75.0, 6.0), (75.5, 6.0), (76.1, 6.6), (76.6, 6.6))),
        (0.4, ((76.6, 6.6), (79.5, 6.6), (91.68, 18.78), (96.46, 18.78))),)),
    dict(net="GND", pads=("C41.2",), vias=((76.6, 8.6),),
         tracks=((0.4, ((76.6, 7.56), (76.6, 8.6))),)),
)


# Open the two fixed display spans across the input dividers.
def input_escape(group):
    net = group["net"]
    if net == "USB_DN" and "U4.13" in group["pads"]:
        # Land directly on the ESD diode trace below U1.1, clear of R44.
        return (dict(net=net, pads=group["pads"], vias=(group["vias"][0], (33.15,21.15)),
                     tracks=(group["tracks"][0],
                             (0.2, (group["vias"][0],(26.83,20.5),(32.5,20.5),(33.15,21.15)), "bottom"),
                             (0.2, ((33.15,21.15),(33.15,20.1))))),)
    if net == "CC2":
        return (dict(net=net, pads=group["pads"], vias=((35.5,22.5),(29.4,21.6)), tracks=(
            (0.2, ((34.8,27.13),(34.8,23.11),(35.19,23.11),(35.5,22.8),(35.5,22.5))),
            (0.2, ((35.5,22.5),(35.0,22.0),(29.8,22.0),(29.4,21.6)), "bottom"),
            group["tracks"][2])),)
    if net not in ("EPD_RST", "EPD_BUSY"):
        return (group,)
    t, v, pads = group["tracks"], group["vias"], group["pads"]
    right = t[3:]
    if net == "EPD_RST":
        right = ((0.2, ((42.7,18.9),(52.5,18.9))),) + right
    return (dict(net=net, pads=pads[:-2], vias=v[:1], tracks=(t[0], (0.2,t[1][1][:-1],"bottom"))),
            dict(net=net, pads=pads[-2:], vias=v[2:], tracks=right))


PREROUTED = tuple(g for old in PREROUTED for g in input_escape(old))


# The frames of the two buttons to ground (2026-12-25, Norman: "let's fix it"). The router's four vias stood 0.4 mm
# below the lands, under the switches' bodies; Alps: "do not design a throughhole under and around the switch" (KRT-701
# p. 5). Now each frame land has its via outside the courtyard: one left of BOOT, one right of RESET, two between them.
PREROUTED += tuple(
    dict(net="GND", pads=(pad,), vias=((via, 1.5),), tracks=((0.4, ((land, 0.9), (land, 1.3), (bend, 1.5), (via, 1.5))),))
    for pad, land, bend, via in (("SW2.SH", 26.15, 25.95, 24.7), ("SW2.SH", 29.85, 30.05, 31.4),
                                 ("SW1.SH", 34.15, 33.95, 32.6), ("SW1.SH", 37.85, 38.05, 39.3)))
PREROUTED += (
    dict(net="IN_LIM", pads=("U15.9","R42.1","R22.2"), tracks=(
        (0.2, ((42.65,24.425),(43.0,24.425),(43.2,24.225),(45.6,24.225),(46.0,23.825),(47.05,23.825))),)),
    dict(net="IN_TIMER", pads=("U15.10","C50.1"), tracks=(
        (0.2, ((42.65,23.95),(42.93,23.95),(43.21,23.67),(43.775,23.67))),)),
    dict(net="GND", pads=("C50.2","R42.2"), vias=((45.3,22.6),), tracks=(
        (0.2, ((44.725,23.67),(45.3,23.095),(45.3,22.6))),
        (0.2, ((45.3,22.6),(45.725,22.6),(46.0,22.875))),)),
    # INPUT_SENSE (2026-12-25): R22 to IO2, 56 mm with four vias. On the bottom between the 5 V parts and the
    # display's lines, on top under D6 across the display's EPD_DC line on the bottom, on the bottom again
    # behind the module, 2 mm clear of the antenna's keep-out, and up beside pin 27. No current flows in it.
    dict(net="BOARD_ID", pads=("R22.1","U4.27","TP34.1"), vias=((45.8,18.2),(44.4,10.8),(39.3,10.8),(9.06,9.7)), tracks=(
        (0.2, ((47.05,22.875),(47.05,19.45),(45.8,18.2))),
        (0.2, ((45.8,18.2),(44.4,16.8),(44.4,10.8)), "bottom"),
        (0.2, ((44.4,10.8),(39.3,10.8))),
        (0.2, ((39.3,10.8),(29.2,10.8),(26.6,13.4),(11.7,13.4),(9.06,10.76),(9.06,9.7)), "bottom"),
        (0.2, ((9.06,9.7),(9.06,8.25))),)),
    # Pin 8 to its via; the slew capacitor's ground comes back to it on its own track.
    dict(net="GND", pads=("U15.8","C43.2"), vias=((43.5,24.8),), tracks=(     # clear of TP4's ring
        (0.2, ((42.65,24.875),(43.425,24.875),(43.5,24.8))),
        (0.2, ((43.5,24.8),(45.95,24.8),(46.1,24.95))),)),
    dict(net="IN_SLEW", pads=("U15.7","R43.1"), tracks=(
        (0.2, ((42.65,25.35),(43.2,25.35),(43.4,25.55),(43.825,25.55))),)),
    dict(net="GND", pads=("C44.2",), vias=((45.5,26.8),(45.5,27.6)), tracks=(
        (0.3, ((44.555,27.2),(45.5,27.2),(45.5,26.8))),
        (0.3, ((45.5,27.2),(45.5,27.6))),)),
    dict(net="GND", pads=("D5.2",), vias=((43.7,18.1),(44.5,18.1)), tracks=(
        (0.3, ((44.1,19.115),(44.1,18.1),(43.7,18.1))),
        (0.3, ((44.1,18.1),(44.5,18.1))),)),
    dict(net="GND", pads=("R41.2",), vias=((43.5,21.0),), tracks=(
        (0.2, ((42.125,21.95),(43.075,21.0),(43.5,21.0))),)),
    dict(net="IN_UV", pads=("R34.2","R35.1","U15.1"), tracks=(
        (0.2, ((37.2,20.75),(38.3,20.75),(38.9,21.35),(40.25,21.35),(40.6,21.7),(40.6,23.7),(40.85,23.95))),)),
    dict(net="IN_OV", pads=("R36.2","R37.1","U15.2"), tracks=(
        (0.2, ((37.075,21.95),(38.325,21.95),(38.925,22.55),(39.85,22.55),(40.1,22.8),(40.1,24.075),(40.45,24.425),(40.85,24.425))),)),
    dict(net="PG_SENSE", pads=("R38.2","R39.1","U15.4"), tracks=(
        (0.2, ((37.1,23.15),(38.3,23.15),(38.3,24.2),(39.45,25.35),(40.85,25.35))),)),
    dict(net="UV_MID", pads=("R44.2","R34.1"), tracks=(
        (0.2, ((35.22,20.8),(36.15,20.8),(36.2,20.75))),)),
    dict(net="VBUS", pads=("R44.1","R36.1"), vias=((35.43,21.55),), tracks=(
        (0.2, ((34.22,20.8),(34.22,21.05),(34.72,21.55),(35.43,21.55),(35.725,21.55),(36.125,21.95))),
        (0.2, ((35.43,21.55),(37.0,19.98),(37.0,19.0)), "bottom"))),
    dict(net="IN_PAIR", pads=("C42.2","C46.1"), tracks=(
        (0.4, ((39.22,27.5),(39.22,29.7))),)),
    dict(net="USB_DAMP", pads=("R45.2","R46.2","C45.1"), tracks=(
        (0.4, ((44.9,29.45),(44.9,31.50),(47.27,31.5))),)),
    dict(net="DAMP_PAIR", pads=("C45.2","C47.1"), tracks=(
        (0.4, ((49.13,31.5),(50.87,31.5))),)),
    # 2026-12-25 (Norman, after a to-scale picture): the via at 40.15 / 28.3 is the short way back to U15's pin 8,
    # about 11 mm instead of 24. The other one ends in a strip of bottom ground closed in by the island's lines.
    dict(net="GND", pads=("C46.2",), vias=((41.99,30.36),(40.15,28.3)), tracks=(
        (0.4, ((41.08,29.7),(41.33,29.7),(41.99,30.36))),
        (0.4, ((41.08,29.7),(40.15,28.77),(40.15,28.3))),)),
    # Reserve the former stitching via as the dedicated return beside C47.
    dict(net="GND", pads=("C47.2",), vias=((53.7,31.5),), tracks=(
        (0.4, ((52.73,31.5),(53.7,31.5))),)),
)


PREROUTED += (
    dict(net="SLEW_CAP", pads=("R43.2","C43.1"), tracks=(
        (0.2, ((44.775,25.55),(45.76,25.55),(46.1,25.89))),)),
    dict(net="BUCK_EN", pads=("U15.3","R41.1","R40.2","U2.2","TP38.1"),
         vias=((39.7,24.7),(40.2,20.7),(39.6,16.4),(41.4,18.2)), tracks=(
        # Route EN out between the regulator pad rows, then behind the input capacitors.
        (0.2, ((36.74,17.6),(36.1,17.6),(36.0,17.5),(36.0,16.3),(37.6,14.7),
               (38.2,14.7),(38.5,15.0),(38.5,15.6),(39.3,16.4),(39.6,16.4))),
        (0.2, ((39.6,16.4),(41.4,18.2)), "bottom"),
        (0.2, ((39.6,16.4),PG_PAD), "bottom"),
        (0.2, ((41.4,18.2),(42.125,18.925),(42.125,20.75),(42.125,21.0),(41.175,21.95))),
        (0.2, ((39.7,24.7),(40.0,24.4),(40.0,23.5),(39.3,22.8),(39.3,21.6),(40.2,20.7)), "bottom"),
        (0.2, ((40.2,20.7),(41.175,21.675),(41.175,21.95))),
        (0.2, ((40.85,24.875),(39.875,24.875),(39.7,24.7))),)),
    dict(net="GND", pads=("R37.2",), vias=((40.0,21.95),), tracks=((0.2, ((39.275,21.95),(40.0,21.95))),)),
    dict(net="GND", pads=("R39.2",), vias=((39.3,23.95),), tracks=((0.2, ((39.3,23.15),(39.3,23.95))),)),
    dict(net="+5V", pads=("R38.1",), vias=((36.6,23.82),(43.65,27.9)), tracks=(
        (0.2, ((36.1,23.15),(36.1,23.32),(36.6,23.82))),
        # 0.8 mm higher since 2026-12-25: the ground from C46's upper via passes below it and round its via.
        (0.2, ((36.6,23.82),(36.6,25.1),(38.9,27.4),(43.15,27.4),(43.65,27.9)), "bottom"),
        (0.4, ((43.65,27.9),(43.65,28.3))))),
)


# Recovery trial, docs/research/rev-2.0-recovery.md. Keep the supervisor's
# supply bypass local and the diode on the protected side of the breaker.
PLACEMENT.update({"D6": (42.1, 11.2, 0), "U16": (30.6, 6.65, 0), "C7": (31.08, 9.2, 0)})
PLACEMENT["R47"] = (112.3, 24.55, 0)  # 1.15 mm above R25, approved 2026-12-16
PREROUTED += (
    dict(net="+3V3", pads=("U16.3", "C7.1"), tracks=(
        (0.2, ((30.6, 7.7), (30.6, 9.2), (28.6, 11.2), (28.6, 13.3),
               (28.3, 13.6), (27.4, 13.6))),)),
    dict(net="GND", pads=("C7.2", "U16.1"), tracks=(
        (0.2, ((31.56, 9.2), (32.2, 9.2), (32.4, 9.0))),
        (0.2, ((31.55, 5.6), (31.55, 6.65), (32.4, 7.5), (32.4, 9.0))))),
    dict(net="+3V3", pads=("D6.2",), tracks=((0.6, ((42.1, 9.0), (42.1, 7.32))),)),
)


def P(x, y):
    return VECTOR2I(FromMM(ORIGIN[0] + x), FromMM(ORIGIN[1] + y))


def edge(board, pts, closed=True):
    pts = list(pts) + ([pts[0]] if closed else [])
    for a, b in zip(pts, pts[1:]):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a))
        s.SetEnd(P(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(FromMM(0.1))
        board.Add(s)


def rounded_edge(board, pts, radii, closed=False):
    """edge() with an arc of the given radius (0: a sharp corner) at every point."""
    pts, n = list(pts), len(pts)
    start, end = {}, {}
    for i, r in enumerate(radii):
        (px, py), (x, y), (qx, qy) = pts[i - 1], pts[i], pts[(i + 1) % n]
        if not r or (not closed and i in (0, n - 1)):
            start[i] = end[i] = (x, y)
            continue
        a, b = math.hypot(px - x, py - y), math.hypot(qx - x, qy - y)
        ux, uy, vx, vy = (px - x) / a, (py - y) / a, (qx - x) / b, (qy - y) / b      # square corners only
        assert abs(ux * vx + uy * vy) < 1e-9 and min(a, b) >= r
        k = r * (1 - math.sqrt(0.5))
        start[i], end[i] = (x + r * ux, y + r * uy), (x + r * vx, y + r * vy)
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(*start[i]), P(x + k * (ux + vx), y + k * (uy + vy)), P(*end[i]))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(FromMM(0.1))
        board.Add(s)
    for i in range(n if closed else n - 1):
        a, b = end[i], start[(i + 1) % n]
        if math.dist(a, b) > 1e-6:
            edge(board, [a, b], closed=False)


def notched_left_edge(board):
    """The left edge from the lower left corner up to the upper left one, round ANTENNA_NOTCH."""
    x0, y0, x1, y1 = ANTENNA_NOTCH
    r = ANTENNA_NOTCH_R
    k = r * (1 - math.sqrt(0.5))          # how far an arc's middle stays inside its corner
    edge(board, [(0, H), (x0, y1), (x1 - r, y1)], closed=False)
    edge(board, [(x1, y1 - r), (x1, y0 + r)], closed=False)
    edge(board, [(x1 - r, y0), (x0, y0), (0, 0)], closed=False)
    for a, b, c in (((x1 - r, y1), (x1 - k, y1 - k), (x1, y1 - r)), ((x1, y0 + r), (x1 - k, y0 + k), (x1 - r, y0))):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(*a), P(*b), P(*c))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(FromMM(0.1))
        board.Add(s)


def load_footprint(lib_id):
    lib, name = lib_id.split(":", 1)
    folder = PROJECT_FOOTPRINTS.get(lib, KICAD_FOOTPRINTS / f"{lib}.pretty")
    fp = pcbnew.FootprintLoad(str(folder), name)
    if fp is None:
        raise SystemExit(f"footprint {lib_id} not found in {folder}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    if name in PROJECT_MODELS:
        model = pcbnew.FP_3DMODEL()
        model.m_Filename = "${KIPRJMOD}/lib/climasense.3dshapes/" + PROJECT_MODELS[name] + ".wrl"
        fp.Models().clear()
        fp.Add3DModel(model)
    return fp


def add_fpc_tail(board):
    """The panel's FPC tail, for the 3D view only (gen_models.py draws its path): a board-only
    footprint without pads on the component side above the glass edge. It changes nothing for the
    router, so it can also be added to an already routed board (see the end of main)."""
    tail = pcbnew.FOOTPRINT(board)
    tail.SetReference("PNL2")
    tail.SetValue("FPC tail")
    tail.Reference().SetVisible(False)
    tail.Value().SetVisible(False)
    tail.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    model = pcbnew.FP_3DMODEL()
    model.m_Filename = "${KIPRJMOD}/lib/climasense.3dshapes/GDEY0213B74_FPC_tail.wrl"
    tail.Add3DModel(model)
    tail.SetPosition(P(PANEL[2], PANEL_TAIL_Y))
    board.Add(tail)


LABEL_BOXES = []      # the letters of every silkscreen label drawn, as KiCad draws them (mm, board frame)


def text_box(label):
    """Box round the letters of a PCB_TEXT as KiCad draws them (strokes included), in board mm."""
    bb = label.GetEffectiveTextShape().BBox()
    return (pcbnew.ToMM(bb.GetLeft()) - ORIGIN[0], pcbnew.ToMM(bb.GetTop()) - ORIGIN[1],
            pcbnew.ToMM(bb.GetRight()) - ORIGIN[0], pcbnew.ToMM(bb.GetBottom()) - ORIGIN[1])


def test_pad_ring(board, ref):
    """Centre and outer silk radius after clear_silk, in board mm."""
    fp = board.FindFootprintByReference(ref)
    cx, cy = (pcbnew.ToMM(v) - o for v, o in ((fp.GetPosition().x, ORIGIN[0]), (fp.GetPosition().y, ORIGIN[1])))
    ring = max(pcbnew.ToMM(g.GetRadius()) + pcbnew.ToMM(g.GetWidth()) / 2 for g in fp.GraphicalItems()
               if g.GetClass() == "PCB_SHAPE" and g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)
               and g.GetShape() == pcbnew.SHAPE_T_CIRCLE)
    return cx, cy, ring


def pad_label_position(board, ref, label, side):
    """Move `label` beside test pad `ref`: TP_LABEL_GAP between the pad's silkscreen circle and the
    nearest edge of the letters, the letters centred on the pad across that direction."""
    cx, cy, ring = test_pad_ring(board, ref)
    label.SetPosition(P(cx, cy))
    x0, y0, x1, y1 = text_box(label)
    reach = ring + TP_LABEL_GAP
    dx, dy = cx - (x0 + x1) / 2, cy - (y0 + y1) / 2              # centre the letters on the pad first
    if side == "right":
        dx = cx + reach - x0
    elif side == "left":
        dx = cx - reach - x1
    elif side == "below":
        dy = cy + reach - y0
    else:
        dy = cy - reach - y1
    label.SetPosition(P(cx + dx, cy + dy))


SILK_MASK = {pcbnew.F_SilkS: pcbnew.F_Mask, pcbnew.B_SilkS: pcbnew.B_Mask}
_ARC_ERR = FromMM(0.001)      # how finely round shapes are cut into straight pieces for clear_silk


def _mask_openings(board, mask):
    """Every solder mask opening on one side: the pads' (with their mask margin) and anything drawn
    on the mask layer, as (polygon set, bounding box)."""
    cu = pcbnew.F_Cu if mask == pcbnew.F_Mask else pcbnew.B_Cu
    out = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.IsOnLayer(mask):
                ps = pcbnew.SHAPE_POLY_SET()
                pad.TransformShapeToPolygon(ps, cu, pad.GetSolderMaskExpansion(mask), _ARC_ERR,
                                            pcbnew.ERROR_OUTSIDE)
                out.append((ps, ps.BBox()))
        for g in fp.GraphicalItems():
            if g.GetLayer() == mask:
                ps = pcbnew.SHAPE_POLY_SET()
                g.TransformShapeToPolygon(ps, mask, 0, _ARC_ERR, pcbnew.ERROR_OUTSIDE)
                out.append((ps, ps.BBox()))
    for g in board.GetDrawings():
        if g.GetLayer() == mask:
            ps = pcbnew.SHAPE_POLY_SET()
            g.TransformShapeToPolygon(ps, mask, 0, _ARC_ERR, pcbnew.ERROR_OUTSIDE)
            out.append((ps, ps.BBox()))
    return out


def _poly_points(ps):
    for o in range(ps.OutlineCount()):
        for chain in [ps.Outline(o)] + [ps.Hole(o, h) for h in range(ps.HoleCount(o))]:
            pts = [chain.CPoint(i) for i in range(chain.PointCount())]
            yield [(p.x, p.y) for p in pts]


def _seg_point(p, a, b):
    """Nearest point to p on segment a-b (all in nm)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return a[0] + t * dx, a[1] + t * dy


def _nearest_pair(pa, pb):
    """(distance, point on a, point on b) between the outlines of two polygon sets that do not
    overlap, in nm."""
    best = (math.inf, None, None)
    for src, dst, flip in ((pa, pb, False), (pb, pa, True)):
        chains = list(_poly_points(dst))
        for chain in _poly_points(src):
            for p in chain:
                for other in chains:
                    for i in range(len(other)):
                        q = _seg_point(p, other[i - 1], other[i])
                        d = math.hypot(p[0] - q[0], p[1] - q[1])
                        if d < best[0]:
                            best = (d, q, p) if flip else (d, p, q)
    return best


def _overlaps(pa, pb):
    both = pcbnew.SHAPE_POLY_SET(pa)
    both.BooleanIntersection(pb)
    return both.OutlineCount() > 0


def _clip_segment(a, b, keepouts):
    """The pieces (t0, t1) of segment a-b whose points all lie outside every keep-out polygon set."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(2, int(length / FromMM(0.002)) + 2)

    def bad(t):
        p = VECTOR2I(int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t)))
        return any(k.Contains(p) for k in keepouts)

    def edge(t_good, t_bad):          # the last good point between a good and a bad one
        for _ in range(24):
            mid = (t_good + t_bad) / 2
            if bad(mid):
                t_bad = mid
            else:
                t_good = mid
        return t_good

    ts = [i / (n - 1) for i in range(n)]
    flags = [bad(t) for t in ts]
    pieces, start = [], None
    for i, (t, is_bad) in enumerate(zip(ts, flags)):
        if not is_bad and start is None:
            start = t if i == 0 else edge(t, ts[i - 1])
        elif is_bad and start is not None:
            pieces.append((start, edge(ts[i - 1], t)))
            start = None
    if start is not None:
        pieces.append((start, 1.0))
    return pieces


def clear_silk(board):
    """Keep every footprint's silkscreen SILK_TO_PAD from the solder mask openings on its side
    (JLCPCB's "Pad to Silkscreen"): an outline's lines are cut back, a ring round a pad is drawn
    wider, a mark (a filled polygon) is moved off; then the outlines in SILK_YIELDS give way to their
    neighbours' by KiCad's silkscreen clearance. Returns what it changed, one line per item."""
    report = []
    margin = 2 * _ARC_ERR                     # the cut-up round shapes lie up to _ARC_ERR inside
    openings = {silk: _mask_openings(board, mask) for silk, mask in SILK_MASK.items()}
    gap = FromMM(SILK_TO_PAD)

    def near(bbox, items, reach):
        box = pcbnew.BOX2I(bbox.GetOrigin(), bbox.GetSize())
        box.Inflate(reach)
        return [ps for ps, pb in items if box.Intersects(pb)]

    def keepouts(shape, polys, clearance):
        out = []
        for ps in polys:
            k = pcbnew.SHAPE_POLY_SET(ps)
            k.Inflate(clearance + shape.GetWidth() // 2 + margin, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, _ARC_ERR)
            out.append(k)
        return out

    def cut(fp, g, polys, clearance, why):
        a, b = (g.GetStart().x, g.GetStart().y), (g.GetEnd().x, g.GetEnd().y)
        pieces = _clip_segment(a, b, keepouts(g, polys, clearance))
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        pieces = [(t0, t1) for t0, t1 in pieces if (t1 - t0) * length >= g.GetWidth()]
        if pieces == [(0.0, 1.0)]:
            return
        at = lambda t: VECTOR2I(int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t)))
        mm = lambda p: f"({pcbnew.ToMM(p.x) - ORIGIN[0]:.2f}, {pcbnew.ToMM(p.y) - ORIGIN[1]:.2f})"
        was = f"{mm(at(0))}-{mm(at(1))}"
        if not pieces:
            fp.Remove(g)
            report.append(f"{fp.GetReference()}: line {was} left out ({why})")
            return
        for i, (t0, t1) in enumerate(pieces):
            piece = g if i == 0 else g.Duplicate()
            piece.SetStart(at(t0))
            piece.SetEnd(at(t1))
            if i:
                fp.Add(piece)
        report.append(f"{fp.GetReference()}: line {was} cut to "
                      + ", ".join(f"{mm(at(t0))}-{mm(at(t1))}" for t0, t1 in pieces) + f" ({why})")

    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for g in list(fp.GraphicalItems()):
            if g.GetClass() != "PCB_SHAPE" or g.GetLayer() not in SILK_MASK:
                continue
            polys = near(g.GetBoundingBox(), openings[g.GetLayer()], gap + g.GetWidth())
            if not polys:
                continue
            shape = g.GetShape()
            if shape == pcbnew.SHAPE_T_SEGMENT:
                cut(fp, g, polys, gap, "pad")
                continue
            body = pcbnew.SHAPE_POLY_SET()
            g.TransformShapeToPolygon(body, g.GetLayer(), 0, _ARC_ERR, pcbnew.ERROR_OUTSIDE)
            if shape == pcbnew.SHAPE_T_CIRCLE:
                centre = g.GetCenter()
                inside = [ps for ps in polys if ps.Contains(centre)]
                if len(inside) != 1:
                    raise SystemExit(f"clear_silk: {ref}'s silkscreen circle is not round one pad")
                reach = max(math.hypot(x - centre.x, y - centre.y) for chain in _poly_points(inside[0]) for x, y in chain)
                need = int(math.ceil(reach + gap + g.GetWidth() / 2 + margin))
                if g.GetRadius() < need:
                    report.append(f"{ref}: ring radius {pcbnew.ToMM(g.GetRadius()):.3f} -> {pcbnew.ToMM(need):.3f} mm")
                    g.SetEnd(centre + VECTOR2I(need, 0))
                others = [ps for ps in polys if ps is not inside[0]]
                ring = pcbnew.SHAPE_POLY_SET()
                g.TransformShapeToPolygon(ring, g.GetLayer(), 0, _ARC_ERR, pcbnew.ERROR_OUTSIDE)
                if any(_overlaps(ring, ps) or _nearest_pair(ring, ps)[0] < gap for ps in others):
                    raise SystemExit(f"clear_silk: {ref}'s silkscreen ring comes too near another pad")
                continue
            if shape != pcbnew.SHAPE_T_POLY:
                raise SystemExit(f"clear_silk: {ref} has a silkscreen {g.GetShapeStr()} near a pad; teach clear_silk to keep it off")
            for _ in range(5):        # a mark: move it straight away from the nearest opening
                worst = min((_nearest_pair(body, ps) for ps in polys), key=lambda r: r[0])
                if any(_overlaps(body, ps) for ps in polys):
                    raise SystemExit(f"clear_silk: {ref}'s silkscreen mark lies on a pad")
                if worst[0] >= gap:
                    break
                d, p, q = worst
                step = gap - d + margin
                move = VECTOR2I(int(round((p[0] - q[0]) / d * step)), int(round((p[1] - q[1]) / d * step)))
                g.Move(move)
                body.Move(move)
                report.append(f"{ref}: mark moved {pcbnew.ToMM(move.x):+.3f}, {pcbnew.ToMM(move.y):+.3f} mm")
            else:
                raise SystemExit(f"clear_silk: {ref}'s silkscreen mark could not be moved off its pads")

    # an outline that gives way to a neighbour's: its lines keep KiCad's silkscreen clearance from those
    for ref, others in SILK_YIELDS.items():
        fp = board.FindFootprintByReference(ref)
        theirs = []
        for other in others:
            for g in board.FindFootprintByReference(other).GraphicalItems():
                if g.GetClass() == "PCB_SHAPE" and g.GetLayer() in SILK_MASK:
                    ps = pcbnew.SHAPE_POLY_SET()
                    g.TransformShapeToPolygon(ps, g.GetLayer(), 0, _ARC_ERR, pcbnew.ERROR_OUTSIDE)
                    theirs.append((g.GetLayer(), ps))
        for g in list(fp.GraphicalItems()):
            if g.GetClass() == "PCB_SHAPE" and g.GetLayer() in SILK_MASK and g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                cut(fp, g, [ps for layer, ps in theirs if layer == g.GetLayer()],
                    board.GetDesignSettings().m_SilkClearance, "gives way to " + ", ".join(others))
    return report


def clip_silk_to_board(board):
    """Cut the footprints' silkscreen lines SILK_TO_EDGE inside the board's outline (2026-12-24, F17): J1's
    library outline follows the shell past the edge, where nothing can be printed. Lines only: no arc, ring or
    mark comes near the edge, and one that does stops the build. Returns one line per change."""
    report = []
    inset = lambda g: FromMM(SILK_TO_EDGE) + g.GetWidth() // 2
    for fp in board.GetFootprints():
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() not in SILK_MASK or not isinstance(g, pcbnew.PCB_SHAPE):
                continue
            x0, y0, x1, y1 = (P(0, 0).x + inset(g), P(0, 0).y + inset(g), P(W, H).x - inset(g), P(W, H).y - inset(g))
            box = g.GetBoundingBox()
            half = g.GetWidth() // 2
            if (box.GetLeft() + half >= x0 and box.GetTop() + half >= y0
                    and box.GetRight() - half <= x1 and box.GetBottom() - half <= y1):
                continue
            if g.GetShape() != pcbnew.SHAPE_T_SEGMENT:
                raise SystemExit(f"clip_silk_to_board: {fp.GetReference()} has a silkscreen shape at the board edge that is no line")
            a, b = g.GetStart(), g.GetEnd()
            t0, t1 = 0.0, 1.0                                 # Liang-Barsky against the inset rectangle
            for p, q in ((a.x - b.x, a.x - x0), (b.x - a.x, x1 - a.x), (a.y - b.y, a.y - y0), (b.y - a.y, y1 - a.y)):
                if p == 0:
                    if q < 0:
                        t0, t1 = 1.0, 0.0
                elif p < 0:
                    t0 = max(t0, q / p)
                else:
                    t1 = min(t1, q / p)
            at = lambda t: VECTOR2I(int(round(a.x + (b.x - a.x) * t)), int(round(a.y + (b.y - a.y) * t)))
            mm = lambda p: f"({pcbnew.ToMM(p.x) - ORIGIN[0]:.2f}, {pcbnew.ToMM(p.y) - ORIGIN[1]:.2f})"
            was = f"{mm(a)}-{mm(b)}"
            if (t1 - t0) * math.hypot(b.x - a.x, b.y - a.y) < g.GetWidth():
                fp.Remove(g)
                report.append(f"{fp.GetReference()}: line {was} left out (outside the board)")
                continue
            start, end = at(t0), at(t1)
            g.SetStart(start)
            g.SetEnd(end)
            report.append(f"{fp.GetReference()}: line {was} cut to {mm(start)}-{mm(end)} (board edge)")
    return report


def clear_silk_vias(board_file):
    """Keep the silkscreen off the vias (review and fix of 2026-12-14, L8): `AGENTS.md` asks for
    silkscreen to be checked against vias by hand, because KiCad does not report a mark on a covered
    via; the blind layout review counted 26 outline lines and marks printed over vias and one label.
    "Off" means at least KiCad's silkscreen clearance from the via's copper.
    Runs on the filled board, after the stitching and patch vias are placed: an outline line of a
    footprint from KiCad's libraries is cut back to KiCad's silkscreen clearance (m_SilkClearance)
    from the via's copper; a piece shorter than its own width is left out, as in clear_silk. The
    project's own footprints (library `climasense`) are left as they are and listed: a change to
    their board copy makes KiCad report the footprint as differing from its library (it did so for
    J6 until 2026-12-10), and their library cannot know where the vias of one board lie. A label or
    another silkscreen shape on a via stops the run: those are placed by hand. Returns (what it
    changed, what it left), one line per item."""
    board = pcbnew.LoadBoard(str(board_file))
    clearance = board.GetDesignSettings().m_SilkClearance
    margin = 2 * _ARC_ERR
    vias = []
    for v in board.GetTracks():
        if v.GetClass() == "PCB_VIA":
            ps = pcbnew.SHAPE_POLY_SET()
            v.TransformShapeToPolygon(ps, pcbnew.F_Cu, 0, _ARC_ERR, pcbnew.ERROR_OUTSIDE)
            vias.append((v, ps))
    box = lambda ps: ps.BBox()
    vboxes = [box(ps) for v, ps in vias]
    report, left = [], []
    mm = lambda p: f"({pcbnew.ToMM(p.x) - ORIGIN[0]:.2f}, {pcbnew.ToMM(p.y) - ORIGIN[1]:.2f})"
    items = [(None, d) for d in board.GetDrawings()]
    items += [(fp, g) for fp in board.GetFootprints() for g in list(fp.GraphicalItems())]
    for fp, g in items:
        if g.GetLayer() not in SILK_MASK:
            continue
        body = pcbnew.SHAPE_POLY_SET()
        if g.GetClass() in ("PCB_TEXT", "PCB_FIELD"):
            g.TransformTextToPolySet(body, 0, _ARC_ERR, pcbnew.ERROR_OUTSIDE)
        else:
            g.TransformShapeToPolygon(body, g.GetLayer(), 0, _ARC_ERR, pcbnew.ERROR_OUTSIDE)
        # on a via or nearer to its copper than KiCad's silkscreen clearance (the red team of round 3 found
        # lines 0.035 and 0.085 mm from a via that only an overlap test let through)
        bb = box(body)
        bb.Inflate(clearance + FromMM(0.5))   # wider than any line it may cut against
        near = [(v, ps) for (v, ps), vb in zip(vias, vboxes) if bb.Intersects(vb)]
        hit = [v for v, ps in near if _overlaps(body, ps) or _nearest_pair(body, ps)[0] < clearance - margin]
        if not hit:
            continue
        name = g.GetText() if g.GetClass() in ("PCB_TEXT", "PCB_FIELD") else g.GetShapeStr()
        if fp is not None and str(fp.GetFPID().GetLibNickname()) == "climasense":
            left.append(f"{fp.GetReference()}: {name} on the via(s) at "
                        + ", ".join(mm(v.GetPosition()) for v in hit) + " (the project's own footprint: left)")
            continue
        if fp is None or g.GetClass() != "PCB_SHAPE" or g.GetShape() != pcbnew.SHAPE_T_SEGMENT:
            raise SystemExit(f"clear_silk_vias: the silkscreen {name} of {fp.GetReference() if fp else 'the board'} "
                             f"lies on a via; move it or the via")
        keep = []
        for ps in (ps for v, ps in near if _overlaps(body, ps) or _nearest_pair(body, ps)[0] < clearance + g.GetWidth()):
            k = pcbnew.SHAPE_POLY_SET(ps)
            k.Inflate(clearance + g.GetWidth() // 2 + margin, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, _ARC_ERR)
            keep.append(k)
        a, b = (g.GetStart().x, g.GetStart().y), (g.GetEnd().x, g.GetEnd().y)
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        pieces = [(t0, t1) for t0, t1 in _clip_segment(a, b, keep) if (t1 - t0) * length >= g.GetWidth()]
        at = lambda t: VECTOR2I(int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t)))
        was = f"{mm(at(0))}-{mm(at(1))}"
        if not pieces:
            fp.Remove(g)
            report.append(f"{fp.GetReference()}: line {was} left out (via)")
            continue
        for i, (t0, t1) in enumerate(pieces):
            piece = g if i == 0 else g.Duplicate()
            piece.SetStart(at(t0))
            piece.SetEnd(at(t1))
            if i:
                fp.Add(piece)
        report.append(f"{fp.GetReference()}: line {was} cut to "
                      + ", ".join(f"{mm(at(t0))}-{mm(at(t1))}" for t0, t1 in pieces) + " (via)")
    pcbnew.SaveBoard(str(board_file), board)
    return report, left


def stitch_avoid(labels=None):
    """Where no ground stitching via may go: under a silkscreen label (0.3 mm round its letters) and
    within 1 mm of a test pad's edge (2026-11-22, Norman). `labels`: the labels' boxes, if they are
    not those of the board this process has drawn (LABEL_BOXES)."""
    out = [(x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3) for x0, y0, x1, y1 in (LABEL_BOXES if labels is None else labels)]
    # The display connector's pin 1 triangle is a custom mark, never clipped.
    # Its rotated bounds plus half the 0.12 stroke and 0.10 silk clearance.
    # The stitching and patch searches add the via radius.
    out.append((J5_X - 2.97 - 0.16, J5_Y + 6.20 - 0.16,
                J5_X - 2.37 + 0.16, J5_Y + 6.60 + 0.16))
    # nor in the strips along the long edges that the pours leave free (POUR_EDGE)
    out += [(0, 0, W, POUR_EDGE + PATCH_VIA_EDGE), (0, H - POUR_EDGE - PATCH_VIA_EDGE, W, H)]
    for ref, (x, y, _) in PLACEMENT.items():
        if ref.startswith("TP"):
            out.append((x - 1.5, y - 1.5, x + 1.5, y + 1.5))
    return out


def usb_body():
    """The USB connector's shell, from just behind its row of pads to the board edge: no track and
    no via under it, on either layer."""
    x, y = PLACEMENT["J1"][:2]
    return (x - 4.6, y - 3.3, x + 4.6, H)


def _pour_pieces(board_file):
    """The ground pours' filled copper as KiCad stored it: {layer name: [piece]}. A piece is one
    connected area of copper: dict(area in mm2, box, rows), `rows` holding the edge segments of its
    outline and of its holes by the millimetre rows of y they pass through, in board millimetres."""
    board = pcbnew.LoadBoard(str(board_file))
    out = {}
    for zone in board.Zones():
        if zone.GetIsRuleArea():
            continue
        for layer in zone.GetLayerSet().Seq():
            polys = zone.GetFilledPolysList(layer)
            pieces = out.setdefault(board.GetLayerName(layer), [])
            for i in range(polys.OutlineCount()):
                chains = [polys.Outline(i)] + [polys.Hole(i, h) for h in range(polys.HoleCount(i))]
                area = abs(chains[0].Area()) - sum(abs(c.Area()) for c in chains[1:])
                rows = {}
                x0 = y0 = float("inf")
                x1 = y1 = -float("inf")
                for n, chain in enumerate(chains):
                    ring = [(pcbnew.ToMM(chain.CPoint(k).x) - ORIGIN[0], pcbnew.ToMM(chain.CPoint(k).y) - ORIGIN[1])
                            for k in range(chain.PointCount())]
                    if n == 0:
                        x0, y0 = min(q[0] for q in ring), min(q[1] for q in ring)
                        x1, y1 = max(q[0] for q in ring), max(q[1] for q in ring)
                    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
                        for row in range(int(min(ay, by) // 1), int(max(ay, by) // 1) + 1):
                            rows.setdefault(row, []).append((ax, ay, bx, by))
                pieces.append(dict(area=area / 1e12, box=(x0, y0, x1, y1), rows=rows))
    return out


def _edge_distance(pt, piece, near):
    """Distance from pt to the nearest edge of the piece's copper, or `near` if none is that close."""
    x, y = pt
    best = near
    for row in range(int((y - near) // 1), int((y + near) // 1) + 1):
        for ax, ay, bx, by in piece["rows"].get(row, ()):
            if min(ax, bx) - best > x or max(ax, bx) + best < x or min(ay, by) - best > y or max(ay, by) + best < y:
                continue
            dx, dy = bx - ax, by - ay
            length2 = dx * dx + dy * dy
            t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / length2))
            best = min(best, ((x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2) ** 0.5)
    return best


def _in_piece(pt, piece, margin):
    """Does pt lie in the piece's copper, at least `margin` from the copper's edge?"""
    x, y = pt
    x0, y0, x1, y1 = piece["box"]
    if not (x0 + margin <= x <= x1 - margin and y0 + margin <= y <= y1 - margin):
        return False
    inside = False                              # even-odd over outline and holes together
    for ax, ay, bx, by in piece["rows"].get(int(y // 1), ()):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            inside = not inside
    return inside and _edge_distance(pt, piece, margin) >= margin


def tie_patches(board_file, report):
    """Tie the patches of ground pour that KiCad leaves out for want of a connection to ground;
    see PATCH_MIN_AREA and PATCH_REACH. This works on KiCad's own fill: the patches are what a
    fill that keeps every piece has more than the board's.

    A via stands where both layers have copper round it (PATCH_VIA_EDGE from its centre to the
    copper's edge; that edge keeps the pour's clearance from every other net), the other layer's
    copper being joined to ground already, PATCH_VIA_SPACING from every other via, PATCH_VIA_PAD
    from every pad, not under the USB connector or a silkscreen label and not within 1 mm of a
    test pad. Spots are looked for every 0.1 mm, in strips hardly wider than a via every 0.05 mm.

    A patch gets its first via at the fitting spot deepest inside it, then further ones, each at
    the fitting spot furthest from those it has, until none is further than PATCH_REACH from one
    of them. A patch tied in one round can carry the via of a patch of the other layer in the next.
    A piece of pour that KiCad keeps gets further vias by the same rule, counting the ground vias
    and plated ground holes that stand in it, those placed earlier in the round included.

    Returns (patches tied, further vias, patches still left out, their area in mm2)."""
    from route_board import VIA_DIAMETER, VIA_DRILL
    record_file = state_file(board_file)
    # The labels are read from the board file: --seeds fills the pours in a process that has not drawn
    # the board, so LABEL_BOXES is empty there, and the patch vias of the board it kept on 2026-12-05
    # stood in four labels on the back.
    drawn = pcbnew.LoadBoard(str(board_file))
    labels = [text_box(t) for t in drawn.GetDrawings()
              if t.GetClass() == "PCB_TEXT" and t.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)]
    labels.append(SERIAL_FIELD)      # the serial number's field is drawn as a shape, not a text
    avoid = stitch_avoid(labels) + [usb_body()]
    step = 0.1
    scratch = HW / "build" / (Path(board_file).stem + ".allpour.kicad_pcb")
    tied = further = 0
    left = []

    def key(q):
        return (round(q["area"], 3), tuple(round(v, 2) for v in q["box"]))

    for round_ in range(7):
        kept = _pour_pieces(board_file)
        board = pcbnew.LoadBoard(str(board_file))
        for zone in board.Zones():
            if not zone.GetIsRuleArea():
                zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
        pcbnew.SaveBoard(str(scratch), board)
        # The copy is filled with the board's own rules. SaveBoard writes them beside it only when
        # the project is not locked; a lock file left behind by a stopped KiCad process (2026-12-09)
        # made KiCad fill the copy with its defaults, 0.5 mm from the edge instead of 0.3 mm, so that
        # every piece of pour differed and was taken for a patch (400 vias, 2700 mm2 "left out").
        shutil.copy(HW / "climasense.kicad_pro", scratch.with_suffix(".kicad_pro"))
        subprocess.run([KICAD_CLI, "pcb", "drc", "--refill-zones", "--save-board", "--format", "json",
                        "-o", str(scratch.with_suffix(".json")), str(scratch)], check=True, capture_output=True)
        every = _pour_pieces(scratch)
        left = []
        for layer, other in (("F.Cu", "B.Cu"), ("B.Cu", "F.Cu")):
            have = {key(q) for q in kept.get(layer, [])}
            left += [(q, other) for q in every.get(layer, []) if key(q) not in have]
        if round_ == 6:
            break
        # the board itself, as it is on disk (the copy above only served to find the patches)
        board = pcbnew.LoadBoard(str(board_file))
        vias = [(pcbnew.ToMM(t.GetPosition().x) - ORIGIN[0], pcbnew.ToMM(t.GetPosition().y) - ORIGIN[1])
                for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
        pads = []
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                bb = pad.GetBoundingBox()
                pads.append((pcbnew.ToMM(bb.GetLeft()) - ORIGIN[0], pcbnew.ToMM(bb.GetTop()) - ORIGIN[1],
                             pcbnew.ToMM(bb.GetRight()) - ORIGIN[0], pcbnew.ToMM(bb.GetBottom()) - ORIGIN[1]))
        ground = [(pcbnew.ToMM(t.GetPosition().x) - ORIGIN[0], pcbnew.ToMM(t.GetPosition().y) - ORIGIN[1])
                  for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]
        ground += [(pcbnew.ToMM(pad.GetPosition().x) - ORIGIN[0], pcbnew.ToMM(pad.GetPosition().y) - ORIGIN[1])
                   for fp in board.GetFootprints() for pad in fp.Pads()
                   if pad.GetNetname() == "GND" and pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
        # the patches KiCad leaves out, which have no via, then the pieces it keeps (PATCH_REACH applies to both)
        pieces = [(patch, other, False) for patch, other in sorted(left, key=lambda q: (-q[0]["area"], q[0]["box"]))
                  if patch["area"] >= PATCH_MIN_AREA]
        if PATCH_REACH:
            pieces += [(piece, other, True) for layer, other in (("F.Cu", "B.Cu"), ("B.Cu", "F.Cu"))
                       for piece in sorted(kept.get(layer, []), key=lambda q: (-q["area"], q["box"]))]
        new = []
        for patch, other, is_kept in pieces:
            # a kept piece's own ground vias and plated ground holes, those placed in this round included
            held = [v for v in ground + new if _in_piece(v, patch, 0.0)] if is_kept else []
            if is_kept and not held:
                continue
            x0, y0, x1, y1 = patch["box"]
            rows = range(int(y0 / step), int(y1 / step) + 2)
            cols = range(int(x0 / step), int(x1 / step) + 2)
            if held:
                # only copper further than PATCH_REACH from the piece's own vias can take one
                gx, gy = numpy.meshgrid(numpy.array(cols) * step, numpy.array(rows) * step)
                d2 = numpy.full(gx.shape, numpy.inf)
                for vx, vy in held:
                    d2 = numpy.minimum(d2, (gx - vx) ** 2 + (gy - vy) ** 2)
                grid = [(rows[a], cols[b]) for a, b in numpy.argwhere(d2 > PATCH_REACH ** 2)]
                if not grid:
                    continue
            else:
                grid = [(j, i) for j in rows for i in cols]
            # where the via lies wholly in the patch's copper: every 0.1 mm, and where that just
            # misses (the middle of a strip hardly wider than a via) 0.05 mm beside it
            room = set()
            for j, i in grid:
                pt = (round(i * step, 3), round(j * step, 3))
                if not _in_piece(pt, patch, 0.0):
                    continue
                depth = _edge_distance(pt, patch, PATCH_VIA_EDGE)
                if depth >= PATCH_VIA_EDGE:
                    room.add(pt)
                elif depth >= PATCH_VIA_EDGE - 0.75 * step:
                    room.update(q for q in ((round(pt[0] + dx * step / 2, 3), round(pt[1] + dy * step / 2, 3))
                                            for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)
                                if _in_piece(q, patch, PATCH_VIA_EDGE))
            spots = []
            for pt in sorted(room, key=lambda q: (q[1], q[0])):
                if any(a[0] - VIA_DIAMETER / 2 < pt[0] < a[2] + VIA_DIAMETER / 2 and a[1] - VIA_DIAMETER / 2 < pt[1] < a[3] + VIA_DIAMETER / 2 for a in avoid):
                    continue
                if any((pt[0] - v[0]) ** 2 + (pt[1] - v[1]) ** 2 < PATCH_VIA_SPACING ** 2 for v in vias + new):
                    continue
                if any(max(q[0] - pt[0], 0, pt[0] - q[2]) ** 2 + max(q[1] - pt[1], 0, pt[1] - q[3]) ** 2 < (VIA_DIAMETER / 2 + PATCH_VIA_PAD) ** 2 for q in pads):
                    continue
                if not any(_in_piece(pt, q, PATCH_VIA_EDGE) for q in kept.get(other, [])):
                    continue
                spots.append(pt)
            if not spots:
                continue
            if held:
                own = list(held)
            else:
                own = [max(spots, key=lambda q: (round(_edge_distance(q, patch, 3.0), 3), -q[1], -q[0]))]
                tied += 1
            while PATCH_REACH:
                free = [q for q in spots if all((q[0] - v[0]) ** 2 + (q[1] - v[1]) ** 2 >= PATCH_VIA_SPACING ** 2 for v in own)]
                pt = max(free, key=lambda q: (round(min((q[0] - v[0]) ** 2 + (q[1] - v[1]) ** 2 for v in own), 4), -q[1], -q[0]), default=None)
                if pt is None or min((pt[0] - v[0]) ** 2 + (pt[1] - v[1]) ** 2 for v in own) <= PATCH_REACH ** 2:
                    break
                own.append(pt)
                further += 1
            new += own[len(held):]
        if not new:
            break
        gnd = board.FindNet("GND")
        for x, y in new:
            via = pcbnew.PCB_VIA(board)
            via.SetViaType(pcbnew.VIATYPE_THROUGH)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            via.SetPosition(P(x, y))
            via.SetDrill(FromMM(VIA_DRILL))
            try:
                via.SetWidth(pcbnew.F_Cu, FromMM(VIA_DIAMETER))
            except TypeError:
                via.SetWidth(FromMM(VIA_DIAMETER))
            via.SetNet(gnd)
            board.Add(via)
        pcbnew.SaveBoard(str(board_file), board)
        record = json.loads(record_file.read_text()) if record_file.exists() else {}
        record["stitched"] = [list(v) for v in record.get("stitched", [])] + [list(v) for v in new]
        record["patched"] = [list(v) for v in record.get("patched", [])] + [list(v) for v in new]
        record_file.write_text(json.dumps(record, indent=1))
        subprocess.run([KICAD_CLI, "pcb", "drc", "--refill-zones", "--save-board", "--severity-all", "--format", "json",
                        "-o", str(report), str(board_file)], check=True, capture_output=True)
    for junk in (scratch, scratch.with_suffix(".json"), scratch.with_suffix(".kicad_pro"), scratch.with_suffix(".kicad_prl")):
        junk.unlink(missing_ok=True)
    return tied, further, len(left), sum(q["area"] for q, _ in left)


# Pad balance as a rule (2026-12-08, Norman, after the boost converter's ground: "Can we add this into
# the router as a general rule?", and on his choice the audit's own criterion). The parts of
# GROUND_OFF_POUR were chosen by hand from the audit's list; the audit's judgement is made here for every
# two-terminal part, on the first fill, with no threshold of its own: a ground land leaves the pour when
# audit_pcb.py would list its part for unequal copper (one land takes BALANCE_RATIO times the other's and
# BALANCE_MIN mm more, measured as the width of copper crossing a ring 0.05 to 0.15 mm round the land),
# the ground land is the one taking more, and its own tracks alone no longer make that difference. JLCPCB's
# note on tombstoning asks for thermal relief and the same width at both ends. A ground land whose tracks
# reach no ground via without the pour keeps it, and so does every part the audit does not list: a
# capacitor's ground stays joined to the pour unless its two lands clearly differ.


def balance_ground_lands(board_file):
    """Keep out of the pour the ground land of every two-terminal part that the rule above picks, on a
    filled board, and save it (the caller fills again). Returns one line per land taken out."""
    import audit_pcb
    board = pcbnew.LoadBoard(str(board_file))
    _, measures = audit_pcb.pad_balance(board, hand=None)
    F, err, mm2 = pcbnew.F_Cu, 2000, 1e-12
    r0, r1 = audit_pcb.BALANCE_RING
    copper = pcbnew.SHAPE_POLY_SET()                      # the ground tracks on the top layer, without the pour
    segs, vias = [], []
    for t in board.GetTracks():
        if t.GetNetname() != "GND":
            continue
        if t.GetClass() == "PCB_VIA":
            vias.append(((t.GetPosition().x, t.GetPosition().y), t.GetWidth(F) / 2))
        elif t.GetLayer() == F:
            t.TransformShapeToPolygon(copper, F, 0, err, pcbnew.ERROR_INSIDE)
            segs.append(((t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y), t.GetWidth() / 2))
    copper.Simplify()

    def grown(shape, by):
        out = pcbnew.SHAPE_POLY_SET(shape)
        out.Inflate(pcbnew.FromMM(by), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, err)
        return out

    def unequal(a, b):
        """The audit's test for two lands whose copper differs clearly (audit_pcb.pad_balance)."""
        lo, hi = sorted((a, b))
        return hi > audit_pcb.BALANCE_RATIO * max(lo, 0.2) and hi - lo > audit_pcb.BALANCE_MIN

    def near(p, q, by):
        return math.hypot(p[0] - q[0], p[1] - q[1]) <= by

    def reaches_via(shape):
        """Whether the ground tracks that touch the land lead to a ground via along tracks alone."""
        todo = [s for s in segs if math.sqrt(shape.SquaredDistanceToSeg(
            pcbnew.SEG(pcbnew.VECTOR2I(*s[0]), pcbnew.VECTOR2I(*s[1])))) <= s[2] + 1000]
        seen = set()
        while todo:
            a, b, w = s = todo.pop()
            if s in seen:
                continue
            seen.add(s)
            if any(near(a, v, w + r) or near(b, v, w + r) for v, r in vias):
                return True
            todo += [t for t in segs if t not in seen and any(near(p, q, max(w, t[2])) for p in (a, b) for q in (t[0], t[1]))]
        return False

    taken = []
    for fp in board.GetFootprints():
        pads = list(fp.Pads())
        if len(pads) != 2 or not str(fp.GetFPID().GetLibItemName()).startswith(audit_pcb.BALANCE_TWO_PAD):
            continue
        ground = [p for p in pads if p.GetNetname() == "GND"]
        if len(ground) != 1 or ground[0].GetLocalZoneConnection() in (pcbnew.ZONE_CONNECTION_NONE, pcbnew.ZONE_CONNECTION_FULL):
            continue
        g, o = ground[0], next(p for p in pads if p.GetNetname() != "GND")
        ref = fp.GetReference()
        mg, mo = measures[f"{ref}.{g.GetNumber()}"], measures[f"{ref}.{o.GetNumber()}"]
        if not (mg["pour_entries"] or mg["solid"]):
            continue
        shape = pcbnew.SHAPE_POLY_SET()
        g.TransformShapeToPolygon(shape, F, 0, err, pcbnew.ERROR_INSIDE)
        ring = grown(shape, r1)
        ring.BooleanSubtract(grown(shape, r0))
        alone = pcbnew.SHAPE_POLY_SET(copper)
        alone.BooleanIntersection(ring)
        off = alone.Area() * mm2 / (r1 - r0)
        if off < 0.05 or not (unequal(mg["width"], mo["width"]) and mg["width"] > mo["width"]) or unequal(off, mo["width"]):
            continue
        if not reaches_via(shape):
            continue
        g.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)
        taken.append(f"{ref}.{g.GetNumber()} {mg['width']:.2f} -> {off:.2f} mm (the other land {mo['width']:.2f})")
    if taken:
        pcbnew.SaveBoard(str(board_file), board)
    return taken


def fill_pours(board_file):
    """Fill the ground pours with KiCad's own filler and store the result in the board, then tie
    the patches of pour that nothing connects to ground (tie_patches). The stitching vias are
    placed on the router's estimate of the pours, the patch vias on the fill itself; where KiCad's
    fill then does not reach one of them on both layers (it reports the via as dangling or
    unconnected), that via is taken out again and the pours are filled once more. Only these vias
    are ever removed: a part's ground via left hanging stays in the board for check_pcb.py to
    report. Returns the number of vias taken out."""
    # (one report per board: several seeds are filled at the same time)
    report = HW / "build" / (Path(board_file).stem + ".fill.json")
    record = state_file(board_file)

    def fill():
        subprocess.run([KICAD_CLI, "pcb", "drc", "--refill-zones", "--save-board", "--severity-all", "--format", "json",
                        "-o", str(report), str(board_file)], check=True, capture_output=True)

    def prune():
        removed = 0
        for _ in range(5):
            stitched = {(round(x, 3), round(y, 3)) for x, y in (json.loads(record.read_text()).get("stitched", []) if record.exists() else [])}
            drc = json.loads(report.read_text(encoding="utf-8"))
            loose = set()
            for v in [v for v in drc.get("violations", []) if v.get("type") == "via_dangling"] + drc.get("unconnected_items", []):
                for item in v.get("items", []):
                    pos = item.get("pos")
                    if pos and "Via" in item.get("description", ""):
                        at = (round(pos["x"] - ORIGIN[0], 3), round(pos["y"] - ORIGIN[1], 3))
                        if at in stitched:
                            loose.add(at)
            if not loose:
                break
            board = pcbnew.LoadBoard(str(board_file))
            for t in list(board.GetTracks()):
                if t.GetClass() == "PCB_VIA" and (round(pcbnew.ToMM(t.GetPosition().x) - ORIGIN[0], 3),
                                                  round(pcbnew.ToMM(t.GetPosition().y) - ORIGIN[1], 3)) in loose:
                    board.Remove(t)
                    removed += 1
            pcbnew.SaveBoard(str(board_file), board)
            fill()
        return removed

    fill()
    removed = prune()
    taken = balance_ground_lands(board_file)
    if taken:
        fill()
        removed += prune()
        print(f"{len(taken)} ground land(s) kept out of the pour for pad balance: " + "; ".join(taken))
    if PATCH_MIN_AREA:
        tied, further, left, left_area = tie_patches(board_file, report)
        removed += prune()
        print(f"{tied} patch(es) of pour tied to ground with a via, {further} further via(s) in pieces of pour reaching more than "
              f"{PATCH_REACH:g} mm from their vias; {left} patch(es) still left out of the pours, {left_area:.1f} mm2")
    if removed:
        print(f"{removed} stitching or patch via(s) taken out again: KiCad's fill does not reach them on both layers")
    # the silkscreen kept off the vias, now that every via is placed (silkscreen is not copper: no refill)
    silk, left = clear_silk_vias(board_file)
    (HW / "build" / (Path(board_file).stem + ".silk-vias.txt")).write_text("\n".join(silk + left) + "\n", encoding="utf-8")
    print(f"silkscreen: {len(silk)} outline line(s) kept off the vias, {len(left)} shape(s) of the project's own footprints "
          f"left on one (build/{Path(board_file).stem}.silk-vias.txt)")
    return removed


def kicad_open(board_file):
    """Open connections of a filled board as KiCad counts them. The router's own count has been
    wrong in both directions: it reports a pocket of pour that tie_patches() ties afterwards, and
    it has missed connections that its tidy-up cut off."""
    report = HW / "build" / (Path(board_file).stem + ".open.json")
    subprocess.run([KICAD_CLI, "pcb", "drc", "--severity-all", "--format", "json", "-o", str(report), str(board_file)],
                   check=True, capture_output=True)
    return len(json.loads(report.read_text(encoding="utf-8")).get("unconnected_items", []))


def option(name):
    """Value of --name=value, "" for a bare --name, None if absent."""
    for x in sys.argv[1:]:
        if x == name:
            return ""
        if x.startswith(name + "="):
            return x.split("=", 1)[1]
    return None


def state_file(board_file):
    """Where the fingerprints of a board's hand-drawn copper are kept (for --keep)."""
    return HW / "build" / (Path(board_file).stem + ".route.json")


def bundle_supply_length(board):
    """Length (mm) of +3V3 track on the top layer inside the display bundle: the strip that the
    hand-drawn lines of the staircase (SCK, CS, DC, RST) span on the top layer from x 41 to where
    the RST line steps up to its pin."""
    x0, x1 = 41.0, 54.8
    pts = [pt for g in EPD_LINES if g["net"] in ("EPD_SCK", "EPD_CS", "EPD_DC", "EPD_RST")
           for width, line, *side in g["tracks"] if not side for pt in line if x0 <= pt[0] <= x1]
    y0, y1 = min(y for _, y in pts), max(y for _, y in pts)
    total = 0.0
    for t in board.GetTracks():
        if (t.GetClass() != "PCB_TRACK" or t.GetLayer() != pcbnew.F_Cu
                or t.GetNetname() != "+3V3"):
            continue
        a = (pcbnew.ToMM(t.GetStart().x) - ORIGIN[0], pcbnew.ToMM(t.GetStart().y) - ORIGIN[1])
        b = (pcbnew.ToMM(t.GetEnd().x) - ORIGIN[0], pcbnew.ToMM(t.GetEnd().y) - ORIGIN[1])
        length = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        steps = max(1, int(length / 0.05))
        inside = sum(1 for k in range(steps) if x0 <= a[0] + (b[0] - a[0]) * (k + 0.5) / steps <= x1
                     and y0 <= a[1] + (b[1] - a[1]) * (k + 0.5) / steps <= y1)
        total += length * inside / steps
    return round(total, 2)


def seed_batch(spec):
    """--seeds=A-B: one worker process per seed, then keep the best clean board."""
    a, b = (int(v) for v in spec.split("-")) if "-" in spec else (int(spec), int(spec))
    seeds = list(range(a, b + 1))
    skip = ("--seeds", "--seed=", "--out=", "--summary=", "--keep", "--no-fill")
    passed = [x for x in sys.argv[1:] if not x.startswith(skip)]
    (HW / "build").mkdir(exist_ok=True)
    keep = option("--keep")
    if keep is not None:
        keep_file = Path(keep).resolve() if keep else BOARD_FILE
        if keep_file.exists():
            snapshot = HW / "build" / "previous.kicad_pcb"           # the workers all read this one
            shutil.copy(keep_file, snapshot)
            if state_file(keep_file).exists():
                shutil.copy(state_file(keep_file), state_file(snapshot))
            passed.append(f"--keep={snapshot}")
    t0 = time.time()
    width = max(1, min(len(seeds), (os.cpu_count() or 2) - 1))
    print(f"routing seeds {a}-{b} in {width} parallel processes ...", flush=True)
    running, results = [], []
    queue = list(seeds)
    while queue or running:
        while queue and len(running) < width:
            n = queue.pop(0)
            out, summary, log = (HW / "build" / f"seed_{n}{ext}" for ext in (".kicad_pcb", ".json", ".log"))
            summary.unlink(missing_ok=True)
            proc = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), *passed, f"--seed={n}",
                                     f"--out={out}", f"--summary={summary}", "--no-fill"],
                                    stdout=log.open("w"), stderr=subprocess.STDOUT)
            running.append((n, proc, out, summary))
        time.sleep(1)
        for item in list(running):
            n, proc, out, summary = item
            if proc.poll() is None:
                continue
            running.remove(item)
            if proc.returncode == 0 and summary.exists():
                r = json.loads(summary.read_text())
                results.append(r)
                print(f"  seed {n}: {r['open']} open, {r['bundle_supply_mm']} mm of +3V3 in the display bundle, "
                      f"{r['vias']} vias, {r['track_mm']} mm of track, {r['seconds']} s", flush=True)
            else:
                print(f"  seed {n}: failed (see build/seed_{n}.log)", flush=True)
    if not results:
        raise SystemExit("no seed produced a board")
    # KiCad has the last word on what is open (2026-11-24): the eight boards the router rates best
    # get their pours filled and are counted by KiCad. The clean ones must also pass audit_pcb.py
    # (a net crossing itself or with a loop fails it).
    t_fill = time.time()
    for r in results:
        r["kicad_open"], r["audit_ok"] = 999, False
    for r in sorted(results, key=lambda r: (r["open"], r["vias"]))[:8]:
        fill_pours(r["out"])
        r["kicad_open"] = kicad_open(r["out"])
        r["audit_ok"] = r["kicad_open"] == 0 and subprocess.run(
            [sys.executable, str(HW / "tools" / "audit_pcb.py"), r["out"]], capture_output=True).returncode == 0
        print(f"  seed {r['seed']}: KiCad counts {r['kicad_open']} open (the router {r['open']})"
              + (f", audit {'passed' if r['audit_ok'] else 'FAILED'}" if r["kicad_open"] == 0 else ""), flush=True)
    best = min(results, key=lambda r: (r["kicad_open"], not r["audit_ok"], r["bundle_supply_mm"] > 0.05, r["vias"], r["track_mm"]))
    shutil.copy(best["out"], BOARD_FILE)
    shutil.copy(state_file(best["out"]), state_file(BOARD_FILE))
    for r in results:
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_prl"):
            Path(r["out"]).with_suffix(ext).unlink(missing_ok=True)
    print(f"kept seed {best['seed']} ({best['kicad_open']} open, {best['vias']} vias, {best['track_mm']} mm) -> "
          f"{BOARD_FILE.name}; pours filled and counted in {time.time() - t_fill:.0f} s; {time.time() - t0:.0f} s in total"
          + ("" if best["seed"] == ROUTE_SEED or keep is not None
             else f"; set ROUTE_SEED = {best['seed']} to get it from a single run"))
    if best["kicad_open"]:
        raise SystemExit(f"no seed routed the board completely (best: {best['kicad_open']} open)")


def narrow_pressure_exits(board):
    """Keep the router clearance envelope and narrow only U8's ten straight exits."""
    sensor = board.FindFootprintByReference("U8")
    pads = [pad for pad in sensor.Pads() if pad.GetNumber()]
    bounds = sensor.GetBoundingBox(False, False)
    exits = {}
    for track in board.GetTracks():
        if track.GetClass() != "PCB_TRACK" or track.GetLayer() != pcbnew.F_Cu:
            continue
        for point in (track.GetStart(), track.GetEnd()):
            if not bounds.Contains(point):
                continue
            for pad in pads:
                if pad.HitTest(point):
                    key = pad.GetNumber()
                    if key in exits or track.GetNetCode() != pad.GetNetCode():
                        raise ValueError(f"Unexpected copper at U8.{key}")
                    exits[key] = track
    if len(exits) != 10 or len(pads) != 10:
        raise ValueError("Expected ten pressure sensor exits")
    for track in exits.values():
        track.SetWidth(pcbnew.FromMM(0.15))


def main():
    if option("--seeds"):
        return seed_batch(option("--seeds"))
    if "--add-tail-only" in sys.argv[1:]:
        board = pcbnew.LoadBoard(str(BOARD_FILE))
        if not any(fp.GetReference() == "PNL2" for fp in board.GetFootprints()):
            add_fpc_tail(board)
            pcbnew.SaveBoard(str(BOARD_FILE), board)
        print("FPC tail model added")
        return
    if option("--without-panel"):
        # a copy of the board without the panel and its tail, for a picture of the parts under them
        board = pcbnew.LoadBoard(str(BOARD_FILE))
        for fp in list(board.GetFootprints()):
            if fp.GetReference() in ("PNL1", "PNL2"):
                board.Remove(fp)
        pcbnew.SaveBoard(option("--without-panel"), board)
        return
    if not NETLIST.exists():
        raise SystemExit("build/netlist.net missing - run check_schematic.py first")
    net = parse(NETLIST.read_text(encoding="utf-8"))
    t0 = time.time()
    timing = {}
    out_file = Path(option("--out")) if option("--out") else BOARD_FILE

    # --keep: read the copper of the previous board before it is overwritten
    keep = None
    if option("--keep") is not None and "--no-route" not in sys.argv[1:]:
        import route_board
        keep_file = Path(option("--keep")) if option("--keep") else BOARD_FILE
        if keep_file.exists():
            keep = route_board.read_previous(keep_file, ORIGIN)
            state = state_file(keep_file)
            record = json.loads(state.read_text()) if state.exists() else {}
            keep["hand"], keep["reserved"] = record.get("hand"), record.get("reserved")
            names = [x for x in (option("--reroute") or "").split(",") if x]
            keep["reroute"] = set(names) | {"/" + x for x in names if not x.startswith("/")}
        else:
            print(f"--keep: {keep_file.name} does not exist, routing everything")
        timing["read previous board"] = time.time() - t0

    if out_file.exists():
        out_file.unlink()
    board = pcbnew.NewBoard(str(out_file))
    board.SetCopperLayerCount(2)

    # --- design rules: JLCPCB standard 2-layer capabilities with margin -----
    ds = board.GetDesignSettings()
    ds.m_MinClearance = FromMM(0.15)
    ds.m_TrackMinWidth = FromMM(0.15)
    ds.m_ViasMinSize = FromMM(0.5)
    ds.m_ViasMinAnnularWidth = FromMM(0.1)
    ds.m_MinThroughDrill = FromMM(0.3)
    ds.m_HoleClearance = FromMM(0.25)
    ds.m_HoleToHoleMin = FromMM(0.5)
    ds.m_CopperEdgeClearance = FromMM(0.3)
    ds.m_SilkClearance = FromMM(0.1)
    ds.SetBoardThickness(FromMM(1.6))
    ds.m_TentViasFront = True       # vias covered by solder mask
    ds.m_TentViasBack = True

    net_settings = ds.m_NetSettings
    default = net_settings.GetDefaultNetclass()
    default.SetClearance(FromMM(0.15))
    default.SetTrackWidth(FromMM(0.2))
    default.SetViaDiameter(FromMM(0.6))
    default.SetViaDrill(FromMM(0.3))
    power = pcbnew.NETCLASS("Power")
    power.SetClearance(FromMM(0.15))
    power.SetTrackWidth(FromMM(0.4))
    power.SetViaDiameter(FromMM(0.6))
    power.SetViaDrill(FromMM(0.3))
    net_settings.SetNetclass("Power", power)
    for name in POWER_NETS:
        net_settings.SetNetclassPatternAssignment(name, "Power")

    # --- outline, with the two notches that free the SHT45 tongue and the one under the antenna ---
    # The cutter leaves its own radius in an inner corner, and JLCPCB does not take slots without one (2026-12-25,
    # pre-order check, F465): the inner corners of the cuts are drawn with CUT_R, half their width. TONGUE_OUTLINE's
    # corners 2 to 4 and 8, 9 are the cuts' own, the others are the tongue's and the board's.
    rounded_edge(board, [(0, 0), (W, 0), *TONGUE_OUTLINE, (W, H), (0, H)],
                 [0, 0] + [CUT_R if i in (1, 2, 3, 7, 8) else 0 for i in range(len(TONGUE_OUTLINE))] + [0, 0])
    notched_left_edge(board)
    for y1, y2 in SLOTS_Y:
        rounded_edge(board, [(SLOT_X[0], y1), (SLOT_X[1], y1), (SLOT_X[1], y2), (SLOT_X[0], y2)], [CUT_R] * 4, closed=True)
    # --- nets --------------------------------------------------------------
    nets = {}
    pad_net = {}
    for n in find(first(net, "nets"), "net"):
        name = first(n, "name")[1]
        item = pcbnew.NETINFO_ITEM(board, name)
        board.Add(item)
        nets[name] = item
        for node in find(n, "node"):
            pad_net[(first(node, "ref")[1], first(node, "pin")[1])] = item

    # --- footprints --------------------------------------------------------
    placed = 0
    for comp in find(first(net, "components"), "comp"):
        ref = first(comp, "ref")[1]
        if ref not in PLACEMENT:
            raise SystemExit(f"no placement for {ref}")
        x, y, rot = PLACEMENT[ref]
        fp = load_footprint(first(comp, "footprint")[1])
        if first(comp, "footprint")[1] == "Diode_SMD:D_SOD-123":
            # The cathode bar of KiCad's outline, 2.36 mm from the part's middle, would stand 0.145 mm from
            # the cathode land's solder mask opening (onsemi's land with CHIP_MASK round it) and clear_silk
            # would cut its middle out: 0.01 mm further out it keeps SILK_TO_PAD and stays whole (2026-12-12).
            was, at, length, width = LANDS["C82046"]
            bar = math.ceil((at + length / 2 + CHIP_MASK + SILK_TO_PAD + SILK_LINE_MIN / 2 + 2 * pcbnew.ToMM(_ARC_ERR)) * 100 - 1e-6) / 100
            ends = 0
            for item in fp.GraphicalItems():
                if item.GetClass() == "PCB_SHAPE" and item.GetLayer() == pcbnew.F_SilkS:
                    for get, put in ((item.GetStart, item.SetStart), (item.GetEnd, item.SetEnd)):
                        at_x = get()
                        if abs(pcbnew.ToMM(at_x.x) + 2.36) < 0.001:
                            put(VECTOR2I(FromMM(-bar), at_x.y))
                            ends += 1
            assert ends == 4 and abs(bar - 2.37) < 1e-9, f"the SOD-123's silkscreen is not KiCad's any more ({ends} ends, bar {bar})"
        if first(comp, "footprint")[1] == "Package_TO_SOT_SMD:SOT-323_SC-70":
            # Below Q1 pin 1, pointing up after the 180 degree placement. The old
            # position beside the pin overlaps the new gate resistor land.
            marks = [g for g in fp.GraphicalItems() if g.GetClass() == "PCB_SHAPE" and g.GetLayer() == pcbnew.F_SilkS
                     and g.GetShape() == pcbnew.SHAPE_T_POLY]
            assert len(marks) == 1
            corners = marks[0].GetPolyShape().Outline(0)
            xs = sorted(round(pcbnew.ToMM(corners.CPoint(i).x), 3) for i in range(corners.PointCount()))
            assert xs == [-1.32, -1.18, -1.04], f"the SOT-323's pin-1 mark is not where KiCad drew it ({xs})"
            if ref == "Q1":
                marks[0].SetPolyPoints([VECTOR2I(FromMM(x), FromMM(y)) for x, y in
                                        ((-0.90, -1.24), (-0.76, -1.43), (-1.04, -1.43))])
            else:
                # U1 retains the original outward shift beyond the ends of its lands.
                assert ref == "U1"
                marks[0].Move(VECTOR2I(FromMM(-0.46), 0))
        if first(comp, "footprint")[1] == "Inductor_SMD:L_Sunlord_SWPA4030S":
            # L2's two silkscreen lines: KiCad draws them 0.26 mm beyond the lands' ends, 0.185 mm from them at
            # the 0.15 mm the lines are drawn with here. With the solder mask opened 0.05 mm round the lands
            # (PART_MASK, 2026-12-12) clear_silk cut each into three, with stubs of 0.17 mm at its ends. They
            # stand 0.02 mm further out, whole, like the diodes' bar above; KiCad's courtyard is 0.12 mm beyond.
            at = math.ceil((3.7 / 2 + CHIP_MASK + SILK_TO_PAD + SILK_LINE_MIN / 2 + 2 * pcbnew.ToMM(_ARC_ERR)) * 100 - 1e-6) / 100
            lines = [g for g in fp.GraphicalItems() if g.GetClass() == "PCB_SHAPE" and g.GetLayer() == pcbnew.F_SilkS]
            assert len(lines) == 2 and abs(at - 2.13) < 1e-9 and all(
                g.GetShape() == pcbnew.SHAPE_T_SEGMENT and g.GetStart().y == g.GetEnd().y
                and abs(abs(pcbnew.ToMM(g.GetStart().y)) - 2.11) < 0.001 for g in lines), "the SWPA4030S's silkscreen is not KiCad's any more"
            for g in lines:
                g.Move(VECTOR2I(0, FromMM(math.copysign(at - 2.11, g.GetStart().y))))
        fp.SetReference(ref)
        fp.SetValue(first(comp, "value")[1])
        fp.SetPosition(P(x, y))
        fp.SetOrientationDegrees(rot)
        fp.SetPath(pcbnew.KIID_PATH("/" + first(comp, "tstamps")[1]))
        fp.SetSheetname("/")
        fp.SetSheetfile("climasense.kicad_sch")
        fields = first(comp, "fields")
        for f in (find(fields, "field") if fields else []):
            name = first(f, "name")[1]
            if name != "Footprint" and len(f) > 2:
                fp.SetField(name, f[2].replace('\\"', '"'))
        # reference designators stay on the fabrication layer; the silkscreen gets a few labels later
        for fld in fp.GetFields():
            if not fld.IsValue():
                fld.SetVisible(False)
        for pad in fp.Pads():
            item = pad_net.get((ref, pad.GetNumber()))
            if item is not None:
                pad.SetNet(item)
        if ref in INTERNALLY_JOINED:
            fp.SetDuplicatePadNumbersAreJumpers(True)
        for g in fp.GraphicalItems():
            on_silk = g.GetClass() == "PCB_SHAPE" and g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)
            if on_silk and 0 < g.GetWidth() < FromMM(SILK_LINE_MIN):
                g.SetWidth(FromMM(SILK_LINE_MIN))
        if ref == "U6":
            # SCD41: lands, mask and paste as Sensirion draws them (SCD4x datasheet v1.7, figure 4;
            # second pre-order check, 2026-12-07, by the rule that a leadless part's land pattern
            # follows its maker): lands 1.5 x 0.8 mm centred 4.0 mm from the middle (figure 4a), the
            # pins' solder mask 0.1 mm larger than each land a side (4c: 1.7 x 1.0; the centre land
            # below), paste 1.25 x 0.55 mm (4b) except the two equal-area relief prints below.
            # KiCad's footprint has 1.9 x 0.85 mm
            # lands centred at 4.15 with the mask on the land; revision
            # 1.0 carries those, and its two boards soldered them, so this pattern is not proven
            # on hardware. The new lands lie inside the old ones: every hand-drawn track still ends
            # inside its land, and the vent hole keeps its free circle.
            for pad in fp.Pads():
                if pad.GetNumber().isdigit() and 1 <= int(pad.GetNumber()) <= 20:
                    rel, size = pad.GetFPRelativePosition(), pad.GetSize(pcbnew.F_Cu)
                    x, y = pcbnew.ToMM(rel.x), pcbnew.ToMM(rel.y)
                    assert abs(abs(x) - 4.15) < 0.01 or abs(abs(y) - 4.15) < 0.01, "SCD41 land not at 4.15 mm"
                    if abs(abs(x) - 4.15) < 0.01:
                        x = math.copysign(4.0, x)
                    else:
                        y = math.copysign(4.0, y)
                    pad.SetFPRelativePosition(VECTOR2I(FromMM(x), FromMM(y)))
                    long_x = size.x > size.y
                    pad.SetSize(pcbnew.F_Cu, VECTOR2I(FromMM(1.5 if long_x else 0.8), FromMM(0.8 if long_x else 1.5)))
                    # Sharp rectangles, as figure 4a draws them (KiCad's are rounded, r 0.2 mm: 2.9 % of
                    # each land's area). Pin 1's land has its inner top corner cut at 45 degrees: 0.25 mm
                    # legs on the land, 0.18 on the paste (4b) and 0.31 on the mask (4c), the three of one
                    # chamfer line offset by the paste's 0.125 inset and the mask's 0.1 margin
                    # (0.25 + 0.1 x (2 - sqrt 2) = 0.31; 2026-12-08, second pre-order check). KiCad keeps
                    # the ratio, so the paste's leg is 0.3125 x 0.55 = 0.17 and the mask's 0.31.
                    if pad.GetNumber() == "1":
                        assert abs(x + 4.0) < 0.01 and abs(y + 2.5) < 0.01 and long_x, "SCD41 pin 1 moved"
                        pad.SetShape(pcbnew.F_Cu, pcbnew.PAD_SHAPE_CHAMFERED_RECT)
                        pad.SetRoundRectRadiusRatio(pcbnew.F_Cu, 0.0)   # the other three corners sharp
                        pad.SetChamferRectRatio(pcbnew.F_Cu, 0.25 / 0.8)
                        pad.SetChamferPositions(pcbnew.F_Cu, 2)     # RECT_CHAMFER_TOP_RIGHT: towards the middle, up
                    else:
                        pad.SetShape(pcbnew.F_Cu, pcbnew.PAD_SHAPE_RECT)
                    pad.SetLocalSolderMaskMargin(FromMM(0.1))
                    if pad.GetNumber() in ("10", "11"):
                        layers = pad.GetLayerSet()
                        layers.RemoveLayer(pcbnew.F_Paste)
                        pad.SetLayerSet(layers)
                    else:
                        pad.SetLocalSolderPasteMargin(FromMM(-0.125))
                elif pad.GetNumber() and pad.IsOnLayer(pcbnew.F_Cu):
                    # The centre land: 0.1 mm a side (5.0 mm square), as figure 4c (since 2026-12-08, the
                    # independent review's B1; 0.05 before, because the supply link round it was 0.4 mm
                    # wide and came 0.08 mm from a 5.0 opening). The link is 0.3 mm wide now: 0.15 mm of
                    # mask between it and this opening, 0.18 at the corner by the vent (JLCPCB asks 0.09
                    # from an opening to other copper).
                    pad.SetLocalSolderMaskMargin(FromMM(0.1))
            # The centre pad's paste as Sensirion draws it (2026-12-04, pre-order check): four
            # apertures of 1.8 x 1.8 mm centred 1.25 mm from the middle (figure 4b), instead of
            # KiCad's four of 1.93 x 1.93 mm at 1.2 mm. Since the pads' apertures shrank, the centre
            # pad had 64 % of its area in paste against the pads' 54 %; Sensirion's drawing has 56 %
            # in the centre and 57 % on the pads, and so has the board now (56 % and 57 %: the pads'
            # apertures are 1.25 x 0.55 mm on lands of 1.5 x 0.8 mm; corrected 2026-12-12).
            centre = [pad for pad in fp.Pads() if not pad.GetNumber() and pad.IsOnLayer(pcbnew.F_Paste)
                      and not pad.IsOnLayer(pcbnew.F_Cu)]
            assert len(centre) == 4, "the SCD41 footprint's centre paste is not four apertures any more"
            for pad in centre:
                rel = pad.GetFPRelativePosition()
                pad.SetSize(pcbnew.F_Cu, VECTOR2I(FromMM(1.8), FromMM(1.8)))
                pad.SetFPRelativePosition(VECTOR2I(FromMM(1.25 if rel.x > 0 else -1.25), FromMM(1.25 if rel.y > 0 else -1.25)))
            # SCD4x fig. 4b allows process adaptation. Keep the same print area
            # but pull the inner ends 0.125 mm back from the Ø0.60 relief.
            # See rev-2.0-system.md, Assembly margins at the sensor island.
            for number, x, y, w, h in (("10", 2.5, 4.05, 0.625, 1.10),
                                       ("11", 4.05, 2.5, 1.10, 0.625)):
                land = fp.FindPadByNumber(number)
                assert land.GetFPRelativePosition() == VECTOR2I(FromMM(min(x, 4.0)), FromMM(min(y, 4.0)))
                aperture = pcbnew.PAD(fp)
                aperture.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
                layers = pcbnew.LSET()
                layers.AddLayer(pcbnew.F_Paste)
                aperture.SetLayerSet(layers)
                aperture.SetShape(pcbnew.F_Cu, pcbnew.PAD_SHAPE_RECT)
                aperture.SetSize(pcbnew.F_Cu, VECTOR2I(FromMM(w), FromMM(h)))
                aperture.SetOrientation(fp.GetOrientation())
                aperture.SetFPRelativePosition(VECTOR2I(FromMM(x), FromMM(y)))
                fp.Add(aperture)
        if ref == "U2":
            # TPS62932 (SOT-583-8, TI's DRL0008A; 2026-12-13): KiCad's SOT-583-8 has TI's lands, 0.67 x
            # 0.30 mm with R0.05 corners, rows 1.48 mm apart, pitch 0.5 (SLUSEA4D, DRL0008A "Example board
            # layout"; the stencil example is the same 1:1 on 0.1 mm). The mask opens 0.025 mm a side, the
            # middle of TI's "0.05 MAX ALL AROUND" for a land the mask does not define, for a dam of 0.15
            # mm, as on the TPS62A01 before it
            # (from the pre-order check of 2026-12-12: at 0.05 mm a side the dam was 0.10 mm, JLCPCB's least).
            for pad in fp.Pads():
                rel = pad.GetFPRelativePosition()
                assert (abs(abs(pcbnew.ToMM(rel.x)) - 0.74) < 0.001 and abs(pcbnew.ToMM(pad.GetSize(pcbnew.F_Cu).x) - 0.67) < 0.001
                        and abs(pcbnew.ToMM(pad.GetSize(pcbnew.F_Cu).y) - 0.30) < 0.001), "U2's footprint is not KiCad's SOT-583-8 any more"
                pad.SetLocalSolderMaskMargin(FromMM(0.025))
        if ref == "L1":
            # Coilcraft XAL4020-222MEC, Document 806-4 (02/25/26), Recommended Land Pattern.
            # The 2.37 mm dimension runs between land centres. Keep the library centres at
            # +/-1.185 mm with 0.98 x 3.40 mm rectangular lands, leaving a 1.39 mm gap.
            for pad in fp.Pads():
                rel = pad.GetFPRelativePosition()
                x = pcbnew.ToMM(rel.x)
                assert abs(abs(x) - 1.185) < 1e-6 and abs(pcbnew.ToMM(rel.y)) < 1e-6, "L1's footprint changed"
                pad.SetSize(pcbnew.F_Cu, VECTOR2I(FromMM(0.98), FromMM(3.4)))
                pad.SetShape(pcbnew.F_Cu, pcbnew.PAD_SHAPE_RECT)
        if ref == "Q1":
            # Si1308EDL (SC-70-3): Vishay's "Recommended minimum pads for SC-70: 3-lead" (application
            # note 826, printed in the Si1308EDL datasheet; its note AN813 there points to it for the
            # pads): 0.648 x 0.559 mm, the two rows 1.143 mm apart, the two pads of the two-pin row
            # 0.686 mm apart (2.438 x 1.803 mm over all). KiCad's SOT-323 has 0.925 x 0.45 mm lands.
            # Second pre-order check, 2026-12-08.
            for pad in fp.Pads():
                rel = pad.GetFPRelativePosition()
                x, y = pcbnew.ToMM(rel.x), pcbnew.ToMM(rel.y)
                assert abs(abs(x) - 0.8875) < 0.01 and min(abs(y), abs(abs(y) - 0.65)) < 0.01, "Q1's footprint changed"
                y = 0.0 if abs(y) < 0.01 else math.copysign((0.686 + 0.559) / 2, y)
                pad.SetFPRelativePosition(VECTOR2I(FromMM(math.copysign((1.143 + 0.648) / 2, x)), FromMM(y)))
                pad.SetSize(pcbnew.F_Cu, VECTOR2I(FromMM(0.648), FromMM(0.559)))
                # Solder mask 0.05 mm round each land, as at the chip parts and for their reason (CHIP_MASK;
                # 2026-12-12, Norman): Vishay's pages give the pads and no mask opening.
                assert pad.GetLocalSolderMaskMargin() is None, "Q1's footprint has a mask margin of its own"
                pad.SetLocalSolderMaskMargin(FromMM(CHIP_MASK))
                pad.SetShape(pcbnew.F_Cu, pcbnew.PAD_SHAPE_RECT)
        # Lands by their makers' drawings (2026-12-11; LANDS, ROW_LANDS and J1_LAND say what and why)
        lib_id = first(comp, "footprint")[1]
        if lib_id in LAND_FOOTPRINTS:
            fields = {first(f, "name")[1]: (f[2] if len(f) > 2 else "") for f in find(first(comp, "fields"), "field")}
            if fields["LCSC"] in LANDS:
                was, at, length, width = LANDS[fields["LCSC"]]
            else:
                assert lib_id == "Resistor_SMD:R_0402_1005Metric" and fields["MPN"].startswith("0402WG"), \
                    f"{ref} ({fields['LCSC']}, {fields['MPN']}): no maker's land in LANDS"
                was, at, length, width = UNI_ROYAL_0402
            # KiCad caps the radius of its 1.025 mm R0805 pad at 0.25 mm.
            radius_ratio = 0.243902 if lib_id == "Resistor_SMD:R_0805_2012Metric" else 0.25
            for pad in fp.Pads():
                rel = pad.GetFPRelativePosition()
                x = pcbnew.ToMM(rel.x)
                assert (abs(abs(x) - was) < 0.001 and rel.y == 0 and pad.GetShape(pcbnew.F_Cu) == pcbnew.PAD_SHAPE_ROUNDRECT
                        and abs(pad.GetRoundRectRadiusRatio(pcbnew.F_Cu) - radius_ratio) < 0.001), f"{ref}: {lib_id} is not KiCad's any more"
                pad.SetFPRelativePosition(VECTOR2I(FromMM(math.copysign(at, x)), 0))
                pad.SetSize(pcbnew.F_Cu, VECTOR2I(FromMM(length), FromMM(width)))
                assert pad.GetLocalSolderMaskMargin() is None, f"{ref}: {lib_id} has a mask margin of its own"
                if f"{ref}.{pad.GetNumber()}" not in MASK_DEFINED:
                    pad.SetLocalSolderMaskMargin(FromMM(CHIP_MASK))
        if ref in ROW_LANDS:
            was, at, length, width, radius, mask = ROW_LANDS[ref]
            for pad in fp.Pads():
                rel = pad.GetFPRelativePosition()
                x = pcbnew.ToMM(rel.x)
                assert (abs(abs(x) - was) < 0.001 and pad.GetShape(pcbnew.F_Cu) == pcbnew.PAD_SHAPE_ROUNDRECT
                        and abs(pad.GetRoundRectRadiusRatio(pcbnew.F_Cu) - 0.25) < 0.001), f"{ref}'s footprint is not KiCad's SOT-23 any more"
                pad.SetFPRelativePosition(VECTOR2I(FromMM(math.copysign(at, x)), rel.y))
                pad.SetSize(pcbnew.F_Cu, VECTOR2I(FromMM(length), FromMM(width)))
                if radius is not None:
                    pad.SetRoundRectRadiusRatio(pcbnew.F_Cu, radius / width)
                assert pad.GetLocalSolderMaskMargin() is None, f"{ref}'s footprint has a mask margin of its own"
                if mask is not None and f"{ref}.{pad.GetNumber()}" not in MASK_DEFINED:
                    pad.SetLocalSolderMaskMargin(FromMM(mask))
            if ref == "U1":
                # TI's lands reach 1.575 mm from the middle, KiCad's 1.35: the courtyard's ends move out by
                # the same 0.225 mm, keeping KiCad's 0.10 mm beyond the lands (2026-12-13). The footprint is
                # placed and turned here, so each point is taken into its own frame and back.
                turn = math.radians(fp.GetOrientationDegrees())
                pos = fp.GetPosition()
                moved = 0
                for item in fp.GraphicalItems():
                    if item.GetLayer() != pcbnew.F_CrtYd or item.GetClass() != "PCB_SHAPE":
                        continue
                    for which in ("Start", "End"):
                        pt = getattr(item, f"Get{which}")()
                        dx, dy = pt.x - pos.x, pt.y - pos.y
                        # KiCad turns counter-clockwise on screen with y down
                        lx = dx * math.cos(turn) - dy * math.sin(turn)
                        ly = dx * math.sin(turn) + dy * math.cos(turn)
                        if abs(abs(pcbnew.ToMM(lx)) - 1.45) < 0.002:
                            lx += FromMM(math.copysign(0.225, lx))
                            gx = lx * math.cos(turn) + ly * math.sin(turn)
                            gy = -lx * math.sin(turn) + ly * math.cos(turn)
                            getattr(item, f"Set{which}")(VECTOR2I(int(round(pos.x + gx)), int(round(pos.y + gy))))
                            moved += 1
                assert moved >= 4, f"U1's courtyard is not KiCad's SOT-323 any more ({moved})"
        if ref in PART_MASK:
            assert lib_id == PART_MASK[ref], f"{ref}'s footprint is not {PART_MASK[ref]} any more"
            for pad in fp.Pads():
                assert (pad.GetLocalSolderMaskMargin() is None and pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
                        and pad.IsOnLayer(pcbnew.F_Mask)), f"{ref}: {lib_id} is not KiCad's any more"
                pad.SetLocalSolderMaskMargin(FromMM(CHIP_MASK))
        if ref == "J1":
            # The land pattern and the stencil openings are the footprint's own (gen_footprints.py,
            # hro_type_c_31_m_12, 2026-12-23). The copper drawn at J1 above counts on its contact row.
            rows = {round(pcbnew.ToMM(pad.GetFPRelativePosition().y), 3) for pad in fp.Pads()
                    if pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and pad.IsOnCopperLayer()}
            assert rows == {round(J1_PEG_Y - sum(J1_LAND) / 2, 3)}, f"J1's contact row is not where its tracks expect it ({rows})"
        board.Add(fp)
        if ref in BACK_SIDE:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        placed += 1
    missing = set(PLACEMENT) - {first(c, "ref")[1] for c in find(first(net, "components"), "comp")}
    if missing:
        raise SystemExit(f"placement lists parts that are not in the schematic: {sorted(missing)}")

    # --- mounting holes (board only, not in the schematic) ------------------
    for i, (x, y) in enumerate(MOUNTING_HOLES, 1):
        fp = load_footprint("MountingHole:MountingHole_3.2mm_M3")
        fp.SetReference(f"H{i}")
        fp.SetValue("M3")
        fp.SetPosition(P(x, y))
        fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.Reference().SetVisible(False)
        if i in ISLAND_PIN_HOLES:
            # No screw here: the back shell's 3.0 mm pin goes through the hole and ends 1.0 mm above
            # the board (docs/hardware/rev-2.0-case.md), so the library's courtyard for an M3 screw
            # head (3.45 mm radius) shrinks to the hole and KiCad's usual 0.25 mm. The light sensor
            # U12 stands inside the screw-head circle since 2026-12-06.
            for item in fp.GraphicalItems():
                if item.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd) and item.GetShape() == pcbnew.SHAPE_T_CIRCLE:
                    item.SetEnd(item.GetCenter() + VECTOR2I(FromMM(1.6 + 0.25), 0))
        board.Add(fp)

    # --- the frame's locating holes (board only) ------------------------------------------------
    for i, (x, y) in enumerate(FRAME_HOLES, 1):
        fp = load_footprint("MountingHole:MountingHole_2.2mm_M2")
        fp.SetReference(f"FH{i}")
        fp.SetValue("frame")
        fp.SetPosition(P(x, y))
        fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.Reference().SetVisible(False)
        # a pin, not a screw (FRAME_HOLES): the library's M2 screw head goes from the comments layer,
        # and its courtyard (2.45 mm radius) shrinks to the hole and KiCad's usual 0.25 mm, as for the
        # island's pin holes; where the bracket's post stands, FRAME_FEET keeps the parts off
        for item in list(fp.GraphicalItems()):
            if item.GetClass() == "PCB_SHAPE" and item.GetShape() == pcbnew.SHAPE_T_CIRCLE:
                if item.GetLayer() == pcbnew.Cmts_User:
                    fp.Remove(item)
                elif item.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
                    item.SetEnd(item.GetCenter() + VECTOR2I(FromMM(2.2 / 2 + 0.25), 0))
        board.Add(fp)

    # --- the panel itself, for the 3D view only (board only: no BOM, no placement) ---------
    # On the component side, FRAME_HEIGHT above the board, where its frame carries it.
    # --no-panel leaves it and its tail out, for a picture of the parts under it.
    show_panel = "--no-panel" not in sys.argv[1:]
    panel = pcbnew.FOOTPRINT(board)
    panel.SetReference("PNL1")
    panel.SetValue("GDEY0213B74")
    panel.Reference().SetVisible(False)
    panel.Value().SetVisible(False)
    panel.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    model = pcbnew.FP_3DMODEL()
    model.m_Filename = "${KIPRJMOD}/lib/climasense.3dshapes/GDEY0213B74.wrl"
    model.m_Offset.z = FRAME_HEIGHT
    panel.Add3DModel(model)
    panel.SetPosition(P((PANEL[0] + PANEL[2]) / 2, (PANEL[1] + PANEL[3]) / 2))
    if show_panel:
        board.Add(panel)
        add_fpc_tail(board)

    # --- where the panel goes, above the parts -----------------------------------
    # Its outline, with two ticks at the edge the tail leaves from, the room the tail's fold needs
    # and the frame's feet, all on the comments layer. Nothing of this is printed on the board:
    # the frame positions the panel.
    px0, py0, px1, py1 = PANEL
    sides = (((px0, py0), (px1, py0)), ((px1, py0), (px1, py1)), ((px0, py1), (px1, py1)),
             ((px0, py0), (px0, py1)))
    ticks = tuple(((px1 - 1.2, y), (px1, y)) for y in FPC_SHOULDER)   # the tail's edges where it leaves the glass

    def segment(layer, a, b):
        line = pcbnew.PCB_SHAPE(board)
        line.SetShape(pcbnew.SHAPE_T_SEGMENT)
        line.SetStart(P(*a))
        line.SetEnd(P(*b))
        line.SetLayer(layer)
        line.SetWidth(FromMM(0.15))
        board.Add(line)

    def box(layer, x0, y0, x1, y1):
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            segment(layer, a, b)

    for a, b in sides + ticks:
        segment(pcbnew.Cmts_User, a, b)
    box(pcbnew.Cmts_User, *FOLD_ROOM)
    for x0, y0, x1, y1 in FRAME_FEET:
        box(pcbnew.Cmts_User, x0, y0, x1, y1)

    # --- the footprints' silkscreen kept off the pads (SILK_TO_PAD) ----------------------------
    silk_changes = clear_silk(board) + clip_silk_to_board(board)
    (HW / "build").mkdir(exist_ok=True)
    (HW / "build" / "silk.txt").write_text("\n".join(silk_changes) + "\n", encoding="utf-8")
    print(f"silkscreen: {len(silk_changes)} outline lines, rings and marks kept {SILK_TO_PAD} mm off the pads "
          "(build/silk.txt)")

    # --- silkscreen labels ---------------------------------------------------
    # Reference designators are not printed (see above); these few labels are.
    for text, x, y, size, *angle in SILK_LABELS:
        size = max(size, SILK_TEXT)
        label = pcbnew.PCB_TEXT(board)
        label.SetText(text)
        if angle:
            label.SetTextAngleDegrees(angle[0])
        label.SetPosition(P(x, y))
        label.SetLayer(pcbnew.F_SilkS)
        label.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
        label.SetTextThickness(FromMM(SILK_STROKE))
        board.Add(label)
        LABEL_BOXES.append(text_box(label))
    for ref, (text, side, *nudge) in TP_LABELS.items():
        label = pcbnew.PCB_TEXT(board)
        label.SetText(text)
        # the pads are on the back: their labels too, mirrored so that they read from there
        label.SetLayer(pcbnew.B_SilkS if ref in BACK_SIDE else pcbnew.F_SilkS)
        label.SetMirrored(ref in BACK_SIDE)
        # the test pads' labels stay at JLCPCB's minimum: at 0.18 mm stroke two pairs of them and BSY
        # and its via come nearer than the audit allows (2026-12-14, review-fix)
        label.SetTextSize(VECTOR2I(FromMM(SILK_TEXT_MIN), FromMM(SILK_TEXT_MIN)))
        label.SetTextThickness(FromMM(0.15))
        board.Add(label)
        pad_label_position(board, ref, label, side)
        if nudge:
            at = label.GetPosition()
            label.SetPosition(VECTOR2I(at.x + FromMM(nudge[0][0]), at.y + FromMM(nudge[0][1])))
        LABEL_BOXES.append(text_box(label))

    # Local ground reference for the display sense probe, tied directly to the plane.
    for pad in board.FindFootprintByReference("TP30").Pads():
        pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

    # Which way up the board hangs, on the back (BACK_MARK_X): an arrow towards the top edge, "Up"
    # below it and the board name below that on two lines, turned to read upwards; the whole
    # column centred between BACK_MARK_Y (the letters measured as KiCad draws them).
    texts = []
    # (Mirrored on the back, KiCad's 90 degrees reads downwards there, as a render of the board of
    # 2026-12-06 showed, with the lines in the wrong order; 270 reads upwards.)
    for text, angle in (("Up", 0), *((line, 270) for line in NAME_LINES)):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(text)
        t.SetLayer(pcbnew.B_SilkS)
        t.SetMirrored(True)
        t.SetTextAngleDegrees(angle)
        t.SetTextSize(VECTOR2I(FromMM(NAME_SIZE), FromMM(NAME_SIZE)))
        t.SetTextThickness(FromMM(SILK_STROKE))
        t.SetPosition(P(0, 0))
        board.Add(t)
        texts.append(t)
    head = UP_ARROW[2]
    boxes = [text_box(t) for t in texts]          # all three drawn at the same point
    up_h = boxes[0][3] - boxes[0][1]
    name_len = max(b[3] - b[1] for b in boxes[1:])
    line_w = [b[2] - b[0] for b in boxes[1:]]
    column = BACK_ARROW_LEN + BACK_UP_GAP + up_h + BACK_NAME_GAP + name_len
    tip = (BACK_MARK_Y[0] + BACK_MARK_Y[1] - column) / 2
    tail = tip + BACK_ARROW_LEN
    up_top = tail + BACK_UP_GAP
    name_foot = up_top + up_h + BACK_NAME_GAP + name_len      # where both lines start (they read upwards)
    # the two lines side by side, NAME_LINE_GAP apart, the pair centred on BACK_MARK_X; seen from the
    # back the first line is on the left, which is the right in the board's (front) frame
    across = line_w[0] + NAME_LINE_GAP + line_w[1]
    right = BACK_MARK_X + across / 2
    places = [(BACK_MARK_X - (boxes[0][0] + boxes[0][2]) / 2, up_top - boxes[0][1]),
              (right - boxes[1][2], name_foot - boxes[1][3]),
              (right - line_w[0] - NAME_LINE_GAP - boxes[2][2], name_foot - boxes[2][3])]
    for t, (x0, y0) in zip(texts, places):
        t.SetPosition(P(x0, y0))
        LABEL_BOXES.append(text_box(t))
    x = BACK_MARK_X
    shaft = pcbnew.PCB_SHAPE(board)
    shaft.SetShape(pcbnew.SHAPE_T_SEGMENT)
    shaft.SetStart(P(x, tip + head))
    shaft.SetEnd(P(x, tail))
    shaft.SetLayer(pcbnew.B_SilkS)
    shaft.SetWidth(FromMM(0.25))
    board.Add(shaft)
    arrowhead = pcbnew.PCB_SHAPE(board)
    arrowhead.SetShape(pcbnew.SHAPE_T_POLY)
    arrowhead.SetPolyPoints([P(x, tip), P(x - 0.6 * head, tip + head), P(x + 0.6 * head, tip + head)])
    arrowhead.SetFilled(True)
    arrowhead.SetLayer(pcbnew.B_SilkS)
    arrowhead.SetWidth(FromMM(0.1))
    board.Add(arrowhead)
    field = pcbnew.PCB_SHAPE(board)
    field.SetShape(pcbnew.SHAPE_T_RECT)
    field.SetStart(P(*SERIAL_FIELD[:2]))
    field.SetEnd(P(*SERIAL_FIELD[2:]))
    field.SetFilled(True)
    field.SetWidth(0)
    field.SetLayer(pcbnew.B_SilkS)
    board.Add(field)
    LABEL_BOXES.append(SERIAL_FIELD)

    failures = []
    if "--no-route" not in sys.argv[1:]:
        import route_board
        # Order on the bridge, top to bottom, and how far each track runs on into the island.
        # Ground and supply come first because they turn up towards the SCD41 and its
        # capacitor; the signals pass below them. The ends are staggered so that each track
        # can leave at 45 degrees without having to cross its neighbour.
        # (2026-12-05, with the SCD41's turn: ground at y 15.0 instead of 15.3 and ending 0.5 mm into
        # the island, the supply ending in the 10 uF's lower pad, SCL and SDA running on to below
        # their pins; the hand-drawn tracks at the SCD41 take over from these ends)
        # (2026-12-06: SCL stays at 16.9, 0.25 mm below C9's lower pad, which the supply ends in; SDA and
        # the microphone's SD, in BMP_INT's place, follow 0.4 mm apart instead of 0.8 mm, and the
        # microphone's SCK and WS take the two lowest rows, as low as the vias where they come up allow
        # (each 0.2 mm from the row above); SD's row ends further in, so that each of the three can
        # still turn down at 45 degrees.)
        # (2026-12-07, evening: the I2C pair and the microphone's lines cross on the bottom layer,
        # drawn by hand in BUNDLE; only ground and 3.3 V keep their rows on the top layer.)
        # (2026-12-09, risk review: the supply's row 2.6 mm in, into C9's lower pad, which moved 1.5 mm
        # right; a row ending short of the pad had the router join the two with a second piece beside
        # the hand-drawn one, and the pad took twice the copper of its ground pad.)
        bridge = (("GND", 15.0, 0.5), ("+3V3_SENS", 16.1, 2.6))
        # Revision 2.0: the bus reaches the bridge from below, up the strip between the FPC
        # slot and the sensor slot, so each fixed track starts where its feed comes up.
        start_x = {name: x for name, _, x, _ in SENSOR_BUS}
        start_x["+3V3_SENS"] = SENSOR_BUS_PLUS_X
        start_x["GND"] = STRIP_X      # ground has no feed: its track starts, with its via, on the strip's centre line
        start_x.update({name: MIC_HOP_END_X for name, _, _ in MIC_HOPS})
        timing["placement"] = time.time() - t0 - timing.get("read previous board", 0.0)
        # With the new C40 trunk a routed EPD_VDD via at (61, 7.8) clips TP21's
        # ring. Reserve the actual outline for the router's via clearance.
        tx, ty, tr = test_pad_ring(board, "TP21")
        x5, y5, _ = PLACEMENT["U5"]
        geo = dict(
            W=W, H=H,
            cutouts=[(SLOT_X[0], y1, SLOT_X[1], y2) for y1, y2 in SLOTS_Y] + list(TONGUE_CUTOUTS),
            antenna_x=6.9,
            module_inner=(MODULE[0] - 12.75, ROW_TOP + 1.05, MODULE[0] + 12.75, ROW_BOTTOM - 1.05),
            module_ref="U4", module_epad="29",
            holes=MOUNTING_HOLES, hole_keepout=3.3,
            bridge_x=SLOT_X, bridge_y={name: y for name, y, _ in bridge}, pour_x1=POUR_X1, pour_ends=[MIC_POUR_END],
            fixed_tracks=[(name, start_x.get(name, SLOT_X[0] - 1.8), SLOT_X[1] + reach, y)
                          for name, y, reach in bridge] + [
                # staggered on the sensor's side for the same reason
                (name, TONGUE_NECK_X[0] - 0.9, round(TONGUE_NECK_X[1] + TONGUE_TURNS[k], 2), y)
                for k, (name, y) in enumerate(TONGUE_NECK_TRACKS)],
            # the connector's shell, from just behind its row of pads to the board edge
            usb_body=usb_body(),
            fixed_feeds=SENSOR_BUS_FEEDS + MIC_FEEDS,
            free_feeds=SENS_EN_FEED + TONGUE_SUPPLY_FEED + PLUS5_FEED + L1_FEED,
            thin_only=TONGUE_AREA,
            fixed_only=[(SLOT_X[0] - 0.3, 0, SLOT_X[1] + 0.3, H), (TONGUE_NECK_X[0], 21.5, TONGUE_NECK_X[1], 25.5)],
            fanout={"U1", "U2", "U3", "U4", "U5", "U6", "U7", "U8", "U11", "U12", "J1", "D1", "J5", "Q1"},
            prerouted=[{**g, "net": "/" + g["net"] if "/" + g["net"] in nets else g["net"]} for g in PREROUTED],
            reserve_top=[("GND", area) for area in (*EPD_POCKETS, *BOOST_KEEP_TOP, *STRIP_TOP_GROUND)],
            # (L1_UNDER until 2026-12-13: Murata's coil; Coilcraft's has no such rule.) Since 2026-12-19
            # the strip between the fuse's two lands, F1_UNDER.
            copper_free_top=[F1_UNDER],
            router_free_top=list(MIC_ROUTER_FREE_TOP),
            # the BMP581's body and its mask window (2.30 mm, no solder mask under the part): none of
            # the router's tracks under it on either layer (Bosch, BST-BMP5xy-HS000-00, 3.2) nor
            # within 0.2 mm of the window, its vias 0.35 mm further off; the stubs drawn by hand
            # are laid regardless
            router_free=[((PLACEMENT["U8"][0] - 1.3, PLACEMENT["U8"][1] - 1.3,
                           PLACEMENT["U8"][0] + 1.3, PLACEMENT["U8"][1] + 1.3), 0.35),
                         # SHT4x v7.3, figures 15 and 17. Keep copper off the two outer
                         # strips of the 1.60 mm maximum body. The outer pad edges are
                         # at +/-0.55 mm. Leave the escape rows at +/-0.40 mm open.
                         ((x5 - 0.8, y5 - 0.8, x5 + 0.8, y5 - 0.55), 0.0),
                         ((x5 - 0.8, y5 + 0.55, x5 + 0.8, y5 + 0.8), 0.0)],
            trunks=TRUNKS, reserve_bottom=[("GND", area) for area in (BUCK_AREA, *USB_GROUND_AREAS,
                                                                               *DISPLAY_GROUND_AREAS)],
            internally_joined=INTERNALLY_JOINED,
            # the strip below the module's bottom pad row is where its pins escape; the trunk stays out of it
            no_trunk=[(6.9, ROW_BOTTOM + 0.75, MODULE[0] + 14.2, ROW_BOTTOM + 2.55)],
            # The three ground test pads on the back as well (2026-12-06): nothing is soldered to them, and with
            # a track round TP14 the pour reached it with one spoke only, which KiCad's rule check counts as an
            # error (the seed run counts open connections only and had kept that board).
            solid_pour_pads={"J1", "U1", "U2", "U3", "TP4", "TP13"},
            # U10's centre land and its ground pin are kept out of the pour (2026-12-06, Norman, after the
            # independent review found them lying solidly in it): TI's package drawing prefers lands whose
            # copper edge sets the solderable area, and a land that lies in a pour has no edge. The pour
            # keeps its 0.2 mm from them (TI SLUA271: 0.2 mm or more between copper features); ground
            # reaches them through the tracks of the group SWITCH: the centre land to C29's ground pad
            # with its two vias, pin 5 into the centre land.
            # The small parts of GROUND_OFF_POUR: their ground land takes only the router's 0.2 mm track to
            # its via.
            no_pour_pads={"U10", "U13", "U14", "U15", *GROUND_OFF_POUR},
            stitch_pitch=STITCH_PITCH, stitch_subgrid=STITCH_SUBGRID, stitch_clear=STITCH_CLEAR, stitch_apart=STITCH_APART,
            stitch_extra=STITCH_EXTRA, stitch_avoid=stitch_avoid(), stitch_prefer=STITCH_PREFER,
            stitch_under=(MODULE[0] - 12.75, ROW_TOP + 1.05, MODULE[0] + 12.75, ROW_BOTTOM - 1.05) if STITCH_UNDER_MODULE else None,
            # no routed via under a label either (2026-11-22, Norman), nor within 0.15 mm of its letters
            via_avoid=[(x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15) for x0, y0, x1, y1 in LABEL_BOXES]
                      + [(tx - tr, ty - tr, tx + tr, ty + tr)],
            pour_edge=POUR_EDGE,
            via_cost=float(next((x.split('=')[1] for x in sys.argv[1:] if x.startswith('--via-cost=')), 30)),
            debug="--debug" in sys.argv[1:],
            attempts=next((int(x.split("=")[1]) for x in sys.argv[1:] if x.startswith("--attempts=")), 12),
            seed=next((int(x.split("=")[1]) for x in sys.argv[1:] if x.startswith("--seed=")), ROUTE_SEED),
            keep=keep,
            skip=ROUTE_SKIP,
            # the buttons' outer terminals (ground since 2026-12-09): the top pour joins them; a via of
            # their own would have to cross the line into the middle terminal
            # and the four lands of their frames (2026-12-25): their vias are drawn by hand, beside the switches
            pour_ground=("SW1.1", "SW2.1", "SW1.SH", "SW2.SH"),
        )
        failures = route_board.run(board, ORIGIN, geo)
        narrow_pressure_exits(board)
        # Full SKRTLBE010 terminals beside the fixed EN/BOOT escapes can
        # lose a thermal spoke. Join both common contacts symmetrically.
        # The frame anchors retain their independent thermal reliefs.
        for fp in board.GetFootprints():
            if fp.GetReference() in ("SW1", "SW2"):
                for pad in fp.Pads():
                    if pad.GetNumber() == "1" and pad.GetNetname() == "GND":
                        pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        timing.update(geo.get("timing", {}))
        (HW / "build").mkdir(exist_ok=True)
        state_file(out_file).write_text(json.dumps(dict(hand=route_board.hand_drawn_hashes(geo), seed=geo["seed"],
                                                        reserved=route_board.reserved_areas(geo),
                                                        stitched=geo.get("stitched", [])), indent=1))

    t_save = time.time()
    pcbnew.SaveBoard(str(out_file), board)
    timing["save"] = time.time() - t_save
    # A plated hole of a pad keeps JLCPCB's 0.28 mm ("PTH to track", capabilities page) from other
    # copper, more than the board's 0.25 mm, which stays for vias (JLCPCB: 0.2) and unplated holes
    # (second pre-order check, 2026-12-08). One exception: the USB connector's peg holes from its contact lands since
    # 2026-12-11 (HRO's lands end 0.20 mm from HRO's 0.60 mm holes; 0.22 with the lands' rounded
    # corners). (KiCad applies the last rule that matches.)
    (HW / "climasense.kicad_dru").write_text(
        '(version 1)\n'
        '(rule "JLCPCB: plated pad hole to copper"\n'
        '\t(condition "A.Type == \'Pad\' && A.isPlated()")\n'
        '\t(constraint hole_clearance (min 0.28mm)))\n'
        '(rule "USB connector: peg holes to its own pads"\n'
        '\t(condition "A.Type == \'Pad\' && !A.isPlated() && A.memberOfFootprint(\'J1\') && B.memberOfFootprint(\'J1\')")\n'
        '\t(constraint hole_clearance (min 0.2mm)))\n', encoding="utf-8", newline="\n")
    if "--no-route" not in sys.argv[1:] and "--no-fill" not in sys.argv[1:]:
        # fill the ground pours with KiCad's own filler and store the result in the board
        t_fill = time.time()
        fill_pours(out_file)
        timing["pour fill"] = time.time() - t_fill
    timing["total"] = time.time() - t0
    print(f"{placed} parts placed, {len(nets)} nets, board {W} x {H} mm -> {out_file.name}")
    print("time: " + ", ".join(f"{k} {v:.1f} s" for k, v in timing.items()))
    if option("--summary"):
        tracks = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
        Path(option("--summary")).write_text(json.dumps(dict(
            seed=geo["seed"], out=str(out_file), open=len(failures), seconds=round(timing["total"]),
            vias=sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA"),
            track_mm=round(sum(pcbnew.ToMM(t.GetLength()) for t in tracks), 1),
            bundle_supply_mm=bundle_supply_length(board))))


if __name__ == "__main__":
    main()
