"""
CABLE SYSTEM for the Multifly-style attachment: plate trolley on the neighbouring upright, over the top of the rack,
down into a 4:1 block-and-tackle above the attachment, then a 1 in strap down to the RETRACTOR CARTRIDGE that rides on
the Multifly's own upright, just above its carriage (v1.4).

  trolley (plates) -> pulley A (top of trolley upright) -> across, above the pull-up bar -> top block U (top of the
  Multifly upright, double sheave + becket) <-> bottom block D (double sheave + becket) = 4:1 -> strap -> cartridge
  (spring reel + ratchet) -> equaliser pulley -> one cable, two legs -> pivot pulleys -> spine -> turning sheaves -> drums

The cartridge (scripts/build_retractor.py) winds up any slack with a spring and locks with a ratchet, so the cable length
never has to be set by hand: tilt, carriage height and arm start position can change freely. Block D always rests at the
same height (D_BELOW_U under block U); only the strap length changes.

Run:  .venv/bin/python scripts/build_cable_system.py
Out:  cnc_files/cable_*.dxf   cad/rack_cable_system.step   previews/rack_*.png   cable_system_report.md

World frame: floor z = 0, X away from the rack, Y lateral. Multifly upright centred at y = 0, trolley upright at
y = -RACK_CC. Everything that depends on your rack is in the RACK block below: measure and change it.
"""
import math
import os
import sys

import numpy as np
import cadquery as cq
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_multifly as bm
import build_retractor as rt
from build_multifly import T, T316, UP, Part, circ, rrect, plane, extrude_part, cyl, write_dxf

# ----------------------------------------------------------------------------- RACK (measure yours!)
UPRIGHT_H = 2286.0          # 90 in uprights
RACK_CC = 1168.0            # upright centre to centre, left-right (46 in)
TOP_PIN = 50.0              # first usable 5/8 hole below the top of the upright (centre)
PIN_PITCH = 50.8            # 2 in hole pitch
BAR_Z = UPRIGHT_H - 30      # pull-up bar centre height (render + clearance check only)
BAR_D = 32.0
H_PIV = 1150.0              # Multifly pivot height above the floor for the renders (any 2 in step works)

# ----------------------------------------------------------------------------- system
N = 4                       # tackle ratio: block D force = N x trolley line tension; trolley moves N x
ETA_SHEAVE = 0.97           # efficiency per sheave (bushed / ball-bearing gym pulleys: 0.95-0.98)
SHEAVES = 7                 # trolley -> A, U x2, D x2, pivot pulley, turning sheave (the equaliser only turns on one-arm reps)
R_BLOCK = 32.0              # pitch radius of 3 in blocks
HANG_Z = 60.0               # hang tube above the top of the upright
BLOCK_DROP = 70.0           # hang tube to block sheave centre (eye + quick link)
DZ = H_PIV - bm.Z_P         # Multifly frame -> floor frame
D_BELOW_U = 165.0           # block D rests this far below block U (sheave centres) when the trolley is down
STRAP_MIN = 60.0            # shortest free strap between the reel and D's becket (quick link + loop)
Z_TROLLEY_REST = 150.0      # trolley bottom stop (lowest pin): fixed once, never moved
D_X = rt.X_STRAP            # blocks U, D and the strap hang in the cartridge's strap / bar plane
M_BLOCK_D = 1.0             # bought double block + quick link (kg)

# ----------------------------------------------------------------------------- trolley (sits on its own upright)
# v1.4: 3/16 in plate, 280 mm tall (was 1/4 in, 360), windowed flanges, thin-wall horn: 8.5 kg U plate -> ~3 kg
T_TR = T316
OSSB_TR = bm.BEND_R_316 + T_TR                # SendCutSend 3/16 in: inside radius 0.125 in, K 0.36
BA_TR = math.pi / 2 * (bm.BEND_R_316 + bm.K * T_TR)
R_ROLL, W_ROLL = 26.0, 24.0                 # 52 mm skate wheels on 608 bearings, M8 axle
TR_IN = UP / 2 + 1.5                        # flange inner face (side clearance to the upright)
TR_OUT = TR_IN + T_TR
X_RF = UP / 2 + R_ROLL                      # front roller axles (roll on the plain front face)
X_RB = -X_RF                                # back roller axles (roll on the plain back face)
X_WEB_IN = X_RF + R_ROLL + 6.0
X_WEB_OUT = X_WEB_IN + T_TR
X_BACK = X_RB - R_ROLL - 12.0
TR_H = 280.0
Z_ROLL = 84.0
CABLE_EYE = (70.0, Z_ROLL + 38.0)           # 1/2 in cross bolt the cable shackles to (trolley frame x, z)
HORN_OD, HORN_WALL, HORN_L = 47.6, 3.05, 250.0   # 1-7/8 x 0.120 in tube: takes 2 in Olympic plates
Z_TR = 520.0                                # trolley centre height for the render

