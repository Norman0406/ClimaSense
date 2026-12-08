"""Desk easel for the revision 2.0 case: a draft, not printed.

The case hangs on the easel by the two keyholes in its back shell, as it does on two screws in a
wall: landscape, USB down, leaning back by TILT, its lowest edge LIFT above the desk so that an
angled USB-C plug has room under the bottom wall and the vents in that wall stay open. Nothing on
the case changes. The cable runs back between the two arms, over the bar that joins them. Notes:
docs/hardware/rev-2.0-case.md, "Desk easel".

    uv run --python 3.12 --with build123d --with matplotlib hardware/case/rev-2.0/gen_stand.py

Writes stand.step / stand.stl, standing as it is printed (base on the bed, no supports),
stand-assembly.step with the case's shells on it, and preview-stand-*.png. Fails if the easel
touches the case where it sits, if the case cannot be slid on and lifted off, if the hooks do not
hold it, if the plug or the cable has no room, or if a face overhangs by more than MAX_OVERHANG.

The case and its keyholes come from gen_case.py. Two frames: the hooks are drawn in the case's
frame (x, board y, z as in gen_case.py) and moved with SEAT; everything else is drawn where it
stands: x as on the board, y towards the back, z up from the desk.
"""
import math
from pathlib import Path

import numpy as np
from build123d import (Box, Compound, Cylinder, Plane, Polygon, Pos, Rectangle, RectangleRounded, Rot,
                       export_step, export_stl, extrude, loft, offset)

import gen_case as case

OUT = Path(__file__).resolve().parent

# --- how the case stands -------------------------------------------------------------------
TILT = 18.0                  # degrees the case leans back
LIFT = 15.0                  # desk to the case's lowest edge; an angled plug needs about 13 mm under the wall
PLUG = 13.0                  # room kept free under the USB opening, along the plug
PLUG_FLOOR = 2.0             # the plug's room ends at least this far above the desk

# --- hooks (case frame); the keyhole is gen_case.py's: 8 mm hole at y 20, 4 mm slot up to y 14,
#     1.5 mm plate, pocket 2.6 mm deep and 9 mm wide behind it ----------------------------------
HOLE_Y, SLOT_Y = 20.0, 14.0
NECK_W = 3.6                 # in the 4.0 mm slot
SEAT_Y = SLOT_Y - 0.2        # the neck's round top sits in the slot's round end
NECK_Y1 = 17.0               # the neck's lower end at the easel's face
PLAY = 0.3                   # plate to the head's back
HEAD_T = 2.0                 # 0.3 mm short of the pocket's lid
HEAD_R, HEAD_X = 3.7, 3.3    # the head: a 7.4 mm disc cut to 6.6 mm across, through the 8 mm hole
SLIDE = HOLE_Y - SEAT_Y      # the case goes on 6.2 mm higher and slides down
OVERHANG = 42.0              # the hooks' undersides, from the vertical as printed
WING = 0.8                   # the head's sides rise by this per mm outwards (case frame)
EMBED = 0.5                  # parts drawn into each other by this, so that they join

# --- easel (as it stands) ------------------------------------------------------------------------
ARM_W = 10.0                 # each arm, centred on its keyhole
U_TOP = -8.5                 # the arms end here (case frame, -y): 1.6 mm above the heads
TOP_LAND = 5.0
RIM = 5.0                    # the arms are frames this wide
BASE_T = 3.0
Y_FRONT, Y_BACK = -18.0, 36.0    # the runners: 4.6 mm in front of the case's front edge, and behind
BAR = 10.0                   # the bar that joins the runners at the back
CORNER = 4.0                 # the base's outer corners; the arms' feet end before them
MAX_OVERHANG = 47.0          # degrees from the vertical; steeper faces need supports

ROT = 90.0 - TILT
C, S = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))
BOTTOM = -(case.Y1 + case.WALL)                 # the bottom wall's outer face, as -y
TZ = LIFT - min(BOTTOM * S + z * C for z in (case.Z_BACK, case.FRONT))
TY = -(BOTTOM * C - case.Z_BACK * S)            # y 0 is the case's lower back edge
SEAT = Pos(0, TY, TZ) * Rot(ROT, 0, 0)
Z_HEAD0 = case.Z_BACK + case.BACK_PLATE + PLAY
Z_HEAD1 = Z_HEAD0 + HEAD_T
RISE = 1 / math.tan(math.radians(TILT + OVERHANG))   # the undersides' rise per mm away from the face


