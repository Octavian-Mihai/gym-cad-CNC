"""
Custom in-line multi-grip cable + landmine attachment  -  v5, two variants
Units: millimetres.   Run:  python build_both.py

  flat/  : two identical FLAT 1/4" plates, no center plate.
           Clevis = cross-bolt through ears at the top (carabiner clips on the bolt).
  bent_v2/ : Rep x Kleva style. 2 identical BENT 1/4" plates: a straight bar whose top edge
           folds inward into a shelf and then turns up into a tower (2 bends each, bend axes
           along the bar). + 1 flat clevis plate clamped mid-gap by 3 standoffs.

Each folder gets: DXF(s), assembly.step, preview.png
"""
import os
import math
import numpy as np
import cadquery as cq
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

IN = 25.4
HERE = os.path.dirname(os.path.abspath(__file__))

# =============================================================== shared parameters
LENGTH       = 30 * IN        # overall (formed) length
BAR_H        = 2.0 * IN       # plate height along the arms
T            = 0.25 * IN      # 1/4" A36 HRPO
GAP          = 5 * IN         # inner face to inner face of the long arms (= H-5 handle length)
HANDLE_D     = 32.0
PITCH        = 1 * IN
END_MARGIN   = 1 * IN
CORNER_R     = 10.0

LM_D         = 63.5           # landmine hole
LM_Y         = 20.0           # landmine hole centre above the handle row
EAR_Y        = 80.0           # clevis cross-bolt hole height
EAR_R        = 18.0
CLEVIS_D     = 13.5           # 1/2" bolt
CARABINER_GAP = 27.0          # free length of bolt for the carabiner (centred)

# ----------------------------------------------------------------- flat variant
F_HOLE_D     = 13.5           # handle holes (17/32")
F_KEEPOUT_R  = 2.5 * IN       # no handle holes closer than this to the centre
F_RAISE_TOP  = 66.0
F_RAISE_HALF = 56.0
F_RAMP_DEG   = 45.0           # angle of the ramps beside the raised section
F_TIE        = [(-50.0, 45.0), (50.0, 45.0)]   # tie cross-bolts (1/2" + 127 mm spacer)

# ----------------------------------------------------------------- bent v2 variant (tower above the bar)
B_HOLE_D     = F_HOLE_D       # arms stay flat -> same 13.5 mm handle holes as the flat version
B_TOWER_GAP  = 2.5 * IN       # inner face to inner face of the two tower plates
B_R_IN       = T              # inside bend radius (1 x t)
B_K          = 0.40           # K-factor assumption (shop will use its own tables)
B_CLEAR      = 16.0           # min distance hole edge -> bend tangent line

SO_D         = 11.0           # standoff bolt hole (3/8" bolt + slack for bending tolerance)
SO_R         = LM_D / 2 + 9.0 + SO_D / 2        # standoff ring radius around landmine hole
B_BOSS_R     = SO_R + SO_D / 2 + 9.0            # tower boss radius = half width of the bent tab
CP_T         = 0.25 * IN                        # clevis plate thickness
CP_R         = SO_R + SO_D / 2 + 7.0            # clevis plate disc radius
LUG_UP       = 82.0                             # eyelet height above landmine-hole centre
LUG_D        = 16.0


# =============================================================== 2D helpers
def fillet_pts(wp, pts, r):
    sel = None
    for (x, y) in pts:
        b = cq.selectors.BoxSelector((x - 0.6, y - 0.6, -5), (x + 0.6, y + 0.6, 500))
        sel = b if sel is None else sel + b
    return wp.edges("|Z").edges(sel).fillet(r)


def silhouette(kind, half_len, thickness, ear=True, raise_fillet=True, top_drop=0.0):
    """Plate outline in (x, height) coordinates, extruded along Z."""
    h = BAR_H / 2
    ht = h - top_drop                                    # height of the bar's top edge
    s = cq.Workplane("XY").moveTo(0, -top_drop / 2).rect(2 * half_len, 2 * h - top_drop).extrude(thickness)   # (moveTo, not center: center() shifts the DXF origin)
    if kind == "flat":
        a, top = F_RAISE_HALF, F_RAISE_TOP
        tn = math.tan(math.radians(F_RAMP_DEG))
        poly = [(-(a + top / tn), 0), (a + top / tn, 0), (a, top), (-a, top)]
        s = s.union(cq.Workplane("XY").polyline(poly).close().extrude(thickness))
        ramp_base = a + (top - ht) / tn
        groups = [
            ([(sx * half_len, sy) for sx in (-1, 1) for sy in (-h, ht)], CORNER_R),
            ([(sx * ramp_base, ht) for sx in (-1, 1)], 10.0),
        ]
        if raise_fillet:
            groups.append(([(sx * a, top) for sx in (-1, 1)], 10.0))
        if ear:
            e = (cq.Workplane("XY").center(0, 65.0).slot2D(66.0, 2 * EAR_R, 90).extrude(thickness))
            s = s.union(e)                                   # y 32 .. 98, top cap at 98
            groups.append(([(sx * EAR_R, top) for sx in (-1, 1)], 4.0))
    else:   # plain straight bar (arms of the bent variant)
        groups = [([(sx * half_len, sy * h) for sx in (-1, 1) for sy in (-1, 1)], CORNER_R)]
    for pts, r in groups:
        s = fillet_pts(s, pts, r)
    return s


