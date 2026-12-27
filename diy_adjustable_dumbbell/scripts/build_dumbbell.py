"""DIY selectorized dumbbell, 80 lb class. Two versions from one script.

A  - 6 x 3/8" octagon plates per side, push-twist selector rod per side -> ~10.6 lb steps
B  - A + one 3/16" "half-step" plate per side at the end cap, picked by a spring pin -> ~5.3 lb steps

Axes: X along the handle (0 = middle of the grip), Z up (0 = handle axis = plate centre), Y across.
Units mm.  Run:  ../multifly_rack/.venv/bin/python scripts/build_dumbbell.py [--quick]
"""
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "..", "flywheel_rack", "scripts"))
import render_vtk as rv  # noqa: E402

PRE = os.path.join(ROOT, "previews")
CAD = os.path.join(ROOT, "cad")
SCS = os.path.join(ROOT, "sendcutsend")
for d in (PRE, CAD, SCS):
    os.makedirs(d, exist_ok=True)
rv.PRE = PRE

IN = 25.4
T316, T14, T38 = 0.1875 * IN, 0.25 * IN, 0.375 * IN
RHO = 7.85e-6                       # kg/mm^3 mild steel
LB = 2.20462

# ------------------------------------------------------------------ main dimensions
PL_AF = 200.0                       # octagon across flats (7.87")
GRIP_L = 125.0                      # hub inner face to hub inner face (hand room)
GAP = 5.0                           # between plates: spine teeth live here
N = 6                               # main plates per side
T_PL, T_HUB, T_CAP, T_MICRO = T38, T14, T316, T316
PITCH = T_PL + GAP
SPINE_T = T38
SLOT_W = SPINE_T + 1.0              # plate U-slot for the spine
SLOT_BOT = 20.5                     # slot bottom (Z)
SPINE_Z0, SPINE_Z1 = 22.0, 70.0     # spine body
TOOTH_Z0 = -5.0                     # teeth reach down into the gaps
ROD_D = 0.5 * IN
ROD_Y, ROD_Z = 25.0, -75.0          # right rod at +Y, left rod at -Y
HOLE_D = ROD_D + 0.8
GRIP_D = 1.0 * IN
KNOB_D, KNOB_L = 25.0, 22.0
PIN_D = 0.25 * IN
PIN_L = 1.75 * IN
RAIL_Y = 40.0                       # selector rail inner face (|Y|)
RAIL_T = T14
RAIL_Z0, RAIL_Z1 = -92.0, -58.0
NOTCH_UP = 9.0
FOOT_Y1, FOOT_Z0 = 58.0, -84.0         # bent foot of the selector rail (stays inside the hub outline)
FOOT_BOLT_Y, FOOT_BOLT_Z = 52.0, (-76.0, -65.0)
CRADLE_Z = -110.0                   # base plate top
NOTCH_D = 15.0
CR_RAIL_Y = 30.0
MICRO_PIN_Y = 0.0                   # B: spring pin through the end cap into the half-step plate
MICRO_PIN_Z = -60.0

HUB_IN = GRIP_L / 2
HUB_OUT = HUB_IN + T_HUB


def plate_x0(i):                    # i = 0 .. N-1, right side, inner face
    return HUB_OUT + GAP + i * PITCH


STACK_END = plate_x0(N - 1) + T_PL


def layout(ver):
    """X ranges (right side) of every member that sits in the cradle."""
    m = [("hub", HUB_IN, HUB_OUT)]
    m += [(f"p{i+1}", plate_x0(i), plate_x0(i) + T_PL) for i in range(N)]
    x = STACK_END + GAP
    if ver == "B":
        m.append(("micro", x, x + T_MICRO))
        x += T_MICRO + GAP
    m.append(("cap", x, x + T_CAP))
    return m


def rod_tip(n):
    return HUB_OUT - 2.0 if n == 0 else plate_x0(n - 1) + T_PL + GAP / 2


ROD_L = rod_tip(N) - (HUB_IN - 20.0)
PIN_FROM_TAIL = 8.0


def pin_x(n):
    return rod_tip(n) - ROD_L + PIN_FROM_TAIL


