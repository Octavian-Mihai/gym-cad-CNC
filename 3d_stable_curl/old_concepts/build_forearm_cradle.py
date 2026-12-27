#!/usr/bin/env python3
"""
Forearm-support cable attachment: printed forearm cradles that clamp onto the 3/4" steel pipe
bar from build_curl_bar.py.  The pipe still carries the cable load; each cradle is a grip
sleeve + two arms + an open-rib trough for a padded forearm.

Writes forearm_cradle_x2.stl (identical left/right) and attachment_preview.png.
Run:  python3 build_forearm_cradle.py   (needs numpy, matplotlib; imports build_curl_bar.py)
"""
import os
import numpy as np
import build_curl_bar as bc

HERE = bc.HERE

# ------------------------------------------------------------------ PARAMETERS
SLEEVE_LEN   = 170.0   # clamp sleeve length (30 end collars + 110 grip zone + 30)
COLLAR_LEN   = 30.0    # smooth end collars where the hose clamps go
COLLAR_OD    = 40.0
SLIT_HALF_DEG = 4.0    # slit half-angle, faces away from the forearm
ARM_T, ARM_H = 8.0, 14.0
ARM_X_OUT, ARM_Y0 = 70.0, 18.0     # arm start (collar centre, near the pipe)
TROUGH_R_OUT, TROUGH_WALL = 46.0, 4.0
TROUGH_ZC    = 5.0     # trough centre height relative to the pipe axis
TROUGH_Y0    = 48.0    # trough starts this far behind the pipe (hand clearance)
RIB_LEN, RIB_GAP, N_RIBS = 18.0, 28.0, 4   # gaps are the Velcro strap windows
SPINE_W, SPINE_T = 30.0, 4.0
CRADLE_CENTER_X = 22.0 + SLEEVE_LEN / 2     # sleeve sits right after the flange
# ---------------------------------------------------------------------------


def sweep(stations, a0, a1, r_in, to3d, n=96):
    """Open ring sector swept through stations [(w, r_out(theta)|float), ...].
    Angles a0..a1 (rad).  to3d(r, theta, w) -> xyz.  Returns (V, F), outward normals."""
    th = np.linspace(a0, a1, n)
    def pts(rfun, w):
        return np.array([to3d((rfun(t) if callable(rfun) else rfun), t, w) for t in th])
    outer = [pts(r, w) for w, r in stations]
    inner = [pts(r_in, w) for w, _ in stations]
    V = np.concatenate(outer + inner)
    m, k = len(stations), n
    O = lambda s, i: s * k + i
    I = lambda s, i: (m + s) * k + i
    F = []
    for s in range(m - 1):
        for i in range(k - 1):
            F += [(O(s, i), O(s + 1, i), O(s + 1, i + 1)), (O(s, i), O(s + 1, i + 1), O(s, i + 1))]
            F += [(I(s, i), I(s + 1, i + 1), I(s + 1, i)), (I(s, i), I(s, i + 1), I(s + 1, i + 1))]
    for s in (0, m - 1):                        # end caps
        for i in range(k - 1):
            F += [(O(s, i), O(s, i + 1), I(s, i + 1)), (O(s, i), I(s, i + 1), I(s, i))]
    for i in (0, k - 1):                        # slit / sector side faces
        for s in range(m - 1):
            F += [(O(s, i), I(s, i), I(s + 1, i)), (O(s, i), I(s + 1, i), O(s + 1, i))]
    return fix(V, np.array(F))


def box_between(p0, p1, up=np.array([0, 0, 1.0]), t=ARM_T, h=ARM_H):
    d = p1 - p0
    d = d / np.linalg.norm(d)
    side = np.cross(up, d); side /= np.linalg.norm(side)
    V = []
    for p in (p0, p1):
        for sx in (-1, 1):
            for sz in (-1, 1):
                V.append(p + sx * side * t / 2 + sz * up * h / 2)
    V = np.array(V)
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    F = []
    for a, b, c, d_ in q:
        F += [(a, b, c), (a, c, d_)]
    return fix(V, np.array(F))


