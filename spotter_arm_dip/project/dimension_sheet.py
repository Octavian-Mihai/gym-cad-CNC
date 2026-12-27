"""Dimension sheet for the spotter/dip arm plate: PNG drawing + text list of every hole. Origin = centre of the TOP pin hole."""
import os
import numpy as np
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle
import build_dip_arm as d

IN = 25.4
inch = lambda v: v / IN
lines = []
P = lambda s="": lines.append(s)

P("SPOTTER / DIP ARM PLATE (VERSION 2, revised) - final measurements (one plate; make 2 per arm, 4 per pair of arms)")
P("Material: A36 HRP&O steel, 1/4 in (6.35 mm), laser cut flat, no bends.   Origin (0,0) = centre of the TOP pin hole.")
P("x runs along the arm (rack at the left), z runs up.   The rack's front face is at x = +%.1f mm." % d.X_FACE)
P()
P("OUTLINE (sharp-corner points, then corner radius)")
pts = d.plate_pts()
names = ["top, rear corner", "top, tip corner", "bottom, tip corner", "end of the haunch (bottom edge of the 3 in arm)",
         "front-bottom corner of the rack end", "bottom, rear corner"]
radii = [30, 25, 25, 150, 100, 30]
for (x, z), n, r in zip(pts, names, radii):
    P(f"  ({x:7.1f}, {z:7.1f}) mm = ({inch(x):6.2f}, {inch(z):6.2f}) in   R{r}   {n}")
P(f"  overall: {pts[1][0]-pts[0][0]:.1f} mm ({inch(pts[1][0]-pts[0][0]):.2f} in) long x {d.TOP_Z-d.LOW_Z:.1f} mm ({inch(d.TOP_Z-d.LOW_Z):.2f} in) tall")
P(f"  the arm is {d.ARM_H:.1f} mm (3.00 in) tall; its centre line (the handle-hole row) is at z = {d.ARM_ZC:.1f} mm")
P(f"  arm length from the rack's front face to the tip: {(d.X_TIP-d.X_FACE)/IN:.1f} in")
P()
P(f"PIN HOLES (5/8 in hitch pins): 3 in the vertical column + 2 NEW ones to the right of the bottom hole. Hinge (bottom of the column) is a round dia {d.HINGE_HOLE} mm hole; middle and first-new are round dia {d.PIN_HOLE} mm; the TWO END holes are slots {d.SLOT_W} wide x {d.SLOT_L} long (+/-{(d.SLOT_L-d.SLOT_W)/2:.1f} mm along the line of holes)")
for (x, z) in d.PIN_HOLES:
    P(f"  ({x:7.1f}, {z:7.1f}) mm = ({inch(x):5.2f}, {inch(z):6.2f}) in   dia {d.pin_dia(x, z):.1f} mm" + (f" x {d.SLOT_L} long SLOT ({'vertical' if d.slot_angle(x, z) == 90.0 else 'horizontal'})" if d.slot_angle(x, z) is not None else "") + ("   <- NEW" if x > 0 else "") + ("   <- hinge" if (d.slot_angle(x, z) is None and d.pin_dia(x, z) == d.HINGE_HOLE) else ""))
P()
P(f"HANDLE HOLES (Mutant Metals 1 in thread), diameter {d.HANDLE_HOLE:.1f} mm (1.03 in), z = {d.ARM_ZC:.1f} mm, every {d.HOLE_PITCH:.1f} mm ({d.HOLE_PITCH/IN:.1f} in)")
for k, x in enumerate(d.HOLE_X):
    P(f"  #{k+1:2d}  x = {x:6.1f} mm = {inch(x):5.2f} in from the pin axis = {(x-d.X_FACE)/IN:5.2f} in from the rack face")
P()
P(f"SOLID LINKS (no hole, {2 * d.HOLE_PITCH - d.HANDLE_HOLE:.1f} mm wide between the neighbouring holes) at x = {[round(x, 1) for x in d.LINK_X]}; teeth between overlapping holes rounded R{d.TOOTH_R}")
P()
P(f"SPACER-BOLT HOLES (3/8 in bolts), diameter {d.BOLT_HOLE:.1f} mm (0.41 in)")
labels = ["S1 (rack end)", "L1 (above a link)", "L2 (above a link)", "L3 (above a link)"]
for (x, z), n in zip(d.SPACERS, labels):
    P(f"  ({x:6.1f}, {z:6.1f}) mm = ({inch(x):5.2f}, {inch(z):5.2f}) in   {n}")