def clevis_plate_2d(P):
    """Flat clevis plate: disc around the landmine hole + eyelet lug on top (drawn at its true height)."""
    zc = P["LM_Z"]
    s = cq.Workplane("XY").center(0, zc).circle(CP_R).extrude(CP_T)
    lug_bot, lug_top = zc + 30.0, zc + LUG_UP + 18.0
    lug = (cq.Workplane("XY").center(0, (lug_bot + lug_top) / 2)
           .slot2D(lug_top - lug_bot, 36.0, 90).extrude(CP_T))
    s = s.union(lug)
    yj = zc + math.sqrt(CP_R ** 2 - 18.0 ** 2)
    s = fillet_pts(s, [(sx * 18.0, yj) for sx in (-1, 1)], 6.0)
    s = drill_z(s, [(0, zc)], LM_D, CP_T)
    s = drill_z(s, P["SO_PTS"], SO_D, CP_T)
    s = drill_z(s, [(0, zc + LUG_UP)], LUG_D, CP_T)
    return s


def drill_z(body, pts, d, thickness):
    cut = (cq.Workplane("XY").workplane(offset=-1).pushPoints(pts)
           .circle(d / 2).extrude(thickness + 2))
    return body.cut(cut)


def cyl_y(r, y0, y1, x, z):
    return cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def tube_y(ro, ri, y0, y1, x, z):
    return cyl_y(ro, y0, y1, x, z).cut(cyl_y(ri, y0 - 1, y1 + 1, x, z))


