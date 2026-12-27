"""Trace the LEFT-hand logo (black shapes) from the uploaded PNG into laser-cut polygons, with bridges so enclosed islands don't fall out."""
import math
import numpy as np
import cv2
from PIL import Image
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

import os as _os
LOGO_PNG = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "logo_source.png")
LOGO_X_MAX_PX = 830          # everything right of this is the empty background box, not the logo


def logo_mask():
    a = np.array(Image.open(LOGO_PNG).convert("RGBA"))
    dark = (a[..., :3].mean(axis=2) < 80) & (a[..., 3] > 128)
    dark[:, LOGO_X_MAX_PX:] = False
    return dark


def traced_polygons():
    """Pixel-space polygons (with holes) of the black shapes."""
    m = logo_mask().astype(np.uint8)
    cnts, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    hier = hier[0]
    polys = []
    for i, c in enumerate(cnts):
        if hier[i][3] != -1:
            continue                                   # a hole: handled with its parent
        outer = c[:, 0, :].astype(float)
        holes = [cnts[j][:, 0, :].astype(float) for j in range(len(cnts)) if hier[j][3] == i and len(cnts[j]) > 8]
        polys.append(Polygon(outer, holes).buffer(0))
    return [p for p in polys if p.area > 200]


def to_mm(polys, height_mm):
    """Scale to the requested height, y up, centred on the logo's bounding box."""
    allp = unary_union(polys)
    x0, y0, x1, y1 = allp.bounds
    ppm = (y1 - y0) / height_mm
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    out = []
    for p in polys:
        q = affinity.translate(p, -cx, -cy)
        q = affinity.scale(q, 1 / ppm, -1 / ppm, origin=(0, 0))
        out.append(q.simplify(0.04))
    return out, ((x1 - x0) / ppm, height_mm)


def bridge_islands(polys, bridge_w=3.0):
    """For each enclosed island (hole) cut a bridge through the black wall to the outside so the island stays attached."""
    result, report = [], []
    for p in polys:
        for ring in p.interiors:
            isl = Polygon(ring)
            c = isl.centroid
            best = None
            for ang in (0, 180, 90, 270, 45, 135, 225, 315):
                dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                ray = LineString([(c.x, c.y), (c.x + dx * 400, c.y + dy * 400)])
                inter = ray.intersection(p)
                # first black stretch after leaving the island
                pieces = [g for g in (inter.geoms if hasattr(inter, "geoms") else [inter]) if g.length > 1e-6]
                pieces.sort(key=lambda g: ray.project(g.centroid))
                if not pieces:
                    continue
                first = pieces[0]
                end_pt = first.coords[-1] if ray.project(Polygon(first.buffer(0.01)).centroid if False else first.centroid) >= 0 else first.coords[0]
                # does the stretch end outside the whole shape (not at another hole)?
                far = ray.interpolate(ray.project(first.centroid) + first.length / 2 + 0.3)
                outside_of_everything = not any(Polygon(q.exterior).buffer(0.05).contains(far) for q in polys)
                if outside_of_everything and (best is None or first.length < best[1]):
                    reach_here = max(ray.project(Point(q)) for q in first.coords)
                    best = (ang, first.length, c, dx, dy, reach_here)
            if best is None:
                report.append("NO bridge direction found for an island")
                continue
            ang, L, c, dx, dy, best_reach = best
            start = (c.x, c.y)
            reach = best_reach + 0.6                                                                                  # from the island centre to just past the outside edge of the wall
            strip = LineString([start, (c.x + dx * reach, c.y + dy * reach)]).buffer(bridge_w / 2, cap_style=2)
            result.append(strip)
            report.append(f"island at ({c.x:5.1f},{c.y:5.1f}) mm: bridge to the {ang:3d} deg direction through {L:.1f} mm of cut wall")
    cut = unary_union(polys)
    for s in result:
        cut = cut.difference(s)
    parts = list(cut.geoms) if isinstance(cut, MultiPolygon) else [cut]
    return [g for g in parts if g.area > 0.2], report