# ------------------------------------------------------------------ 2-D profiles (local u,v)
def octagon(af):
    rc = af / 2 / math.cos(math.radians(22.5))
    return [(rc * math.cos(math.radians(22.5 + 45 * k)), rc * math.sin(math.radians(22.5 + 45 * k)))
            for k in range(8)]


def slot_cut(wp_t, w, z_bot, z_top, t):
    """U-slot from z_top down to z_bot (round bottom), as a solid to subtract (local XY, extruded t)."""
    r = w / 2
    s = cq.Workplane("XY").center(0, (z_bot + r + z_top) / 2).rect(w, z_top - z_bot - r).extrude(t)
    s = s.union(cq.Workplane("XY").center(0, z_bot + r).circle(r).extrude(t))
    return s


def holes(wp, pts, d, t):
    for (u, v) in pts:
        wp = wp.cut(cq.Workplane("XY").center(u, v).circle(d / 2).extrude(t))
    return wp


def plate_flat(t, micro=False):
    p = cq.Workplane("XY").polyline(octagon(PL_AF)).close().extrude(t)
    p = p.cut(slot_cut(p, SLOT_W, SLOT_BOT, PL_AF, t))
    if micro:
        p = holes(p, [(MICRO_PIN_Y, MICRO_PIN_Z)], 13.0, t)        # 1/2" plunger pin
    else:
        p = holes(p, [(ROD_Y, ROD_Z), (-ROD_Y, ROD_Z)], HOLE_D, t)
    return p


def hub_flat():
    p = cq.Workplane("XY").polyline(octagon(PL_AF)).close().extrude(T_HUB)
    p = p.cut(cq.Workplane("XY").center(0, (SPINE_Z0 + SPINE_Z1) / 2)
              .rect(SPINE_T + 0.4, SPINE_Z1 - SPINE_Z0 + 1.0).extrude(T_HUB))
    p = holes(p, [(0, 0)], 10.0, T_HUB)                              # 3/8-16 FHCS into grip end
    p = holes(p, [(ROD_Y, ROD_Z), (-ROD_Y, ROD_Z)], ROD_D + 0.3, T_HUB)
    foot = [(s * FOOT_BOLT_Y, z) for s in (1, -1) for z in FOOT_BOLT_Z]
    return holes(p, foot, 6.8, T_HUB)                                # 1/4-20 FHCS, rail feet


def cap_flat(ver):
    p = cq.Workplane("XY").polyline(octagon(PL_AF)).close().extrude(T_CAP)
    p = p.cut(cq.Workplane("XY").center(0, (SPINE_Z0 + SPINE_Z1) / 2)
              .rect(SPINE_T + 0.4, SPINE_Z1 - SPINE_Z0 + 1.0).extrude(T_CAP))
    if ver == "B":
        p = holes(p, [(MICRO_PIN_Y, MICRO_PIN_Z)], 13.0, T_CAP)
        p = holes(p, [(-22, MICRO_PIN_Z), (22, MICRO_PIN_Z)], 6.8, T_CAP)  # plunger flange bolts
    return p


def spine_flat(ver):
    """XZ profile: local u = X (right side), v = Z."""
    mem = layout(ver)
    x0 = HUB_IN - 12.0
    x1 = mem[-1][2] + 12.0
    p = cq.Workplane("XY").center((x0 + x1) / 2, (SPINE_Z0 + SPINE_Z1) / 2) \
        .rect(x1 - x0, SPINE_Z1 - SPINE_Z0).extrude(SPINE_T)
    for (a, b) in zip(mem[:-1], mem[1:]):                            # a tooth in every gap
        g0, g1 = a[2] + 0.25, b[1] - 0.25
        p = p.union(cq.Workplane("XY").center((g0 + g1) / 2, (TOOTH_Z0 + SPINE_Z0 + 1) / 2)
                    .rect(g1 - g0, SPINE_Z0 + 1 - TOOTH_Z0).extrude(SPINE_T))
    return holes(p, [(HUB_IN - 6.0, 46.0), (mem[-1][2] + 6.0, 46.0)], 6.8, SPINE_T)


