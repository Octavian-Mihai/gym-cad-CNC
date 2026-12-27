# Multifly-style rack attachment: master checklist

Status as of 2026-12-13, design v1.6: plate trolley + 4:1 cable system + retractor cartridge with a floating equaliser
pulley; one back plate with the cable routed inside (turning sheaves, spine, pivot pulleys between the ears); big index
discs and swappable arms; **zero-point drums with guide rollers and a pop-pin stop, so every arm works in both directions**.
About 43 kg of plate.

**Legend**
- `[x]` done and checked: by the script, a numeric solver or the 3D clearance check
- `[~]` done but only estimated or checked by eye; needs a real check
- `[ ]` not done
- **P0** blocks ordering steel, **P1** needed for a good v1, **P2** upgrade / nice to have
- 🔌 = an interface: freeze it so future parts bolt on (see section 7)

---

## 1. What is designed

### 1.1 Rack interface: carriage
- [x] Two 1/4 in plates straddle a 3x3 in upright, tied by 3 roller axles (v1.6b) 🔌
- [x] Two 5/8 in hitch pins (clevis pins), 6 in apart (fits 2 in hole pitch), joined by a staple bar: one hand pulls both (v1.6b) 🔌
- [x] 3 skate-wheel rollers on the front (below the pivot) and back faces: the carriage slides square when unpinned; 3D-checked at all 7 tilts
- [x] 0.9 mm clearance per side to the upright, for powder coat
- [x] 7 tilt-lock holes at R 110 mm, 0 to 90 deg in 15 deg steps 🔌
- [x] Pivot hole (3/4 in axle) 🔌
- [x] Cable keeper hole, placed where it clears the rack and ears at every tilt
- [x] Hole webs and edge distances checked (min web 12.2 mm, min edge 11.7 mm)
- [~] Carriage plate strength: only a hand estimate, no FE
- [~] Rack-wall bearing at the hitch pins: estimated as low load, not calculated for this part

### 1.2 Body (tilting)
- [x] One back plate (v1.5) with 2 bent ears that sit inside the carriage plates; the front plate is gone
- [x] Ears turn on a clamped 1 in tube (fixed the v1 error where the bolt would have locked the ears)
- [x] Tilt direction: body rises from horizontal (0) to vertical (90)
- [x] Flat pattern with bend lines, to SendCutSend's mild-steel bend specs (K 0.36, R 0.150 in at 1/4, 0.125 in at 3/16)
- [x] Spine cover (flat 3/16 in plate on 3 standoffs) over the cable down the middle; also the outer support of the sheave bolts
- [x] 3D interference check: body vs carriage, rack and pivot hardware at all 7 tilts
- [~] Bend allowance: assumed K, not confirmed by the fabricator
- [~] Ear strength at the bend under lock-pin load: estimated only

### 1.3 Arms
- [x] Swappable arms (v1.5): 1-1/4 in square tube in a 1-1/2 in square receiver on the paddle, 5/8 in hitch pin 🔌
- [x] Straight fly arm (handle 445 mm from the hub) and forward arm (T-grip 363 mm out, 232 mm in front)
- [x] Start angle: 216 mm index disc, 24 holes, two plungers 22.5 deg apart = 7.5 deg steps 🔌
- [x] Usable offsets (arms never close onto each other): hole A fly +15 to +127.5, forward +22.5 to +127.5; hole B fly
      -112.5 to 0, forward -105 to 0
- [x] Arm sweep 3D-checked in both directions at all 7 tilts, plus the extreme offsets at 0 / 45 / 90
- [ ] Arms still to design: fly arm with swivel handle, lateral-raise arm with elbow pad, hip arm with adjustable leg roller
- [~] Arm bending strength: not calculated

### 1.4 Drums (v1.6: zero-point)
- [x] Stack: back flange (3/16, with stop lug) + 2 cores (12.7 mm groove) + index disc, 4 x 3/8 in flat heads at R 45 🔌
- [x] Bronze sleeve bearing on a fixed 1 in axle tube clamped to the back plate 🔌
- [x] Cable end (ball in a keyhole in both cores) on the zero line: the radial line from the hub tangent to the turning sheave
- [x] Two 50 mm guide rollers below each drum: either way past ~15 deg from zero the cable is pinched and pulls with the
      full lever (94 % at 15 deg, 99 % at 20 deg)
