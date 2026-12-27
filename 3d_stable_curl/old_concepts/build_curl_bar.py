#!/usr/bin/env python3
"""
Pipe-core cable curl bar - 3D-printed grips + flanges over a 3/4" steel pipe.

Generates binary STL files (numpy only, no CAD kernel) and a preview PNG.
All units mm.  Edit the PARAMETERS block, then:  python3 build_curl_bar.py

Load path is 100 % steel (one continuous pipe, chain loop around the centre).
Printed parts only give grip, spacing and keep the chain loop centred.
"""
import os
import struct
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ PARAMETERS
PIPE_OD      = 26.67   # 3/4" NPS pipe (Sch 40) outside diameter
PIPE_WALL    = 2.87    # 3/4" Sch 40 wall
PIPE_LEN     = 610.0   # 24" threaded pipe, thread to thread
CAP_ENGAGE   = 15.0    # how far each end cap threads on (measure yours!)
FIT_PER_SIDE = 0.30    # radial clearance printed bore vs pipe (tune with fit ring)
SLACK_TOTAL  = 2.0     # total axial slack in the stack between the two caps

GRIP_OD      = 32.0    # outside diameter of the knurled grip
KNURL_N      = 24      # flutes around the grip
KNURL_DEPTH  = 0.8     # flute depth
GRIP_SEGS    = 2       # grip segments per side (keeps each print under ~140 mm)

GROOVE_W     = 28.0    # open steel gap at centre where the chain loop sits
FLANGE_T     = 8.0     # flange thickness
FLANGE_OD    = 50.0    # flange diameter (keeps chain loop from sliding off)
N_THETA      = 288     # mesh resolution around the axis
# ---------------------------------------------------------------------------

BORE_R = PIPE_OD / 2 + FIT_PER_SIDE
EXPOSED = PIPE_LEN - 2 * CAP_ENGAGE            # pipe length between cap faces
STACK = EXPOSED - SLACK_TOTAL                  # total printed stack length
HALF = STACK / 2
GRIP_RUN = HALF - GROOVE_W / 2 - FLANGE_T      # grip length per side
SEG_LEN = GRIP_RUN / GRIP_SEGS


# ------------------------------------------------------------------ mesh utils
def lathe(outer, inner, n=N_THETA):
    """Closed solid of revolution.
    outer/inner: lists of (z, r_fn) where r_fn(theta)->radius (or a float).
    Rings go bottom->top.  Returns (V, F) with outward-facing triangles."""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)

    def ring(z, r):
        rr = r(th) if callable(r) else np.full(n, float(r))
        return np.stack([rr * np.cos(th), rr * np.sin(th), np.full(n, z)], 1)

    rings = [ring(z, r) for z, r in outer] + [ring(z, r) for z, r in inner[::-1]]
    # outer: bottom->top, then inner: top->bottom => one closed loop of rings
    V = np.concatenate(rings, 0)
    F = []
    R = len(rings)
    for k in range(R):
        k2 = (k + 1) % R           # wraps top-outer -> top-inner (top annulus)
        for i in range(n):
            j = (i + 1) % n
            a, b = k * n + i, k * n + j
            c, d = k2 * n + j, k2 * n + i
            F += [(a, b, c), (a, c, d)]
    F = np.array(F)
    V, F = np.asarray(V), F
    if signed_volume(V, F) < 0:
        F = F[:, ::-1]
    return V, F


