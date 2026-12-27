"""2D sequence of the zero-point drums (both sides) through a rep, in both working directions -> previews/zero_point_sequence.png
Seen from the user at tilt 90, cable plane. Uses the geometry of build_multifly.py."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon as MPoly
from shapely.geometry import box
from shapely import affinity
import build_multifly as b

H = np.array([b.U_HUB, b.Y_HUB])


def X(q, m):
    return -m * q[1]          # seen from the user: plate-local +y appears on the left; m = -1 is the other drum


def side(ax, psi, mode, m, off):
    ax.add_patch(Circle((X(H, m), H[0]), b.R_DISC, color="#c8ccd2", alpha=.35, lw=0))
    lug = affinity.rotate(box(b.LUG_R0, -b.LUG_W / 2, b.LUG_R1, b.LUG_W / 2).buffer(-3).buffer(3), b.LUG_LOCAL + psi, origin=(0, 0))
    xy = np.array(lug.exterior.coords) + H
    ax.add_patch(MPoly(np.c_[-m * xy[:, 1], xy[:, 0]], color="#5b6068", zorder=2))
    ax.add_patch(Circle((X(H, m), H[0]), b.R_BFL, color="#9399a1", zorder=2))
    ax.add_patch(Circle((X(H, m), H[0]), b.R_CORE, color="#7d838b", zorder=3))
    for c in b.roller_centres():
        ax.add_patch(Circle((X(c, m), c[0]), b.ROLL_D / 2, color="#e2dfcf", ec="#555", lw=1, zorder=4))
    S = np.array([b.U_SH, b.Y_SH])
    ax.add_patch(Circle((X(S, m), S[0]), b.R_SH_FL, color="#5b6068", zorder=3))
    for k, (u_, y_) in b.stop_pin_points(1).items():
        q = np.array([u_, y_])
        if k == mode:
            ax.add_patch(Circle((X(q, m), q[0]), b.STOP_PIN_D / 2, color="#c0262d", zorder=6))
        else:
            ax.add_patch(Circle((X(q, m), q[0]), 8.75, fill=False, ec="#888", lw=1.2, zorder=6))
    pts = np.array(b.drum_path_2d(psi))
    ax.plot(-m * pts[:, 1], pts[:, 0], color="#1f6fd1", lw=3, solid_capstyle="round", zorder=5)
    ax.plot(X(pts[0], m), pts[0][0], "o", color="#e0731b", ms=8, zorder=7)
    a = math.radians(psi + off)
    tip = H + 330 * np.array([math.cos(a), math.sin(a)])
    ax.plot([X(H, m), X(tip, m)], [H[0], tip[0]], color="#9aa0a8", lw=6, alpha=.9, zorder=8, solid_capstyle="butt")
    ax.plot(X(H, m), H[0], "ko", ms=5, zorder=9)


def main():
    rows = [("A", 30.0, "PIN IN HOLE A: the arms work swinging toward the TOP of the body (tilt 90: raise / lateral raise; tilt 0: chest fly)"),
            ("B", -97.5, "PIN IN HOLE B: the arms work swinging AWAY from the top (tilt 90: straight-arm pulldown; tilt 0: rear delt fly)")]
    fig, axs = plt.subplots(2, 5, figsize=(26, 10))
    for r, (mode, off, name) in enumerate(rows):
        rest, end = b.MODES[mode]
        sg = 1 if end > rest else -1
        frames = [(b.Z_PSI, "zero point, pin pulled\n(cable straight: no lever)", 0)]
        frames += [(rest, "START: lug on the stop pin\n(cable pinched under a roller)", 100)]
        frames += [(rest + sg * d, f"{d:.0f} deg into the rep", 100) for d in (30, 60)]
        frames += [(end, "END of range (90 deg)", 100)]
        for c, (psi, title, pct) in enumerate(frames):
            ax = axs[r, c]
            for m in (1, -1):
                side(ax, psi, mode, m, off)
            ax.plot([0], [0], "o", color="r", ms=6)
            ax.set_title(f"{title}\nresistance {pct}% each side", fontsize=10)
            ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-560, 560); ax.set_ylim(-30, 660)
        fig.text(0.01, 0.95 - 0.475 * r, name, fontsize=13, weight="bold", color="#c0262d")
    fig.suptitle("Zero-point drums (v1.6), tilt 90, seen from the user.  Blue = cable, orange = cable end fixed to the drum, "
                 "pale = guide rollers, red = stop pin in use, open circle = empty hole, dark tab = lug on the back flange "
                 "(behind the disc)", fontsize=11)
    plt.tight_layout(rect=(0, 0, 1, 0.93)); fig.subplots_adjust(hspace=0.3)
    out = os.path.join(b.PRE, "zero_point_sequence.png")
    fig.savefig(out, dpi=90)
    print("wrote", out)


if __name__ == "__main__":
    main()
