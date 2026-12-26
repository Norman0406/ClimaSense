"""Printable case for the revision 2.0 board: a front shell, a back shell and the bracket that
carries the e-paper panel.

The case of revision 1.0 (hardware/case/rev-1.0/gen_case.py, printed on 2026-12-04) carried over
to the 2.0 board: its sensor chamber moved back to where the concept has it (28 mm further right),
with what the first print taught (three rows of grille slots, 3.0 mm island pins, the keyhole
pocket's 45 degree lid). What the 2.0 board adds - the panel, the side-push buttons on the top
edge, the LED in the top left corner - is built as the revision 2.0 case concept describes it
(docs/hardware/rev-2.0.md, "Case concept"). Since 2026-12-09 the board is 24 mm longer for the radar module
J6 (an HLK-LD2412 or HLK-LD2410S) between the panel and the sensor chamber, and the case with it. Notes, print settings and assembly:
docs/hardware/rev-2.0-case.md.

    uv run --python 3.12 --with build123d --with matplotlib hardware/case/rev-2.0/gen_case.py

Writes front-shell / back-shell / bracket as STEP and STL, each lying as it is printed, case-plate.3mf with
the three side by side on the bed for the slicer, assembly.step with a dummy board and panel, and preview-*.png. Fails if a part touches the board,
a component, the panel or its tail, or if a clearance is not what the notes promise.

Coordinates as on the board: x from the antenna end, y down from the top edge, z up from the
board's component side (the board is z -1.6 to 0, the seam between the shells is its back).
Every z of the shells is a multiple of 0.1 mm: print with 0.1 mm layers (first layer 0.2 mm).
"""
import math
from pathlib import Path

from build123d import (Axis, Box, Compound, Cone, Cylinder, Edge, Mesher, Plane, Polygon, Pos, Rot, Rectangle,
                       RectangleRounded, chamfer, export_step, export_stl, extrude, loft)

OUT = Path(__file__).resolve().parent

# --- board (hardware/rev-2.0/tools/gen_pcb.py and the board file) --------------------------
# 2026-12-09: the board stretched by 24 mm right of J5 for the radar (docs/research/radar-presence.md): 127 mm
# long instead of 103; the slot, the island, H3 and H4 and everything on them 24 mm further right. Every island x
# in this script is the board's of 2026-12-09, the comments' numbers too
W, H, T = 127.0, 34.0, 1.6
DX = 52.0                    # the sensor island lies this much further right than on revision 1.0 (28 until the stretch)
SLOT_X = (100.0, 101.5)
SLOTS_Y = ((3.0, 14.5), (19.5, 31.0))
TONGUE_CUTOUTS = ((116.5, 14.0, W + 1, 15.5), (116.5, 14.0, 118.0, 21.5), (118.0, 25.5, W + 1, 27.0))
ANTENNA_NOTCH = (-1.0, 7.0, 6.3, 27.0)       # the board is cut away under the module's antenna (2026-12-25; ANTENNA_NOTCH in gen_pcb.py)
HOLES = ((3.5, 3.5), (3.5, 30.5), (123.5, 3.5), (123.5, 30.5))    # H1..H4, 3.2 mm
FRAME_HOLES = ((15.5, 31.3), (66.5, 4.0))                          # FH1, FH2, 2.2 mm (FH1 at y 30.8 until 2026-12-07)
# spots kept free of parts for the bracket's posts (FRAME_FEET)
FRAME_FEET = ((10.7, 0.6, 14.6, 5.6), (12.6, 28.6, 18.2, 33.4), (63.8, 0.6, 69.6, 7.4), (60.8, 26.4, 64.4, 31.4),
              (27.0, 9.0, 32.4, 17.0), (46.5, 17.7, 49.1, 21.9), (19.8, 0.6, 23.4, 3.9))   # sixth post above D5 on the same rib
SW_BOOT, SW_RESET = (28.0, 1.90), (36.0, 1.90)   # Alps SKRTLBE010, terminal fronts on y 1.90, button up
LED = (8.3, 5.6)             # beside the panel's left edge: 8.3 since 2026-12-07 (9.2 from 2026-12-04, 8.9 / 2.0 before)
USB_X = 33.05                # the Qwiic connector J2 at x 43.5 is gone (2026-12-09: the radar has its pins)
# test pads on the back (1.0 mm bare copper): the back shell's posts keep off them
# (TP3 and TP8 stood at 70.6 and 62.9 here until 2026-12-04: they had moved 1.7 mm right with the panel)
# (TP25 at 44.9 / 10.4, the Qwiic supply's, went with the Qwiic port on 2026-12-09)
BACK_PADS = ((49.6, 22.6), (72.3, 30.6), (44.6, 24.2), (47.6, 15.5), (50.2, 13.3), (45.4, 16.5),
             (45.6, 19.6), (49.8, 17.5), (60.0, 2.4), (53.6, 8.4), (55.2, 10.0), (56.8, 8.4), (58.4, 10.0), (60.0, 8.4),
             (52.5, 18.9), (32.6, 19.4),              # TP1 USB, at 39.6 / 26.4 until 2026-12-25
             # 2026-12-07: TP12, TP14, TP15 (the microphone's lines) back, with TP9 and TP10 (I2C) in a diagonal
             # row right of the USB connector; TP8 and TP23 moved, the serial pads and the old TP9/TP10/TP12 gone
             (41.6, 32.6), (45.0, 31.8), (48.4, 31.0), (51.8, 30.2), (55.2, 29.4),
             # 2026-12-10: the radar's three (TP16 RTX, TP25 RRX, TP26 REN); 2026-12-09: TP27 VSH2, TP28 RADAR_5V
             (92.5, 11.4), (94.1, 8.6), (71.6, 20.9), (62.0, 20.5), (92.4, 28.5),
             (60.7, 25.34), (60.9, 22.807886),  # TP29 and TP30, display switch sense and local ground
             # 2026-12-19: TP2 beside the +3V3 drop before the display fuse; TP31 took its old place (49.6, 22.6) above
             (61.0, 17.0),
             # 2026-12-24: TP24 beside the panel socket (52.0 / 10.0 before), TP32 5V, TP33 RST
             (62.2, 12.2), (42.7, 19.5), (24.0, 14.5),
             # 2026-12-25: TP34 CUR, TP35 CC, TP36 BOOT, TP37 SEN, TP38 PG
             (36.0, 10.8), (25.3, 25.4), (28.0, 4.2), (58.7, 28.6), (39.6, 14.2))

# panel (GDEY0213B74): glass x0, y0, x1, y1, its back FRAME_HEIGHT above the board (gen_pcb.py;
# not settled, open point 4 of the review). The visible area is from the specification's drawing.
PANEL = (12.5, 2.0, 71.7, 31.2)              # 1.7 mm further right since 2026-12-04 (PANEL_X0 in gen_pcb.py)
FRAME_HEIGHT, GLASS = 4.75, 1.0
GLASS_TOP = FRAME_HEIGHT + GLASS
VISIBLE = (14.35, 3.85, 63.70, 28.35)
# the tail's fold (FOLD_ROOM in gen_pcb.py): nothing of the case may stand here, from the board up to
# the glass's top face
FOLD_ROOM = (71.7, 8.65, 76.0, 25.93)

# parts as boxes x0, y0, x1, y1, height or (z0, z1) (datasheet sizes, see tools/gen_models.py)
PARTS = {
    "U4 module": (0.3, 8.0, 25.8, 26.0, 3.25),
    # at its largest (SCD4x datasheet v1.7, figure 3: base 0.8 +-0.2, cap 5.5 +-0.3); the ray check draws it as Sensirion
    # does, a base and a tapered cap, at its smallest (scd41() below). 6.5 until 2026-12-08
    "U6 SCD41": (51.95 + DX, 2.45, 62.05 + DX, 12.55, 6.8),
    "J1 USB-C": (28.58, 27.1, 37.52, 34.45, 3.26),
    "D1 LED": (LED[0] - 0.8, LED[1] - 0.8, LED[0] + 0.8, LED[1] + 0.8, 0.35),
    "U7 SGP41": (119.08, 8.08, 121.52, 10.52, 0.9),   # 2.3 mm right and 0.7 mm up since 2026-12-06 (the light sensor)
    "U5 SHT45": (71.05 + DX, 18.25, 72.55 + DX, 19.75, 0.5),
    "U8 BMP581": (106.0, 23.95, 108.0, 25.95, 0.75),
    "J5 panel connector": (62.9, 8.2, 68.7, 25.3, 2.0),
    "L2 boost inductor": (49.1, 23.0, 53.1, 27.0, 3.0),
    # the buck's inductor since 2026-12-13 (the USB input like Espressif's DevKit): Coilcraft XAL4020-222MEC,
    # 4.0 x 4.0 mm (+-0.3), 2.1 mm high at most (Document 806-4), its courtyard from the board; the 1008 coil before
    # was 1.2 mm high and stood in LOW_PARTS
    "L1 buck inductor": (32.81, 10.75, 37.71, 15.64, 2.1),
}
# Radar J6 (2026-12-09): an HLK-LD2412 or an HLK-LD2410S, one fitted by hand, both centred on 88 / 17
# (hardware/rev-2.0/tools/gen_footprints.py). Their outlines from Hi-Link's figures; their heights are not measured:
# both sit on a pin spacer of about 2.5 mm, the LD2410S's board 1.2 mm on it with parts up to about 0.85 mm
# (gen_models.py: 4.55 mm), the LD2412's not drawn. RADAR_H is the room kept for either, up to its parts' tops
RADAR_H = 5.0
RADAR = {"J6 LD2412": (82.5, 3.0, 93.5, 31.0), "J6 LD2410S": (78.0, 7.0, 98.0, 27.0)}
for name, r in RADAR.items():
    PARTS[name] = r + (RADAR_H,)