def signed_volume(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    return np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0


def is_watertight(F):
    e = {}
    for tri in F:
        for p, q in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            e[(p, q)] = e.get((p, q), 0) + 1
    return all(e.get((q, p), 0) == c for (p, q), c in e.items())


def write_stl(path, V, F, name="part"):
    tri = V[F]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = nrm / np.where(ln == 0, 1, ln)
    with open(path, "wb") as f:
        f.write(name.encode().ljust(80, b" "))
        f.write(struct.pack("<I", len(F)))
        for n_, t in zip(nrm, tri):
            f.write(struct.pack("<12fH", *n_, *t.reshape(-1), 0))


# ------------------------------------------------------------------ parts
def knurl_r(theta):
    # smooth rounded flutes: peaks at GRIP_OD/2, valleys KNURL_DEPTH lower
    return GRIP_OD / 2 - KNURL_DEPTH * 0.5 * (1 - np.cos(KNURL_N * theta))


def grip_segment(length=None):
    L = length or SEG_LEN
    ch = 1.2
    ri = BORE_R
    outer = [(0, GRIP_OD / 2 - KNURL_DEPTH - ch), (ch, knurl_r), (L - ch, knurl_r),
             (L, GRIP_OD / 2 - KNURL_DEPTH - ch)]
    inner = [(0, ri + 0.4), (0.4, ri), (L - 0.4, ri), (L, ri + 0.4)]
    return lathe(outer, inner)


def center_flange():
    ch = 1.5
    R = FLANGE_OD / 2
    ri = BORE_R
    t = FLANGE_T
    outer = [(0, R - ch), (ch, R), (t - ch, R), (t, R - ch)]
    inner = [(0, ri + 0.4), (0.4, ri), (t - 0.4, ri), (t, ri + 0.4)]
    return lathe(outer, inner)


def fit_ring():
    """10 mm slice of the grip - print first to check the bore fits the pipe."""
    return grip_segment(10.0)


# ------------------------------------------------------------------ preview
def translate(V, dx=0, dy=0, dz=0):
    return V + np.array([dx, dy, dz])


def along_x(V, x0):
    """Rotate a z-axis part so its axis runs along +x, start at x0."""
    R = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)   # z->x
    return V @ R.T + np.array([x0, 0, 0])


def solid_cyl(r, z0, z1, n=96):
    outer = [(z0, r), (z1, r)]
    # tiny inner radius so lathe() works; invisible in preview
    return lathe(outer, [(z0, 0.01), (z1, 0.01)], n=n)


def tube_cyl(ro, ri, z0, z1, n=96):
    return lathe([(z0, ro), (z1, ro)], [(z0, ri), (z1, ri)], n=n)


def torus(R, r, n=72, m=16):
    u = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = np.linspace(0, 2 * np.pi, m, endpoint=False)
    U, Vv = np.meshgrid(u, v, indexing="ij")
    x = (R + r * np.cos(Vv)) * np.cos(U)
    y = (R + r * np.cos(Vv)) * np.sin(U)
    z = r * np.sin(Vv)
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    F = []
    for i in range(n):
        for j in range(m):
            a = i * m + j
            b = ((i + 1) % n) * m + j
            c = ((i + 1) % n) * m + (j + 1) % m
            d = i * m + (j + 1) % m
            F += [(a, b, c), (a, c, d)]
    return V, np.array(F)


