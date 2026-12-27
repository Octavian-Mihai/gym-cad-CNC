"""
FLAT design, with ONE plate bent into a carabiner tab (replaces the ear + cross-bolt).

Back plate (y > 0):  raised section top edge -> 90 deg bend INWARD -> flat shelf (to the
center line of the bar) -> 90 deg bend UP -> vertical tab with the carabiner hole.
Front plate (y < 0): plain flat plate (no ear).

Run:  python build_tab_version.py      (needs build_both.py and render_flat_views.py next to it)
Output: flat_bent_tab/  (2 DXFs, STEP, labeled + clean views)
"""
import os
import math
import numpy as np
import cadquery as cq
import ezdxf

import build_both as bb
import render_flat_views as rv

IN = 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "flat_bent_tab")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ parameters
T = bb.T
GAP = bb.GAP
R_IN = T                       # inside bend radius (1 x t)
R_MID = R_IN + T / 2
K = 0.40                       # K-factor assumption (shop will use its own tables)
R_N = R_IN + K * T
TOP = bb.F_RAISE_TOP           # top edge of the raised section (66 mm above the handle row)
W = bb.F_RAISE_HALF            # half width of the flat top = half width of the bend (56 mm)
Y_A = GAP / 2 + T / 2          # mid-plane of the back plate (66.7 mm)
Y_TAB = 0.0                    # mid-plane of the vertical tab = center line of the bar
Z_C1 = TOP + R_MID             # bend 1 corner height
Z_T0 = Z_C1 + R_MID            # vertical tab starts here (tangent line of bend 2)
CARAB_D = 16.0                 # carabiner hole
NECK = 18.0                    # half width of the lug
Z_H = Z_T0 + 40.0              # carabiner hole centre height
SHELF = (Y_A - Y_TAB) - 2 * R_MID          # flat length between the two bends
ARC = (math.pi / 2) * R_N                  # developed length of one 90 deg bend
S_T0 = TOP + 2 * ARC + SHELF               # flat-pattern height where the vertical tab starts
SHIFT = S_T0 - Z_T0


def tab_solid(z_lo, z_t0, z_h, thickness):
    """Outline of the bent tab (x, height), extruded along Z. Width W up to z_t0, then tapers to a lug."""
    pts = [(-W, z_lo), (W, z_lo), (W, z_t0), (NECK, z_t0 + 22), (NECK, z_h),
           (-NECK, z_h), (-NECK, z_t0 + 22), (-W, z_t0)]
    s = cq.Workplane("XY").polyline(pts).close().extrude(thickness)
    s = s.union(cq.Workplane("XY").center(0, z_h).circle(NECK).extrude(thickness))
    s = bb.fillet_pts(s, [(sx * W, z_t0) for sx in (-1, 1)], 5.0)
    s = bb.fillet_pts(s, [(sx * NECK, z_t0 + 22) for sx in (-1, 1)], 8.0)
    return s


# ------------------------------------------------------------------ plates
def front_plate_2d():
    xs = bb.row_xs(bb.F_KEEPOUT_R + 1e-6)
    p = bb.silhouette("flat", bb.LENGTH / 2, T, ear=False)
    p = bb.drill_z(p, [(x, 0) for x in xs], bb.F_HOLE_D, T)
    p = bb.drill_z(p, bb.F_TIE, bb.F_HOLE_D, T)
    p = bb.drill_z(p, [(0, bb.LM_Y)], bb.LM_D, T)
    return p, xs


