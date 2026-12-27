"""3D render of concept v1 (mm). Same parameters as draw_concept.py. Run: python render3d.py -> render_v1.png"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

T, GAP, HD = 4.75, 127.0, 32.0
Y_OPEN, Y_WEB, FH, EXT, SHELF = -45.0, 80.0, 70.0, 160.0, 50.0
xl, xr = -GAP / 2 - T, GAP / 2 + T
x_end = xr + EXT


def box(x0, x1, y0, y1, z0, z1):
    v = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    f = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
    return [v[i] for i in f]


def cyl(axis, c, r, a0, a1, n=40):
    th = np.linspace(0, 2 * np.pi, n + 1)
    faces = []
    for i in range(n):
        p = []
        for t, a in ((th[i], a0), (th[i + 1], a0), (th[i + 1], a1), (th[i], a1)):
            u, w = r * np.cos(t), r * np.sin(t)
            p.append({"x": [a, c[1] + u, c[2] + w], "y": [c[0] + u, a, c[2] + w]}[axis])
        faces.append(np.array(p))
    return faces


def add(ax, faces, color, alpha=1.0, edge="k"):
    ax.add_collection3d(Poly3DCollection(faces, facecolors=color, edgecolors=edge, linewidths=0.3, alpha=alpha))


def scene(ax, elev, azim):
    zb = -FH / 2
    add(ax, box(xl, xl + T, Y_OPEN, Y_WEB, zb, -zb), "#9bb7d4")          # left flange
    add(ax, box(GAP / 2, xr, Y_OPEN, Y_WEB, zb, -zb), "#9bb7d4")         # right flange
    add(ax, box(xl, x_end, Y_WEB, Y_WEB + T, zb, -zb), "#9bb7d4")        # web
    add(ax, box(xl, x_end, Y_WEB + T, Y_WEB + T + SHELF, zb - T, zb), "#7fa3c7")  # shelf
    add(ax, cyl("x", (0, 0, 0), HD / 2, -GAP / 2, GAP / 2), "#d9a441")   # H-5
    add(ax, cyl("y", (0, 0, 0), 32, -330, -20), "#e8c9a8", alpha=0.55, edge="none")  # forearm
    add(ax, box(-45, 45, -20, 55, -28, 28), "#e8c9a8", alpha=0.35, edge="none")      # fist volume
    for L in (120, 160, 200):  # shackle holes on shelf
        th = np.linspace(0, 2 * np.pi, 30)
        ax.plot(L + 6.5 * np.cos(th), Y_WEB + T + SHELF / 2 + 6.5 * np.sin(th), zb - T, "k", lw=0.8)
    L = 160
    ax.quiver(L, Y_WEB + T + SHELF / 2, zb - T, 0, 0, -90, color="#c0392b", lw=2.5, arrow_length_ratio=0.15)
    ax.plot([0, 0], [-340, 130], [0, 0], "k-.", lw=0.6)
    ax.set_xlim(-80, 260); ax.set_ylim(-340, 150); ax.set_zlim(-120, 80)
    ax.set_box_aspect((340, 490, 200))
    ax.view_init(elev, azim)
    ax.set_axis_off()


fig = plt.figure(figsize=(18, 8))
for i, (e, a, t) in enumerate([(22, -55, "from elbow side / above"), (-25, -125, "from below (cable side)")]):
    ax = fig.add_subplot(1, 2, i + 1, projection="3d")
    scene(ax, e, a)
    ax.set_title(t)
fig.suptitle("Wrist trainer attachment concept v1: blue = bent A36 plate, gold = Rogue H-5, tan = forearm/fist (rough), red = cable pull", fontsize=11)
plt.tight_layout()
plt.savefig("render_v1.png", dpi=110)
