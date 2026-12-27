from hinge import *
b,al=base(),arm_local()
v=lambda s:s.val() if s.solids().size()==1 else cq.Compound.makeCompound(s.solids().vals())
ov=lambda p,q:sum(x.Volume() for x in p.intersect(q).solids().vals())
gap=lambda p,q:v(p).distance(v(q))
print(VAR,"solids",b.solids().size(),al.solids().size(),"kg base %.2f arm %.2f"%(b.val().Volume()*7.85e-6,al.val().Volume()*7.85e-6),"valid",b.val().isValid(),al.val().isValid())
sw=[(th,ov(b,place(al,th)),round(gap(b,place(al,th)),2)) for th in range(70,121,5)]
print("swing: worst overlap mm3 %.2f, min gap %.2f"%(max(x[1] for x in sw),min(x[2] for x in sw)))
spin=cyl((-18.5,0,0),(1,0,0),56,37).union(cyl((-9,0,0),(1,0,0),170,18))   # eye and a 18 mm thick carabiner, full turn
for inc in FB:
    a=place(al,inc); h=hardware(inc); f=fist(inc); d=dvec(inc)
    G=C[0]+(OFF+L/2)*d[0],C[1]+(OFF+L/2)*d[2]
    w=2*(C[0]+(OFF+L+28)*d[0]+25*math.cos(math.radians(inc/2)))
    print(f"{inc}: width {w:.0f} ({w/25.4:.1f} in) grip x {G[0]:.0f} z {G[1]:+.0f}",
      "| pin through both holes:", ov(cyl((0,0,0),(0,1,0),.1,.1),b)==0 and round(ov(h['pin'],a),2)==0 and round(ov(h['pin'],b),2)==0)
    print("   fist gaps: base %.1f arm %.1f hubbolt %.1f pivot %.1f pin %.1f"%tuple(gap(f,x) for x in (b,a,h['hub_bolt'],h['pivot'],h['pin'])))
    names=list(h); bad=[]
    for i,n in enumerate(names):
        for m,o in [("base",b),("arm",a)]+[(k,h[k]) for k in names[i+1:]]:
            if ov(h[n],o)>.5 : bad.append((n,m,round(ov(h[n],o),1)))
    print("   clashes:",bad or "none","| spin vs parts %.1f mm"%min(gap(spin,x) for x in [b,a]+list(h.values())))
