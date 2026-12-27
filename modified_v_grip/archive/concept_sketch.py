"""Front-view concept study, mm. x = out from centre, z = up from hub rotation axis.
Rogue numbers are scaled off the product photo (14.4 in width = 1012 px), so +/- 2 mm."""
import os, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle
L, HD = 127., 32.                 # Rogue H-5 handle
CAPT, CAPR = 28., 25.             # end cap
XI, T = 20.6, 7.94                # hub-side face of bracket, 5/16 plate
HEAD = np.array([36., 0.])        # outer end of hub bolt head
F = 500.                          # N per hand (1000 N cable)
FY, W, SQ = 250., 42., 12.        # yield, bracket width at hub, ASSUMED square hole
d = lambda th: np.array([np.sin(th), -np.cos(th)])   # handle direction
u = lambda th: np.array([np.cos(th), np.sin(th)])    # along the tab, outward/up
def numbers(P, th):
    G = P + d(th)*L/2
    width = 2*(P + d(th)*(L+CAPT) + u(th)*CAPR)[0]
    v = HEAD - P; clear = abs(v[0]*d(th)[1] - v[1]*d(th)[0]) - HD/2
    M = F*(G[0]-XI-T/2)/1000
    sf = lambda t: FY/(M*1000/((W-SQ)*t**2/6))
    return dict(G=G, width=width, clear=clear, M=M, sf14=sf(6.35), sf516=sf(7.94))
def swapP(inc):                   # one-bend bracket, tab-face centre
    if inc == 90: return np.array([55.4, 45.9])
    if inc == 70: return np.array([62., 52.])
    return np.array([45.5, 47.6]) # 120: same finger room as Rogue 90
C, OFF = np.array([50., 64.]), 28.   # hinge pivot; pivot to tab face
RIN = 22.                            # index-hole radius
def bar(ax, a, b, w, **k):
    a, b = np.array(a,float), np.array(b,float); t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]])*w/2
    ax.add_patch(Polygon([a+n,b+n,b-n,a-n], **k))
def draw(ax, kind, inc):
    th = np.radians(inc/2); P = swapP(inc) if kind=="A" else C + d(th)*OFF
    for s in (1,-1):
        m = lambda p: (s*p[0], p[1])
        bar(ax, m(P), m(P+d(th)*L), HD, fc="#c9cdd2", ec="#555")
        bar(ax, m(P+d(th)*L), m(P+d(th)*(L+CAPT)), 2*CAPR, fc="#333", ec="k")
        xc = XI+T/2
        if kind=="A":
            c = P - d(th)*T/2                      # tab mid-plane
            zb = c[1]-(c[0]-xc)*np.tan(th); B=np.array([xc,zb])
            ax.plot(*zip(m((xc,-20)),m(B),m(c+u(th)*18)), color="#d9480f", lw=6, solid_joinstyle="round", solid_capstyle="butt")
        else:
            bar(ax, m((xc,-20)), m((xc,72)), T, fc="#d9480f", ec="k", lw=.5)
            bar(ax, m((xc,64)), m(C), 44, fc="#f4a261", ec="k", lw=.5)
            ax.add_patch(Circle(m(C), 28, fc="#4dabf7", ec="k", lw=.7, alpha=.85))
            bar(ax, m(P-d(th)*T+u(th)*20), m(P-d(th)*T-u(th)*20), T, fc="#1971c2", ec="k", lw=.5)
            ax.add_patch(Circle(m(C), 5, fc="w", ec="k"))
            for i,(b,g) in enumerate(((210,70),(140,90),(70,120))):
                a=np.radians(b); ax.add_patch(Circle(m(C+RIN*np.array([np.cos(a),np.sin(a)])),3.8,fc="#ffd43b" if g==inc else "none",ec="k"))
        ax.add_patch(Rectangle((s*36 if s<0 else 28.5,-8),7.5,16,fc="#222"))
        ax.plot(*m(P+d(th)*L/2),"r+",ms=11,mew=2)
    ax.add_patch(Rectangle((-18,-20),36,55,fc="#777",ec="k")); ax.add_patch(Rectangle((-14,35),28,18,fc="#aaa",ec="k"))
    ax.axhline(0,color="r",lw=.7,ls="--")
    r=numbers(P,th)
    ax.set_title(f"{inc}°   width {r['width']:.0f} mm ({r['width']/25.4:.1f} in)\ngrip centre {round(r['G'][1])+0:+d} mm from rotation axis",fontsize=11)
    ax.set_xlim(-235,235); ax.set_ylim(-125,105); ax.set_aspect("equal"); ax.axis("off")
    return r
if __name__=="__main__":
    fig,axs=plt.subplots(2,3,figsize=(17,9.6))
    for j,k in enumerate("AB"):
        for i,inc in enumerate((70,90,120)):
            r=draw(axs[j,i],k,inc)
            print(k,inc,{a:np.round(b,1).tolist() for a,b in r.items()})
            if k=="B": print("   index pin N", round(F*(r['G'][0]-C[0])/RIN))
    fig.text(.5,.955,"A. Swap brackets: one bent pair per angle (orange)",ha="center",fontsize=15,weight="bold")
    fig.text(.5,.475,"B. Indexed hinge: blue plate turns on the pivot, pin goes in the yellow hole",ha="center",fontsize=15,weight="bold")
    fig.text(.5,.015,"Concept sketch, scaled from Rogue's photo. Red dashes = hub rotation axis, red + = middle of grip. Not for manufacture.",ha="center",fontsize=10)
    fig.subplots_adjust(left=.01,right=.99,top=.89,bottom=.03,hspace=.28,wspace=.02)
    fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)),"concepts.png"),dpi=110)
