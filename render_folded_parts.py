"""Fold the flat DXFs of the TTT bar and the close-grip handle and render them in 3D with grips.
Run: multifly_rack/.venv/bin/python render_folded_parts.py   (needs ezdxf, shapely, vtk, numpy)
Units mm. The flat drawing is the bottom face (z = 0), the plate thickness goes up. Grips are plain cylinders the size of a Rogue H-5."""
import math
import os

import ezdxf
import numpy as np
import vtk
from ezdxf import path as ezpath
from ezdxf.math.triangulation import mapbox_earcut_2d
from shapely.geometry import MultiPolygon, Point, Polygon, box

HERE = os.path.dirname(os.path.abspath(__file__))
SLICES = 14  # facets per bend
GRIP_L, GRIP_D = 127.0, 32.0  # Rogue H-5, 1/2-13 thread
HEAD_AF, HEAD_H = 19.05, 8.0  # 1/2 in hex bolt head
STEEL, GRIP, BOLT = (0.36, 0.53, 0.74), (0.80, 0.81, 0.83), (0.25, 0.26, 0.29)


def load_flat(name):
    """cut outline with its holes, as one shapely polygon"""
    rings = []
    for e in ezdxf.readfile(os.path.join(HERE, name)).modelspace():
        if e.dxf.layer == "CUT":
            rings.append(Polygon([(p.x, p.y) for p in ezpath.make_path(e).flattening(0.02)]))
    rings.sort(key=lambda r: -r.area)
    out = rings[0]
    for r in rings[1:]:
        out = out.difference(r)
    return out


class Chain:
    """Bends met one after the other going outward from the flat centre.
    p, u: a point on the first bend line and the outward direction in the flat plane.
    bends: (distance of the bend line from p along u, angle in deg, +1 up / -1 down). mask: area it may act on."""

    def __init__(self, p, u, bends, mask, t, ri, k):
        self.p, self.u = np.array(p, float), np.array(u, float) / np.linalg.norm(u)
        self.mask, self.segs, self.cuts = mask, [], []
        for s, deg, sg in bends:
            th = math.radians(deg)
            ba = th * (ri + k * t)  # bend allowance
            rb = ri + t if sg > 0 else ri  # radius of the bottom face
            self.segs.append((s - ba / 2, s + ba / 2, sg * th, rb))
            self.cuts += list(np.linspace(s - ba / 2, s + ba / 2, SLICES + 1))
        self.start = self.segs[0][0]

    def band(self, s0, s1):
        n = np.array([-self.u[1], self.u[0]])
        return Polygon([self.p + self.u * s + n * w for s, w in ((s0, -500), (s1, -500), (s1, 500), (s0, 500))])

    def fold(self, xy, z):
        d = np.array(xy) - self.p
        s = d @ self.u
        lateral = d - s * self.u
        b, h, phi, at = self.start, 0.0, 0.0, self.start
        for s0, s1, th, rb in self.segs:
            if s > s0:
                b, h, at = b + (s0 - at) * math.cos(phi), h + (s0 - at) * math.sin(phi), s0
                f = min(1.0, (s - s0) / (s1 - s0))
                sg, p2 = math.copysign(1, th), phi + f * th
                b += sg * rb * (math.sin(p2) - math.sin(phi))
                h -= sg * rb * (math.cos(p2) - math.cos(phi))
                phi, at = p2, min(s, s1)
        b, h = b + (s - at) * math.cos(phi), h + (s - at) * math.sin(phi)
        b, h = b - z * math.sin(phi), h + z * math.cos(phi)
        q = self.p + lateral + b * self.u
        return np.array([q[0], q[1], h])


