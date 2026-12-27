"""Effective range of motion: where the cable loads the elbow with at least 25 % (some tension) or 50 % (strong) of its peak.
rom_effective.py ham|sup : pushdown animation, original next to new; curl_ham|curl_sup : the same for the curls. rom_effective.py chart : curls and pushdowns, all brackets."""
import sys; ARG = sys.argv.pop(1)          # the imported scripts read sys.argv too
from rom_pushdown_draw import *
from matplotlib.animation import FuncAnimation, PillowWriter
SOME, STRONG, LEAN, TOP = 25, 50, 20, 110
def curve(kind, m, n):
    "bend angles that can be reached, load in % of this setup's own peak, peak lever arm in mm"
    F,f,_ = S[m,n]
    if kind == "push":
        lo = limits(F,TILT,LEAN,f,m)[0]; hi = TOP; L = np.array([load(t,TILT,f,m,PUL)[0] for t in TH])
    else:
        RC.use(f,m); lo,_,hi,_ = R.limits(F,20.,R.SOFT,mode=m); L = np.array([R.load(t,20.,PX,m)[0] for t in TH])
    a = np.arange(int(lo),int(hi)+1); return a, 100*L[a]/L[a].max(), L[a].max()
def span(a, p, lim):
    ok = a[p>=lim]; assert len(ok)==ok[-1]-ok[0]+1; return int(ok[0]), int(ok[-1])
S = setups()
def gif(m):
    NAME, OUT = {"ham":("Hammer grip","pushdowns/hammer_grip_vs_original_tension"),"sup":("Bar grip","pushdowns/bar_grip_vs_original_tension")}[m]
    C = {n:curve("push",m,n) for n in ("original","new")}; lo = max(c[0][0] for c in C.values())
    seq = list(np.linspace(TOP,lo,22)); seq = [TOP]*4+seq+[lo]*7+seq[::-1]
    fig = plt.figure(figsize=(10.4,10.6),facecolor="white"); axs = [fig.add_axes([.01+.49*k,.31,.49,.56]) for k in (0,1)]; ax = fig.add_axes([.09,.095,.88,.17])
    fig.suptitle("%s pushdown"%NAME,fontsize=21,fontweight="bold",color=INK,y=.985); fig.text(.5,.012,"Leaning 20°, elbows 10° forward. Tension = load on the elbow, % of each bracket's own peak. Simulated.",ha="center",fontsize=11,color=MUT)
    def fr(i):
        th = seq[i]
        for q,n in zip(axs,("original","new")):
            q.clear(); F,f,col = S[m,n]; scene(q,th,LEAN,f,col,m); q.set_xlim(-330,590); a,p,_ = C[n]; v = np.interp(th,a,p)
            q.set_title("%s bracket"%n.capitalize(),fontsize=17,fontweight="bold",color=HUE[n],pad=24); q.text(.5,1.01,"tension %.0f%%: %s"%(v,"strong" if v>=STRONG else "some" if v>=SOME else "little"),transform=q.transAxes,ha="center",va="bottom",fontsize=14,color=INK)
        ax.clear(); ax.axhspan(0,SOME,color="#eeede9",lw=0)
        for n,(a,p,_) in C.items(): ax.plot(a,p,color=HUE[n],lw=7 if n=="original" else 2.5,label=n.capitalize()); ax.plot(th,np.interp(th,a,p),"o",color=HUE[n],ms=17 if n=="original" else 10,mec="white",mew=2,zorder=5,clip_on=False)
        ax.text(TOP-1,SOME/2,"little tension",va="center",fontsize=11,color=MUT); ax.set_xlim(TOP,0); ax.set_ylim(0,110); ax.set_yticks([0,25,50,100],["0","25%","50%","100%"]); ax.set_xticks(range(0,111,10)); ax.tick_params(labelsize=11,length=0)
        ax.grid(axis="y",color="#dddcd7",lw=.8); ax.set_axisbelow(True); ax.legend(frameon=False,fontsize=12,loc="lower center",ncol=2); ax.set_xlabel("Elbow bend: %.0f° (0° = full lockout)"%th,fontsize=13); [ax.spines[k].set_visible(False) for k in ("top","right","left")]
    FuncAnimation(fig,fr,frames=len(seq)).save(f"{RC.C.ROOT}/previews/{OUT}.gif",writer=PillowWriter(fps=14),dpi=75)
