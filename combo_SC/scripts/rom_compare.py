"""Range of motion: the two original brackets vs the combined one. Same body, pulley, pads, handles and forearm rules as rom_hammer.py."""
import numpy as np, rom_hammer as R, rom_draw as D, compare_originals as C
from rom_hammer import arr, TH, SOFT, PX, PY, PAD_D, PAD_L, GRIP_D, GRIP_L, EXT_L, limits, load
import matplotlib.pyplot as plt
Ve, cq = C.Ve, C.cq
NEW = dict(axis=R.axis, sup=R.sup_grip, pad=R.pad_centre)
def surf(p, d, dia, a, b, n=30):
    p, d = np.array(p.toTuple()), np.array(d.toTuple()); d = d/np.linalg.norm(d); e = np.cross(d,[1,0,0] if abs(d[0])<.9 else [0,1,0]); e /= np.linalg.norm(e)
    g = np.cross(d,e); t = np.linspace(0,2*np.pi,73); return np.concatenate([p+d*s+dia/2*(np.outer(np.cos(t),e)+np.outer(np.sin(t),g)) for s in np.linspace(a,b,n)])
at = lambda c, d, z=88.: (c+d*((z-c.z)/d.z)).toTuple()[:2]
def old(mode):
    if mode == "sup":
        b = cq.importers.importStep(C.REF+"angled-supported-curl-bracket-v6-left.step"); pc,pd = C.old_axis(b,(-56,39,6)); hc,hd = C.old_axis(b,(67,10,0))
    else:
        b = cq.importers.importStep(C.REF+"hammer-supported-curl-bracket-vf-angled-pads-left.step").translate((10,.32,0)).mirror("YZ")
        pc,pd = C.old_axis(b,(-60,54,6)); hc,_ = C.old_axis(b,(66,57,80.6)); hc, hd = Ve(hc.x,hc.y-3.15,hc.z), Ve(0,-1,0)
    pd = pd*-1 if pd.z<0 else pd; hd = hd*-1 if mode=="sup" and hd.z<0 else hd; top = pc.y-PAD_D/2; L = GRIP_L+(EXT_L if mode=="sup" else 0); o = 3 if mode=="sup" else 0
    v,_ = b.val().tessellate(1,.2); k = "sup handle" if mode=="sup" else "hammer handle"
    F = {"pad":surf(pc,pd,PAD_D,15,15+PAD_L), k:surf(hc,hd,GRIP_D,o,o+L), "bracket":np.array([arr(p) for p in v])}
    if mode=="sup": hand = np.array(at(hc,hd)); g, d = np.array([hand[0],top-30]), np.array([1.,0.])
    else: hand = g = np.array([hc.x,hc.y-48]); d = np.array([hc.x-32+200, hc.y-47-(top-25)])
    d = d/np.linalg.norm(d); pad = np.array(at(pc,pd))
    sol = [("bracket",b.val(),"#b0662f"),("ham" if mode=="ham" else "sup",C.along(hc.toTuple(),hd.toTuple(),GRIP_D,o,o+L).val(),"#9a93c4"),("pad",C.along(pc.toTuple(),pd.toTuple(),PAD_D,15,15+PAD_L).val(),"#2b2b2d")]
    return F, dict(axis=lambda m:(g,d), sup=lambda:hand, pad=lambda q:pad), sol
def use(f, mode):
    R.axis, R.sup_grip, R.pad_centre = f["axis"], f["sup"], f["pad"]; D.sup_grip = f["sup"]; D.g, D.d = f["axis"](mode); D.M = mode
