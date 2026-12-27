"""Animation: the arm swings down about the bottom pin (left) and about the middle pin (right), with the proposed spacers A, B, C.
It stops at the first contact with the rack upright. Side view; the tubes sit in the gap where the upright is, so they are what can hit."""
import os
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle
from PIL import Image
import build_dip_arm as d

R_T = d.SPACER_OD / 2
HALF = d.UP / 2
names = ["S1", "S2", "S3", "S4", "A", "B", "C"]
TUBES = [(n, x, z, n in ("A", "B", "C")) for n, (x, z) in zip(names, d.SPACERS)]      # always the spacers actually in the plate
CASES = [("Hinge on the BOTTOM pin (top + middle pins removed)", d.PIN_ZS[2]),
         ("Hinge on the MIDDLE pin (top pin removed, bottom pin removed)", d.PIN_ZS[1])]


def rot(pts, pz, ang):
    a = math.radians(ang)
    out = []
    for x, z in pts:
        dx, dz = x, z - pz
        out.append((dx * math.cos(a) + dz * math.sin(a), pz - dx * math.sin(a) + dz * math.cos(a)))
    return out


def contact_angle(tubes, pz):
    for ang in np.arange(0, 90.01, 0.5):
        for name, x, z, prop in tubes:
            (xr, zr), = rot([(x, z)], pz, ang)
            if abs(xr) < HALF + R_T:           # the tube spans the gap where the upright is
                return ang, name
    return None, None


def draw(ax, title, pz, ang, hit):
    ax.add_patch(Rectangle((-HALF, -1100), d.UP, 1420, fc="#d0d0d4", ec="#555", lw=1, zorder=0))
    for k in range(-20, 7):
        ax.add_patch(Circle((0, k * 50.8), 8.1, fc="white", ec="#888", lw=0.5, zorder=1))
    ax.add_patch(MPoly(rot(d.plate_pts(), pz, ang), closed=True, fc="#a9bbd8", ec="#1f3358", lw=1.6, alpha=0.92, zorder=2))
    for x in d.HOLE_X:
        (hx, hz), = rot([(x, d.ARM_ZC)], pz, ang)
        ax.add_patch(Circle((hx, hz), d.HANDLE_HOLE / 2, fc="white", ec="#1f3358", lw=0.7, zorder=3))
    for name, x, z, prop in TUBES:
        (tx, tz), = rot([(x, z)], pz, ang)
        hitting = hit is not None and name == hit
        ax.add_patch(Circle((tx, tz), R_T + (3 if hitting else 0), fc=("#e8453c" if prop else "#d9a521"),
                            ec=("black" if hitting else "#333"), lw=(3 if hitting else 1), zorder=5))
        if prop or hitting:
            ax.text(tx + 14, tz + 10, name, fontsize=9, color="#b3150c", fontweight="bold", zorder=6)
    ax.add_patch(Circle((0, pz), d.PIN_D / 2 + 1, fc="black", zorder=6))
    ax.set_xlim(-150, 900); ax.set_ylim(-1010, 280); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=10, loc="left")


frames, stops = [], []
for title, pz in CASES:
    a, who = contact_angle(TUBES, pz)
    stops.append((a, who))
angles = list(np.arange(0, 90.01, 2.0))
fig_w, fig_h = 16, 9.5
def render(angs):
    fig, axes = plt.subplots(1, 2, figsize=(fig_w, fig_h), dpi=60)
    for ax, (title, pz), (stop, who) in zip(axes, CASES, stops):
        a = angs if (stop is None or angs < stop) else stop
        draw(ax, title, pz, a, who if (stop is not None and a >= stop) else None)
        if stop is None:
            msg = f"swing angle {a:.0f} deg\nall spacers clear the rack"
        elif a >= stop:
            msg = f"STOPPED at {stop:.0f} deg\nspacer {who} hits the rack's front face"
        else:
            msg = f"swing angle {a:.0f} deg"
        ax.text(380, 240, msg, fontsize=11, color=("#b3150c" if (stop is not None and a >= stop) else "#1c6b2a"), fontweight="bold", ha="center", va="top")
    fig.suptitle("Arm folding down about a hinge pin (side view; gold = existing spacers, red = proposed A, B, C)", fontsize=12)
    fig.tight_layout()
    fig.canvas.draw()
    w, h = fig.canvas.get_width_height()
    img = Image.frombuffer("RGBA", (w, h), fig.canvas.buffer_rgba(), "raw", "RGBA", 0, 1).convert("RGB")
    plt.close(fig)
    return img

imgs = [render(a) for a in angles] + [render(90.0)] * 8
out = os.path.join(d.OUT, "swing_simulation.gif")
imgs[0].save(out, save_all=True, append_images=imgs[1:], duration=110, loop=0)
print("wrote", out, "| stops:", stops)

# still strip: 0, 30, 60 and the final pose of each case
strip_angles = [0, 30, 60, 90]
fig, axes = plt.subplots(2, 4, figsize=(22, 11), dpi=55)
for r, ((title, pz), (stop, who)) in enumerate(zip(CASES, stops)):
    for c, ang in enumerate(strip_angles):
        a = ang if (stop is None or ang < stop) else stop
        draw(axes[r, c], title if c == 0 else "", pz, a, who if (stop is not None and a >= stop) else None)
        label = f"{a:.0f} deg" + ("  <- STOPPED: spacer " + who + " touches" if (stop is not None and a >= stop) else "")
        axes[r, c].text(0, 262, label, fontsize=9.5, ha="center", va="top", fontweight="bold",
                        color=("#b3150c" if (stop is not None and a >= stop) else "#222"))
fig.tight_layout()
fig.savefig(os.path.join(d.OUT, "swing_simulation_frames.png"), facecolor="white")
print("wrote swing_simulation_frames.png")
