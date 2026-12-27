"""Front vs rear pad hole, both curls: top position and range bars (uses rom_draw's scene)."""
import rom_draw as D
from rom_draw import *
SET = [("ham","Hammer",0),("ham","Hammer",1),("sup","Supination",0),("sup","Supination",1)]
C = {0:"#2a78d6",1:"#eb6834"}; HN = ("front","rear"); R_ = []
base = [c for c in COL if c[0]!="pad"]
for m,n,q in SET:
    pt = parts(PADS[q]); row = {t:limits(pt,t,SOFT,mode=m) for t in (0,15,20,30,40)}; lo,_,hi,why = row[20]
    c = np.array([load(t,20,PADS[q],m) for t in TH]); on = TH[np.argmax(c[:,1]>0)]; top = 100*c[int(hi),0]/c[:,0].max()
    R_.append((m,n,q,lo,hi,on)); print(n,HN[q],"stop:",why,"pads load from %d, top resistance %.0f%%, touch %d |"%(on,top,limits(pt,20,0.,0.,mode=m)[2]),{t:(int(v[0]),int(v[2])) for t,v in row.items()})
fig = plt.figure(figsize=(16,11.5),facecolor="white"); gs = fig.add_gridspec(2,4,height_ratios=[1.75,1],hspace=.12,wspace=.02,left=.13,right=.97,top=.89,bottom=.1)
for j,(m,n,q,lo,hi,on) in enumerate(R_):
    D.M = m; D.g, D.d = axis(m); D.COL = base+[("pad",tris(side(1,PADS[q])["pad"].val()),"#2b2b2d")]
    ax = fig.add_subplot(gs[0,j]); scene(ax,hi); ax.set_xlim(-190,620); ax.set_title("%s, %s hole"%(n,HN[q]),fontsize=17,fontweight="bold",color=INK); ax.text(215,318,"top position: %.0f°"%hi,ha="center",va="top",fontsize=14,color=MUT)
ax = fig.add_subplot(gs[1,:])
for (m,n,q,lo,hi,on),y in zip(R_,(4.2,3.3,1.9,1.0)):
    ax.barh(y,hi-lo,left=lo,height=.55,color=C[q]); ax.text(hi+1,y,"%.0f°"%hi,va="center",fontsize=16,fontweight="bold",color=INK)
    ax.text(-1.5,y,"%s, %s"%(n,HN[q]),ha="right",va="center",fontsize=14,color=INK); ax.plot([on]*2,[y-.275,y+.275],color="white",lw=3)
    ax.text(on+1.5,y,"pads carry load from %.0f°"%on,va="center",fontsize=12,color="white" if q==0 else INK)
ax.axvline(NATURAL,color=MUT,lw=1,ls=(0,(4,3))); ax.text(NATURAL+1,2.6,"bare arm\n%.0f°"%NATURAL,va="center",fontsize=12,color=MUT)
ax.set_xlim(0,155); ax.set_ylim(.5,4.7); ax.set_yticks([]); ax.set_xticks(range(0,151,15)); ax.tick_params(labelsize=12,length=0); ax.set_xlabel("Elbow bend (0° = straight arm)",fontsize=13); ax.grid(axis="x",color="#e4e3df",lw=.8); ax.set_axisbelow(True)
[ax.spines[k].set_visible(False) for k in ("top","right","left")]
fig.suptitle("Front hole gives the most range of motion for both curls" if R_[0][4]>R_[1][4] and R_[2][4]>R_[3][4] else "Front vs rear pad hole",fontsize=23,fontweight="bold",color=INK,y=.965)
fig.text(.5,.02,"Simulated with your 360 mm elbow to grip. Assumed: flexed upper arm 36 cm, upper arms 20° forward, low pulley 0.7 m in front.",ha="center",fontsize=12.5,color=MUT)
fig.savefig(f"{ROOT}/previews/8_front_vs_rear_hole.png",dpi=85)
