# V6 • Flush back and keyed release

**Earlier Pixel 11 Pro XL case.** Both samples were printed in PETG and the base could drop out. [Current grip and case](../../pixel_grip/README.md).

[V6 instructions at the time](https://github.com/arthow4n/vibe-modelling-3d/blob/1395ce068f05c6f11a0a690a7cd548a82f7f2f6a/model/pixel_11_pro_xl_case/README.md) · [Sequence](../renders/v6/release.png) · [Section](../renders/v6/section.png) · [Dimensions in source](../keyway.py)

The complete PETG grip now carries its own flat-sided selector. A turn aligns two buried ears with a passage in the TPU. Only the final diagonal opening allows them to lift clear. The shell prints exterior down so the inside pocket can widen above the shelf without bridging. There is no fixed receiver, separate key, pinch catch or plug. The trade is a larger exposed patch of phone and a smaller bearing area.

| Dimension in mm | V5 | V6 |
|---|---:|---:|
| Back outside the recesses | 3.40 | 3.40 |
| Projection below camera with grip removed | 5.20 | 0 |
| Folded height above TPU | 13.25 | 11.25 |
| Removal slide | about 42 | 31 |
| Nominal hard part clearance to handset | 0.60 | 0.80 |

## What remains against an accessory

Look at the installed rear with the camera up. The phone centre is (0,0), +X right, +Y camera, +Z out. The bed view reverses X. The through opening is 3.40 deep to the phone. It combines a 35.20 × 66.20 capsule with ends centred at (0,0) and (0,−31) and a 60.80 × 12.80 capsule centred at (0,−31), sloping 40° down to the right. Combined bounds are X ±24.79 and Y −52.83 to +17.60. Small detents narrow the sides at Y −6. Behind the 1.20 shelf the relief widens to X ±30.40 and is 2.20 deep.

The largest outer planar face in the reimported case covers 2.4%, 23.0%, 40.9% and 49.3% of centred solid discs of diameter 36, 44, 56 and 64 mm respectively. A Ø56 disc clears the guard with material at (0,24), (−23,−6) and (22,−12). A narrow, curved or offset accessory could rock or reach into the opening. Annular contacts will differ. The exposed back admits grit and direct pressure. Check the actual accessory and phone separately. Magnet alignment and charging are unknown.

## Load path and motion

- The 39.8 × 35.3 selector has two flats and a deck 3.20 above the TPU. Lift the hoop to grasp the outer rim. Its 60 × 12 hidden paddle reaches 12.40 beyond each side of the central mouth when locked. The 1.25 thick ears run from Z −2.60 to −1.35. A 0.15 lift puts them against the shelf. At first contact the STEP faces overlap by 136.08 mm² each, 272.17 total. After turning but before sliding they still overlap by 70.44 and 137.51 mm². V5 spread load over a much larger fixed foot. Local pressure, off-axis peel, tearing the thin shelf and bending an ear are major risks.
- The two buried TPU bumps at 16° have 0.24 radial interference. The early slide bumps intrude 0.20 at the Ø34.4 neck, up to 0.40 at the flare. Tune ROTATE_BUMP and SLIDE_BUMP separately on the 70 × 80 coupon and regenerate the matching case. Do not enlarge the whole pocket to soften one detent.
- The hoop loads the through-axle, round rotor, selector, ears and TPU shelf. The double cone has a Ø28.80 ridge between Ø26.84 exits, 0.98 radial capture and 0.52 radial running gap (0.368 normal). The two rotations share a centre but have separate bearing surfaces. A bound swivel could drive the selector. Inward motion of the selector meets the mouth by 0.35, but combined race play, pressure and TPU deflection could consume the 0.80 phone gap.
- The lower hinge matches the V4C STEP crop. V5's 2.50 crown extension keeps the shorter bridge and reaches 35.1 from the axis. Check snagging. The [V5 guard](slide.md) retains 0.85 nominal throat clearance per side and 0.90 height above the island. The three lower scallops, pointed mic and covered key regions match V5 by solid comparison. Park the hoop toward USB for the optical check.

## Reimport checks

[Eight assertion groups](../check_key.py) passed across ten CAD questions. The verification command reports unresolved evidence for ten physical questions. These are sampled rigid checks against the repository phone and reimported STEP plates.

- Both ends catch at 0.40 lift at 0°, 10°, 20°, 30°, 35° and 40°. Locked 3° tilts and offset pulls meet material in eight directions. A locked 1 mm slide interferes. A 7 mm slide interferes at sampled angles through 37°. There is angular play near alignment, with travel already possible at 39°. Both 5° overtravel attempts interfere.
- The coupon matches the shell around the track. The actual bumps interfere as intended at 16° and 6 mm travel. Masking just those four volumes gives a clear turn every 2° and slide every millimetre. Eight lift positions at the exit clear shell, guard and handset. This calculation cannot predict TPU recovery, release effort or a combined twist and snag.
- After virtual removal of three webs the Ø23.8 finger gauge clears. Fold checked every 5° over 180°, swivel every 30° around the full circle with over 0.35 clearance. The frame blocks rotor displacement of 0.70 in either axial direction.

## OrcaSlicer 2.4.2 • QIDI Q2C 0.4 mm

All three STEP files opened grouped in Orca without edge warnings at 0.003 linear and 0.50 angular deflection. The full case reached GUI Preview with Generic TPU 95A 0.16 Optimal. The GUI-exported grip mesh also sliced with the repository PETG process. Supplied meshes and independent STEP remeshes passed the [collapsed triangle and edge pairing checks](../check_import.py). No printer transfer or firmware acceptance test.

| Matched STL, support off | Material | Time | Separate support probe |
|---|---:|---:|---|
| Track coupon | 7.73 g | 56m 16s | None |
| Case and guard | 33.26 g | 4h 01m 32s | None |
| Grip | 9.42 g | 38m 58s | Hinge and crown flagged |

All primary slices generated without log notices. Use [project settings](v4s.md), TPU at 230 °C and PETG at 245 then 250 °C. Lay the case screen up with the separate guard foot down. Print the nested grip on its hidden paddle and rotor together, hoop upright. Generated support could jam the race.

[Extrusion samples](../key_paths.py) show both ears continuous through six layers, minimum horizontal race gap 0.508 and hinge gaps 0.329 radial and 0.320 axial. The crown overhang stroke is 2.64 versus V4C's 7.44 mm. The two 13.08 mm axle strokes remain vulnerable to sag. Check for first-layer spread, strings and fusion. Both TPU layouts show slide edges at |X| 17.004–17.007 and angular bumps at 28.611–28.615 in sampled sections. The full shell retains at least two lines across sampled button skins, open central 8 mm above each lower sill and no marked upper mic overhang.

Repeat from the repo root after preparing the two process files in the linked settings guide. Inspect the separate support probe even if it returns 2.

```sh
d=model/pixel_11_pro_xl_case
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for stem in key_case key_trial
do
  ./evaluate_model.py "$d/$stem.py" --views none --slice --slice-placement center --slice-keep-run --report ".execution/$stem.json" --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4tpu.json --slice-filament model/tpu_damping_box/profiles/tpu95a.json
done
./evaluate_model.py "$d/key_ring.py" --views none --slice --slice-placement center --slice-keep-run --report .execution/key_ring.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4spetg.json --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
./execute.py "$d/verification.py" --variant V6
./execute.py "$d/key_paths.py" .execution/key_case.json .execution/key_trial.json .execution/key_ring.json
./execute.py "$d/key_view.py"
```