def back_plate_3d(xs):
    # base plate, flat, inner face at y = +GAP/2
    base2d = bb.silhouette("flat", bb.LENGTH / 2, T, ear=False, raise_fillet=False)
    base2d = bb.drill_z(base2d, [(x, 0) for x in xs], bb.F_HOLE_D, T)
    base2d = bb.drill_z(base2d, bb.F_TIE, bb.F_HOLE_D, T)
    base2d = bb.drill_z(base2d, [(0, bb.LM_Y)], bb.LM_D, T)
    base = base2d.val().rotate((0, 0, 0), (1, 0, 0), 90).translate((0, GAP / 2 + T, 0))

    # Z-shaped ribbon in the y-z plane: up, bend inward, shelf, bend up, tab. Extruded along x.
    z0 = TOP - 6.0
    z1 = Z_H + NECK + 10
    pts = [(Y_A, z0), (Y_A, Z_C1), (Y_TAB, Z_C1), (Y_TAB, z1)]
    w = cq.Wire.makePolygon([cq.Vector(0, y, z) for y, z in pts], close=False)
    verts = [v for v in w.Vertices() if abs(v.Z - Z_C1) < 1e-6]
    wf = w.fillet2D(R_MID, verts)
    outline = wf.offset2D(T / 2, "arc")[0]
    face = cq.Face.makeFromWires(outline)
    ribbon = cq.Solid.extrudeLinear(face, cq.Vector(2 * W + 2, 0, 0)).translate((-(W + 1), 0, 0))
    prism = (tab_solid(z0, Z_T0, Z_H, 300).val()
             .rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 150, 0)))
    tab = ribbon.intersect(prism)
    plate = base.fuse(tab).clean()
    plate = plate.cut(bb.cyl_y(CARAB_D / 2, -150, 150, 0, Z_H))
    return plate


def back_plate_flat_pattern(xs):
    h = bb.BAR_H / 2
    p = bb.silhouette("flat", bb.LENGTH / 2, T, ear=False, raise_fillet=False)
    p = p.union(tab_solid(TOP - 16.0, S_T0, S_T0 + 40.0, T))
    p = bb.drill_z(p, [(x, 0) for x in xs], bb.F_HOLE_D, T)
    p = bb.drill_z(p, bb.F_TIE, bb.F_HOLE_D, T)
    p = bb.drill_z(p, [(0, bb.LM_Y)], bb.LM_D, T)
    p = bb.drill_z(p, [(0, S_T0 + 40.0)], CARAB_D, T)
    p = bb.drill_z(p, [(sx * (W + 1.5), TOP - 1.5) for sx in (-1, 1)], 6.0, T)       # bend reliefs
    return p


# ------------------------------------------------------------------ build
def build():
    p_front, xs = front_plate_2d()
    cq.exporters.exportDXF(p_front.faces("<Z"), os.path.join(OUT, "front_plate_plain.dxf"))
    p_back_flat = back_plate_flat_pattern(xs)
    dxf = os.path.join(OUT, "back_plate_bent.dxf")
    cq.exporters.exportDXF(p_back_flat.faces("<Z"), dxf)
    doc = ezdxf.readfile(dxf)
    doc.layers.add("BEND", color=5)
    msp = doc.modelspace()
    for sb in (TOP + ARC / 2, TOP + ARC + SHELF + ARC / 2):
        msp.add_line((-W, sb), (W, sb), dxfattribs={"layer": "BEND"})
    doc.saveas(dxf)

    rot = lambda s: s.rotate((0, 0, 0), (1, 0, 0), 90)
    front = rot(p_front.val()).translate((0, -GAP / 2, 0)).mirror("XZ").mirror("XZ")
    front = rot(p_front.val()).translate((0, GAP / 2 + T, 0)).mirror("XZ")      # y in [-69.85, -63.5]
    back = back_plate_3d(xs)

    plate_front, plate_back = (0.36, 0.38, 0.43), (0.28, 0.40, 0.66)
    gold, orange, silver = (0.85, 0.65, 0.2), (0.95, 0.5, 0.15), (0.78, 0.78, 0.8)
    parts = [("front_plate_plain", front, plate_front), ("back_plate_bent", back, plate_back)]
    for i, x in enumerate([-12 * IN, -3 * IN, 3 * IN, 12 * IN]):
        parts.append((f"demo_handle_{i+1}", bb.cyl_y(bb.HANDLE_D / 2, -GAP / 2, GAP / 2, x, 0), silver))
    blen = GAP / 2 + T + 10
    for k, (tx, tz) in enumerate(bb.F_TIE):
        parts.append((f"tie_bolt_{k+1}", bb.cyl_y(6.35, -blen, blen, tx, tz), gold))
        parts.append((f"tie_spacer_{k+1}", bb.tube_y(9.5, 6.4, -GAP / 2, GAP / 2, tx, tz), gold))
    parts.append(("landmine_sleeve_printed",
                  bb.tube_y(31.2, 26.0, -(GAP / 2 + T), GAP / 2 + T, 0, bb.LM_Y), orange))

    bad = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            a, b = parts[i], parts[j]
            if a[0].startswith("demo_handle") and b[0].startswith("demo_handle"):
                continue
            v = a[1].intersect(b[1]).Volume()
            if v > 1.0:
                bad.append((a[0], b[0], round(v, 1)))
    info = dict(bad=bad, vf=p_front.val().Volume(), vb=back.Volume(), valid=back.isValid(), parts=parts)
    return info


