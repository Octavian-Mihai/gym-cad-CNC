#!/usr/bin/env python3
"""
"H" cable attachment with padded forearm support.

  grip bar  ====+====   <- hands (3/4" steel pipe, knurled printed sleeves)
                |          crossbar (3/4" nipple) with the carabiner/chain point at its centre
  pad bar   ====+====   <- forearms (3/4" steel pipe, printed pad carriers wrapped in foam)

Everything that carries load is Rona black-iron plumbing (pipes, 2 tees, caps).
Printed parts are grips, pad carriers and spacers.  Writes STLs + h_preview.png.
Run:  python3 build_h_attachment.py   (numpy + matplotlib)
"""
import os, struct
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ PARAMETERS (mm)
PIPE_OD, PIPE_WALL = 26.67, 2.87         # 3/4" Sch 40
FIT = 0.30                                # radial clearance of printed bores
NIPPLE = 8 * 25.4                         # bar nipples: 3/4" x 8" (x2 per bar)
CROSS_NIPPLE = 6 * 25.4                   # crossbar: 3/4" x 6"
E_TEE, E_CAP = 13.0, 15.0                 # thread engagement (measure yours!)
TEE_A = 25.0                              # tee centre-to-face (measure yours!)
TEE_OD = 38.0                             # for the preview only
SLACK = 1.0                               # axial slack per side

GRIP_OD, KNURL_N, KNURL_DEPTH = 32.0, 24, 0.8
PAD_CORE_OD = 44.0                        # printed pad carrier diameter (was 52: lighter)
PAD_FLANGE_OD, PAD_FLANGE_T = 58.0, 4.0   # keeps the foam wrap from sliding off
FOAM_T = 14.0                             # foam wrapped around the carrier -> ~72 mm pad
GROOVE_W, FLANGE_OD, FLANGE_T = 28.0, 50.0, 8.0
SPACER_OD = 36.0
N_THETA = 288
# ------------------------------------------------------------------------------------

BORE_R = PIPE_OD / 2 + FIT
BAR_EXPOSED = NIPPLE - E_TEE - E_CAP                      # pipe between tee face and cap face
SLEEVE_LEN = BAR_EXPOSED - SLACK
CROSS_EXPOSED = CROSS_NIPPLE - 2 * E_TEE                  # pipe between the two tee faces
BAR_SPACING = 2 * TEE_A + CROSS_EXPOSED                   # grip axis to pad axis
SPACER_LEN = (CROSS_EXPOSED - GROOVE_W - 2 * FLANGE_T) / 2 - SLACK
BAR_HALF = TEE_A + BAR_EXPOSED                            # bar half-length to the cap faces


# ------------------------------------------------------------------ mesh
def lathe(outer, inner, n=N_THETA):
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)

    def ring(z, r):
        rr = r(th) if callable(r) else np.full(n, float(r))
        return np.stack([rr * np.cos(th), rr * np.sin(th), np.full(n, z)], 1)

    rings = [ring(z, r) for z, r in outer] + [ring(z, r) for z, r in inner[::-1]]
    V = np.concatenate(rings, 0)
    R, F = len(rings), []
    for k in range(R):
        k2 = (k + 1) % R
        for i in range(n):
            j = (i + 1) % n
            a, b, c, d = k * n + i, k * n + j, k2 * n + j, k2 * n + i
            F += [(a, b, c), (a, c, d)]
    F = np.array(F)
    if signed_volume(V, F) < 0:
        F = F[:, ::-1]
    return V, F


