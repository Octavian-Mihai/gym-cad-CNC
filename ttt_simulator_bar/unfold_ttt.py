"""Unfold 'triceps_bar_ TTT simulator.dxf' (3D wireframe of a bent U bar) into a flat 2D laser pattern.
Reads the inner-face (face A) edges, builds the flat pattern with Laseo's 1/4" HR bend data. Run with ezdxf+shapely."""
import os, sys, math, numpy as np, ezdxf
from shapely.geometry import Polygon
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","final files/triceps_bar_ TTT simulator.dxf")
OUT="laseo_ttt_bar_flat_x1.dxf"
T=6.35; RI=0.272*25.4; K=0.379                        # Laseo hot-rolled 1/4"
ms=list(ezdxf.readfile(SRC).modelspace())
allp=[]
for e in ms:
    if e.dxftype()=="LINE": allp+= [np.array(e.dxf.start),np.array(e.dxf.end)]
    else: allp+= [np.array(tuple(v.dxf.location)) for v in e.vertices]
allp=np.array(allp)
def pt(x,y,z): d=np.linalg.norm(allp-np.array([x,y,z]),axis=1); assert d.min()<0.05,(x,y,z,d.min()); return allp[d.argmin()]
def poly(i): return np.array([tuple(v.dxf.location) for v in ms[i].vertices])
def orient(P,start):
    return P if np.linalg.norm(P[0]-start)<np.linalg.norm(P[-1]-start) else P[::-1]
# bend axis direction (plan) from the two bend-1 tangent points on the inner face
A1=pt(31.5,-18,0); A2=pt(21.85,18,0)
a_hat=(A2-A1)[:2]; a_hat/=np.linalg.norm(a_hat); b_hat=np.array([-a_hat[1],a_hat[0]])
if b_hat[0]<0: b_hat=-b_hat
print("bend axis plan angle from Y: %.2f deg"%math.degrees(math.atan2(-a_hat[0],a_hat[1])))
BZ=lambda p: np.array([p[:2]@b_hat,p[2]])          # profile coords (b,z)
AA=lambda p: p[:2]@a_hat                           # along-axis coord
# inner-face profile lines (b,z)
S1f=pt(35.83,-18.55,-1.67); S1e=pt(64.62,-21.45,-28.73)       # slope front edge
L1f=pt(66.62,-23.2,-34.25); L1e=pt(59.97,-35.19,-69.79)       # leg front edge
S2b=pt(26.19,17.45,-1.67); S2e=pt(54.97,14.55,-28.73)         # slope back edge
L2b=pt(56.97,12.8,-34.25); L2e=pt(49.39,-0.87,-74.79)         # leg back edge
def line(p,q): u=(BZ(q)-BZ(p)); u/=np.linalg.norm(u); return BZ(p),u
def inter(l1,l2):
    (p,u),(q,v)=l1,l2; t=np.linalg.solve(np.array([u,-v]).T,q-p)[0]; return p+t*u
cr=lambda u,v: u[0]*v[1]-u[1]*v[0]
plate=(np.array([0.0,0.0]),np.array([1.0,0.0]))
slope=line(S1f,S1e); leg=line(L1f,L1e)
# consistency: front/back edges must lie on the same profile line (otherwise the part isn't a simple fold)
for p in (S2b,S2e): assert abs(cr(slope[1],BZ(p)-slope[0]))<0.05
for p in (L2b,L2e): assert abs(cr(leg[1],BZ(p)-leg[0]))<0.05
V1=inter(plate,slope); V2=inter(slope,leg)
ang=lambda u,v: math.acos(np.clip(u@v,-1,1))
th1=ang(plate[1],slope[1]); th2=ang(slope[1],leg[1])
print("bend angles: %.1f, %.1f deg"%(math.degrees(th1),math.degrees(th2)))
D12=np.linalg.norm(V2-V1)
tan1=RI*math.tan(th1/2); tan2=RI*math.tan(th2/2)
BA1=th1*(RI+K*T); BA2=th2*(RI+K*T)
bT=V1[0]-tan1                                  # plate tangent line (b)
s_slope0=BA1; s_slope1=BA1+D12-tan1-tan2; s_leg0=s_slope1+BA2
flat=lambda s,a: (bT+s)*b_hat+a*a_hat           # flat plan coords for the right wing
def on_slope(p):  d=(BZ(p)-V1)@slope[1]; return flat(s_slope0+d-tan1,AA(p))
def on_leg(p):    d=(BZ(p)-V2)@leg[1];   return flat(s_leg0+d-tan2,AA(p))
def edge_at(p,q,which,d):                       # point on the straight edge p->q at profile distance d from the sharp
    base=V1 if which=="s" else V2; u=slope[1] if which=="s" else leg[1]
    dp=(BZ(p)-base)@u; dq=(BZ(q)-base)@u; f=(d-dp)/(dq-dp); r=p+(q-p)*f
    return r
