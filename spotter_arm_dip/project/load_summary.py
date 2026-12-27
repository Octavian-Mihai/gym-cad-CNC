"""Hand estimates of load bearing for the revised dip/spotter arm (NOT certified, NOT an FE analysis)."""
import os, math
import build_dip_arm as d

N = 4.448
IN = 25.4
t = d.tables()
rows = t["dip rows"]                                      # (x_hole, plate lb, wall lb, min lb) per handle hole
lines = []
P = lines.append
P("LOAD ESTIMATES - spotter / dip arm, revised v2 (hand calculations, not certified)")
P("Assumptions: 1/4 in (6.35 mm) A36 plates (yield 250 MPa), rack wall 3 mm (11 ga, Fy 345 MPa, code-style bearing 1.8 Fy d t with a factor of 2),")
P("5/8 in hitch pins, grip 150 mm outboard of the near plate, near plate carries %.2fx the handle load, far plate is pulled up %.2fx." % t["near/far plate factor"])
P("")
P("1) SPOTTER: a 450 lb bar dropped on ONE arm, 22 in out, with a 2.5x impact factor")
P("   plate bending (worst section) %.0f MPa of 250 yield  | horizontal force on the outer pin %.1f kN" % (t["spotter: plate bending, worst section along the arm (MPa)"], t["spotter: horizontal force on the outer pin (kN)"]))
P("   rack-wall bearing safety factor: %.1f at 450 lb x 2.5, %.1f at a plain 450 lb | plate tear-out behind the pin %.0f MPa (shear yield ~145)" % (
    t["spotter: safety factor on wall bearing, 450 lb x 2.5"], t["spotter: safety factor on wall bearing, plain 450 lb"], t["spotter: plate tear-out behind the pin, per plate (MPa; shear yield ~145)"]))
R_pin = t["spotter: horizontal force on the outer pin (kN)"] * 1000
F_drop = d.BAR_LB * d.DYN * N
lower = math.hypot(R_pin, F_drop)
P("   plate pin-hole bearing safety factor (code style, nominal 1.8 Fy d t per plate): %.1f at 450 lb x 2.5" % ((1.8 * 250 * d.PIN_D * d.T) / (lower / 2)))
P("")
P("2) DIPS on the rack (pins in the rack's vertical hole column, 4 in between the outer pins) and")
P("3) NEUTRAL PULL-UPS on a top crossmember (pins in the 3-hole horizontal row, also 4 in between the outer pins)")
P("   the pin couple is the same 4 in in both cases, so the same table applies.")
P("   Two handles on the same arm share your weight; the FARTHER handle sets the limit.")
P("")
P("   grip spread | far hole (from rack face) | max per handle | max body weight, steady | with 1.5x (bounce/kip) | with 2x")
def far_hole_for(S):
    # the pair of holes S inches apart whose far hole is nearest the rack (the best case for the plate and the rack wall)
    cands = [r for r in rows if any(abs(r[0] - S * IN - r2[0]) < 0.3 for r2 in rows)]
    return min(cands, key=lambda r: r[0])
for n in (6, 9, 12, 15, 18, 21, 24, 26):
    x, pp, pw, pm = far_hole_for(n)
    W = 2 * pm
    P(f"   {float(n):5.1f} in    |    {(x - d.X_FACE)/IN:5.1f} in                 |   {pm:4.0f} lb       |   {W:4.0f} lb              |   {W/1.5:4.0f} lb              | {W/2:4.0f} lb   {'(plate-limited)' if pp < pw else '(rack-limited)'}")
P("")
x_last = rows[-1][0]
P(f"   farthest hole ({(x_last - d.X_FACE)/IN:.1f} in out): {rows[-1][3]:.0f} lb per handle. Holes close to the rack take far more (hole 1: {rows[0][3]:.0f} lb).")
P("")
P("4) FOLD-DOWN LOCK (arm folded down on the bottom pin; lock pin through the first NEW hole and the rack hole 2 in below the hinge)")
lever_tip = d.X_TIP                                     # hinge pin axis to the tip
sep = 2 * IN
wall_allow = 1.8 * 345 * d.PIN_D * d.WALL / 2.0
pin_allow = (145 * 2 * math.pi * (d.PIN_D / 2) ** 2) / 2.0   # double shear, factor 2, mild steel pin (shear yield ~145 MPa)
for label, sp in (("one lock pin (2 in below the hinge)", sep), ("two lock pins (2 in and 4 in below)", 2 * sep)):
    F = min(2 * wall_allow, pin_allow) * sp / (lever_tip + sp)   # force at the tip that loads the pins to their allowable
    P(f"   {label}: holds about {F/N:.0f} lb of sideways push at the tip of the hanging arm")
P(f"   (the arm weighs ~{2*d.plate_area()*d.T*7.85e-3/453.6:.0f} lb; a bump or a knee against it is far below that)")
P("")
P("ONLY CHECKED, NOT KNOWN: your crossmember's own rating and how it is bolted; the rack's real wall thickness; the handle's thread length.")
txt = "\n".join(lines)
open(os.path.join(d.OUT, "load_estimate.txt"), "w").write(txt + "\n")
print(txt)
