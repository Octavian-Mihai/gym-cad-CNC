"""shots.py main|proposal outdir : hammer side and 3D views, same camera."""
import sys, os
me = os.path.dirname(os.path.abspath(__file__)); top = os.path.abspath(me+"/../../.."); m, out = sys.argv[1:3]
sys.path[:] = [p for p in sys.path if p != me]; sys.path[:0] = ([me] if m=="proposal" else [])+[top+"/scripts"]
import build_combo; build_combo.ROOT = top
import compare_originals as C
from rend import png
W = [((0,0,1),(0,1,0))]; W3 = [((.75,.6,.8),(0,1,0))]
S_ = {"new":C.noflip("ham",C.N.PX)}
if m=="main": S_["orig"] = C.old_ham()
for k,sc in S_.items():
    if m=="proposal": sc = [(a,(.93,.55,.15) if c==C.NF else c,o) for a,c,o in sc]
    n = k if m=="main" else "prop"; png(sc,f"{out}/{n}_s.png",W,(1000,560),scale=136,focal=(20,0,-21)); png(sc,f"{out}/{n}_3.png",W3,(1000,760),scale=200,focal=(10,-20,-21))
if m=="proposal": print("hand", C.N.S(C.N.Z_(C.N.cyl(C.N.HX,C.N.FACE-48,C.N.TAB_H[1],1,1,"y"))).val().Center().toTuple())
