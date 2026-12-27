# CNC files (laser cut, A36 HRP&O): design v1.6b, 2026-12-13

**Ordering from SendCutSend? Use `../sendcutsend/` instead**: same parts, in inches, no text, sorted into one folder per
thickness, with `ORDER.md` telling you what to pick for each part. This folder (mm, with NOTE text) is for any other shop.

Everything in this folder (not `_obsolete/`) is the **current set: 29 files, 59 parts**.

- **Units and layers.** DXF units are mm. Layers: `CUT` (the cut), `BEND` (red, bend lines), `NOTE` (thickness and remarks).
- **Quantity.** The number after `_x` in a file name is how many to cut.
- **Plate thicknesses.** Two thicknesses; send them to the fabricator as two lots:
  - **1/4 in** (6.35 mm)
  - **3/16 in** (4.76 mm)
- **Regenerating.** The files are written by the scripts, so never edit them by hand. Re-run:
  - `scripts/build_multifly.py` for the attachment;
  - `scripts/build_cable_system.py` for the trolley, brackets and cartridge (it also calls `build_retractor.py`).

## 1. Multifly attachment (`build_multifly.py`)

| File | Qty | Plate | What it is | Since |
|---|---|---|---|---|
| `carriage_plate_x2.dxf` | 2 | 1/4 | straddles the upright: hitch pins, 7 tilt holes, pivot, keeper, 3 roller axles | v1.6b |
| `staple_bar_x1.dxf` | 1 | 1/4 | handle joining both hitch pins | v1.6b |
| `body_back_plate_x1.dxf` | 1 | 1/4 | the body, **2 bends**; hubs, guide rollers, stop-pin holes (tap 3/4-16), sheaves | v1.6 |
| `drum_back_flange_x2.dxf` | 2 | 3/16 | inner groove wall with the stop lug | v1.6 |
| `drum_core_x4.dxf` | 4 | 1/4 | two per drum: cable groove + ball keyhole at the zero point | v1.6 |
| `drum_disc_x2.dxf` | 2 | 1/4 | index disc, 24 holes; countersink the 4 bolt holes (front) | v1.6 |
| `arm_paddle_x2.dxf` | 2 | 1/4 | arm socket plate; countersink 2 holes (back), tap 2 plunger holes 3/4-16 | v1.5 |
| `arm_knuckle_plate_x4.dxf` | 4 | 1/4 | elbow of the two forward arms | v1.5 |
| `turn_sheave_core_x2.dxf` | 2 | 1/4 | turning sheave groove | v1.5 |
| `turn_sheave_flange_x4.dxf` | 4 | 3/16 | turning sheave flanges | v1.5 |
| `spine_cover_x1.dxf` | 1 | 3/16 | cover over the cable down the middle | v1.5 |
| `pivot_pulley_core_x2.dxf` | 2 | 1/4 | pivot pulley groove | v1.5 |
| `pivot_pulley_flange_x4.dxf` | 4 | 3/16 | pivot pulley flanges | v1.5 |

## 2. Rack cable system (`build_cable_system.py`)

| File | Qty | Plate | What it is |
|---|---|---|---|
| `cable_trolley_u_plate_x1.dxf` | 1 | 3/16 | trolley body, **2 bends** |
| `cable_trolley_backing_plate_x1.dxf` | 1 | 1/4 | behind the horn |
| `cable_horn_end_disc_x1.dxf` | 1 | 1/4 | end of the plate horn |
| `cable_top_bracket_plate_x4.dxf` | 4 | 3/16 | two per top bracket |

## 3. Retractor cartridge (`build_retractor.py`)

| File | Qty | Plate | What it is |
|---|---|---|---|
| `ret_cheek_back_x1.dxf` | 1 | 3/16 | rack-side cheek (UHMW pads glue on) |
| `ret_cheek_front_x1.dxf` | 1 | 3/16 | front cheek |
| `ret_eq_core_x1.dxf` | 1 | 1/4 | equaliser pulley groove |
| `ret_eq_flange_x2.dxf` | 2 | 3/16 | equaliser pulley flanges |
| `ret_ratchet_wheel_x2.dxf` | 2 | 1/4 | 48-tooth ratchet, stacked |
| `ret_pawl_a_x1.dxf`, `ret_pawl_b_x1.dxf` | 1 + 1 | 1/4 | the two pawls, half a tooth apart |
| `ret_reel_core_x4.dxf` | 4 | 1/4 | strap reel core |
| `ret_reel_flange_x2.dxf` | 2 | 3/16 | strap reel flanges |
| `ret_spring_hub_x3.dxf` | 3 | 3/16 | spring housing hub |
| `ret_spring_ring_x2.dxf` | 2 | 1/4 | spring housing ring |
| `ret_spring_cover_x1.dxf` | 1 | 3/16 | spring housing cover |

## Totals per plate (for the quote)

- **1/4 in: 17 files, 33 parts.**
  - Attachment: carriage x2, staple, back plate, cores x4, discs x2, paddles x2, knuckles x4, sheave cores x2, pivot cores x2.
  - Cable system and cartridge: trolley backing, horn disc, eq core, ratchets x2, pawls x2, reel cores x4, spring rings x2.
- **3/16 in: 12 files, 26 parts.**
  - Attachment: back flanges x2, sheave flanges x4, spine, pivot flanges x4.
  - Cable system and cartridge: trolley U, brackets x4, cheeks x2, eq flanges x2, reel flanges x2, spring hubs x3, spring cover.

## `_obsolete/`: do not cut

| File | Why |
|---|---|
| `drum_core_x2_v1.5.dxf` | v1.5 drum core (one per drum). v1.6 uses two per drum with the keyhole at the zero point: `drum_core_x4.dxf`. |

The scripts never delete old files. If a part is renamed or its quantity changes, the old DXF stays here until someone moves
it. After a rebuild, compare this list with the folder.
