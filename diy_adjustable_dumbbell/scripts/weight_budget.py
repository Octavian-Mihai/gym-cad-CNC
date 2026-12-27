"""Rough weight budget for a DIY 80 lb selectorized dumbbell (one dumbbell).
Plates are laser-cut mild steel, rounded rectangle face, U-slot open at the top.
All dims in inches / lb. Edit the constants and rerun.
"""
import math

STEEL = 0.2836            # lb/in^3
FACE_W, FACE_H, R = 8.0, 7.0, 1.0   # plate face, corner radius
SLOT_W, SLOT_D = 1.25, 4.0          # U-slot for the handle spine
ROD_HOLE = 0.53                     # selector rod hole (1/2" rod)

face = FACE_W*FACE_H - (4-math.pi)*R**2 - SLOT_W*SLOT_D - math.pi*(ROD_HOLE/2)**2

def plate(t):
    return face*t*STEEL

HANDLE = 15.0   # grip + spine + 2 inner hub plates + 2 end caps + rod knobs (estimate)
TARGET = 80.0

print(f"plate face area {face:.1f} in^2")
for t in (3/16, 1/4, 3/8, 1/2):
    print(f'  {t:.4f}" plate: {plate(t):.2f} lb each, {2*plate(t):.2f} lb per dumbbell step')

def schedule(t):
    step = 2*plate(t)
    n = math.ceil((TARGET-HANDLE)/step - 0.15)
    steps = [HANDLE + k*step for k in range(n+1)]
    return n, steps, n*t

for label, t in (('A: 3/8" plates (pin selector)', 3/8), ('B: 3/16" plates (dial cam)', 3/16)):
    n, steps, stack = schedule(t)
    length = 4.75 + 2*(0.5 + stack + 0.375)
    print(f"\n{label}: {n} plates/side, stack {stack:.2f}\"/side, overall length ~{length:.1f}\"")
    print("  settings: " + ", ".join(f"{s:.0f}" for s in steps))