def to_world(my, mz):
    """(-y, z) of the case's frame to (y, z) where it stands."""
    return my * C - mz * S + TY, my * S + mz * C + TZ


def hook(kx):
    """Neck through the slot and a head behind the plate, in the case's frame. The undersides are
    planes that rise away from the easel's face and from the neck, so that it prints standing."""
    z0 = case.Z_BACK - EMBED
    neck = case.cyl(kx, SEAT_Y, NECK_W, z0, Z_HEAD1) + \
        case.box(kx - NECK_W / 2, SEAT_Y, kx + NECK_W / 2, NECK_Y1, z0, Z_HEAD1)
    head = case.cyl(kx, SEAT_Y, 2 * HEAD_R, Z_HEAD0, Z_HEAD1) & \
        case.box(kx - HEAD_X, 0, kx + HEAD_X, 40, Z_HEAD0 - 1, Z_HEAD1 + 1)

    def under(z):
        yb, far = NECK_Y1 - RISE * (z - case.Z_BACK), 6.0
        side = yb - WING * (far - NECK_W / 2)
        return Pos(0, 0, z) * Polygon((kx - far, 0), (kx + far, 0), (kx + far, -side), (kx + NECK_W / 2, -yb),
                                      (kx - NECK_W / 2, -yb), (kx - far, -side), align=None)

    return (neck + head) & loft([under(z0 - 0.1), under(Z_HEAD1 + 0.1)])


def arm(kx):
    """A frame in y/z: its front edge is the plane of the case's back, from the runner up to U_TOP."""
    z_a = BASE_T - EMBED
    a = to_world((z_a - TZ - case.Z_BACK * C) / S, case.Z_BACK)
    b = to_world(U_TOP, case.Z_BACK)
    outline = Polygon(a, b, (b[0] + TOP_LAND, b[1]), (Y_BACK - CORNER - 1.0, z_a), align=None)
    solid = extrude(Plane.YZ * (outline - offset(outline, -RIM)), ARM_W)
    return Pos(kx - ARM_W / 2 - solid.bounding_box().min.X, 0, 0) * solid


def base():
    x0, x1 = case.KEYHOLES_X[0] - ARM_W / 2, case.KEYHOLES_X[1] + ARM_W / 2
    outer = Pos((x0 + x1) / 2, (Y_FRONT + Y_BACK) / 2) * RectangleRounded(x1 - x0, Y_BACK - Y_FRONT, CORNER)
    y1 = Y_BACK - BAR
    inner = Pos((x0 + x1) / 2, (Y_FRONT - 1 + y1) / 2) * Rectangle(x1 - x0 - 2 * ARM_W, y1 - Y_FRONT + 1)
    return extrude(outer - inner, BASE_T)


def stand():
    s = base()
    for kx in case.KEYHOLES_X:
        s = s + arm(kx) + SEAT * hook(kx)
    return s


def plug_room():
    """The room under the USB opening, in the case's frame moved to where it stands."""
    wall = case.Y1 + case.WALL
    return SEAT * case.box(case.USB_X - 6.5, wall, case.USB_X + 6.5, wall + PLUG, case.SEAM, 5.6)


def plug_and_cable():
    """An angled plug and its cable, for the pictures and for the check of the cable's way back."""
    wall = case.Y1 + case.WALL
    body = SEAT * case.box(case.USB_X - 6.0, wall, case.USB_X + 6.0, wall + PLUG - 2.0, -1.7, 4.9)
    y, z = to_world(-(wall + PLUG - 5.0), 1.6)
    end = Y_BACK + 25.0
    cable = Pos(case.USB_X, (y + end) / 2, z) * Rot(90, 0, 0) * Cylinder(1.9, end - y)
    return body, cable


def volume(a, b):
    hit = a & b
    return 0 if hit is None else abs(hit.volume)


