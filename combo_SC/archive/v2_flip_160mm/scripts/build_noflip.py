"""combo_SC no-flip variant: v6 supination geometry + hammer tab beyond the supination bar (mm).
Same frame as build_combo.py. +y is up in BOTH grips; the attachment is never turned over."""
from build_combo import (T, R, SQ, HOLE, TAB_H, W, GRIP_D, GRIP_L, EXT_L, PAD_D, PAD_L, PAD_TUBE, HUB_GAP, HEAD_H, HEAD_D,
    BP, BS, BT, PAD_BEND, PAD_ANG, SUP_ANG, ROOT, P, xs, xp, rounded, box, rot, cyl, mir, hub, dxf, Ve, cq, math)
SUP_BEND = 34.
S = lambda s: rot(s, (SUP_BEND, 0, -R), (0, 1, 0), SUP_ANG)
PX, PY, SX, SY = -87., 39., 67.5, 10.      # v6 positions, pad moved back 31 for 160 mm to the grip
HX, FACE = SX + 70, 2.0                    # hammer hole line; tab face the hammer grip hangs from
YB = FACE - R; h = W/2; r = h-.05
flat_y = lambda z: YB + BT + (z-T-R)
YEND = flat_y(TAB_H[-1]+h)
OUT = [(xp(PX-h-6), 8, 12), (xp(PX+12), -26, 12), (xs(72), -26, 20), (xs(100), -44, 20), (xs(HX+h), -44, 14),
       (xs(HX+h), YEND, r), (xs(HX-h), YEND, r), (xs(HX-h), -8, 5), (xs(SX+h), -8, 8), (xs(SX+h), SY+h, r),
       (xs(56), SY+h, 15), (xs(42), 20, 8), (xp(PX+21), 20, 8), (xp(PX+h), PY+h, 22.4), (xp(PX-h-6), PY+h, 22.4)]   # pad ear 46 wide
HOLES = [(xp(PX), PY), (xs(SX), SY)] + [(xs(HX), flat_y(z)) for z in TAB_H]
ARCS = rounded(OUT)
w = cq.Workplane("XY").moveTo(*ARCS[0][2].toTuple()[:2])
for s_, m_, e_ in ARCS[1:]+ARCS[:1]: w = w.lineTo(s_.x, s_.y).threePointArc((m_.x, m_.y), (e_.x, e_.y))
FLAT = w.close().extrude(T).cut(cq.Workplane("XY").rect(SQ, SQ).extrude(T)).cut(
    cq.Workplane("XY").pushPoints(HOLES).circle(HOLE/2).extrude(T))
def bent():
    B = 500; tx = xs(HX-h)-1e-4
    sweep = lambda s, sel, p, d, a: cq.Workplane(obj=cq.Solid.revolve(s.faces(sel).val(), a, Ve(*p), Ve(*p)+Ve(*d)))
    c = FLAT.intersect(box(PAD_BEND, SUP_BEND, -B, B))
    pad = FLAT.intersect(box(-B, PAD_BEND-BP, -B, B)).translate((BP,0,0))
    arm = FLAT.intersect(box(SUP_BEND+BS, B, -B, B)).cut(box(tx, B, YB, B)).translate((-BS,0,0))
    low = FLAT.intersect(box(tx, B, -B, YB)).translate((-BS,0,0))
    tab = FLAT.intersect(box(tx, B, YB+BT, B)).translate((-BS,-BT,0))
    pt, dt = (0, YB, T+R), (1,0,0)
    hand = arm.union(sweep(low, ">Y", pt, dt, 90)).union(rot(tab, pt, dt, 90))
    ps, pp, d = (SUP_BEND,0,-R), (PAD_BEND,0,T+R), (0,1,0)
    return (c.union(sweep(c, ">X", ps, d, SUP_ANG)).union(rot(hand, ps, d, SUP_ANG))
             .union(sweep(c, "<X", pp, d, PAD_ANG)).union(rot(pad, pp, d, PAD_ANG)))
def side(i=1):
    z = TAB_H[i]
    return {"sup_grip": S(cyl(SX, SY, T, GRIP_D, GRIP_L+EXT_L)), "sup_head": S(cyl(SX, SY, -9, 19, 9)),
      "ham_grip": S(cyl(HX, FACE-GRIP_L, z, GRIP_D, GRIP_L, "y")), "ham_head": S(cyl(HX, FACE+T, z, HEAD_D, HEAD_H, "y")),
      "pad": P(cyl(PX, PY, T+12, PAD_D, PAD_L).edges().fillet(14)), "pad_tube": P(cyl(PX, PY, T, PAD_TUBE, PAD_L+14)),
      "pad_head": P(cyl(PX, PY, -9, 19, 9))}
