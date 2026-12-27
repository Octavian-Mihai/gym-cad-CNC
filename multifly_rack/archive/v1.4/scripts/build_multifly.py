"""
MULTIFLY-STYLE RACK ATTACHMENT  (v1, laser-cut plate + a few bought parts)
===========================================================================
Dual-arm fly / pec-deck attachment for a 3x3 in rack (11 ga, 5/8 in holes, 2 in pitch, side to side).
Inspired by the public description of the Dialed Motion Multifly: rack carriage, pivoting body
(horizontal -> vertical), two arms, ONE external cable from your existing cable machine.
This is an independent design; no patented cam mechanism is copied (resistance here is a plain drum, see README).

Run:  .venv/bin/python scripts/build_multifly.py
Out:  cnc_files/*.dxf (flat patterns, 1 file per part)   cad/*.step   previews/*.png   checks printed to console

Units mm.  World frame: X = away from rack, Y = left/right, Z = up.  Rack upright centre line at x = 0,
rack front face at x = +38.1.  Body frame: u = body long axis, n = arm-axis normal, y = lateral.
Body tilt theta: 0 = body horizontal, arms hang DOWN from it (arms sweep a horizontal plane: flat fly)
                 90 = body vertical, rising up from the pivot, arms point at the user (vertical sweep plane)
"""
import math
import os
import sys

import ezdxf
import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, MultiPoint, box
from shapely.ops import unary_union

import cadquery as cq

IN = 25.4
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CNC = os.path.join(ROOT, "cnc_files")
CAD = os.path.join(ROOT, "cad")
PRE = os.path.join(ROOT, "previews")
for d in (CNC, CAD, PRE):
    os.makedirs(d, exist_ok=True)

# ----------------------------------------------------------------------------- parameters
T = 6.35                    # plate: 1/4 in A36 HRP&O (laser cut; ears bent once)
UP = 76.2                   # 3 in upright
X_FACE = UP / 2
GAP_C = UP + 1.8            # inner gap between the two carriage plates (0.9 mm each side, powder coat)
PIN_SEP = 152.4             # carriage hitch pins, 6 in apart (works for 2 in rack pitch)
HOLE_PIN = 16.5             # 5/8 in hitch pin
HOLE_BOLT34 = 19.8          # 3/4 in bolt
HOLE_BOLT12 = 13.5          # 1/2 in bolt
HOLE_BOLT38 = 10.4          # 3/8 in bolt
HOLE_TUBE = 25.6            # 1 in OD tube, snug
HOLE_TUBE_SLIP = 26.2       # 1 in OD tube, rotating fit
HOLE_BUSH = 31.6            # 1-1/4 in OD sleeve bushing, press fit (ream/hone after cutting)

# pivot geometry (carriage frame; the pivot sits between the two hitch pins in height)
X_P = X_FACE + 75.0
Z_P = -PIN_SEP / 2
R_LOCK = 110.0
LOCK_ANGLES = list(range(0, 91, 15))     # body tilt positions, 15 deg steps

# body
D_EAR = 80.0                # ear depth below BP back face
D_PIV = 40.0                # pivot is 40 below BP back face (middle of ear)
EAR_OUTER = GAP_C - 1.8                  # ears sit INSIDE the carriage plates (0.9 mm clearance each side)
EAR_INNER = EAR_OUTER - 2 * T
U_EAR0, U_EAR1 = -40.0, 145.0
U_WIDE0, U_WIDE1 = 148.0, 365.0
HALF_W = 215.0
U_HUB, Y_HUB = 240.0, 95.0
R_FL, R_CORE = 84.0, 75.0   # drum flange / core radius
ARM_W, ARM_LEN = 50.0, 345.0
HANDLE_HOLES = [190.0 + 25.4 * k for k in range(6)]
R_STOP = 100.0
STOP_ANGLES = [-27 + 12 * k for k in range(10)]   # -27 ... 81
SPACERS = [(175.0, 195.0), (175.0, -195.0), (165.0, 0.0), (335.0, 0.0)]   # clear of the cable legs at y = +-Y_LEG
# layer stack along n (from pivot):  BP | shim | arm | core | flange2 | shim | FP
SHIM = 9.0                  # room for bolt heads / nuts of the drum bolts
N_BP0 = D_PIV
N_ARM0 = N_BP0 + T + SHIM
N_CORE0 = N_ARM0 + T
N_FL20 = N_CORE0 + T
T316 = 4.7625               # 3/16 in plate, for the lightly loaded parts (flanges that only guide the cable)
N_FP0 = N_FL20 + T316 + SHIM
SPACER_LEN = N_FP0 - (N_BP0 + T)

