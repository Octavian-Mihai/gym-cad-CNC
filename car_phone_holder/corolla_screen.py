"""2023 Toyota Corolla Hybrid LE head-unit envelope (mm), from annotated tape-measure photos.
Axes: X = width, Y = up, Z = depth (Z=0 = front glass face, +Z toward the dash).
Edit PARAMS and rerun:  python3 corolla_screen.py     (needs trimesh, manifold3d, numpy)"""
import sys, glob, numpy as np
sys.path[:0] = glob.glob("/private/tmp/claude-501/*/*/scratchpad/libs")
import trimesh, manifold3d as m3d
from manifold3d import CrossSection as CS, Manifold as M, JoinType

# ---- PARAMS ----
H = 155.0                         # visible height (top edge to where it enters the dash trim)
W_TOP, W_BOT = 258.0, 273.0       # plan is a trapezoid: sides lean outward going down
R_PLAN = 8.0                      # plan corner radius
GLASS_W, GLASS_H, GLASS_T, GLASS_R = 235.0, 137.0, 2.0, 8.0
GLASS_DX, GLASS_TOP_MARGIN = 2.0, 10.0   # glass shifted right; bezel margin above glass
Z_BEZEL = 16.0                    # front bezel ends here (measured from glass face)
REAR_DROP = 5.0                   # rear housing top sits this far below bezel top
Z_FLAT = 22.6                     # rear top stays flat until here, then rounds over
Z_BACK_TOP, Z_BACK_BOT = 34.8, 38.0  # rear face depth where curve ends / at the bottom
CURVE_DROP = 16.0                 # vertical extent of the rear round-over
REAR_INSET = 3.0                  # rear housing narrower than bezel per side

def plan(inset=0.0):
    pts = [(-W_BOT/2,-H), (W_BOT/2,-H), (W_TOP/2,0), (-W_TOP/2,0)]
    cs = CS([np.array(pts)])
    if inset: cs = cs.offset(-inset, JoinType.Miter, 4.0, 8)
    return cs.offset(-R_PLAN, JoinType.Round, 2.0, 24).offset(R_PLAN, JoinType.Round, 2.0, 24)

def ext(cs, z0, z1): return M.extrude(cs, z1-z0).translate((0, 0, z0))

# glass plate
def rr(w, h, r, n=24):
    p=[]
    for cx,cy,a0 in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
        for a in np.radians(np.linspace(a0,a0+90,n)): p.append((cx+r*np.cos(a),cy+r*np.sin(a)))
    return np.array(p)
glass = M.extrude(CS([rr(GLASS_W, GLASS_H, GLASS_R)]), GLASS_T).translate(
        (GLASS_DX, -GLASS_TOP_MARGIN-GLASS_H/2, 0))

front = ext(plan(), GLASS_T, Z_BEZEL)

# rear housing: plan (inset) ∩ side profile (z,y)
th = np.radians(np.linspace(0, 90, 20))
curve = [(Z_FLAT + (Z_BACK_TOP-Z_FLAT)*np.sin(t), -REAR_DROP - CURVE_DROP*(1-np.cos(t))) for t in th]
prof = [(Z_BEZEL-0.01, -REAR_DROP)] + curve + [(Z_BACK_BOT, -H-5), (Z_BEZEL-0.01, -H-5)]
prof = prof[::-1]  # counter-clockwise
side = M.extrude(CS([np.array(prof)]), 600).translate((0, 0, -300))
# side polygon x=Z, y=Y, extrusion axis -> X
side = side.transform([[0,0,-1,0],[0,1,0,0],[1,0,0,0]])
rear = ext(plan(REAR_INSET), Z_BEZEL-0.01, Z_BACK_BOT) ^ side

u = glass + front + rear
mm = u.to_mesh()
mesh = trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts)
mesh.apply_translation(-mesh.bounds.mean(axis=0) * [1, 1, 0])
mesh.export("corolla_2023_le_hybrid_screen.stl")
print("watertight:", mesh.is_watertight, "volume mm3:", round(mesh.volume), "bbox:", mesh.extents.round(1))
