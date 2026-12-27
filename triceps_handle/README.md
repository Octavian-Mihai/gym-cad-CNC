# Adjustable Triceps Pushdown Handle (v5)

![The five angles](final_files/v5_laseo_grip_spacing_at_pivot.png)

A V-style cable handle with **five grip angles: 40, 70, 80, 90 and 120 degrees**. Move one bolt to another hole to change the angle. Cut and bent from 3/16 in hot-rolled steel, designed around Laseo.ca's bending rules.

![Bolt fit](final_files/v5_laseo_bolt_fit.png)

## Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | Centre bar | 170 x 30 mm, no bends, 13 mm hole for the carabiner |
| 2 | Handle strap | Identical, 6 bends each, flat length 369.7 mm |
| 1 | M10 x 35 bolt, 2 washers, nylon-insert nut | The pivot |
| 2 | Grips | 198 mm long x 25 mm diameter, M10 axle bolts |

| Angle | 40° | 70° | 80° | 90° | 120° |
|---|---|---|---|---|---|
| Distance between grips on the bolt line | 240 mm | 214 mm | 268 mm | 150 mm | 241 mm |

![Flat patterns](final_files/v5_laseo_flat_patterns_preview.png)

## Files

- `laseo_cut_files/`: clean cut-only DXFs and the bend positions
- `final_files/`: DXF, STEP and previews
- `design.py`, `asm.py`, `make_files.py`, `bolt_check.py`: parametric model. Run `python make_files.py` (needs cadquery, ezdxf, matplotlib, numpy)

## Status

The strap is about 1.55:1 wide to deep. Laseo's online tool asks for 2:1 on U-shaped parts, so it may need a manual quote.
