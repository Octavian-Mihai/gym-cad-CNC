"""
RETRACTOR CARTRIDGE (v1.4): balance bar + spring reel + ratchet, riding on the Multifly's own upright.

  leg L (from pivot pulley L) --\\                         /-- 1 in strap up to tackle block D
                                 >-- balance bar --pivot-- cartridge -- reel (spring + ratchet)
  leg R (from pivot pulley R) --/

  * balance bar (whiffletree): the two legs run STRAIGHT UP from the pivot pulleys to its ends, so there is no side
    angle at the pivot pulleys and the bar can sit right above the carriage. It pivots in the middle: each arm always
    gets half the load, one arm alone just tips it.
  * spring  : winds the strap IN whenever anything goes slack (arms opened further, carriage moved up, tilt changed).
              It is sized to LIFT the whole cartridge (it has to, to take up slack): see SPRING_MARGIN and checks().
  * ratchet : stops the strap paying OUT, so closing the arms lifts the weight at once. Two pawls half a tooth apart;
              both self-engaging (the load pulls them deeper into the teeth).
  * release : pull cord on the pawl tails, only needed when the system needs MORE strap (carriage moved down, body
              tilted further up). It cannot release while the weight is lifted.
  * guide   : the back cheek carries two UHMW pads that ride on the plain front face of the upright, just above
              the carriage. Nothing to bolt to the rack.

Frames: world X away from the rack, Y lateral, Z up (Multifly frame of build_multifly.py, top carriage pin at z = 0).
Cartridge drawings use local (y, z) = world (Y, Z) seen from the user, origin at the bar pivot. x is world x.
"""
import math
import os
import sys

import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_multifly as bm
from build_multifly import T, T316, Part, circ, plane, extrude_part, cyl, write_dxf

# ----------------------------------------------------------------------------- reel + ratchet (local y, z about the bar pivot)
STRAP_T, STRAP_W = 1.3, 25.0        # 1 in polyester webbing
R_CORE = 30.0                       # empty reel
TURNS = 7                           # strap turns stored
R_FULL = R_CORE + TURNS * STRAP_T   # reel radius with all the strap wound in
R_WORK = R_CORE + TURNS / 2 * STRAP_T
ZR = 95.0                           # reel axle above the bar pivot
RC = (-R_WORK, ZR)                  # reel offset so the strap leaves straight above the bar pivot
N_TEETH = 48
R_TIP, R_ROOT = 49.0, 44.0
R_FLANGE = 46.0
STACK_R, STACK_ANG = 20.0, (45, 135, 225, 315)
PIN_R, PIN_ANG = 22.0, 0
PITCH = 360.0 / N_TEETH
# The whole pawl group (tooth face, pivot, tail, springs) is swung PAWL_ROT about the reel: a whole number of tooth
# pitches, so the teeth are unchanged. It lifts the pawl pivot tube out of the balance bar's sweep (the tube spans the
# whole cheek gap, the bar's layer included).
PAWL_ROT = -4 * PITCH
FACE0 = 178.0 + PAWL_ROT


def _rot(dy, dz):
    a = math.radians(PAWL_ROT)
    return (RC[0] + dy * math.cos(a) - dz * math.sin(a), RC[1] + dy * math.sin(a) + dz * math.cos(a))


PAWL_PIV = _rot(-(R_TIP + 8.0), -60.0)
PAWL_TAIL = _rot(-(R_TIP + 8.0) - 44.0, -60.0)
CORD_HOLE = _rot(-(R_TIP + 8.0) - 36.0, -60.0)
PSPRING_PAWL = _rot(-(R_TIP + 8.0) - 22.0, -60.0)
PSPRING_ANCHOR = _rot(-87.0, 10.0)

# spring housing on the front cheek
HOUSING_R_OUT, HOUSING_R_IN, HUB_R = 68.0, 55.0, 28.0
HOUSING_BOLT_R = 61.5
HOUSING_BOLTS = [(HOUSING_BOLT_R, a) for a in (30, 150, 270)]
OPEN_R = 31.0
SPACERS = [(48.0, 60.0), (-45.0, 178.0)]            # 3/4 in tube + 1/2 in bolt between the cheeks

# balance bar (whiffletree)
BAR_HALF = bm.Y_LEG + 18.0
BAR_H0, BAR_H1 = 30.0, 14.0         # half height at the middle / at the ends
BAR_LIGHT = [(60.0, 20.0), (110.0, 16.0)]      # (|y|, hole d) lightening holes

