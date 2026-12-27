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

# carriage rollers (v1.6b): 52 mm skate wheels (608 bearings) on M8 axles between the carriage plates, rolling on the
# upright's plain front and back faces, so the carriage slides when the hitch pins are out. No front-top roller: the
# cable legs run up the front face there. Front-bottom + back-top take the forward-hanging body; back-bottom keeps it square.
R_CR, W_CR = 26.0, 24.0
X_CR = X_FACE + R_CR + 0.5                       # 0.5 mm off the face (paint), axle x
CAR_ROLLERS = [(X_CR, -PIN_SEP - 38.0), (-X_CR, 12.0), (-X_CR, -PIN_SEP - 12.0)]   # (x, z) in the carriage frame
HOLE_M8 = 8.5
# staple (v1.6b): both hitch pins (5/8 in headed clevis pins) held by one laser-cut handle plate, so one hand pulls both
COLLAR_W, COLLAR_D = 12.7, 28.6                  # 5/8 in shaft collar under the staple plate
LOCK_ANGLES = list(range(0, 91, 15))     # body tilt positions, 15 deg steps

# body (v1.5: one back plate; drum + index disc + arm socket per side, on fixed stub axles in front of it)
D_EAR = 80.0                # ear depth below BP back face
D_PIV = 40.0                # pivot is 40 below BP back face (middle of ear)
EAR_OUTER = GAP_C - 1.8                  # ears sit INSIDE the carriage plates (0.9 mm clearance each side)
EAR_INNER = EAR_OUTER - 2 * T
U_EAR0, U_EAR1 = -40.0, 145.0
U_WIDE0 = 148.0
U_HUB, Y_HUB = 310.0, 170.0             # arm hubs (v1.4: 240 / 95). Far enough out for the turning sheaves to clear the
                                        # carriage at every tilt and the discs, with room for the spine between the discs
T316 = 4.7625               # 3/16 in plate, for the lightly loaded parts
# drum + index disc: one rotating stack per side (back flange + core + disc, 4 flat-head bolts), on a fixed 1 in tube
R_CORE = 75.0
R_BFL = 84.0                            # back flange: inner wall of the cable groove, carries the stop lug
R_DISC = 108.0                          # index disc: outer wall of the cable groove (216 mm)
R_IDX, N_IDX, HOLE_IDX = 93.0, 24, 13.5  # index ring: 24 holes, every 15 deg, for a 1/2 in plunger pin
VERNIER = 22.5                          # 2nd plunger on the paddle, 15 + 7.5 deg from the 1st -> start angle in 7.5 deg steps
PIN_LOCAL = 180.0                       # 1st plunger, measured from the arm axis (opposite the arm: easy to reach)
HOLE_PLUNGER = 17.5                     # tap 3/4-16 UNF for the plunger body (jam nut on the front)
R_BOLT_DRUM = 45.0                      # 4 x 3/8 flat-head bolts through disc, core and back flange
# drum stops: a lug on the back flange hits one of two 3/4 in round standoffs screwed to the back plate
# drum stop (v1.6): a pop-pin through the back plate catches a lug on the drum's back flange (right next to the plate:
# short lever on the pin). Two holes per side, one per working direction: move the pin to choose which way the arm works.
STOP_PIN_R = 116.5                      # pin centre from the hub
STOP_PIN_D = 12.7                       # 1/2 in pin (same pull-knob plunger as the index pins)
LUG_R0, LUG_R1, LUG_W = 70.0, 126.0, 22.0
REST = 20.0                             # the drum rests REST deg past its zero point: cable already pinched = full lever
# layer stack along n (from the body pivot):  BP | nut gap | back flange | core | disc | UHMW washer | paddle | receiver
N_BP0 = D_PIV
NUT_GAP = 8.0                           # jam nuts of the drum bolts (and the stop standoffs) live here
N_BFL0 = N_BP0 + T + NUT_GAP
N_CORE0 = N_BFL0 + T316
N_DISC0 = N_CORE0 + 2 * T                   # (v1.6) two core plates: 12.7 mm groove, room for the guide rollers
THRUST = 1.6                            # 1/16 in UHMW washer between the disc and the paddle
N_PAD0 = N_DISC0 + T + THRUST
N_REC0 = N_PAD0 + T
REC, STEM, WALL = 38.1, 31.75, 3.05     # receiver 1-1/2 in square tube, arms 1-1/4 in square tube, both 11 ga
N_ARM = N_REC0 + REC / 2                # arm tube centre plane
REC_R0, REC_R1 = 30.0, 175.0            # receiver, from / to (distance from the hub along the arm)
REC_BOLTS = (48.0, 86.0)                # 2 x 3/8 flat-head bolts: paddle (countersunk at the back) -> receiver
REC_PIN = 145.0                         # 5/8 in hitch pin through the receiver sides and the arm stem
STEM_R0 = 95.0                          # arm stem end, against the outer receiver bolt
AXLE_TUBE = N_PAD0 + T + 0.5 - (N_BP0 + T)   # fixed 1 in DOM tube, back plate to the paddle's front face
# swappable arms (one shape per movement). hand_r = handle distance from the hub, in the arm plane
ARM_TYPES = {
    "fly": dict(label="straight fly arm", stem=(STEM_R0, 470.0), hand_r=445.0),
    "deck": dict(label="forward arm (pec deck / press fly / high-to-low)", stem=(STEM_R0, 345.0),
                 fwd_r=363.0, fwd_len=270.0, hand_r=363.0, hand_n=232.0),
}
ARM_DEFAULT = "fly"
ARM_OFF = 30.0                          # index offset = arm angle - drum angle (any multiple of 7.5 deg)
HAND_R = ARM_TYPES[ARM_DEFAULT]["hand_r"]

# ---- cable system (v1.5: routed through the body) ----
# Each drum's cable leaves its drum on the side facing the pivot and runs toward the centre (that side winds in when
# the arms close). A turning sheave on each side sends it down the middle of the body, under the spine cover, to its
# pivot pulley. The two pivot pulleys sit BETWEEN the body ears, on the pivot tube itself, so the cable path does not
# care about the arm angle and only changes by R_PP * tilt with the body tilt. From the rear of each pivot pulley the
# legs run up to the floating equaliser pulley in the retractor cartridge (scripts/build_retractor.py).
RD = 75.0 + 2.4                     # drum pitch radius (core 75 + half of 3/16 in cable)
CABLE_N = N_CORE0 + T               # cable plane (middle of the 2-plate groove), measured from the pivot along n
R_PP = CABLE_N                      # pivot-pulley pitch radius: makes the leg tangent to it
R_PP_CORE = R_PP - 2.4
R_PP_FL = R_PP_CORE + 7.5
PP_LAYERS = (T316, T, T316)          # flange (3/16) + core (1/4) + flange (3/16)
PP_W = sum(PP_LAYERS)
Y_LEG = 14.0                        # each leg runs this far from the centre line, down the spine and between the ears
NECK_SLOT = (U_EAR0 - 1.0, 60.0, Y_LEG + PP_W / 2 + 2.0)   # open slot in the back-plate neck for the pivot pulleys (u0, u1, half width)
R_SH = 40.0                         # turning sheave pitch radius (laser-cut, like the pivot pulleys)
R_SH_CORE = R_SH - 2.4
R_SH_FL = R_SH_CORE + 7.5
SH_DROP = 27.0                      # (v1.6) sheave moved 27 mm toward the pivot: clears the guide roller on its side
U_SH = U_HUB - RD - R_SH - SH_DROP  # turning sheave centres (body plane)
Y_SH = Y_LEG + R_SH
CARR_OUT = GAP_C / 2 + T            # outer face of a carriage plate
KEEP_ANG = 235.0                    # keeper rod: in the cable wrap zone at every tilt, clear of rack and ears
KEEP_R = R_PP_FL + 2.6 + 19.05 / 2
# spine cover: 3/16 in plate on standoffs over the sheaves and the two legs, between the discs
N_SPINE0 = CABLE_N + T / 2 + T316 + 0.8
U_SP0, SP_W = 78.0, 32.0            # spine starts past the pivot pulleys; half width in the neck (inside the carriage plates)
SPINE_STANDOFFS = [(100.0, 0.0), (U_SH, 0.0), (U_HUB + 20.0, 0.0)]   # 3/8 in bolts in 1/2 in OD sleeves (between the legs)
SPINE_SLEEVE = 12.7
# ---- equaliser (v1.5): a FLOATING PULLEY in the retractor cartridge. The legs leave the pivot pulleys 32 mm apart and
# reach its sides 2 x R_EQ apart: only a few degrees of fleet angle. One arm alone just turns the pulley.
R_EQ = 38.0                         # equaliser pitch radius
BAR_X = 78.0                        # x of the equaliser / reel-core plane (set by the cartridge stack; build_retractor checks it)
H_BAR = 440.0                       # equaliser axle above the body pivot, tilt 0, both drums on their open stops (v1.4: 380;
                                    # raised so the legs clear the ears at tilt 90 with both drums on the closed stop)

