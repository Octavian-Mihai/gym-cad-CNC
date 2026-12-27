"""shots.py main|proposal outdir : hammer side view, zoomed; and bracket-only side view."""
import sys, os
me = os.path.dirname(os.path.abspath(__file__)); top = os.path.abspath(me+"/../../.."); m, out = sys.argv[1:3]
sys.path[:] = [p for p in sys.path if p != me]; sys.path[:0] = ([me] if m=="proposal" else [])+[top+"/scripts"]
import build_combo; build_combo.ROOT = top
import compare_originals as C
from rend import png
V = [((0,0,1),(0,1,0))]; col = (.93,.55,.15) if m=="proposal" else C.NF
sc = [(a,col if c==C.NF else c,o) for a,c,o in C.noflip("ham",C.N.PX)]
png(sc,f"{out}/{m}_s.png",V,(1100,640),scale=118,focal=(35,-22,-21))
png([(a,c,o) for a,c,o in sc if c!=C.SK],f"{out}/{m}_3.png",[((.75,.6,.8),(0,1,0))],(1100,760),scale=205,focal=(15,-20,-21))
