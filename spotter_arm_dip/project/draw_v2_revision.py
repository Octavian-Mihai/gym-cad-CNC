"""PROPOSAL DRAWING ONLY (no model/DXF changes): v2 revision = shorter arm, 17 handle holes, 2 extra 5/8 in holes, haunch moved."""
import os, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle
from shapely.geometry import Polygon
import build_dip_arm as d

IN = 25.4
XF, T = d.X_FACE, d.T
# ---------------- proposed numbers
pitch = d.HOLE_PITCH
holes = [61.1 + pitch * k for k in range(17)]
tip = XF + 27 * IN
ROOT_FRONT, X_H = 140.0, 300.0
TOP, ARM_BOT, ZC, LOW = d.TOP_Z, d.ARM_BOT, d.ARM_ZC, d.LOW_Z
REAR = -XF
pts = [(REAR, TOP), (tip, TOP), (tip, ARM_BOT), (X_H, ARM_BOT), (ROOT_FRONT, LOW), (REAR, LOW)]
new_pin_holes = [(2 * IN, d.PIN_ZS[2]), (4 * IN, d.PIN_ZS[2])]
band = (ARM_BOT + (ZC - d.HANDLE_HOLE / 2)) / 2
spacers = [("S1", 62.0, -45.0), ("S2", 330.0, 32.5), ("S3", 580.0, 32.5), ("S4", 700.0, 28.0),
           ("A", 230.0, -35.0), ("B", 440.0, band), ("C", 620.0, band)]

def rounded(points):
    p = Polygon(points).buffer(-25).buffer(25).buffer(150).buffer(-150)
    return list(p.exterior.coords)

old_pts = [(REAR, TOP), (d.X_TIP, TOP), (d.X_TIP, ARM_BOT), (300.0, ARM_BOT), (90.0, LOW), (REAR, LOW)]

fig = plt.figure(figsize=(21, 12), dpi=100)
ax = fig.add_axes([0.02, 0.36, 0.96, 0.58])
# old outline (v2) dashed
ax.add_patch(MPoly(rounded(old_pts), closed=True, fc="none", ec="#888", lw=1.4, ls="--", zorder=1))
ax.text(d.X_TIP - 5, TOP + 6, 'v2 tip (plate was 35.0")', ha="right", va="bottom", fontsize=9, color="#777")
# rack upright for context
ax.add_patch(Rectangle((-XF, -330), d.UP, 560, fc="#d0d0d4", ec="#666", lw=1, zorder=0))
for k in range(-6, 4):
    ax.add_patch(Circle((0, k * 50.8), 8.1, fc="white", ec="#999", lw=0.6, zorder=0.5))
# new plate
ax.add_patch(MPoly(rounded(pts), closed=True, fc="#cfe0f6", ec="#1f3358", lw=2.4, zorder=2))
# pin holes: existing
for i, z in enumerate(d.PIN_ZS):
    inuse = i in (0, 2)
    ax.add_patch(Circle((0, z), d.PIN_HOLE / 2, fc=("#8a8a8a" if inuse else "white"), ec="#1f3358", lw=1.6, zorder=3))
# NEW pin holes
for x, z in new_pin_holes:
    ax.add_patch(Circle((x, z), d.PIN_HOLE / 2, fc="white", ec="#d0261c", lw=2.8, zorder=4))
    ax.text(x, z + 17, "NEW", ha="center", fontsize=9, color="#d0261c", fontweight="bold", zorder=5)
# handle holes
for k, x in enumerate(holes):
    ax.add_patch(Circle((x, ZC), d.HANDLE_HOLE / 2, fc="white", ec="#1f3358", lw=1.2, zorder=3))
    if k in (0, 4, 8, 12, 16):
        ax.text(x, ZC + 19, str(k + 1), ha="center", fontsize=8, color="#1f3358", zorder=5)
for n, x, z in spacers:
    ax.add_patch(Circle((x, z), d.BOLT_HOLE / 2, fc="white", ec="#a06a00", lw=1.8, zorder=3))
    ax.text(x, z - 12, n, ha="center", va="top", fontsize=8.5, color="#a06a00", fontweight="bold", zorder=5)
ax.plot([XF, XF], [-190, 90], color="#c33", lw=1, ls="--", zorder=1)
ax.text(XF + 4, 90, "rack face", color="#c33", fontsize=9, va="bottom")

def hdim(x0, x1, y, text, color="#d0261c", dy=3, fs=10, va="bottom"):
    ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", color=color, lw=1.4))
    ax.text((x0 + x1) / 2, y + dy, text, ha="center", va=va, fontsize=fs, color=color, fontweight="bold")