# ------------------------------------------------------------------ labeled views
LEGEND = {
    1: "Front plate (plain, flat)",
    2: "Back plate (the bent one)",
    3: "Handle-hole row (1\" pitch)",
    4: "Hole-free zone at the center",
    5: "Landmine hole (63.5 mm)",
    6: "3D-printed landmine sleeve (orange)",
    7: "Raised section with 45\u00b0 ramps",
    8: "Bend 1: 90\u00b0 inward",
    9: "Shelf (flat, runs to the center line)",
    10: "Bend 2: 90\u00b0 up",
    11: "Vertical carabiner tab (centered)",
    12: "Carabiner hole (16 mm)",
    13: "Tie bolts (two, 1/2\")",
    14: "Tie spacer tubes (127 mm)",
    15: "Demo handle (32 mm x 5\")",
    16: "Straight bottom edge",
}
H, O, B = GAP / 2, GAP / 2 + T, GAP / 2 + T + 10
C45 = math.cos(math.radians(45))
A = {
    1: (-200, -O, 14), 2: (200, O, 14), "2in": (200, H, 14), 3: (-203.2, -O, 0), 4: (-50, -O, 0),
    5: (-31.75, -O, bb.LM_Y), 6: (0, -O, bb.LM_Y - 29), 7: (76, -O, 42),
    8: (30, Y_A - R_MID + (R_MID + T / 2) * C45, TOP + (R_MID + T / 2) * C45),
    9: (30, 30, Z_C1 + T / 2),
    10: (30, Y_TAB + R_MID - (R_MID + T / 2) * C45, Z_T0 - R_MID + R_MID - (R_MID + T / 2) * C45 + 0.0),
    11: (0, -T / 2, Z_T0 + 24), 12: (0, -T / 2, Z_H), 13: (-50, -B, 45), 14: (-50, -40, 45),
    15: (76.2, -30, 16), 16: (-130, -O, -25.4),
}
# bend 2: arc centre is at (y = R_MID, z = Z_T0); outer surface point at 225 deg
A[10] = (30, R_MID - (R_MID + T / 2) * C45, Z_T0 - (R_MID + T / 2) * C45)