# flat pattern of the bent U
W_OUT = 2 * TR_OUT
H_FL = X_WEB_OUT - X_BACK
S_TAN = W_OUT / 2 - OSSB_TR
S_BEND_END = S_TAN + BA_TR
S_TIP = S_BEND_END + (H_FL - OSSB_TR)


def s_flat(x):
    """flat-pattern position of a flange feature at world x"""
    return S_BEND_END + (X_WEB_OUT - x) - OSSB_TR


def trolley_u_plate():
    outline = rrect(-S_TIP, -TR_H / 2, S_TIP, TR_H / 2, 10)
    holes = [circ(0, 0, bm.HOLE_BOLT34)]                                     # horn clamp rod
    for sg in (1, -1):
        for x in (X_RF, X_RB):
            for z in (Z_ROLL, -Z_ROLL):
                holes.append(circ(sg * s_flat(x), z, 8.5))                      # roller axles (M8)
        holes.append(circ(sg * s_flat(CABLE_EYE[0]), CABLE_EYE[1], bm.HOLE_BOLT12))
        # lightening window in each flange, between the front and back rollers (beside the upright)
        holes.append(("p", rrect(min(sg * s_flat(X_RF - 34), sg * s_flat(X_RB + 34)), -Z_ROLL + 22,
                                 max(sg * s_flat(X_RF - 34), sg * s_flat(X_RB + 34)), Z_ROLL - 22, 10)))
    bends = [((sg * (S_TAN + BA_TR / 2), -TR_H / 2), (sg * (S_TAN + BA_TR / 2), TR_H / 2)) for sg in (1, -1)]
    return Part("cable_trolley_u_plate", 1, outline, holes, bends, t=T_TR,
                note="Bent U around the upright: 2 x 90 deg bends, flanges point back. Web carries the plate horn.")


def trolley_backing_plate():
    return Part("cable_trolley_backing_plate", 1, rrect(-40, -40, 40, 40, 6), [circ(0, 0, bm.HOLE_BOLT34)], t=T,
                note="Inside the web behind the horn: spreads the clamp load.")


def horn_end_disc():
    return Part("cable_horn_end_disc", 1, Point(0, 0).buffer(38, resolution=48), [circ(0, 0, bm.HOLE_BOLT34)],
                note="Outer end of the plate horn; a spring collar keeps the plates on.")


# ----------------------------------------------------------------------------- top bracket (x2: trolley upright + Multifly upright)
def top_bracket_plate():
    body = rrect(-UP / 2, -TOP_PIN - PIN_PITCH * 2 - 24, UP / 2 + 6, 50, 10)
    arm = rrect(-UP / 2, HANG_Z - 18, D_X + 20, HANG_Z + 38, 15)
    gusset = Polygon([(UP / 2, 50), (UP / 2, -10), (D_X - 4, HANG_Z - 18), (D_X - 4, 50)])
    outline = unary_union([body, arm, gusset]).buffer(-4).buffer(4)
    holes = [circ(0, -TOP_PIN, bm.HOLE_PIN), circ(0, -TOP_PIN - 2 * PIN_PITCH, bm.HOLE_PIN),   # 2 hitch pins, 4 in apart
             circ(0, 14.0, bm.HOLE_BOLT12),                                                  # spacer above the upright top
             circ(D_X, HANG_Z, bm.HOLE_BOLT12)]                                              # hang tube for the blocks
    holes.append(("p", rrect(-UP / 2 + 18, -TOP_PIN - 2 * PIN_PITCH + 22, UP / 2 - 12, -TOP_PIN - 22, 8)))   # window
    return Part("cable_top_bracket_plate", 4, outline, holes, t=T316,
                note="Two per bracket, straddle the top of an upright (same 78 mm gap as the carriage). "
                     "x = 0 is the upright centre, z = 0 its top.")


CABLE_PARTS = [trolley_u_plate(), trolley_backing_plate(), horn_end_disc(), top_bracket_plate()]


# ----------------------------------------------------------------------------- numbers
def trolley_mass():
    m_u = trolley_u_plate().mass()
    m_horn = math.pi / 4 * (HORN_OD ** 2 - (HORN_OD - 2 * HORN_WALL) ** 2) * HORN_L * 7.85e-6
    m_misc = 0.6 + trolley_backing_plate().mass() + horn_end_disc().mass() + 0.25 + 4 * 0.06   # rod, plates, collar, rollers
    return m_u + m_horn + m_misc


