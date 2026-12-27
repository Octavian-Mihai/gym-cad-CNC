"""Pictures for rom_hammer.py (arguments: ham or sup, then front or rear): 3 poses + resistance curve, and an animated GIF."""
from rom_hammer import *
import sys, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import FancyBboxPatch, Circle, Arc
from matplotlib.animation import FuncAnimation, PillowWriter
M = sys.argv[1] if len(sys.argv)>1 else "ham"; NAME, OUTF = {"ham":("Hammer","4_hammer"),"sup":("Supination","5_supination")}[M]
HOLE_N = sys.argv[2] if len(sys.argv)>2 else "front"
if HOLE_N=="rear": OUTF = {"ham":"6_hammer_rear_hole","sup":"7_supination_rear_hole"}[M]
TILT, Q = 20., PADS[HOLE_N=="rear"]; F = parts(Q); lo, wl, hi, wh = limits(F,TILT,SOFT,mode=M); touch = limits(F,TILT,0.,0.,mode=M)[2]; print(lo,hi,touch)
s = side(1,Q)
def tris(o):
    v,t = o.tessellate(.5,.3); v = np.array([arr(p) for p in v]); return v[np.array(t)]
COL = [("bracket",tris(bent_solid),"#3f9f78"),("ham",tris(s["ham_grip"].val()),"#9a93c4"),("sup",tris(s["sup_grip"].val()),"#c9c4e4"),("pad",tris(s["pad"].val()),"#2b2b2d")]
g,d = axis(M); SK, INK, MUT = "#f0c39f", "#1f1f1e", "#6b6a66"
def limb(ax,a,b,r0,r1,z,c=SK):
    u=(b-a)/np.linalg.norm(b-a); n=np.array([-u[1],u[0]]); ax.fill(*np.array([a+n*r0,b+n*r1,b-n*r1,a-n*r0]).T,fc=c,ec="none",zorder=z)
    ax.add_patch(Circle(a,r0,fc=c,ec="none",zorder=z)); ax.add_patch(Circle(b,r1,fc=c,ec="none",zorder=z))
def scene(ax, th):
    ax.add_patch(FancyBboxPatch((-BODY+15,-560),2*BODY-15,560,boxstyle="round,pad=0,rounding_size=70",fc="#dfe3e8",ec="none",zorder=0))
    ax.add_patch(FancyBboxPatch((-80,-1000),180,520,boxstyle="round,pad=0,rounding_size=50",fc="#cfd5dc",ec="none",zorder=0))
    ax.add_patch(Circle((15,165),95,fc="#dfe3e8",ec="none",zorder=0))
    w = lambda p: pose(np.asarray(p,float),th,TILT,M)
    E = w(np.zeros((1,2)))[1]; G = w(g[None])[0][0]; O = w(np.zeros((1,2)))[0][0]; wr = w((g-55*d)[None])[0][0]
    f = (PULLEY-O)/np.linalg.norm(PULLEY-O); ax.plot(*np.array([O,O+f*1500]).T,color=INK,lw=2,zorder=4); 
    limb(ax,E,wr,40,28,5); limb(ax,np.zeros(2),E,ARM/2/np.pi,45,3)
    for k,t,c in COL: ax.add_collection(PolyCollection(w(t)[0],fc=c,ec=c,lw=.3,zorder=6 if k!="ham" else 5.5))
    if M=="sup": ax.add_patch(Circle(w(sup_grip()[None])[0][0],37,fc=SK,ec="#c98f62",lw=1,zorder=7,alpha=.92))
    else:
      h = w(np.array([g+[dx,dy] for dx,dy in ((-30,45),(30,45),(30,-47),(-30,-47))]))[0]; ax.fill(*h.T,fc=SK,ec="#c98f62",lw=1,zorder=7)
    ax.plot(*O,"o",color="#eda100",ms=6,mec="white",zorder=8)
    ax.set_xlim(-190,620 if M=="sup" else 560); ax.set_ylim(-800,320); ax.set_aspect("equal"); ax.axis("off"); return E
