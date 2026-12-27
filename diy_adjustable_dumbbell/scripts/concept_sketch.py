"""Rough concept sketches of the two selector options (not to scale)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, Wedge, Polygon

fig, (a, b) = plt.subplots(1, 2, figsize=(15, 6.2))
for ax in (a, b):
    ax.set_aspect("equal"); ax.axis("off")

# ---------- A: push-twist selector rod, side view ----------
a.set_title("A  Push-and-twist selector rod (side view, one end)", fontsize=12, loc="left")
a.add_patch(Rectangle((-1, -0.6), 15, 0.6, fc="#bbb", ec="k"))            # cradle base
a.text(13.8, -0.35, "cradle", ha="right", va="center", fontsize=9)
a.add_patch(Rectangle((0, 2.6), 4.5, 1.0, fc="#555", ec="k"))             # grip
a.text(2.25, 3.1, "grip", color="w", ha="center", va="center")
a.add_patch(Rectangle((4.5, 0), 0.5, 6.2, fc="#e07a1f", ec="k"))          # inner hub
a.text(4.75, 6.4, "hub", ha="center", fontsize=9)
a.add_patch(Rectangle((5.0, 2.6), 6.6, 1.0, fc="#888", ec="k", alpha=.5)) # spine
for i in range(6):
    x = 5.0 + i*1.0
    sel = i < 4
    a.add_patch(Rectangle((x, 0 if not sel else 0.0), 0.95, 6.0,
                fc="#2a6fb0" if sel else "#cfd8e3", ec="k"))
a.add_patch(Rectangle((2.6, 1.35), 6.9, 0.3, fc="#d22", ec="k"))          # rod
a.add_patch(Circle((2.6, 1.5), 0.45, fc="#d22", ec="k"))                  # knob
a.annotate("knob: push in N clicks,\ntwist to lock (bayonet)", (2.6, 1.0), (0, -2.2),
           fontsize=9, arrowprops=dict(arrowstyle="->"))
a.annotate("rod pinned through plates 1-4\n= those lift with the handle", (9.3, 1.5), (9.6, 8.4),
           fontsize=9, arrowprops=dict(arrowstyle="->"))
a.annotate("plates 5-6 stay\nin the cradle", (10.5, 5.5), (12.0, 6.4), fontsize=9,
           arrowprops=dict(arrowstyle="->"))
a.annotate("spine drops into the plates'\nU-slots: stops them spinning", (8, 3.1), (0.0, 8.4),
           fontsize=9, arrowprops=dict(arrowstyle="->"))
a.set_xlim(-1, 15); a.set_ylim(-3, 9.5)

# ---------- B: dial cam, end view of one plate ----------
b.set_title("B  Dial + laminated cam (end view of one plate)", fontsize=12, loc="left")
b.add_patch(FancyBboxPatch((-4, -3.5), 8, 7, boxstyle="round,pad=0,rounding_size=1",
            fc="#cfd8e3", ec="k"))
b.add_patch(Rectangle((-0.62, 0.0), 1.24, 3.6, fc="w", ec="k"))           # U-slot
b.add_patch(Circle((0, 0), 1.0, fc="w", ec="k"))                          # pocket
b.add_patch(Wedge((0, 0), 0.95, 25, 155, fc="#2a6fb0", ec="k"))          # cam lug (locked)
b.add_patch(Circle((0, 0), 0.45, fc="#e07a1f", ec="k"))                   # hex shaft
b.text(0, -4.2, "plate k, with its own cam disc on the shared shaft", ha="center", fontsize=9)
b.annotate("lug up, wider than the slot,\nhooks under the lips\n= plate is carried", (0.6, 0.6), (4.6, 1.2), fontsize=9,
           arrowprops=dict(arrowstyle="->"))
b.annotate("dial turned: lug swings to the\nbottom, shaft fits the slot\n= plate stays", (0, -0.8), (4.6, -2.6), fontsize=9,
           arrowprops=dict(arrowstyle="->"))
b.annotate("dial on the end turns the shaft;\neach disc is cut with its lug\nat a different angle",
           (0, 0), (-9.3, 2.0), fontsize=9, arrowprops=dict(arrowstyle="->"))
b.set_xlim(-9.5, 9); b.set_ylim(-5, 4.5)

fig.text(0.5, 0.02, "Rough sketches, not to scale.  Blue = selected plates, orange = handle hardware, red = selector.",
         ha="center", fontsize=9, color="#444")
out = __file__.replace("scripts/concept_sketch.py", "previews/00_concept_options.png")
fig.savefig(out, dpi=130, bbox_inches="tight"); print(out)
