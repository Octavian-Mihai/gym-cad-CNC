# Multifly-style rack attachment (v1.6)

![Forward arms, body tilted 90 degrees](previews/render_tilt90_forward_arms.png)

| Full system on the rack | Pulldown direction | Zero-point drum |
|---|---|---|
| ![System](previews/rack_system_tilt90.png) | ![Pulldown](previews/render_tilt90_modeB_pulldown.png) | ![Drum](previews/render_drum_closeup.png) |

Dual-arm fly / pec-deck attachment for a **3x3 in, 11 ga rack with 5/8 in holes, 2 in pitch, side to side** (the same rack
assumed in `spotter_arm_dip/`). Inspired by the public description of the Dialed Motion Multifly: a rack carriage, a body that
tilts from horizontal to vertical, two arms, and one external cable from your existing cable machine. Their mechanism is
patent-pending; this design does **not** copy the cam. It uses plain cable drums, so build it for yourself only and do not sell it.

Not tested, not certified. Read "Known open issues" before ordering.

## What changed in v1.6b

- **One-person height change.** The two carriage hitch pins are joined by a laser-cut **staple** (pull both with one hand) and
  the carriage rides on **3 skate-wheel rollers** (front face below the pivot, back face top and bottom; the cable legs use the
  front face above). Tilt to 90 deg, hold the staple, pull, slide, push back in. You still hold the weight (about 36 kg) while
  it moves, so go one or two holes at a time; a counterbalance is the next step if that is too much.

## What changed in v1.6

- **Every arm works in both directions.** Each drum is a **zero-point drum**: the cable end is fixed to the drum and leaves it
  straight out, between two 50 mm **guide rollers**. Turn the drum either way and the cable wraps onto it, pinched under the
  roller on that side, so it pulls with the full drum lever. A **pop-pin stop** behind the back plate (hole A or hole B on each
  side) catches a lug on the drum's back flange and holds the drum 20 deg past its zero point: every rep starts at full resistance.
  - **Hole A**: the arms work swinging toward the top of the body (tilt 0: chest fly; tilt 90: lateral raise, hip abduction).
  - **Hole B**: the arms work swinging away from the top (tilt 90: straight-arm pulldown, hip adduction; tilt 0: rear delt fly
    facing away from the rack).
  - Switching is moving one pin per side: no cable re-threading, and the cartridge rests in the same place (same cable length).
- The cable groove is 2 core plates wide (12.7 mm) so the rollers fit between the back flange and the index disc; the index disc,
  paddle and arm move out 6.35 mm. The turning sheaves moved 27 mm toward the pivot to clear the rollers.
- The cable is one 2070 mm cable (ball end at each drum). The old drum stop standoffs are gone.
- See `previews/render_drum_closeup.png` and `previews/zero_point_sequence.png` (a full rep, both directions).

## What changed in v1.5

- **Cable routed inside the body.** Each drum's cable runs to a turning sheave, down the middle of the body under a **spine
  cover**, to a pivot pulley **between the ears**, then up to a floating **equaliser pulley** in the cartridge (it replaced the
  balance bar). Nothing hangs outside the carriage plates any more (no outboard plates, no long axle).
