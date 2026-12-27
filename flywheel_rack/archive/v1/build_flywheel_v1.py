"""
Rack-mounted flywheel trainer, carriage version (v1)
=====================================================
Metal, bolt-together rework of the DesignBuildLift wooden rack flywheel.

Rack: 3x3 in upright, 5/8 in holes, 2 in on centre. The whole unit slides on the upright
(no rollers: UHMW-taped steel saddle) and is held by ONE 5/8 in magpin through the side holes.
A D-handle on the front lets you carry it with one hand while pulling the pin with the other.

Units: mm. Frame:  X = along the rack face (right +), Y = forward, away from the rack (toward
the user), Z = up. The upright's front face is Y = 0, its centre X = 0, the pin hole is Z = 0.

Run:  ../multifly_rack/.venv/bin/python scripts/build_flywheel.py
Writes: sendcutsend/*.dxf, cad/*.step, previews/*.png, and prints the checks.
"""
import math
import os

import cadquery as cq
import ezdxf
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DXF_DIR = os.path.join(ROOT, "sendcutsend")
CAD_DIR = os.path.join(ROOT, "cad")
PRE = os.path.join(ROOT, "previews")
for d in (DXF_DIR, CAD_DIR, PRE):
    os.makedirs(d, exist_ok=True)

IN = 25.4
# ------------------------------------------------------------------ material (SendCutSend A36 gauges)
T316 = 0.1875 * IN   # 4.76  saddle, spool flanges
T14 = 0.25 * IN      # 6.35  front plate, drive / pressure discs
T12 = 0.5 * IN       # 12.70 bearing standoffs, jack plate
RHO_STEEL = 7.85e-6  # kg/mm3
RHO_IRON = 7.2e-6    # cast iron plates

# ------------------------------------------------------------------ rack (MEASURE YOURS: UP is the only fit-critical number)
UP = 3.0 * IN            # upright outside size
HALF = UP / 2
HOLE_PITCH = 2.0 * IN    # 2 in on centre
RACK_HOLE_D = 0.65 * IN  # 5/8 in hole + paint

# ------------------------------------------------------------------ saddle (bent U, wraps front + both sides)
GAP = 1.5                         # per side: 0.8 mm UHMW tape + 0.7 mm running clearance
LEG_IN = HALF + GAP               # inner face of each leg, |x|
LEG_OUT = LEG_IN + T316
WEB_Y0 = GAP                      # web inner face (against the tape on the upright's front)
WEB_Y1 = WEB_Y0 + T316
KEEP_SP_D = 0.75 * IN             # nylon spacer OD on the back keeper bolts
KEEP_Y = -(UP + GAP + KEEP_SP_D / 2)
LEG_BACK = KEEP_Y - 16.0          # back edge of the legs
Z_LO, Z_HI = -40.0, 240.0         # saddle + front plate height (280 mm = 11 in)
KEEP_Z = (-20.0, 215.0)           # two keepers behind the upright
PIN_Y, PIN_Z = -HALF, 0.0         # magpin through the side holes
PIN_HOLE_D = 11 / 16 * IN         # 17.5 for a 5/8 pin
BEND_R = T316                     # SCS inside bend radius ~ 1T for 3/16 A36 (check their bend table)
K_FACTOR = 0.42

# ------------------------------------------------------------------ front plate
F_Y0 = WEB_Y1
F_Y1 = F_Y0 + T14
F_X = 160.0                       # half width -> 320 mm (12.6 in)
WEB_BOLTS = [(sx * 22.0, z) for sx in (-1, 1) for z in (-20.0, 100.0, 220.0)]   # 5/16 flat heads
WEB_BOLT_D = 8.4

# ------------------------------------------------------------------ bearings: UCP205-16 (1 in bore, 2-bolt pillow block)
BRG_X = 120.0
SO_N = 2                          # 1/2 in standoff plates per bearing
SO_Y1 = F_Y1 + SO_N * T12
UCP_H, UCP_L, UCP_J, UCP_A, UCP_H1, UCP_H2, UCP_RING = 36.5, 140.0, 105.0, 38.0, 15.0, 70.0, 34.1
SY = SO_Y1 + UCP_H                # shaft centre Y
SZ = 90.0                         # shaft centre Z (1.77 in above the pin)
BRG_BOLT_D = 13.5                 # 1/2 in bolts

# ------------------------------------------------------------------ shaft + bought hubs (go-kart live-axle parts)
SHAFT_D = 1.0 * IN
SHAFT_X0, SHAFT_L = -165.0, 22 * IN       # buy 24 in, cut 2 in off
HUB_BODY_D, HUB_FL_D, HUB_FL_T, HUB_L = 51.0, 76.0, 8.0, 40.0   # 1 in keyed sprocket hub (verify!)
HUB_BCD, HUB_N, HUB_BOLT_D = 58.7, 6, 6.8                      # 6 x 1/4 in on 2.31 in (verify!)
COLLAR_D, COLLAR_W = 1.75 * IN, 0.5 * IN                       # 1 in two-piece clamp collar

# spool (rope wraps the bare 1 in axle between two flanges, centred in front of the upright)
WRAP_W = 2 * 15.24
SP_FL_D = 110.0
ROPE_D = 5.0                      # 3/16 in double-braid polyester / dyneema
ROPE_HOLE_R, ROPE_HOLE_D = 45.0, 10.0
X_FLA1 = -WRAP_W / 2              # drive flange outer face (toward the wrap)
X_FLA0 = X_FLA1 - T316
X_HUBA_FL = X_FLA0                # hub flange face touches flange A

# plate side
X_HUBB = BRG_X + UCP_A / 2 + 6.0  # hub body starts right of the bearing
X_DRV0 = X_HUBB + HUB_L           # drive disc
DRV_D, PAD_T = 160.0, 3.2
PRESS_D, JACK_D, JACK_R = 130.0, 130.0, 50.0

# standard 1 in-hole cast plates (25 lb shown): rim / web / hub
PLATE = dict(od=286.0, rim_w=23.0, rim_t=32.0, web_t=22.0, hub_d=80.0, hub_t=32.0, hole=28.6)
N_PLATES = 2

# ------------------------------------------------------------------ handle + cleat
HANDLE_CC = 6.0 * IN              # D pull handle, hole centres (6 in)
F_Z_HI = 290.0                    # front plate rises 50 mm above the saddle: handle screws clear the upright
HANDLE_Z = 262.0
CLEAT_L, CLEAT_CC, CLEAT_X, CLEAT_Z = 115.0, 70.0, -95.0, -12.0