# ---- cable system (v1.1 routing, v1.4 equaliser) ----
# Each drum's cable leaves the OUTER side of its drum and runs straight back (parallel to u) in the drum-groove
# plane, to its own pivot pulley. The pivot pulleys sit on the pivot axis outboard of the carriage plates, so the
# cable path does not care about the arm angle, and only changes by R_PP * tilt with the body tilt. From the rear
# of each pivot pulley both cables run up to ONE bought swivel pulley block (the equaliser); your machine's cable
# clips to its eye.
RD = 75.0 + 2.4                     # drum pitch radius (core 75 + half of 3/16 in cable)
CABLE_N = N_CORE0 + T / 2           # cable plane, measured from the pivot along n
R_PP = CABLE_N                      # pivot-pulley pitch radius: makes the leg tangent to it
R_PP_CORE = R_PP - 2.4
R_PP_FL = R_PP_CORE + 7.5
PP_LAYERS = (T316, T, T316)          # flange (3/16) + core (1/4) + flange (3/16)
PP_W = sum(PP_LAYERS)
Y_LEG = Y_HUB + RD                  # lateral position of each cable leg
CARR_OUT = GAP_C / 2 + T            # outer face of a carriage plate
OUTBOARD_END = Y_LEG + PP_W / 2 + 0.5
KEEP_ANG = 235.0                    # keeper rod: in the cable wrap zone at every tilt, clear of rack and ears
KEEP_R = R_PP_FL + 2.6 + 19.05 / 2
# ---- equaliser (v1.4): a BALANCE BAR (whiffletree) in the retractor cartridge (scripts/build_retractor.py).
# Each leg runs straight up from its pivot pulley to one end of the bar, so the legs stay in the pivot-pulley plane
# (no side angle at all), and the bar can sit right above the carriage. The bar pivots in the middle: one arm alone
# tips it, both arms pull it down; each arm always gets half the load.
BAR_X = 78.0                        # x of the bar / reel-core plane (set by the cartridge stack; build_retractor checks it)
H_BAR = 380.0                       # bar pivot above the body pivot, tilt 0, both arms on their open stops

# bend (90 deg, inside radius = t, A36, K=0.33 -> confirm with your shop's bend table!)
BEND_R = T
OSSB = BEND_R + T
K = 0.33
BA = math.pi / 2 * (BEND_R + K * T)
H_OUT = D_EAR + T
Y_TAN = EAR_OUTER / 2 - OSSB                  # bend start (flat side)
Y_BEND_END = Y_TAN + BA
Y_TIP = Y_BEND_END + (H_OUT - OSSB)
Y_PIV_FLAT = Y_TIP - (D_EAR - D_PIV)

# arm range (rest angles); see checks
PSI_OUT = 61.0
PSI_IN = -7.0
STOP_OUT_PHI = 81
STOP_IN_PHI = -27
WRAP0 = 20.0                                   # cable already on the drum with the arms fully open
ANCHOR_LOCAL = 90.0 - WRAP0 - PSI_OUT          # keyhole angle in the drum core, from the arm axis
KEEP_X = X_P + KEEP_R * math.cos(math.radians(KEEP_ANG))
KEEP_Z = Z_P + KEEP_R * math.sin(math.radians(KEEP_ANG))
# outboard plates: carry the outer end of the pivot axle (double support), tied to the carriage by the keeper rod and
# two spacer bolts placed in the rear-bottom quadrant, where the cable never runs at any tilt
OB_SPACERS = [(200.0, 95.0), (265.0, 95.0)]       # (angle deg, radius) about the pivot
OB_PTS = [(X_P + r * math.cos(math.radians(a)), Z_P + r * math.sin(math.radians(a))) for a, r in OB_SPACERS]


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r, resolution=24).buffer(r, resolution=24)


# ----------------------------------------------------------------------------- part definition
def t_label(t):
    return "3/16in (4.76mm)" if abs(t - T316) < 0.01 else "1/4in (6.35mm)"


class Part:
    def __init__(self, name, qty, outline, holes, bends=None, note="", t=None):
        self.name, self.qty, self.outline, self.holes = name, qty, outline, holes
        self.bends, self.note = bends or [], note
        self.t = T if t is None else t

    def mass(self):
        return (self.outline.area - sum(h.area for h in self.hole_polys())) * self.t * 7.85e-6

    def hole_polys(self):
        out = []
        for h in self.holes:
            if h[0] == "c":
                out.append(Point(h[1], h[2]).buffer(h[3] / 2, resolution=32))
            else:
                out.append(h[1])
        return out


def circ(x, y, d):
    return ("c", x, y, d)


def slot(x0, y0, x1, y1, w):
    from shapely.geometry import LineString
    return ("p", LineString([(x0, y0), (x1, y1)]).buffer(w / 2, resolution=24))


# ---- carriage plate (x,z flat, qty 2) ----------------------------------------------------
def carriage_plate():
    holes = [circ(0, 0, HOLE_PIN), circ(0, -PIN_SEP, HOLE_PIN), circ(X_P, Z_P, HOLE_BOLT34),
             circ(KEEP_X, KEEP_Z, HOLE_BOLT12)]                               # cable keeper rod
    holes += [circ(x, z, HOLE_BOLT12) for x, z in OB_PTS]                     # outboard-plate spacer bolts
    for a in LOCK_ANGLES:
        holes.append(circ(X_P + R_LOCK * math.cos(math.radians(a)), Z_P + R_LOCK * math.sin(math.radians(a)), HOLE_PIN))
    pad = 24.0
    centers = [(h[1], h[2]) for h in holes]
    pts = unary_union([Point(c).buffer(pad, resolution=24) for c in centers] +
                      [box(-X_FACE, -PIN_SEP - pad, 0, pad)])
    outline = pts.convex_hull.buffer(-8, resolution=24).buffer(8, resolution=24)
    return Part("carriage_plate", 2, outline, holes,
                note="1/4in A36. Rear edge sits flush with upright back face. Two plates straddle the 3x3 upright.")


