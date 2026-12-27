"""Triceps pushdown on a high pulley: original brackets vs the combined one, side view.
The attachment is turned over: pads under the forearms, cable up between them. Elbow bend 0 = straight arm.
World frame: shoulder joint at the origin, x forward, y up."""
import numpy as np, rom_compare as RC, rom_hammer as R
from rom_hammer import LU, LF, BODY, NATURAL, PX
HIP, LEG, SOFTB = 500., 100., 8.      # shoulder to hip; thigh front ahead of the hip joint; same squash as in the curl simulation
TH = np.arange(0,143,1.)
def setups():
    out = {}
    for m in ("ham","sup"):
        F,f,sol = RC.old(m); out[m,"original"] = (F,f,[(k,RC.D.tris(s),c) for k,s,c in sol]); out[m,"new"] = (RC.newF,RC.NEW,RC.newC)
    return out
def pose(p, th, tilt, f, m):
    "attachment frame to world; +y of the attachment points to the underside of the forearm"
    g,d = f["axis"](m); n = np.array([-d[1],d[0]]); r = np.asarray(p,float)[...,:2]-(g-LF*d); a,b = np.radians(tilt), np.radians(tilt+th)
    E = LU*np.array([np.sin(a),-np.cos(a)]); return E+(r@d)[...,None]*np.array([np.sin(b),-np.cos(b)])-(r@n)[...,None]*np.array([np.cos(b),np.sin(b)]), E
def body(w, lean):
    "distance in front of the torso (leaning forward by lean) or the legs"
    c,s = np.cos(np.radians(lean)), np.sin(np.radians(lean)); fx = w@np.array([c,-s])-BODY; up = w@np.array([s,c]); hip = -HIP*np.array([s,c])
    return np.where(up>-HIP, fx, np.inf), np.where(w[...,1]<hip[1], w[...,0]-hip[0]-LEG, np.inf)
def gap(F, th, tilt, lean, f, m):
    best = []
    for k,p in F.items():
        w,_ = pose(p[p[:,2]<170],th,tilt,f,m); t,l = body(w,lean); best += [(t.min(),"torso/"+k),(l.min(),"legs/"+k)]
    return min(best)
def limits(F, tilt, lean, f, m, soft=SOFTB):
    g = [gap(F,t,tilt,lean,f,m) for t in TH]; ok = [x[0]>-soft for x in g]; mid = 75
    if not ok[mid]: return None
    lo = hi = mid
    while lo>0 and ok[lo-1]: lo -= 1
    while hi<len(TH)-1 and ok[hi+1]: hi += 1
    return lo, "none" if lo==0 else g[lo-1][1], hi, "none" if hi==len(TH)-1 else g[hi+1][1]
def load(th, tilt, f, m, pulley):
    "elbow lever arm (mm) and pad force per unit cable force"
    o,E = pose(np.zeros(2),th,tilt,f,m); u = pulley-o; u /= np.linalg.norm(u); cr = lambda a,b: a[0]*b[1]-a[1]*b[0]
    G = pose(f["axis"](m)[0] if m=="ham" else f["sup"](),th,tilt,f,m)[0]; Q = pose(f["pad"](PX),th,tilt,f,m)[0]; b = np.radians(tilt+th); N = -np.array([np.cos(b),np.sin(b)])
    return cr(o-E,u), -cr(o-G,u)/cr(Q-G,N)
if __name__ == "__main__":
    S = setups()
    for (m,n),(F,f,_) in S.items():
        print("==",m,n)
        for lean in (0,10,20,30): print("  lean",lean,{t:limits(F,t,lean,f,m) for t in (0,10,20,30)})
        for px in (200,350,500):
            L = np.array([load(t,10,f,m,np.array([px,650.])) for t in TH]); on = TH[L[:,1]>0]; pk = L[:,0].max()
            print("  pulley %d: pads pressed %s-%s, peak lever %.0f at %d, lever %% at 0/30/60/90/110/120: %s, pad force at 0/60/90: %s"%(px,on.min() if len(on) else None,on.max() if len(on) else None,pk,TH[L[:,0].argmax()],np.round(100*L[[0,30,60,90,110,120],0]/pk),np.round(L[[0,60,90],1],2)))