class Part:
    def __init__(self, dxf, t, chains):
        self.t, self.chains, self.flat = t, chains, load_flat(dxf)

    def owner(self, xy):
        for c in self.chains:
            if (np.array(xy) - c.p) @ c.u > c.start and c.mask.covers(Point(xy)):
                return c

    def fold(self, xy, z=0.0):
        c = self.owner(xy)
        return c.fold(xy, z) if c else np.array([xy[0], xy[1], z])

    def mesh(self):
        pieces, rest = [], self.flat
        for c in self.chains:
            area = self.flat.intersection(c.mask).intersection(c.band(c.start, 900))
            rest = rest.difference(area)
            for s0, s1 in zip(c.cuts, c.cuts[1:] + [900]):
                pieces.append((area.intersection(c.band(s0, s1)), c.fold))
        rest = rest.buffer(-1e-3, join_style="mitre").buffer(1e-3, join_style="mitre")  # drop slivers left by the cuts
        rest = max(getattr(rest, "geoms", [rest]), key=lambda g: g.area)
        pieces.append((rest, lambda p, z: np.array([p[0], p[1], z])))
        tris, volume = [], 0.0
        for geom, f in pieces:
            for g in (geom.geoms if isinstance(geom, MultiPolygon) or hasattr(geom, "geoms") else [geom]):
                if g.geom_type != "Polygon" or g.area < 1e-6:
                    continue
                volume += g.area * self.t
                ext, holes = list(g.exterior.coords)[:-1], [list(r.coords)[:-1] for r in g.interiors]
                for tri in mapbox_earcut_2d(ext, holes):
                    a, b, c = [(p.x, p.y) for p in tri]
                    if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0:
                        b, c = c, b
                    tris += [[f(a, self.t), f(b, self.t), f(c, self.t)], [f(a, 0), f(c, 0), f(b, 0)]]
                for ring in [ext] + holes:
                    for a, b in zip(ring, ring[1:] + ring[:1]):
                        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                        if self.flat.boundary.distance(Point(m)) > 5e-3:
                            continue  # internal cut, not a real edge of the plate
                        tris += [[f(a, 0), f(b, 0), f(b, self.t)], [f(a, 0), f(b, self.t), f(a, self.t)]]
        self.volume = volume
        return np.array(tris)