# ---- body back plate (BP) flat pattern, with bent ears ------------------------------------
def body_back_plate():
    ear_zone = rrect(U_EAR0, -Y_TIP, U_EAR1, Y_TIP, 10)
    wide = rrect(U_WIDE0, -HALF_W, U_WIDE1, HALF_W, 25)
    bridge = box(U_EAR1 - 5, -Y_TAN, U_WIDE0 + 5, Y_TAN)
    outline = unary_union([ear_zone, wide, bridge])
    holes = []
    for s in (1, -1):
        holes.append(circ(0, s * Y_PIV_FLAT, HOLE_TUBE_SLIP))            # body pivot: ears turn on the clamped 1 in tube
        holes.append(circ(R_LOCK, s * Y_PIV_FLAT, HOLE_PIN))             # lock pin
    holes += body_common_holes()
    bends = [((U_EAR0, s * (Y_TAN + BA / 2)), (U_EAR1, s * (Y_TAN + BA / 2))) for s in (1, -1)]
    return Part("body_back_plate", 1, outline, holes, bends,
                note="Bend both ears 90 deg toward the SAME side (the ears sit between the carriage plates). Inside radius = 1 plate "
                     "thickness. Flat pattern uses K=0.33: replace with your fabricator's bend deduction.")


# lightening window between the two arm hubs (the hub loads run forward to the pivot ears along |y| ~ 95; the stop
# hole arcs fill the area behind the hubs, so that is the only low-stress patch big enough)
BODY_WINDOWS = [rrect(190.0, -52.0, 305.0, 52.0, 14)]


def body_common_holes():
    holes = []
    for s in (1, -1):
        holes.append(circ(U_HUB, s * Y_HUB, HOLE_BOLT34))                # arm pivot bolts
        for phi in STOP_ANGLES:
            a = math.radians(phi)
            holes.append(circ(U_HUB + R_STOP * math.cos(a), s * (Y_HUB + R_STOP * math.sin(a)), HOLE_BOLT12))
    for (u, y) in SPACERS:
        holes.append(circ(u, y, HOLE_BOLT12))
    for w in BODY_WINDOWS:                                               # lightening windows (low-stress zones)
        holes.append(("p", w))
    return holes


def body_front_plate():
    outline = rrect(U_WIDE0, -HALF_W, U_WIDE1, HALF_W, 25)
    return Part("body_front_plate", 1, outline, body_common_holes(),
                note="Mirror-free: same hole pattern as the back plate (hole-for-hole in the wide section).")


# ---- arm (symmetric about its axis -> one part, qty 2) --------------------------------------
def bolt_ring(r=40.0):
    return [circ(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), HOLE_BOLT38) for a in (45, 135, 225, 315)]


def arm_plate():
    hub = Point(0, 0).buffer(R_FL, resolution=48)
    bar = rrect(0, -ARM_W / 2, ARM_LEN, ARM_W / 2, ARM_W / 2 - 1)
    outline = unary_union([hub, bar])
    holes = [circ(0, 0, HOLE_BUSH)] + bolt_ring()
    holes += [circ(x, 0, HOLE_BOLT12) for x in HANDLE_HOLES]
    return Part("arm_plate", 2, outline, holes,
                note="Identical left/right: flip the part over. Handle bolts 1/2in at 1in pitch.")


def drum_core():
    outline = Point(0, 0).buffer(R_CORE, resolution=48)
    # cable anchor: keyhole at ANCHOR_LOCAL from the arm axis (WRAP0 of cable on the drum with arms open);
    # the swaged ball drops into the hole, the cable exits through the slot into the groove
    a = math.radians(ANCHOR_LOCAL)
    cx, cy = 47.0 * math.cos(a), 47.0 * math.sin(a)
    holes = [circ(0, 0, HOLE_BUSH)] + bolt_ring() + [circ(cx, cy, 11.0),
                                                      slot(cx, cy, R_CORE * math.cos(a) * 1.05, R_CORE * math.sin(a) * 1.05, 6.6)]
    return Part("drum_core", 2, outline, holes,
                note="Sets cable groove (= plate thickness). Core is for 3/16in cable. Flip over for the other arm.")


def drum_flange():
    outline = Point(0, 0).buffer(R_FL, resolution=48)
    return Part("drum_flange", 2, outline, [circ(0, 0, HOLE_BUSH)] + bolt_ring(), t=T316,
                note="Second flange of the cable drum (the arm plate hub is the first flange).")


def pp_holes():
    return [circ(0, 0, HOLE_BUSH)] + [circ(40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a)), 6.8)
                                      for a in (90, 210, 330)]


