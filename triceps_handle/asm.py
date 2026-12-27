import math, cadquery as cq
from design import *
ORIGIN=cq.Vector(0,0,0)
def grip():
    z=P[0][1]-axle_from_end
    return cq.Solid.makeCylinder(GRIP_D/2,GRIP_L,cq.Vector(-GRIP_L/2,0,z),cq.Vector(1,0,0))
def place(h,info,idx):
    side,gam=SEGANG[idx]; (c,u)=info[idx]; flip=(side=="R"); cx,cz=c
    if flip: cx=-cx
    th=math.radians(-gam)
    def put(shape):
        r=shape.rotate(ORIGIN,cq.Vector(0,0,1),180) if flip else shape
        r=r.rotate(ORIGIN,cq.Vector(0,1,0),-gam)
        x=cx*math.cos(th)+cz*math.sin(th); z=-cx*math.sin(th)+cz*math.cos(th)
        return r.translate(cq.Vector(-x,0,-z+t))
    A=put(h.val()); Ag=put(grip())
    return A,A.rotate(ORIGIN,cq.Vector(1,0,0),180),Ag,Ag.rotate(ORIGIN,cq.Vector(1,0,0),180)
def measure(h,info,idx):
    A,B,Ag,Bg=place(h,info,idx); g=math.radians(SEGANG[idx][1]); ca=Ag.Center()
    z0=ca.z+(-ca.x/math.cos(g))*math.sin(g)
    return A,B,Ag,Bg,2*z0,2*(z0-GRIP_D/2/math.cos(g)),(ca-Bg.Center()).Length
if __name__=="__main__":
    h,info=handle(); bv=bar().val(); cl=lambda x,y: round(x.intersect(y).Volume(),3)
    for idx in sorted(range(len(SEGANG)),key=lambda i:SEGANG[i][1]):
        A,B,Ag,Bg,d,sg,mm=measure(h,info,idx)
        print(f"{2*SEGANG[idx][1]:4.0f}deg {SEGANG[idx][0]}: @pivot {d:6.1f} gap {sg:6.1f} mid-mid {mm:6.1f} | clashes A/B {cl(A,B)} A/bar {cl(A,bv)} gA/gB {cl(Ag,Bg)} gA/bar {cl(Ag,bv)} gA/A {cl(Ag,A)} gA/B {cl(Ag,B)}")
