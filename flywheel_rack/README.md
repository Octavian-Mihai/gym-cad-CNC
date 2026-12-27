# Rack flywheel, carriage v2 (light)

This is a steel, bolt-together flywheel trainer for a **3x3" rack with 5/8" holes on 2" centres**. The unit slides up and down the upright and locks at any hole with **one 5/8" magpin**. It has no rollers; a bent saddle lined with UHMW tape slides on the upright. To move it, hold the orange grab bar with one hand and pull the pin with the other.

v2 is the lightweight version: **the empty unit is about 31 lb, down from about 49 lb in v1.** v1 is kept in `archive/v1/`.

![hero](previews/01_hero_front_right.png)

## What changed from v1, and why

| | v1 | v2 | Saved |
|---|---|---|---|
| Front | 1/4" flat plate, 320 x 330 mm (11.5 lb) | One **bent 3/16" channel**: web on the saddle, two ears pointing forward that carry the bearings (6.7 lb) | |
| Bearings | 2 cast-iron UCP205-16 pillow blocks (6.2 lb) | 2 go-kart 1" bearings in **stamped steel 3-bolt flangettes** (~1.5 lb) | |
| Bearing standoffs | 4 x 1/2" plate (4.8 lb) | None needed: the ears set the axle 72 mm out | |
| Carry handle | D-handle on a taller plate | **Grab bar** (1" tube on a 3/8" bolt) between the ears. Slide your hand to the balance point | |
| Clamp discs | 1/4" + 1/4" + 1/2" | 3/16" + 3/16" + 3/8" | |
| Axle | 22" | 18" | |
| Saddle height | 280 mm | 200 mm | |
| **Empty unit** | **~49 lb** | **~31 lb** | **~18 lb** |

The heavy part when you move it is the **plates**. Spin off the 3 knobs and pull them (about 10 s) before moving more than a hole or two. With one 25 lb plate left on, the unit weighs about 57 lb and its centre of gravity sits outside the grab bar, so it will want to roll.

## Renders

| View | File |
|---|---|
| Hero | `previews/01_hero_front_right.png` |
| Front left / back | `previews/02_front_left.png`, `previews/03_back_saddle.png` |
| Orthographic | `previews/04_front_ortho.png`, `05_side_ortho.png`, `06_top_ortho.png` |
| Exploded | `previews/07_exploded.png` |
| Labelled, front and back | `previews/08a_callouts_front.png`, `previews/08b_callouts_back.png` |
| Plate clamp | `previews/09_plate_clamp_closeup.png` |
| Empty (how you move it) | `previews/10_empty_to_move.png` |
| SendCutSend parts | `previews/flat_parts_sheet.png` |
| 3D model | `cad/flywheel_carriage_v2_assembly.step` |

To rebuild everything after changing a dimension (all of them are named constants at the top of the script; units are mm):

```bash
../multifly_rack/.venv/bin/python scripts/build_flywheel.py
```

## Numbers (from the script)

| | |
|---|---|
| SendCutSend steel | 7.4 kg (16.4 lb), down from 30.6 lb |
| Empty unit, as modelled | 14.0 kg (**31 lb**), centre of gravity 31 mm right of the upright (inside the grab bar) |
| With 1 x 25 lb plate | 25.8 kg (57 lb) |
| Axle centre | 72 mm in front of the upright, 80 mm above the pin |
| Room on the axle | 3 standard plates |

**Resistance at the rope.** The rope winds on the 1" axle, so the "feel" is I / r² with r about 15 mm. The 2:1 snatch block multiplies it by 4.

| Plates | 1:1 (handle on the rope) | 2:1 (snatch block) |
|---|---|---|
| none | ~13 kg | ~50 kg |
| 5 lb | ~60 kg | ~245 kg |
| 10 lb | ~145 kg | ~570 kg |
| 25 lb | ~570 kg | ~2270 kg |

Start with 5–10 lb plates on 1:1.

---

## Price estimate (December 2026, USD, before tax)

### SendCutSend: about $110–170

SendCutSend doesn't publish per-part prices; upload the DXFs for a live quote. This range is my estimate for quantity 1 in A36, with shipping free in the US.

| Part | File | Material | Services | Est. |
|---|---|---|---|---|
| Saddle | `saddle_3-16_A36_bent.dxf` | 3/16" A36 | 2 bends | $30–45 |
| Front channel | `front_channel_3-16_A36_bent.dxf` | 3/16" A36 | 2 bends (ears forward) | $35–50 |
| Spool flange, drive | `spool_flange_drive_3-16_A36.dxf` | 3/16" | none | $6–10 |
| Spool flange, outer | `spool_flange_outer_3-16_A36.dxf` | 3/16" | none | $6–10 |
| Plate drive disc | `plate_drive_disc_3-16_A36.dxf` | 3/16" | none | $8–12 |
| Pressure disc | `pressure_disc_3-16_A36.dxf` | 3/16" | none | $7–10 |
| Jack plate | `jack_plate_3-8_A36.dxf` | 3/8" | tap 3 x 3/8-16 | $15–25 |