- **Big index discs and swappable arms**: a 216 mm disc with 24 holes on each drum, a paddle with two pull-knob plungers (start
  angle in 7.5 deg steps) and a square receiver: one arm shape per movement, held by a hitch pin.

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
| `carriage_plate_x2.dxf` | 2 | 1/4 | straddles the upright: 2 hitch pins, 7 tilt-lock holes, pivot, cable keeper, 3 roller axles |
| `staple_bar_x1.dxf` | 1 | 1/4 | joins both hitch pins: one hand pulls and pushes both (grip through the slot) |
| `body_back_plate_x1.dxf` | 1 | 1/4 | **2 bends** (red `BEND` layer), ears sit between the carriage plates; carries both hubs, 4 guide rollers, 4 pop-pin stop holes (**tap 3/4-16**), 2 turning sheaves; 2 windows |
| `drum_disc_x2.dxf` | 2 | 1/4 | index disc, 24 x 1/2 in index holes, 4 spoke windows; **countersink** the 4 bolt holes (front) |
| `arm_paddle_x2.dxf` | 2 | 1/4 | arm socket plate: **countersink** 2 holes (back), **tap** 2 plunger holes 3/4-16 |
| `arm_knuckle_plate_x4.dxf` | 4 | 1/4 | elbow of the forward arms (2 per arm) |
| `drum_core_x4.dxf` | 4 | 1/4 | two per drum: cable groove + ball-end keyhole at the zero point (round the slot mouth) |
| `drum_back_flange_x2.dxf` | 2 | **3/16** | inner groove wall, with the stop lug (rests on the pop-pin) |
| `turn_sheave_core_x2.dxf`, `turn_sheave_flange_x4.dxf` | 2 + 4 | 1/4, **3/16** | the two turning sheaves |
| `spine_cover_x1.dxf` | 1 | **3/16** | covers the cable down the middle; also the outer support of the sheave bolts |
| `pivot_pulley_core_x2.dxf` | 2 | 1/4 | groove of the two pivot pulleys |
| `pivot_pulley_flange_x4.dxf` | 4 | **3/16** | two per pivot pulley |
| `cable_trolley_u_plate_x1.dxf` | 1 | **3/16** | **2 bends**, trolley body around its upright, windowed flanges |
| `cable_trolley_backing_plate_x1.dxf` | 1 | 1/4 | inside the trolley web, behind the horn |
| `cable_horn_end_disc_x1.dxf` | 1 | 1/4 | end of the plate horn |
| `cable_top_bracket_plate_x4.dxf` | 4 | **3/16** | two per top bracket (trolley upright + Multifly upright) |
| `ret_cheek_back_x1.dxf`, `ret_cheek_front_x1.dxf` | 1 + 1 | **3/16** | cartridge side plates (skeletonised); UHMW pads glue to the back one |
| `ret_eq_core_x1.dxf`, `ret_eq_flange_x2.dxf` | 1 + 2 | 1/4, **3/16** | the floating equaliser pulley |
| `ret_ratchet_wheel_x2.dxf` | 2 | 1/4 | 48-tooth ratchet, stacked |
| `ret_reel_flange_x2.dxf`, `ret_reel_core_x4.dxf` | 2 + 4 | 3/16, 1/4 | strap reel |
| `ret_spring_hub_x3.dxf`, `ret_spring_ring_x2.dxf`, `ret_spring_cover_x1.dxf` | 3 + 2 + 1 | 3/16, 1/4, 3/16 | spring housing |
| `ret_pawl_a_x1.dxf`, `ret_pawl_b_x1.dxf` | 1 + 1 | 1/4 | two pawls, half a tooth apart |

A36 HRP&O in two thicknesses: 1/4 in (6.35 mm) and 3/16 in (4.76 mm). Each DXF's `NOTE` text gives its thickness. About 43 kg of
plate in total. DXF units are mm, layers `CUT` / `BEND` / `NOTE`. Previews: `previews/flat_patterns.png`,
`previews/retractor_flat_parts.png`. STEP: the attachment (with its cartridge) at 0 and 90 deg and the whole rack system
(`rack_cable_system_tilt0.step`) are in `cad/`; renders in `previews/`.

**Interactive 3D guide: [multifly_guide.html](multifly_guide.html)**. Open it in a browser (it loads three.js from the internet).
It covers the assembly step by step, how it works on the rack (reps, tilt, one arm), and how to move it (tilt, carriage height, release cord).
Rebuild it after any change with `.venv/bin/python scripts/build_web_guide.py`.

Parts list and fasteners: [BOM.md](BOM.md). Build steps: [ASSEMBLY.md](ASSEMBLY.md).

## How it works

- **Carriage** hangs on the upright with two 5/8 in hitch pins 6 in apart (height adjusts in 2 in steps). The two pins are joined
  by a **staple** bar, so one hand pulls both, and **3 skate-wheel rollers** run on the upright's front and back faces, so with
  the pins out the carriage slides straight up and down instead of twisting (v1.6b). The pins carry the load; the rollers only guide.
- **Body** (one back plate; v1.4 also had a front plate) pivots on a 1 in tube clamped between the carriage plates. Its two bent ears sit
  inside the carriage plates and turn on that tube. A 5/8 in lock pin goes through carriage plate, ears and carriage plate at one of 7
  holes: tilt 0, 15 ... 90 deg.
  - 0 = body horizontal, arms hang down from it (flat-fly plane).
  - 90 = body vertical above the pivot, arms pointing at you (vertical sweep: high-to-low fly, hip abduction...).
