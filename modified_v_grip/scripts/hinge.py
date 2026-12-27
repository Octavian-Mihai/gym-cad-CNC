"""Pin-adjusted 70/90/120 deg hinge for the Rogue Rotating V-Grip. mm.
Frame: hub rotation axis = x, +x = right side, z = up (cable), y = fore/aft.
Two bent parts per side. The left side is the same pair turned 180 deg about z.
  base : hub plate (yz) + flange (xz) carrying pivot and 3 pin holes
  arm  : disc (xz) + tab the Rogue handle bolts to"""
import sys, math, cadquery as cq
VARIANTS = {   # t, inside radius, K, pivot->tab face, hub centre->flange outer face
  "sendcutsend_4130": dict(T=6.35, R=4.32, K=.36, OFF=32., YM=31.75, FY=435.),  # SendCutSend 1/4 in 4130 table values
  "local_5-16_mild":  dict(T=7.94, R=8.0,  K=.40, OFF=38., YM=38.0,  FY=250.),  # ASSUMED radius/K: shop must confirm
}
VAR = sys.argv[1] if len(sys.argv)>1 and sys.argv[1] in VARIANTS else "sendcutsend_4130"
globals().update(VARIANTS[VAR])
SQ, XI = 11.25, 21.0        # hub square and half the 42 mm gap: from combo_SC, CONFIRM on the real hub
HBOLT, PIV, PIN = 13.0, 10.3, 8.1   # 1/2-13 handle bolt, M10 pivot, 5/16 in quick pin
C = (59.5 + (6 if T>7 else 0), 64.)   # pivot x, z
RIN, RD = 22., 32.          # pin circle, disc radius
FB = {70:30., 90:78., 120:126.}        # pin-hole bearing on the base for each included angle
GAP = .8                    # washer between the plates
WT = 19.                    # half width of tab
ZB0, ZB1 = -26., 58.        # extent of the base bend
XF = 56. + (5 if T>7 else 0)           # flange outer edge
CLR = R-math.sqrt(R*R-(R-GAP)**2)+1.0  # room so the arm's inside bend clears the base
RELIEF = 6.2                # bend relief past the bend tangent (SendCutSend: T+R+0.5 from the bend line)
L, HD = 127., 32.
YD = YM+GAP                 # inner face of disc
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane("XY").box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def cyl(p,ax,r,h): return cq.Workplane(cq.Plane(origin=p,normal=ax)).circle(r).extrude(h)
def Lprof(plane, h):
    """L section, outer corner at origin, legs along +a and +b, extruded h"""
    o=R+T; s=math.sqrt(.5)
    return (cq.Workplane(plane).moveTo(0,o).lineTo(0,200).lineTo(T,200).lineTo(T,o)
        .threePointArc((o-R*s,o-R*s),(o,T)).lineTo(200,T).lineTo(200,0).lineTo(o,0).threePointArc((o-o*s,o-o*s),(0,o)).close().extrude(h))
def arm_local():
    # local: a = x, b = z with the handle pointing to -z, tab face at z=-OFF
    pl = cq.Plane(origin=(60,YD+T,-OFF), xDir=(0,-1,0), normal=(-1,0,0))
    s = Lprof(pl,120)
    o=R+T
    zt=-OFF+o+RELIEF     # neck stays as wide as the bend until here
    disc = cq.Workplane("XZ").circle(RD).extrude(-200)
    tab = box(-WT,WT,0,200,-200,200).union(cyl((0,0,-100),(0,0,1),WT,200))
    s = s.intersect(disc.union(box(-WT,WT,-200,200,-OFF,zt))).intersect(tab.union(box(-200,200,-200,200,zt,200)))
    s = s.cut(cyl((0,0,0),(0,1,0),PIV/2,200)).cut(cyl((0,0,-100),(0,0,1),HBOLT/2,100-OFF+T+.01))
    for inc,f in FB.items():
        m=math.radians(f-inc/2); s=s.cut(cyl((RIN*math.cos(m),0,RIN*math.sin(m)),(0,1,0),PIN/2,200))
    return s
