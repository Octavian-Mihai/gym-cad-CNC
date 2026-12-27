# 3D Stable Curl: H cable attachment with padded forearm bar

![preview](h_preview.png)

Shaped like a capital **H**, seen from above:
- **Top bar:** the hand grip bar.
- **Bottom bar:** the padded forearm support bar, parallel to it.
- **Crossbar (the middle of the H):** joins them and carries the cable point. A chain loop wraps the
  crossbar between two printed flanges, and your carabiner clips to its quick link.

For curls, tricep pressdowns and pullovers. The forearm rests on the pad bar just behind the hand,
so the wrist stays neutral under the cable load. Hold the grip bar, lay the forearms across the pad bar.

All load-carrying parts are Rona plumbing pipe. Printed parts are grips, pad carriers and spacers.
Earlier concepts (single pipe bar, cradle) are in `old_concepts/`.

## Key dimensions (from the script, edit the top of `build_h_attachment.py`)
| | |
|---|---|
| Bar length | about 400 mm (16") |
| Grip bar to pad bar axis spacing | about 176 mm |
| Grip diameter | 32 mm knurled |
| Pad bar | 44 mm printed carrier + 14 mm foam, about 72 mm |

## Bill of materials
| Qty | Part | Notes |
|---|---|---|
| 4 | 3/4" x 8" black iron nipples | Two per bar. Length not verified at Rona; the [3/4" x 24" pipe](https://rona.ca/en/product/aqua-dynamic-threaded-steel-pipe-5583-240-0173688) is listed. |
| 1 | 3/4" x 6" nipple | The crossbar. Not verified. |
| 2 | 3/4" black iron tees | Rona lists an [Aqua-Dynamic 3/4" tee](https://rona.ca/en/product/black-iron-tee-3-4-5690001). |
| 4 | 3/4" pipe caps | A Rona [galvanized cap](https://rona.ca/en/galvanized-cap-0173594--1) is listed (confirm 3/4"). |
| 1 | About 300 mm of 5/16" chain + 5/16" quick link | Quick link needs a stamped load rating of at least 400 kg. Not verified at Rona. |
| 1 | Closed-cell foam sheet, 14 mm total (e.g. two 7 mm layers) | Wrapped on the pad carriers. Not verified at Rona. |
| - | Blue thread-locker, PTFE tape, 2 wrenches | For all threaded joints |

I did not check live stock, so confirm sizes in-store. Tee and cap dimensions vary by maker: measure
yours and set `TEE_A`, `E_TEE`, `E_CAP` at the top of the script, then re-run it.

## Printed parts (PETG, not PLA)
| File | Qty | Print |
|---|---|---|
| `fit_test_ring_x1.stl` | 1 | **Print first.** Must slide on the pipe with a slight rattle; adjust `FIT` if not. |
| `grip_sleeve_x2.stl` | 2 | Upright, 4 walls, 15% infill. 174 mm tall. |
| `pad_carrier_x2.stl` | 2 | Upright, 3 walls, 10% infill. About 180 cm3 each. |
| `crossbar_spacer_x2.stl` | 2 | Flange down, 4 walls, 30% infill. |

## Build
1. Thread the crossbar into the branch of each tee (thread-locker). The two tees must face each other.
2. For each bar: thread a nipple into each side of the tee run. Slide on the printed sleeve
   (grip sleeves on the top bar, pad carriers on the bottom bar), then thread on the cap.
3. On the crossbar: slide one spacer on, the chain loop, then the second spacer (flanges facing the loop).
4. Close the chain with the quick link around the crossbar. Wrap foam on the pad carriers and tape or glue it.
5. Check that all joints are tight and the tees are square before use.

## Strength (hand estimate, not certified)
Run `python3 build_h_attachment.py` to see the table. It is deliberately conservative: load doubled
for jerk, a stress concentration of 3 at the pipe threads, and **all the cable load carried by the grip
bar** (in practice the forearm bar shares some).

| Cable load | Crossbar | Grip-bar threads, hands at +/-110 mm | Hands at +/-170 mm |
|---|---|---|---|
| 20 kg | 21 MPa | 70 MPa (SF 2.9) | 120 MPa (SF 1.7) |
| 30 kg | 31 MPa | 106 MPa (SF 1.9) | 180 MPa (SF 1.1) |
| 40 kg | 41 MPa | 141 MPa (SF 1.5) | 240 MPa (SF 0.9) |

The weak point is the **threads where the grip bar enters the tee**, not the crossbar or the pipe.
**Suggested limit: 20 kg (about 45 lb) on the stack**, hands within +/-110 mm of centre. (An earlier
version of this README said 40 kg; that was for a single pipe bar, not this H.)
To go higher, use 1" pipe, tees and caps: the thread modulus doubles, so 40 kg then gives about SF 1.9
in the same worst case. That needs a bigger bore and grip diameter in the script.
Proof-test before curling: hang the assembled attachment from the cable point and load the grip bar
with twice your working weight.

## Not yet checked
- Fit and comfort on a real forearm (spacing, pad height).
- Joints loosening with use; re-tighten and use thread-locker.

Regenerate: `python3 build_h_attachment.py`.
