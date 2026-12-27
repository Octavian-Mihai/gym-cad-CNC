"""Rebuild close_grip_cable_attachment_flat.dxf with every bend fully supported for >= MINFL mm on both sides (Laseo 3/16" HR (4.775 mm): min flange 1.000" = 25.4 mm, die 40 mm, feature-to-bend 20 mm).
usage: python build_v2.py [yb yt rn out.dxf]"""
import os, sys, math, numpy as np, ezdxf
from shapely.geometry import LineString, Polygon, Point
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","close_grip_cable_attachment_flat.dxf")
ORIG=dict(yb=-12.5,yt=122.40198321586247,rn=10.0)
A0=np.array([49.0817003457944,-9.21874642371752]); A1=np.array([95.72616848851618,28.050183622360848])
d=(A1-A0)/np.linalg.norm(A1-A0); nrm=np.array([-d[1],d[0]])
U0=np.array([75.75116848851312,53.050183622351696]); E0=np.array([96.5113244989029,35.07752522778552])
def inter(p,u,q,v): t=np.linalg.solve(np.array([u,-v]).T,q-p)[0]; return p+t*u
def build(yb,yt,rn,rbase=15.0,rtip=5.0):
    xb=inter(A0,d,np.array([0,yb]),np.array([1,0]))[0]
    C1=np.array([xb,yb]); Ce1=inter(A0,d,E0,nrm); Ce2=inter(U0,d,E0,nrm); Cn=inter(U0,d,np.array([15.0,0]),np.array([0,1.0]))
    R=[(C1,rbase),(np.array([-xb,yb]),rbase)]  # placeholder, order set below
    mir=lambda p: np.array([-p[0],p[1]])
    V=[(mir(C1),rbase),(C1,rbase),(Ce1,rtip),(Ce2,rtip),(Cn,rn),(np.array([15.0,yt]),0.0),(np.array([-15.0,yt]),0.0),(mir(Cn),rn),(mir(Ce2),rtip),(mir(Ce1),rtip)]
    pts=[]; n=len(V)
    for i,(v,r) in enumerate(V):
        p=V[i-1][0]; q=V[(i+1)%n][0]
        if r==0: pts.append([v[0],v[1],0.0]); continue
        u1=(v-p)/np.linalg.norm(v-p); u2=(q-v)/np.linalg.norm(q-v)
        al=math.acos(np.clip(u1@u2,-1,1)); sg=1 if u1[0]*u2[1]-u1[1]*u2[0]>0 else -1
        s=r*math.tan(al/2); Ti=v-u1*s; To=v+u2*s
        pts.append([Ti[0],Ti[1],sg*math.tan(al/4)]); pts.append([To[0],To[1],0.0])
    # top arc: vertex (15,yt) -> (-15,yt) is a CCW semicircle
    for p in pts:
        if abs(p[0]-15)<1e-9 and abs(p[1]-yt)<1e-9: p[2]=1.0
    return pts
def write(pts,yt,out):
    d_=ezdxf.new("R2010",setup=False); d_.header["$INSUNITS"]=4; d_.header["$MEASUREMENT"]=1
    d_.layers.add("CUT",color=7); d_.layers.add("BEND",color=1); m=d_.modelspace()
    m.add_lwpolyline([(p[0],p[1],0,0,p[2]) for p in pts],format="xyseb",close=True,dxfattribs={"layer":"CUT"})
    for x,y,r in ((0,0,6.35),(77.14492111112028,33.683779467809934,6.35),(-77.1449211111138,33.68377946780972,6.35),(0,yt,7.5)):
        m.add_circle((x,y),r,dxfattribs={"layer":"CUT"})
    for a,b in (((58.55354416338702,-1.6507432134524196),(38.57855025925889,23.349249157147298)),((-38.57854416336635,23.349256786541364),(-58.553538067494486,-1.6507355840583529)),
                ((-15,45.56069664275986),(15,45.56069664275986)),((-15,94.34034318868162),(15,94.34034318868162))):
        m.add_line(a,b,dxfattribs={"layer":"BEND"})
    d_.saveas(out)
if __name__=="__main__":
    a=sys.argv[1:]; yb,yt,rn,out=(float(a[0]),float(a[1]),float(a[2]),a[3]) if a else (ORIG["yb"],ORIG["yt"],ORIG["rn"],"_orig_rebuild.dxf")
    write(build(yb,yt,rn),yt,out); print("wrote",out)