# bend (90 deg). SendCutSend mild steel / HRP&O tooling (bending calculator): 1/4 in -> inside radius 0.150 in, K 0.36
# (bend deduction 0.4215 in); 3/16 in -> 0.125 in, K 0.36 (0.3225 in). Another shop: put its numbers here.
BEND_R = 0.150 * 25.4
BEND_R_316 = 0.125 * 25.4
OSSB = BEND_R + T
K = 0.36
BA = math.pi / 2 * (BEND_R + K * T)
H_OUT = D_EAR + T
Y_TAN = EAR_OUTER / 2 - OSSB                  # bend start (flat side)
Y_BEND_END = Y_TAN + BA
Y_TIP = Y_BEND_END + (H_OUT - OSSB)
Y_PIV_FLAT = Y_TIP - (D_EAR - D_PIV)

# drum range (drum angle psi, same convention as v1.4: 0 = along u, + = outward). The ARM angle is psi + the offset
# you pin at the index disc; the drum itself always rests on its open stop.
# ---- zero-point drum (v1.6): the cable works in BOTH directions ----
# The cable end is fixed to the drum at its ZERO POINT and leaves it radially, between two guide rollers, straight to the
# turning sheave. Turn the drum either way and the cable wraps onto it, pinched under the roller on that side: full lever
# once the drum is past ~15 deg. A pop-pin stop holds the drum REST deg past zero, so every rep starts at full resistance.
#   mode A: rest PSI_OUT, works as the drum angle DEcreases (closing: chest fly, lateral raise, kickback...)
#   mode B: rest PSI_B0, works as the drum angle INcreases (opening: pulldown, rear delt from the front, adduction...)
# Drum angles are body angles (from u toward the arm side), as before; arm angle = drum angle + index offset.
PSI_OUT = 61.0                                 # mode A rest (v1.5: the open stop)
ROM = 90.0                                     # working range in either mode
PSI_IN = PSI_OUT - ROM
Z_PSI = PSI_OUT + REST                         # drum angle with the anchor on the zero line
PSI_B0 = Z_PSI + REST                          # mode B rest
PSI_B1 = PSI_B0 + ROM
MODES = {"A": (PSI_OUT, PSI_IN), "B": (PSI_B0, PSI_B1)}
_ac = math.atan2(Y_SH - Y_HUB, U_SH - U_HUB)
_dS = math.hypot(U_SH - U_HUB, Y_SH - Y_HUB)
D_ZERO = math.sqrt(_dS ** 2 - R_SH ** 2)       # hub to the point where the cable meets the turning sheave
ZERO_DEG = math.degrees(_ac + math.asin(R_SH / _dS))
if Y_HUB + D_ZERO * math.sin(math.radians(ZERO_DEG)) < Y_SH:      # land on the sheave's outer side
    ZERO_DEG = math.degrees(_ac - math.asin(R_SH / _dS))
ANCHOR_LOCAL = ZERO_DEG - Z_PSI                # keyhole angle in the drum core
LUG_LOCAL = ANCHOR_LOCAL + 180.0 + 30.0        # stop lug on the back flange (30 deg round from opposite the cable: its
                                               # sweep stays clear of the roller axles and the sheave bolts in both modes)
_LUG_HALF = math.degrees(math.atan((LUG_W / 2 + STOP_PIN_D / 2 + 0.5) / STOP_PIN_R))
STOP_PIN_ANG = {"A": LUG_LOCAL + PSI_OUT + _LUG_HALF, "B": LUG_LOCAL + PSI_B0 - _LUG_HALF}   # body angles of the 2 holes
ROLL_D, ROLL_W = 50.0, 2 * T - 1.2             # guide rollers: 50 mm acetal, in the groove
R_ROLL_EFF = ROLL_D / 2 + 2.4 + 0.5            # roller radius + half the cable + 0.5 mm play each side
ROLL_H = math.sqrt((RD + R_ROLL_EFF + 1.5) ** 2 - R_ROLL_EFF ** 2)   # along the zero line; 1.5 mm over the wrapped cable
GAMMA_PINCH = math.degrees(math.atan2(R_ROLL_EFF, ROLL_H))           # full lever beyond this angle from zero


def zero_axes():
    a = math.radians(ZERO_DEG)
    return np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])


def roller_centres():
    """the two guide rollers of the s = +1 side, body-plane (u, y); [0] pinches for drum angles above zero (mode B)"""
    z, p = zero_axes()
    H = np.array([U_HUB, Y_HUB])
    return [H + ROLL_H * z + R_ROLL_EFF * p, H + ROLL_H * z - R_ROLL_EFF * p]


def wound_deg(psi):
    """drum rotation past its rest stop (either mode): the cable wound in = RD * this"""
    return abs(psi - Z_PSI) - REST


def mode_of(psi):
    return "B" if psi > Z_PSI else "A"
KEEP_X = X_P + KEEP_R * math.cos(math.radians(KEEP_ANG))
KEEP_Z = Z_P + KEEP_R * math.sin(math.radians(KEEP_ANG))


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
    holes += [circ(x, z, HOLE_M8) for x, z in CAR_ROLLERS]                    # roller axles (v1.6b)
    for a in LOCK_ANGLES:
        holes.append(circ(X_P + R_LOCK * math.cos(math.radians(a)), Z_P + R_LOCK * math.sin(math.radians(a)), HOLE_PIN))
    pad = 24.0
    centers = [(h[1], h[2]) for h in holes]
    pts = unary_union([Point(c).buffer(pad if h[3] != HOLE_M8 else 16.0, resolution=24) for c, h in zip(centers, holes)] +
                      [box(-X_FACE, -PIN_SEP - pad, 0, pad)])
    outline = pts.convex_hull.buffer(-8, resolution=24).buffer(8, resolution=24)
    return Part("carriage_plate", 2, outline, holes,
                note="1/4in A36. Two plates straddle the 3x3 upright. 3 roller axles (M8) tie them; the rollers run on the front and back faces.")


def staple_bar():
    holes = [circ(0, 0, HOLE_PIN), circ(0, -PIN_SEP, HOLE_PIN), slot(10, -40, 10, -112, 30)]
    return Part("staple_bar", 1, rrect(-25, -PIN_SEP - 25, 35, 25, 12), holes,
                note="Joins the two 5/8 in hitch pins (headed clevis pins): pull it with one hand. Grip through the slot.")


# ---- body back plate (BP) flat pattern, with bent ears ------------------------------------
def stop_pin_points(s=1):
    """the two pop-pin stop holes of one side, {mode: (u, y)} body-plane"""
    return {m: (U_HUB + STOP_PIN_R * math.cos(math.radians(a)), s * (Y_HUB + STOP_PIN_R * math.sin(math.radians(a))))
            for m, a in STOP_PIN_ANG.items()}