def pivot_range():
    """lowest / highest Multifly pivot height (floor frame) the strap storage covers, for this rack"""
    zU = UPRIGHT_H + HANG_Z - BLOCK_DROP
    z_link = zU - D_BELOW_U - R_BLOCK - 14                       # bottom of D's quick link
    stored = rt.numbers(1.0)["stored"]
    top = z_link - STRAP_MIN - rt.ZR - bm.H_BAR                  # strap fully wound, tilt 0
    low = z_link - STRAP_MIN - stored - rt.ZR - bm.H_BAR + bm.R_PP * math.pi / 2   # strap all out, tilt 90
    return low, top, stored


def spring_numbers(m_tr):
    nr = rt.numbers(1.0)
    M_min = nr["M_pre"]                                          # strap all in (largest reel radius, least wound)
    M_max = 1.35 * M_min                                         # long, low-rate spring: +35 % with the strap all out
    F_max = M_max / (rt.R_CORE / 1000)
    hold = N * m_tr * 9.81 * ETA_SHEAVE ** 5                     # what the empty trolley holds against (friction helps it)
    return dict(F_min=nr["F_need"], M_min=M_min, M_max=M_max, F_max=F_max, hold=hold,
                ok=hold > F_max + M_BLOCK_D * 9.81)


def report():
    L = []
    p = L.append
    m_tr = trolley_mass()
    eta = ETA_SHEAVE ** SHEAVES
    base = bm.RD / 2 / bm.HAND_R                             # hand force / pull on the bar (legs vertical, no friction)
    up_ratio, down_ratio = N * base / eta, N * base * eta     # lifting: you also overcome friction; lowering: friction helps you
    stroke = math.radians(bm.ROM) * bm.RD
    m_c = rt.cartridge_mass()
    m_net = m_tr - (m_c + M_BLOCK_D) / N      # cartridge + block D hang on the legs: they act like -W/N on the trolley
    p("# Cable system report (generated by scripts/build_cable_system.py)\n")
    p(f"Ratio N = {N}:1 at the tackle, {SHEAVES} sheaves at {ETA_SHEAVE:.2f} each -> efficiency {eta:.2f}. "
      "With both arms working the equaliser pulley does not turn, so it adds no friction.\n")
    deck_r = bm.ARM_TYPES["deck"]["hand_r"]
    p(f"## Force at each hand (straight fly arm, handle {bm.HAND_R:.0f} mm from the hub)\n")
    p(f"The forward arm has its handle {deck_r:.0f} mm from the hub: multiply every hand figure below by "
      f"{bm.HAND_R / deck_r:.2f}.\n")
    p(f"- Per kg on the trolley: **{up_ratio:.2f} kg** at each hand while lifting, {down_ratio:.2f} kg while lowering.")
    p(f"- Empty trolley weighs about {m_tr:.1f} kg. The cartridge ({m_c:.1f} kg) and block D ({M_BLOCK_D:.0f} kg) hang on the "
      f"legs and take about {(m_c + M_BLOCK_D) / N * up_ratio:.1f} kg off each hand, so the lightest setting is about "
      f"**{m_net*up_ratio:.1f} kg at each hand**.\n")
    p("| Plates on the trolley | Total moving | Each hand, lifting | Each hand, lowering |")
    p("|---|---|---|---|")
    for kg in (0, 5, 10, 20, 30, 40, 50, 60):
        W = kg + m_net
        p(f"| {kg} kg | {kg + m_tr:.0f} kg | {W*up_ratio:.1f} kg | {W*down_ratio:.1f} kg |")
    p("\n## Travel\n")
    p(f"- Both arms open to closed: each drum winds {stroke:.0f} mm, the cartridge and block D are pulled down {stroke:.0f} mm "
      f"(the cartridge slides down the upright face), the trolley rises **{N*stroke:.0f} mm**. One arm only: the bar tips, "
      f"the cartridge moves {stroke/2:.0f} mm, the trolley {N*stroke/2:.0f} mm.")
    p(f"- Full drum range {bm.ROM:.0f} deg: hands move up to {math.radians(bm.ROM)*bm.HAND_R:.0f} mm of arc on the fly arm "
      f"({math.radians(bm.ROM)*deck_r:.0f} mm on the forward arm). Most sets use less: start angle is set at the index disc.\n")
    # ---- retractor
    low, top, stored = pivot_range()
    sp = spring_numbers(m_tr)
    p("## Retractor cartridge (no cable-length setting, ever)\n")
    p(f"The cartridge rides on the Multifly upright's front face, {bm.H_BAR:.0f} mm above the body pivot (tilt 0, arms open), "
      "on two UHMW pads. The cable comes up from the two pivot pulleys and runs over its floating equaliser pulley; a 1 in strap "
      "from its reel goes up to block D.")
    fleet = math.degrees(math.atan((bm.R_EQ - bm.Y_LEG) / (bm.H_BAR - bm.R_PP)))
    p(f"- **Equaliser pulley**: each arm always gets half the load; one arm alone just runs the cable over it. The legs leave "
      f"the pivot pulleys {2*bm.Y_LEG:.0f} mm apart and reach its sides {2*bm.R_EQ:.0f} mm apart: about {fleet:.0f} deg of fleet "
      "angle at the pivot pulleys.")
    p("- **Spring winds in** whenever anything goes slack: arms opened further than last time, carriage moved up, a different")
    p("  user or start position. So every rep starts loaded, wherever your arms start.")
    p("- **Ratchet locks pay-out**, so closing the arms lifts the trolley at once. Two pawls half a tooth apart: worst-case slack")
    p(f"  before it catches is {rt.numbers(1)['back_strap']:.1f} mm of strap = {rt.numbers(1)['back_arm']:.1f} deg of arm "
      f"({rt.numbers(1)['back_arm1']:.1f} deg with one arm).")
    p("- **Release cord**: pull it only when the system needs MORE cable (carriage moved down, body tilted further up). The")
    p("  pawls are self-engaging, so the cord cannot release a lifted weight. If you forget, the trolley just lifts a bit.")
    p(f"- Trolley always rests on a fixed bottom stop ({Z_TROLLEY_REST:.0f} mm, set once). Block D always rests "
      f"{D_BELOW_U:.0f} mm under block U.")
    p(f"- Strap storage: {stored:.0f} mm on {rt.TURNS} turns. With your rack's numbers (RACK block at the top of the script) "
      f"the pivot can sit anywhere from **{max(low, 0):.0f} to {top:.0f} mm above the floor**, at any tilt.")
    p(f"- **Spring must lift the cartridge** (that is how it takes up slack): cartridge {m_c:.1f} kg -> at least "
      f"**{sp['F_min']:.0f} N** at the strap with the strap all in = {sp['M_min']:.1f} N-m. Use a long, low-rate flat spiral "
      f"(power) spring, preloaded: {sp['M_min']:.1f} N-m with the strap all in, no more than {sp['M_max']:.1f} N-m with it all "
      f"out (= {sp['F_max']:.0f} N at the empty reel). Pocket 110 mm x 12.7 mm.")
    p(f"- And the spring must NOT lift the empty trolley off its stop: the empty trolley holds {sp['hold']:.0f} N at the strap "
      f"against at most {sp['F_max'] + M_BLOCK_D*9.81:.0f} N (spring + block D): "
      f"{'OK' if sp['ok'] else 'TOO CLOSE: add a fixed 2.5 kg plate to the trolley'}.")
    p("- The spring never adds to what you feel: during a rep the ratchet is locked and the strap carries the weight.\n")
    # loads at W = 60 kg plates
    W = (60 + m_tr) * 9.81
    t = W / eta                       # worst case: lifting, friction adds to line tension near the trolley side
    U = math.hypot(N * t, t)
    A = math.sqrt(2) * t
    pin_couple = U * (D_X / 1000) / (2 * PIN_PITCH / 1000)
    roll = W * ((X_WEB_OUT + HORN_L / 2) - CABLE_EYE[0]) / (2 * Z_ROLL)
    nr = rt.numbers(N * t)
    leg = N * t / 2
    p("## Loads at 60 kg of plates (static, no shock factor)\n")
    p(f"- Line tension ~{t:.0f} N; block D / strap ~{N*t:.0f} N; each drum leg ~{leg:.0f} N (cartridge weight ignored: safe side).")
    p(f"- Top bracket on the Multifly upright: {U:.0f} N at the hang tube -> {pin_couple:.0f} N on each top hitch pin "
      f"({pin_couple/(15.9*3.0):.0f} MPa bearing in an 11 ga wall, {pin_couple/(2*15.9*T316):.0f} MPa in the two 3/16 in plates).")
    p(f"- Top bracket on the trolley upright: {A:.0f} N at 45 deg.")
    p(f"- Bracket arm bending (2 x 3/16 in plates, 56 mm deep): {U*D_X/(2*T316*56**2/6):.0f} MPa (A36 yield 250).")
    p(f"- Trolley rollers: about {roll:.0f} N on the loaded pair (top front + bottom back); 608 bearings are rated ~1300 N "
      "static each.")
    W_horn = math.pi * (HORN_OD ** 4 - (HORN_OD - 2 * HORN_WALL) ** 4) / (32 * HORN_OD)
    p(f"- Plate horn (1-7/8 x 0.120 in tube), 60 kg at mid-length, x2 for dropping the plates on: "
      f"{2*60*9.81*HORN_L/2/W_horn:.0f} MPa.")
    span = bm.GAP_C + T                                   # carriage plate to carriage plate (centres)
    a_ = span / 2 - bm.Y_LEG                              # support to each pivot pulley
    F_pp = math.sqrt(2) * leg                             # leg in along the body, out upward: up to sqrt(2) x leg
    M_ax = F_pp * a_ / 1000
    W_ax = math.pi * 19.05 ** 3 / 32 + math.pi * (25.4 ** 4 - 19.3 ** 4) / (32 * 25.4)
    p(f"- Pivot axle (pulleys between the ears, {span:.0f} mm span): {M_ax:.0f} N-m -> {M_ax*1000/W_ax:.0f} MPa in the 3/4 in "
      "bolt + 1 in tube (v1.4 needed outboard plates; the short span does not).")
    F_sh = math.sqrt(2) * leg
    p(f"- Turning sheave axle (1/2 in bolt, back plate + spine cover): {F_sh:.0f} N -> "
      f"{F_sh*12/(math.pi*12.7**3/32):.0f} MPa if the spine cover were left off (12 mm lever).")
    M_body = 2 * leg * bm.CABLE_N / 1000
    F_lock = M_body / (bm.R_LOCK / 1000)
    p(f"- Body moment about the pivot from the legs: {M_body:.0f} N-m -> lock pin {F_lock:.0f} N "
      f"({F_lock/(2*math.pi*7.94**2):.0f} MPa double shear, {F_lock/(2*15.9*T):.0f} MPa bearing in the ears).")
    F_stop = leg * bm.RD / bm.STOP_PIN_R
    lev = bm.N_BFL0 + bm.T316 / 2 - (bm.N_BP0 + bm.T)
    p(f"- Pop-pin drum stop (holds the rest preload): ~{F_stop:.0f} N on the 1/2 in pin, {lev:.0f} mm out from the back plate: "
      f"{F_stop*lev/(math.pi*12.7**3/32):.0f} MPa bending in the pin (use a hardened pin).")
    F_roll = 2 * leg * math.sin(math.radians(45))
    p(f"- Guide roller (cable bends ~90 deg round it): ~{F_roll:.0f} N on its 3/4 in standoff.")
    F_pin = leg * bm.RD / bm.R_IDX
    p(f"- Index plunger (1/2 in pin in the disc ring): {F_pin:.0f} N -> {F_pin/(math.pi/4*12.7**2):.0f} MPa shear, "
      f"{F_pin/(12.7*T):.0f} MPa bearing in the disc.")
    p(f"- Equaliser axle (3/4 in tube + 1/2 in bolt): {nr['bar_MPa']:.0f} MPa.")
    p(f"- Cartridge at {N*t:.0f} N on the strap: reel torque {nr['torque']:.0f} N-m, {nr['tooth']:.0f} N on the engaged pawl "
      f"({nr['tooth_bear']:.0f} MPa bearing on one 1/4 in tooth layer); pawl tube {nr['pawl_MPa']:.0f} MPa; reel tube "
      f"{nr['reel_MPa']:.0f} MPa. Strap: 1 in polyester webbing, at least 2000 kg break ({N*t/9.81:.0f} kg x 5 safety).")
    hand = W * up_ratio
    Z_tube = (bm.STEM ** 4 - (bm.STEM - 2 * bm.WALL) ** 4) / (6 * bm.STEM)
    p(f"- Arm tube (1-1/4 in square, 11 ga) at {hand/9.81:.0f} kg on the handle, at the receiver mouth: "
      f"{hand*(bm.HAND_R - bm.REC_R1)/Z_tube:.0f} MPa (tube yield ~ 315).\n")
    # clearances in the bracket plane
    br = top_bracket_plate().outline
    fall_z = HANG_Z - BLOCK_DROP + R_BLOCK
    p("## Clearances checked\n")
    p(f"- Cable from block U to pulley A runs at {fall_z:.0f} mm above the upright tops; "
      f"{br.distance(Point(D_X, fall_z)) - 2.4:.0f} mm clear of the bracket plates; "
      f"{fall_z + UPRIGHT_H - (BAR_Z + BAR_D/2) - 2.4:.0f} mm above the assumed pull-up bar top.")
    p(f"- Tackle lines hang in front of the bracket body: {D_X - 8 - 2.4 - (UP / 2 + 6):.0f} mm clear.")
    p(f"- Trolley flanges clear the upright sides by {TR_IN - UP/2:.1f} mm; rollers touch only the front and back faces "
      "(the holes are side to side).")
    txt = "\n".join(L) + "\n"
    open(os.path.join(bm.ROOT, "cable_system_report.md"), "w").write(txt)
    print(txt)
    return m_tr


