# Close-Grip Cable Attachment (v5)

![Close-grip handle in 3D](render_3d.png)

A close-grip cable handle cut from one piece of **3/16 in hot-rolled steel**: a centre stem for the carabiner and two angled arms for the grips. v5 reworks the original flat pattern so the bends are properly supported on Laseo's press brake (25.4 mm minimum flange, 40 mm die).

![v5 compared with the original](close_grip_v5_vs_original.png)

In the flat drawing, blue is v5, white is the original outline and red marks the bends. Only the notch corners between stem and arms changed, from a 10 mm to a 1.5 mm radius.

The arms bend down 35 degrees. The stem bends up 45 degrees and then back flat. The 3D render is folded from the v5 cut file by [`render_folded_parts.py`](../render_folded_parts.py), using the bend angles of the original part.

## Grips

Two Rogue H-5 handles (127 x 32 mm) bolt through the 1/2 in holes in the arms, on the side the stem bends toward. On the other side their tips would collide.

## Files

- `close_grip_cable_attachment_flat_3-16_v5.dxf`: v5 flat pattern
- `close_grip_cable_attachment_flat_3-16_v5b_longtab.dxf`: long-tab variant
- `build_v2.py`: rebuilds the pattern from [`close_grip_cable_attachment_flat.dxf`](../close_grip_cable_attachment_flat.dxf)

See the [Underhead Row Handle](../underhead_row_handle/) for more views of this handle style.
