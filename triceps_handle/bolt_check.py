import math, cadquery as cq
from design import *
from asm import place, measure
ZT=1.5*t; ZB=-1.5*t                    # outer faces of the two straps (bar centred on z=0)
def hexprism(af,h,z0):
    d=af/math.cos(math.radians(30)); return cq.Workplane("XY").workplane(offset=z0).polygon(6,d).extrude(h)
def cyl(d,h,z0): return cq.Workplane("XY").workplane(offset=z0).circle(d/2).extrude(h)
def hardware(bolt_len=35.0, nut_h=10.0):
    wash_top=cyl(20,2,ZT).cut(cyl(10.5,2,ZT))
    head=hexprism(16,6.4,ZT+2)
    shaft=cyl(10,bolt_len,ZT+2-bolt_len)          # measured from under the head
    wash_bot=cyl(20,2,ZB-2).cut(cyl(10.5,2,ZB-2))
    nut=hexprism(17,nut_h,ZB-2-nut_h)
    return {"bolt":head.union(shaft),"wash_top":wash_top,"wash_bot":wash_bot,"nut":nut}
def socket_envelopes():
    # room a ratchet socket / wrench needs: 24 mm round, 30 mm tall, over the head and under the nut
    return cyl(24,30,ZT+2+0.5), cyl(24,30,ZB-2-30-0.5)
if __name__=="__main__":
    h,info=handle(); bv=bar().val(); hw=hardware(); sA,sB=socket_envelopes()
    nut_end=ZB-2-10; bolt_end=ZT+2-35
    print(f"M10x35 bolt: tip at z={bolt_end:.1f}, nut top face at z={ZB-2:.1f}, nut bottom at z={nut_end:.1f} -> thread sticks out {nut_end-bolt_end:.1f} mm past the nut")
    print(f"head top at z={ZT+2+6.4:.1f} mm above bar centre")
    for idx in sorted(range(len(SEGANG)),key=lambda i:SEGANG[i][1]):
        A,B,Ag,Bg=place(h,info,idx)
        res={}
        for name,sh in list(hw.items())+[("socket_top",sA),("socket_bot",sB)]:
            s=sh.val() if hasattr(sh,"val") else sh
            res[name]=tuple(round(s.intersect(o).Volume(),2) for o in (A,B,Ag,Bg))
        mind=min(sA.val().distance(o) for o in (A,Ag)), min(sB.val().distance(o) for o in (B,Bg))
        # solid parts that must NOT intersect strap material: head, washers, nut (bolt shaft sits in holes)
        bad={k:v for k,v in res.items() if k in("wash_top","wash_bot","nut","socket_top","socket_bot") and any(x>0 for x in v)}
        print(f"{2*SEGANG[idx][1]:4.0f} deg:  hardware/straps/grips overlap -> {bad if bad else 'none'} | closest approach of the socket envelope: top {mind[0]:.1f} mm, bottom {mind[1]:.1f} mm")
