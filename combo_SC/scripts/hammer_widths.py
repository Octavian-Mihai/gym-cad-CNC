"""Clearances at every hammer width hole + picture of the settings."""
from render_final import *
import render_final as RF
c0 = -HUB_GAP/2; H = hands(); gap = lambda p,q: p.val().distance(q.val()); W_ = []
for i,z in enumerate(TAB_H):
    c = S(Z_(cyl(HX,FACE-48,z,1,1,"y"))).val().Center(); w = 2*(c.z-c0); W_.append(w); s = side(i); fist = S(Z_(cyl(HX,FACE-96,z,GRIP_D+50,95,"y")))
    q = Ve(-200,PY-PAD_D/2-25,c.z); e = Ve(HX-32,FACE-47,c.z); arm = cq.Workplane(obj=cq.Solid.makeCone(32,28,(e-q).Length,q,e-q))
    end = P(cyl(PX,PY,T+12+PAD_L,1,.1)).val().Center().z
    print("hole %d: grips %.0f mm apart (%.1f in) | fist to sup handle %.1f, to other hammer fist %.0f | supination fist to hammer handle %.1f, bolt head %.1f | forearm to sup handle %.1f, pad covers forearm by %.0f mm" % (
        i+1,w,w/25.4,gap(fist,s["sup_grip"]),w-GRIP_D-50,gap(H["sup"],s["ham_grip"]),gap(H["sup"],s["ham_head"]),gap(arm,s["sup_grip"]),end-(c.z+32)))
fig, ax = plt.subplots(1,3,figsize=(18,7.6),facecolor="white"); pw,ph = 1100,1000
for a,i in zip(ax,(0,2,4)):
    RF.ACT[:] = [actor(*x) for x in [(L,STEEL),(mir(L),STEEL),(hub(),SWIV)]+[(f(s),col(k)) for k,s in side(i).items() for f in (lambda v:v, mir)]]
    a.imshow(shot((0,1,0),(-1,0,0),(pw,ph))); a.axis("off"); a.set_title("Hole %d: %.0f mm (%.1f in)"%(i+1,W_[i],W_[i]/25.4),fontsize=20,fontweight="bold",color="#1f1f1e")
fig.suptitle("Hammer handle spacing, centre to centre (seen from above)",fontsize=23,fontweight="bold",color="#1f1f1e",y=.98)
fig.text(.5,.03,"Five holes:  "+"   ·   ".join("%d = %.0f mm"%(i+1,w) for i,w in enumerate(W_)),ha="center",fontsize=17,color="#333")
fig.subplots_adjust(.01,.07,.99,.86,.02); fig.savefig(f"{ROOT}/previews/product/hammer_widths.png",dpi=90)