# ------------------------------------------------------------------ colours
BLACK = (0.10, 0.10, 0.11)
STEEL = (0.70, 0.72, 0.74)
ZINC = (0.80, 0.81, 0.78)
CAST = (0.30, 0.33, 0.36)
IRON = (0.13, 0.13, 0.14)
UHMW = (0.93, 0.93, 0.90)
ORANGE = (1.0, 0.54, 0.24)        # sunset orange accent
CORAL = (1.0, 0.31, 0.43)
RACK = (0.42, 0.43, 0.45)
RUBBER = (0.05, 0.05, 0.05)


# ================================================================== 2-D flat parts (DXF + solid)
class Flat:
    """a laser-cut part: outline + round holes (+ bend lines), in its own sheet coordinates"""

    def __init__(self, name, thick, qty, outline, holes=(), bends=(), note="", tapped=(), csk=()):
        self.name, self.t, self.qty, self.outline = name, thick, qty, outline
        self.holes, self.bends, self.note = list(holes), list(bends), note
        self.tapped, self.csk = list(tapped), list(csk)   # (x, y) lists, for the SCS order notes

    def solid(self):
        kind = self.outline[0]
        if kind == "rect":
            _, w, h, r = self.outline
            wp = cq.Workplane("XY").rect(w, h).extrude(self.t)
            if r > 0:
                wp = wp.edges("|Z").fillet(r)
        else:
            wp = cq.Workplane("XY").circle(self.outline[1] / 2).extrude(self.t)
        for x, y, d in self.holes:
            wp = wp.cut(cq.Workplane("XY").center(x, y).circle(d / 2).extrude(self.t))
        return wp

    def area_mass(self):
        if self.outline[0] == "rect":
            _, w, h, r = self.outline
            a = w * h - (4 - math.pi) * r * r
        else:
            a = math.pi * self.outline[1] ** 2 / 4
        a -= sum(math.pi * d * d / 4 for _, _, d in self.holes)
        return a * self.t * RHO_STEEL

    def write_dxf(self):
        doc = ezdxf.new("R2010", setup=True)
        doc.units = ezdxf.units.MM
        msp = doc.modelspace()
        doc.layers.add("CUT", color=7)
        doc.layers.add("BEND", color=1, linetype="DASHED")
        if self.outline[0] == "rect":
            _, w, h, r = self.outline
            a, b = w / 2, h / 2
            bg = math.tan(math.radians(22.5))
            pts = [(-a + r, -b, 0), (a - r, -b, bg), (a, -b + r, 0), (a, b - r, bg), (a - r, b, 0), (-a + r, b, bg),
                   (-a, b - r, 0), (-a, -b + r, bg)]
            msp.add_lwpolyline([(x, y, 0, 0, bb) for x, y, bb in pts], format="xyseb", close=True,
                               dxfattribs={"layer": "CUT"})
        else:
            msp.add_circle((0, 0), self.outline[1] / 2, dxfattribs={"layer": "CUT"})
        for x, y, d in self.holes:
            msp.add_circle((x, y), d / 2, dxfattribs={"layer": "CUT"})
        path = os.path.join(DXF_DIR, f"{self.name}.dxf")
        doc.saveas(path)                      # cut file: outline + holes only (SCS adds bends in its UI)
        if self.bends:
            for (p, q) in self.bends:
                msp.add_line(p, q, dxfattribs={"layer": "BEND"})
            os.makedirs(os.path.join(DXF_DIR, "reference"), exist_ok=True)
            doc.saveas(os.path.join(DXF_DIR, "reference", f"{self.name}_WITH_BEND_LINES.dxf"))
        return path


def bolt_circle(bcd, n, d, start=0.0):
    return [(bcd / 2 * math.cos(math.radians(start + i * 360 / n)), bcd / 2 * math.sin(math.radians(start + i * 360 / n)), d)
            for i in range(n)]


# ---- saddle flat pattern (sheet u = across, v = height; web centred on u = 0)
W_OUT = 2 * LEG_OUT
L_OUT = WEB_Y1 - LEG_BACK            # leg length measured from the web's outer (front) face
BA = math.pi / 2 * (BEND_R + K_FACTOR * T316)
FLAT_WEB = W_OUT - 2 * (BEND_R + T316)
FLAT_LEG = L_OUT - (BEND_R + T316)
FLAT_W = FLAT_WEB + 2 * FLAT_LEG + 2 * BA
SAD_H = Z_HI - Z_LO
ZC = (Z_HI + Z_LO) / 2                # sheet v = z - ZC


def leg_u(y):
    """sheet |u| of a feature on a leg at world y"""
    d = WEB_Y1 - y
    return FLAT_WEB / 2 + BA + (d - (BEND_R + T316))


saddle_holes = []
for s in (-1, 1):
    saddle_holes.append((s * leg_u(PIN_Y), PIN_Z - ZC, PIN_HOLE_D))
    for kz in KEEP_Z:
        saddle_holes.append((s * leg_u(KEEP_Y), kz - ZC, 13.5))
for x, z in WEB_BOLTS:
    saddle_holes.append((x, z - ZC, WEB_BOLT_D))
ub = FLAT_WEB / 2 + BA / 2
SADDLE = Flat("saddle_3-16_A36_bent", T316, 1, ("rect", FLAT_W, SAD_H, 6.0), saddle_holes,
              bends=[((-ub, -SAD_H / 2), (-ub, SAD_H / 2)), ((ub, -SAD_H / 2), (ub, SAD_H / 2))],
              note="2 bends 90 deg, same direction, inside radius per SCS table. Countersink the 6 web holes "
                   "(5/16 flat head, 82 deg) on the INSIDE of the U.",
              csk=[(x, z) for x, z in WEB_BOLTS])

# ---- front plate (sheet x = world X, sheet y = world Z - ZC)
fp_holes = [(x, z - ZC, WEB_BOLT_D) for x, z in WEB_BOLTS]
for sx in (-1, 1):
    for dz in (-UCP_J / 2, UCP_J / 2):
        fp_holes.append((sx * BRG_X, SZ + dz - ZC, BRG_BOLT_D))
HANDLE_X = 70.0   # between the empty-unit CG and the loaded CG (see checks())
fp_holes += [(HANDLE_X + dx, HANDLE_Z - ZC, 8.4) for dx in (-HANDLE_CC / 2, HANDLE_CC / 2)]
fp_holes += [(CLEAT_X + dx, CLEAT_Z - ZC, 6.8) for dx in (-CLEAT_CC / 2, CLEAT_CC / 2)]
ZF = (Z_LO + F_Z_HI) / 2
fp_holes = [(x, y + ZC - ZF, d) for x, y, d in fp_holes]
FRONT = Flat("front_plate_1-4_A36", T14, 1, ("rect", 2 * F_X, F_Z_HI - Z_LO, 12.0), fp_holes,
             note="flat; countersink the 2 handle holes on the BACK face (5/16 flat heads into the handle posts)",
             csk=[(HANDLE_X + dx, HANDLE_Z - ZF + ZC) for dx in (-HANDLE_CC / 2, HANDLE_CC / 2)])

