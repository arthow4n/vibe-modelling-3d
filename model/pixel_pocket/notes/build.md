# How the joint prints

[Case and print order](../README.md) · [Q2C records](../beds.json) · [Path checks](../paths.py)

## Keep the pin bore open

The ring prints on its broad flat outside face. At the middle of
the straight tube, the first layer runs 2.79 mm across. Through one
leg, the widths are 3.73 mm at Z 0.20 and 4.31 mm at Z 1.20. Paths
around the opening take the pull along layers. Prying across layers
can still break the bearing roofs or split the loop near the hinge.

The carrier starts on its flange. The lifting plate starts flat on its
underside, including both tabs. A 45° slope supports the rounded end
and gives it room to swing down. The separate 1 mm support builds in
five flat layers. Its long straight edge is the pivot. Clear any burr
there without rounding off the edge.

The first circular bore looked easy to bridge. Just under its roof, the
sliced gap was 0.96 mm. But a line ran **along** that gap for 31.75 mm
without a preceding footprint underneath its centre. One run also
started about 0.09 mm outside the previous footprints. That was a
risk in a proposed slice. It does not explain the earlier tangled print.

The [two-pin version](https://github.com/arthow4n/vibe-modelling-3d/tree/b0c1d5b/model/pixel_pocket)
also had a 19.29 mm unsupported run during development. The current
ring retains a tapered roof over its one long passage. Two new pairs
of slots hold the lifting plate and support. Flat ceilings over those
slots gave 4.49 and 5.07 mm unsupported intervals and the automatic
support probe put material inside them. The finished slots close on
45° slopes from three sides.

In the final Q2C PETG slice, the longest intervals on individual
commands without a preceding footprint below their centre are 0.70,
0.98 and 1.00 mm at Z 3.40, 3.60 and 3.80 respectively. The narrowest
margin at a chain start is just 0.027 mm. A strand can span several
commands. Check the ceilings for sag and both pairs of slots for
strings before fitting the plate.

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
[unknown](../../pixel_grip/feedback.md). The final PETG jobs have supports off. Automatic probes
also requested none.

## Flexible case

The following TPU observations are from the
[previous plate](https://github.com/arthow4n/vibe-modelling-3d/tree/d5e7880d3020f4b4d4901904d1a180faa90952cf/model/pixel_pocket).
The socket has since moved 4 mm towards USB. Its local cross section,
buttons, ports and camera guard are unchanged. The current bench trial
uses PETG. The full case has fresh CAD exports only.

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

## First assembly

The [original directions](https://github.com/arthow4n/vibe-modelling-3d/blob/058946b0cf87b42a054d3d0a141205c125f70d5e/model/pixel_pocket/README.md#assemble-the-grip)
put the lifting plate and support in before lowering the trial frame
over the flange. The earlier fit check covered the seated pads, but
missed the frame's approach. [Try both directions](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-assembly-c7d6976ae53f.html#view=frame-trial&sample=36).

| What moves into the PETG frame | Largest sampled overlap of carrier and frame |
| --- | --- |
| Old approach, flange through the lip | 1,403 mm³ with 1.75 mm to go |
| Ring first into the wide recess | 0.334 mm³ at the three brake pads at the seat |

Both attempts end at the same fit. Both fail a rigid limit of 0.00001 mm³
per pair. The second keeps the flange behind the lip. The 0.10 mm
radial interference at the pads is intentional for the TPU shell.
Ease those high spots on the PETG trial if needed. No flex, friction
or necessary force was calculated.

[Watch all six steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-assembly-c7d6976ae53f.html#play=all). The [guide](../assembly_guide.py) moves the whole pinned carrier
14 mm in 0.35 mm intervals, with an extra pose just past estimated
first contact. The remaining steps assume the carrier can be seated.
All other joins met their sampled criteria. Each checks against every
part already in that unit, with the loose pieces set aside. The board,
hands, full shell and phone are outside this review.

For the pin, [fit.py](../fit.py) also checks the entire 68 mm feed.
The union of all positions of a straight 58 mm cylindrical pin translating
along its own axis is one 126 mm cylinder. Minimum CAD gap to the ring
and the carrier is **0.235 mm** each, above the 0.20 mm requirement.
A bent filament, burrs or a sagging bore roof can still block insertion.

## Rebuild from the repository root

Use the [locked environment](../../../execution/README.md) and external
OrcaSlicer. Retain the swivel run for the targeted path inspection.

```sh
d=model/pixel_pocket
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
profile=model/pixel_grip/profiles
for job in swivel trial; do
    ./evaluate_model.py "$d/$job.py" --slice --slice-placement center --slice-keep-run --summary --report ".execution/pocket-$job.json" --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$profile/petg.json" --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
done
./evaluate_model.py "$d/case.py" --export --summary
./execute.py "$d/paths.py" .execution/pocket-swivel.json
./execute.py "$d/fit.py"
./evaluate_model.py "$d/assembly_guide.py" --compare all --summary
./execute.py "$d/review.py"
for check in motion bulk access hands sheets; do
    node "$d/$check.mjs"
done
./execute.py --isolated "$d/balance.py"
```

[fit.py](../fit.py) checks the nominal reference phone, plug and microphone
gauges, three intended pad interferences, assembly strokes, stops and
intermediate positions. [review.py](../review.py) generates the assembly
meshes. [motion.mjs](../motion.mjs) then solves contact from the visible hand
and writes the same poses used in the review. The [bulk comparison](../bulk.mjs), [opening, camera and accessory checks](../access.mjs)
and [hand checks](../hands.mjs) use those same surfaces. The latter also
repeats the pickup from flat between the illustrated steps and measures
the contact moments in both directions.
[sheets.mjs](../sheets.mjs) exports cuts through the pin, shelf and posed fingertip.
[balance.py](../balance.py) uses the right-hand grip and two estimates
of the contact surfaces for a static balance sensitivity check.
