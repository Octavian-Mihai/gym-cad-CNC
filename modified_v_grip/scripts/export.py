"""STEP parts, assembly and reference flat DXFs. usage: python export.py [variant]"""
from hinge import *; import os
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),".."); out=f"{root}/{'sendcutsend' if T<7 else 'local_shop_5-16'}"; os.makedirs(out,exist_ok=True)
tag="1-4_4130" if T<7 else "5-16_mild"
b,al=base(),arm_local(); BA=math.pi/2*(R+K*T); o=R+T
def flat(s1,s2,z0,z1):
    r=cq.Workplane("XY").box(BA+.02,z1-z0,1,centered=False).translate((-.01,z0,0)); w=s1.union(r).union(s2).clean()
    return w
# base: hub plate (y,z)->(u,v); flange (x,z)->(u,v)
def tosheet(s, fx, fy):    # re-lay a slab: fx,fy give in-plane axes of the solid
    pl=cq.Plane(origin=(0,0,0),xDir=fx,normal=cq.Vector(*fx).cross(cq.Vector(*fy)).toTuple())
    return cq.Workplane(s.val().moved(cq.Location(pl).inverse))
hubp=tosheet(b.intersect(box(XI,XI+1,-99,YM-o,-99,199)),(0,1,0),(0,0,1)); fl=tosheet(b.intersect(box(XI+o,300,YM-1,YM,-99,199)),(1,0,0),(0,0,1))
def norm(s,u0,at): bb=s.val().BoundingBox(); return s.translate((at-u0,0,-bb.zmin))
FB_=flat(norm(hubp,YM-o,0),norm(fl,XI+o,BA),ZB0,ZB1)
y1=YD+T-o; z1=-OFF+o
tab=tosheet(al.intersect(box(-99,99,-99,y1,-OFF,-OFF+1)),(0,1,0),(-1,0,0)); ds=tosheet(al.intersect(box(-99,99,YD+T-1,YD+T,z1,99)),(0,0,1),(-1,0,0))
FA_=flat(norm(tab,y1,0),norm(ds,z1,BA),-WT,WT)
for n,s3,f in (("base",b,FB_),("arm",al,FA_)):
    cq.exporters.export(s3,f"{out}/vgrip_hinge_{n}_{tag}_x2.step")
    assert f.solids().size()==1 and f.faces("<Z").size()==1, n
    p=f"{root}/cad/{n}_flat_reference_{tag}.dxf"; cq.exporters.exportDXF(f.section(.5),p)
    bb=f.val().BoundingBox(); print(n,"flat %.1f x %.1f"%(bb.xlen,bb.ylen),"flat vol/solid vol %.3f"%(f.val().Volume()*T/s3.val().Volume()),"BD %.2f mm (%.4f in)"%(2*o-BA,(2*o-BA)/25.4),"bend line at %.1f from the left edge"%(BA/2-bb.xmin))
a=cq.Assembly(name="vgrip_hinge_90"); a.add(hub(),name="hub_approx")
P={"base":b,"arm":place(al,90),**hardware(90)}
for k,s in P.items(): a.add(s,name="R_"+k); a.add(other(s),name="L_"+k)
a.export(f"{root}/cad/assembly_90deg_{tag}.step")
