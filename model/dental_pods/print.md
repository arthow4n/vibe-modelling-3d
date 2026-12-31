# Printing the two pods

**Rejected on visual review before printing. Do not print.**

**Unprinted trial and full pair.** [Fit the joint](README.md#try-the-joint) · [Assembly and use](README.md#pack-use-and-clean) · [Compare three cases](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#compare)

Use the placements as supplied, in millimetres. Centre the whole layout
as one assembly. Keep scale, spacing and orientation. Use one colour per
plate. The two production jobs exclude the trial.

| QIDI Q2C · 0.4 mm nozzle | Orientation | Orca 2.4.2 estimate |
| --- | --- | --- |
| [Joint sample](rail_trial.step) · PETG | Both rings and the short rail section on their cut ends | 26.91 g · 57 min |
| [Shells](dental_pods.step) · PETG | Cases upright, lids standing on closed ends | 132.69 g · 5 h 15 |
| [Lining](socks.step) · TPU 95A | Both flat bases down, openings up | 27.35 g · 3 h 50 |

The [Q2C printer and Generic PETG](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
use the [solid dental process](../dental_cup/profiles/process.json).
Set 0.20 mm layers, Classic, four walls, 100% rectilinear, auto brim
5 mm, no skirt or supports. Check adhesion at the small bottom of the
tall 161 mm lid. Clean off any brim and strings. Look for an oval
opening, rough thread starts or a raised seam in the channel.

The [TPU process](../tpu_damping_box/profiles/l20-uniform-process.json)
and [TPU 95A filament](../tpu_damping_box/profiles/tpu95a.json)
use 0.20 mm layers, Classic, two walls, four bottom and top layers,
100% rectilinear, 50% top ironing flow, 9 mm³/s maximum and no brim
or support. Keep the modelled air spaces. Look for stringing across
the bores, sag inside the floor and a raised ironed edge.

Both use High Temp Plate. The start commands call for 80 °C bed and
245 °C nozzle for PETG, then 250 °C nozzle. TPU uses 35 °C bed and
230 °C nozzle. Match the plate actually fitted. Time estimates have
often run high on the owner's printer.

## What changed after slicing

The first square stop drew support inside the sliding channel. Sloping
both shoulders 45° leaves a 1.50 mm flat on the rail and a 2.10 mm
bridge across the slot. The final automatic tree probes generated
no support. Check the bridge in the [trial](notes/sample-track.svg)
before committing to the full length.

The starting two-wall, 7% PETG job left [open pockets above the
stop](notes/sparse-track.svg) and behind the screw flank. Printing the
same geometry solid costs 19.42 g on the production job. It fills the
[track](notes/track.svg), [rail web](notes/pull.svg), [male thread](notes/brush-thread.svg)
and [lid thread](notes/lid-thread.svg) at the sampled cuts. The two starts
use 1.05 mm raised threads, nominal radial clearance 0.30 mm, 0.22 mm
extra axial relief per flank and 0.75 mm radial engagement.

![Section through the channel stop and the actual solid paths](notes/track.svg)

The [sleeve](notes/sleeve.svg) has paired 0.8 mm skins and a 0.4 mm
air space with 0.8 mm ring ties on a 4.4 mm pitch. In the [pad floor](notes/floor.svg)
the same skins bridge over the post field. These are nominal toolpaths.
Spreading, adhesion, wet friction, springback and wear need a print.

[The file record](beds.json) ties the STEP, [archived slice mesh](../../execution/README.md#recover-an-earlier-slice-input),
profile copies and G-code to their hashes. Reopening the STEP and comparing
every outer skin and enclosed air space with the STL gave a maximum
coordinate difference of 0.0015 mm and relative volume difference below
0.014%. These are bounds, centroids and volumes per surface. Orca sliced
the matching STL. This check covers neither local surface identity nor
the desktop STEP importer.

## Rigid checks

Run `./evaluate_model.py model/dental_pods/assembly_guide.py --compare all --summary`
from the repository root. The seven normal joins start apart and pass
135 sampled positions in total. The sideways comparison hits the T
despite clear endpoints.

Run `./execute.py model/dental_pods/review.py` for additional tests.
A 0.75 mm straight lift without turning produces about 28 and 36 mm³
of rigid overlap at the brush and paste threads. Lifting the short pod
0.5 mm clears the tall lid. At 1 mm it overlaps by 7.86 mm³. A 1 mm
side pull runs into the rail. Centred 27 and 30 mm brush guides clear
at quarter turns. These checks do not predict the load needed to pull
a real print apart.

[Back to the pods](README.md)
