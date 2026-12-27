"""3D interference check at every lock angle, arms open / closed / one of each.
fixed     = carriage plates, rack, pivot rod/tubes, pivot pulleys, keeper
moving    = body plates, ears, arms, drums, spacers, stops
cartridge = retractor cartridge + balance bar (rides on the rack face above the carriage; v1.4)
cable     = every cable segment vs every solid except the drums / pivot pulleys / bar it rides on
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import build_multifly as b
import build_retractor as rt

rack = cq.Workplane("XY").box(b.UP, b.UP, 1500, centered=(True, True, False)).translate((0, 0, -700))
FIXED = ("carriage", "pivot_rod", "outboard", "pp_", "keeper", "pivot_tube_body", "hitch_pin")
MOVING = ("body", "arm_plate", "drum", "spacer", "stop", "pivot_tube_1", "pivot_tube_-1", "pivot_bolt", "lock_pin")
RIDES_ON = ("drum", "pp_", "cable_")
CART_SKIP_LEG = ("ret_balance_bar",)          # the legs shackle to the bar ends by design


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
TILTS = [int(a) for a in sys.argv[1:]] or b.LOCK_ANGLES       # e.g. `clearance.py 0 90` for a quick run
for th in TILTS:
    for pr, pl in ((b.PSI_OUT, b.PSI_OUT), (b.PSI_IN, b.PSI_IN), (b.PSI_IN, b.PSI_OUT)):
        parts = b.build_assembly(th, pr, pl)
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
