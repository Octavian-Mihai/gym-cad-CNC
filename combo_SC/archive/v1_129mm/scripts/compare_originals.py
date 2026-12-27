"""Original brackets vs combo_SC with the same grips, pads, forearms, camera and scale."""
from build_combo import *
from rend import png
import tempfile, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
REF = f"{ROOT}/reference/"
OLD, NEW, GR, IDLE, PD, HB, SK = (.72,.45,.30),(.30,.45,.65),(.62,.6,.72),(.62,.6,.72),(.12,.12,.13),(.8,.68,.3),(.9,.68,.55)
def rodx(y, z, d): return cq.Workplane("YZ").center(y, z).circle(d/2).extrude(245).translate((-200,0,0))
def along(p, d, dia, a, b):
    d = Ve(*d).normalized(); return cq.Workplane(obj=cq.Solid.makeCylinder(dia/2, b-a, Ve(*p)+d*a, d))
def old_axis(shape, near):      # hole axis read from the STEP, pointing outboard
    best = min((f for f in shape.faces("%CYLINDER").vals() if abs(f._geomAdaptor().Cylinder().Radius()-6.5)<.01),
               key=lambda f: (f.Center()-Ve(*near)).Length)
    a = best._geomAdaptor().Cylinder().Axis().Direction(); c = best.Center(); d = Ve(a.X(),a.Y(),a.Z())
    return c, d
def pads(c, d):
    if d.z < 0: d = d * -1
    c, d = c.toTuple(), d.toTuple()
    return along(c,d,PAD_D,3+12,3+12+PAD_L).edges().fillet(14), along(c,d,PAD_TUBE,3,PAD_L+17), along(c,d,19,-12,-3)
def fin(items, flip=False):
    items = items + [(mir(q),c,o) for q,c,o in items]
    hb = hub().rotate((0,0,0),(0,0,1),180) if flip else hub()
    items.append((hb,HB,1))
    return [((q.rotate((0,0,0),(1,0,0),180) if flip else q).val(),c,o) for q,c,o in items]
info = {}
def old_sup():
    b = cq.importers.importStep(REF+"angled-supported-curl-bracket-v6-left.step")
    pc, pd = old_axis(b,(-56,39,6)); hc, hd = old_axis(b,(67,10,0)); p,t,k = pads(pc,pd); h=hc.toTuple(); u=hd.toTuple()
    top = pc.y-PAD_D/2; info["old sup"] = (hc.x-pc.x, pc.y-hc.y, -top)
    return fin([(b,OLD,1),(p,PD,1),(t,GR,1),(k,PD,1),(along(h,u,GRIP_D,3,3+GRIP_L+EXT_L),GR,1),(along(h,u,19,-12,-3),PD,1),
                (rodx(top-30,100,60),SK,.45),(along(h,u,GRIP_D+50,41,136),SK,.45)])
def old_ham():
    b = cq.importers.importStep(REF+"hammer-supported-curl-bracket-vf-angled-pads-left.step")
    b = b.translate((10,.32,0)).mirror("YZ")          # swivel to origin, hands to +x like the others
    pc, pd = old_axis(b,(-60,54,6)); hc, _ = old_axis(b,(66,57,80.6)); p,t,k = pads(pc,pd)
    y = hc.y-3.15; top = pc.y-PAD_D/2; info["old hammer"] = (hc.x-pc.x, pc.y-y, -top)
    dn = (0,-1,0); q = (hc.x,y,hc.z)
    return fin([(b,OLD,1),(p,PD,1),(t,GR,1),(k,PD,1),(along(q,dn,GRIP_D,0,GRIP_L),GR,1),(along(q,dn,HEAD_D,-13,-6.3),PD,1),
                (rodx(top-32,88,64),SK,.45),(along(q,dn,GRIP_D+50,1,96),SK,.45)])
L = bent()
def new(mode):
    s = side(); H = hands(); col = lambda k: PD if k=="pad" or "head" in k else GR
    top = PAD_Y-PAD_D/2 if mode=="sup" else -PAD_Y-PAD_D/2
    info["new "+("sup" if mode=="sup" else "hammer")] = (SUP_X-PAD_X, PAD_Y-SUP_Y if mode=="sup" else -PAD_Y+TAB_Y+T, -top)
    arm = rodx(top-30,100,60) if mode=="sup" else rodx(-top+32,88,64)
    return fin([(L,NEW,1)]+[(q,col(k),1) for k,q in s.items()]+[(arm,SK,.45),(H[mode],SK,.45)], mode=="ham")
import build_noflip as N
NF = (.25,.55,.42)
def noflip(mode):
    s = N.side(); L2 = N.bent(); H = N.hands(); top = N.PY-PAD_D/2
    y = N.SY if mode=="sup" else N.FACE
    x = SUP_X if mode=="sup" else S(cyl(N.HX,N.FACE,TAB_H[1],1,1,"y")).val().Center().x
    info["noflip "+("sup" if mode=="sup" else "hammer")] = (x-N.PX, N.PY-y, -top)
    return fin([(L2,NF,1)]+[(q,PD if k=="pad" or "head" in k else GR,1) for k,q in s.items()]+[(N.forearms()[mode],SK,.45),(H[mode],SK,.45)])
V = [((0,0,1),(0,1,0)), ((.75,.6,.8),(0,1,0))]
rows = [("ORIGINAL (two separate brackets)",OLD,old_sup(),old_ham()), ("FLIP version (turn over to switch)",NEW,new("sup"),new("ham")),
        ("NO-FLIP version (move your hands)",NF,noflip("sup"),noflip("ham"))]
def main():
    fig, ax = plt.subplots(3,2,figsize=(18,16.5),facecolor="white")
    with tempfile.TemporaryDirectory() as td:
        for i,(n,c,*sc) in enumerate(rows):
            for j in range(2):
                f = f"{td}/{i}{j}.png"; png(sc[j],f,V,(900,800),scale=225,focal=(10,5,-21))
                im = plt.imread(f)[60:760]; ax[i][j].imshow(im); ax[i][j].axis("off")
                ax[i][j].set_title(n+("   SUPINATION" if j==0 else "   HAMMER"),fontsize=16,fontweight="bold",color=c)
    fig.text(.5,.01,"Same grips, pads, camera and scale in every panel. Skin colour = stand-in forearms and fists, yellow = approximate swivel.",ha="center",fontsize=13)
    fig.subplots_adjust(.005,.03,.995,.97,.01,.06); fig.savefig(f"{ROOT}/previews/6_original_vs_flip_vs_noflip.png",dpi=100)
    png([(N.bent().val(),NF,1)], f"{ROOT}/previews/7_bracket_noflip_left.png", [V[0],((0,-1,0),(0,0,1)),((.6,.5,.9),(0,1,0))])
    print("%-14s %10s %10s %24s" % ("","reach","pad-grip y","swivel above forearm top"))
    for k,v in info.items(): print("%-14s %10.1f %10.1f %24.1f" % (k,*v))
if __name__ == "__main__": main()
