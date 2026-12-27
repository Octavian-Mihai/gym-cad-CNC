# modified_v_grip: pin-adjusted 70 / 90 / 120 deg hinge for the Rogue Rotating V-Grip

Keeps Rogue's hub and handles, replaces the two side brackets. **Do not order until the measurements below are confirmed.**

![](previews/hinge_three_angles.png)
![](previews/pin_positions.png)

To change angle: hold the handle, pull the pin, swing, push the pin through the next pair of lined-up holes. Same hole on both sides.

## Steel: two versions
| | 1/4 in 4130 chromoly | 5/16 in mild steel |
|---|---|---|
| Files | `sendcutsend/` | `local_shop_5-16/` |
| Who can make it | SendCutSend lists it as bendable | Not SendCutSend (N/A) or Laseo (stops at 1/4 in); needs a local press brake |
| Yield used | 435 MPa (SendCutSend's typical figure) | 250 MPa |
| Lowest plate safety factor away from the hub (120 deg) | 3.5 | 2.5 |
| Width 70 / 90 / 120 | 374 / 419 / 468 mm | 393 / 439 / 490 mm |
| Grip centre above hub axis 70 / 90 / 120 | -14 / -4 / +16 mm | -19 / -8 / +13 mm |
| Four new parts | 1.3 kg | 1.8 kg |

Rogue's own is 366 mm wide at 90 deg. The 5/16 in bend radius (8 mm) and K (0.40) are guesses: get the shop's numbers, edit
`VARIANTS` in `scripts/hinge.py`, re-export.

## Parts
| Qty | Part |
|---|---|
| 2 | base (same part both sides, one turned 180 deg) |
| 2 | arm (same) |
| 2 | M10 x 35 bolt, class 8.8, with nylon-insert nut (5/16 in version: M10 x 40) |
| 2 | thin M10 washer, 0.8 mm thick, 20 mm OD, between base and arm |
| 2 | 5/16 in ball-lock quick-release pin, usable length at least 14 mm (5/16 in version: 17 mm) |
| 2 | 1/16 in washers for 1/2 in bolt, under the handle bolts (1/4 in version only: plate is 1.6 mm thinner than Rogue's) |
| reuse | Rogue hub, hub bolts, handles, handle bolts, end caps |

Use a positive-locking pin, not a plain or friction pin: if it falls out, the handle swings freely.

## Measure on the real V-Grip first
V-Grip not bought yet (2026-12-26), so the sizes below are assumed. **Print [measuring_checklist.pdf](measuring_checklist.pdf)** when it arrives: it has limits and fixes for each size.

1. **Square hole**: 11.25 mm assumed, taken from the older Rogue swivel brackets in `combo_SC`. Not confirmed for this hub.
2. **Square's angle** to the bracket: assumed square to it. Any twist tilts the whole hinge.
3. **Length of the square stub.** If it is longer than the plate, the hub bolt will not clamp: add a washer.
4. **Gap between brackets**: 42 mm assumed.
5. **Handle bolt**: 1/2-13 assumed (13 mm hole); check it does not bottom out.
6. **Carabiner**: the new bases stand straight up beside it, so at most about 40 mm wide if it can turn sideways.

## Checked in CAD (`scripts/check.py`)
- Pin passes through both plates at all 3 angles; no clashes; arm swings from 70 to 120 without touching the base (0.4-0.5 mm minimum).
- Hub eye and an 18 mm wide carabiner turn a full 360 deg.
- Fist (76 mm diameter stand-in): at least 8 mm to the arm. **Tightest spot: 3 mm to the base at 70 deg** in the 1/4 in version (9 mm in 5/16).
- Bend deduction 0.432 in vs 0.4335 in SendCutSend's table; holes about 20 mm from the bend line; relief at both bends.

## Strength (`scripts/fea.py`, linear FE, not certified)
500 N per hand (about 100 kg on the cable), steady, shared equally. Joints treated as solid.
- 1/4 in 4130: 110 / 111 / 125 MPa at 70 / 90 / 120. 5/16 in mild: 82 / 89 / 100 MPa.
- These leave out the hottest 10 mm3. Small spots are higher: 186 MPa in the relief-slot corner and about 139 MPa around the hub hole (4130, 120 deg).
- Grip moves about 0.6 mm (4130) or 0.5 mm (5/16) under that load, plus pin play.
- Same shape in ordinary 1/4 in A36 would be about 2.0.
- An earlier version with a short bend reached yield at 120 deg; the bend now runs most of the base height.
- Not covered: Rogue's hub and bolts, dropped or jerked loads, one-handed use, fatigue.

## Files
- `sendcutsend/`, `local_shop_5-16/`: bent STEP parts, order 2 of each
- `cad/`: 90 deg assembly, flat DXFs for reference only (no bend lines or bend direction)
- `scripts/`: `hinge.py` (all sizes), `check.py`, `export.py`, `render.py`, `fea.py`. Run with `../multifly_rack/.venv/bin/python scripts/export.py [local_5-16_mild]`.
  `fea.py solve` also needs gmsh and scikit-fem, which are not in that environment.
- `archive/`: the concept study (swap brackets vs hinge)
