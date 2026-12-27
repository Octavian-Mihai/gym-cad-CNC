"""Single-cable rigging for both arms: floating equalizer pulley (mm). Run: python draw_rigging.py -> rigging_v1.png"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

T, GAP, FH, HD, EXT = 4.75, 127.0, 70.0, 32.0, 160.0
SP = 420.0 / 2     # forearm axis offset from centre
ARM = 160.0
DROP = 700.0       # shelf to equalizer pulley
zs = -FH / 2 - T   # shelf underside

fig, ax = plt.subplots(figsize=(12, 9))


def unit(cx, s):
    ax.add_patch(Rectangle((cx - GAP / 2 - T, -FH / 2), T, FH, fc="#9bb7d4", ec="k"))
    ax.add_patch(Rectangle((cx + GAP / 2, -FH / 2), T, FH, fc="#9bb7d4", ec="k"))
    ax.add_patch(Rectangle((cx - HD / 2 - 40, -HD / 2), HD + 80, HD, fc="#d9a441", ec="k", alpha=0.0))
    ax.add_patch(Rectangle((cx - GAP / 2, -HD / 2), GAP, HD, fc="#d9a441", ec="k"))
    a, b = sorted((cx - s * (GAP / 2 + T), cx + s * (GAP / 2 + T + EXT)))
    ax.add_patch(Rectangle((a, -FH / 2 - T), b - a, T, fc="#7fa3c7", ec="k"))                  # shelf
    ax.add_patch(Rectangle((min(cx + s * (GAP / 2 + T), cx + s * (GAP / 2 + T + EXT)), -FH / 2),
                           EXT, FH, fc="none", ec="k", ls="--", lw=0.6))                         # web wing
    ax.plot(cx, 0, "k+", ms=12)
    return cx + s * ARM


hr = unit(SP, +1)
hl = unit(-SP, -1)
py = zs - DROP
for hx in (hr, hl):
    ax.plot([hx, 0], [zs, py], color="#c0392b", lw=2)
    ax.add_patch(Circle((hx, zs), 7, fc="w", ec="#c0392b", lw=1.5))
ax.add_patch(Circle((0, py), 30, fc="w", ec="k", lw=2))
ax.plot([0, 0], [py - 30, py - 330], "k", lw=3)
ax.annotate("", (0, py - 430), (0, py - 330), arrowprops=dict(arrowstyle="->", lw=2))
ax.text(14, py - 400, "single machine cable (force F)\nto low pulley / stack", fontsize=10, va="center")
ax.text(14, py + 5, "floating equalizer pulley\n(free to move & tilt)", fontsize=10, va="bottom")
th = math.degrees(math.atan(hr / DROP))
ax.text(hr - 40, zs - DROP / 2, f"rope leg: F/2 vertical each\n(leg angle {th:.0f}° from vertical)", ha="right", color="#c0392b", fontsize=10)
ax.text(SP, 60, "RIGHT unit", ha="center"); ax.text(-SP, 60, "LEFT unit", ha="center")
ax.annotate("", (SP, 100), (hr, 100), arrowprops=dict(arrowstyle="<->"))
ax.text((SP + hr) / 2, 108, f"lever {ARM:.0f}", ha="center", fontsize=9)
ax.set_xlim(-520, 520); ax.set_ylim(py - 470, 140); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("View from the elbows: one cable, floating pulley keeps both hands at equal load\n(torque per hand = (F/2) x lever arm)")
plt.tight_layout()
plt.savefig("rigging_v1.png", dpi=110)
