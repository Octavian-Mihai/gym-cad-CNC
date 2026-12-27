# combo_SC: supination + hammer supported curl, one attachment

Both grips stay mounted and nothing is flipped: move your hands to switch. Pads and swivel are shared.

![](previews/2_original_vs_new.png)
![](previews/1_pad_to_hand_red_points.png)

## Distances, middle of pad to middle of fist (measured at the forearm)
| mm | Supination | Hammer | Pad vs watch band (supination / hammer) |
|---|---|---|---|
| Original brackets | 127 | 119 | overlaps by 8 / 16 |
| **New, pads in front hole** | **140** | **196** | clear by 5 / 61 |
| **New, pads in rear hole** | **160** | **216** | clear by 25 / 81 |

The hammer grip is always 56 mm further than the supination grip. That gap is what your fingers need between the two
handles, so it cannot shrink much more. Watch band measured by the user: 90-110 mm from the middle of the grip.
Pad contact is assumed to be 50 mm long (8 mm of foam squash), so the 5 mm gap in the front hole is small:
very soft foam could still touch the band.

## Bracket (left + mirrored right)
| | mm |
|---|---|
| Plate | 0.25 in (6.35) A36 HRPO, 0.86 kg each |
| Swivel hole | 11.25 square, at the origin |
| Bolt holes | 13.0, for 1/2-13 bolts |
| Pad holes | 67.3 and 87.3 behind the swivel, 39 above it, tilted 5 deg toward the hands |
| Supination hole | 67.5 ahead, 10 above, tilted 7.2 deg away from the pads |
| Hammer tab | 58 past the supination hole, bent 90 deg outward, 3 width holes at 55.7 / 80.6 / 105.5 |
| Inside bend radius | 3.81 |

## Hammer curl range of motion, front hole (simulated)
![](previews/4_hammer_range_of_motion.png)

About 0 to 123 deg of elbow bend with the upper arms 20 deg forward; the pads stop it at the top (biceps/chest).
Rear hole: about 118 deg. Upper arms vertical: only about 36 to 96 deg, because the attachment meets the body.
Elbow to grip 360 mm is measured by the user. Assumed: flexed arm 36 cm, upper arm 325 mm, body depth, pulley 0.7 m in front.
`scripts/rom_hammer.py` calculates, `scripts/rom_draw.py` draws. Animation: `previews/4_hammer_range_of_motion.gif`.

## Supination curl range of motion, front hole (simulated)
![](previews/5_supination_range_of_motion.png)

About 0 to 132 deg with the upper arms 20 deg forward; the pads stop it at the chest. 40 deg forward: 137 deg.
Upper arms vertical: about 28 to 121 deg. Rear hole: about 130 deg. Same body sizes as above. Run `rom_hammer.py sup` and `rom_draw.py sup`.

## Front vs rear pad hole (simulated, user's 360 mm elbow to grip)
![](previews/8_front_vs_rear_hole.png)

| Top of the curl, by upper arm tilt | 0 deg | 15 deg | 20 deg | 30 deg | 40 deg |
|---|---|---|---|---|---|
| Hammer, front | 96 | 118 | **123** | 126 | 126 |
| Hammer, rear | 80 | 113 | **118** | 119 | 119 |
| Supination, front | 121 | 130 | **132** | 135 | 137 |
| Supination, rear | 115 | 127 | **130** | 134 | 136 |

From 20 deg forward all four start at a straight arm. Pictures: `6_hammer_rear_hole...`, `7_supination_rear_hole...`.
Run `rom_draw.py ham rear`, `rom_draw.py sup rear`, `rom_compare.py`.

## Files
- `sendcutsend/combo_SC_bracket_left.step`, `..._right.step`: order these, 1 of each.
- `cad/combo_SC_assembly.step`: with approximate swivel, handles and pads (pads in the front hole).
- `cad/combo_SC_flat_reference.dxf`: flat pattern with bend lines, reference only (assumes K = 0.42).
- `scripts/build_noflip.py` builds the bracket; `measure_points.py` and `compare_originals.py` make the pictures.
  `build_combo.py` is the archived flip design, kept because the others use its helper functions.
- `archive/`: 129 mm versions, 160 mm flip version, 160 mm no-flip version. Do not order from there.

## Hardware
- Rogue H-5 aluminum handles, straight, **28.5 mm**, 5 in long, 1/2-13 thread, sold in pairs: **3 pairs**
  (supination, hammer, pads). 32 mm supination or hammer handles take up the finger room this layout depends on.
- 6 x 1/2-13 bolts (H-5 hardware is a separate option). Check thread depth on the real handle before choosing bolt length.
- Rogue swivel, 7 in foam pads with about 28 mm bore (longer than the 5 in handles: use the printed spacers/end caps
  from the original parts list). The model also shows a 57 mm spacer extending the supination handles, as in the original build.

## Checked in CAD
- No clashes at either pad hole with any of the 3 hammer widths.
- Supination fist (25 mm of fingers around the grip): 4 mm to the hammer tab, 5 mm to the hammer handle. **Snug.**
- Hammer fist: 6 mm to the supination bar. Hammer wrist: 12 mm under the supination bar.

## Strength (hand estimate, not FEA, not certified)
At 1000 N (about 100 kg) steady cable load over both brackets, the lowest bracket safety factor is 2.4 (250 MPa yield).
Swivel, handles and bolts are not included; Rogue's page gives no load rating for the H-5.

## Check before you order
- Mock up in cardboard or a 3D print: finger room between the grips, and pad position against the watch and elbow.
- Swivel bolt fits the 11.25 mm square. Brackets assumed 42 mm apart at the swivel.
- SendCutSend accepts all 3 bends on upload.
