# combo_SC: supination + hammer supported curl, one attachment

Both grips stay mounted. **Turn the attachment over to change grip.** Pads and swivel are shared.

| Supination side | Hammer side (flipped over) |
|---|---|
| ![](previews/1_supination_mode.png) | ![](previews/2_hammer_mode.png) |

Based on `angled-supported-curl-bracket-v6-left.step` and `hammer-supported-curl-bracket-vf-angled-pads-left.step`.

## Current size: 160 mm pad to supination grip
Set from an attachment the user tried and liked (160 mm, middle of pad to middle of grip). The first design was 129 mm,
which put the pad on an Apple Watch; it is kept in `archive/v1_129mm/`.

![](previews/8_pad_to_hand_red_points.png)

## Originals vs flip vs no-flip
![](previews/6_original_vs_flip_vs_noflip.png)

| | Originals (sup / hammer) | Flip (sup / hammer) | No-flip (sup / hammer) |
|---|---|---|---|
| Pad to hand at the forearm, mm | 127 / 119 | **160 / 159** | 160 / **228** |
| Pad edge to typical watch zone, mm (estimate) | overlaps | 13 / 12 clear | 13 / 81 clear |
| Swivel above top of forearm, mm | 4 / -12 | **53 / 33** | 4 / 4 |
| Lowest bracket safety factor at 1000 N (hand estimate) | not calculated | 2.3 | 2.2 |
| Weight per bracket, kg | 0.32 / 0.63 | 0.66 | 0.87 |

**No-flip version** (`noflip/`, `scripts/build_noflip.py`): v6 supination layout with the pad moved back 31 mm, and the hammer tab 70 mm past the supination bar.
Both grips are used the same way up. Clearances in CAD: supination fist 9 mm to the tab and 14 mm to the hammer handle;
hammer wrist about 9 mm under the supination bar. The idle hammer handles hang below your hands, toward your thighs at the
bottom of a supinated curl. The two bracket tips are 11 mm apart with the assumed 42 mm swivel width.

Pad to hand is measured where the forearm crosses, 88 mm out from the plate (`scripts/measure_points.py`).
The watch zone is assumed to be 80-122 mm behind the middle of the fist: measure yours.

Regenerate the sheet with `scripts/compare_originals.py` (originals are copied in `reference/`).
The rest of this README describes the **flip** version.

## Bracket (left + mirrored right)
| | mm |
|---|---|
| Plate | 6.35 (1/4 in) A36, 0.66 kg each |
| Swivel hole | 11.25 square, at the origin |
| Bolt holes | 13.0 (1/2 in bolts) |
| Pad hole | 68 behind the swivel, 10 below it, tilted 5 deg toward the hands |
| Supination hole | 87 ahead, 39 below, tilted 7.2 deg away from the pads |
| Hammer tab | above the supination hole, bent 90 deg outward, 3 width holes at 55.7 / 80.6 / 105.5 |
| Inside bend radius | 3.81 |

("Below" is in supination mode. Hole sizes, tilts and hammer widths follow the two source brackets.)

## Files
- `sendcutsend/combo_SC_bracket_left.step`, `..._right.step`: order these, 1 of each, 1/4 in A36.
- `cad/combo_SC_assembly.step`: everything together. Swivel, grips and pads are approximate stand-ins.
- `cad/combo_SC_flat_reference.dxf`: flat pattern with bend lines, reference only (assumes K = 0.42).
- `scripts/build_combo.py` (all dimensions at the top), `scripts/render_combo.py`.

## Hardware per attachment
Rogue V-Bar swivel; **2 pairs** of 32 mm handles (one per grip); 1 pair of 28.5 mm handles + 7 in foam pads;
1/2-13 bolts. The two hammer bolts need **low button heads** (about 6.7 mm tall): they sit above your fingers in supination mode.

Assembly order: hammer handles first, then supination handles (the supination bar blocks the hammer bolts), then the swivel.
Changing hammer width means taking the supination handle off.

## Checked in CAD
- No clashes between parts, at any of the 3 hammer widths.
- Supination fist (25 mm of fingers around the grip): 5 mm to the hammer bolt head, 12 mm to the bracket.
- Hammer fist: 44 mm to the idle supination bar, 80 mm to the pad.
- Swivel eye can turn through 180 deg between the brackets (27 mm minimum gap, approximate swivel).

## Strength (hand estimate, not FEA, not certified)
At 1000 N (about 100 kg) steady cable load split over both brackets, worst stress is 107 MPa in the pad arm:
safety factor 2.3 on 250 MPa yield. Swivel, handles and bolts are not included.

## Known trade-offs
1. **Idle hammer handles point at your upper chest / chin at the top of a supinated curl.** Rough geometry says the tips
   reach the shoulder plane near 130-140 deg of elbow bend. Shorter hammer handles (about 105 mm) help; mock it up first.
2. **Pads can lift near the bottom of the curl.** The swivel sits higher over the forearm than on the old brackets, so the
   pads stay loaded only while the cable is within about 66 deg (supination) or 53 deg (hammer) of square to the forearm.

## Check before you order
- Your swivel turns through 180 deg between the brackets, or unclip it to flip. Its square bolt fits 11.25 mm.
- Swivel width: 42 mm assumed between brackets. Pads: 85 mm outside diameter assumed; this sets the hammer grip height.
- Print or cut a cardboard/3D-printed mock-up and try both grips, watching items 1 and 2 above.
- SendCutSend accepts all 3 bends on upload.
