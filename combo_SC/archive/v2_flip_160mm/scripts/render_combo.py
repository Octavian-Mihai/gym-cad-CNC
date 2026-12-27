"""Preview renders + forearm clearance check for combo_SC."""
from build_combo import *
from rend import png
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PV = f"{ROOT}/previews/"
L = bent(); s = side()
ST, GR, PD, HB, SK = (.35,.42,.52), (.62,.6,.72), (.12,.12,.13), (.8,.68,.3), (.9,.68,.55)
def rodx(y, z, d, x0, x1): return cq.Workplane("YZ").center(y, z).circle(d/2).extrude(x1-x0).translate((x0,0,0))
arm = {"sup": rodx(-52.5-30, 100, 60, -200, SUP_X-23), "ham": rodx(32.5+33, 88, 64, -200, SUP_X-23)}
H = hands()
for k, a in arm.items():
    print(k, "forearm to bracket %.1f, to hub %.1f, to pad %.1f" % tuple(a.val().distance(q.val()) for q in (L, hub(), s["pad"])),
          "| to idle grip %.1f" % a.val().distance(s["ham_grip" if k=="sup" else "sup_grip"].val()))
col = lambda k: PD if k=="pad" else GR if "grip" in k or "tube" in k else (.2,.2,.2)
def scene(mode, skin=True):
    out = []
    items = [(L,ST,1)] + [(q, col(k), 1) for k, q in s.items()]
    if skin: items += [(arm[mode],SK,.45),(H[mode],SK,.45)]
    items += [(mir(q),c,o) for q,c,o in items]
    hb = hub() if mode=="sup" else hub().rotate((0,0,0),(0,0,1),180)
    items += [(hb,HB,1)]
    for q,c,o in items:
        if mode=="ham": q = q.rotate((0,0,0),(1,0,0),180)
        out.append((q.val(),c,o))
    return out
iso, side_v = ((.75,.6,.8),(0,1,0)), ((0,0,1),(0,1,0))
for m, n in (("sup","1_supination_mode"),("ham","2_hammer_mode")):
    png(scene(m), PV+n+".png", [side_v, iso], (900,800))
png(scene("sup", False), PV+"3_assembly.png", [((.6,.55,.9),(0,1,0)), ((0,1,0),(-1,0,0))], (900,800))
png([(L.val(),(.45,.55,.7),1)], PV+"4_bracket_left.png", [side_v, ((0,-1,0),(0,0,1)), ((.6,.5,.9),(0,1,0))], (700,600))