SO_H = UCP_L + 10
STANDOFF = Flat("bearing_standoff_1-2_A36", T12, 2 * SO_N, ("rect", UCP_A, SO_H, 4.0),
                [(0, -UCP_J / 2, BRG_BOLT_D), (0, UCP_J / 2, BRG_BOLT_D)], note="stack of 2 under each bearing")

SP_A = Flat("spool_flange_drive_3-16_A36", T316, 1, ("circle", SP_FL_D),
            [(0, 0, SHAFT_D + 0.6)] + bolt_circle(HUB_BCD, HUB_N, HUB_BOLT_D) + [(ROPE_HOLE_R, 0, ROPE_HOLE_D)],
            note="bolts to the spool hub; rope anchor hole: break the edges with a file / countersink bit")
SP_B = Flat("spool_flange_outer_3-16_A36", T316, 1, ("circle", SP_FL_D), [(0, 0, SHAFT_D + 0.6)])
DRIVE = Flat("plate_drive_disc_1-4_A36", T14, 1, ("circle", DRV_D),
             [(0, 0, SHAFT_D + 0.6)] + bolt_circle(HUB_BCD, HUB_N, HUB_BOLT_D),
             note="bolts to the plate hub; glue a 3 mm neoprene ring on the plate side")
PRESS = Flat("pressure_disc_1-4_A36", T14, 1, ("circle", PRESS_D), [(0, 0, SHAFT_D + 0.8)],
             note="neoprene ring on the plate side")
JACK = Flat("jack_plate_1-2_A36", T12, 1, ("circle", JACK_D),
            [(0, 0, SHAFT_D + 0.8)] + bolt_circle(2 * JACK_R, 3, 7.94, 90),
            note="TAP the 3 outer holes 3/8-16 (SCS tapping service)", tapped=bolt_circle(2 * JACK_R, 3, 0, 90))
FLATS = [SADDLE, FRONT, STANDOFF, SP_A, SP_B, DRIVE, PRESS, JACK]


# ================================================================== 3-D placement helpers
def _on_front(wp, y_back, zc=None):
    # rotate +90 about X: (x, y, z) -> (x, -z, y); thickness z in [0,t] -> y in [-t, 0]
    s = wp.rotate((0, 0, 0), (1, 0, 0), 90)
    t = wp.val().BoundingBox().zlen
    return s.translate((0, y_back + t, ZC if zc is None else zc))


def on_shaft(wp, x0):
    """sheet disc (XY, extruded +Z) -> disc on the shaft axis, thickness from x0 toward +X"""
    s = wp.rotate((0, 0, 0), (0, 1, 0), 90)       # z -> x
    return s.translate((x0, SY, SZ))


def cyl_x(r, x0, x1, y=None, z=None, r_in=0.0):
    y = SY if y is None else y
    z = SZ if z is None else z
    c = cq.Workplane("YZ").circle(r)
    if r_in > 0:
        c = c.circle(r_in)
    return c.extrude(x1 - x0).translate((x0, y, z))


def cyl_between(p, q, r):
    p, q = np.asarray(p, float), np.asarray(q, float)
    v = q - p
    L = float(np.linalg.norm(v))
    pl = cq.Plane(origin=tuple(p), xDir=_perp(v), normal=tuple(v / L))
    return cq.Workplane(pl).circle(r).extrude(L)


def _perp(v):
    v = v / np.linalg.norm(v)
    a = np.array([1.0, 0, 0]) if abs(v[0]) < 0.9 else np.array([0, 1.0, 0])
    w = np.cross(v, a)
    return tuple(w / np.linalg.norm(w))


# ================================================================== the assembly
def saddle3d():
    web = cq.Workplane("XY").box(W_OUT, T316, SAD_H, centered=(True, False, False)).translate((0, WEB_Y0, Z_LO))
    legs = []
    for s in (-1, 1):
        leg = cq.Workplane("XY").box(T316, L_OUT, SAD_H, centered=(False, False, False))
        leg = leg.translate((LEG_IN if s > 0 else -LEG_OUT, LEG_BACK, Z_LO))
        legs.append(leg)
    sad = web.union(legs[0]).union(legs[1])
    try:
        sad = sad.edges("|Z").edges(cq.selectors.BoxSelector((-W_OUT, WEB_Y1 - 1, Z_LO - 1), (W_OUT, WEB_Y1 + 1, Z_HI + 1))) \
            .fillet(BEND_R + T316 - 0.2)
    except Exception:
        pass
    for kz in KEEP_Z:
        sad = sad.cut(cq.Workplane("YZ").circle(6.75).extrude(3 * UP).translate((-1.5 * UP, KEEP_Y, kz)))
    sad = sad.cut(cq.Workplane("YZ").circle(PIN_HOLE_D / 2).extrude(3 * UP).translate((-1.5 * UP, PIN_Y, PIN_Z)))
    for x, z in WEB_BOLTS:
        sad = sad.cut(cq.Workplane("XZ").circle(WEB_BOLT_D / 2).extrude(-20).translate((x, -5, z)))
    # leg corners: round the back edge for a finished look
    try:
        sad = sad.edges("|Z").edges(cq.selectors.BoxSelector((-W_OUT, LEG_BACK - 1, Z_LO - 1), (W_OUT, LEG_BACK + 1, Z_HI + 1))) \
            .fillet(2.0)
    except Exception:
        pass
    return sad


def uhmw3d():
    t = 0.8
    parts = [cq.Workplane("XY").box(2 * LEG_IN, t, SAD_H - 20, centered=(True, False, False)).translate((0, WEB_Y0 - t, Z_LO + 10))]
    for s in (-1, 1):
        x0 = LEG_IN - t if s > 0 else -LEG_IN
        parts.append(cq.Workplane("XY").box(t, UP + 4, SAD_H - 20, centered=False).translate((x0, -UP - 4 + WEB_Y0, Z_LO + 10)))
    out = parts[0]
    for p in parts[1:]:
        out = out.union(p)
    return out


def pillow_block(x):
    base = cq.Workplane("XY").box(UCP_A, UCP_H1, UCP_L, centered=(True, False, True)).edges("|Y").fillet(6)
    base = base.translate((x, SO_Y1, SZ))
    for dz in (-UCP_J / 2, UCP_J / 2):
        base = base.cut(cq.Workplane("XZ").center(x, SZ + dz).slot2D(20, 13.5, 90).extrude(-UCP_H1 - 2).translate((0, SO_Y1 - 1, 0)))
    ped = cq.Workplane("XY").box(UCP_A * 0.8, UCP_H - 10, 62, centered=(True, False, True)).translate((x, SO_Y1 + UCP_H1 - 2, SZ))
    house = cyl_x(UCP_H2 / 2 - 2, x - UCP_A / 2, x + UCP_A / 2).edges().fillet(4)
    body = base.union(ped).union(house)
    ring = cyl_x(19.0, x - UCP_RING / 2, x + UCP_RING / 2, r_in=SHAFT_D / 2)
    nip = cq.Workplane("XZ").circle(3).extrude(-8).translate((x, SY + UCP_H2 / 2 - 3, SZ))
    return body.cut(cyl_x(SHAFT_D / 2 + 1, x - 30, x + 30)).union(nip), ring


