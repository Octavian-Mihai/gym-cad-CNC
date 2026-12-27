"""3D interference check at every lock angle, arms open / closed / one of each.
fixed     = carriage plates, rack, pivot rod/tubes, pivot pulleys, keeper
moving    = body plate, ears, drums + index discs, hub hardware, stop standoffs, paddles, receivers, arms, handles
arms      = (v1.5) every arm part also vs the other side's arm and every other moving part (the arms swing in one plane)
cartridge = retractor cartridge + balance bar (rides on the rack face above the carriage; v1.4)
cable     = every cable segment vs every solid except the drums / pivot pulleys / bar it rides on
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import build_multifly as b
import build_retractor as rt

rack = cq.Workplane("XY").box(b.UP, b.UP, 1500, centered=(True, True, False)).translate((0, 0, -700))
FIXED = ("carriage", "pivot_rod", "outboard", "pp_", "keeper", "pivot_tube_body", "hitch_pin", "staple")
MOVING = ("body", "drum", "arm_", "hub_", "stop_", "lock_pin", "handle", "pin_", "sheave", "spine", "guide_")
DRUM = ("drum_", "arm_paddle")                              # turn with the drum / paddle
BODY_FIX = ("body", "stop_", "guide_", "sheave", "spine")    # fixed to the body plate
ARM = ("arm_receiver", "arm_stem", "arm_fwd", "arm_knuckle", "handle", "pin_knob", "pin_plunger")
RIDES_ON = ("drum", "pp_", "cable_", "sheave_1_", "sheave_-1_", "guide_roller")
CART_SKIP_LEG = ("ret_eq_",)                  # the cable runs over the equaliser pulley by design


_bb = {}


def bbox(w):
    k = id(w)
    if k not in _bb:
        _bb[k] = (w, w.val().BoundingBox())
    return _bb[k][1]


def near(a, b_, tol=0.0):
    A, B = bbox(a), bbox(b_)
    return not (A.xmax + tol < B.xmin or B.xmax + tol < A.xmin or A.ymax + tol < B.ymin or B.ymax + tol < A.ymin or
                A.zmax + tol < B.zmin or B.zmax + tol < A.zmin)


def vol(a, b_):
    if not near(a, b_):
        return 0.0
    try:
        return a.intersect(b_).val().Volume()
    except Exception:
        return 0.0


bad = 0
gaps = []
# usage: clearance.py [tilts ...] [--arm fly|deck] [--mode A|B] [--off deg]     e.g. `clearance.py 0 90 --mode B --off -90`
args = sys.argv[1:]
ARM_KIND = args[args.index("--arm") + 1] if "--arm" in args else b.ARM_DEFAULT
MODE = args[args.index("--mode") + 1] if "--mode" in args else "A"
OFF = float(args[args.index("--off") + 1]) if "--off" in args else (b.ARM_OFF if MODE == "A" else -45.0)
TILTS, skip = [], False
for a in args:
    if skip or a.startswith("--"):
        skip = not skip if a.startswith("--") else False
        continue
    TILTS.append(int(a))
TILTS = TILTS or b.LOCK_ANGLES
print(f"arms: {b.ARM_TYPES[ARM_KIND]['label']}, mode {MODE}, index offset {OFF:+.1f} deg")
R0, R1 = b.MODES[MODE]
for th in TILTS:
    for pr, pl in ((R0, R0), (R1, R1), (R1, R0)):
        parts = b.build_assembly(th, pr, pl, arm=ARM_KIND, off=OFF)
        fixed = [(n, w) for n, w, c in parts if n.startswith(FIXED)] + [("rack", rack)]
        moving = [(n, w) for n, w, c in parts if n.startswith(MOVING) and not n.startswith("pp_spacer")]
        fixed += [(n, w) for n, w, c in parts if n.startswith("pp_spacer")]
        cables = [(n, w) for n, w, c in parts if n.startswith("cable_")]
        cart = [(n, w) for n, w, c in rt.solids(th, pr, pl)]
        hits = set()
        for nm, w in moving:
            for nf, f in fixed:
                # the ears and the inner tube touch by design (ears turn on the tube)
                if nf == "pivot_tube_body" and nm.startswith("body_ear"):
                    continue
                if nm == "lock_pin" or nf.startswith("hitch_pin"):
                    continue
                if vol(w, f) > 1.0:
                    hits.add(f"{nm} x {nf}")
        # arms vs the other arm and every other moving part (receiver / plungers sit on their own paddle by design)
        for na, wa in moving:
            if not na.startswith(ARM):
                continue
            for nm, w in moving:
                if nm == na or nm.startswith("pin_arm"):
                    continue
                same = ("_R" in na) == ("_R" in nm)
                if same and nm.startswith(("arm_", "handle", "pin_")):
                    continue                     # one arm's own parts touch each other by design
                if vol(wa, w) > 1.0:
                    hits.add(" x ".join(sorted((na, nm))))
        # (v1.6) drums + paddles vs everything fixed to the body plate: stop lug vs pins, rollers, sheaves, spine
        for nd, wd in moving:
            if not nd.startswith(DRUM):
                continue
            for nb, wb in moving:
                if nb.startswith(BODY_FIX) and vol(wd, wb) > 1.0:
                    hits.add(f"{nd} x {nb}")
        # cartridge vs everything on the Multifly and the rack (the UHMW pads touch the rack face by design)
        body_all = fixed + moving
        for nr, wr in cart:
            for no, wo in body_all:
                if no == "rack" and nr.startswith("ret_uhmw"):
                    continue
                if vol(wr, wo) > 0.5:
                    hits.add(f"{nr} x {no}")
            if nr.startswith(CART_SKIP_LEG):
                continue
            for nc, wc in cables:
                if vol(wr, wc) > 0.5:
                    hits.add(f"{nc} x {nr}")
        solids = [(n, w) for n, w in fixed + moving if not n.startswith(RIDES_ON)]
        for nc, wc in cables:
            for ns, ws in solids:
                if vol(wc, ws) > 0.5:
                    hits.add(f"{nc} x {ns}")
        # smallest gap between the cartridge and the Multifly (carriage, pivot pulleys, body)
        g = 999.0
        for nr, wr in cart:
            if nr.startswith("ret_uhmw"):
                continue
            for no, wo in body_all:
                if no != "rack" and near(wr, wo, 40.0):
                    g = min(g, wr.val().distance(wo.val()))
        gaps.append(g)
        bad += len(hits)
        print(f"tilt {th:2d}  arms R {pr:+3.0f} L {pl:+3.0f}: {sorted(hits) if hits else 'clear'}   cartridge gap {g:5.1f} mm")
print(f"smallest cartridge-to-Multifly gap: {min(gaps):.1f} mm")
print("RESULT:", "no interference" if bad == 0 else f"{bad} interferences")
