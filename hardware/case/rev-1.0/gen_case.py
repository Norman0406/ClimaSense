"""Printable case for the revision 1.0 board: a front shell and a back shell.

The sensor chamber is the one of the revision 2.0 case concept (docs/hardware/rev-2.0.md,
"Case concept"), moved 28 mm to the left, as the sensor island is between the two boards.
Notes, print settings and assembly: docs/hardware/rev-1.0-case.md.

    uv run --python 3.12 --with build123d --with matplotlib hardware/case/rev-1.0/gen_case.py

Writes front-shell / back-shell as STEP and STL, both lying as they are printed (outer face on
the bed), assembly.step with a dummy board, and preview-*.png. Fails if a shell touches the
board or a part, or if a clearance is not what the notes promise.

Coordinates as on the board: x from the antenna end, y down from the top edge, z up from the
board's component side (the board is z -1.6 to 0, the seam between the shells is its back).
Every z is a multiple of 0.1 mm: print with 0.1 mm layers (first layer 0.2 mm).
"""
from pathlib import Path

from build123d import (Axis, Box, Compound, Cone, Cylinder, Plane, Polygon, Pos, Rot,
                       RectangleRounded, chamfer, export_step, export_stl, extrude)

OUT = Path(__file__).resolve().parent

# --- board (hardware/rev-1.0/tools/gen_pcb.py) ------------------------------------------
W, H, T = 75.0, 34.0, 1.6
SLOT_X = (48.0, 49.5)
SLOTS_Y = ((3.0, 14.5), (19.5, 31.0))
TONGUE_CUTOUTS = ((64.5, 14.0, W + 1, 15.5), (64.5, 14.0, 66.0, 21.5), (66.0, 25.5, W + 1, 27.0))
HOLES = ((3.5, 3.5), (3.5, 30.5), (71.5, 3.5), (71.5, 30.5))      # H1..H4, 3.2 mm
SW_BOOT, SW_RESET, LED = (29.6, 4.5), (29.6, 13.5), (17.95, 2.1)
USB_X, QWIIC_X = 33.05, 43.5
# parts as boxes x0, y0, x1, y1, height (datasheet sizes, see tools/gen_models.py)
PARTS = {
    "U4 module": (0.3, 8.0, 25.8, 26.0, 3.25),
    "U6 SCD41": (51.95, 2.45, 62.05, 12.55, 6.5),
    "SW2 boot": (27.05, 1.95, 32.15, 7.05, 1.5),
    "SW1 reset": (27.05, 10.95, 32.15, 16.05, 1.5),
    "J1 USB-C": (28.58, 27.1, 37.52, 34.45, 3.26),
    "J2 Qwiic": (40.5, 0.67, 46.5, 5.0, 2.95),
    "D1 LED": (17.15, 1.3, 18.75, 2.9, 0.35),
    "U7 SGP41": (64.78, 8.78, 67.22, 11.22, 0.9),
    "U5 SHT45": (71.05, 18.25, 72.55, 19.75, 0.5),
    "U8 BMP580": (54.05, 24.0, 56.05, 26.0, 0.75),
    "everything else": (26.0, 7.5, 47.5, 26.5, 1.3),      # regulators, inductor, passives
}

# --- case -------------------------------------------------------------------------------
GAP = 0.3                    # board edge to wall: the routed edge is +-0.2 mm
WALL = 2.0
FRONT = 7.5                  # outer face of the front, above the board: 0.5 mm of air over the SCD41 (7.2 and
                             # 0.2 mm until 2026-12-04, when the first print's grille touched the sensor)
PLATE = 1.2                  # front plate over the electronics
GRILLE = 0.5                 # front plate over the sensor chamber
AIR_BACK, BACK_PLATE = 3.5, 1.5
SEAM = -T
Z_BACK = SEAM - AIR_BACK - BACK_PLATE          # -6.6: the case is 14.1 mm deep
X0, Y0, X1, Y1 = -GAP, -GAP, W + GAP, H + GAP  # inner faces of the walls
STANDOFF = 0.3               # walls and posts stop this far from the board, so nothing clamps it
# Lip round the seam (2026-12-04, the first print's halves shifted side to side): the back shell's rim
# rises into a step inside the front shell's wall along the top, bottom and left walls. The right end has
# the hooks; the lip stops short of it so the back shell can still swing in on them.
# Flush with the back wall's inside: the step is open towards the room, so only its outer face and its
# top need room.
LIP_T, LIP_H, LIP_FIT = 0.9, 1.0, 0.1

