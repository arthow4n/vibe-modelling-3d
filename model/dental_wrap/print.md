# Printing the front-opening dental case

**Rejected on visual review before printing. Do not print.**

**Unprinted trial and full case.** [Fit the band](README.md#try-the-band) · [Assembly and use](README.md#pack-and-open) · [Compare three cases](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#compare)

These are separate, centred QIDI Q2C jobs. Use millimetres. Keep all the
parts in each file together as a single layout, at full scale, one colour.
For the trial make plates 1 and 2. For the complete case use plates 2–4.
A sound trial band can stay in service.

| Plate · 0.4 mm nozzle | Print orientation | Orca 2.4.2 estimate |
| --- | --- | --- |
| 1 · [Short PETG shells](belt_trial.step) | Flat outer faces down | 26.33 g · 59 min |
| 2 · [TPU 95A band](belt.step) | Wide edge down | 12.50 g · 1 h 36 |
| 3 · [Full PETG shells](dental_wrap.step) | Flat outer faces down | 110.39 g · 2 h 37 |
| 4 · [TPU 95A heel](heel.step) | Fins and cup up | 10.94 g · 1 h 30 |

Use [the Q2C printer and Generic PETG](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
with the [PETG shell process](profiles/shell.json) for both PETG jobs.
Set 0.20 mm layers, Classic, two walls, 7% adaptive cubic, **4 mm outer
brim** and no skirt. Keep the pair centred. Automatic brim reached the
edges of the 270 mm bed in the first slice. With this preset, the full
layout covers X 20.91–249.09 and Y 3–267 mm, including half the nominal
line width at each edge. Check the first layer in the preview and on the
printer. Watch for curl, especially around the narrow end. Remove the
brim, strings and any raised seam before trying the band. Keep the bumps
intact.

Use [TPU 95A at 9 mm³/s maximum](../tpu_damping_box/profiles/tpu95a.json)
and the [L20 process](../tpu_damping_box/profiles/l20-uniform-process.json).
Use 0.20 mm layers, Classic, two walls, four bottom and top layers,
100% rectilinear, 50% top ironing flow, no brim. Keep the floor void.
Check the band for a rough inside seam, first-layer spread and any split
where the wide ledge joins the thin wall.

The reported slices use High Temp Plate with supports off. PETG starts
at 80 °C bed and 245 °C nozzle, then 250 °C nozzle. TPU uses 35 °C bed
and 230 °C nozzle. Check against the plate actually fitted. Time estimates
often run high on the owner's printer.

## What the paths show

- The [trial bump](notes/sample-stop.svg) and [production bump](notes/stop.svg)
  grow from the wall. Both have paths under the outside shoulder.
  Look for rough steps there. A burr can snag the band.
- At the [rear rim](notes/rim.svg), the 1.16 mm lip extends 5.4 mm
  into the front with 0.28 mm side clearance. There is an internal
  pocket behind the thicker shoulder at this cut. The [lower rest](notes/rest.svg)
  has a bridge across sparse fill. Inspect these areas for splitting.
- The [band edge](notes/edge.svg) sits flat on the bed. The [fins](notes/seal.svg)
  straddle the crimp. The [heel floor](notes/floor.svg) uses 0.8 mm
  skins around 0.4 mm air with 0.8 mm ties on a 4.4 mm pitch. Check
  for sag or an uneven cup floor.

All four automatic tree probes generated no support. The [file record](beds.json)
matches the slices to the [archived inputs](../../execution/README.md#recover-an-earlier-slice-input) and profiles. Reopening the STEP
and matching each closed skin, including the floor cavity, gave differences
below 0.0008 mm in bounds and centroids and 0.010% in volume per skin.
This compares the paired exports. Orca sliced the STL. Neither these
numbers nor nominal paths establish local strength, actual clearances
or the result of a desktop STEP import.

## Where the route needs give

Run `./evaluate_model.py model/dental_wrap/assembly_guide.py --compare all --summary`
from the repository root. The heel, brush, tube and face pass 79 sampled
positions together. For the brush, the proposed entry leans the head out
5° and straightens 1.5 mm above the floor. A straight approach from
20 mm higher intersects the crown in a separate check.

The **rigid band fails** in the middle of its slide. Both ends are clear.
The first collision probe is about 28.56 mm short of home. At the worst
sample the rigid shapes overlap by about 112 mm³. That marks the region
where the band must stretch. There is no implied spring force.

Run `./execute.py model/dental_wrap/review.py` for the extra checks.
At mid-wall the free path is 301.89 mm. The side bumps project 1.18 mm.
With 0.22 mm of normal clearance, adding the necessary 0.96 mm at each
side gives 305.73 mm, a 1.27% increase. The comparison holds both sides
out 1.30 mm, extending the straight runs to give 307.09 mm or 1.72% more
length. That shape clears at all 35 sampled positions. It is an imposed
shape. Local bending, friction, effort, springback and wear remain open.

Shifting the closed front 1 mm towards you overlaps the fixed band.
Moving the band 4 mm down hits the lower bumps. Neither check rules
out the band stretching away or a long shell peeling open under load.
Try the sample dry and damp before making the whole case.

[Back to the case](README.md)
