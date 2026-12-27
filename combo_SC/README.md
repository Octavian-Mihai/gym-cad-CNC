# combo_SC: supination + hammer supported curl, one attachment

Both grips stay mounted and nothing is flipped: move your hands to switch. Pads and swivel are shared.

![Combo stable curl](previews/product/final_product.png)

![](previews/comparison/original_vs_new.png)
![](previews/comparison/pad_to_hand_distance.png)

## Distances, middle of pad to middle of fist (measured at the forearm)
| mm | Supination | Hammer | Pad vs watch band (supination / hammer) |
|---|---|---|---|
| Original brackets | 127 | 119 | overlaps by 8 / 16 |
| **New bracket** | **140** | **212** | clear by 5 / 77 |

The hammer grip is always about 72 mm further than the supination grip. That leaves 45 mm between the supination handle and
the hammer tab, the space the user needs to slide their fingers in when setting up. Watch band measured by the user: 90-110 mm from the middle of the grip.
Pad contact is assumed to be 50 mm long (8 mm of foam squash), so the 5 mm supination gap is small:
very soft foam could still touch the band.

## Bracket (left + mirrored right)
| | mm |
|---|---|
| Plate | 0.25 in (6.35) A36 HRPO, 0.96 kg each |
| Swivel hole | 11.25 square, at the origin |
| Bolt holes | 13.0, for 1/2-13 bolts |
| Pad hole (one) | 67.3 behind the swivel, 39 above it, tilted 5 deg toward the hands |
| Supination hole | 67.5 ahead, 10 above, tilted 7.2 deg away from the pads |
| Hammer tab | 76.5 past the supination hole, bent 90 deg outward with the bend line angled 3.2 deg (handle square to the forearm), 32 wide, 5 centred holes at 55.7 / 80.6 / 105.5 / 130.4 / 155.3 |
| Inside bend radius | 3.81 |

## Hammer handle spacing
![](previews/product/hammer_widths.png)

| Hole | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Grip centre to grip centre (mm) | 125 | 175 | 224 | 274 | 323 |

Pad-to-hand distance is 212-216 mm at every hole (measured hole by hole). `scripts/hammer_widths.py` checks the clearances.

## Hammer curl range of motion (simulated)
![](previews/curls/hammer_range_of_motion.png)

About 0 to 119 deg of elbow bend with the upper arms 20 deg forward; the pads stop it at the top (biceps/chest).
Upper arms vertical: only about 52 to 84 deg, because the attachment meets the body.
Elbow to grip 360 mm is measured by the user. Assumed: flexed arm 36 cm, upper arm 325 mm, body depth, pulley 0.7 m in front.
`scripts/rom_hammer.py` calculates, `scripts/rom_draw.py` draws. Animation: `previews/curls/hammer_range_of_motion.gif`.

## Supination curl range of motion (simulated)
![](previews/curls/supination_range_of_motion.png)

About 0 to 132 deg with the upper arms 20 deg forward; the pads stop it at the chest. 40 deg forward: 137 deg.
Upper arms vertical: about 31 to 121 deg. Same body sizes as above. Run `rom_hammer.py sup` and `rom_draw.py sup`.

## Credit
The original supination and hammer brackets are tranman's designs from [HomeGymDIY](https://laynemag.github.io/HomeGymDIY/handles/).
The comparison scripts need their two `-left.step` files in `reference/`; download them there, they are not copied in this repo.

## Files
- `sendcutsend/combo_SC_bracket_left.step`, `..._right.step`: order these, 1 of each.
- `cad/combo_SC_assembly.step`: with approximate swivel, handles and pads.
- `cad/combo_SC_flat_reference.dxf`: flat pattern with bend lines, reference only (assumes K = 0.42).
- `scripts/build_noflip.py` builds the bracket; `measure_points.py` and `compare_originals.py` make the pictures.
  `build_combo.py` is the archived flip design, kept because the others use its helper functions.
  `strength.py` finds the weakest cut on every load path.
- `archive/`: 129 mm versions, 160 mm flip version, 160 mm no-flip version, and `v3_two_pad_holes` (front + rear pad hole), `v4_three_hammer_holes`, `v5_five_holes_heavy` (deeper plate, 1.15 kg), `v6_no_tilt` (straight hammer tab), `v7_28mm_handles` (hammer holes 4 mm closer), `v8_31mm_finger_gap`, `proposals/` (raised tab, tilted tab and finger gap studies). Do not order from there.