# --- right-wing outline, front (y<0) to back (y>0) ---
def Pfront(): # plate corner on y=-18 at b=bT
    y=-18.0; x=(bT-b_hat[1]*y)/b_hat[0]; return np.array([x,y])
def Pback(): y=18.0; x=(bT-b_hat[1]*y)/b_hat[0]; return np.array([x,y])
f=[Pfront(), on_slope(edge_at(S1f,S1e,"s",tan1)), on_slope(edge_at(S1f,S1e,"s",D12-tan2)),
   on_leg(edge_at(L1f,L1e,"l",tan2))]
c5=orient(poly(5),L1e)                            # rounded front corner of the foot
c5=[on_leg(p) for p in c5]
bot=[on_leg(pt(54.32,-26.7,-81.95)),on_leg(pt(50.04,-10.7,-81.95))]
c2=[on_leg(p) for p in orient(poly(2),pt(50.04,-10.7,-81.95))]
back=[on_leg(edge_at(L2b,L2e,"l",tan2)), on_slope(edge_at(S2b,S2e,"s",D12-tan2)),
      on_slope(edge_at(S2b,S2e,"s",tan1)), Pback()]
# front edge of leg: from tan2 down to the start of the corner arc (L1e)
right=f+c5+bot+c2+back
# the corner polylines already include their own endpoints (L1e etc.); drop exact duplicates
def dedup(P,tol=1e-6):
    out=[P[0]]
    for p in P[1:]:
        if np.linalg.norm(p-out[-1])>tol: out.append(p)
    return out
right=dedup(right)
left=[np.array([-p[0],p[1]]) for p in right[::-1]]
outline=dedup(right+left)
poly_=Polygon(outline)
print("outline valid:",poly_.is_valid,"area %.0f mm2"%poly_.area)
# holes
def fitc(P):
    P=np.array(P); A=np.c_[2*P,np.ones(len(P))]; b=(P**2).sum(1); sol=np.linalg.lstsq(A,b,rcond=None)[0]
    c=sol[:2]; r=math.sqrt(sol[2]+c@c); return c,r
hole_leg=[on_leg(p) for p in poly(9)]; cl,rl=fitc(hole_leg)
hole_pl=[p[:2] for p in poly(92)]; cp,rp=fitc(hole_pl)
holes=[(cp,rp),(cl,rl),(np.array([-cl[0],cl[1]]),rl)]
for c,r in holes: print("hole centre (%.2f,%.2f) dia %.2f"%(c[0],c[1],2*r), "inside outline:",poly_.contains(__import__('shapely.geometry',fromlist=['Point']).Point(c).buffer(r)))
mn=np.array(outline).min(0); mx=np.array(outline).max(0)
print("flat extents: %.1f x %.1f mm"%tuple(mx-mn))
# shift to origin and write DXF
sh=-mn; 
d=ezdxf.new("R2010",setup=False); d.header["$INSUNITS"]=4; d.header["$MEASUREMENT"]=1; d.layers.add("CUT",color=7); m=d.modelspace()
m.add_lwpolyline([tuple(p+sh) for p in outline],close=True,dxfattribs={"layer":"CUT"})
for c,r in holes: m.add_circle(tuple(c+sh),r,dxfattribs={"layer":"CUT"})
d.saveas(OUT)
# bend lines for reference (NOT in the DXF)
bl=[]
for s in (0,s_slope0,s_slope1,s_leg0):
    pass
