"""Range of motion of a standing low-pulley curl, side view. Real attachment geometry, simplified body.
Elbow flexion 0 = straight arm. Upper arm tilt = degrees forward of vertical. Attachment is fixed to the forearm."""
import numpy as np, functools
from build_noflip import *
LU, BODY, NATURAL = 325., 110., 142.      # shoulder-elbow; body front ahead of the shoulder joint; free elbow flexion (typical)
LF, ARM = 360., 360.                      # elbow to middle of grip (measured by the user); flexed upper-arm circumference (assumed)
SOFT = 15.                                # foam + muscle squash between first touch and firm stop
PULLEY = np.array([700., -1280.])         # low pulley from the shoulder joint: 0.7 m in front, about 15 cm off the floor
arr = lambda v: np.array([v.x, v.y, v.z])
def samp(f, x, y, z, d, l, axis="z", n=30):
    "surface points of a cylinder, placed with the same transform as the solid"
    a = arr(f(cyl(x,y,z,1,1e-3,axis)).val().Center()); b = arr(f(cyl(x,y,z,1,2*l,axis)).val().Center()); u = (b-a)/np.linalg.norm(b-a)
    e = np.cross(u,[1,0,0] if abs(u[0])<.9 else [0,1,0]); e /= np.linalg.norm(e); g = np.cross(u,e); t = np.linspace(0,2*np.pi,73)
    return np.concatenate([a+u*s+d/2*(np.outer(np.cos(t),e)+np.outer(np.sin(t),g)) for s in np.linspace(0,l,n)])
def parts(q, i=1):
    z = TAB_H[i]
    v, _ = bent_solid.tessellate(1,.2)
    return {"pad":samp(P,q,PY,T+12,PAD_D,PAD_L), "sup handle":samp(S,SX,SY,T,GRIP_D,GRIP_L+EXT_L),
            "hammer handle":samp(S,HX,FACE-GRIP_L,z,GRIP_D,GRIP_L,"y"), "bracket":np.array([arr(p) for p in v])}
bent_solid = bent().val()
@functools.lru_cache(None)
def axis(mode):
    "grip centre and forearm direction in the attachment frame, from the same forearm used in the other checks"
    if mode=="ham":
        g = arr(S(cyl(HX,FACE-48,TAB_H[1],1,1e-3,"y")).val().Center())[:2]; d = np.array([HX-32+200, FACE-47-(PY-PAD_D/2-25)])
    else:
        g = np.array([79.4, PY-PAD_D/2-30]); d = np.array([1.,0.])
    return g, d/np.linalg.norm(d)
@functools.lru_cache(None)
def sup_grip():
    a,b = (arr(S(cyl(SX,SY,z,1,1e-3)).val().Center()) for z in (0,150)); return (a+(b-a)*(88-a[2])/(b[2]-a[2]))[:2]
@functools.lru_cache(None)
def pad_centre(q): return arr(P(cyl(q,PY,T+12+75.5,1,1)).val().Center())[:2]
def pose(p, th, tilt, mode="ham", lf=LF):
    g,d = axis(mode); n = np.array([-d[1],d[0]]); r = np.asarray(p)[...,:2]-(g-lf*d); a,b = np.radians(tilt), np.radians(tilt+th)
    E = LU*np.array([np.sin(a),-np.cos(a)])
    return E + np.outer(r@d,[np.sin(b),-np.cos(b)]).reshape(r.shape) + np.outer(r@n,[np.cos(b),np.sin(b)]).reshape(r.shape), E
def gaps(pt, th, tilt, mode="ham", lf=LF, arm=ARM):
    "smallest distance attachment to upper arm and to the body front, with the part that gives it"
    A, B = [], []
    for k,p in pt.items():
        w,E = pose(p,th,tilt,mode,lf); u = -E/LU; s = np.clip((w-E)@u, 60, LU)   # muscle belly starts 60 mm above the elbow
        c = E+s[:,None]*u; dz = p[:,2]-88
        A.append((np.min(np.sqrt(((w-c)**2).sum(1)+dz**2))-arm/2/np.pi, k)); m = p[:,2]<170; B.append((w[m,0].min()-BODY, k))
    return min(A), min(B)
TH = np.arange(0,146,1.)
def limits(pt, tilt, soft, body_soft=8., **kw):
    g = [gaps(pt,t,tilt,**kw) for t in TH]; mid = 75
    ok = np.array([a[0]>-soft and b[0]>-body_soft for a,b in g]); 
    if not ok[mid]: return None
    lo = mid; hi = mid
    while lo>0 and ok[lo-1]: lo -= 1
    while hi<len(TH)-1 and ok[hi+1]: hi += 1
    why = lambda j, d: "none" if j in (0,len(TH)-1) else ("biceps/"+g[j+d][0][1] if g[j+d][0][0]<=-soft else "body/"+g[j+d][1][1])
    return TH[lo], why(lo,-1), min(TH[hi],NATURAL), why(hi,1)
def load(th, tilt, q, mode="ham", lf=LF, pulley=PULLEY):
    "elbow lever arm (mm) and pad force per unit cable force"
    o,E = pose(np.zeros((1,2)),th,tilt,mode,lf); o = o[0]; f = pulley-o; f /= np.linalg.norm(f); r = o-E
    lever = -(r[0]*f[1]-r[1]*f[0]); g = axis(mode)[0] if mode=="ham" else sup_grip(); G = pose(g[None],th,tilt,mode,lf)[0][0]
    pc = pad_centre(q); Pw = pose(pc[None],th,tilt,mode,lf)[0][0]; b = np.radians(tilt+th); N = np.array([np.cos(b),np.sin(b)])
    cr = lambda a,b: a[0]*b[1]-a[1]*b[0]
    return lever, -cr(o-G,f)/cr(Pw-G,N)
if __name__ == "__main__":
    import sys
    F, Q = parts(PADS[0]), parts(PADS[1]); m = sys.argv[1] if len(sys.argv)>1 else "ham"; f = lambda r: r and (float(r[0]),r[1],float(r[2]),r[3])
    print(m,"FRONT HOLE: tilt | firm stop | first touch")
    for tilt in (0,10,15,20,25,30,40): print(tilt, f(limits(F,tilt,SOFT,mode=m)), "| touch", f(limits(F,tilt,0.,0.,mode=m)))
    print("rear hole, tilt 20/30/40:", *[f(limits(Q,t,SOFT,mode=m)) for t in (20,30,40)])
    print("biceps limit only:"); big = 60
    for lf in (345,360,375): print("  elbow-grip %d, arm 32/36/40 cm:"%lf, *[limits(F,big,SOFT,lf=lf,arm=a,mode=m)[2] for a in (320,360,400)])
    for lf in (350,370): print("  tilt 20, elbow-grip %d, arm 32/36/40 cm:"%lf, *[f(limits(F,20,SOFT,lf=lf,arm=a,mode=m)) for a in (320,360,400)])
    for px in (400,700,1000):
        c = np.array([load(t,20,PADS[0],m,pulley=np.array([px,-1280.])) for t in TH]); print("pulley %d: pads load from %d, peak at %d, at 119/130/140: %s %% of peak" % (px,TH[np.argmax(c[:,1]>0)],TH[c[:,0].argmax()],np.round(100*c[[119,130,140],0]/c[:,0].max())))
