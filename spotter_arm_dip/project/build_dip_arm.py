"""
SPOTTER + DIP ARM (VERSION 2: handle holes every 1.5 in, 20 of them) for a 3x3 in rack, 5/8 in side-to-side holes.
Each arm = 2 identical laser-cut plates (1/4 in A36 HRP&O, flat, no bends) straddling the upright; a haunch
(taper) makes the plate tall at the rack and 3 in tall along the handle holes.
  - rack end: 5 pin holes (5/8 in hitch pins) 2 in apart: 3 in a vertical column + 2 more in a row to the right of the bottom hole
  - arm: 3 in tall, a row of 1 in holes every 2 in for Mutant Metals handles (1 in thread, 15 in steel handle)
  - spacer bolts keep the 78 mm gap
Run:  python build_dip_arm.py     (needs build_both.py and render_flat_views.py next to it)
Output: dip_arm/  plate.dxf, assembly.step, folded-down view, labeled + clean views, load table
"""
import os
import math
import functools
import numpy as np
import cadquery as cq
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from shapely import affinity

import build_both as bb
import render_flat_views as rv
import logo_cut as lc

IN = 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "dip_arm")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ parameters (mm)
T = 6.35                    # 1/4 in plate (cut only, no bends); 0.188 in (4.75) also works with the same DXF
UP = 76.2                   # 3 in upright
WALL = 3.0                  # ASSUMED upright wall (11 gauge): measure yours
GAP = UP + 1.8              # 78 mm between the plates
PIN_D, PIN_HOLE = 15.875, 17.0          # 5/8 in hitch pins; 17.0 mm = 0.56 mm clearance per side on the 4 non-hinge holes (pin must line up with the rack holes through 4 holes in a row)
HINGE_HOLE = 16.5                       # the bottom pin hole of the column is the hinge/reference: kept snug (0.31 mm per side)
PIN_ZS = [0.0, -2 * IN, -4 * IN]        # 3 pin holes, 2 in apart, vertical column
NEW_PIN_HOLES = [(2 * IN, PIN_ZS[2]), (4 * IN, PIN_ZS[2])]   # v2 revision: 2 more 5/8 in holes, same height as the bottom hole, 2 in apart, to the right
PIN_HOLES = [(0.0, z) for z in PIN_ZS] + NEW_PIN_HOLES


SLOT_W, SLOT_L = 17.0, 22.2          # the two END holes of the pin pattern are slots, 17.0 wide x 22.2 (7/8 in, standard short slot) long: +/-2.6 mm along the line of holes
SLOTS = {(0.0, 0.0): 90.0,             # top hole of the column: vertical slot (long axis along the column)
         (4 * IN, PIN_ZS[2]): 0.0}     # right-hand hole of the bottom row: horizontal slot (long axis along the row)


def slot_angle(x, z):
    for (sx, sz), ang in SLOTS.items():
        if abs(x - sx) < 1e-6 and abs(z - sz) < 1e-6:
            return ang
    return None


def pin_dia(x, z):
    """Diameter (or slot width) of the pin hole at (x, z)."""
    if slot_angle(x, z) is not None:
        return SLOT_W
    return HINGE_HOLE if (abs(x) < 1e-6 and abs(z - PIN_ZS[2]) < 1e-6) else PIN_HOLE


def pin_hole_geom(x, z):
    """Shapely shape of the pin hole (a circle, or a stadium for the two slots)."""
    ang = slot_angle(x, z)
    if ang is None:
        return Point(x, z).buffer(pin_dia(x, z) / 2, 48)
    half = (SLOT_L - SLOT_W) / 2
    a, b = ((x, z - half), (x, z + half)) if ang == 90.0 else ((x - half, z), (x + half, z))
    return LineString([a, b]).buffer(SLOT_W / 2, 48)
