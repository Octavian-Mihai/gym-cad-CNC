# Multifly-style rack attachment (v1.4)

Dual-arm fly / pec-deck attachment for a **3x3 in, 11 ga rack with 5/8 in holes, 2 in pitch, side to side** (the same rack
assumed in `spotter_arm_dip/`). Inspired by the public description of the Dialed Motion Multifly: a rack carriage, a body that
tilts from horizontal to vertical, two arms, and one external cable from your existing cable machine. Their mechanism is
patent-pending; this design does **not** copy the cam. It uses plain cable drums, so build it for yourself only and do not sell it.

Not tested, not certified. Read "Known open issues" before ordering.

## What changed in v1.4

- **The retractor now rides on the Multifly itself.** It is a small cartridge on the front face of the Multifly's upright, just
  above the carriage, instead of a block hanging high up under the tackle.
- **The equaliser pulley is now a balance bar.** The two legs come straight up from the pivot pulleys to the ends of a bar
  (a whiffletree), so there is no side angle at the pivot pulleys at any height. A floating pulley this close to the body
  would pull the legs sideways off the pulleys (about 38 deg); the bar avoids that. The bar has no sheave, so it also removes
  one sheave of friction.
- **Fixed a v1.3 flaw.** The v1.3 spring (about 24 N) could not lift the 11 kg block, so slack would not have been taken up
  when the block had to rise. The cartridge now weighs 6.1 kg and its spring is sized to lift it with 40 % margin. The script
  also checks that the spring cannot lift the empty trolley off its stop.
- **Lighter and cheaper:**
  - 3/16 in plate wherever the load is low: drum and pulley flanges, trolley, top brackets, most retractor plates.
  - A lightening window in the body plates and in the trolley flanges.
  - 4 trolley wheels instead of 8, a thin-wall plate horn, and no bought equaliser sheave.

| | v1.3 | v1.4 |
|---|---|---|
| Laser-cut plate, total | ~53 kg | **39.6 kg** |
| Attachment plates | 28.4 kg | 26.0 kg |
| Trolley U plate / empty trolley | 8.5 kg / ~12 kg | 4.4 kg / 6.8 kg |
| Top bracket plates (4) | 5.9 kg | 3.4 kg |
| Retractor (moves with the arms) | ~11 kg | 6.1 kg |
| Lightest setting, each hand | 7.4 kg | **3.9 kg** |
| Sheaves in the load path | 7 | 6 |
| Trolley wheels | 8 | 4 |

## What you order

| File (`cnc_files/`) | Qty | Plate | Notes |
|---|---|---|---|
| `carriage_plate_x2.dxf` | 2 | 1/4 | straddles the upright: 2 hitch pins, 7 tilt-lock holes, pivot, cable keeper |
| `body_back_plate_x1.dxf` | 1 | 1/4 | **2 bends** (red `BEND` layer), ears sit between the carriage plates; centre window |
| `body_front_plate_x1.dxf` | 1 | 1/4 | flat; centre window |
| `arm_plate_x2.dxf` | 2 | 1/4 | identical, flip for left/right |
| `drum_core_x2.dxf` | 2 | 1/4 | cable groove spacer + ball-end anchor keyhole |
| `drum_flange_x2.dxf` | 2 | **3/16** | second drum flange |
| `pivot_pulley_core_x2.dxf` | 2 | 1/4 | groove of the two pivot pulleys |
| `pivot_pulley_flange_x4.dxf` | 4 | **3/16** | two per pivot pulley |
| `pivot_outboard_plate_x2.dxf` | 2 | 1/4 | outer support of the pivot axle |
| `cable_trolley_u_plate_x1.dxf` | 1 | **3/16** | **2 bends**, trolley body around its upright, windowed flanges |
| `cable_trolley_backing_plate_x1.dxf` | 1 | 1/4 | inside the trolley web, behind the horn |
| `cable_horn_end_disc_x1.dxf` | 1 | 1/4 | end of the plate horn |
| `cable_top_bracket_plate_x4.dxf` | 4 | **3/16** | two per top bracket (trolley upright + Multifly upright) |
| `ret_cheek_back_x1.dxf`, `ret_cheek_front_x1.dxf` | 1 + 1 | **3/16** | cartridge side plates (skeletonised); UHMW pads glue to the back one |
| `ret_balance_bar_x1.dxf` | 1 | 1/4 | the equaliser: legs shackle to its ends |
| `ret_ratchet_wheel_x2.dxf` | 2 | 1/4 | 48-tooth ratchet, stacked |
| `ret_reel_flange_x2.dxf`, `ret_reel_core_x4.dxf` | 2 + 4 | 3/16, 1/4 | strap reel |
| `ret_spring_hub_x3.dxf`, `ret_spring_ring_x2.dxf`, `ret_spring_cover_x1.dxf` | 3 + 2 + 1 | 3/16, 1/4, 3/16 | spring housing |
| `ret_pawl_a_x1.dxf`, `ret_pawl_b_x1.dxf` | 1 + 1 | 1/4 | two pawls, half a tooth apart |