def roller_points(s=1):
    return [(c[0], s * c[1]) for c in roller_centres()]


def bp_wide():
    """hub zone of the back plate: a rounded hull around both hubs and their stop standoffs (v1.4: a 430 mm rectangle)"""
    blobs = [rrect(U_WIDE0, -60.0, U_HUB + 60.0, 60.0, 10)]
    for s in (1, -1):
        blobs.append(Point(U_HUB, s * Y_HUB).buffer(62.0, resolution=48))
        blobs += [Point(p).buffer(22.0, resolution=32) for p in stop_pin_points(s).values()]
        blobs += [Point(p).buffer(20.0, resolution=32) for p in roller_points(s)]
    return unary_union(blobs).convex_hull.buffer(-10, resolution=24).buffer(10, resolution=24)


# lightening windows: between the turning sheaves and the hubs, either side of the centre standoffs
BODY_WINDOWS = [rrect(218.0, 14.0, 288.0, 50.0, 10), rrect(218.0, -50.0, 288.0, -14.0, 10)]


def neck_slot():
    u0, u1, w = NECK_SLOT
    return rrect(u0 - 20, -w, u1, w, 6)


def body_back_plate():
    ear_zone = rrect(U_EAR0, -Y_TIP, U_EAR1, Y_TIP, 10)
    bridge = box(U_EAR1 - 5, -Y_TAN, U_WIDE0 + 5, Y_TAN)
    outline = unary_union([ear_zone, bp_wide(), bridge]).difference(neck_slot())
    holes = []
    for s in (1, -1):
        holes.append(circ(0, s * Y_PIV_FLAT, HOLE_TUBE_SLIP))            # body pivot: ears turn on the clamped 1 in tube
        holes.append(circ(R_LOCK, s * Y_PIV_FLAT, HOLE_PIN))             # lock pin
    holes += body_common_holes()
    bends = [((U_EAR0, s * (Y_TAN + BA / 2)), (U_EAR1, s * (Y_TAN + BA / 2))) for s in (1, -1)]
    return Part("body_back_plate", 1, outline, holes, bends,
                note="Bend both ears 90 deg toward the SAME side (the ears sit between the carriage plates). Inside radius 0.150 in, K 0.36 "
                     "(SendCutSend 1/4 in mild steel, bend deduction 0.4215 in).")


def body_common_holes():
    holes = []
    for s in (1, -1):
        holes.append(circ(U_HUB, s * Y_HUB, HOLE_BOLT34))                # hub stub axle: 3/4 in bolt through a 1 in tube
        holes += [circ(x, y, HOLE_PLUNGER) for x, y in stop_pin_points(s).values()]   # pop-pin stops (tap 3/4-16)
        holes += [circ(x, y, HOLE_BOLT38) for x, y in roller_points(s)]   # guide-roller axles (3/8 in screws)
        holes.append(circ(U_SH, s * Y_SH, HOLE_BOLT12))                  # turning sheave axle
    holes += [circ(u_, y_, HOLE_BOLT38) for u_, y_ in SPINE_STANDOFFS]
    for w in BODY_WINDOWS:
        holes.append(("p", w))
    return holes


# ---- drum stack: back flange + core + index disc (all turn together) ----------------------------
def bolt_ring(r=R_BOLT_DRUM, d=HOLE_BOLT38):
    """4 drum bolts, (v1.6) turned with the cable keyhole: it sits halfway between two bolts, under a disc window"""
    return [circ(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), d)
            for a in (ANCHOR_LOCAL + 45 + 90 * k for k in range(4))]


def drum_back_flange():
    lug = affinity.rotate(box(LUG_R0, -LUG_W / 2, LUG_R1, LUG_W / 2).buffer(-3).buffer(3), LUG_LOCAL, origin=(0, 0))
    outline = unary_union([Point(0, 0).buffer(R_BFL, resolution=64), lug]).buffer(6, resolution=24).buffer(-6, resolution=24)
    return Part("drum_back_flange", 2, outline, [circ(0, 0, HOLE_BUSH)] + bolt_ring(), t=T316,
                note="Inner wall of the cable groove. Its lug rests on the pop-pin stop (hole A or B). Flip over for the other side.")


def drum_core():
    outline = Point(0, 0).buffer(R_CORE, resolution=48)
    # cable anchor: keyhole at the ZERO POINT (ANCHOR_LOCAL); the swaged ball drops into the hole of both core plates,
    # the cable leaves radially through the slot (at the joint of the 2 plates, middle of the groove)
    a = math.radians(ANCHOR_LOCAL)
    cx, cy = 47.0 * math.cos(a), 47.0 * math.sin(a)
    holes = [circ(0, 0, HOLE_BUSH)] + bolt_ring() + [circ(cx, cy, 11.0),
                                                      slot(cx, cy, R_CORE * math.cos(a) * 1.05, R_CORE * math.sin(a) * 1.05, 6.6)]
    return Part("drum_core", 4, outline, holes,
                note="TWO per drum, stacked (12.7 mm groove). 3/16 in cable. Round the slot mouth (R3) on both sides: "
                     "the cable bends there both ways. Flip the pair over for the other side.")


def disc_windows():
    out = []
    for c in (ANCHOR_LOCAL + 90 * k for k in range(4)):   # 4 spoke windows between the bolts; one over the keyhole
                                                          # (drop the cable ball in through it)
        pts = [(26 * math.cos(math.radians(c + d)), 26 * math.sin(math.radians(c + d))) for d in (-12, 12)]
        pts += [(70 * math.cos(math.radians(c + d)), 70 * math.sin(math.radians(c + d))) for d in np.linspace(19, -19, 9)]
        out.append(("p", Polygon(pts).buffer(-5, resolution=16).buffer(5, resolution=16)))
    return out


def drum_disc():
    holes = [circ(0, 0, HOLE_BUSH)] + bolt_ring()
    holes += [circ(R_IDX * math.cos(math.radians(a)), R_IDX * math.sin(math.radians(a)), HOLE_IDX)
              for a in np.arange(N_IDX) * 360.0 / N_IDX]
    holes += disc_windows()
    return Part("drum_disc", 2, Point(0, 0).buffer(R_DISC, resolution=96), holes,
                note="Index disc = outer wall of the cable groove. COUNTERSINK the 4 bolt holes on the front for 3/8 flat-head "
                     "bolts (flush, the paddle slides over them). 24 x 1/2 in index holes.")


# ---- arm socket (paddle + bought receiver tube) and the knuckle of the forward arm -------------------
def pin_points():
    return [(R_IDX * math.cos(math.radians(a)), R_IDX * math.sin(math.radians(a))) for a in (PIN_LOCAL, PIN_LOCAL + VERNIER)]


def arm_paddle():
    lobe = MultiPoint([(0, 0)] + pin_points()).buffer(1.0)
    lobe = unary_union([Point(0, 0).buffer(38, resolution=48)] + [Point(p).buffer(21, resolution=32) for p in pin_points()])
    lobe = lobe.convex_hull
    strip = rrect(-20, -REC / 2 - 4, REC_R1, REC / 2 + 4, 6)
    outline = unary_union([lobe, strip]).buffer(10, resolution=24).buffer(-10, resolution=24)
    holes = [circ(0, 0, HOLE_BUSH)] + [circ(r, 0, HOLE_BOLT38) for r in REC_BOLTS]
    holes += [circ(x, y, HOLE_PLUNGER) for x, y in pin_points()]
    return Part("arm_paddle", 2, outline, holes,
                note="Arm socket plate. COUNTERSINK the 2 receiver bolt holes at the BACK. TAP the 2 plunger holes 3/4-16 UNF. "
                     "Identical L/R: flip over.")


def knuckle_points():
    a = ARM_TYPES["deck"]
    return [(300.0, 0.0), (332.0, 0.0), (a["fwd_r"], 30.0), (a["fwd_r"], 68.0)]