# their pins leave the board's back (LD2412 pins 1 to 7, LD2410S 8 to 12): the back shell keeps clear of them
RADAR_PINS = tuple((84.19 + 2.54 * i, 3.9) for i in range(4)) + tuple((85.46 + 2.54 * i, 30.1) for i in range(3)) + \
    tuple((96.46, 8.62 + 2.54 * i) for i in range(5))
# The front over the radar (Norman, 2026-12-09): flat outside, thinned from inside to RADAR_PLATE over both modules'
# outlines. Hi-Link wants the cover half a wavelength thick, or at most an eighth of one in a low-permittivity
# material (0.98 mm for ABS, 0.89 for PC at 24.125 GHz, LD2410C manual table 3); PETG and ASA are not in its
# table. The antenna-to-cover distance stays about 3 mm, not the 6.2 mm Hi-Link asks for: test the range.
RADAR_PLATE = 0.9
# the side-push switches, turned by 180 degrees: body, and the button that stands 0.15 mm past
# the top edge (Alps drawing: 2.05 mm from the terminal front to the button's tip)
for name, (x, y) in (("SW2 BOOT", SW_BOOT), ("SW1 RESET", SW_RESET)):
    PARTS[f"{name} body"] = (x - 2.25, y - 1.21, x + 2.25, y + 1.35, 3.3)
    PARTS[f"{name} button"] = (x - 1.0, y - 2.05, x + 1.0, y - 1.21, (0.7, 2.7))
# everything else is 1.45 mm high at most (SOT-23 parts): courtyards from the board file
# (C7 lies parallel to the bottom edge since 2026-12-08; D3 flat and D3, D4, C28 at y 28.8, R18 at x 60.0 since the
# boost converter's ground round of 2026-12-08; compared with that board)
# 2026-12-11: fourteen resistors 0.01 mm along their own axis (R24 0.015) with the makers' lands: R1, R2, R7, R15,
# R18 to R21 and R23 to R28 (gen_pcb.py, "Lands by their makers' drawings"); no courtyard changed its size
# 2026-12-12: 37 parts by up to 0.08 mm along their own axis (C9, C28), with the lands at the middle of their
# makers' ranges: each keeps the land a hand-drawn track crosses where it was (gen_pcb.py, same section);
# R19's, R25's and U3's entries stood 0.01 mm off the board
LOW_PARTS = {
    "C1": (37.75, 17.67, 41.24, 19.72), "C2": (32.61, 7.97, 36.10, 10.03), "C3": (68.93, 24.72, 71.98, 26.28),
    "C4": (71.46, 28.375, 74.95, 30.425), "C5": (7.25, 28.17, 10.74, 30.22), "C6": (8.48, 31.09, 10.39, 32.11),
    "C7": (30.13, 8.69, 32.03, 9.71), "C8": (125.5, 18.05, 126.5, 19.95), "C9": (103.07, 13.45, 105.12, 16.94),
    "C10": (114.5, 4.78, 115.5, 6.69), "C11": (117.09, 8.03, 118.1, 9.94), "C12": (122.94, 7.39, 124.85, 8.41),
    "C13": (109.08, 25.19, 110.99, 26.2), "C14": (104.91, 22.2, 106.82, 23.21),
    "C17": (49.62, 5.07, 51.18, 8.12), "C18": (51.22, 5.07, 52.78, 8.12),
    "C19": (52.82, 5.07, 54.38, 8.12), "C20": (57.68, 19.22, 60.72, 20.78), "C21": (56.03, 5.07, 57.57, 8.12),
    "C22": (54.43, 5.07, 55.97, 8.12), "C23": (57.62, 5.07, 59.18, 8.12), "C24": (59.22, 5.07, 60.78, 8.12),
    "C25": (49.35, 20.38, 52.84, 22.42), "C26": (53.88, 25.25, 55.93, 28.75), "C27": (56.12, 19.94, 57.68, 23.0),
    "C28": (45.69, 28.03, 48.75, 29.58), "D2": (53.71, 19.99, 56.09, 24.78), "D3": (55.97, 27.61, 60.76, 30.0),
    "D4": (48.81, 27.61, 53.59, 30.0), 
    # 2026-12-19: the display fuse F1 (Bourns MF-FSMF, 0603, 0.65 mm high at most), upright left of R19
    "F1": (58.03, 20.83, 59.57, 23.87),
    "Q1": (56.31, 23.86, 59.29, 26.14), "R1": (31.28, 23.56, 32.31, 25.51), "R2": (34.28, 21.66, 35.31, 23.61),
    "R3": (33.76, 18.98, 35.71, 20.02), "R4": (35.71, 18.98, 37.66, 20.02),
    "R6": (11.02, 27.75, 12.05, 29.7), "R7": (23.78, 4.46, 24.81, 6.41), "R8": (18.7, 27.72, 19.73, 29.67),
    "R9": (17.44, 4.4, 18.47, 6.35), "R10": (18.7, 4.4, 19.73, 6.35), "R11": (16.17, 4.4, 17.19, 6.35),
    "R14": (122.93, 8.78, 124.88, 9.81),
    "R15": (75.38, 28.56, 76.41, 30.51),
    "R18": (59.35, 24.70, 62.45, 26.30), "R19": (60.055, 21.125, 62.095, 24.625), "R20": (38.55, 14.48, 40.5, 15.52),
    "R21": (19.99, 27.44, 21.94, 28.47), "R22": (46.53, 22.38, 47.56, 24.33), "U1": (31.35, 19.48, 33.65, 22.92),
    "U2": (34.63, 16.0, 37.37, 18.69), "U3": (67.96, 26.31, 71.44, 30.5),
    # 2026-12-13 (evening), the USB input like Espressif's DevKit: U1, U2, C1, C2, R3, R4 moved or changed, C37 to C39
    # new; U10, R23, R24, C29, C33, C36 and R31 gone (compared with that board by courtyard)
    "C37": (37.4, 15.68, 38.41, 17.59), "C38": (33.59, 15.89, 34.6, 17.81), "C39": (32.68, 17.84, 34.59, 18.86),
    # on the sensor island since 2026-12-06/07: the bus's pull-ups at the BMP581's vias, the microphone (LGA,
    # 0.98 mm) with C30 and R25, the light sensor (0.6 mm) with C31
    "R12": (107.32, 26.89, 109.28, 27.92), "R13": (102.62, 24.69, 104.57, 25.72),
    "U11": (111.18, 26.5, 114.42, 30.59), "C30": (112.31, 30.59, 114.22, 31.61), "R25": (112.32, 25.19, 114.28, 26.22),
    "R47": (111.32, 24.03, 113.28, 25.07),
    "U12": (116.97, 0.73, 120.63, 4.17), "C31": (114.98, 2.55, 116.89, 3.55),   # C31 along the edge since 2026-12-09
    # 2026-12-08: the CC lines' resistors R26, R27 and C32 (USB-C source current on IO1), C33 at U1's supply
    # pin; R2 1.9 mm up for CC2's way out, R5 gone (SENS_EN on IO8)
    "R26": (27.93, 23.05, 28.96, 25.0), "R27": (27.93, 21.1, 28.96, 23.05), "C32": (22.63, 27.44, 24.54, 28.45),
    # 2026-12-09: the radar's 5 V switch U13 (TPS25200, as U10) with its limit R28 and C34, and R15 (its enable's
    # pull-down) beside it; the Qwiic port's U9, C15, C16, R16 and R17 are gone
    "U13": (76.66, 28.91, 79.25, 31.89), "R28": (76.5, 27.39, 78.45, 28.42), "C34": (79.38, 30.89, 81.29, 31.91),
    # LD2410S switch and bypass above the panel fold
    "U14": (72.53, 4.055, 75.52, 6.645), "C40": (71.495, 4.565, 72.505, 6.475),
    "C41": (76.095, 6.125, 77.105, 8.035),
    "R32": (75.535, 3.55, 76.565, 5.5), "R33": (76.635, 3.55, 77.665, 5.5),
    # the risk review's C35 (22 uF, 0805, at the radar's 5 V; C34 turned, C9 moved), the minor points' R29 and R30
    # (the microphone's series resistors) and C10 0.1 mm lower, the sensor rail's R21 and C32: compared with the
    # board of 2026-12-09 (C31 along the edge) by courtyard
    "C35": (94.0, 27.47, 97.5, 29.53), "R29": (19.83, 30.78, 21.78, 31.81), "R30": (13.92, 27.58, 15.88, 28.61),
    # USB input protection, board courtyard bounds in mm.
    "C42": (38.405, 26.825, 41.895, 28.875),
    "C46": (38.405, 29.025, 41.895, 31.075),
    "C43": (45.59, 24.47, 46.6, 26.38), "C49": (10.02, 6.09, 11.93, 7.1), "C50": (43.29, 23.17, 45.21, 24.17),   # 2026-12-25
    "C44": (43.425, 22.905, 45.475, 26.395),
    "D6": (40.4, 8.1, 43.8, 14.3), "U16": (28.95, 4.7, 32.25, 8.6),
    "D5": (45.755, 22.255, 48.145, 27.045),
    "R34": (35.725, 20.235, 37.675, 21.265),
    "R35": (37.825, 20.235, 39.775, 21.265),
    "R36": (35.625, 21.435, 37.575, 22.465),
    "R37": (37.825, 21.435, 39.775, 22.465),
    "R38": (35.625, 22.635, 37.575, 23.665),
    "R39": (37.825, 22.635, 39.775, 23.665),
    "R40": (40.675, 20.235, 42.625, 21.265),
    "R41": (40.675, 21.435, 42.625, 22.465),
    "R42": (45.49, 22.38, 46.51, 24.33),
    "R43": (43.275, 21.435, 45.225, 22.465),
    "U15": (40.255, 23.155, 43.245, 26.145),
    "R44": (33.745, 20.285, 35.695, 21.315),
    "R45": (42.200, 28.755, 45.650, 30.745),
    "R46": (42.200, 30.805, 45.650, 32.795),
    "C45": (46.455, 30.475, 49.945, 32.525),
    "C47": (50.055, 30.475, 53.545, 32.525),
}
LOW_HEIGHT = 1.45