def vdim(z0, z1, x, text, color="#222", dx=8, fs=9):
    ax.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", color=color, lw=1.1))
    ax.text(x + dx, (z0 + z1) / 2, text, ha="left", va="center", fontsize=fs, color=color)

hdim(holes[0], holes[-1], ZC + 62, f'17 handle holes, 1.5" apart: first to last = {(holes[-1]-holes[0])/IN:.1f}" (max you asked for: 25")')
hdim(XF, tip, ZC + 90, f'arm: 27" from the rack face (was 32")', color="#d0261c")
hdim(REAR, tip, -205, f'plate: {(tip-REAR)/IN:.1f}" long (was 35.0")', color="#d0261c", dy=-4, va="top")
hdim(0, new_pin_holes[0][0], d.PIN_ZS[2] - 24, '2"', dy=-3, va="top", fs=9)
hdim(new_pin_holes[0][0], new_pin_holes[1][0], d.PIN_ZS[2] - 24, '2"', dy=-3, va="top", fs=9)
ax.annotate("", xy=(-85, d.PIN_ZS[0]), xytext=(-85, d.PIN_ZS[2]), arrowprops=dict(arrowstyle="<->", color="#222", lw=1.1))
ax.text(-92, -50.8, '2" pitch\n(3 existing\npin holes)', ha="right", va="center", fontsize=9, color="#222")
ax.annotate("rack-end front edge\nmoved to x = 140 mm\n(was 90) to leave 30 mm of\nmetal beyond the new holes", xy=(ROOT_FRONT, LOW), xytext=(205, -178),
            fontsize=9.5, color="#d0261c", arrowprops=dict(arrowstyle="->", color="#d0261c"), ha="left")
ax.annotate("haunch now runs\nx = 140 to 300 mm", xy=((ROOT_FRONT + X_H) / 2, (LOW + ARM_BOT) / 2), xytext=(330, -110),
            fontsize=9.5, color="#d0261c", arrowprops=dict(arrowstyle="->", color="#d0261c"), ha="left")
ax.annotate("new holes: same height as the bottom\nrack hole, to the right, 2\" apart", xy=(new_pin_holes[1][0], new_pin_holes[1][1] - 10), xytext=(-60, -178),
            fontsize=9.5, color="#d0261c", arrowprops=dict(arrowstyle="->", color="#d0261c"), ha="left")
ax.set_xlim(-175, 905); ax.set_ylim(-235, 125); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("VERSION 2 REVISION: PROPOSAL ONLY (no files changed).  Red = what changes.  Dashed gray = the current v2 outline.", fontsize=14, loc="left")

# ---------------- text blocks
t1 = ["WHAT CHANGES (v2  ->  revision)",
      "  handle holes     20 -> 17   (still 1.5\" apart)",
      "  widest handle spread   28.5\" -> 24.0\"   (25\" isn't a whole number of 1.5\" steps)",
      "  arm length from rack face   32\" -> 27\"      plate   35.0\" -> 30.0\"",
      "  rack pin holes   3 -> 5   (two new 5/8\" holes)",
      "  rack end   front edge x = 90 -> 140 mm,  haunch 140 -> 300 mm",
      "  spacers   S4, B, C and S1 re-spaced to fit the shorter arm",
      "  weight   9.0 lb -> ~8.3 lb per plate  (pair of arms ~33 lb)",
      "  unchanged: 1/4\" A36, 3\" arm, flush rear edge, round corners, 1\" handle holes",
      "  pins on the drawing:  gray = pin in place (top + bottom),  white = optional (middle),  red = NEW holes"]
t2 = ["MY READING OF YOUR NOTES  - please correct me on the red parts",
      "  1. 'new holes to the right of the bottom rack hole':  I put them on the SAME HEIGHT as",
      "     the bottom pin hole, 2\" and 4\" to its right (toward the arm), 2\" apart.",
      "  2. 'adjust the haunch': the rack end gets 50 mm longer so those holes keep 1.5 hole-",
      "     diameters of metal, and the haunch slope moves with it.",
      "  3. 'adjust the pins': 5 pin holes, so up to 5 hitch pins (5/8\" x 4.5\"): top + bottom pins",
      "     in normal use, middle optional; hinge for folding is still the bottom pin.",
      "  4. The 2 new holes are NOT on the rack's own hole column, so what are they for?",
      "     (if they should go straight DOWN the column instead, tell me and I'll move them)"]
fig.text(0.02, 0.33, "\n".join(t1), va="top", fontsize=12.5, family="monospace")
fig.text(0.50, 0.33, "\n".join(t2), va="top", fontsize=12.5, family="monospace", color="#8a1710")
out = os.path.join(d.OUT, "v2_revision_proposal.png")
fig.savefig(out, dpi=100, facecolor="white")
print("wrote", out)
