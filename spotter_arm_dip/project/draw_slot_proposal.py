"""PROPOSAL DRAWING ONLY (no model / DXF changes): slotted end holes in the pin pattern."""
import os, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, FancyArrowPatch
from shapely.geometry import Polygon, LineString, Point
import build_dip_arm as d

IN = 25.4
W_SLOT, L_SLOT = d.SLOT_W, d.SLOT_L              # slot width and overall length (22.2 = 7/8 in standard short slot) -> +/-2.6 mm of travel
travel = (L_SLOT - W_SLOT) / 2
outline = Polygon(d.plate_pts()).buffer(-25).buffer(25).buffer(150).buffer(-150)

def slot_poly(cx, cz, horizontal):
    c2c = L_SLOT - W_SLOT
    a, b = ((cx - c2c / 2, cz), (cx + c2c / 2, cz)) if horizontal else ((cx, cz - c2c / 2), (cx, cz + c2c / 2))
    return LineString([a, b]).buffer(W_SLOT / 2, 48)

fig = plt.figure(figsize=(21, 12.5), dpi=100)
ax = fig.add_axes([0.02, 0.30, 0.62, 0.64])
ax.add_patch(MPoly(list(outline.exterior.coords), closed=True, fc="#e7edf7", ec="#1f3358", lw=2.2, zorder=1))
# neighbours for context
for x in d.HOLE_X[:3]:
    ax.add_patch(Circle((x, d.ARM_ZC), d.HANDLE_HOLE / 2, fc="white", ec="#1f3358", lw=1.0, zorder=2))
ax.add_patch(Circle((d.SPACERS[0][0], d.SPACERS[0][1]), d.BOLT_HOLE / 2, fc="white", ec="#a06a00", lw=1.2, zorder=2))
# rack upright footprint (side view)
ax.add_patch(Rectangle((-d.X_FACE, -300), d.UP, 400, fc="#d9d9de", ec="#888", lw=1, alpha=0.55, zorder=0))
ax.text(0, 20, "rack\nupright", ha="center", fontsize=9, color="#555")

# the five pin holes
round_holes = [(0.0, d.PIN_ZS[1], d.PIN_HOLE, "round 17.0"), (0.0, d.PIN_ZS[2], d.HINGE_HOLE, "round 16.5\n(hinge: stays snug)"), (50.8, d.PIN_ZS[2], d.PIN_HOLE, "round 17.0")]
for x, z, dia, lab in round_holes:
    ax.add_patch(Circle((x, z), dia / 2, fc="white", ec="#1f3358", lw=1.8, zorder=3))
    ax.plot([x - 4, x + 4], [z, z], color="#1f3358", lw=0.6, zorder=4); ax.plot([x, x], [z - 4, z + 4], color="#1f3358", lw=0.6, zorder=4)
for (x, z, horiz) in ((0.0, 0.0, False), (101.6, d.PIN_ZS[2], True)):
    sp = slot_poly(x, z, horiz)
    ax.add_patch(MPoly(list(sp.exterior.coords), closed=True, fc="white", ec="#d0261c", lw=2.8, zorder=3))
    ax.plot([x - 4, x + 4], [z, z], color="#d0261c", lw=0.6, zorder=4); ax.plot([x, x], [z - 4, z + 4], color="#d0261c", lw=0.6, zorder=4)
# a pin sitting 1.3 mm off nominal still fits (rack hole slightly out of pitch)
for (x, z) in ((0.0, 1.3), (101.6 + 1.3, d.PIN_ZS[2])):
    ax.add_patch(Circle((x, z), d.PIN_D / 2, fc="#9bd39b", ec="#2c7a2c", lw=1.6, alpha=0.85, zorder=5))

def dim_v(x, z0, z1, text, dx=-9, color="#222", fs=9.5):
    ax.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", color=color, lw=1.1))
    ax.text(x + dx, (z0 + z1) / 2, text, ha="right", va="center", fontsize=fs, color=color)
def dim_h(x0, x1, z, text, dz=-5, color="#222", fs=9.5):
    ax.annotate("", xy=(x0, z), xytext=(x1, z), arrowprops=dict(arrowstyle="<->", color=color, lw=1.1))
    ax.text((x0 + x1) / 2, z + dz, text, ha="center", va="top", fontsize=fs, color=color)
dim_v(-30, 0, d.PIN_ZS[1], '2.000"\n(50.8 mm)', dx=-4)
dim_v(-30, d.PIN_ZS[1], d.PIN_ZS[2], '2.000"\n(50.8 mm)', dx=-4)
dim_h(0, 50.8, d.PIN_ZS[2] - 24, '2.000"')
dim_h(50.8, 101.6, d.PIN_ZS[2] - 24, '2.000"')
# slot callouts
for (lx, lz, letter) in ((-18, 12, "A"), (101.6, d.PIN_ZS[2] + 19, "B")):
    ax.add_patch(Circle((lx, lz), 6.2, fc="#d0261c", ec="#7a0f0a", lw=1.2, zorder=6))
    ax.text(lx, lz, letter, ha="center", va="center", fontsize=12, color="white", fontweight="bold", zorder=7)