def arm_knuckle_plate():
    a = ARM_TYPES["deck"]
    pts = knuckle_points()
    shape = unary_union([Point(p).buffer(21, resolution=32) for p in pts] +
                        [rrect(pts[0][0] - 12, -STEM / 2 - 3, a["stem"][1], STEM / 2 + 3, 4),
                         rrect(a["fwd_r"] - STEM / 2 - 3, -STEM / 2, a["fwd_r"] + STEM / 2 + 3, 90.0, 4)]).convex_hull
    outline = shape.buffer(-8, resolution=24).buffer(8, resolution=24)
    return Part("arm_knuckle_plate", 4, outline, [circ(x, y, HOLE_BOLT38) for x, y in pts],
                note="Elbow of the forward arm: two plates sandwich the stem and the forward tube, 2 x 3/8 in bolts in each tube.")


def pp_holes():
    return [circ(0, 0, HOLE_BUSH)] + [circ(40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a)), 6.8)
                                      for a in (90, 210, 330)]


def pivot_pulley_core():
    return Part("pivot_pulley_core", 2, Point(0, 0).buffer(R_PP_CORE, resolution=64), pp_holes(),
                note="Cable groove of the pivot pulley. 3 x 1/4in bolts clamp core between two flanges.")


def pivot_pulley_flange():
    return Part("pivot_pulley_flange", 4, Point(0, 0).buffer(R_PP_FL, resolution=64), pp_holes(), t=T316,
                note="Two per pivot pulley.")


def sh_holes():
    return [circ(0, 0, 15.9)] + [circ(25 * math.cos(math.radians(a)), 25 * math.sin(math.radians(a)), 6.8)
                                 for a in (90, 210, 330)]


def turn_sheave_core():
    return Part("turn_sheave_core", 2, Point(0, 0).buffer(R_SH_CORE, resolution=64), sh_holes(),
                note="Groove of a turning sheave (drum -> spine). 5/8 in OD bronze bushing on a 1/2 in bolt.")


def turn_sheave_flange():
    return Part("turn_sheave_flange", 4, Point(0, 0).buffer(R_SH_FL, resolution=64), sh_holes(), t=T316,
                note="Two per turning sheave.")


PADDLE_SWEEP = 118.0                # the paddles reach 114 mm from their hub; the spine stays out of that circle


def spine_outline():
    band = rrect(U_SP0, -SP_W, U_HUB + 40.0, SP_W, 12)
    covers = [Point(U_SH, s * Y_SH).buffer(R_SH_FL + 9, resolution=48) for s in (1, -1)]
    wide = unary_union(covers + [rrect(U_SH - R_SH_FL - 9, -Y_SH, U_SH + R_SH_FL + 9, Y_SH, 10)]).convex_hull
    shape = unary_union([band, wide])
    for s in (1, -1):
        shape = shape.difference(Point(U_HUB, s * Y_HUB).buffer(PADDLE_SWEEP, resolution=96))
    shape = max(shape.geoms, key=lambda g: g.area) if shape.geom_type == "MultiPolygon" else shape
    return shape.buffer(-6, resolution=24).buffer(6, resolution=24)


def spine_holes():
    holes = [circ(U_SH, s * Y_SH, HOLE_BOLT12) for s in (1, -1)]
    holes += [circ(u_, y_, HOLE_BOLT38) for u_, y_ in SPINE_STANDOFFS]
    return holes


def spine_cover():
    return Part("spine_cover", 1, spine_outline(), spine_holes(), t=T316,
                note="Covers the turning sheaves and both legs. Bolts to the back plate through the sheave axles and 3 standoffs.")


PARTS = [carriage_plate(), body_back_plate(), drum_back_flange(), drum_core(), drum_disc(), arm_paddle(),
         arm_knuckle_plate(), turn_sheave_core(), turn_sheave_flange(), spine_cover(), pivot_pulley_core(),
         pivot_pulley_flange(), staple_bar()]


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


STEEL, TUBE, DARK = (0.62, 0.64, 0.67), (0.70, 0.71, 0.73), (0.12, 0.12, 0.13)


def slab(poly, base, ex, ey, d, a, t, holes=()):
    """flat plate: local (x, y) -> base + x ex + y ey, occupying a..a+t along d (d perpendicular to ex, ey)"""
    ex, ey, d = (np.asarray(v, float) for v in (ex, ey, d))
    nrm = np.cross(ex, ey)
    origin = np.asarray(base, float) + d * (a if float(np.dot(nrm, d)) > 0 else a + t)
    pl = plane(origin, ex, nrm)
    s = cq.Workplane(pl).polyline(list(poly.exterior.coords)[:-1]).close().extrude(t)
    for h in holes:
        s = s.cut(cq.Workplane(pl).center(h[1], h[2]).circle(h[3] / 2).extrude(t))
    return s


def sq_tube(start, axis, side, w, L, wall=WALL):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    pl = plane(start, side, axis)
    return cq.Workplane(pl).rect(w, w).extrude(L).cut(cq.Workplane(pl).rect(w - 2 * wall, w - 2 * wall).extrude(L))


def arm_axes(u, y, s, ang_deg):
    """unit vectors of one arm: er along the arm, et across it, both in the body plane (matches the mirrored 2D parts)"""
    a = math.radians(ang_deg)
    return u * math.cos(a) + y * s * math.sin(a), -u * math.sin(a) + y * s * math.cos(a)


def arm_solids(H, er, et, n, kind, tag):
    """receiver + one swappable arm + its handle; H = hub point at n = 0"""
    A = ARM_TYPES[kind]
    out = [(f"arm_receiver_{tag}", sq_tube(H + n * N_ARM + er * REC_R0, er, et, REC, REC_R1 - REC_R0), TUBE)]
    r0, r1 = A["stem"]
    out.append((f"arm_stem_{tag}", sq_tube(H + n * N_ARM + er * r0, er, et, STEM, r1 - r0), TUBE))
    out.append((f"pin_arm_{tag}", cyl(H + n * N_ARM + er * REC_PIN - et * 35, et, 15.875, 70), DARK))
    if kind == "fly":
        out.append((f"handle_{tag}", cyl(H + n * (N_ARM + STEM / 2) + er * A["hand_r"], n, 32.0, 130.0), DARK))
    else:
        base = H + n * N_ARM
        out.append((f"arm_fwd_{tag}", sq_tube(base + er * A["fwd_r"] - n * STEM / 2, n, et, STEM, A["fwd_len"]), TUBE))
        kp = arm_knuckle_plate()
        for k, a0 in enumerate((STEM / 2 + 0.5, -(STEM / 2 + 0.5) - T)):
            out.append((f"arm_knuckle_{tag}_{k}", slab(kp.outline, base, er, n, et, a0, T, kp.holes), STEEL))
        hp = base + er * A["fwd_r"] + n * A["hand_n"]
        for sg in (1, -1):
            out.append((f"handle_{tag}_{sg}", cyl(hp + et * sg * STEM / 2, et * sg, 32.0, 62.0), DARK))
    return out