def hands():
    return {"sup": S(cyl(SX, SY, T+38, GRIP_D+50, 95)), "ham": S(cyl(HX, FACE-96, TAB_H[1], GRIP_D+50, 95, "y"))}
def forearms():
    top = PY-PAD_D/2
    a = Ve(-200, top-32+7, 88); b = Ve(105, FACE-47, 92); d = b-a       # hammer: 64 mm at the pad, 56 mm at the wrist
    return {"sup": cq.Workplane("YZ").center(top-30, 100).circle(30).extrude(245).translate((-200,0,0)),
            "ham": cq.Workplane(obj=cq.Solid.makeCone(32, 28, d.Length, a, d))}
if __name__ == "__main__":
    L = bent(); Rr = mir(L); assert L.solids().size() == 1 and L.val().isValid()
    D = f"{ROOT}/noflip/combo_SC_noflip_"
    cq.exporters.export(L, D+"bracket_left.step")
    cq.exporters.export(cq.Workplane(obj=Rr.val().moved(cq.Location(Ve(0,0,HUB_GAP)))), D+"bracket_right.step")
    dxf(D+"flat_reference.dxf", [((PAD_BEND-BP/2,-26),(PAD_BEND-BP/2,20)), ((SUP_BEND+BS/2,-26),(SUP_BEND+BS/2,20)),
        ((xs(HX-h),YB+BT/2),(xs(HX+h),YB+BT/2))], ARCS, HOLES)
    g = cq.importers.importDXF(D+"flat_reference.dxf", exclude=["BEND"]).faces().vals()[0].Area()
    assert abs(g-FLAT.faces("<Z").val().Area()) < 1
    a = cq.Assembly(name="combo_SC_noflip"); a.add(L, name="bracket_left"); a.add(Rr, name="bracket_right"); a.add(hub(), name="swivel_approx")
    for k, s in side().items(): a.add(s, name=k+"_L"); a.add(mir(s), name=k+"_R")
    a.export(D+"assembly.step")
    b = L.val().BoundingBox(); gap = lambda p, q: p.val().distance(q.val()); iv = lambda p, q: sum(s.Volume() for s in p.intersect(q).solids().vals())
    print("mass %.2f kg bbox %.0f x %.0f x %.0f flat diff %.2f%%" % (L.val().Volume()*7.85e-6, b.xlen, b.ylen, b.zlen, 100*(FLAT.val().Volume()/L.val().Volume()-1)))
    H, F = hands(), forearms()
    for i in range(3):
        s = side(i); n = list(s)
        for j, x in enumerate(n):
            if iv(L, s[x]) > .5: print("CLASH bracket", x)
            for y in n[j+1:]:
                if {x,y} != {"pad","pad_tube"} and iv(s[x], s[y]) > .5: print("CLASH", x, y)
        print("hole", i+1, "sup fist: to bracket %.1f, hammer grip %.1f, hammer head %.1f" % (gap(H["sup"],L), gap(H["sup"],s["ham_grip"]), gap(H["sup"],s["ham_head"])))
    s = side()
    print("hammer fist: to bracket %.1f, to sup grip %.1f" % (gap(H["ham"],L), gap(H["ham"],s["sup_grip"])))
    print("hammer forearm: to sup bar %.1f, to bracket %.1f, to pad %.1f (0 = touching), overlap with pad %.0f mm3" % (gap(F["ham"],s["sup_grip"]), gap(F["ham"],L), gap(F["ham"],s["pad"]), iv(F["ham"],s["pad"])))
    print("left to right bracket min gap %.1f; swivel to bolt heads %.1f" % (gap(L,Rr), min(gap(hub(),s[k]) for k in ("sup_head","pad_head"))))
    tot = 500.; hx = S(cyl(HX,FACE,TAB_H[1],1,1,"y")).val().Center().x
    for m, x in (("sup", 79.4), ("ham", hx)):
        hf = tot*80.2/(x+80.2); pf = tot-hf
        o = {"pad ear bending": 6*pf*(T+12+PAD_L/2)/(46*T*T), "pad arm twist": 27**.5*pf*(T+12+PAD_L/2)/(46*T*T)}
        o.update({"hand arm twist": 27**.5*hf*(T+85)/(46*T*T)} if m=="sup" else {"tab root bending": 6*hf*(TAB_H[2]-T)/(W*T*T), "neck twist": 27**.5*hf*TAB_H[2]/(36*T*T)})
        print(m, "reach %.0f hand %.0f N pad %.0f N |" % (x, hf, pf), ", ".join("%s %.0f MPa SF %.1f" % (k,v,250/v) for k,v in o.items()))
