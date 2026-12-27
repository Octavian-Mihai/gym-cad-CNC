"""Red-point drawing of the pad-to-hand distance, measured in the plane of the forearm (88 mm out from the plate)."""
from compare_originals import *
Z = 88.
def at(a, b, z=Z):                      # point on the line a-b at height z
    t = (z-a.z)/(b.z-a.z); return a + (b-a)*t
ctr = lambda s: s.val().Center()
def ax_(f, x, y): return at(ctr(f(cyl(x,y,0,1,1))), ctr(f(cyl(x,y,150,1,1))))
b = cq.importers.importStep(REF+"angled-supported-curl-bracket-v6-left.step")
pc,pd = old_axis(b,(-56,39,6)); hc,hd = old_axis(b,(67,10,0)); o_s = at(pc,pc+pd), at(hc,hc+hd)
b = cq.importers.importStep(REF+"hammer-supported-curl-bracket-vf-angled-pads-left.step").translate((10,.32,0)).mirror("YZ")
pc,pd = old_axis(b,(-60,54,6)); hc,_ = old_axis(b,(66,57,80.6)); o_h = at(pc,pc+pd), Ve(hc.x,hc.y-3.15-48)
hx = ctr(N.S(cyl(N.HX,0,TAB_H[1],1,1,"y"))).x
def new_pts(q):
    p = ax_(P,q,N.PY); return (p,ax_(N.S,N.SX,N.SY)), (p,Ve(hx,N.FACE-48))
pts = {"orig":(o_s,o_h), "front":new_pts(N.PADS[0]), "rear":new_pts(N.PADS[1])}
WATCH = (90., 110.)     # user's watch band, measured from the middle of the grip
CONTACT = 25.           # half length of pad contact with about 8 mm of foam squash
for k,v in pts.items():
    for m,(p,h_) in zip(("sup","hammer"),v):
        d = h_.x-p.x
        print("%-7s %-7s pad x %.1f hand x %.1f distance %.1f | pad share %.0f%% | pad edge to watch band %.0f mm" % (k,m,p.x,h_.x,d,100*h_.x/d,d-CONTACT-WATCH[1]))
if __name__ == "__main__":
    Wd,Hh,sc,fx,fy = 1000,560,118.,15.,0.; k_ = Hh/2/sc
    X=lambda x: Wd/2+(x-fx)*k_; Y=lambda y: Hh/2-(y-fy)*k_
    fig, ax = plt.subplots(3,2,figsize=(19,17),facecolor="white")
    with tempfile.TemporaryDirectory() as td:
        for i,((n,c,*sc2),v) in enumerate(zip(rows,pts.values())):
            for j,(p,h_) in enumerate(v):
                f=f"{td}/{i}{j}.png"; png(sc2[j],f,[V[0]],(Wd,Hh),scale=sc,focal=(fx,fy,-21)); a=ax[i][j]; a.imshow(plt.imread(f)); a.axis("off")
                top=p.y-PAD_D/2; yd=Y(90); w0,w1=h_.x-WATCH[1],h_.x-WATCH[0]
                a.add_patch(plt.Rectangle((X(w0),Y(top)),(w1-w0)*k_,62*k_,fc="#ffd000",ec="black",alpha=.45,lw=1.5,hatch="//"))
                a.text(X((w0+w1)/2),Y(top-66),"watch band\n90-110 mm",ha="center",va="top",fontsize=12,fontweight="bold")
                a.plot([X(p.x-CONTACT),X(p.x+CONTACT)],[Y(top)]*2,color="#0066ff",lw=7,solid_capstyle="butt")
                g=h_.x-p.x-CONTACT-WATCH[1]
                a.text(12,Y(top-74),"overlaps watch by %.0f mm"%-g if g<0 else "clears watch by %.0f mm"%g,ha="left",va="top",fontsize=14,fontweight="bold",color="#c00000" if g<0 else "#0a7a2f")
                for q in (p,h_):
                    a.plot([X(q.x)]*2,[Y(q.y),yd-8],color="red",lw=1.4,ls="--"); a.plot(X(q.x),Y(q.y),"o",color="red",ms=14,mec="white",mew=2)
                a.annotate("",(X(h_.x),yd),(X(p.x),yd),arrowprops=dict(arrowstyle="<->",color="red",lw=2.5))
                a.text((X(p.x)+X(h_.x))/2,yd-8,"%.0f mm"%(h_.x-p.x),color="red",ha="center",va="bottom",fontsize=20,fontweight="bold")
                a.set_xlim(0,Wd); a.set_ylim(Hh,-25); a.set_title(n+("   SUPINATION" if j==0 else "   HAMMER"),fontsize=15,fontweight="bold",color=c)
    fig.text(.5,.008,"Side view, same scale. Red = middle of pad to middle of fist, along the forearm. Yellow = your watch band. Blue = where the pad presses (about 50 mm long, an estimate).",ha="center",fontsize=13)
    fig.subplots_adjust(.01,.03,.99,.97,.01,.07); fig.savefig(f"{ROOT}/previews/1_pad_to_hand_red_points.png",dpi=95)