def build_assembly(theta=0.0, psi_r=PSI_OUT, psi_l=PSI_OUT, cables=True, arm=ARM_DEFAULT, off=ARM_OFF, mode=None):
    """returns list of (name, cq solid, rgb). psi_* = drum angles; each arm sits at psi + off. mode = which stop hole
    holds the pop-pin (default: the mode the drum angles are in)"""
    mode = mode or mode_of(psi_r)
    parts = {p.name: p for p in PARTS}
    P, u, n, y = body_frame(theta)
    out = []
    # carriage plates
    cp = parts["carriage_plate"]
    for s, name in ((1, "carriage_plate_R"), (-1, "carriage_plate_L")):
        pl = plane((0, s * (GAP_C / 2 + T) if s == 1 else -GAP_C / 2, 0), (1, 0, 0), (0, -1, 0))
        out.append((name, extrude_part(cp, pl), STEEL))
    # body back plate in 3D: neck + hub zone planar, ears as boxes
    bp = parts["body_back_plate"]
    neck3 = unary_union([rrect(U_EAR0, -EAR_OUTER / 2, U_EAR1, EAR_OUTER / 2, 10), bp_wide(),
                         box(U_EAR1 - 5, -Y_TAN, U_WIDE0 + 5, Y_TAN)]).difference(neck_slot())
    out.append(("body_back_plate", extrude_part(bp, plane(P + n * N_BP0, u, n), outline=neck3, holes=body_common_holes()), STEEL))
    for s in (1, -1):
        ear = rrect(U_EAR0, -D_EAR + D_PIV, U_EAR1, D_PIV + T, 10)
        pl = plane(P + y * (EAR_OUTER / 2 if s == 1 else -EAR_INNER / 2), u, -y)
        ear_s = extrude_part(bp, pl, outline=ear, holes=[circ(0, 0, HOLE_TUBE_SLIP), circ(R_LOCK, 0, HOLE_PIN)])
        out.append((f"body_ear_{'R' if s == 1 else 'L'}", ear_s, STEEL))
    # per side: stub axle, drum stack (turns with psi), paddle + arm (turn with psi + off), stop standoffs
    for s, psi in ((1, psi_r), (-1, psi_l)):
        tag = "R" if s == 1 else "L"

        def xf(shape, ang):
            sh = shape if s == 1 else affinity.scale(shape, 1, -1, origin=(0, 0))
            sh = affinity.rotate(sh, ang * s, origin=(0, 0))
            return affinity.translate(sh, U_HUB, s * Y_HUB)

        def xh(h, ang):
            if h[0] == "c":
                pt = xf(Point(h[1], h[2]), ang)
                return circ(pt.x, pt.y, h[3])
            return ("p", xf(h[1], ang))
        for pname, n0, ang in (("drum_back_flange", N_BFL0, psi), ("drum_core", N_CORE0, psi), ("drum_disc", N_DISC0, psi),
                               ("arm_paddle", N_PAD0, psi + off)):
            pt = parts[pname]
            out.append((f"{pname}_{tag}", extrude_part(pt, plane(P + n * n0, u, n), outline=xf(pt.outline, ang),
                                                       holes=[xh(h, ang) for h in pt.holes]), STEEL))
        H = to_world(P, u, n, y, U_HUB, s * Y_HUB, 0.0)
        out.append((f"hub_axle_{tag}", cyl(H + n * (N_BP0 + T), n, 25.4, AXLE_TUBE), TUBE))
        out.append((f"hub_spacer_{tag}", cyl(H + n * (N_BP0 + T), n, 31.75, NUT_GAP - 0.3), TUBE))
        out.append((f"hub_bolt_{tag}", cyl(H + n * (N_BP0 - 12), n, 19.05, AXLE_TUBE + T + 34), DARK))
        out.append((f"hub_washer_{tag}", cyl(H + n * (N_PAD0 + T + 0.5), n, 50.8, 4.0), DARK))
        out.append((f"hub_nut_{tag}", cyl(H + n * (N_PAD0 + T + 4.5), n, 30.0, 16.0), DARK))
        su, sy = stop_pin_points(s)[mode]                 # pop-pin stop: pin from the back plate through the back-flange layer
        q = to_world(P, u, n, y, su, sy, 0.0)
        out.append((f"stop_pin_{tag}", cyl(q + n * (N_BP0 + T), n, STOP_PIN_D, N_BFL0 + T316 - 0.4 - N_BP0 - T), DARK))
        out.append((f"stop_plunger_{tag}", cyl(q + n * (N_BP0 - 22.0), n, 19.05, 22.0), DARK))
        out.append((f"stop_knob_{tag}", cyl(q + n * (N_BP0 - 46.0), n, 30.0, 24.0), DARK))
        for k, (ru, ry) in enumerate(roller_points(s)):   # guide rollers on 3/4 in standoffs, captured by the index disc
            q = to_world(P, u, n, y, ru, ry, 0.0)
            out.append((f"guide_axle_{tag}_{k}", cyl(q + n * (N_BP0 + T), n, 19.05, N_DISC0 - 0.6 - N_BP0 - T), TUBE))
            out.append((f"guide_spacer_{tag}_{k}", cyl(q + n * (N_BP0 + T), n, 25.4, N_CORE0 + 0.6 - N_BP0 - T), TUBE))
            out.append((f"guide_roller_{tag}_{k}", cyl(q + n * (N_CORE0 + 0.6), n, ROLL_D, ROLL_W), (0.85, 0.84, 0.78)))
        er, et = arm_axes(u, y, s, psi + off)
        for k, (px, py) in enumerate(pin_points()):
            q = H + er * px + et * py + n * (N_PAD0 + T)
            out.append((f"pin_plunger_{tag}_{k}", cyl(q, n, 17.0, 22.0), DARK))
            out.append((f"pin_knob_{tag}_{k}", cyl(q + n * 22.0, n, 30.0, 14.0), DARK))
        out += arm_solids(H, er, et, n, arm, tag)
    # turning sheaves (on 1/2 in bolts through the back plate and the spine) and the spine cover on its standoffs
    for s_ in (1, -1):
        c = to_world(P, u, n, y, U_SH, s_ * Y_SH, 0.0)
        n0 = CABLE_N - T / 2 - T316
        for k, (r_, t_) in enumerate(((R_SH_FL, T316), (R_SH_CORE, T), (R_SH_FL, T316))):
            out.append((f"sheave_{s_}_{k}", cyl(c + n * n0, n, 2 * r_, t_), STEEL))
            n0 += t_
        out.append((f"sheave_bolt_{s_}", cyl(c + n * (N_BP0 - 8), n, 12.7, N_SPINE0 + T316 + 16 - N_BP0), DARK))
    for k, (su, sy) in enumerate(SPINE_STANDOFFS):
        out.append((f"spine_standoff_{k}", cyl(to_world(P, u, n, y, su, sy, N_BP0 + T), n, SPINE_SLEEVE, N_SPINE0 - N_BP0 - T), TUBE))
    out.append(("spine_cover", extrude_part(parts["spine_cover"], plane(P + n * N_SPINE0, u, n)), STEEL))
    # pivot: inner tube (clamped; the ears and both pivot pulleys turn on it), short 3/4 rod, keeper
    Y = np.array([0, 1.0, 0])
    out.append(("pivot_tube_body", cyl(P - Y * (GAP_C - 0.6) / 2, Y, 25.4, GAP_C - 0.6), TUBE))
    out.append(("pivot_rod", cyl(P - Y * (CARR_OUT + 18), Y, 19.05, 2 * CARR_OUT + 36), DARK))
    K = np.array([KEEP_X, 0, KEEP_Z])
    out.append(("keeper_rod", cyl(K - Y * (CARR_OUT + 14), Y, 12.7, 2 * CARR_OUT + 28), DARK))
    out.append(("keeper_sleeve_in", cyl(K - Y * GAP_C / 2, Y, 19.05, GAP_C), TUBE))
    for s_ in (1, -1):
        sY = Y * s_
        y0 = Y_LEG - PP_W / 2
        for k, r_ in enumerate((R_PP_FL, R_PP_CORE, R_PP_FL)):
            out.append((f"pp_{s_}_{k}", cyl(P + sY * y0, sY, 2 * r_, PP_LAYERS[k]), STEEL))
            y0 += PP_LAYERS[k]
    if cables:
        out += cable_solids(theta, psi_r, psi_l)
    lp = P + u * R_LOCK
    out.append(("lock_pin", cyl(lp - y * (GAP_C / 2 + T + 10), y, 15.875, GAP_C + 2 * T + 20), DARK))
    # staple: plate outside the left carriage plate, clamped between the clevis-pin heads and two shaft collars
    yb = -(CARR_OUT + COLLAR_W + T)                       # staple plate outer face
    out.append(("staple_bar", extrude_part(parts["staple_bar"], plane((0, yb + T, 0), (1, 0, 0), (0, -1, 0))), STEEL))
    for k, z in enumerate((0, -PIN_SEP)):
        out.append((f"hitch_pin_{k}", cyl((0, yb, z), (0, 1, 0), 15.875, CARR_OUT + 18 - yb), DARK))
        out.append((f"hitch_pin_head_{k}", cyl((0, yb - 6, z), (0, 1, 0), 25.4, 6), DARK))
        out.append((f"staple_collar_{k}", cyl((0, -CARR_OUT - COLLAR_W, z), (0, 1, 0), COLLAR_D, COLLAR_W), DARK))
    # carriage rollers
    for k, (xr, zr) in enumerate(CAR_ROLLERS):
        out.append((f"carriage_roller_{k}", cyl((xr, -W_CR / 2, zr), (0, 1, 0), 2 * R_CR, W_CR), (0.85, 0.84, 0.78)))
        out.append((f"carriage_roller_axle_{k}", cyl((xr, -CARR_OUT - 9, zr), (0, 1, 0), 8.0, 2 * CARR_OUT + 18), DARK))
        for sg in (1, -1):
            a0, a1 = W_CR / 2 + 0.3, GAP_C / 2 - 0.3
            out.append((f"carriage_roller_sp_{k}_{sg}", cyl((xr, sg * a0 if sg == 1 else -a1, zr), (0, 1, 0), 12.7, a1 - a0), TUBE))
    return out


