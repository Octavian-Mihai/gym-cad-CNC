import os; os.makedirs("out",exist_ok=True)
import ezdxf, math, cadquery as cq, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Circle, FancyBboxPatch
from design import *
from asm import place, measure
out="out/"
tot,bends,st=flat_pattern(); y0=w/2
def rrect(msp,L,W,r,layer):
    b=math.tan(math.pi/8)
    pts=[(r,0,0,0,0),(L-r,0,0,0,b),(L,r,0,0,0),(L,W-r,0,0,b),(L-r,W,0,0,0),(r,W,0,0,b),(0,W-r,0,0,0),(0,r,0,0,b)]
    msp.add_lwpolyline(pts,format="xyseb",close=True,dxfattribs={"layer":layer})
def newdoc():
    d=ezdxf.new("R2010",setup=False); d.header["$INSUNITS"]=4; d.header["$MEASUREMENT"]=1
    d.layers.add("CUT",color=7); return d  # Laseo: single layer, cut lines only
d=newdoc(); m=d.modelspace(); rrect(m,tot,w,3.0,"CUT")
for x in (axle_from_end,tot-axle_from_end): m.add_circle((x,y0),axle_d/2,dxfattribs={"layer":"CUT"})
cents=[(a+b)/2 for a,b in st[1:-1]]
for c in cents: m.add_circle((c,y0),hole_d/2,dxfattribs={"layer":"CUT"})
# NO bend lines in the cut DXF (Laseo reads them as open/crossing geometry -> "part is not closed")
d.saveas(out+"v5_laseo_handle_flat_x2.dxf")
open(out+"v5_laseo_handle_bend_positions.txt","w").write("Bend line positions from left end (mm, flat), angle (deg), all same direction:\n"+"\n".join(f"{p:.2f}  {a:.1f}" for p,a,ba in bends)+"\n")
Lb=170.0; d2=newdoc(); m2=d2.modelspace(); rrect(m2,Lb,w,8.0,"CUT")
m2.add_circle((Lb-15,y0),hole_d/2,dxfattribs={"layer":"CUT"}); m2.add_circle((15,y0),13.0/2,dxfattribs={"layer":"CUT"})
d2.saveas(out+"v5_laseo_center_bar_flat_x1.dxf")
h,info=handle(); cq.exporters.export(h,out+"v5_laseo_handle_x2.step"); cq.exporters.export(bar(),out+"v5_laseo_center_bar_x1.step")
labels=[round(2*g) for _,g in SEGANG]
# ---------- flat preview ----------
fig=plt.figure(figsize=(20,7.4),dpi=90,facecolor="#26262a")
ax=fig.add_axes([0.02,0.40,0.96,0.5],facecolor="#26262a"); ax.set_aspect("equal"); ax.axis("off")
ax.add_patch(FancyBboxPatch((3,3),tot-6,w-6,boxstyle="round,pad=3,rounding_size=3",fc="#c9ced6",ec="#e8eaee",lw=1.2))
for e in ezdxf.readfile(out+"v5_laseo_handle_flat_x2.dxf").modelspace():
    if e.dxftype()=="CIRCLE": ax.add_patch(Circle((e.dxf.center.x,e.dxf.center.y),e.dxf.radius,fc="#26262a",ec="#e8eaee"))
for p,a,ba in bends: ax.plot([p,p],[0,w],ls=(0,(5,3)),color="#ff5a4f",lw=1.8,zorder=5)
for i,(p,a,ba) in enumerate(bends,1): ax.text(p,w+4,f"bend {i}\n{a:.0f}°",color="#ff8a80",ha="center",va="bottom",fontsize=12)
for c,l in zip(cents,labels): ax.text(c,-5,f"{l}°",color="#7fd0ff",ha="center",va="top",fontsize=22,fontweight="bold")
ax.text(axle_from_end,-5,"axle",color="#aaa",ha="center",va="top",fontsize=11); ax.text(tot-axle_from_end,-5,"axle",color="#aaa",ha="center",va="top",fontsize=11)
ax.annotate("",xy=(0,-27),xytext=(tot,-27),arrowprops=dict(arrowstyle="<->",color="#ddd"))
ax.text(tot/2,-31,f"{tot:.1f} mm flat  ×  {w:.0f} mm wide  ×  3/16\" (4.775 mm) hot-rolled steel",color="#ddd",ha="center",va="top",fontsize=14)
ax.set_xlim(-8,tot+8); ax.set_ylim(-42,w+24)
fig.text(0.5,0.955,"Handle strap, flat pattern for Laseo - order 2",color="white",fontsize=24,ha="center",fontweight="bold")
fig.text(0.5,0.915,"red dashed = 6 bend lines (all same direction)   |   blue = included angle between the grips when you bolt through that hole",color="#bbb",fontsize=14,ha="center")
ax2=fig.add_axes([0.02,0.04,0.96,0.28],facecolor="#26262a"); ax2.set_aspect("equal"); ax2.axis("off")
ax2.add_patch(FancyBboxPatch((8,8),Lb-16,w-16,boxstyle="round,pad=8,rounding_size=8",fc="#dcdcdc",ec="#fff",lw=1.2))
ax2.add_patch(Circle((15,15),6.5,fc="#26262a",ec="#fff")); ax2.add_patch(Circle((Lb-15,15),5.25,fc="#26262a",ec="#fff"))
ax2.text(15,-3,"13 mm: cable",color="#aaa",ha="center",va="top",fontsize=12); ax2.text(Lb-15,-3,"10.5 mm: pivot bolt",color="#aaa",ha="center",va="top",fontsize=12)
ax2.text(Lb+10,15,"Center bar, flat - order 1\n170 × 30 mm, no bends",color="white",va="center",fontsize=16)
ax2.set_xlim(-8,Lb+150); ax2.set_ylim(-20,w+6)
fig.savefig(out+"v5_laseo_flat_patterns_preview.png",facecolor=fig.get_facecolor()); plt.close(fig)
# ---------- angle preview ----------
bv=bar(); order=sorted(range(len(SEGANG)),key=lambda i:SEGANG[i][1])
xs=[];zs=[]
for i in order:
    A,B,*_=place(h,info,i)
    for s in (A,B): bb=s.BoundingBox(); xs+=[bb.xmin,bb.xmax]; zs+=[bb.zmin,bb.zmax]