def rail_flat():
    """Selector rail (right side), XZ profile: track + one up-notch per setting."""
    x0 = pin_x(0) - 10.0
    x1 = HUB_IN
    p = cq.Workplane("XY").center((x0 + x1) / 2, (RAIL_Z0 + RAIL_Z1) / 2) \
        .rect(x1 - x0, RAIL_Z1 - RAIL_Z0).extrude(RAIL_T)
    w = PIN_D + 0.8
    tr0, tr1 = pin_x(0) - w / 2, pin_x(N) + w / 2
    p = p.cut(cq.Workplane("XY").center((tr0 + tr1) / 2, ROD_Z).rect(tr1 - tr0, w).extrude(RAIL_T))
    for n in range(N + 1):
        p = p.cut(cq.Workplane("XY").center(pin_x(n), ROD_Z + NOTCH_UP / 2).rect(w, NOTCH_UP).extrude(RAIL_T))
        p = p.cut(cq.Workplane("XY").center(pin_x(n), ROD_Z + NOTCH_UP).circle(w / 2).extrude(RAIL_T))
    return p


def cradle_rail_flat(ver):
    """XZ profile of one cradle rail (one side of the dumbbell): tabs into the base, a notch per member."""
    mem = layout(ver)
    x0, x1 = HUB_IN - 4.0, mem[-1][2] + 8.0
    zb, zt = CRADLE_Z, -100.0 + NOTCH_D
    p = cq.Workplane("XY").center((x0 + x1) / 2, (zb + zt) / 2).rect(x1 - x0, zt - zb).extrude(T14)
    for (_, a, b) in mem:
        p = p.cut(cq.Workplane("XY").center((a + b) / 2, -100.0 + NOTCH_D / 2 + 0.01)
                  .rect(b - a + 1.0, NOTCH_D + 0.02).extrude(T14))
    for xt in (x0 + 15, x1 - 15):                                    # tabs into the base slots
        p = p.union(cq.Workplane("XY").center(xt, zb - T316 / 2).rect(20, T316).extrude(T14))
    return p


def cradle_base_flat(ver):
    L = 2 * (layout(ver)[-1][2] + 25.0)
    p = cq.Workplane("XY").rect(L, 150).extrude(T316)
    x0, x1 = HUB_IN - 4.0, layout(ver)[-1][2] + 8.0
    for s in (1, -1):
        for y in (CR_RAIL_Y, -CR_RAIL_Y - T14):
            for xt in (x0 + 15, x1 - 15):
                p = p.cut(cq.Workplane("XY").center(s * xt, y + T14 / 2).rect(20.4, T14 + 0.4).extrude(T316))
    for s in (1, -1):                                                # rubber feet holes
        for y in (-55, 55):
            p = holes(p, [(s * (L / 2 - 20), y)], 6.8, T316)
    return p


# ------------------------------------------------------------------ placing flats in 3-D
ROT_YZ = (cq.Vector(0, 0, 0), cq.Vector(1, 1, 1), 120)     # local (x,y,z) -> world (Y,Z,X)


def yz_part(flat, x0, mirror=False):
    s = flat.rotate(*ROT_YZ)
    if mirror:
        s = s.mirror("YZ")
        return s.translate((-x0, 0, 0))
    return s.translate((x0, 0, 0))


def xz_part(flat, y0, t, mirror=False):
    """local u -> X, v -> Z, thickness -> occupies Y in [y0, y0+t]."""
    s = flat.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, y0 + t, 0))
    if mirror:
        s = s.mirror("YZ")
    return s


def cyl_x(r, x0, x1, y, z):
    return cq.Workplane("YZ").circle(r).extrude(x1 - x0).translate((x0, y, z))


def cyl_y(r, y0, y1, x, z):
    return cq.Workplane("XZ").circle(r).extrude(-(y1 - y0)).translate((x, y0, z))


# colours
PLATE_C = (0.16, 0.42, 0.72)
PLATE_OFF = (0.70, 0.76, 0.84)
MICRO_C = (0.20, 0.62, 0.45)
HUB_C = (0.88, 0.48, 0.12)
SPINE_C = (0.55, 0.57, 0.60)
ROD_C = (0.85, 0.15, 0.15)
GRIP_C = (0.12, 0.12, 0.13)
CRADLE_C = (0.35, 0.36, 0.38)
RAIL_C = (0.95, 0.75, 0.20)

FLAT = {}