def pivot_pulley_core():
    return Part("pivot_pulley_core", 2, Point(0, 0).buffer(R_PP_CORE, resolution=64), pp_holes(),
                note="Cable groove of the pivot pulley. 3 x 1/4in bolts clamp core between two flanges.")


def pivot_pulley_flange():
    return Part("pivot_pulley_flange", 4, Point(0, 0).buffer(R_PP_FL, resolution=64), pp_holes(), t=T316,
                note="Two per pivot pulley.")


def outboard_plate():
    holes = [circ(X_P, Z_P, HOLE_BOLT34), circ(KEEP_X, KEEP_Z, HOLE_BOLT12)] + [circ(x, z, HOLE_BOLT12) for x, z in OB_PTS]
    outline = unary_union([Point(h[1], h[2]).buffer(22, resolution=24) for h in holes]).convex_hull
    outline = outline.buffer(-4, resolution=24).buffer(4, resolution=24)
    return Part("pivot_outboard_plate", 2, outline, holes,
                note="Outside each pivot pulley: gives the pivot axle a second support. Same x-z frame as the carriage plate.")


PARTS = [carriage_plate(), body_back_plate(), body_front_plate(), arm_plate(), drum_core(), drum_flange(),
         pivot_pulley_core(), pivot_pulley_flange(), outboard_plate()]


# ----------------------------------------------------------------------------- DXF
def write_dxf(p):
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    doc.layers.add("CUT", color=7)
    doc.layers.add("BEND", color=1)
    doc.layers.add("NOTE", color=3)
    msp = doc.modelspace()
    ext = list(p.outline.exterior.coords)[:-1]
    msp.add_lwpolyline(ext, close=True, dxfattribs={"layer": "CUT"})
    for h in p.holes:
        if h[0] == "c":
            msp.add_circle((h[1], h[2]), h[3] / 2, dxfattribs={"layer": "CUT"})
        else:
            msp.add_lwpolyline(list(h[1].exterior.coords)[:-1], close=True, dxfattribs={"layer": "CUT"})
    for (a, b) in p.bends:
        msp.add_line(a, b, dxfattribs={"layer": "BEND"})
    minx, miny, maxx, maxy = p.outline.bounds
    msp.add_text(f"{p.name}  qty {p.qty}  {t_label(p.t)} A36 HRP&O", height=6,
                 dxfattribs={"layer": "NOTE"}).set_placement((minx, miny - 14))
    fn = os.path.join(CNC, f"{p.name}_x{p.qty}.dxf")
    doc.saveas(fn)
    return fn


# ----------------------------------------------------------------------------- CAD solids
def plane(origin, xdir, normal):
    return cq.Plane(origin=tuple(float(v) for v in origin), xDir=tuple(float(v) for v in xdir),
                    normal=tuple(float(v) for v in normal))


def extrude_part(p, pl, t=None, outline=None, holes=None):
    t = p.t if t is None else t
    outline = p.outline if outline is None else outline
    holes = p.holes if holes is None else holes
    s = cq.Workplane(pl).polyline(list(outline.exterior.coords)[:-1]).close().extrude(t)
    for h in holes:
        if h[0] == "c":
            cut = cq.Workplane(pl).center(h[1], h[2]).circle(h[3] / 2).extrude(t)
        else:
            cut = cq.Workplane(pl).polyline(list(h[1].exterior.coords)[:-1]).close().extrude(t)
        s = s.cut(cut)
    return s


def cyl(origin, axis, d, length):
    ax = np.array(axis, float)
    ax /= np.linalg.norm(ax)
    return cq.Workplane(plane(origin, np.cross(ax, [1, 0, 0]) if abs(ax[0]) < 0.9 else np.cross(ax, [0, 1, 0]), ax)) \
        .circle(d / 2).extrude(length)


def body_frame(theta):
    t = math.radians(theta)
    u = np.array([math.cos(t), 0, math.sin(t)])      # body axis: rises from horizontal (0) to vertical (90)
    n = np.array([math.sin(t), 0, -math.cos(t)])     # arm axis: down at 0 deg, toward the user (+X) at 90 deg
    y = np.array([0, -1.0, 0])                       # = n x u, so plate-local y is world -Y (parts are symmetric)
    P = np.array([X_P, 0, Z_P])
    return P, u, n, y


def to_world(P, u, n, y, a, b, c):
    return P + u * a + y * b + n * c