# sensor chamber, revision 2.0's numbers minus 28 mm
PARTITION = (48.35, 49.15)                     # 0.8 mm, 0.35 mm of air to the slot's edges
FINS_Y = tuple((a + 0.6, b - 0.6) for a, b in SLOTS_Y)   # the mill leaves round corners
CELL_WALL = (63.6, 64.4)                       # x; from the shelf to the bottom wall
SHELF = (12.7, 13.5)                           # y; from the cell wall to the end wall
VENT, GRID = 1.2, 2.4
SENSOR_X = (51.2, 53.6, 56.0, 58.4, 60.8, 65.6, 68.0, 70.4, 72.8)
TOP_X = tuple(round(4.8 + GRID * i, 1) for i in range(14)) + SENSOR_X       # 4.8 .. 36.0
# none beside the LED (16.8, 19.2), in either shell: the first print let its light out there
TOP_X_FRONT = tuple(x for x in TOP_X if abs(x - 17.95) > 2.5) + (38.4,)   # and one more left of the Qwiic opening
BOTTOM_X = tuple(round(4.8 + GRID * i, 1) for i in range(9)) + (43.2, 45.6) + SENSOR_X
END_Y = tuple(round(2.4 + GRID * i, 1) for i in range(13))                  # 2.4 .. 31.2
FRONT_VENT_Z = (0.4, 5.6)
BACK_VENT_Z = (-4.7, -2.3)

HOOKS_Y = ((0.6, 5.6), (28.4, 33.4))  # 5.0 mm wide (3.4 until 2026-12-04), clear of the end wall's vents
HOOK_PLAY = 0.1              # between the nose and the bar it catches (0.2 until 2026-12-04)
# The back shell's right end wall has no vents beside the hooks: its hook pockets take those places.
END_Y_RIGHT = tuple(y for y in END_Y if not any(a - 1.5 < y < b + 1.5 for a, b in HOOKS_Y))
# The back shell has slots all round on the 2.4 mm grid (2026-12-04): the electronics' from x 4.8 to 45.6,
# the sensor chamber's as the grille's columns; none where the partition (48.0) or the cell wall (63.2) meets
# a wall, none beside the hooks. The front shell has slots only where the back has them, and leaves some out:
# the USB-C and Qwiic openings, the LED. At the right end it has them beside the hooks too, which hang below
# its wall.
BACK_X = tuple(round(4.8 + GRID * i, 1) for i in range(18)) + SENSOR_X
assert set(TOP_X_FRONT) <= set(BACK_X) and set(BOTTOM_X) <= set(BACK_X)
KEYHOLES_X = (18.0, 57.0)
SUPPORT = (29.6, 9.0)        # post behind the buttons