- [x] Pop-pin stop (1/2 in pin, back plate) catches the back-flange lug: rest 20 deg past zero = full resistance from the start
- [x] Two holes per side: hole A works the drum 61 -> -29 deg, hole B 101 -> 191 deg; same cable length in both
- [x] Stop pin 55 MPa bending at a 1600 N leg; roller standoff 64 MPa; the empty hole is out of the lug's sweep
- [~] Keyhole holding force for the ball terminal: not checked
- [~] Cable life with a reverse bend at the slot mouth (round it R3): not assessed
- [~] Bore press fit on a laser-cut hole: needs honing, tolerance not controlled

### 1.5 Cable system
- [x] One cable (2070 mm between the balls): drum -> between the guide rollers -> turning sheave -> down the spine -> under
      the pivot pulley (between the ears) -> up over the floating equaliser pulley in the cartridge -> the same to the other drum
- [x] Pivot pulley pitch radius = cable-plane height (65.5 mm), so the leg is always tangent at any tilt 🔌
- [x] Keeper rod stops cable jump-off
- [x] Equaliser pulley: each arm always gets half the load; one-arm work just runs the cable over it
- [x] 3D check: cable clears every part at all tilts, both directions, arms at rest / end / mixed
- [x] Tilt / height / user compensation: automatic, by the retractor cartridge (spring take-up + ratchet lock + release cord)
- [~] Fleet angle at the equaliser up to 7.2 deg (tilt 90, both arms at the end): fine for wire rope, watch wear
- [~] Cable wear on steel pulleys and rollers: not assessed

### 1.5b Rack cable system (v1.2)
- [x] Plate trolley on the neighbouring upright: bent U plate, 4 roller axles (4 skate wheels) on the plain front/back faces 🔌
- [x] v1.4: 3/16 in U plate, 280 mm tall, windowed flanges, thin-wall horn: empty trolley 6.8 kg (was ~12)
- [x] 1-7/8 in plate horn, clamped by a 3/4 in rod (no welding)
- [x] Trolley rests on a fixed bottom stop; cable length set once at install

### 1.5c Retractor cartridge (v1.4; equaliser pulley since v1.5)
- [x] Floating equaliser pulley + spring reel + 48-tooth ratchet in one cartridge 🔌
- [x] Rides on the Multifly upright's front face on 2 UHMW pads, 440 mm above the pivot: goes wherever the carriage goes
- [x] Reel offset so the strap leaves straight above the equaliser, in its plane (no pitching)
- [x] Two pawls half a tooth apart: max 2.0 mm strap / 1.5 deg arm (2.9 deg one arm) before it locks
- [x] Self-engaging pawls (load pulls them in): release cord cannot drop a lifted weight
- [x] 1.5 m strap storage: pivot from 0.05 m to 1.47 m above the floor (assumed rack), any tilt
- [x] **Spring sized to lift the cartridge** (6.1 kg, 40 % margin: 84 N, 3.3 N-m preload). v1.3 got this wrong: its ~24 N spring
      could not lift the 11 kg block, so slack would not have been taken up
- [x] Spring cannot lift the empty trolley off its stop (230 N hold vs 154 N max): checked by the script
- [x] Loads at 60 kg plates: 2.9 kN on the pawl (91 MPa on one tooth layer), pawl tube 34 MPa, reel tube 68 MPa, equaliser axle 68 MPa
- [x] 3D check: cartridge clears body, arms, carriage, pivot pulleys, keeper and legs at all 7 tilts, arms open / closed / mixed
- [ ] **P1 Pad wear and guidance**: the pads only keep it off the upright; check it does not twist on one-arm reps
- [~] Pawl tooth bearing 98 MPa static: fine for A36, but check wear; through-harden or use 3/8 in plate for the ratchets if they peen
- [ ] Source the power spring (most likely gap: buy first, then adjust the pocket size)
- [ ] Prototype test: lock-up under a dropped-arm shock load, with a sandbag before plates
- [x] Top bracket (same part on both uprights): 2 plates, 2 hitch pins 4 in apart, hang tube 47 mm in front of the rack face 🔌
- [x] Route: trolley -> A -> over the pull-up bar -> U; 4:1 tackle U/D (bought double blocks with beckets); strap on D's becket
- [x] Force (straight fly arm): 0.43 kg per kg of trolley lifting, 0.28 lowering (7 sheaves at 0.97, assumed); lightest 2.2 kg per hand
- [x] Travel: trolley 486 mm per full 90 deg rep (both arms), half that with one arm
- [x] 3D check: tackle, fall and trolley line clear the brackets, bar, uprights, trolley and the Multifly at 0/45/90 deg
- [~] Loads at 60 kg plates (hand calcs, no shock factor): top bracket 3.2 kN, rack wall bearing 52 MPa, lock pin 1.9 kN
- [~] Sheave efficiency 0.97 assumed: measure it on the real build
- [ ] Rack dimensions (height, spacing, top holes, pull-up bar) all assumed