def build_assembly(theta=0.0, psi_r=PSI_OUT, psi_l=PSI_OUT, cables=True):
    """returns list of (name, cq solid, rgb)"""
    parts = {p.name: p for p in PARTS}
    P, u, n, y = body_frame(theta)
    out = []
    # carriage plates
    cp = parts["carriage_plate"]
    for s, name in ((1, "carriage_plate_R"), (-1, "carriage_plate_L")):
        pl = plane((0, s * (GAP_C / 2 + T) if s == 1 else -GAP_C / 2, 0), (1, 0, 0), (0, -1, 0))
        out.append((name, extrude_part(cp, pl), (0.45, 0.47, 0.5)))
    # body back plate in 3D: neck+wide planar, ears as boxes
    bp = parts["body_back_plate"]
    neck3 = unary_union([rrect(U_EAR0, -EAR_OUTER / 2, U_EAR1, EAR_OUTER / 2, 10),
                         rrect(U_WIDE0, -HALF_W, U_WIDE1, HALF_W, 25), box(U_EAR1 - 5, -Y_TAN, U_WIDE0 + 5, Y_TAN)])
    holes3 = [h for h in body_common_holes()]
    pl = plane(P + n * N_BP0, u, n)
    out.append(("body_back_plate", extrude_part(bp, pl, outline=neck3, holes=holes3), (0.2, 0.35, 0.6)))
    for s in (1, -1):
        ear = rrect(U_EAR0, -D_EAR + D_PIV, U_EAR1, D_PIV + T, 10)
        pl = plane(P + y * (EAR_OUTER / 2 if s == 1 else -EAR_OUTER / 2), u, -y)
        # plane normal -y: yDir = n; extrude T toward -y for s=+1 (outer -> inner); for s=-1 normal -y goes outward
        if s == 1:
            ear_s = extrude_part(bp, pl, outline=ear, holes=[circ(0, 0, HOLE_TUBE_SLIP), circ(R_LOCK, 0, HOLE_PIN)])
        else:
            pl = plane(P + y * (-EAR_INNER / 2), u, -y)
            ear_s = extrude_part(bp, pl, outline=ear, holes=[circ(0, 0, HOLE_TUBE_SLIP), circ(R_LOCK, 0, HOLE_PIN)])
        out.append((f"body_ear_{'R' if s == 1 else 'L'}", ear_s, (0.2, 0.35, 0.6)))
    fp = parts["body_front_plate"]
    out.append(("body_front_plate", extrude_part(fp, plane(P + n * N_FP0, u, n)), (0.25, 0.42, 0.7)))
    # arms + drum discs
    for s, psi in ((1, psi_r), (-1, psi_l)):
        ang = math.radians(psi)

        def xf(shape):
            sh = shape if s == 1 else affinity.scale(shape, 1, -1, origin=(0, 0))
            sh = affinity.rotate(sh, math.degrees(ang) * s, origin=(0, 0))
            return affinity.translate(sh, U_HUB, s * Y_HUB)

        def xh(h):
            if h[0] == "c":
                pt = Point(h[1], h[2])
                pt = xf(pt)
                return circ(pt.x, pt.y, h[3])
            return ("p", xf(h[1]))
        for pname, n0, col in (("arm_plate", N_ARM0, (0.85, 0.35, 0.15)),
                               ("drum_core", N_CORE0, (0.6, 0.6, 0.62)),
                               ("drum_flange", N_FL20, (0.85, 0.35, 0.15))):
            pt = parts[pname]
            out.append((f"{pname}_{'R' if s == 1 else 'L'}",
                        extrude_part(pt, plane(P + n * n0, u, n), outline=xf(pt.outline),
                                     holes=[xh(h) for h in pt.holes]), col))
        # arm pivot hardware: 1 in tube + 3/4 bolt
        hub = to_world(P, u, n, y, U_HUB, s * Y_HUB, N_BP0 + T)
        out.append((f"pivot_tube_{s}", cyl(hub, n, 25.4, SPACER_LEN), (0.75, 0.75, 0.78)))
        out.append((f"pivot_bolt_{s}", cyl(hub - n * (T + 6), n, 19.05, SPACER_LEN + 2 * T + 12), (0.2, 0.2, 0.22)))
    # stop pins
    for s, psi_phi in ((1, STOP_OUT_PHI), (1, STOP_IN_PHI), (-1, STOP_OUT_PHI), (-1, STOP_IN_PHI)):
        a = math.radians(psi_phi)
        pos = to_world(P, u, n, y, U_HUB + R_STOP * math.cos(a), s * (Y_HUB + R_STOP * math.sin(a)), N_BP0 + T)
        out.append((f"stop_pin_{len(out)}", cyl(pos, n, 19.05, SPACER_LEN), (0.75, 0.75, 0.78)))
    for (su, sy) in SPACERS:
        pos = to_world(P, u, n, y, su, sy, N_BP0 + T)
        out.append((f"spacer_{len(out)}", cyl(pos, n, 19.05, SPACER_LEN), (0.75, 0.75, 0.78)))
    # pivot: inner tube (clamped, ears turn on it), long 3/4 rod, outboard tubes, pivot pulleys, keeper
    Y = np.array([0, 1.0, 0])
    out.append(("pivot_tube_body", cyl(P - Y * (GAP_C - 0.6) / 2, Y, 25.4, GAP_C - 0.6), (0.75, 0.75, 0.78)))
    out.append(("pivot_rod", cyl(P - Y * (OUTBOARD_END + T + 18), Y, 19.05, 2 * (OUTBOARD_END + T) + 36), (0.2, 0.2, 0.22)))
    K = np.array([KEEP_X, 0, KEEP_Z])
    out.append(("keeper_rod", cyl(K - Y * (OUTBOARD_END + T + 14), Y, 12.7, 2 * (OUTBOARD_END + T) + 28), (0.2, 0.2, 0.22)))
    obp = parts["pivot_outboard_plate"]
    for s in (1, -1):
        y0 = OUTBOARD_END + T if s == 1 else -OUTBOARD_END
        out.append((f"outboard_plate_{s}", extrude_part(obp, plane((0, y0, 0), (1, 0, 0), (0, -1, 0))), (0.45, 0.47, 0.5)))
        for k, (x, z) in enumerate(OB_PTS):
            out.append((f"outboard_spacer_{s}_{k}", cyl(np.array([x, 0, z]) + Y * s * CARR_OUT, Y * s, 19.05,
                                                        OUTBOARD_END - CARR_OUT), (0.75, 0.75, 0.78)))
    out.append(("keeper_sleeve_in", cyl(K - Y * GAP_C / 2, Y, 19.05, GAP_C), (0.75, 0.75, 0.78)))
    for s in (1, -1):
        sY = Y * s
        out.append((f"outboard_tube_{s}", cyl(P + sY * CARR_OUT, sY, 25.4, OUTBOARD_END - CARR_OUT), (0.75, 0.75, 0.78)))
        out.append((f"pp_spacer_{s}", cyl(P + sY * CARR_OUT, sY, 31.75, Y_LEG - PP_W / 2 - CARR_OUT), (0.6, 0.6, 0.62)))
        y0 = Y_LEG - PP_W / 2
        for k, (r_, col) in enumerate(((R_PP_FL, (0.85, 0.35, 0.15)), (R_PP_CORE, (0.6, 0.6, 0.62)), (R_PP_FL, (0.85, 0.35, 0.15)))):
            out.append((f"pp_{s}_{k}", cyl(P + sY * y0, sY, 2 * r_, PP_LAYERS[k]), col))
            y0 += PP_LAYERS[k]
        out.append((f"keeper_sleeve_{s}", cyl(K + sY * CARR_OUT, sY, 19.05, OUTBOARD_END - CARR_OUT), (0.75, 0.75, 0.78)))
    if cables:
        out += cable_solids(theta, psi_r, psi_l)
    lp = P + u * R_LOCK
    out.append(("lock_pin", cyl(lp - y * (GAP_C / 2 + T + 10), y, 15.875, GAP_C + 2 * T + 20), (0.15, 0.15, 0.15)))
    for z in (0, -PIN_SEP):
        out.append((f"hitch_pin_{len(out)}", cyl((0, -(GAP_C / 2 + T + 12), z), (0, 1, 0), 15.875, GAP_C + 2 * T + 24), (0.15, 0.15, 0.15)))
    return out