A36 HRP&O in two thicknesses: 1/4 in (6.35 mm) and 3/16 in (4.76 mm). Each DXF's `NOTE` text gives its thickness. About 40 kg of
plate in total. DXF units are mm, layers `CUT` / `BEND` / `NOTE`. Previews: `previews/flat_patterns.png`,
`previews/retractor_flat_parts.png`. STEP: the attachment (with its cartridge) at 0 and 90 deg and the whole rack system
(`rack_cable_system_tilt0.step`) are in `cad/`; renders in `previews/`.

**Interactive 3D guide: [multifly_guide.html](multifly_guide.html)**. Open it in a browser (it loads three.js from the internet).
It covers the assembly step by step, how it works on the rack (reps, tilt, one arm), and how to move it (tilt, carriage height, release cord).
Rebuild it after any change with `.venv/bin/python scripts/build_web_guide.py`.

Parts list and fasteners: [BOM.md](BOM.md). Build steps: [ASSEMBLY.md](ASSEMBLY.md).

## How it works

- **Carriage** hangs on the upright with two 5/8 in hitch pins 6 in apart (height adjusts in 2 in steps).
- **Body** (back plate + front plate, 35 mm cavity) pivots on a 1 in tube clamped between the carriage plates. Its two bent ears sit
  inside the carriage plates and turn on that tube. A 5/8 in lock pin goes through carriage plate, ears and carriage plate at one of 7
  holes: tilt 0, 15 ... 90 deg.
  - 0 = body horizontal, arms hang down from it (flat-fly plane).
  - 90 = body vertical above the pivot, arms pointing at you (vertical sweep: high-to-low fly, hip abduction...).
- **Arms** pivot on 3/4 in bolts through the body. Arm plate + drum core + drum flange form a 155 mm cable drum. 1/2 in stop sleeves in
  the arcs of holes set the open and closed limits.

## Cable system (v1.4): plate trolley on the next upright, self-adjusting cartridge on the Multifly

```
  [A]==================== over the pull-up bar ===================[U]   top brackets on both uprights
   |                                                           ||||   4:1 tackle: top block U, bottom block D
   |                                                           [D]
 trolley                                                        |      1 in strap
 (plates,                                                       |
  rollers                                              +--[ cartridge ]--+   rides on the upright face, just above the carriage:
  on its                                               |  reel, ratchet  |   spring reel + ratchet + balance bar
  upright)                                             o====balance bar===o
                                                       |                  |   legs straight down
                                              [pivot pulley L]   [pivot pulley R]   fixed, on the pivot axis
                                                       |                  |
                                                    drum L             drum R  -> arms
```

- **Trolley** rides on its own upright on 4 skate-wheel rollers that roll on the plain front and back faces (holes are side to side),
  with a 1-7/8 in horn for Olympic plates. It rests on a fixed bottom stop (a hitch pin you set once).
- **Top brackets** (identical, 2 plates each) pin through the top 2 holes of each upright and hang a bought pulley block 40 mm in
  front of the rack face. The cable crosses about 22 mm above the upright tops, over the pull-up bar.
- **4:1 tackle** (two bought double blocks with beckets) multiplies the trolley weight by 4 and makes it travel 4x as far: the plates
  move ~370 mm per rep while your hands move ~290 mm, like a commercial stack.
