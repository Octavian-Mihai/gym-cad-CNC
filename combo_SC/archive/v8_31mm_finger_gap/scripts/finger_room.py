"""Finger space during the supination curl.
finger_room.py shot name.png          : view straight along the supination handle
finger_room.py draw old.png new.png   : labelled before / after picture"""
import sys, os, math
K, FX, FY, SZ = 300/75, 34., -18., (900, 600)
GAPS = (27.6, 31.6)                       # handle to hammer tab, measured on the model
if sys.argv[1] == "shot":
    from build_noflip import *
    from rend import png
    s = side(1); a = math.radians(SUP_ANG); f = S(cyl(SX+FX, FY, 60, 1, 1e-3)).val().Center()
    fist = cyl(SX, SY, T+38, GRIP_D+50, 95).cut(cyl(SX, SY, 0, GRIP_D, 300))
    it = [(bent(), (.36,.39,.43), 1), (s["sup_grip"], (.80,.81,.83), 1), (s["ham_grip"], (.62,.68,.78), 1),
          (s["ham_head"], (.16,.16,.17), 1), (S(fist), (.95,.68,.52), .4)]
    png([(x.val(), c, o) for x, c, o in it], sys.argv[2], [((math.sin(a), 0, math.cos(a)), (0,1,0))], SZ, scale=75, focal=f.toTuple())
else:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(20, 8.2), facecolor="white")
    X = lambda x: 450+(x-FX)*K; Y = lambda y: 300-(y-FY)*K      # x from the supination handle centre
    for a, f, t, c, gap in zip(ax, sys.argv[2:4], ("BEFORE, with 32 mm handles", "NOW: hammer holes 4 mm further out"), ("#b03a2e", "#1e7d46"), GAPS):
        a.imshow(plt.imread(f)); a.axis("off"); a.set_title(t, fontsize=23, fontweight="bold", color=c, pad=12)
        y = 5.5; x0 = math.sqrt(16**2-(10-y)**2); x1 = x0+gap
        for x in (x0, x1): a.plot([X(x)]*2, [Y(y), Y(43)], color=c, lw=1.8, ls="--")
        a.annotate("", (X(x0), Y(40)), (X(x1), Y(40)), arrowprops=dict(arrowstyle="<->", color=c, lw=3))
        a.text(X((x0+x1)/2), Y(44), "%.1f mm open" % gap, ha="center", va="bottom", fontsize=20, fontweight="bold", color=c)
        a.text(450, 640, "%.1f mm spare after 25 mm for fingers" % (gap-25), ha="center", va="bottom", fontsize=19, color="#222")
        a.text(X(0), Y(10), "supination\nhandle", ha="center", va="center", fontsize=13); a.set_xlim(0, 900); a.set_ylim(645, -10)
    fig.suptitle("Finger space during the supination curl, looking along the handle", fontsize=26, fontweight="bold", y=.985)
    fig.text(.5, .015, "Skin colour = space for your fingers around the handle (25 mm, an assumption). Vertical bar = hammer handle.", ha="center", fontsize=16, color="#444")
    fig.subplots_adjust(.005, .06, .995, .86, .01)
    fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "previews", "9_finger_room.png"), dpi=80)