newF = R.parts(PX); newC = [(k,t,"#2a78d6" if k=="bracket" else c) for k,t,c in D.COL]; res = {}
def main():
    for m in ("ham","sup"):
        oF, of, sol = old(m); oC = [(k,D.tris(s),c) for k,s,c in sol]
        for n,F,f,col in (("original",oF,of,oC),("new",newF,NEW,newC)):
            use(f,m); tab = {t:limits(F,t,SOFT,mode=m) for t in (0,10,20,30)}; touch = limits(F,20,0.,0.,mode=m)[2]
            L = np.array([load(t,20.,PX,m) for t in TH]); lo,_,hi,why = tab[20]; pk = L[:,0].max(); on = TH[np.argmax(L[:,1]>0)]
            res[m,n] = (f,col,lo,hi,on,touch); dist = f["sup"]()[0]-f["pad"](PX)[0] if m=="sup" else f["axis"](m)[0][0]-f["pad"](PX)[0]
            print(m,n,"dist %.0f pad to elbow %.0f |"%(dist,360-dist),{t:r and (float(r[0]),r[1],float(r[2]),r[3]) for t,r in tab.items()},"| touch",touch,"pads load",on,"peak",TH[L[:,0].argmax()],"top %.0f%%"%(100*L[int(hi),0]/pk),"lever %.0f"%pk, "biceps only", [float(limits(F,60,SOFT,mode=m,arm=a)[2]) for a in (320,360,400)])
    INK, MUT = "#1f1f1e","#6b6a66"; HUE = {"original":"#b0662f","new":"#2a78d6"}
    fig = plt.figure(figsize=(18,12.6),facecolor="white"); gs = fig.add_gridspec(2,4,height_ratios=[2.15,1],left=.02,right=.98,top=.83,bottom=.1,hspace=.12,wspace=.02)
    for j,(m,n) in enumerate((("ham","original"),("ham","new"),("sup","original"),("sup","new"))):
        f,col,lo,hi,on,touch = res[m,n]; use(f,m); D.COL = col; ax = fig.add_subplot(gs[0,j]); D.scene(ax,hi)
        ax.set_xlim(-190,560); ax.set_title("%s bracket"%n.capitalize(),fontsize=18,fontweight="bold",color=HUE[n],pad=26); ax.text(.5,1.01,"top of the curl: %.0f°"%hi,transform=ax.transAxes,ha="center",va="bottom",fontsize=15,color=INK)
    for j,(m,t) in enumerate((("ham","Hammer curl"),("sup","Supination curl"))):
        fig.text(.262+.48*j,.905,t,ha="center",fontsize=22,fontweight="bold",color=INK); ax = fig.add_subplot(gs[1,2*j:2*j+2]); p = ax.get_position(); ax.set_position([p.x0+.055,p.y0,p.width-.07,p.height])
        for y,n in ((1,"original"),(0,"new")):
            f,col,lo,hi,on,touch = res[m,n]; ax.barh(y,hi-lo,left=lo,height=.42,color=HUE[n]); ax.text(hi-2,y,"%.0f°"%hi,ha="right",va="center",fontsize=16,fontweight="bold",color="white"); ax.text(-3,y,n.capitalize(),ha="right",va="center",fontsize=15,color=INK)
            ax.plot([on,on],[y-.21,y+.21],color="white",lw=3); ax.text(on,y-.25,"pads press from %.0f°"%on,ha="left",va="top",fontsize=12,color=MUT)
        ax.axvline(142,color=MUT,lw=1,ls=(0,(4,3))); ax.text(141,1.62,"bare arm 142°",ha="right",va="top",fontsize=12,color=MUT)
        ax.set_xlim(0,152); ax.set_ylim(-.65,1.65); ax.set_yticks([]); ax.set_xticks(range(0,151,30)); ax.tick_params(labelsize=12,length=0); ax.set_xlabel("Elbow bend (0° = straight arm)",fontsize=13); ax.grid(axis="x",color="#e4e3df",lw=.8); ax.set_axisbelow(True)
        [ax.spines[k].set_visible(False) for k in ("top","right","left")]
    fig.suptitle("Range of motion: original brackets vs new combined bracket",fontsize=25,fontweight="bold",color=INK,y=.98)
    fig.text(.5,.022,"Same simulated body and handles for all. Your 360 mm elbow to grip. Assumed: flexed upper arm 36 cm, upper arms 20° forward, low pulley 0.7 m in front.",ha="center",fontsize=13,color=MUT)
    fig.savefig(f"{C.ROOT}/previews/comparison/curl_range.png",dpi=80)

if __name__ == "__main__": main()