### 1.6 Pivot hardware
- [x] 1 in inner tube through ears, spacers and both pivot pulleys; 3/4 in bolt through the carriage plates (v1.5: no outboard
      plates, nothing outside the carriage); pivot axle 37 MPa
- [~] Bending numbers are hand calcs only

### 1.7 Outputs
- [x] 24 DXF flat patterns (mm, CUT / BEND / NOTE layers, thickness in the NOTE: 1/4 or 3/16 in)
- [x] STEP assemblies at 0 and 90 deg, cables included
- [x] Renders at 0 / 45 / 90 deg, flat-pattern sheet
- [x] BOM with every hardware size
- [x] Assembly guide
- [x] Parametric script + clearance script
- [ ] Dimensioned PDF drawings (for the fabricator and for you at the bench)
- [ ] Exploded view with part numbers

---

## 2. Must do before ordering steel (P0)

- [ ] **Measure your rack**: upright size, wall gauge, hole size and pitch, hole-to-hole height at the mount spot. Update the parameters and re-run
- [ ] **Measure the top of the rack**: are the top 2 holes free (pull-up bar brackets often use them)? Pull-up bar height and x position.
      The cable crosses ~22 mm above the upright tops
- [ ] **Check the trolley upright**: no J-cups or attachments in the trolley's travel; front and back faces plain (no holes) for the rollers
- [x] **Minimum load**: 2.2 kg per hand empty (v1.5 drums and lighter trolley; was 7.4 in v1.3). Lighter still: re-reeve to 2:1
- [ ] **Check the Multifly upright's front face** is plain from the carriage up to ~600 mm above the pivot (cartridge pads slide there)
- [x] **Reverse fly / hip abduction**: decided and built in (v1.6 zero-point drums)
- [ ] **Plywood mock-up**: cut arm, drum, pivot pulley and one carriage plate in 1/4 in ply, string it up, check cable path and hand positions
- [ ] **Body-fit check**: sit / lie in each position with the mock-up at the right height. Check handle reach, shoulder line vs hub axis, bench position
- [ ] **Fabricator review**: send DXFs, confirm bend deduction, min hole size for 1/4 in, kerf, whether they can ream the 31.6 mm bores
- [ ] **Strength check of the weak links** (section 5): ears, carriage plate around the pivot, axle cantilever, arm root
- [ ] **Hardware sourced** with real part numbers (section 6) and dimensions confirmed against the CAD (tube IDs especially)
- [ ] **Version control**: `git init` the project so every design change is tracked

---

## 3. Functions still to design (feature gaps vs the Multifly)

### 3.1 Movements
- [x] **Resistance both ways** (v1.6): zero-point drums; the pop-pin in hole A or B picks the direction (no re-threading)
- [ ] **P1 Hip abduction / adduction**: needs the hip arm (leg roller); check the arm height at 90 deg tilt
- [x] **P1 Single-arm work**: the cable runs over the equaliser pulley; each arm still gets half the load (3D-checked)
- [ ] **P2 Seated pec deck vs standing high-to-low**: list exact settings (carriage height, tilt, stop holes, handle hole) for each exercise

### 3.2 User interface
- [ ] **P1 Handles**: rotating grip on a 1/2 in bolt (sleeve, bearing, end cap), designed to the handle-hole interface
- [ ] **P1 Arm pads**: elbow / forearm pads for pec deck and hip work
- [ ] **P1 Quick tilt change**: spring pop-pin instead of a hitch pin, and a handle on the body to lift it
- [ ] **P1 Tilt counterbalance or support**: the body is heavy to hold while re-pinning (stand, strap, or gas spring)
- [x] **Quick stop change**: pop-pin drum stops (v1.6); start angle by index plungers (v1.5)
- [ ] **P2 Angle markings**: etch 0 / 15 / ... / 90 and stop-hole numbers into the plates (laser etch layer in the DXF)
- [x] **Cable-length adjuster**: replaced by the retractor block (v1.3)

### 3.3 Storage and handling
- [ ] **P1 Wall storage bracket** (the Multifly lifts off onto one): bracket plates matching the carriage pin pattern 🔌
- [~] **P1 Lifting points / handles**: unit is about 36 kg; the staple is the carriage handle (v1.6b). Still holding the weight
      by hand while the pins are out: add a counterbalance (gas spring or the trolley) if one person finds it too heavy
- [ ] **P2 Split for storage**: lift the body + arms off the carriage without removing the cable (quick-release pivot?)

