"""ARCHIVED flip design; still the shared helper library for build_noflip.py.

combo_SC: flip-over supination + hammer supported-curl bracket (mm).

Frame: swivel hole at origin, +x toward the hands, -x toward the pads,
+z outboard (away from the swivel hub). Supination mode has +y up; hammer mode
is the whole attachment turned over about x (so -y is up).
Run: ../../multifly_rack/.venv/bin/python build_combo.py
"""
import math, os
import cadquery as cq
from cadquery import Vector as Ve
import ezdxf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# ---- plate ----
T, R, K = 6.35, 3.81, 0.42        # 1/4 in A36, inside bend radius, K-factor (flat pattern only)
SQ, HOLE = 11.25, 13.0            # swivel square, 1/2 in bolt holes (both from the source brackets)
# ---- layout ----
PAD_X, PAD_Y, PAD_ANG, PAD_BEND = -68.0, -10.0, 5.09, -25.0   # pad 160 mm from the supination grip at the forearm
SUP_X, SUP_Y, SUP_ANG, SUP_BEND = 87.0, -39.0, 7.2, 53.0
TAB_Y = 14.0                      # tab face toward the supination bar (53 above bar axis)
TAB_H = (55.7, 80.6, 105.5)       # hammer hole distances from the plate's inboard face
W = 40.0                          # ear / tab width
# ---- bought parts (assumed sizes, check yours) ----
GRIP_D, GRIP_L, EXT_L = 32.0, 127.0, 57.0
PAD_D, PAD_L, PAD_TUBE = 85.0, 178.0, 28.5
HUB_GAP = 42.0                    # distance between the two brackets at the swivel
HEAD_H, HEAD_D = 6.7, 22.2        # 1/2-13 button head

ba = lambda deg: math.radians(deg) * (R + K * T)
BP, BS, BT = ba(PAD_ANG), ba(SUP_ANG), ba(90)
YB = TAB_Y - R                    # tab bend tangent line
flat_y = lambda h: YB + BT + (h - T - R)
YEND = flat_y(TAB_H[-1] + W / 2)
xs = lambda x: x + BS             # developed x on the hand side
xp = lambda x: x - BP             # developed x on the pad side
h = W / 2; r = h - .05
OUT = [(xp(PAD_X-h), PAD_Y-h, r), (xs(SUP_X-24), -30, 8), (xs(SUP_X-15), SUP_Y-h, 14), (xs(SUP_X+h), SUP_Y-h, r),
       (xs(SUP_X+h), YEND, r), (xs(SUP_X-h), YEND, r), (xs(SUP_X-h), 4, 5), (28, 4, 8), (16, 20, 8),
       (xp(PAD_X+24), 20, 10), (xp(PAD_X+12), PAD_Y+h, 15), (xp(PAD_X-h), PAD_Y+h, r)]
HOLES = [(xp(PAD_X), PAD_Y), (xs(SUP_X), SUP_Y)] + [(xs(SUP_X), flat_y(z)) for z in TAB_H]

def rounded(pts):
    """[(start, mid, end)] of the arc at each polygon corner."""
    arcs = []
    for i, (x, y, rad) in enumerate(pts):
        p = Ve(x, y); a = (Ve(*pts[i-1][:2]) - p); b = (Ve(*pts[(i+1) % len(pts)][:2]) - p)
        ua, ub = a.normalized(), b.normalized()
        half = ua.getAngle(ub) / 2; t = rad / math.tan(half)
        assert t < min(a.Length, b.Length), (i, t)
        m = (ua + ub).normalized(); c = p + m * (rad / math.sin(half))
        arcs.append((p + ua * t, c - m * rad, p + ub * t))
    return arcs

ARCS = rounded(OUT)
w = cq.Workplane("XY").moveTo(*ARCS[0][2].toTuple()[:2])
for s, m, e in ARCS[1:] + ARCS[:1]:
    w = w.lineTo(s.x, s.y).threePointArc((m.x, m.y), (e.x, e.y))
FLAT = w.close().extrude(T).cut(cq.Workplane("XY").rect(SQ, SQ).extrude(T))
FLAT = FLAT.cut(cq.Workplane("XY").pushPoints(HOLES).circle(HOLE/2).extrude(T))