P()
if d.LOGO_ON:
    P("LOGO (cut THROUGH the plate, as a stencil with two bridges so the ring centres stay attached)")
    cuts = d._logo_cuts(False)
    lb = unary_union(cuts).bounds
    P(f"  centre ({d.LOGO_CX:.0f}, {d.LOGO_CZ:.0f}) mm; size {lb[2]-lb[0]:.1f} x {lb[3]-lb[1]:.1f} mm ({(lb[2]-lb[0])/25.4:.2f} x {(lb[3]-lb[1])/25.4:.2f} in); {len(cuts)} cut shapes; cut area {sum(g.area for g in cuts):.0f} mm2")
    P("  smallest cut width / steel strip between shapes: about 2.4 mm; bridges 3.5 mm wide")
    P("  two plate files: plate.dxf (logo reads correctly on the outside of the first plate) and plate_mirror_logo.dxf (outside of the second); order 2 of each per pair of arms")
    P()
P("ASSEMBLY")
P(f"  gap between the two plates: {d.GAP:.0f} mm (3.07 in); rack upright 76.2 mm (3.00 in); plates are 6.35 mm thick")
P(f"  width across the outside faces of the two plates: {d.GAP+2*d.T:.1f} mm ({inch(d.GAP+2*d.T):.2f} in)")
P(f"  spacer tube length: 78 mm (3.07 in) +/-0.5 | spacer bolt: 3/8-16 x 4-1/2 in, 2 washers, 1 nylock nut")
out_txt = os.path.join(d.OUT, "plate_measurements.txt")
open(out_txt, "w").write("\n".join(lines) + "\n")

# ------------------------------------------------------------------ drawing
fig, ax = plt.subplots(figsize=(19, 8.5), dpi=100)
ax.add_patch(MPoly(pts, closed=True, fc="#e7edf7", ec="#1f3358", lw=2))
for (px, pz) in d.PIN_HOLES:
    g = d.pin_hole_geom(px, pz)
    ax.add_patch(MPoly(list(g.exterior.coords), closed=True, fc="white", ec=("#d0261c" if (px > 0 or d.slot_angle(px, pz) is not None) else "#1f3358"), lw=(2.2 if (px > 0 or d.slot_angle(px, pz) is not None) else 1.3)))
for i, x in enumerate(d.HOLE_X):
    ax.add_patch(Circle((x, d.ARM_ZC), d.HANDLE_HOLE / 2, fc="white", ec="#1f3358", lw=1.1))
    if i % 2 == 0:
        ax.text(x, d.ARM_ZC + 20, f"{i+1}", ha="center", fontsize=7.5, color="#1f3358")
for (x, z), n in zip(d.SPACERS, labels):
    ax.add_patch(Circle((x, z), d.BOLT_HOLE / 2, fc="white", ec="#a06a00", lw=1.5))
    ax.text(x, z - 14, n.split()[0], ha="center", va="top", fontsize=8, color="#a06a00", fontweight="bold")
for xl in d.LINK_X:
    ax.add_patch(plt.Rectangle((xl - (2 * d.HOLE_PITCH - d.HANDLE_HOLE) / 2, d.ARM_ZC - 25), 2 * d.HOLE_PITCH - d.HANDLE_HOLE, 50, fc="#f4a742", ec="none", alpha=0.35, zorder=1))
for g in d._logo_cuts(False):          # empty while the logo is switched off
    ax.add_patch(MPoly(list(g.exterior.coords), closed=True, fc="white", ec="#1f3358", lw=0.8, zorder=2))
ax.plot([0, 0], [-170, 70], color="#888", lw=0.8, ls="-.")
ax.plot([d.X_FACE, d.X_FACE], [-170, 70], color="#c33", lw=0.8, ls="--")
ax.text(d.X_FACE + 3, 84, "rack face (x = 38.1)", color="#c33", fontsize=8, va="bottom")