def box(c, size):
    c, s = np.array(c, float), np.array(size, float) / 2
    V = np.array([c + s * np.array([x, y, z]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    F = []
    for a, b, c_, d in q:
        F += [(a, b, c_), (a, c_, d)]
    return fix(V, np.array(F))


def fix(V, F):
    """Make triangle winding consistent (BFS over shared edges), then outward by volume."""
    F = np.array(F)
    edges = {}
    for t, tri in enumerate(F):
        for k in range(3):
            a, b = tri[k], tri[(k + 1) % 3]
            edges.setdefault((min(a, b), max(a, b)), []).append(t)
    seen = np.zeros(len(F), bool)
    for start in range(len(F)):
        if seen[start]:
            continue
        seen[start] = True
        stack = [start]
        while stack:
            t = stack.pop()
            tri = F[t]
            for k in range(3):
                a, b = tri[k], tri[(k + 1) % 3]
                for u in edges[(min(a, b), max(a, b))]:
                    if u == t or seen[u]:
                        continue
                    # neighbour must traverse this edge as b->a
                    uv = list(F[u])
                    fwd = any(uv[j] == a and uv[(j + 1) % 3] == b for j in range(3))
                    if fwd:
                        F[u] = F[u][::-1]
                    seen[u] = True
                    stack.append(u)
    if bc.signed_volume(V, F) < 0:
        F = F[:, ::-1]
    return V, F


def merge(shells):
    V, F, off = [], [], 0
    for v, f in shells:
        V.append(v); F.append(f + off); off += len(v)
    return np.concatenate(V), np.concatenate(F)


def cradle(cx=0.0):
    ri = bc.BORE_R
    ko = bc.GRIP_OD / 2
    kd = bc.KNURL_DEPTH
    knurl = lambda t: ko - kd * 0.5 * (1 - np.cos(bc.KNURL_N * t))
    h = SLEEVE_LEN / 2
    ro = COLLAR_OD / 2
    st = [(-h, ro - 1), (-h + 1, ro), (-h + COLLAR_LEN, ro), (-h + COLLAR_LEN + 1, knurl),
          (h - COLLAR_LEN - 1, knurl), (h - COLLAR_LEN, ro), (h - 1, ro), (h, ro - 1)]
    d = np.radians(SLIT_HALF_DEG)
    # sleeve axis = x; theta measured in the y-z plane, arms toward +y (theta=0), slit at theta=180
    to_sleeve = lambda r, t, w: np.array([w + cx, r * np.cos(t), r * np.sin(t)])
    shells = [sweep(st, np.pi + d, np.pi - d + 2 * np.pi, ri, to_sleeve)]

    # arms from both collars back to the trough side walls
    wall_x = np.sqrt(TROUGH_R_OUT ** 2 - TROUGH_ZC ** 2) - TROUGH_WALL / 2
    for s in (-1, 1):
        p0 = np.array([cx + s * ARM_X_OUT, ARM_Y0 - 4.0, 0.0])
        p1 = np.array([cx + s * wall_x, TROUGH_Y0 + 6.0, 0.0])
        shells.append(box_between(p0, p1))

    # trough: semicircular ribs opening up (+z), with strap windows between them
    y = TROUGH_Y0
    for _ in range(N_RIBS):
        to_rib = lambda r, t, w, y0=y: np.array([cx + r * np.cos(t), y0 + w, TROUGH_ZC + r * np.sin(t)])
        shells.append(sweep([(0.0, TROUGH_R_OUT), (RIB_LEN, TROUGH_R_OUT)], np.pi, 2 * np.pi,
                            TROUGH_R_OUT - TROUGH_WALL, to_rib, n=64))
        y += RIB_LEN + RIB_GAP
    y_end = y - RIB_GAP
    spine_len = y_end - TROUGH_Y0
    shells.append(box((cx, TROUGH_Y0 + spine_len / 2, TROUGH_ZC - TROUGH_R_OUT + SPINE_T / 2 - 0.5),
                      (SPINE_W, spine_len, SPINE_T)))
    return merge(shells), shells


def render(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    parts = []
    pv, pf = bc.tube_cyl(bc.PIPE_OD / 2, bc.PIPE_OD / 2 - bc.PIPE_WALL, 0, bc.EXPOSED)
    parts.append((bc.along_x(pv, -bc.EXPOSED / 2), pf, "#8a8f98"))
    half = bc.STACK / 2
    for sgn in (-1, 1):
        fx = bc.GROOVE_W / 2
        v, f = bc.center_flange()
        parts.append((bc.along_x(v, fx if sgn > 0 else -fx - bc.FLANGE_T), f, "#2e86c1"))
        v, f = bc.grip_segment(half - 22.0 - SLEEVE_LEN)          # outer knurled grip
        x0 = 22.0 + SLEEVE_LEN
        parts.append((bc.along_x(v, x0 if sgn > 0 else -x0 - (half - 22.0 - SLEEVE_LEN)), f, "#e8742c"))
        (cv, cf), _ = cradle(cx=sgn * CRADLE_CENTER_X)
        parts.append((cv, cf, "#2fa66a"))
    tv, tf = bc.torus(bc.PIPE_OD / 2 + 4.0, 3.2)
    R = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)
    parts.append((tv @ R.T, tf, "#c9ccd1"))

    light = np.array([0.4, -0.5, 0.75]); light /= np.linalg.norm(light)

    def draw(ax, el, az, ttl):
        for V, F, col in parts:
            tri = V[F]
            nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
            sh = 0.4 + 0.6 * np.abs(nrm @ light)
            base = np.array(matplotlib.colors.to_rgb(col))
            ax.add_collection3d(Poly3DCollection(tri, facecolors=np.clip(sh[:, None] * base, 0, 1), edgecolors="none"))
        ax.set_xlim(-300, 300); ax.set_ylim(-20, 220); ax.set_zlim(-60, 40)
        ax.set_box_aspect((600, 240, 100)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(ttl, fontsize=10)

    fig = plt.figure(figsize=(13, 9), dpi=120, facecolor="white")
    draw(fig.add_subplot(211, projection="3d"), 28, -62, "Iso view: troughs reach back toward the lifter")
    draw(fig.add_subplot(212, projection="3d"), 90, -90, "Top view")
    fig.suptitle("Forearm-support cable attachment  (green = printed cradle, orange = grips, blue = flanges)", fontsize=11)
    plt.tight_layout(); fig.savefig(path); plt.close(fig)


if __name__ == "__main__":
    (V, F), shells = cradle()
    for k, (v, f) in enumerate(shells):
        assert bc.is_watertight(f), f"shell {k} not watertight"
    mn, mx = V.min(0), V.max(0)
    print("cradle shells:", len(shells), "all watertight; bbox", (mx - mn).round(1))
    # print frame: lowest point on the bed
    Vp = V - np.array([V[:, 0].mean(), 0, mn[2]])
    bc.write_stl(os.path.join(HERE, "forearm_cradle_x2.stl"), Vp, F, "forearm_cradle")
    render(os.path.join(HERE, "attachment_preview.png"))
    print("wrote forearm_cradle_x2.stl, attachment_preview.png")
