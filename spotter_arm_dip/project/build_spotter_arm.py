"""
SPOTTER ARM for a 3x3 in rack with 5/8 in holes running side to side.
Each arm = 2 identical laser-cut plates (1/4 in A36 HRP&O, flat, NO bends) that straddle the upright,
3 spacer bolts (1/2 in bolt + spacer tube, set the plate gap), and 2 hitch pins 6 in apart.
A pair of arms needs 4 plates.

Run:  python build_spotter_arm.py     (needs build_both.py and render_flat_views.py next to it)
Output: spotter_arm/  plate.dxf, assembly.step, labeled + clean views
"""
import os
import math
import numpy as np
import cadquery as cq
from shapely.geometry import Polygon

import build_both as bb
import render_flat_views as rv

IN = 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "spotter_arm")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ parameters (mm)
T = 6.35                    # plate thickness: 1/4 in A36 HRP&O (SendCutSend laser cut, no bending)
UP = 76.2                   # 3 in upright
WALL = 3.0                  # ASSUMED upright wall (11 gauge) -> measure yours
GAP = UP + 1.8              # inner gap between the two plates (0.9 mm clearance each side, room for powder coat)
PIN_SEP = 152.4             # two hitch pins 6 in apart (works for 1 in, 2 in and 3 in hole pitch)
PIN_D = 15.875              # 5/8 in hitch pin
PIN_HOLE = 16.5             # plate holes
BOLT_D = 12.7               # 1/2 in grade 8 spacer bolts
BOLT_HOLE = 13.5
SPACER_OD = 19.05           # 3/4 in OD spacer tube
X_FACE = UP / 2             # upright front face, with the upper pin at x = 0
ARM = 24 * IN               # arm length measured from the front face of the upright
X_TIP = X_FACE + ARM
TOP_Z = 45.0                # top edge (bar sits here), above the upper pin
H_TIP = 55.0                # plate height at the tip
H_ROOT = 100.0              # plate height where the arm leaves the root block (sized so bending stays <= ~120 MPa)
LOW_Z = -PIN_SEP - 40.0     # plate bottom below the lower pin
DIAG_X0 = 90.0              # front edge of the root block (the tall part that carries both pins)
REAR_X = -50.0              # plate extends 50 mm behind the pin
SPACERS = [(615.0, 16.0), (260.0, 5.0), (150.0, -5.0)]

# ---- dip handle mount: bent bracket straddling the arm, 1/4 in A36 HRP&O (SendCutSend bend specs for 0.250 in mild steel)
BD = 0.4215 * 25.4          # SendCutSend bend deduction @ 90 deg, 0.250 in mild steel
DIP_X = 400.0               # bracket centre along the arm
DIP_DX = 50.0               # the two skirt bolts sit at DIP_X +/- 50
DIP_Z = 17.0                # bolt height above the pin axis: 28 mm below the arm's top edge
BRACKET_HOLES = [(DIP_X - DIP_DX, DIP_Z), (DIP_X + DIP_DX, DIP_Z)]
L_OUT, W_OUT = 180.0, 106.0 # bracket outside length (ear to ear) and width (skirt to skirt)
H_EAR, H_SKIRT = 87.0, 52.0 # outside flange heights from the apex (SendCutSend: base >= 2 x flange)
RELIEF = 12.0               # gap between an ear and a skirt at each corner (relief depth needs >= 10.7 mm)
HANDLE_LEN, HANDLE_D = 127.0, 32.0      # Rogue H-5 handle, 32 mm
EAR_HOLE_ABOVE = 52.0       # handle axis height above the web's top surface    # (x, z) of the three spacer bolts
BAR_X = X_FACE + 22 * IN    # bar resting 22 in out from the face
BAR_R = 14.0                # 28 mm bar shaft

BAR_LB, DYN = 450.0, 2.5    # you said never more than ~450 lb; 2.5x for the impact of a drop
N = 4.448