def row_xs(first_x):
    n = int((LENGTH / 2 - END_MARGIN) // PITCH)
    xs = [i * PITCH for i in range(-n, n + 1)]
    return [x for x in xs if abs(x) >= first_x - 1e-6]


# =============================================================== FLAT variant
def flat_geometry():
    xs = row_xs(F_KEEPOUT_R + 1e-6)
    holes_xy = [(x, 0) for x in xs]
    p = silhouette("flat", LENGTH / 2, T)
    p = drill_z(p, holes_xy, F_HOLE_D, T)
    p = drill_z(p, F_TIE, F_HOLE_D, T)
    p = drill_z(p, [(0, LM_Y)], LM_D, T)
    p = drill_z(p, [(0, EAR_Y)], CLEVIS_D, T)
    return p, xs


def build_flat():
    out = os.path.join(HERE, "flat")
    p2d, xs = flat_geometry()
    cq.exporters.exportDXF(p2d.faces("<Z"), os.path.join(out, "side_plate.dxf"))

    rot = lambda s: s.rotate((0, 0, 0), (1, 0, 0), 90)          # XY -> XZ, thickness toward -y
    right = rot(p2d.val()).translate((0, GAP / 2 + T, 0))        # y in [63.5, 69.85]
    left = right.mirror("XZ")

    parts = [("side_plate_R", right, (0.22, 0.22, 0.24)), ("side_plate_L", left, (0.22, 0.22, 0.24))]
    demo = [-12 * IN, -3 * IN, 3 * IN, 12 * IN]
    for i, x in enumerate(demo):
        parts.append((f"demo_handle_{i+1}", cyl_y(HANDLE_D / 2, -GAP / 2, GAP / 2, x, 0), (0.78, 0.78, 0.8)))
    gold, orange = (0.85, 0.65, 0.2), (0.95, 0.5, 0.15)
    bolt_len = GAP / 2 + T + 10
    parts.append(("clevis_bolt", cyl_y(6.35, -bolt_len, bolt_len, 0, EAR_Y), gold))
    sp = (GAP / 2 - CARABINER_GAP / 2)
    for sgn in (-1, 1):
        y0, y1 = (CARABINER_GAP / 2, GAP / 2) if sgn > 0 else (-GAP / 2, -CARABINER_GAP / 2)
        parts.append((f"clevis_spacer_{'R' if sgn>0 else 'L'}", tube_y(9.5, 6.4, y0, y1, 0, EAR_Y), gold))
    for k, (tx, tz) in enumerate(F_TIE):
        parts.append((f"tie_bolt_{k+1}", cyl_y(6.35, -bolt_len, bolt_len, tx, tz), gold))
        parts.append((f"tie_spacer_{k+1}", tube_y(9.5, 6.4, -GAP / 2, GAP / 2, tx, tz), gold))
    parts.append(("landmine_sleeve_printed", tube_y(31.2, 26.0, -(GAP / 2 + T), GAP / 2 + T, 0, LM_Y), orange))

    checks = {}
    checks["demo handles vs plates (interference mm3)"] = sum(
        pl.intersect(h).Volume() for _, pl, _ in parts[:2] for n, h, _ in parts if n.startswith("demo_handle"))
    info = dict(vol=p2d.val().Volume(), holes=len(xs), first=min(abs(x) for x in xs) / IN, checks=checks)
    return parts, info


# =============================================================== BENT v2 variant
def bent_params():
    h = BAR_H / 2
    R_mid = B_R_IN + T / 2
    R_n = B_R_IN + B_K * T
    y_a = GAP / 2 + T / 2                          # bar mid-plane
    y_t = B_TOWER_GAP / 2 + T / 2                  # tower mid-plane
    d = y_a - y_t                                  # how far the tower is inset
    z_c = h + R_mid                                # bend 1 starts at the bar's top edge
    z_t0 = z_c + R_mid                             # tower flat starts here (tangent line of bend 2)
    leg = d - 2 * R_mid                            # flat shelf between the two bends
    arc = (math.pi / 2) * R_n                      # developed length of one 90 deg bend
    s_t0 = h + 2 * arc + leg                       # flat-pattern height where the tower starts
    shift = s_t0 - z_t0
    LM_Z = z_t0 + B_CLEAR + LM_D / 2               # landmine hole centre height
    c30 = math.cos(math.radians(30))
    so = [(0.0, LM_Z + SO_R), (-SO_R * c30, LM_Z - SO_R * 0.5), (SO_R * c30, LM_Z - SO_R * 0.5)]
    return dict(R_mid=R_mid, R_n=R_n, y_a=y_a, y_t=y_t, d=d, z_c=z_c, z_t0=z_t0, leg=leg, arc=arc,
                s_t0=s_t0, shift=shift, LM_Z=LM_Z, SO_PTS=so,
                bend1=h + arc / 2, bend2=h + arc + leg + arc / 2)


def bent_plate_right(P):
    h = BAR_H / 2
    W = B_BOSS_R
    zlo = h - 8.0
    # straight bar (inner face at y = +GAP/2)
    bar2d = silhouette("bar", LENGTH / 2, T)
    bar = bar2d.val().rotate((0, 0, 0), (1, 0, 0), 90).translate((0, GAP / 2 + T, 0))
    # Z-step ribbon in the y-z plane: up the bar, bend inward (shelf), bend up (tower), extruded along x
    z1 = P["LM_Z"] + B_BOSS_R + 10
    pts = [(P["y_a"], zlo), (P["y_a"], P["z_c"]), (P["y_t"], P["z_c"]), (P["y_t"], z1)]
    w = cq.Wire.makePolygon([cq.Vector(0, y, z) for y, z in pts], close=False)
    verts = [v for v in w.Vertices() if abs(v.Z - P["z_c"]) < 1e-6]
    wf = w.fillet2D(P["R_mid"], verts)
    outline = wf.offset2D(T / 2, "arc")[0]
    face = cq.Face.makeFromWires(outline)
    ribbon = cq.Solid.extrudeLinear(face, cq.Vector(2 * W + 2, 0, 0)).translate((-(W + 1), 0, 0))
    # tower outline in the x-z plane: rectangle up to the hole centre + round boss
    out2d = (cq.Workplane("XY").center(0, (zlo + P["LM_Z"]) / 2).rect(2 * W, P["LM_Z"] - zlo).extrude(300)
             .union(cq.Workplane("XY").center(0, P["LM_Z"]).circle(B_BOSS_R).extrude(300)))
    prism = out2d.val().rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 150, 0))
    tower = ribbon.intersect(prism)
    plate = bar.fuse(tower).clean()

    xs = row_xs(0.0)                                   # full in-line row, no keep-out
    cutters = [cyl_y(B_HOLE_D / 2, -150, 150, x, 0) for x in xs]
    cutters.append(cyl_y(LM_D / 2, -150, 150, 0, P["LM_Z"]))
    cutters += [cyl_y(SO_D / 2, -150, 150, x, z) for x, z in P["SO_PTS"]]
    for c in cutters:
        plate = plate.cut(c)
    return plate, xs


