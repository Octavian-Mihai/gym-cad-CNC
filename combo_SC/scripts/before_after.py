"""Current bracket laid over the heavier v5 bracket."""
from render_final import *
import render_final as RF
new = L; old = cq.importers.importStep(f"{ROOT}/archive/v5_five_holes_heavy/sendcutsend/combo_SC_bracket_left.step")
Rd, St = (.93,.45,.42), (.36,.39,.43); fig,ax = plt.subplots(1,2,figsize=(17,7.4),facecolor="white",gridspec_kw=dict(width_ratios=[1.7,1]))
for a,d,up,off,t,z in ((ax[0],(0,0,1),(0,1,0),(0,0,-30),"Side",(1500,800)),(ax[1],(0,1,0),(-1,0,0),(0,-30,0),"Hammer tab from above",(900,800))):
    RF.ACT[:] = [actor(old.translate(off),Rd),actor(new,St)]; a.imshow(shot(d,up,z)); a.axis("off"); a.set_title(t,fontsize=18,color="#333")
fig.suptitle("Red = steel removed. 1.15 kg to 0.91 kg per bracket",fontsize=23,fontweight="bold",color="#1f1f1e"); fig.subplots_adjust(.01,.02,.99,.85,.02)
fig.savefig(f"{ROOT}/archive/proposals/slimmed_bracket.png",dpi=85)
