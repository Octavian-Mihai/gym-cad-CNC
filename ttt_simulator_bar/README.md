# TTT Simulator Bar

![TTT bar in 3D](render_3d.png)

A one-piece triceps bar for a TTT-style movement, cut flat from **1/4 in hot-rolled steel** and folded into a U with four bends. The bend lines are slanted 15 degrees, so the legs splay as they fold.

| | |
|---|---|
| Bends | 4, all the same way: 45° then 60° on each side |
| Inside radius / K-factor | 6.909 mm / 0.379 (Laseo, 1/4 in hot-rolled) |

![Flat pattern](laseo_ttt_bar_flat_preview.png)

## Grips

The render shows two 127 x 32 mm grips (Rogue H-5 size) bolted to the outside of the legs through the 1/2 in holes. On the inside they would hit each other. Grip choice and position are my assumption; the cut file only fixes the holes.

## Files

- `laseo_ttt_bar_flat_x1.dxf`: flat cut file, order 1
- `ttt_bar_bend_positions.txt`: bend positions and angles
- `unfold_ttt.py`: unfolds the 3D source DXF in [`final files/`](../final%20files/) into the flat pattern

The 3D render is folded from the flat cut file by [`render_folded_parts.py`](../render_folded_parts.py).
