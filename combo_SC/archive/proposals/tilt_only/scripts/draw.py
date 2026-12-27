import sys, os, math, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
o = sys.argv[1]; out = os.path.dirname(os.path.abspath(__file__))+"/../tilt_comparison.png"; k = 320/118; X = lambda x: 550+(x-35)*k; Y = lambda y: 320-(y+22)*k
sl = math.radians(3.2); fig,ax = plt.subplots(2,2,figsize=(20,14),facecolor="white",gridspec_kw=dict(height_ratios=[640,700]))
for j,(n,t,c,hx,hy,an,cap) in enumerate((("main","CURRENT","#3f8a69",136.3,-46,0.,"handle is about 3° off square to the forearm"),("proposal","PROPOSED: hammer tab tilted 3°","#c26a00",133.9,-45.4,sl,"handle is square (90°) to the forearm"))):
    a = ax[0][j]; a.imshow(plt.imread(f"{o}/{n}_s.png")); a.axis("off"); a.set_title(t,fontsize=23,fontweight="bold",color=c,pad=12)
    d = (math.cos(sl),-math.sin(sl)); h = (math.sin(an),math.cos(an))            # forearm and handle directions
    a.plot([X(hx-195*d[0]),X(hx+22*d[0])],[Y(hy-195*d[1]),Y(hy+22*d[1])],color="#0055d4",lw=2.6); a.plot([X(hx-82*h[0]),X(hx+66*h[0])],[Y(hy-82*h[1]),Y(hy+66*h[1])],color="#d00000",lw=2.6)
    s = 15; q = [(hx-s*d[0],hy-s*d[1]),(hx-s*d[0]-s*h[0],hy-s*d[1]-s*h[1]),(hx-s*h[0],hy-s*h[1])]
    if an: a.plot([X(x) for x,_ in q],[Y(y) for _,y in q],color="#111",lw=2.2)
    a.set_xlim(0,1100); a.set_ylim(700,0); a.text(550,692,cap,ha="center",va="bottom",fontsize=19,color="#222")
    b = ax[1][j]; b.imshow(plt.imread(f"{o}/{n}_3.png")); b.axis("off")
fig.suptitle("Hammer handle angle, same scale",fontsize=26,fontweight="bold",y=.985); fig.text(.5,.012,"Blue = forearm direction. Red = handle direction. Hand height is practically the same in both. The order files still use the CURRENT version.",ha="center",fontsize=16,color="#444")
fig.subplots_adjust(.005,.04,.995,.92,.01,.02); fig.savefig(out,dpi=80)
