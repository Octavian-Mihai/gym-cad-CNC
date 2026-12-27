"""Drawing only (the model is NOT changed): existing spacer bolts + 3 proposed bottom/haunch spacers on the dip/spotter arm plate."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, FancyArrowPatch
import build_dip_arm as d

IN = 25.4
XF = d.X_FACE
ARM_BOT, TOP = d.ARM_BOT, d.TOP_Z
ZC = d.ARM_ZC

existing = [("S1", 68.0, 12.0), ("S2", 330.0, 32.5), ("S3", 580.0, 32.5), ("S4", 830.0, 32.5)]
mid = lambda k: (d.HOLE_X[k] + d.HOLE_X[k + 1]) / 2
band_mid = (ARM_BOT + (ZC - d.HANDLE_HOLE / 2)) / 2          # centre of the metal band under the handle-hole row
proposed = [("A", 230.0, -35.0), ("B", mid(7), band_mid), ("C", mid(11), band_mid)]

fig = plt.figure(figsize=(17, 11.5), dpi=100)
gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.05], width_ratios=[1.45, 1.0], hspace=0.28, wspace=0.12)

# ------------------------------------------------------------------ side view
ax = fig.add_subplot(gs[0, :])
poly = MPoly(d.plate_pts(), closed=True, fc="#a9bbd8", ec="#1f3358", lw=2)
ax.add_patch(poly)
for z in d.PIN_ZS:
    ax.add_patch(Circle((0, z), d.PIN_HOLE / 2, fc="white", ec="#1f3358", lw=1.2))
for x in d.HOLE_X:
    ax.add_patch(Circle((x, ZC), d.HANDLE_HOLE / 2, fc="white", ec="#1f3358", lw=1.2))
for name, x, z in existing:
    ax.add_patch(Circle((x, z), 9, fc="#d9a521", ec="#6b4e00", lw=1.5))
    ax.text(x, z + 17, name, ha="center", va="bottom", fontsize=9, color="#6b4e00", fontweight="bold")
for name, x, z in proposed:
    ax.add_patch(Circle((x, z), 9, fc="#e8453c", ec="#7a0f0a", lw=1.8))
    ax.text(x, z - 15, name, ha="center", va="top", fontsize=12, color="#b3150c", fontweight="bold")
# rack upright
ax.add_patch(Rectangle((-d.UP / 2, -330), d.UP, 640, fc="#d0d0d4", ec="#555", lw=1, zorder=0))
ax.text(0, 290, "rack\nupright", ha="center", va="top", fontsize=9, color="#444")
# dimensions from the rack face
def dim(x, y, label, color="#b3150c"):
    ax.annotate("", xy=(XF, y), xytext=(x, y), arrowprops=dict(arrowstyle="<->", color=color, lw=1.2))
    ax.text((XF + x) / 2, y - 6, label, ha="center", va="top", fontsize=9, color=color)
for (name, x, z), yy in zip(proposed, (-215, -250, -285)):
    dim(x, yy, f'{name}: {(x - XF) / IN:.1f}" from the rack face, {z - ARM_BOT:.0f} mm above the bottom edge' if name != "A" else f'{name}: {(x - XF) / IN:.1f}" out, in the haunch')
ax.annotate('', xy=(d.HOLE_X[0], ZC + 62), xytext=(d.HOLE_X[-1], ZC + 62), arrowprops=dict(arrowstyle="<->", color="#1f3358"))
ax.text((d.HOLE_X[0] + d.HOLE_X[-1]) / 2, ZC + 66, '14 handle holes, 2" apart (handles up to 26" apart)', ha="center", fontsize=10, color="#1f3358")
ax.text(d.X_HAUNCH, ARM_BOT - 40, "haunch ends\n(10.3\" out)", ha="center", va="top", fontsize=8.5, color="#1f3358")
ax.set_xlim(-130, 920); ax.set_ylim(-320, 150); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("SIDE VIEW of one plate (rack on the left, arm to the right).  Gold = spacer bolts already in the design.  Red = PROPOSED", fontsize=11.5, loc="left")

# ------------------------------------------------------------------ cross-section looking along the arm
ax2 = fig.add_subplot(gs[1, 0])
g, t = d.GAP, d.T
zb, zt = ARM_BOT, TOP
for sg, yy in ((-1, -g / 2 - t), (1, g / 2)):
    ax2.add_patch(Rectangle((yy, zb), t, zt - zb, fc="#a9bbd8", ec="#1f3358", lw=2))
bolt_z = band_mid
ax2.add_patch(Rectangle((-g / 2, bolt_z - d.SPACER_OD / 2), g, d.SPACER_OD, fc="#e8453c", ec="#7a0f0a", lw=1.8))
ax2.add_patch(Rectangle((-g / 2 - t - 14, bolt_z - d.BOLT_D / 2), g + 2 * t + 28, d.BOLT_D, fc="#c9c9cf", ec="#444", lw=1))
for yy in (-g / 2 - t - 14, g / 2 + t + 14 - 5):
    ax2.add_patch(Rectangle((yy, bolt_z - 8), 5, 16, fc="#888", ec="#444"))
stud_r = 12.5
ax2.add_patch(Rectangle((-g / 2 - t - 90, ZC - stud_r), g + 2 * t + 90 + 22, 2 * stud_r, fc="#d8d8dc", ec="#555", lw=1, ls="--"))
ax2.text(-g / 2 - t - 85, ZC + stud_r + 3, "handle (if one is mounted at the nearby hole)", fontsize=9, color="#444", va="bottom")
ax2.annotate("", xy=(g / 2 + t + 5, ZC - stud_r), xytext=(g / 2 + t + 5, bolt_z + d.SPACER_OD / 2), arrowprops=dict(arrowstyle="<->", color="#b3150c"))
ax2.text(g / 2 + t + 10, (ZC - stud_r + bolt_z + d.SPACER_OD / 2) / 2, f"{(ZC - stud_r) - (bolt_z + d.SPACER_OD / 2):.0f} mm\nclear", fontsize=9, color="#b3150c", va="center")
ax2.annotate('spacer tube 5/8" OD between the plates;\n3/8" bolt through both plates', xy=(-g / 2 + 8, bolt_z - 4), xytext=(-g / 2 - t - 95, bolt_z - 38),
             fontsize=9.5, color="#b3150c", ha="left", va="top", arrowprops=dict(arrowstyle="->", color="#b3150c"))
ax2.text(-g / 2 - t / 2, zt + 6, "plate", ha="center", fontsize=9); ax2.text(g / 2 + t / 2, zt + 6, "plate", ha="center", fontsize=9)
ax2.annotate("", xy=(-g / 2, zb - 52), xytext=(g / 2, zb - 52), arrowprops=dict(arrowstyle="<->", color="#333"))
ax2.text(0, zb - 56, f"{g:.0f} mm gap (the upright sits here)", ha="center", va="top", fontsize=9)
ax2.set_xlim(-g / 2 - t - 100, g / 2 + t + 50); ax2.set_ylim(zb - 75, zt + 25); ax2.set_aspect("equal"); ax2.axis("off")
ax2.set_title("CROSS-SECTION through a bottom-row spacer (looking along the arm)", fontsize=11, loc="left")

# ------------------------------------------------------------------ notes
ax3 = fig.add_subplot(gs[1, 1]); ax3.axis("off")
notes = [
    "What the three proposed spacers are",
    "  A  in the haunch, 7.6\" out: ties the plates at the rack end",
    "  B  bottom band, 19.4\" out, between handle holes 8 and 9",
    "  C  bottom band, 27.4\" out, between handle holes 12 and 13",
    "",
    "Checks I ran on these positions",
    "  - each hole keeps >= 7 mm of metal to the bottom edge and",
    "    ~17 mm to the nearest handle hole",
    f"  - each bottom-band hole takes ~18% off the plate's bending",
    "    strength at that spot: still stronger than the rack wall",
    "    limit there (>= 240 lb per handle)",
    f"  - 5 mm of air between a mounted handle stud and the tubes",
    "",
    "One catch: spacer A only clears the upright if the arm",
    "folds down on the BOTTOM pin (top and middle pins out).",
    "If you'd rather hinge on the middle pin, drop A.",
]
ax3.text(0.0, 1.0, "\n".join(notes), va="top", fontsize=10.5, family="monospace")
fig.suptitle("Spotter / dip arm: proposed extra spacer bolts (drawing only)", fontsize=14, y=0.995)
out = os.path.join(d.OUT, "spacer_proposal_drawing.png")
fig.savefig(out, dpi=100, bbox_inches="tight", facecolor="white")
print("wrote", out)