def hub(x_body0, flange_right=True):
    """1 in keyed sprocket hub; body from x_body0 then flange (or reversed)"""
    if flange_right:
        body = cyl_x(HUB_BODY_D / 2, x_body0, x_body0 + HUB_L - HUB_FL_T, r_in=SHAFT_D / 2)
        fl = cyl_x(HUB_FL_D / 2, x_body0 + HUB_L - HUB_FL_T, x_body0 + HUB_L, r_in=SHAFT_D / 2)
    else:
        fl = cyl_x(HUB_FL_D / 2, x_body0, x_body0 + HUB_FL_T, r_in=SHAFT_D / 2)
        body = cyl_x(HUB_BODY_D / 2, x_body0 + HUB_FL_T, x_body0 + HUB_L, r_in=SHAFT_D / 2)
    h = body.union(fl)
    xs = (x_body0 + (HUB_L - HUB_FL_T / 2 if flange_right else HUB_FL_T / 2))
    for bx, by, _ in bolt_circle(HUB_BCD, HUB_N, 0, 30):
        h = h.cut(cyl_x(HUB_BOLT_D / 2, xs - 10, xs + 10, y=SY + bx, z=SZ + by))
    # set screw bosses
    ss = cq.Workplane("XY").circle(4).extrude(6).translate((x_body0 + (HUB_L - HUB_FL_T) / 2 if flange_right
                                                            else x_body0 + HUB_FL_T + (HUB_L - HUB_FL_T) / 2,
                                                            SY, SZ + HUB_BODY_D / 2 - 1))
    return h.union(ss)


def collar(x0):
    c = cyl_x(COLLAR_D / 2, x0, x0 + COLLAR_W, r_in=SHAFT_D / 2).edges().chamfer(0.8)
    for s in (-1, 1):
        c = c.union(cq.Workplane("XY").circle(3.8).extrude(5).translate((x0 + COLLAR_W / 2, SY + s * 14, SZ + COLLAR_D / 2 - 4)))
    return c


def cast_plate(x0):
    p = PLATE
    R = p["od"] / 2
    rim = cyl_x(R, x0, x0 + p["rim_t"], r_in=R - p["rim_w"])
    off = (p["rim_t"] - p["web_t"]) / 2
    web = cyl_x(R - p["rim_w"] + 0.5, x0 + off, x0 + off + p["web_t"], r_in=p["hub_d"] / 2 - 0.5)
    hb = cyl_x(p["hub_d"] / 2, x0, x0 + p["hub_t"], r_in=p["hole"] / 2)
    out = rim.union(web).union(hb)
    try:
        out = out.edges().fillet(2.0)
    except Exception:
        pass
    return out


def plate_mass_inertia():
    p = PLATE
    R = p["od"] / 2
    rings = [(R - p["rim_w"], R, p["rim_t"]), (p["hub_d"] / 2, R - p["rim_w"], p["web_t"]), (p["hole"] / 2, p["hub_d"] / 2, p["hub_t"])]
    m = sum(RHO_IRON * math.pi * (b * b - a * a) * t for a, b, t in rings)
    I = sum(RHO_IRON * t * math.pi / 2 * (b ** 4 - a ** 4) for a, b, t in rings) * 1e-6   # kg m2
    return m, I


def d_handle(xc):
    """steel D pull handle: two posts + a grip bar with an orange foam sleeve"""
    posts, grip = [], None
    reach = 55.0
    for dx in (-HANDLE_CC / 2, HANDLE_CC / 2):
        base = cq.Workplane("XZ").circle(11).extrude(-6).translate((xc + dx, F_Y1, HANDLE_Z))
        post = cyl_between((xc + dx, F_Y1 + 5, HANDLE_Z), (xc + dx, F_Y1 + reach, HANDLE_Z), 6.5)
        posts += [base, post]
    bar = cyl_between((xc - HANDLE_CC / 2 - 6, F_Y1 + reach, HANDLE_Z), (xc + HANDLE_CC / 2 + 6, F_Y1 + reach, HANDLE_Z), 6.5)
    steel = posts[0]
    for p in posts[1:] + [bar]:
        steel = steel.union(p)
    grip = cyl_between((xc - HANDLE_CC / 2 + 14, F_Y1 + reach, HANDLE_Z), (xc + HANDLE_CC / 2 - 14, F_Y1 + reach, HANDLE_Z), 13.0)
    return steel, grip


def cleat():
    y0 = F_Y1
    base = cq.Workplane("XY").box(48, 10, 22, centered=(True, False, True)).translate((CLEAT_X, y0, CLEAT_Z))
    horn = cq.Workplane("XY").box(CLEAT_L, 9, 15, centered=(True, False, True)).edges("|Y").fillet(7) \
        .translate((CLEAT_X, y0 + 18, CLEAT_Z))
    necks = [cq.Workplane("XY").box(14, 12, 13, centered=(True, False, True)).translate((CLEAT_X + dx, y0 + 8, CLEAT_Z))
             for dx in (-CLEAT_CC / 2 + 8, CLEAT_CC / 2 - 8)]
    out = base.union(horn)
    for n in necks:
        out = out.union(n)
    return out


def magpin():
    shaft = cyl_x(5 / 16 * IN, -LEG_OUT - 8, LEG_OUT + 14, y=PIN_Y, z=PIN_Z)
    head = cyl_x(16.0, -LEG_OUT - 26, -LEG_OUT - 8, y=PIN_Y, z=PIN_Z).edges().fillet(2)
    ring = cq.Workplane("YZ").circle(17).circle(13.5).extrude(4).translate((-LEG_OUT - 40, PIN_Y, PIN_Z))
    ring = ring.rotate((-LEG_OUT - 38, PIN_Y, PIN_Z), (-LEG_OUT - 38, PIN_Y, PIN_Z + 1), 90)
    return shaft.union(head), ring


def keeper(z):
    bolt = cyl_x(6.35, -LEG_OUT - 2, LEG_OUT + 14, y=KEEP_Y, z=z)
    head = cq.Workplane("YZ").polygon(6, 21.9).extrude(8).translate((-LEG_OUT - 10, KEEP_Y, z))
    nut = cq.Workplane("YZ").polygon(6, 21.9).extrude(12).translate((LEG_OUT + 1, KEEP_Y, z))
    spacer = cyl_x(KEEP_SP_D / 2, -LEG_IN + 0.5, LEG_IN - 0.5, y=KEEP_Y, z=z, r_in=6.6)
    return bolt.union(head).union(nut), spacer


