# Print Flick on a QIDI Q2C

Start with the [joint trial](../trial.step). Leave the short brush flat
and keep its two solids together. The block beside it is a separate
receiver. The [first test](../README.md#try-one-joint-first) uses the
same stem, first spindle, rim, stops, toe and pocket as the full toy.

## Keep the supplied layout

Use millimetres, 100% scale and the original orientation. Centre the
whole import. Keep multiple solids as one positioned object. **Disable
automatic arrangement and orientation** if they would move the links
apart. Compare the preview with the [bed views](../README.md#print-files).
The jobs are independent. The trial is an extra print.

| File | Extents on bed, mm | Layers | Supports | Estimate |
| --- | --- | --- | --- | --- |
| [Trial](../trial.step) | 77.45 × 58.85 × 25.60 | 128 | Off | 10.88 g · 36 min 54 s |
| [Body](../body.step) | 78.01 × 44.67 × 43.57 | 218 | Automatic trees | 18.25 g · 1 h 03 min 32 s |
| [Brush](../tail.step) | 61.12 × 95.89 × 23.40 | 117 | Off | 17.40 g · 48 min 36 s |

Two final jobs total **35.65 g and 1 h 52 min 8 s**. With the trial,
allow **46.53 g and 2 h 29 min 2 s** before setup, cleanup and retries.
These estimates use **OrcaSlicer 2.4.2** on the three matched mesh
exports. All primary slices completed with zero logged notices. **Body
review required** is deliberate. The body job includes removable tree
material. Inspect the preview, especially under the chest and in the slot.
No physical print or GUI STEP import has been verified.

- [QIDI Q2C 0.4 mm](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json).
  High Temp Plate, 80 °C throughout. All three startup commands requested
  80 °C bed and 245 °C nozzle.
- [Generic PETG](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/generic-petg-qidi-q2c-0.4.json).
  245 °C on layer one and 250 °C subsequently. Flow ratio 0.95.
- [0.20 mm Standard](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.20-standard-adaptive-cubic-7.json).
  Two walls, 7% adaptive cubic, automatic 5 mm brim with 0.1 mm gap.
  Nominal line widths of 0.50 mm on the first layer, 0.42 mm outside and
  0.45 mm inside. Only the body turns on support. Automatic trees, 30°
  threshold and 10 mm maximum bridge setting.

## Read the layers

The thin red edge is the slice input. Look for uninterrupted daylight
between the spindle and the ring. At the top, the cap extends over the
ring. At the bottom the wider foot keeps the spindle captive. Open the
individual cuts for the layer heights.

| Short trial | Corresponding part on the toy |
| --- | --- |
| [![Trial across spindle one](paths/trial-pin-1.svg)](paths/trial-pin-1.svg) | [![Full print across spindle one](paths/tail-pin-1.svg)](paths/tail-pin-1.svg) |
| [![Hook on its side](paths/trial-key.svg)](paths/trial-key.svg) | [![Same hook on full brush](paths/tail-key.svg)](paths/tail-key.svg) |
| [![Trial roof](paths/trial-roof.svg)](paths/trial-roof.svg) | [![Full roof](paths/body-roof.svg)](paths/body-roof.svg) |
| [![Trial ledge and pocket](paths/trial-sill.svg)](paths/trial-sill.svg) | [![Ledge and pocket](paths/body-sill.svg)](paths/body-sill.svg) |

[Second spindle](paths/tail-pin-2.svg) · [Last spindle](paths/tail-pin-3.svg) · [Chest supports](paths/body-chest.svg) · [Muzzle](paths/body-nose.svg)

**The three joints.** In [the centre sections](paths.json) the smallest
nominal same-layer opening is 0.4497 mm. Those sections sample two sides
on 53 layers per bearing. A line elsewhere on the circle could still
close that gap. [Check the full ring](../bands.py) by sweeping half the
nominal width along every deposited line, including brim. Compare the
largest radius of the inner piece with the smallest radius of the ring.
The adjoining-layer check compares the two footprints where the layers
meet vertically. It catches the tighter gap under the flare.

| [Smallest radial opening](bands.json) | Same layer | Adjoining layers |
| --- | --- | --- |
| Trial | 0.4455 mm | 0.2654 mm |
| First | 0.4456 mm | 0.2655 mm |
| Second | 0.4459 mm | 0.2661 mm |
| Last | 0.4458 mm | 0.2658 mm |

The minima occur at layer tops of 5.8 and 6.0 mm. This screen covers the
53 layers of the enclosing ring. It cannot catch a real string, first-layer
squish, shrinkage or droop. At Z 13.2 mm the longest individual line
labelled Bridge measures 9.058 mm on the trial and 9.844 mm on the full
tail. Look under the cap for sag or loose strands. A separate tree probe
placed no support on either bed. Keep supports off. A tree inside a pin
could leave it stuck.

**The root.** The toe and tongue lie on their side. The brim extends
around and into the step beside the toe. Peel it away without cutting
into the downturned end. The [section measurements](bands.json) exclude
brim after cleanup. Through X = 17 and 22 mm, the open slot is about
7.72 mm across and the tongue builds to 7.20 mm. Both jobs leave
approximately 0.26 mm per side. At X = 27 the mouth widens on one side.
The pocket around the toe leaves about 0.26 mm at each end. At X = 22
the nominal lower surface lands about 0.005 mm below the drawn sill.
Expect the actual seating height to depend on layer texture and the print.
The raised toe has about 0.6 mm above the lip and the top has about
0.4 mm under the start of the roof. Check both by eye before sliding.

**Body supports.** The main trees lie under the front, from X = −46.94
to −9.32 mm up to Z = 22.6 mm. Interfaces reach under the chest at
Z = 5–5.8 mm. No support paths reach the positive-X pocket.
The longest labelled bridge line is 8.342 mm under the chest.
The [exterior wall screen](../../squirrel_lookout/bed.py) finds up to
3.473 mm without bead overlap below, in this supported area. It excludes
support, even where support was printed. The trial flags 0.103 mm near
the roof, the brush 0 mm. This screen samples line centres. It cannot predict the
actual underside after cooling.

## What changed after slicing

The first spindle had a small detached patch near X = 42.65, Y = 57.06
at Z = 4.8 mm. The probe grew support inside the bearing. I shifted the
split between the mating shoulders while keeping the travel. Another
probe put material under an earlier 2.8 mm wide flat at the roof.
The peak now finishes with a 0.44 mm flat. This cleared the pocket on
the actual body too. The trial still needs the pocket checked after cooling.

[The bed checks](../bed.py) approximate a bead's weight by printed length
times nominal width, at one layer height. All path midpoints classified
directly by solid on these jobs. With supports, brim and skirt excluded,
the smallest projected margin inside the convex hull of each growing
part's first-layer outer-wall centres was 3.46 mm for the trial block,
4.51 mm for the last full link and 18.82 mm for the body. This screens
for overbalance. It cannot predict bed adhesion or a nozzle strike.

## Reproduce the beds

[Recorded hashes and settings](../beds.json) identify the exact STEP,
mesh input, profiles, primary G-code and support probes. Run timestamps
can change hashes. The local tessellations used 0.003 mm absolute and
0.5 rad angular settings. The STEP reimports give one solid in the body,
four in the brush and three in the trial, with no enclosed voids.
The common exchange check used 0.06 mm and 0.0035 relative volume
tolerances. The largest coordinate discrepancy was 0.035633 mm near
the crest of one lock. Relative volume error was at most 0.001011.
Independent adaptive integration of each solid gave at most 0.000208
relative volume and 0.00164 mm centroid differences.

From the repository root in the project environment, keep the local
slice runs available until the path checks finish. The supported body
returns the evaluator's review status 2. Inspect the report and the
sections. The checks reject a failed slice.

```sh
mkdir -p .execution
d=model/squirrel_flick
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for part in trial body tail
do
  profile="$p/qidi-q2c-0.20-standard-adaptive-cubic-7.json"
  if [ "$part" = body ]; then
    sed 's/"enable_support": "0"/"enable_support": "1"/' "$profile" > .execution/flick-trees.json
    profile=.execution/flick-trees.json
  fi
  ./evaluate_model.py "$d/$part.py" --slice --slice-placement center \
    --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process "$profile" \
    --slice-filament "$p/generic-petg-qidi-q2c-0.4.json" \
    --slice-bed 'High Temp Plate' --slice-keep-run --views none --summary \
    --report ".execution/flick-$part.json"
  status=$?
  if [ "$status" -ne 0 ] && ! { [ "$part" = body ] && [ "$status" -eq 2 ]; }; then exit "$status"; fi
done
./execute.py --threads 1 "$d/bed.py" > .execution/flick-beds.json
./execute.py --threads 1 "$d/sections.py" > .execution/flick-sections.json
./execute.py --threads 1 "$d/bands.py" > .execution/flick-bands.json
```

Compare these results with [the beds](../beds.json), [centre cuts](paths.json)
and [complete rings](bands.json). Retain the production STEP files.
The temporary meshes and machine-specific G-code stay local.
