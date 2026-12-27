"""Offscreen VTK renderer with auto-laid-out callouts (shared by the gym_CAD build scripts)."""
import os

import numpy as np

PRE = "."          # set by the caller: render_vtk.PRE = <previews dir>
STEEL = (0.70, 0.72, 0.74)
ZINC = (0.80, 0.81, 0.78)
BLACK = (0.10, 0.10, 0.11)
CAST = (0.30, 0.33, 0.36)
IRON = (0.13, 0.13, 0.14)
RACK = (0.42, 0.43, 0.45)

# ================================================================== rendering (VTK, offscreen)
def _poly(wp, tol=0.3, ang=0.2):
    import vtk
    pts = vtk.vtkPoints()
    cells = vtk.vtkCellArray()
    off = 0
    for s in wp.vals():
        vs, tris = s.tessellate(tol, ang)
        for v in vs:
            pts.InsertNextPoint(v.x, v.y, v.z)
        for t in tris:
            cells.InsertNextCell(3)
            for i in t:
                cells.InsertCellPoint(i + off)
        off += len(vs)
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals()
    n.SetInputData(pd)
    n.SetFeatureAngle(35)
    n.SplittingOn()
    n.ConsistencyOn()
    n.Update()
    return n.GetOutput()


_MESH_CACHE = {}


def render(parts, fname, cam_pos, focal, view_up=(0, 0, 1), size=(1600, 1200), view_angle=30, parallel=None,
           ghost=(), title=None, labels=None):
    import vtk
    from vtk.util.numpy_support import vtk_to_numpy
    ren = vtk.vtkRenderer()
    ren.GradientBackgroundOn()
    ren.SetBackground(0.93, 0.93, 0.94)
    ren.SetBackground2(0.99, 0.99, 0.99)
    for name, wp, col in parts:
        key = (name, id(wp))
        pd = _MESH_CACHE.get(key)
        if pd is None:
            pd = _poly(wp)
            _MESH_CACHE[key] = pd
        m = vtk.vtkPolyDataMapper()
        m.SetInputData(pd)
        a = vtk.vtkActor()
        a.SetMapper(m)
        pr = a.GetProperty()
        pr.SetColor(*col)
        metal = col in (STEEL, ZINC)
        pr.SetInterpolationToPhong()
        pr.SetAmbient(0.18)
        pr.SetDiffuse(0.78)
        pr.SetSpecular(0.55 if metal else 0.22 if col in (BLACK, CAST, IRON, RACK) else 0.12)
        pr.SetSpecularPower(40 if metal else 18)
        if name.startswith(tuple(ghost)):
            pr.SetOpacity(0.18)
        ren.AddActor(a)
    ren.RemoveAllLights()
    for pos, inten in (((1.2, 1.6, 2.2), 0.80), ((-1.8, 0.8, 0.6), 0.35), ((0.3, -1.5, 1.2), 0.25), ((0, 1, -1), 0.10)):
        L = vtk.vtkLight()
        L.SetLightTypeToCameraLight() if False else L.SetLightTypeToSceneLight()
        f = np.asarray(focal, float)
        L.SetPosition(*(f + 3000 * np.asarray(pos)))
        L.SetFocalPoint(*f)
        L.SetIntensity(inten)
        ren.AddLight(L)
    cam = ren.GetActiveCamera()
    cam.SetPosition(*cam_pos)
    cam.SetFocalPoint(*focal)
    cam.SetViewUp(*view_up)
    cam.SetViewAngle(view_angle)
    if parallel:
        cam.ParallelProjectionOn()
        cam.SetParallelScale(parallel)
    ren.ResetCameraClippingRange()
    try:
        ren.UseSSAOOn()
        ren.SetSSAORadius(25.0)
        ren.SetSSAOBias(0.5)
        ren.SetSSAOKernelSize(128)
        ren.SetSSAOBlur(True)
    except Exception:
        pass
    ren.UseFXAAOn()
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(0)
    win.AddRenderer(ren)
    win.SetSize(*size)
    win.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(win)
    grab.SetInputBufferTypeToRGB()
    grab.Update()
    img = grab.GetOutput()
    w, h, _ = img.GetDimensions()
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(h, w, 3)[::-1]
    # labels: project world points to pixels
    pix = []
    if labels:
        coord = vtk.vtkCoordinate()
        coord.SetCoordinateSystemToWorld()
        for text, p, (dx, dy) in labels:
            coord.SetValue(*p)
            x, y = coord.GetComputedDisplayValue(ren)
            pix.append((text, x, h - y, dx, dy))
    _save_png(arr, fname, title, pix)


def _save_png(arr, fname, title, pix):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    h, w, _ = arr.shape
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(arr)
    ax.set_axis_off()
    # labels: two columns (left / right of the picture), sorted by height, spaced so they never overlap
    cols = {-1: [], 1: []}
    for text, x, y, dx, dy in pix:
        side = -1 if (dx < 0 if dx else x < w / 2) else 1
        cols[side].append([text, x, y])
    for side, items in cols.items():
        items.sort(key=lambda t: t[2])
        ys, last = [], 90.0
        for _, _, y in items:
            yy = max(y, last + 78)
            ys.append(yy)
            last = yy
        over = ys[-1] - (h - 50) if ys else 0
        if over > 0:
            ys = [max(90.0, v - over) for v in ys]
        xt = 40 if side < 0 else w - 40
        for (text, x, y), yy in zip(items, ys):
            ax.annotate(text, xy=(x, y), xytext=(xt, yy), fontsize=15, color="#1c1c1e",
                        ha="left" if side < 0 else "right", va="center",
                        bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#ff8a3d", lw=1.4),
                        arrowprops=dict(arrowstyle="-", color="#ff8a3d", lw=1.6, shrinkA=0, shrinkB=0))
            ax.plot([x], [y], "o", ms=7, color="#ff8a3d", mec="white", mew=1.2)
    if title:
        ax.text(28, 46, title, fontsize=21, color="#1c1c1e", weight="bold", va="center",
                bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="none", alpha=0.85))
    fig.savefig(os.path.join(PRE, fname), dpi=100)
    plt.close(fig)
    print("wrote", fname)