# --- case -------------------------------------------------------------------------------
GAP = 0.3                    # board edge to wall: the routed edge is +-0.2 mm
WALL = 2.0
FRONT = 7.8                  # outer face of the front, above the board: 0.5 mm of air over the SCD41 at its largest
                             # (6.8 mm), 0.4 mm after the ISLAND_LIFT the island's rests leave (the third independent
                             # review's B4, 2026-12-08: at 7.5 the grille's inside stood 0.2 mm over such a part, less
                             # than the 0.3 mm the island could lift then). 7.5 until then; 7.2 and 0.2 mm until
                             # 2026-12-04, when the 1.0 case's grille touched the sensor. Kept at 7.8 when the rests
                             # came (Norman: make sure there is actual room on top)
PLATE = 1.2                  # front plate over the electronics and the panel
GRILLE = 0.5                 # front plate over the sensor chamber
AIR_BACK, BACK_PLATE = 3.5, 1.5
SEAM = -T
Z_BACK = SEAM - AIR_BACK - BACK_PLATE          # -6.6: the case is 14.4 mm deep
X0, Y0, X1, Y1 = -GAP, -GAP, W + GAP, H + GAP  # inner faces of the walls
STANDOFF = 0.3               # walls and posts stop this far from the board, so nothing clamps it
# Lip round the seam, as on the 1.0 case since 2026-12-04: the back shell's rim rises into a step inside the
# front shell's wall along the top, bottom and left walls. The right end has the hooks; the lip stops short
# of it so the back shell can still swing in on them.
# Flush with the back wall's inside: the step is open towards the room, so only its outer face and its
# top need room.
LIP_T, LIP_H, LIP_FIT = 0.9, 1.0, 0.1

# sensor chamber, as on the 1.0 case moved back by DX
PARTITION = (100.35, 101.15)                     # 0.8 mm, 0.35 mm of air to the slot's edges
FINS_Y = tuple((a + 0.6, b - 0.6) for a, b in SLOTS_Y)   # the mill leaves round corners
# The island rests against the front shell (2026-12-08, Norman). Until then every wall of the front stopped STANDOFF
# above it, and the island, held only by the back shell's pins in H3 and H4, could rise that far: on the 1.0 case's
# first print the grille touched the SCD41. Now a ledge on each of the partition's fins lies on the island's top along
# the slot's edge, up to LEDGE_X1 (0.7 mm onto the island, 0.5 with the slot's +-0.2), 4 mm long at the slot's far ends,
# beside the top and bottom bridges and clear of the parts (C9 5.7 mm away, R13 0.8 mm from ledge 2's corner; Norman:
# smaller than the fins), and the hood's closed wall comes down to the board under H3 (HOOD_REST, a strip the pre-order
# check found free of parts and bare copper). The island can then rise only by what the print leaves, ISLAND_LIFT
# (about one of its 0.1 mm layers). Nothing changes behind it: it keeps its room down to the posts, held, not clamped.
LEDGE_X1 = 102.2
LEDGE_Y = ((FINS_Y[0][0], FINS_Y[0][0] + 4.0), (FINS_Y[1][1] - 4.0, FINS_Y[1][1]))   # y 3.6 to 7.6, 26.4 to 30.4
ISLAND_LIFT = 0.1
CELL_WALL = (115.6, 116.4)                       # x; from the shelf to the bottom wall
SHELF = (12.7, 13.5)                           # y; from the cell wall to the end wall
VENT, GRID = 1.2, 2.4
SENSOR_X = tuple(round(x + DX, 1) for x in (51.2, 53.6, 56.0, 58.4, 60.8, 65.6, 68.0, 70.4, 72.8))

# SGP41 hood (2026-12-08; variant F of docs/research/microphone-and-light-sensor.md, the strips the second
# pre-order check found free of parts and bare copper): the grille is solid over x 115.6 to 126.3 above the shelf,
# and walls hang from it. Towards the top wall closed, down to STANDOFF above the board, from x 115.6 (C10's
# courtyard ends at 115.5); round H3 it steps down to y 5.4 (the back shell's pin ends at 5.0). Below, the shelf of
# the SHT45's cell closes it. Open towards the end wall. On the chamber's side a wall on the cell wall's line: it
# ended 4.0 mm above the board until the third independent review (Norman, 2026-12-08: 1.5 mm gaps on both sides
# closed it in too much; without that wall the grille's slots at x 110.4 and 112.8 saw the part, with the SCD41 drawn
# as a box). With the SCD41 drawn as Sensirion draws it, a base and a tapered cap, that gap let straight light from
# the top wall's vents at x 108 to 111 and from the grille's slots at x 103 to 111 onto the SGP41, crossing the wall's
# line from 0.8 to 3.9 mm above the board (the review's B2 had found two of them); a lower gap does not help. Since
# then the wall closes the hood from STANDOFF up to HOOD_SIDE_TOP and the hood is open above it, up to the grille:
# any ray from the chamber's vents or slots (z 7.3 at most, x 113.4 at most) to the SGP41's top crosses x 116.4 at
# 4.94 mm at most. check() traces the rays from every top-wall vent, grille slot and right end wall vent to the part.
HOOD_CLOSED = ((115.6, 4.3, 121.4, 5.1), (120.6, 4.3, 121.4, 6.2), (120.6, 5.4, 126.3, 6.2))
HOOD_SIDES = ((115.6, 5.1, 116.4, 12.7),)      # on the cell wall's line, from the closed wall to the shelf
HOOD_SIDE_TOP = 5.0
HOOD_X = (115.6, 126.3)
HOOD_REST = (120.6, 5.4, 126.3, 6.2)          # the closed wall's part below H3, down to the board (see LEDGE_X1)
# Labyrinth wall in the hood (the third independent review's B3, 2026-12-08): the hood is open towards the right
# end wall, whose vents at y 7.2, 9.6 and 12.0 saw the SGP41's top straight (5251 rays). A wall across the hood
# between the closed wall and the shelf, between C12/R14 (to x 124.88) and the end wall, from STANDOFF above the
# board up to BAFFLE_TOP: a ray from the vents' top (z 5.6 at the wall's inner face) to the SGP41's far edge
# (x 119.08, z 0.9) crosses x 125.1 at 4.34. Air comes over it: 2.9 mm up to the grille. Bridges between the closed
# wall and the shelf when printed.
BAFFLE_X, BAFFLE_TOP = (125.1, 125.9), 4.4
# Light sensor U12 (variant F): ceiling light falls through the top-wall vents at x 117.6 and 120.0, parallel to the
# board and past the sensor's face; a matte 45 degree wedge in the corner between the top wall, the front plate and
# the hood's closed wall turns it towards the board. Its face runs from the hood wall at WEDGE_LOW up to the top
# wall at WEDGE_LOW + 4.6, above the vents' top (5.6) so that they stay open; a ray through a vent at mid height
# meets it right above the sensor (y 2.45). The grille slots over it go. Print it in a light colour.
WEDGE_X = (116.8, 120.8)
WEDGE_LOW = 1.5              # as the hood's side gaps: 0.1 mm over the courtyards of C31 and U12 (as 1.45 mm boxes)


def grid(x0, x1):
    return tuple(round(x0 + GRID * i, 1) for i in range(round((x1 - x0) / GRID) + 1))


# electronics vents as the concept has them: the top wall leaves the buttons free, the bottom wall the USB opening.
# Since 2026-12-09 both run on over the radar's strip up to the partition (the LD2412 gives about 0.45 W there), and
# the top wall has them from x 40.8, where the Qwiic opening was (it left out x 26.4 to 48.0 until then)
TOP_X = grid(4.8, 24.0) + grid(40.8, 98.4) + SENSOR_X
BOTTOM_X = grid(4.8, 24.0) + grid(40.8, 98.4) + SENSOR_X
END_Y = grid(2.4, 31.2)
FRONT_VENT_Z = (0.4, 5.6)
BACK_VENT_Z = (-4.7, -2.3)

