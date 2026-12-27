"""Weakest straight cut between the pad bolt and the swivel, measured on the real flat outline (hand formulas, not FEA).
Pad force acts about 107 mm out from the plate, so every cut sees bending + twist at once. 1000 N cable load, 2 brackets."""
import sys, numpy as np, build_noflip as N
from build_noflip import *
def weakest(L=None, R=None, low=None, y0=14, share=.69, F=500., clamp=11.):
    "L, R: ear edges relative to the hole"
    out = [Ve(*p[:2]) for p in N.OUT]
    if L: out[0].x = out[-1].x = xp(PX+L); out[-2].x = xp(PX+R); out[-3].x = xp(PX+R+1); out[1].x = xp(PX+low); out[0].y = y0
    pts = np.array([(e.x,e.y) for a,_ in ((p,0) for p in out) for e in [a]]); hub_ = np.array([0.,0.]); c = np.array([xp(PX),PY])
    M = share*F*(T+12+PAD_L/2); best = (1e9,)
    mid = np.array([c[0]+4, 0.]); path = np.concatenate([np.linspace(c,mid,80),np.linspace(mid,hub_,120)[1:]])
    a, b = pts, np.roll(pts,-1,0); arc = lambda p,u: ((a-p)@np.array([-u[1],u[0]]), (b-p)@np.array([-u[1],u[0]]))
    for ang in np.radians(np.arange(0,180,2)):
        u = np.array([np.cos(ang),np.sin(ang)]); n = np.array([-u[1],u[0]])
        for p in path:                                                       # path runs through solid steel from hole to swivel
            if abs((c-p)@n) < clamp or abs((hub_-p)@n) < 9: continue        # clamped under bolt head / swivel
            da, db = arc(p,u); k = da*db < 0; q = a[k]+(b[k]-a[k])*(da[k]/(da[k]-db[k]))[:,None]; t = np.sort((q-p)@u)
            assert (t>0).sum()%2 == 1 and (t<0).sum()%2 == 1, "point left the plate"
            lo, hi = t[t<0][-1], t[t>0][0]; e = path-p; sd = e@n; al = e@u; x = np.nonzero(sd[:-1]*sd[1:]<0)[0]
            if sum(lo < al[m] < hi for m in x) % 2 == 0 and not np.any(np.abs(sd)<1e-9): continue
            if sum(lo < al[m] < hi for m in x if np.hypot(*e[m]) > 3) % 2: continue   # re-crosses the path: does not separate the holes
            w = t[t>0][0]-t[t<0][-1]
            sb, tt = 6*M*abs(u[0])/(w*T*T), 3*M*abs(u[1])/(w*T*T); sf = 250/np.hypot(sb,3**.5*tt)
            if sf < best[0]: best = (round(sf,2), "cut %.0f mm wide at %.0f deg through (%.0f, %.0f)"%(w,np.degrees(ang),*p))
    return best
if __name__ == "__main__":
    print("current outline: hammer", weakest(), "| supination", weakest(share=.57))
    if "-scan" in sys.argv:         # ear left/right edge, lower corner x (all relative to the hole), y where the slant starts
        for v in ((-20,20,6,14),(-25,25,-5,10),(-26,26,-8,8),(-28,28,-5,10),(-28,28,-10,5),(-30,28,-8,8)): print("ear", v, weakest(*v))
