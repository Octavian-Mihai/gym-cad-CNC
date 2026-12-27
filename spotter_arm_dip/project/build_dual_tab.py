"""
FLAT design, BOTH plates bent: each plate folds inward into a shelf and then up into a tab.
The two tabs sit back to back on the center line of the bar and share one 12 mm pin hole for a 10 mm shackle pin,
so the cable load is split between the two plates.  Both plates are the SAME part.

Run:  python build_dual_tab.py      (needs build_both.py and render_flat_views.py next to it)
Output: flat_dual_tab/  (1 DXF (qty 2), STEP, labeled + clean views)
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
OUT = os.path.join(HERE, "flat_dual_tab")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ parameters
T = 4.75                       # 0.187" (4.75 mm) A36 HRP&O: the 3/16" size SendCutSend stocks
TOP_DROP = 6.35                # top edge of the bar lowered 1/4" (bottom edge stays straight)
GAP = bb.GAP
R_IN = 3.175                   # SendCutSend effective inside radius @90 deg, 0.187" mild steel (0.125"); no custom radii
R_MID = R_IN + T / 2
K = 0.36                       # SendCutSend K-factor, 0.187" mild steel
R_N = R_IN + K * T
bb.F_RAISE_TOP = 70.0          # raised section 4 mm taller: keeps the landmine hole > 0.781" from bend 1
TOP = bb.F_RAISE_TOP           # raised-section top edge (70 mm above the handle row)
W = bb.F_RAISE_HALF            # half width of the bend (56 mm)
Y_A = GAP / 2 + T / 2          # plate mid-plane (66.7 mm)
TAB_CLEAR = 2.5                # nominal gap between the two tabs: absorbs bend + thickness tolerance (worst case +/-1.9 mm)
Y_TAB = T / 2 + TAB_CLEAR / 2  # tab mid-plane (the handles, not the tabs, set the 5 in plate spacing)
Z_C1 = TOP + R_MID
Z_T0 = Z_C1 + R_MID            # vertical tab starts (tangent line of bend 2)
TW = 26.0                      # half width of the tab (52 mm wide: 20 mm of metal beside the 12 mm hole)
CH = W - TW                    # 45-degree taper from the bend width down to the tab width
PIN_HOLE = 13.0                # 316 shackle has a 10 mm pin: 1.5 mm of clearance per side for bend tolerance
Z_H = Z_T0 + 26.0              # pin hole height: hole edge stays > 0.781" (19.8 mm) from the bend line
TAB_TOP_ABOVE_HOLE = 22.0      # flat top of the tab, above the hole centre
SHELF = (Y_A - Y_TAB) - 2 * R_MID
ARC = (math.pi / 2) * R_N
S_T0 = TOP + 2 * ARC + SHELF
SHIFT = S_T0 - Z_T0


def tab_solid(z_lo, z_t0, z_h, thickness):
    """Tab outline: same width as the bend (no taper: for 0.187" steel the ENTIRE bend length needs the minimum flange)."""
    z_top = z_h + TAB_TOP_ABOVE_HOLE
    pts = [(-W, z_lo), (W, z_lo), (W, z_top), (-W, z_top)]
    s = cq.Workplane("XY").polyline(pts).close().extrude(thickness)
    s = bb.fillet_pts(s, [(sx * W, z_top) for sx in (-1, 1)], 12.0)
    return s


def plate_flat_pattern(xs):
    p = bb.silhouette("flat", bb.LENGTH / 2, T, ear=False, raise_fillet=False, top_drop=TOP_DROP)
    p = p.union(tab_solid(TOP - 16.0, S_T0, S_T0 + 26.0, T))
    p = bb.drill_z(p, [(x, 0) for x in xs], bb.F_HOLE_D, T)
    p = bb.drill_z(p, [(0, bb.LM_Y)], bb.LM_D, T)
    p = bb.drill_z(p, [(0, S_T0 + 26.0)], PIN_HOLE, T)
    p = bb.drill_z(p, [(sx * (W + 1.5), TOP - 3.0) for sx in (-1, 1)], 6.0, T)       # bend reliefs (>= 8.4 mm below the bend line)
    return p


def plate_3d(xs):
    base2d = bb.silhouette("flat", bb.LENGTH / 2, T, ear=False, raise_fillet=False, top_drop=TOP_DROP)
    base2d = bb.drill_z(base2d, [(x, 0) for x in xs], bb.F_HOLE_D, T)
    base2d = bb.drill_z(base2d, [(0, bb.LM_Y)], bb.LM_D, T)
    base = base2d.val().rotate((0, 0, 0), (1, 0, 0), 90).translate((0, GAP / 2 + T, 0))

    z0 = TOP - 6.0
    z1 = Z_H + TAB_TOP_ABOVE_HOLE + 10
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
    plate = plate.cut(bb.cyl_y(PIN_HOLE / 2, -150, 150, 0, Z_H))
    return plate


# long D shackle from the listing: 316 stainless, 10 mm rod, 20 mm inside width, 77 mm inside length
# (inside crown to the top of the pin), 10 mm pin
SH_ROD, SH_PIN, SH_JAW, SH_INSIDE = 10.0, 10.0, 20.0, 77.0


def shackle():
    r = SH_ROD / 2
    yc = SH_JAW / 2 + r                                   # leg centre line (15 mm from the center line)
    arc_c = Z_H + SH_PIN / 2 + SH_INSIDE - (yc - r)       # centre of the crown arc so the inside top is 77 mm above the pin
    z_leg = Z_H + 6.0                                     # legs start inside the eye wall, above the pin
    path = (cq.Workplane("YZ").moveTo(yc, z_leg).lineTo(yc, arc_c)
            .threePointArc((0, arc_c + yc), (-yc, arc_c)).lineTo(-yc, z_leg))
    prof = cq.Workplane("XY").workplane(offset=z_leg).center(0, yc).circle(r)
    body = prof.sweep(path).val()
    for sg in (-1, 1):                                    # eyes at the leg ends (hollow so the pin passes)
        y0, y1 = (SH_JAW / 2, SH_JAW / 2 + 12.0) if sg > 0 else (-(SH_JAW / 2 + 12.0), -SH_JAW / 2)
        body = body.fuse(bb.tube_y(8.5, SH_PIN / 2 + 0.01, y0, y1, 0, Z_H))
    return body.clean()


# demo handles (Rogue H-5, 32 mm x 5"): (name, front-plate hole in inches from center, back-plate hole in inches, colour)
HANDLE_SETS = [
    ("straight", 12, 12, (0.78, 0.78, 0.80)),   # both ends in opposite holes
    ("16deg", 4, 5, (0.60, 0.78, 0.95)),        # far end ONE hole over
    ("20deg", 8, 10, (0.95, 0.72, 0.80)),       # far end TWO holes over
]


def handle_solid(x_front, x_back):
    """Cylinder from a hole in the front plate to a hole in the back plate, ends cut flush with the plates."""
    d = np.array([x_back - x_front, GAP, 0.0])
    L = float(np.linalg.norm(d))
    u = d / L
    p0 = np.array([x_front, -GAP / 2, 0.0]) - 30.0 * u
    cyl = cq.Solid.makeCylinder(bb.HANDLE_D / 2, L + 60.0, cq.Vector(*p0), cq.Vector(*u))
    slab = cq.Solid.makeBox(1400, GAP, 200, cq.Vector(-700, -GAP / 2, -100))
    return cyl.intersect(slab)


def build():
    xs = bb.row_xs(bb.F_KEEPOUT_R + 1e-6)
    flat = plate_flat_pattern(xs)
    dxf = os.path.join(OUT, "plate_bent_x2.dxf")
    cq.exporters.exportDXF(flat.faces("<Z"), dxf)
    doc = ezdxf.readfile(dxf)
    if "DASHED" not in doc.linetypes:
        doc.linetypes.add("DASHED", pattern=[10.0, 6.0, -4.0], description="Dashed")
    msp = doc.modelspace()
    for sb in (TOP + ARC / 2, TOP + ARC + SHELF + ARC / 2):
        msp.add_line((-W, sb), (W, sb), dxfattribs={"layer": "0", "linetype": "DASHED"})
    doc.saveas(dxf)

    back = plate_3d(xs)
    cq.exporters.export(cq.Workplane().add(back), os.path.join(OUT, "plate_formed.step"))
    front = back.mirror("XZ")          # identical part, flipped over
    pc = (0.28, 0.40, 0.66)
    gold, orange, silver, steelblue = (0.85, 0.65, 0.2), (0.95, 0.5, 0.15), (0.78, 0.78, 0.8), (0.25, 0.75, 0.55)
    parts = [("plate_front", front, (0.30, 0.46, 0.72)), ("plate_back", back, pc)]
    for sgn in (-1, 1):
        side = "R" if sgn > 0 else "L"
        for hname, xf, xb, col in HANDLE_SETS:
            parts.append((f"demo_handle_{hname}_{side}", handle_solid(sgn * xf * IN, sgn * xb * IN), col))
    parts.append(("landmine_sleeve_printed",
                  bb.tube_y(31.2, 26.0, -(GAP / 2 + T), GAP / 2 + T, 0, bb.LM_Y), orange))
    steel316 = (0.80, 0.82, 0.86)
    parts.append(("shackle_316_illustration", shackle(), steel316))
    parts.append(("shackle_pin_10mm", bb.cyl_y(SH_PIN / 2, -(SH_JAW / 2 + 14), SH_JAW / 2 + 14, 0, Z_H), steel316))

    bad = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            a, b = parts[i], parts[j]
            if a[0].startswith("demo_handle") and b[0].startswith("demo_handle"):
                continue
            v = a[1].intersect(b[1]).Volume()
            if v > 1.0:
                bad.append((a[0], b[0], round(v, 1)))
    return dict(parts=parts, bad=bad, vol=back.Volume(), valid=back.isValid())


# ------------------------------------------------------------------ labeled views
LEGEND = {
    1: "Front plate (bent)",
    2: "Back plate (bent, the identical part)",
    3: "Handle-hole row (1\" pitch)",
    4: "Hole-free zone at the center",
    5: "Landmine hole (63.5 mm)",
    6: "3D-printed landmine sleeve (orange)",
    7: "Raised section with 45\u00b0 ramps",
    8: "Bend 1: 90\u00b0 inward (on each plate)",
    9: "Shelf (flat, runs to the center line)",
    10: "Bend 2: 90\u00b0 up",
    11: "The two tabs (2.5 mm apart)",
    12: "Pin hole (13 mm, through both tabs)",
    14: "Tie bolts (two, 1/2\")",
    15: "Tie spacer tubes (127 mm)",
    16: "Demo handle (32 mm x 5\")",
    17: "Shackle, 316 (illustration)",
    19: "Shackle pin (10 mm) through the tab hole",
    18: "Straight bottom edge",
}
H, O, B = GAP / 2, GAP / 2 + T, GAP / 2 + T + 10
C45 = math.cos(math.radians(45))
RO = R_MID + T / 2
A = {
    1: (-200, -O, 14), 2: (200, O, 14), "2in": (200, H, 14), 3: (-203.2, -O, 0), 4: (-50, -O, 0),
    5: (-31.75, -O, bb.LM_Y), 6: (0, -O, bb.LM_Y - 29), 7: (76, -O, 42),
    8: (30, -(Y_A - R_MID + RO * C45), TOP + RO * C45),
    9: (30, -30, Z_C1 + T / 2),
    10: (30, -(Y_TAB + R_MID - RO * C45), Z_T0 - RO * C45),
    11: (0, -T, Z_H + 14), 12: (-6, -T, Z_H),
    14: (-50, -B, 45), 15: (-50, -40, 45), 16: (101.6, -30, 16), 17: (0, SH_JAW / 2 + 5, Z_H + 55), 19: (0, -(SH_JAW / 2 + 14), Z_H), 18: (-130, -O, -25.4),
}


REMAP = {16: 13, 17: 14, 18: 15, 19: 16}
DROP = (13, 14, 15)


def render_views(info):
    rv.LEGEND = {REMAP.get(n, n): txt for n, txt in LEGEND.items() if n not in DROP}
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
    yb = lambda x, y, z: (x, y, z)
    views = [
        ("1_iso_front_left_center.png", "View 1: 3D, from the front-left, close-up of the center", -32, 24,
         (-240, 240), (-115, 215), tris_all,
         [(1, (-150, -O, 14), ul), (2, "2in", ur), (4, 4, dn), (5, 5, lf), (6, 6, dn), (7, 7, ur),
          (8, 8, ul), (9, 9, dl), (10, 10, up), (11, 11, up), (12, 12, ul), (14, 14, dl),
          (15, 15, dr), (16, 16, dr), (17, 17, ur), (19, 19, ul), (18, (-130, -O, -25.4), dn), (3, (-127, -O, 0), dl)], (15, 10.4)),
        ("2_iso_back_right_center.png", "View 2: 3D, from the back-right, close-up of the center", 148, 24,
         (-240, 240), (-115, 215), tris_all,
         [(1, (-170, -H, 14), ul), (2, (150, O, 14), ur), (4, (-50, O, 0), dn), (7, (76, O, 42), ur),
          (8, (30, Y_A - R_MID + RO * C45, TOP + RO * C45), ur), (9, (30, 30, Z_C1 + T / 2), up),
          (10, (30, Y_TAB + R_MID - RO * C45, Z_T0 - RO * C45), ul), (11, (0, T, Z_H + 14), up),
          (12, (-6, T, Z_H), ul), (17, (0, -(SH_JAW / 2 + 5), Z_H + 55), ur), (19, (0, SH_JAW / 2 + 14, Z_H), ur), (14, (-50, B, 45), dl)], (15, 10.4)),
        ("3_end_view_no_handles.png", "View 3: end view from the left end (handles hidden so the bends show)", 90, 0,
         (-140, 140), (-85, 210), tris_noh,
         [(1, (-200, -O, 0), rt), (2, (200, O, 0), lf), (6, (0, 0, bb.LM_Y - 12), dn),
          (8, (30, -(Y_A - R_MID + RO * C45), TOP + RO * C45), lf), (9, (30, -30, Z_C1 + T / 2), lf),
          (10, (30, (Y_TAB + R_MID - RO * C45), Z_T0 - RO * C45), rt), (11, (0, T, Z_H + 14), rt),
          (17, (0, SH_JAW / 2 + 5, Z_H + 55), rt), (19, (0, SH_JAW / 2 + 14, Z_H), rt), (14, (-50, -B, 45), lf),
          (18, (-250, -O, -25.4), dn)], (11, 8.0)),
        ("4_front_view_center.png", "View 4: front view, close-up of the center", 0, 0, (-200, 200), (-80, 210), tris_all,
         [(1, (-150, -O, 14), up), (3, (-127, -O, 0), dn), (4, 4, dn), (5, 5, lf), (6, 6, dn), (7, 7, ur),
          (11, (0, -T, Z_H + 14), (60, 20)), (12, (-8, -T, Z_H), (-60, 10)),
          (17, (0, -(SH_JAW / 2 + 5), Z_H + 55), (60, 15)), (19, 19, (-60, -15)), (14, 14, dr), (16, (101.6, -O, 0), dn), (18, (-150, -O, -25.4), dn)],
         (14, 8.2)),
        ("5_top_view_center.png", "View 5: top view (looking straight down), close-up of the center", 0, 90,
         (-230, 230), (-115, 115), tris_all,
         [(1, (-200, -O, 0), dn), (2, (200, O, 0), up), (9, (30, 30, Z_C1 + T / 2), (0, 40)),
          (9, (30, 30, Z_C1 + T / 2), (0, 40)), (11, (0, -T, Z_H + 14), (70, -30)),
          (14, (-50, -B, 45), (-60, -25)),
          (15, (-50, -40, 45), (-60, 35)), (16, (-101.6, 30, 0), up)], (14, 6.8)),
        ("6_iso_tab_closeup.png", "View 6: 3D close-up of the tabs and shackle", -32, 24,
         (-160, 160), (-15, 215), tris_all,
         [(8, 8, dl), (9, 9, dl), (10, 10, dr), (11, 11, ul), (12, 12, ul), (17, 17, ur), (19, 19, ul)], (12, 10)),
    ]
    for name, title, az, el, xl, yl, tris, labs, fs in views:
        seen, labs2 = set(), []
        for n, k, off in labs:
            if n in seen or n in DROP:
                continue
            seen.add(n)
            if isinstance(k, tuple):
                A[f"{name}:{n}"] = k
                k = f"{name}:{n}"
            labs2.append((REMAP.get(n, n), k, off))
        rv.render(tris, name, title, az, el, xl, yl, labs2, fs, labeled=True)
        rv.render(tris, name, title, az, el, xl, yl, labs2, (fs[0] * 0.78, fs[1]), labeled=False)
        print("wrote", name)


# ------------------------------------------------------------------ handle views (straight / 16 deg / 20 deg)
HL = {
    1: "Front plate",
    2: "Back plate",
    3: "Hole row (1\" pitch)",
    4: "Straight handle (ends in opposite holes)",
    5: "16\u00b0 handle: far end 1 hole over (blue)",
    6: "20\u00b0 handle: far end 2 holes over (pink)",
    7: "Handle end in the front plate (20\u00b0 example)",
    8: "Handle end in the back plate, offset (20\u00b0 example)",
    9: "Bent tabs and shackle (center)",
    10: "3D-printed landmine sleeve (orange)",
}


def render_handle_views(info):
    out = os.path.join(OUT, "views_handles")
    rv.LEGEND = HL
    rv.OUT_L = os.path.join(out, "labeled")
    rv.OUT_C = os.path.join(out, "clean")
    os.makedirs(rv.OUT_L, exist_ok=True)
    os.makedirs(rv.OUT_C, exist_ok=True)
    parts = info["parts"]
    tris_all = rv.tessellate(parts)
    tris_nf = rv.tessellate([p for p in parts if p[0] != "plate_front"])
    O = GAP / 2 + T
    x16f, x16b, x20f, x20b = 4 * IN, 5 * IN, 8 * IN, 10 * IN
    base = {
        1: (-330, -O, 14), 2: (330, O, 14), 3: (-330, -O, 0),
        4: (12 * IN, 0, 16), 5: ((x16f + x16b) / 2, 0, 16), 6: ((x20f + x20b) / 2, 0, 16),
        7: (x20f, -GAP / 2, 0), 8: (x20b, GAP / 2, 0), 9: (0, 0, Z_H), 10: (0, -30, 20),
    }
    rv.A = dict(base)
    up, dn, lf, rt = (0, 45), (0, -45), (-50, 0), (50, 0)
    views = [
        ("1_top_view_full.png", "View 1: top view, full length. Front plate at the bottom, back plate at the top", 0, 90,
         (-430, 430), (-125, 125), tris_all,
         [(1, (-300, -O, 0), dn), (2, (-300, O, 0), up), (4, 4, up), (5, 5, up), (6, 6, up), (7, 7, dn), (8, 8, up),
          (9, 9, up), (10, 10, dn)], (17, 6.4)),
        ("2_top_view_zoom_angled_handles.png", "View 2: top view, zoom on the angled handles (right half)", 0, 90,
         (60, 330), (-120, 120), tris_all,
         [(2, (150, O, 14), up), (1, (150, -O, 14), dn), (5, 5, up), (6, 6, up), (4, 4, up), (7, 7, dn), (8, 8, up)],
         (13, 7.0)),
        ("3_iso_front_left_full.png", "View 3: 3D, from the front-left, full length", -32, 24, (-430, 430), (-150, 215), tris_all,
         [(1, (-250, -O, 14), dn), (2, (250, O, 14), up), (3, (-310, -O, 0), dl) if False else (3, (-310, -O, 0), dn),
          (4, 4, up), (5, 5, up), (6, 6, up), (9, 9, up)], (17, 8.6)),
        ("4_front_view_front_plate_hidden.png", "View 4: front view with the front plate hidden, so each handle shows from end to end", 0, 0,
         (-430, 430), (-60, 215), tris_nf,
         [(2, (-330, O, 14), up), (4, (12 * IN, -GAP / 2, 0), up), (5, 5, up), (6, 6, up), (7, 7, dn), (8, 8, up),
          (9, 9, up)], (17, 6.8)),
        ("5_iso_closeup_angled_handles.png", "View 5: 3D close-up of the angled handles", -32, 24, (20, 300), (-125, 45), tris_all,
         [(5, 5, up), (6, 6, up), (7, 7, dn), (8, 8, up), (2, (150, O, 14), up)], (13, 7.6)),
    ]
    for name, title, az, el, xl, yl, tris, labs, fs in views:
        labs2 = []
        for n, k, off in labs:
            if isinstance(k, tuple):
                rv.A[f"{name}:{n}"] = k
                k = f"{name}:{n}"
            labs2.append((n, k, off))
        rv.render(tris, name, title, az, el, xl, yl, labs2, fs, labeled=True)
        rv.render(tris, name, title, az, el, xl, yl, labs2, (fs[0] * 0.78, fs[1]), labeled=False)
        print("wrote", name)


if __name__ == "__main__":
    info = build()
    asm = cq.Assembly(name="attachment_dual_tab")
    for name, shp, col in info["parts"]:
        asm.add(shp, name=name, color=cq.Color(*col))
    asm.save(os.path.join(OUT, "assembly.step"))
    steel = 7.85e-3
    w = 2 * info["vol"] * steel / 453.6
    print(f"plates: {w:.1f} lb steel ({w*0.4536:.2f} kg)  | plate solid valid: {info['valid']}")
    print(f"overlapping part pairs (must be empty): {info['bad'] if info['bad'] else 'none'}")
    print(f"shelf flat length {SHELF:.1f} mm; tab mid-plane y=+/-{Y_TAB:.2f} (tabs {TAB_CLEAR:.1f} mm apart)")
    print(f"bend 1 tangent z={TOP:.1f}, shelf z={Z_C1:.1f}, bend 2 tangent z={Z_T0:.1f}, hole z={Z_H:.1f}, tab top z={Z_H+TAB_TOP_ABOVE_HOLE:.1f}")
    print(f"overall height bar-bottom to tab top: {(bb.BAR_H/2 + Z_H + TAB_TOP_ABOVE_HOLE)/IN:.2f} in")
    # rough hand check: stress in each shelf bend, load F shared by two shelves
    Z = 2 * W * T ** 2 / 6
    for lb in (250, 450):
        F = lb * 4.448
        single = F * Y_A / Z
        dual = (F / 2) * (Y_A - Y_TAB) / Z
        print(f"  {lb} lb pull: single-tab {single:.0f} MPa | dual-tab {dual:.0f} MPa  (A36 yield ~250 MPa)")
    Fy_single = 250 * Z / Y_A / 4.448
    Fy_dual = 2 * 250 * Z / (Y_A - Y_TAB) / 4.448
    print(f"  load where shelf bend reaches yield: single {Fy_single:.0f} lb | dual {Fy_dual:.0f} lb")
    render_views(info)
    render_handle_views(info)
