"""combo_SC FINAL bracket (hammer tab bend line angled by ANG): v6 supination geometry + hammer tab beyond the supination bar,
one pad position, sized for Rogue H-5 32 mm handles (mm).
Same frame as build_combo.py. +y is up in BOTH grips; the attachment is never turned over."""
from build_combo import (T, R, SQ, HOLE, TAB_H, W, GRIP_L, EXT_L, PAD_D, PAD_L, PAD_TUBE, HUB_GAP, HEAD_H, HEAD_D,
    BP, BS, BT, PAD_BEND, PAD_ANG, SUP_ANG, ROOT, P, xs, xp, rounded, box, rot, cyl, mir, hub, dxf, Ve, cq, math)
SUP_BEND = 34.
S = lambda s: rot(s, (SUP_BEND, 0, -R), (0, 1, 0), SUP_ANG)
TAB_H = (55.7, 80.6, 105.5, 130.4, 155.3)  # hammer width holes, distance out from the plate
LOAD_Z = 155.                              # worst case: forearm this far out on the pad (widest hammer hole)
GRIP_D = 32.0                              # Rogue H-5 32 mm (hand grips; pads stay on 28.5 mm)
PX, PY, SX, SY = -67.3, 39., 67.5, 10.     # pad hole: 140 mm from the supination grip at the forearm
ANG = 3.2                                  # deg the tab is angled so the handle is square to the forearm
HX, FACE = SX + 76.5, 2.0                    # hammer hole line; tab face the hammer grip hangs from
YB = FACE - R; h = W/2; r = h-.05; rt = 15.95; TI = TO = 16.       # hammer holes centred in a 32 mm wide tab
flat_y = lambda z: YB + BT + (z-T-R)
YEND = flat_y(TAB_H[-1]+h)
YEND = flat_y(TAB_H[-1])+16
def tz(x, y, px=None):                     # turn a flat tab point about the middle of the bend line
    px = xs(HX) if px is None else px; c, s_ = math.cos(math.radians(ANG)), math.sin(math.radians(ANG)); return px+(x-px)*c+(y-YB)*s_, YB-(x-px)*s_+(y-YB)*c
Z_ = lambda s: rot(s, (HX, YB, 0), (0,0,1), -ANG)      # same turn for the folded tab, handle and fist
EARS, LOW, WAIST, HLOW = (34., 34.), -38., -26., -36.   # pad end half widths; bottom edge at the pads / supination arm / hammer tab
def outline(EARS=EARS, LOW=LOW, WAIST=WAIST, HLOW=HLOW, y0=8., corner=-8., W1=58., W2=74.):
    return [(xp(PX-EARS[0]), y0, 12), (xp(PX+corner), LOW, 14), (10, LOW, 14), (26, WAIST, 14), (xs(W1), WAIST, 14), (xs(W2), HLOW, 14), (tz(xs(HX+TO), HLOW)[0], HLOW, 12),
       (*tz(xs(HX+TO), YEND), rt), (*tz(xs(HX-TI), YEND), rt), (*tz(xs(HX-TI), -8), 5), (xs(SX+h), -8, 8), (xs(SX+h), SY+h, r),
       (xs(56), SY+h, 15), (xs(42), 20, 8), (xp(PX+EARS[1]+1), 20, 8), (xp(PX+EARS[1]), PY+h, r), (xp(PX-EARS[0]), PY+h, r)]
OUT = outline()
HOLES = [(xp(PX), PY)] + [(xs(SX), SY)] + [tz(xs(HX), flat_y(z)) for z in TAB_H]
ARCS = rounded(OUT)
w = cq.Workplane("XY").moveTo(*ARCS[0][2].toTuple()[:2])
for s_, m_, e_ in ARCS[1:]+ARCS[:1]: w = w.lineTo(s_.x, s_.y).threePointArc((m_.x, m_.y), (e_.x, e_.y))
FLAT = w.close().extrude(T).cut(cq.Workplane("XY").rect(SQ, SQ).extrude(T)).cut(
    cq.Workplane("XY").pushPoints(HOLES).circle(HOLE/2).extrude(T))
def bent():
    B = 500; tx = xs(HX-TI)-1e-4
    sweep = lambda s, sel, p, d, a: cq.Workplane(obj=cq.Solid.revolve(s.faces(sel).val(), a, Ve(*p), Ve(*p)+Ve(*d)))
    c = FLAT.intersect(box(PAD_BEND, SUP_BEND, -B, B))
    pad = FLAT.intersect(box(-B, PAD_BEND-BP, -B, B)).translate((BP,0,0))
    H0 = rot(FLAT.intersect(box(SUP_BEND+BS, B, -B, B)).translate((-BS,0,0)), (HX,YB,0), (0,0,1), ANG); tx = HX-TI-1e-4   # bend line now level
    big = lambda x0,x1,y0,y1: box(x0,x1,y0,y1)
    arm = H0.cut(big(tx, B, YB, B)); low = H0.intersect(big(tx, B, -B, YB)); tab = H0.intersect(big(tx, B, YB+BT, B)).translate((0,-BT,0))
    pt, dt = (0, YB, T+R), (1,0,0)
    hand = arm.union(sweep(low, ">Y", pt, dt, 90)).union(rot(tab, pt, dt, 90)); hand = rot(hand, (HX,YB,0), (0,0,1), -ANG)
    ps, pp, d = (SUP_BEND,0,-R), (PAD_BEND,0,T+R), (0,1,0)
    return (c.union(sweep(c, ">X", ps, d, SUP_ANG)).union(rot(hand, ps, d, SUP_ANG))
             .union(sweep(c, "<X", pp, d, PAD_ANG)).union(rot(pad, pp, d, PAD_ANG)))
