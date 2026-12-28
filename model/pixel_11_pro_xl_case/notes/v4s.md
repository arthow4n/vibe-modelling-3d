# V4S print and fit evidence

**Earlier Pixel 11 Pro XL case.** The owner found all three lower port supports too hard to remove. [Current grip and case](../../pixel_grip/README.md).

[V4S instructions at the time](https://github.com/arthow4n/vibe-modelling-3d/blob/afd08e4571ffdf0262840dd88c3d3c86913abe04/model/pixel_11_pro_xl_case/README.md) · [Three inserts and top relief](../port_support.py) · [Port diagram](../renders/v4s/ports.png) · [Swivel and controls](../renders/v4s/section.png)

The owner reported problems with **all three lower openings and the top mic**. The V4 support probe had flagged only USB. This mismatch makes each opening a separate physical check, including openings the automatic probe ignores. See the [report](../README.md#verification-and-print-status) for revision uncertainty. Sag, bonding and controls that resist bending are possible explanations.

## Lower rail and microphone

Each lower insert grows on three 0.68 wide × 1.8 deep feet. Their 0.85 tall straight sections provide a clipping zone. The shoulders merge above the openings between the feet. A ramp grows a central grip 2 mm beyond the case so it can be held without reaching behind the rail. The 10.7 wide cap follows the roof 0.32 below it. This is a sacrificial catch for drooping TPU. It still asks the first roof line to bridge. Test removal before fitting the phone, even if the openings look clean. Expect to use fine cutters. Strings or bonded layers can make removal difficult.

[STEP checks](../check_supported.py) subtract the intended insert solids from the full shell. Two-way solid differences against V4 at the lower rail were under 0.00001 mm³. Each insert clears the restored shell at 0.2, 1, 2 and 4 mm outward offsets. The supported strip and upper frame match crops from the reimported shell. Outside the separately changed button pockets, mic and swivel bore the shell matches the prior design. The camera insert also matches. Checks model a flush cut and cannot predict burrs, stretch or whether tools fit individual prints.

The upper opening stays at X 25, Z 7.4 in print coordinates. Its diamond-shaped relief retains the V4 passage, easing the lower corners around the old throat. The upper faces meet at a rounded point, rising 45° toward the screen. The V4 3 × 2 mic, 12 × 6 USB and both 11 × 3 audio gauges still pass. Listen for changes to recorded sound and playback. Passing a gauge cannot establish acoustic performance.

## Button design and evidence

- [Cuttlephone](https://cuttlephone.com/) shows integrated push-through TPU buttons. This design keeps the entire exterior covered and has no loose actuators.
- The [Pixel 10 maker](https://www.reddit.com/r/BambuLab/comments/1tszlw7/20_prototypes_later_my_first_tpu_phone_case/) found small membrane changes affected the click. Compare the short rails using the same print conditions.
- The [Pixel 7 maker](https://www.reddit.com/r/functionalprint/comments/1xgoiaq/pixel_7_case_31_design_revisions_and_11_prints_to/) used exterior bumps, interior relief and a rest gap. That project's 1 mm gap does not establish a suitable value for this phone.
- [Separate PLA controls in a TPU iPhone shell](https://www.reddit.com/r/functionalprint/comments/qhal7p/my_iphone_13_pro_cases/) remain a fallback if integral pads fail. They would require more assembly and another retention interface.

The [shared key builder](../shell.py) sets pad gap separately from skin thickness. The [comparison plate](../buttons.py) holds the 0.22 gap and exterior marks constant. V4 has a 0.84 skin and shared rocker recess. The notched V4S rail uses a 0.76 skin, a 7.5 high pocket instead of 7.2, an R0.32 internal blend and a 2 wide rib at the rocker pivot. The rib bridges the flexible region and leaves 0.32 to the key. These changes are tested as a group. At equal span, the strip bending stiffness ratio from thickness alone is (0.76/0.84)³ ≈ 0.74. The rib, perimeter, TPU stretching and extrusion paths also affect force.

Both coupons retain the complete rail cross section including return lip over 56 mm of length. They match the corresponding delivered cases except for the ID notch. Contact lands at all three positions clear the phone by 0.22 at rest. Moving one land inward 0.20 clears, while 0.26 gives local contact confined to its own key region. This rigid check isolates the contact locations. The continuous material can still couple the controls. The full-shell test must check real clicks, return, rocker crosstalk and light side squeeze.

## Swivel tradeoffs

| Nominal dimensions in mm | V4 | V4S |
|---|---:|---:|
| Aperture / rotating neck / visible base diameter | 36.4 / 35.8 / 38.0 | 33.6 / 33.0 / 35.2 |
| Inside width / arm width | 26.2 / 4.2 | 24.0 / 4.2 |
| Flange diameter / flange thickness | 71.6 / 1.4 | 71.6 / 1.4 |
| Flat contact radii | 18.45–35.35 | 17.05–35.35 |
| Minimum flat overlap after 0.30 lateral shift | 16.6 | 18.0 |
| Available flat area measured from STEP, mm² | 2856.40 | 3012.54 |
| Folded projection beyond disc | 14.7 | 15.0 |

Both common planar areas were measured on the reimported mating faces. The 5.5% increase provides additional bearing surface. The full-thickness 1.4 TPU land remains continuous at both lateral limits. Retain the 0.25 journal fillet, 0.45 pocket root and flange radius. Six PETG walls and 60% infill aim to reinforce the smaller core. The nominal solid neck area falls from 1007 to 855 mm². For the same bending moment a solid circular section would see about 28% more peak bending stress, scaling as the inverse cube of diameter. A short printed neck with a fillet and infill differs from this approximation. The wider flexible shelf can peel. Neither the section calculation nor the larger overlap establishes a safe load.

A Ø32 passage intersects the upright V4S hoop. The V4 hoop also fails the new Ø33.6 passage. V4S fits within radius 16.4 upright, leaving at least 0.4 per side. A Ø23.8 finger gauge clears the open hoop and boss. Check actual comfort and folded snagging. The bead requires rolling the empty case over it. Twelve offsets through 55 mm clear a temporary Ø35.6 opening, a 6% enlargement proxy. Do not force it. The installed flange remains 0.60 below the phone. The same [fold, spin, tilted load and phone checks](../check_fit.py) cover 0–180° in 5° steps, the axisymmetric swivel at 30° steps, and a forbidden 0.5° tilt in eight directions. The tilted flange hits only one sector at the witness radii, leaving more than 0.28 to the phone in that isolated pose. Pulling sideways at the upright crown still has about 39 mm of leverage to the bearing plane. Test over padding as described in the guide.

## QIDI Q2C toolpaths

OrcaSlicer 2.4.2 completed all four centred layouts with no primary log notices. The [path checks](../supported_paths.py) compare each input with the shipped STL and require zero automatic support strokes. The separate 30° probe still proposes interfaces at the three lower port positions on both case layouts. Use the built-in inserts alone for the trial. See [full shell import and local export](import.md) for the corrected STEP. Physical printing remains unverified.

| Layout | Material estimate | Estimated time |
|---|---:|---:|
| Supported trial | 14.69 g | 1 h 54 min |
| Button pair | 5.12 g | 43 min |
| Supported case | 35.85 g | 4 h 23 min |
| Compact ring | 12.20 g | 26 min |

- TPU 95A assumed, 230 °C and 9 mm³/s preset limit. Keep the broad back on the bed, the guard on its foot and the controls upright. On both TPU case layouts, deposited paths run from every floor into the nine separate clip points, then up the middle of each insert to the cap. USB cap ends at Z 11.72 and roof starts at 12.20. Both audio caps end at 11.40 and roofs start at 11.88. Each central section has two empty 0.16 layers. The longest X overhang moves remain 6.04 at USB and 1.72 at each side. The intended benefit is limiting sag across those spans. Neither the gap nor clean clipping is guaranteed after printing.
- The previous mic had a 0.87 overhang move. The revised top region has no marked overhang wall above Z 9 on either plate. At mid-wall its nominal sliced width falls 0.32 per 0.16 layer from 5.82 at Z 8.52 to 0.38 at 11.24. The button surrounds carry two lines at the measured sections. Pad and rib positions agree within 0.04 in the measured sliced sections. This describes planned paths only.
- PETG 245 °C first then 250 °C. The hoop and flat pin ends start beside the flat flange. The two components have 9 mm minimum nominal stroke separation across 22 shared layers. Arm sections show 6–10 substantial lines. Pin ends retain strokes from layer one. Sockets at Z 7.8 and 8.0 measure 5.07–5.08. Maximum measured perimeter step on the bead is 0.205. Inspect pin spread, socket sag and layer adhesion before assembly.

## Reproduce from the repository root

Use writable HOME. The evaluator can exit 2 for automatic support review. Inspect the primary results and support probe separately.

```sh
d=model/pixel_11_pro_xl_case
mkdir -p .execution
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
python3 - "$p/qidi-q2c-0.20-standard-adaptive-cubic-7.json" <<'PY'
import sys,json
tpu=json.load(open("model/filament_swatch_box_study/notes/quiet_q1_profiles/tpu_020_2walls_7percent.json"))
tpu.update(name="V4 TPU",layer_height="0.16",initial_layer_print_height="0.2")
json.dump(tpu,open(".execution/v4tpu.json","w"))
settings=json.load(open(sys.argv[1]))
settings.update(name="V4S PETG", wall_loops="6", sparse_infill_density="60%", brim_type="no_brim")
json.dump(settings,open(".execution/v4spetg.json","w"))
PY
./evaluate_model.py $d/buttons.py --views none --slice --slice-placement center --slice-keep-run --report .execution/buttons4s.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4tpu.json --slice-filament model/tpu_damping_box/profiles/tpu95a.json
./evaluate_model.py $d/supported_case.py --views none --slice --slice-placement center --slice-keep-run --report .execution/flex4s.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4tpu.json --slice-filament model/tpu_damping_box/profiles/tpu95a.json
./evaluate_model.py $d/supported_trial.py --views none --slice --slice-placement center --slice-keep-run --report .execution/trial4s.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4tpu.json --slice-filament model/tpu_damping_box/profiles/tpu95a.json
./evaluate_model.py $d/compact_ring.py --views none --slice --slice-placement center --slice-keep-run --report .execution/rigid4s.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4spetg.json --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
./execute.py $d/supported_paths.py .execution/flex4s.json .execution/trial4s.json .execution/buttons4s.json .execution/rigid4s.json
./execute.py $d/verification.py --variant V4S
./execute.py $d/verification.py --variant V4
./execute.py $d/supported_views.py
```
