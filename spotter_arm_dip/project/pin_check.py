"""Pin and hole placement check for the dip/spotter arm (version 2 candidate)."""
import math
import cadquery as cq
from shapely.geometry import Polygon, Point
import build_dip_arm as d

IN = 25.4
pz = d.PIN_ZS[2]                                  # bottom pin = the hinge
print("=== 1. WHERE EACH PIN HOLE LANDS WHEN THE ARM FOLDS DOWN ON THE BOTTOM PIN (rack hole column is x = 0, holes every 50.8 mm) ===")
for (x, z) in d.PIN_HOLES:
    dx, dz = x - 0.0, z - pz
    xf, zf = dz, pz - dx                          # 90 deg swing, tip going down
    on_col = abs(xf) < 0.01
    pitch_ok = abs(((-zf) / 50.8) - round((-zf) / 50.8)) < 0.001
    tag = ("NEW  " if x > 0 else "     ")
    print(f"  {tag}hole at ({x:6.1f},{z:7.1f}) -> folded ({xf:6.1f},{zf:7.1f})   on the rack column: {'yes' if on_col else 'no '}  on a 2 in rack hole: {'yes' if (on_col and pitch_ok) else 'no '}")

print("\n=== 2. METAL AROUND EVERY PIN HOLE (plate outline, other holes) ===")
outline = Polygon(d.plate_pts()).buffer(-25).buffer(25).buffer(150).buffer(-150)       # same rounding as the cut file
geoms = {("pin", x, z): d.pin_hole_geom(x, z) for (x, z) in d.PIN_HOLES}
geoms.update({("handle", x, d.ARM_ZC): Point(x, d.ARM_ZC).buffer(d.HANDLE_HOLE / 2, 48) for x in d.HOLE_X})
geoms.update({("spacer", x, z): Point(x, z).buffer(d.BOLT_HOLE / 2, 48) for (x, z) in d.SPACERS})
for (x, z) in d.PIN_HOLES:
    g = geoms[("pin", x, z)]
    edge = outline.exterior.distance(g)
    web = min(g.distance(og) for k, og in geoms.items() if k != ("pin", x, z))
    kind = "slot" if d.slot_angle(x, z) is not None else "round"
    print(f"  {kind:5s} hole ({x:6.1f},{z:7.1f}): {edge:5.1f} mm to the plate edge, {web:5.1f} mm to the nearest other hole")

print("\n=== 3. HITCH PIN FIT ===")
stack = d.GAP + 2 * d.T
print(f"  stack the pin crosses: {d.GAP:.0f} mm gap + 2 x {d.T:.2f} mm plates = {stack:.1f} mm; 4.5 in pin = 114.3 mm -> sticks out {(114.3 - stack)/2:.1f} mm each side (room for the clip)")
print(f"  pin 5/8 in = {d.PIN_D:.3f} mm: hinge hole {d.HINGE_HOLE} mm ({(d.HINGE_HOLE - d.PIN_D)/2:.2f} mm per side), round holes {d.PIN_HOLE} mm ({(d.PIN_HOLE - d.PIN_D)/2:.2f} mm per side), end slots {d.SLOT_W} x {d.SLOT_L} mm (+/-{(d.SLOT_L - d.SLOT_W)/2:.1f} mm travel along the line)")

print("\n=== 4. 'CROSSMEMBER' MODE: arm lies along a 3x3 in rail with the three bottom-row holes pinned to it ===")
parts, bad = d.build()
rail = cq.Solid.makeBox(1500, d.UP, d.UP, cq.Vector(-300, -d.UP / 2, pz - d.UP / 2))       # solid 3x3 rail, pin row on its centre line
hits = []
for name, shp, _ in parts:
    if name.startswith(("rack_upright", "hitch_pin", "plate", "mutant", "knurled")):
        continue
    v = shp.intersect(rail).Volume()
    if v > 1.0:
        hits.append((name, round(v)))
print("  parts that would hit the rail:", hits if hits else "none (every spacer tube clears the rail)")
tubes = [(n, x, z) for n, (x, z) in zip(d.SPACER_NAMES, d.SPACERS)]
low = min(z + d.SPACER_OD / 2 for n, x, z in tubes)
top_of_rail = pz + d.UP / 2
closest = min(tubes, key=lambda r: r[2])
print(f"  closest spacer to the rail top: {closest[0]} - its tube bottom is {(closest[2] - d.SPACER_OD/2) - top_of_rail:.1f} mm above the rail's top face")
rail_span_needed = (d.X_TIP - d.REAR_X)
print(f"  the plate is {rail_span_needed/IN:.1f} in long, so you need about that much free crossmember length (plus handle clearance)")

print("\n=== 5. LOCK PIN + SWING ===")
print("  parts overlapping in the assembly:", bad if bad else "none")
