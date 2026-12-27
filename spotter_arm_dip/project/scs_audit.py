"""
Check a flat-pattern DXF against SendCutSend's published bending specs for HRP&O mild steel.
Usage:  python scs_audit.py plate.dxf [0.187|0.250]

Specs (SendCutSend Bending Calculator, mild steel):
  0.187": K 0.36 | BD@90 0.3225" | radius 0.125" | die 0.984" | min flange 0.781" | relief depth 0.332"
  0.250": K 0.36 | BD@90 0.4215" | radius 0.150" | die 1.575" | min flange 1.361" | relief depth 0.420"
  max flat part 30" x 44" | max bend length 16"+ | cut features >= 1/2 die width from every bend centerline
  for 0.187" and 0.250" the ENTIRE bend length must meet the minimum flange length on both sides
"""
import sys
import math
import ezdxf
from ezdxf import path as ezpath
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union

MM = 25.4
PRESETS = {
    "0.187": dict(t=0.187 * MM, K=0.36, BD=0.3225 * MM, R=0.125 * MM, die=0.984 * MM, min_flange=0.781 * MM, relief=0.332 * MM),
    "0.250": dict(t=0.250 * MM, K=0.36, BD=0.4215 * MM, R=0.150 * MM, die=1.575 * MM, min_flange=1.361 * MM, relief=0.420 * MM),
}


def load(dxf):
    doc = ezdxf.readfile(dxf)
    outline, circles, bends = [], [], []
    for e in doc.modelspace():
        lt = (e.dxf.linetype or "").upper()
        layer = (e.dxf.layer or "").upper()
        if e.dxftype() == "CIRCLE":
            circles.append(Point(e.dxf.center.x, e.dxf.center.y).buffer(e.dxf.radius, 64))
        elif e.dxftype() in ("LINE", "ARC"):
            if e.dxftype() == "LINE" and (layer == "BEND" or "DASH" in lt):
                bends.append(((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)))
            else:
                pts = [(round(v.x, 2), round(v.y, 2)) for v in ezpath.make_path(e).flattening(0.02)]
                outline.append(LineString(pts))
    ring = unary_union([l.buffer(0.05) for l in outline])
    if ring.geom_type == "MultiPolygon":
        ring = max(ring.geoms, key=lambda p: p.area)
    outer = Polygon(ring.exterior).buffer(-0.05)
    return outer, circles, bends


def main(dxf, thickness="0.187"):
    S = PRESETS[thickness]
    outer, circles, bends = load(dxf)
    holes = unary_union(circles)
    part = outer.difference(holes)
    minx, miny, maxx, maxy = outer.bounds
    ok = lambda b: "OK  " if b else "FAIL"
    fails = 0

    def rep(cond, msg):
        nonlocal fails
        fails += (not cond)
        print(f"  {ok(cond)} {msg}")

    BA = math.pi / 2 * (S["R"] + S["K"] * S["t"])
    BDc = 2 * (S["R"] + S["t"]) - BA
    print(f"material {thickness}\" | cross-check: BD = 2*OSSB - BA = {BDc:.3f} mm vs SendCutSend table {S['BD']:.3f} mm")
    print(f"file: {dxf}")
    W, H = maxx - minx, maxy - miny
    print(f"flat blank {max(W,H)/MM:.2f} x {min(W,H)/MM:.2f} in  (limit 30 x 44)")
    rep(max(W, H) <= 44 * MM and min(W, H) <= 30 * MM, "fits the 30 x 44 in maximum flat size")
    print(f"bend lines found: {len(bends)}")

    print("\nholes vs bend centerlines (need >= 1/2 die = %.1f mm from the line to the hole edge):" % (S['die'] / 2))
    for bi, (p, q) in enumerate(bends):
        seg = LineString([p, q])
        worst = None
        for c in circles:
            r = (c.bounds[2] - c.bounds[0]) / 2
            d0 = seg.distance(c.centroid) - r
            if worst is None or d0 < worst[0]:
                worst = (d0, c.centroid.x, c.centroid.y, 2 * r)
        if worst:
            rep(worst[0] >= S['die'] / 2, f"bend {bi+1}: closest hole d={worst[3]:.1f} at ({worst[1]:.0f},{worst[2]:.0f}) is {worst[0]:.1f} mm from the line")

    print("\nflange length each side of each bend, across the whole bend length (need >= %.1f mm):" % S['min_flange'])
    for bi, (p, q) in enumerate(bends):
        seg = LineString([p, q])
        L = seg.length
        dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        nx, ny = -dy, dx
        for label, geom in (("edges only", outer), ("incl. holes", part)):
            a, b = [], []
            n = max(int(L) - 5, 2)
            for i in range(n + 1):
                t = 3 + (L - 6) * i / n
                px, py = p[0] + dx * t, p[1] + dy * t
                ray = LineString([(px - nx * 400, py - ny * 400), (px + nx * 400, py + ny * 400)])
                inter = geom.intersection(ray)
                segs = [inter] if inter.geom_type == "LineString" else list(getattr(inter, "geoms", []))
                for g in segs:
                    if g.is_empty:
                        continue
                    c0, c1 = g.coords[0], g.coords[-1]
                    t0 = (c0[0] - px) * nx + (c0[1] - py) * ny
                    t1 = (c1[0] - px) * nx + (c1[1] - py) * ny
                    lo, hi = sorted([t0, t1])
                    if lo - 1e-6 <= 0 <= hi + 1e-6:
                        a.append(hi); b.append(-lo)
            sa, sb = (min(a) if a else 0), (min(b) if b else 0)
            good = sa >= S['min_flange'] and sb >= S['min_flange']
            if label == "edges only":
                rep(good, f"bend {bi+1} ({label}): shortest flange {sa:.1f} mm one side / {sb:.1f} mm the other (line length {L:.0f} mm)")
            else:   # conservative reading (a hole counted as a cut edge): informational, the published rule is the 1/2-die feature distance above
                print(f"  note {'ok  ' if good else 'tight'} bend {bi+1} ({label}): {sa:.1f} / {sb:.1f} mm")

    print(f"\nresult: {'ALL CHECKS PASS' if fails == 0 else str(fails) + ' CHECK(S) FAIL'}")
    return fails


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "0.187")
