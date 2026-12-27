"""Both-hands wrist flexion/extension yoke, v2: CHEVRON (toe-in) angle THETA, one cable point (mm).
Same sheet-metal idea as v1 (A36 0.187in, 2 x Rogue H-5, window-tabs) but the two halves are rotated by THETA about the
cable hole so forearms converge toward the hands like they do on an angled pad. Right half is built in a local frame
(x = handle axis, y = forearm axis) then rotated; the left half is its mirror image.
Run: python draw_yoke_v2.py -> yoke_v2.png"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse, Polygon
from matplotlib.transforms import Affine2D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

THETA = 12.0          # toe-in angle per side (deg)
T, G, HD = 4.75, 127.0, 32.0
C, D, RIM, TAB_L = 110.0, 60.0, 10.0, 84.0
BASE_Z, TOP_Z = -55.0, 25.0
FOREARM = 260.0
xB = C / 2 + T; xH = xB + G; xA = xH + T; hc = xB + G / 2
th = math.radians(THETA)
sp = 2 * hc * math.cos(th)
el = 2 * (hc * math.cos(th) + FOREARM * math.sin(th))
print(f"hand spacing {sp:.0f} mm, elbow spacing ~{el:.0f} mm at {FOREARM:.0f} mm forearm")

blue, dark, gold, skin, red = "#9bb7d4", "#7fa3c7", "#d9a441", "#e8c9a8", "#c0392b"
fig = plt.figure(figsize=(18, 8.5))
a = fig.add_subplot(1, 2, 1)
b3 = fig.add_subplot(1, 2, 2, projection="3d")

# ---------- plan view ----------
def half_patches(left):
    tf = Affine2D().rotate_deg(THETA)
    if left:
        tf = tf + Affine2D().scale(-1, 1)
    tf = tf + a.transData
    P = []
    def R(x0, x1, y0, y1, **k):
        p = Rectangle((x0, y0), x1 - x0, y1 - y0, transform=tf, **k); a.add_patch(p)
    R(0, xA, -D / 2, D / 2, fc="#c9d9ea", ec="k")                                        # base
    R(xB, xB + TAB_L, -D / 2 + RIM, D / 2 - RIM, fc="w", ec="k", ls="--")                 # window
    R(xB, xH, -HD / 2, HD / 2, fc=gold, ec="k")                                           # handle
    R(xH, xA, -D / 2, D / 2, fc=blue, ec="k")                                             # flange A
    R(C / 2, xB, -D / 2 + RIM, D / 2 - RIM, fc=blue, ec="k")                              # flange B (tab)
    e = Ellipse((hc, 0), 100, 55, fc=skin, ec="none", alpha=0.4, transform=tf); a.add_patch(e)
    f = Rectangle((hc - 32, -FOREARM), 64, FOREARM - 20, fc=skin, ec="k", alpha=0.5, transform=tf); a.add_patch(f)
    a.add_patch(Circle((0, 0), 0.01, transform=tf))
half_patches(False); half_patches(True)
a.add_patch(Circle((0, 0), 6.5, fc="w", ec=red, lw=1.5))
a.annotate("cable hole\n(vertex)", (0, 0), (0, 95), ha="center", color=red, arrowprops=dict(arrowstyle="->", color=red), fontsize=9)
a.annotate(f"toe-in angle {THETA:.0f}° per side", (hc * math.cos(th) + 20, -60), (200, -230), fontsize=10,
           arrowprops=dict(arrowstyle="->"))
for s in (-1, 1):  # forearm axes dash-dot
    x0, y0 = s * (hc * math.cos(th) + 0), hc * math.sin(th)
    x1, y1 = x0 + s * FOREARM * math.sin(th), y0 - FOREARM * math.cos(th)
    a.plot([x0 - s * 40 * math.sin(th), x1], [y0 + 40 * math.cos(th), y1], "k-.", lw=0.6)
a.text(0, -FOREARM - 30, f"elbows ≈ {el:.0f} apart", ha="center", fontsize=9)
a.text(0, -FOREARM * 0.55, f"hands {sp:.0f} apart", ha="center", fontsize=9)
a.set_xlim(-xA - 60, xA + 60); a.set_ylim(-FOREARM - 60, 140); a.set_aspect("equal"); a.axis("off")
a.set_title("1  PLAN VIEW (from above): halves toed-in, forearms converge to the hands")

# ---------- 3D ----------
def box(x0, x1, y0, y1, z0, z1):
    v = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    f = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
    return [v[i] for i in f]

def cylx(x0, x1, r, n=32):
    t = np.linspace(0, 2 * np.pi, n + 1); out = []
    for i in range(n):
        out.append(np.array([[x0, r * np.cos(t[i]), r * np.sin(t[i])], [x0, r * np.cos(t[i + 1]), r * np.sin(t[i + 1])],
                             [x1, r * np.cos(t[i + 1]), r * np.sin(t[i + 1])], [x1, r * np.cos(t[i]), r * np.sin(t[i])]]))
    return out

def cyly(xc, y0, y1, r, n=32):
    t = np.linspace(0, 2 * np.pi, n + 1); out = []
    for i in range(n):
        out.append(np.array([[xc + r * np.cos(t[i]), y0, r * np.sin(t[i])], [xc + r * np.cos(t[i + 1]), y0, r * np.sin(t[i + 1])],
                             [xc + r * np.cos(t[i + 1]), y1, r * np.sin(t[i + 1])], [xc + r * np.cos(t[i]), y1, r * np.sin(t[i])]]))
    return out

def xf(faces, left):
    c, s = math.cos(th), math.sin(th); out = []
    for f in faces:
        g = f.copy()
        x, y = f[:, 0] * c - f[:, 1] * s, f[:, 0] * s + f[:, 1] * c
        if left: x = -x
        g[:, 0], g[:, 1] = x, y
        out.append(g)
    return out

def add(faces, color, alpha=1.0, edge="k"):
    b3.add_collection3d(Poly3DCollection(faces, facecolors=color, edgecolors=edge, linewidths=0.3, alpha=alpha))

zb = BASE_Z - T
for left in (False, True):
    base = (box(0, xA, -D / 2, -D / 2 + RIM, zb, BASE_Z) + box(0, xA, D / 2 - RIM, D / 2, zb, BASE_Z) +
            box(0, xB, -D / 2, D / 2, zb, BASE_Z) + box(xB + TAB_L, xA, -D / 2, D / 2, zb, BASE_Z))
    add(xf(base, left), dark)
    add(xf(box(xH, xA, -D / 2, D / 2, zb, TOP_Z), left), blue)
    add(xf(box(C / 2, xB, -D / 2 + RIM, D / 2 - RIM, zb, TOP_Z), left), blue)
    add(xf(cylx(xB, xH, HD / 2), left), gold)
    add(xf(cyly(hc, -FOREARM, -20, 32), left), skin, alpha=0.5, edge="none")
b3.quiver(0, 0, zb, 0, 0, -90, color=red, lw=2.5, arrow_length_ratio=0.15)
b3.set_xlim(-230, 230); b3.set_ylim(-280, 140); b3.set_zlim(-140, 60); b3.set_box_aspect((460, 420, 200))
b3.view_init(26, -70); b3.set_axis_off(); b3.set_title("2  3D (from behind-right / above)")

fig.suptitle(f"Both-hands wrist flexion/extension yoke v2: chevron, {THETA:.0f}° toe-in per side, one cable point at the vertex", fontsize=12)
plt.tight_layout()
plt.savefig("yoke_v2.png", dpi=100)