def main():
    A = np.arange(lo,hi+1); L = np.array([load(t,TILT,Q,M) for t in A]); pct = 100*L[:,0]/L[:,0].max(); on = A[np.argmax(L[:,1]>0)]; pk = A[pct.argmax()]
    print("pads load from",on,"peak at",pk,"top",pct[-1], "start",pct[0], "90 deg",pct[A==90])
    fig = plt.figure(figsize=(15,13.2),facecolor="white"); gs = fig.add_gridspec(2,3,height_ratios=[2.1,1],hspace=.16,wspace=.02,left=.06,right=.98,top=.9,bottom=.09)
    for j,(t,n,x) in enumerate(((lo,"Bottom: %.0f°"%lo,"arm straight, nothing blocks it"),(75,"Middle: 75°","resistance is highest around here"),(hi,"Top: about %.0f°"%hi,"pads press into the biceps and chest" if wh.startswith("biceps") or M=="ham" else "pads press into the chest"))):
        ax = fig.add_subplot(gs[0,j]); scene(ax,t); ax.set_title(n,fontsize=19,fontweight="bold",color=INK); ax.text(185,318,x,ha="center",va="top",fontsize=13,color=MUT)
    ax = fig.add_subplot(gs[1,:]); ax.axvspan(0,on,color="#eeede9",lw=0); ax.axvspan(touch,hi,color="#eeede9",lw=0)
    ax.plot(A,pct,color="#2a78d6",lw=2.5); ax.set_xlim(0,145); ax.set_ylim(min(-5,pct.min()-3),118)
    ax.axvline(hi,color=INK,lw=1.2); ax.axvline(NATURAL,color=MUT,lw=1,ls=(0,(4,3)))
    ax.text(on/2 if on>12 else on+1,113,"pads not\nloaded yet" if on>12 else "pads load\nfrom %.0f°"%on,ha="center" if on>12 else "left",va="top",fontsize=12,color=INK); ax.text(touch-1,8,"pads start to\ntouch at %.0f°"%touch,ha="right",fontsize=12,color=INK)
    ax.text(hi+1,113,("stop %.0f°" if M=="ham" else "stop\n%.0f°")%hi,va="top",fontsize=13,fontweight="bold",color=INK); ax.text(NATURAL-1,40 if M=="ham" else 22,("bare arm\nabout %.0f°" if M=="ham" else "bare\narm\n%.0f°")%NATURAL,ha="right",fontsize=12,color=MUT)
    for t in (pk,hi): 
        y=pct[A==t][0]; ax.plot(t,y,"o",color="#2a78d6",ms=9,mec="white",mew=2); ax.text(t-(1 if t==hi else 0),y+(4 if t==pk else -5),"%.0f%%"%y,ha="center" if t==pk else "right",va="bottom" if t==pk else "top",fontsize=13,color=INK)
    ax.set_xlabel("Elbow bend (0° = straight arm)",fontsize=13); ax.set_ylabel("Load on the elbow, % of peak",fontsize=13); ax.set_xticks(range(0,145,15)); ax.set_yticks(range(0,101,25)); ax.grid(axis="y",color="#e4e3df",lw=.8); ax.set_axisbelow(True); ax.tick_params(labelsize=12,length=0)
    [ax.spines[k].set_visible(False) for k in ("top","right","left")]
    fig.suptitle("%s curl, pads in the %s hole: about %.0f° to %.0f°"%(NAME,HOLE_N,lo,hi),fontsize=23,fontweight="bold",color=INK,y=.965)
    fig.text(.5,.025,"Simulated with your 360 mm elbow to grip. Assumed: flexed upper arm 36 cm, upper arms 20° forward, low pulley 0.7 m in front.",ha="center",fontsize=12.5,color=MUT)
    fig.savefig(f"{ROOT}/previews/{OUTF}_range_of_motion.png",dpi=90)
    fig,ax = plt.subplots(figsize=(5,7.3)); fig.subplots_adjust(0,0,1,.93); seq = list(np.linspace(lo,hi,22)); seq = [lo]*4+seq+[hi]*6+seq[::-1]
    def fr(i): ax.clear(); scene(ax,seq[i]); ax.set_title("%s curl, %s hole: %3.0f°"%(NAME,HOLE_N,seq[i]),fontsize=15,fontweight="bold",color=INK)
    FuncAnimation(fig,fr,frames=len(seq)).save(f"{ROOT}/previews/{OUTF}_range_of_motion.gif",writer=PillowWriter(fps=14),dpi=75)
if __name__ == "__main__": main()