BOLT_D, BOLT_HOLE, SPACER_OD = 9.525, 11.1, 15.875      # 3/8 in spacer bolts: they only hold the gap; 11.1 mm = 7/16 in standard clearance hole
HANDLE_HOLE = 27.0          # 1 in thread, 1-1/16 in = standard clearance hole (0.8 mm per side) so the stud passes both plates even if they sit a little off
HANDLE_D, HANDLE_LEN = 35.0, 15 * IN    # Mutant Metals: 1-3/8 in body, 15 in steel handle
X_FACE = UP / 2
X_TIP = X_FACE + 28.5 * IN  # 28.5 in arm: first-to-last handle hole = 26 in, tip 40.5 mm past the last hole (plate 31.5 in)
ARM_H = 3 * IN              # arm is 3 in tall
TOP_Z = 45.0
ARM_BOT = TOP_Z - ARM_H
ARM_ZC = (TOP_Z + ARM_BOT) / 2          # centre line of the handle holes
REAR_X, ROOT_FRONT_X = -X_FACE, 140.0       # rear edge flush with the upright's back face (x = -38.1)
LOW_Z = PIN_ZS[-1] - 40.0
X_HAUNCH = 300.0            # the plate is full height at the rack and tapers down to the 3 in arm by here
HOLE_PITCH = 1.0 * IN        # handle holes every 1 in. 27 mm holes at 25.4 mm overlap into a scalloped slot; every 4th position is left SOLID (a link) to tie the plate's top and bottom strips together
LINK_EVERY, N_POS, X_POS0 = 4, 27, 61.1
POS_X = [X_POS0 + HOLE_PITCH * k for k in range(N_POS)]                   # 27 positions, 1 in apart: first to last = 26 in
HOLE_X = [x for k, x in enumerate(POS_X) if k % LINK_EVERY != LINK_EVERY - 1]    # 21 holes
LINK_X = [x for k, x in enumerate(POS_X) if k % LINK_EVERY == LINK_EVERY - 1]    # 6 solid links
TOOTH_R = 2.0                 # radius on the steel tooth between two overlapping holes (was a sharp ~40 deg point)
SCALLOP = True                # plate strength comes from the finite-element model (plate_fe.py) instead of a net-section estimate
BAND_Z = (ARM_BOT + (ARM_ZC - HANDLE_HOLE / 2)) / 2          # centre of the metal band under the handle-hole row
SPACERS = [(62.0, -45.0)] + [(LINK_X[k], 32.5) for k in (1, 3, 5)]         # S1 at the rack end + three spacer bolts in the TOP band, directly above three of the solid links (hardware stays clear of the handles in the neighbouring holes)
SPACER_NAMES = ["S1", "L1", "L2", "L3"]            # L = above a link
LOGO_ON = False                                      # logo cancelled; set True to bring back the through-cut logo (needs logo_cut.py + logo_source.png)
LOGO_H, LOGO_CX, LOGO_CZ = 100.0, 155.0, -63.0      # logo laser-cut THROUGH the plate: 100 mm tall, centred at (155, -63) in the rack-end / haunch area
BAR_LB, DYN = 450.0, 2.5
N = 4.448


def plate_pts():
    return [(REAR_X, TOP_Z), (X_TIP, TOP_Z), (X_TIP, ARM_BOT), (X_HAUNCH, ARM_BOT),
            (ROOT_FRONT_X, LOW_Z), (REAR_X, LOW_Z)]


@functools.lru_cache(maxsize=None)
def _logo_cuts(mirror):
    """Cut shapes of the logo (bridged so the islands stay attached), placed on the plate. mirror=True reads correctly from the outside of the other plate."""
    if not LOGO_ON:
        return ()
    mm, _ = lc.to_mm(lc.traced_polygons(), LOGO_H)
    cut, _report, _black = lc.make_cuttable(mm)
    out = []
    for g in cut:
        g = affinity.scale(g, -1.0 if mirror else 1.0, 1.0, origin=(0, 0))
        out.append(affinity.translate(g, LOGO_CX, LOGO_CZ))
    return tuple(out)


def cusp_points():
    """Where two neighbouring handle holes meet: a steel tooth points into the slot there (top and bottom)."""
    half = math.sqrt((HANDLE_HOLE / 2) ** 2 - (HOLE_PITCH / 2) ** 2)
    pts = []
    xs = sorted(HOLE_X)
    for a_, b_ in zip(xs, xs[1:]):
        if abs((b_ - a_) - HOLE_PITCH) < 0.01:
            pts += [((a_ + b_) / 2, ARM_ZC + half), ((a_ + b_) / 2, ARM_ZC - half)]
    return pts