def jack_screw(i):
    a = math.radians(90 + i * 120)
    yy, zz = SY + JACK_R * math.cos(a), SZ + JACK_R * math.sin(a)
    tip = X_PRESS0 + T14
    thread = cyl_x(4.76, tip, X_JACK0 + T12 + 12, y=yy, z=zz)
    knob = cyl_x(17.0, X_JACK0 + T12 + 12, X_JACK0 + T12 + 30, y=yy, z=zz).edges().fillet(3)
    return thread, knob


def rope_path(p, q, r=ROPE_D / 2):
    return cyl_between(p, q, r)


# key x stations (computed once)
X_HUBA0 = X_FLA0 - HUB_L          # spool hub body starts here (flange on the right, against flange A)
X_FLB0 = WRAP_W / 2
X_COLB0 = X_FLB0 + T316
X_PL0 = X_DRV0 + T14 + PAD_T
X_PRESS0 = X_PL0 + N_PLATES * PLATE["rim_t"] + PAD_T
X_JACK0 = X_PRESS0 + T14 + 22.0
X_COLJ0 = X_JACK0 + T12
X_COLL0 = -BRG_X - UCP_A / 2 - 4 - COLLAR_W


def build(explode=0.0, rope_to=None, plates=N_PLATES):
    """returns list of (name, workplane, colour). explode > 0 pulls parts apart for the exploded view."""
    E = explode
    P = []

    def add(name, wp, col, v=(0, 0, 0)):
        if E:
            wp = wp.translate(tuple(E * np.asarray(v, float)))
        P.append((name, wp, col))

    add("saddle", saddle3d(), BLACK, (0, -0.6, 0))
    add("uhmw_tape", uhmw3d(), UHMW, (0, -0.35, 0))
    add("front_plate", _on_front(FRONT.solid(), F_Y0, ZF), BLACK, (0, 0, 0))
    for sx in (-1, 1):
        for k in range(SO_N):
            so = _on_front(STANDOFF.solid(), F_Y1 + k * T12).translate((sx * BRG_X, 0, SZ - ZC))
            add(f"standoff_{sx}_{k}", so, BLACK, (0, 0.45 + 0.25 * k, 0))
        body, ring = pillow_block(sx * BRG_X)
        add(f"bearing_{sx}", body, CAST, (0, 1.4, 0))
        add(f"bearing_ring_{sx}", ring, STEEL, (0, 1.4, 0))
    add("shaft", cyl_x(SHAFT_D / 2, SHAFT_X0, SHAFT_X0 + SHAFT_L).edges().chamfer(1.0), STEEL, (0, 1.4, 0))
    add("collar_left", collar(X_COLL0), ZINC, (-0.6, 1.4, 0))
    # spool
    add("spool_hub", hub(X_HUBA0, True), ZINC, (-0.5, 1.4, 0))
    add("spool_flange_drive", on_shaft(SP_A.solid().rotate((0, 0, 0), (0, 0, 1), 0), X_FLA0), BLACK, (-0.25, 1.4, 0))
    add("spool_flange_outer", on_shaft(SP_B.solid(), X_FLB0), BLACK, (0.25, 1.4, 0))
    add("collar_spool", collar(X_COLB0), ZINC, (0.45, 1.4, 0))
    if not E:
        wrap = cyl_x(SHAFT_D / 2 + 2.6 * ROPE_D, -WRAP_W / 2 + 0.3, WRAP_W / 2 - 0.3, r_in=SHAFT_D / 2)
        add("rope_wrap", wrap, ORANGE)
    # plate side
    add("plate_hub", hub(X_HUBB, True), ZINC, (0.25, 1.4, 0))
    add("drive_disc", on_shaft(DRIVE.solid(), X_DRV0), BLACK, (0.45, 1.4, 0))
    add("drive_pad", cyl_x(DRV_D / 2 - 15, X_DRV0 + T14, X_DRV0 + T14 + PAD_T, r_in=SHAFT_D / 2 + 1), RUBBER, (0.6, 1.4, 0))
    for i in range(plates):
        add(f"plate_{i}", cast_plate(X_PL0 + i * PLATE["rim_t"]), IRON, (0.9 + 0.35 * i, 1.4, 0))
    if plates:
        x_pr = X_PL0 + plates * PLATE["rim_t"]
    else:
        x_pr = X_PL0
    dxp = x_pr + PAD_T - X_PRESS0
    add("press_pad", cyl_x(PRESS_D / 2 - 12, x_pr, x_pr + PAD_T, r_in=SHAFT_D / 2 + 1), RUBBER, (1.7, 1.4, 0))
    add("pressure_disc", on_shaft(PRESS.solid(), X_PRESS0).translate((dxp, 0, 0)), BLACK, (1.85, 1.4, 0))
    add("jack_plate", on_shaft(JACK.solid(), X_JACK0).translate((dxp, 0, 0)), BLACK, (2.1, 1.4, 0))
    add("collar_outer", collar(X_COLJ0).translate((dxp, 0, 0)), ZINC, (2.35, 1.4, 0))
    for i in range(3):
        th, kn = jack_screw(i)
        add(f"jack_screw_{i}", th.translate((dxp, 0, 0)), ZINC, (2.6, 1.4, 0))
        add(f"jack_knob_{i}", kn.translate((dxp, 0, 0)), ORANGE, (2.6, 1.4, 0))
    # carry handle, cleat, pin, keepers
    hs, hg = d_handle(HANDLE_X)
    add("handle", hs, BLACK, (0, 0.8, 0.5))
    add("handle_grip", hg, ORANGE, (0, 0.8, 0.5))
    add("cleat", cleat(), BLACK, (-0.3, 0.6, 0))
    pin, ring = magpin()
    add("magpin", pin, CORAL, (-1.2, 0, 0))
    add("magpin_ring", ring, ZINC, (-1.2, 0, 0))
    for kz in KEEP_Z:
        b, s = keeper(kz)
        add(f"keeper_{kz:.0f}", b, ZINC, (0, -1.0, 0))
        add(f"keeper_spacer_{kz:.0f}", s, UHMW, (0, -0.8, 0))
    if rope_to is not None and not E:
        sx, sy, sz = rope_to
        sheave_r = 28.0
        a = (0.0, SY, SZ + SHAFT_D / 2 + 2.6 * ROPE_D - ROPE_D / 2)
        a2 = (sx + sheave_r, sy, sz)
        b = (CLEAT_X + 25, F_Y1 + 22, CLEAT_Z + 6)
        b2 = (sx - sheave_r, sy, sz)
        add("rope_a", rope_path(a, a2), ORANGE)
        add("rope_b", rope_path(b, b2), ORANGE)
        # snatch block: two cheek plates + sheave, carabiner, single handle
        sheave = cq.Workplane("XY").circle(sheave_r + ROPE_D / 2).extrude(14).translate((sx, sy, sz - 7))
        cheeks = cq.Workplane("XY").box(2 * sheave_r + 26, 2 * sheave_r + 40, 4).edges("|Z").fillet(18) \
            .translate((sx, sy + 12, sz + 10)).union(
            cq.Workplane("XY").box(2 * sheave_r + 26, 2 * sheave_r + 40, 4).edges("|Z").fillet(18).translate((sx, sy + 12, sz - 10)))
        add("snatch_sheave", sheave, ZINC)
        add("snatch_block", cheeks, CORAL)
        eye = (sx, sy + sheave_r + 38, sz)
        biner = cq.Workplane("XZ").ellipse(16, 30).ellipse(11, 25).extrude(-5).translate((eye[0], eye[1] + 26, eye[2] - 2))
        add("carabiner", biner.rotate((eye[0], eye[1] + 26, eye[2]), (eye[0], eye[1] + 27, eye[2]), 90), ZINC)
        hp = (sx, sy + sheave_r + 92, sz)
        strap = cq.Workplane("XY").box(30, 70, 3).translate((hp[0], hp[1], hp[2]))
        grip = cyl_between((hp[0] - 65, hp[1] + 38, hp[2]), (hp[0] + 65, hp[1] + 38, hp[2]), 16)
        add("handle_strap", strap, BLACK)
        add("handle_grip_user", grip, ORANGE)
    return P


