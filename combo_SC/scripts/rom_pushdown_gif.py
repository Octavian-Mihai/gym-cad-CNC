"""Animated pushdown on the new bracket (argument: ham or sup), leaning 20 deg, from 110 deg of bend to the straightest point."""
import sys
from rom_pushdown_draw import *
from matplotlib.animation import FuncAnimation, PillowWriter
m = sys.argv[1]; LEAN, TOP = 20, 110; NAME, OUT = {"ham":("Hammer grip pushdown","pushdowns/hammer_grip"),"sup":("Bar grip pushdown","pushdowns/bar_grip")}[m]
F, f, col = RC.newF, RC.NEW, RC.newC; lo,_,hi,_ = limits(F,TILT,LEAN,f,m); assert hi >= TOP; print(m,"bend from",TOP,"to",lo)
seq = list(np.linspace(TOP,lo,22)); seq = [TOP]*4+seq+[lo]*7+seq[::-1]
fig,ax = plt.subplots(figsize=(6,8.4),facecolor="white"); fig.subplots_adjust(0,0.04,1,.92)
def fr(i):
    ax.clear(); scene(ax,seq[i],LEAN,f,col,m); ax.set_xlim(-330,590); ax.set_ylim(-960,300); ax.set_title("%s: %3.0f° of bend"%(NAME,seq[i]),fontsize=16,fontweight="bold",color=INK)
fig.text(.5,.015,"Leaning 20°, elbows 10° forward. 0° = full lockout. Simulated.",ha="center",fontsize=11,color=MUT)
FuncAnimation(fig,fr,frames=len(seq)).save(f"{RC.C.ROOT}/previews/{OUT}.gif",writer=PillowWriter(fps=14),dpi=75)