def box(x0, y0, x1, y1, z0, z1):
    return Pos((x0 + x1) / 2, -(y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def xbox(xs, y0, y1, z0, z1):
    return box(xs[0], y0, xs[1], y1, z0, z1)


def cyl(x, y, d, z0, z1):
    return Pos(x, -y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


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


# where the lip stops: the USB opening is open at the seam, the plug's grip reaches down to it
LIP_BREAKS = ((USB_X - 7.0, USB_X + 7.0, "bottom"),)


def lip():
    return seam_ring(LIP_T, 0, SEAM, SEAM + LIP_H, X1 - 1.5, LIP_BREAKS)


def rebate():
    """The step in the front shell's wall the lip goes into, LIP_FIT of room outside and above."""
    return seam_ring(LIP_T + LIP_FIT, 0, SEAM, SEAM + LIP_H + LIP_FIT, X1,
                     tuple((a + LIP_FIT, b - LIP_FIT, w) for a, b, w in LIP_BREAKS))


def prism_xz(points, y0, y1):
    """Polygon in x/z, from y0 to y1. Points clockwise seen from the bottom edge, or it lands beside y1."""
    face = Plane.XZ * Polygon(*points, align=None)          # extrudes towards the board's top edge
    return Pos(0, -y1, 0) * extrude(face, y1 - y0)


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


def front_shell():
    zi, zg = FRONT - PLATE, FRONT - GRILLE         # inner faces: 6.3 and 7.0
    add, cut, holes = [], [], [rebate()]
    # two rooms; what stays between them is the partition, down to STANDOFF above the bridges
    cut += [box(X0, Y0, PARTITION[0], Y1, SEAM, zi), box(PARTITION[1], Y0, X1, Y1, SEAM, zg),
            xbox(PARTITION, Y0, Y1, SEAM, STANDOFF)]
    # its fins through the milled slot, to 0.2 mm past the board's back; the back shell's wall is 0.1 below
    add += [xbox(PARTITION, a, b, SEAM - 0.2, STANDOFF) for a, b in FINS_Y]
    # SHT45 cell
    add += [xbox(CELL_WALL, SHELF[1], Y1, STANDOFF, zg), box(CELL_WALL[0], SHELF[0], X1, SHELF[1], STANDOFF, zg)]
    # grille: slots with round ends on the 2.4 mm grid, in three rows parted by two cross ties as
    # wide as the bars, so that no bar is free for more than 10.8 mm (in the first print the
    # slots over the SCD41 were 29 mm long and their bars lifted off the bed). The upper tie is
    # the solid band over the shelf; the lower one mirrors it, so top and bottom row are alike. Above the shelf the two slots near the SGP41 stop early
    # (it must not see bright light)
    for x in SENSOR_X:
        top = 12.0 if x < 62 or x > 69 else 7.2
        for y0, y1 in ((2.4, top), (14.4, 19.2), (21.6, 31.2)):
            cut += plate_slot(x, y0, y1, zg, FRONT)
    cut += vents(TOP_X_FRONT, BOTTOM_X, END_Y, END_Y, FRONT_VENT_Z)
    # screw bosses on H1 and H2: the board lies on them, M3 forms its thread in the 2.8 mm hole
    for x, y in HOLES[:2]:
        add.append(cyl(x, y, 6.4, 0, zi))
        holes.append(cyl(x, y, 2.8, 0, zi))
    # LED: a tube down to 0.45 mm above it, 0.4 mm of front left for the light to glow through
    add.append(cyl(*LED, 4.0, 0.8, zi))
    # LED shroud (2026-12-04): a frame round the LED's pads from 0.2 mm above the board up to the tube, so the
    # LED's side light cannot get out under the tube into the case (on the first 1.0 print it came out of the
    # top wall's vents beside the LED)
    add.append(box(LED[0] - 1.6, LED[1] - 1.8, LED[0] + 1.6, LED[1] + 1.8, 0.2, 0.8)
               - box(LED[0] - 1.1, LED[1] - 1.3, LED[0] + 1.1, LED[1] + 1.3, 0, 1))
    holes.append(cyl(*LED, 2.0, 0.8, FRONT - 0.4))
    # RESET: a pinhole for a paperclip, guided down to the button
    add.append(cyl(*SW_RESET, 3.6, 1.9, zi))
    holes.append(cyl(*SW_RESET, 1.6, 1.9, FRONT))
    # BOOT: a tongue cut free by a 0.6 mm slit on three sides, with a post to 0.2 mm above the button
    bx, by = SW_BOOT
    cut += [box(bx - 3.8, by - 3.5, 43.0, by - 2.9, zi, FRONT), box(bx - 3.8, by + 2.9, 43.0, by + 3.5, zi, FRONT),
            box(bx - 3.8, by - 3.5, bx - 3.2, by + 3.5, zi, FRONT)]
    add.append(cyl(bx, by, 3.0, 1.7, zi))
    # USB-C: 13 x 7.2 mm for the plug's grip, open at the seam
    cut.append(box(USB_X - 6.5, Y1, USB_X + 6.5, Y1 + WALL + 1, SEAM, 5.6))
    # Qwiic: 8.0 x 4.4 mm in the top wall, a plug with its cable passes through
    cut.append(box(QWIIC_X - 4.0, Y0 - WALL - 1, QWIIC_X + 4.0, Y0, -0.2, 4.2))
    # hooks at the right end: rigid, inside the back shell's end wall, a nose behind a bar of that wall.
    # Its holding face is flat, HOOK_PLAY under the bar: a 45 degree face (until 2026-12-04) slid along the
    # bar under a pull and pushed the hook inwards, and the first print's halves opened at this end. Printed,
    # the flat face is a 0.8 mm overhang.
    for a, b in HOOKS_Y:
        add.append(box(X1, a, X1 + 0.8, b, SEAM - 2.3, SEAM))
        add.append(prism_xz([(X1 + 0.8, SEAM - 0.8 - HOOK_PLAY), (X1 + 1.6, SEAM - 0.8 - HOOK_PLAY),
                             (X1 + 1.6, SEAM - 2.3), (X1 + 0.8, SEAM - 2.3)], a, b))
    return shell_block(SEAM, FRONT, True) - cut + add - holes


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
    # H3, H4 on the island: pins with 0.1 mm of room all round (2.6 mm pins let the board slide),
    # no screws (they would clamp the island)
    for x, y in HOLES[2:]:
        add += [cyl(x, y, 4.2, zi, SEAM - 0.1), island_pin(x, y)]
    add.append(cyl(*SUPPORT, 3.0, zi, SEAM - 0.1))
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
    return shell_block(Z_BACK, SEAM, False) - cut + add - holes


def board():
    """Board with its parts as boxes, for the clearance check and the assembly file."""
    b = box(0, 0, W, H, -T, 0)
    cuts = [xbox(SLOT_X, a, b_, -T - 1, 1) for a, b_ in SLOTS_Y] + \
           [box(x0, y0, x1, y1, -T - 1, 1) for x0, y0, x1, y1 in TONGUE_CUTOUTS] + \
           [cyl(x, y, 3.2, -T - 1, 1) for x, y in HOLES]
    return b - cuts + [box(x0, y0, x1, y1, 0, h) for x0, y0, x1, y1, h in PARTS.values()]


def check(front, back, pcb):
    for name, s in (("front", front), ("back", back)):
        assert s.is_valid and len(s.solids()) == 1, f"{name} shell is not one solid"
        hit = (s & pcb)
        assert hit is None or abs(hit.volume) < 1e-6, f"{name} shell cuts into the board: {hit.volume:.3f} mm3"
    assert (front & back) is None or abs((front & back).volume) < 1e-6, "the shells overlap"
    seat = Z_BACK + 3.2
    ways = {"LED light": (front, cyl(*LED, 1.9, 0.8, FRONT - 0.4)), "paperclip": (front, cyl(*SW_RESET, 1.5, 1.9, FRONT))}
    for i, (x, y) in enumerate(HOLES[:2], 1):
        ways[f"H{i} thread hole"] = (front, cyl(x, y, 2.7, 0, FRONT - PLATE))
        ways[f"H{i} screw"] = (back, cyl(x, y, 3.3, Z_BACK, SEAM))
        ways[f"H{i} screw head"] = (back, cyl(x, y, 6.1, Z_BACK, seat))
    for x in KEYHOLES_X:
        lid = box(x - 5, 9, x + 5, 25, Z_BACK + BACK_PLATE + 2.7, SEAM - 0.2)
        assert abs((back & lid).volume - lid.volume) < 1e-6, f"the keyhole pocket at x {x} is open towards the inside"
        ways[f"screw head in the keyhole pocket at x {x}"] = (back, box(x - 3.9, 9.6, x + 3.9, 24.4, Z_BACK + BACK_PLATE, Z_BACK + BACK_PLATE + 2.5))
    for name, (shell, probe) in ways.items():
        hit = shell & probe
        assert hit is None or abs(hit.volume) < 1e-6, f"the way for the {name} is blocked"

    def gap(shell, part):
        x0, y0, x1, y1, h = PARTS[part]
        return round(shell.distance_to(box(x0, y0, x1, y1, 0, h)), 2)

    bare = box(0, 0, W, H, -T, 0) - [xbox(SLOT_X, a, b, -T - 1, 1) for a, b in SLOTS_Y] \
        - [box(*c, -T - 1, 1) for c in TONGUE_CUTOUTS] - [cyl(x, y, 3.2, -T - 1, 1) for x, y in HOLES]
    found = {
        "grille over the SCD41": gap(front, "U6 SCD41"),
        "BOOT post over its button": gap(front, "SW2 boot"),
        "RESET tube over its button": gap(front, "SW1 reset"),
        "LED shroud beside the LED": gap(front, "D1 LED"),
        "front shell to the module": gap(front, "U4 module"),
        "front shell to the USB-C shell": gap(front, "J1 USB-C"),
        "front shell to the Qwiic header": gap(front, "J2 Qwiic"),
        "front shell to the SHT45": gap(front, "U5 SHT45"),
        "back shell to the board": round(back.distance_to(bare), 2),
    }
    want = {"grille over the SCD41": STANDOFF + 0.2, "BOOT post over its button": 0.2, "RESET tube over its button": 0.4,
            "LED shroud beside the LED": 0.25, "back shell to the board": 0.1}
    for k, v in found.items():
        print(f"  {k:34s}{v:5.2f} mm")
        assert v >= want.get(k, 0.25) - 1e-6, f"{k}: {v} mm, wanted {want.get(k, 0.25)}"


def preview(name, shape, view):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    visible, _ = shape.project_to_viewport(view)
    fig, ax = plt.subplots(figsize=(14, 9))
    for e in visible:
        pts = [e.position_at(t / 12) for t in range(13)]
        ax.plot([p.X for p in pts], [p.Y for p in pts], "k", lw=0.5)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(OUT / f"preview-{name}.png", dpi=110, bbox_inches="tight")
    plt.close(fig)


def main():
    front, back, pcb = front_shell(), back_shell(), board()
    check(front, back, pcb)
    # as printed: outer face on the bed
    front_print = Rot(180, 0, 0) * Pos(0, 0, -FRONT) * front
    back_print = Pos(0, 0, -Z_BACK) * back
    for name, s in (("front-shell", front_print), ("back-shell", back_print)):
        export_step(s, str(OUT / f"{name}.step"))
        export_stl(s, str(OUT / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.1)
        bb = s.bounding_box()
        print(f"  {name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, {s.volume / 1000:.1f} cm3")
    export_step(Compound(children=[front, back, pcb]), str(OUT / "assembly.step"))
    preview("front-inside", front_print, (60, -90, 110))
    preview("front-outside", front, (60, -90, 110))
    preview("back-inside", back_print, (60, -90, 110))
    preview("back-outside", Rot(180, 0, 0) * back, (60, -90, 110))


if __name__ == "__main__":
    main()