def box(x0, x1, y0, y1): return cq.Workplane("XY").box(x1-x0, y1-y0, 50, centered=False).translate((x0, y0, -20))
def rot(s, p, d, a): return s.rotate(p, tuple(Ve(*p) + Ve(*d)), a)
def bent():
    big = 500
    c = FLAT.intersect(box(PAD_BEND, SUP_BEND, -big, big))
    pad = FLAT.intersect(box(-big, PAD_BEND-BP, -big, big)).translate((BP, 0, 0))
    arm = FLAT.intersect(box(SUP_BEND+BS, big, -big, YB)).translate((-BS, 0, 0))
    tab = FLAT.intersect(box(SUP_BEND+BS, big, YB+BT, big)).translate((-BS, -BT, 0))
    def strip(face_solid, sel, p, d, a):   # sweep the cut face around the bend axis
        f = face_solid.faces(sel).val()
        return cq.Workplane(obj=cq.Solid.revolve(f, a, Ve(*p), Ve(*p) + Ve(*d)))
    # 90 deg tab about local x
    pt, dt = (0, YB, T+R), (1, 0, 0)
    tab2 = rot(tab, pt, dt, 90); st = strip(arm, ">Y", pt, dt, 90)
    hand = arm.union(st).union(tab2)
    ps, ds = (SUP_BEND, 0, -R), (0, 1, 0)          # outboard axis leans away from the pads
    pp, dp = (PAD_BEND, 0, T+R), (0, 1, 0)         # outboard axis leans toward the hands
    return (c.union(strip(c, ">X", ps, ds, SUP_ANG)).union(rot(hand, ps, ds, SUP_ANG))
             .union(strip(c, "<X", pp, dp, PAD_ANG)).union(rot(pad, pp, dp, PAD_ANG)))

# rigid placement of points/solids from the local (unbent) arm frames into the world
S = lambda s: rot(s, (SUP_BEND, 0, -R), (0, 1, 0), SUP_ANG)
P = lambda s: rot(s, (PAD_BEND, 0, T+R), (0, 1, 0), PAD_ANG)
def cyl(x, y, z, d, l, axis="z", di=0):
    c = cq.Workplane("XY").circle(d/2)
    if di: c = c.circle(di/2)
    c = c.extrude(l)
    if axis == "y": c = c.rotate((0,0,0), (1,0,0), -90)
    return c.translate((x, y, z))

def side(tab_i=1):
    """bought parts for one side: name -> solid"""
    z = TAB_H[tab_i]; y = TAB_Y + T
    return {
      "sup_grip": S(cyl(SUP_X, SUP_Y, T, GRIP_D, GRIP_L+EXT_L)),
      "sup_head": S(cyl(SUP_X, SUP_Y, -9, 19, 9)),
      "ham_grip": S(cyl(SUP_X, y, z, GRIP_D, GRIP_L, "y")),
      "ham_head": S(cyl(SUP_X, TAB_Y-HEAD_H, z, HEAD_D, HEAD_H, "y")),
      "pad": P(cyl(PAD_X, PAD_Y, T+12, PAD_D, PAD_L).edges().fillet(14)),
      "pad_tube": P(cyl(PAD_X, PAD_Y, T, PAD_TUBE, PAD_L+14)),
      "pad_head": P(cyl(PAD_X, PAD_Y, -9, 19, 9)),
    }
def hands():
    """space a closed fist needs: 25 mm of fingers around each grip"""
    return {"sup": S(cyl(SUP_X, SUP_Y, T+38, GRIP_D+50, 95)),
            "ham": S(cyl(SUP_X, TAB_Y+T+1, TAB_H[1], GRIP_D+50, 95, "y"))}
def hub():
    g = HUB_GAP
    b = cq.Workplane("XY").circle(16).extrude(g).translate((0, 0, -g))
    b = b.union(cq.Workplane("XY").circle(5.5).extrude(g+2*T+16).translate((0,0,-g-T-8)))
    eye = (cq.Workplane("YZ").rect(18, 60).extrude(4, both=True).translate((0,-33,-g/2)))
    eye = cq.Workplane("XY").box(32, 50, 9).translate((0,-33,-g/2)).cut(cyl(0,-44,-g/2-10,18,20))
    return b.union(eye)
mir = lambda s: s.mirror("XY", (0, 0, -HUB_GAP/2))

def dxf(path, bends, arcs=ARCS, holes=HOLES):
    d = ezdxf.new("R2010"); d.units = 4; m = d.modelspace()
    n = len(arcs)
    for i, (s, mid, e) in enumerate(arcs):
        nx = arcs[(i+1) % n][0]; m.add_line((e.x, e.y), (nx.x, nx.y))
        a = ezdxf.math.ConstructionArc.from_3p((s.x, s.y), (e.x, e.y), (mid.x, mid.y))
        t0, t1 = a.start_angle, a.end_angle
        if (t1 - t0) % 360 > 180: t0, t1 = t1, t0      # corners are always the short arc
        m.add_arc(a.center, a.radius, t0, t1)
    q = SQ/2; m.add_lwpolyline([(-q,-q),(q,-q),(q,q),(-q,q)], close=True)
    for p in holes: m.add_circle(p, HOLE/2)
    if bends:
        d.layers.add("BEND", color=5)
        for a, b in bends:
            m.add_line(a, b, dxfattribs={"layer": "BEND"})
    d.saveas(path)

