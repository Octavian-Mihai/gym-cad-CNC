import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/../../combo_SC/scripts")
sys.argv=[sys.argv[0]]; from hinge import *; import rend, tempfile
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=lambda s:cq.Compound.makeCompound(s.solids().vals()); t=tempfile.mkdtemp(); O=H+"/../previews/"
COL=dict(base=(.85,.35,.1),arm=(.15,.45,.8),handle=(.75,.77,.8),cap=(.15,.15,.15),handle_bolt=(.25,.25,.25),washer=(.8,.6,.2),pivot=(.3,.3,.3),pin=(1,.8,.1),hub_bolt=(.25,.25,.25))
b,al=base(),arm_local()
def scene(inc,explode=0):
    out=[(S(hub()),(.5,.5,.53),1)]
    P={"base":b,"arm":place(al,inc),**hardware(inc)}
    for k,s in P.items():
        out+= [(S(s),COL[k],1),(S(other(s)),COL[k],1)]
    return out
def crop(ax,f,title):
    ax.imshow(plt.imread(f)); ax.axis("off"); ax.set_title(title,fontsize=15)
fig,ax=plt.subplots(2,3,figsize=(19,11.5))
for i,(inc,w) in enumerate(((70,"374 mm / 14.7 in"),(90,"419 mm / 16.5 in"),(120,"468 mm / 18.4 in"))):
    sc=scene(inc)
    rend.png(sc,f"{t}/f{inc}.png",[((0,1,0),(0,0,1))],size=(1000,560),scale=140,focal=(0,0,20))
    rend.png(sc,f"{t}/i{inc}.png",[((.55,.75,.45),(0,0,1))],size=(1000,560),scale=140,focal=(0,0,20))
    crop(ax[0,i],f"{t}/f{inc}.png",f"{inc}°   overall width {w}"); crop(ax[1,i],f"{t}/i{inc}.png","")
fig.suptitle("Pin-adjusted hinge: orange base bolts to the hub, blue arm carries the Rogue handle, yellow = quick pin",fontsize=18,weight="bold")
fig.tight_layout(); fig.savefig(O+"hinge_three_angles.png",dpi=90)
# pin hole map, seen from the pin side of the right-hand hinge
fig,ax=plt.subplots(1,3,figsize=(17,6.4))
for i,inc in enumerate(FB):
    h=hardware(inc); f=f"{t}/m{inc}.png"
    parts=[(S(b),COL["base"],1),(S(place(al,inc)),COL["arm"],1),(S(h["pin"]),COL["pin"],1),(S(h["pivot"]),COL["pivot"],1),(S(h["handle"]),COL["handle"],1),(S(h["hub_bolt"]),COL["hub_bolt"],1)]
    rend.png(parts,f,[((0,1,0),(0,0,1))],size=(900,900),scale=75,focal=(75,0,38)); crop(ax[i],f,f"{inc}°")
fig.suptitle("Where the pin goes (right-hand hinge, seen from the pin side)",fontsize=18,weight="bold"); fig.tight_layout(); fig.savefig(O+"pin_positions.png",dpi=85)
import ezdxf
from ezdxf.addons.drawing import RenderContext, Frontend; from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
fig,ax=plt.subplots(1,2,figsize=(13,6.5))
for a_,n in zip(ax,("base","arm")):
    d=ezdxf.readfile(f"{H}/../cad/{n}_flat_reference_1-4_4130.dxf"); m=d.modelspace()
    from ezdxf import path
    for e in m:
        v=list(path.make_path(e).flattening(.05)); a_.plot([q.x for q in v],[q.y for q in v],"k-",lw=1.3)
    a_.axvline(math.pi/4*(R+K*T),color="r",ls="--"); a_.set_aspect("equal"); a_.set_title(f"{n} x2, flat, 1/4 in 4130 (mm). Red = bend line, 90°")
fig.tight_layout(); fig.savefig(O+"flat_patterns.png",dpi=85)
