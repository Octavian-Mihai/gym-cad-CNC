# DIY selectorized dumbbell pair, ~80 lb each

This is a pair of selectorized dumbbells that sit in a cradle. Almost everything is laser-cut steel (SendCutSend). The bought parts are a 1" knurled grip, a 1/2" rod and hardware. The plates are octagons. Each side has a **push-and-twist selector rod**: push the knob in to the number of plates you want, then twist it so a cross pin drops into a notch. Lift, and only the plates the rod passes through come with the handle.

| | **Version A** | **Version B** |
|---|---|---|
| Plates per side | 6 x 3/8" | 6 x 3/8" + 1 x 3/16" "half-step" plate at the end |
| Settings (lb, per dumbbell) | 17, 28, 38, 49, 60, 70, **81** | 18, 23.5, 29, 34, 39, 45, 50, 55, 60, 66, 71, 76, 81.5, **87** |
| Step | ~10.6 lb | ~5.3 lb |
| Length | 356 mm (14.0") | 375 mm (14.8") |
| How you set it | 2 knobs (one each side) | 2 knobs + 2 spring plungers (in = +5 lb) |

| Version A | Version B |
|---|---|
| ![A](previews/A1_hero.png) | ![B](previews/B1_hero.png) |
| ![A lifted](previews/A2_lifted_3_plates.png) | ![B lifted](previews/B2_lifted_3_plates.png) |

More renders: `previews/A4_callouts.png`, `B4_callouts.png` (what's what), `*_exploded.png`, `*_side_ortho.png`, `A_flat_parts.png`, `B_flat_parts.png`.

## Why there is no "dial" version
The first sketch had a dial-and-cam option (B in `previews/00_concept_options.png`). I checked it before modelling (the numbers are in the chat log): plates lift straight up out of a slot that is open at the top, so one turning disc per plate can only manage 13 sequential settings with about 3 mm of hook. That hook bears at a shallow angle, so it pushes the plate sideways instead of carrying it. **It is not safe, so it was dropped.** A true one-dial design would need a spring latch on every plate. It would be by far the most expensive, and the riskiest to build yourself. Version B gets you the 5 lb steps instead.

## Which costs more?
**B costs a little more than A, roughly +10%.** In both versions the 24 main 3/8" plates are most of the SendCutSend bill. B adds 4 thin 3/16" plates and 4 spring plungers, and its spines, caps and cradle parts are slightly longer. Everything else is the same part. For exact prices, drag the DXFs from `sendcutsend/` into SendCutSend's instant quote. They are in **mm**, so set the units to mm.

## How it works
- **Hub** (1/4", orange, inner) and **end cap** (3/16", orange, outer) are the handle's two octagons. The grip is bolted between the hubs with a 3/8-16 flat-head screw into each tapped end.
- **Spine** (3/8", grey): passes through a slot in the hub and end cap and is pinned on both. It runs through the top U-slot of every plate. Its **teeth hang down into the 5 mm gaps** between plates, so a selected plate can't slide off the rod, even when you hold the dumbbell vertical. When you lift, the teeth slide straight up out of the gaps of the plates you didn't select.
- **Selector rod** (1/2", red) runs from under the grip through the hub and into the plates. Push in N clicks and N plates are selected. The rod sits 3" below the grip centre (Z -75 mm), under your fist. The left and right rods are offset front and back, so the two knobs pass each other.
- **Selector rail** (1/4", yellow, one bend) is bolted to the hub's grip-side face. It has a track with **one notch per setting**. Rotating the knob drops the 1/4" cross pin into the notch, which locks the rod's position.
- **B only:** the **half-step plate** (3/16", green) sits between the last main plate and the end cap. It has its own **spring plunger** on the end cap. Plunger in = it rides along.
- **Cradle**: a base plate with notched rails that hold every plate, the hub and the cap at exact spacing, so the rod holes line up when you put the dumbbell down.

## Parts

### SendCutSend (quantities are for the **pair**)
| File | Material | Qty |
|---|---|---|
| `AB_main_plate_3-8in_qty24.dxf` | 3/8" mild steel | 24 |
| `AB_hub_1-4in_qty4.dxf` | 1/4" | 4 |
| `AB_selector_rail_1-4in_qty4_mirror2_BENT.step` | 1/4", 1 bend (upload the STEP; order 2 as-is and 2 mirrored) | 4 |
| `A_spine_3-8in_qty4.dxf` / `B_spine_…` | 3/8" | 4 |
| `A_end_cap_3-16in_qty4.dxf` / `B_end_cap_…` | 3/16" | 4 |
| `A_cradle_rail_1-4in_qty8.dxf` / `B_cradle_rail_…` | 1/4" | 8 |
| `A_cradle_base_3-16in_qty2.dxf` / `B_cradle_base_…` | 3/16" | 2 |
| `B_half_step_plate_3-16in_qty4.dxf` (B only) | 3/16" | 4 |

### Bought (Amazon or a hardware store), for the pair
| Part | Qty | Note |
|---|---|---|
| 1" knurled steel grip bar (e.g. a standard 1" dumbbell handle), cut to **125 mm** | 2 | drill and tap both ends 3/8-16 x 20 mm |
| 3/8-16 x 3/4" flat-head screws + blue Loctite | 4 | grip to hubs (countersink the hubs: tick "countersink" at SCS) |
| 1/2" precision-ground rod (1045 or stainless), cut to **119 mm** | 4 | chamfer the tip; tap the tail 5/16-18 for the knob |
| Round knob, 5/16-18 threaded, about 1" diameter | 4 | |
| 1/4" x 1-3/4" roll pin | 4 | cross pin, 8 mm from the rod tail |
| 1/4" clevis pins + R-clips (or hitch pins) | 8 | spine tabs, 2 per spine |
| 1/4-20 x 3/4" flat-head screws + nylock nuts | 8 | rail feet to hubs |
| **B only:** 1/2" pull-knob spring plunger with flange | 4 | 2 x 1/4" bolts each to the end cap |
| Rubber feet | 8 | cradle |

## Check before you order
1. **Hand room.** The grip is 125 mm (4.9") between the hubs. The knobs sit about 3" below the grip centre, and the spine tabs stick 12 mm into the grip area above it. Hold a 1" bar and check that your fist clears both.
2. **SCS feature rules.** The spine teeth are 4.5 mm wide in 3/8" plate, which is narrower than the plate is thick. If SCS flags them, widen `GAP` (for example to 6 mm). That adds about 12 mm to the length.
3. **Rail strength.** At 81 lb the rail is the most loaded part: the rod is a cantilever from the hub and the rail takes the reaction. 1/4" is estimated at about 75 MPa. If you want more margin, go to 3/8" (`RAIL_T`).
4. **Fit test first.** Order 2 plates, 1 hub, 1 spine and 1 rail cradle section, then check rod alignment and how the plates lift out before you order all 24 plates.
5. **Weights are ±3%** (steel density, laser kerf). B's top setting is 87 lb. To make 80 the top, set `N = 5` and keep the half-step plate.
6. **Safety.** Test every setting over a mat at low height before training. Check the cross pin is in its notch before every lift. Never change settings while the dumbbell is out of the cradle. Deburr all edges and coat the plates (powder coat or zinc).

## Rebuild
All dimensions are named constants at the top of the script (mm):
```bash
../multifly_rack/.venv/bin/python scripts/build_dumbbell.py          # everything incl. STEP
../multifly_rack/.venv/bin/python scripts/build_dumbbell.py --quick  # skip STEP
```
`cad/A_dumbbell_in_cradle.step` and `cad/B_dumbbell_in_cradle.step` contain the full assemblies.