def side(i=1, PX=PX):
    z = TAB_H[i]
    return {"sup_grip": S(cyl(SX, SY, T, GRIP_D, GRIP_L+EXT_L)), "sup_head": S(cyl(SX, SY, -9, 19, 9)),
      "ham_grip": S(Z_(cyl(HX, FACE-GRIP_L, z, GRIP_D, GRIP_L, "y"))), "ham_head": S(Z_(cyl(HX, FACE+T, z, HEAD_D, HEAD_H, "y"))),
      "pad": P(cyl(PX, PY, T+12, PAD_D, PAD_L).edges().fillet(14)), "pad_tube": P(cyl(PX, PY, T, PAD_TUBE, PAD_L+14)),
      "pad_head": P(cyl(PX, PY, -9, 19, 9))}
def hands():
    return {"sup": S(cyl(SX, SY, T+38, GRIP_D+50, 95)), "ham": S(Z_(cyl(HX, FACE-96, TAB_H[1], GRIP_D+50, 95, "y")))}
def forearms():
    top = PY-PAD_D/2
    a = Ve(-200, top-32+7, 88); b = Ve(HX-32, FACE-47, 92); d = b-a       # hammer: 64 mm at the pad, 56 mm at the wrist
    return {"sup": cq.Workplane("YZ").center(top-30, 100).circle(30).extrude(245).translate((-200,0,0)),
            "ham": cq.Workplane(obj=cq.Solid.makeCone(32, 28, d.Length, a, d))}
if __name__ == "__main__":
    L = bent(); Rr = mir(L); assert L.solids().size() == 1 and L.val().isValid()
    D = f"{ROOT}/sendcutsend/combo_SC_"; C = f"{ROOT}/cad/combo_SC_"
    cq.exporters.export(L, D+"bracket_left.step")
    cq.exporters.export(cq.Workplane(obj=Rr.val().moved(cq.Location(Ve(0,0,HUB_GAP)))), D+"bracket_right.step")
    dxf(C+"flat_reference.dxf", [((PAD_BEND-BP/2,LOW),(PAD_BEND-BP/2,20)), ((SUP_BEND+BS/2,WAIST),(SUP_BEND+BS/2,20)),
        (tz(xs(HX-TI),YB+BT/2),tz(xs(HX+TO),YB+BT/2))], ARCS, HOLES)
    g = cq.importers.importDXF(C+"flat_reference.dxf", exclude=["BEND"]).faces().vals()[0].Area()
    assert abs(g-FLAT.faces("<Z").val().Area()) < 1
    a = cq.Assembly(name="combo_SC_noflip"); a.add(L, name="bracket_left"); a.add(Rr, name="bracket_right"); a.add(hub(), name="swivel_approx")
    for k, s in side().items(): a.add(s, name=k+"_L"); a.add(mir(s), name=k+"_R")
    a.export(C+"assembly.step")
    b = L.val().BoundingBox(); gap = lambda p, q: p.val().distance(q.val()); iv = lambda p, q: sum(s.Volume() for s in p.intersect(q).solids().vals())
    print("mass %.2f kg bbox %.0f x %.0f x %.0f flat diff %.2f%%" % (L.val().Volume()*7.85e-6, b.xlen, b.ylen, b.zlen, 100*(FLAT.val().Volume()/L.val().Volume()-1)))
    H, F = hands(), forearms()
    for q in (PX,):
        for i in range(len(TAB_H)):
            s = side(i, q); n = list(s)
            for j, x in enumerate(n):
                if iv(L, s[x]) > .5: print("CLASH bracket", x)
                for y in n[j+1:]:
                    if {x,y} != {"pad","pad_tube"} and iv(s[x], s[y]) > .5: print("CLASH", x, y)
        print("pad hole", q, "clash check done; hammer forearm: to sup bar %.1f, to bracket %.1f, to pad %.1f, overlap %.0f mm3" % (gap(F["ham"],s["sup_grip"]), gap(F["ham"],L), gap(F["ham"],s["pad"]), iv(F["ham"],s["pad"])))
    c0 = -HUB_GAP/2
    for z in TAB_H:
        c = S(Z_(cyl(HX,FACE-48,z,1,1,"y"))).val().Center(); print("hammer hole %.1f: grip centre to grip centre %.0f mm, pad to hand %.0f mm" % (z, 2*(c.z-c0), c.x-P(cyl(PX,PY,c.z,1,1)).val().Center().x))
    s = side()
    print("sup fist: to bracket %.1f, hammer grip %.1f, hammer bolt head %.1f" % (gap(H["sup"],L), gap(H["sup"],s["ham_grip"]), gap(H["sup"],s["ham_head"])))
    print("hammer fist: to bracket %.1f, to sup grip %.1f" % (gap(H["ham"],L), gap(H["ham"],s["sup_grip"])))
    print("bracket to bracket %.1f; bolt heads to swivel %.1f" % (gap(L,Rr), min(gap(hub(),s[k]) for k in ("sup_head","pad_head"))))
    print("strength: run strength.py")