# ----------------------------------------------------------------------------- 3D scene
def seg(a, b, d=4.8):
    a, b = np.array(a, float), np.array(b, float)
    return cyl(a, b - a, d, float(np.linalg.norm(b - a)))


def scene(theta=0.0, psi=bm.PSI_OUT, plates=2, check=False):
    out = []
    grey, steel, dark, blue = (0.45, 0.47, 0.5), (0.75, 0.75, 0.78), (0.1, 0.1, 0.12), (0.2, 0.35, 0.6)
    # Multifly (its own legs included) + the retractor cartridge on its upright, lifted to the floor frame
    for name, wp, col in bm.build_assembly(theta, psi, psi, cables=True):
        out.append((f"mf_{name}", wp.translate((0, 0, DZ)), col))
    for name, wp, col in rt.solids(theta, psi, psi):
        out.append((name, wp.translate((0, 0, DZ)), col))
    drop = math.radians(bm.wound_deg(psi)) * bm.RD      # arms working (either mode) pull the cartridge and block D down
    z_tr = Z_TR + N * drop
    # rack: two front uprights + pull-up bar
    for yc in (0.0, -RACK_CC):
        if check:
            out.append((f"upright_{yc:.0f}", cq.Workplane("XY").box(UP, UP, UPRIGHT_H, centered=(True, True, False))
                        .translate((0, yc, 0)), (0.55, 0.15, 0.15)))
        else:   # short segments so the painter's-algorithm renderer sorts faces correctly
            nseg = 48
            for k in range(nseg):
                h = UPRIGHT_H / nseg
                out.append((f"upright_{yc:.0f}_{k}", cq.Workplane("XY").box(UP, UP, h, centered=(True, True, False))
                            .translate((0, yc, k * h)), (0.55, 0.15, 0.15)))
    out.append(("pullup_bar", seg((0, -RACK_CC + UP / 2, BAR_Z), (0, -UP / 2, BAR_Z), BAR_D), (0.3, 0.3, 0.32)))
    # top brackets
    bp = top_bracket_plate()
    for yc, tag in ((0.0, "B"), (-RACK_CC, "A")):
        for s in (1, -1):
            y0 = yc + (bm.GAP_C / 2 + T if s == 1 else -bm.GAP_C / 2)
            pl = plane((0, y0, UPRIGHT_H), (1, 0, 0), (0, -1, 0))
            out.append((f"bracket_{tag}_{s}", extrude_part(bp, pl), grey))
        out.append((f"hang_tube_{tag}", seg((D_X, yc - bm.GAP_C / 2, UPRIGHT_H + HANG_Z),
                                            (D_X, yc + bm.GAP_C / 2, UPRIGHT_H + HANG_Z), 19.05), steel))
    # blocks (schematic)
    zU = UPRIGHT_H + HANG_Z - BLOCK_DROP
    zD = zU - D_BELOW_U - drop
    sx = rt.strap_exit(theta, psi, psi) + np.array([0, 0, DZ])
    strap = cq.Workplane("XY").box(rt.STRAP_W, rt.STRAP_T, zD - R_BLOCK - 14 - sx[2], centered=(True, True, False)) \
        .translate((sx[0], sx[1] + rt.STRAP_T / 2, sx[2]))
    out.append(("strap", strap, (0.12, 0.22, 0.6)))
    X = np.array([1.0, 0, 0])
    for nm, (x, y, z), w in (("block_U", (D_X, 0, zU), 30), ("block_D", (D_X, 0, zD), 30),
                             ("block_A", (D_X, -RACK_CC, zU), 16)):
        out.append((nm, cyl(np.array([x, y, z]) - X * w / 2, X, 2 * R_BLOCK + 12, w), dark))
    out.append(("link_D", seg((D_X, 0, zD - R_BLOCK - 14), (D_X, 0, zD - R_BLOCK - 4), 8), steel))
    # tackle: 4 parts between U and D
    for dx in (-8.0, 8.0):
        for dy in (-R_BLOCK, R_BLOCK):
            out.append((f"tackle_{dx}_{dy}", seg((D_X + dx, dy, zD), (D_X + dx, dy, zU)), (0.05, 0.05, 0.05)))
    # fall: U -> A, A -> trolley
    zF = zU + R_BLOCK
    out.append(("fall", seg((D_X, 0, zF), (D_X, -RACK_CC, zF)), (0.05, 0.05, 0.05)))
    eye = np.array([CABLE_EYE[0], -RACK_CC, z_tr + CABLE_EYE[1]])
    out.append(("trolley_line", seg((D_X, -RACK_CC - R_BLOCK, zU), eye), (0.05, 0.05, 0.05)))
    # trolley: U plate (web + windowed flanges), rollers, horn, plates
    yc = -RACK_CC
    web = cq.Workplane("XY").box(T_TR, W_OUT, TR_H).translate((X_WEB_IN + T_TR / 2, yc, z_tr))
    out.append(("trolley_web", web, blue))
    xw0, xw1 = X_RB + 34, X_RF - 34
    for s in (1, -1):
        fl = cq.Workplane("XY").box(H_FL, T_TR, TR_H).translate(((X_WEB_OUT + X_BACK) / 2, yc + s * (TR_IN + T_TR / 2), z_tr))
        win = cq.Workplane("XY").box(xw1 - xw0, T_TR + 2, 2 * Z_ROLL - 44).translate(((xw0 + xw1) / 2, yc + s * (TR_IN + T_TR / 2), z_tr))
        out.append((f"trolley_flange_{s}", fl.cut(win), blue))
    Y = np.array([0, 1.0, 0])
    for x in (X_RF, X_RB):
        for z in (Z_ROLL, -Z_ROLL):
            out.append((f"roller_{x:.0f}_{z:.0f}", cyl(np.array([x, yc, z_tr + z]) - Y * W_ROLL / 2, Y, 2 * R_ROLL, W_ROLL),
                        (0.95, 0.75, 0.1)))
            out.append((f"axle_{x:.0f}_{z:.0f}", seg((x, yc - TR_OUT - 4, z_tr + z), (x, yc + TR_OUT + 4, z_tr + z), 8), dark))
    out.append(("eye_bolt", seg((CABLE_EYE[0], yc - TR_OUT - 4, z_tr + CABLE_EYE[1]),
                                (CABLE_EYE[0], yc + TR_OUT + 4, z_tr + CABLE_EYE[1]), 12.7), dark))
    out.append(("horn", cyl(np.array([X_WEB_OUT, yc, z_tr]), X, HORN_OD, HORN_L), steel))
    out.append(("horn_disc", cyl(np.array([X_WEB_OUT + HORN_L, yc, z_tr]), X, 76, T), grey))
    for k in range(plates):
        out.append((f"plate_{k}", cyl(np.array([X_WEB_OUT + 8 + k * 38, yc, z_tr]), X, 330, 35), (0.15, 0.15, 0.17)))
    # trolley rest pin
    out.append(("rest_pin", seg((0, yc - 70, Z_TR - TR_H / 2 - 9), (0, yc + 70, Z_TR - TR_H / 2 - 9), 15.875), dark))
    return out