## Hardware
- Rogue H-5 aluminum handles, straight, 5 in long, 1/2-13 thread, sold in pairs: **2 pairs of 32 mm** (supination, hammer)
  and **1 pair of 28.5 mm** for the pads (32 mm will not fit foam with a 28 mm bore).
- 6 x 1/2-13 bolts (H-5 hardware is a separate option). Check thread depth on the real handle before choosing bolt length.
- Rogue swivel, 7 in foam pads with about 28 mm bore (longer than the 5 in handles: use the printed spacers/end caps
  from the original parts list). The model also shows a 57 mm spacer extending the supination handles, as in the original build.

## Checked in CAD
- No clashes with any of the 5 hammer widths.
- Supination curl, 32 mm handles: 45 mm open from the handle to the hammer tab, 20 mm spare around a closed grip (25 mm of fingers).
- Hammer fist: 20 mm to the supination bar. Hammer forearm: about 9 mm under the supination bar.

![](previews/product/finger_room.png)

## Range of motion vs the original brackets (`scripts/rom_compare.py`)
| Simulated, upper arms 20 deg forward | Original | New |
|---|---|---|
| Hammer | 0 to 138 deg | 0 to 119 deg |
| Supination | 0 to 134 deg | 0 to 132 deg |

The new pads sit about 90 mm closer to the elbow in hammer (12 mm in supination), so they reach the chest sooner.

![](previews/comparison/curl_range.png)

## Triceps pushdowns vs the original brackets (`scripts/rom_pushdown.py`, `scripts/rom_pushdown_draw.py`)
High pulley, attachment turned over, pads under the forearms. Bend left at the bottom, upper arms 10 deg forward (simulated):

| Torso lean | Hammer, original | Hammer, new | Bar, original | Bar, new |
|---|---|---|---|---|
| Upright | 23 | 53 | 27 | 29 |
| 10 deg | 2 | 21 | 6 | 7 |
| 20 deg | 0 | 0 | 0 | 0 |

![](previews/comparison/pushdown_lockout.png)

Animations (new bracket, 20 deg lean, `scripts/rom_pushdown_gif.py ham|sup`): `previews/pushdowns/hammer_grip.gif`, `previews/pushdowns/bar_grip.gif`.

## Effective range of motion (`scripts/rom_effective.py ham|sup|chart`)
Where the load on the elbow is at least 25% of its peak (strong = 50%). Simulated.

| | Original | New | Strong, original | Strong, new |
|---|---|---|---|---|
| Hammer curl | 22 to 138 | 13 to 119 | 34 to 138 | 26 to 119 |
| Supination curl | 16 to 134 | 16 to 132 | 28 to 134 | 28 to 132 |
| Pushdown, hammer grip (20 deg lean) | 0 to 110 | 2 to 110 | 12 to 110 | 20 to 110 |
| Pushdown, bar grip (20 deg lean) | 0 to 110 | 0 to 110 | 18 to 110 | 18 to 110 |

![](previews/comparison/effective_range.png)

Side by side with the originals: `previews/pushdowns/hammer_grip_vs_original_tension.gif`, `previews/pushdowns/bar_grip_vs_original_tension.gif`.
Curls (`rom_effective.py curl_ham|curl_sup`): `previews/curls/hammer_vs_original_tension.gif`, `previews/curls/supination_vs_original_tension.gif`.

## Strength (hand estimate, not FEA, not certified)
At 1000 N (about 100 kg) steady cable load over both brackets, the lowest bracket safety factor is 2.0 (250 MPa yield).
This assumes the worst case: forearms 155 mm out on the pads, as with the widest hammer hole.
Pad arm 2.0, hammer tab 2.3, hammer arm 2.4, supination arm 4.5. 0.188 in steel would only reach about 1.1.
Swivel, handles and bolts are not included; Rogue's page gives no load rating for the H-5.

## Check before you order
- Mock up in cardboard or a 3D print: finger room between the grips, and pad position against the watch and elbow.
- Swivel bolt fits the 11.25 mm square. Brackets assumed 42 mm apart at the swivel.
- SendCutSend accepts all 3 bends on upload. The hammer bend is 3.2 deg out of parallel with the plate edges on purpose.
