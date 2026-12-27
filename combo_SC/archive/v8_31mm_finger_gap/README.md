# combo_SC: supination + hammer supported curl, one attachment

Both grips stay mounted and nothing is flipped: move your hands to switch. Pads and swivel are shared.

![](previews/2_original_vs_new.png)
![](previews/1_pad_to_hand_red_points.png)

![](previews/6_final_product.png)

## Distances, middle of pad to middle of fist (measured at the forearm)
| mm | Supination | Hammer | Pad vs watch band (supination / hammer) |
|---|---|---|---|
| Original brackets | 127 | 119 | overlaps by 8 / 16 |
| **New bracket** | **140** | **198** | clear by 5 / 63 |

The hammer grip is always about 59 mm further than the supination grip. That gap is what your fingers need between the two
handles, so it cannot shrink much more. Watch band measured by the user: 90-110 mm from the middle of the grip.
Pad contact is assumed to be 50 mm long (8 mm of foam squash), so the 5 mm supination gap is small:
very soft foam could still touch the band.

## Bracket (left + mirrored right)
| | mm |
|---|---|
| Plate | 0.25 in (6.35) A36 HRPO, 0.91 kg each |
| Swivel hole | 11.25 square, at the origin |
| Bolt holes | 13.0, for 1/2-13 bolts |
| Pad hole (one) | 67.3 behind the swivel, 39 above it, tilted 5 deg toward the hands |
| Supination hole | 67.5 ahead, 10 above, tilted 7.2 deg away from the pads |
| Hammer tab | 63 past the supination hole, bent 90 deg outward with the bend line angled 3.2 deg (handle square to the forearm), 32 wide, 5 centred holes at 55.7 / 80.6 / 105.5 / 130.4 / 155.3 |
| Inside bend radius | 3.81 |

## Hammer handle spacing
![](previews/7_hammer_widths.png)

| Hole | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Grip centre to grip centre (mm) | 129 | 178 | 228 | 277 | 327 |

Pad-to-hand distance is 199-203 mm at every hole (measured hole by hole). `scripts/hammer_widths.py` checks the clearances.

## Hammer curl range of motion (simulated)
![](previews/4_hammer_range_of_motion.png)

About 0 to 122 deg of elbow bend with the upper arms 20 deg forward; the pads stop it at the top (biceps/chest).
Upper arms vertical: only about 43 to 97 deg, because the attachment meets the body.
Elbow to grip 360 mm is measured by the user. Assumed: flexed arm 36 cm, upper arm 325 mm, body depth, pulley 0.7 m in front.
`scripts/rom_hammer.py` calculates, `scripts/rom_draw.py` draws. Animation: `previews/4_hammer_range_of_motion.gif`.

## Supination curl range of motion (simulated)
![](previews/5_supination_range_of_motion.png)

About 0 to 132 deg with the upper arms 20 deg forward; the pads stop it at the chest. 40 deg forward: 137 deg.
Upper arms vertical: about 30 to 121 deg. Same body sizes as above. Run `rom_hammer.py sup` and `rom_draw.py sup`.

## Files
- `sendcutsend/combo_SC_bracket_left.step`, `..._right.step`: order these, 1 of each.
- `cad/combo_SC_assembly.step`: with approximate swivel, handles and pads.
- `cad/combo_SC_flat_reference.dxf`: flat pattern with bend lines, reference only (assumes K = 0.42).
- `scripts/build_noflip.py` builds the bracket; `measure_points.py` and `compare_originals.py` make the pictures.
  `build_combo.py` is the archived flip design, kept because the others use its helper functions.
  `strength.py` finds the weakest cut on every load path.
- `archive/`: 129 mm versions, 160 mm flip version, 160 mm no-flip version, and `v3_two_pad_holes` (front + rear pad hole), `v4_three_hammer_holes`, `v5_five_holes_heavy` (deeper plate, 1.15 kg), `v6_no_tilt` (straight hammer tab), `v7_28mm_handles` (hammer holes 4 mm closer), `proposals/` (raised and tilted tab studies). Do not order from there.

## Hardware
- Rogue H-5 aluminum handles, straight, 5 in long, 1/2-13 thread, sold in pairs: **2 pairs of 32 mm** (supination, hammer)
  and **1 pair of 28.5 mm** for the pads (32 mm will not fit foam with a 28 mm bore).
- 6 x 1/2-13 bolts (H-5 hardware is a separate option). Check thread depth on the real handle before choosing bolt length.
- Rogue swivel, 7 in foam pads with about 28 mm bore (longer than the 5 in handles: use the printed spacers/end caps
  from the original parts list). The model also shows a 57 mm spacer extending the supination handles, as in the original build.

## Checked in CAD
- No clashes with any of the 5 hammer widths.
- Supination curl, 32 mm handles: 31.6 mm open from the handle to the hammer tab, 6.6 mm spare after 25 mm of fingers.
- Hammer fist: 7 mm to the supination bar. Hammer forearm: about 10 mm under the supination bar.

![](previews/9_finger_room.png)

## Strength (hand estimate, not FEA, not certified)
At 1000 N (about 100 kg) steady cable load over both brackets, the lowest bracket safety factor is 2.0 (250 MPa yield).
This assumes the worst case: forearms 155 mm out on the pads, as with the widest hammer hole.
Pad arm 2.0, hammer tab 2.1, hammer arm 2.2, supination arm 4.5. 0.188 in steel would only reach about 1.1.
Swivel, handles and bolts are not included; Rogue's page gives no load rating for the H-5.

## Check before you order
- Mock up in cardboard or a 3D print: finger room between the grips, and pad position against the watch and elbow.
- Swivel bolt fits the 11.25 mm square. Brackets assumed 42 mm apart at the swivel.
- SendCutSend accepts all 3 bends on upload. The hammer bend is 3.2 deg out of parallel with the plate edges on purpose.
