"""Small 2-D plane-stress finite-element model of one arm plate (Q4 elements on a 1 mm grid, holes removed, root end fixed).
Used only to COMPARE hole/link patterns against the current design: max smoothed von Mises stress per newton of handle load."""
import math
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
import build_dip_arm as d

E, NU, H = 200e3, 0.3, 1.0           # MPa, -, mm (grid size)
X_FIX = 140.0                        # fixed boundary: the tall rack end, where the haunch starts


def ke_unit():
    D = E / (1 - NU ** 2) * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])
    g = 1 / math.sqrt(3)
    K = np.zeros((8, 8))
    xi = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for gx in (-g, g):
        for gy in (-g, g):
            dN = np.array([[-(1 - gy) / 4, (1 - gy) / 4, (1 + gy) / 4, -(1 + gy) / 4],
                           [-(1 - gx) / 4, -(1 + gx) / 4, (1 + gx) / 4, (1 - gx) / 4]])
            J = dN @ np.array([[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]]) * H     # unit square scaled by H
            dNx = np.linalg.solve(J, dN)
            B = np.zeros((3, 8))
            B[0, 0::2] = dNx[0]; B[1, 1::2] = dNx[1]; B[2, 0::2] = dNx[1]; B[2, 1::2] = dNx[0]
            K += B.T @ D @ B * np.linalg.det(J) * d.T
    return K, D


def plate_domain(handle_xs, spacer_pts, x_end=None):
    outline = Polygon(d.plate_pts()).buffer(-25).buffer(25).buffer(150).buffer(-150)
    holes = [Point(x, d.ARM_ZC).buffer(d.HANDLE_HOLE / 2, 48) for x in handle_xs] + [Point(x, z).buffer(d.BOLT_HOLE / 2, 48) for x, z in spacer_pts]
    return outline.intersection(box(X_FIX, -200, d.X_TIP + 5, 100)).difference(unary_union(holes))