- **Hubs** (v1.5): on each side a fixed 1 in axle tube stands on the back plate, clamped by a 3/4 in bolt. On it turn:
  - the **drum stack**: back flange + 2 cores (155 mm cable drum, 12.7 mm groove) + a 216 mm **index disc** with a ring of 24
    holes. The cable is fixed at the drum's zero point and leaves between two guide rollers (v1.6); a lug on the back flange
    rests on the pop-pin stop (hole A or B), 20 deg past zero, and the drum works 90 deg from there;
  - the **paddle**: carries the arm socket (1-1/2 in square receiver) and two pull-knob **index plungers** 22.5 deg apart. Pull both
    knobs, swing the arm, let go: one of them clicks into the ring. That sets the arm's **start angle in 7.5 deg steps**.
- **Arms are swappable**, one shape per movement: 1-1/4 in square tube that slides into the receiver and takes a 5/8 in hitch pin.
  Two to start: a **straight fly arm** (handle 445 mm from the hub) and a **forward arm** (bolted knuckle, T-grip 363 mm out and
  232 mm in front of the arm plane: pec deck, press fly, high-to-low). New arms are just tube + knuckle plates.

## Cable system (v1.4): plate trolley on the next upright, self-adjusting cartridge on the Multifly

```
  [A]==================== over the pull-up bar ===================[U]   top brackets on both uprights
   |                                                           ||||   4:1 tackle: top block U, bottom block D
   |                                                           [D]
 trolley                                                        |      1 in strap
 (plates,                                                       |
  rollers                                              +--[ cartridge ]--+   rides on the upright face, just above the carriage:
  on its                                               |  reel, ratchet  |   spring reel + ratchet + equaliser pulley
  upright)                                             |   (equaliser)   |
                                                       +-----+     +-----+    one cable, two legs
                                              [pivot pulley L]   [pivot pulley R]   between the ears, on the pivot tube
                                                       |                  |       up the spine (under the cover)
                                              [turning sheave L] [turning sheave R]
                                                       |                  |       between the 2 guide rollers
                                                    drum L             drum R  -> arms (zero-point drums, v1.6)
```

- **Trolley** rides on its own upright on 4 skate-wheel rollers that roll on the plain front and back faces (holes are side to side),
  with a 1-7/8 in horn for Olympic plates. It rests on a fixed bottom stop (a hitch pin you set once).
- **Top brackets** (identical, 2 plates each) pin through the top 2 holes of each upright and hang a bought pulley block 40 mm in
  front of the rack face. The cable crosses about 22 mm above the upright tops, over the pull-up bar.
- **4:1 tackle** (two bought double blocks with beckets) multiplies the trolley weight by 4 and makes it travel 4x as far: the plates
  move ~370 mm per rep while your hands move ~290 mm, like a commercial stack.
- **Retractor cartridge** hangs on the strap from block D and rests against the Multifly upright's front face on two UHMW pads,
  440 mm above the body pivot. It goes wherever the carriage goes. It holds:
  - the **equaliser pulley**: the cable runs over it from one pivot pulley to the other. Each arm always gets half the load;
    with one arm the cable just runs over it;
  - a **spring reel** that **winds in any slack**, so the cable is always taut wherever the carriage sits, whatever the tilt,
    whoever trains and wherever their arms start. The spring is sized to lift the cartridge;
  - a **ratchet** that **blocks pay-out**, so closing the arms lifts the weight at once (two pawls: at most 1.5 deg of arm play,
    2.9 deg with one arm);
  - a **release cord** that lets strap out. You only need it after moving the carriage down or tilting the body further up.
    Under load the pawls are pulled deeper into the teeth, so the cord cannot drop a lifted weight. See
    `previews/retractor_diagram.png`.

**Force at each hand (v1.6, straight fly arm): about 0.43 kg per kg on the trolley while lifting, 0.28 kg while lowering.** The
lightest setting (empty trolley, minus the cartridge hanging on the legs) is about 2.2 kg per hand, in both directions. Full tables,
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
7. **Bend allowance** uses SendCutSend's mild-steel specs (K 0.36; inside radius 0.150 in at 1/4 in, 0.125 in at 3/16 in). For
   another shop, put its numbers in `build_multifly.py` (BEND_R, BEND_R_316, K) and rebuild. **Ordering from SendCutSend:** use
   `sendcutsend/` and its `ORDER.md` (`scripts/export_sendcutsend.py`).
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