def render_views(info):
    rv.LEGEND = LEGEND
    rv.A = A
    rv.OUT_L = os.path.join(OUT, "views", "labeled")
    rv.OUT_C = os.path.join(OUT, "views", "clean")
    os.makedirs(rv.OUT_L, exist_ok=True)
    os.makedirs(rv.OUT_C, exist_ok=True)
    parts = info["parts"]
    tris_all = rv.tessellate(parts)
    parts_noh = [p for p in parts if not p[0].startswith("demo_handle")]
    tris_noh = rv.tessellate(parts_noh)

    up, dn, lf, rt = (0, 45), (0, -45), (-50, 0), (50, 0)
    ul, ur, dl, dr = (-40, 40), (40, 40), (-40, -40), (40, -40)
    views = [
        ("1_iso_front_left_center.png", "View 1: 3D, from the front-left, close-up of the center", -32, 24,
         (-240, 240), (-115, 185), tris_all,
         [(1, (-150, -O, 14), ul), (2, "2in", ur), (4, 4, dn), (5, 5, lf), (6, 6, dn), (7, 7, ur),
          (8, 8, ur), (9, 9, up), (10, 10, ul), (11, 11, up), (12, 12, ul), (13, 13, dl), (14, 14, dr),
          (15, 15, dr), (16, (-130, -O, -25.4), dn), (3, (-127, -O, 0), dl)], (15, 9.2)),
        ("2_iso_back_right_center.png", "View 2: 3D, from the back-right, close-up of the center", 148, 24,
         (-240, 240), (-115, 185), tris_all,
         [(1, (-170, -H, 14), ul), (2, (150, O, 14), ur), (4, (-50, O, 0), dn), (7, (76, O, 42), ur),
          (8, 8, ur), (9, 9, up), (10, 10, ul), (11, (0, T / 2, Z_T0 + 24), up), (12, (0, T / 2, Z_H), ur),
          (13, (-50, B, 45), dl), (15, (-76.2, 30, 16), dr)], (15, 9.2)),
        ("3_end_view_no_handles.png", "View 3: end view from the left end (handles hidden so the bends show)", 90, 0,
         (-140, 140), (-85, 165), tris_noh,
         [(1, (-200, -O, 0), rt), (2, (200, O, 0), lf), (6, (0, 0, bb.LM_Y - 12), dn), (8, 8, lf),
          (9, (30, 20, Z_C1 + T / 2), up), (10, 10, rt), (11, (0, T / 2, Z_T0 + 24), rt),
          (12, (0, T / 2, Z_H), rt), (13, (-50, -B, 45), lf), (16, (-250, -O, -25.4), dn)], (11, 7.4)),
        ("4_front_view_center.png", "View 4: front view, close-up of the center", 0, 0, (-200, 200), (-80, 170), tris_all,
         [(1, (-150, -O, 14), up), (3, (-127, -O, 0), dn), (4, 4, dn), (5, 5, lf), (6, 6, dn), (7, 7, ur),
          (11, (0, -T / 2, Z_T0 + 24), rt), (12, 12, lf), (13, 13, ur), (15, (76.2, -O, 0), dn), (16, (-150, -O, -25.4), dn)],
         (14, 7.8)),
        ("5_top_view_center.png", "View 5: top view (looking straight down), close-up of the center", 0, 90,
         (-230, 230), (-115, 115), tris_all,
         [(1, (-200, -O, 0), dn), (2, (200, O, 0), up), (9, (30, 30, Z_C1 + T / 2), (0, 40)),
          (11, (0, -T / 2, Z_T0 + 24), (70, -30)), (12, (0, -T / 2, Z_H), (-70, -30)), (13, (-50, -B, 45), (-60, -25)),
          (14, (-50, -40, 45), (-60, 35)), (15, (-76.2, 30, 0), up)], (14, 6.6)),
        ("6_iso_front_left_full.png", "View 6: 3D, from the front-left, full length", -32, 24, (-430, 430), (-150, 215), tris_all,
         [(1, 1, up), (2, "2in", up), (3, 3, dn), (4, 4, dn), (5, 5, lf), (7, 7, ur), (8, 8, ur), (9, 9, up),
          (11, 11, up), (12, 12, ul), (15, (-304.8, -30, 16), up), (16, 16, dn)], (17, 8.4)),
    ]
    for name, title, az, el, xl, yl, tris, labs, fs in views:
        labs2 = []
        for n, k, off in labs:
            if isinstance(k, tuple):
                A[f"{name}:{n}"] = k
                k = f"{name}:{n}"
            labs2.append((n, k, off))
        rv.render(tris, name, title, az, el, xl, yl, labs2, fs, labeled=True)
        rv.render(tris, name, title, az, el, xl, yl, labs2, (fs[0] * 0.78, fs[1]), labeled=False)
        print("wrote", name)


if __name__ == "__main__":
    info = build()
    cq_parts = info["parts"]
    asm = cq.Assembly(name="attachment_bent_tab")
    for name, shp, col in cq_parts:
        asm.add(shp, name=name, color=cq.Color(*col))
    asm.save(os.path.join(OUT, "assembly.step"))
    steel = 7.85e-3
    w = (info["vf"] + info["vb"]) * steel / 453.6
    print(f"plates: {w:.1f} lb steel ({w*0.4536:.2f} kg)  | back plate solid valid: {info['valid']}")
    print(f"overlapping part pairs (must be empty): {info['bad'] if info['bad'] else 'none'}")
    print(f"tab: shelf flat length {SHELF:.1f} mm, tab mid-plane y={Y_TAB:.1f} (inner face of back plate to tab center {Y_A:.1f} mm)")
    print(f"bend 1 tangent z={TOP:.1f}, shelf z={Z_C1:.1f}, bend 2 tangent z={Z_T0:.1f}, carabiner hole z={Z_H:.1f}, tab top z={Z_H+NECK:.1f}")
    print(f"overall height bar-bottom to tab top: {(bb.BAR_H/2 + Z_H + NECK)/IN:.2f} in; shelf width {2*W:.0f} mm")
    print(f"flat blank tab: bend lines at s={TOP + ARC/2:.1f} and {TOP + ARC + SHELF + ARC/2:.1f} mm")
    render_views(info)