# x stack (world x)
PAD_T = 3.0                         # UHMW pad on the back of the back cheek (rides on the upright face)
XB0 = bm.X_FACE + 0.5 + PAD_T       # back cheek, rear face
XB1 = XB0 + T316
X_RAT0 = XB1 + 1.5                  # ratchets A, B (and pawls A, B in the same layers)
X_FL1 = X_RAT0 + 2 * T
X_CORE0 = X_FL1 + T316
X_FL2 = X_CORE0 + 4 * T
XF0 = X_FL2 + T316 + 1.5            # front cheek, rear face
XF1 = XF0 + T316
X_HUB0 = X_FL2 + T316
X_RING0 = XF1
X_COVER0 = X_RING0 + 2 * T
X_FRONT = X_COVER0 + T316
X_STRAP = X_CORE0 + 2 * T           # strap / bar plane
assert abs(X_STRAP - bm.BAR_X) < 0.2, f"set build_multifly.BAR_X = {X_STRAP:.2f}"
GAP = XF0 - XB1                     # between the cheeks: length of the clamped tubes
REEL_TUBE = X_COVER0 - XB1          # fixed 3/4 in reel tube: back cheek to spring cover (reel and hub turn on it)
SLEEVE_OD = 25.4                    # 1 in x 0.065 in tube over a 3/4 in tube: locates the bar and the pawls along x
BAR_SLEEVES = (X_STRAP - T / 2 - XB1 - 0.5, XF0 - (X_STRAP + T / 2) - 0.5)
PAWL_SLEEVE = XF0 - (X_RAT0 + 2 * T) - 0.5

# spring (bought): must lift the whole cartridge to take up slack
SPRING_MARGIN = 1.4