def leg_end_z(theta, psi):
    """height of one bar end: each leg has a fixed length, so its end drops by the extra wrap on the pivot pulley
    (tilt) plus what its drum has wound (arm closed from the open stop)"""
    return Z_P + H_BAR - R_PP * math.radians(theta) - RD * math.radians(PSI_OUT - psi)


def cable_points(theta, side, psi=PSI_OUT):
    """world polyline of one cable leg: drum -> pivot pulley -> straight up to its end of the balance bar"""
    P, u, n, y = body_frame(theta)
    yl = side * Y_LEG                                   # local lateral coordinate
    pts = [to_world(P, u, n, y, U_HUB, yl, CABLE_N), to_world(P, u, n, y, 0.0, yl, CABLE_N)]
    yw = pts[-1][1]
    end = np.array([BAR_X, yw, leg_end_z(theta, psi)])
    vx, vz = end[0] - X_P, end[2] - Z_P
    a_exit = math.atan2(vz, vx) + math.acos(R_PP / math.hypot(vx, vz)) - 2 * math.pi   # tangent point, past the rear
    a0 = math.radians(theta - 90.0)                     # arrival tangent (world angle in the x-z plane)
    for a in np.linspace(a0, a_exit, 14)[1:]:
        pts.append(np.array([X_P + R_PP * math.cos(a), yw, Z_P + R_PP * math.sin(a)]))
    pts.append(end)
    return pts


def cable_solids(theta, psi_r=PSI_OUT, psi_l=PSI_OUT):
    out = []
    for side, psi in ((1, psi_r), (-1, psi_l)):
        pts = cable_points(theta, side, psi)
        for i in range(len(pts) - 1):
            v = pts[i + 1] - pts[i]
            L = np.linalg.norm(v)
            if L > 0.5:
                out.append((f"cable_{side}_{i}", cyl(pts[i], v, 4.8, L), (0.05, 0.05, 0.05)))
    return out


