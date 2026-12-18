# V4C • Through-axle trial

Print the [coupon](../hinge_trial.step) before the [complete grip](../captive_ring.step). See the [section and clipping guide](https://github.com/arthow4n/vibe-modelling-3d/blob/e3cd1bf42d9dc3dd5a1663776533075afae1e019/model/pixel_11_pro_xl_case/README.md#free-the-captive-ring-and-test-over-padding). Both fit tests assume the same PETG, cooling, line widths and orientation. The coupon keeps the full lever arm and both bearing roots but omits most of the flange. It cannot qualify swivel retention, bed warp or cooling of the full plate.

## Why change the joint?

Sheng-Han questioned the stability of the two spread-to-install arms in V4S. That is a visual assessment. The separate [P5 print](p5.md#p5-print-report) had actual excessive looseness and bulk. Its reported symptom could be rocking, side shift, low fold torque or a combination.

The [V4C hoop](../captive.py) closes into a continuous axle inside two closed eyes. The two shapes are linked even when the three sacrificial webs are gone. Spreading the arms is no longer an assembly or release path. The smooth bearing tops have no slots, exposed catches or keys. The open centre gives cutter and brush access. Lint can still enter the running gaps.

| Hinge design, mm | P5 fixture | V4C on the phone |
|---|---:|---:|
| Axis height above exterior | 12.8 | 5.65 |
| Radial allowance | 0.70 on cones | 0.33 on cylindrical lands |
| Normal gap at those lands | 0.495 | 0.33 |
| End gap each side | 0.60 | 0.32 |

The Ø4.8 shaft has a print flat 1.85 below centre. Bottom running space locally increases to 0.88. The two 5.76-wide eyes have centres 17.6 apart, transferring each arm's pull close to its root. Approximate diametral play of 0.66 across that centre spacing permits about 2.1° of skew before accounting for the flat, end stops and actual print error. That could move the crown roughly 1.2 mm one way at 32.6 reach. Total nominal lateral travel is 0.64 mm. These are geometric scales, not feel predictions. No drag spring is fitted. Reject a loose-feeling sample even if it stays together.

A sideways tug at the crown can still lever the roughly 38 mm projection against one sector of the TPU. The load path runs from arms through axle, bearing roofs, deck and Ø71.6 flange into the TPU shelf. The 1.47 mm roof at centre, layer bonds in the upright arms, arm roots and 1.4 mm TPU shelf all deserve inspection. A closed joint can fracture, the flange can peel through stretched TPU and the phone can escape a loose shell. No load rating or anti-drop guarantee.

## Geometry checks

[Reimport checks](../check_captive.py) subtract only the three intended webs. The resulting base and hoop are separate valid solids. Compare the coupon hoop and central bearing region with the full plate. Require a continuous Ø3.6 axial core through both eyes and an intact annular witness within each bearing. Test both axial stops at 0.5 displacement through 0–180° every 5°, nominal gap above 0.30 and radial obstruction at 0.5 in 12 directions. Check the swivel every 30° and the Ø23.8 finger gauge upright.

[Seat checks](../check_fit.py) retain the corrected V4S case, 18.0 mm minimum flat overlap and 3012.54 mm² nominal annular contact. With the phone removed the upright hoop fits within Ø32.8. Roll the TPU locally over the Ø35.2 outer bead. The Ø35.6 temporary clearance model at twelve offsets is a passage assumption, not a force estimate. Seated clearance to the phone exceeds 0.59 mm. Test for pressure marks and tilted peeling over padding.

## Print evidence

Use [the V4S PETG process recipe](v4s.md) with OrcaSlicer 2.4.2, QIDI Q2C 0.4, Generic PETG, nozzle 245 then 250 °C, hot plate 80 °C, 0.20 layers, six walls, 60% adaptive cubic. Centre each supplied plate flat at 100%, no brim or generated supports. The wide flange or cropped foot anchors the upright assembly. Keep the webs and orientation. Do not generate inaccessible material inside the bores.

| Layout | Estimated PETG | Estimated time |
|---|---:|---:|
| Coupon | 4.48 g | 29 min 20 s |
| Full swivel | 11.91 g | 38 min 2 s |

Both matching STLs sliced without primary notices. The independent 30° probe proposed support, so inspect the bridges under the axle and at the crown. Actual sag and bonding across the joint remain unknown. The [mesh regression](../check_import.py) found paired edges and no collapsed facets on both exported STLs and both CAD STEP remeshes at 0.003 mm and 0.50 angular tolerance. Each method gave 45,930 triangles for the grip and 19,892 for the coupon. The previous shell's GUI and printer-package checks do not cover these new PETG files.

The [stroke check](../captive_paths.py) found all three 0.52 × 3 mm webs on ten layers from Z 4.8 through 6.6. Each cuts away between deck and axle. At Z 6.8 the longest X overhang stroke ran 13.08 mm between anchors. At Z 38.2 the crown spanned 7.44 mm. The bearing roofs included short bridge strokes at Z 11.4. The two slices gave the same minimum estimated Y gap of 0.329 mm in six transverse shaft sections over 21 layers and 0.320 mm axial gap across three sections above the shaft over five layers. These sample nominal line widths. Inspect for strings, a drooping axle floor or a bonded bore before trying to fold.

After creating the PETG preset as in the linked recipe, run from the repository root.

```sh
d=model/pixel_11_pro_xl_case
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for item in hinge_trial captive_ring; do
    ./evaluate_model.py "$d/$item.py" --views none --slice --slice-placement center --slice-keep-run --report ".execution/$item.json" --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4spetg.json --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
done
./execute.py "$d/verification.py" --variant V4C
./execute.py "$d/captive_paths.py" .execution/hinge_trial.json .execution/captive_ring.json
./execute.py "$d/captive_view.py"
```
