# Spotter / Dip Arm (v2)

![Spotter / dip arm](project/dip_arm/views/clean/2_iso_front_left.png)

A fold-down arm for a 3x3 in rack (5/8 in holes, 2 in pitch), made from flat laser-cut A36 plate with no bends. One pair of arms does three jobs:

- **Spotter arm**: the bar rests on the top edge, up to 22 in out.
- **Dip station**: 1 in thread handles go sideways through both plates, at almost any spread.
- **Neutral-grip pull-ups**: pinned to a top crossmember.

| | |
|---|---|
| Plate | 1/4 in A36 HRP&O, 800 x 187 mm, about 8.3 lb each |
| Per arm | 2 identical plates straddling the upright (4 plates for a pair) |
| Handle holes | 21 holes, 27 mm, on a 1 in pitch |
| Pins | 5/8 in x 4.5 in hitch pins |
| Fold-down | Pull the top and middle pins and swing the arm on the bottom pin |

![Fold-down animation](project/dip_arm/swing_simulation.gif)

| Side | Folded down | Dimensions |
|---|---|---|
| ![Side](project/dip_arm/views/clean/1_side_view.png) | ![Folded](project/dip_arm/views/clean/4_folded_down.png) | ![Dimensions](project/dip_arm/plate_dimensions.png) |

## Also in this folder: cable + landmine attachment

Two identical bent 0.187 in plates, 30 in long, with handle holes every inch and a landmine hole.

![Cable and landmine attachment](project/flat_dual_tab/views_handles/clean/3_iso_front_left_full.png)

## Files

| Path (in `project/`) | What it is |
|---|---|
| `dip_arm/plate.dxf`, `dip_arm/assembly.step` | Current v2 cut file and 3D model |
| `dip_arm/load_estimate.txt` | Load tables and assumptions |
| `flat_dual_tab/plate_bent_x2.dxf` | Cable + landmine attachment, order 2 |
| `releases/dip_arm_v1/` | Frozen v1 |
| `spotter_arm/` | Earlier 24 in arm, superseded |

## Rebuild

```bash
cd project
pip install -r requirements.txt
python build_dip_arm.py
```

**Not certified.** All strength numbers are hand or finite-element estimates.
