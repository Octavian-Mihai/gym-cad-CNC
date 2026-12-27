"""Weakest straight cut on every load path, measured on the real flat outline. Hand formulas (bending + twist), not FEA.
1000 N (about 100 kg) steady cable load over 2 brackets, 250 MPa yield. Forearms / hands LOAD_Z out from the plate = widest hammer hole."""
import sys, numpy as np
from build_noflip import *
def weakest(o, path, M, clamp0, clamp1=9.):
    a = np.array([p[:2] for p in o]); b = np.roll(a,-1,0); P0, P1 = np.array(path[0],float), np.array(path[-1],float); best = (1e9,"")
    pts = np.concatenate([np.linspace(p,q,40) for p,q in zip(path[:-1],path[1:])])
    for ang in np.radians(np.arange(.37,180,2)):
        u = np.array([np.cos(ang),np.sin(ang)]); n = np.array([-u[1],u[0]])
        for p in pts:
            if abs((P0-p)@n) < clamp0 or abs((P1-p)@n) < clamp1: continue
            da, db = (a-p)@n, (b-p)@n; k = da*db < 0; q = a[k]+(b[k]-a[k])*(da[k]/(da[k]-db[k]))[:,None]; t = np.sort((q-p)@u)
            assert (t>0).sum()%2 == 1 and (t<0).sum()%2 == 1, ("path left the plate", p)
            lo, hi = t[t<0][-1], t[t>0][0]
            sd = (pts-p)@n; al = (pts-p)@u; x = [m for m in range(len(sd)-1) if sd[m]*sd[m+1] < 0 and lo < al[m] < hi]
            on = np.nonzero(np.abs(sd)<1e-6)[0]
            if (len(x)+(1 if len(on) else 0))%2 == 0: continue                 # cut does not separate the load from the swivel
            w = hi-lo; sf = 250/np.hypot(6*M*abs(u[0])/(w*T*T), 27**.5*M*abs(u[1])/(w*T*T))
            if sf < best[0]: best = (float(sf), "%.0f mm wide at %.0f deg near (%.0f, %.0f)"%(w,np.degrees(ang),*p))
    return best
def report(o=OUT, tab=TI+TO, F=500., z=LOAD_Z, zs=T+85):
    lp = -PX-6.7; hs, hh = lp/(79.4+lp), lp/(HX+9+lp); hub_ = (0.,0.); ear = (xp(PX),PY)
    pad = [ear,(xp(PX)+4,0.),hub_]; sup = [(xs(SX),SY),(xs(SX)-10,-5.),(30.,0.),hub_]; ham = [(xs(HX),YB),(xs(HX),-20.),(xs(HX-24),-20.),(xs(60),-8.),(30.,0.),hub_]
    r_ = {"pad arm, hammer":weakest(o,pad,(1-hh)*F*z,11), "pad arm, supination":weakest(o,pad,(1-hs)*F*z,11),
          "supination arm":weakest(o,sup,hs*F*zs,11), "hammer arm":weakest(o,ham,hh*F*TAB_H[-1],.5)}
    for i,zz in enumerate((T,)+TAB_H[:-1]):
        net = tab-(HOLE if i else 0); r_["hammer tab at "+("hole %d"%i if i else "bend")] = (250*net*T*T/6/(hh*F*(TAB_H[-1]-zz)), "%.0f mm of steel"%net)
    return r_
if __name__ == "__main__":
    for k,v in report().items(): print("%-26s SF %.2f  %s"%(k,*v))