def flats(ver):
    k = ver
    if k not in FLAT:
        FLAT[k] = dict(plate=plate_flat(T_PL), micro=plate_flat(T_MICRO, micro=True), hub=hub_flat(),
                       cap=cap_flat(ver), spine=spine_flat(ver), rail=rail_flat(),
                       crail=cradle_rail_flat(ver), base=cradle_base_flat(ver))
    return FLAT[k]


def build(ver, n_sel=N, micro_sel=True, lift=0.0, cradle=True, explode=0.0):
    """Returns a list of (name, wp, colour). n_sel = main plates selected per side."""
    F = flats(ver)
    P = []
    mem = layout(ver)
    for side, mir in ((+1, False), (-1, True)):
        sfx = "R" if side > 0 else "L"
        hz = lift
        ex = explode * side

        def H(wp, dz=0.0, dx=0.0):          # handle parts move with the lift
            return wp.translate((dx, 0, hz + dz))
        P.append((f"hub_{sfx}", H(yz_part(F["hub"], HUB_IN, mir)), HUB_C))
        for i in range(N):
            sel = i < n_sel
            z = lift if sel else 0.0
            dx = ex * (i + 2) * 0.6
            P.append((f"plate{i+1}_{sfx}", yz_part(F["plate"], plate_x0(i), mir).translate((dx, 0, z)),
                      PLATE_C if sel else PLATE_OFF))
        if ver == "B":
            mx = [m for m in mem if m[0] == "micro"][0][1]
            z = lift if micro_sel else 0.0
            P.append((f"micro_{sfx}", yz_part(F["micro"], mx, mir).translate((ex * 5, 0, z)),
                      MICRO_C if micro_sel else PLATE_OFF))
        cx = mem[-1][1]
        P.append((f"cap_{sfx}", H(yz_part(F["cap"], cx, mir), dx=ex * 6), HUB_C))
        P.append((f"spine_{sfx}", H(xz_part(F["spine"], -SPINE_T / 2, SPINE_T, mir), dz=explode * 0.8), SPINE_C))
        # selector rod + knob + cross pin
        tip = rod_tip(n_sel)
        r0 = tip - ROD_L
        ry = ROD_Y * side
        xr0, xr1 = (r0, tip) if side > 0 else (-tip, -r0)
        P.append((f"rod_{sfx}", H(cyl_x(ROD_D / 2, xr0, xr1, ry, ROD_Z), dz=-explode * 0.6), ROD_C))
        kx0 = (r0 - KNOB_L) if side > 0 else -r0
        P.append((f"knob_{sfx}", H(cyl_x(KNOB_D / 2, kx0, kx0 + KNOB_L, ry, ROD_Z), dz=-explode * 0.6), ROD_C))
        px = pin_x(n_sel) * side
        pz = ROD_Z + NOTCH_UP * 0.9               # pin end raised into the notch (locked)
        pin = cyl_y(PIN_D / 2, ry - PIN_L / 2, ry + PIN_L / 2, px, ROD_Z)
        ang = math.degrees(math.atan2(NOTCH_UP * 0.9, RAIL_Y + RAIL_T / 2 - ROD_Y)) * side
        pin = pin.rotate((px, ry, ROD_Z), (px + 1, ry, ROD_Z), ang)
        P.append((f"xpin_{sfx}", H(pin, dz=-explode * 0.6), (0.85, 0.85, 0.2)))
        # selector rail (bent foot bolted to the hub's grip-side face)
        rail = xz_part(F["rail"], RAIL_Y, RAIL_T)
        foot = cq.Workplane("XY").box(T14, FOOT_Y1 - RAIL_Y, RAIL_Z1 - FOOT_Z0) \
            .translate((HUB_IN - T14 / 2, (RAIL_Y + FOOT_Y1) / 2, (FOOT_Z0 + RAIL_Z1) / 2))
        rail = rail.union(foot)
        if side < 0:
            rail = rail.mirror("YZ").mirror("XZ")
        P.append((f"rail_{sfx}", H(rail, dz=-explode * 0.3), RAIL_C))
        if ver == "B":                              # spring plunger on the end cap (bought)
            cxo = mem[-1][2]
            pl = cyl_x(9.0, cxo, cxo + 40.0, MICRO_PIN_Y, MICRO_PIN_Z).union(
                cyl_x(15.0, cxo + 40.0, cxo + 52.0, MICRO_PIN_Y, MICRO_PIN_Z))
            fl = cq.Workplane("YZ").rect(60, 14).extrude(4).translate((cxo, MICRO_PIN_Y, MICRO_PIN_Z))
            pl = pl.union(fl)
            if side < 0:
                pl = pl.mirror("YZ")
            P.append((f"plunger_{sfx}", H(pl, dx=ex * 6), (0.75, 0.2, 0.6)))
        if cradle:
            for y0 in (CR_RAIL_Y, -CR_RAIL_Y - T14):
                P.append((f"crail_{sfx}{y0:+.0f}", xz_part(F["crail"], y0, T14, mir), CRADLE_C))
    P.append(("grip", cyl_x(GRIP_D / 2, -HUB_IN, HUB_IN, 0, 0).translate((0, 0, lift)), GRIP_C))
    if cradle:
        P.append(("cradle_base", F["base"].translate((0, 0, CRADLE_Z - T316)), CRADLE_C))
    return P