def hdim(x0, x1, y, text, dy=-10, color="#222", fs=9):
    ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", color=color, lw=1))
    ax.text((x0 + x1) / 2, y + dy, text, ha="center", va="top" if dy < 0 else "bottom", fontsize=fs, color=color)
def vdim(z0, z1, x, text, dx=-8, color="#222", fs=9, rot=90):
    ax.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", color=color, lw=1))
    ax.text(x + dx, (z0 + z1) / 2, text, ha="right" if dx < 0 else "left", va="center", fontsize=fs, color=color, rotation=rot)

hdim(pts[0][0], pts[1][0], -192, f'{(pts[1][0]-pts[0][0]):.1f} mm  ({inch(pts[1][0]-pts[0][0]):.2f}")  overall length')
hdim(d.REAR_X, 0, -176, f"{-d.REAR_X:.1f} mm", fs=8)
hdim(0, d.ROOT_FRONT_X, -158, f"{d.ROOT_FRONT_X:.0f} mm", fs=8)
hdim(d.ROOT_FRONT_X, d.X_HAUNCH, -140 + 0, f"haunch\n{d.X_HAUNCH - d.ROOT_FRONT_X:.0f} mm", dy=-4, fs=8)
hdim(0, d.HOLE_X[0], d.ARM_ZC + 48, f"{d.HOLE_X[0]:.1f} mm to hole 1", dy=3, fs=8)
hdim(d.HOLE_X[0], d.HOLE_X[-1], d.ARM_ZC + 66, f"{len(d.HOLE_X)} handle holes, {d.HOLE_PITCH:.1f} mm ({d.HOLE_PITCH/IN:.1f}\") apart:  {d.HOLE_X[-1]-d.HOLE_X[0]:.1f} mm ({(d.HOLE_X[-1]-d.HOLE_X[0])/IN:.1f}\") first to last", dy=3, fs=9)
hdim(d.HOLE_X[-1], pts[1][0], d.ARM_ZC + 30, f"{pts[1][0]-d.HOLE_X[-1]:.1f}", dy=3, fs=8)
vdim(d.LOW_Z, d.TOP_Z, d.REAR_X - 18, f"{d.TOP_Z-d.LOW_Z:.1f} mm  ({inch(d.TOP_Z-d.LOW_Z):.2f}\")", dx=-6)
vdim(d.ARM_BOT, d.TOP_Z, pts[1][0] + 22, f"{d.ARM_H:.1f} mm  (3.00\")", dx=8, rot=90)
vdim(d.PIN_ZS[0], d.PIN_ZS[2], 40, "2 x 50.8 mm\n(2\" pitch)", dx=8, fs=8, rot=0)
vdim(d.ARM_BOT, d.ARM_ZC, d.HOLE_X[5] + 25, f"{d.ARM_ZC-d.ARM_BOT:.1f}", dx=5, fs=8, rot=0)
ax.text(pts[1][0] - 10, d.ARM_BOT - 10, f"arm bottom z = {d.ARM_BOT:.1f}", fontsize=8, color="#444", ha="right", va="top")
ax.set_xlim(-110, 990); ax.set_ylim(-215, 110); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Spotter / dip arm plate: 1/4\" A36 steel, flat, laser cut (make 2 per arm).  Origin = centre of the TOP pin hole.  Rack face at x = 38.1 mm.\n"
             f"Pin holes (5, 2\" apart; red = new or slotted): hinge dia {d.HINGE_HOLE}, round dia {d.PIN_HOLE}, 2 end slots {d.SLOT_W} x {d.SLOT_L} mm | handle holes dia {d.HANDLE_HOLE} mm ({len(d.HOLE_X)}) | spacer holes dia {d.BOLT_HOLE} mm ({len(d.SPACERS)}, gold). Full coordinate list: plate_measurements.txt", fontsize=11, loc="left")
fig.savefig(os.path.join(d.OUT, "plate_dimensions.png"), bbox_inches="tight", facecolor="white")
print("\n".join(lines))
