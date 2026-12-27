"""PROPOSAL DRAWING ONLY (no model / DXF changes): handle holes 1 in apart (overlapping into a scalloped slot) with solid links."""
import os, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
import build_dip_arm as d

IN = 25.4
X0, P1 = 61.1, 25.4
R = d.HANDLE_HOLE / 2
skip = lambda k: k % 4 == 3
ks = [k for k in range(25) if not skip(k)]
xs = [X0 + P1 * k for k in ks]
links = [X0 + P1 * k for k in range(25) if skip(k)]
link_sp = [(X0 + P1 * k, d.ARM_ZC) for k in (7, 15, 23)]
sp_all = [(62.0, -45.0)] + link_sp
neck = 2 * math.sqrt(R ** 2 - (P1 / 2) ** 2)
link_w = 2 * P1 - d.HANDLE_HOLE
tooth = 2 * math.degrees(math.atan(math.sqrt(R ** 2 - (P1 / 2) ** 2) / (P1 / 2)))      # wedge angle of the steel tooth between two overlapping circles (approx.)
tooth = 180 - 2 * math.degrees(math.acos((P1 / 2) / R)) if False else 2 * (90 - math.degrees(math.asin((P1 / 2) / R)))

outline = Polygon(d.plate_pts()).buffer(-25).buffer(25).buffer(150).buffer(-150)
holes = [d.pin_hole_geom(x, z) for (x, z) in d.PIN_HOLES] + [Point(x, d.ARM_ZC).buffer(R, 64) for x in xs] + [Point(x, z).buffer(d.BOLT_HOLE / 2, 48) for x, z in sp_all]
plate = outline.difference(unary_union(holes))

def draw_plate(ax, shape, lw=1.8):
    for g in (shape.geoms if hasattr(shape, "geoms") else [shape]):
        ax.add_patch(MPoly(list(g.exterior.coords), closed=True, fc="#e7edf7", ec="#1f3358", lw=lw, zorder=1))
        for r in g.interiors:
            ax.add_patch(MPoly(list(r.coords), closed=True, fc="white", ec="#1f3358", lw=lw * 0.8, zorder=2))

fig = plt.figure(figsize=(21, 13), dpi=100)
ax = fig.add_axes([0.02, 0.52, 0.96, 0.40])
draw_plate(ax, plate)
for xl in links:
    ax.add_patch(Rectangle((xl - link_w / 2, d.ARM_ZC - 25), link_w, 50, fc="#f4a742", ec="none", alpha=0.45, zorder=3))
    ax.text(xl, d.ARM_ZC + 29, "L", ha="center", fontsize=9, color="#b36200", fontweight="bold")
for i, x in enumerate(xs):
    ax.text(x, d.ARM_ZC - 20, str(i + 1), ha="center", fontsize=7.8, color="#1f3358", zorder=6)
for (x, z) in sp_all:
    ax.add_patch(Circle((x, z), d.BOLT_HOLE / 2, fc="white", ec="#a06a00", lw=1.8, zorder=4))
ax.text(62, -62, "S1", ha="center", fontsize=8, color="#a06a00", fontweight="bold")
for (x, z) in link_sp:
    ax.text(x, z - 20, "spacer\nbolt", ha="center", va="top", fontsize=7.5, color="#a06a00")
ax.plot([d.X_FACE, d.X_FACE], [-150, 70], color="#c33", lw=0.9, ls="--"); ax.text(d.X_FACE + 3, 60, "rack face", color="#c33", fontsize=8.5)
ax.annotate("", xy=(xs[0], 66), xytext=(xs[-1], 66), arrowprops=dict(arrowstyle="<->", color="#d0261c", lw=1.4))
ax.text((xs[0] + xs[-1]) / 2, 69, '19 handle holes, 1.000" (25.4 mm) apart:  first to last = 24.0" (609.6 mm)', ha="center", fontsize=11, color="#d0261c", fontweight="bold")
ax.text(750, -10, 'orange = SOLID LINKS (a skipped hole position,\nevery 4th inch, %.1f mm wide); spacer bolts go\nthrough 3 of them instead of the top/bottom strips' % link_w, fontsize=9.5, color="#b36200", va="top", ha="left")
ax.set_xlim(-45, 960); ax.set_ylim(-150, 82); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("PROPOSAL ONLY (no files changed): handle holes 1\" apart in one row, with solid links.   Rest of the plate is as it is now.", fontsize=13.5, loc="left")