# ------------------------------------------------------------------ numbers
def mass(wp):
    return sum(s.Volume() for s in wp.solids().vals()) * RHO


def numbers(ver):
    F = flats(ver)
    base = 2 * (mass(F["hub"]) + mass(F["cap"]) + mass(F["spine"]) + mass(F["rail"]) * 1.25)
    base += math.pi * (GRIP_D / 2) ** 2 * GRIP_L * RHO
    base += 2 * (math.pi * (ROD_D / 2) ** 2 * ROD_L * RHO + 0.06)          # rods + knobs
    if ver == "B":
        base += 2 * 0.15                                                  # plungers
    mp, mm = mass(F["plate"]), mass(F["micro"])
    steps = []
    for n in range(N + 1):
        steps.append(base + 2 * n * mp)
        if ver == "B":
            steps.append(base + 2 * n * mp + 2 * mm)
    mem = layout(ver)
    length = 2 * (mem[-1][2] + 12.0)
    return dict(base=base, plate=mp, micro=mm, steps=sorted(steps), length=length)


# ------------------------------------------------------------------ outputs
def export_dxf(wp, name):
    cq.exporters.export(wp.faces("<Z"), os.path.join(SCS, name), exportType="DXF")


def export_step(parts, fname, name):
    asm = cq.Assembly(name=name)
    for n, wp, c in parts:
        asm.add(wp, name=n, color=cq.Color(*c))
    asm.save(os.path.join(CAD, fname))


