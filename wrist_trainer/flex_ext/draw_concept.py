"""Concept v1: wrist flexion/extension cable attachment (mm).
One bent A36 0.187in U-channel (base + 2 flanges) holding a Rogue H-5 handle; cable shackle under the base.
Frame: x = handle axis, y = forearm axis (+ toward fingers), z = up. Run: python draw_concept.py -> concept_v1.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse

T, GAP, HD, HOLE = 4.75, 127.0, 32.0, 13.5
DEPTH = 50.0        # flange / base depth along forearm
BASE_Z = -55.0      # base top face below handle axis (finger clearance)
TOP_Z = 25.0        # flange top above handle axis
CABLE_HOLE = 13.0
W = GAP + 2 * T

fig, (a, b) = plt.subplots(1, 2, figsize=(17, 7.5), gridspec_kw={"width_ratios": [1.25, 1]})
blue, gold, skin, red = "#9bb7d4", "#d9a441", "#e8c9a8", "#c0392b"

# ---- 1 SIDE VIEW (y-z), palm-up wrist curl over a bench pad ----
a.set_title("1  SIDE VIEW (forearm supported on pad, hand hangs off the end)")
a.add_patch(Rectangle((-420, -95), 360, 55, fc="#bdbdbd", ec="k"))            # pad / bench
a.text(-240, -70, "bench / preacher pad (not part of order)", ha="center", fontsize=9)
a.add_patch(Rectangle((-330, -40), 270, 70, fc=skin, ec="k", alpha=0.8))     # forearm
a.add_patch(Ellipse((-15, -2), 120, 62, fc=skin, ec="k", alpha=0.6))         # hand
a.add_patch(Rectangle((-DEPTH / 2, BASE_Z - T), DEPTH, TOP_Z - BASE_Z + T, fc=blue, ec="k", alpha=0.9))  # flange (near)
a.add_patch(Circle((0, 0), HD / 2, fc=gold, ec="k"))                          # handle end-on
a.add_patch(Circle((0, 0), HOLE / 2, fc="w", ec="k", lw=0.5))
a.plot([-DEPTH / 2, DEPTH / 2], [BASE_Z - T / 2] * 2, "k-", lw=0)
a.annotate("", (0, BASE_Z - T), (0, BASE_Z - T - 110), arrowprops=dict(arrowstyle="<-", color=red, lw=2.5))
a.text(8, BASE_Z - 95, "cable (shackle in base hole)\npulls straight down", color=red, fontsize=9)
a.annotate("flexion: curl palm up\nextension: flip hand palm down,\nsame part, same pull", (-10, 30), (-170, 120),
           arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.3"), fontsize=9)
a.annotate("", (DEPTH / 2 + 18, BASE_Z - T), (DEPTH / 2 + 18, TOP_Z), arrowprops=dict(arrowstyle="<->", lw=0.8))
a.text(DEPTH / 2 + 24, -20, f"{TOP_Z - BASE_Z + T:.1f}", fontsize=9)
a.annotate("", (-DEPTH / 2, 55), (DEPTH / 2, 55), arrowprops=dict(arrowstyle="<->", lw=0.8))
a.text(0, 60, f"{DEPTH:.0f}", ha="center", fontsize=9)
a.set_xlim(-430, 120); a.set_ylim(-230, 170); a.set_aspect("equal"); a.axis("off")

# ---- 2 FRONT VIEW (x-z), looking along the forearm ----
b.set_title("2  VIEW ALONG FOREARM (from elbow) - U-channel")
b.add_patch(Rectangle((-W / 2, BASE_Z - T), W, T, fc="#7fa3c7", ec="k"))                 # base
b.add_patch(Rectangle((-W / 2, BASE_Z), T, TOP_Z - BASE_Z, fc=blue, ec="k"))              # flange L
b.add_patch(Rectangle((GAP / 2, BASE_Z), T, TOP_Z - BASE_Z, fc=blue, ec="k"))             # flange R
b.add_patch(Rectangle((-GAP / 2, -HD / 2), GAP, HD, fc=gold, ec="k"))                     # H-5
b.add_patch(Rectangle((-GAP / 2, BASE_Z), GAP, 0.01, fc="k"))
b.plot([-W / 2 - 15, W / 2 + 15], [0, 0], "k-.", lw=0.5)
b.text(0, 0, "H-5  127 x 32", ha="center", va="center", fontsize=9)
b.add_patch(Circle((0, BASE_Z - T / 2), CABLE_HOLE / 2, fc="w", ec=red))
b.annotate("", (0, BASE_Z - T), (0, BASE_Z - T - 90), arrowprops=dict(arrowstyle="<-", color=red, lw=2.5))
b.text(8, BASE_Z - 80, f"{CABLE_HOLE:.0f} mm hole, centred", color=red, fontsize=9)
b.annotate("", (-GAP / 2, 45), (GAP / 2, 45), arrowprops=dict(arrowstyle="<->", lw=0.8))
b.text(0, 50, f"{GAP:.0f} gap", ha="center", fontsize=9)
b.text(-W / 2 - 8, BASE_Z / 2, "flange\n(bent 90°)\n1/2\" hole\nat handle axis", ha="right", va="center", fontsize=8)
b.set_xlim(-130, 130); b.set_ylim(-230, 90); b.set_aspect("equal"); b.axis("off")

fig.suptitle("Wrist flexion/extension attachment - concept v1 (one bent A36 0.187in U-channel + Rogue H-5)", fontsize=12)
plt.tight_layout()
plt.savefig("concept_v1.png", dpi=110)
