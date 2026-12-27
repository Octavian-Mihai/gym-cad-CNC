"""Fit check of the proposal. Exports nothing to the order folder."""
from build_noflip import *
L = bent(); assert L.solids().size()==1 and L.val().isValid()
gap = lambda p,q: p.val().distance(q.val()); iv = lambda p,q: sum(s.Volume() for s in p.intersect(q).solids().vals())
print("valid single solid, %.2f kg, flat vs folded volume %.2f%%"%(L.val().Volume()*7.85e-6,100*(FLAT.val().Volume()/L.val().Volume()-1)))
F,H = forearms(),hands()
for i in range(5):
    s = side(i); n = list(s); bad = [x for x in n if iv(L,s[x])>.5]+[(x,y) for j,x in enumerate(n) for y in n[j+1:] if {x,y}!={"pad","pad_tube"} and iv(s[x],s[y])>.5]
    fist = S(Z_(cyl(HX,FACE-96,TAB_H[i],GRIP_D+50,95,"y"))); arm = F["ham"].translate((0,0,fist.val().Center().z-F["ham"].val().Center().z))
    print("hole",i+1,"clashes:",bad or "none","| forearm to sup handle %.1f | hammer fist to sup handle %.1f | sup fist: bracket %.1f, hammer handle %.1f, bolt %.1f"%(gap(arm,s["sup_grip"]),gap(fist,s["sup_grip"]),gap(H["sup"],L),gap(H["sup"],s["ham_grip"]),gap(H["sup"],s["ham_head"])))
c = S(Z_(cyl(HX,FACE-48,TAB_H[1],1,1,"y"))).val().Center(); print("hand centre %.0f mm from swivel level, x %.0f; forearm slope %.1f deg"%(c.y,c.x,math.degrees(math.atan2(PY-PAD_D/2-25-FACE+47,HX-32+200))))