def render_scene(parts, fname, center, rad, elev=18, azim=-62, title=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(11, 11))
    ax = fig.add_subplot(111, projection="3d")
    light = np.array([0.4, -0.5, 0.8])
    light /= np.linalg.norm(light)
    FS, CS = [], []
    for name, wp, col in parts:
        for solid in wp.vals():
            vs, tris = solid.tessellate(1.0, 0.4)
            V = np.array([(v.x, v.y, v.z) for v in vs])
            F = V[np.array(tris)]
            nrm = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0])
            nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
            sh = 0.45 + 0.55 * np.abs(nrm @ light)
            FS.append(F)
            CS.append(np.clip(np.outer(sh, col), 0, 1))
    # one collection: matplotlib depth-sorts faces only within a collection
    ax.add_collection3d(Poly3DCollection(np.concatenate(FS), facecolors=np.concatenate(CS), edgecolors="none"))
    c = np.array(center, float)
    for setl, i in ((ax.set_xlim, 0), (ax.set_ylim, 1), (ax.set_zlim, 2)):
        setl(c[i] - rad, c[i] + rad)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title)
    fig.savefig(os.path.join(bm.PRE, fname), dpi=110, bbox_inches="tight")
    plt.close(fig)


def check_scene(theta, psi):
    """interference between the new parts, the rack, and the Multifly"""
    parts = scene(theta, psi, check=True)
    names = [n for n, _, _ in parts]
    cables = [(n, w) for n, w, c in parts if n in ("fall", "trolley_line") or n.startswith("tackle_")]
    cable_names = {n for n, _ in cables}
    solids = [(n, w) for n, w, c in parts if n not in cable_names and
              n.startswith(("mf_body", "mf_arm", "mf_carriage", "bracket_", "pullup", "trolley_", "upright", "plate_", "horn"))]
    hits = []
    for nc, wc in cables:
        for ns, ws in solids:
            try:
                v = wc.intersect(ws).val().Volume()
            except Exception:
                v = 0
            if v > 0.5:
                hits.append(f"{nc} x {ns}")
    # retractor block: its parts vs the Multifly, the rack and the cables; the strap and the legs vs the block
    ret = [(n, w) for n, w, c in parts if n.startswith("ret_")]
    others = [(n, w) for n, w, c in parts if n.startswith(("mf_body", "mf_arm", "mf_carriage", "mf_keeper", "mf_pivot",
                                                            "mf_pp_", "upright", "bracket_", "block_", "tackle_"))]
    legs = [(n, w) for n, w, c in parts if n.startswith("mf_cable_")]
    strap = [(n, w) for n, w, c in parts if n == "strap"]
    for nr, wr in ret:
        for no, wo in others + strap:
            if no.startswith("upright") and nr.startswith("ret_uhmw"):
                continue                                  # the pads ride on the upright face by design
            if no == "strap" and nr.startswith(("ret_strap_roll", "ret_core")):
                continue                                  # the strap leaves the roll by design
            try:
                if wr.intersect(wo).val().Volume() > 0.5:
                    hits.append(f"{nr} x {no}")
            except Exception:
                pass
        if nr.startswith(("ret_eq_", "ret_strap_roll")):
            continue                                          # the cable runs in the equaliser groove by design
        for nl, wl in legs:
            try:
                if wr.intersect(wl).val().Volume() > 0.5:
                    hits.append(f"{nl} x {nr}")
            except Exception:
                pass
    # trolley vs its upright (rollers excluded: they touch by design)
    up = [w for n, w, c in parts if n == f"upright_{-RACK_CC:.0f}"][0]
    for n, w, c in parts:
        if n.startswith(("trolley_web", "trolley_flange", "plate_", "horn")):
            try:
                if w.intersect(up).val().Volume() > 0.5:
                    hits.append(f"{n} x trolley upright")
            except Exception:
                pass
    return hits


