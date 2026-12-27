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
neg = lambda v: Ve(v.x,-v.y,v.z)
f_p = ax_(P,PAD_X,PAD_Y); n_p = ax_(P,N.PX,N.PY)
hx = lambda x: ctr(S(cyl(x,0,TAB_H[1],1,1,"y"))).x
pts = {"orig":(o_s,o_h), "flip":((f_p,ax_(S,SUP_X,SUP_Y)),(neg(f_p),Ve(hx(SUP_X),-(TAB_Y+T+48)))),
       "noflip":((n_p,ax_(S,N.SX,N.SY)),(n_p,Ve(hx(N.HX),N.FACE-48)))}
for k,v in pts.items():
    for m,(p,h_) in zip(("sup","hammer"),v): print("%-7s %-7s pad x %.1f hand x %.1f distance %.1f | pad share %.0f%%" % (k,m,p.x,h_.x,h_.x-p.x,100*h_.x/(h_.x-p.x)))
if __name__ == "__main__":
    Wd,Hh,sc,fx,fy = 1000,560,118.,20.,0.; k_ = Hh/2/sc
    fig, ax = plt.subplots(3,1,figsize=(10,17.6),facecolor="white")
    with tempfile.TemporaryDirectory() as td:
        for i,((n,c,_,ham),(p,h_)) in enumerate(zip(rows,[v[1] for v in pts.values()])):
            f=f"{td}/{i}.png"; png(ham,f,[V[0]],(Wd,Hh),scale=sc,focal=(fx,fy,-21)); a=ax[i]; a.imshow(plt.imread(f)); a.axis("off")
            X=lambda x: Wd/2+(x-fx)*k_; Y=lambda y: Hh/2-(y-fy)*k_; yd=Y(88)
            for q in (p,h_):
                a.plot([X(q.x)]*2,[Y(q.y),yd-8],color="red",lw=1.4,ls="--"); a.plot(X(q.x),Y(q.y),"o",color="red",ms=15,mec="white",mew=2)
            a.annotate("",(X(h_.x),yd),(X(p.x),yd),arrowprops=dict(arrowstyle="<->",color="red",lw=2.5))
            a.text((X(p.x)+X(h_.x))/2,yd-8,"%.0f mm"%(h_.x-p.x),color="red",ha="center",va="bottom",fontsize=20,fontweight="bold")
            a.text(X(p.x)-48*k_,Y(p.y),"A: pad\ncentre",color="red",ha="right",va="center",fontsize=14,fontweight="bold")
            a.text(X(h_.x)+45*k_,Y(h_.y),"B: hand\ncentre",color="red",ha="left",va="center",fontsize=14,fontweight="bold")
            a.set_xlim(0,Wd); a.set_ylim(Hh,-25); a.set_title(n+"  HAMMER",fontsize=16,fontweight="bold",color=c)
    fig.text(.5,.008,"Side view, same scale. Distance along the forearm from A (middle of the pad) to B (middle of your fist).",ha="center",fontsize=11.5)
    fig.subplots_adjust(.01,.03,.99,.97,.01,.07); fig.savefig(f"{ROOT}/previews/8_pad_to_hand_red_points.png",dpi=100)
