# Handoff: Multifly rack attachment, session of 2026-12-13

State: **design v1.6b**. Everything below is in the parametric scripts (`scripts/`), run with `.venv/bin/python`.
No git repo here, so nothing is committed. Backups of the previous script versions are in the session scratchpad only:
- `build_multifly_v15.py`
- `build_multifly_v16a.py`
- `build_web_guide_v15.py`

Older archive: `archive/v1.4/`.

## What was done

### v1.6: every arm works in both directions (zero-point drums)

- **Cable end at the zero point.** The cable's ball end sits in a keyhole on the drum's "zero line". The cable leaves the drum
  between **two 50 mm guide rollers**. Turn the drum either way and the cable wraps under one roller and pulls with the full
  drum lever (94 % at 15 deg from zero, 99 % at 20 deg).
- **Pop-pin stop.** A pin behind the back plate catches a lug on the drum's **back flange**. It holds the drum 20 deg past zero,
  so every rep starts at full resistance.
- **Choosing the direction.** There are two holes per side; both sides must use the same hole. Same cable and same length in
  both directions, so switching does not move the cartridge.
  - **Hole A**: the arms swing toward the top of the body (tilt 0 chest fly; tilt 90 lateral raise, hip abduction).
  - **Hole B**: the arms swing away from the top (tilt 90 straight-arm pulldown, hip adduction; tilt 0 rear delt fly).
- **Other parts that changed:**
  - The drum groove is now 2 core plates (`drum_core` x4).
  - The disc, paddle and arm sit 6.35 mm further out.
  - The turning sheaves moved 27 mm toward the pivot.
  - The drum bolt pattern turned so a disc window sits over the keyhole (drop the ball in through it).
  - One cable, 2070 mm.
- **Checks, all passed:**
  - 2D: webs, edges, roller and pin clearances, lug sweep.
  - 3D clearance: **111 poses, no interference**. That covers both arm types, both directions, all 7 tilts, and the extreme
    start angles.
  - Whole rack with the cable system: no interference at 0 / 45 / 90.
- **Loads and force:**
  - Stop pin 55 MPa bending; roller standoff 64 MPa.
  - 0.43 kg per hand per kg on the trolley; lightest setting 2.2 kg per hand.
- **Usable index offsets:**

  | Arm | Hole A | Hole B |
  |---|---|---|
  | Fly arm | +15 to +127.5 | -112.5 to 0 |
  | Forward arm | +22.5 to +127.5 | -105 to 0 |

- **Renders in `previews/`:**
  - `render_tilt0/45/90.png`
  - `render_tilt90_forward_arms.png`
  - `render_tilt90_modeB_pulldown.png`
  - `render_drum_closeup.png`
  - `zero_point_sequence.png` (a full rep in both directions, drawn by the new `scripts/zero_point_sequence.py`)
- **Docs updated for v1.6:** BOM.md, ASSEMBLY.md (threading between the rollers, how to switch A/B), README.md and CHECKLIST.md.
- **Web guide.** `multifly_guide.html` was rebuilt for v1.6:
  - hole A / B buttons;
  - an animated "change direction" demo;
  - the cable drawn between the rollers;
  - stop pins shown in the hole in use.

  Its code was checked (syntax, and its cable path matches the CAD within 1 mm), but **nobody has looked at the page on screen
  yet**.

### v1.6b: one-person carriage height change (started at the end of the session)

- **Rollers.** 3 skate-wheel rollers between the carriage plates (52 mm, 608 bearings, M8 axles, which also tie the plates):
  - one on the upright's front face below the pivot;
  - two on the back face, top and bottom.

  There is no top-front roller because the cable legs run up the front face there.
- **Staple.** The two hitch pins (now 5/8 in headed clevis pins) are joined by a laser-cut staple bar (`staple_bar_x1.dxf`),
  clamped by two shaft collars and held with R-clips. One hand pulls both pins.
- **Checks:**
  - 3D check of the new parts against everything: **clear at all 7 tilts**, rest and end of range, both directions.
  - 2D: carriage plate min web 12.2, min edge 11.7; staple OK.
- **Docs updated:** BOM rows, ASSEMBLY step 6, README "What changed in v1.6b", CHECKLIST 1.1 / 3.3, and the web guide text
  (staple, rollers, one person).

## What is left (in order)

1. **Finish the v1.6b rebuild.** It was still running at the end of the session. The DXFs were written; it was on the STEP files
   and renders. Re-run it to be sure, then look at `previews/render_carriage_closeup.png`:

   ```bash
   .venv/bin/python scripts/build_multifly.py
   ```
2. **Rebuild the web guide** (about 3 min) so it shows the rollers and staple:

   ```bash
   .venv/bin/python scripts/build_web_guide.py
   ```
3. **Open `multifly_guide.html`** (needs internet for the 3D viewer). Try:
   - Use tab: the hole A / hole B buttons and the arm sliders;
   - Move tab: "Show it" for changing direction, and the height buttons.

   Claude could not open it in its own browser: the file is too big to open directly, and the small local-server config it
   needs was refused.
4. **Optional:** run the full clearance suite once more for the record. It takes about 30 min and uses a lot of CPU:

   ```bash
   .venv/bin/python scripts/clearance.py
   ```

   ```bash
   .venv/bin/python scripts/clearance.py --mode B
   ```
5. **Next design work, already discussed:**
   - New arms: a fly arm with a **swivel handle**, a **lateral-raise arm** with an elbow pad, and a **hip arm** with an
     adjustable leg roller.
   - Carriage restyle and a cartridge cover.
   - A counterbalance for the carriage (see question 3).
6. **Before ordering steel** (CHECKLIST section 2):
   - plywood mock-up of the drum, rollers and stop pin;
   - confirm the rack dimensions;
   - the fabricator to confirm the bend K-factor.

## Questions you will need to answer

1. **Web guide.** When you open `multifly_guide.html`, does the hole A / hole B switch look right? Can Claude add the small
   `.claude/launch.json` (a local web server on port 8765) so it can open and test the page itself next time?
2. **Carriage render.** Once you see `render_carriage_closeup.png`: are 3 rollers enough, or do you want a 4th (a top-front
   roller would need a narrower wheel squeezed between the cable legs)?
3. **Holding the weight.** With the staple and rollers you still hold about 36 kg while the pins are out. Is that OK for one
   person (tilt to 90 deg first, move one or two holes at a time)? If not, which counterbalance: a gas spring, or using the
   plate trolley?
4. **New arms.** Which first: swivel-handle fly arm, lateral-raise arm, or hip arm? For the hip arm, do you train standing at
   tilt 90 or lying?
5. **Mode B start angle in the guide.** It defaults to an index offset of -45 deg (checked). The pulldown render used -97.5.
   Which do you use most?
6. **Find-skills step** (your standing instruction). Search with `npx skills find <query>`, check install counts and source, and
   only install if you say yes. Not done yet for this plan.