def plate_2d(mirror_logo=False):
    p = cq.Workplane("XY").polyline(plate_pts()).close().extrude(T)
    pts = plate_pts()
    for pt, r in ((pts[0], 30), (pts[1], 25), (pts[2], 25), (pts[3], 150), (pts[4], 100), (pts[5], 30)):
        p = bb.fillet_pts(p, [pt], r)
    round_std = [h for h in PIN_HOLES if slot_angle(*h) is None and pin_dia(*h) == PIN_HOLE]
    p = bb.drill_z(p, round_std, PIN_HOLE, T)
    p = bb.drill_z(p, [h for h in PIN_HOLES if pin_dia(*h) == HINGE_HOLE and slot_angle(*h) is None], HINGE_HOLE, T)
    for (sx, sz), ang in SLOTS.items():
        cutter = cq.Workplane("XY").workplane(offset=-1).center(sx, sz).slot2D(SLOT_L, SLOT_W, ang).extrude(T + 2)
        p = p.cut(cutter)
    for hx in HOLE_X:                                                  # one cut per hole: overlapping holes cut in one operation give a wrong solid
        p = bb.drill_z(p, [(hx, ARM_ZC)], HANDLE_HOLE, T)
    p = bb.fillet_pts(p, cusp_points(), TOOTH_R)                       # round the steel teeth between overlapping holes
    p = bb.drill_z(p, SPACERS, BOLT_HOLE, T)
    for g in _logo_cuts(mirror_logo):
        cutter = cq.Workplane("XY").workplane(offset=-1).polyline(list(g.exterior.coords)[:-1]).close().extrude(T + 2)
        for ring in g.interiors:
            cutter = cutter.cut(cq.Workplane("XY").workplane(offset=-2).polyline(list(ring.coords)[:-1]).close().extrude(T + 4))
        p = p.cut(cutter)
    return p


def plate_shape(mirror_logo=False, with_logo=True):
    """The plate as a shapely polygon (outline, every hole, the logo) for section-property calculations."""
    outline = Polygon(plate_pts()).buffer(-25).buffer(25).buffer(150).buffer(-150)
    holes = [pin_hole_geom(x, z) for (x, z) in PIN_HOLES] \
        + [Point(x, ARM_ZC).buffer(HANDLE_HOLE / 2, 32) for x in HOLE_X] \
        + [Point(x, z).buffer(BOLT_HOLE / 2, 32) for (x, z) in SPACERS]
    s_ = outline.difference(unary_union(holes)).buffer(-TOOTH_R).buffer(TOOTH_R)        # opening = round the steel teeth
    if with_logo and LOGO_ON:
        s_ = s_.difference(unary_union(_logo_cuts(mirror_logo)))
    return s_


def net_Z(shape, x):
    """Elastic section modulus (mm3) of the plate's NET cross-section at x (every hole and the logo removed)."""
    inter = shape.intersection(LineString([(x, -400), (x, 400)]))
    segs = [(min(c[1] for c in g.coords), max(c[1] for c in g.coords)) for g in (inter.geoms if hasattr(inter, "geoms") else [inter]) if g.length > 0]
    A = sum(b - a for a, b in segs)
    yc = sum((b - a) * (a + b) / 2 for a, b in segs) / A
    I = sum((b - a) ** 3 / 12 + (b - a) * ((a + b) / 2 - yc) ** 2 for a, b in segs)
    return T * I / max(max(b for a, b in segs) - yc, yc - min(a for a, b in segs))


def plate_area():
    return plate_shape().area


