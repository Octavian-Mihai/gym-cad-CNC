"""
Labeled preview images of the FLAT version, from several angles.
Run:  python render_flat_views.py      (needs build_both.py next to it)
Output: flat/views/labeled/*.png   and   flat/views/clean/*.png
Label numbers are the same in every image.
"""
import os
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

import build_both as bb

HERE = os.path.dirname(os.path.abspath(__file__))
IN = 25.4
OUT_L = os.path.join(HERE, "flat", "views", "labeled")
OUT_C = os.path.join(HERE, "flat", "views", "clean")
os.makedirs(OUT_L, exist_ok=True)
os.makedirs(OUT_C, exist_ok=True)

LEGEND = {
    1: "Front side plate (1/4\" steel, near side)",
    2: "Back side plate (identical part)",
    3: "Handle-hole row (1\" pitch, 13.5 mm holes)",
    4: "Hole-free zone at the center",
    5: "Landmine hole (63.5 mm, through both plates)",
    6: "3D-printed landmine sleeve (orange)",
    7: "Raised section with 45\u00b0 ramps",
    8: "Ear with the clevis-bolt hole",
    9: "Clevis cross-bolt (1/2\")",
    10: "Carabiner space (27 mm of bare bolt)",
    11: "Clevis spacer tubes (one each side)",
    12: "Tie bolts (two, 1/2\")",
    13: "Tie spacer tubes (127 mm, between plates)",
    14: "Demo handle (32 mm x 5\")",
    15: "Straight bottom edge",
    16: "Plate end (rounded corners)",
}

# anchor points on the model (mm): x along the bar, y across (front plate is y<0), z up; handle row at z=0
H = bb.GAP / 2            # 63.5  inner face
O = H + bb.T              # 69.85 outer face
B = O + 10                # 79.85 bolt end
A = {
    1:  (-200, -O, 14),
    2:  (200, O, 14),
    "2in": (200, H, 14),
    3:  (-203.2, -O, 0),
    4:  (-50, -O, 0),
    5:  (-31.75, -O, bb.LM_Y),
    6:  (0, -O, bb.LM_Y - 29),
    7:  (76, -O, 42),
    8:  (0, -O, 90),
    9:  (0, -B, bb.EAR_Y),
    10: (0, 0, bb.EAR_Y),
    11: (0, -38, bb.EAR_Y),
    12: (-50, -B, 45),
    13: (-50, -40, 45),
    14: (-304.8, -30, 16),
    15: (-250, -O, -25.4),
    16: (-381, -O, 0),
}


def rotate(P, az, el):
    a, e = math.radians(az), math.radians(el)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, math.cos(e), -math.sin(e)], [0, math.sin(e), math.cos(e)]])
    return P @ Rz.T @ Rx.T


def tessellate(parts):
    out = []
    for name, shp, col in parts:
        v, t = shp.tessellate(0.25, 0.2)
        V = np.array([[q.x, q.y, q.z] for q in v])
        out.append((V[np.array(t)], np.array(col)))
    return out


def draw(ax, tris, az, el):
    L = np.array([-0.3, -0.6, 0.7]); L /= np.linalg.norm(L)
    polys, cols, depth = [], [], []
    for P, col in tris:
        Q = rotate(P.reshape(-1, 3), az, el).reshape(-1, 3, 3)
        n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])
        n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
        shade = 0.40 + 0.60 * np.abs(n @ L)
        polys.append(Q[:, :, [0, 2]])
        cols.append(np.clip(col[None, :] * shade[:, None], 0, 1))
        depth.append(Q[:, :, 1].mean(axis=1))
    polys = np.concatenate(polys); cols = np.concatenate(cols); depth = np.concatenate(depth)
    o = np.argsort(-depth)
    ax.add_collection(PolyCollection(polys[o], facecolors=cols[o], edgecolors=cols[o], linewidths=0.25))


