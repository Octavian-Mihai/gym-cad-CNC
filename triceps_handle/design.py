import cadquery as cq, math
# ALL MM.  Laseo hot-rolled mild steel 3/16": t=0.188"=4.775, inside radius 0.217"=5.512, K=0.431, V-die 1.575"=40 mm
MATERIAL="HR steel 3/16"
t=4.775; ri=5.512; K=0.431; rc=ri+t/2; rn=ri+K*t; w=30.0
# (304 stainless 3/16": ri=6.35, K=0.357)
INCL_L=[90,70,40]; INCL_R=[80,120]
GL=[a/2 for a in INCL_L]; GR=[a/2 for a in INCL_R]
GRIP_L=198.0; GRIP_D=25.0; GAP=GRIP_L+6.0           # 3 mm each end for washers / bend tolerance
tipMin=44.0; hole_d=10.5; axle_d=10.5; axle_from_end=15.0
SEGANG=[("L",g) for g in GL]+[("R",g) for g in GR]
def turns_deg():
    L,R=GL,GR
    return [90-L[0]]+[L[i]-L[i+1] for i in range(len(L)-1)]+[L[-1]+R[0]]+[R[j+1]-R[j] for j in range(len(R)-1)]+[90-R[-1]]
TURN=turns_deg()
def solve_straight():
    tl=[rc*math.tan(math.radians(a)/2) for a in TURN]
    span=lambda s: sum((s+tl[i]+tl[i+1])*math.cos(math.radians(g)) for i,(_,g) in enumerate(SEGANG))
    lo,hi=0,300
    for _ in range(60):
        m=(lo+hi)/2
        if span(m)<GAP+t: lo=m
        else: hi=m
    return lo,tl
STRAIGHT,TLC=solve_straight()
LEN=[STRAIGHT+TLC[i]+TLC[i+1] for i in range(len(SEGANG))]
def verts():
    N=len(GL); pts=[(0.0,0.0)]; cur=(0.0,0.0)
    for g,l in zip(GL[::-1],LEN[:N][::-1]):
        a=math.radians(g); cur=(cur[0]-l*math.cos(a),cur[1]+l*math.sin(a)); pts.insert(0,cur)
    hL=cur[1]; xL=cur[0]; cur=(0.0,0.0)
    for g,l in zip(GR,LEN[N:]):
        a=math.radians(g); cur=(cur[0]+l*math.cos(a),cur[1]+l*math.sin(a)); pts.append(cur)
    hR=cur[1]; xR=cur[0]; ztop=max(hL,hR)+tipMin; xs=-(xL+xR)/2
    pts=[(x+xs,z) for x,z in pts]; pts.insert(0,(pts[0][0],ztop)); pts.append((pts[-1][0],ztop))
    return pts
P=verts(); HS=P[-1][0]
def unit(a,b):
    d=(b[0]-a[0],b[1]-a[1]); L=math.hypot(*d); return (d[0]/L,d[1]/L)
def offset_poly(V,d):                        # offset to the LEFT of travel by d
    out=[]; n=len(V)
    for i in range(n):
        if i==0: u=unit(V[0],V[1]); nr=(-u[1],u[0]); out.append((V[0][0]+nr[0]*d,V[0][1]+nr[1]*d))
        elif i==n-1: u=unit(V[-2],V[-1]); nr=(-u[1],u[0]); out.append((V[-1][0]+nr[0]*d,V[-1][1]+nr[1]*d))
        else:
            u1=unit(V[i-1],V[i]); u2=unit(V[i],V[i+1]); n1=(-u1[1],u1[0]); n2=(-u2[1],u2[0])
            k=d/(1+n1[0]*n2[0]+n1[1]*n2[1]); out.append((V[i][0]+(n1[0]+n2[0])*k,V[i][1]+(n1[1]+n2[1])*k))
    return out