def signed_volume(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    return np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0


def watertight(F):
    e = {}
    for t in F:
        for p, q in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            e[(p, q)] = e.get((p, q), 0) + 1
    return all(e.get((q, p), 0) == c for (p, q), c in e.items())


def write_stl(path, V, F, name="part"):
    tri = V[F]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    with open(path, "wb") as f:
        f.write(name.encode().ljust(80, b" "))
        f.write(struct.pack("<I", len(F)))
        for n_, t in zip(nrm, tri):
            f.write(struct.pack("<12fH", *n_, *t.reshape(-1), 0))


# ------------------------------------------------------------------ printed parts
def knurl_r(t):
    return GRIP_OD / 2 - KNURL_DEPTH * 0.5 * (1 - np.cos(KNURL_N * t))


def grip_sleeve(L=None):
    L = L or SLEEVE_LEN
    ch, ri = 1.2, BORE_R
    outer = [(0, GRIP_OD / 2 - KNURL_DEPTH - ch), (ch, knurl_r), (L - ch, knurl_r),
             (L, GRIP_OD / 2 - KNURL_DEPTH - ch)]
    inner = [(0, ri + 0.4), (0.4, ri), (L - 0.4, ri), (L, ri + 0.4)]
    return lathe(outer, inner)


def pad_carrier():
    L, ri = SLEEVE_LEN, BORE_R
    r, rf, t = PAD_CORE_OD / 2, PAD_FLANGE_OD / 2, PAD_FLANGE_T
    ch = rf - r                                    # 45 degree flange underside: no support needed
    outer = [(0, rf - 1.5), (0.6, rf), (t, rf), (t + ch, r), (L - t - ch, r), (L - t, rf), (L - 0.6, rf), (L, rf - 1.5)]
    inner = [(0, ri + 0.4), (0.4, ri), (L - 0.4, ri), (L, ri + 0.4)]
    return lathe(outer, inner)


def cross_spacer():
    """Flange at the groove side + tube that fills the crossbar up to the tee."""
    L, ri, R = SPACER_LEN, BORE_R, FLANGE_OD / 2
    ro, t, ch = SPACER_OD / 2, FLANGE_T, 1.5
    outer = [(0, R - ch), (ch, R), (t - ch, R), (t, R - ch), (t + 2.0, ro), (L, ro)]
    inner = [(0, ri + 0.4), (0.4, ri), (L - 0.4, ri), (L, ri + 0.4)]
    return lathe(outer, inner)


def fit_ring():
    return grip_sleeve(10.0)


# ------------------------------------------------------------------ preview
def tube(ro, ri, z0, z1, n=72):
    return lathe([(z0, ro), (z1, ro)], [(z0, ri), (z1, ri)], n=n)


def solid(r, z0, z1, n=72):
    return lathe([(z0, r), (z1, r)], [(z0, 0.01), (z1, 0.01)], n=n)


def torus(R, r, n=64, m=14):
    u, v = np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(0, 2 * np.pi, m, endpoint=False)
    U, W = np.meshgrid(u, v, indexing="ij")
    V = np.stack([(R + r * np.cos(W)) * np.cos(U), (R + r * np.cos(W)) * np.sin(U), r * np.sin(W)], -1).reshape(-1, 3)
    F = []
    for i in range(n):
        for j in range(m):
            a, b = i * m + j, ((i + 1) % n) * m + j
            F += [(a, b, ((i + 1) % n) * m + (j + 1) % m), (a, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m)]
    return V, np.array(F)


def ax_x(V, x0):      # z-axis part -> runs along +x from x0
    return np.stack([V[:, 2] + x0, V[:, 1], -V[:, 0]], 1)


def ax_y(V, y0, sign=1):   # z-axis part -> runs along +y (sign=+1) or -y from y0
    return np.stack([V[:, 0], sign * V[:, 2] + y0, V[:, 1] * sign], 1)


def render(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    steel, tee_c, grip_c, pad_c, sp_c, ch_c = "#8a8f98", "#4a4e55", "#e8742c", "#2fa66a", "#2e86c1", "#c9ccd1"
    parts = []
    yb = {"grip": 0.0, "pad": -BAR_SPACING}
    ro, ri = PIPE_OD / 2, PIPE_OD / 2 - PIPE_WALL
    for name, y in yb.items():
        v, f = tube(ro, ri, 0, 2 * BAR_HALF)
        parts.append((ax_x(v, -BAR_HALF) + [0, y, 0], f, steel))
        v, f = solid(TEE_OD / 2, 0, 2 * TEE_A)
        parts.append((ax_x(v, -TEE_A) + [0, y, 0], f, tee_c))
        sgn = -1 if name == "grip" else 1
        v, f = solid(TEE_OD / 2, 0, TEE_A)
        parts.append((ax_y(v, y, sgn), f, tee_c))
        for s in (-1, 1):
            v, f = solid(TEE_OD / 2 - 2, 0, E_CAP + 2)
            x0 = BAR_HALF - E_CAP if s > 0 else -BAR_HALF - 2
            parts.append((ax_x(v, x0) + [0, y, 0], f, tee_c))
            v, f = grip_sleeve() if name == "grip" else pad_carrier()
            x0 = TEE_A + SLACK / 2
            parts.append((ax_x(v, x0 if s > 0 else -x0 - SLEEVE_LEN) + [0, y, 0], f, grip_c if name == "grip" else pad_c))
    # foam wrap (translucent look: drawn lighter) on the pad carriers
    for s in (-1, 1):
        v, f = tube(PAD_CORE_OD / 2 + FOAM_T, PAD_CORE_OD / 2, 0, SLEEVE_LEN - 2 * PAD_FLANGE_T)
        x0 = TEE_A + SLACK / 2 + PAD_FLANGE_T
        parts.append((ax_x(v, x0 if s > 0 else -x0 - (SLEEVE_LEN - 2 * PAD_FLANGE_T)) + [0, -BAR_SPACING, 0], f, "#f2d27a"))
    # crossbar between the tees + printed spacers + chain loop
    v, f = tube(ro, ri, 0, CROSS_EXPOSED)
    parts.append((ax_y(v, -TEE_A, -1), f, steel))
    for s in (-1, 1):
        v, f = cross_spacer()
        y_c = -TEE_A - CROSS_EXPOSED / 2
        # flange sits at the groove edge, tube runs out toward the tee
        parts.append((ax_y(v, y_c + s * GROOVE_W / 2, s), f, sp_c))
    tv, tf = torus(ro + 4.0, 3.2)
    tv = np.stack([tv[:, 0], tv[:, 2], tv[:, 1]], 1) + [0, -TEE_A - CROSS_EXPOSED / 2, 0]
    parts.append((tv, tf, ch_c))
    qv, qf = torus(9, 2.2, n=48, m=12)
    parts.append((qv + [0, -TEE_A - CROSS_EXPOSED / 2, -ro - 12], qf, ch_c))

    light = np.array([0.4, -0.5, 0.75]); light /= np.linalg.norm(light)

    def draw(ax, el, az, ttl):
        for V, F, col in parts:
            tri = V[F]
            nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
            sh = 0.4 + 0.6 * np.abs(nrm @ light)
            base = np.array(matplotlib.colors.to_rgb(col))
            ax.add_collection3d(Poly3DCollection(tri, facecolors=np.clip(sh[:, None] * base, 0, 1), edgecolors="none"))
        ax.set_xlim(-250, 250); ax.set_ylim(-BAR_SPACING - 70, 70); ax.set_zlim(-90, 90)
        ax.set_box_aspect((500, BAR_SPACING + 140, 180))
        ax.view_init(el, az); ax.set_axis_off(); ax.set_title(ttl, fontsize=10)

    fig = plt.figure(figsize=(13, 9), dpi=120, facecolor="white")
    draw(fig.add_subplot(211, projection="3d"), 30, -58, "Iso view")
    draw(fig.add_subplot(212, projection="3d"), 90, -90, "Top view: the H  (hand bar on top, forearm bar below, cable on the crossbar)")
    fig.suptitle("H cable attachment with padded forearm bar   "
                 "(orange = grips, green = pad carriers, yellow = foam, blue = crossbar spacers)", fontsize=11)
    plt.tight_layout(); fig.savefig(path); plt.close(fig)


def strength(yield_mpa=205.0, dyn=2.0, kt=3.0):
    """Hand check of the pipe frame.  Worst case: the whole cable load goes through the grip bar.
    Threaded sections use the thread-root modulus and a stress concentration kt."""
    Do, t = PIPE_OD, PIPE_WALL
    Di = Do - 2 * t
    Z = np.pi * (Do**4 - Di**4) / (32 * Do)                  # plain pipe
    Dr = Do - 2.0                                            # approx. thread-root OD
    Zt = np.pi * (Dr**4 - Di**4) / (32 * Dr)
    print(f"strength check (dynamic x{dyn:g}, thread kt {kt:g}, yield {yield_mpa:g} MPa)")
    print("  cable kg | crossbar mid | crossbar thread | grip-bar thread, hands at +/-110 | +/-170 mm | min SF")
    for kg in (20, 30, 40, 50):
        F = kg * 9.81 * dyn
        s_cross = F * BAR_SPACING / 4 / Z
        s_cross_thr = (F / 2) * TEE_A / Zt * kt
        s_bar = [(F / 2) * (a - TEE_A) / Zt * kt for a in (110, 170)]   # all load on the grip bar
        worst = max(s_cross, s_cross_thr, *s_bar)
        print(f"  {kg:8d} | {s_cross:8.0f} MPa | {s_cross_thr:11.0f} MPa | {s_bar[0]:14.0f} MPa | {s_bar[1]:7.0f} MPa | {yield_mpa/worst:.1f}")


if __name__ == "__main__":
    print(f"bar: nipple {NIPPLE:.0f} mm, exposed per side {BAR_EXPOSED:.1f}, overall length ~{2*BAR_HALF:.0f} mm")
    print(f"grip-to-pad axis spacing {BAR_SPACING:.0f} mm; crossbar exposed {CROSS_EXPOSED:.1f} mm; spacer tube {SPACER_LEN:.1f} mm")
    print(f"pad carrier OD {PAD_CORE_OD:.0f} + foam -> ~{PAD_CORE_OD + 2*FOAM_T:.0f} mm")
    jobs = {"grip_sleeve_x2.stl": grip_sleeve(), "pad_carrier_x2.stl": pad_carrier(),
            "crossbar_spacer_x2.stl": cross_spacer(), "fit_test_ring_x1.stl": fit_ring()}
    for name, (V, F) in jobs.items():
        write_stl(os.path.join(HERE, name), V, F, name)
        h = V[:, 2].max() - V[:, 2].min()
        print(f"{name:24s} tris={len(F):5d} vol={abs(signed_volume(V, F))/1000:6.1f} cm3 h={h:6.1f} mm watertight={watertight(F)}")
    strength()
    render(os.path.join(HERE, "h_preview.png"))
    print("preview written")