- **Retractor cartridge** hangs on the strap from block D and rests against the Multifly upright's front face on two UHMW pads,
  380 mm above the body pivot. It goes wherever the carriage goes. It holds:
  - the **balance bar**: each leg ends at one end of the bar. Each arm always gets half the load; with one arm the bar just tips
    (up to 15 deg). The legs stay vertical, in the plane of their pivot pulleys;
  - a **spring reel** that **winds in any slack**, so the cable is always taut wherever the carriage sits, whatever the tilt,
    whoever trains and wherever their arms start. The spring is sized to lift the cartridge;
  - a **ratchet** that **blocks pay-out**, so closing the arms lifts the weight at once (two pawls: at most 1.5 deg of arm play,
    2.9 deg with one arm);
  - a **release cord** that lets strap out. You only need it after moving the carriage down or tilting the body further up.
    Under load the pawls are pulled deeper into the teeth, so the cord cannot drop a lifted weight. See
    `previews/retractor_diagram.png`.
- **Outboard plates** support the outer end of the pivot axle. Without them the 4:1 leg load (about 1.6 kN) would put the axle near yield.

**Force at each hand: about 0.77 kg per kg on the trolley while lifting, 0.54 kg while lowering** (friction of 6 sheaves). The empty
trolley gives about 3.9 kg per hand. The cartridge and block D hang on the legs and take about 1.4 kg off that. Full tables,
travel, loads and clearances: [cable_system_report.md](cable_system_report.md).

**Adjusting: nothing to set.** Cable length is set once at install: block D hangs 165 mm under block U with the trolley on its
stop. After that the cartridge takes care of every change. Its 1.5 m of strap covers a pivot anywhere from 0.11 m to 1.53 m
above the floor with the assumed rack.

## Numbers

- Hand spacing at the 190 mm handle hole: 144 mm closed to 520 mm fully open.
- `scripts/clearance.py` checks the attachment and its cartridge at all 7 tilts. Arm poses: both open, both closed, and one of
  each. It finds no interference between any parts, legs included. The cartridge stays at least 13.9 mm from the body,
  arms, carriage and pulleys. `scripts/build_cable_system.py` does the same for the trolley, brackets, tackle, strap and
  cartridge at 0 / 45 / 90 deg.
- At 60 kg of plates (static hand calcs, no shock factor):
  - Multifly-side top bracket: 3.2 kN, 52 MPa bearing in the rack wall.
  - Lock pin: 1.9 kN.
  - Pivot axle: 61 MPa.
  - Balance bar: 74 MPa.
  - Ratchet tooth bearing: 88 MPa.

## Known open issues (do these before trusting it)

1. **Rack dimensions are assumed** (90 in uprights, 46 in centres). The cartridge makes the cable length independent of them.
   What still needs a check: are the top 2 holes free for the brackets, and does the cable clear your pull-up bar?
2. **Minimum load is 3.9 kg per hand** (empty trolley at 4:1, minus the cartridge). For lighter rehab work, re-reeve the
   tackle to 2:1 (CHECKLIST 3.3b).
3. **Pull-ups**: the cable crosses 34 mm above the assumed bar. Check your hands and head clear it, or raise the brackets.
4. **Trolley upright is occupied**: no J-cups or other attachments on that upright where the trolley runs.
5. **Front face of the Multifly upright** must be plain (no J-cup hardware) from the carriage up to about 600 mm above the pivot:
   the cartridge's UHMW pads slide there.
6. **Retractor spring** is the one bought part that is hard to source exactly. Use a flat spiral (power) spring in a 110 x
   12.7 mm pocket, about 3.2 N-m preloaded with the strap all in and no more than 4.4 N-m with it all out (a long, low-rate
   spring). Buy it first and adjust the pocket. Test the ratchet with the trolley empty first.
7. **Bend allowance** uses K = 0.33 (body back plate 1/4 in, trolley U 3/16 in). Have the fabricator confirm.
8. **Bushing bores** (31.6 mm) are press-fit for a 1-1/4 in OD sleeve; plan to hone or ream.
9. **Laser-cut steel pivot pulleys** wear the cable faster than nylon; inspect it often.
10. Arms cannot cross; closed stops leave a 22 mm gap.
11. Re-run after any change (the cable-system script also builds the cartridge; `clearance.py 0 90` checks only those tilts):

```bash
.venv/bin/python scripts/build_multifly.py
```

```bash
.venv/bin/python scripts/clearance.py
```

```bash
.venv/bin/python scripts/build_cable_system.py
```