# ------------------------------------------------------------------ plate
def plate_pts():
    return [(REAR_X, TOP_Z), (X_TIP, TOP_Z), (X_TIP, TOP_Z - H_TIP), (DIAG_X0, TOP_Z - H_ROOT),
            (DIAG_X0, LOW_Z), (REAR_X, LOW_Z)]


def plate_2d():
    p = cq.Workplane("XY").polyline(plate_pts()).close().extrude(T)
    pts = plate_pts()
    for pt, r in ((pts[0], 12), (pts[1], 10), (pts[2], 10), (pts[3], 25), (pts[4], 25), (pts[5], 12)):
        p = bb.fillet_pts(p, [pt], r)
    p = bb.drill_z(p, [(0, 0), (0, -PIN_SEP)], PIN_HOLE, T)
    p = bb.drill_z(p, SPACERS, BOLT_HOLE, T)
    p = bb.drill_z(p, BRACKET_HOLES, BOLT_HOLE, T)
    return p


def plate_area_mm2():
    poly = Polygon(plate_pts())
    holes = 2 * math.pi * (PIN_HOLE / 2) ** 2 + (len(SPACERS) + len(BRACKET_HOLES)) * math.pi * (BOLT_HOLE / 2) ** 2
    return poly.area - holes


def arm_height(x):
    """Plate height (top edge to bottom edge) at x, for x >= DIAG_X0 (straight taper from root to tip)."""
    return H_TIP + (X_TIP - x) * (H_ROOT - H_TIP) / (X_TIP - DIAG_X0)


# ------------------------------------------------------------------ strength checks (hand calculations)
def checks():
    F = BAR_LB * DYN * N                                  # whole bar landing on ONE arm, with impact factor
    L = BAR_X                                             # distance from the upper pin to the bar
    out = {}
    # plate bending (two plates share the load) along the arm
    worst = (0, 0)
    for x in np.arange(DIAG_X0, BAR_X, 5.0):
        M = F * (BAR_X - x)
        Z = 2 * T * arm_height(x) ** 2 / 6
        s = M / Z
        if s > worst[0]:
            worst = (s, x)
    out["plate bending, worst section (MPa)"] = worst
    # couple on the pins
    R = F * L / PIN_SEP                                   # horizontal force on each pin
    lower_total = math.hypot(R, F)
    out["horizontal force on each pin (kN)"] = R / 1000
    out["lower pin resultant (kN)"] = lower_total / 1000
    out["hitch pin shear, double shear (MPa)"] = lower_total / (2 * math.pi * (PIN_D / 2) ** 2)
    out["plate hole bearing, per plate (MPa)"] = (lower_total / 2) / (PIN_D * T)
    out["rack wall bearing at the hole edge (MPa)"] = R / (2 * PIN_D * WALL)
    out["rack wall bearing at plain 450 lb (MPa)"] = R / (2 * PIN_D * WALL) / DYN
    out["plate shear-out at the upper pin, per plate (MPa)"] = (R / 2) / (2 * (-REAR_X - PIN_HOLE / 2) * T)
    return out


# ------------------------------------------------------------------ 3D assembly
def cyl_y(r, y0, y1, x, z):
    return cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def tube_y(ro, ri, y0, y1, x, z):
    return cyl_y(ro, y0, y1, x, z).cut(cyl_y(ri, y0 - 1, y1 + 1, x, z))