def place_labels(anchor2d, prefs, xlim, ylim, min_d):
    """Start each number circle at anchor + preferred offset, then push overlapping circles apart."""
    pos = {k: np.array(anchor2d[k]) + np.array(prefs[k]) for k in anchor2d}
    keys = list(pos)
    for _ in range(200):
        moved = False
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                d = pos[keys[i]] - pos[keys[j]]
                dist = np.linalg.norm(d)
                if dist < min_d:
                    push = (d / (dist + 1e-9)) * (min_d - dist) / 2 if dist > 1e-6 else np.array([min_d / 2, 0])
                    pos[keys[i]] = pos[keys[i]] + push
                    pos[keys[j]] = pos[keys[j]] - push
                    moved = True
        for k in keys:
            pos[k][0] = np.clip(pos[k][0], xlim[0] + min_d / 2, xlim[1] - min_d / 2)
            pos[k][1] = np.clip(pos[k][1], ylim[0] + min_d / 2, ylim[1] - min_d / 2)
        if not moved:
            break
    return pos


def render(tris, name, title, az, el, xlim, ylim, labels, figsize, labeled=True):
    """labels: list of (number, anchor_key, (dx, dy) preferred offset in mm)"""
    fig = plt.figure(figsize=figsize, dpi=110)
    if labeled:
        gs = fig.add_gridspec(1, 2, width_ratios=[4.2, 1.35], wspace=0.02)
        ax = fig.add_subplot(gs[0]); axl = fig.add_subplot(gs[1])
    else:
        ax = fig.add_axes([0.01, 0.01, 0.98, 0.93]); axl = None
    ax.set_facecolor("white")
    draw(ax, tris, az, el)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=12, loc="left")
    if labeled:
        anchors2d = {n: rotate(np.array([A[k]], float), az, el)[0][[0, 2]] for n, k, _ in labels}
        prefs = {n: off for n, _, off in labels}
        span = max(xlim[1] - xlim[0], (ylim[1] - ylim[0]) * 1.3)
        pos = place_labels(anchors2d, prefs, xlim, ylim, span * 0.045)
        for n, _, _ in labels:
            ax.annotate(str(n), xy=anchors2d[n], xytext=pos[n], textcoords="data", ha="center", va="center",
                        fontsize=10, fontweight="bold", color="black",
                        bbox=dict(boxstyle="circle,pad=0.25", fc="#ffe14d", ec="black", lw=1),
                        arrowprops=dict(arrowstyle="-", color="black", lw=1.0, shrinkA=0, shrinkB=0))
            ax.plot(*anchors2d[n], marker="o", ms=3.5, color="black", zorder=10)
        axl.axis("off")
        used = [n for n, _, _ in labels]
        axl.set_xlim(0, 1); axl.set_ylim(0, 1)
        axl.text(0.0, 0.99, "LABELS", fontsize=10, fontweight="bold", va="top")
        for i, n in enumerate(sorted(used)):
            y = 0.94 - i * 0.055
            axl.text(0.0, y, str(n), fontsize=9, fontweight="bold", va="center", ha="center",
                     bbox=dict(boxstyle="circle,pad=0.2", fc="#ffe14d", ec="black", lw=0.8))
            axl.text(0.07, y, LEGEND[n], fontsize=8.5, va="center")
    path = os.path.join(OUT_L if labeled else OUT_C, name)
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)
    return path