X0,X1,Z0,Z1=min(xs)-10,max(xs)+10,min(zs)-10,max(zs)+10
fig,axs=plt.subplots(1,5,figsize=(30,10),dpi=70,facecolor="#26262a")
light=np.array([0.35,-0.8,0.5]); light/=np.linalg.norm(light)
def draw(ax,s,col,z,allf=False):
    v,tr=s.tessellate(0.05,0.2); V=np.array([(p.x,p.y,p.z) for p in v]); T=V[np.array(tr)]
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    mk=np.ones(len(n),bool) if allf else n[:,1]<-0.05
    sh=(np.abs(n[mk]@light)*0.5+0.5) if allf else (np.clip(-(n[mk]@light),0,1)*0.5+0.5)
    ax.add_collection(PolyCollection(T[mk][:,:,[0,2]],facecolors=np.clip(np.outer(sh,col),0,1),edgecolors=np.clip(np.outer(sh,col),0,1),linewidths=0.3,zorder=z))
print("spacing on pivot axis:")
for ax,idx in zip(axs,order):
    side,g=SEGANG[idx]; A,B,Ag,Bg,dd,sg,mm=measure(h,info,idx)
    print(f"  {2*g:.0f} deg: {dd:.0f} mm centre-line to centre-line, {sg:.0f} mm gap; grip middles {mm:.0f} mm apart")
    for s,c,z in ((Ag,(0.5,0.52,0.58),1),(Bg,(0.5,0.52,0.58),1),(A,(0.62,0.74,0.92),2),(B,(0.93,0.76,0.58),2),(bv.val(),(0.82,0.82,0.82),3)): draw(ax,s,c,z,allf=(z==1))
    z0=dd/2; ax.plot([0,0],[Z0,Z1],ls=(0,(6,5)),color="#6fa8ff",lw=1.2,zorder=8)
    ax.plot([0,0],[-z0,z0],color="#ff5a4f",lw=2.6,zorder=9); ax.plot([0,0],[-z0,z0],"o",color="#ff5a4f",ms=9,zorder=10)
    ax.annotate(f"{dd:.0f} mm",(0,z0*0.4),color="#ff5a4f",fontsize=24,fontweight="bold",ha="left",va="center",xytext=(12,0),textcoords="offset points",zorder=11,bbox=dict(fc="#26262a",ec="none",pad=2))
    ax.set_title(f"{2*g:g}°",color="w",fontsize=32,pad=6); ax.set_xlim(X0,X1); ax.set_ylim(Z0,Z1); ax.set_aspect("equal"); ax.axis("off")
fig.text(0.5,0.01,"Laseo version  |  5 angles  |  red = distance between grip centre-lines along the pivot bolt axis (dashed blue)  |  198 × 25 mm grips",color="#999",fontsize=16,ha="center")
plt.tight_layout(rect=(0,0.03,1,1)); fig.savefig(out+"v5_laseo_grip_spacing_at_pivot.png",facecolor=fig.get_facecolor())
for f in ("v5_laseo_handle_flat_x2.dxf","v5_laseo_center_bar_flat_x1.dxf"):
    doc=ezdxf.readfile(out+f); ms=doc.modelspace(); ext=ezdxf.bbox.extents(ms)
    print(f,"units",doc.header["$INSUNITS"],"entities",len(list(ms)),"extents",(round(ext.extmax.x,1),round(ext.extmax.y,1)))
print("bend angles from left end:",[round(a) for _,a,_ in bends]," positions:",[round(p,1) for p,_,_ in bends])