if __name__ == "__main__":
    L = bent(); Rr = mir(L)
    assert L.solids().size() == 1 and L.val().isValid()
    ex = cq.exporters.export
    ex(L, f"{ROOT}/archive/v2_flip_160mm/sendcutsend/combo_SC_bracket_left.step")
    ex(cq.Workplane(obj=Rr.val().moved(cq.Location(Ve(0,0,HUB_GAP)))), f"{ROOT}/archive/v2_flip_160mm/sendcutsend/combo_SC_bracket_right.step")
    dxf(f"{ROOT}/archive/v2_flip_160mm/cad/combo_SC_flat_reference.dxf",
        [((PAD_BEND-BP/2, PAD_Y-h), (PAD_BEND-BP/2, 20)), ((SUP_BEND+BS/2, -30), (SUP_BEND+BS/2, 4)),
         ((xs(SUP_X-h), YB+BT/2), (xs(SUP_X+h), YB+BT/2))])
    got = cq.importers.importDXF(f"{ROOT}/archive/v2_flip_160mm/cad/combo_SC_flat_reference.dxf", exclude=["BEND"]).faces().vals()[0].Area()
    assert abs(got - FLAT.faces("<Z").val().Area()) < 1, "flat DXF does not match the model"
    a = cq.Assembly(name="combo_SC"); a.add(L, name="bracket_left"); a.add(Rr, name="bracket_right"); a.add(hub(), name="swivel_approx")
    for k, s in side().items(): a.add(s, name=k+"_L"); a.add(mir(s), name=k+"_R")
    a.export(f"{ROOT}/archive/v2_flip_160mm/cad/combo_SC_assembly.step")
    # ---- checks ----
    v = L.val().Volume(); b = L.val().BoundingBox()
    print("mass each %.2f kg  bbox %.0f x %.0f x %.0f  flat vol diff %.2f%%" % (v*7.85e-6, b.xlen, b.ylen, b.zlen, 100*(FLAT.val().Volume()/v-1)))
    iv = lambda p, q: sum(s.Volume() for s in p.intersect(q).solids().vals())
    gap = lambda p, q: p.val().distance(q.val())
    H = hands()
    for i in range(3):
        s = side(i); names = list(s)
        for j, n in enumerate(names):
            if iv(L, s[n]) > .5: print("CLASH bracket", n, iv(L, s[n]))
            for m2 in names[j+1:]:
                if {n, m2} not in ({"pad", "pad_tube"},) and iv(s[n], s[m2]) > .5: print("CLASH", i, n, m2)
        print("tab hole", i+1, "| sup fist to hammer head %.1f, to bracket %.1f, to hammer grip %.1f" %
              (gap(H["sup"], s["ham_head"]), gap(H["sup"], L), gap(H["sup"], s["ham_grip"])))
    s = side()
    print("hammer fist: to bracket %.1f (sits on tab by design), to sup grip %.1f, to pad %.1f" % (gap(H["ham"], L), gap(H["ham"], s["sup_grip"]), gap(H["ham"], s["pad"])))
    for n in ("sup_head", "pad_head"): print(n, "to its mirror twin %.1f" % gap(s[n], mir(s[n])), "| to swivel %.1f" % gap(s[n], hub()))
    sw = min(gap(hub().rotate((0,0,0),(0,0,1),k*30), s[n]) for k in range(7) for n in ("sup_head","pad_head"))
    print("swivel eye through 180 deg flip, min gap to bolt heads %.1f" % sw)
    # ---- strength, hand calc, cable load F shared by two brackets ----
    F = 1000.; lp, lh = 61.2, 98.9   # lever arms where the forearm crosses, from measure_points.py
    hand = F/2*lp/(lp+lh); pad = F/2*lh/(lp+lh)
    out = {"tab root bending": hand*(TAB_H[2]-T)/(W*T*T/6),
           "tab at inner hole": hand*(TAB_H[2]-TAB_H[0])/((W-HOLE)*T*T/6),
           "hand arm twist (von Mises)": 3**.5*3*hand*(T+38+47)/(34*T*T),
           "pad arm twist (von Mises)": 3**.5*3*pad*(T+12+PAD_L/2)/(40*T*T)}
    print("per side at F=%.0f N: hand %.0f N, pad %.0f N" % (F, hand, pad))
    for k, x in out.items(): print("  %-28s %5.0f MPa  SF %.1f (yield 250)" % (k, x, 250/x))
    print("pad stays loaded until cable is within X deg of perpendicular to forearm: sup %.0f, hammer %.0f" % (
        math.degrees(math.atan(SUP_X/-SUP_Y)), math.degrees(math.atan(SUP_X/(TAB_Y+T+45)))))