if __name__ == "__main__":
    rt.write_all()
    for p in CABLE_PARTS:
        print("wrote", write_dxf(p))
    report()
    bad = 0
    for th in (0, 45, 90):
        for psi in (bm.PSI_OUT, bm.PSI_IN):
            h = check_scene(th, psi)
            bad += len(h)
            print(f"system check tilt {th:2d} arms {psi:+3.0f}: {h if h else 'clear'}")
    print("SYSTEM RESULT:", "no interference" if bad == 0 else f"{bad} interferences")
    sp = spring_numbers(trolley_mass())
    print("spring vs empty trolley:", "OK" if sp["ok"] else "PROBLEM", f"({sp['hold']:.0f} N hold vs {sp['F_max']:.0f} N spring)")
    asm = cq.Assembly(name="rack_cable_system")
    for name, wp, col in scene(0, check=True):
        asm.add(wp, name=name, color=cq.Color(*col))
    asm.save(os.path.join(bm.CAD, "rack_cable_system_tilt0.step"))
    mid = (D_X, -RACK_CC / 2, UPRIGHT_H / 2 + 100)
    render_scene(scene(0), "rack_system_tilt0.png", mid, 1250, title="Full system, body tilt 0 deg (trolley left, Multifly right)")
    render_scene(scene(90), "rack_system_tilt90.png", mid, 1250, title="Full system, body tilt 90 deg")
    render_scene(scene(0), "rack_detail_top.png", (D_X, -250, UPRIGHT_H - 200), 380, elev=12, azim=-70,
                 title="Top of the Multifly upright: bracket, 4:1 tackle (U + D), strap down to the cartridge")
    zc = DZ + bm.leg_end_z(0, bm.PSI_OUT)
    render_scene(scene(0), "rack_detail_retractor.png", (90, 0, zc - 120), 330, elev=16, azim=28,
                 title="Retractor cartridge on the Multifly upright: equaliser pulley, cable, spring reel + ratchet")
    render_scene(scene(0), "rack_detail_trolley.png", (60, -RACK_CC, Z_TR + 50), 360, elev=20, azim=-35,
                 title="Plate trolley on its upright (rollers on front and back faces)")
    print("done")