def bent_flat_pattern(P, xs):
    h = BAR_H / 2
    W = B_BOSS_R
    shift = P["shift"]
    s_LM = P["LM_Z"] + shift
    p = silhouette("bar", LENGTH / 2, T)
    tab = (cq.Workplane("XY").center(0, (h - 1 + s_LM) / 2).rect(2 * W, s_LM - (h - 1)).extrude(T)
           .union(cq.Workplane("XY").center(0, s_LM).circle(B_BOSS_R).extrude(T)))
    p = p.union(tab)
    p = drill_z(p, [(x, 0) for x in xs], B_HOLE_D, T)
    p = drill_z(p, [(0, s_LM)], LM_D, T)
    p = drill_z(p, [(x, z + shift) for x, z in P["SO_PTS"]], SO_D, T)
    p = drill_z(p, [(sx * (W + 3.0), h) for sx in (-1, 1)], 6.0, T)       # bend reliefs at the line ends
    return p, s_LM


def build_bent():
    out = os.path.join(HERE, "bent_v2")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    P = bent_params()
    right, xs = bent_plate_right(P)
    left = right.mirror("XZ")
    p2d, s_LM = bent_flat_pattern(P, xs)
    dxf = os.path.join(out, "side_plate.dxf")
    cq.exporters.exportDXF(p2d.faces("<Z"), dxf)
    doc = ezdxf.readfile(dxf)
    doc.layers.add("BEND", color=5)
    msp = doc.modelspace()
    for sb in (P["bend1"], P["bend2"]):
        msp.add_line((-B_BOSS_R, sb), (B_BOSS_R, sb), dxfattribs={"layer": "BEND"})
    doc.saveas(dxf)

    cp2d = clevis_plate_2d(P)
    cq.exporters.exportDXF(cp2d.faces("<Z"), os.path.join(out, "clevis_plate.dxf"))
    rot = lambda sh: sh.rotate((0, 0, 0), (1, 0, 0), 90)
    clevis = rot(cp2d.val()).translate((0, CP_T / 2, 0))             # centred in the gap

    dark, silver, gold, orange = (0.22, 0.22, 0.24), (0.78, 0.78, 0.8), (0.85, 0.65, 0.2), (0.95, 0.5, 0.15)
    parts = [("bent_plate_R", right, dark), ("bent_plate_L", left, dark), ("clevis_plate", clevis, (0.55, 0.57, 0.62))]
    demo = [-12 * IN, -3 * IN, 3 * IN, 12 * IN]
    for i, x in enumerate(demo):
        parts.append((f"demo_handle_{i+1}", cyl_y(HANDLE_D / 2, -GAP / 2, GAP / 2, x, 0), silver))
    tg = B_TOWER_GAP / 2
    blen = tg + T + 10
    for k, (x, z) in enumerate(P["SO_PTS"]):
        parts.append((f"standoff_bolt_{k+1}", cyl_y(4.76, -blen, blen, x, z), gold))
        parts.append((f"standoff_spacer_{k+1}R", tube_y(6.35, 5.0, CP_T / 2, tg, x, z), gold))
        parts.append((f"standoff_spacer_{k+1}L", tube_y(6.35, 5.0, -tg, -CP_T / 2, x, z), gold))
    parts.append(("landmine_sleeve_printed", tube_y(31.2, 26.0, -(tg + T), tg + T, 0, P["LM_Z"]), orange))

    bad = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            a, b = parts[i], parts[j]
            if a[0].startswith("demo_handle") and b[0].startswith("demo_handle"):
                continue
            v = a[1].intersect(b[1]).Volume()
            if v > 1.0:
                bad.append((a[0], b[0], round(v, 1)))
    checks = {"overlapping part pairs (mm3, must be empty)": bad if bad else "none",
              "plate solid valid": right.isValid()}
    info = dict(vol=right.Volume(), cvol=cp2d.val().Volume(), holes=len(xs), first=0, checks=checks, P=P, s_LM=s_LM)
    return parts, info


# =============================================================== rendering
def _tris(parts):
    out = []
    for name, shp, col in parts:
        v, t = shp.tessellate(0.4, 0.3)
        V = np.array([[q.x, q.y, q.z] for q in v])
        out.append((V[np.array(t)], np.array(col)))
    return out


