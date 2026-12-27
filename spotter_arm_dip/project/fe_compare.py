import time, math
import numpy as np
import build_dip_arm as d
import fe_arm as fe
IN = 25.4
X0, P1 = 61.1, 25.4

def one_inch(skip):
    ks = [k for k in range(25) if not skip(k)]
    return [X0 + P1 * k for k in ks]

A = (275.0, -35.0); S4 = (d.X_TIP - 21.6, 29.0)
designs = {}
designs["D0 current: 17 holes, 1.5 in apart, no slot"] = ([61.1 + 38.1 * k for k in range(17)], list(d.SPACERS))
for name, skip in (("D1 1 in apart, link every 4th (3 holes, link)", lambda k: k % 4 == 3),
                   ("D2 1 in apart, link every 5th (4 holes, link)", lambda k: k % 5 == 2),
                   ("D3 1 in apart, link every 3rd (2 holes, link)", lambda k: k % 3 == 2),
                   ("D4 1 in apart, NO links (one scalloped slot)", lambda k: False)):
    xs = one_inch(skip)
    skipped = [X0 + P1 * k for k in range(25) if skip(k)]
    link_sp = [(x, d.ARM_ZC) for x in skipped if x > 200][::2]            # a spacer bolt through every other link
    designs[name] = (xs, [A, S4] + link_sp)

def nearest(xs, target):
    return min(xs, key=lambda x: abs(x - target))

res = {}
print("peak stress per 1000 N of plate load, with the spacer holes masked out (they are the same hot spot in every design):")
print(f"{'design':50s} {'holes':>5s}   far-hole load: max stress (MPa per 1000 N)   mid load")
for name, (xs, sp_pts) in designs.items():
    t0 = time.time()
    dom = fe.plate_domain(xs, sp_pts)
    out = []
    for target in (670.7, 400.0):
        lx = nearest(xs, target)
        v, loc, _ = fe.solve(dom, lx, exclude=[(x, z, d.BOLT_HOLE / 2 + 9) for x, z in sp_pts])
        out.append((v, loc, lx))
    res[name] = out
    print(f"{name:50s} {len(xs):5d}   {out[0][0]:7.1f} at ({out[0][1][0]:.0f},{out[0][1][1]:.0f})   {out[1][0]:7.1f} at ({out[1][1][0]:.0f},{out[1][1][1]:.0f})   [{time.time()-t0:.0f}s]")
base = res["D0 current: 17 holes, 1.5 in apart, no slot"]
print("\nrelative strength vs the current design (higher = stronger; stress per newton is compared at the same load position):")
for name, out in res.items():
    print(f"  {name:50s} far hole: {base[0][0]/out[0][0]*100:5.0f}%   mid: {base[1][0]/out[1][0]*100:5.0f}%")
