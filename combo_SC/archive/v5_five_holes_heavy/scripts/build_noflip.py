"""combo_SC FINAL bracket: v6 supination geometry + hammer tab beyond the supination bar,
one pad position, sized for Rogue H-5 28.5 mm handles (mm).
Same frame as build_combo.py. +y is up in BOTH grips; the attachment is never turned over."""
from build_combo import (T, R, SQ, HOLE, TAB_H, W, GRIP_L, EXT_L, PAD_D, PAD_L, PAD_TUBE, HUB_GAP, HEAD_H, HEAD_D,
    BP, BS, BT, PAD_BEND, PAD_ANG, SUP_ANG, ROOT, P, xs, xp, rounded, box, rot, cyl, mir, hub, dxf, Ve, cq, math)
SUP_BEND = 34.
S = lambda s: rot(s, (SUP_BEND, 0, -R), (0, 1, 0), SUP_ANG)
TAB_H = (55.7, 80.6, 105.5, 130.4, 155.3)  # hammer width holes, distance out from the plate
LOAD_Z = 155.                              # worst case: forearm this far out on the pad (widest hammer hole)
GRIP_D = 28.5                              # Rogue H-5
PX, PY, SX, SY = -67.3, 39., 67.5, 10.     # pad hole: 140 mm from the supination grip at the forearm
HX, FACE = SX + 58, 2.0                    # hammer hole line; tab face the hammer grip hangs from
YB = FACE - R; h = W/2; r = h-.05; TI, TO = 15., 25.   # tab reaches 15 toward the supination grip, 25 away
flat_y = lambda z: YB + BT + (z-T-R)
YEND = flat_y(TAB_H[-1]+h)
EARS, LOW = (38., 34.), -44.               # pad end: mm behind / ahead of the hole; bottom edge
#                                 # half width of the pad end: keeps the strength up, see pad_end_strength.py
OUT = [(xp(PX-EARS[0]), 5, 12), (xp(PX-8), LOW, 14), (xs(HX+TO), LOW, 14),
       (xs(HX+TO), YEND, r), (xs(HX-TI), YEND, r), (xs(HX-TI), -8, 5), (xs(SX+h), -8, 8), (xs(SX+h), SY+h, r),
       (xs(56), SY+h, 15), (xs(42), 20, 8), (xp(PX+EARS[1]+1), 20, 8), (xp(PX+EARS[1]), PY+h, r), (xp(PX-EARS[0]), PY+h, r)]
HOLES = [(xp(PX), PY)] + [(xs(SX), SY)] + [(xs(HX), flat_y(z)) for z in TAB_H]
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
    arm = FLAT.intersect(box(SUP_BEND+BS, B, -B, B)).cut(box(tx, B, YB, B)).translate((-BS,0,0))
    low = FLAT.intersect(box(tx, B, -B, YB)).translate((-BS,0,0))
    tab = FLAT.intersect(box(tx, B, YB+BT, B)).translate((-BS,-BT,0))
    pt, dt = (0, YB, T+R), (1,0,0)
    hand = arm.union(sweep(low, ">Y", pt, dt, 90)).union(rot(tab, pt, dt, 90))
    ps, pp, d = (SUP_BEND,0,-R), (PAD_BEND,0,T+R), (0,1,0)
    return (c.union(sweep(c, ">X", ps, d, SUP_ANG)).union(rot(hand, ps, d, SUP_ANG))
             .union(sweep(c, "<X", pp, d, PAD_ANG)).union(rot(pad, pp, d, PAD_ANG)))
def side(i=1, PX=PX):
    z = TAB_H[i]
    return {"sup_grip": S(cyl(SX, SY, T, GRIP_D, GRIP_L+EXT_L)), "sup_head": S(cyl(SX, SY, -9, 19, 9)),
      "ham_grip": S(cyl(HX, FACE-GRIP_L, z, GRIP_D, GRIP_L, "y")), "ham_head": S(cyl(HX, FACE+T, z, HEAD_D, HEAD_H, "y")),
      "pad": P(cyl(PX, PY, T+12, PAD_D, PAD_L).edges().fillet(14)), "pad_tube": P(cyl(PX, PY, T, PAD_TUBE, PAD_L+14)),
      "pad_head": P(cyl(PX, PY, -9, 19, 9))}
def hands():
    return {"sup": S(cyl(SX, SY, T+38, GRIP_D+50, 95)), "ham": S(cyl(HX, FACE-96, TAB_H[1], GRIP_D+50, 95, "y"))}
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
    dxf(C+"flat_reference.dxf", [((PAD_BEND-BP/2,LOW),(PAD_BEND-BP/2,20)), ((SUP_BEND+BS/2,LOW),(SUP_BEND+BS/2,20)),
        ((xs(HX-TI),YB+BT/2),(xs(HX+TO),YB+BT/2))], ARCS, HOLES)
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
        c = S(cyl(HX,FACE-48,z,1,1,"y")).val().Center(); print("hammer hole %.1f: grip centre to grip centre %.0f mm, pad to hand %.0f mm" % (z, 2*(c.z-c0), c.x-P(cyl(PX,PY,c.z,1,1)).val().Center().x))
    s = side()
    print("sup fist: to bracket %.1f, hammer grip %.1f, hammer bolt head %.1f" % (gap(H["sup"],L), gap(H["sup"],s["ham_grip"]), gap(H["sup"],s["ham_head"])))
    print("hammer fist: to bracket %.1f, to sup grip %.1f" % (gap(H["ham"],L), gap(H["ham"],s["sup_grip"])))
    print("bracket to bracket %.1f; bolt heads to swivel %.1f" % (gap(L,Rr), min(gap(hub(),s[k]) for k in ("sup_head","pad_head"))))
    hx = S(cyl(HX,FACE,TAB_H[1],1,1,"y")).val().Center().x; tot = 500.
    for q in (PX,):
        for m, x in (("sup", 79.4), ("ham", hx)):
            lp = -q-6.7; hf = tot*lp/(x+lp); pf = tot-hf; z = LOAD_Z       # 6.7: pad axis shift at the forearm
            o = {"pad ear bending": 6*pf*z/(sum(EARS)*T*T), "pad arm twist": 27**.5*pf*z/((20-LOW)*T*T)}
            o.update({"hand arm twist": 27**.5*hf*(T+85)/(46*T*T)} if m=="sup" else {"tab root bending": 6*hf*(TAB_H[-1]-T)/(W*T*T), "neck twist": 27**.5*hf*TAB_H[-1]/(36*T*T)})
            print("pad %.0f %s: distance %.0f, pads %.0f%% |" % (q, m, x+lp, 100*pf/tot), ", ".join("%s SF %.1f" % (k,250/v) for k,v in o.items()))