def make_cuttable(polys, grow=0.45, min_w=2.4, bridge_w=3.5):
    """Make the traced logo laser-cuttable in 1/4 in steel: thicken thin walls, remove/round anything narrower than min_w
    (SendCutSend: cut features and bridges >= ~50% of the material thickness), bridge the islands."""
    black = unary_union(polys).buffer(grow, join_style=1)
    black = black.buffer(-min_w / 2, join_style=1).buffer(min_w / 2, join_style=1)        # opening: nothing narrower than min_w stays
    black = black.buffer(min_w / 2, join_style=1).buffer(-min_w / 2, join_style=1)        # closing: material strips / wedge tips narrower than min_w are filled in
    black = black.buffer(-min_w / 2, join_style=1).buffer(min_w / 2, join_style=1)        # opening again (closing can leave tiny nicks)
    parts = list(black.geoms) if isinstance(black, MultiPolygon) else [black]
    parts = [p.simplify(0.04) for p in parts if p.area > 4]
    cut, rep = bridge_islands(parts, bridge_w)
    return cut, rep, black


def ligament_report(black, min_w=3.2):
    """Material strips between neighbouring cut shapes that are narrower than min_w."""
    env = black.convex_hull.buffer(3.0)
    mat = env.difference(black)
    opened = mat.buffer(-min_w / 2, join_style=1).buffer(min_w / 2, join_style=1)
    narrow = mat.difference(opened.buffer(0.05))
    pieces = list(narrow.geoms) if hasattr(narrow, "geoms") else [narrow]
    return [(round(g.centroid.x, 1), round(g.centroid.y, 1), round(g.area, 1)) for g in pieces if g.area > 1.5 and env.buffer(-1.5).contains(g.centroid)]


def thin_feature_report(polys):
    black = unary_union(polys)
    out = []
    for r in (0.5, 0.75, 1.0):
        opened = black.buffer(-r).buffer(r)
        lost = black.area - opened.area
        out.append((2 * r, lost, 100 * lost / black.area))
    return out


if __name__ == "__main__" and False:
    raw = traced_polygons()
    print("black shapes traced:", len(raw), "| enclosed islands:", sum(len(p.interiors) for p in raw))
    for H in (40, 50, 56, 60, 70):
        mm, (w, h) = to_mm(raw, H)
        brid, rep = bridge_islands(mm)
        print(f"\nlogo {w:.1f} x {h:.0f} mm; features thinner than:")
        for width, lost, pct in thin_feature_report(mm):
            print(f"   {width:.1f} mm wide: {lost:6.1f} mm2 of the cut shape ({pct:4.1f}%)")
        if H == 56:
            print("   " + "\n   ".join(rep))


def preview(path, H=100):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    raw = traced_polygons()
    mm, (w, h) = to_mm(raw, H)
    cut, rep, black = make_cuttable(mm)
    sheet = box(-60, -60, 60, 60)
    steel = sheet.difference(unary_union(cut))
    floating = [g for g in (steel.geoms if hasattr(steel, "geoms") else [steel]) if g.area > 1] 
    n_floating = len(floating) - 1          # the plate itself is one piece; anything beyond that is a floating island
    print("pieces of steel left floating (would fall out of the plate): %d" % n_floating)
    dists = sorted((round(a.distance(b), 1), i, j) for i, a in enumerate(cut) for j, b in enumerate(cut) if i < j)
    print("cut shapes: %d | gaps (steel strips) between neighbouring cut shapes, mm: %s" % (len(cut), [x[0] for x in dists]))
    fig, axs = plt.subplots(1, 2, figsize=(11, 6.2), dpi=100)
    for ax, shapes, title in ((axs[0], mm, "your logo (traced, left part only)"), (axs[1], cut, f"as it will be laser cut: {len(cut)} cut shapes, bridges 3.5 mm")):
        for g in shapes:
            ax.add_patch(MP(list(g.exterior.coords), closed=True, fc="black", ec="black"))
            for r in g.interiors:
                ax.add_patch(MP(list(r.coords), closed=True, fc="white", ec="white"))
        ax.set_xlim(-62, 62); ax.set_ylim(-58, 58); ax.set_aspect("equal"); ax.set_title(title, fontsize=11)
        ax.set_facecolor("#cfe0f6")
    axs[1].text(0, -56, "blue = steel that stays, black = cut away (through the plate)", ha="center", fontsize=9)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    return cut, rep, black

if __name__ == "__main__":
    cut, rep, black = preview("/mnt/user-data/outputs/dip_arm/logo_cut_preview.png")
    print("\n".join(rep))