def solve(domain, load_x, load_dz=None, unit_load=1000.0, verbose=False, exclude=(), mode="hole"):
    x0, z0, x1, z1 = domain.bounds
    nx, nz = int(round((x1 - x0) / H)), int(round((z1 - z0) / H))
    img = Image.new("L", (nx, nz), 0)
    dr = ImageDraw.Draw(img)
    px = lambda cs: [((x - x0) / H, (z1 - z) / H) for x, z in cs]
    for g in (domain.geoms if hasattr(domain, "geoms") else [domain]):
        dr.polygon(px(g.exterior.coords), fill=1)
        for r in g.interiors:
            dr.polygon(px(r.coords), fill=0)
    act = np.array(img, dtype=bool)
    ei, ej = np.nonzero(act)
    ncol = nx + 1
    nid = lambda r, c: r * ncol + c
    n1, n2, n3, n4 = nid(ei + 1, ej), nid(ei + 1, ej + 1), nid(ei, ej + 1), nid(ei, ej)
    conn = np.stack([n1, n2, n3, n4], axis=1)
    used = np.unique(conn)
    remap = -np.ones((nz + 1) * ncol, dtype=int); remap[used] = np.arange(len(used))
    ndof = 2 * len(used)
    dofs = np.stack([2 * remap[conn][:, [0, 0, 1, 1, 2, 2, 3, 3]] + np.array([0, 1, 0, 1, 0, 1, 0, 1])], axis=0)[0]
    Ke, D = ke_unit()
    rows = np.repeat(dofs, 8, axis=1).ravel(); cols = np.tile(dofs, (1, 8)).ravel()
    K = sp.csr_matrix((np.tile(Ke.ravel(), len(ei)), (rows, cols)), shape=(ndof, ndof))
    # node coordinates
    rr, cc = used // ncol, used % ncol
    X = x0 + cc * H; Z = z1 - rr * H
    # fixed: nodes on the left boundary column
    fixed_nodes = np.where(X <= X_FIX + 0.01)[0]
    fixed = np.concatenate([2 * fixed_nodes, 2 * fixed_nodes + 1])
    # load: downward on the lower arc of the handle hole at load_x (contact over +/-60 deg)
    r_h = d.HANDLE_HOLE / 2
    dx, dz = X - load_x, Z - d.ARM_ZC
    rad = np.hypot(dx, dz)
    ang = np.degrees(np.arctan2(dx, -dz))        # 0 = straight down
    if mode == "hole":
        sel = np.where((np.abs(rad - r_h) < 1.1) & (np.abs(ang) < 60) & (dz < 0))[0]
        w = np.cos(np.radians(ang[sel])); w /= w.sum()
    else:                                    # a bar resting on the top edge: uniform over +/-12 mm
        sel = np.where((np.abs(X - load_x) <= 12) & (Z >= d.TOP_Z - 0.6))[0]
        w = np.ones(len(sel)) / len(sel)
    f = np.zeros(ndof); f[2 * sel + 1] = -unit_load * w
    free = np.setdiff1d(np.arange(ndof), fixed)
    u = np.zeros(ndof)
    u[free] = spla.spsolve(K[free][:, free].tocsc(), f[free])
    # element stresses at the centre, von Mises
    dN = np.array([[-.25, .25, .25, -.25], [-.25, -.25, .25, .25]])
    Bc = np.zeros((3, 8)); dNx = dN / (H / 2)
    Bc[0, 0::2] = dNx[0] / 2 * 2 / 2 * 1; Bc[1, 1::2] = dNx[1]; Bc[2, 0::2] = dNx[1]; Bc[2, 1::2] = dNx[0]
    Bc[0, 0::2] = dNx[0]
    ue = u[dofs]
    sig = (D @ (Bc @ ue.T)).T
    vm = np.sqrt(sig[:, 0] ** 2 - sig[:, 0] * sig[:, 1] + sig[:, 1] ** 2 + 3 * sig[:, 2] ** 2)
    # smooth over a 5x5 mm patch
    grid = np.zeros((nz, nx)); cnt = np.zeros((nz, nx))
    grid[ei, ej] = vm; cnt[ei, ej] = 1
    from scipy.ndimage import uniform_filter
    sm = uniform_filter(grid, size=5, mode="constant") / np.maximum(uniform_filter(cnt, size=5, mode="constant"), 1e-9)
    sm[~act] = 0
    # ignore the neighbourhood of the load and of the fixed edge
    ex = x0 + (ej + 0.5) * H; ez = z1 - (ei + 0.5) * H
    keep = (ex > X_FIX + 20) & ((np.hypot(ex - load_x, ez - d.ARM_ZC) > r_h + 12) if mode == "hole" else (np.hypot(ex - load_x, ez - d.TOP_Z) > 16))
    for (cx_, cz_, r_) in exclude:
        keep &= np.hypot(ex - cx_, ez - cz_) > r_
    smv = sm[ei, ej]
    k = np.argmax(np.where(keep, smv, 0))
    return smv[k], (ex[k], ez[k]), dict(ex=ex, ez=ez, sig=sig, vm=vm, smv=smv, u=u)


if __name__ == "__main__":
    # VALIDATION: plain 76.2 mm tall cantilever (one small hole where the load acts) vs beam theory sigma = 6 M / (t h^2)
    L, h_ = 500.0, 76.2
    load_x = X_FIX + L - 40
    beam = box(X_FIX, d.ARM_ZC - h_ / 2, X_FIX + L, d.ARM_ZC + h_ / 2).difference(Point(load_x, d.ARM_ZC).buffer(d.HANDLE_HOLE / 2, 48))
    val, loc, ex_ = solve(beam, load_x, unit_load=1000.0)
    xs = X_FIX + 150
    sel = (np.abs(ex_["ex"] - xs) < 1) & (ex_["ez"] > d.ARM_ZC + h_ / 2 - 2)
    sxx = ex_["sig"][sel, 0].mean()
    M = 1000.0 * (load_x - xs)
    theory = 6 * M / (d.T * h_ ** 2)
    print(f"validation: FE sigma_xx at the top fibre, 150 mm from the fixed end = {abs(sxx):.1f} MPa; beam theory = {theory:.1f} MPa; ratio {abs(sxx)/theory:.3f}")
