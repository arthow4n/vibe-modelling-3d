# Edit a sandwich wall without cutting every post

[Try one panel](../../../cad_inspection/README.md#build-a-sealed-panel-with-ties)
or [repeat the comparison](#repeat-the-comparison). A dental liner has
thousands of tiny ties between its skins. Giving each one its own box
makes the CAD kernel find the same kind of intersection thousands of
times. A flat sketch with square holes describes the complete air
space directly. Across [three matched runs](#what-the-clock-includes)
this saved **4 min 11 s** on the median build, slice, reimport and
fit checks together.

Use this for **new geometry and scratch edits**. The unchanged
[liner record](../../../model/dental_travel_case_liner/README.md#current-uniform-l20-print)
owns the printable design and its evidence. Different triangulations
of the same surfaces changed the Q2C program in this study.

## Where the time went

We started from `17a922bd` on 2027-01-01. One pass over each original
entry used `./evaluate_model.py ENTRY --threads 1 --fresh --mesh --review`
in scratch. These are execution trace times in seconds, including
worker startup in the last column. Only the reading plate started with
a cold CAD host. These single passes chose the work to investigate.

| Entry | Build | Validate | STEP | STL | Review | Run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Reading plate](../../../model/book_reading_plate/book_reading_plate.py) | 3.88 | 0.10 | 0.23 | 4.53 | 4.15 | 18.77 |
| [Rotary liner](../../../model/dental_travel_case_liner/rotary_l20_uniform_liner.py) | 79.16 | 23.50 | 21.93 | 5.32 | 20.15 | 153.60 |
| [Cup inserts](../../../model/dental_cup/cushions.py) | 28.62 | 3.08 | 2.50 | 9.85 | 8.26 | 53.64 |
| [Screw pods](../../../model/dental_pods/dental_pods.py) | 6.35 | 0.54 | 0.32 | 13.34 | 4.66 | 26.46 |
| [Flex tail](../../../model/squirrel_lookout_flex/tail.py) | 12.14 | 0.29 | 0.42 | 17.84 | 4.32 | 35.84 |

Four trials helped choose a method.

- **Share fastener locations.** On a 360 × 230 mm reading plate edit,
  placing one screw at each station with `moved(Location(...))` took
  12.41 s against 14.89 s with the original assembly. The mesh changed.
  This small one-off difference didn't justify changing the assembly.
- **Extrude the air.** One liner wall with 540 ties took 10.14 s to
  construct by cutting boxes. A single face swept into a prism took
  0.35 s through [CadQuery](https://cadquery.readthedocs.io/en/latest/classreference.html#cadquery.Solid.extrudeLinear).
  Direct OCCT face construction took 0.18 s, then validity checking took
  7.17 s against 4.67 s through CadQuery. We kept the simpler CadQuery
  call. The whole bed with those prisms and the ordinary final
  subtraction took 95.40 s including 25.86 s of construction.
- **Install the cavity shells directly.** The original final subtraction
  still handled thousands of faces. For strictly enclosed cavities the
  entire boundary survives. Adding the reversed shells took the pilot
  to 82.80 s including 4.80 s of construction. These were exploratory
  runs. The comparisons below include the containment guards and the
  cost of checking the result.
- **Keep the clipping cuts.** In a separate [cup insert](../../../model/dental_cup/boot.py)
  trial, replacing only `floor_void(w, h)` with a flat perforated cutter
  and keeping the shaped limit took 76.56 s against 89.65 s. The mesh
  kept all 137,740 vertices and the oriented boundaries matched across
  2,108 changed triangles. Also sweeping an annulus for each sloping
  barrel channel took 61.64 s but failed that comparison, with 137,624
  vertices. We dropped the annular change. One pass under load cannot
  establish a speedup for these inserts.

## Why this construction works

A through tie removes the same square from every section of the air box
parallel to its skins. The [prism](https://dev.opencascade.org/doc/refman/html/class_b_rep_prim_a_p_i___make_prism.html)
of the remaining rectangle gives the air volume. The grid must be finite,
strictly internal and separated. Each tie contributes four side faces
to the one closed shell. Use `panel.cutter()` with a regular Boolean
when another feature clips the air.

[OCCT's solid builder](https://dev.opencascade.org/doc/refman/html/class_b_rep_builder_a_p_i___make_solid.html)
leaves boundary coherence to the caller. [The helper](../../../cad_inspection/panels.py)
requires a valid solid with one closed exterior and the infinite point
outside. For each panel it classifies the centre inside and checks
[distance](https://dev.opencascade.org/doc/refman/html/class_b_rep_extrema___dist_shape_shape.html)
from the **whole box** to the exterior shell. A connected box cannot
leave the solid without touching its boundary. Even a narrow port that
misses the centre and all eight corners must stop the build. Pairwise
solid distances also rule out touching, crossing and nested boxes.
The numerical guard includes the stock tolerances. It sets no product
clearance. The outer boundary stays unchanged and each new internal
boundary has the opposite orientation to the air solid.

The [liner builder](liner.py) takes dimensions and tie coordinates
from the original functions. Moving the four cap pads before the
cavities works here because they extend at most 0.2 mm inward on
their wall. The air starts 0.8 mm in, the pads sit at the middle of
each wall and their lowest point is at 6 mm, above the 1.2 mm floor
core top. For both end gaps we measured at least 0.6 mm nominal
separation from each panel box to the pads.
Check this ordering again if the pad geometry or the panel depth changes.

## What changed when we edited the liner

A 0.1 mm change at each end takes the clear length from 255.4 to
255.2 mm. The pitch rule then removes a whole row of ties from four
panels, changing **2,863 posts to 2,815**. Both methods followed that
change. With a 0.7 mm gap at each end there is only 254.6 mm left.
The installed brush gauge intersects 282.74334 mm³ of the cap and none
of the body in all six warm builds at that gap. The shortfall is
0.4 mm, within the cap's 0.8 mm contact skin. A 15 mm radius circular
face penetrating that far gives the same volume, π × 15² × 0.4 mm³.

We would drop an approach if a tie disappeared, a surface moved,
a fit verdict changed, the print checks failed or the time saved
vanished on the complete job. At 0.3 and 0.4 mm, the
[fit checks](../../../model/dental_travel_case_liner/rotary_l20_uniform_checks.py)
agreed on all 19 poses, 72 material or air probes and four separate
storage gauges, including the same rejected 1 mm displacement.
Contact stayed inside the four pads and within the original 0.101 mm
limit. Both pairs gave identical review PNGs within each setting.

| End gap per cup | 0.3 mm | 0.4 mm |
| --- | ---: | ---: |
| Solids / enclosed air spaces | 2 / 14 | 2 / 14 |
| Matching planar faces inside the STEP solids | 11,536 | 11,344 |
| Common mesh vertices | 41,729 | 41,341 |
| Changed triangles / total | 27,088 / 94,846 | 26,984 / 93,878 |
| Wall skin / core sections | 10,192 / 4,804 | 10,176 / 4,808 |
| Filament, either method | 123.61 g | 123.43 g |
| XY motion commands, original → panels | 511,002 → 512,323 | 510,879 → 504,218 |
| Q2C estimate, original | 17 h 57 min 11 s | 18 h 02 min 55 s |
| Q2C estimate, panels | 18 h 05 min 22 s | 18 h 06 min 00 s |

The face counts independently recover the tie counts. Each of the 14
closed cavities has six box faces plus four faces per tie. Removing
48 ties removes 192 faces.

The [print checks](../../../model/dental_travel_case_liner/rotary_l20_uniform_print_checks.py)
also inspected the exposed skins, 36 tie sections and 20 floor sections
on each actual sliced program. Minimum clear core width was 0.400 mm,
maximum uncovered skin width stayed below 0.0075 mm, and the support
probes generated no supports. Keep the original limits of at least
0.35 mm clear core, below 0.06 mm uncovered skin and below 0.015 mm
uncovered at the exposed faces. Changes to toolpaths and estimates
matter even with matching CAD.

The motion counts include G0 through G3 lines carrying X or Y in the
first matched program at each setting, before any semicolon comment.
The [process](../../../model/tpu_damping_box/profiles/l20-uniform-process.json)
and [filament](../../../model/tpu_damping_box/profiles/tpu95a.json)
were identical. Both programs started at 35 °C bed and 230 °C nozzle.

The original 0.3 mm build reproduced the tracked STEP apart from
the creation time, and the archived slice input byte for byte. Across
both settings, the largest coordinate difference in the STEP-to-mesh
checks was 0.000125 mm and the largest relative volume difference
was 0.00002246. These numbers compare shell bounds, centres and
signed volumes. We also [compared the actual surfaces](compare.py).

## What the clock includes

We ran on Linux with Python 3.14.11, CadQuery 2.8.0, OCP 7.9.3.1 and
OrcaSlicer 2.4.2. The reference is the original builder at `17a922bd`.
Both sides use the same evaluator and checking code. Every evaluation
runs in a fresh child with geometry, output and slice reuse disabled.
Warm means the host already had the CAD imports loaded. A cold run
starts a new coordinator and CAD host. We left file caches alone.

Time the four commands below from launch to exit and add them within
each run. Keep the optional screen, study setup, hash comparisons and
cross-method diagnostics separate. A failed trial with `--slice-run`
identified a centred-plate requirement. All timed exchange commands
use the actual preserved placement and the explicit mesh. These times
measure tools. Human or agent research, design choices and rework
remain unmeasured.

### Three warm pairs

The two series ran alongside each other and other studies under a
four-CPU quota. The columns give original → panels in seconds. The
0.3 mm setting ran twice, with the 0.4 mm edit between. Queueing is
included. The longest single admission waits on the original and
panel sides were 14.24 s and 18.95 s respectively. These first runs
used fixed scratch copies of the rigid case and wall standard. The
[replay](replay.sh) also lists those copies as explicit dependencies
on both sides. We used that script for the cold comparison.

| End gap | CAD through slice | STEP vs STL | G-code checks | Rebuild and fit | Sum |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.3 mm | 246.02 → 164.69 | 91.38 → 105.85 | 22.48 → 17.11 | 398.49 → 197.71 | 758.37 → 485.36 |
| 0.4 mm | 285.38 → 169.55 | 124.96 → 117.13 | 16.58 → 16.70 | 325.54 → 203.50 | 752.47 → 506.88 |
| 0.3 mm | 249.07 → 162.12 | 97.75 → 135.65 | 18.23 → 18.01 | 452.86 → 258.24 | 817.91 → 574.03 |
| **Medians** | **249.07 → 164.69** | **97.75 → 117.13** | **18.23 → 17.11** | **398.49 → 203.50** | **758.37 → 506.88** |

Each column has its own median. Inside the first command construction
took 102.10 → 6.51 s, validity checking 28.30 → 24.11 s, STEP writing
27.42 → 25.32 s and meshing 4.27 → 3.34 s. Review took 21.27 → 21.86 s
and slicing 64.93 → 67.48 s. The fit command constructs both cups
again. Its time also includes the rigid case, probes and Booleans.
Load varied substantially. The four-command median fell 33.2%, and
the STEP and mesh comparison took longer in two pairs.

For the deliberate 0.7 mm failure we timed only construction, the
installed gauge intersections and validity checking. Original → panels
took 138.50 → 45.62, 178.77 → 83.37 and 237.93 → 46.50 s. The panel
method ran first in rounds one and three. No export or printing work
is needed to reject that edit.

The separate length check took 7.125 s from a cold start and 1.12 s
at the median of three warm runs. It rejected the 0.7 mm gap and
let the 0.3 and 0.4 mm settings continue. This check is available
with either builder. It only tests the storage length.

### Serial cold starts

We also ran one command sequence at a time, starting a new CAD host
for each method. For the 0.7 mm failure, the full gauge command took
144.54 s with the original and 52.79 s with panels. Both measured the
same obstruction as the warm runs. We ran panels first.

For the full job we ran panels first at 0.3 mm and the original first
at 0.4 mm. Times below are original → panels in seconds. Here we also
timed the entire script, including scratch setup and file comparisons.

| Work | 0.3 mm | 0.4 mm |
| --- | ---: | ---: |
| Construction inside the first command | 72.96 → 5.74 | 84.30 → 4.99 |
| CAD through slice | 203.47 → 110.94 | 212.65 → 112.57 |
| STEP vs STL | 92.34 → 71.66 | 67.71 → 63.43 |
| G-code checks | 13.88 → 11.33 | 9.53 → 10.73 |
| Rebuild and fit | 275.06 → 115.05 | 225.37 → 114.02 |
| Four commands together | 584.755 → 308.976 | 515.264 → 300.748 |
| **Entire script** | **585.23 → 309.30** | **515.54 → 301.04** |

These two cold jobs took 47.1% and 41.6% less time. For each builder
and gap, the cold run matched its warm STL byte for byte and its warm
STEP apart from creation time. Reopening the export and independently
rebuilding for fit still consumed 60% and 59% of the panel runs. Keep
those checks. Each cold setting has one pair, and load also affects
stages that share identical code.

### A smaller cup and pad

We also [built the 34 mm test cup](sample.py), leaving the ID backing
and lettering operations after the air spaces. The same four commands
used one thread each. The order was panels first, original first,
then panels first. One replay script was edited while it ran and
exited with a shell error. We repeated that complete run with the
script fixed and used the successful repeat.

| Warm pair | Construction, s | All four commands, s |
| --- | ---: | ---: |
| 1 | 12.96 → 7.60 | 152.70 → 86.86 |
| 2 | 15.73 → 7.00 | 101.53 → 85.11 |
| 3 | 8.14 → 2.70 | 64.17 → 81.01 |

Construction was faster each time. The complete comparison reversed
in the last pair as load changed. There is too little evidence for a
reliable overall gain on this smaller job.

Both STEP exteriors matched, as did six cavities with 992 faces.
The [fit check](../../../model/tpu_damping_box/uniform_l20_checks.py)
kept 32 probes, the seating and obstruction results and the old floor
negative control. The [path check](../../../model/tpu_damping_box/uniform_l20_print_checks.py)
kept 28 sections and the forced-support review. Both methods estimated
12.82 g. In a separate repeat of the original builder alone, 40
triangles on two planes changed while the oriented boundaries matched.
Keep each slice with its own inputs.

## Repeat the comparison

Run from the root with Bash, the locked environment, OrcaSlicer and `jq`.
Each [replay](replay.sh) makes a fresh temporary tree and retains its
files locally. It copies the entry and checks and changes the builder
only in the disposable design module. Keep the study directories
printed at startup. The copy has no standing as product evidence.
The [ordinary source guard](../../../execution/README.md#cad-iterations-and-incremental-outputs)
still applies. Adding new Python files can force a fresh build on
the first evaluation after updating the repository.

To repeat warm runs, first run the screen once and use the same host
afterwards. Each line below runs one trial. Repeat the 0.3 mm pair
after the edit to get three pairs.

```bash
trial=performance/fixtures/panels/replay.sh
bash "$trial" liner .7 screen
bash "$trial" liner .7 original
bash "$trial" liner .7 panels
bash "$trial" liner .3 original
bash "$trial" liner .3 panels
bash "$trial" liner .4 panels
bash "$trial" liner .4 original
bash "$trial" sample standard original
bash "$trial" sample standard panels
uv run --locked pytest -q tests/test_execution_panels.py
```

For the [serial cold comparison](#serial-cold-starts) we gave each
invocation its own coordinator and empty data directory. We used four
CPU slots and left the machine free of other modelling jobs.

```bash
set -eu
for gap in .7 .3 .4
do
  methods=(panels original)
  if [[ "$gap" == .4 ]]; then methods=(original panels); fi
  for method in "${methods[@]}"
  do
    data=$(mktemp -d)
    time ENGINEERING_INSTANCE="$data" ENGINEERING_DATA="$data" \
      ENGINEERING_CPUS=4 ENGINEERING_JOBS=4 \
      bash performance/fixtures/panels/replay.sh liner "$gap" "$method"
  done
done
```

The [screen](brush.py) checks the existing
[255 mm length condition](../../../model/dental_travel_case_liner/rotary_l20_uniform_verification.py).
The two `.7` builds deliberately construct both complete parts and
intersect a 30 × 255 mm brush gauge with each installed cup. In design
work, stop early when this necessary length condition fails. A longer
cavity still requires the full fit, movement, export and print checks.

The other edits run `--fresh --mesh --review --slice` with two threads
for the liner and one for the sample, using the existing Q2C TPU 95A
profiles. Reopen STEP with
[exchange](../../../cad_inspection/exchange.py) at 0.03 mm and 0.001
relative volume error. These are additional study limits. The beds
preserve placement, so compare the retained mesh, profile copies, STEP
and G-code hashes separately. Run the unchanged path checks and then
the complete CAD checks, including their own rebuild. Each of these
three commands uses one thread with CAD imports preloaded.

For each matched pair, set `original` and `panels` to the two printed
study directories. Run this extra diagnostic with `liner` or `sample`.
It can take several minutes and is outside the iteration times.

```bash
./execute.py --threads 1 --strategy preinitialized --preload cad \
  performance/fixtures/panels/compare.py liner "$original" "$panels"
```

[Compare](compare.py) requires identical CAD results apart from source
hashes. It reopens each STEP, checks both exterior differences for solids
and compares every planar cavity face by oriented normal and straight
wire segments rounded to eight decimal places. For both independently
checked closed meshes, it requires the same vertices and compares
oriented boundary edges on each changed plane. Using the exact binary
coordinates as scaled integers lets different interior diagonals cancel
without merging nearby planes.

## What remains unqualified

Run the registered checks on their original inputs.

```bash
./execute.py --threads 1 model/dental_travel_case_liner/verification.py --variant rotary-l20-uniform
./execute.py --threads 1 model/tpu_damping_box/verification.py --variant uniform-l20
```

In a clean checkout of `17a922bd` both CAD groups passed and both
publication groups failed. The [liner](../../../model/dental_travel_case_liner/notes/uniform_l20/paths.json)
and [test cup](../../../model/tpu_damping_box/notes/uniform_l20/paths.json)
path records pin an earlier `physical_analysis/manufacturing.py`.
The reports on this branch reproduced both outcomes byte for byte.
Exit zero here means the report completed. Fresh path checks on
temporary copies cannot update those records. The study also leaves
installation effort, simultaneous packing, print integrity and noise
open. We did not import STEP through the printer GUI or print a part.