def leg_end_z(theta, psi):
    """height of one side of the equaliser: each leg has a fixed length, so its end drops by the extra wrap on the pivot
    pulley (tilt) plus what its drum has wound past the rest stop (either direction)"""
    return Z_P + H_BAR - R_PP * math.radians(theta) - RD * math.radians(wound_deg(psi))


def _arc(c, r, a0, a1, n=10):
    d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi            # the short way round
    return [np.asarray(c) + r * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(a0, a0 + d, n)]


def drum_path_2d(psi):
    """s = +1 side, body plane (u, y): anchor -> wrapped on the drum -> pinched under a guide roller -> straight along
    the zero line -> round the turning sheave -> down the spine to the pivot"""
    z, p = zero_axes()
    H = np.array([U_HUB, Y_HUB]); S = np.array([U_SH, Y_SH]); E = H + D_ZERO * z
    d = psi - Z_PSI
    a_anc = math.radians(ZERO_DEG + d)
    C = roller_centres()[0 if d > 0 else 1]
    pts = []
    if abs(d) >= GAMMA_PINCH:
        a_pin = math.atan2(*(C - H)[::-1])
        pts += _arc(H, RD, a_anc, a_pin, 16)
        a_in = math.atan2(*(H - C)[::-1])
    else:                                                          # soft zone: straight from the anchor to the roller
        A = H + RD * np.array([math.cos(a_anc), math.sin(a_anc)])
        v = A - C; L = np.linalg.norm(v); t = math.acos(min(1.0, R_ROLL_EFF / L))
        cands = [C + R_ROLL_EFF * np.array([math.cos(math.atan2(v[1], v[0]) + k * t), math.sin(math.atan2(v[1], v[0]) + k * t)]) for k in (1, -1)]
        T0 = min(cands, key=lambda q: np.linalg.norm(q - H))
        pts.append(A)
        a_in = math.atan2(*(T0 - C)[::-1])
    # leave the roller toward E, on the side nearest the zero line
    v = E - C; L = np.linalg.norm(v); t = math.acos(R_ROLL_EFF / L); a_v = math.atan2(v[1], v[0])
    Te = min((C + R_ROLL_EFF * np.array([math.cos(a_v + k * t), math.sin(a_v + k * t)]) for k in (1, -1)),
             key=lambda q: abs(np.dot(q - H, p)))
    pts += _arc(C, R_ROLL_EFF, a_in, math.atan2(*(Te - C)[::-1]), 8)
    b0 = math.atan2(*(E - S)[::-1]); b1 = -math.pi / 2
    if b1 > b0:
        b1 -= 2 * math.pi
    pts += [S + R_SH * np.array([math.cos(t_), math.sin(t_)]) for t_ in np.linspace(b0, b1, 10)]
    pts.append(np.array([0.0, Y_LEG]))
    return pts


def cable_points(theta, side, psi=PSI_OUT, psi_other=None):
    """world polyline of one leg: drum anchor -> guide roller -> turning sheave -> down the spine -> pivot pulley -> up to
    the side of the floating equaliser pulley"""
    P, u, n, y = body_frame(theta)
    pts = [to_world(P, u, n, y, q[0], side * q[1], CABLE_N) for q in drum_path_2d(psi)]
    yw = pts[-1][1]
    psi_other = psi if psi_other is None else psi_other           # one cable over a floating pulley: both legs end at
    end = np.array([BAR_X, float(np.sign(yw)) * R_EQ, (leg_end_z(theta, psi) + leg_end_z(theta, psi_other)) / 2])
    vx, vz = end[0] - X_P, end[2] - Z_P
    a_exit = math.atan2(vz, vx) + math.acos(R_PP / math.hypot(vx, vz)) - 2 * math.pi   # tangent point, past the rear
    a0 = math.radians(theta - 90.0)                     # arrival tangent (world angle in the x-z plane)
    for a in np.linspace(a0, a_exit, 14)[1:]:
        pts.append(np.array([X_P + R_PP * math.cos(a), yw, Z_P + R_PP * math.sin(a)]))
    pts.append(end)
    return pts


def cable_solids(theta, psi_r=PSI_OUT, psi_l=PSI_OUT):
    out = []
    for side, psi, po in ((1, psi_r, psi_l), (-1, psi_l, psi_r)):
        pts = cable_points(theta, side, psi, po)
        for i in range(len(pts) - 1):
            v = pts[i + 1] - pts[i]
            L = np.linalg.norm(v)
            if L > 0.5:
                out.append((f"cable_{side}_{i}", cyl(pts[i], v, 4.8, L), (0.05, 0.05, 0.05)))
    return out


# ----------------------------------------------------------------------------- checks
def arm_footprint(kind, s, ang):
    """2D outline of receiver + arm + handle seen along n (body-plane u, y), conservative for arm-vs-arm checks"""
    A = ARM_TYPES[kind]
    shapes = [box(REC_R0, -REC / 2, REC_R1, REC / 2), box(A["stem"][0], -STEM / 2, A["stem"][1], STEM / 2)]
    if kind == "fly":
        shapes.append(Point(A["hand_r"], 0).buffer(16))
    else:
        f = A["fwd_r"]
        shapes += [box(f - STEM / 2, -STEM / 2, f + STEM / 2, STEM / 2), box(f - 16, -STEM / 2 - 62, f + 16, STEM / 2 + 62)]
    sh = unary_union(shapes)
    sh = sh if s == 1 else affinity.scale(sh, 1, -1, origin=(0, 0))
    return affinity.translate(affinity.rotate(sh, ang * s, origin=(0, 0)), U_HUB, s * Y_HUB)


def hand_point(kind, s, ang):
    r = ARM_TYPES[kind]["hand_r"]
    return np.array([U_HUB + r * math.cos(math.radians(ang)), s * (Y_HUB + r * math.sin(math.radians(ang)))])


def allowed_offsets(kind, mode="A", min_gap=40.0, arm_range=(-45.0, 195.0)):
    """index offsets for which the two arms never come closer than min_gap mm over the drum's whole range in this mode,
    and the arms stay inside arm_range (deg: 0 = along the body away from the pivot, 180 = toward the pivot)"""
    ok = []
    p0, p1 = sorted(MODES[mode])
    for k in range(-26, 26):
        off = 7.5 * k
        if p0 + off < arm_range[0] or p1 + off > arm_range[1]:
            continue
        g = min(arm_footprint(kind, 1, p + off).distance(arm_footprint(kind, -1, p + off))
                for p in np.linspace(p0, p1, 19))
        if g >= min_gap:
            ok.append(off)
    return ok


