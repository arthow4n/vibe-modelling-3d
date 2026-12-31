# Bramble fit and build checks

**Study only · DENY. Do not print.** The [shared brush](brief.md#shared-attachment)
has the shorter stem. This record covers Bramble’s own socket,
load, removal path, supports and hand clearance.

## Same camera, different posture

[Slide between the sculptures](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#compare).
Choose Flex for the same articulated brush. Choose Lookout to see the
unbroken plume. At the same scale Bramble reaches farther forward, the
front feet are staggered and the back arches over a clear space behind
the elbow. This stance needs more support below the chin. The circular
seams and the flat inside of the brush remain visible when turned over.

| X station in the folded profile | Lookout Flex | Bramble |
| --- | ---: | ---: |
| −12.03 mm | 15.950 mm | 17.151 mm |
| +0.03 mm | 9.199 mm | 9.177 mm |
| +8.03 mm | 8.658 mm | 8.679 mm |

These are projected vertical gaps on the two display models. The
hundredths at the two rear stations are smaller than the measured
display approximation. Only the forward increase looks substantial.
Read the [source photos, camera and surface method](form.md) for what
motivated the new silhouette and the compromises in the curved STEP.

## What moves

[Compare the film with the model](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#evidence).
The 17 poses retain the frame numbers, positions and timing of
[Flick’s interpretation](../../squirrel_flick/notes/field.md) of
Doug Coldwell’s squirrel footage. Only the three bends move. The
toy cannot copy the animal's body rotation. The guided reset after
frame 1086 is a separate action.

The [viewer sweep](../../squirrel_lookout_flex/sweep.mjs) used Bramble's
own body and the shorter shared Flex brush. It sampled 1,086 poses and made
9,194 triangle checks, including 301 points on the removal path.
The seven intentional mistakes intercepted material. Those include
pulling first and driving 1° beyond either end of each hinge.
The three hinge ranges are 0–34°, 0–88° and 0–132°.
At the stops the quantised display triangles can cross at a contact.
All 5,108 contact witnesses were within 0.00036 mm of their
corresponding CAD plane.

[The playback check](../../squirrel_lookout_flex/stances.mjs)
matched every vertex and face on the selected body, then compared
all five displayed parts between manual inspection and the movie
worker at each of 15 cue midpoints on all three shared-tail bodies.

The [surface check](../check-mesh.mjs) found no crossings in 802,514
triangles on the sliced body or 39,000 on the display body. It skips
faces sharing a vertex and coplanar touches. The largest measured
vertex-to-surface distances in the two directions of display reduction
were 0.0445 and 0.0294 mm rounded up. Both triangle models are derived
from the curved STEP. Use the STEP and the [cage](../sculpt.py) for
design changes.

## The open brush

[Inspect the alignment at sample 15](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble-eb7f5b52bd05.html#view=seat&sample=15).
All 23 poses of the [STEP installation](../assembly_guide.py)
had zero material overlap. The mechanism starts clear, 46 mm
along the slot. The fifteenth interval brings it to the pivots at
21°. It then rotates to the seat. The reverse route is the
[removal demonstration](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#remove&play=use).

[Clearance bounds](../envelope.py) include the vertices of both
the sliced and displayed meshes in profile. With the stem seated,
the lower, middle and tip links stay at least 4.66, 2.25 and
1.68 mm from the body over independent angle ranges. For the
unlocked movement with all three bends open, the smallest bounds
are 9.56 mm while rocking and 9.80 mm during the slide. These are
conservative lower bounds on the projected models. They exclude
the intended stem contacts and do not certify every STEP pose.

## Carrying the tail

The [rigid balance check](../mechanics.py) opens both STEP files,
locates the feet, heel and two journals, then applies gravity at the
feed centres of the five printed parts. At the raised 34°, 76°, 44°
pose the 15.876 g brush applies 0.1557 N. The closing moment is
3.104 N·mm. One frictionless solution puts 1.027 N on the heel and
0.616 N on each journal. Removing the support at the heel or the
ledge makes balance impossible. This control also failed as intended
at frames 1076 and 1078 and at all three stops.

All 20 named positions balanced. At each end of the bounded horizontal
reach of the brush the combined weight projects inside the paw
footprint. The smaller of those two margins was 6.53 mm at nominal
mass, 5.91 mm at 5% extra brush mass and 5.61 mm even counting all
17.07 g on the plate as part of the brush. The gravity moment varies
linearly between the two reach limits for each mass. These are dry
static calculations on level ground. They give no material strength,
friction, wear or impact guarantee.

## What keeps the stem in place

At 21° the [stem check](../mechanics.py) found 0.220 mm clearance
at 0, 3.5 and 6.5 mm of draw. The middle sample also cleared at
±0.15 mm sideways drift. At 0.45 mm drift it cut through the
cheek. The gap after full withdrawal was 11.54 mm. A straight
2 mm lift without rocking crossed 9.13 mm³ of material. Pulling
back 2 mm, drawing 3 mm without rocking or turning the wrong
way by 1° also failed. Pitching about the rear land met 0.071 mm³
of material. Leaving the bends folded and trying to rock the
stem put the tip 0.50 mm³ into the nape.

The [planar check](../../squirrel_lookout_flex/operate.py) traced
material around the eye at Y ±1.69 mm. With each slot face opened
0.09 mm, the blocking margin stayed above 0.017 mm through ±5.5°.
Taking another 0.06 mm off the journal boundaries left over
0.023 mm through ±3°. At the intended release angle of 21° the
margin changed sign. These are sensitivity tests within that plane.
They do not model squeezing or twisting the plastic.

## Holding the shoulders

The left hand steadies the torso. The right thumb and index finger
grasp the stem below the first ring. Keep all three bends in the open
pose. The [gesture references and credits](../../squirrel_lookout_flex/notes/handling.md#why-these-hands)
explain the choice of a bracing hand and a separate working hand.

Reusing Lookout’s original brace gave zero skin crossings on Flex
and 283 on Bramble. The [new reach](../handling.py) moves the wrist
2 mm towards the rump and 2 mm up, then adjusts the thumb and index
finger. The shoulders and working hand keep the Flex setup. The
[collision and contact test](../../squirrel_lookout_flex/grip.mjs)
includes the working stem, all three links, both arms, neighbouring
fingers, the body and the table.

With the shoulders 260 and 340 mm above the table, each setup checked
121 poses and replayed 242 limb poses in MyoSim. The working pads
needed at most 0.222 mm closure against the 0.26 mm allowance. The
brace needed at most 0.184 mm. The stem moved less than 0.0047 mm
relative to the grip. The closer arm clearance was only 0.30 mm.
The hand comes within about 0.125 mm of nearby geometry. Changing
the thumb opening by 0.03 rad lost contact. Closing it 0.025 rad
too far crossed the stem. An imposed 0.06 mm slip failed the check.
These are narrow clearances in a simulated reach, with no evidence
of user comfort or actual release force.

| Approach | Hold below the ring | Turn towards the ears |
| --- | --- | --- |
| ![Open hand over the stem](approach.webp) | ![Thumb on the stem](pinch.webp) | ![Index finger on the bed side](lift.webp) |
| Lift clear | Hold the two parts | Release after refitting |
| ![Stem clear of the pivots](out.webp) | ![The two pieces apart](far.webp) | ![Brush seated again](release.webp) |

## Matching Q2C jobs

The two retained OrcaSlicer 2.4.2 jobs used the QIDI Q2C 0.4 mm
profile, Generic PETG, High Temp Plate, 0.20 mm layers, 0.42 mm
outer lines, 0.45 mm inner lines, two walls and 7% adaptive cubic.
Both were centred with flow 0.95 and automatic brim. The start
checks used an 80 °C bed and 245 °C nozzle, then 250 °C.

| File | Solids | Envelope in mm | Nominal feed in part | Estimate including auxiliaries |
| --- | ---: | --- | ---: | --- |
| [Body](../body.step) | 1 | 85.64 × 44.95 × 48.18 | 16.59 g | 21.05 g · 1 h 22 min 10 s |
| [Flex brush](../../squirrel_lookout_flex/tail.step) | 4 | 59.39 × 86.20 × 23.37 | 15.88 g | 17.07 g · 51 min 55 s |

[Bed checks](../beds.py) match the retained meshes to the CAD exports.
The STEP to mesh extent limit is 0.06 mm and the relative volume limit
is 0.35%. Maximum differences were 0.0546 mm and 0.0091% on the body,
0.0409 mm and 0.173% on the brush. The five solids have no enclosed
voids. The tail was rebuilt in scratch. Its STEP header changed, while
the entire data section and the sliced mesh matched the shared
Flex export. [The Flex record](../../squirrel_lookout_flex/notes/checks.md)
covers the captive pins and bed relief on that same brush.

Both jobs generated support probes and requested review. Neither
reported a slicer notice. The body uses automatic trees, with no
critical-region restriction. Its least growing footprint margin over
241 layers was 21.10 mm. With supports excluded the exterior wall
screen flags 2.31 mm at the chin, near X −47.65, Y −6.55 and Z 17.20.
The longest straight bridge move measures 9.47 mm at Z 17.00. The
top of the interface is Z 17.00. No tree path, expanded by half its
line width, entered the socket box at X above 14, |Y| below 3 and
Z above 9. The brush uses critical trees only.

[Chin](chin.svg) · [Muzzle](muzzle.svg) · [Pivots](pins.svg) · [Lower stops](stops.svg)

### What the supports cover

The [path comparison](../support.py) gives the support interface
credit across the 0.20 mm vertical air gap. That still leaves a
0.920 mm warning at the muzzle. Counting even the coarser tree
paths reduces the warning under the nose to 0.241 mm. The largest
remaining warning is then 0.595 mm at the chest. The check samples
the wall every 0.08 mm or less. Projecting each flagged sample onto
the nearest lower bead and subtracting the two half widths gives
the following horizontal gaps. These are local measurements of the
commanded paths. They cannot predict how far PETG will droop.

| Body job | Worst gap with tree bases | Gap at the nose | Support moves flagged near the socket | Job estimate |
| --- | ---: | ---: | ---: | --- |
| 30° · 0.50 mm interface spacing | 0.589 mm | 0.220 mm | 0 | 21.05 g · 1 h 22 min 10 s |
| 45° · 0.25 mm interface spacing | 1.357 mm | 0.220 mm | 1,785 | 23.82 g · 1 h 36 min 9 s |

The same socket box was used for both jobs. A flagged move has a
bounding box that reaches the region. This is a conservative screen.
The denser job costs more, gives no improvement at the nose and
leaves a larger gap under the chest. Keep the 30° job as the study
reference. **Neither job clears the support check.**

[Chest at 30°](chest-30.svg) · [Chest at 45°](chest-45.svg) ·
[Muzzle at 30°](muzzle.svg) · [Muzzle at 45°](nose-45.svg)

### Repeating the same slice

A [fresh run](../repeat.py) on the same body mesh reproduced the
profile, temperatures, placement and estimates. The first 305,932
positive extrusion moves matched in order, including their feed.
The original had 323,332 moves and the repeat had 323,326. Counting
unmatched records independent of order left 707 in the first run and
701 in the second. All were tree supports at Z 37.0–43.4 mm, within
bed X 117.209–121.443 and Y 118.348–123.154 mm. The part paths and
feeds matched. The entire bed did **not** repeat exactly. The strict
bed replay therefore fails even though the masses round to the same
estimate.

### Material around the ears and socket

At the socket, subtracting the STEP body from solid probes left
no missing volume under the seat (11.62 × 8.24 × 2.40 mm) or
behind either journal (7.50 × 3.00 × 9.00 mm each). None of the
bands in the two socket sections belonged to auxiliary paths.
[Normal probes](../ears.py) through nine points on each ear gave
a least sampled thickness of 1.571 mm on the near cup and
2.040 mm on the far cup. The rounded edges lie outside the sample.
These values describe local stock and do not bound every wall.

The sections pair the surface with commanded paths. They cannot
establish PETG sag, heat history, cooling, seam wear or the effort to
peel a tree off a small muzzle. The slicer used a mesh. Direct STEP
import in the printer software and a physical print remain untested.

## Contact after slicing

The [path check](../checkpaths.py) compares the actual wall paths
from the two print orientations. It samples 19 layers of the key
at both edges and the middle, giving 57 transverse sections.
With the brush at 21° the least draw gap is 0.165 mm across
the first 11 mm, sampled every 0.25 mm. A 1 mm pull before
turning overlaps by 0.225 mm. Turning 1° the wrong way gives at
least 0.089 mm interference. At the three captive rings the
smallest calculated radial gaps are 0.4456 mm on a single layer
and 0.2655 mm across adjacent layers.

The nominal wall bands overlap by as much as 0.0195 mm at the
ideal CAD seat. They separate by 3° in these samples. Solving for
resting contact gives 1.145° at nominal size. Nine trials with
horizontal shifts of ±0.10 mm and effective key radius shifts of
±0.04 mm give resting angles from −0.505° to 5.117°.
The shifts test sensitivity. Actual printer tolerances remain unknown.

The distinction matters under load. In the [band contact model](../../squirrel_lookout_flex/seat.py)
the raised brush cannot balance at the nominal seat with zero
friction. A solution exists at an **assumed** coefficient of
0.03. Surface finish, actual friction, distortion and release
force have no measurement here. The exact solid balance above
cannot guarantee that a printed latch will hold.

The [five-contact sensitivity check](../../squirrel_lookout_flex/settling.py)
also lets the stem move off centre. The 57-section sample and six
171-section samples settled around −4.065° pitch and a 1.373 mm
shift in X. With zero friction the coarser fit could carry the raised
brush. Only one of the six finer choices of contact location could do
so. None balanced the print pose with those five contacts. This is a
linear approximation with fixed strip normals. It neither predicts
escape nor proves reliable retention. The mixed results leave the
printed contact question open.

## The shorter stem

The [revised brush](https://github.com/arthow4n/vibe-modelling-3d/commit/9b458e4845c107779dca75471fdf511e4a85f9c7)
brings the lower lobe forward. It leaves the socket datum alone.
The [section check](../inspect_stem.py) kept this exact sculpted body
and compared the STEP tails in their seated positions. At Z 17.9 mm
the visible span from the cheek (Y −2.2 mm) to the lobe
(Y −1.9001 mm) fell from **7.01 to 2.14 mm**. This measures a
projected length across two sections. The two faces do not mate.
[The same section on the other two bodies](../../squirrel_lookout_flex/notes/brief.md#shorter-tongue)
puts 2.97 mm of stem in view on Lookout Flex and 2.34 mm on Flick Flex.
The three different hip contours explain the three spans.

In the 0–30 mm X region, within ±15 mm in Y and 0–70 mm in Z,
subtracting the stems from one another left zero volume in both
directions. The shared stem had zero overlap at the seat and
a 0.220 mm gap at 21° before drawing. The receiver cutter,
journals and bearing flats remain those of Lookout.

For the comparison alone, extract the preceding brush to scratch.
The workbench, film comparison, assembly and both PETG jobs
use the shorter one.

```sh
rev=cc1edce03a3efea12cfc56efa6c124a12edcc882
mkdir -p .execution/oldfit
git show "$rev:model/squirrel_lookout_flex/tail.step" > .execution/oldfit/tail.step
./execute.py --threads 1 model/squirrel_bramble/inspect_stem.py .execution/oldfit/tail.step
```

## Reproduce the study

Use a clean checkout. Work from the repository root with the documented
[execution tools](../../../execution/README.md) and slicer profiles.
The body command replaces the local STEP export. Preserve the delivered
file for comparison. Keep all intermediate mesh and plate files local.

```sh
d=model/squirrel_bramble
f=model/squirrel_lookout_flex
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
profile=$p/qidi-q2c-0.20-standard-adaptive-cubic-7.json
mkdir -p .execution/reference
cp "$f/tail.py" .execution/reference/tail.py
sed 's/"enable_support": "0"/"enable_support": "1"/' "$profile" > .execution/bramble-trees.json
sed 's/"enable_support": "0"/"enable_support": "1", "support_critical_regions_only": "1"/' "$profile" > .execution/bramble-tail-trees.json
for part in tail body; do
  src=$d/body.py
  process=.execution/bramble-trees.json
  if [ "$part" = tail ]; then
    src=.execution/reference/tail.py
    process=.execution/bramble-tail-trees.json
  fi
  ./evaluate_model.py "$src" --slice --slice-placement center \
    --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$process" \
    --slice-filament "$p/generic-petg-qidi-q2c-0.4.json" \
    --slice-bed 'High Temp Plate' --slice-keep-run --views none --summary \
    --report ".execution/bramble-$part.json" --threads 2
done
```

The unchanged body also has a second pass over the exact exported
mesh, then a separate support comparison on the same input.

```sh
sed -e 's/"support_threshold_angle": "30"/"support_threshold_angle": "45"/' \
    -e 's/"support_interface_spacing": "0.5"/"support_interface_spacing": "0.25"/' \
    .execution/bramble-trees.json > .execution/close-trees.json
for pass in repeat close; do
  process=.execution/bramble-trees.json
  if [ "$pass" = close ]; then process=.execution/close-trees.json; fi
  ./evaluate_model.py --slice-existing "$d/.execution/body.stl" --fresh \
    --slice-placement center --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process "$process" --slice-filament "$p/generic-petg-qidi-q2c-0.4.json" \
    --slice-bed 'High Temp Plate' --slice-keep-run --summary \
    --report ".execution/body-$pass.json" --threads 1
done
```

Exit 2 on these slice commands requests a support review. Inspect the
primary job and probe separately. Use the actual report and STEP
together. Save measurements initially to scratch. Review each result
before updating the matching note read by downstream checks. STEP
headers and movie byte counts can vary across exports.

```sh
./execute.py --threads 1 "$d/form.py" > .execution/form.json
./execute.py --threads 1 "$d/repeat.py" > .execution/repeat.json
./execute.py --threads 1 "$d/support.py" > .execution/support.json
./execute.py --threads 1 "$d/beds.py" > .execution/beds.json
./execute.py --threads 1 "$d/ears.py" > .execution/ears.json
./execute.py --threads 1 "$d/sections.py" > .execution/sections.json
./execute.py --threads 1 "$d/mesh.py"
node "$d/check-mesh.mjs" > .execution/skin.json
./execute.py --threads 1 "$d/mechanics.py" balance > .execution/load.json
./execute.py --threads 1 "$d/mechanics.py" root > .execution/root.json
./execute.py --threads 1 "$d/envelope.py" > .execution/envelope.json
./execute.py --threads 1 "$d/checkpaths.py" > .execution/checkpaths.json
./evaluate_model.py "$d/assembly_guide.py" --compare all --summary \
  --report .execution/bramble-assembly.json --threads 1
./execute.py --threads 1 "$d/installation.py" > .execution/installation.json
node "$d/stills.mjs"
node "$f/stances.mjs"
node "$f/sweep.mjs" bramble > .execution/sweep.json
./execute.py --threads 1 "$d/handling.py"
node "$f/browser.mjs" .execution/bramble-browser bramble
```

Copy the successful assembly review unchanged under its revision in
`docs/reviews`. Update the links in the catalog and product page before
the browser run. Run `node docs/build-index.mjs --check` with the files
staged and `node docs/build-index.mjs` in the clean Pages checkout.
Use `node model/squirrel_bramble/catalog.mjs path/to/built/docs` to
enter through that catalog on a phone and desktop.

## Decision checks

Run these against the exact delivered files. Both commands should deny
the present combination. The strict replay differs on support paths.
Coverage and settling remain inconclusive. The first requires complete digital evidence.
The second also needs physical evidence. If an input changes, repeat
the affected measurements before recording their new identities.

```sh
./execute.py --threads 1 model/squirrel_bramble/verification.py --variant bramble --accept print
./execute.py --threads 1 model/squirrel_bramble/verification.py --variant bramble --accept product
```
