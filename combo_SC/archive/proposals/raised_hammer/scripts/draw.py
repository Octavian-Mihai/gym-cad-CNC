import sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, os
o = sys.argv[1]; out = os.path.dirname(os.path.abspath(__file__))+"/../raised_hammer_comparison.png"; k = 280/136; X = lambda x: 500+(x-20)*k; Y = lambda y: 280-y*k
fig,ax = plt.subplots(2,3,figsize=(22,13.5),facecolor="white",gridspec_kw=dict(height_ratios=[560,760]))
for j,(n,t,c,hx,hy,cap) in enumerate((("orig","ORIGINAL hammer bracket","#b8734d",65.8,5.9,"hand 6 mm above swivel  ·  forearm level"),("new","CURRENT","#3f8a69",136.3,-46,"hand 46 mm below swivel  ·  forearm tilts 3°"),("prop","PROPOSED: tab 7 mm higher, angled 2°","#c26a00",135.,-38.5,"hand 38 mm below swivel  ·  forearm tilts 2°"))):
    a = ax[0][j]; a.imshow(plt.imread(f"{o}/{n}_s.png")); a.axis("off"); a.set_title(t,fontsize=21,fontweight="bold",color=c,pad=14)
    a.plot([0,999],[Y(0)]*2,color="#d00000",lw=1.6,ls="--"); a.text(6,Y(0)-8,"swivel level",color="#d00000",fontsize=13,va="bottom")
    a.plot(X(hx),Y(hy),"o",color="red",ms=14,mec="white",mew=2); a.set_xlim(0,1000); a.set_ylim(610,0)
    a.text(500,604,cap,ha="center",va="bottom",fontsize=16,color="#222")
    b = ax[1][j]; b.imshow(plt.imread(f"{o}/{n}_3.png")); b.axis("off")
fig.suptitle("Hammer curl position, same scale",fontsize=25,fontweight="bold",y=.985); fig.text(.5,.012,"Red dot = middle of the hand. Yellow = approximate swivel. The order files still use the CURRENT version.",ha="center",fontsize=15,color="#444")
fig.subplots_adjust(.005,.035,.995,.9,.01,.03); fig.savefig(out,dpi=80)
