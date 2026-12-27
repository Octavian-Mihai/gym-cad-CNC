"""Picture for rom_pushdown.py: how straight the arm gets with each bracket, and how leaning forward changes it."""
from rom_pushdown import *
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import FancyBboxPatch, Circle
from matplotlib.transforms import Affine2D
D = RC.D; SK, INK, MUT = D.SK, "#1f1f1e", "#6b6a66"; HUE = {"original":"#b0662f","new":"#2a78d6"}; PUL = np.array([350.,650.]); TILT = 10
def scene(ax, th, lean, f, col, m):
    t = Affine2D().rotate_deg(-lean)+ax.transData; hip = -HIP*np.array([np.sin(np.radians(lean)),np.cos(np.radians(lean))])
    for q in (FancyBboxPatch((hip[0]-90,-1150),190,1150+hip[1]+60,boxstyle="round,pad=0,rounding_size=60",fc="#cfd5dc",ec="none",zorder=0),
              FancyBboxPatch((-BODY+15,-HIP-60),2*BODY-15,HIP+60,boxstyle="round,pad=0,rounding_size=70",fc="#dfe3e8",ec="none",zorder=.5,transform=t),
              Circle((15,165),95,fc="#dfe3e8",ec="none",zorder=.5,transform=t)): ax.add_patch(q)
    w = lambda p: pose(p,th,TILT,f,m)[0]; E = pose(np.zeros(2),th,TILT,f,m)[1]; g,d = f["axis"](m); O = w(np.zeros(2))
    ax.plot(*np.array([O,PUL]).T,color=INK,lw=2,zorder=4); D.limb(ax,E,w(g-55*d),40,28,5); D.limb(ax,np.zeros(2),E,57,45,3)
    for k,tr,c in col: ax.add_collection(PolyCollection(w(tr),fc=c,ec=c,lw=.3,zorder=5.5 if k=="ham" else 6))
    if m=="sup": ax.add_patch(Circle(w(f["sup"]()),37,fc=SK,ec="#c98f62",lw=1,zorder=7,alpha=.92))
    else: ax.fill(*w(np.array([g+[dx,dy] for dx,dy in ((-30,45),(30,45),(30,-47),(-30,-47))])).T,fc=SK,ec="#c98f62",lw=1,zorder=7)
    ax.plot(*O,"o",color="#eda100",ms=6,mec="white",zorder=8); ax.set_xlim(-260,430); ax.set_ylim(-960,300); ax.set_aspect("equal"); ax.axis("off")
def main():
    S = setups(); fig = plt.figure(figsize=(18,13.4),facecolor="white"); gs = fig.add_gridspec(2,4,height_ratios=[2.5,1],left=.02,right=.98,top=.835,bottom=.105,hspace=.13,wspace=.02)
    for j,(m,n) in enumerate((("ham","original"),("ham","new"),("sup","original"),("sup","new"))):
        F,f,col = S[m,n]; lo = limits(F,TILT,10,f,m)[0]; ax = fig.add_subplot(gs[0,j]); scene(ax,lo,10,f,col,m)
        ax.set_title("%s bracket"%n.capitalize(),fontsize=18,fontweight="bold",color=HUE[n],pad=26); ax.text(.5,1.01,"straightest point: %d° of bend left"%lo,transform=ax.transAxes,ha="center",va="bottom",fontsize=14.5,color=INK)
    for j,(m,t) in enumerate((("ham","Hammer grip"),("sup","Straight-bar grip"))):
        fig.text(.262+.48*j,.905,t,ha="center",fontsize=22,fontweight="bold",color=INK); ax = fig.add_subplot(gs[1,2*j:2*j+2]); p = ax.get_position(); ax.set_position([p.x0+.05,p.y0,p.width-.06,p.height])
        for i,lean in enumerate((0,10,20)):
            for k,n in enumerate(("original","new")):
                F,f,_ = S[m,n]; v = limits(F,TILT,lean,f,m)[0]; x = i+(k-.5)*.36; ax.bar(x,v,width=.34,color=HUE[n],label=n.capitalize() if i==0 else None); ax.text(x,v+1.5,"%d°"%v,ha="center",va="bottom",fontsize=15,fontweight="bold",color=INK)
        ax.set_xticks(range(3),["standing upright","leaning 10° (drawn)","leaning 20°"],fontsize=14); ax.set_ylim(0,64); ax.set_yticks([0,20,40,60]); ax.tick_params(length=0,labelsize=13); ax.grid(axis="y",color="#e4e3df",lw=.8); ax.set_axisbelow(True)
        ax.set_title("Bend left at the bottom (0° = full lockout)",fontsize=14,color=INK,loc="left"); ax.legend(frameon=False,fontsize=13,loc="upper right"); [ax.spines[k].set_visible(False) for k in ("top","right","left")]
    fig.suptitle("Triceps pushdown: original brackets vs new combined bracket",fontsize=25,fontweight="bold",color=INK,y=.98)
    fig.text(.5,.025,"Simulated with your 360 mm elbow to grip. Attachment turned over, pads under the forearms. Assumed: upper arms 10° forward, high pulley 0.35 m in front, typical body depth.",ha="center",fontsize=13,color=MUT)
    fig.savefig(f"{RC.C.ROOT}/previews/comparison/pushdown_lockout.png",dpi=80)
if __name__ == "__main__": main()
