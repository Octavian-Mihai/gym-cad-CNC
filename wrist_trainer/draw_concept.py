"""Concept drawing v1 for the supination/pronation cable attachment (all mm).
Frame: x = handle axis (left-right), y = forearm axis (+y toward fingers), z = up.
Run: python draw_concept.py  -> concept_v1.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

T = 4.75          # A36 0.187 in
GAP = 127.0       # clear gap between flanges = H-5 length (5 in)
HD = 32.0         # H-5 diameter
HOLE = 13.5       # 1/2-13 bolt clearance (same as flat_dual_tab)
Y_OPEN = -45.0    # open end of flanges (forearm side)
Y_WEB = 80.0      # inner face of web (finger side)
FH = 70.0         # flange / web height
EXT = 160.0      # web extension beyond the right flange
SHELF = 50.0      # shelf depth (bent away from hand)
ARMS = [120.0, 160.0, 200.0]  # candidate lever arms (cable hole to forearm axis)
HOLE_D = 13.0     # shackle hole in shelf

xl = -GAP / 2 - T
xr = GAP / 2 + T
x_end = xr + EXT

fig, (a, b) = plt.subplots(1, 2, figsize=(17, 7.5))
col_pl, col_h, col_c = "#9bb7d4", "#d9a441", "#c0392b"


def dim(ax, p, q, txt, off=0, horiz=True):
    if horiz:
        ax.annotate("", p, q, arrowprops=dict(arrowstyle="<->", lw=0.8))
        ax.text((p[0] + q[0]) / 2, p[1] + off, txt, ha="center", va="bottom", fontsize=9)
    else:
        ax.annotate("", p, q, arrowprops=dict(arrowstyle="<->", lw=0.8))
        ax.text(p[0] + off, (p[1] + q[1]) / 2, txt, ha="left", va="center", fontsize=9)


# ---- TOP VIEW (looking down, x-y) ----
a.set_title("1  TOP VIEW (looking down; forearm comes in from the bottom)")
a.add_patch(Rectangle((xl, Y_OPEN), T, Y_WEB - Y_OPEN, fc=col_pl, ec="k"))           # left flange
a.add_patch(Rectangle((GAP / 2, Y_OPEN), T, Y_WEB - Y_OPEN, fc=col_pl, ec="k"))      # right flange
a.add_patch(Rectangle((xl, Y_WEB), x_end - xl, T, fc=col_pl, ec="k"))                # web
a.add_patch(Rectangle((xl, Y_WEB + T), x_end - xl, SHELF, fc="#c9d9ea", ec="k"))     # shelf (below web, seen from top)
a.add_patch(Rectangle((-GAP / 2, -HD / 2), GAP, HD, fc=col_h, ec="k"))               # H-5
for L in ARMS:
    a.add_patch(Circle((L, Y_WEB + T + SHELF / 2), HOLE_D / 2, fc="w", ec=col_c))
    a.text(L, Y_WEB + T + SHELF + 6, f"{L:.0f}", ha="center", color=col_c, fontsize=9)
a.text(0, 0, "H-5 handle\n127 x 32", ha="center", va="center", fontsize=9)
a.annotate("", (-40, -55), (-40, -100), arrowprops=dict(arrowstyle="->"))
a.text(-40, -108, "forearm", ha="center", fontsize=10)
a.plot([0, 0], [-100, 150], "k-.", lw=0.6)
a.text(4, 140, "forearm axis", fontsize=8)
dim(a, (-GAP / 2, -62), (GAP / 2, -62), f"{GAP:.0f} gap", off=2)
dim(a, (0, 150), (ARMS[1], 150), f"lever arm {ARMS[1]:.0f}", off=3)
a.text(x_end + 5, Y_WEB + T + SHELF / 2, "shelf (bent 90°\naway from hand)\nholes at 120/160/200", fontsize=8, va="center")
a.text(xr + 12, Y_WEB - 25, "web", fontsize=9)
a.text(xl - 5, 20, "flange\n(bent 90°)\n1/2\" hole\nat handle axis", ha="right", fontsize=8)
a.set_xlim(-130, 340); a.set_ylim(-110, 165); a.set_aspect("equal"); a.axis("off")

# ---- FRONT VIEW (from the elbow, x-z) ----
b.set_title("2  VIEW ALONG FOREARM (from elbow, handle level) - cable pulls DOWN on the shelf")
b.add_patch(Rectangle((xl, -FH / 2), T, FH, fc=col_pl, ec="k"))
b.add_patch(Rectangle((GAP / 2, -FH / 2), T, FH, fc=col_pl, ec="k"))
b.add_patch(Rectangle((-GAP / 2, -HD / 2), GAP, HD, fc=col_h, ec="k", alpha=0.9))
b.add_patch(Rectangle((xl, -FH / 2 - T), x_end - xl, T, fc="#c9d9ea", ec="k"))        # shelf edge-on
b.add_patch(Rectangle((xr, -FH / 2), x_end - xr, FH, fc="none", ec="k", ls="--", lw=0.6))  # web extension behind
b.plot([0], [0], "k+", ms=12)
b.text(0, 0, "  forearm axis", fontsize=8, va="bottom")
L = ARMS[1]
b.annotate("", (L, -FH / 2 - T), (L, -FH / 2 - T - 70), arrowprops=dict(arrowstyle="<-", color=col_c, lw=2))
b.text(L + 6, -FH / 2 - 60, "cable (shackle in shelf hole)", color=col_c, fontsize=9)
dim(b, (0, 55), (L, 55), f"lever arm {L:.0f}", off=3)
dim(b, (xr + 8, -FH / 2), (xr + 8, FH / 2), f"{FH:.0f}", off=3, horiz=False)
b.text(xl, FH / 2 + 12, "left flange", fontsize=8); b.text(GAP / 2, FH / 2 + 12, "right flange", fontsize=8)
b.annotate("supinate / pronate\nrotates the whole part\nabout this axis", (0, 0), (-120, -70),
           arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0.3"), fontsize=9)
b.set_xlim(-140, 340); b.set_ylim(-150, 90); b.set_aspect("equal"); b.axis("off")

fig.suptitle("Wrist trainer cable attachment - concept v1 (A36 0.187in bent plate, 2 x Rogue H-5 handle bolted between flanges)", fontsize=12)
plt.tight_layout()
plt.savefig("concept_v1.png", dpi=110)