- **Countersinks.** SendCutSend's countersinking page lists only aluminum and plastics. Countersink the 6 saddle web holes yourself with an 82° cobalt bit; the blue circles on `flat_parts_sheet.png` mark them.
- **Tapping.** If the app won't tap 3/8" A36, order the jack plate with 5/16" (7.94 mm) holes and tap them by hand with a 3/8-16 tap.
- **Powder coat.** Optional black powder coat adds roughly $60–100. Put the UHMW tape on after coating.

### Amazon / go-kart parts: about $270–390

| Item | Qty | Est. |
|---|---|---|
| 1" keyed steel shaft (go-kart live axle), cut to 18" | 1 | $25–40 |
| 1" go-kart live-axle bearing kit, 3-hole flangettes | 2 kits | $40–70 |
| 1" bore, 1/4" keyway sprocket hub, 6-bolt (**measure the bolt circle and set `HUB_BCD`**) | 2 | $40–55 |
| 1" two-piece shaft clamp collar | 3 | $15–25 |
| 3/8"-16 x 2" clamping knob screws | 3 | $10–15 |
| 5/8" magnetic rack pin, at least 4.5" usable (skip it if you own one) | 1 | $15–25 |
| UHMW tape, 2" x 0.03" | 1 roll | $12–20 |
| Nylon spacer, 1/2" ID x 3/4" OD x 3-1/8" | 2 | $8–10 |
| 1" OD steel tube, 5-1/4" long, plus a foam grip sleeve (grab bar) | 1 | $10–15 |
| 4" boat cleat | 1 | $7–10 |
| 1/8" neoprene sheet (2 rings) | 1 | $8–12 |
| 3/16" (5 mm) double-braid polyester rope, 50 ft | 1 | $12–18 |
| Swing-open snatch block, carabiner, cable handle | 1 set | $20–35 |
| Grade 5 bolts, nylock nuts and washers (list below) | | $25–35 |
| 82° cobalt countersink bit (plus a 3/8-16 tap if needed) | 1 | $10–20 |

**Total: about $380–560, typically around $450**, plus tax and optional powder coat. You already have the plates.

Bolts: 1/2"-13 x 4-1/2" (2, back keepers); 5/16"-18 x 1" flat head (6, saddle to channel); 5/16"-18 x 3/4" (6, flangettes, 3 per side); 3/8"-16 x 6-1/2" (1, grab bar); 1/4"-20 x 1" (12, hubs to discs); 1/4"-20 x 1-1/4" (2, cleat).

---

## Assembly

1. **Saddle.** Countersink the 6 web holes on the inside of the U and apply the UHMW tape.
2. **Saddle to channel.** Bolt the channel to the saddle with the 6 flat heads, inserted from inside the U.
3. **Bearings.** Put a flangette pair on each ear (3 bolts each) with the bearing between them. Leave them finger-tight.
4. **Axle.** Slide the axle in from the left, in this order: left collar, left bearing, spool hub (flange facing right), drive spool flange (bolted to the hub), outer flange, spool collar, right bearing, plate hub, drive disc (bolted to the hub).
5. **Align and tighten.** Spin the axle, tighten the flangette bolts, then lock the bearing set screws and the hub set screws on the key.
6. **Grab bar and cleat.** Fit the bolt through both ears with the tube and foam on it. Bolt the cleat to the outside of the left ear.
7. **Rope anchor.** Thread the rope through the drive flange's anchor hole and tie a stopper knot. Put heat shrink on the rope where it passes through the hole.
8. **Fit to the rack.** Remove one back keeper, put the saddle on the upright, refit the keeper, and pin it.
9. **Plates.** Load the plates, then the pressure disc, the jack plate and the collar. Hand-tighten the 3 knobs evenly.

## Check before you order

- **Upright width.** Measure it with calipers. `UP` is the only number that has to fit (3.000" assumed, with 1.5 mm per side for the tape and clearance).
- **Side holes.** The pin goes through the upright's side holes. If yours only has front-to-back holes, the design needs a change.
- **Flangette bolt circle.** I assumed 71.4 mm (2.81") with 56 mm for the bearing. Measure your kit and set `FLG_BCD` and `FLG_HOLE_D`.
- **Hub bolt circle.** Measure it and set `HUB_BCD`, `HUB_N` and `HUB_BOLT_D`. One common 1" hub has a 5-1/4" six-bolt pattern, which is far bigger than the 58.7 mm I assumed. **The discs must match your hub.**
- **Bend preview.** In SendCutSend's preview, check the outside widths: saddle about 88.7 mm, channel about 139.6 mm.

## Sources for the price ranges

- Bearing kits: [GoPowerSports 3-hole 1" axle bearing kit](https://www.gopowersports.com/3-hole-1-axle-bearing-kit), [eBay 1" 3-hole kit](https://www.ebay.de/itm/197854542649)
- Hubs: [GoPowerSports 1" sprocket hub 145-06B](https://www.gopowersports.com/1-sprocket-carrier-sprocket-hub/), [Azusa 2562 on eBay](https://www.ebay.com/p/793663889)
- SendCutSend services: [bending](https://sendcutsend.com/services/cnc-bending), [tapping](https://sendcutsend.com/?p=10924), [countersinking (no steel listed)](https://sendcutsend.com/guidelines/countersinking/)
