import math, numpy as np
from shapely.geometry import Polygon, Point
import build_dip_arm as d
import fe_arm as fe
IN, N = 25.4, 4.448
X0, P1 = 61.1, 25.4
a_fac = d.tables()["near/far plate factor"][0]
wall_allow = 1.8 * 345 * d.PIN_D * d.WALL / 2.0
def p_wall(x): return wall_allow * 101.6 / (a_fac * x) / N

def capacity(xs, sp_pts, label):
    dom = fe.plate_domain(xs, sp_pts)
    rows = []
    for x in xs:
        if x < 200: continue
        v, loc, _ = fe.solve(dom, x, exclude=[(sx, sz, d.BOLT_HOLE / 2 + 9) for sx, sz in sp_pts])
        P_handle = (250 / 1.5) / v * 1000.0 / a_fac / N          # lb at the handle for plate peak stress = yield/1.5
        rows.append((x, v, P_handle, p_wall(x)))
    return rows

# current design (as built)
d0_x = [61.1 + 38.1 * k for k in range(17)]
d0 = capacity(d0_x, list(d.SPACERS), "current")
# proposal: 1 in pitch, solid link at every 4th position (k = 3, 7, 11 ...), spacer bolts through links k = 7, 15, 23
skip = lambda k: k % 4 == 3
d1_x = [X0 + P1 * k for k in range(25) if not skip(k)]
links = [X0 + P1 * k for k in range(25) if skip(k)]
link_sp = [(X0 + P1 * k, d.ARM_ZC) for k in (7, 15, 23)]
d1 = capacity(d1_x, link_sp, "proposal")
print("holes: current %d, proposal %d | links at x = %s" % (len(d0_x), len(d1_x), [round(x, 1) for x in links]))
print("spacer bolts in the proposal (through the links, plus S1 at the rack end): %s" % [(round(x, 1), z) for x, z in link_sp])
for name, rows in (("CURRENT", d0), ("PROPOSAL (1 in, links every 4th)", d1)):
    print(f"\n{name}: max handle load by plate (FE, yield/1.5 incl. hole concentrations, spacer holes masked) vs rack wall")
    worst = min(rows, key=lambda r: r[2] / r[3])
    for x, v, ph, pw in rows[::max(1, len(rows)//6)]:
        print(f"   x = {x:6.1f} mm ({(x - d.X_FACE)/IN:5.1f} in from the rack face): plate {ph:5.0f} lb, rack wall {pw:5.0f} lb, plate/wall {ph/pw:5.2f}")
    print(f"   WORST: x = {worst[0]:.1f} mm ({(worst[0]-d.X_FACE)/IN:.1f} in): plate {worst[2]:.0f} lb vs wall {worst[3]:.0f} lb -> ratio {worst[2]/worst[3]:.2f}")
# plate weight
from shapely.ops import unary_union
def weight(xs, sp_pts):
    outline = Polygon(d.plate_pts()).buffer(-25).buffer(25).buffer(150).buffer(-150)
    holes = [d.pin_hole_geom(x, z) for (x, z) in d.PIN_HOLES] + [Point(x, d.ARM_ZC).buffer(d.HANDLE_HOLE / 2, 48) for x in xs] + [Point(x, z).buffer(d.BOLT_HOLE / 2, 48) for x, z in sp_pts]
    return outline.difference(unary_union(holes)).area * d.T * 7.85e-3 / 453.6
print("\nplate weight: current %.2f lb, proposal %.2f lb" % (weight(d0_x, list(d.SPACERS)), weight(d1_x, link_sp + [(62.0, -45.0)])))
# spreads available
pos = [round((x - d1_x[0]) / IN) for x in d1_x]
spreads = sorted({j - i for i in pos for j in pos if j > i})
print("handle spreads available with the proposal (inches):", spreads)