def place(s, inc): return s.rotate((0,0,0),(0,1,0),-inc/2).translate((C[0],0,C[1]))
def base():
    o=R+T
    # legs: +a = +x (flange), +b must be -y (hub plate)
    pl = cq.Plane(origin=(XI,YM,120), xDir=(1,0,0), normal=(0,0,-1))
    s = Lprof(pl,240)
    xt = XI+o+.6                               # just past the bend: everything above the bend stays outside this
    hub = box(XI-1,xt,-21,YM+1,ZB0,ZB1).edges("|X and <Y").fillet(12)
    pts=[(XI,ZB0),(XF-12,ZB0),(XF,ZB0+12),(XF,C[1]),(C[0],C[1]+RD),(xt,C[1]+RD),(xt,ZB1),(XI,ZB1)]
    fl = cq.Workplane("XZ").polyline(pts).close().extrude(-200).union(
         cyl((C[0],0,C[1]),(0,1,0),RD,200).intersect(box(xt,300,0,200,-300,300)))
    zone_f = box(xt,300,YM-T-.01,YM+.01,-300,300)
    s = s.intersect(fl.intersect(zone_f).union(hub))
    # room for the tab over its whole swing, 1.5 mm clearance
    for i in range(0,29):
        th = 68+2*i
        s = s.cut(place(box(-WT-1.5,WT+30,0,200,-OFF-60,-OFF+T+CLR),th))
    s = cq.Workplane(max(s.solids().vals(), key=lambda q:q.Volume()))
    s = s.cut(box(XI-1,xt+RELIEF,YM-T-1,YM+1,ZB1,ZB1+3.5))      # bend relief slot
    s = s.cut(cyl((C[0],0,C[1]),(0,1,0),PIV/2,200)).cut(box(XI-5,XI+T+1,-SQ/2,SQ/2,-SQ/2,SQ/2))
    for f in FB.values():
        a=math.radians(f); s=s.cut(cyl((C[0]+RIN*math.cos(a),0,C[1]+RIN*math.sin(a)),(0,1,0),PIN/2,200))
    for e in s.edges("|Y").vals():          # round the outer corners
        c=e.Center()
        if c.x>XF-13 and (c.z<40 or c.x>C[0]+20) and e.geomType()=="LINE":
            try:
                n=s.edges(cq.selectors.NearestToPointSelector(c.toTuple())).fillet(2.)
                if n.val().isValid(): s=n
            except Exception: pass
    return s
def dvec(inc): t=math.radians(inc/2); return (math.sin(t),0,-math.cos(t))
def hardware(inc):
    d=dvec(inc); P=[C[0]+OFF*d[0],0,C[1]+OFF*d[2]]; at=lambda s:tuple(P[i]+s*d[i] for i in range(3))
    a=math.radians(FB[inc]); q=(C[0]+RIN*math.cos(a),C[1]+RIN*math.sin(a))
    h={}
    h["handle"]=cyl(at(0),d,HD/2,L); h["cap"]=cyl(at(L),d,25,28)
    h["handle_bolt"]=cyl(at(-T-6.7),d,11.1,6.7)
    h["washer"]=cyl((C[0],YM,C[1]),(0,1,0),10,GAP).cut(cyl((C[0],YM,C[1]),(0,1,0),5.2,GAP))
    h["pivot"]=cyl((C[0],YM-T-6,C[1]),(0,1,0),9,6).union(cyl((C[0],YM-T,C[1]),(0,1,0),5,2*T+GAP+15)).union(cyl((C[0],YD+T,C[1]),(0,1,0),9.5,12))
    h["pin"]=cyl((q[0],YM-T-9,q[1]),(0,1,0),3.97,2*T+GAP+9).union(cyl((q[0],YD+T,q[1]),(0,1,0),6.3,16))
    h["hub_bolt"]=cyl((XI+T,0,0),(1,0,0),8,7)
    return h
def fist(inc):
    d=dvec(inc); return cyl(tuple([C[0]+(OFF+8)*d[0],0,C[1]+(OFF+8)*d[2]]),d,38,87)
def hub():
    return cyl((-20.9,0,0),(1,0,0),20,41.8).union(box(-18.5,18.5,-4.8,4.8,0,53)).cut(cyl((0,-10,38),(0,1,0),8,20))
def other(s): return s.rotate((0,0,0),(0,0,1),180)