def pol(r, a_deg, c=RC):
    a = math.radians(a_deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def ratchet_outline(rot=0.0, c=(0.0, 0.0)):
    pts = []
    for k in range(N_TEETH):
        face = FACE0 + rot + k * PITCH
        for j in range(8):
            f = j / 7.0
            pts.append(pol(R_ROOT + (R_TIP - R_ROOT) * f, face - PITCH + f * PITCH, c))
        pts.append(pol(R_ROOT, face + 0.05, c))
    return Polygon(pts).buffer(0)


def stack_holes(pin=True, bore=bm.HOLE_BOLT34):
    h = [circ(0, 0, bore)] + [circ(*pol(STACK_R, a, (0, 0)), 6.8) for a in STACK_ANG]
    if pin:
        h.append(circ(*pol(PIN_R, PIN_ANG, (0, 0)), 6.8))
    return h


# ----------------------------------------------------------------------------- parts
def ratchet_wheel():
    return Part("ret_ratchet_wheel", 2, ratchet_outline(), stack_holes(False),
                note="2 stacked, teeth aligned. Turns on a 3/4 in tube (19.8 slip bore).")


def reel_flange():
    return Part("ret_reel_flange", 2, Point(0, 0).buffer(R_FLANGE, resolution=64), stack_holes(), t=T316,
                note="Either side of the strap core.")


def reel_core():
    o = Point(0, 0).buffer(R_CORE, resolution=64)
    px, py = pol(PIN_R, PIN_ANG, (0, 0))
    key = unary_union([Point(px, py).buffer(5.5, resolution=24),
                       LineString([(px, py), pol(R_CORE + 3, PIN_ANG, (0, 0))]).buffer(1.9)])
    return Part("ret_reel_core", 4, o.difference(key), stack_holes(False),
                note="4 stacked = 25.4 mm strap width. Sewn strap loop slides into the slit and wraps the 1/4 in pin.")


def spring_hub():
    o = Point(0, 0).buffer(HUB_R, resolution=64).difference(box(HUB_R - 7, -1.6, HUB_R + 1, 1.6))
    holes = [circ(0, 0, bm.HOLE_BOLT34)] + [circ(*pol(STACK_R, a, (0, 0)), 6.8) for a in STACK_ANG]
    return Part("ret_spring_hub", 3, o, holes, t=T316,
                note="3 stacked, bolted to the reel, turns on the reel tube; reaches through the front cheek; "
                     "the spring's inner end hooks the slot.")


def spring_ring():
    return Part("ret_spring_ring", 2, Point(0, 0).buffer(HOUSING_R_OUT, resolution=64),
                [circ(0, 0, 2 * HOUSING_R_IN)] + [circ(*pol(r, a, (0, 0)), 6.8) for r, a in HOUSING_BOLTS],
                note="2 stacked = 12.7 mm spring pocket (110 mm). The spring's outer end hooks a ring bolt.")


def spring_cover():
    return Part("ret_spring_cover", 1, Point(0, 0).buffer(HOUSING_R_OUT, resolution=64),
                [circ(0, 0, bm.HOLE_BOLT12)] + [circ(*pol(r, a, (0, 0)), 6.8) for r, a in HOUSING_BOLTS], t=T316,
                note="Closes the spring pocket; the reel-axle bolt runs through it.")


PAWL_NOSE_R = 5.5                   # only this close to the tip may the pawl reach inside the tooth-tip circle


def _pawl_shape(face_ang):
    """pawl = hub + arm + tail kept OUTSIDE the tooth-tip circle (so riding teeth can't catch its edge), plus a small nose
    that sits in one tooth gap against the locking face"""
    tip = pol(R_ROOT + 1.0, face_ang + 1.8)
    arm = LineString([PAWL_PIV, tip]).buffer(11.0, cap_style=2)
    body = unary_union([Point(PAWL_PIV).buffer(19, resolution=32), arm,
                        LineString([PAWL_PIV, PAWL_TAIL]).buffer(9.0, resolution=16)])
    body = body.difference(Point(*RC).buffer(R_TIP + 1.0, resolution=128))
    nose = arm.intersection(Point(tip).buffer(PAWL_NOSE_R, resolution=32))
    o = unary_union([body, nose])
    return o.difference(ratchet_outline(face_ang - FACE0, RC).buffer(0.4, resolution=8)).buffer(-0.5).buffer(0.5)


def pawl(which):
    face = FACE0 if which == "a" else FACE0 + PITCH / 2
    o = _pawl_shape(face)
    if o.geom_type != "Polygon":
        o = max(o.geoms, key=lambda g: g.area)
    holes = [circ(*PAWL_PIV, bm.HOLE_BOLT34), circ(*CORD_HOLE, 6.8), circ(*PSPRING_PAWL, 5.0)]
    return Part(f"ret_pawl_{which}", 1, o, holes,
                note=f"Pawl {which.upper()}: turns on the 3/4 in pivot tube; spring pulls the tail up (engage), "
                     "the cord pulls it down (release). A and B are half a tooth apart.")


def balance_bar():
    L = BAR_HALF
    o = Polygon([(-L, -BAR_H1), (0, -BAR_H0), (L, -BAR_H1), (L, BAR_H1), (0, BAR_H0), (-L, BAR_H1)])
    o = o.buffer(-6, resolution=16).buffer(6, resolution=16)
    holes = [circ(0, 0, bm.HOLE_BOLT34), circ(bm.Y_LEG, 0, bm.HOLE_BOLT38), circ(-bm.Y_LEG, 0, bm.HOLE_BOLT38)]
    holes += [circ(s * y, 0, d) for y, d in BAR_LIGHT for s in (1, -1)]
    return Part("ret_balance_bar", 1, o, holes,
                note="Equaliser: pivots on the 3/4 in tube in the middle; each leg's thimble eye shackles to an end hole.")


def _cheek_outline(front):
    pts = [(0, 0), RC, PAWL_PIV, PSPRING_ANCHOR] + SPACERS
    pads = [Point(p).buffer(17, resolution=24) for p in pts] + [Point(PAWL_TAIL).buffer(13, resolution=24)]
    pads.append(Point(*RC).buffer(HOUSING_R_OUT + 3 if front else 34, resolution=64))
    return unary_union(pads).convex_hull.buffer(-5, resolution=24).buffer(5, resolution=24)


def _windows(outline, holes, keep):
    """skeletonise a cheek: cut everything that is not a hole boss, a load path or the rim"""
    solid = [Point(h[1], h[2]).buffer(h[3] / 2 + 11, resolution=24) for h in holes if h[0] == "c"] + keep
    w = outline.buffer(-11, resolution=16).difference(unary_union(solid))
    w = w.buffer(-4, resolution=12).buffer(4, resolution=12)
    geoms = [g for g in getattr(w, "geoms", [w]) if g.area > 500]
    return [("p", g) for g in geoms]


PAD_SEATS = [box(-22, 12, 22, 44), box(-80, 120, -30, 165)]        # (y, z) of the two UHMW pads on the back cheek


def cheek(front):
    holes = [circ(0, 0, bm.HOLE_BOLT12), circ(*PAWL_PIV, bm.HOLE_BOLT12), circ(*PSPRING_ANCHOR, 6.8)]
    holes += [circ(x, z, bm.HOLE_BOLT12) for x, z in SPACERS]
    if front:
        holes.append(circ(*RC, 2 * OPEN_R))
        holes += [circ(*pol(r, a), 6.8) for r, a in HOUSING_BOLTS]
    else:
        holes.append(circ(*RC, bm.HOLE_BOLT12))
    o = _cheek_outline(front)
    keep = [LineString([(0, 0), RC]).buffer(16), LineString([PAWL_PIV, RC]).buffer(14),
            Point(*RC).buffer(HOUSING_R_OUT + 3 if front else 34)]
    keep += [LineString([RC, p]).buffer(9) for p in SPACERS] + [LineString([(0, 0), p]).buffer(9) for p in SPACERS]
    if not front:
        keep += PAD_SEATS                                                  # UHMW pad seats
    holes += _windows(o, holes, keep)
    return Part("ret_cheek_front" if front else "ret_cheek_back", 1, o, holes, t=T316,
                note="Front cheek: carries the spring housing." if front else
                "Back cheek (rack side): glue two 3 mm UHMW pads on its back where marked (the two solid patches).")


RET_PARTS = [cheek(False), cheek(True), ratchet_wheel(), reel_flange(), reel_core(), spring_hub(), spring_ring(),
             spring_cover(), pawl("a"), pawl("b"), balance_bar()]


def pawl_rest_angle(which):
    p = pawl(which).outline
    rat = ratchet_outline(0, RC)
    for k in range(400):
        a = k * 0.05
        if affinity.rotate(p, a, origin=PAWL_PIV).intersection(rat).area < 0.01:
            return a
    return 20.0


# ----------------------------------------------------------------------------- numbers
def hardware_mass():
    tube34 = math.pi / 4 * (19.05 ** 2 - 15.75 ** 2) * 7.85e-6          # kg/mm
    sleeve = math.pi / 4 * (SLEEVE_OD ** 2 - 22.1 ** 2) * 7.85e-6
    m = (3 * GAP + REEL_TUBE) * tube34 + 4 * 0.06                         # 4 clamped tubes + 1/2 bolts
    m += (sum(BAR_SLEEVES) + PAWL_SLEEVE) * sleeve
    m += 4 * 0.012 + 3 * 0.01 + 2 * 0.03 + 0.12                            # 1/4 bolts, springs, strap pin, power spring
    m += 2 * 0.03 + 2 * 0.04                                               # UHMW pads, leg shackles
    return m


def cartridge_mass():
    return sum(p.mass() * p.qty for p in RET_PARTS) + hardware_mass()


def numbers(F):
    """F: pull on the strap (N). Returns a dict for the report."""
    torque = F * R_FULL / 1000
    tooth = torque / (R_ROOT / 1000)
    back_strap = math.radians(PITCH / 2) * R_CORE
    back_arm = math.degrees(back_strap / bm.RD)                # both arms: each leg moves what the strap moves
    back_arm1 = 2 * back_arm                                   # one arm: the bar tips, its end moves twice as far
    c = np.array(pol(R_ROOT + 2.5, FACE0 + 0.5))
    a = math.radians(FACE0 + 0.5)
    Fv = np.array([-math.sin(a), math.cos(a)])
    r = c - np.array(PAWL_PIV)
    m = r[0] * Fv[1] - r[1] * Fv[0]
    W_tube = math.pi * (19.05 ** 4 - 15.75 ** 4) / (32 * 19.05) + math.pi * 12.7 ** 3 / 32
    x_load = X_STRAP - XB1
    reel_bend = F * x_load * (GAP - x_load) / GAP / 1000
    x_paw = X_RAT0 + T - XB1
    pawl_bend = tooth * x_paw * (GAP - x_paw) / GAP / 1000
    leg = F / 2
    M_bar = leg * bm.Y_LEG / 1000
    W_bar = T * ((2 * BAR_H0) ** 3 - bm.HOLE_BOLT34 ** 3) / (6 * 2 * BAR_H0)
    stored = sum(2 * math.pi * (R_CORE + STRAP_T * (k + 0.5)) for k in range(TURNS))
    m_c = cartridge_mass()
    F_need = SPRING_MARGIN * m_c * 9.81
    return dict(torque=torque, tooth=tooth, tooth_bear=tooth / ((R_TIP - R_ROOT) * T),
                back_strap=back_strap, back_arm=back_arm, back_arm1=back_arm1, engaging=m < 0, engage_arm=abs(m),
                reel_MPa=reel_bend * 1000 / W_tube, pawl_MPa=pawl_bend * 1000 / W_tube,
                bar_MPa=M_bar * 1000 / W_bar, stored=stored, mass=m_c, F_need=F_need,
                M_pre=F_need * R_FULL / 1000)


# ----------------------------------------------------------------------------- placement + 3D
def pose(theta, psi_r=bm.PSI_OUT, psi_l=bm.PSI_OUT):
    """bar pivot (world) and bar roll angle for a tilt / arm pose. Arm R (side +1) is the leg at world y = -Y_LEG."""
    z_neg = bm.leg_end_z(theta, psi_r)          # end at world -Y
    z_pos = bm.leg_end_z(theta, psi_l)          # end at world +Y
    zc = (z_neg + z_pos) / 2
    roll = math.degrees(math.asin((z_pos - z_neg) / (2 * bm.Y_LEG)))
    return np.array([0.0, 0.0, zc]), roll


def cq_box(x0, x1, y0, y1, z0, z1):
    import cadquery as cq
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def solids(theta=0.0, psi_r=bm.PSI_OUT, psi_l=bm.PSI_OUT, prefix="ret_"):
    O, roll = pose(theta, psi_r, psi_l)
    zc = float(O[2])
    out = []
    grey, steel, dark, orange = (0.45, 0.47, 0.5), (0.75, 0.75, 0.78), (0.12, 0.12, 0.14), (0.85, 0.35, 0.15)
    green, white = (0.18, 0.55, 0.25), (0.92, 0.92, 0.9)
    P = {p.name: p for p in RET_PARTS}

    def pl(x):
        return plane((x, 0, zc), (0, 1, 0), (1, 0, 0))

    def at_reel(part, x0, n, col, nm):
        o = affinity.translate(part.outline, *RC)
        hs = [circ(h[1] + RC[0], h[2] + RC[1], h[3]) for h in part.holes]
        for k in range(n):
            out.append((f"{prefix}{nm}_{k}", extrude_part(part, pl(x0 + k * part.t), outline=o, holes=hs), col))

    out.append((prefix + "cheek_back", extrude_part(P["ret_cheek_back"], pl(XB0)), grey))
    out.append((prefix + "cheek_front", extrude_part(P["ret_cheek_front"], pl(XF0)), grey))
    at_reel(P["ret_ratchet_wheel"], X_RAT0, 2, (0.32, 0.32, 0.35), "ratchet")
    at_reel(P["ret_reel_flange"], X_FL1, 1, orange, "flange1")
    at_reel(P["ret_reel_core"], X_CORE0, 4, (0.6, 0.6, 0.62), "core")
    at_reel(P["ret_reel_flange"], X_FL2, 1, orange, "flange2")
    at_reel(P["ret_spring_hub"], X_HUB0, 3, steel, "hub")
    at_reel(P["ret_spring_ring"], X_RING0, 2, grey, "ring")
    at_reel(P["ret_spring_cover"], X_COVER0, 1, grey, "cover")
    for k, w in enumerate("ab"):
        pw = P[f"ret_pawl_{w}"]
        ang = 0.0 if w == "a" else pawl_rest_angle("b")
        o = affinity.rotate(pw.outline, ang, origin=PAWL_PIV)
        hs = [("p", affinity.rotate(hp, ang, origin=PAWL_PIV)) for hp in pw.hole_polys()]
        out.append((f"{prefix}pawl_{w}", extrude_part(pw, pl(X_RAT0 + k * T), outline=o, holes=hs), green))
    bar = P["ret_balance_bar"]
    o = affinity.rotate(bar.outline, roll, origin=(0, 0))
    hs = [("p", affinity.rotate(hp, roll, origin=(0, 0))) for hp in bar.hole_polys()]
    out.append((prefix + "balance_bar", extrude_part(bar, pl(X_STRAP - T / 2), outline=o, holes=hs), (0.2, 0.35, 0.6)))
    X = np.array([1.0, 0, 0])
    c = np.array([0, RC[0], zc + RC[1]])
    out.append((prefix + "strap_roll", cyl(c + X * (X_CORE0 + 0.3), X, 2 * R_WORK, 4 * T - 0.6), (0.12, 0.22, 0.6)))
    for k, (y, z) in enumerate(SPACERS):
        out.append((f"{prefix}spacer_{k}", cyl((XB1, y, zc + z), X, 19.05, GAP), steel))
    out.append((prefix + "reel_tube", cyl(c + X * XB1, X, 19.05, REEL_TUBE), steel))
    out.append((prefix + "reel_bolt", cyl(c + X * (XB0 - 2), X, 12.7, X_FRONT - XB0 + 8), dark))
    out.append((prefix + "bar_tube", cyl((XB1, 0, zc), X, 19.05, GAP), steel))
    out.append((prefix + "pawl_tube", cyl((XB1, PAWL_PIV[0], zc + PAWL_PIV[1]), X, 19.05, GAP), steel))
    out.append((prefix + "pawl_sleeve", cyl((X_RAT0 + 2 * T + 0.25, PAWL_PIV[0], zc + PAWL_PIV[1]), X, SLEEVE_OD, PAWL_SLEEVE),
                steel))
    out.append((prefix + "bar_sleeve_back", cyl((XB1 + 0.25, 0, zc), X, SLEEVE_OD, BAR_SLEEVES[0]), steel))
    out.append((prefix + "bar_sleeve_front", cyl((X_STRAP + T / 2 + 0.25, 0, zc), X, SLEEVE_OD, BAR_SLEEVES[1]), steel))
    for k, pb in enumerate(PAD_SEATS):
        y0, z0, y1, z1 = pb.bounds
        out.append((f"{prefix}uhmw_pad_{k}", cq_box(XB0 - PAD_T, XB0, y0, y1, zc + z0, zc + z1), white))
    return out


def strap_exit(theta=0.0, psi_r=bm.PSI_OUT, psi_l=bm.PSI_OUT):
    O, _ = pose(theta, psi_r, psi_l)
    return np.array([X_STRAP, RC[0] + R_WORK, O[2] + RC[1]])


# ----------------------------------------------------------------------------- 2D drawings
def diagram(fname):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, Circle, FancyArrowPatch
    fig, ax = plt.subplots(figsize=(13, 11))

    def poly(g, **kw):
        ax.add_patch(MP(list(g.exterior.coords), **kw))
        for r in g.interiors:
            ax.add_patch(MP(list(r.coords), fc="white", ec=kw.get("ec", "k"), lw=0.6, zorder=kw.get("zorder", 1)))
    ck = cheek(True)
    g = ck.outline
    for hp in ck.hole_polys():
        g = g.difference(hp)
    for gg in getattr(g, "geoms", [g]):
        poly(gg, fc="#eef1f5", ec="#56606b", lw=1.0, zorder=0)
    bar = balance_bar()
    gb = bar.outline
    for hp in bar.hole_polys():
        gb = gb.difference(hp)
    poly(gb, fc="#3b5fa8", ec="#1d2f55", lw=1, zorder=2)
    rat = ratchet_outline(0, RC)
    ax.add_patch(MP(list(rat.exterior.coords), fc="#9aa3ad", ec="#2b2f33", lw=0.8, zorder=2))
    ax.add_patch(Circle(RC, R_WORK, fc="#2a4d9b", ec="none", zorder=3))
    ax.add_patch(Circle(RC, 9.5, fc="white", ec="#2b2f33", zorder=4))
    for w, col, ang in (("a", "#2f9d4a", 0.0), ("b", "#8fcf9b", pawl_rest_angle("b"))):
        gp = affinity.rotate(pawl(w).outline, ang, origin=PAWL_PIV)
        ax.add_patch(MP(list(gp.exterior.coords), fc=col, ec="#1b5e2b", lw=1, zorder=5, alpha=1 if w == "a" else 0.8))
    ax.add_patch(Circle(PAWL_PIV, 9.5, fc="white", ec="#1b5e2b", zorder=6))
    ax.add_patch(Circle((0, 0), 9.5, fc="white", ec="#1d2f55", zorder=6))
    ax.plot([0, 0], [RC[1], RC[1] + 190], color="#2a4d9b", lw=8, solid_capstyle="butt", zorder=3)
    for s in (1, -1):
        ax.plot([s * bm.Y_LEG, s * bm.Y_LEG], [0, -170], color="k", lw=2, zorder=1)
    ax.plot([PSPRING_PAWL[0], PSPRING_ANCHOR[0]], [PSPRING_PAWL[1], PSPRING_ANCHOR[1]], color="#c47f00", lw=2.5,
            ls=(0, (2, 1)), zorder=7)
    ax.plot([CORD_HOLE[0], CORD_HOLE[0]], [CORD_HOLE[1], -170], color="#c0392b", lw=1.8, zorder=6)
    ax.add_patch(Circle(PSPRING_ANCHOR, 6.35, fc="#c9ced4", ec="#56606b", zorder=8))
    for x, z in SPACERS:
        ax.add_patch(Circle((x, z), 9.5, fc="#c9ced4", ec="#56606b", zorder=1))
    kw = dict(fontsize=11, zorder=10)
    ax.annotate("1 in strap up to tackle block D", (0, RC[1] + 180), (12, RC[1] + 190), **kw)
    ax.annotate("reel + 2 ratchet wheels (48 teeth)", pol(R_TIP, -40), (70, 120), **kw, arrowprops=dict(arrowstyle="->"))
    ax.annotate("pawl A (engaged) + pawl B (riding),\nhalf a tooth apart, self-engaging",
                pol(R_TIP + 4, FACE0 + 3), (-330, 215), **kw, arrowprops=dict(arrowstyle="->"))
    ax.annotate("pawl springs", ((PSPRING_PAWL[0] + PSPRING_ANCHOR[0]) / 2, (PSPRING_PAWL[1] + PSPRING_ANCHOR[1]) / 2),
                (-330, 140), **kw, arrowprops=dict(arrowstyle="->"))
    ax.annotate("release cord", (CORD_HOLE[0], -110), (-330, -120), **kw, arrowprops=dict(arrowstyle="->"))
    ax.annotate("balance bar (equaliser): pivots here,\none arm alone just tips it", (6, -6), (20, -95), **kw,
                arrowprops=dict(arrowstyle="->"))
    ax.text(bm.Y_LEG - 160, -165, "legs straight down to the pivot pulleys\n(no side angle)", **kw)
    ax.add_patch(FancyArrowPatch((14, RC[1] + 40), (14, RC[1] + 100), arrowstyle="-|>", mutation_scale=20,
                                 color="#2a4d9b", zorder=9))
    ax.text(22, RC[1] + 60, "IN: spring, always free", color="#2a4d9b", fontsize=11, zorder=10)
    ax.add_patch(FancyArrowPatch((-14, RC[1] + 100), (-14, RC[1] + 40), arrowstyle="-|>", mutation_scale=20,
                                 color="#c0392b", zorder=9))
    ax.text(-110, RC[1] + 118, "OUT: locked", color="#c0392b", fontsize=11, zorder=10)
    ax.set_aspect("equal")
    ax.set_xlim(-340, 260)
    ax.set_ylim(-180, 320)
    ax.axis("off")
    ax.set_title("Retractor cartridge, seen from the user (front cheek drawn see-through; spring housing left out)", fontsize=13)
    fig.savefig(os.path.join(bm.PRE, fname), dpi=100, bbox_inches="tight")
    plt.close(fig)


def flat_preview(fname):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    fig, axes = plt.subplots(3, 4, figsize=(20, 14))
    for ax in axes.flat:
        ax.axis("off")
    for ax, p in zip(axes.flat, RET_PARTS):
        ax.axis("on")
        ax.add_patch(MP(list(p.outline.exterior.coords), fc="#dfe6ee", ec="#1b2a3a", lw=1))
        for hp in p.hole_polys():
            ax.add_patch(MP(list(hp.exterior.coords), fc="white", ec="#1b2a3a", lw=0.8))
        x0, y0, x1, y1 = p.outline.bounds
        ax.set_xlim(x0 - 10, x1 + 10)
        ax.set_ylim(y0 - 10, y1 + 10)
        ax.set_aspect("equal")
        ax.set_title(f"{p.name} x{p.qty}, {'3/16' if p.t < 5 else '1/4'} in ({x1-x0:.0f} x {y1-y0:.0f} mm)")
        ax.grid(alpha=0.2)
    fig.suptitle("Retractor cartridge: laser-cut parts (A36)")
    fig.tight_layout()
    fig.savefig(os.path.join(bm.PRE, fname), dpi=90)
    plt.close(fig)


def checks():
    ok = True
    for p in RET_PARTS:
        hp = p.hole_polys()
        circles = [h for h in p.holes if h[0] == "c"]
        cp = [Point(h[1], h[2]).buffer(h[3] / 2, resolution=32) for h in circles]
        wins = [h[1] for h in p.holes if h[0] == "p"]
        web = min((a.distance(b) for i, a in enumerate(cp) for b in cp[i + 1:]), default=99)
        edge = min(p.outline.exterior.distance(h) for h in hp)
        win = min((a.distance(w) for a in cp for w in wins), default=99)
        inside = all(p.outline.contains(h) for h in hp)
        print(f"{p.name:20s} x{p.qty} t {p.t:.2f}  bbox {p.outline.bounds[2]-p.outline.bounds[0]:4.0f} x "
              f"{p.outline.bounds[3]-p.outline.bounds[1]:4.0f}  web {web:5.1f}  edge {edge:5.1f}  hole-window {win:5.1f}"
              f"  {p.mass()*p.qty:4.2f} kg {'' if inside else 'HOLE OUTSIDE'}")
        if p.name.startswith(("ret_cheek", "ret_pawl", "ret_balance")) and (edge < 4.0 or not inside or win < 6):
            ok = False
    sp = [Point(x, z).buffer(9.5) for x, z in SPACERS]
    back = cheek(False).outline
    print(f"  UHMW pad seats inside the back cheek: {all(back.buffer(-3).contains(pb) for pb in PAD_SEATS)}")
    ok = ok and all(back.buffer(-3).contains(pb) for pb in PAD_SEATS)
    pa, pb = pawl("a").outline, affinity.rotate(pawl("b").outline, pawl_rest_angle("b"), origin=PAWL_PIV)
    rat = ratchet_outline(0, RC)
    flange = Point(*RC).buffer(R_FLANGE)
    roll_max = math.degrees(math.asin(bm.RD * math.radians(bm.PSI_OUT - bm.PSI_IN) / (2 * bm.Y_LEG))) + 1
    bar = balance_bar().outline
    sweep = unary_union([affinity.rotate(bar, a, origin=(0, 0)) for a in np.linspace(-roll_max, roll_max, 15)])
    strap_roll = Point(*RC).buffer(R_FULL + 1)
    anchor = Point(*PSPRING_ANCHOR).buffer(6.35)
    nut = 10.0                                                    # nut / bolt head radius on the front cheek
    housing = Point(*RC).buffer(HOUSING_R_OUT)
    front_nuts = [(0, 0), PAWL_PIV, PSPRING_ANCHOR] + SPACERS
    tipc = Point(*RC).buffer(R_TIP, resolution=128)
    far = [pw.intersection(tipc).difference(Point(pol(R_ROOT + 1.0, f + 1.8)).buffer(PAWL_NOSE_R + 0.5)).area
           for pw, f in ((pawl("a").outline, FACE0), (pawl("b").outline, FACE0 + PITCH / 2))]
    face_line = LineString([pol(R_ROOT, FACE0), pol(R_TIP, FACE0)])
    tip_a = np.array(pol(R_ROOT + 1.0, FACE0 + 1.8))
    axis = (np.array(PAWL_PIV) - tip_a) / np.linalg.norm(np.array(PAWL_PIV) - tip_a)
    nrm = np.array([-axis[1], axis[0]])
    widths = []
    for k in range(4, 30, 2):
        c_ = tip_a + axis * k
        widths.append(pa.intersection(LineString([c_ - nrm * 40, c_ + nrm * 40])).length)
    w_min = min(widths)
    print(f"  pawl strut: narrowest section {w_min:.1f} mm behind the nose (compression at 3.1 kN on the strap: "
          f"{numbers(3100)['tooth'] / (w_min * T):.0f} MPa)")
    ok = ok and w_min >= 7.0
    d = {"pawl A overlap with teeth (mm2)": pa.intersection(rat).area,
         "pawl A tip to locking face (mm, ~0.4)": pa.distance(face_line),
         "pawl inside tip circle away from nose (mm2)": max(far),
         "pawl B lift-off angle (deg)": pawl_rest_angle("b"),
         "pawls to spacers": min(min(pa.distance(s), pb.distance(s)) for s in sp),
         "pawls to spring anchor": min(pa.distance(anchor), pb.distance(anchor)),
         "reel flange to spacers": min(flange.distance(s) for s in sp),
         f"bar sweep (+-{roll_max:.0f} deg) to spacers": min(sweep.distance(s) for s in sp),
         "bar sweep to pawl sleeve (1 in)": sweep.distance(Point(PAWL_PIV).buffer(SLEEVE_OD / 2)),
         "bar sleeves to ratchet / flanges": Point(0, 0).buffer(SLEEVE_OD / 2).distance(Point(*RC).buffer(R_TIP)),
         "bar sweep to spring anchor sleeve": sweep.distance(Point(PSPRING_ANCHOR).buffer(6.35)),
         "pawl tails to spacers": min(Point(PAWL_TAIL).buffer(13).distance(s) for s in sp),
         "bar sweep to full strap roll": sweep.distance(strap_roll),
         "front-cheek nuts to spring housing": min(Point(p).buffer(nut).distance(housing) for p in front_nuts),
         "strap to spacers": min(LineString([(0, RC[1]), (0, 400)]).buffer(1.5).distance(s) for s in sp)}
    for k, v in d.items():
        print(f"  {k:38s} {v:6.2f}")
    if d["pawl A overlap with teeth (mm2)"] > 0.5 or d["pawl inside tip circle away from nose (mm2)"] > 0.5 or \
            d["pawl A tip to locking face (mm, ~0.4)"] > 1.0 or \
            min(v for k, v in d.items() if not any(w in k for w in ("overlap", "angle", "mm2", "locking face"))) < 2:
        ok = False
    nr = numbers(1000)
    print(f"  cartridge mass {nr['mass']:.2f} kg -> spring must pull >= {nr['F_need']:.0f} N at r {R_FULL:.0f} mm "
          f"= {nr['M_pre']:.2f} N-m with the strap all in")
    print(f"  x stack: pads {XB0-PAD_T:.1f}  back cheek {XB0:.1f}  strap/bar plane {X_STRAP:.2f}  front {X_FRONT:.1f}")
    print(f"  tubes: cheek gap {GAP:.1f}  reel tube {REEL_TUBE:.1f}  bar sleeves {BAR_SLEEVES[0]:.1f} + {BAR_SLEEVES[1]:.1f}"
          f"  pawl sleeve {PAWL_SLEEVE:.1f}")
    print("retractor cartridge 2D checks:", "OK" if ok else "PROBLEM")
    return ok


def write_all():
    for p in RET_PARTS:
        write_dxf(p)
    ok = checks()
    diagram("retractor_diagram.png")
    flat_preview("retractor_flat_parts.png")
    return ok


if __name__ == "__main__":
    write_all()
    print(numbers(3500))
