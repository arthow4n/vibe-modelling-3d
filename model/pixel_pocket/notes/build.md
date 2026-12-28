# How the joint prints

[Case and print order](../README.md) · [Q2C records](../beds.json) · [Path checks](../paths.py)

## Two short roofs in the carrier

All three PETG parts start on broad faces. The ring prints on its flat
outer face. The sliced axle has a continuous 1.47 mm wide first layer
at its centre, widening to 2.88 mm at Z 1.20. A section across one leg
gives 4.42 mm at Z 0.20 and 5.06 mm at Z 1.20. Neither the ring nor
the key has bridge or overhang wall moves. The paths around the loop
can take tension in plane. Twisting the loop can still split the shaft
roots. Look there and at the layer lines across the two upright supports.

The PETG support probe requests trees. **Print without them.** A tree
against the bearing ceiling risks scarring the surface the axle runs on.
In the actual support-free slice only Z 10.60 contains bridges or overhang
walls. Through the centre of each bearing, two ledges at Z 10.40 leave
a 3.42 mm gap. At Z 10.60 the paths cover both gaps. The ten continuous
extrusions with those roles start over previous lines, with at least
0.13 mm to the edge of a previous footprint. The longest uncovered
interval on a single move is 3.42 mm. A strand can span multiple moves.

The flat on the axle gives 0.35 mm nominal headroom when down and the
round portion has 0.15 mm when up. There is 0.18 mm below the full
radius, with 0.26 mm at each side of the channel. Sag, a raised seam
or a flared foot can use that up. Clear loose strings only. Check
movement with the key backed before putting a phone in. A force fit
risks splitting the bearing roof. The slot is open from below until
assembly.

The [previous plate](../../pixel_grip/paths.md) used temporary supports
with long spans and gaps. One of four supports on the owner's last
print tangled. Which file, feature and layer failed remain
[unknown](../../pixel_grip/feedback.md). The new plate removes that
support and cleanup operation altogether.

## Flexible case

The exterior, round shield and separate camera trim foot all start on
the bed. The socket widens above the ledge, leaving an open recess.
At radii 28.0–32.1 mm the continuous TPU underneath the loaded flange
needs solid paths even with 7% interior fill. Integrating nominal line
widths through all nine ledge layers at 3° intervals gives a least
equivalent thickness of 1.463 mm on the case and 1.468 mm on the trial.
Both medians are 1.480 mm. At the middle of the bottom brake slit the
clear interval at Z 0.84 is 1.25 mm on both plates. Remove strings in
the slits so the pads can move. The two-layer shield measures about
65.28 mm across its centre on the second layer. The TPU probe requested
no supports.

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
OrcaSlicer. The PETG job returns 2 for the support review described above.
Check the summary and retained report before continuing.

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
meshes. The [bulk comparison](../bulk.mjs), [finger and accessory sweeps](../access.mjs)
and [hand checks](../hands.mjs) use those same surfaces.
The sweeps also write the first-contact distances and levers in
[pocket-entry.json](../../../docs/objects/pocket-entry.json).
[sheets.mjs](../sheets.mjs) exports the sections and checks the progress
of each pad at 0.1 mm travel intervals.
[balance.py](../balance.py) uses the right-hand grip and two estimates
of the contact surfaces for a static balance sensitivity check.