def checks():
    print("\n=== GEOMETRY CHECKS ===")
    for p in PARTS:
        hp = p.hole_polys()
        worst_web, worst_edge = 1e9, 1e9
        for i, a in enumerate(hp):
            worst_edge = min(worst_edge, p.outline.exterior.distance(a))
            for b in hp[i + 1:]:
                worst_web = min(worst_web, a.distance(b))
        print(f"{p.name:20s} qty {p.qty}  bbox {p.outline.bounds[2]-p.outline.bounds[0]:.0f} x "
              f"{p.outline.bounds[3]-p.outline.bounds[1]:.0f} mm  min web {worst_web:.1f}  min edge {worst_edge:.1f}"
              f"  (t = {p.t:.2f})  {p.mass():.2f} kg")
    # index: every offset in 7.5 deg steps lands one of the two plungers on a ring hole
    ring = np.arange(N_IDX) * 360.0 / N_IDX
    miss = [k * 7.5 for k in range(48)
            if not any(min(abs(((k * 7.5 + pl) - r + 180) % 360 - 180) for r in ring) < 0.01 for pl in (PIN_LOCAL, PIN_LOCAL + VERNIER))]
    print(f"index: 24 ring holes x 2 plungers -> every 7.5 deg offset reachable: {'OK' if not miss else miss}")
    # zero-point drum
    z, p = zero_axes()
    print(f"zero line at body angle {ZERO_DEG:.1f} deg (drum angle {Z_PSI:.0f}); cable meets the sheave {D_ZERO:.0f} mm from the hub")
    print(f"mode A: rest {PSI_OUT:.0f} -> {PSI_IN:.0f} deg; mode B: rest {PSI_B0:.0f} -> {PSI_B1:.0f} deg; "
          f"full lever beyond {GAMMA_PINCH:.1f} deg from zero (rest is {REST:.0f})")
    rc = roller_centres()
    Hh = np.array([U_HUB, Y_HUB]); Ss = np.array([U_SH, Y_SH])
    print(f"guide rollers at r {np.linalg.norm(rc[0]-Hh):.1f} from the hub; roller to cable on the drum "
          f"{np.linalg.norm(rc[0]-Hh) - ROLL_D/2 - RD - 2.4:.1f} mm; roller to sheave flange "
          f"{min(np.linalg.norm(c-Ss) for c in rc) - ROLL_D/2 - R_SH_FL:.1f} mm; rollers apart "
          f"{np.linalg.norm(rc[0]-rc[1]) - ROLL_D:.1f} mm (cable 4.8); axle clear of back flange "
          f"{np.linalg.norm(rc[0]-Hh) - 9.5 - R_BFL:.1f} mm")
    for m, (r0, r1) in MODES.items():
        lug = [LUG_LOCAL + a for a in (r0, r1)]
        pin = STOP_PIN_ANG[m]
        # lug sweep vs the roller axle spacers (1 in OD) and the sheave sleeves (3/4 in) in the back-flange layer
        lugp = box(LUG_R0, -LUG_W / 2, LUG_R1, LUG_W / 2).buffer(-3).buffer(3)
        obst = [Point(c[0] - U_HUB, c[1] - Y_HUB).buffer(12.7) for c in roller_centres()] + \
               [Point(U_SH - U_HUB, Y_SH - Y_HUB).buffer(9.5)]
        gap = min(affinity.rotate(lugp, LUG_LOCAL + a_, origin=(0, 0)).distance(o)
                  for a_ in np.linspace(r0, r1, 46) for o in obst)
        print(f"stop pin {m} at body angle {pin:.1f} (r {STOP_PIN_R}): lug rests {abs(pin - lug[0]):.1f} deg from it, "
              f"sweeps {lug[0]:.0f} -> {lug[1]:.0f} deg, {gap:.1f} mm clear of the roller axles / sheave sleeves; "
              f"lug engagement {LUG_R1 - (STOP_PIN_R - STOP_PIN_D/2):.1f} mm")
    other = {"A": "B", "B": "A"}
    for m, (r0, r1) in MODES.items():
        lo, hi = sorted((LUG_LOCAL + r0, LUG_LOCAL + r1))
        a_o = STOP_PIN_ANG[other[m]]
        hit = lo - _LUG_HALF < a_o < hi + _LUG_HALF
        print(f"   mode {m}: the empty hole {other[m]} is {'IN' if hit else 'out of'} the lug's sweep "
              f"({'leave the pin out of it' if hit else 'OK'})")
    # arms
    for kind, A in ARM_TYPES.items():
        for m in MODES:
            offs = allowed_offsets(kind, m)
            print(f"{A['label']}, mode {m}: hand {A['hand_r']:.0f} mm from the hub; usable offsets "
                  f"{offs[0]:+.1f} ... {offs[-1]:+.1f} deg" if offs else f"{A['label']}, mode {m}: no usable offset")
        o = ARM_OFF
        for p_ in (PSI_OUT, PSI_IN):
            d = np.linalg.norm(hand_point(kind, 1, p_ + o) - hand_point(kind, -1, p_ + o))
            print(f"   default offset {o:+.0f}: drum {p_:+.0f} -> arm {p_ + o:+.0f} deg, hand spacing {d:.0f} mm")
    # cable: stroke, tilt length change, leg clearances (body frame, 2D)
    from shapely.geometry import LineString
    wrap = math.radians(ROM) * RD
    print(f"cable per drum, rest -> end of range (either mode): {wrap:.0f} mm")
    print(f"drum anchor keyhole at {ANCHOR_LOCAL:.1f} deg from the drum reference")
    legs = []
    for th, ps in ((0, PSI_OUT), (90, PSI_OUT), (0, PSI_B0)):
        pts = cable_points(th, 1, ps)
        legs.append(sum(float(np.linalg.norm(pts[i + 1] - pts[i])) for i in range(len(pts) - 1)))
    print(f"   leg length at rest, mode A {legs[0]:.1f} mm, mode B {legs[2]:.1f} mm (must match: same cable, switch by the pin only)")
    print(f"each leg: {legs[0]:.0f} mm from the ball end to the equaliser (same at 90 deg: {legs[1]:.0f}). ONE cable, "
          f"ball end at both drums: {2 * legs[0] + math.pi * R_EQ:.0f} mm between the balls")
    print("bar end drop vs tilt (the retractor takes it up):")
    print("   " + "  ".join(f"{a:2d} deg: {R_PP*math.radians(a):4.0f} mm" for a in LOCK_ANGLES))
    obstacles = [Point(su, sy).buffer(SPINE_SLEEVE / 2) for su, sy in SPINE_STANDOFFS]
    worst = min(LineString([(U_SH, s * Y_LEG), (-20, s * Y_LEG)]).distance(o) - 2.4 for s in (1, -1) for o in obstacles)
    print(f"legs down the spine at y = +-{Y_LEG:.0f}: {worst:.1f} mm clear of the spine standoffs")
    gap_disc = math.hypot(U_HUB - U_SH, Y_HUB - Y_SH) - R_SH_FL - R_DISC
    gap_ears = EAR_INNER / 2 - (Y_LEG + PP_W / 2)
    print(f"neck slot for the pivot pulleys: |y| < {NECK_SLOT[2]:.1f} (bend starts at {Y_TAN:.1f}), to u = {NECK_SLOT[1]:.0f} "
          f"(pulley flange crosses the plate out to u = {math.sqrt(R_PP_FL**2 - N_BP0**2):.0f})")
    print(f"turning sheave flange to index disc edge: {gap_disc:.1f} mm; pivot pulley to ear: {gap_ears:.1f} mm; "
          f"spine to arms: {N_ARM - REC / 2 - (N_SPINE0 + T316):.1f} mm (along n)")
    print(f"pivot pulley pitch R {R_PP:.1f}, flange R {R_PP_FL:.1f}; turning sheave pitch R {R_SH:.0f}; keeper at "
          f"({KEEP_X:.1f}, {KEEP_Z:.1f})")
    ratio = RD / 2 / HAND_R
    print(f"hand force / pull on the equaliser = {ratio:.3f} ({ARM_TYPES[ARM_DEFAULT]['label']}, hand at {HAND_R:.0f} mm)")
    # loads at a 1.6 kN leg (about 60 kg of plates on the 4:1 tackle, lifting)
    leg = 1600.0
    F_pin = leg * RD / R_IDX
    print(f"\nindex plunger at a {leg:.0f} N leg: {F_pin:.0f} N -> {F_pin/(math.pi/4*12.7**2):.0f} MPa shear (1/2 in pin), "
          f"{F_pin/(12.7*T):.0f} MPa bearing in the disc")
    M_hub = leg * (CABLE_N - N_BP0 - T) / 1000 + leg * RD / HAND_R * (N_ARM - N_BP0 - T) / 1000
    W_hub = math.pi * (25.4 ** 4 - 19.3 ** 4) / (32 * 25.4) + math.pi * 19.05 ** 3 / 32
    print(f"hub stub at the back plate: {M_hub:.0f} N-m -> {M_hub*1000/W_hub:.0f} MPa in tube + bolt")
    F_roll = 2 * leg * math.sin(math.radians(45))
    lev = (N_CORE0 + 0.6 + ROLL_W / 2) - (N_BP0 + T)
    print(f"guide roller at a {leg:.0f} N leg: {F_roll:.0f} N, {lev:.0f} mm from the plate -> {F_roll*lev/(math.pi*19.05**3/32):.0f} MPa "
          f"in the 3/4 in solid standoff")
    F_stop = leg * RD / STOP_PIN_R
    lev_s = N_BFL0 + T316 / 2 - (N_BP0 + T)
    print(f"stop pin under a {leg:.0f} N leg (weight lowered onto the stop): {F_stop:.0f} N, {lev_s:.1f} mm from the plate -> "
          f"{F_stop*lev_s/(math.pi*STOP_PIN_D**3/32):.0f} MPa bending, {F_stop/(STOP_PIN_D*T316):.0f} MPa bearing on the lug")
    mass = sum(p.mass() * p.qty for p in PARTS)
    print(f"total plate weight ~{mass:.1f} kg (excl. hardware and tubes)")
    print(f"bend: flat half-width {Y_TIP:.1f}, bend lines at +-{Y_TAN+BA/2:.1f}, pivot hole at +-{Y_PIV_FLAT:.1f} (K={K})")
    print(f"hub stack along n: back plate {N_BP0:.1f}, back flange {N_BFL0:.1f}, core {N_CORE0:.1f}, disc {N_DISC0:.1f}, "
          f"paddle {N_PAD0:.1f}, arm centre {N_ARM:.1f}; fixed axle tube {AXLE_TUBE:.1f} mm")