def curl_gif(m):
    NAME, OUT = {"ham":("Hammer curl","curls/hammer_vs_original_tension"),"sup":("Supination curl","curls/supination_vs_original_tension")}[m]
    C = {n:curve("curl",m,n) for n in ("original","new")}; top = max(c[0][-1] for c in C.values()); seq = list(np.linspace(0,top,26)); seq = [0]*4+seq+[top]*7+seq[::-1]
    fig = plt.figure(figsize=(10.4,10.9),facecolor="white"); axs = [fig.add_axes([.01+.49*k,.32,.49,.535]) for k in (0,1)]; ax = fig.add_axes([.09,.095,.88,.185])
    fig.suptitle(NAME,fontsize=21,fontweight="bold",color=INK,y=.985); fig.text(.5,.012,"Upper arms 20° forward, low pulley. Tension = load on the elbow, % of each bracket's own peak. Simulated.",ha="center",fontsize=11,color=MUT)
    def fr(i):
        ax.clear(); ax.axhspan(-40,SOME,color="#eeede9",lw=0)
        for q,n in zip(axs,("original","new")):
            a,p,_ = C[n]; th = min(seq[i],a[-1]); F,f,col = S[m,n]; RC.use(f,m); D.COL = col; q.clear(); D.scene(q,th); q.set_xlim(-190,620); v = np.interp(th,a,p); stop = "  (top: pads touch you)" if th==a[-1] else ""
            q.set_title("%s bracket"%n.capitalize(),fontsize=17,fontweight="bold",color=HUE[n],pad=46); q.text(.5,1.05,"elbow bend %.0f°%s"%(th,stop),transform=q.transAxes,ha="center",va="bottom",fontsize=13,color=INK)
            q.text(.5,1.01,"tension %.0f%%: %s"%(max(v,0),"strong" if v>=STRONG else "some" if v>=SOME else "little"),transform=q.transAxes,ha="center",va="bottom",fontsize=14,color=INK)
            ax.plot(a,p,color=HUE[n],lw=7 if n=="original" else 2.5,label=n.capitalize()); ax.plot(th,v,"o",color=HUE[n],ms=17 if n=="original" else 10,mec="white",mew=2,zorder=5,clip_on=False)
        ax.text(143,-8,"little tension",ha="right",va="center",fontsize=11,color=MUT); ax.set_xlim(0,145); ax.set_ylim(-32,112); ax.set_yticks([0,25,50,100],["0","25%","50%","100%"]); ax.set_xticks(range(0,145,15)); ax.tick_params(labelsize=11,length=0)
        ax.grid(axis="y",color="#dddcd7",lw=.8); ax.set_axisbelow(True); ax.legend(frameon=False,fontsize=12,loc="lower center",ncol=2); ax.set_xlabel("Elbow bend (0° = straight arm)",fontsize=13); [ax.spines[k].set_visible(False) for k in ("top","right","left")]
    FuncAnimation(fig,fr,frames=len(seq)).save(f"{RC.C.ROOT}/previews/{OUT}.gif",writer=PillowWriter(fps=14),dpi=75)
def chart():
    fig,axs = plt.subplots(2,2,figsize=(17,9.6),facecolor="white"); fig.subplots_adjust(.075,.13,.98,.83,.16,.42)
    for ax,(k,m,t) in zip(axs.flat,(("curl","ham","Hammer curl"),("curl","sup","Supination curl"),("push","ham","Pushdown, hammer grip"),("push","sup","Pushdown, bar grip"))):
        for y,n in ((1,"original"),(0,"new")):
            a,p,pk = curve(k,m,n); s,g = span(a,p,SOME), span(a,p,STRONG); print(k,m,n,"full %d-%d some %s=%d strong %s=%d peak at %d lever %.0f ends %.0f/%.0f"%(a[0],a[-1],s,s[1]-s[0],g,g[1]-g[0],a[p.argmax()],pk,p[0],p[-1]))
            ax.barh(y,a[-1]-a[0],left=a[0],height=.46,color="#e4e3df"); ax.barh(y,s[1]-s[0],left=s[0],height=.46,color=HUE[n],alpha=.5); ax.barh(y,g[1]-g[0],left=g[0],height=.46,color=HUE[n])
            ax.text(-3,y,n.capitalize(),ha="right",va="center",fontsize=14,color=INK); ax.text(g[0]+2,y,"effective %d° to %d°  (%d° of movement)"%(*s,s[1]-s[0]),va="center",fontsize=13,fontweight="bold",color="white")
        ax.set_title(t,fontsize=18,fontweight="bold",color=INK,loc="left"); ax.set_xlim(0,145); ax.set_ylim(-.45,1.45); ax.set_yticks([]); ax.set_xticks(range(0,145,15)); ax.tick_params(labelsize=12,length=0); ax.set_xlabel("Elbow bend (0° = straight arm)",fontsize=12); [ax.spines[q].set_visible(False) for q in ("top","right","left")]
    fig.suptitle("Effective range of motion: where you feel tension",fontsize=24,fontweight="bold",color=INK,y=.975)
    fig.text(.5,.905,"Full colour = strong tension (over 50% of peak).  Light colour = some tension (25 to 50%).  Grey = you can move there, but feel little.",ha="center",fontsize=14,color=INK)
    fig.text(.5,.025,"Simulated with your 360 mm elbow to grip. Curls: upper arms 20° forward, low pulley 0.7 m in front. Pushdowns: leaning 20°, elbows 10° forward, high pulley 0.35 m in front, starting at 110°.",ha="center",fontsize=12,color=MUT)
    fig.savefig(f"{RC.C.ROOT}/previews/comparison/effective_range.png",dpi=80)
if __name__ == "__main__": chart() if ARG=="chart" else curl_gif(ARG[5:]) if ARG.startswith("curl_") else gif(ARG)