print("bend zones (flat s from plate tangent): slope %.1f-%.1f, leg starts %.1f; BA %.2f %.2f; straight slope %.1f"%(s_slope0,s_slope1,s_leg0,BA1,BA2,s_slope1-s_slope0))
import json; json.dump({"outline":[list(map(float,p+sh)) for p in outline],"holes":[[list(map(float,c+sh)),float(r)] for c,r in holes],
  "bend_lines_right":[[list(map(float,flat(s,a)+sh)) for a in (-60,60)] for s in (0,BA1,s_slope1,s_leg0)]},open("_geom.json","w"))
# --- Laseo checks (distances measured perpendicular to the bend lines, along b) ---
bhole=cl@b_hat; edge_to_bend=(bhole-(bT+s_leg0))-rl
print("leg hole edge to nearest bend line: %.1f mm (Laseo needs >= %.1f)"%(edge_to_bend,25.0))
print("plate hole edge to bend: %.1f mm"%((bT-0)-rp))
print("straight lengths: plate between bends %.1f, slope %.1f (Laseo min flange 29.3)"%(2*bT,s_slope1-s_slope0))
# --- bend lines (centre of each bend zone), in the DXF's coordinates; reference only ---
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import LineString
cuts=[("bend 1 (right)",BA1/2,math.degrees(th1),1),("bend 2 (right)",s_slope1+BA2/2,math.degrees(th2),1),
      ("bend 1 (left)",BA1/2,math.degrees(th1),-1),("bend 2 (left)",s_slope1+BA2/2,math.degrees(th2),-1)]
rows=[]; fig,ax=plt.subplots(figsize=(15,4.2)); ax.set_aspect("equal")
o=np.array(outline+[outline[0]])+sh; ax.plot(o[:,0],o[:,1],"k-")
for c,r in holes: ax.add_patch(plt.Circle(c+sh,r,fill=False))
for name,s,ang_,sg in cuts:
    p=flat(s,0.0); dirv=a_hat.copy()
    if sg<0: p=np.array([-p[0],p[1]]); dirv=np.array([-dirv[0],dirv[1]])
    seg=LineString([p+dirv*100,p-dirv*100]).intersection(poly_)
    (x0,y0),(x1,y1)=sorted(seg.coords,key=lambda q:q[1])
    xm=np.interp(0.5*(y0+y1),[y0,y1],[x0,x1])+sh[0]
    rows.append((name,xm,ang_,math.degrees(math.atan2(x1-x0,y1-y0)),(x0+sh[0],y0+sh[1]),(x1+sh[0],y1+sh[1])))
    ax.plot([x0+sh[0],x1+sh[0]],[y0+sh[1],y1+sh[1]],"r--"); ax.text(xm,y1+sh[1]+3,"%s\n%.0f°"%(name.split(" (")[0].replace("bend ","B"),ang_),color="r",ha="center",fontsize=9)
ax.set_title("Bend lines (dashed red = centre of each bend zone). All 4 bend the same way: legs fold AWAY from you (down, behind the page).")
fig.savefig("laseo_ttt_bar_flat_preview.png",dpi=80)
with open("ttt_bar_bend_positions.txt","w") as f:
    f.write("Bend lines for laseo_ttt_bar_flat_x1.dxf (mm, DXF coordinates, origin = lower-left of the part's bounding box).\n")
    f.write("Viewed as drawn, ALL bends fold the legs away from you (down / behind the page). Bend lines are slanted ~15 deg from vertical.\n")
    f.write("Bend radius (inside) 6.909 mm, K 0.379, 1/4in HR steel. Bend line = centre of bend zone.\n\n")
    for name,xm,a,sl,p0,p1 in rows:
        f.write("%-15s angle %.0f deg | crosses mid-height at x=%.1f | from (%.1f,%.1f) to (%.1f,%.1f) | %.1f deg from vertical\n"%(name,a,xm,p0[0],p0[1],p1[0],p1[1],sl))
print(open("ttt_bar_bend_positions.txt").read())