def fillet_path(wp,V,r):                      # continue a path through polyline V with tangent arcs of radius r
    for i in range(1,len(V)-1):
        u1=unit(V[i-1],V[i]); u2=unit(V[i],V[i+1])
        ang=math.acos(max(-1,min(1,u1[0]*u2[0]+u1[1]*u2[1])))
        s=r*math.tan(ang/2)
        a=(V[i][0]-u1[0]*s,V[i][1]-u1[1]*s); b=(V[i][0]+u2[0]*s,V[i][1]+u2[1]*s)
        bis=(u2[0]-u1[0],u2[1]-u1[1]); bl=math.hypot(*bis); bis=(bis[0]/bl,bis[1]/bl)
        d=r/math.cos(ang/2); cen=(V[i][0]+bis[0]*d,V[i][1]+bis[1]*d); m=(cen[0]-bis[0]*r,cen[1]-bis[1]*r)
        wp=wp.lineTo(*a).threePointArc(m,b)
    return wp.lineTo(*V[-1])
def strap_body():
    inner=offset_poly(P,t/2); outer_rev=offset_poly(P[::-1],t/2)       # inner = concave side
    wp=cq.Workplane("XZ").moveTo(*inner[0])
    wp=fillet_path(wp,inner,ri)
    wp=wp.lineTo(*outer_rev[0])
    wp=fillet_path(wp,outer_rev,ri+t)
    return wp.close().extrude(w/2,both=True)
SEGS=[(i,i+1) for i in range(1,len(SEGANG)+1)]
def handle():
    body=strap_body(); info=[]
    tl=[0]+TLC+[0]
    for (i,j) in SEGS:
        u=unit(P[i],P[j]); a=(P[i][0]+u[0]*tl[i],P[i][1]+u[1]*tl[i]); b=(P[j][0]-u[0]*tl[j],P[j][1]-u[1]*tl[j])
        c=((a[0]+b[0])/2,(a[1]+b[1])/2); info.append((c,u)); n=cq.Vector(-u[1],0,u[0])
        body=body.cut(cq.Workplane().add(cq.Solid.makeCylinder(hole_d/2,20.0,cq.Vector(c[0],0,c[1])-n*10,n)))
    ztop=P[0][1]
    for x in (P[0][0],P[-1][0]):
        body=body.cut(cq.Workplane().add(cq.Solid.makeCylinder(axle_d/2,20.0,cq.Vector(x-10,0,ztop-axle_from_end),cq.Vector(1,0,0))))
    return body,info
def bar():
    L=170.0; cx=15-L/2
    b=cq.Workplane("XY").workplane(offset=-t/2).center(cx,0).rect(L,w).extrude(t).edges("|Z").fillet(8)
    for x,d in ((0,hole_d),(15-L+15,13.0)):
        b=b.cut(cq.Workplane().add(cq.Solid.makeCylinder(d/2,20,cq.Vector(x,0,-10),cq.Vector(0,0,1))))
    return b
# ---------------- flat pattern (neutral-axis method, SendCutSend K) ----------------
def flat_pattern():
    N=offset_poly(P,t/2-K*t)                              # neutral-axis polyline (inside of mid layer)
    turns=[math.radians(a) for a in TURN]
    tl=[0]+[rn*math.tan(a/2) for a in turns]+[0]
    pos=0.0; bends=[]; straights=[]
    for k in range(len(N)-1):
        L=math.dist(N[k],N[k+1]); s=L-tl[k]-tl[k+1]; straights.append((pos,pos+s)); pos+=s
        if k<len(turns):
            ba=turns[k]*rn; bends.append((pos+ba/2,math.degrees(turns[k]),ba)); pos+=ba
    return pos,bends,straights
if __name__=="__main__":
    tot,bends,st=flat_pattern()
    print("flat length",round(tot,2),"mm; bends:",[(round(p,1),round(a,1)) for p,a,_ in bends])
    print("straight lens",[round(b-a,1) for a,b in st])