HOOKS_Y = ((0.6, 5.6), (28.4, 33.4))  # 5.0 mm wide (3.4 until 2026-12-04), clear of the end wall's vents
HOOK_PLAY = 0.2              # between the nose and the bar it catches: the nose's flat face is a 0.8 mm overhang
                             # and the bar a 5.5 mm bridge when printed, and both sag towards each other (the
                             # third independent review's B6, 2026-12-08). 0.1 from 2026-12-04 (with the flat face,
                             # not printed); 0.2 before, with the 45 degree face
# The back shell's right end wall has no vents beside the hooks: its hook pockets take those places.
END_Y_RIGHT = tuple(y for y in END_Y if not any(a - 1.5 < y < b + 1.5 for a, b in HOOKS_Y))
# The back shell has slots all round on the 2.4 mm grid (2026-12-04), x 4.8 to 124.8; none where the partition
# (100.8) or the cell wall (115.2, and the same in the top wall) meets a wall, none beside the hooks. The front
# shell has slots only where the back has them, and leaves some out: the buttons and the USB-C opening. At the right end it has them beside the hooks
# too, which hang below its wall.
BACK_X = tuple(x for x in grid(4.8, 124.8) if x not in (100.8, 115.2))
assert set(TOP_X) <= set(BACK_X) and set(BOTTOM_X) <= set(BACK_X)
KEYHOLES_X = (18.0, 57.0 + DX)  # 91 mm apart since the stretch (67 before), centred on the case (2026-12-09, Norman):
                                # the right one behind the island, where it was on the 103 mm board, its pocket closed

# display: window, lip and skirt
WINDOW = (VISIBLE[0] - 0.15, VISIBLE[1] - 0.15, VISIBLE[2] + 0.15, VISIBLE[3] + 0.15)
FOAM_MIN = 0.25              # 0.3 mm foam between the lip and the glass, pressed to this at least
LIP_Z = math.ceil(round((GLASS_TOP + FOAM_MIN) * 10, 6)) / 10     # 6.0 at FRAME_HEIGHT 4.75
LEDGE_Z = math.ceil(round((GLASS_TOP + 0.5) * 10, 6)) / 10        # over the driver chip: 6.3
BEZEL, BEZEL_W = 1.3, 0.78   # the window's edge slopes this deep into the front and this much wider at its face:
                             # about 60 degrees, steep to keep the bezel's edge away from the LED (2026-12-04);
                             # 1.0 and 0.6 until the front moved to 7.8 (2026-12-08), the same slope, so that 0.5 mm
                             # of straight edge still stands above the lip
SKIRT, SKIRT_GAP = 0.8, 0.2  # walls round the glass on the three closed sides, and their room to it
SKIRT_Z0 = FRAME_HEIGHT + 0.3

# buttons: BOOT a tab in the top wall, RESET a pinhole (both on the buttons' axis, z 1.7)
BUTTON_Z = 1.7
TAB_W, SLIT, TAB_T = 4.0, 0.6, 0.8   # tab width, slits, the tab's thickness where it bends
NUB = 0.0                    # nub on the tab, past the wall's inner face: 0, 0.1 or 0.2 (see the notes)
# Same estimated lever ratio and adverse stack as the previous enclosure.
# A 0.07 mm inward switch move costs that much stroke. Extend the relief
# in 0.1 mm print increments to reach Alps KRT-701 section 7.2 (0.4 mm).
# Add the removed thickness outside below the button, leaving 1 mm of wall.
TAB_RELIEF = 1.4
TAB_RIB = TAB_RELIEF - 1.0
TAB_STROKE = 0.29 - (SW_BOOT[1] - 1.83) + 0.56 * TAB_RIB
assert TAB_STROKE >= 0.40

# bracket: a deck under the panel's back on seven posts, pins in FH1 and FH2
DECK, RIM = 1.2, 2.5
RIBS_X = ((28.2, 31.2), (45.0, 48.0))          # across the panel, over the two middle feet
POST_MAX, POST_INSET = 3.6, 0.3
PIN_D, PIN_LEN = 2.0, 1.2                      # in the 2.2 mm holes, ending 0.4 mm short of the back

# posts of the back shell under the board, behind the bracket's posts where no test pad is in the way
SUPPORTS = FRAME_HOLES + ((29.7, 13.0), (48.3, 19.9), (62.5, 28.9), (21.6, 2.4))
SUPPORT_D = 3.0

# Microphone U11 (2026-12-08): its port (the board's 0.5 mm hole, 112.8 / 29.25) opens into a channel in the back
# shell that runs straight down to the bottom wall's vent at x 112.8, as wide as that vent (FUNNEL_W at the port and
# at the wall), from the vents' lower edge up to the board; the board's back closes it from above. Its walls reach
# the board's back (no foam, Norman): until the third independent review (B5, 2026-12-08) they stopped 0.1 mm short
# like the posts, a slit of about 1.2 mm2 into the island's back room, and TDK asks for a good seal between the
# board and the case (AN-1003, p. 3). The board's thickness (1.6 +-10 %) leaves up to 0.16 mm or lifts the island
# as much, which stays under the front shell's 0.3 mm. Where the channel runs past the board's edge to the wall, a
# roof closes it towards the gap round the board. Widened for a while to 1.4 mm at the port and 2.0 mm at the wall
# through a 2.0 mm square opening; back to the vent's width the same day, so that the opening looks like the other
# vents (Norman). The
# second pre-order check found a corridor 2.0 mm wide free of any copper from the port to y 32.7 and 4.0 mm free of
# bare copper to the edge. Port to the wall's outer face about 7 mm: a quarter wave rings at about 12 kHz, above
# the 8 kHz the firmware's 16 kHz sampling uses. No gasket is drawn (TDK's AN-1003 asks for the smallest path).
MIC_PORT = (112.8, 29.25)
FUNNEL_W, DUCT_WALL = (VENT, VENT), 0.8
DUCT_ROOF = (H - 0.3, 0.5)      # from y 33.7 (the routed edge's -0.2 and 0.1 more) to the wall, 0.5 mm thick