def flat_sheet(ver):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    F = flats(ver)
    items = [("plate", "Main plate 3/8\"", 24), ("micro", "Half-step plate 3/16\"", 4), ("hub", "Hub 1/4\"", 4),
             ("cap", "End cap 3/16\"", 4), ("spine", "Spine 3/8\"", 4), ("rail", "Selector rail 1/4\" (1 bend)", 4),
             ("crail", "Cradle rail 1/4\"", 8), ("base", "Cradle base 3/16\"", 2)]
    if ver == "A":
        items = [it for it in items if it[0] != "micro"]
    fig, axes = plt.subplots(2, 4, figsize=(18, 9))
    for ax in axes.flat:
        ax.set_aspect("equal")
        ax.axis("off")
    for ax, (k, label, q) in zip(axes.flat, items):
        face = F[k].faces("<Z").val()
        vs, tris = face.tessellate(0.3)
        from matplotlib.collections import PolyCollection, LineCollection
        ax.add_collection(PolyCollection([[(vs[i].x, vs[i].y) for i in t] for t in tris], fc="#dfe3e8", ec="none"))
        segs = []
        for e in face.Edges():
            pts = [e.positionAt(t / 24) for t in range(25)]
            segs += [((a.x, a.y), (b.x, b.y)) for a, b in zip(pts[:-1], pts[1:])]
        ax.add_collection(LineCollection(segs, colors="#1b2a3a", lw=1))
        ax.autoscale_view()
        ax.set_title(f"{label}  x{q}" + ("  (2 left, 2 right)" if k == "rail" else ""),
                     fontsize=10)
    fig.suptitle(f"Version {ver}: SendCutSend parts for the pair (quantities are for 2 dumbbells)", fontsize=13)
    fig.savefig(os.path.join(PRE, f"{ver}_flat_parts.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)


def renders(ver):
    R = rv.render
    t = {"A": "Version A - 3/8\" plates, ~10 lb steps", "B": "Version B - A + half-step plates, ~5 lb steps"}[ver]
    full = build(ver)
    L = numbers(ver)["length"]
    R(full, f"{ver}1_hero.png", cam_pos=(520, 640, 380), focal=(0, 0, -30), view_angle=30, title=t)
    lifted = build(ver, n_sel=3, micro_sel=True, lift=240.0)
    R(lifted, f"{ver}2_lifted_3_plates.png", cam_pos=(700, 880, 420), focal=(0, 0, 60), view_angle=32,
      title=t.split(" - ")[0] + ": set to 3 plates" + (" + half-step" if ver == "B" else "") + ", lifted out")
    R(full, f"{ver}3_side_ortho.png", cam_pos=(0, 2000, -20), focal=(0, 0, -20), parallel=L / 2 + 30,
      title="Side (Y view)")
    r0 = rod_tip(N) - ROD_L
    lab = [
        ("Knob: push in to N plates,\ntwist so the pin drops into notch N", (r0 - KNOB_L / 2, ROD_Y, ROD_Z + KNOB_D / 2), (-1, 0)),
        ("Selector rail (1 bend), bolted to the hub:\none notch per setting", (5, RAIL_Y + RAIL_T, RAIL_Z1 - 3), (-1, 0)),
        ("Spine tab through the hub + pin;\nits teeth sit in the 5 mm plate gaps", (HUB_IN - 6, SPINE_T / 2, 62), (1, 0)),
        ("1/2\" rod: the plates it passes\nthrough lift with the handle", (HUB_IN - 8, ROD_Y, ROD_Z + ROD_D / 2), (1, 0)),
        ("Bought 1\" knurled grip,\nbolted into both hubs", (-10, GRIP_D / 2, 4), (-1, 0)),
        ("Cradle: notched rails hold every\nplate at exact spacing", (HUB_IN - 2, CR_RAIL_Y + T14, -104), (1, 0)),
    ]
    if ver == "B":
        lab.append(("Spring plunger: in = half-step plate\n(+5 lb) rides along", (layout(ver)[-1][2] + 46, 0, MICRO_PIN_Z + 15), (-1, 0)))
    R(full, f"{ver}4_callouts.png", cam_pos=(430, 560, 260), focal=(40, 0, -40), view_angle=34, labels=lab,
      title="What's what")
    R(build(ver, cradle=False, explode=60.0), f"{ver}5_exploded.png", cam_pos=(600, 750, 420), focal=(0, 0, 0),
      view_angle=34, title="Exploded (handle parts up, rod down)")


if __name__ == "__main__":
    quick = "--quick" in sys.argv
    for ver in ("A", "B"):
        nb = numbers(ver)
        print(f"\nVersion {ver}: base (handle) {nb['base']*LB:.1f} lb, plate {nb['plate']*LB:.2f} lb, "
              f"micro {nb['micro']*LB:.2f} lb, length {nb['length']:.0f} mm ({nb['length']/IN:.1f}\")")
        print("  settings (lb): " + ", ".join(f"{s*LB:.1f}" for s in nb["steps"]))
        F = flats(ver)
        export_dxf(F["spine"], f"{ver}_spine_3-8in_qty4.dxf")
        export_dxf(F["cap"], f"{ver}_end_cap_3-16in_qty4.dxf")
        export_dxf(F["crail"], f"{ver}_cradle_rail_1-4in_qty8.dxf")
        export_dxf(F["base"], f"{ver}_cradle_base_3-16in_qty2.dxf")
        flat_sheet(ver)
        if not quick:
            export_step(build(ver), f"{ver}_dumbbell_in_cradle.step", f"dumbbell_{ver}")
        renders(ver)
    F = flats("A")
    export_dxf(F["plate"], "AB_main_plate_3-8in_qty24.dxf")
    export_dxf(F["micro"], "B_half_step_plate_3-16in_qty4.dxf")
    export_dxf(F["hub"], "AB_hub_1-4in_qty4.dxf")
    rail3d = [wp for n, wp, c in build("A", cradle=False) if n == "rail_R"][0]
    cq.exporters.export(rail3d, os.path.join(SCS, "AB_selector_rail_1-4in_qty4_mirror2_BENT.step"))
    print("done")
