# How the joint prints

[Case and print order](../README.md) · [Q2C records](../beds.json) · [Path checks](../paths.py)

## Keep the pin bore open

The PETG ring prints on its broad flat outside face. At the middle of
the straight tube, the first layer runs 2.81 mm across. Through one
leg, the widths are 3.73 mm at Z 0.20 and 4.27 mm at Z 1.20. The flange
and crossbar also start on the bed. The loop can take tension along
the paths around the opening. The tops of the bearings and the loop
near the hinge are more vulnerable to prying across layers.

The first circular bore looked easy to bridge. Just under its roof, the
sliced gap was 0.96 mm. But a line ran **along** that gap for 31.75 mm
without a preceding footprint underneath its centre. One run also
started about 0.09 mm outside the previous footprints. That was a
risk in a proposed slice. It does not explain the earlier tangled print.

The final [barrel](../pivot.py) tapers near its printed roof.
The last opening is about 0.67 mm. At Z 3.40, the longest uncovered
part of a bridge or overhang command is 0.27 mm. In the two carrier
bores at Z 3.60 it is 0.96 mm. The three and six continuous extrusions
containing these moves start over previous lines by at least 0.05 and
0.10 mm respectively. A real suspended strand can span several commands.

Seven sections of the nominal paths leave at least 0.14 mm radially
around a straight 1.75 mm pin. The check subtracts the pin radius from
the distance to the nearest layer rectangle. Sag, shrinkage, seams and
filament curl can consume that margin. Dry the PETG as its maker advises.
Pass a short piece of the same stock through each bore separately.
If it binds, locate the tight end before trying the full pin. Avoid
forcing a bent pin into the thin roof.

The [previous plate](../../pixel_grip/paths.md) used temporary supports
with long spans and gaps. One of four supports on the owner's last
print tangled. Which file, feature and layer failed remain
[unknown](../../pixel_grip/feedback.md). The new plates print without
supports. The automatic probes requested none either.

## Flexible case

These paths come from the original slices of the unchanged trial and
case. The covered face only changes the PETG swivel plate. For a rigid
mock-up, see the [PETG trial guidance](../README.md#print-these-plates).

The exterior, round shield and separate camera trim foot start on the
bed. The socket widens above the ledge, leaving an open recess.
At radii 32–35.9 mm, the TPU under the flange needs solid paths even
with 7% interior fill. Integrating nominal line widths through the nine
ledge layers at 3° intervals gives a least equivalent thickness of
1.458 mm on the case and 1.453 mm on the trial. The two medians are
1.477 and 1.480 mm. At the middle of the brake towards the camera, the
slit spans radii 37.85 to 39.00 mm at Z 1.64 on both plates. It starts
above the solid ledge. Remove strings in the slits so the pads can move.
The second layer of the shield spans 71.78 mm across the centre on the
full plate. Let it cool before peeling.

The low USB sill leaves the opening unroofed. Across the upper mic at
Y 82.3 mm, the space between lines narrows from 1.02 mm at Z 10.92 to
0.38 at Z 11.24, then closes at 11.40. Check for strings at the point.

At Z 7.24, the power pad reaches X 38.97 on the inside, while the
diaphragm beside it spans 39.54–40.30. The two volume pads are separate.
In the middle of the rocker rib, the two 0.42 mm paths leave 0.385 mm
between them. They rejoin at the rib edges and the wall fills across
the centre at Z 10.44. The rib can be softer than a solid CAD section
suggests. Try a press near each end with the phone fitted. Check that
the opposite end stays clear and that both return freely.

These are centred Q2C toolpaths with the [listed profiles](../README.md#print-these-plates).
Widths use Orca's line metadata and round ends. They cannot establish
adhesion, actual seam size, layer strength, surface finish or TPU recovery.

## Rebuild from the repository root

Use the [locked environment](../../../execution/README.md) and external
OrcaSlicer. Keep the three runs for the targeted path inspection.

```sh
d=model/pixel_pocket
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
profile=model/pixel_grip/profiles
./evaluate_model.py "$d/swivel.py" --slice --slice-placement center --slice-keep-run --summary --report .execution/pocket-swivel.json --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$profile/petg.json" --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
for job in trial case; do
    ./evaluate_model.py "$d/$job.py" --slice --slice-placement center --slice-keep-run --summary --report ".execution/pocket-$job.json" --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$profile/tpu.json" --slice-filament model/tpu_damping_box/profiles/tpu95a.json
done
./execute.py "$d/paths.py" .execution/pocket-swivel.json .execution/pocket-trial.json .execution/pocket-case.json
./execute.py "$d/fit.py"
./execute.py "$d/review.py"
for check in bulk access hands sheets; do
    node "$d/$check.mjs"
done
./execute.py --isolated "$d/balance.py"
```

[fit.py](../fit.py) checks the nominal reference phone, plug and microphone
gauges, three intended pad interferences, assembly strokes, stops and
intermediate positions. [review.py](../review.py) generates the assembly
meshes. The [bulk comparison](../bulk.mjs), [opening, camera and accessory checks](../access.mjs)
and [hand checks](../hands.mjs) use those same surfaces.
[sheets.mjs](../sheets.mjs) exports cuts through the pin, shelf and posed fingertip.
[balance.py](../balance.py) uses the right-hand grip and two estimates
of the contact surfaces for a static balance sensitivity check.