def box(x0, y0, x1, y1, z0, z1):
    return Pos((x0 + x1) / 2, -(y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def xbox(xs, y0, y1, z0, z1):
    return box(xs[0], y0, xs[1], y1, z0, z1)


def cyl(x, y, d, z0, z1):
    return Pos(x, -y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def ycyl(x, z, d, y0, y1):
    """Cylinder along y, from y0 to y1."""
    return Pos(x, -(y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def part_box(v):
    z0, z1 = (0, v[4]) if not isinstance(v[4], tuple) else v[4]
    return box(*v[:4], z0, z1)


def plate_slot(x, y0, y1, z0, z1):
    """Vent through the front plate: centre line from y0 to y1, round ends."""
    return [box(x - VENT / 2, y0, x + VENT / 2, y1, z0, z1), cyl(x, y0, VENT, z0, z1), cyl(x, y1, VENT, z0, z1)]


def wall_slot(axis, at, a0, a1, z0, z1):
    """Vent through a wall, upright, round ends. axis "y": top or bottom wall at x = at,
    through y a0..a1; axis "x": end wall at y = at, through x a0..a1."""
    r = VENT / 2
    if axis == "y":
        ends = [Pos(at, -(a0 + a1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, a1 - a0) for z in (z0 + r, z1 - r)]
        return [box(at - r, a0, at + r, a1, z0 + r, z1 - r)] + ends
    ends = [Pos((a0 + a1) / 2, -at, z) * Rot(0, 90, 0) * Cylinder(r, a1 - a0) for z in (z0 + r, z1 - r)]
    return [box(a0, at - r, a1, at + r, z0 + r, z1 - r)] + ends


def _place(solid, axis, lo):
    """Move an extruded prism so that it starts at `lo` along `axis`, whichever way it was extruded."""
    bb = solid.bounding_box()
    if axis == "x":
        return Pos(lo - bb.min.X, 0, 0) * solid
    return Pos(0, -lo - bb.max.Y, 0) * solid


def seam_ring(out, inn, z0, z1, x_end, breaks):
    """Band along the inside of the walls, from `inn` to `out` outside their inner faces, rounded at
    the outer corners like the outline, from z0 to z1, up to x_end; gaps at `breaks` (x0, x1, wall)."""
    o = GAP + out
    ring = Pos(W / 2, -H / 2, z0) * extrude(RectangleRounded(W + 2 * o, H + 2 * o, o), z1 - z0)
    ring -= box(X0 - inn, Y0 - inn, X1 + inn, Y1 + inn, z0 - 1, z1 + 1)
    ring -= box(x_end, Y0 - 5, X1 + 5, Y1 + 5, z0 - 1, z1 + 1)
    for x0, x1, wall in breaks:
        ring -= box(x0, Y0 - 5, x1, Y0 + 1, z0 - 1, z1 + 1) if wall == "top" else box(x0, Y1 - 1, x1, Y1 + 5, z0 - 1, z1 + 1)
    return ring


# where the lip stops: the USB opening is open at the seam (the plug's grip reaches down to it), and the
# BOOT tab's lower end must be free to move in
LIP_BREAKS = ((USB_X - 7.0, USB_X + 7.0, "bottom"),
              (SW_BOOT[0] - TAB_W / 2 - SLIT - 0.5, SW_BOOT[0] + TAB_W / 2 + SLIT + 0.5, "top"))


def lip():
    return seam_ring(LIP_T, 0, SEAM, SEAM + LIP_H, X1 - 1.5, LIP_BREAKS)


def rebate():
    """The step in the front shell's wall the lip goes into, LIP_FIT of room outside and above."""
    return seam_ring(LIP_T + LIP_FIT, 0, SEAM, SEAM + LIP_H + LIP_FIT, X1,
                     tuple((a + LIP_FIT, b - LIP_FIT, w) for a, b, w in LIP_BREAKS))


def prism_xz(points, y0, y1):
    """Polygon in x/z, from y0 to y1 (board y)."""
    face = Plane.XZ * Polygon(*points, align=None)
    return _place(extrude(face, y1 - y0), "y", y0)


def prism_yz(points, x0, x1):
    """Polygon in (board y, z), from x0 to x1."""
    face = Plane.YZ * Polygon(*[(-y, z) for y, z in points], align=None)
    return _place(extrude(face, x1 - x0), "x", x0)


def shell_block(z0, z1, chamfer_top):
    """The case's outline from z0 to z1, the outer edge of the face on the bed chamfered."""
    r = WALL + GAP
    blk = Pos(W / 2, -H / 2, z0) * extrude(RectangleRounded(W + 2 * r, H + 2 * r, r), z1 - z0)
    return chamfer(blk.edges().group_by(Axis.Z)[-1 if chamfer_top else 0], 0.5)


def vents(top_x, bottom_x, left_y, right_y, z):
    cuts = []
    for x in top_x:
        cuts += wall_slot("y", x, Y0 - WALL - 1, Y0, *z)
    for x in bottom_x:
        cuts += wall_slot("y", x, Y1, Y1 + WALL + 1, *z)
    for y in left_y:
        cuts += wall_slot("x", y, X0 - WALL - 1, X0, *z)
    for y in right_y:
        cuts += wall_slot("x", y, X1, X1 + WALL + 1, *z)
    return cuts


def upper_slot_end(x):
    """Where a grille slot of the row above the shelf ends: None over the wedge, short of the hood's closed
    wall beside it, 12.0 elsewhere."""
    if x + VENT / 2 <= HOOD_X[0]:
        return 12.0
    if WEDGE_X[0] <= x - VENT / 2 and x + VENT / 2 <= WEDGE_X[1]:
        return None
    wall = min(y0 for x0, y0, x1, y1 in HOOD_CLOSED if x0 < x + VENT / 2 and x - VENT / 2 < x1)
    return round(wall - 0.2 - VENT / 2, 1)


def hood():
    zg = FRONT - GRILLE
    baffle = xbox(BAFFLE_X, HOOD_CLOSED[2][3], SHELF[0], STANDOFF, BAFFLE_TOP)
    return [box(*r, STANDOFF, zg) for r in HOOD_CLOSED] + [box(*r, STANDOFF, HOOD_SIDE_TOP) for r in HOOD_SIDES] +         [baffle, box(*HOOD_REST, 0, STANDOFF + 0.01)]


def island_rests():
    """Where the island lies against the front shell, in plan on its top: the ledges beside the slot and the hood's wall."""
    return [(SLOT_X[1], a, LEDGE_X1, b) for a, b in LEDGE_Y] + [HOOD_REST]


def scd41(base_t=0.6, cap_h=5.2):
    """The SCD41 as Sensirion draws it (SCD4x datasheet v1.7, figure 3): a 10.1 mm square base and a cap 8.5 mm
    wide at its foot, 7.8 at its top; by default at its smallest (base 0.8 -0.2, cap 5.5 -0.3), for the ray check."""
    x0, y0, x1, y1, _ = PARTS["U6 SCD41"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cap = Pos(cx, -cy, 0) * loft([Plane.XY.offset(base_t) * Rectangle(8.5, 8.5),
                                  Plane.XY.offset(base_t + cap_h) * Rectangle(7.8, 7.8)])
    return box(x0, y0, x1, y1, 0, base_t) + cap


def wedge():
    zg = FRONT - GRILLE
    wall = HOOD_CLOSED[0][1]
    return prism_yz([(wall, WEDGE_LOW), (wall, zg), (Y0, zg), (Y0, WEDGE_LOW + wall - Y0)], *WEDGE_X)


def front_shell():
    zi, zg = FRONT - PLATE, FRONT - GRILLE         # inner faces: 6.3 and 7.0
    assert LIP_Z <= zi, "the panel stands too high for the front plate"
    add, cut, holes = [], [], [rebate()]
    # two rooms; what stays between them is the partition, down to STANDOFF above the bridges
    cut += [box(X0, Y0, PARTITION[0], Y1, SEAM, zi), box(PARTITION[1], Y0, X1, Y1, SEAM, zg),
            xbox(PARTITION, Y0, Y1, SEAM, STANDOFF)]
    # its fins through the milled slot, to 0.2 mm past the board's back; the back shell's wall is 0.1 below
    add += [xbox(PARTITION, a, b, SEAM - 0.2, STANDOFF) for a, b in FINS_Y]
    # a ledge on each fin, on the island's top along the slot's edge (LEDGE_X1); its upper face at 45 degrees, so
    # that it prints without support
    x0 = PARTITION[1] - 0.01
    add += [prism_xz([(x0, 0), (LEDGE_X1, 0), (LEDGE_X1, 0.25), (x0, 0.25 + LEDGE_X1 - x0)], a, b) for a, b in LEDGE_Y]
    # SHT45 cell
    add += [xbox(CELL_WALL, SHELF[1], Y1, STANDOFF, zg), box(CELL_WALL[0], SHELF[0], X1, SHELF[1], STANDOFF, zg)]
    # grille: slots with round ends on the 2.4 mm grid, in three rows parted by two cross ties as
    # wide as the bars, so that no bar is free for more than 10.8 mm (as on the 1.0 case since its
    # first print). Above the shelf it is solid over the SGP41's hood: the slots over the wedge go, those
    # beside it end 0.2 mm short of the hood's closed wall
    for x in SENSOR_X:
        for y0, y1 in ((2.4, upper_slot_end(x)), (14.4, 19.2), (21.6, 31.2)):
            if y1 is not None:
                cut += plate_slot(x, y0, y1, zg, FRONT)
    add += hood() + [wedge()]
    cut += vents(TOP_X, BOTTOM_X, END_Y, END_Y, FRONT_VENT_Z)
    # display: the plate is the lip over the glass, 0.25 mm of foam above it on three sides. If the
    # panel stands lower, the lip comes down to it. Over the glass's ledge on the tail's side, where
    # the driver chip and the tail's bond are, no foam and 0.5 mm of room.
    px0, py0, px1, py1 = PANEL
    if LIP_Z < zi:
        add.append(box(px0 - SKIRT_GAP, py0 - SKIRT_GAP, WINDOW[2], py1 + SKIRT_GAP, LIP_Z, zi))
    cut.append(box(WINDOW[2], py0 - SKIRT_GAP, px1 + SKIRT_GAP, py1 + SKIRT_GAP, GLASS_TOP, LEDGE_Z))
    # the skirt round the glass holds it in place across; open on the tail's side apart from its corners
    g = SKIRT_GAP
    add += [box(px0 - g - SKIRT, py0 - g - SKIRT, px0 - g, py1 + g + SKIRT, SKIRT_Z0, zi),
            box(px0 - g, py0 - g - SKIRT, px1 + g + SKIRT, py0 - g, SKIRT_Z0, zi),
            box(px0 - g, py1 + g, px1 + g + SKIRT, py1 + g + SKIRT, SKIRT_Z0, zi),
            box(px1 + g, py0 - g, px1 + g + SKIRT, FOLD_ROOM[1] - 0.5, SKIRT_Z0, zi),
            box(px1 + g, FOLD_ROOM[3] + 0.5, px1 + g + SKIRT, py1 + g, SKIRT_Z0, zi)]
    holes.append(box(*WINDOW, zi - 1, FRONT + 1))
    # radar: the plate thinned to RADAR_PLATE from inside over both modules' outlines (flat outside); printed face
    # down, the pocket's floor is a top face
    cut += [box(*r, zi - 0.01, FRONT - RADAR_PLATE) for r in RADAR.values()]
    # bezel: the window's edge chamfered, BEZEL deep, so it opens 2 x BEZEL_W wider at the front face; prints
    # face down without support (each layer steps 0.06 mm in). A straight edge of 0.5 mm stays above the glass.
    w, h = WINDOW[2] - WINDOW[0], WINDOW[3] - WINDOW[1]
    zb = FRONT - BEZEL
    holes.append(Pos((WINDOW[0] + WINDOW[2]) / 2, -(WINDOW[1] + WINDOW[3]) / 2, 0) * loft(
        [Plane.XY.offset(zb) * Rectangle(w, h),
         Plane.XY.offset(FRONT + 0.5) * Rectangle(w + 2 * BEZEL_W * (BEZEL + 0.5) / BEZEL, h + 2 * BEZEL_W * (BEZEL + 0.5) / BEZEL)]))
    # screw bosses on H1 and H2: the board lies on them, M3 forms its thread in the 2.8 mm hole
    for x, y in HOLES[:2]:
        add.append(cyl(x, y, 6.4, 0, zi))
        holes.append(cyl(x, y, 2.8, 0, zi))
    # LED: a tube down to 0.45 mm above it, 0.4 mm of front left for the light to glow through. 2.8 mm across
    # with a 1.8 mm channel, so that it keeps 0.2 mm from the glass's edge like the skirt it joins
    add.append(cyl(*LED, 2.8, 0.8, zi))
    holes.append(cyl(*LED, 1.8, 0.8, FRONT - 0.4))
    # LED shroud (2026-12-04): a frame round the LED's pads from 0.2 mm above the board up to the tube, so the
    # LED's side light cannot get out under the tube into the case (on the first 1.0 print it came out of the
    # top wall's vents beside the LED)
    add.append(box(LED[0] - 1.6, LED[1] - 1.8, LED[0] + 1.6, LED[1] + 1.8, 0.2, 0.8)
               - box(LED[0] - 1.1, LED[1] - 1.3, LED[0] + 1.1, LED[1] + 1.3, 0, 1))
    # and a cap on it up to 1.2 mm (2026-12-08, Norman): the frame's inner corners lie 1.70 mm from the LED's axis,
    # outside the 2.8 mm tube, so its side light came out of four corner windows at z 0.8. The channel goes through
    add.append(box(LED[0] - 1.6, LED[1] - 1.8, LED[0] + 1.6, LED[1] + 1.8, 0.8, 1.2))
    # BOOT: a tab in the top wall, cut free by two slits open at the seam; it ends 0.5 mm above the
    # seam, clear of the back shell's wall. It is 0.8 mm thick where it bends (above the button) and the
    # wall's 2.0 mm at the button, with a 45 degree step between the two, so it prints without support.
    # Below the button (z 0.2) it is TAB_RELIEF thinner on its inside, so that its lower end meets the
    # board's edge only after 1.7 mm (see TAB_RELIEF); printed face down, that step faces up.
    bx = SW_BOOT[0]
    tx0, tx1 = bx - TAB_W / 2, bx + TAB_W / 2
    yo, yi = Y0 - WALL, Y0
    cut += [box(tx0 - SLIT, yo - 1, tx0, yi, SEAM, zi), box(tx1, yo - 1, tx1 + SLIT, yi, SEAM, zi),
            box(tx0 - SLIT, yo - 1, tx1 + SLIT, yi, SEAM, SEAM + 0.5)]
    step = WALL - TAB_T
    hinge_z = BUTTON_Z + 1.0 + 0.3                   # 0.3 above the button's top
    cut.append(prism_yz([(yi, hinge_z), (yi - step, hinge_z + step), (yi - step, zi + 0.01), (yi + 0.01, zi + 0.01),
                         (yi + 0.01, hinge_z)], tx0, tx1))
    cut.append(box(tx0, yi - TAB_RELIEF, tx1, yi + 0.01, SEAM, 0.2))
    # Face-down printing builds the 45 degree transition before the lower rib.
    add.append(prism_yz([(yo, 0.2 + TAB_RIB), (yo - TAB_RIB, 0.2),
                         (yo - TAB_RIB, SEAM + 0.5), (yo, SEAM + 0.5)], tx0, tx1))
    if NUB > 0:
        add.append(box(bx - 1.0, yi, bx + 1.0, yi + NUB, BUTTON_Z - 0.8, BUTTON_Z + 0.8))
    # RESET: a pinhole for a paperclip through the top wall, on the button's axis
    holes.append(ycyl(SW_RESET[0], BUTTON_Z, 1.6, yo - 1, yi))
    # USB-C: 13 x 7.2 mm for the plug's grip, open at the seam
    cut.append(box(USB_X - 6.5, Y1, USB_X + 6.5, Y1 + WALL + 1, SEAM, 5.6))
    # hooks at the right end: rigid, inside the back shell's end wall, a nose behind a bar of that wall.
    # Its holding face is flat, HOOK_PLAY under the bar: a 45 degree face (until 2026-12-04) slid along the
    # bar under a pull and pushed the hook inwards, and the first print's halves opened at this end. Printed,
    # the flat face is a 0.8 mm overhang.
    for a, b in HOOKS_Y:
        add.append(box(X1, a, X1 + 0.8, b, SEAM - 2.3, SEAM))
        add.append(prism_xz([(X1 + 0.8, SEAM - 0.8 - HOOK_PLAY), (X1 + 1.6, SEAM - 0.8 - HOOK_PLAY),
                             (X1 + 1.6, SEAM - 2.3), (X1 + 0.8, SEAM - 2.3)], a, b))
    return shell_block(SEAM, FRONT, True) - cut + add - holes


def funnel(w0, w1, y0, z0, z1):
    """Trapezoid in plan, centred on the microphone's port: w0 wide at y0, w1 at the wall's inner face."""
    mx = MIC_PORT[0]
    face = Plane.XY.offset(z0) * Polygon((mx - w0 / 2, -y0), (mx + w0 / 2, -y0), (mx + w1 / 2, -Y1), (mx - w1 / 2, -Y1),
                                         align=None)
    solid = extrude(face, z1 - z0)
    return Pos(0, 0, z0 - solid.bounding_box().min.Z) * solid     # the face may point either way


def island_pin(x, y):
    """Pin of the back shell in H3 or H4: 3.0 mm, through the board to 1.0 mm above its top face (2026-12-04:
    1.0 mm into the board before), so the board is set straight down onto them and cannot come off; a 0.5 mm
    taper at the tip helps it find them."""
    return cyl(x, y, 3.0, SEAM - 0.1, 0.5) + Pos(x, -y, 0.75) * Cone(1.5, 1.0, 0.5)


def back_shell():
    zi, top = Z_BACK + BACK_PLATE, SEAM - STANDOFF           # -5.1; walls and posts end at -1.9
    add, cut = [lip()], [box(X0, Y0, X1, Y1, zi, SEAM)]
    add += [xbox(PARTITION, Y0, Y1, zi, top),
            xbox(CELL_WALL, SHELF[1], Y1, zi, top), box(CELL_WALL[0], SHELF[0], X1, SHELF[1], zi, top)]
    # the same vents as the front shell, so that they line up (until 2026-12-04 the back left out those
    # beside the posts at H1 and H2); behind the posts they are open only from outside
    cut += vents(BACK_X, BACK_X, END_Y, END_Y_RIGHT, BACK_VENT_Z)
    holes = []
    # H1, H2: posts under the board, M3 x 8 from the back, its head sunk 3.2 mm. Two thin steps
    # above the head's seat let the printer bridge it (slot, then square, then the round hole).
    seat = Z_BACK + 3.2
    for x, y in HOLES[:2]:
        add.append(cyl(x, y, 8.0, zi, SEAM - 0.1))
        holes += [cyl(x, y, 3.4, Z_BACK, SEAM), cyl(x, y, 6.2, Z_BACK, seat),
                  box(x - 1.7, y - 3.1, x + 1.7, y + 3.1, seat, seat + 0.2) & cyl(x, y, 6.2, seat, seat + 0.2),
                  box(x - 1.7, y - 1.7, x + 1.7, y + 1.7, seat + 0.2, seat + 0.4)]
    # H3, H4 on the island: pins with 0.1 mm of room all round, no screws (they would clamp the island)
    for x, y in HOLES[2:]:
        add += [cyl(x, y, 4.2, zi, SEAM - 0.1), island_pin(x, y)]
    # posts behind the bracket's posts, so that the panel's stack does not bend the board
    for x, y in SUPPORTS:
        add.append(cyl(x, y, SUPPORT_D, zi, SEAM - 0.1))
    # the microphone's funnel from its port to the bottom wall
    mx, my = MIC_PORT
    w0, w1 = FUNNEL_W
    add.append(funnel(w0 + 2 * DUCT_WALL, w1 + 2 * DUCT_WALL, my - w0 / 2 - DUCT_WALL, zi, SEAM))
    holes.append(funnel(w0, w1, my - w0 / 2, BACK_VENT_Z[0], SEAM))      # the wall's own vent at x 112.8 lets it out
    # its roof where it runs past the board's edge, so that it does not open into the gap round the board
    roof = (box(mx - w1 / 2 - 0.05, DUCT_ROOF[0], mx + w1 / 2 + 0.05, Y1, SEAM - DUCT_ROOF[1], SEAM),)
    # keyholes: 8 mm for the screw's head, a 4 mm slot above it, a pocket the head slides up into,
    # closed towards the inside so that no air comes in from behind the case. Its lid is a bridge
    # nobody can reach to clean: 45 degree corners shorten it to 8 mm and give it 1.3 mm to hold on to
    for x in KEYHOLES_X:
        add.append(box(x - 5.3, 8.7, x + 5.3, 25.3, zi, SEAM - 0.1))
        zt = zi + 2.6
        holes += [prism_xz([(x - 4.5, zi), (x - 4.5, zt - 0.5), (x - 4.0, zt), (x + 4.0, zt),
                            (x + 4.5, zt - 0.5), (x + 4.5, zi)], 9.5, 24.5), cyl(x, 20.0, 8.0, Z_BACK, zi),
                  box(x - 2.0, 14.0, x + 2.0, 20.0, Z_BACK, zi), cyl(x, 14.0, 4.0, Z_BACK, zi)]
    # pockets for the front shell's hooks, each with a window whose upper edge is the bar they hold
    for a, b in HOOKS_Y:
        holes += [box(X1, a - 0.25, X1 + 1.0, b + 0.25, SEAM - 2.6, SEAM),
                  box(X1 + 1.0, a - 0.25, X1 + WALL + 1, b + 0.25, SEAM - 2.6, SEAM - 0.8)]
    return shell_block(Z_BACK, SEAM, False) - cut + add - holes + list(roof)


def post_rects():
    """The bracket's posts: in each foot's spot, POST_INSET inside it, at most POST_MAX across,
    centred on the frame hole where the spot has one."""
    rects = []
    for fx0, fy0, fx1, fy1 in FRAME_FEET:
        ax, ay = next(((x, y) for x, y in FRAME_HOLES if fx0 < x < fx1 and fy0 < y < fy1),
                      ((fx0 + fx1) / 2, (fy0 + fy1) / 2))
        h = POST_MAX / 2
        rects.append((max(fx0 + POST_INSET, ax - h), max(fy0 + POST_INSET, ay - h),
                      min(fx1 - POST_INSET, ax + h), min(fy1 - POST_INSET, ay + h)))
    return rects


def bracket():
    """Deck under the panel's back: a rim, two ribs and a pad on each post. Below the deck the
    room under the panel stays open from the bottom edge to the top edge. Open on the tail's side."""
    z0, z1 = FRAME_HEIGHT - DECK, FRAME_HEIGHT
    px0, py0, px1, py1 = PANEL
    px1 -= 0.2                                   # keeps the deck off the fold
    deck = box(px0, py0, px1, py1, z0, z1) - box(px0 + RIM, py0 + RIM, px1 - RIM, py1 - RIM, z0 - 1, z1 + 1)
    add = [xbox(r, py0, py1, z0, z1) for r in RIBS_X]
    for r in post_rects():
        add += [box(*r, z0, z1), box(*r, 0, z0)]
    add += [cyl(x, y, PIN_D, -PIN_LEN, 0) for x, y in FRAME_HOLES]
    return deck + add


def board():
    """Board with its parts as boxes, for the clearance check and the assembly file."""
    b = bare_board()
    return b + [part_box(v) for v in PARTS.values()] + [box(*r, 0, LOW_HEIGHT) for r in LOW_PARTS.values()]


def bare_board():
    return box(0, 0, W, H, -T, 0) - [xbox(SLOT_X, a, b, -T - 1, 1) for a, b in SLOTS_Y] \
        - [box(*c, -T - 1, 1) for c in (*TONGUE_CUTOUTS, ANTENNA_NOTCH)] - [cyl(x, y, 3.2, -T - 1, 1) for x, y in HOLES] \
        - [cyl(x, y, 2.2, -T - 1, 1) for x, y in FRAME_HOLES]


def panel():
    """Glass, and the room its tail's fold takes."""
    return [box(*PANEL, FRAME_HEIGHT, GLASS_TOP), box(*FOLD_ROOM, 0, GLASS_TOP)]


def check(front, back, brk, pcb):
    glass, fold = panel()
    solids = {"front shell": front, "back shell": back, "bracket": brk}
    for name, s in solids.items():
        assert s.is_valid and len(s.solids()) == 1, f"{name} is not one solid"
    pairs = [(a, b) for a in solids for b in solids if a < b] + \
            [(a, b) for a in solids for b in ("board", "glass", "fold")]
    others = dict(solids, board=pcb, glass=glass, fold=fold)
    for a, b in pairs:
        hit = others[a] & others[b]
        vol = 0 if hit is None else abs(hit.volume)
        assert vol < 1e-6, f"{a} cuts into the {b}: {vol:.3f} mm3"

    seat = Z_BACK + 3.2
    ways = {"LED light": (front, cyl(*LED, 1.7, 0.8, FRONT - 0.4)),
            "paperclip": (front, ycyl(SW_RESET[0], BUTTON_Z, 1.5, Y0 - WALL - 1, Y0)),
            "view through the window": (front, box(*VISIBLE, GLASS_TOP, FRONT + 1))}
    for i, (x, y) in enumerate(HOLES[:2], 1):
        ways[f"H{i} thread hole"] = (front, cyl(x, y, 2.7, 0, FRONT - PLATE))
        ways[f"H{i} screw"] = (back, cyl(x, y, 3.3, Z_BACK, SEAM))
        ways[f"H{i} screw head"] = (back, cyl(x, y, 6.1, Z_BACK, seat))
    for x in KEYHOLES_X:
        lid = box(x - 5, 9, x + 5, 25, Z_BACK + BACK_PLATE + 2.7, SEAM - 0.2)
        assert abs((back & lid).volume - lid.volume) < 1e-6, f"the keyhole pocket at x {x} is open towards the inside"
        ways[f"screw head in the keyhole pocket at x {x}"] = (back, box(x - 3.9, 9.6, x + 3.9, 24.4, Z_BACK + BACK_PLATE, Z_BACK + BACK_PLATE + 2.5))
    # the BOOT tab is free: nothing of the shell in its slits or below it
    bx = SW_BOOT[0]
    for sx in (bx - TAB_W / 2 - SLIT + 0.05, bx + TAB_W / 2 + 0.05):
        ways[f"BOOT slit at x {sx:.2f}"] = (front, box(sx, Y0 - WALL, sx + SLIT - 0.1, Y0, SEAM, FRONT - PLATE - 0.05))
    # and its lower end's room to the board's edge, below the button
    ways["BOOT tab's travel to the board's edge"] = (front, box(bx - TAB_W / 2 + 0.05, Y0 - TAB_RELIEF + 0.05,
                                                                bx + TAB_W / 2 - 0.05, 0, SEAM + 0.55, 0.15))
    # the microphone's way out: the duct from the port to the bottom wall, and through the wall's vent; above the
    # vent its roof closes it where it runs past the board's edge
    mx, my = MIC_PORT
    w0, w1 = FUNNEL_W
    ways["sound in the funnel"] = (back, box(mx - w0 / 2 + 0.05, my - w0 / 2 + 0.05, mx + w0 / 2 - 0.05, DUCT_ROOF[0],
                                             BACK_VENT_Z[0] + 0.05, SEAM))
    ways["sound in the funnel at the wall"] = (back, box(mx - w0 / 2 + 0.05, DUCT_ROOF[0], mx + w0 / 2 - 0.05, Y1,
                                                         BACK_VENT_Z[0] + 0.05, SEAM - DUCT_ROOF[1] - 0.05))
    roof = box(mx - w0 / 2 + 0.05, DUCT_ROOF[0] + 0.05, mx + w0 / 2 - 0.05, Y1 - 0.05, SEAM - DUCT_ROOF[1] + 0.05, SEAM - 0.05)
    assert abs((back & roof).volume - roof.volume) < 1e-6, "the microphone's channel is open past the board's edge"
    assert mx in BACK_X, "the microphone's channel needs the bottom wall's vent at its x"
    ways["sound through the bottom wall"] = (back, box(mx - 0.5, Y1 - 0.1, mx + 0.5, Y1 + WALL + 1, -4.0, -3.0))
    # the island lies against the front shell where it should rest on it: the shell fills the 0.05 mm above each rest
    for x0, y0, x1, y1 in island_rests():
        probe = box(x0 + 0.25, y0 + 0.05, x1 - 0.05, y1 - 0.05, 0, 0.05)
        hit = front & probe
        assert hit is not None and abs(hit.volume - probe.volume) < 1e-6, f"the island's rest at x {x0} / y {y0} does not reach it"
    # the LED's light leaves only by its channel: the shroud and its cap closed round the 1.8 mm channel
    cap = box(LED[0] - 1.55, LED[1] - 1.75, LED[0] + 1.55, LED[1] + 1.75, 0.85, 1.15) - cyl(*LED, 1.9, 0, 2)
    assert abs((front & cap).volume - cap.volume) < 1e-6, "the LED's shroud is open beside the tube"
    for name, (shell, probe) in ways.items():
        hit = shell & probe
        assert hit is None or abs(hit.volume) < 1e-6, f"the way for the {name} is blocked"
    zi = Z_BACK + BACK_PLATE
    ring = funnel(w0 + 2 * DUCT_WALL - 0.1, w1 + 2 * DUCT_WALL - 0.1, my - w0 / 2 - DUCT_WALL + 0.05, zi + 0.05, SEAM - 0.05) \
        - funnel(w0 + 0.1, w1 + 0.1, my - w0 / 2 - 0.05, zi, SEAM)
    assert abs((back & ring).volume - ring.volume) < 1e-6, "the microphone's funnel is open at a wall"
    # its walls reach the board's back (no slit), and nothing else of the back shell comes nearer than 0.1 mm
    duct = funnel(w0 + 2 * DUCT_WALL + 0.02, w1 + 2 * DUCT_WALL + 0.02, my - w0 / 2 - DUCT_WALL - 0.01, SEAM - 0.6, SEAM + 0.1)
    assert back.distance_to(bare_board()) < 1e-6, "the microphone's channel does not reach the board"
    rim = (back & duct).faces().filter_by(Axis.Z).sort_by(Axis.Z)[-1]
    assert abs(rim.center().Z - SEAM) < 1e-6, f"the channel's rim stands at z {rim.center().Z:.3f}, not on the board"

    # light: none straight from a top-wall vent or a grille slot onto the SGP41; the light sensor's way from the
    # vents to the wedge, and its view of the wedge's face, open
    def seen(shell, a, b):
        hit = shell & Edge.make_line((a[0], -a[1], a[2]), (b[0], -b[1], b[2]))
        return hit is None or sum(e.length for e in hit.edges()) < 1e-4
    sx0, sy0, sx1, sy1, sz = PARTS["U7 SGP41"]
    targets = [(x, y, sz) for x in (sx0, sx1) for y in (sy0, sy1)] + [((sx0 + sx1) / 2, (sy0 + sy1) / 2, sz)]
    zg = FRONT - GRILLE
    sources = [(x + dx, Y0, z) for x in SENSOR_X for dx in (-0.5, 0.5) for z in (0.6, 3.0, 5.4)]
    for x in SENSOR_X:
        end = upper_slot_end(x)
        sources += [(x, 13.8, zg)] + ([] if end is None else [(x + dx, y, zg) for dx in (-0.5, 0.5) for y in (1.9, end + 0.5)])
    # the right end wall's vents (the third independent review's B3), at the wall's inner face, up to their top; those
    # below the shelf open into the SHT45's cell, which the shelf closes from 0.3 mm above the board up
    sources += [(X1 - 0.01, y + dy, z) for y in END_Y if y < SHELF[1] for dy in (-0.5, 0.0, 0.5)
                for z in (0.5, 1.5, 3.0, 4.5, 5.5)]
    # the parts on the board are opaque too (the SCD41 stands between the chamber's vents and the hood's left side);
    # the SCD41 as Sensirion draws it, at its smallest, so that the most light passes it
    parts = Compound(children=[part_box(v) for k, v in PARTS.items() if k not in ("U7 SGP41", "U6 SCD41")] + [scd41()])
    rays = [(a, b) for a in sources for b in targets if seen(front, a, b) and seen(parts, a, b)]
    assert not rays, f"light falls straight onto the SGP41: {len(rays)} rays, {rays[:6]}"
    wall = HOOD_CLOSED[0][1]
    for x in (117.6, 120.0):
        assert seen(front, (x, Y0 - WALL - 0.1, 3.0), (x, 2.5, 3.0)), f"the vent at x {x} does not reach the wedge"
    ux, uy = 118.8, 2.45
    assert seen(front, (ux, uy, 0.7), (ux, uy, WEDGE_LOW + wall - uy - 0.05)), "the light sensor does not see the wedge"

    # the radar's pins below the board: nothing of the back shell within 1.0 mm of one, down to its back plate
    for x, y in RADAR_PINS:
        hit = back & cyl(x, y, 2.0, Z_BACK + BACK_PLATE + 0.01, SEAM)
        assert hit is None or abs(hit.volume) < 1e-6, f"the back shell stands under the radar's pin at {x:.2f} / {y}"
    # the front plate over the radar is RADAR_PLATE thick, and flat outside
    for r in RADAR.values():
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        probe = box(cx - 1, cy - 1, cx + 1, cy + 1, FRONT - RADAR_PLATE - 0.05, FRONT - RADAR_PLATE + 0.05)
        hit = front & probe
        assert hit is not None and abs(hit.volume - probe.volume / 2) < 1e-4, "the front over the radar is not RADAR_PLATE thick"
    for x, y in SUPPORTS:
        near = min(math.dist((x, y), p) for p in BACK_PADS) - SUPPORT_D / 2 - 0.5
        assert near >= 0.5, f"the back shell's post at {x} / {y} comes {near:.2f} mm near a test pad"

    def gap(shell, part):
        return round(shell.distance_to(part_box(PARTS[part])), 2)

    low = Compound(children=[box(*r, 0, LOW_HEIGHT) for r in LOW_PARTS.values()])
    island_low = Compound(children=[box(*r, 0, LOW_HEIGHT) for r in LOW_PARTS.values() if r[0] > SLOT_X[1]])
    found = {
        "grille over the SCD41": gap(front, "U6 SCD41"),
        "BOOT tab to its button": gap(front, "SW2 BOOT button"),
        "top wall to the RESET button": gap(front, "SW1 RESET button"),
        "LED shroud beside the LED": gap(front, "D1 LED"),
        "front shell to the module": gap(front, "U4 module"),
        "front shell to the USB-C shell": gap(front, "J1 USB-C"),
        "front shell to the LD2412": gap(front, "J6 LD2412"),
        "front shell to the LD2410S": gap(front, "J6 LD2410S"),
        "front shell to the SHT45": gap(front, "U5 SHT45"),
        "hood to the SGP41": gap(front, "U7 SGP41"),
        "front shell to the light sensor": round(front.distance_to(box(*LOW_PARTS["U12"], 0, 0.6)), 2),   # 0.6 mm high
        "front shell to the island's small parts": round(front.distance_to(island_low), 2),
        "front shell to the glass": round(front.distance_to(glass), 2),
        "front shell to the tail's fold": round(front.distance_to(fold), 2),
        "front shell to the bracket": round(front.distance_to(brk), 2),
        "bracket to the switches": min(gap(brk, "SW2 BOOT body"), gap(brk, "SW1 RESET body")),
        "bracket to the module": gap(brk, "U4 module"),
        "bracket to the USB-C shell": gap(brk, "J1 USB-C"),
        "bracket to J5": gap(brk, "J5 panel connector"),
        "bracket to the boost inductor": gap(brk, "L2 boost inductor"),
        "bracket to the buck inductor": gap(brk, "L1 buck inductor"),        # 2.1 mm high since 2026-12-13
        "bracket to the LED": gap(brk, "D1 LED"),
        "bracket to the small parts": round(brk.distance_to(low), 2),
        "bracket to the tail's fold": round(brk.distance_to(fold), 2),
        "back shell to the board": round((back - duct).distance_to(bare_board()), 2),
    }
    want = {"grille over the SCD41": ISLAND_LIFT + 0.4, "BOOT tab to its button": 0.05 - NUB, "top wall to the RESET button": 0.05,
            "LED shroud beside the LED": 0.25, "front shell to the glass": 0.2, "front shell to the bracket": 0.2,
            "bracket to the switches": 0.2, "bracket to the tail's fold": 0.2, "back shell to the board": 0.1,
            "front shell to the island's small parts": 0.1, "front shell to the light sensor": 0.1}
    for k, v in found.items():
        print(f"  {k:34s}{v:5.2f} mm")
        assert v >= want.get(k, 0.25) - 1e-6, f"{k}: {v} mm, wanted {want.get(k, 0.25)}"


def write_plate(path, parts, gap=10.0):
    """A 3MF with the parts as printed, side by side on the bed (one object each, named), for the slicer."""
    mesher, y = Mesher(), 0.0
    for name, s in parts:
        bb = s.bounding_box()
        placed = Pos(-bb.min.X - bb.size.X / 2, y - bb.min.Y, -bb.min.Z) * s
        mesher.add_shape(placed, linear_deflection=0.01, angular_deflection=0.1, part_number=name)
        y += bb.size.Y + gap
    mesher.write(str(path))


def preview(name, shape, view):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    visible, _ = shape.project_to_viewport(view)
    fig, ax = plt.subplots(figsize=(16, 9))
    for e in visible:
        pts = [e.position_at(t / 12) for t in range(13)]
        ax.plot([p.X for p in pts], [p.Y for p in pts], "k", lw=0.5)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(OUT / f"preview-{name}.png", dpi=110, bbox_inches="tight")
    plt.close(fig)


def main():
    front, back, brk, pcb = front_shell(), back_shell(), bracket(), board()
    check(front, back, brk, pcb)
    print(f"BOOT estimated adverse travel {TAB_STROKE:.3f} mm before the edge stop")
    # as printed: the front and the bracket face down, the back shell's back plate on the bed
    front_print = Rot(180, 0, 0) * Pos(0, 0, -FRONT) * front
    back_print = Pos(0, 0, -Z_BACK) * back
    bracket_print = Rot(180, 0, 0) * Pos(0, 0, -FRAME_HEIGHT) * brk
    for name, s in (("front-shell", front_print), ("back-shell", back_print), ("bracket", bracket_print)):
        export_step(s, str(OUT / f"{name}.step"))
        export_stl(s, str(OUT / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.1)
        bb = s.bounding_box()
        print(f"  {name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, {s.volume / 1000:.1f} cm3")
    export_step(Compound(children=[front, back, brk, pcb, *panel()[:1]]), str(OUT / "assembly.step"))
    # the three parts on one plate, as printed (the easel's plate is written by gen_stand.py)
    write_plate(OUT / "case-plate.3mf", (("front-shell", front_print), ("back-shell", back_print), ("bracket", bracket_print)))
    view = (W / 2 + 40, -120, 140)
    preview("front-inside", front_print, view)
    preview("front-outside", front, view)
    preview("back-inside", back_print, view)
    preview("back-outside", Rot(180, 0, 0) * back, view)
    preview("bracket", bracket_print, view)


if __name__ == "__main__":
    main()
