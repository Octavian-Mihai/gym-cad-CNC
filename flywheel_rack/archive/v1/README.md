# Rack flywheel, carriage v1

This is a steel, bolt-together flywheel trainer for a **3x3" rack with 5/8" holes on 2" centres**. The whole unit slides up and down the upright and locks at any hole with **one 5/8" magpin**. To move it, hold the orange D-handle with one hand and pull the pin with the other. It has no rollers and no trolley; a bent steel saddle lined with UHMW tape slides on the upright.

It's a metal rework of the DesignBuildLift wooden rack flywheel. The idea is the same: a shaft on two pillow blocks, standard 1" plates as the flywheel, and a rope wound on the shaft and run through a snatch block. The weak points of the wooden build are fixed (see the end of this file).

![hero](previews/01_hero_front_right.png)

| View | File |
|---|---|
| Hero, front right | `previews/01_hero_front_right.png` |
| Front left | `previews/02_front_left.png` |
| Back (saddle, keepers, magpin) | `previews/03_back_saddle.png` |
| Front / side / top orthographic | `previews/04_front_ortho.png`, `05_side_ortho.png`, `06_top_ortho.png` |
| Exploded | `previews/07_exploded.png` |
| Labelled, front and back | `previews/08a_callouts_front.png`, `previews/08b_callouts_back.png` |
| Plate clamp close-up | `previews/09_plate_clamp_closeup.png` |
| SendCutSend flat parts | `previews/flat_parts_sheet.png` |
| 3D model | `cad/flywheel_carriage_assembly.step` |

Rebuild everything (DXFs, STEP, renders, checks) after changing a number:

```bash
../multifly_rack/.venv/bin/python scripts/build_flywheel.py
```

Every dimension is a named constant at the top of `scripts/build_flywheel.py`. Units are mm.

---

## How it works

1. **Saddle.** A bent 3/16" U wraps the front and both sides of the upright. UHMW tape lines the inside, so the saddle slides without scratching the paint.
2. **Back keepers.** Two 1/2" bolts behind the upright, each with a nylon spacer, close the U. Take one off to put the unit on the rack anywhere, with no need to slide it over the top. Leave them in for normal use.
3. **Magpin.** One 5/8" pin goes through both saddle legs and the upright's **side** holes, and carries the vertical load. The saddle and keepers take the forward pull.
4. **Front plate.** A 1/4" plate bolted to the saddle web carries the two UCP205-16 pillow blocks on 1" laser-cut standoffs, the D carry handle and the rope cleat.
5. **Axle.** A 1" keyed go-kart live axle. Standard plates fit straight on, with no PVC sleeves needed.
6. **Spool.** It sits on the axle centred in front of the upright, so the pull doesn't twist the carriage. A keyed hub drives a 3/16" flange, the rope is anchored through that flange, and the rope winds on the bare 1" axle between two flanges.
7. **Plate clamp.** A keyed hub and drive disc with a neoprene face, then the plates, then a pressure disc, a jack plate and a clamp collar. Three orange T-knobs screw through the jack plate and press the stack together by hand. Plate changes take about 10 seconds with no wrench.
8. **Rope (2:1, as in the original).** Spool, then a snatch block with the handle on it, then back to the cleat. You can also tie the handle straight to the rope (1:1), which gives a quarter of the resistance.

## Numbers (from the script)