def build():
    p2d = plate_2d()
    cq.exporters.exportDXF(p2d.faces("<Z"), os.path.join(OUT, "plate.dxf"))
    rot = lambda s: s.rotate((0, 0, 0), (1, 0, 0), 90)
    left = rot(p2d.val()).translate((0, -GAP / 2, 0))                 # y in [-GAP/2-T, -GAP/2]
    right = rot(p2d.val()).translate((0, GAP / 2 + T, 0))             # y in [GAP/2, GAP/2+T]

    # dummy upright: 3x3 tube with 5/8 in side holes every 2 in (for the picture)
    zlo, zhi = -340.0, 270.0
    outer = cq.Solid.makeBox(UP, UP, zhi - zlo, cq.Vector(-UP / 2, -UP / 2, zlo))
    inner = cq.Solid.makeBox(UP - 2 * WALL, UP - 2 * WALL, zhi - zlo + 2, cq.Vector(-UP / 2 + WALL, -UP / 2 + WALL, zlo - 1))
    up = outer.cut(inner)
    k = int(zlo // 50.8)
    while k * 50.8 < zhi:
        z = k * 50.8
        if zlo + 10 < z < zhi - 10:
            up = up.cut(cyl_y(8.1, -UP, UP, 0, z))
        k += 1

    gold, silver, bar_c = (0.85, 0.65, 0.2), (0.80, 0.82, 0.86), (0.55, 0.57, 0.62)
    parts = [("plate_left", left, (0.28, 0.40, 0.66)), ("plate_right", right, (0.30, 0.46, 0.72)),
             ("rack_upright_3x3", up, (0.45, 0.45, 0.48))]
    for k2, zp in enumerate((0.0, -PIN_SEP)):
        parts.append((f"hitch_pin_{k2+1}", cyl_y(PIN_D / 2, -57.15, 57.15, 0, zp), silver))
    for k2, (sx, sz) in enumerate(SPACERS):
        parts.append((f"spacer_bolt_{k2+1}", cyl_y(BOLT_D / 2, -(GAP / 2 + T + 12), GAP / 2 + T + 12, sx, sz), gold))
        parts.append((f"spacer_tube_{k2+1}", tube_y(SPACER_OD / 2, BOLT_D / 2 + 0.05, -GAP / 2, GAP / 2, sx, sz), gold))
    parts.append(("bar_shaft_illustration", cyl_y(BAR_R, -230, 230, BAR_X, TOP_Z + BAR_R), bar_c))

    bad = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            a, b = parts[i], parts[j]
            if "bar_shaft" in (a[0], b[0]):
                continue
            v = a[1].intersect(b[1]).Volume()
            if v > 1.0:
                bad.append((a[0], b[0], round(v, 1)))
    return parts, bad, p2d



# ------------------------------------------------------------------ dip mount bracket
def bracket_dims():
    u_b = L_OUT / 2 - BD / 2          # ear bend lines at u = +/- u_b
    v_b = W_OUT / 2 - BD / 2          # skirt bend lines at v = +/- v_b
    Fe = H_EAR - BD / 2               # flat length of an ear flange (bend line to edge)
    Fs = H_SKIRT - BD / 2             # flat length of a skirt flange
    d_ear_hole = (T + EAR_HOLE_ABOVE) - BD / 2            # handle bolt hole, from the ear bend line
    d_skirt_hole = (T + (45.0 - DIP_Z)) - BD / 2          # skirt bolt hole, from the skirt bend line
    return dict(u_b=u_b, v_b=v_b, Fe=Fe, Fs=Fs, d_ear_hole=d_ear_hole, d_skirt_hole=d_skirt_hole)


def bracket_flat():
    d = bracket_dims()
    u_b, v_b, Fe, Fs, g = d["u_b"], d["v_b"], d["Fe"], d["Fs"], RELIEF
    rect = lambda cx, cy, w, h: cq.Workplane("XY").pushPoints([(cx, cy)]).rect(w, h).extrude(T)
    p = rect(0, 0, 2 * u_b, 2 * v_b)
    for sx in (-1, 1):
        p = p.union(rect(sx * (u_b + Fe / 2), 0, Fe, 2 * (v_b - g)))
    for sy in (-1, 1):
        p = p.union(rect(0, sy * (v_b + Fs / 2), 2 * (u_b - g), Fs))
    corners = [(sx * (u_b + Fe), sy * (v_b - g)) for sx in (-1, 1) for sy in (-1, 1)] + \
              [(sx * (u_b - g), sy * (v_b + Fs)) for sx in (-1, 1) for sy in (-1, 1)]
    p = bb.fillet_pts(p, corners, 8.0)
    p = bb.drill_z(p, [(sx * (u_b + d["d_ear_hole"]), 0) for sx in (-1, 1)], BOLT_HOLE, T)
    p = bb.drill_z(p, [(sx * DIP_DX, sy * (v_b + d["d_skirt_hole"])) for sx in (-1, 1) for sy in (-1, 1)], BOLT_HOLE, T)
    return p


def bracket_formed():
    """Formed bracket (bend radii ignored, for the picture). Frame: x along the arm, web underside at z = 0."""
    d = bracket_dims()
    v_b, u_b, g = d["v_b"], d["u_b"], RELIEF
    web = cq.Solid.makeBox(L_OUT, W_OUT, T, cq.Vector(-L_OUT / 2, -W_OUT / 2, 0))
    ear_w = 2 * (v_b - g)
    sk_l = 2 * (u_b - g)
    solid = web
    for sx in (-1, 1):
        x0 = L_OUT / 2 - T if sx > 0 else -L_OUT / 2
        solid = solid.fuse(cq.Solid.makeBox(T, ear_w, H_EAR, cq.Vector(x0, -ear_w / 2, 0)))
    for sy in (-1, 1):
        y0 = W_OUT / 2 - T if sy > 0 else -W_OUT / 2
        solid = solid.fuse(cq.Solid.makeBox(sk_l, T, H_SKIRT, cq.Vector(-sk_l / 2, y0, T - H_SKIRT)))
    zc = T + EAR_HOLE_ABOVE
    for sx in (-1, 1):
        solid = solid.cut(cq.Solid.makeCylinder(BOLT_HOLE / 2, 2 * T + 2, cq.Vector(sx * (L_OUT / 2) - T - 1 if sx > 0 else -L_OUT / 2 - 1, 0, zc), cq.Vector(1, 0, 0)))
    for sx in (-1, 1):
        solid = solid.cut(cyl_y(BOLT_HOLE / 2, -W_OUT, W_OUT, sx * DIP_DX, -(45.0 - DIP_Z)))
    return solid.clean()


def cyl_x(r, x0, x1, y, z):
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def tube_x(ro, ri, x0, x1, y, z):
    return cyl_x(ro, x0, x1, y, z).cut(cyl_x(ri, x0 - 1, x1 + 1, y, z))


def dip_parts(base_parts):
    parts = list(base_parts)
    gold, silver = (0.85, 0.65, 0.2), (0.80, 0.82, 0.86)
    parts = [p for p in parts if not p[0].startswith("bar_shaft")]
    br = bracket_formed().translate((DIP_X, 0, 45.0))
    parts.append(("dip_bracket", br, (0.20, 0.55, 0.45)))
    zh = 45.0 + T + EAR_HOLE_ABOVE
    handle = cyl_x(HANDLE_D / 2, DIP_X - HANDLE_LEN / 2, DIP_X + HANDLE_LEN / 2, 0, zh)
    for sx in (-1, 1):                  # the handle's 1/2"-13 threaded ends (22 mm deep)
        e0 = DIP_X + sx * HANDLE_LEN / 2
        handle = handle.cut(cyl_x(BOLT_D / 2, min(e0, e0 - sx * 22), max(e0, e0 - sx * 22), 0, zh))
    parts.append(("handle_H5_32mm", handle, (0.78, 0.78, 0.80)))
    for sx in (-1, 1):
        inner = DIP_X + sx * HANDLE_LEN / 2
        ear_in = DIP_X + sx * (L_OUT / 2 - T)
        a, b = sorted([inner, ear_in])
        parts.append((f"handle_spacer_{'F' if sx > 0 else 'R'}", tube_x(HANDLE_D / 2, BOLT_HOLE / 2 - 0.1, a, b, 0, zh), (0.65, 0.66, 0.70)))
        ear_out = DIP_X + sx * (L_OUT / 2)
        a2, b2 = sorted([ear_out + sx * 3.0, ear_out + sx * 3.0 - sx * 50.8])
        parts.append((f"handle_bolt_{'F' if sx > 0 else 'R'}", cyl_x(BOLT_D / 2, a2, b2, 0, zh), gold))
    for k, sx in enumerate((-1, 1)):
        bx = DIP_X + sx * DIP_DX
        parts.append((f"dip_bolt_{k+1}", cyl_y(BOLT_D / 2, -(GAP / 2 + 2 * T + 14), GAP / 2 + 2 * T + 14, bx, DIP_Z), gold))
        parts.append((f"dip_spacer_{k+1}", tube_y(SPACER_OD / 2, BOLT_D / 2 + 0.05, -GAP / 2, GAP / 2, bx, DIP_Z), gold))
    return parts


DIP_LEGEND = {
    1: "Arm plate (same two plates as the spotter arm)",
    2: "Dip bracket: bent 1/4\" steel, one per arm",
    3: "Ear: holds the handle (2 per bracket)",
    4: "Skirt: bolts through the arm plates (2 per bracket)",
    5: "Rogue H-5 handle, 32 mm",
    6: "Spacer tube between the handle and each ear",
    7: "Handle bolt, 1/2\"-13 (2 per arm)",
    8: "Bolt + spacer tube through skirts and arm plates",
    9: "Upper hitch pin",
}


def render_dip_views(parts):
    out = os.path.join(OUT, "views_dip")
    rv.LEGEND = DIP_LEGEND
    rv.OUT_L = os.path.join(out, "labeled")
    rv.OUT_C = os.path.join(out, "clean")
    os.makedirs(rv.OUT_L, exist_ok=True)
    os.makedirs(rv.OUT_C, exist_ok=True)
    tris = rv.tessellate(parts)
    zh = 45.0 + T + EAR_HOLE_ABOVE
    ob = W_OUT / 2
    A2 = {
        1: (260, -OL, 0), 2: (DIP_X - L_OUT / 2 + 20, -ob, 70), 3: (DIP_X + L_OUT / 2, 0, 105), 4: (DIP_X, -ob, 25),
        5: (DIP_X, 0, zh + 16), 6: (DIP_X + HANDLE_LEN / 2 + 8, 0, zh + 16), 7: (DIP_X + L_OUT / 2 + 40, 0, zh),
        8: (DIP_X + DIP_DX, -(GAP / 2 + 2 * T + 14), DIP_Z), 9: (0, -57.15, 0),
    }
    rv.A = dict(A2)
    up, dn, lf, rt = (0, 60), (0, -60), (-70, 0), (70, 0)
    ul, ur, dl, dr = (-60, 60), (60, 60), (-60, -60), (60, -60)
    views = [
        ("1_iso_dip_mount.png", "View 1: 3D, from the front-left. The handle runs front to back, above the arm", -32, 24,
         (-130, 650), (-480, 290), tris,
         [(1, 1, dr), (2, 2, ul), (3, 3, ur), (4, 4, dl), (5, 5, up), (6, 6, ur), (7, 7, up), (8, 8, dr), (9, 9, ul)], (13, 9.2)),
        ("2_side_view_dip_mount.png", "View 2: side view. The bracket straddles the arm; handle is 127 mm long", 0, 0,
         (-130, 720), (-330, 200), tris,
         [(1, 1, dr), (2, 2, ul), (3, 3, ur), (4, 4, dl), (5, 5, up), (6, 6, ur), (7, 7, ur), (8, 8, dr), (9, 9, ul)], (13, 7.4)),
        ("3_front_view_dip_mount.png", "View 3: looking at the arm from the front. The bracket wraps over the two plates", -90, 0,
         (-150, 150), (-230, 170), tris,
         [(2, (0, 0, 45 + T / 2), dr), (3, (0, 0, 45 + 70), ur), (4, (-ob + T / 2, 0, 45 - 18), lf), (5, (0, 0, zh), rt),
          (8, (0, 0, DIP_Z), dr), (1, (-GAP / 2 - T / 2, 0, -20), dl)], (11, 8.4)),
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


# ------------------------------------------------------------------ labeled views
LEGEND = {
    1: "Plate (4 per pair of arms, all identical)",
    2: "Upper hitch pin, 5/8\"",
    3: "Lower hitch pin, 5/8\", 6\" below the upper",
    4: "Spacer bolt with spacer tube (3 per arm)",
    5: "Your rack upright (3\" x 3\")",
    6: "Barbell resting on the arm (illustration)",
    7: "Top edge, flat: the bar sits here",
    8: "Tapered bottom edge of the arm",
    9: "Tip of the 24\" arm",
}
OL = GAP / 2 + T            # outer face of a plate
A = {
    1: (300, -OL, 5), 2: (0, -57.15, 0), 3: (0, -57.15, -PIN_SEP), 4: (400, -(OL + 12), -20),
    5: (0, -UP / 2, 215), 6: (BAR_X, -200, TOP_Z + BAR_R), 7: (230, -OL, TOP_Z),
    8: (350, -OL, TOP_Z - arm_height(350)), 9: (X_TIP, -OL, 17),
}


def render_views(parts):
    rv.LEGEND = LEGEND
    rv.A = A
    rv.OUT_L = os.path.join(OUT, "views", "labeled")
    rv.OUT_C = os.path.join(OUT, "views", "clean")
    os.makedirs(rv.OUT_L, exist_ok=True)
    os.makedirs(rv.OUT_C, exist_ok=True)
    tris = rv.tessellate(parts)
    up, dn, lf, rt = (0, 60), (0, -60), (-70, 0), (70, 0)
    ul, ur, dl, dr = (-60, 60), (60, 60), (-60, -60), (60, -60)
    views = [
        ("1_side_view.png", "View 1: side view (looking at the left plate). Rack upright on the left, arm points right", 0, 0,
         (-130, 720), (-330, 280), tris,
         [(1, 1, dr), (2, 2, ul), (3, 3, dl), (4, 4, dr), (5, 5, ul), (6, 6, up), (7, 7, up), (8, 8, dr), (9, 9, rt)], (13, 8.4)),
        ("2_iso_front_left.png", "View 2: 3D, from the front-left", -32, 24, (-130, 650), (-480, 290), tris,
         [(1, 1, dr), (2, 2, ul), (3, 3, dl), (4, 4, dr), (5, 5, ul), (6, 6, up), (7, 7, up), (9, 9, ur)], (13, 9.2)),
        ("3_top_view.png", "View 3: top view. The two plates straddle the 3\" upright", 0, 90, (-130, 720), (-130, 130), tris,
         [(5, (0, 0, 270), up), (1, (300, -OL, 0), dn), (6, (BAR_X, 0, 0), up), (4, (400, -(OL + 12), 0), dn), (2, (0, -57.15, 0), dn)],
         (13, 5.2)),
    ]
    for name, title, az, el, xl, yl, tr, labs, fs in views:
        labs2 = []
        for n, k, off in labs:
            if isinstance(k, tuple):
                A[f"{name}:{n}"] = k
                k = f"{name}:{n}"
            labs2.append((n, k, off))
        rv.render(tr, name, title, az, el, xl, yl, labs2, fs, labeled=True)
        rv.render(tr, name, title, az, el, xl, yl, labs2, (fs[0] * 0.78, fs[1]), labeled=False)
        print("wrote", name)


if __name__ == "__main__":
    parts, bad, p2d = build()
    asm = cq.Assembly(name="spotter_arm")
    for name, shp, col in parts:
        asm.add(shp, name=name, color=cq.Color(*col))
    asm.save(os.path.join(OUT, "assembly.step"))
    steel = 7.85e-3
    area = plate_area_mm2()
    w_plate = area * T * steel / 453.6
    print(f"plate: {area/100:.0f} cm2 -> {w_plate:.1f} lb each; one arm (2 plates) {2*w_plate:.1f} lb; a pair of arms {4*w_plate:.1f} lb")
    print(f"overlapping part pairs (must be empty): {bad if bad else 'none'}")
    print(f"bounding box of one plate: {X_TIP - REAR_X:.0f} x {TOP_Z - LOW_Z:.0f} mm = {(X_TIP-REAR_X)/IN:.1f} x {(TOP_Z-LOW_Z)/IN:.1f} in")
    c = checks()
    print(f"\nstrength checks for {BAR_LB:.0f} lb x {DYN} impact on ONE arm (bar 22 in out):")
    for k, v in c.items():
        if isinstance(v, tuple):
            print(f"  {k}: {v[0]:.0f} at x = {v[1]:.0f} mm")
        else:
            print(f"  {k}: {v:.1f}")
    render_views(parts)

    # ---------------- dip handle mount
    import ezdxf
    bflat = bracket_flat()
    dxf = os.path.join(OUT, "dip_bracket.dxf")
    cq.exporters.exportDXF(bflat.faces("<Z"), dxf)
    doc = ezdxf.readfile(dxf)
    if "DASHED" not in doc.linetypes:
        doc.linetypes.add("DASHED", pattern=[10.0, 6.0, -4.0], description="Dashed")
    msp = doc.modelspace()
    d = bracket_dims()
    u_b, v_b, g = d["u_b"], d["v_b"], RELIEF
    for sx in (-1, 1):       # ear bend lines (along v)
        msp.add_line((sx * u_b, -(v_b - g)), (sx * u_b, v_b - g), dxfattribs={"layer": "0", "linetype": "DASHED"})
    for sy in (-1, 1):       # skirt bend lines (along u)
        msp.add_line((-(u_b - g), sy * v_b), (u_b - g, sy * v_b), dxfattribs={"layer": "0", "linetype": "DASHED"})
    doc.saveas(dxf)

    dparts = dip_parts(parts)
    bad2 = []
    for i in range(len(dparts)):
        for j in range(i + 1, len(dparts)):
            a, b = dparts[i], dparts[j]
            v = a[1].intersect(b[1]).Volume()
            if v > 1.0:
                bad2.append((a[0], b[0], round(v, 1)))
    print(f"\ndip mount: overlapping part pairs (must be empty): {bad2 if bad2 else 'none'}")
    asm2 = cq.Assembly(name="spotter_arm_dip")
    for name, shp, col in dparts:
        asm2.add(shp, name=name, color=cq.Color(*col))
    asm2.save(os.path.join(OUT, "assembly_with_dip_mount.step"))
    area_b = bflat.val().Volume() / T
    print(f"bracket flat pattern: {2*(u_b+d['Fe'])/IN:.1f} x {2*(v_b+d['Fs'])/IN:.1f} in, {area_b*T*steel/453.6:.1f} lb each")
    print(f"U-channel ratios (SendCutSend: base >= 2 x flange): ears {L_OUT/H_EAR:.2f}, skirts {W_OUT/H_SKIRT:.2f}")
    print(f"relief gap {RELIEF} mm (needs >= 0.420 in = 10.7 mm)")
    # dip load case: 450 lb x 2.5 on one handle, at the bracket centre
    F = BAR_LB * DYN * N
    Rd = F * DIP_X / PIN_SEP
    print(f"dip case ({BAR_LB:.0f} lb x {DYN} on one handle at {DIP_X/IN:.0f} in): horizontal force on each pin {Rd/1000:.1f} kN, rack wall bearing {Rd/(2*PIN_D*WALL):.0f} MPa ({Rd/(2*PIN_D*WALL)/DYN:.0f} MPa at plain 450 lb)")
    web_span = GAP
    ear_w = 2 * (v_b - g)
    web_sigma = (F / 2) * web_span / 4 / (ear_w * T ** 2 / 6)
    print(f"web bending under one ear's load: {web_sigma:.0f} MPa | handle bolt shear: {(F/2)/(math.pi*(BOLT_D/2)**2):.0f} MPa | ear hole bearing: {(F/2)/(BOLT_D*T):.0f} MPa")
    render_dip_views(dparts)
