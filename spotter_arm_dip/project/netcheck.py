import math
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
import build_dip_arm as d
IN, N = 25.4, 4.448

def solid(spacers, logo_cut=None, haunch=None, front=None):
    if haunch: d.X_HAUNCH = float(haunch)
    if front: d.ROOT_FRONT_X = float(front)
    outline = Polygon(d.plate_pts()).buffer(-25).buffer(25).buffer(150).buffer(-150)
    holes = [Point(x, z).buffer(d.PIN_HOLE / 2, 32) for (x, z) in d.PIN_HOLES] + [Point(x, d.ARM_ZC).buffer(d.HANDLE_HOLE / 2, 32) for x in d.HOLE_X] + [Point(x, z).buffer(d.BOLT_HOLE / 2, 32) for (x, z) in spacers]
    s = outline.difference(unary_union(holes))
    if logo_cut is not None:
        s = s.difference(logo_cut)
    return s

def net_Z(s, x):
    inter = s.intersection(LineString([(x, -400), (x, 400)]))
    segs = [(min(c[1] for c in g.coords), max(c[1] for c in g.coords)) for g in (inter.geoms if hasattr(inter, "geoms") else [inter]) if g.length > 0]
    A = sum(b - a for a, b in segs)
    yc = sum((b - a) * (a + b) / 2 for a, b in segs) / A
    I = sum((b - a) ** 3 / 12 + (b - a) * ((a + b) / 2 - yc) ** 2 for a, b in segs)
    return d.T * I / max(max(b for a, b in segs) - yc, yc - min(a for a, b in segs))

def capacities(s):
    a = d.tables()["near/far plate factor"][0]
    wall_allow = 1.8 * 345 * d.PIN_D * d.WALL / 2.0
    xs = np.arange(60, d.X_TIP - 6, 2.0)
    Z = {x: net_Z(s, x) for x in xs}
    rows = []
    for x_h in d.HOLE_X:
        sec = [(((250 / 1.5) * Z[x] / (a * (x_h - x)) / N), x) for x in xs if x < x_h - 8]
        P_plate, xw = min(sec) if sec else (9999, 0)
        rows.append((x_h, P_plate, wall_allow * 101.6 / (a * x_h) / N, xw))
    return rows

if __name__ == "__main__":
    mid = lambda k: 61.1 + 38.1 * k + 19.05
    band = d.BAND_Z
    old = list(d.SPACERS)
    new = [(62.0, -45.0), (mid(3), 32.5), (275.0, -35.0), (mid(11), 32.5), (mid(14), band), (mid(18), band), (842.0, 29.0)]
    print("new spacer positions (x, z):", [(round(x, 1), round(z, 1)) for x, z in new])
    for name, sp, hx in (("current (as built)", old, 340), ("moved spacers, haunch 340", new, 340), ("moved spacers, haunch 300", new, 300)):
        rows = capacities(solid(sp, haunch=hx))
        w = min(range(len(rows)), key=lambda i: rows[i][1] / rows[i][2])
        print(f"{name:28s}: min plate/wall = {min(r[1]/r[2] for r in rows):.2f}; weakest: hole #{w+1} at {(rows[w][0]-d.X_FACE)/IN:.1f} in, plate {rows[w][1]:.0f} lb vs wall {rows[w][2]:.0f} lb, critical section x = {rows[w][3]:.0f} mm")
    d.X_HAUNCH = 340.0