| | |
|---|---|
| SendCutSend steel | 13.9 kg (30.6 lb) |
| Empty unit (no plates) | ~22 kg (49 lb), centre of gravity 48 mm right of the upright |
| With one 25 lb plate | ~34 kg (75 lb), centre of gravity 107 mm right |
| Handle centre | 70 mm right of the upright, between those two |
| Shaft | 74.5 mm in front of the upright, 90 mm above the pin hole |
| Magpin shear at a 1500 N (337 lbf) pull | 3.8 MPa (huge margin) |
| Plates that fit | 3 standard plates up to 45 lb (16" dia) |

**Resistance.** The flywheel inertia (I) works at the rope's first-layer radius (about 15 mm). The "feel" is the mass you would have to accelerate linearly, which is I / r². The 2:1 snatch block multiplies it by 4.

| Plates on the axle | I (kg·m²) | 1:1 (handle on the rope) | 2:1 (snatch block) |
|---|---|---|---|
| none (hubs, discs) | 0.004 | 17 kg | 69 kg |
| 2.5 lb | ~0.007 | ~30 kg | ~120 kg |
| 5 lb | ~0.014 | ~60 kg | ~245 kg |
| 10 lb | ~0.033 | ~145 kg | ~570 kg |
| 25 lb | 0.132 | 570 kg | 2290 kg |

This is very heavy at the top end, because the 1" axle is a small "gear". **Start with 5–10 lb plates on 1:1.** Use 25s and 2:1 for slow, grinding squats and hip work. The rope builds up a second layer late in the pull, which raises the radius and makes it a bit easier.

---

## Bill of materials

### SendCutSend (A36 steel, DXFs in `sendcutsend/`)

| Part | File | Thick | Qty | Services |
|---|---|---|---|---|
| Saddle | `saddle_3-16_A36_bent.dxf` | 3/16" | 1 | **2 bends 90°, same side** (bend lines in `reference/`), **countersink the 6 web holes for 5/16" flat heads on the inside of the U** |
| Front plate | `front_plate_1-4_A36.dxf` | 1/4" | 1 | **Countersink the 2 top (handle) holes for 5/16" flat heads on the back face** |
| Bearing standoff | `bearing_standoff_1-2_A36.dxf` | 1/2" | 4 | none |
| Spool flange, drive | `spool_flange_drive_3-16_A36.dxf` | 3/16" | 1 | Deburr (rope anchor hole) |
| Spool flange, outer | `spool_flange_outer_3-16_A36.dxf` | 3/16" | 1 | none |
| Plate drive disc | `plate_drive_disc_1-4_A36.dxf` | 1/4" | 1 | none |
| Pressure disc | `pressure_disc_1-4_A36.dxf` | 1/4" | 1 | none |
| Jack plate | `jack_plate_1-2_A36.dxf` | 1/2" | 1 | **Tap the 3 outer holes 3/8-16** |

Optional: SendCutSend black powder coat on everything except the discs' faces. Put the UHMW tape on after coating.

Rough cost is about $150–230 with the bend, countersinks and tapping, before powder coat. Check the live quote.

### Amazon (search terms)

| Item | Qty | Notes |
|---|---|---|
| 1" keyed steel shaft, 24" (go-kart live axle, 1/4" keyway) | 1 | Cut to 22" |
| UCP205-16 pillow block bearing, 1" bore | 2 | Base bolt spacing 105 mm (4-1/8") |
| 1" bore keyed sprocket hub, go-kart, 6-bolt | 2 | Includes keys. **Measure its bolt circle and set `HUB_BCD`, then rerun before ordering SendCutSend parts** |
| 1" two-piece shaft clamp collar | 3 | Left end, spool, outer clamp |
| 3/8"-16 x 2" T-handle / knob clamping screw | 3 | The orange knobs |
| 5/8" magnetic rack pin, at least 4.5" usable | 1 | The one from your rack's attachments works |
| UHMW tape, 2" wide, 0.03" (0.8 mm) thick | 1 roll | Lines the saddle |
| Nylon round spacer, 1/2" ID x 3/4" OD x 3-1/8" (or cut nylon tube) | 2 | Back keepers |
| Steel D pull handle, 6" hole centres, 5/16-18 tapped legs, plus a foam grip sleeve | 1 | Carry handle |
| Boat / dock cleat, 4.5", 1/4" bolts | 1 | |
| Neoprene rubber sheet, 1/8" | 1 small | Cut 2 rings (drive disc and pressure disc) and glue them on |
| Double-braid polyester rope, 3/16" (5 mm), 50 ft | 1 | Twice the farthest distance you'll stand away, plus knots |
| Swing-open snatch block (2"), carabiner, single cable handle | 1 each | |
| **Bolts (grade 5, nylock nuts and washers)** | | |
| 1/2"-13 x 2-3/4" | 4 | Bearings, through 2 standoffs and the front plate |
| 1/2"-13 x 4-1/2" | 2 | Back keepers |
| 5/16"-18 x 1" flat head (82°) | 6 | Saddle web to front plate |
| 5/16"-18 x 1/2" flat head (82°) | 2 | Handle (from behind the front plate into the legs) |
| 1/4"-20 x 1" | 12 | Hubs to the spool flange and the drive disc |
| 1/4"-20 x 1-1/4" | 2 | Cleat |

---

## Assembly

1. **Saddle.** Clean it, then put UHMW tape on the inside of the web and both legs.
2. **Saddle to front plate.** Bolt the front plate to the saddle with the 6 flat heads. The heads go from inside the U, flush, so the tape covers them.
3. **Handle and cleat.** Fit the handle from behind (flat heads) and the cleat from the front.
4. **Bearings.** For each bearing, stack 2 standoffs, then the pillow block, and fit the 1/2" bolts. Snug the bolts, don't tighten them yet.
5. **Axle.** Slide the axle through, in this order from the left: left collar, left bearing, spool hub (flange facing right), drive spool flange (bolted to the hub), outer spool flange, spool collar, right bearing, plate hub (flange facing right), drive disc (bolted to the hub).
6. **Align and tighten.** Spin the axle. Tighten the bearing bolts while it still spins freely, then tighten the bearing set screws and the hub set screws on the key.
7. **Rope anchor.** Thread the rope through the drive spool flange's anchor hole from the left, tie a stopper knot behind it, and heat-shrink the rope where it passes through the hole.
8. **Fit to the rack.** Remove one back keeper, set the saddle on the upright, refit the keeper, and pin it.
9. **Load plates.** Put on the plates, then the pressure disc, the jack plate and the outer collar. Push the stack together, lock the collar, then hand-tighten the 3 knobs evenly.
10. **Rope.** Wind the rope onto the spool. Run it through the snatch block and tie it off on the cleat, or clip the handle straight to the rope for 1:1.

**Changing height.** Unclamp the plates first if you're moving more than a few holes. Hold the handle, pull the pin, slide the unit, and re-pin.

---

## Check before you order

- **Your upright size.** Measure it with calipers. `UP` is the only number that has to fit (3.000" is assumed, with 1.5 mm per side for the tape and clearance).
- **Side holes.** The magpin goes through the upright's side holes. If your uprights only have front-to-back holes, tell me and I'll move the pin to the front plate. That's a 2-line change.
- **Hub bolt circle.** Hub sizes vary by seller. Measure your hub and update `HUB_BCD`, `HUB_N` and `HUB_BOLT_D` before ordering the SendCutSend parts.
- **Pillow block dimensions.** These are standard UCP205 sizes. Check the listing's bolt spacing (105 mm) and centre height (36.5 mm).
- **Pull handle.** Check the hole centres (6") and thread (5/16-18). Change `HANDLE_CC` if your handle differs.
- **Bend table.** SendCutSend sets the bend radius for 3/16" A36; the flat pattern assumes a 1T radius and K = 0.42. Before you order, check their bend preview: the outside width of the U must come out about 88.7 mm.

## Improvements over the wooden version

- **Rope anchor.** The original pinched paracord between rubber grommets and nuts on threaded rod. Here the rope runs through a deburred hole in a keyed steel flange, so it can't slip and isn't cut by a sharp hole.
- **Plate changes.** The original needed two wrenches and vise grips on the threads. Here three hand knobs on a jack plate clamp the plates.
- **Bearings.** The original used threaded rod in the bearings. This uses a 1" plain keyed axle, which is concentric, doesn't chew up the bearings, and fits the plates without PVC sleeves.
- **Resizing.** No glue or wood to swell. Everything is bolted, so you can change one plate and rerun the script.
- **Rails.** The original's PVC roller and second hitch pin are replaced by a UHMW-lined saddle plus fixed keepers. There's one pin to pull, and a handle sits over the centre of gravity.
