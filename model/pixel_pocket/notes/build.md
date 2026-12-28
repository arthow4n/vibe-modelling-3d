# Where the plastic goes

[Case and print order](../README.md) · [Q2C records](../beds.json) · [Path checks](../paths.py)

## Two short roofs left in the PETG

The loop and shaft lie on the plate. The shaft presents a 1.16 mm wide
first layer at its centre in the slice. The middle layer spans 2.40 mm.
At the spring relief the leg has a continuous 5.2 mm span at Z 1.2,
then a narrower outer rail. The loop has no Bridge or Overhang wall
moves. This orientation keeps tension around the loop largely in the
layer plane. A sideways twist can still split the shaft roots.

The carrier's flange and central island start on the bed. The slot for
the orange strip closes in stages. The second slot takes the shaft.
**Orca's automatic probe calls for support** in these channels. Leave
it off. A tree trapped against either ceiling could spoil the fit.
Inspect the short roofs after cooling. The underside is accessible
before the loose parts go in.

| Material underneath the channel | Layer at Z | Longest uncovered interval on one move | Least margin at start of an extrusion containing a bridge or overhang |
| --- | --- | --- | --- |
| Sides of spring key | 1.60 to 2.40 | 3.40 mm | 0.19 mm |
| Spring key roof | 2.60 | 3.80 mm | 0.03 mm |
| Shaft roof | 2.80 | 2.92 mm | 0.09 mm |

An extrusion can contain many moves with a turn or speed change in the
air. The margin measures how far its starting centre lies inside a line
on the previous layer. The 0.03 mm margin is small. Neither positive
margins nor short spans guarantee a clean underside. The **0.20 mm
total nominal height allowance** around the round shaft leaves little
room for sag. Free only loose strands. Reject a collapsed roof. The
[previous approach](../../pixel_grip/paths.md) needed removable structures
beneath much longer spans. Which of four supports failed on the owner's
print and why are [unknown](../../pixel_grip/feedback.md).

## Flexible case

The outer 29.0–33.75 mm radial strip under the flange needs solid paths
even with 7% interior fill. Integrate nominal strand widths through all
11 ledge layers at 3° intervals. The minimum equivalent thickness across
that strip is 1.789 mm in the case and 1.785 mm in the test. The median
is 1.800 in each. The modelled 1.25 mm brake slot remains open at its
centre. The shield has two layers. The spring has 21 layers along its
width. Six sections across its arms give a least filled width of about
0.95 mm on the first layer. Check for underextrusion there. The TPU
auto-support probe requested no supports.

Widths use Orca's line metadata and round ends. These are local samples.
They leave TPU stiffness, bending, tear resistance, PETG adhesion, surface
texture and long-term recovery unresolved.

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
```

[fit.py](../fit.py) checks the nominal reference phone, plug and microphone
gauges, three intended pad interferences, pressed and raised positions and
two settings beyond the fold stop. The bow at intermediate angles is an
assumed shape that fits. The free shape alone goes to the printer.
[review.py](../review.py) generates the assembly meshes separately.