# ----------------------------------------------------------------------------- checks
def checks():
    print("\n=== GEOMETRY CHECKS ===")
    parts = {p.name: p for p in PARTS}
    # 1. holes: min web between holes and to edge
    for p in PARTS:
        hp = p.hole_polys()
        worst_web, worst_edge = 1e9, 1e9
        for i, a in enumerate(hp):
            worst_edge = min(worst_edge, p.outline.exterior.distance(a))
            for b in hp[i + 1:]:
                worst_web = min(worst_web, a.distance(b))
        print(f"{p.name:20s} qty {p.qty}  bbox {p.outline.bounds[2]-p.outline.bounds[0]:.0f} x "
              f"{p.outline.bounds[3]-p.outline.bounds[1]:.0f} mm  min web {worst_web:.1f}  min edge {worst_edge:.1f}"
              f"  (t = {p.t:.2f})")
    # 2. arm sweep vs spacers / stops / other arm
    arm = parts["arm_plate"].outline

    def arm_at(s, psi):
        sh = arm if s == 1 else affinity.scale(arm, 1, -1, origin=(0, 0))
        sh = affinity.rotate(sh, psi * s, origin=(0, 0))
        return affinity.translate(sh, U_HUB, s * Y_HUB)
    ok = True
    for psi in np.linspace(PSI_IN, PSI_OUT, 40):
        for (u_, y_) in SPACERS:
            if arm_at(1, psi).distance(Point(u_, y_).buffer(9.6)) < 1.0 or arm_at(-1, psi).distance(Point(u_, y_).buffer(9.6)) < 1.0:
                ok = False
        a, b = arm_at(1, psi), arm_at(-1, psi)
        if psi <= PSI_IN + 0.1 and a.distance(b) < 5:
            ok = False
    print("arm sweep vs spacers / each other:", "OK" if ok else "COLLISION")
    gap_closed = arm_at(1, PSI_IN).distance(arm_at(-1, PSI_IN))
    print(f"gap between closed arms (stops at {PSI_IN} deg): {gap_closed:.0f} mm")
    # handle centre spacing at first/last holes
    for xs in (HANDLE_HOLES[0], HANDLE_HOLES[-1]):
        for psi in (PSI_IN, 0, PSI_OUT):
            y_ = Y_HUB + xs * math.sin(math.radians(psi))
            print(f"  handle hole @ {xs:.0f} mm, arm {psi:+.0f} deg: hand spacing {2*y_:.0f} mm")
    # 3. cable: stroke, tilt length change, leg clearances (body frame, 2D)
    from shapely.geometry import LineString
    wrap = math.radians(PSI_OUT - PSI_IN) * RD
    print(f"cable per drum, open -> closed: {wrap:.0f} mm (wrap {WRAP0:.0f} -> {WRAP0 + PSI_OUT - PSI_IN:.0f} deg), "
          f"equaliser is pulled down ~{wrap:.0f} mm with both arms")
    print(f"drum anchor keyhole at {ANCHOR_LOCAL:.1f} deg from the arm axis")
    legs = []
    for th in (0, 90):
        pts = cable_points(th, 1)
        legs.append(sum(float(np.linalg.norm(pts[i + 1] - pts[i])) for i in range(len(pts) - 1)) + RD * math.radians(WRAP0))
    print(f"each leg (two separate cables): {legs[0]:.0f} mm from the ball end to the bar-end pin centre "
          f"(same at 90 deg: {legs[1]:.0f}); make L and R equal within 10 mm")
    print("bar end drop vs tilt (the retractor takes it up):")
    print("   " + "  ".join(f"{a:2d} deg: {R_PP*math.radians(a):4.0f} mm" for a in LOCK_ANGLES))
    obstacles = [("spacer", Point(su, sy).buffer(19.05 / 2)) for su, sy in SPACERS]
    for s in (1, -1):
        for phi in (STOP_OUT_PHI, STOP_IN_PHI):
            a = math.radians(phi)
            obstacles.append(("stop", Point(U_HUB + R_STOP * math.cos(a), s * (Y_HUB + R_STOP * math.sin(a))).buffer(19.05 / 2)))
    worst = min((LineString([(U_HUB, s * Y_LEG), (-20, s * Y_LEG)]).distance(o) - 2.4, nm)
                for s in (1, -1) for nm, o in obstacles)
    print(f"cable leg clearance to spacers / stop sleeves: {worst[0]:.1f} mm ({worst[1]})")
    print(f"cable leg inside body: {Y_LEG:.1f} from centre, body half-width {HALF_W:.0f}; "
          f"pivot pulley pitch R {R_PP:.1f}, flange R {R_PP_FL:.1f}; keeper at ({KEEP_X:.1f}, {KEEP_Z:.1f})")
    # 4. resistance at the hand (equaliser V: each leg tension = T / (2 cos gamma))
    gamma = 0.0                                   # legs run straight up to the balance bar
    L_mid = HANDLE_HOLES[2]
    ratio = RD / (2 * math.cos(gamma)) / L_mid
    print(f"hand force / pull on the balance bar = {ratio:.3f} (hole @ {L_mid:.0f} mm, legs vertical)")
    for stack_kg in (20, 40, 60, 80):
        print(f"  machine cable {stack_kg} kg -> ~{stack_kg*ratio:.1f} kg at each hand")
    # 5. loads
    Tmax = 80 * 9.81
    print(f"\nlock pin: design cable load {Tmax/9.81:.0f} kg -> assume 2x offset lever "
          f"-> shear {Tmax*0.8/ (2*math.pi*7.94**2):.1f} MPa (5/8in pin double shear, steel yield ~ 300+)")
    mass = sum(p.mass() * p.qty for p in PARTS)
    print(f"total plate weight ~{mass:.1f} kg (excl. hardware)")
    print(f"bend: flat half-width {Y_TIP:.1f}, bend lines at +-{Y_TAN+BA/2:.1f}, pivot hole at +-{Y_PIV_FLAT:.1f} (K={K})")
    print(f"shim/spacer length {SPACER_LEN:.2f} mm; stack total along n: {N_FP0+T-N_BP0:.1f} mm")