# ----------------------------------------------------------------------------- previews
def flat_preview():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    fig, axes = plt.subplots(3, 4, figsize=(24, 16))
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


def render(theta, fname, psi=(PSI_OUT, PSI_OUT), elev=22, azim=-58, zoom=0.8, arm=ARM_DEFAULT, off=ARM_OFF, title=None,
           focus=None, ghost=()):
    """focus = (world point, half size in mm) for a close-up; ghost = name prefixes drawn see-through"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    parts = build_assembly(theta, psi[0], psi[1], arm=arm, off=off) + cartridge(theta, psi[0], psi[1])
    # one finish for everything (raw steel); pins, knobs, grips and cable stay dark. Rack upright: visual only
    parts = [(nm, wp, DARK if max(c) < 0.3 else (0.55, 0.57, 0.6) if nm.startswith("ret_strap") else STEEL)
             for nm, wp, c in parts]
    rack = cq.Workplane("XY").box(UP, UP, 1300, centered=(True, True, False)).translate((0, 0, -700))
    parts.append(("rack", rack, (0.86, 0.86, 0.84)))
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
            sh = 0.35 + 0.65 * np.abs(nrm @ light) ** 1.4
            cols = np.clip(np.outer(sh, col), 0, 1)
            al = 0.2 if ghost and name.startswith(tuple(ghost)) else 1.0
            FS.append(F)
            CS.append(np.c_[cols, np.full(len(cols), al)])
            allv.append(V)
    ax.add_collection3d(Poly3DCollection(np.concatenate(FS), facecolors=np.concatenate(CS), edgecolors="none"))
    A = np.vstack(allv)
    mid = (A.min(0) + A.max(0)) / 2
    rad = (A.max(0) - A.min(0)).max() / 2 * zoom
    if focus is not None:
        mid, rad = np.asarray(focus[0], float), focus[1]
    ax.set_xlim(mid[0] - rad, mid[0] + rad)
    ax.set_ylim(mid[1] - rad, mid[1] + rad)
    ax.set_zlim(mid[2] - rad, mid[2] + rad)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title or f"Body tilt {theta:.0f} deg  (0 = horizontal, 90 = vertical)")
    fig.savefig(os.path.join(PRE, fname), dpi=110, bbox_inches="tight")
    plt.close(fig)


def cartridge(theta, psi_r=PSI_OUT, psi_l=PSI_OUT):
    """retractor cartridge solids (balance bar, reel, ratchet) at their rest position for this tilt / arm angle"""
    import build_retractor as rt
    return rt.solids(theta, psi_r, psi_l)


def export_step(theta, fname, arm=ARM_DEFAULT):
    asm = cq.Assembly(name=f"multifly_theta{theta}")
    for name, wp, col in build_assembly(theta, arm=arm) + cartridge(theta):
        asm.add(wp, name=name, color=cq.Color(*col))
    asm.save(os.path.join(CAD, fname))


if __name__ == "__main__":
    for p in PARTS:
        print("wrote", write_dxf(p))
    checks()
    flat_preview()
    export_step(0, "multifly_assembly_tilt0_horizontal.step")
    export_step(90, "multifly_assembly_tilt90_vertical.step")
    export_step(90, "multifly_assembly_tilt90_forward_arms.step", arm="deck")
    render(0, "render_tilt0.png", zoom=0.62, title="Tilt 0 (flat fly), straight fly arms")
    render(45, "render_tilt45.png", psi=(30, 30), zoom=0.62, title="Tilt 45, straight fly arms, half closed")
    render(90, "render_tilt90.png", azim=-40, zoom=0.62, title="Tilt 90 (vertical), straight fly arms")
    render(90, "render_tilt90_forward_arms.png", azim=-35, elev=15, zoom=0.62, arm="deck",
           title="Tilt 90, forward arms (pec deck / press fly)")
    render(90, "render_tilt90_modeB_pulldown.png", psi=(PSI_B0, PSI_B0), off=-97.5, azim=-30, elev=12, zoom=0.62,
           title="Tilt 90, pins in hole B: arms work going DOWN (pulldown), start position")
    P9, u9, n9, y9 = body_frame(90)
    render(90, "render_drum_closeup.png", azim=-15, elev=10, focus=(to_world(P9, u9, n9, y9, U_HUB - 70, Y_HUB - 40, 60), 150),
           ghost=("drum_disc", "arm_", "hub_washer", "hub_nut", "pin_", "spine", "handle", "body", "carriage", "ret_"),
           title="Zero-point drum, right side, tilt 90, at rest on stop pin A (disc, arm, spine cover and back plate see-through)")
    render(90, "render_carriage_closeup.png", azim=-60, elev=14, focus=(np.array([0.0, -20.0, -80.0]), 190),
           ghost=("carriage_plate", "body", "arm_", "drum_", "handle", "pin_", "hub_", "spine", "sheave", "guide_", "stop_",
                  "pp_", "pivot", "keeper", "lock_pin", "ret_"),
           title="Carriage (v1.6b): 3 rollers on the upright faces, staple joining both hitch pins (plates see-through)")
    print("done")
