"""One-page letter-size measuring checklist (PDF + PNG)."""
import os, textwrap, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
H=os.path.dirname(os.path.abspath(__file__))
fig=plt.figure(figsize=(8.5,11)); T=lambda x,y,s,**k:fig.text(x,y,s,**{**dict(va="top",fontsize=8.6),**k})
T(.06,.965,"Rogue Rotating V-Grip: measure before ordering the hinge",fontsize=15,weight="bold")
T(.06,.938,"Use calipers, in mm. Do no. 4 first, then take one side bracket off the hub. Date: ____________",fontsize=9)
def tag(ax,n,x,y,to=None):
    if to: ax.annotate("",to,(x,y),arrowprops=dict(arrowstyle="-",color="#c92a2a",lw=1))
    ax.add_patch(Circle((x,y),4.6,fc="#c92a2a",ec="none",zorder=5)); ax.text(x,y-.2,str(n),color="w",ha="center",va="center",fontsize=9,weight="bold",zorder=6)
def dim(ax,a,b): ax.annotate("",a,b,arrowprops=dict(arrowstyle="<->",color="#c92a2a",lw=1.2,shrinkA=0,shrinkB=0))
# front view: left bracket fitted, right bracket removed
ax=fig.add_axes([.05,.66,.52,.235]); ax.set_xlim(-92,82); ax.set_ylim(-42,92); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Hub from the front, right bracket removed",fontsize=9.5)
ax.add_patch(Rectangle((-18.5,-20),37,55,fc="#bbb",ec="k")); ax.add_patch(Rectangle((-14,35),28,18,fc="#ddd",ec="k")); ax.add_patch(Circle((0,43),5.5,fc="w",ec="k"))
ax.add_patch(Rectangle((18.5,-10),2.5,20,fc="#d9a441",ec="k")); ax.add_patch(Rectangle((-21,-10),2.5,20,fc="#d9a441",ec="k"))
ax.add_patch(Rectangle((21,-5.6),7,11.2,fc="#777",ec="k"))
ax.plot([-25,-25,-55],[-20,22,52],color="#444",lw=9,solid_capstyle="butt",solid_joinstyle="round")
ax.add_patch(Polygon([(-49,57.5),(-69,37.5),(-92,14.5),(-92,14.6)],fc="none",ec="none"))
dim(ax,(-21,-28),(21,-28)); tag(ax,4,0,-37)
dim(ax,(21,15),(28,15)); tag(ax,3,48,26,(28,15.5)); tag(ax,1,50,0,(28,0))
tag(ax,5,-68,10,(-28,2)); tag(ax,6,-72,72,(-50,47))
ax.add_patch(Rectangle((-6,56),12,28,fc="none",ec="#555",ls="--")); tag(ax,8,34,72,(6,72)); ax.text(41,72,"carabiner",fontsize=8,va="center")
# removed bracket
ax=fig.add_axes([.58,.66,.37,.235]); ax.set_xlim(-45,55); ax.set_ylim(-42,92); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Removed bracket, flat side",fontsize=9.5)
import numpy as np
a=np.radians(np.linspace(180,360,30)); ax.add_patch(Polygon([(-21,60)]+[(21*np.cos(t),21*np.sin(t)) for t in a]+[(21,60)],fc="#eee",ec="k"))
ax.add_patch(Rectangle((-5.6,-5.6),11.2,11.2,fc="w",ec="k",lw=1.4)); ax.plot([0,0],[-30,68],color="#1971c2",ls="-.",lw=1); ax.plot([-21,21],[34,34],color="#999",lw=1); ax.text(24,34,"bend",fontsize=8,va="center",color="#666")
tag(ax,1,38,0,(5.6,0)); tag(ax,2,-34,14,(-5.6,3)); ax.text(0,72,"centre line",color="#1971c2",fontsize=8,ha="center")
rows=[
("1","Square hole in Rogue's bracket (also note the hub's square stub)","11.25","hole 11.15 to 11.40","Set SQ to Rogue's hole size"),
("2","Is the square straight to the bracket's centre line?","0°","within 1°","Stop: hole must be redrawn at that angle"),
("3","How far the square stub sticks out","none","4.0 to 6.0 (1/4\") or 4.0 to 7.6 (5/16\")","Too long: spacer washer under the hub bolt. Too short: stop"),
("4","Gap between the two brackets, before taking one off","42","40 or more","Part is unchanged; width shifts by the difference. Under 40: stop"),
("5","Rogue bracket thickness","7.94","7.7 to 8.2","Changes the washer needed under the bolts"),
("6","Handle bolt: thread, head width, head height","1/2-13, 22.2, 6.7","1/2-13, head no bigger","Set HBOLT to thread diameter + 0.3; bigger head: recheck"),
("7","Handle: diameter and length without the cap","32 / 127","within 1 mm","Set HD and L"),
("8","Carabiner width, widest way across","none","at least 2 less than no. 4","Use a narrower carabiner"),
("9","Your fist on a 32 mm bar, thickest across","76","76 or less","Bigger: raise C (pivot x) by the extra. Tightest at 70°"),
]
X=[.06,.095,.375,.485,.565,.725,.94]; y=.645
hd=["","Measure","Assumed","Yours","OK if","If not"]
for x,h in zip(X,hd): T(x+.004,y,h,weight="bold",fontsize=9)
y-=.02; line=lambda y,**k:fig.add_artist(plt.Line2D([X[0],X[-1]],[y,y],color="#888",lw=.7)); line(y)
wrap=[3,36,14,0,20,28]
for r in rows:
    c=[r[0],r[1],r[2],"",r[3],r[4]]; L=[textwrap.wrap(s,w) if w else [""] for s,w in zip(c,wrap)]
    n=max(map(len,L)); h=max(.0425,n*.0135+.008)
    for x,l,i in zip(X,L,range(6)): T(x+.004,y-.005,"\n".join(l),weight="bold" if i==0 else "normal",linespacing=1.15,fontsize=8.4)
    y0=y; y-=h; line(y)
    for x in (X[3],X[4]): fig.add_artist(plt.Line2D([x,x],[y0,y],color="#888",lw=.7))
y-=.018
T(.06,y,"Before you order",weight="bold",fontsize=10.5)
for i,s in enumerate(["Every row is OK, or its fix has been made in scripts/hinge.py",
  "Rerun check.py and export.py after any change; rerun fea.py too if the pivot moved",
  "Handle bolt still tightens fully with the new plate (it goes 1.6 mm deeper in 1/4\" steel: add a 1/16\" washer)",
  "Try one base first: print cad/base_flat_reference at 100% and check the square hole against the hub stub",
  "Order 2 bases and 2 arms from the STEP files, 1/4\" 4130"]):
    yy=y-.027-i*.0205; fig.add_artist(Rectangle((.062,yy-.0105),.0125,.0097,fill=False,ec="k",lw=1,transform=fig.transFigure)); T(.085,yy,s,fontsize=9)
print("bottom",round(yy,3))
fig.savefig(H+"/../measuring_checklist.pdf"); fig.savefig(H+"/../previews/measuring_checklist.png",dpi=110)
