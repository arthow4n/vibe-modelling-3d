# Print and check Lookout Flex

[Files and trial](../README.md#print-files) · [Gravity and release](retention.md) · [Full slicer measurements](beds.json) · [Decision](acceptance.json)

## The three jobs

The Q2C 0.4 mm setup, Generic PETG and High Temp Plate are common
to all three jobs. Use 0.20 mm layers, 0.42 mm outer and 0.45 mm inner
lines, two walls, 7% adaptive cubic, automatic brim (5 mm, 0.10 mm
gap) and flow 0.95. All three centred starts verified 80 °C bed and
245 °C nozzle. The following nozzle temperature is 250 °C.

| Delivered bed | Envelope, mm | Solids | STEP to mesh, maximum extent difference | Model feed | Job estimate with auxiliaries |
| --- | --- | ---: | ---: | ---: | ---: |
| [Body](../body.step) | 78.21 × 43.59 × 44.10 | 1 | 0.0453 mm | 15.11 g | 16.03 g · 58 min 35 s |
| [Flick Flex body](../flick_body.step) | 78.06 × 44.67 × 43.57 | 1 | 0.0355 mm | 16.11 g | 18.10 g · 1 h 03 min 40 s |
| [Tail](../tail.step) | 59.39 × 86.20 × 23.37 | 4 | 0.0409 mm | 15.88 g | 17.07 g · 51 min 55 s |

[Bed verification](../bed.py) reopens all three delivered STEP files and
compares their solids to the actual retained meshes sent to OrcaSlicer
2.4.2. The exchange limits were 0.06 mm and 0.35% relative volume.
No enclosed voids. The additional per-solid adaptive volume comparison
differs by less than 0.02% on all six solids. The body STEP data
section and actual sliced mesh match Lookout. The internal meshes use
0.003 mm linear and 0.5 rad angular tessellation. Keep them out of Git.

All three automatic probes requested review, with no slicer notices.
The **Lookout body** job uses supports off. The probe adds branches under
the front of the animal, ending at Z = 21.6 mm and short of the
hip socket. The largest flagged unsupported wall run was 0.672 mm,
the longest bridge 3.80 mm. The prior successful print is evidence
for that original body only. Watch the chin and front legs.

The **Flick Flex body** keeps Flick’s automatic trees under the
muzzle and [chest](flick/chest.svg). The unsupported-body comparison
flagged 3.47 mm under the chest. The interface reaches Z = 5.8 mm. All branches stay forward of X = −9.3 mm. Keep support out of the
[hip socket](flick/pins.svg). Peel it away before fitting the tail.
[Body and shared brush measurements](flick/beds.json).

The **tail** job uses automatic tree supports with critical regions
only, 30° threshold and 10 mm maximum bridge. Keep all four pieces on
one bed. The key starts at 8.6 mm. A wall check that ignores auxiliaries
flags 16.93 mm on the first key layer at 8.8 mm. The longest labelled bridge anywhere on the bed
is 10.33 mm, at Z = 13.2 mm. The actual interface finishes at 8.4 mm and lies
under that projection, clear of the three bearing centres. At 3,370
sample points on the key’s first suspended paths, the greatest
horizontal gap to the nearest sampled interface bead edge is 0.163 mm.
This test uses nominal widths. Roughness, adhesion, bridging and the
effect of removing those trees are open questions.

| [Under the eye](key.svg) | [Across the body pivots](pins.svg) |
| --- | --- |
| ![Branches and interface below the two sides of the eye](key.svg) | ![The two pivot ends face inwards](pins.svg) |
| [First captive bearing](bearing.svg) | [Shallow grooves](creases.svg) |
| ![Open band around the spindle](bearing.svg) | ![Three recesses opening onto the plate](creases.svg) |

## What survives slicing

* [The cuts](relief.json) are bowed and tapered in plan. Three sweep
  around the stem and two cross each remaining bed face. They stop
  short of the 4.41 mm radius spindle and running-gap zone by at least
  another 1.31 mm. They stay at least 8.03 mm away from the key.
  The reopened tongue contains uninterrupted ledge and shank sections
  of 5.60 and 22.78 mm². These are geometric sections before infill.
  Actual strength and wear are unknown.
* The first part paths over the groove centres start at 0.6–0.8 mm.
  Several centres contain **brim**. Peel it away after cooling. Large
  patches remain flat for first-layer support. Do not cut the round
  ends off the [bed side](../../../docs/images/lookout-flex/back.webp).
* [Three nested bearings](pins.json) have at least 0.3419 mm STEP
  separation on the bed. The radial path check includes the brim and
  support through the first 53 layers. The smallest band measures
  0.4456 mm in a single layer and 0.2655 mm across neighbours.
  All three rotate from 0° to their stops at 34°, 88° and 132°.
  Reopened pairs contact both stops and reject 1° beyond either.
  At print angles the parts clear axial shifts −0.49 and +0.55 mm.
  Both ±1.5 mm axial controls hit.
* [The root check](bands.json) measures 19 tail layers, each against
  the body at the centre and near both layer edges, after peeling
  the support and brim. At 21° the least sampled clearance over the
  first 11 mm of withdrawal is 0.1653 mm on Lookout and [0.1651 mm on Flick Flex](flick/bands.json) at 0.25 mm intervals.
  The small seating bias and assumed friction are covered in the
  [load record](retention.md#what-changes-on-a-printer).

## Display and controls

The [projection bounds](envelope.json) use the combined sliced and
display silhouettes. Non-neighbour pairs keep a conservative 1.5 mm
lower bound through the independent bends. On removal the three
followers have at least 9.45 mm separation through the turn and
9.68 mm along the slide on Lookout. On [Flick Flex](flick/envelope.json) the corresponding bounds are 5.79 and 6.02 mm. A purposely obstructed pivot is rejected.

The new display reuses Lookout’s body. One vertex at the elbow of
the earlier rounded display crossed a nearby triangle. Only this
view restores the nearest original full-resolution vertex. The
[display sweep](sweep.json) checks for self-crossings, tests 501
film and reset positions and 585 independent settings, and compares
301 removal positions with the corresponding refit position, vertex
by vertex. On each body, of 9,194 pair checks, witnesses at end stops were within
0.00036 mm of their expected contact planes. Pulling before turning
and overtravelling all six ends produce crossings.

The [cue check](../stances.mjs) compares the body and all four brush meshes
at each of the 15 cues on each stance, using both the movie loader and
the manual viewer. The [Lookout](playback.json) and [Flick Flex](flick/playback.json)
interaction checks each use Chromium with a 390 × 844
touch viewport and 1220 × 855 desktop. Each decodes all 17 pairs, plays
and scrubs, visits the section links, switches finish and bends,
saves an image and reopens marked poses. On the assembly inspection,
assembly tour and use tour it restores two numbered drawings with
a long bilingual note in a fresh tab. Three captioned MP4 exports
at 4× speed decode as silent H.264. The video files and browser
screenshots stay in ignored scratch. No physical phone was used.

## Reproduce

Run from the root with the locked environment, the external OrcaSlicer
and the browser prerequisites for the shared reviews. Regenerating a
STEP may change timestamps. Keep original results until comparing
the geometry and deciding which checks must run again.

```sh
d=model/squirrel_lookout_flex
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
mkdir -p .execution
for part in body flick_body tail; do
  profile="$p/qidi-q2c-0.20-standard-adaptive-cubic-7.json"
  if [ "$part" = tail ]; then
    sed 's/"enable_support": "0"/"enable_support": "1", "support_critical_regions_only": "1"/' "$profile" > .execution/flex-trees.json
    profile=.execution/flex-trees.json
  elif [ "$part" = flick_body ]; then
    sed 's/"enable_support": "0"/"enable_support": "1"/' "$profile" > .execution/flick-trees.json
    profile=.execution/flick-trees.json
  fi
  ./evaluate_model.py "$d/$part.py" --slice --slice-placement center \
    --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$profile" \
    --slice-filament "$p/generic-petg-qidi-q2c-0.4.json" \
    --slice-bed 'High Temp Plate' --slice-keep-run --views none --summary \
    --report ".execution/flex-$part.json" --threads 2
done
```

Inspect the slice status and generated paths. Exit 2 here means
review requested. Only continue with successful primary jobs and
matching probes. Save measurements to scratch first. The load, seat,
and mesh steps read the corresponding reviewed files in notes.

```sh
./execute.py --threads 1 "$d/bed.py" > .execution/beds.json
./execute.py --threads 1 "$d/loose.py" > .execution/flick.json
./execute.py --threads 1 "$d/operate.py" root > .execution/root.json
./execute.py --threads 1 "$d/operate.py" pins > .execution/pins.json
for job in relief bands load seat settling; do
  ./execute.py --threads 1 "$d/$job.py" > ".execution/$job.json"
done
./evaluate_model.py "$d/assembly_guide.py" --compare all --summary \
  --report .execution/flex-assembly.json --threads 1
./execute.py --threads 1 "$d/installation.py" > .execution/installation.json
./execute.py --threads 1 "$d/meshes.py"
./execute.py --threads 1 "$d/envelope.py" > .execution/envelope.json
node "$d/stills.mjs"
node "$d/sweep.mjs" > .execution/sweep.json
./execute.py --threads 1 "$d/grip.py"
node "$d/browser.mjs" .execution/flex-browser
```

For the crouching version repeat the assembly command with
`flick_guide.py` and `.execution/flick-assembly.json`. Run the following
in dependency order. Review both beds before generating meshes. Review
both loads before solving the sliced seats. Use the same names under
`notes/flick/` for the second body. The shared mesh generator writes both
bodies’ display inputs. Run it before the envelopes and Node commands.

```sh
./execute.py --threads 1 "$d/measure.py"
for job in beds load root bands seat settling installation envelope; do
  ./execute.py --threads 1 "$d/flick_checks.py" "$job" > ".execution/flick-$job.json"
done
node "$d/stances.mjs"
node "$d/stills.mjs" flick-flex
node "$d/sweep.mjs" flick-flex > .execution/flick-sweep.json
./execute.py --threads 1 "$d/grip.py" flick-flex
node "$d/browser.mjs" .execution/flick-browser flick-flex
```

Use the review path and revision from the assembly report for the
portable HTML and matching links. Recreate the sections with the
[shared cutter](../../../cad_inspection/sliced.py) using this snippet
in a scratch script under `.execution`. Run with `./execute.py`.

```python
from cad_inspection.sliced import slice_section
from model.squirrel_lookout_flex.bed import retained
from model.squirrel_lookout_flex.motion import DIR
for name, bed, start, end, height in [
    ('key', 'tail', (23.5, 11.), (23.5, 27.), (0., 13.)),
    ('bearing', 'tail', (35., 45.3), (59., 45.3), (0., 13.)),
    ('creases', 'tail', (37., 29.), (58., 29.), (0., 4.)),
    ('flick/chest', 'flick_body', (-23.3, -9.), (-23.3, 9.), (0., 12.)),
    ('flick/pins', 'flick_body', (23.5, -6.), (23.5, 6.), (11., 22.)),
    ('pins', 'body', (23.5, -6.), (23.5, 6.), (11., 22.))]:
    svg, data = slice_section(retained(bed), start_mm=start, end_mm=end, z_mm=height)
    (DIR/'notes'/f'{name}.svg').write_bytes(svg)
    print(name, data['bed_translation_mm'], data['gcode_sha256'])
```

## Acceptance

The [reviewed inventory](verification_sources.json) keeps the owner’s
criteria, actual file set, poses and bed fixtures separate from the
[local checks](../verification.py). The shared command hashes the inputs
again before and after the run. The local command also compares
`tested_sha256` to a digest of sorted input paths and their file hashes
before using retained evidence. After changes, repeat affected checks,
review the results and update the tested digest with
`tested_inputs(candidate['inputs'])` only for that reviewed file set.
Both stances must pass every digital check. The active gravity calculation
reopens the STEP solids for each stance on each full run.

```sh
./execute.py --threads 1 "$d/verification.py" --variant flex --accept print
node docs/build-index.mjs --check
./execute.py --threads 1 "$d/verification.py" --variant flex --accept product
```

Read the decision and reasons in the full JSON. The last command must
deny verified use until there is physical evidence. The staged catalog
also checks the offered STEP files and the saved print decision.