def render_preview(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    parts = []   # (V, F, colour)
    steel, grey = "#8a8f98", "#5b6068"
    grip_c, flange_c, chain_c = "#e8742c", "#2e86c1", "#c9ccd1"

    # pipe (full length) + caps
    pv, pf = tube_cyl(PIPE_OD / 2, PIPE_OD / 2 - PIPE_WALL, 0, GROOVE_W + 2 * FLANGE_T)
    parts.append((along_x(pv, -GROOVE_W / 2 - FLANGE_T), pf, steel))
    for sgn in (-1, 1):
        cv, cf = solid_cyl(18.0, 0, CAP_ENGAGE + 2)
        x0 = sgn * (PIPE_LEN / 2 - CAP_ENGAGE) if sgn > 0 else -PIPE_LEN / 2 - 2
        parts.append((along_x(cv, x0), cf, grey))

    # printed stack, mirrored about centre
    for sgn in (-1, 1):
        x = GROOVE_W / 2
        fv, ff = center_flange()
        xs = x if sgn > 0 else -x - FLANGE_T
        parts.append((along_x(fv, xs), ff, flange_c))
        x += FLANGE_T
        for _ in range(GRIP_SEGS):
            gv, gf = grip_segment()
            xs = x if sgn > 0 else -x - SEG_LEN
            parts.append((along_x(gv, xs), gf, grip_c))
            x += SEG_LEN

    # chain loop around the groove + pull direction down
    tv, tf = torus(PIPE_OD / 2 + 4.0, 3.2)
    R = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)
    parts.append((tv @ R.T, tf, chain_c))
    qv, qf = torus(9, 2.2, n=48, m=12)       # quick link (vertical ring)
    qv = qv @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float).T
    parts.append((qv + np.array([0, 0, -PIPE_OD / 2 - 12]), qf, chain_c))

    light = np.array([0.4, -0.5, 0.75]); light /= np.linalg.norm(light)

    def draw(ax, elev, azim, title, half_x=None):
        for V, F, col in parts:
            tri = V[F]
            nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
            sh = 0.45 + 0.55 * np.clip(nrm @ light, 0, 1)
            base = np.array(matplotlib.colors.to_rgb(col))
            cols = np.clip(sh[:, None] * base, 0, 1)
            pc = Poly3DCollection(tri, facecolors=cols, edgecolors="none")
            ax.add_collection3d(pc)
        L = half_x or (PIPE_LEN / 2 + 25)
        w = L if half_x else L / 2.6
        ax.set_xlim(-L, L); ax.set_ylim(-w, w); ax.set_zlim(-w, w)
        ax.set_box_aspect((2 * L, 2 * w, 2 * w))
        ax.view_init(elev, azim)
        ax.set_axis_off()
        ax.set_title(title, fontsize=10, color="#222")

    fig = plt.figure(figsize=(13, 7.5), dpi=130, facecolor="white")
    ax1 = fig.add_subplot(211, projection="3d")
    draw(ax1, 0, -90, "Full bar, front view  (pull line passes through the bar axis)")
    ax2 = fig.add_subplot(212, projection="3d")
    draw(ax2, 18, -50, "Centre detail: flanges + open steel groove for the chain loop", half_x=75)
    fig.suptitle(
        f"Pipe-core cable curl bar  -  {PIPE_LEN/25.4:.0f}\" x 3/4\" steel pipe, "
        f"{GRIP_SEGS*2} grips + 2 flanges printed   (orange = grips, blue = flanges)",
        fontsize=11)
    plt.tight_layout()
    fig.savefig(path)
    plt.close(fig)


# ------------------------------------------------------------------ main
if __name__ == "__main__":
    out = HERE
    jobs = {
        "grip_segment_x4.stl": grip_segment(),
        "center_flange_x2.stl": center_flange(),
        "fit_test_ring_x1.stl": fit_ring(),
    }
    print(f"pipe {PIPE_LEN:.0f} mm, exposed between caps {EXPOSED:.1f} mm, stack {STACK:.1f} mm")
    print(f"bore dia {2*BORE_R:.2f} mm, grip OD {GRIP_OD} mm, segment length {SEG_LEN:.1f} mm")
    for name, (V, F) in jobs.items():
        write_stl(os.path.join(out, name), V, F, name)
        z = V[:, 2]
        print(f"{name:24s} tris={len(F):6d} vol={abs(signed_volume(V,F))/1000:6.1f} cm3 "
              f"h={z.max()-z.min():6.1f} mm watertight={is_watertight(F)}")

    # steel strength check (hand calc, not certified)
    Do, t = PIPE_OD, PIPE_WALL
    Di = Do - 2 * t
    Z = np.pi * (Do**4 - Di**4) / (32 * Do)          # section modulus, mm^3
    for kg in (30, 40, 50, 60):
        F = kg * 9.81 * 2.0                          # x2 dynamic factor
        for a in (100, 250):                         # hand distance from centre, mm
            M = F / 2 * a
            print(f"  cable {kg} kg, hands at +/-{a} mm: bending stress {M/Z:5.0f} MPa "
                  f"(A53 Gr A yield ~205 MPa -> SF {205/(M/Z):.1f})")
    render_preview(os.path.join(out, "curl_bar_preview.png"))
    print("preview written")