# ---------------- zoom on one link and its neighbours
ax2 = fig.add_axes([0.02, 0.07, 0.30, 0.40])
x_l = links[1]                                   # the link at x ~ 238.9
zoom = box(x_l - 62, d.ARM_ZC - 45, x_l + 62, d.ARM_ZC + 45)
shape = plate.intersection(zoom)
draw_plate(ax2, shape, lw=2)
ax2.add_patch(Rectangle((x_l - link_w / 2, d.ARM_ZC - 25), link_w, 50, fc="#f4a742", ec="none", alpha=0.45, zorder=3))
xh = x_l - P1
ax2.add_patch(Circle((xh, d.ARM_ZC), 25.4 / 2, fc="#9bd39b", ec="#2c7a2c", lw=1.6, alpha=0.85, zorder=5))
ax2.text(xh, d.ARM_ZC, "1\" stud", ha="center", va="center", fontsize=9, color="#1b5e1b", zorder=6)
xn = xh + P1 / 2
ax2.annotate("", xy=(xn, d.ARM_ZC - neck / 2), xytext=(xn, d.ARM_ZC + neck / 2), arrowprops=dict(arrowstyle="<->", color="#d0261c", lw=1.3))
ax2.text(xn + 2.5, d.ARM_ZC + 18, "neck %.1f mm:\ntoo narrow for the\nstud, so it stays\nin its hole" % neck, fontsize=8.5, color="#d0261c", ha="left", va="bottom")
ax2.annotate("", xy=(x_l - link_w / 2, d.ARM_ZC - 36), xytext=(x_l + link_w / 2, d.ARM_ZC - 36), arrowprops=dict(arrowstyle="<->", color="#b36200", lw=1.3))
ax2.text(x_l, d.ARM_ZC - 40, "link %.1f mm" % link_w, ha="center", va="top", fontsize=9, color="#b36200")
ax2.text(xn, d.ARM_ZC + 41, "steel tooth ~%.0f deg\n(I would round the tips)" % tooth, ha="center", fontsize=8.5, color="#444")
ax2.set_xlim(x_l - 66, x_l + 62); ax2.set_ylim(d.ARM_ZC - 46, d.ARM_ZC + 54); ax2.set_aspect("equal"); ax2.axis("off")
ax2.set_title("Zoom: two holes + one link", fontsize=11, loc="left")

# ---------------- strength comparison table (from the finite-element comparison)
rows = [("6.9 in", 4.60, 4.12), ("9.9 in", 3.24, 3.00), ("12.9 in", 2.19, 1.84), ("24.9 in (last hole)", 1.09, 1.04)]
ax3 = fig.add_axes([0.35, 0.07, 0.26, 0.40]); ax3.axis("off"); ax3.set_xlim(0, 10); ax3.set_ylim(0, 10)
ax3.text(0, 9.7, "STRENGTH, plate vs rack-wall limit", fontsize=11.5, fontweight="bold", va="top")
ax3.text(0, 8.9, "(plate capacity / rack-wall capacity; above 1.0 = the\nrack wall is the limit, as it is now)", fontsize=9, va="top", color="#333")
ax3.text(0.0, 7.5, "handle position", fontsize=9.5, fontweight="bold"); ax3.text(5.6, 7.5, "now", fontsize=9.5, fontweight="bold"); ax3.text(7.8, 7.5, "proposal", fontsize=9.5, fontweight="bold")
for i, (lab, a, b) in enumerate(rows):
    y = 6.6 - i * 0.95
    ax3.text(0.0, y, lab, fontsize=10); ax3.text(5.6, y, f"{a:.2f}", fontsize=10); ax3.text(7.8, y, f"{b:.2f}", fontsize=10, color=("#b3150c" if b < 1.1 else "#222"))
ax3.text(0, 2.5, "Far end: plate 189 lb vs rack wall 181 lb per handle\n(now 197 vs 181). Spacer holes are masked out in both.\nPlate weight 8.00 lb (now 8.08 lb). Spacer bolts: 4 per arm\n(now 7). Without the links the plate would keep only\nabout 40% of its strength.", fontsize=9.3, va="top", color="#222")

t = ["WHAT THIS GIVES YOU",
     "  - a handle position at EVERY inch: spreads of 1, 2, 3 ... 24 in (19 holes, 1.5 in pitch gave 17 holes)",
     "  - every 4th position is a solid link (hole omitted), so the plate keeps a 'ladder' of steel between its top and bottom strips",
     "  - the 27.0 mm holes overlap at 25.4 mm pitch; the 9.2 mm necks hold the stud in its position (about 0.8 mm of play)",
     "",
     "THINGS I WANT YOU TO KNOW BEFORE I BUILD IT",
     "  1. The links are what carry the strength: do not skip them.  2. The sharp steel teeth between holes are cosmetic; I would round the tips to R1.5.",
     "  3. The handle's 35 mm shoulder sits partly over the neighbouring hole, so it clamps on about two thirds of its ring: still fine when tightened.",
     "  4. These are comparisons from a 2-D finite-element model (checked against beam theory, 2%), not a certified analysis."]
import textwrap
wrapped = []
for line in t:
    if not line.strip():
        wrapped.append(""); continue
    indent = len(line) - len(line.lstrip())
    wrapped += textwrap.wrap(line.strip(), width=74, initial_indent=" " * indent, subsequent_indent=" " * (indent + 4))
fig.text(0.635, 0.465, "\n".join(wrapped), va="top", fontsize=10.2, family="monospace")
out = os.path.join(d.OUT, "scallop_proposal.png")
fig.savefig(out, dpi=100, facecolor="white")
print("wrote", out, "| neck %.1f mm, link %.1f mm, tooth %.0f deg" % (neck, link_w, tooth))