# ----------------------------------------------------------------------------- previews
def flat_preview():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    fig, axes = plt.subplots(3, 3, figsize=(18, 16))
    for ax in axes.flat[len(PARTS):]:
        ax.set_axis_off()
    for ax, p in zip(axes.flat, PARTS):
        ax.add_patch(MP(list(p.outline.exterior.coords), closed=True, fc="#dfe6ee", ec="#1b2a3a", lw=1.2))
        for hp in p.hole_polys():
            ax.add_patch(MP(list(hp.exterior.coords), closed=True, fc="white", ec="#1b2a3a", lw=0.8))
        for (a, b) in p.bends:
            ax.plot([a[0], b[0]], [a[1], b[1]], "r--", lw=1)
        ax.set_aspect("equal")
        minx, miny, maxx, maxy = p.outline.bounds
        ax.set_xlim(minx - 15, maxx + 15)
        ax.set_ylim(miny - 15, maxy + 15)
        ax.set_title(f"{p.name}   x{p.qty}   ({maxx-minx:.0f} x {maxy-miny:.0f} mm)", fontsize=11)
        ax.grid(alpha=0.2)
    fig.suptitle("Multifly-style rack attachment - flat patterns (A36). Red dashed = bend lines", fontsize=14)
    fig.tight_layout()
    fig.savefig(os.path.join(PRE, "flat_patterns.png"), dpi=110)
    plt.close(fig)


def render(theta, fname, psi=(PSI_OUT, PSI_OUT), elev=22, azim=-58, zoom=0.8):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    parts = build_assembly(theta, psi[0], psi[1]) + cartridge(theta, psi[0], psi[1])
    # the rack upright (visual only)
    rack = cq.Workplane("XY").box(UP, UP, 1300, centered=(True, True, False)).translate((0, 0, -700))
    parts.append(("rack", rack, (0.55, 0.15, 0.15)))
    fig = plt.figure(figsize=(10, 9))
    ax = fig.add_subplot(111, projection="3d")
    light = np.array([0.4, -0.5, 0.8])
    light /= np.linalg.norm(light)
    allv, FS, CS = [], [], []
    for name, wp, col in parts:
        for solid in wp.vals():
            vs, tris = solid.tessellate(0.6, 0.3)
            V = np.array([(v.x, v.y, v.z) for v in vs])
            tri = np.array(tris)
            F = V[tri]
            nrm = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0])
            nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
            sh = 0.45 + 0.55 * np.abs(nrm @ light)
            cols = np.clip(np.outer(sh, col), 0, 1)
            FS.append(F)
            CS.append(cols)
            allv.append(V)
    ax.add_collection3d(Poly3DCollection(np.concatenate(FS), facecolors=np.concatenate(CS), edgecolors="none"))
    A = np.vstack(allv)
    mid = (A.min(0) + A.max(0)) / 2
    rad = (A.max(0) - A.min(0)).max() / 2 * zoom
    ax.set_xlim(mid[0] - rad, mid[0] + rad)
    ax.set_ylim(mid[1] - rad, mid[1] + rad)
    ax.set_zlim(mid[2] - rad, mid[2] + rad)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(f"Body tilt {theta:.0f} deg  (0 = horizontal, 90 = vertical)")
    fig.savefig(os.path.join(PRE, fname), dpi=110, bbox_inches="tight")
    plt.close(fig)


def cartridge(theta, psi_r=PSI_OUT, psi_l=PSI_OUT):
    """retractor cartridge solids (balance bar, reel, ratchet) at their rest position for this tilt / arm angle"""
    import build_retractor as rt
    return rt.solids(theta, psi_r, psi_l)


def export_step(theta, fname):
    asm = cq.Assembly(name=f"multifly_theta{theta}")
    for name, wp, col in build_assembly(theta) + cartridge(theta):
        asm.add(wp, name=name, color=cq.Color(*col))
    asm.save(os.path.join(CAD, fname))


if __name__ == "__main__":
    for p in PARTS:
        print("wrote", write_dxf(p))
    checks()
    flat_preview()
    export_step(0, "multifly_assembly_tilt0_horizontal.step")
    export_step(90, "multifly_assembly_tilt90_vertical.step")
    render(0, "render_tilt0.png", zoom=0.62)
    render(45, "render_tilt45.png", psi=(30, 30), zoom=0.62)
    render(90, "render_tilt90.png", azim=-40, zoom=0.62)
    print("done")