def rack(z0=-650, z1=950, holes=True):
    up = cq.Workplane("XY").rect(UP, UP).rect(UP - 2 * 3.0, UP - 2 * 3.0).extrude(z1 - z0).translate((0, -HALF, z0))
    if holes:
        n0 = math.ceil(z0 / HOLE_PITCH) + 1
        n1 = math.floor(z1 / HOLE_PITCH) - 1
        zs = [n * HOLE_PITCH for n in range(n0, n1 + 1)]
        cut = None
        for z in zs:
            c1 = cq.Workplane("XZ").circle(RACK_HOLE_D / 2).extrude(-UP - 10).translate((0, -UP - 5, z))
            c2 = cq.Workplane("YZ").circle(RACK_HOLE_D / 2).extrude(UP + 10).translate((-HALF - 5, -HALF, z))
            for c in (c1, c2):
                cut = c if cut is None else cut.union(c)
        up = up.cut(cut)
    base = cq.Workplane("XY").box(UP + 120, UP + 40, 8).translate((0, -HALF, z0 + 4))
    return [("rack_upright", up, RACK), ("rack_foot", base, RACK)]


# ================================================================== checks
def _cg(P):
    mx = mm = 0.0
    for name, wp, _ in P:
        if name.startswith(("rack", "rope", "snatch", "carabiner", "handle_strap", "handle_grip_user")):
            continue
        rho = RHO_IRON if name.startswith("plate_") else 1.2e-6 if name.startswith(
            ("uhmw", "keeper_sp", "drive_pad", "press_pad", "handle_grip", "rope")) else RHO_STEEL
        for s in wp.vals():
            mm += rho * s.Volume()
            mx += rho * s.Volume() * s.Center().x
    return mm, mx / mm


def checks(P):
    print("\n=== checks ===")
    m_plate, I_plate = plate_mass_inertia()
    print(f"one modelled 25 lb plate: {m_plate:.1f} kg, I = {I_plate:.4f} kg m2")
    steel = sum(f.area_mass() * f.qty for f in FLATS)
    print(f"SendCutSend steel: {steel:.2f} kg ({steel*2.2046:.1f} lb)")
    # rough masses of bought parts
    bought = 2 * 1.4 + 2.43 + 2 * 0.45 + 3 * 0.12 + 0.35 + 0.3 + 0.25 + 0.2
    print(f"bought hardware ~{bought:.1f} kg -> carriage without plates ~{steel+bought:.1f} kg ({(steel+bought)*2.2046:.0f} lb)")
    # centre of gravity in X (unit only, and with 2 plates)
    mx, mm = 0.0, 0.0
    for name, wp, _ in P:
        if name.startswith(("rack", "rope", "snatch", "carabiner", "handle_strap", "handle_grip_user")):
            continue
        for s in wp.vals():
            v = s.Volume()
            rho = RHO_IRON if name.startswith("plate_") else RHO_STEEL if not name.startswith(("uhmw", "keeper_sp", "drive_pad", "press_pad", "handle_grip", "rope")) else 1.2e-6
            c = s.Center()
            mx += rho * v * c.x
            mm += rho * v
    m0, x0 = _cg(build(plates=0))
    m1, x1 = _cg(build(plates=1))
    print(f"empty unit {m0:.1f} kg ({m0*2.2046:.0f} lb) CG X = {x0:.0f};  with 1 plate {m1:.1f} kg CG X = {x1:.0f}")
    print(f"modelled total {mm:.1f} kg ({mm*2.2046:.0f} lb) with {N_PLATES} plates, CG at X = {mx/mm:.0f} mm "
          f"(handle centre at X = {HANDLE_X:.0f})")
    # resistance: effective mass at the rope = I / r^2
    r_rope = (SHAFT_D / 2 + ROPE_D / 2) / 1000
    for n in (0, 1, 2, 3):
        I = n * I_plate + 0.004   # shaft + discs + hubs ~0.004 kg m2
        print(f"  {n} x 25 lb plate: I = {I:.3f} kg m2 -> effective mass at the rope (1st layer) {I/r_rope**2:.0f} kg; "
              f"with a 2:1 snatch block at the handle x4 -> {4*I/r_rope**2:.0f} kg")
    # pin & bearing loads at a hard 1500 N (337 lbf) pull straight forward
    F = 1500.0
    print(f"magpin shear at {F:.0f} N forward pull (worst: pin takes it all, double shear): "
          f"{F/(2*math.pi/4*(15.875)**2):.1f} MPa")
    print(f"each UCP205 C0 ~7.9 kN static vs <{F:.0f} N radial -> fine")
    print(f"shaft centre {SY:.1f} mm in front of the upright, {SZ:.0f} mm above the pin hole")
    print(f"saddle flat: {FLAT_W:.1f} x {SAD_H:.1f} mm, bend lines at u = +-{ub:.1f}, BA {BA:.2f}")
    print(f"plate stack length used {N_PLATES*PLATE['rim_t']:.0f} mm, room on the axle to {SHAFT_X0+SHAFT_L:.0f} "
          f"(outer collar ends at {X_COLJ0+COLLAR_W:.0f})")
    print(f"spool flange to front plate clearance: {SY - SP_FL_D/2 - F_Y1:.1f} mm; "
          f"plate to front plate (X): {X_PL0 - F_X:.0f} mm")
    return mx / mm


