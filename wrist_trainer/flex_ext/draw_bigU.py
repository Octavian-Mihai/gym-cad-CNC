"""Both-hands wrist flexion/extension: ONE big bent U (base + 2 end flanges), v3 concept (mm).
A36 0.25in. Each Rogue H-5 is bolted (1/2in bolt) to ITS end flange and cantilevers inward; the free ends do not touch.
Flange planes are angled by THETA (toe-in) so the base is a trapezoid, wider at the elbow side. THETA=0 -> plain rectangle.
Cable shackle through the base hole between the hands. Run: python draw_bigU.py -> bigU_v3.png"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Ellipse
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

THETA = 12.0
T = 6.35            # A36 0.25 in
HLEN, HD = 127.0, 32.0
GAP_FREE = 90.0     # gap between the two handle free ends
D = 60.0            # flange / base depth along the forearm
BASE_Z, TOP_Z = -55.0, 25.0
FOREARM = 260.0
th = math.radians(THETA)
u = np.array([-math.cos(th), -math.sin(th)])          # handle direction, right half, flange -> free end
d = np.array([-math.sin(th), math.cos(th)])           # forearm direction, right half (toward fingers)
n_out = -u
S = np.array([GAP_FREE / 2 + HLEN * math.cos(th), HLEN * math.sin(th)])   # handle start on right flange
H = S + 0.5 * HLEN * u                                  # hand centre
spacing = 2 * H[0]
elbow = 2 * (H - FOREARM * d)[0]
hole = np.array([0.0, H[1]])
print(f"hand spacing {spacing:.0f}, elbows ~{elbow:.0f}, rear width {2*(S-D/2*d)[0]:.0f}, front width {2*(S+D/2*d)[0]:.0f}")

R_rear, R_front = S - D / 2 * d, S + D / 2 * d
mir = lambda p: np.array([-p[0], p[1]])
base2d = [R_rear, R_front, mir(R_front), mir(R_rear)]
flange2d = [R_rear, R_front, R_front + T * n_out, R_rear + T * n_out]

blue, dark, gold, skin, red = "#9bb7d4", "#7fa3c7", "#d9a441", "#e8c9a8", "#c0392b"
fig = plt.figure(figsize=(18, 8.5))
a = fig.add_subplot(1, 2, 1)
b3 = fig.add_subplot(1, 2, 2, projection="3d")

# ---- plan ----
a.add_patch(Polygon(np.array(base2d), fc="#c9d9ea", ec="k"))
for left in (False, True):
    f = (lambda p: mir(p)) if left else (lambda p: p)
    a.add_patch(Polygon(np.array([f(p) for p in flange2d]), fc=blue, ec="k"))
    hp = [S + (HD / 2) * np.array([-u[1], u[0]]), S - (HD / 2) * np.array([-u[1], u[0]])]
    hp = [hp[0], hp[1], hp[1] + HLEN * u, hp[0] + HLEN * u]
    a.add_patch(Polygon(np.array([f(p) for p in hp]), fc=gold, ec="k"))
    fa = [H - 32 * u - 20 * d, H + 32 * u - 20 * d]
    fa = [fa[0] - FOREARM * d, fa[1] - FOREARM * d, fa[1], fa[0]]
    a.add_patch(Polygon(np.array([f(p) for p in fa]), fc=skin, ec="k", alpha=0.5))
    a.add_patch(Ellipse(f(H), 100, 55, angle=0, fc=skin, ec="none", alpha=0.35))
    a.plot(*zip(f(H + 60 * d), f(H - (FOREARM) * d)), "k-.", lw=0.6)
a.add_patch(Circle(hole, 6.5, fc="w", ec=red, lw=1.5))
a.annotate("cable hole", hole, (0, 140), ha="center", color=red, fontsize=10, arrowprops=dict(arrowstyle="->", color=red))
a.annotate(f"flange planes toed in {THETA:.0f}° per side\n(bend lines are angled; THETA=0 gives a rectangle)", (R_front[0] - 5, R_front[1]), (150, 170),
           fontsize=9, arrowprops=dict(arrowstyle="->"))
a.annotate("", (-GAP_FREE / 2, -12), (GAP_FREE / 2, -12), arrowprops=dict(arrowstyle="<->"))
a.text(0, -35, f"{GAP_FREE:.0f} free gap", ha="center", fontsize=9)
a.text(0, -FOREARM * 0.6, f"hands {spacing:.0f} apart", ha="center", fontsize=9)
a.text(0, -FOREARM - 25, f"elbows ≈ {elbow:.0f} apart", ha="center", fontsize=9)
a.set_xlim(-300, 300); a.set_ylim(-FOREARM - 50, 200); a.set_aspect("equal"); a.axis("off")
a.set_title("1  PLAN VIEW: one trapezoid plate, two angled end flanges, handles cantilevered inward")

# ---- 3D ----
def prism(poly, z0, z1):
    n = len(poly); top = [[p[0], p[1], z1] for p in poly]; bot = [[p[0], p[1], z0] for p in poly]
    faces = [top, bot]
    for i in range(n):
        j = (i + 1) % n
        faces.append([bot[i], bot[j], top[j], top[i]])
    return [np.array(f) for f in faces]

def cyl(p0, direc, length, r, n=30):
    p0 = np.array([p0[0], p0[1], 0.0]); dv = np.array([direc[0], direc[1], 0.0])
    w1 = np.array([-direc[1], direc[0], 0.0]); w2 = np.array([0, 0, 1.0]); t = np.linspace(0, 2 * np.pi, n + 1); out = []
    for i in range(n):
        o0 = r * (np.cos(t[i]) * w1 + np.sin(t[i]) * w2); o1 = r * (np.cos(t[i + 1]) * w1 + np.sin(t[i + 1]) * w2)
        out.append(np.array([p0 + o0, p0 + o1, p0 + o1 + length * dv, p0 + o0 + length * dv]))
    return out

def mirror3(faces):
    return [np.array([[-q[0], q[1], q[2]] for q in f]) for f in faces]

def add(faces, color, alpha=1.0, edge="k"):
    b3.add_collection3d(Poly3DCollection(faces, facecolors=color, edgecolors=edge, linewidths=0.3, alpha=alpha))

zb = BASE_Z - T
add(prism(base2d, zb, BASE_Z), dark)
parts = [(prism(flange2d, zb, TOP_Z), blue, 1.0, "k"), (cyl(S, u, HLEN, HD / 2), gold, 1.0, "k"),
         (cyl(H - 20 * d, -d, FOREARM, 32), skin, 0.5, "none")]
for faces, c, al, ed in parts:
    add(faces, c, al, ed); add(mirror3(faces), c, al, ed)
b3.quiver(hole[0], hole[1], zb, 0, 0, -90, color=red, lw=2.5, arrow_length_ratio=0.15)
b3.set_xlim(-260, 260); b3.set_ylim(-280, 120); b3.set_zlim(-150, 60); b3.set_box_aspect((520, 400, 210))
b3.view_init(26, -75); b3.set_axis_off(); b3.set_title("2  3D (from behind / above)")
fig.suptitle("Both-hands wrist flexion/extension: one big bent U, v3 (A36 0.25in, 2 x Rogue H-5 cantilevered, one cable point)", fontsize=12)
plt.tight_layout()
plt.savefig("bigU_v3.png", dpi=100)
