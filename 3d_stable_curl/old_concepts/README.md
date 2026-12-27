# 3D Stable Curl: pipe-core cable curl bar (3D-printed grips + Rona steel pipe)

Straight 24" cable curl bar for a carabiner/cable clip. **All load goes through one continuous
3/4" steel pipe** and a chain loop around its centre. Printed parts are only grips and spacers.

![preview](curl_bar_preview.png)

## Why it is stable
- **No joints in the load path.** One unbroken pipe, no center threads, no drilled holes.
- **Pull line passes through the bar axis.** The chain loop wraps the pipe itself, so the cable
  does not twist the bar in your hands the way an eye hung below the bar would.
- **Chain loop is captured** between two printed flanges (28 mm of bare steel groove).
- **Stack is clamped by the two pipe end caps**: grips and flanges cannot walk along the pipe.
- Grips spin freely on the pipe (smooth for wrists). The loop can slide around the pipe too.

## Bill of materials
| Qty | Part | Notes |
|---|---|---|
| 1 | 3/4" x 24" threaded steel pipe | [Aqua-Dynamic at Rona](https://rona.ca/en/product/aqua-dynamic-threaded-steel-pipe-5583-240-0173688), about $10 on search day. Confirm it is **3/4" and 24"** and has standard wall (about 2.9 mm). |
| 2 | 3/4" pipe cap (female NPT) | Rona lists a [galvanized cap](https://rona.ca/en/galvanized-cap-0173594--1) (confirm size on the shelf). Black caps were not found on rona.ca; Canadian Tire and Home Hardware carry them. |
| 1 | Chain about 300 mm, 5/16" proof-coil or better | Sold by the foot. **Not verified on rona.ca.** Alternative: a rated lifting sling. |
| 1 | 5/16" quick link (or screw-pin shackle) | Closes the chain into a loop; your carabiner clips here. Must have a **working load limit stamped on it**, at least 400 kg. **Not verified on rona.ca.** |
| 1 | Blue thread-locker (or PTFE tape + wrench-tight) | For the caps |
| - | 2 adjustable wrenches or a pipe wrench | To tighten caps |

I could not check live stock or prices, so confirm in-store.

## Printed parts (PETG or ASA, not PLA)
| File | Qty | Size | Print |
|---|---|---|---|
| `fit_test_ring_x1.stl` | 1 | 10 mm ring | **Print first.** Should slide on the pipe with a slight rattle. Tight: raise `FIT_PER_SIDE`; loose: lower it, then re-run the script. |
| `grip_segment_x4.stl` | 4 | 32 mm OD x 133.5 mm | Stand upright, 0.2 mm layers, 4 walls, 3 top/bottom, 15% infill, brim |
| `center_flange_x2.stl` | 2 | 50 mm OD x 8 mm | Flat on bed, 4 walls, 30% infill |

Each grip is about 24 cm3 of plastic; the whole set is under 150 g.

## Build
1. Cut nothing: use the 24" pipe as bought. Deburr and wipe the threads.
2. Thread one cap on one end with thread-locker/PTFE, wrench-tight.
3. Slide on: 2 grips, 1 flange (**flat face toward the centre**).
4. Slide the chain loop onto the pipe centre, then the second flange, then 2 more grips.
5. Close the chain around the pipe with the quick link, so it sits between the flanges.
6. Thread on the second cap. Measure the exposed pipe between the cap faces: if it is not
   580 mm, change `CAP_ENGAGE` (or `PIPE_LEN`) in `build_curl_bar.py` and re-run. Up to a few mm of
   slack is fine.
7. Clip your carabiner into the quick link.

## Proof test before you curl
Hang the finished bar by the chain loop from a solid anchor, and hang **2x your intended weight**
from the grips (a loaded backpack works) for a minute. Check the caps, quick link and pipe for
movement or bending. Re-check the caps every few weeks.

## Strength (hand calculation, not certified engineering)
3/4" Sch 40 pipe, bending section modulus about 1.16 cm3, load doubled for jerk. Yield is taken as
205 MPa (A53 Grade A); galvanized pipe from a retail store may differ.

| Cable load | Hands at +/-100 mm | Hands at +/-250 mm (wide) |
|---|---|---|
| 30 kg | 25 MPa (SF 8) | 64 MPa (SF 3.2) |
| 40 kg | 34 MPa (SF 6) | 85 MPa (SF 2.4) |
| 60 kg | 51 MPa (SF 4) | 127 MPa (SF 1.6) |

**Suggested limit: 40 kg (about 90 lb) at the stack.** The steel pipe is not the weak point; the
chain and quick link are. Use components with a stamped load rating and do not exceed it.

## Assumptions
- Cap thread engagement of 15 mm each (a guess; measure yours).
- Straight bar: there is no EZ-curl wrist angle.

Regenerate everything: `python3 build_curl_bar.py` (needs numpy and matplotlib).

---

# Add-on: padded forearm-support cradles (concept v1)

![attachment](attachment_preview.png)

Reduces wrist strain by letting the forearm rest in a padded trough right behind the hand, so the
wrist is held neutral instead of bending under the cable load. For curls, pressdowns and pullovers.
The steel pipe still carries all the cable load; the cradle only positions the forearm.

**How it works**
- Each `forearm_cradle_x2.stl` is a 170 mm split grip sleeve (knurled 110 mm grip zone, smooth end
  collars) that slides on the pipe and is locked with **two hose clamps** over the end collars.
- Two arms run back outside the palm to an open-rib trough (84 mm wide inside, 4 gaps for a strap).
- **Angle is adjustable:** loosen the clamps and rotate the cradle. Trough up for curls with
  palms up, trough over the forearm for pressdowns.
- Grips sit 214 mm apart centre to centre (change `SLEEVE_LEN` / `CRADLE_CENTER_X`).
- Outer 97 mm knurled grips and the centre flanges are the same as the pipe bar above.

**Extra parts**
| Qty | Part | Notes |
|---|---|---|
| 4 | Worm-gear hose clamps covering 40 mm (1-5/8") | Not verified on rona.ca |
| 2 | 1" hook-and-loop straps (about 600 mm) | Through the rib gaps, around forearm and trough. Not verified on rona.ca |
| 1 | Closed-cell foam sheet, about 10 mm | Glue into each trough. Not verified on rona.ca |

**Print:** `forearm_cradle_x2.stl` x2 (identical, no mirroring), PETG, 4 walls, 25% infill, supports
needed under the arms and collars. Part is 170 x 224 x 62 mm, so it fits a 220 mm bed.
The shells overlap, so use a slicer that merges overlapping bodies (Orca and Cura do).

**Not yet checked:** fit on a real forearm (trough radius is `TROUGH_R_OUT`), whether the hose clamps
hold the sleeve against twisting under load, and print quality of the thin arms. Print one first.

Regenerate: `python3 build_forearm_cradle.py`.
