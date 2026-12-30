# Lookout on the Q2C

Start with the [joint trial](../trial.step). The slots need to stay
open. Leave automatic supports off and keep the brim for adhesion.
[Peel the brim, fit the tab and test release](../README.md#try-the-joint-first).

## Three jobs at 100%

| Separate bed | Size on bed, mm | Layers | Time | PETG |
| --- | --- | --- | --- | --- |
| [Trial](../trial.step) | 17.21 × 15 × 33 and 35.66 × 22.95 × 24 | 165 / 120 | 34 min 11 s | 5.34 g |
| [Body](../body.step) | 78.21 × 43.59 × 44.10 | 220 | 58 min 35 s | 16.03 g |
| [Tail](../tail.step) | 63.25 × 33.12 × 66.28 | 331 | 1 h 04 min 37 s | 10.29 g |

[Full receipts](../beds.json) include SHA-256 hashes of the STEP files,
sliced input, matching G-code, probe and profiles. G-code includes
run-specific metadata. Each primary job on **OrcaSlicer 2.4.2**
completed with no logged notices and required review after a separate
automatic tree support probe. Estimates include the primary job's brim.
The two full prints together use an estimated **26.32 g** in **2 h 03 min 12 s**.
With the separate trial, allow **31.66 g** and **2 h 37 min 23 s** before
any retries, setup or cleanup.

Each bed was centred without reorienting or rearranging the parts. The
slicer used internal mesh exports of the same generator and pose as
the STEP files, with 0.003 mm absolute and 0.5 rad angular tessellation
settings. I did not test a GUI STEP import. Confirm the scale, the two
solids in the trial, the toes on the plate and the same orientation
after importing. Auto-orienting the brush on its side changes the
joint surfaces.

## Actual settings

- [QIDI Q2C 0.4 mm](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json).
  High Temp Plate, 80 °C throughout. The retained startup commands
  requested an 80 °C bed and a 245 °C nozzle on all three beds.
- [Generic PETG](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/generic-petg-qidi-q2c-0.4.json).
  245 °C initially and 250 °C after that. Profile flow ratio 0.95.
- [0.20 mm Standard](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.20-standard-adaptive-cubic-7.json).
  Two walls, 7% adaptive cubic, automatic 5 mm brim with 0.1 mm gap.
  Nominal line widths of 0.50 mm on the first layer, 0.42 mm outside
  and 0.45 mm inside. Supports off for printing. The diagnostic slice
  enables automatic trees at 30° with a 10 mm maximum bridge setting.

## Where the print can fail

**The eye.** A circular roof drew support inside the bearing. The
tangent roof narrows the unsupported span. The primary trial and
tail now have a longest labelled bridge of 2.477 mm at Z = 8.6 mm.
The probe still puts material in the joint up to Z = 7.2 mm. Leaving
support in that space or sag across it could jam the pivots. Test the
trial first. Count the lips. Both are needed for retention.

**The tall brush.** Earlier designs put the centre of the growing
print beyond the heel. I widened and extended the contact patch.
For each layer I accumulated the line midpoints weighted by travel
length times nominal bead width, with no brim or support. The smallest
distance inside the convex hull of first-layer outer-wall centrelines
is 1.51 mm on the small tab and 1.70 mm on the full brush.
That is little reserve. Brim adhesion and nozzle strikes matter. A
short trial cannot qualify a 66 mm high lever.

**Muzzle and belly.** The body probe adds support below the front half
up to Z = 21.6 mm. Under the belly the longest labelled bridge spans
3.80 mm at Z = 12.4 mm. The largest sampled outside-wall gap to the
previous layer is 0.67 mm here. That screen looks for missing overlap
and includes intentional bridges. Watch the mouth and underside for
sag and strings. They are outside the joint.

**On its feet.** With the same rectangular-bead estimate the combined
centre of gravity stays at least 17.0 mm inside the four-paw hull at
113 angles. This checks self-weight only. It leaves out hand force,
flow variation and dynamic effects.

## Look between the layers

The thin red lines follow the sliced mesh. Green bands show the
nominal widths and heights of the paths. Blue marks bridges. The
grey strip across the bottom of the eye is the brim. Open a diagram
to see its scale and input hashes.

| Where | Section |
| --- | --- |
| Trial block · Both pivot ends, looking forward | ![Trial pivots](../renders/paths/trial-pivots.svg) |
| Trial tab · Slot, lips and peaked roof | ![Trial eye](../renders/paths/trial-eye.svg) |
| Body · The same gap between the hips | ![Studs within the body](../renders/paths/pivots.svg) |
| Brush · The same opening in the full heel | ![Full eye](../renders/paths/eye.svg) |
| Belly · Between the legs | ![Bridge below the belly](../renders/paths/belly.svg) |
| Muzzle · Below the lip | ![Short runs under the mouth](../renders/paths/nose.svg) |

These are sections from the centred, support-free jobs. The
[draw test](fit.md#what-the-slicer-changes) brings pairs of these
layers together in the playing position.

## Reproduce the beds

From the repository root in the locked environment with the indicated
OrcaSlicer available, run the three jobs separately. Keep the primary
and probe outputs until the comparisons finish. The evaluator may
return 2 to ask for review of generated supports. Inspect both the
model and slice results before accepting a run.

```sh
d=model/squirrel_lookout
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for part in trial body tail
do
  ./evaluate_model.py "$d/$part.py" --slice --slice-placement center \
    --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process "$p/qidi-q2c-0.20-standard-adaptive-cubic-7.json" \
    --slice-filament "$p/generic-petg-qidi-q2c-0.4.json" \
    --slice-bed 'High Temp Plate' --slice-keep-run --views none --summary \
    --report ".execution/look-$part.json"
done
```

[Bed checks](../bed.py) take the three retained run directories in
trial, body, tail order. They verify closed solids without enclosed
voids, placement and the sliced bytes. On these fluted shapes a fixed
integration order gave misleading volume differences. I also compared
adaptive solid integrals to the triangles separately for each piece.
The largest volume difference was 0.011%, the largest centre and box
differences both below 0.001 mm. This compares **digital geometry**.
It says nothing about a particular printer's dimensional accuracy.

```sh
./execute.py "$d/bed.py" TRIAL_RUN BODY_RUN TAIL_RUN
./execute.py "$d/sections.py"
./execute.py "$d/layers.py"
```

The last two commands read the kept directories from the three
`.execution/look-*.json` reports above. Rerunning the slicer may
change the identifiers in the plots.

For earlier meshes see [recovery from the recorded input](../../../execution/README.md#recover-an-earlier-slice-input).
The mesh and machine instructions stay out of version control.
