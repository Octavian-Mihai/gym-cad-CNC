"""Both-hands wrist flexion/extension yoke, ONE cable point (mm). Concept v1.
One bent A36 0.187in plate: base + 4 flanges (A,D outer end flanges; B,C inner tabs bent up out of windows in the base).
Two Rogue H-5 handles, each bolted between an outer and an inner flange. Cable shackle at the base centre.
Run: python draw_yoke_concept.py -> yoke_v1.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse

T, G, HD, HOLE = 4.75, 127.0, 32.0, 13.5
C = 110.0            # clear gap between the two inner flanges (bolt heads + cable shackle live here)
DEPTH = 60.0         # base / outer flange depth along the forearm
RIM = 10.0           # base rim left along each long edge beside the windows
BASE_Z, TOP_Z = -55.0, 25.0
TAB_L = 84.0         # flat length of an inner tab (window length)
CABLE_HOLE = 13.0

xB = C / 2 + T                   # outer face of inner flanges
xH = xB + G                      # handle outer end / inner face of outer flange
xA = xH + T                      # outer face of outer flanges = half width
hc = xB + G / 2                  # handle centre (forearm axis) x
print(f"overall width {2*xA:.1f}, hand-centre spacing {2*hc:.1f}")

fig, (a, b) = plt.subplots(2, 1, figsize=(15, 11), gridspec_kw={"height_ratios": [1.15, 1]})
blue, dark, gold, skin, red = "#9bb7d4", "#7fa3c7", "#d9a441", "#e8c9a8", "#c0392b"

# ---- 1 FRONT VIEW (from elbows, x-z) ----
a.set_title("1  VIEW ALONG THE FOREARMS (from the elbows)")
a.add_patch(Rectangle((-xA, BASE_Z - T), 2 * xA, T, fc=dark, ec="k"))
for x0 in (-xA, -xB, xB - T + T - T, xH):      # flange A, B, C, D (x of left face)
    pass
for x0 in (-xA, -xB, C / 2, xH):
    a.add_patch(Rectangle((x0, BASE_Z), T, TOP_Z - BASE_Z, fc=blue, ec="k"))
for s in (-1, 1):
    a.add_patch(Rectangle((s * hc - G / 2, -HD / 2), G, HD, fc=gold, ec="k"))
    a.add_patch(Ellipse((s * hc, -2), 100, 70, fc=skin, ec="k", alpha=0.45))
    a.plot(s * hc, 0, "k+", ms=10)
a.add_patch(Circle((0, BASE_Z - T / 2), CABLE_HOLE / 2, fc="w", ec=red))
a.annotate("", (0, BASE_Z - T), (0, BASE_Z - T - 90), arrowprops=dict(arrowstyle="<-", color=red, lw=2.5))
a.text(10, BASE_Z - 80, "ONE cable point: shackle in base centre hole", color=red, fontsize=10)
a.annotate("", (-hc, 52), (hc, 52), arrowprops=dict(arrowstyle="<->", lw=0.8))
a.text(0, 57, f"hand centres {2*hc:.0f}", ha="center", fontsize=9)
a.annotate("", (-C / 2, -22), (C / 2, -22), arrowprops=dict(arrowstyle="<->", lw=0.8))
a.text(0, -18, f"{C:.0f}", ha="center", fontsize=9)
a.annotate("", (-xA, BASE_Z - T - 25), (xA, BASE_Z - T - 25), arrowprops=dict(arrowstyle="<->", lw=0.8))
a.text(-xA + 40, BASE_Z - T - 20, f"{2*xA:.0f} overall", fontsize=9)
for x, t in ((-xA + T / 2, "A"), (-xB + T / 2, "B"), (C / 2 + T / 2, "C"), (xH + T / 2, "D")):
    a.text(x, TOP_Z + 6, t, ha="center", fontsize=10, weight="bold")
a.text(-hc, -50, "H-5 #1", ha="center", fontsize=9); a.text(hc, -50, "H-5 #2", ha="center", fontsize=9)
a.set_xlim(-xA - 30, xA + 30); a.set_ylim(-190, 85); a.set_aspect("equal"); a.axis("off")

# ---- 2 PLAN VIEW (from above, x-y), bends folded ----
b.set_title("2  PLAN VIEW (from above): inner flanges B, C are tabs bent up out of windows in the base")
yy = DEPTH / 2
b.add_patch(Rectangle((-xA, -yy), 2 * xA, DEPTH, fc="#c9d9ea", ec="k"))
for s in (-1, 1):
    wx0, wx1 = (s * (C / 2 + T) , s * (C / 2 + T + TAB_L))
    b.add_patch(Rectangle((min(wx0, wx1), -yy + RIM), TAB_L, DEPTH - 2 * RIM, fc="w", ec="k", ls="--"))   # window
    b.add_patch(Rectangle((s * hc - G / 2, -HD / 2), G, HD, fc=gold, ec="k"))
    b.add_patch(Ellipse((s * hc, 0), 100, 55, fc=skin, ec="none", alpha=0.35))
for x0 in (-xA, xH):
    b.add_patch(Rectangle((x0, -yy), T, DEPTH, fc=blue, ec="k"))                       # A, D (full depth)
for x0 in (-xB, C / 2):
    b.add_patch(Rectangle((x0, -yy + RIM), T, DEPTH - 2 * RIM, fc=blue, ec="k"))       # B, C (tab width)
b.add_patch(Circle((0, 0), CABLE_HOLE / 2, fc="w", ec=red))
b.annotate("forearms", (-hc, -130), (-hc, -50), arrowprops=dict(arrowstyle="<-"), ha="center", fontsize=10)
b.annotate("", (hc, -130), (hc, -50), arrowprops=dict(arrowstyle="<-"))
b.annotate("", (xA + 25, -yy), (xA + 25, yy), arrowprops=dict(arrowstyle="<->", lw=0.8))
b.text(xA + 32, 0, f"{DEPTH:.0f}", fontsize=9)
b.annotate("window (dashed) lets the tab be\nbent up; also frees finger room", (-(C / 2 + 40), yy - RIM / 2), (-(C / 2 + 150), 85),
           arrowprops=dict(arrowstyle="->"), fontsize=9)
b.annotate(f"rim {RIM:.0f} keeps outer\nbase strips attached", (-xA + 20, -yy + 3), (-xA + 10, -95), arrowprops=dict(arrowstyle="->"), fontsize=9)
b.text(0, 40, "cable hole", ha="center", color=red, fontsize=9)
b.set_xlim(-xA - 30, xA + 70); b.set_ylim(-140, 110); b.set_aspect("equal"); b.axis("off")

fig.suptitle("Both-hands wrist flexion/extension yoke - concept v1 (one bent A36 0.187in plate, 2 x Rogue H-5, one cable point)", fontsize=12)
plt.tight_layout()
plt.savefig("yoke_v1.png", dpi=100)
