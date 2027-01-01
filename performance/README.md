# Execution performance evidence

[Execution commands and contracts](../execution/README.md) describe the working
system; [implementation history](IMPLEMENTATION.md) records decisions and commits.
Benchmark summaries are versioned JSON in `benchmarks/`; unrestricted runtime
evidence stays in ignored `.execution/`.
Benchmark computations, native compatibility probes and tool discovery use no
automatic runtime ceilings. Follow the
[repository deadline rule](../AGENTS.md#shared-engineering-execution).

For requested agent-session and execution investigations, use the
[local workflow analyzer](WORKFLOW.md). Raw sessions, normalized histories and
combined timelines stay local; concise privacy-reviewed findings may be preserved
in flat `reviews/` using the publication contract.

The [per-model effort review](reviews/2026-10-04-234833-per-model-token-and-timing-attribution.md)
attributes selected token usage to the 14 model directories covered by that review across 19
source sessions. Object-owned notes separate construction, mixed shared work,
integration and later feedback/concepts. Qualified request-operation samples are
available for phone-stand, archive and later spatula-concept work; older timing
remains unavailable. The [model index](../README.md#models) links every record.
Use the [reviewed-turn attribution contract](WORKFLOW.md#per-object-effort-attribution)
for future requested investigations.

## Which record answers your question?

- For current command behavior, use [execution](../execution/README.md), not an
  older benchmark's settings or machine description.
- For measured compute changes, read [latency](#final-command-latency),
  [policies](#resource-and-observability-policies) or [kernel comparisons](#qualified-kernels-and-rejected-approaches)
  with their fixture/version limits. “Final” means final for that benchmark milestone.
- For agent/session waiting or token attribution, use [the workflow guide](WORKFLOW.md).
  These are different measurements from solver or CLI duration.
- For how the system evolved, read [implementation history](IMPLEMENTATION.md).
  Removed RAM controls are historical, not runtime requirements.

The results below preserve their original environments. Current Python/dependency
requirements come from [pyproject.toml](../pyproject.toml) and [uv.lock](../uv.lock).
Reproducing an old comparison requires its matched environment; running the same
command under a newer lock is a new observation, not that original benchmark.
No performance study is required for ordinary modelling or documentation edits.

## Compare CAD edits

If a wall has hundreds of through ties,
[sketch the air space once](../cad_inspection/README.md#build-a-sealed-panel-with-ties).
In [three warm liner comparisons](fixtures/panels/README.md#three-warm-pairs)
against the original builder at `17a922bd`, median construction fell
from 102.10 to 6.51 s. Including STEP, STL, review, slicing, reimport,
path inspection and the independent fit checks, the median fell from
**758.37 to 506.88 s**. Use this for new work. The changed triangulation
needs fresh print evidence.

For [Cove and Sprig](fixtures/features/README.md), if the edit
changes a late feature, [keep the common solid](../cad_inspection/README.md#compare-edits-to-one-solid).
If the edit reaches all the way back to a surface, [try a smaller view or
a different way to make the cuts](#change-the-skin-itself). Neither study
changes a production model.

On 2027-01-01 we timed the ordinary commands from launch to exit on Linux
with Python 3.14.11, CadQuery 2.8.0, OCP 7.9.3.1 and OrcaSlicer 2.4.2.
Use `--threads 1 --fresh` for CAD unless noted. We varied the order
over three rounds and report medians in the tables. Other studies
shared a four-CPU quota. [Execution traces](WORKFLOW.md#quick-timing-handoff-without-session-files)
distinguish worker startup from construction. We did not flush file caches.
Agent research, decisions, rework and total labour remain unmeasured.

### Change a late feature

[Change the two lid stops or the socket allowance](fixtures/features/README.md#three-settings-for-one-feature).
For the first warning, select and inspect `low` or `wide` alone in each
entry. The local study keeps just the two pads or the socket cutter and its
gauge. For the complete comparison select `current` and use `--inspect all`.
Each full comparison builds each of the three parts once, including the
selected part. The checks returned the same three images and sheet byte
for byte.

| Warm CAD host | Cove | Sprig |
| --- | ---: | ---: |
| First warning, one finished part | 6.15 s | 54.95 s |
| First warning, local check only | 3.63 s | 3.73 s |
| Three complete edits, rebuilt in sequence | 11.40 s | 156.60 s |
| Three complete edits, one shared blank | 8.20 s | 70.67 s |
| Three complete edits, three concurrent jobs | 7.78 s | 77.35 s |

Prime the CAD host once. For the concurrent comparison give each
setting its own entry, select and inspect only that setting and run all
three together with one CPU each. Include a fourth command to assemble
their SVGs in order with [`png(sheet(...))`](../cad_inspection/render.py).
The traces confirm that construction overlapped in all six groups.
The faster choice varied across rounds. Sharing the blank needed one
CPU. Independent jobs can also compare edits that have no common blank.

A 30 mm handle intersects the low stops by 27.878 mm³. The wider socket
loses the angle guarantee. These warnings can stop an edit. An empty local
section cannot clear a whole design. For each model we also exported all
three variants together for comparison, 180 mm apart along Y. Rebuilding
each from the original builders with the corresponding `STOP_Z` or `ROOM`
gave the same STEP apart from its creation time and the same binary STL.
After STEP import the [full stop check](../model/dental_duo/checks.py)
failed at 41.6 mm and passed at 42.2 and 42.8 mm. The [guide and stem
check](../model/squirrel_sprig/retention.py) found the expected walls and
clearances at all three settings and rejected the wrong allowance and a
1 mm key displacement. Only 0.20 and 0.25 mm met the 7° bound.

### Change the skin itself

[Three ear lifts](fixtures/features/README.md#change-the-sculpted-outline)
put the tops at 103.78455, 106.07372 and 108.12609 mm. With a fixed side
view, the 214 untrimmed patches near the ears gave the same heights to
five decimal places as the finished solids. Time to `--compare all` was
17.38 s with those patches, 40.17 s with the whole sewn skin and 172.59 s
with the finished solids. Use the patches for the outline only. They omit
the seat, socket, eye and ear cuts, lids and nose. After adding the
check for malformed nets, three further warm runs gave the same board
byte for byte. A non-finite pole below the frame and a fully lowered
control net both stopped the preview.

To [build a complete part after each edit](fixtures/features/README.md#finish-curved-faces-faster),
put the four cutters in a compound and use CadQuery's `cut` and `fuse`
functions. In 2.8.0 these use a different boolean builder with oriented
bounding boxes and non-destructive mode. The comparison changes both the
builder and the grouping. Keep cutter geometry and operation order fixed.

| Ear lift | Construction, methods → functions | Whole `--mesh --review` command |
| --- | ---: | ---: |
| 7.5 mm | 60.73 → 27.94 s | 84.85 → 48.51 s |
| 10.4 mm | 58.15 → 26.00 s | 83.60 → 52.93 s |
| 13 mm | 53.17 → 28.35 s | 82.72 → 54.17 s |

All nine pairs used a warm CAD host. Across the nine runs per method,
median construction fell from 58.15 to 27.94 s and whole command time
from 83.60 to 52.93 s. STEP export took 1.33 → 1.15 s, meshing 9.94 →
10.80 s and review 10.70 → 8.94 s. Each matched pair was faster with
identical STEP content outside the creation timestamp and identical STL
and review PNG bytes.

We dropped a faster sole join using `fuse(trimmed, pad, glue='full')`.
It still passed STEP-to-mesh checks and Orca still estimated 26.99 g,
but it changed the mesh from 466,926 to 466,852 triangles. With identical
settings the Q2C program had 318,383 instead of 318,392 G0–G3 commands
with X or Y coordinates. Coordinates also changed. The existing print
evidence cannot cover that substitution.

[Combine the two changes](fixtures/features/README.md#combine-the-two-changes)
to compare socket sizes on a detailed body. In three more pairs with
a shared blank on **both** sides, the three-section command
took 97.37 s with methods and 58.35 s with functions. The images matched.
Keep these times separate from the cold comparisons below.

In a separate one-thread profile, the original face cuts and joins took
31.94 s of wall time and 29.75 s of process CPU. The functions took
16.85 s and 13.47 s respectively. Cove's 26 fillets together took 0.40 s
of a 7.06 s build. Its 14 cuts and five joins took 4.30 s. Timing a single
fillet would have missed where the work was going.

### Include the remaining work

In a separate series each sequence began with a cold CAD host.
Startup took 3.87–13.33 s. Use the original face operations
on both sides so that only the comparison changes. After each comparison
run the original [Cove case](../model/dental_duo/notes/repeat.md#rebuild-the-plates)
or [Sprig body](../model/squirrel_sprig/notes/print.md#repeat-the-studies)
in a scratch copy with its Q2C settings. Replace `--views none` with
`--mesh --review` and keep the centred run. Reopen the new STEP against
that slice with [exchange](../cad_inspection/README.md#check-an-exported-bed),
using `./execute.py --threads 1 --strategy preinitialized --preload cad`.
Keep the limits of 0.04 mm and 0.002 relative for Cove, 0.03 mm and
0.001 for Sprig. Run `--accept both` on the registered original inputs.
Those decisions only cover the originals.

| Rebuild each → share once | Cove | Sprig |
| --- | ---: | ---: |
| Three complete edits and sheet, cold | 23.27 → 16.08 s | 167.47 → 100.02 s |
| ↳ CAD worker within that command | 10.75 → 5.51 s | 157.50 → 88.53 s |
| Original build, STEP, mesh, review and slice | 98.82 → 103.65 s | 113.48 → 116.63 s |
| Reopen STEP and check slice inputs | 9.54 → 11.85 s | 19.77 → 14.69 s |
| Original print and product decisions | 64.78 → 52.87 s | 13.19 → 13.95 s |
| **Four commands together** | **194.71 → 184.90 s** | **313.91 → 245.29 s** |

Totals use the median of the four-command sums, excluding the optional
local screen. The traces recorded 30 fresh evaluations and 24 fresh
exports. The last three commands were unchanged and varied under load.
One cold Cove comparison took longer even though its CAD worker finished
sooner. Across the six runs of each model the production mesh, images,
effective settings and decisions matched. Sprig still required slicer
review (exit 2).

All six Cove runs reproduced the recorded command checks on 335,725
strokes, including 15,287 starts with zero misses. We also [repeated the
seven live Sprig commands](#run-assembly-and-grip-together) on separate
disposable copies, changing only the face booleans. From the first
plate through retention they took 397.27 and 387.67 s on two
threads. One pair cannot establish faster qualification. Each run used
its own verified hashes. The two meshes, settings, 19 assembly poses,
three bad fits, grip failure, passage and retention results matched.
Both primary programs and the tail support probe matched across fresh runs
except for the creation comment.

Print and product decisions remain **DENY**. Cove retains 14 digital
passes and two inconclusive results. Sprig retains eight passes, four
inconclusive results and the failed grip. Five physical questions on
Cove and six on Sprig remain **UNKNOWN**. These studies include no GUI
STEP import or new prints.

## Two decisions from one full run

Use [`--accept both`](../product_verification/acceptance.md#check-both-claims)
to decide whether to print and whether use has been verified on the same
observations. [Flex](../model/squirrel_lookout_flex/notes/checks.md#acceptance)
passes all 11 digital checks. Its six physical questions remain open.
The command returns **print PASS**, **product DENY** and exits 1.

### What the second run could detect

A repeat can reveal a changing input or a non-repeatable result. Keep
separate commands for that purpose. Neither single command compares its
measurements to another run. The claim selects a decision rule only after
`plan.evaluate()`. It changes no measurement or fixture.

| Work kept | Failure it detects | Limit |
| --- | --- | --- |
| [Review before and after the full plan](../product_verification/acceptance.py) | Mismatch with recorded intent, missing fixture, wrong variant or stale inputs | Identity alone cannot validate a measurement. |
| [Run the plan](../product_verification/__init__.py) | Violations such as a contact on the wrong side of a STEP surface | Digital checks cannot establish physical use. |
| Apply `denials` separately to the same report | Missing, conflicting or incomplete evidence, unmet obligations and physical failures | An unreported trial may leave print eligible. It cannot verify use. |
| [Check the staged receipt](../docs/build-index.mjs) | Changed print files, invalid links or a mismatched recommendation | Publication does not repeat the live checks. |

[The command tests](../tests/test_product_verification_acceptance.py)
count one evaluation, compare each receipt with its single command and
exercise a positive trial, a failed trial, dropped requirements, changing
inputs and an interrupted run.

### Reproduce the comparison

On 2027-01-01 we used Linux, Python 3.14.11, CadQuery 2.8.0 and
OCP 7.9.3.1. Run `uv sync --locked` from the root. Use two coordinator
slots with two CPUs, one isolated command at a time. For each row,
run `./execute.py --threads 1 model/OWNER/verification.py --variant NAME`
with `--accept print` followed by `--accept product`, or once with
`--accept both`. Capture each command separately, including exit 1.
Check for a complete report, a null error and the actual decision.
[The dental examples](../model/dental_duo/notes/repeat.md#check-the-decision)
and [Sprig](../model/squirrel_sprig/notes/checks.md#repeat-the-decision)
need both decisions. Arc adds a failed bank control. The
[push workflow](../.github/workflows/verification.yml) does not routinely
request both claims for each model.

| OWNER | NAME | Separate, median s | Both, median s |
| --- | --- | ---: | ---: |
| squirrel_lookout_flex | flex | 38.75 | 19.50 |
| squirrel_sprig | sprig | 11.45 | 5.04 |
| dental_duo | rail | 33.43 | 15.39 |
| dental_duo | cove | 42.61 | 18.85 |
| squirrel_bramble | bramble | 48.06 | 22.70 |
| pixel_arc | arc | 34.37 | 16.52 |
| pixel_arc | harbour | 18.91 | 9.17 |
| **Whole batch** | **7 variants** | **225.17** | **107.52** |

We ran the paired mode first, then second, then first. Each batch
started a new coordinator. We left the OS cache alone. Summed command
times were 250.92, 225.17 and 221.49 s separately and 106.96, 107.52 and
108.36 s paired. Median batch time fell **52%**. The execution records
show median sampled CPU lower bounds of 214.13 and 102.09 s, with under
1 ms total admission wait per batch.

All 14 full receipts matched in each round, including observations and
denial reasons. The 42 physical questions stayed UNKNOWN. At `485614a0`
the separate commands took 213.37 and 215.51 s. Only the reviewed input
identities changed between revisions. Allow roughly half the time for
both claims together. A single claim still needs the full plan.

We also ran Cove and Rail concurrently in a two-slot pilot. Four
single decisions took 34.66 s and the two paired commands took 18.98 s.
Overlap can hide some waiting but still runs each plan twice. On Sprig,
adding `--strategy preinitialized --preload cad` took 6.53 s for the
first print command. Two later rounds on that coordinator took 7.45 and
6.57 s separately, 3.84 and 3.11 s paired. All receipts matched.

### Where this does not save work

For the known failure on unchanged Sprig inputs, run
`./execute.py --threads 1 model/squirrel_sprig/verification.py --variant sprig --check hands`.
The grip failed in 0.80 s on first invocation and 0.54 s on repeat,
against 5.00 and 4.80 s for print acceptance. This focused screen
cannot approve a print. With a changed verifier it returned INCONCLUSIVE.
Rechecking the 169 inputs restored the measured failure. Both decisions
remained **DENY**.

[Fresh Sprig construction and verification](#run-assembly-and-grip-together)
still requires the raw files. One complete replay with OrcaSlicer 2.4.2
took 111.41 s on the base and 123.77 s on the candidate. The grip failure
was available after about 60 and 67 s respectively. Both runs reproduced
the 19 assembly poses, 18 travel samples, 2.61 mm grip penetration and
ten missed targets. The two primary programs matched apart from the
creation time. A changed fan command failed the raw file check. In nine
fresh tail slices with the same settings, one optional probe generated
40 extra G1 commands. All nine probes found no supports. Even matching
decisions cannot justify transferring a raw program.

The [Bridge](../model/pixel_bridge/notes/print.md#reproduce),
[Roll](../model/pixel_roll/notes/checks.md#reproduce) and
[Key](../model/pixel_key/notes/checks.md#reproduce) controls are outside
the timed batch. At `485614a0` their movie records predated five shared
viewer changes. Playback was INCONCLUSIVE. We exported and checked the
six videos again, then reran the full plans. The refreshed reports retain
the original denials and use the new measured values.

## Five dental beds

Use the [Cove and Rail replay](dental_beds.sh) to compare scheduling
on five settled layouts. In [three rounds](reviews/2027-01-01-024534-measured-dental-beds.md)
on two CPUs, the paired run took a median **110.72 seconds** against
234.76 seconds in sequence. Both studies
[remain unapproved for printing](../model/dental_duo/README.md).
For one existing mesh, use the [ordinary evaluator command](../execution/README.md#dependency-and-capacity-planning).
For a design still in progress, start with the
[motion check](../product_verification/README.md#try-the-motion-that-can-rule-out-a-shape).

From the repository root, run `uv sync --locked` and make
[OrcaSlicer](../.agents/skills/orca-slicer-printability/SKILL.md) available.
Choose one command. All modes use the [case settings](../model/dental_duo/notes/repeat.md#rebuild-the-plates).
The comparison used two CPUs and two job slots in one coordinator.

```sh
bash performance/dental_beds.sh paired
bash performance/dental_beds.sh probes
bash performance/dental_beds.sh serial
```

| Mode | Bed evaluations | Exchange checks |
| --- | --- | --- |
| paired | One thread per group, Cove and Rail together | Preloaded CAD imports |
| probes | One bed at a time, two threads for its slice and support probe | Preloaded CAD imports |
| serial | One bed at a time, one thread | Isolated |

The script copies five entry files into a new ignored directory and imports
the repository's builders. Keep Python and profiles fixed. It rebuilds
geometry, permits verified export hits, retains fresh slices and waits for
all exchanges before the common path audit. Check each full report and
`beds.json` in the printed directory. A failed job or a slice requiring
review stops its group and blocks the final audit. Follow each report's
`slice.kept_run_directory` to the exact temporary files. Keep those bytes
for any exchange or path comparison. The replay leaves the object's
exports and acceptance records untouched.

For the same question, reopen `beds.json`. To repeat just the path
calculation on those verified bytes, set `reports` to the printed
directory and choose an unused output name. The command checks the
G-code hashes and relies on the saved exchange records. Changed inputs
need matching new evidence.

```sh
./execute.py --threads 1 --strategy preinitialized --preload cad \
  model/dental_duo/paths.py "${reports:?Set reports first}" "$reports/beds-repeat.json"
```

In three paired repeats, this took a median 15.08 seconds with CAD
imports preloaded and 19.24 seconds in isolation. All six JSON files
matched byte for byte. The full replay kept this final step isolated
in all three modes.

### Check which entry supplied the mesh

The [coordinator](../execution/coordinator.py) now distinguishes the
selected script from the [set of inputs](../execution/identity.py) it can
read. On these five layouts, expect five different `reuse.identity`
values per run. A matching source hash alone cannot clear an older export.

At `193c745c` and again at `41dbedb6`, all five entries shared a key.
With bare `--reuse`, the four entries after Cove trial received its
STEP and STL. Reversing the order gave all four the spacer instead.
Every invocation succeeded and reported the requested source hash.
All ten default and ten `--fresh` controls matched their recorded STL.
Distinct [complete declarations](../execution/README.md#cad-iterations-and-incremental-outputs)
also kept the two trials separate across four alternating pairs.

After the fix, all ten opt-in calls and all twenty controls matched the
recorded meshes in both orders. STEP files matched apart from the creation
timestamp. Repeating the last entry in each order reused its own shape.

We also gave each trial its own complete declaration and ran Cove then
Rail once to populate the workers. Three subsequent warm pairs took a
median 2.56 s before and 1.86 s after. Three `--fresh` pairs took 13.49 s
and 12.60 s. These are one-thread CLI times including both exports, with
other checks running. Valid hits saved time in both versions. Exclude the
old wrong shapes from speed comparisons.

To check the current evaluator, run this from the repository root in an
idle workspace after `uv sync --locked`. The probe starts its own
coordinator, uses only disposable copies and makes **no slices**.
Never use its exports for printing or evidence. The last column compares
the actual STL with the [recorded hash](../model/dental_duo/notes/beds.json).
Check that default and forced-fresh controls agree with the record before
interpreting the reuse rows. To change the first shape, reverse the entry
list and run the entire block again.

```sh
.venv/bin/python - <<'PY'
import hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path

base = Path("model/dental_duo")
expected = {b["name"]: b["stl_sha256"] for b in json.loads((base/"notes/beds.json").read_bytes())}
entries = ["cove_trial", "rail_trial", "cove_case", "rail_case", "spacer"]
Path(".execution").mkdir(exist_ok=True)
scratch = Path(tempfile.mkdtemp(prefix="entry-test-", dir=".execution")).resolve()
env = dict(os.environ, ENGINEERING_INSTANCE=scratch.name, ENGINEERING_DATA=str(scratch/"runs"))
for name in entries:
    shutil.copyfile(base/f"{name}.py", scratch/f"{name}.py")
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

print("mode entry reused key STEP STL recorded_STL match")
for mode in ("default", "reuse", "repeat", "fresh"):
    for name in entries[-1:] if mode == "repeat" else entries:
        source = scratch/f"{name}.py"
        cmd = ["./evaluate_model.py", source, "--mesh", "--threads", "1", "--summary"]
        if mode != "default":
            cmd.append("--reuse" if mode == "repeat" else "--"+mode)
        result = json.loads(subprocess.check_output(cmd, env=env))
        assert result["ok"] and digest(source) == result["source_sha256"] == digest(base/source.name)
        step, mesh = result["exports"]
        assert all(digest(x["path"]) == x["sha256"] for x in (step, mesh))
        reuse = result["reuse"]
        print(mode, name, reuse["geometry"], reuse["identity"][:10], step["sha256"][:10],
              mesh["sha256"][:10], expected[name][:10], mesh["sha256"] == expected[name], flush=True)
PY
```

#### Why Sprig needed a new input digest

[Sprig](../model/squirrel_sprig/notes/verification_sources.json) pins
169 inputs. Only `execution/coordinator.py` changed in that set. With the
old digest, even the failed grip check became inconclusive. Before updating
`tested_sha256`, we repeated the [two plates and assembly](../model/squirrel_sprig/notes/print.md#repeat-the-studies)
in disposable copies on both revisions with fresh construction and Orca runs.
Both STL files, effective settings and the assembly review matched byte for
byte. The two sets of STEP and G-code files differed only in creation times.
The two-thread proof, passage, retention and grip checks reproduced the
recorded measurements. Each passage check used its own run's G-code hashes.
The [original evidence](../model/squirrel_sprig/notes/evidence.json) and
all criteria remain intact. The tested grip still fails and both claims
remain **DENY**.

### Why an unrelated Python edit still rebuilds geometry

**Keep the full Python check.** A deterministic model can discover new
modules at run time. In the [evaluator test](../tests/test_evaluate_model.py),
adding a module changed a box from 3 to 6 mm wide without changing
any previously imported file. Editing a transitive helper changed it to
9 mm at the same file size and modification time. Reopening each STEP
confirmed the width. The last mesh matched a forced rebuild.

In a separate test we omitted a settings file from the declaration.
Changing the file left a stale mesh. Both `--fresh` and the default
without a declaration read the new value. [Declare extra inputs](../execution/README.md#cad-iterations-and-incremental-outputs)
and keep construction fresh when the inputs are unknown.

We timed [disposable copies](#check-which-entry-supplied-the-mesh) at
`513b2a5a` with Python 3.14.11 and CadQuery 2.8.0. Each cell gives
median seconds for three one-thread CLI calls including STEP and STL.
We seeded both workers and alternated unchanged and forced builds.
Queue waits stayed below 1 ms.

| Trial call | Cove (s) | Rail (s) |
| --- | ---: | ---: |
| Warm, unchanged | 0.87 | 0.94 |
| Forced fresh | 9.11 | 6.43 |
| Edit unused Python | 9.50 | 6.01 |
| Repeat after edit | 1.29 | 0.98 |
| Move layout 1 mm | 7.21 | 5.89 |
| Same move, fresh | 8.10 | 6.29 |

Each trial had a deterministic declaration with `"inputs":[]`. Editing
a constant in an unused sibling Python file caused six rebuilds with
both exports reused. All original STLs matched the [plate record](../model/dental_duo/notes/beds.json).
Appending `result = result.translate((1., 0., 0.))` to one entry at a
time changed the mesh in all six cases. Each matched its fresh control.
Corresponding STEP files differed at most in creation time.

Keep independent experiments outside both scanned trees. With the [stand](../model/analysis_phone_stand/phone_stand_v3.execution.json)
and [feet](../model/analysis_phone_stand/phone_stand_v3_feet.execution.json)
declarations, editing a disposable script under `tests/` rebuilt both.
The same edit outside the repository and entry directory kept both
workers warm. Median times over three rounds with other checks running
on separate CPUs were 7.00 versus 1.03 s for the stand and 1.92 versus
1.41 s for the feet. Editing the shared helper changed both meshes.
Every mesh matched its fresh control.

We also tested two ways to reduce hashing work on the feet. Across
30 warm calls each, median times were 0.94 s with the current code,
0.97 s sharing file digests within one identity check and 0.92 s reading
16 KiB chunks. The fastest method varied by round. All 18 unused Python
edits still rebuilt geometry. We kept the current implementation.

## Can Sprig reuse the old decision?

**Keep all 169 inputs and repeat the affected checks.** Matching CAD
cannot establish that a changed verifier applies the same criteria.
The coordinator change made all 13 digital results inconclusive under
the old pin. A missing dependency stopped the plan.
Changing the grip criterion or dropping the paired fixture left all 169
files untouched. The [acceptance command](../product_verification/acceptance.py)
also binds the report to the registration. [Regression tests](../tests/test_product_verification_sprig.py)
cover those changes and a false PASS over failed grip measurements.

The archive holds hashes for the primary G-code, but no raw programs to
compare after the timestamps change. In a scratch copy, changing one fan
command left all 289,640 [deposition rows](../model/squirrel_sprig/paths.py)
byte-identical. The [raw toolpath check](../cad_inspection/sliced.py)
caught it.

On 2027-01-01 the seven fresh commands took 222.35 s at `107098bd`
and 226.10 s at `39189ef9`. Comparing the files and pins added 3.57 s
and saved no computation. The two primary programs and the tail support
probe matched between fresh runs apart from Orca’s timestamp comment.
The STEP files differed only in creation time. Each proof used its own
raw hashes and CAD identities. Meshes, effective settings, assembly HTML
and all proof, passage, retention and grip measurements agreed.

We checked each full report against its own input hashes. All six user
requirements, 13 digital and six physical questions, 45 fixture cases,
47 observations and both sets of denial reasons matched. The
[grip check](../model/squirrel_sprig/notes/handling.md#rejected-placements)
still found 2.61 mm of penetration and ten missed targets. Both claims
remain **DENY**.

### Run assembly and grip together

Once both STEP files exist, the checks can read them independently.
Three alternating pairs at `39189ef9` took a median 85.80 s in sequence
and 39.89 s together on a two-thread budget. The assembly image, HTML,
pose data and grip JSON matched in every pair. One full fresh replay
with this change took **185.01 s**, saving 41.1 s (18%) over the serial
run. These local times exclude setup and acceptance. We used Python
3.14.11, CadQuery 2.8.0 and OrcaSlicer 2.4.2.

In a **disposable worktree**, follow [Repeat the studies](../model/squirrel_sprig/notes/print.md#repeat-the-studies)
with `--fresh --threads 2` on both plates. Using the same `D` and `S`,
replace the assembly and final grip commands with this block immediately
after slicing. Continue to the two-thread proof only if both finish
successfully and the grip matches the recorded failure.

```bash
set -eu
./evaluate_model.py "$D/assembly_guide.py" --fresh --threads 1 --compare all \
  --output-dir "$S/guide" --report "$S/assembly.json" --summary &
assembly=$!
./execute.py --threads 1 "$D/access.py" > "$S/access.json" &
grip=$!
status=0
wait "$assembly" || status=$?
wait "$grip" || status=$?
if ((status)); then exit "$status"; fi
cmp "$S/access.json" "$D/notes/access.json"
```

After the proof, copy `$S/checked/evidence.json` to `$D/notes/evidence.json`
**only in that disposable worktree** so passage and retention check
the new run against its own hashes. Preserve the archives and run
[both acceptance commands](../model/squirrel_sprig/notes/checks.md#repeat-the-decision)
in the clean checkout.

## Independent variant batching

The [dependency-ordering review](reviews/2026-10-04-212902-dependency-ordering-and-key-batches.md)
records the swatch-key consumer's switch to existing `execution.batch` scheduling
and the workflow guidance for quick prerequisite checks, settled source and
independent outputs. The [matched coarse fixture](benchmarks/key_batch.json)
completed three paired trials at the same three-CPU budget: median batch time
45.625 s serially versus 32.277 s in parallel, a 29.3% reduction. All 18 native
solves completed; forces, strains and quality decisions matched exactly. This
does not establish default-resolution or whole-session speedup.

For a fresh comparison, run the existing
`model/filament_swatch_box_study/analyze_cap_i.py` through `./execute.py` with
three threads, diagnostic mesh 0.8 mm and a fresh directory per trial. Compare
`--serial` with the default batch mode, alternate their order and retain complete
batch intervals and numerical results. The retained probe used an enclosing
three-CPU lease, allowed verified mesh reuse in both modes and did not flush OS
caches; its first pair includes warmup. Preserve that scope when comparing its
numbers. Raw numerical files and the local probe remain ignored.

## Reproduction

Run from the repository root after locked environment synchronization:

```sh
.venv/bin/python performance/benchmark.py --final --label final --output performance/benchmarks/final.json
.venv/bin/python performance/policies.py --output /tmp/policies.json
.venv/bin/python performance/kernels.py --output /tmp/kernels.json
.venv/bin/python performance/motion_benchmark.py --output /tmp/motion.json
```

The workflow harness measures the complete subprocess interval, using three runs
per workload. Each final workload has its own empty controlled cache and private
coordinator: first execution is cold initialization; subsequent median is warm.
The OS page cache is not flushed. Original revision `f984a0b` supplies baseline
commands and default four-view behavior. Fixture/tool/core dependency versions
must match before interpreting differences. Do not run heavy tests simultaneously.

To reproduce the original baseline, create a checkout of `f984a0b`, copy the
current `performance/benchmark.py` and `performance/fixtures/` there, synchronize
its original locked environment, and run the harness without `--final`. Optional
solvers and Orca must be available in both environments. Each successful physical
benchmark still performs a fresh native solve; warm runs can reuse verified meshes.

## Final command latency

Final production/harness revision: `e8777d5`; original source revision: `f984a0b`.
Both use CPython 3.12.14, CadQuery 2.7.0, OCP 7.8.1.1.post1, NumPy 2.5.3,
Gmsh 4.15.2 and VTK 9.3.1. The host is WSL2/Linux with 16 logical CPUs and
approximately 8 GiB RAM. Default shared CPU capacity is 8; per-command default
is 4. The policy run admitted 2873 MiB of shared memory. Orca 2.4.2, CalculiX
2.21 and FEBio 4.13.0 were exercised; native IPC was unavailable.

Seconds below include interpreter/CLI, scheduling and result delivery. First-run
values are single observations; warm values are medians of two subsequent runs.
They describe these fixtures, not universal speedups.

| Workflow | Original first | Original warm | Final first | Final warm |
| --- | ---: | ---: | ---: | ---: |
| Small NumPy script, isolated | 0.503 | 0.149 | 0.646 | 0.510 |
| Ordinary CAD script, preinitialized final mode | 4.438 | 2.180 | 2.328 | 0.360 |
| Evaluator, geometry only | 2.291 | 2.231 | 2.435 | 0.480 |
| Default evaluation (original four views; final no views) | 2.982 | 2.866 | 2.482 | 0.462 |
| Two explicit views plus STEP/STL | 2.844 | 2.818 | 2.929 | 0.484 |
| Exports plus slice/support review | 3.278 | 3.261 | 3.674 | 0.553 |
| Four explicit views, exports and slice/support review | 3.822 | 3.907 | 4.127 | 0.530 |
| Fresh CalculiX beam solve | 8.652 | 8.632 | 7.446 | 7.221 |

Declared unchanged geometry gives 0.333 s warm command latency. Import-preinitialized
NumPy alone gives 0.354 s warm latency; this small script does not benefit over
the original bare command. Every beam result is **0.3277944687855075 mm**, including
the fresh baseline and final solves. No numerical tolerance or quality threshold
was relaxed. Warm CAD exports/views/slices reuse identified prior artifacts/evidence;
geometry construction still runs unless the complete-input declaration permits reuse.

Final CAD worker sampled peak RSS is approximately 246–266 MiB; isolated NumPy
workers are approximately 40–43 MiB. These are sampled process RSS, include shared
pages and are not total-system peak memory. Source, lock, fixture, package and
resource provenance is retained in [baseline](benchmarks/baseline_verified.json)
and [final](benchmarks/final.json) summaries. Initial baseline and rejected startup
candidate remain bounded historical evidence alongside them.

## Resource and observability policies

[Policy measurements](benchmarks/policies.json) use ordinary files and the shared
scheduler, with three repetitions for computational experiments and five for tracing.

| Experiment | Comparison | Median seconds |
| --- | --- | ---: |
| Trivial script | Detailed tracing disabled / enabled (summaries in both) | 0.288 / 0.422 |
| Three 2400×2400 matrix products | 1 / 2 / 4 / 8 allocated cores | 4.172 / 2.417 / 1.777 / 1.535 |
| Two independent matrix scripts, 4 cores each | Sequential / concurrently admitted | 3.344 / 2.291 |
| Fresh primary/support slices | 1 core sequential / 4 cores with concurrent lanes | 1.954 / 0.823 |
| Fresh CAD/render/slice pipeline | 2048 MiB CAD budget / measured 512 MiB fixture budget | 1.918 / 1.365 |

Four cores give most of this numerical fixture's benefit; eight cores improve
single-job latency modestly while reducing room for concurrent agents. Keep the
portable 50% default and allow explicit workload budgets. These historical
measurements used a 2048 MiB CAD default. Subsequent smaller-budget trials and
unreserved admission comparisons are retained in the
[archive reflection and memory-policy review](reviews/2026-10-04-152419-archive-reflection-and-memory-policy.md).
Those RAM controls and their fixtures have since been removed; current admission
uses CPU threads and job slots only. The timings describe the historical policy.
[The retained Perfetto timeline](traces/pipeline.perfetto.json) contains **0.524 s**
of actual render/primary-slice overlap. [The cold complete OTLP snapshot](traces/complete.otlp.jsonl)
preserves hierarchical command, worker and native stages across processes.

Detailed tracing costs about 0.134 s on a trivial script, largely SDK/import
startup. This is a material relative overhead for tiny isolated work and a small
absolute cost for engineering operations; it is not hidden as a speedup.
`ENGINEERING_TRACE=0` retains compact records while disabling detailed spans.
Cold native initialization and large exact CAD/solver computations remain
bottlenecks; result reuse cannot help changed inputs. Conservative repository-wide
Python identity also invalidates declared geometry after unrelated source edits.

## Qualified kernels and rejected approaches

The original quadratic-surface traction quadrature is batched, not approximated:
2000-face median 0.324 s to 0.0166 s. Prepared Tet4 reference inverses reduce
1000-frame strain extraction from 0.102 s to 0.0617 s. Conservative motion bounds
skip strictly separated booleans; exact distances and possible intersections
remain exact. G-code input streams instead of loading the entire file.

Existing VTK mapping outperformed the investigated SciPy spatial index (0.0184 s
versus 0.0229 s), so no competing index or SciPy dependency remains. Global
dependency-bytecode bypass increased startup costs; fresh editable-source loaders
retain locked dependency bytecode instead. Gmsh remains isolated despite passing
a narrow forkserver experiment. No measured kernel justifies Numba, Cython, Rust
or another worker framework.

## Verification scope

Final frozen-source regression: **145 passed, 3 skipped in 237.30 s**. Qualification
runs on Linux/WSL2 with CPython 3.12, CadQuery/Open Cascade, Gmsh,
OrcaSlicer, CalculiX and FEBio. Optional native IPC/PolyFEM execution is unavailable;
its orchestration, field extraction, quality and recovery guards are tested with
retained fixtures and automated coverage. Linux affinity/parent-death behavior
has not been qualified on other operating systems. This is process isolation,
not a security sandbox.
Additional isolated and preinitialized SIGSEGV smoke runs both returned 139 and
subsequent execution recovered successfully; [verification evidence](benchmarks/verification.json)
records these outcomes. Locked environment checks required no changes, and the
focused execution skill passed its schema validator.

History analysis requires no rerun:

```sh
.venv/bin/python -m execution.history --last 200 --stats
.venv/bin/python -m execution.history --compare RUN_A RUN_B
.venv/bin/python -m execution.history --run RUN_ID --perfetto /tmp/timeline.json
.venv/bin/python -m execution.history --incomplete
```

Inspect history during dedicated performance/recovery work, not routinely during
model iterations. Raw records retain 500 runs/14 days, with per-file/sample/cache
bounds documented in the execution reference. No tool creates Git commits.


The [archive token-rate and request-timing supplement](reviews/2026-10-04-165521-archive-token-speed-and-request-timing.md)
adds the retained sample's median 20.78 output tokens/second (including reasoning)
and separates client-observed response time from unavailable backend inference
time. It reuses the prior snapshot rather than benchmarking current service speed.

The [quiet swatch prototype reflection](reviews/2026-10-06-001521-quiet-swatch-prototypes-and-token-speed.md)
adds reviewed Q1/Q1F effort, a Q1F sample median of 32.71 output tokens/second,
computational-stage evidence and the duplicate-sweep lesson. It also qualifies
Codex 0.160.1 and documents checked patch-version compatibility in the analyzer.
The [object effort record](../model/filament_swatch_box_study/notes/agent_effort.md)
preserves the historical and new selections separately.

<a id="targeted-admission-studies"></a>

## Historical memory-policy studies

Performance reviews retain measurements of the former RAM admission policy.
Shared execution now admits by CPU threads and job slots only. RAM reservation,
per-job limits, pressure watchdogs and their benchmark fixtures have been removed.
RSS remains a passive measurement for requested investigations. The
[removal review](reviews/2026-10-04-163751-shared-memory-controls-removed.md) records the decision and qualification.

The earlier [admission/idle-retirement study](reviews/2026-10-03-224500-cad-admission-and-idle-retirement.md)
retains the original two-budget comparison and source/revision identity.
Its old reproduction link lands here because the RAM-budget controls and
benchmark route were subsequently removed. Consult the historical revision for
that interface; do not apply its reservation recommendation to current commands.