# ================================================================== rendering (VTK, offscreen)
def _poly(wp, tol=0.3, ang=0.2):
    import vtk
    pts = vtk.vtkPoints()
    cells = vtk.vtkCellArray()
    off = 0
    for s in wp.vals():
        vs, tris = s.tessellate(tol, ang)
        for v in vs:
            pts.InsertNextPoint(v.x, v.y, v.z)
        for t in tris:
            cells.InsertNextCell(3)
            for i in t:
                cells.InsertCellPoint(i + off)
        off += len(vs)
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals()
    n.SetInputData(pd)
    n.SetFeatureAngle(35)
    n.SplittingOn()
    n.ConsistencyOn()
    n.Update()
    return n.GetOutput()


_MESH_CACHE = {}


def render(parts, fname, cam_pos, focal, view_up=(0, 0, 1), size=(1600, 1200), view_angle=30, parallel=None,
           ghost=(), title=None, labels=None):
    import vtk
    from vtk.util.numpy_support import vtk_to_numpy
    ren = vtk.vtkRenderer()
    ren.GradientBackgroundOn()
    ren.SetBackground(0.93, 0.93, 0.94)
    ren.SetBackground2(0.99, 0.99, 0.99)
    for name, wp, col in parts:
        key = (name, id(wp))
        pd = _MESH_CACHE.get(key)
        if pd is None:
            pd = _poly(wp)
            _MESH_CACHE[key] = pd
        m = vtk.vtkPolyDataMapper()
        m.SetInputData(pd)
        a = vtk.vtkActor()
        a.SetMapper(m)
        pr = a.GetProperty()
        pr.SetColor(*col)
        metal = col in (STEEL, ZINC)
        pr.SetInterpolationToPhong()
        pr.SetAmbient(0.18)
        pr.SetDiffuse(0.78)
        pr.SetSpecular(0.55 if metal else 0.22 if col in (BLACK, CAST, IRON, RACK) else 0.12)
        pr.SetSpecularPower(40 if metal else 18)
        if name.startswith(tuple(ghost)):
            pr.SetOpacity(0.18)
        ren.AddActor(a)
    ren.RemoveAllLights()
    for pos, inten in (((1.2, 1.6, 2.2), 0.80), ((-1.8, 0.8, 0.6), 0.35), ((0.3, -1.5, 1.2), 0.25), ((0, 1, -1), 0.10)):
        L = vtk.vtkLight()
        L.SetLightTypeToCameraLight() if False else L.SetLightTypeToSceneLight()
        f = np.asarray(focal, float)
        L.SetPosition(*(f + 3000 * np.asarray(pos)))
        L.SetFocalPoint(*f)
        L.SetIntensity(inten)
        ren.AddLight(L)
    cam = ren.GetActiveCamera()
    cam.SetPosition(*cam_pos)
    cam.SetFocalPoint(*focal)
    cam.SetViewUp(*view_up)
    cam.SetViewAngle(view_angle)
    if parallel:
        cam.ParallelProjectionOn()
        cam.SetParallelScale(parallel)
    ren.ResetCameraClippingRange()
    try:
        ren.UseSSAOOn()
        ren.SetSSAORadius(25.0)
        ren.SetSSAOBias(0.5)
        ren.SetSSAOKernelSize(128)
        ren.SetSSAOBlur(True)
    except Exception:
        pass
    ren.UseFXAAOn()
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(0)
    win.AddRenderer(ren)
    win.SetSize(*size)
    win.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(win)
    grab.SetInputBufferTypeToRGB()
    grab.Update()
    img = grab.GetOutput()
    w, h, _ = img.GetDimensions()
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(h, w, 3)[::-1]
    # labels: project world points to pixels
    pix = []
    if labels:
        coord = vtk.vtkCoordinate()
        coord.SetCoordinateSystemToWorld()
        for text, p, (dx, dy) in labels:
            coord.SetValue(*p)
            x, y = coord.GetComputedDisplayValue(ren)
            pix.append((text, x, h - y, dx, dy))
    _save_png(arr, fname, title, pix)


def _save_png(arr, fname, title, pix):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    h, w, _ = arr.shape
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(arr)
    ax.set_axis_off()
    # labels: two columns (left / right of the picture), sorted by height, spaced so they never overlap
    cols = {-1: [], 1: []}
    for text, x, y, dx, dy in pix:
        side = -1 if (dx < 0 if dx else x < w / 2) else 1
        cols[side].append([text, x, y])
    for side, items in cols.items():
        items.sort(key=lambda t: t[2])
        ys, last = [], 90.0
        for _, _, y in items:
            yy = max(y, last + 78)
            ys.append(yy)
            last = yy
        over = ys[-1] - (h - 50) if ys else 0
        if over > 0:
            ys = [max(90.0, v - over) for v in ys]
        xt = 40 if side < 0 else w - 40
        for (text, x, y), yy in zip(items, ys):
            ax.annotate(text, xy=(x, y), xytext=(xt, yy), fontsize=15, color="#1c1c1e",
                        ha="left" if side < 0 else "right", va="center",
                        bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#ff8a3d", lw=1.4),
                        arrowprops=dict(arrowstyle="-", color="#ff8a3d", lw=1.6, shrinkA=0, shrinkB=0))
            ax.plot([x], [y], "o", ms=7, color="#ff8a3d", mec="white", mew=1.2)
    if title:
        ax.text(28, 46, title, fontsize=21, color="#1c1c1e", weight="bold", va="center",
                bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="none", alpha=0.85))
    fig.savefig(os.path.join(PRE, fname), dpi=100)
    plt.close(fig)
    print("wrote", fname)