if __name__ == "__main__":
    parts, info = bb.build_flat()
    parts = [(n, s, ((0.36, 0.38, 0.43) if n.startswith("side_plate") else c)) for n, s, c in parts]
    tris = tessellate(parts)

    up, dn, lf, rt = (0, 45), (0, -45), (-50, 0), (50, 0)
    ul, ur, dl, dr = (-40, 40), (40, 40), (-40, -40), (40, -40)
    views = [
        ("1_iso_front_left_full.png", "View 1: 3D, from the front-left, full length", -32, 24, (-430, 430), (-150, 215),
         [(1, 1, up), (2, "2in", up), (3, 3, dn), (4, 4, dn), (5, 5, lf), (6, 6, dn), (7, 7, ur), (8, 8, up),
          (9, 9, lf), (12, 12, dl), (14, 14, up), (15, 15, dn), (16, 16, lf)], (17, 8.2)),
        ("2_iso_front_left_center.png", "View 2: 3D, front-left, close-up of the center", -32, 24, (-240, 240), (-115, 175),
         [(1, (-150, -O, 14), ul), (2, (170, H, 14), ur), (3, (-127, -O, 0), dl), (4, 4, dn), (5, 5, lf), (6, 6, dn),
          (7, 7, ur), (8, 8, up), (9, 9, ul), (10, 10, up), (11, 11, ur), (12, 12, dl), (13, 13, dr),
          (14, (76.2, -30, 16), dr), (15, (-130, -O, -25.4), dn)], (15, 9)),
        ("3_iso_back_right_center.png", "View 3: 3D, from the back-right, close-up of the center", 148, 24, (-240, 240), (-115, 175),
         [(1, (-170, -H, 14), ul), (2, (150, O, 14), ur), (4, (-50, O, 0), dn), (7, (76, O, 42), ur), (8, (0, O, 90), up),
          (9, (0, B, bb.EAR_Y), ul), (10, 10, up), (12, (-50, B, 45), dl), (14, (-76.2, 30, 16), dr)], (15, 9)),
        ("4_front_view_full.png", "View 4: front view (from the front plate side), full length", 0, 0, (-430, 430), (-85, 130),
         [(1, 1, up), (3, 3, dn), (4, 4, dn), (5, 5, lf), (6, 6, dn), (7, 7, ur), (8, 8, up), (9, 9, (70, 38)), (12, 12, (-48, 38)),
          (14, 14, up), (15, 15, dn), (16, 16, up)], (17, 6.6)),
        ("5_front_view_center.png", "View 5: front view, close-up of the center", 0, 0, (-200, 200), (-80, 130),
         [(1, (-150, -O, 14), up), (3, (-127, -O, 0), dn), (4, 4, dn), (5, 5, lf), (6, 6, dn), (7, 7, ur), (8, 8, up),
          (9, 9, ur), (12, 12, ur), (14, (76.2, -O, 0), dn), (15, (-150, -O, -25.4), dn)], (14, 7.4)),
        ("6_top_view.png", "View 6: top view (looking straight down), full length", 0, 90, (-430, 430), (-115, 115),
         [(1, (-200, -O, 0), dn), (2, (200, O, 0), up), (9, (0, -B, bb.EAR_Y), (75, -22)), (10, (0, 0, bb.EAR_Y), (0, 60)),
          (11, (0, -38, bb.EAR_Y), (70, 30)), (12, (-50, -B, 45), (-75, -22)), (13, (-50, -40, 45), (-75, 45)), (14, (-304.8, -30, 0), up),
          (16, (-381, -O, 0), dn)], (17, 6.0)),
        ("7_end_view.png", "View 7: end view (looking along the bar from the left end)", 90, 0, (-140, 140), (-85, 130),
         [(1, (-200, -O, 0), rt), (2, (200, O, 0), lf), (8, (0, -O, 90), up), (9, (0, -B, bb.EAR_Y), rt),
          (10, (0, 0, bb.EAR_Y), up), (12, (-50, -B, 45), rt), (14, (-304.8, 0, 0), dn), (15, (-250, -O, -25.4), dn)],
         (11, 6.8)),
    ]
    for name, title, az, el, xl, yl, labs, fs in views:
        labs2 = [(n, k, off) for n, k, off in labs]
        # allow raw anchor tuples in config
        for i, (n, k, off) in enumerate(labs2):
            if isinstance(k, tuple):
                A[f"{name}:{n}"] = k
                labs2[i] = (n, f"{name}:{n}", off)
        render(tris, name, title, az, el, xl, yl, labs2, fs, labeled=True)
        render(tris, name, title, az, el, xl, yl, labs2, (fs[0] * 0.78, fs[1]), labeled=False)
        print("wrote", name)