def _view(ax, tris, az, el, xlim, ylim, label):
    a, e = math.radians(az), math.radians(el)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, math.cos(e), -math.sin(e)], [0, math.sin(e), math.cos(e)]])
    L = np.array([-0.3, -0.6, 0.7]); L /= np.linalg.norm(L)
    polys, cols, depth = [], [], []
    for P, col in tris:
        Q = (P.reshape(-1, 3) @ Rz.T @ Rx.T).reshape(-1, 3, 3)
        n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])
        n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
        shade = 0.40 + 0.60 * np.abs(n @ L)
        polys.append(Q[:, :, [0, 2]])
        cols.append(np.clip(col[None, :] * shade[:, None], 0, 1))
        depth.append(Q[:, :, 1].mean(axis=1))
    polys = np.concatenate(polys); cols = np.concatenate(cols); depth = np.concatenate(depth)
    order = np.argsort(-depth)
    pc = PolyCollection(polys[order], facecolors=cols[order], edgecolors=cols[order], linewidths=0.3)
    ax.add_collection(pc)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(label, fontsize=11, loc="left")


def render(parts, path, title, iso_y=(-90, 140), front_y=(-45, 125)):
    tris = _tris(parts)
    fig = plt.figure(figsize=(13, 12.5))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.35, 0.62, 0.62])
    _view(fig.add_subplot(gs[0]), tris, -32, 24, (-230, 230), iso_y, "3D view (centre zone, handles at 4 demo positions)")
    _view(fig.add_subplot(gs[1]), tris, 0, 0, (-395, 395), front_y, "Front elevation (full 30 in)")
    _view(fig.add_subplot(gs[2]), tris, 0, 90, (-395, 395), (-85, 85), "Top plan (full 30 in)")
    fig.suptitle(title, fontsize=14, y=0.995)
    plt.tight_layout()
    plt.savefig(path, dpi=75)
    plt.close(fig)


def save_step(parts, path):
    asm = cq.Assembly(name="attachment")
    for name, shp, col in parts:
        asm.add(shp, name=name, color=cq.Color(*col))
    asm.save(path)


# =============================================================== main
if __name__ == "__main__":
    steel = 7.85e-3
    for name, builder in (("flat", build_flat), ("bent_v2", build_bent)):
        parts, info = builder()
        out = os.path.join(HERE, name)
        save_step(parts, os.path.join(out, "assembly.step"))
        title = {"flat": "FLAT version: 2 identical flat plates, cross-bolt clevis, no center plate",
                 "bent_v2": "BENT v2 (Rep x Kleva style): bar folds into shelf + tower, clevis plate, 3 standoffs"}[name]
        kw = dict(iso_y=(-90, 230), front_y=(-45, 205)) if name == "bent_v2" else {}
        render(parts, os.path.join(out, "preview.png"), title, **kw)
        w = 2 * info["vol"] * steel / 453.6
        extra = info.get("cvol", 0) * steel / 453.6
        print(f"== {name.upper()} ==  plates: {w + extra:.1f} lb steel ({(w + extra)*0.4536:.2f} kg)"
              + (f"  [2 bent plates {w:.1f} lb + clevis plate {extra:.1f} lb]" if extra else ""))
        print(f"   handle holes per plate: {info['holes']}" + (f", first at +/-{info['first']:.0f} in" if name == "flat" else " (full row, no keep-out)"))
        for k, v in info["checks"].items():
            print(f"   {k}: {v}")
        if name == "bent_v2":
            P = info["P"]
            print(f"   tower inset {P['d']:.1f} mm each side; flat shelf between bends {P['leg']:.1f} mm; two 90 deg bends per plate")
            print(f"   bend tangent lines at z={BAR_H/2:.1f} and z={P['z_t0']:.1f}; landmine hole centre z={P['LM_Z']:.1f} mm above handle row")
            print(f"   overall height bar-bottom to lug top: {(BAR_H/2 + P['LM_Z'] + LUG_UP + 18)/IN:.2f} in  (Rep Atlas: 9 in)")
            print(f"   standoff ring radius {SO_R:.1f} mm, web to landmine hole {SO_R - LM_D/2 - SO_D/2:.1f} mm, tab width {2*B_BOSS_R:.0f} mm")
            print(f"   flat blank: 30 in x {(info['s_LM'] + B_BOSS_R + BAR_H/2)/IN:.2f} in; bend lines at s={P['bend1']:.1f} and {P['bend2']:.1f} mm")