### 3.3b Cable system
- [ ] **P1 Re-reevable ratio**: mark how to run the tackle at 2:1 (bypass one sheave pair) and 3:1 (dead end on D's becket) for light days
- [ ] **P1 Trolley stop at the top**: a hard stop below block A so a dropped arm can't slam the trolley into the bracket
- [ ] **P1 Block twist**: check the swivels don't let U and D spin and twist the 4 parts together (anti-twist link or fixed-eye blocks)
- [ ] **P1 Cable guard** where the fall crosses above the pull-up bar (sleeve or a small fairlead), if you do pull-ups there
- [ ] **P2 Weight-stack option**: a guided selectorized stack in place of the plate trolley, same top bracket interface
- [ ] **P2 Rear-upright version** of the trolley, to keep both front uprights free

### 3.4 Safety
- [ ] **P0 Pinch points**: drum / flange nip, cable into the guide rollers, lug-to-stop-pin, body tilt-to-carriage. Add guards or covers
- [ ] **P1 Cable failure**: what happens if a leg snaps (arm flies, block drops). Add a stop or catch
- [ ] **P1 Pin retention**: lanyards and safety clips on every removable pin
- [ ] **P1 Edges**: deburr / radius spec for all hand-contact edges
- [ ] **P2 Load label**: max cable load etched on the carriage

---

## 4. Make it the best version (performance)

### 4.1 Resistance
- [x] **Raise the force ratio**: solved in v1.2 with the 4:1 tackle (0.81 kg at each hand per kg of trolley, lifting)
- [ ] **P2 Reduce friction**: ball-bearing sheaves everywhere (7 sheaves now; each 1 % gained is ~7 % less lifting / lowering spread)
- [ ] **P2 Cam drum** (the upgrade the Multifly is built around): non-circular core to shape the resistance curve
  - [ ] Choose a target strength curve for each movement
  - [ ] Solve the cam profile in the script
  - [ ] Check that the leg can stay parallel (the tangent point moves on a cam, so the leg moves sideways: pivot-pulley groove width or a guide is needed)
  - [ ] Keep the same bolt ring and bore, so a cam is a drop-in core 🔌
- [ ] **P2 Resistance curve plot**: hand force vs arm angle for each setup, output by the script

### 4.2 Smoothness and life
- [ ] **P1 Nylon / acetal pulleys** for the pivot pulleys, same pitch diameter (cable life)
- [ ] **P1 Cable spec**: nylon-coated 3/16 in cable, terminals rated above the cable
- [ ] **P2 Ball bearings** instead of bronze sleeves at the arm hubs (flanged bearings in a bored hub)
- [ ] **P2 Thrust washers** (UHMW) at every turning joint: ears, drums, pivot pulleys
- [ ] **P2 Anti-rattle**: tolerance stack on the lock pin and ear-to-carriage gap

### 4.3 Weight and cost
- [x] **Lightening** (v1.4): centre window in both body plates, windowed trolley flanges, skeletonised cartridge cheeks
- [x] **Thinner plate** where it is not loaded: drum and pulley flanges, trolley, top brackets, cartridge cheeks / reel flanges in 3/16 in
- [ ] **P2 Carriage lightening** after the FE check (carries the whole load: left at 1/4 in, no windows)
- [ ] **P2 Nest all parts** on standard sheet sizes, get 2 quotes
- [ ] **P2 Cost sheet**: plate, hardware, coating, cable, total

---

## 5. Engineering verification (still to do)

- [ ] **P0 Define the design load**: max cable tension x safety factor (say 150 kg cable, factor 2)
- [ ] **P0 FE or hand calc, each part**:
  - [ ] carriage plate around the pivot and lock holes
  - [ ] ear bend under lock-pin and pivot load
  - [ ] arm root at the hub (user pushing on the handle while the arm is on its stop)
  - [~] stop pop-pin in bending (hand calc 55 MPa at a 1600 N leg; use a hardened pin) and the drum lug in bearing
  - [ ] pivot axle cantilever, bending + bearing in the carriage plate
  - [ ] keyhole anchor pull-out
  - [ ] rack wall bearing at the hitch pins (the spotter-arm project has the method)
- [ ] **P1 Abuse cases**: dropping the arms onto the stops, someone leaning on the body, mounting by one person
- [ ] **P1 Fatigue**: thousands of reps on the drum bolts and keyhole
- [ ] **P1 Tolerance stack**: laser kerf on press-fit bores, tube length errors, powder-coat thickness
- [ ] **P2 Physical proof test**: hang 2x the design load statically before first use

---

## 6. Sourcing

- [ ] **P0 Choose the fabricator**: SendCutSend / Laseo, bending included
- [ ] **P0 Hardware with part numbers**: every line of BOM.md mapped to a real SKU
- [ ] **P1 Check tube IDs and ODs** against the 3/4 in rod / 1 in tube / 1-1/4 in spacer stack
- [ ] **P1 Pulley block** rated for the cable, swivel eye, 3 in sheave for 3/16 in cable
- [ ] **P1 Bronze sleeves** in 1 in ID x 1-1/4 in OD x 3/4 in, buy spares
- [ ] **P2 Powder-coat shop**: masking list (bores, grooves, carriage inside faces)

---

## 7. Upgradeability: frozen interfaces

Treat these as fixed contracts. Any future part (cam, handles, pads, storage, other racks) must use them, so v1 parts never need recutting.

| # | Interface | Value now | Lets you swap |
|---|---|---|---|
| I1 | Carriage pin pattern | 2 x 5/8 in pins, 6 in apart, 3x3 in upright | carriage plates for other racks (2x3, 1 in holes, Westside pitch) |
| I2 | Carriage to body pivot | 3/4 in axle, ear outer span 76.2 mm | a different body (seat, bench, single arm) |
| I3 | Tilt lock | R 110 mm, 15 deg grid, 5/8 in pin | finer grid (7.5 deg), or extend below 0 / above 90 |
| I4 | Hub stack | back plate 40, back flange 54.4, cores 59.1, disc 71.8, paddle 79.8 mm along n | other drum stacks |
| I5 | Hub | U 310, Y +-170, fixed 1 in tube on a 3/4 in bolt | different hub positions |
| I6 | Drum mount | 4 x 3/8 in on R 45, 31.6 mm bore, keyhole between two bolts | **cam drums**, bigger drums |
| I7 | Cable plane | 65.46 mm from the pivot along n | must stay put: the pivot pulley size depends on it |
| I8 | Leg position | Y +-14 mm at the pivot (spine), equaliser legs at +-38 | bigger pulleys move it |
| I9 | Arm socket | 1-1/2 in square receiver, 5/8 in hitch pin | any new arm shape |
| I10 | Index + stop | 24 holes on R 93 (disc), stop pins on R 116.5, holes A and B | range limiters, more stop holes |
| I11 | Retractor strap | 1 in strap eye on a 3/8 in quick link at D's becket, strap plane 40 mm in front of the rack face | other ratios, load cell, any cable machine instead of the trolley |
| I12 | Top bracket | 2 x 5/8 pins 4 in apart from the top, hang tube 40 mm in front of the rack face | other blocks, a second hang point, rear-upright routing |
| I13 | Trolley | rollers on front/back faces, 1-7/8 in horn, cable bolt at (70, 122) | bigger horn, second horn, stack guides |
| I14 | Cable ends | swaged ball in each drum keyhole, one cable over the equaliser | cam drums (other lengths), load cell under the equaliser |

### To do for upgradeability
- [ ] **P1 Move all parameters into one file** (`params.py` or YAML), versioned, so each variant is a parameter set and not a code edit
- [ ] **P1 Variant support in the script**: rack profiles, drum profiles (round / cam / reverse), handle options
- [ ] **P1 Version etch**: part name + version laser-etched on every plate
- [ ] **P1 Spare accessory holes**: a 1/2 in hole grid on the body front plate for future attachments, placed clear of the cable legs
- [ ] **P1 Decide I8 for the cam**: a cam moves the tangent, so either widen the pivot-pulley groove or add a lead-in guide
- [ ] **P2 Interface drawing**: one page that shows I1 to I11 with dimensions
- [ ] **P2 Changelog** in the README for each version
- [ ] **P2 Regression checks**: `clearance.py` and the geometry checks run as one command and fail loudly

---

## 8. Documentation

- [ ] **P1 Fabricator pack**: DXFs + a PDF per part with material, thickness, qty, bends, critical holes
- [ ] **P1 Exploded view** with item numbers matching the BOM
- [ ] **P1 Setup cards**: one per exercise (carriage hole, tilt, stops, handle hole, cable clip point)
- [ ] **P2 Maintenance**: cable inspection, bushing lube, bolt re-torque schedule
- [ ] **P2 Photos / notes from the build** fed back into this checklist

---

## 9. Build and test plan

- [ ] Plywood mock-up (section 2)
- [ ] Order steel + hardware
- [ ] Dry-fit uncoated, check every fit and the full sweep at all tilts
- [ ] Static proof load
- [ ] Light dynamic test, every exercise
- [ ] Coat
- [ ] Final assembly, label pins and loads
- [ ] Use for 2 weeks, log issues, feed them into v1.2
