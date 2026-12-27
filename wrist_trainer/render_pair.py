"""Both-arms version: a mirrored L/R pair of concept v1 units, levers pointing OUTWARD (mm).
Run: python render_pair.py -> render_pair.png"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

T, GAP, HD = 4.75, 127.0, 32.0
Y_OPEN, Y_WEB, FH, EXT, SHELF = -45.0, 80.0, 70.0, 160.0, 50.0
SPACING = 420.0  # forearm-axis to forearm-axis, roughly shoulder width


def box(x0, x1, y0, y1, z0, z1):
    v = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    f = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
    return [v[i] for i in f]


def cyl(axis, c, r, a0, a1, n=36):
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


def unit(ax, cx, s, tag):
    """s=+1: lever to +x (right hand). s=-1: mirrored (left hand)."""
    def bx(x0, x1, *r):  # mirror about forearm axis, then shift
        a, b = sorted((cx + s * x0, cx + s * x1))
        return box(a, b, *r)
    zb = -FH / 2
    xr = GAP / 2 + T
    x_end = xr + EXT
    add(ax, bx(-GAP / 2 - T, -GAP / 2, Y_OPEN, Y_WEB, zb, -zb), "#9bb7d4")
    add(ax, bx(GAP / 2, xr, Y_OPEN, Y_WEB, zb, -zb), "#9bb7d4")
    add(ax, bx(-GAP / 2 - T, x_end, Y_WEB, Y_WEB + T, zb, -zb), "#9bb7d4")
    add(ax, bx(-GAP / 2 - T, x_end, Y_WEB + T, Y_WEB + T + SHELF, zb - T, zb), "#7fa3c7")
    add(ax, cyl("x", (cx, 0, 0), HD / 2, cx - GAP / 2, cx + GAP / 2), "#d9a441")
    add(ax, cyl("y", (cx, 0, 0), 32, -330, -20), "#e8c9a8", alpha=0.55, edge="none")
    ax.plot([cx, cx], [-340, 130], [0, 0], "k-.", lw=0.5)
    hx = cx + s * 160
    ax.quiver(hx, Y_WEB + T + SHELF / 2, zb - T, 0, 0, -90, color="#c0392b", lw=2.5, arrow_length_ratio=0.15)
    ax.text(cx, -345, 60, tag, ha="center", fontsize=10)


fig = plt.figure(figsize=(18, 8))
for i, (e, a, t) in enumerate([(24, -62, "from behind the hands / above"), (-22, -118, "from below (cable side)")]):
    ax = fig.add_subplot(1, 2, i + 1, projection="3d")
    unit(ax, -SPACING / 2, -1, "LEFT unit (mirrored)")
    unit(ax, SPACING / 2, +1, "RIGHT unit")
    ax.set_xlim(-480, 480); ax.set_ylim(-340, 150); ax.set_zlim(-120, 80)
    ax.set_box_aspect((960, 490, 200))
    ax.view_init(e, a)
    ax.set_axis_off()
    ax.set_title(t)
fig.suptitle("Both arms: mirrored L/R pair, levers point outward, one cable per unit (red = pull)", fontsize=11)
plt.tight_layout()
plt.savefig("render_pair.png", dpi=110)