def mesh(shape):
    vs, ts = shape.tessellate(0.05, 0.15)
    v, t = np.array([(p.X, p.Y, p.Z) for p in vs]), np.array(ts, dtype=int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    if np.einsum("ij,ij->i", a, np.cross(b, c)).sum() < 0:      # normals must point outwards
        t = t[:, ::-1]
    return v, t


def steep_area(shape):
    """Area of the faces that overhang by more than MAX_OVERHANG as the shape stands, bed face left out."""
    v, t = mesh(shape)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    ok = area > 1e-9
    nz, zc = n[ok, 2] / (2 * area[ok]), (a[ok, 2] + b[ok, 2] + c[ok, 2]) / 3
    return area[ok][(nz < -math.sin(math.radians(MAX_OVERHANG))) & (zc > 0.05)].sum()


def check(st, front, back):
    assert st.is_valid and len(st.solids()) == 1, "the easel is not one solid"
    bb = st.bounding_box()
    assert abs(bb.min.Z) < 1e-6, "the easel does not stand on z 0"
    seated = {"front shell": SEAT * front, "back shell": SEAT * back}
    for name, s in seated.items():
        assert volume(st, s) < 1e-6, f"the easel cuts into the {name}"
    # on and off: SLIDE up along its back, then away from the easel
    for d in (0.25, 0.5, 0.75, 1.0):
        assert volume(st, SEAT * Pos(0, d * SLIDE, 0) * back) < 1e-6, f"the case does not slide: stuck {d * SLIDE:.1f} mm up"
    for d in (1.0, 2.0, 3.0, 4.5):
        assert volume(st, SEAT * Pos(0, SLIDE, d) * back) < 1e-6, f"the case does not lift off: stuck {d} mm out"
    held = volume(st, SEAT * Pos(0, 0, 1.0) * back)
    assert held > 1.0, "the hooks do not hold the seated case"
    print(f"  pulled 1 mm off its seat, the plate meets {held:.1f} mm3 of the heads")

    room = plug_room()
    low = room.bounding_box().min.Z
    assert low >= PLUG_FLOOR, f"the plug's room ends {low:.1f} mm above the desk"
    assert volume(st, room) < 1e-6, "the easel is in the plug's way"
    cable = plug_and_cable()[1]
    assert volume(st, cable) < 1e-6, "the easel is in the cable's way"
    for name, s in seated.items():
        assert volume(cable, s) < 1e-6, f"the cable runs through the {name}"

    centre = Compound(children=list(seated.values())).center().Y
    assert Y_FRONT + 8 < centre < Y_BACK - 8, f"the case's centre at y {centre:.1f} is too near the base's end"
    steep = steep_area(st)
    assert steep < 0.5, f"{steep:.1f} mm2 of the easel overhang by more than {MAX_OVERHANG} degrees"

    top = max(to_world(-(case.Y0 - case.WALL), z)[1] for z in (case.Z_BACK, case.FRONT))
    print(f"  plug's room ends {low:.1f} mm above the desk; the case's top edge is {top:.1f} mm up")
    print(f"  case's centre {centre - Y_FRONT:.1f} mm behind the runners' front end, {Y_BACK - centre:.1f} mm before their back end")
    print(f"  stand: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, {st.volume / 1000:.1f} cm3")


_MESHES = {}


def render(name, parts, eye, scale=9, ss=2, margin=4.0):
    """Shaded picture, parallel projection, seen from `eye` (a direction, z up): a depth buffer over
    the parts' triangles, flat shading, dark lines where depth, part or direction jumps."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.image

    w = np.array(eye, float) / np.linalg.norm(eye)
    u = np.cross((0, 0, 1), w)
    u /= np.linalg.norm(u)
    basis = np.array([u, np.cross(w, u), w])
    light = np.array([-0.45, 0.55, 0.70]) / np.linalg.norm([-0.45, 0.55, 0.70]) @ basis
    todo = []
    for shape, colour in parts:
        if id(shape) not in _MESHES:
            _MESHES[id(shape)] = mesh(shape)
        v, t = _MESHES[id(shape)]
        todo.append((v @ basis.T, v, t, np.array(colour)))
    lo = np.min([p[:, :2].min(axis=0) for p, *_ in todo], axis=0) - margin
    hi = np.max([p[:, :2].max(axis=0) for p, *_ in todo], axis=0) + margin
    k = scale * ss
    wpx, hpx = int((hi[0] - lo[0]) * k), int((hi[1] - lo[1]) * k)
    depth = np.full((hpx, wpx), -1e9)
    img = np.ones((hpx, wpx, 3))
    normal = np.zeros((hpx, wpx, 3))
    part = np.zeros((hpx, wpx), int)
    for i, (p, v, t, colour) in enumerate(todo, 1):
        n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        length = np.linalg.norm(n, axis=1)
        sx, sy, sz = (p[:, 0] - lo[0]) * k, (hi[1] - p[:, 1]) * k, p[:, 2]
        for j in np.nonzero((length > 1e-12) & (n @ w > 0))[0]:
            i0, i1, i2 = t[j]
            x0, x1, x2, y0, y1, y2 = sx[i0], sx[i1], sx[i2], sy[i0], sy[i1], sy[i2]
            xa, xb = max(int(min(x0, x1, x2)), 0), min(int(max(x0, x1, x2)) + 1, wpx - 1)
            ya, yb = max(int(min(y0, y1, y2)), 0), min(int(max(y0, y1, y2)) + 1, hpx - 1)
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if xa > xb or ya > yb or abs(den) < 1e-12:
                continue
            gx, gy = np.meshgrid(np.arange(xa, xb + 1) + 0.5, np.arange(ya, yb + 1) + 0.5)
            a = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
            b = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
            c = 1 - a - b
            z = a * sz[i0] + b * sz[i1] + c * sz[i2]
            win = (slice(ya, yb + 1), slice(xa, xb + 1))
            m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6) & (z > depth[win])
            unit = n[j] / length[j]
            depth[win][m] = z[m]
            img[win][m] = colour * (0.42 + 0.58 * max(float(unit @ light), 0.0))
            normal[win][m] = unit
            part[win][m] = i
    edge = np.zeros((hpx, wpx), bool)
    for axis in (0, 1):
        jump = (np.abs(np.diff(depth, axis=axis)) > 0.7) | (np.diff(part, axis=axis) != 0)
        near = np.take(normal, range(1, normal.shape[axis]), axis) * np.take(normal, range(normal.shape[axis] - 1), axis)
        jump |= (near.sum(axis=2) < 0.8) & (np.take(part, range(1, part.shape[axis]), axis) > 0)
        pad = [(0, 0), (0, 0)]
        pad[axis] = (0, 1)
        jump = np.pad(jump, pad)
        edge |= jump | np.roll(jump, 1, axis=axis)
    img[edge] *= 0.3
    img = img[:hpx // ss * ss, :wpx // ss * ss].reshape(hpx // ss, ss, wpx // ss, ss, 3).mean(axis=(1, 3))
    matplotlib.image.imsave(OUT / f"preview-stand-{name}.png", np.clip(img, 0, 1))


def main():
    front, back, st = case.front_shell(), case.back_shell(), stand()
    check(st, front, back)
    export_step(st, str(OUT / "stand.step"))
    export_stl(st, str(OUT / "stand.stl"), tolerance=0.01, angular_tolerance=0.1)
    case.write_plate(OUT / "stand-plate.3mf", (("stand", st),))
    shells = [SEAT * front, SEAT * back]
    export_step(Compound(children=[st, *shells]), str(OUT / "stand-assembly.step"))

    shell, easel, dark = (0.93, 0.93, 0.90), (0.33, 0.74, 0.62), (0.27, 0.27, 0.30)
    x = sum(case.KEYHOLES_X) / 2
    desk = Pos(x, (Y_FRONT + Y_BACK) / 2, -1.0) * Box(150, 100, 2.0)
    glass = SEAT * case.panel()[0]
    plug, cable = plug_and_cable()
    scene = [(desk, (0.84, 0.80, 0.74)), (st, easel), (shells[0], shell), (shells[1], shell),
             (glass, (0.80, 0.82, 0.78)), (plug, dark), (cable, dark)]
    render("front", scene, (-0.55, -1.0, 0.42))
    render("back", scene, (0.65, 1.0, 0.50))
    render("side", scene[1:], (1.0, 0.0, 0.0))
    render("alone", [(st, easel)], (-0.6, -1.0, 0.55), scale=12)


if __name__ == "__main__":
    main()
