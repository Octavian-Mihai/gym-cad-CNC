"""Rough concept renders of three ways to hang the leg curl / extension unit on a 3x3 rack upright.

Not a build model: blocks only, to pick a mounting style. Units mm.
Axes: x = across the bench (upright at x=0, bench to +x), y = along the bench (bench toward -y), z = up.
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_vtk as R  # noqa: E402

R.PRE = os.path.join(HERE, "..", "previews", "concepts")
ORANGE = (0.95, 0.50, 0.18)
PAD = (0.12, 0.12, 0.13)
LEG = (0.85, 0.72, 0.60)

UP = 76.2               # 3x3 upright
H_UP = 1500             # show the bottom of the upright only
BENCH_TOP = 495         # ~19.5 in pad top (taller bench, feet clear the floor)
PIV_Z = BENCH_TOP + 90  # knee axis about 90 mm above the pad
PIV_Y = -95             # pivot tube runs across the front of the upright
ARM_L = 420             # pivot to shin roller


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cyl_x(x0, x1, y, z, d):
    return cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0).translate((x0, y, z))


def upright():
    u = box(-UP / 2, UP / 2, -UP / 2, UP / 2, 0, H_UP).cut(box(-UP / 2 + 3, UP / 2 - 3, -UP / 2 + 3, UP / 2 - 3, -1, H_UP + 1))
    for z in range(100, H_UP, 51):  # 5/8 holes side to side, 2 in pitch
        u = u.cut(cyl_x(-50, 50, 0, z, 16))
    return u


def bench():
    pad = box(150, 450, -1150, PIV_Y - 25, BENCH_TOP - 60, BENCH_TOP)
    frame = box(270, 330, -1050, PIV_Y - 120, 0, BENCH_TOP - 60).union(box(180, 420, -250, -190, 0, 40))
    return pad, frame


def leg():
    """seated thigh + shin (ghost), right leg on the bench centreline"""
    thigh = cq.Workplane("XZ").circle(70).extrude(-420).translate((300, PIV_Y, BENCH_TOP + 70)).rotate((300, PIV_Y, 0), (300, PIV_Y, 1), 0)
    thigh = cq.Workplane("XY").box(140, 430, 140).translate((300, PIV_Y - 215, BENCH_TOP + 70))
    shin = cq.Workplane("XY").box(110, 110, 430).translate((300, PIV_Y, PIV_Z - 215 - 30))
    return thigh.union(shin)


def lever_parts():
    """pivot tube in front of the upright, inner arm with 2 shin rollers, outer arm with a plate horn, thigh hold-down"""
    parts = []
    tube = cyl_x(-150, 110, PIV_Y, PIV_Z, 48)
    disc = cyl_x(70, 80, PIV_Y, PIV_Z, 200)
    arm_in = box(80, 110, PIV_Y - 25, PIV_Y + 25, PIV_Z - ARM_L - 30, PIV_Z)
    arm_out = box(-150, -120, PIV_Y - 25, PIV_Y + 25, PIV_Z - 300, PIV_Z)
    rollers = cyl_x(110, 460, PIV_Y - 70, PIV_Z - ARM_L, 95).union(cyl_x(110, 460, PIV_Y + 70, PIV_Z - ARM_L, 95))
    roller_bar = box(80, 110, PIV_Y - 90, PIV_Y + 90, PIV_Z - ARM_L - 20, PIV_Z - ARM_L + 20)
    horn = cyl_x(-400, -150, PIV_Y, PIV_Z - 260, 50)
    plate = cyl_x(-300, -260, PIV_Y, PIV_Z - 260, 445)
    hold = cyl_x(110, 460, PIV_Y - 230, BENCH_TOP + 210, 95)
    hold_post = box(80, 110, PIV_Y - 250, PIV_Y - 210, PIV_Z, BENCH_TOP + 210).union(
        box(80, 110, PIV_Y - 250, PIV_Y, PIV_Z - 20, PIV_Z + 20))
    parts += [("tube", tube, R.STEEL), ("disc", disc, R.STEEL), ("arm_in", arm_in, ORANGE), ("arm_out", arm_out, ORANGE),
              ("rbar", roller_bar, ORANGE), ("rollers", rollers, PAD), ("horn", horn, R.STEEL), ("plate", plate, R.IRON),
              ("hold", hold, PAD), ("holdpost", hold_post, ORANGE)]
    return parts


def mount_sleeve():
    """A: sleeve around the upright, 2 pins, two cheek plates reach forward to carry the pivot tube"""
    zc = PIV_Z
    outer = box(-48, 48, -48, 48, zc - 120, zc + 280)
    sleeve = outer.cut(box(-40, 40, -40, 40, zc - 200, zc + 400))
    cheeks = box(-58, -48, PIV_Y - 50, 48, zc - 120, zc + 120).union(box(48, 58, PIV_Y - 50, 48, zc - 120, zc + 120))
    pins = cyl_x(-80, 80, 0, zc + 20 + 51 * 0, 16).union(cyl_x(-80, 80, 0, zc + 224, 16))
    knobs = cyl_x(-95, -80, 0, zc + 20, 30).union(cyl_x(-95, -80, 0, zc + 224, 30))
    return [("sleeve", sleeve.union(cheeks), ORANGE), ("pins", pins.union(knobs), R.ZINC)]


def mount_hook():
    """B: J-hook style: two side plates with hooks that drop over a 5/8 pin, open at the back"""
    zc = PIV_Z
    plates = None
    for x0 in (-58, 48):
        p = box(x0, x0 + 10, PIV_Y - 50, 20, zc - 120, zc + 220)
        hook = box(x0, x0 + 10, -10, 60, zc + 180, zc + 220).union(box(x0, x0 + 10, 40, 60, zc + 140, zc + 220))
        p = p.union(hook)
        plates = p if plates is None else plates.union(p)
    front = box(-48, 48, -48, -38, zc - 120, zc + 220)
    pin = cyl_x(-80, 80, 0, zc + 172, 16)
    lower = cyl_x(-80, 80, 0, zc - 80, 16)
    return [("hook", plates.union(front), ORANGE), ("pins", pin.union(lower), R.ZINC)]


def mount_post():
    """C: own floor post in front of the upright with a foot, tied to the upright by two pinned straps"""
    py = PIV_Y - 0
    post = box(-38, 38, py - 38 - 60, py + 38 - 60, 0, PIV_Z + 150)
    post = post.cut(box(-35, 35, py - 95, py - 25, -1, PIV_Z + 151))
    foot = box(-180, 180, py - 260, py + 80, 0, 12)
    straps = box(-58, -48, py - 60, 48, 200, 260).union(box(48, 58, py - 60, 48, 200, 260)).union(
        box(-58, -48, py - 60, 48, PIV_Z + 60, PIV_Z + 120)).union(box(48, 58, py - 60, 48, PIV_Z + 60, PIV_Z + 120))
    cheeks = box(-58, -48, py - 60, py + 30, PIV_Z - 60, PIV_Z + 60).union(box(48, 58, py - 60, py + 30, PIV_Z - 60, PIV_Z + 60))
    pins = cyl_x(-80, 80, 0, 230, 16).union(cyl_x(-80, 80, 0, PIV_Z + 90, 16))
    return [("post", post.union(foot).union(straps).union(cheeks), ORANGE), ("pins", pins, R.ZINC)]


def scene(mount):
    pad, frame = bench()
    return ([("upright", upright(), R.RACK), ("benchpad", pad, PAD), ("benchframe", frame, R.CAST), ("leg", leg(), LEG)]
            + mount + lever_parts())


if __name__ == "__main__":
    os.makedirs(R.PRE, exist_ok=True)
    focal = (80, PIV_Y - 150, 480)
    cam = (1700, 1500, 1300)
    opts = [("A_pin_on_sleeve.png", mount_sleeve(), "A. Pin-on sleeve: slides on the upright, 2 pins"),
            ("B_hook_on.png", mount_hook(), "B. Hook-on: hangs on one pin like a J-cup"),
            ("C_floor_post.png", mount_post(), "C. Floor post: own foot, strapped to the upright")]
    for fn, m, title in opts:
        R.render(scene(m), fn, cam, focal, size=(1400, 1100), view_angle=32, ghost=("leg",), title=title)
    # back view of the mount itself
    for fn, m, title in opts:
        R.render(scene(m), "close_" + fn, (-900, 700, 1100), (0, -40, PIV_Z), size=(1100, 900), view_angle=30,
                 ghost=("leg", "benchpad", "benchframe"), title=title.split(":")[0] + " (from behind)")
    # montage
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 3, figsize=(24, 15.5))
    for i, (fn, _, _) in enumerate(opts):
        axs[0][i].imshow(mpimg.imread(os.path.join(R.PRE, fn)))
        axs[1][i].imshow(mpimg.imread(os.path.join(R.PRE, "close_" + fn)))
    for a in axs.flat:
        a.set_axis_off()
    plt.tight_layout()
    fig.savefig(os.path.join(R.PRE, "mount_options.png"), dpi=80)
    print("wrote mount_options.png")
