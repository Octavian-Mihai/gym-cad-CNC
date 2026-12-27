"""Plate capacities for the scalloped (1 in pitch + links) arm, from the 2-D finite-element model.
Peak stress includes the stress concentration at the hole edges (spacer-hole neighbourhoods masked out); allowable = yield / 1.5."""
import functools
import numpy as np
import build_dip_arm as d
import fe_arm as fe

IN, N = 25.4, 4.448


@functools.lru_cache(maxsize=None)
def capacities():
    e, s = 150.0, d.GAP + d.T
    a = (e + s) / s
    xs = list(d.HOLE_X)
    dom = fe.plate_domain(xs, list(d.SPACERS))
    excl = [(x, z, d.BOLT_HOLE / 2 + 9) for x, z in d.SPACERS]
    rows = []
    for x in xs:
        if x < 200:
            rows.append((x, 9999.0)); continue
        v, loc, _ = fe.solve(dom, x, exclude=excl)
        rows.append((x, (250 / 1.5) / v * 1000.0 / a / N))
    return tuple(rows)


@functools.lru_cache(maxsize=None)
def spotter():
    """peak stress (MPa) in one plate when the bar (450 lb x 2.5) lands on ONE arm, 22 in out; half the load on each plate"""
    dom = fe.plate_domain(list(d.HOLE_X), list(d.SPACERS))
    excl = [(x, z, d.BOLT_HOLE / 2 + 9) for x, z in d.SPACERS]
    F = d.BAR_LB * d.DYN * N / 2
    v, loc, _ = fe.solve(dom, d.X_FACE + 22 * IN, mode="top", unit_load=F, exclude=excl)
    return v
