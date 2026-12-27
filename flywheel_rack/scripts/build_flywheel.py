"""
Rack-mounted flywheel trainer, carriage v2 (light)
==================================================
Metal, bolt-together rework of the DesignBuildLift wooden rack flywheel, for a 3x3 in upright with
5/8 in holes on 2 in centres. The unit slides on the upright (UHMW-taped steel saddle, no rollers) and is
held by ONE 5/8 in magpin through the side holes.

v2 vs v1 (v1 kept in archive/v1): the 1/4 in front plate, the two cast UCP205 pillow blocks and the four
1/2 in standoffs are replaced by ONE bent 3/16 in channel whose forward ears carry stamped go-kart
flangette bearings. A grab bar through both ears is the carry handle. Clamp discs are thinner, the
axle shorter. Empty unit: ~49 lb -> ~27 lb.

Units: mm. X = along the rack face (right +), Y = forward (toward the user), Z = up.
Upright front face Y = 0, centre X = 0, the magpin hole Z = 0.

Run:  ../multifly_rack/.venv/bin/python scripts/build_flywheel.py [--quick]
"""
import math
import os
import sys

import cadquery as cq
import ezdxf
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_vtk as rv  # noqa: E402

ROOT = os.path.dirname(HERE)
DXF_DIR = os.path.join(ROOT, "sendcutsend")
CAD_DIR = os.path.join(ROOT, "cad")
PRE = os.path.join(ROOT, "previews")
for d in (DXF_DIR, CAD_DIR, PRE):
    os.makedirs(d, exist_ok=True)
rv.PRE = PRE

IN = 25.4
T316 = 0.1875 * IN   # 4.76
T14 = 0.25 * IN
T38 = 0.375 * IN     # 9.53
RHO_STEEL = 7.85e-6
RHO_IRON = 7.2e-6
RHO_PLASTIC = 1.2e-6

# ------------------------------------------------------------------ rack (MEASURE YOURS: UP is the only fit-critical number)
UP = 3.0 * IN
HALF = UP / 2
HOLE_PITCH = 2.0 * IN
RACK_HOLE_D = 0.65 * IN

# ------------------------------------------------------------------ saddle (bent 3/16 U, wraps front + both sides)
GAP = 1.5
LEG_IN = HALF + GAP
LEG_OUT = LEG_IN + T316
WEB_Y0 = GAP
WEB_Y1 = WEB_Y0 + T316
KEEP_SP_D = 0.75 * IN
KEEP_Y = -(UP + GAP + KEEP_SP_D / 2)
LEG_BACK = KEEP_Y - 16.0
S_LO, S_HI = -30.0, 170.0          # saddle height 200 mm (7.9 in)
KEEP_Z = (-12.0, 152.0)
PIN_Y, PIN_Z = -HALF, 0.0
PIN_HOLE_D = 11 / 16 * IN
BEND_R = T316
K_FACTOR = 0.42
WEB_BOLTS = [(sx * 22.0, z) for sx in (-1, 1) for z in (-12.0, 70.0, 152.0)]   # 5/16 flat heads, saddle -> channel
WEB_BOLT_D = 8.4

# ------------------------------------------------------------------ front channel (bent 3/16 U, ears point forward)
C_Y0 = WEB_Y1                      # channel web back face (sits on the saddle web)
C_LO, C_HI = -30.0, 215.0          # 245 mm tall
XL_OUT = -86.8                     # left ear outer face
XR_IN = 48.0                       # right ear inner face
XL_IN, XR_OUT = XL_OUT + T316, XR_IN + T316
EAR_FRONT = 128.0
EAR_CH = 35.0                      # chamfer on the ear tips
SY, SZ = 72.0, 80.0                # axle centre

# go-kart 1 in live-axle bearing + 3-bolt stamped flangettes (VERIFY the bolt circle of yours)
FLG_OD, FLG_BCD, FLG_BOLT_D, FLG_HOLE_D = 92.0, 71.4, 8.4, 56.0
BRG_OD, BRG_W, FLG_PROUD = 52.0, 21.0, 9.0
RING_HALF = BRG_W / 2 + 5.0          # extended inner ring (set screws) each side of the ear mid-plane

# grab bar (1 in OD tube on a 3/8 through-bolt between the ears) + cleat on the left ear
BAR_Y, BAR_Z, BAR_OD = EAR_FRONT - 24.0, C_HI - 24.0, 1.0 * IN
CLEAT_L, CLEAT_CC, CLEAT_Y, CLEAT_Z = 100.0, 60.0, 75.0, 20.0

# ------------------------------------------------------------------ shaft, hubs
SHAFT_D = 1.0 * IN
SHAFT_X0, SHAFT_L = -112.0, 18 * IN
HUB_BODY_D, HUB_FL_D, HUB_FL_T, HUB_L = 51.0, 76.0, 8.0, 40.0   # 1 in keyed sprocket hub (VERIFY)
HUB_BCD, HUB_N, HUB_BOLT_D = 58.7, 6, 6.8
COLLAR_D, COLLAR_W = 1.75 * IN, 0.5 * IN

WRAP_W = 2 * 15.24
SP_FL_D = 110.0
ROPE_D = 5.0
ROPE_HOLE_R, ROPE_HOLE_D = 45.0, 10.0
X_FLA1 = -WRAP_W / 2
X_FLA0 = X_FLA1 - T316
X_HUBA0 = X_FLA0 - HUB_L
X_FLB0 = WRAP_W / 2
X_COLB0 = X_FLB0 + T316
X_COLL0 = XL_OUT + T316 / 2 - RING_HALF - 1 - COLLAR_W

