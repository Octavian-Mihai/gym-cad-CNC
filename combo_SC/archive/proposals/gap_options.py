"""Compare finger gaps between the supination handle and the hammer tab.
gap_options.py shot prefix        : two views of the build_noflip.py next to it (along the handle, from above)
gap_options.py draw folder out.png: labelled picture from the shots named 31.6, 40, 45, 50"""
import sys, math
FX, FY, SC, PXW, PXH = 40., -14., 72., 760, 620; K = PXH/2/SC          # view along the handle, x from the handle centre
if sys.argv[1] == "shot":
    from build_noflip import *
    from rend import png
    s = side(1); a = math.radians(SUP_ANG); f = S(cyl(SX+FX, FY, 60, 1, 1e-3)).val().Center(); L = bent()
    ST, AL, HA, BK, PD, SK = (.36,.39,.43), (.80,.81,.83), (.62,.68,.78), (.16,.16,.17), (.1,.1,.11), (.95,.68,.52)
    fist = S(cyl(SX, SY, T+38, GRIP_D+50, 95).cut(cyl(SX, SY, 0, GRIP_D, 300)))
    png([(L.val(),ST,1), (s["sup_grip"].val(),AL,1), (s["ham_grip"].val(),HA,1), (s["ham_head"].val(),BK,1), (fist.val(),SK,.4)],
        sys.argv[2]+"_a.png", [((math.sin(a),0,math.cos(a)),(0,1,0))], (PXW,PXH), scale=SC, focal=f.toTuple())
    col = lambda k: PD if k == "pad" else BK if "head" in k else HA if k == "ham_grip" else AL
    it = [(L,ST,1), (mir(L),ST,1), (hub(),(.72,.6,.28),1)]
    for k, v in side(1).items(): it += [(v,col(k),1), (mir(v),col(k),1)]
    it += [(fist,SK,.45), (mir(fist),SK,.45)]
    png([(v.val(),c,o) for v,c,o in it], sys.argv[2]+"_b.png", [((0,1,0),(-1,0,0))], (PXW,600), scale=162, focal=(37,0,-21))
else:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    OPT = (("31.6","Current",31.6,198,122,"#b03a2e"), ("40","Option A",39.9,207,120,"#2a6fb0"), ("45","Option B (my pick)",44.9,212,119,"#1e7d46"), ("50","Option C",49.9,217,118,"#7a4fa3"))
    X = lambda x: PXW/2+(x-FX)*K; Y = lambda y: PXH/2-(y-FY)*K
    fig, ax = plt.subplots(2, 4, figsize=(26,13), facecolor="white", gridspec_kw=dict(height_ratios=[700,600]))
    for j, (n, t, gap, d, top, c) in enumerate(OPT):
        a = ax[0][j]; a.imshow(plt.imread(f"{sys.argv[2]}/{n}_a.png")); a.axis("off"); a.set_title(t, fontsize=25, fontweight="bold", color=c, pad=10)
        y = 5.5; x0 = math.sqrt(16**2-(10-y)**2); x1 = x0+gap
        for x in (x0, x1): a.plot([X(x)]*2, [Y(y),Y(55)], color=c, lw=1.8, ls="--")
        a.annotate("", (X(x0),Y(53)), (X(x1),Y(53)), arrowprops=dict(arrowstyle="<->", color=c, lw=3))
        a.text(X((x0+x1)/2), Y(56), "%.0f mm" % gap if j else "31.6 mm", ha="center", va="bottom", fontsize=23, fontweight="bold", color=c)
        a.text(X(0), Y(10), "supination\nhandle", ha="center", va="center", fontsize=12)
        a.text(PXW/2, PXH+84, "pad to hammer grip %d mm\nhammer curl up to %d°" % (d, top), ha="center", va="bottom", fontsize=18, color="#222"); a.set_xlim(0,PXW); a.set_ylim(PXH+88,-22)
        b = ax[1][j]; b.imshow(plt.imread(f"{sys.argv[2]}/{n}_b.png")); b.axis("off")
    fig.suptitle("Finger gap options, same scale", fontsize=30, fontweight="bold", y=.985)
    fig.text(.5, .012, "Top row: looking along the supination handle. Bottom row: from above. Skin colour = closed grip (25 mm around the handle, an assumption).", ha="center", fontsize=18, color="#444")
    fig.subplots_adjust(.005, .045, .995, .89, .01, .02); fig.savefig(sys.argv[3], dpi=75)