ax.text(40, -118, "hinge hole: round 16.5 (snug)", fontsize=9.5, color="#1f3358", ha="left")
ax.text(-82, -50.8, "middle:\nround 17.0", fontsize=9, color="#1f3358", ha="left", va="center")
ax.text(-82, -118, "green = a 5/8\" pin when the rack hole\nis 1.3 mm out of pitch: it still goes in", fontsize=9.5, color="#2c7a2c", ha="left", va="center")
ax.set_xlim(-84, 156); ax.set_ylim(-132, 30); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("SLOTTED END HOLES (now in the model): 17.0 wide x 22.2 long, +/-2.6 mm along the line of holes.  Red = slotted,  gray = rack upright", fontsize=13.5, loc="left")

# ------------- right panel: how each hole is loaded in each use
ax2 = fig.add_axes([0.66, 0.30, 0.33, 0.64]); ax2.axis("off"); ax2.set_xlim(0, 10); ax2.set_ylim(0, 10)
def mini(ax, cx, cy, horiz, load_dir, title, note):
    sp = LineString([(cx - 0.55, cy), (cx + 0.55, cy)] if horiz else [(cx, cy - 0.55), (cx, cy + 0.55)]).buffer(0.62, 32)
    ax.add_patch(MPoly(list(sp.exterior.coords), closed=True, fc="white", ec="#d0261c", lw=2.2))
    ax.add_patch(Circle((cx, cy), 0.47, fc="#9bd39b", ec="#2c7a2c", lw=1.4))
    dx, dy = load_dir
    ax.add_patch(FancyArrowPatch((cx, cy), (cx + dx * 1.7, cy + dy * 1.7), arrowstyle="-|>", mutation_scale=18, color="#1f3358", lw=2.2))
    ax.text(cx + 2.35, cy + 0.15, title, fontsize=10.5, fontweight="bold", va="center", color="#222")
    ax.text(cx + 2.35, cy - 0.85, note, fontsize=9.2, va="center", color="#333")
mini(ax2, 1.3, 8.7, False, (1, 0), "Rack mode, top pin", "load is sideways (arrow): it bears on the\nslot's straight sides, same as a round hole")
mini(ax2, 1.3, 5.9, True, (0, -1), "Crossmember mode, right-hand pin", "load is vertical (arrow): it bears on the slot's\nstraight top/bottom edges, same as a round hole")
mini(ax2, 1.3, 3.1, False, (1, 0), "Folded + locked, 4 in lock pin", "after folding the slot points down; the sideways\npush is across the slot, on its straight sides")
ax2.text(0.1, 1.3, "The slot only frees movement ALONG the line of holes (where the\nrack's pitch error shows up); across the slot it is as snug as now.", fontsize=9.8, color="#8a1710", va="center")

t1 = ["A = top hole -> VERTICAL slot, 17.0 wide x 22.2 long (+/-2.6 mm along the column).   B = right-hand hole of the bottom row -> HORIZONTAL slot, 17.0 x 22.2 (+/-2.6 mm along the row).",
      "MY ANSWER:  yes, smart, with 3 rules",
      "  1. Slot only the two END holes (the ones farthest from the hinge): that is where a pitch error piles up.",
      "  2. The slot runs ALONG the line of holes (vertical for the column, horizontal for the row), so each hole is as snug as before the other way.",
      "  3. Keep the hinge hole (16.5, round) and the middle / first-new holes (17.0, round) so the arm's position and tilt don't get looser."]
t2 = ["WHAT IT BUYS / WHAT IT COSTS",
      "  absorbs a rack-vs-plate pitch error of up to +/-2.6 mm over 2 in and 4 in (round 17.0 holes: +/-0.56 mm)",
      "  load capacity unchanged: the loaded direction is always across the slot, on straight edges (bearing width = pin dia x plate thickness, as now)",
      "  tip play unchanged: the end pin is still held 17.0 mm wide in the direction that sets the tilt;   plate edge distances unchanged",
      "  slot size: 17.0 x 22.2 mm (7/8 in, the standard short slot); I would not go much longer or the arm can shift on the pins."]
fig.text(0.02, 0.285, "\n".join(t1), va="top", fontsize=12.2, family="monospace")
fig.text(0.02, 0.145, "\n".join(t2), va="top", fontsize=11.6, family="monospace", color="#222")
out = os.path.join(d.OUT, "slot_proposal.png")
fig.savefig(out, dpi=100, facecolor="white")
print("wrote", out)