def rod(start, axis, length, r, n=64, chamfer=0.0):
    """closed cylinder (or hex prism with n=6) as triangles"""
    axis = axis / np.linalg.norm(axis)
    e1 = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (0, 1, 0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    prof = [(0, 0), (0, r - chamfer), (chamfer, r), (length - chamfer, r), (length, r - chamfer), (length, 0)]
    if not chamfer:
        prof = [(0, 0), (0, r), (length, r), (length, 0)]
    ang = np.linspace(0, 2 * math.pi, n + 1)
    q = lambda a, rad, w: start + a * axis + rad * (math.cos(w) * e1 + math.sin(w) * e2)
    tris = []
    for (a0, r0), (a1, r1) in zip(prof, prof[1:]):
        for w0, w1 in zip(ang, ang[1:]):
            p = q(a0, r0, w0), q(a0, r0, w1), q(a1, r1, w1), q(a1, r1, w0)
            tris += [t for t in ([p[0], p[1], p[2]], [p[0], p[2], p[3]])
                     if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-9]
    return np.array(tris)


def grips(part, holes, side=1):
    """one grip and bolt per hole. side: +1 grips on the top face (z = t), -1 on the bottom face"""
    out = []
    for h in holes:
        bottom, top = part.fold(h, 0.0), part.fold(h, part.t)
        n = side * (top - bottom) / part.t
        seat, back = (top, bottom) if side > 0 else (bottom, top)
        out.append((seat, n, rod(seat, n, GRIP_L, GRIP_D / 2, chamfer=1.5), rod(back, -n, HEAD_H, HEAD_AF / math.sqrt(3), 6)))
    return out


def actor(tris, color):
    pts, cells = vtk.vtkPoints(), vtk.vtkCellArray()
    for tri in tris:
        cells.InsertNextCell(3)
        for p in tri:
            cells.InsertCellPoint(pts.InsertNextPoint(*p))
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    cl = vtk.vtkCleanPolyData()
    cl.SetInputData(pd)
    cl.ToleranceIsAbsoluteOn()
    cl.SetAbsoluteTolerance(1e-4)
    n = vtk.vtkPolyDataNormals()
    n.SetInputConnection(cl.GetOutputPort())
    n.SetFeatureAngle(30)
    n.ConsistencyOff()
    m = vtk.vtkPolyDataMapper()
    m.SetInputConnection(n.GetOutputPort())
    a = vtk.vtkActor()
    a.SetMapper(m)
    pr = a.GetProperty()
    pr.SetColor(*color)
    pr.SetAmbient(0.22)
    pr.SetDiffuse(0.8)
    pr.SetSpecular(0.35)
    pr.SetSpecularPower(30)
    return a


def render(bodies, out, title, hero, views, zoom=1.3):
    """big 3/4 view on the left, three straight-on views on the right"""
    w = vtk.vtkRenderWindow()
    w.SetOffScreenRendering(1)
    w.SetMultiSamples(8)
    w.SetSize(1600, 960)
    tris = np.concatenate([b for b, _ in bodies])
    ctr = (tris.reshape(-1, 3).min(0) + tris.reshape(-1, 3).max(0)) / 2
    panes = [((0, 0, 0.68, 1), title, hero, (0, 0, 1), False, 30)]
    for i, (name, d, up) in enumerate(views):
        panes.append(((0.68, (2 - i) / 3, 1, (3 - i) / 3), name, d, up, True, 22))
    for vp, name, d, up, ortho, size in panes:
        r = vtk.vtkRenderer()
        r.SetViewport(*vp)
        r.SetBackground(*((0.93, 0.93, 0.94) if not ortho else (0.97, 0.97, 0.98)))
        for body, color in bodies:
            r.AddActor(actor(body, color))
        tx = vtk.vtkTextActor()
        tx.SetInput(name)
        tx.GetTextProperty().SetFontSize(size)
        tx.GetTextProperty().SetColor(0.12, 0.12, 0.14)
        tx.GetTextProperty().SetBold(not ortho)
        tx.SetPosition(18, vp[3] * 960 - vp[1] * 960 - size - 18)
        r.AddViewProp(tx)
        cam = r.GetActiveCamera()
        cam.SetFocalPoint(*ctr)
        cam.SetPosition(*(ctr + np.array(d, float)))
        cam.SetViewUp(*up)
        cam.SetParallelProjection(ortho)
        if not ortho:  # extra light from above so the top faces read well
            li = vtk.vtkLight()
            li.SetLightTypeToSceneLight()
            li.SetPosition(*(ctr + np.array((-200, -150, 600))))
            li.SetFocalPoint(*ctr)
            li.SetIntensity(0.7)
            r.AddLight(li)
            r.AutomaticLightCreationOff()
            hl = vtk.vtkLight()
            hl.SetLightTypeToHeadlight()
            hl.SetIntensity(0.65)
            r.AddLight(hl)
        w.AddRenderer(r)
        r.ResetCamera()
        cam.Zoom(zoom if not ortho else 1.15)
        r.ResetCameraClippingRange()
    w.Render()
    g = vtk.vtkWindowToImageFilter()
    g.SetInput(w)
    g.ReadFrontBufferOff()
    p = vtk.vtkPNGWriter()
    p.SetFileName(os.path.join(HERE, out))
    p.SetInputConnection(g.GetOutputPort())
    p.Write()


def ttt_bar():
    """1/4 in hot-rolled, Laseo radius and K; bend lines from ttt_bar_bend_positions.txt"""
    t, ri, k = 6.35, 0.272 * 25.4, 0.379
    cx = 134.41
    a = np.array([159.5 - 169.2, 36.0])  # along the right bend lines
    u = np.array([a[1], -a[0]]) / np.linalg.norm(a)
    p1, p2 = np.array([164.4, 18.0]), np.array([211.6, 18.0])
    gap = (p2 - p1) @ u
    bends = [(0, 45, -1), (gap, 60, -1)]
    right = Chain(p1, u, bends, box(cx, -50, 400, 90), t, ri, k)
    left = Chain((2 * cx - p1[0], 18.0), (-u[0], u[1]), bends, box(-100, -50, cx, 90), t, ri, k)
    return Part("ttt_simulator_bar/laseo_ttt_bar_flat_x1.dxf", t, [right, left])


def close_grip(dxf="close_grip_v2/close_grip_cable_attachment_flat_3-16_v5.dxf", t=4.775, ri=5.512, k=0.431):
    """3/16 in hot-rolled. Angles (arms 35 down, stem 45 up then 45 back) are those of the original bent part"""
    mid, u = np.array([(58.55 + 38.58) / 2, (23.35 - 1.65) / 2]), np.array([25.0, 19.97])
    stem = Chain((0, 45.56), (0, 1), [(0, 45, 1), (94.34 - 45.56, 45, -1)], box(-15.01, 30, 15.01, 200), t, ri, k)
    right = Chain(mid, u, [(0, 35, -1)], box(16, -50, 200, 90), t, ri, k)
    left = Chain((-mid[0], mid[1]), (-u[0], u[1]), [(0, 35, -1)], box(-200, -50, -16, 90), t, ri, k)
    return Part(dxf, t, [stem, right, left])


TTT_HOLES = [(249.03, 18.08), (19.79, 18.08)]
CLOSE_HOLES = [(77.145, 33.684), (-77.145, 33.684)]


def assembly(part, holes):
    bodies = [(part.mesh(), STEEL)]
    for _, _, grip, bolt in grips(part, holes):
        bodies += [(grip, GRIP), (bolt, BOLT)]
    return bodies


if __name__ == "__main__":
    render(assembly(ttt_bar(), TTT_HOLES), "ttt_simulator_bar/render_3d.png", "TTT simulator bar",
           (0.45, -1.5, 0.7), [("Front", (0, -1, 0), (0, 0, 1)), ("Side", (1, 0, 0), (0, 0, 1)), ("Top", (0, 0, 1), (0, 1, 0))], zoom=1.2)
    render(assembly(close_grip(), CLOSE_HOLES), "close_grip_v2/render_3d.png", "Close-grip cable attachment v5",
           (0.8, -1.3, 1.0), [("Front", (0, 0, 1), (0, 1, 0)), ("Side", (1, 0, 0), (0, 0, 1)), ("End", (0, -1, 0), (0, 0, 1))])