def flat_sheet():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch
    fig, axes = plt.subplots(2, 4, figsize=(24, 12))
    for ax, f in zip(axes.flat, FLATS):
        if f.outline[0] == "rect":
            _, w, h, r = f.outline
            ax.add_patch(FancyBboxPatch((-w / 2 + r, -h / 2 + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r}",
                                        fc="#dfe3e8", ec="#1b2a3a", lw=1.2))
            lim = max(w, h) / 2 + 15
        else:
            ax.add_patch(Circle((0, 0), f.outline[1] / 2, fc="#dfe3e8", ec="#1b2a3a", lw=1.2))
            lim = f.outline[1] / 2 + 15
        for x, y, d in f.holes:
            ax.add_patch(Circle((x, y), d / 2, fc="white", ec="#1b2a3a", lw=0.8))
        for x, y, *_ in f.tapped:
            ax.add_patch(Circle((x, y), 6.5, fc="none", ec="#ff8a3d", lw=1.5))
        for x, z in f.csk:
            ax.add_patch(Circle((x, z - ZC), 8.5, fc="none", ec="#2a7bd4", lw=1.2))
        for p, q in f.bends:
            ax.plot([p[0], q[0]], [p[1], q[1]], "--", color="#e2382f", lw=1.3)
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_aspect("equal")
        ax.grid(alpha=0.2)
        th = {T316: '3/16"', T14: '1/4"', T12: '1/2"'}[f.t]
        if f.outline[0] == "rect":
            dims = f"{f.outline[1]:.0f} x {f.outline[2]:.0f} mm"
        else:
            dims = f"dia {f.outline[1]:.0f} mm"
        ax.set_title(f"{f.name}\n{th} A36  x{f.qty}   {dims}   {f.area_mass():.2f} kg ea", fontsize=11)
    fig.suptitle("SendCutSend parts (A36). Red dashed = bend line, orange = tap 3/8-16, blue = countersink 5/16 FHCS",
                 fontsize=15)
    fig.tight_layout()
    fig.savefig(os.path.join(PRE, "flat_parts_sheet.png"), dpi=90)
    plt.close(fig)
    print("wrote flat_parts_sheet.png")


def export_step(parts, fname):
    asm = cq.Assembly(name="rack_flywheel")
    for name, wp, col in parts:
        asm.add(wp, name=name, color=cq.Color(*col))
    asm.save(os.path.join(CAD_DIR, fname))
    print("wrote", fname)


if __name__ == "__main__":
    import sys
    quick = "--quick" in sys.argv
    for f in FLATS:
        f.write_dxf()
    print("wrote", len(FLATS), "DXFs")
    flat_sheet()
    snatch = (-48.0, 520.0, 40.0)
    unit = build(rope_to=snatch)
    checks(unit)
    rk = rack()
    scene = unit + rk
    if not quick:
        export_step(build(), "flywheel_carriage_assembly.step")
    F = (60.0, 40.0, 90.0)
    render(scene, "01_hero_front_right.png", cam_pos=(1400, 1750, 800), focal=(90, 220, 60), view_angle=27,
           title="Rack flywheel - carriage v1")
    render(scene, "02_front_left.png", cam_pos=(-1300, 1500, 520), focal=(60, 80, 90), view_angle=24)
    render(unit + rk, "03_back_saddle.png", cam_pos=(-950, -1300, 700), focal=(0, -40, 100), view_angle=24,
           title="Back: saddle + keepers + magpin")
    render(build() + rack(), "04_front_ortho.png", cam_pos=(80, 3000, 100), focal=(80, 0, 100), parallel=330,
           title="Front")
    render(build() + rack(), "05_side_ortho.png", cam_pos=(-3000, 0, 100), focal=(0, 40, 100), parallel=330,
           title="Left side")
    render(build() + rack(), "06_top_ortho.png", cam_pos=(80, 0, 3000), focal=(80, 20, 0), view_up=(0, 1, 0),
           parallel=330, title="Top")
    ex = build(explode=120.0, plates=1)
    render(ex + rack(-250, 450), "07_exploded.png", cam_pos=(-900, 1900, 1250), focal=(60, 120, 90), view_angle=30,
           title="Exploded")
    lab_front = [
        ("Carry handle: lift here, pull the pin\nwith the other hand", (HANDLE_X - 30, F_Y1 + 55, HANDLE_Z + 13), (1, 0)),
        ("UCP205-16 pillow block\non 1\" laser-cut standoffs", (-BRG_X, SY + 30, SZ + 30), (1, 0)),
        ("Rope spool, centred on the upright", (0, SY, SZ + SP_FL_D / 2 - 5), (1, 0)),
        ("Rope cleat (return leg of the 2:1)", (CLEAT_X - 30, F_Y1 + 26, CLEAT_Z), (1, 0)),
        ("1/4\" front plate (SendCutSend)", (-F_X + 25, F_Y1, Z_LO + 60), (1, 0)),
        ("Standard 1\" hole plates", (X_PL0 + 10, SY + 20, SZ + PLATE["od"] / 2 - 20), (-1, 0)),
        ("Snatch block + handle", (snatch[0], snatch[1], snatch[2] + 12), (-1, 0)),
        ("1\" keyed go-kart axle", (70, SY, SZ + 12), (-1, 0)),
    ]
    render(unit + rk, "08a_callouts_front.png", cam_pos=(-1250, 1550, 700), focal=(0, 220, 60), view_angle=30,
           labels=lab_front, title="What's what - front")
    lab_back = [
        ("5/8\" magpin through the upright's side holes", (-LEG_OUT - 17, PIN_Y, PIN_Z + 10), (1, 0)),
        ("Bent 3/16\" saddle wraps 3 faces", (-LEG_OUT, -70, Z_HI - 40), (1, 0)),
        ("Back keepers: 1/2\" bolt + nylon roller\n(remove one to fit / take off the rack)", (-20, KEEP_Y - 9, KEEP_Z[1]), (-1, 0)),
        ("UHMW tape lining = no rollers,\nno paint scratches", (LEG_IN - 1, -50, Z_LO + 40), (-1, 0)),
        ("Lower keeper", (-20, KEEP_Y - 9, KEEP_Z[0]), (-1, 0)),
    ]
    render(build(rope_to=None) + rack(), "08b_callouts_back.png", cam_pos=(-1200, -1350, 620), focal=(-10, -40, 110),
           view_angle=24, labels=lab_back, title="What's what - back")
    dx1 = -PLATE["rim_t"] * (N_PLATES - 1)       # stack shift when only 1 plate is loaded
    a330 = math.radians(330)
    lab_clamp = [
        ("3 jack knobs: hand-tight = plates locked\n(no wrench, no threaded rod)",
         (X_JACK0 + dx1 + T12 + 30, SY + JACK_R * math.cos(a330), SZ + JACK_R * math.sin(a330)), (1, 0)),
        ("Clamp collar takes the jack load", (X_COLJ0 + dx1 + COLLAR_W, SY + 10, SZ + COLLAR_D / 2), (-1, 0)),
        ("Pressure disc + neoprene", (X_PRESS0 + dx1 + T14, SY - 20, SZ - 58), (-1, 0)),
        ("Standard plate (behind it: drive disc\non a keyed hub, neoprene face)", (X_PL0 + PLATE["rim_t"], SY + 60, SZ + 120), (1, 0)),
    ]
    render(build(rope_to=None, plates=1) + rack(-300, 400), "09_plate_clamp_closeup.png", cam_pos=(1050, 650, 420),
           focal=(X_PL0 + 30, SY, SZ), view_angle=24, labels=lab_clamp, title="Tool-free plate clamp (1 plate shown)")
    print("done")