def splines_to_arcs(path, expect_r=None):
    """CadQuery exports the rounded tooth tips as splines; they are true circular arcs, so rewrite them as ARC entities
    (arcs and lines are the safest geometry for a laser-cutting upload)."""
    import ezdxf
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()
    n = 0
    for e in list(msp.query("SPLINE")):
        pts = list(e.flattening(0.002))
        a, b, c = pts[0], pts[len(pts) // 2], pts[-1]
        ax_, ay_, bx_, by_, cx_, cy_ = a[0], a[1], b[0], b[1], c[0], c[1]
        dd = 2 * (ax_ * (by_ - cy_) + bx_ * (cy_ - ay_) + cx_ * (ay_ - by_))
        ux = ((ax_ ** 2 + ay_ ** 2) * (by_ - cy_) + (bx_ ** 2 + by_ ** 2) * (cy_ - ay_) + (cx_ ** 2 + cy_ ** 2) * (ay_ - by_)) / dd
        uy = ((ax_ ** 2 + ay_ ** 2) * (cx_ - bx_) + (bx_ ** 2 + by_ ** 2) * (ax_ - cx_) + (cx_ ** 2 + cy_ ** 2) * (bx_ - ax_)) / dd
        r = math.hypot(ax_ - ux, ay_ - uy)
        ang = lambda p: math.degrees(math.atan2(p[1] - uy, p[0] - ux)) % 360
        sa, ma, ea = ang(a), ang(b), ang(c)
        ccw_span = lambda s_, e_: (e_ - s_) % 360
        # an ARC runs counter-clockwise: pick the endpoint order for which the middle point lies on the arc
        if ccw_span(sa, ma) <= ccw_span(sa, ea):
            start, end = sa, ea
        else:
            start, end = ea, sa
        msp.add_arc((ux, uy), r, start, end, dxfattribs={"layer": e.dxf.layer})
        msp.delete_entity(e)
        n += 1
    doc.saveas(path)
    return n


def plate_height(x):
    """Plate height (top edge to bottom edge) at x: full height at the rack end, taper (haunch), then 3 in."""
    full = TOP_Z - LOW_Z
    if x <= ROOT_FRONT_X:
        return full
    if x >= X_HAUNCH:
        return ARM_H
    f = (x - ROOT_FRONT_X) / (X_HAUNCH - ROOT_FRONT_X)
    return full + f * (ARM_H - full)


# ------------------------------------------------------------------ load tables (hand calculations)
def tables():
    FY_WALL = 345.0
    wall_nominal = 1.8 * FY_WALL * PIN_D * WALL           # N per wall (bearing with limited hole deformation)
    wall_allow = wall_nominal / 2.0
    out = {}
    F = BAR_LB * DYN * N
    x_load = X_FACE + 22 * IN
    span = abs(PIN_ZS[-1])                                # 4 in between the outer pins
    if SCALLOP:
        import plate_fe
        fe_rows = dict(plate_fe.capacities())
        worst = plate_fe.spotter()
    else:
        shape = plate_shape()
        xs = np.arange(60.0, X_TIP - 6, 2.0)
        Zn = {x: net_Z(shape, x) for x in xs}
        worst = max(F * (x_load - x) / (2 * Zn[x]) for x in xs if x < x_load - 2)
    out["spotter: plate bending, worst section along the arm (MPa)"] = worst
    R = F * x_load / span
    out["spotter: horizontal force on the outer pin (kN)"] = R / 1000
    out["spotter: safety factor on wall bearing, 450 lb x 2.5"] = wall_nominal / (R / 2)
    out["spotter: safety factor on wall bearing, plain 450 lb"] = wall_nominal / (R / 2 / DYN)
    out["spotter: plate tear-out behind the pin, per plate (MPa; shear yield ~145)"] = (R / 2) / (2 * (-REAR_X - PIN_HOLE / 2) * T)
    e, s = 150.0, GAP + T
    a, b = (e + s) / s, e / s
    rows = []
    for x_h in HOLE_X:
        # largest handle load P so that no section of the NEAR plate between the rack and the handle exceeds 250/1.5 MPa
        P_plate = fe_rows[x_h] if SCALLOP else (min((250 / 1.5) * Zn[x] / (a * (x_h - x)) / N for x in xs if x < x_h - 8) if x_h > 70 else 9999.0)       # scalloped plate: finite-element model; otherwise NET section
        P_wall = wall_allow * span / (a * x_h) / N
        rows.append((x_h, P_plate, P_wall, min(P_plate, P_wall)))
    out["dip rows"] = rows
    out["near/far plate factor"] = (a, b)
    return out


# ------------------------------------------------------------------ 3D
def cyl_y(r, y0, y1, x, z):
    return cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def tube_y(ro, ri, y0, y1, x, z):
    return cyl_y(ro, y0, y1, x, z).cut(cyl_y(ri, y0 - 1, y1 + 1, x, z))


def build():
    p2d = plate_2d(False)
    p2d_m = plate_2d(True) if LOGO_ON else p2d
    cq.exporters.exportDXF(p2d.faces("<Z"), os.path.join(OUT, "plate.dxf"))
    splines_to_arcs(os.path.join(OUT, "plate.dxf"))
    if LOGO_ON:
        cq.exporters.exportDXF(p2d_m.faces("<Z"), os.path.join(OUT, "plate_mirror_logo.dxf"))
    rot = lambda s: s.rotate((0, 0, 0), (1, 0, 0), 90)
    left = rot(p2d.val()).translate((0, -GAP / 2, 0))
    right = rot(p2d_m.val()).translate((0, GAP / 2 + T, 0))
    zlo, zhi = -340.0, 270.0
    outer = cq.Solid.makeBox(UP, UP, zhi - zlo, cq.Vector(-UP / 2, -UP / 2, zlo))
    inner = cq.Solid.makeBox(UP - 2 * WALL, UP - 2 * WALL, zhi - zlo + 2, cq.Vector(-UP / 2 + WALL, -UP / 2 + WALL, zlo - 1))
    upr = outer.cut(inner)
    k = int(zlo // 50.8)
    while k * 50.8 < zhi:
        z = k * 50.8
        if zlo + 10 < z < zhi - 10:
            upr = upr.cut(cyl_y(8.1, -UP, UP, 0, z))
        k += 1
    gold, silver, steel = (0.85, 0.65, 0.2), (0.80, 0.82, 0.86), (0.55, 0.57, 0.62)
    parts = [("plate_left", left, (0.28, 0.40, 0.66)), ("plate_right", right, (0.30, 0.46, 0.72)),
             ("rack_upright_3x3", upr, (0.45, 0.45, 0.48))]
    for i, z in enumerate(PIN_ZS):
        parts.append((f"hitch_pin_{i+1}", cyl_y(PIN_D / 2, -57.15, 57.15, 0, z), silver))
    for i, (sx, sz) in enumerate(SPACERS):
        parts.append((f"spacer_bolt_{i+1}", cyl_y(BOLT_D / 2, -(GAP / 2 + T + 12), GAP / 2 + T + 12, sx, sz), gold))
        parts.append((f"spacer_tube_{i+1}", tube_y(SPACER_OD / 2, BOLT_D / 2 + 0.05, -GAP / 2, GAP / 2, sx, sz), gold))
    # two dip handles: shoulder on the left plate's outer face, 1 in thread through both plates, knob on the right plate
    y_out = -(GAP / 2 + T)
    stud = GAP + 2 * T + 22.0
    for i, hx in enumerate((HOLE_X[0], HOLE_X[-1])):
        body = cyl_y(HANDLE_D / 2, y_out - (HANDLE_LEN - stud), y_out, hx, ARM_ZC)
        thread = cyl_y(12.5, y_out, y_out + stud, hx, ARM_ZC)
        parts.append((f"mutant_handle_15in_{i+1}", body.fuse(thread), steel))
        parts.append((f"knurled_knob_{i+1}", cyl_y(24.0, GAP / 2 + T, GAP / 2 + T + 16.0, hx, ARM_ZC).cut(cyl_y(12.5, GAP / 2 + T - 1, GAP / 2 + T + 17, hx, ARM_ZC)), (0.2, 0.2, 0.22)))
    bad = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            v = parts[i][1].intersect(parts[j][1]).Volume()
            if v > 1.0:
                bad.append((parts[i][0], parts[j][0], round(v, 1)))
    return parts, bad


LEGEND = {
    1: "Plate: 1/4\" steel, 4 per pair of arms, all identical",
    2: "Rack end: 5 pin holes, 5/8\", 2\" apart (2 are new)",
    3: "Hitch pins, 5/8\" x 4.5\" (top + bottom in normal use)",
    4: "3\"-tall arm, 1\" holes every 1\" with solid links",
    5: "Mutant Metals handle, 15\", through both plates",
    6: "Knurled knob on the far side (sold separately)",
    7: "Spacer bolt 3/8\" + tube (7 per arm)",
    8: "Your rack upright (3\" x 3\")",
    9: "Top edge of the arm (bar rests here for spotting)",
    10: "Haunch: plate tapers from tall at the rack to 3\" by 12 in out",
}
OL = GAP / 2 + T


def render_views(parts):
    rv.LEGEND = LEGEND
    rv.OUT_L = os.path.join(OUT, "views", "labeled")
    rv.OUT_C = os.path.join(OUT, "views", "clean")
    os.makedirs(rv.OUT_L, exist_ok=True)
    os.makedirs(rv.OUT_C, exist_ok=True)
    tris = rv.tessellate(parts)
    hx0, hx1 = HOLE_X[0], HOLE_X[-1]
    A = {
        1: (330, -OL, ARM_ZC + 14), 2: (0, -OL, PIN_ZS[1]), 3: (0, -57.15, PIN_ZS[0]), 4: (300, -OL, ARM_ZC - 28),
        5: (hx1, -OL - 150, ARM_ZC), 6: (hx0, GAP / 2 + T + 16, ARM_ZC), 7: (62, -(GAP / 2 + T + 12), -45),
        8: (0, -UP / 2, 215), 9: (480, -OL, TOP_Z), 10: (200, -OL, TOP_Z - plate_height(200) + 12),
    }
    rv.A = dict(A)
    up, dn, lf, rt = (0, 60), (0, -60), (-70, 0), (70, 0)
    ul, ur, dl, dr = (-60, 60), (60, 60), (-60, -60), (60, -60)
    views = [
        ("1_side_view.png", "View 1: side view. Rack upright on the left, arm points right; handle holes every 1\" (solid link every 4th)", 0, 0,
         (-130, 920), (-330, 200), tris,
         [(1, 1, up), (2, 2, ul), (3, 3, dl), (4, 4, dn), (7, 7, dr), (8, 8, ul), (9, 9, up), (10, 10, dn)], (14, 7.6)),
        ("2_iso_front_left.png", "View 2: 3D, from the front-left. Two handles stick out sideways through the plates", -32, 24,
         (-120, 830), (-480, 290), tris,
         [(1, 1, up), (2, 2, ul), (3, 3, dl), (5, 5, ur), (6, 6, ur), (7, 7, dr), (8, 8, ul), (9, 9, up), (10, 10, dl)], (15, 9.2)),
        ("3_top_view.png", "View 3: top view. Handles run across the arm; knobs on the far plate", 0, 90,
         (-130, 920), (-330, 160), tris,
         [(5, (hx1, -OL - 150, 0), up), (6, (hx0, GAP / 2 + T + 8, 0), up), (8, (0, 0, 270), up), (1, (330, -OL, 0), dn)],
         (14, 7.4)),
    ]
    for name, title, az, el, xl, yl, tr, labs, fs in views:
        labs2 = []
        for n, k, off in labs:
            if isinstance(k, tuple):
                rv.A[f"{name}:{n}"] = k
                k = f"{name}:{n}"
            labs2.append((n, k, off))
        rv.render(tr, name, title, az, el, xl, yl, labs2, fs, labeled=True)
        rv.render(tr, name, title, az, el, xl, yl, labs2, (fs[0] * 0.78, fs[1]), labeled=False)
        print("wrote", name)


# ------------------------------------------------------------------ fold-down: remove the upper pin(s), swing the arm down about the bottom pin
def make_upright(zlo, zhi):
    outer = cq.Solid.makeBox(UP, UP, zhi - zlo, cq.Vector(-UP / 2, -UP / 2, zlo))
    inner = cq.Solid.makeBox(UP - 2 * WALL, UP - 2 * WALL, zhi - zlo + 2, cq.Vector(-UP / 2 + WALL, -UP / 2 + WALL, zlo - 1))
    u = outer.cut(inner)
    k = int(zlo // 50.8)
    while k * 50.8 < zhi:
        z = k * 50.8
        if zlo + 10 < z < zhi - 10:
            u = u.cut(cyl_y(8.1, -UP, UP, 0, z))
        k += 1
    return u


def swing_check(parts, pivot_z, upright):
    """rotate everything between the plates (spacer tubes) 0..90 deg about the pin and test it against the upright"""
    tubes = [p for p in parts if p[0].startswith("spacer_tube")]
    for name, shp, _ in tubes:
        for ang in range(0, 91, 3):
            r = shp.rotate(cq.Vector(0, 0, pivot_z), cq.Vector(0, 1, pivot_z), ang)
            if r.intersect(upright).Volume() > 1.0:
                return f"{name} hits the upright at {ang} deg"
    return "clear for the whole 90 deg swing"


def folded_parts(parts, pivot_z):
    keep = []
    for name, shp, col in parts:
        if name.startswith(("plate", "spacer")):
            keep.append((name, shp.rotate(cq.Vector(0, 0, pivot_z), cq.Vector(0, 1, pivot_z), 90), col))
        elif name == "hitch_pin_3":
            keep.append((name, shp, col))
            keep.append(("lock_pin", cyl_y(PIN_D / 2, -57.15, 57.15, 0, PIN_ZS[2] - 2 * IN), col))
    keep.append(("rack_upright_3x3", make_upright(-1050.0, 300.0), (0.45, 0.45, 0.48)))
    return keep


def render_folded(parts):
    rv.LEGEND = {1: "Arm folded down, hanging on the bottom pin", 2: "Bottom hitch pin: the hinge (top two pins removed)",
                 3: "Your rack upright (3\" x 3\")", 4: "Spacer tubes: clear of the upright during the swing",
                 5: "Lock pin: through the first NEW hole and the rack hole 2\" below the hinge"}
    pz = PIN_ZS[-1]
    fp = folded_parts(parts, pz)
    bb_ = cq.Compound.makeCompound([p[1] for p in fp if p[0].startswith("plate")]).BoundingBox()
    print(f"folded arm: hangs from z = {bb_.zmax:.0f} down to z = {bb_.zmin:.0f} mm (arm tip {abs(bb_.zmin - pz)/IN:.1f} in below the hinge pin)")
    tris = rv.tessellate(fp)
    rv.A = {1: (110, -OL, -520), 2: (0, -57.15, pz), 3: (0, -UP / 2, 200), 4: (112, -(GAP / 2 + T + 12), -260), 5: (0, -57.15, pz - 2 * IN)}
    rv.OUT_L = os.path.join(OUT, "views", "labeled")
    rv.OUT_C = os.path.join(OUT, "views", "clean")
    labs = [(1, 1, (90, 0)), (2, 2, (-80, -40)), (3, 3, (-90, 40)), (5, 5, (-110, -45))]
    rv.render(tris, "4_folded_down.png", "View 4: arm folded down for storage (side view)", 0, 0, (-170, 300), (-1070, 320), labs, (14, 13), labeled=True)
    rv.render(tris, "4_folded_down.png", "View 4: arm folded down for storage (side view)", 0, 0, (-170, 300), (-1070, 320), labs, (9.5, 13), labeled=False)
    print("wrote 4_folded_down.png")


if __name__ == "__main__":
    parts, bad = build()
    asm = cq.Assembly(name="dip_arm")
    for name, shp, col in parts:
        asm.add(shp, name=name, color=cq.Color(*col))
    asm.save(os.path.join(OUT, "assembly.step"))
    steel = 7.85e-3
    w = plate_area() * T * steel / 453.6
    print(f"plate: {w:.1f} lb each; one arm (2 plates) {2*w:.1f} lb; pair of arms {4*w:.1f} lb | bounding box {(X_TIP-REAR_X)/IN:.1f} x {(TOP_Z-LOW_Z)/IN:.1f} in")
    print(f"overlapping part pairs (must be empty): {bad if bad else 'none'}")
    t = tables()
    for k, v in t.items():
        if k in ("dip rows", "near/far plate factor"):
            continue
        print(f"  {k}: {v:.1f}")
    a, b = t["near/far plate factor"]
    print(f"\nhandle holes: {len(HOLE_X)}, first {(HOLE_X[0]-X_FACE)/IN:.1f} in and last {(HOLE_X[-1]-X_FACE)/IN:.1f} in from the rack face -> handles up to {(HOLE_X[-1]-HOLE_X[0])/IN:.0f} in apart")
    print(f"dip case, grip 150 mm outboard: near plate carries {a:.2f}x the handle load, far plate is pulled up {b:.2f}x")
    print("max load per handle (plates: 1.5x margin on yield; 11 ga rack wall: code-style bearing 1.8 Fy d t with a factor of 2):")
    for x, pp, pw, pm in t["dip rows"]:
        print(f"  hole at {(x-X_FACE)/IN:4.1f} in from the rack face: plate {pp:5.0f} lb | rack wall {pw:4.0f} lb -> {pm:4.0f} lb per handle")
    upr_long = make_upright(-1050.0, 300.0)
    print(f"swing-down check (about the bottom pin = the hinge): {swing_check(parts, PIN_ZS[-1], upr_long)}")
    print(f"swing-down check (about the middle pin, NOT used as the hinge): {swing_check(parts, PIN_ZS[1], upr_long)}")
    render_views(parts)
    render_folded(parts)
