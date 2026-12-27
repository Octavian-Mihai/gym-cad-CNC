SPOTTER / DIP ARM  -  VERSION 1
================================
For a 3x3 in rack (11 gauge) with 5/8 in holes running side to side.
Each arm = 2 identical flat laser-cut plates straddling the upright, 7 spacer bolts, hitch pins.
A pair of arms = 4 plates.

WHAT IT DOES
  * Spotter arm: bar rests on the top edge, up to ~22 in out from the rack face.
  * Dip station: Mutant Metals 15 in steel handles pass sideways through the 1 in holes and both plates,
    held by knurled knobs. 15 holes, 2 in apart: handles can sit up to 28 in apart.
  * Storage: remove the TOP and MIDDLE hitch pins, the arm swings down on the BOTTOM pin.

FILES
  cut_file/plate.dxf            the file to send to SendCutSend (mm, one layer, no bends)
  assembly.step                 whole arm in 3D (plates, upright, pins, spacers, handles, knobs)
  drawings/plate_dimensions.png dimensioned drawing of one plate
  drawings/plate_measurements.txt  every hole and corner, in mm and inches
  drawings/swing_simulation.*   what touches the rack when the arm folds down
  views/                        labeled and clean pictures
  scripts/                      rebuilds everything:  python build_dip_arm.py   (then dimension_sheet.py, simulate_swing.py)

THE PLATE (origin = centre of the TOP pin hole; x along the arm; z up; rack front face at x = 38.1 mm)
  material        1/4 in (6.35 mm) A36 HRP&O steel, laser cut flat
  size            35.00 x 7.35 in (889.0 x 186.6 mm), 9.2 lb each
  outline         rear edge x = -38.1 (flush with the upright's back face) | top z = +45 | arm bottom z = -31.2 (arm is 3 in tall)
                  rack-end bottom z = -141.6 | rack-end front edge x = 90 | haunch ends x = 300 | tip x = 850.9
                  corner radii: rear R30, tip R25, haunch curve R150, rack-end front-bottom R100
  pin holes (3)   dia 16.5 mm at (0, 0), (0, -50.8), (0, -101.6)
  handle holes    15 x dia 26.2 mm at z = 6.9, x = 99.2 + 50.8 k  (k = 0..14; last = 810.4)
  spacer holes    7 x dia 10.3 mm: (62, 12) (330, 32.5) (580, 32.5) (832, 28) (230, -35) (531, -18.7) (734.2, -18.7)
  gap between the plates: 78 mm (upright is 76.2 mm); outside width of the pair 90.7 mm

ORDER (SendCutSend)
  Material "Mild Steel HRP&O", .250 in, upload plate.dxf, quantity 4 (for two arms). Limits: cutting 30x44 in, powder coat 30x36 in.

HARDWARE FOR A PAIR OF ARMS
  14  spacer bolts 3/8-16 x 4-1/2 in (grade 5 or 8), 28 washers, 14 nylock nuts
  14  spacer tubes, 5/8 in OD, 78 mm (3.07 in) long, +/-0.5 mm   (a 3 in spacer + one 1/16 in washer also works)
  up to 6  hitch pins 5/8 in x 4-1/2 in with clips (top, middle, bottom per arm)
  Mutant Metals 15 in STEEL (or stainless) handles + knurled knobs, 1 per handle position (aluminum is not for dips)

LOAD NOTES (hand estimates, NOT certified)
  Designed for a bar of up to 450 lb dropped on ONE arm with a 2.5x factor: plate bending 121 MPa (A36 yields ~250),
  rack-wall bearing safety factor 2.0 (5.0 at a plain 450 lb).
  Dips, max load per handle (rack wall limit): 1226 lb at the first hole ... 811 (4.4 in out) ... 344 (12.4 in) ... 219 (20.4 in) ... 150 lb at the last hole (30.4 in out).
  Two handles 28 in apart share your weight, so the farthest one sets the limit: about 300 lb of body weight.

BEFORE YOU RELY ON IT
  1. Confirm the handle's 1 in thread reaches through the stack: 3.57 in (two plates + gap) plus the knob. Rogue publishes no thread length.
  2. Measure the rack's wall thickness at the holes (I assumed 3 mm / 11 gauge).
  3. Hinge ONLY on the bottom pin. On the middle pin, spacer A touches the rack at ~84 degrees.
  4. Proof-test slowly with a bar before real use, never by dropping one. Inspect pin holes for stretching after any hard drop.
  5. Every strength number above is a hand calculation, not an engineering analysis.