X_HUBB = XR_IN + T316 / 2 + RING_HALF + 2.0
X_DRV0 = X_HUBB + HUB_L
DRV_D, DRV_T, PAD_T = 140.0, T316, 3.2
PRESS_D, PRESS_T = 120.0, T316
JACK_D, JACK_T, JACK_R = 110.0, T38, 42.0
PLATE = dict(od=286.0, rim_w=23.0, rim_t=32.0, web_t=22.0, hub_d=80.0, hub_t=32.0, hole=28.6)
N_PLATES = 2
X_PL0 = X_DRV0 + DRV_T + PAD_T
X_PRESS0 = X_PL0 + N_PLATES * PLATE["rim_t"] + PAD_T
X_JACK0 = X_PRESS0 + PRESS_T + 22.0
X_COLJ0 = X_JACK0 + JACK_T

# ------------------------------------------------------------------ colours
BLACK, STEEL, ZINC, CAST, IRON, RACK = rv.BLACK, rv.STEEL, rv.ZINC, rv.CAST, rv.IRON, rv.RACK
UHMW = (0.93, 0.93, 0.90)
ORANGE = (1.0, 0.54, 0.24)
CORAL = (1.0, 0.31, 0.43)
RUBBER = (0.05, 0.05, 0.05)


# ================================================================== 2-D flat parts
class Flat:
    def __init__(self, name, thick, qty, outline, holes=(), bends=(), note="", tapped=(), csk=()):
        self.name, self.t, self.qty, self.outline = name, thick, qty, outline
        self.holes, self.bends, self.note = list(holes), list(bends), note
        self.tapped, self.csk = list(tapped), list(csk)     # sheet (x, y) of tapped / countersunk holes

    def _poly_pts(self):
        k = self.outline[0]
        if k == "rect":
            _, w, h, _ = self.outline
            return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        if k == "chamf":                      # rectangle with chamfered corners
            _, w, h, c = self.outline
            a, b = w / 2, h / 2
            return [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
        return None

    def solid(self):
        k = self.outline[0]
        if k == "rect":
            _, w, h, r = self.outline
            wp = cq.Workplane("XY").rect(w, h).extrude(self.t)
            if r > 0:
                wp = wp.edges("|Z").fillet(r)
        elif k == "chamf":
            wp = cq.Workplane("XY").polyline(self._poly_pts()).close().extrude(self.t)
        else:
            wp = cq.Workplane("XY").circle(self.outline[1] / 2).extrude(self.t)
        for x, y, d in self.holes:
            wp = wp.cut(cq.Workplane("XY").center(x, y).circle(d / 2).extrude(self.t))
        return wp

    def area(self):
        k = self.outline[0]
        if k == "rect":
            _, w, h, r = self.outline
            a = w * h - (4 - math.pi) * r * r
        elif k == "chamf":
            _, w, h, c = self.outline
            a = w * h - 2 * c * c
        else:
            a = math.pi * self.outline[1] ** 2 / 4
        return a - sum(math.pi * d * d / 4 for _, _, d in self.holes)

    def mass(self):
        return self.area() * self.t * RHO_STEEL

    def write_dxf(self):
        doc = ezdxf.new("R2010", setup=True)
        doc.units = ezdxf.units.MM
        msp = doc.modelspace()
        doc.layers.add("CUT", color=7)
        doc.layers.add("BEND", color=1, linetype="DASHED")
        k = self.outline[0]
        if k == "rect":
            _, w, h, r = self.outline
            a, b = w / 2, h / 2
            bg = math.tan(math.radians(22.5))
            pts = [(-a + r, -b, 0), (a - r, -b, bg), (a, -b + r, 0), (a, b - r, bg), (a - r, b, 0), (-a + r, b, bg),
                   (-a, b - r, 0), (-a, -b + r, bg)]
            msp.add_lwpolyline([(x, y, 0, 0, bb) for x, y, bb in pts], format="xyseb", close=True, dxfattribs={"layer": "CUT"})
        elif k == "chamf":
            msp.add_lwpolyline(self._poly_pts(), close=True, dxfattribs={"layer": "CUT"})
        else:
            msp.add_circle((0, 0), self.outline[1] / 2, dxfattribs={"layer": "CUT"})
        for x, y, d in self.holes:
            msp.add_circle((x, y), d / 2, dxfattribs={"layer": "CUT"})
        path = os.path.join(DXF_DIR, f"{self.name}.dxf")
        doc.saveas(path)
        if self.bends:
            for (p, q) in self.bends:
                msp.add_line(p, q, dxfattribs={"layer": "BEND"})
            os.makedirs(os.path.join(DXF_DIR, "reference"), exist_ok=True)
            doc.saveas(os.path.join(DXF_DIR, "reference", f"{self.name}_WITH_BEND_LINES.dxf"))
        return path


def bolt_circle(bcd, n, d, start=0.0):
    return [(bcd / 2 * math.cos(math.radians(start + i * 360 / n)), bcd / 2 * math.sin(math.radians(start + i * 360 / n)), d)
            for i in range(n)]


BA = math.pi / 2 * (BEND_R + K_FACTOR * T316)


def u_flat(width_out, d_from_outer):
    """sheet |u| of a feature on a flange, d measured from the web's OUTER face (U of outside width width_out)"""
    flat_web = width_out - 2 * (BEND_R + T316)
    return flat_web / 2 + BA + (d_from_outer - (BEND_R + T316))


def u_flat_total(width_out, flange_out):
    flat_web = width_out - 2 * (BEND_R + T316)
    return flat_web, flat_web + 2 * (flange_out - (BEND_R + T316)) + 2 * BA


# ---- saddle flat (sheet u: web centred on X = 0; v = z - ZS)
S_WOUT = 2 * LEG_OUT
S_LOUT = WEB_Y1 - LEG_BACK
S_FLATWEB, S_FLATW = u_flat_total(S_WOUT, S_LOUT)
S_H = S_HI - S_LO
ZS = (S_HI + S_LO) / 2
sad_holes = []
for s in (-1, 1):
    sad_holes.append((s * u_flat(S_WOUT, WEB_Y1 - PIN_Y), PIN_Z - ZS, PIN_HOLE_D))
    for kz in KEEP_Z:
        sad_holes.append((s * u_flat(S_WOUT, WEB_Y1 - KEEP_Y), kz - ZS, 13.5))
sad_holes += [(x, z - ZS, WEB_BOLT_D) for x, z in WEB_BOLTS]
ub_s = S_FLATWEB / 2 + BA / 2
SADDLE = Flat("saddle_3-16_A36_bent", T316, 1, ("rect", S_FLATW, S_H, 6.0), sad_holes,
              bends=[((-ub_s, -S_H / 2), (-ub_s, S_H / 2)), ((ub_s, -S_H / 2), (ub_s, S_H / 2))],
              note="2 x 90 deg bends, same direction. Countersink the 6 web holes for 5/16 FHCS on the INSIDE of the U.",
              csk=[(x, z - ZS) for x, z in WEB_BOLTS])

# ---- front channel flat (sheet u centred on the channel web centre XC; v = z - ZCH)
C_WOUT = XR_OUT - XL_OUT
C_DOUT = EAR_FRONT - C_Y0
C_FLATWEB, C_FLATW = u_flat_total(C_WOUT, C_DOUT)
XC = (XL_OUT + XR_OUT) / 2
C_H = C_HI - C_LO
ZCH = (C_HI + C_LO) / 2


def ear_u(side, y):
    return side * u_flat(C_WOUT, y - C_Y0)


ch_holes = [(x - XC, z - ZCH, WEB_BOLT_D) for x, z in WEB_BOLTS]
for side in (-1, 1):
    ch_holes.append((ear_u(side, SY), SZ - ZCH, FLG_HOLE_D))
    for by, bz, _ in bolt_circle(FLG_BCD, 3, 0, 90):
        ch_holes.append((ear_u(side, SY + by), SZ + bz - ZCH, FLG_BOLT_D))
    ch_holes.append((ear_u(side, BAR_Y), BAR_Z - ZCH, 10.0))
for dy in (-CLEAT_CC / 2, CLEAT_CC / 2):
    ch_holes.append((ear_u(-1, CLEAT_Y + dy), CLEAT_Z - ZCH, 6.8))
ub_c = C_FLATWEB / 2 + BA / 2
CHANNEL = Flat("front_channel_3-16_A36_bent", T316, 1, ("chamf", C_FLATW, C_H, EAR_CH), ch_holes,
               bends=[((-ub_c, -C_H / 2), (-ub_c, C_H / 2)), ((ub_c, -C_H / 2), (ub_c, C_H / 2))],
               note="2 x 90 deg bends, same direction (ears forward). Plain holes only.")

SP_A = Flat("spool_flange_drive_3-16_A36", T316, 1, ("circle", SP_FL_D),
            [(0, 0, SHAFT_D + 0.6)] + bolt_circle(HUB_BCD, HUB_N, HUB_BOLT_D) + [(ROPE_HOLE_R, 0, ROPE_HOLE_D)],
            note="bolts to the spool hub; break the rope-hole edges")
SP_B = Flat("spool_flange_outer_3-16_A36", T316, 1, ("circle", SP_FL_D), [(0, 0, SHAFT_D + 0.6)])
DRIVE = Flat("plate_drive_disc_3-16_A36", DRV_T, 1, ("circle", DRV_D),
             [(0, 0, SHAFT_D + 0.6)] + bolt_circle(HUB_BCD, HUB_N, HUB_BOLT_D), note="neoprene ring on the plate side")
PRESS = Flat("pressure_disc_3-16_A36", PRESS_T, 1, ("circle", PRESS_D), [(0, 0, SHAFT_D + 0.8)],
             note="neoprene ring on the plate side")
JACK = Flat("jack_plate_3-8_A36", JACK_T, 1, ("circle", JACK_D),
            [(0, 0, SHAFT_D + 0.8)] + bolt_circle(2 * JACK_R, 3, 7.94, 90),
            note="TAP the 3 outer holes 3/8-16", tapped=[(x, y) for x, y, _ in bolt_circle(2 * JACK_R, 3, 0, 90)])
FLATS = [SADDLE, CHANNEL, SP_A, SP_B, DRIVE, PRESS, JACK]


# ================================================================== 3-D helpers
def on_shaft(wp, x0):
    return wp.rotate((0, 0, 0), (0, 1, 0), 90).translate((x0, SY, SZ))


def cyl_x(r, x0, x1, y=None, z=None, r_in=0.0):
    y = SY if y is None else y
    z = SZ if z is None else z
    c = cq.Workplane("YZ").circle(r)
    if r_in > 0:
        c = c.circle(r_in)
    return c.extrude(x1 - x0).translate((x0, y, z))


def _perp(v):
    v = v / np.linalg.norm(v)
    a = np.array([1.0, 0, 0]) if abs(v[0]) < 0.9 else np.array([0, 1.0, 0])
    w = np.cross(v, a)
    return tuple(w / np.linalg.norm(w))


def cyl_between(p, q, r):
    p, q = np.asarray(p, float), np.asarray(q, float)
    v = q - p
    L = float(np.linalg.norm(v))
    return cq.Workplane(cq.Plane(origin=tuple(p), xDir=_perp(v), normal=tuple(v / L))).circle(r).extrude(L)


def bent_u(x_lo, x_hi, y_web0, y_web1, y_fl_end, z_lo, z_hi, ear_poly=None):
    """U made of a web (x_lo..x_hi, y_web0..y_web1) and two flanges at x_lo / x_hi running to y_fl_end"""
    web = cq.Workplane("XY").box(x_hi - x_lo, y_web1 - y_web0, z_hi - z_lo, centered=False).translate((x_lo, y_web0, z_lo))
    out = web
    for x0 in (x_lo, x_hi - T316):
        if ear_poly is None:
            y0, y1 = sorted((y_web0, y_fl_end))
            fl = cq.Workplane("XY").box(T316, y1 - y0, z_hi - z_lo, centered=False).translate((x0, y0, z_lo))
        else:
            fl = cq.Workplane("YZ").polyline(ear_poly).close().extrude(T316).translate((x0, 0, 0))
        out = out.union(fl)
    return out


def saddle3d():
    sad = bent_u(-LEG_OUT, LEG_OUT, WEB_Y0, WEB_Y1, LEG_BACK, S_LO, S_HI)
    for kz in KEEP_Z:
        sad = sad.cut(cyl_x(6.75, -2 * UP, 2 * UP, y=KEEP_Y, z=kz))
    sad = sad.cut(cyl_x(PIN_HOLE_D / 2, -2 * UP, 2 * UP, y=PIN_Y, z=PIN_Z))
    for x, z in WEB_BOLTS:
        sad = sad.cut(cq.Workplane("XZ").circle(WEB_BOLT_D / 2).extrude(-20).translate((x, -5, z)))
    return sad


def channel3d():
    c = EAR_CH
    ear = [(C_Y0, C_LO), (EAR_FRONT - c, C_LO), (EAR_FRONT, C_LO + c), (EAR_FRONT, C_HI - c), (EAR_FRONT - c, C_HI), (C_Y0, C_HI)]
    ch = bent_u(XL_OUT, XR_OUT, C_Y0, C_Y0 + T316, EAR_FRONT, C_LO, C_HI, ear_poly=ear)
    ch = ch.cut(cyl_x(FLG_HOLE_D / 2, XL_OUT - 5, XR_OUT + 5))
    for by, bz, _ in bolt_circle(FLG_BCD, 3, 0, 90):
        ch = ch.cut(cyl_x(FLG_BOLT_D / 2, XL_OUT - 5, XR_OUT + 5, y=SY + by, z=SZ + bz))
    ch = ch.cut(cyl_x(5.0, XL_OUT - 5, XR_OUT + 5, y=BAR_Y, z=BAR_Z))
    for dy in (-CLEAT_CC / 2, CLEAT_CC / 2):
        ch = ch.cut(cyl_x(3.4, XL_OUT - 5, XL_IN + 5, y=CLEAT_Y + dy, z=CLEAT_Z))
    for x, z in WEB_BOLTS:
        ch = ch.cut(cq.Workplane("XZ").circle(WEB_BOLT_D / 2).extrude(-20).translate((x, C_Y0 + 10, z)))
    return ch


def uhmw3d():
    t = 0.8
    out = cq.Workplane("XY").box(2 * LEG_IN, t, S_H - 20, centered=(True, False, False)).translate((0, WEB_Y0 - t, S_LO + 10))
    for s in (-1, 1):
        x0 = LEG_IN - t if s > 0 else -LEG_IN
        out = out.union(cq.Workplane("XY").box(t, UP + 4, S_H - 20, centered=False).translate((x0, -UP - 4 + WEB_Y0, S_LO + 10)))
    return out


def flangette(x_ear_mid):
    """1 in insert bearing between two stamped 3-bolt flangettes"""
    brg = cyl_x(BRG_OD / 2 - 1, x_ear_mid - BRG_W / 2, x_ear_mid + BRG_W / 2, r_in=SHAFT_D / 2)
    ring = cyl_x(19.0, x_ear_mid - RING_HALF, x_ear_mid + RING_HALF, r_in=SHAFT_D / 2)   # extended inner ring + set screws
    fl = None
    for s in (-1, 1):
        x0 = x_ear_mid + s * (T316 / 2) if s > 0 else x_ear_mid - T316 / 2 - 2.5
        flat = cyl_x(FLG_OD / 2, x0, x0 + 2.5, r_in=BRG_OD / 2 - 6)
        dome = cyl_x(BRG_OD / 2 + 3, x_ear_mid + s * (T316 / 2 + 2.5), x_ear_mid + s * FLG_PROUD, r_in=BRG_OD / 2 - 6) if s > 0 else \
            cyl_x(BRG_OD / 2 + 3, x_ear_mid - FLG_PROUD, x_ear_mid - T316 / 2 - 2.5, r_in=BRG_OD / 2 - 6)
        part = flat.union(dome)
        fl = part if fl is None else fl.union(part)
    for by, bz, _ in bolt_circle(FLG_BCD, 3, 0, 90):
        b = cyl_x(4.0, x_ear_mid - T316 / 2 - 7, x_ear_mid + T316 / 2 + 9, y=SY + by, z=SZ + bz)
        fl = fl.union(b)
    return fl, brg.union(ring)


def hub(x_body0):
    body = cyl_x(HUB_BODY_D / 2, x_body0, x_body0 + HUB_L - HUB_FL_T, r_in=SHAFT_D / 2)
    fl = cyl_x(HUB_FL_D / 2, x_body0 + HUB_L - HUB_FL_T, x_body0 + HUB_L, r_in=SHAFT_D / 2)
    h = body.union(fl)
    xs = x_body0 + HUB_L - HUB_FL_T / 2
    for bx, by, _ in bolt_circle(HUB_BCD, HUB_N, 0):
        h = h.cut(cyl_x(HUB_BOLT_D / 2, xs - 10, xs + 10, y=SY + bx, z=SZ - by))
    return h.union(cq.Workplane("XY").circle(4).extrude(6).translate((x_body0 + (HUB_L - HUB_FL_T) / 2, SY, SZ + HUB_BODY_D / 2 - 1)))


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
    I = sum(RHO_IRON * t * math.pi / 2 * (b ** 4 - a ** 4) for a, b, t in rings) * 1e-6
    return m, I


def grab_bar():
    bolt = cyl_x(4.76, XL_OUT - 4, XR_OUT + 12, y=BAR_Y, z=BAR_Z)
    head = cq.Workplane("YZ").polygon(6, 16.5).extrude(6).translate((XL_OUT - 10, BAR_Y, BAR_Z))
    nut = cq.Workplane("YZ").polygon(6, 16.5).extrude(9).translate((XR_OUT + 1, BAR_Y, BAR_Z))
    tube = cyl_x(BAR_OD / 2, XL_IN + 0.5, XR_IN - 0.5, y=BAR_Y, z=BAR_Z, r_in=5.0)
    foam = cyl_x(16.5, XL_IN + 4, XR_IN - 4, y=BAR_Y, z=BAR_Z, r_in=BAR_OD / 2)
    return bolt.union(head).union(nut), tube, foam


def cleat():
    x0 = XL_OUT
    base = cq.Workplane("XY").box(10, 44, 20, centered=(False, True, True)).translate((x0 - 10, CLEAT_Y, CLEAT_Z))
    horn = cq.Workplane("XY").box(9, CLEAT_L, 14, centered=(False, True, True)).edges("|X").fillet(6.5) \
        .translate((x0 - 26, CLEAT_Y, CLEAT_Z))
    out = base.union(horn)
    for dy in (-CLEAT_CC / 2 + 8, CLEAT_CC / 2 - 8):
        out = out.union(cq.Workplane("XY").box(12, 12, 12, centered=(False, True, True)).translate((x0 - 20, CLEAT_Y + dy, CLEAT_Z)))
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


def jack_screw(i, dxp):
    a = math.radians(90 + i * 120)
    yy, zz = SY + JACK_R * math.cos(a), SZ + JACK_R * math.sin(a)
    tip = X_PRESS0 + PRESS_T + dxp
    thread = cyl_x(4.76, tip, X_JACK0 + dxp + JACK_T + 12, y=yy, z=zz)
    knob = cyl_x(16.0, X_JACK0 + dxp + JACK_T + 12, X_JACK0 + dxp + JACK_T + 30, y=yy, z=zz).edges().fillet(3)
    return thread, knob


# ================================================================== assembly
def build(explode=0.0, rope_to=None, plates=N_PLATES):
    E = explode
    P = []

    def add(name, wp, col, v=(0, 0, 0)):
        if E:
            wp = wp.translate(tuple(E * np.asarray(v, float)))
        P.append((name, wp, col))

    SH = (0, 1.6, 0)     # everything on the axle moves forward together in the exploded view
    add("saddle", saddle3d(), BLACK, (0, -0.8, 0))
    add("uhmw_tape", uhmw3d(), UHMW, (0, -0.45, 0))
    add("front_channel", channel3d(), BLACK, (0, 0, 0))
    for side, x_mid in ((-1, XL_OUT + T316 / 2), (1, XR_IN + T316 / 2)):
        fl, brg = flangette(x_mid)
        add(f"flangette_{side}", fl, ZINC, (side * 0.5, 0.4, 0))
        add(f"bearing_{side}", brg, STEEL, (side * 0.5, 0.4, 0))
    add("shaft", cyl_x(SHAFT_D / 2, SHAFT_X0, SHAFT_X0 + SHAFT_L).edges().chamfer(1.0), STEEL, SH)
    add("collar_left", collar(X_COLL0), ZINC, (-1.0, 1.6, 0))
    add("spool_hub", hub(X_HUBA0), ZINC, (-0.4, 1.6, 0))
    add("spool_flange_drive", on_shaft(SP_A.solid(), X_FLA0), BLACK, (-0.2, 1.6, 0))
    add("spool_flange_outer", on_shaft(SP_B.solid(), X_FLB0), BLACK, (0.2, 1.6, 0))
    add("collar_spool", collar(X_COLB0), ZINC, (0.35, 1.6, 0))
    if not E:
        add("rope_wrap", cyl_x(SHAFT_D / 2 + 2.6 * ROPE_D, -WRAP_W / 2 + 0.3, WRAP_W / 2 - 0.3, r_in=SHAFT_D / 2), ORANGE)
    add("plate_hub", hub(X_HUBB), ZINC, (0.7, 1.6, 0))
    add("drive_disc", on_shaft(DRIVE.solid(), X_DRV0), BLACK, (0.9, 1.6, 0))
    add("drive_pad", cyl_x(DRV_D / 2 - 12, X_DRV0 + DRV_T, X_PL0, r_in=SHAFT_D / 2 + 1), RUBBER, (1.0, 1.6, 0))
    for i in range(plates):
        add(f"plate_{i}", cast_plate(X_PL0 + i * PLATE["rim_t"]), IRON, (1.3 + 0.35 * i, 1.6, 0))
    x_pr = X_PL0 + plates * PLATE["rim_t"]
    dxp = x_pr + PAD_T - X_PRESS0
    add("press_pad", cyl_x(PRESS_D / 2 - 10, x_pr, x_pr + PAD_T, r_in=SHAFT_D / 2 + 1), RUBBER, (1.9, 1.6, 0))
    add("pressure_disc", on_shaft(PRESS.solid(), X_PRESS0 + dxp), BLACK, (2.0, 1.6, 0))
    add("jack_plate", on_shaft(JACK.solid(), X_JACK0 + dxp), BLACK, (2.25, 1.6, 0))
    add("collar_outer", collar(X_COLJ0 + dxp), ZINC, (2.5, 1.6, 0))
    for i in range(3):
        th, kn = jack_screw(i, dxp)
        add(f"jack_screw_{i}", th, ZINC, (2.75, 1.6, 0))
        add(f"jack_knob_{i}", kn, ORANGE, (2.75, 1.6, 0))
    bolt, tube, foam = grab_bar()
    add("bar_bolt", bolt, ZINC, (0, 0.9, 0.6))
    add("bar_tube", tube, STEEL, (0, 0.9, 0.6))
    add("bar_foam", foam, ORANGE, (0, 0.9, 0.6))
    add("cleat", cleat(), BLACK, (-0.7, 0, 0))
    pin, ring = magpin()
    add("magpin", pin, CORAL, (-1.4, 0, 0))
    add("magpin_ring", ring, ZINC, (-1.4, 0, 0))
    for kz in KEEP_Z:
        b, s = keeper(kz)
        add(f"keeper_{kz:.0f}", b, ZINC, (0, -1.3, 0))
        add(f"keeper_spacer_{kz:.0f}", s, UHMW, (0, -1.05, 0))
    if rope_to is not None and not E:
        sx, sy, sz = rope_to
        sr = 28.0
        a = (0.0, SY, SZ + SHAFT_D / 2 + 2.6 * ROPE_D - ROPE_D / 2)
        b = (XL_OUT - 22, CLEAT_Y + CLEAT_L / 2 - 8, CLEAT_Z + 4)
        add("rope_a", cyl_between(a, (sx + sr, sy, sz), ROPE_D / 2), ORANGE)
        add("rope_b", cyl_between(b, (sx - sr, sy, sz), ROPE_D / 2), ORANGE)
        sheave = cq.Workplane("XY").circle(sr + ROPE_D / 2).extrude(14).translate((sx, sy, sz - 7))
        cheek = cq.Workplane("XY").box(2 * sr + 26, 2 * sr + 40, 4).edges("|Z").fillet(18)
        cheeks = cheek.translate((sx, sy + 12, sz + 10)).union(cheek.translate((sx, sy + 12, sz - 10)))
        add("snatch_sheave", sheave, ZINC)
        add("snatch_block", cheeks, CORAL)
        ey = sy + sr + 38
        biner = cq.Workplane("XZ").ellipse(16, 30).ellipse(11, 25).extrude(-5).translate((sx, ey + 26, sz - 2))
        add("carabiner", biner.rotate((sx, ey + 26, sz), (sx, ey + 27, sz), 90), ZINC)
        hy = sy + sr + 92
        add("handle_strap", cq.Workplane("XY").box(30, 70, 3).translate((sx, hy, sz)), BLACK)
        add("handle_grip_user", cyl_between((sx - 65, hy + 38, sz), (sx + 65, hy + 38, sz), 16), ORANGE)
    return P


def rack(z0=-650, z1=950):
    up = cq.Workplane("XY").rect(UP, UP).rect(UP - 6.0, UP - 6.0).extrude(z1 - z0).translate((0, -HALF, z0))
    zs = [n * HOLE_PITCH for n in range(math.ceil(z0 / HOLE_PITCH) + 1, math.floor(z1 / HOLE_PITCH))]
    cut = None
    for z in zs:
        for c in (cq.Workplane("XZ").circle(RACK_HOLE_D / 2).extrude(-UP - 10).translate((0, -UP - 5, z)),
                  cq.Workplane("YZ").circle(RACK_HOLE_D / 2).extrude(UP + 10).translate((-HALF - 5, -HALF, z))):
            cut = c if cut is None else cut.union(c)
    up = up.cut(cut)
    base = cq.Workplane("XY").box(UP + 120, UP + 40, 8).translate((0, -HALF, z0 + 4))
    return [("rack_upright", up, RACK), ("rack_foot", base, RACK)]


# ================================================================== checks
LIGHT = ("uhmw", "keeper_sp", "drive_pad", "press_pad", "bar_foam", "rope")
SKIP = ("rack", "rope", "snatch", "carabiner", "handle_strap", "handle_grip_user")


def _cg(P):
    mx = mm = 0.0
    for name, wp, _ in P:
        if name.startswith(SKIP):
            continue
        rho = RHO_IRON if name.startswith("plate_") else RHO_PLASTIC if name.startswith(LIGHT) else RHO_STEEL
        for s in wp.vals():
            mm += rho * s.Volume()
            mx += rho * s.Volume() * s.Center().x
    return mm, mx / mm


def checks():
    print("\n=== checks (v2) ===")
    m_plate, I_plate = plate_mass_inertia()
    scs = sum(f.mass() * f.qty for f in FLATS)
    print(f"SendCutSend steel: {scs:.2f} kg ({scs*2.2046:.1f} lb)")
    for f in FLATS:
        th = {T316: '3/16', T14: '1/4', T38: '3/8'}[f.t]
        print(f"   {f.name:34s} {th:>5s} in  x{f.qty}  {f.mass():.2f} kg")
    m0, x0 = _cg(build(plates=0))
    m1, x1 = _cg(build(plates=1))
    m2, x2 = _cg(build(plates=2))
    print(f"empty unit (modelled, incl. bolts/bearings) {m0:.1f} kg ({m0*2.2046:.0f} lb), CG X = {x0:.0f} mm")
    print(f"with 1 x 25 lb plate {m1:.1f} kg ({m1*2.2046:.0f} lb), CG X = {x1:.0f};  2 plates {m2:.1f} kg ({m2*2.2046:.0f} lb)")
    print(f"grab bar spans X {XL_IN:.0f} .. {XR_IN:.0f}")
    r = (SHAFT_D / 2 + ROPE_D / 2) / 1000
    for n in (0, 1, 2):
        I = n * I_plate + 0.003
        print(f"  {n} x 25 lb: I = {I:.3f} kg m2 -> {I/r**2:.0f} kg at the rope (1:1), {4*I/r**2:.0f} kg (2:1)")
    print(f"spool flange to channel web: {SY - SP_FL_D/2 - (C_Y0 + T316):.1f} mm;  flangette inside the ears clears "
          f"spool hub by {X_HUBA0 - (XL_OUT + T316/2 + RING_HALF):.1f} mm and spool collar by {(XR_IN + T316/2 - RING_HALF) - (X_COLB0 + COLLAR_W):.1f} mm")
    print(f"fingers on the bar vs spool flange: {math.hypot(BAR_Y - SY, BAR_Z - 16.5 - 30 - SZ):.0f} mm from the axle (flange r {SP_FL_D/2:.0f})")
    print(f"axle {SHAFT_X0:.0f} .. {SHAFT_X0+SHAFT_L:.0f}; outer collar ends at {X_COLJ0+COLLAR_W:.0f} with {N_PLATES} plates")
    print(f"saddle flat {S_FLATW:.1f} x {S_H:.0f}; channel flat {C_FLATW:.1f} x {C_H:.0f} (outside width {C_WOUT:.1f}, ear depth {C_DOUT:.1f})")


def flat_sheet():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon
    fig, axes = plt.subplots(2, 4, figsize=(24, 12))
    for ax in axes.flat[len(FLATS):]:
        ax.set_axis_off()
    for ax, f in zip(axes.flat, FLATS):
        pts = f._poly_pts()
        if pts:
            ax.add_patch(Polygon(pts, closed=True, fc="#dfe3e8", ec="#1b2a3a", lw=1.2))
            lim = max(f.outline[1], f.outline[2]) / 2 + 15
        else:
            ax.add_patch(Circle((0, 0), f.outline[1] / 2, fc="#dfe3e8", ec="#1b2a3a", lw=1.2))
            lim = f.outline[1] / 2 + 15
        for x, y, d in f.holes:
            ax.add_patch(Circle((x, y), d / 2, fc="white", ec="#1b2a3a", lw=0.8))
        for x, y in f.tapped:
            ax.add_patch(Circle((x, y), 6.5, fc="none", ec="#ff8a3d", lw=1.5))
        for x, y in f.csk:
            ax.add_patch(Circle((x, y), 8.5, fc="none", ec="#2a7bd4", lw=1.2))
        for p, q in f.bends:
            ax.plot([p[0], q[0]], [p[1], q[1]], "--", color="#e2382f", lw=1.3)
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_aspect("equal")
        ax.grid(alpha=0.2)
        th = {T316: '3/16"', T14: '1/4"', T38: '3/8"'}[f.t]
        dims = f"{f.outline[1]:.0f} x {f.outline[2]:.0f} mm" if pts else f"dia {f.outline[1]:.0f} mm"
        ax.set_title(f"{f.name}\n{th} A36  x{f.qty}   {dims}   {f.mass():.2f} kg", fontsize=11)
    fig.suptitle("SendCutSend parts v2 (A36). Red dashed = bend line, orange = tap 3/8-16, blue = countersink 5/16 FHCS",
                 fontsize=15)
    fig.tight_layout()
    fig.savefig(os.path.join(PRE, "flat_parts_sheet.png"), dpi=90)
    plt.close(fig)
    print("wrote flat_parts_sheet.png")


def export_step(parts, fname):
    asm = cq.Assembly(name="rack_flywheel_v2")
    for name, wp, col in parts:
        asm.add(wp, name=name, color=cq.Color(*col))
    asm.save(os.path.join(CAD_DIR, fname))
    print("wrote", fname)


if __name__ == "__main__":
    quick = "--quick" in sys.argv
    for f in FLATS:
        f.write_dxf()
    print("wrote", len(FLATS), "DXFs")
    flat_sheet()
    checks()
    snatch = (-48.0, 520.0, 30.0)
    unit = build(rope_to=snatch)
    rk = rack()
    if not quick:
        export_step(build(), "flywheel_carriage_v2_assembly.step")
    R = rv.render
    R(unit + rk, "01_hero_front_right.png", cam_pos=(1400, 1750, 800), focal=(70, 220, 50), view_angle=27,
      title="Rack flywheel - carriage v2 (light)")
    R(unit + rk, "02_front_left.png", cam_pos=(-1300, 1500, 520), focal=(40, 80, 80), view_angle=24)
    R(unit + rk, "03_back_saddle.png", cam_pos=(-950, -1300, 700), focal=(0, -40, 80), view_angle=24,
      title="Back: saddle + keepers + magpin")
    clean = build() + rack()
    R(clean, "04_front_ortho.png", cam_pos=(70, 3000, 80), focal=(70, 0, 80), parallel=300, title="Front")
    R(clean, "05_side_ortho.png", cam_pos=(-3000, 0, 80), focal=(0, 40, 80), parallel=300, title="Left side")
    R(clean, "06_top_ortho.png", cam_pos=(70, 0, 3000), focal=(70, 20, 0), view_up=(0, 1, 0), parallel=300, title="Top")
    R(build(explode=100.0, plates=1) + rack(-250, 450), "07_exploded.png", cam_pos=(-1000, 1800, 1150),
      focal=(40, 140, 80), view_angle=30, title="Exploded")
    lab_front = [
        ("Grab bar between the ears:\nslide your hand to the balance point", (-10, BAR_Y, BAR_Z + 16), (1, 0)),
        ("Go-kart 1\" bearing in stamped flangettes", (XL_OUT - 2, SY, SZ + 40), (1, 0)),
        ("One bent 3/16\" channel replaces the\nfront plate + pillow blocks + standoffs", (XL_OUT, EAR_FRONT - 30, C_LO + 50), (1, 0)),
        ("Rope cleat (return leg of the 2:1)", (XL_OUT - 26, CLEAT_Y - 30, CLEAT_Z + 7), (1, 0)),
        ("Rope spool, centred on the upright", (0, SY + 20, SZ + SP_FL_D / 2 - 8), (-1, 0)),
        ("Standard 1\" hole plates", (X_PL0 + 10, SY + 20, SZ + PLATE["od"] / 2 - 20), (-1, 0)),
        ("Snatch block + handle", (snatch[0], snatch[1], snatch[2] + 12), (-1, 0)),
    ]
    R(unit + rk, "08a_callouts_front.png", cam_pos=(-1250, 1550, 700), focal=(0, 220, 50), view_angle=30,
      labels=lab_front, title="What's what - front")
    lab_back = [
        ("5/8\" magpin through the upright's side holes", (-LEG_OUT - 17, PIN_Y, PIN_Z + 10), (1, 0)),
        ("Bent 3/16\" saddle wraps 3 faces", (-LEG_OUT, -70, S_HI - 40), (1, 0)),
        ("Back keepers: 1/2\" bolt + nylon spacer\n(remove one to fit / take off the rack)", (-20, KEEP_Y - 9, KEEP_Z[1]), (-1, 0)),
        ("UHMW tape lining = no rollers,\nno paint scratches", (LEG_IN - 1, -50, S_LO + 40), (-1, 0)),
    ]
    R(build() + rack(), "08b_callouts_back.png", cam_pos=(-1200, -1350, 620), focal=(-10, -40, 90), view_angle=24,
      labels=lab_back, title="What's what - back")
    dx1 = -PLATE["rim_t"] * (N_PLATES - 1)
    a330 = math.radians(330)
    lab_clamp = [
        ("3 jack knobs: hand-tight = plates locked\n(no wrench, no threaded rod)",
         (X_JACK0 + dx1 + JACK_T + 30, SY + JACK_R * math.cos(a330), SZ + JACK_R * math.sin(a330)), (1, 0)),
        ("Clamp collar takes the jack load", (X_COLJ0 + dx1 + COLLAR_W, SY + 10, SZ + COLLAR_D / 2), (-1, 0)),
        ("Pressure disc + neoprene", (X_PRESS0 + dx1 + PRESS_T, SY - 20, SZ - 52), (-1, 0)),
        ("Standard plate (behind it: drive disc\non a keyed hub, neoprene face)", (X_PL0 + PLATE["rim_t"], SY + 60, SZ + 120), (1, 0)),
    ]
    R(build(plates=1) + rack(-300, 400), "09_plate_clamp_closeup.png", cam_pos=(950, 620, 400),
      focal=(X_PL0 + 30, SY, SZ), view_angle=24, labels=lab_clamp, title="Tool-free plate clamp (1 plate shown)")
    R(build(plates=0) + rack(), "10_empty_to_move.png", cam_pos=(1200, 1500, 700), focal=(0, 60, 80), view_angle=26,
      title="Plates off for moving: ~31 lb")
    print("done")
