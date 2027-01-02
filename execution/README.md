# Shared engineering execution

The filesystem is the script interface. `execute.py SCRIPT [ARGS...]` preserves
script stdout/stderr and exit codes. `evaluate_model.py` remains the CAD interface.
Both use the same execution, scheduling and trace facilities. No HTTP service,
cloud collector, serialized user functions or arbitrary-script output cache.

## Choose an operation

For ordinary use, start with the operation below. Detailed identity, scheduling
and trace contracts follow the command guidance; they remain binding when those
features are used.

| Need | Read |
| --- | --- |
| Decide between rough designs | [Try to disprove a design](#try-to-disprove-a-design) before detailed CAD |
| Run an experiment/check script | [Running scripts](#running-scripts): options, budgets and exit behavior |
| Build, view, export or smoke-slice CAD | [CAD evaluation and exports](#cad-evaluation-and-exports): selection, placement, STEP, local meshes and JSON status |
| Reuse deterministic geometry or artifacts | [CAD iterations](#cad-iterations-and-incremental-outputs): complete inputs, fresh/reused distinction |
| Batch work or recover interruptions | [Scheduling and recovery](#concurrent-agents-scheduling-and-recovery) |
| Understand publication/isolation guarantees | [Architecture contract](#architecture-contract-version-1) |
| Investigate execution cost | [Evidence](#performance-evidence) and [local data schema](#analysis-and-local-data-schema) |

## Try to disprove a design

What would make you choose differently? Check the action that matters,
including the approach and release. Pick an input that distinguishes two
explanations. A dimensioned spacer needs no experiment. For a moving
part, put the following in the rough model or use it alone without CAD.
Run `./evaluate_model.py path/to/rough.py --summary` from the root.

```python
from execution.experiment import Experiment, Limit, Span

def forces(spring, *, travel, drag):
    load = spring['preload'] + .4*travel
    return {'return': load - drag, 'push': load + drag}

experiment = Experiment(
    question='Will the plunger reset without making it too hard to push?',
    mode='calculation', action='press and release',
    assumptions='Slow motion, 0.4 N/mm spring, constant drag in N, travel in mm.',
    design={'preload': (1, 1.5, 2)}, vary={'travel': Span(0, 5), 'drag': (.4, 1.2)},
    nominal={'travel': 0, 'drag': .4}, measure=forces,
    limits={'return': Limit('N', minimum=.1, parts=('plunger', 'guide')),
            'push': Limit('N', maximum=5)},
    objective='return', confirm=({'travel': .35, 'drag': 1.2},))
```

Read `decision` and the nearest measured contrast. Use `reproduce` to
compare all alternatives at the failure. Run `countercheck` when a closer
look could change the choice. This probes an untested condition near
a transition or a limiting point. If it fails, keep that setting in
`controls` and rerun before choosing. A negative margin
misses the limit. The objective maximises the worst sampled margin of
one named quantity while keeping every limit. Check what changed on a
separate condition. Keep a working alternative if the gain isn't useful.
An unresolved choice can still be worth showing. Keep the decisive
inputs in a regression test and give the smallest remaining physical
trial. [Product verification](../product_verification/README.md) still
owns acceptance.

Use tuples for choices, `Span` for closed intervals and
`feasible=lambda **inputs: ...` for dependencies. Start with a small
grid. `refine` subdivides observed transitions on both sides and tries
restoring individual inputs to nominal. `extra` with `seed` adds random
conditions. No samples between matching outcomes are guaranteed.
`build(**design)` can return a CAD part or solver input. Reuse it
without mutation across settings. `measure` can also read a measurement
table. Supply data files via `--dependency`. For purely discrete
variation, `confirm` sets aside non-nominal combinations before the sweep.
For intervals, reserve new points outside the grid and refinement.
Return `None` for a missing
quantity and raise `product_verification.CalculationInconclusive` for a
recognised invalid solve. Let bugs propagate. Test a known good and a
deliberately bad setting with `Control(source, expected_status, design, at)`
in `controls`. Import `Status` from `product_verification`. Use e.g.
`criterion='return'` on a negative control to require that particular
failure. In-range controls challenge every alternative. A simulation
needs a working control for a proposal. If controls disagree, restrict
the conclusion and test the representation. Counts describe the raw
measurements even when the inference is inconclusive.

For a visual choice, [look before reading the explanation](../cad_inspection/README.md#compare-before-detailing).
Add `--report .execution/rough.json` to retain the full samples. Match
`decision.run_id` to `uv run --locked python -m execution.history --model path/to/rough.py`.
History shows source and input identities, counts and hashes. Match a
probe hash to the preceding counterexample or proposed next setting.
Use your explicit report for values. With [deterministic reuse](#cad-iterations-and-incremental-outputs)
the same worker can retain the last complete measurement. Use `--fresh`
for an independent rerun. The image hash identifies generated bytes.
It cannot say who opened them, what they learned or why a design changed.
See [a change of size and a change of method](../examples/experiments/README.md)
for two replays. A trial or a saved report cannot replace a family's checks.

## Running scripts

```sh
./execute.py model/object/experiment.py argument
./execute.py --cwd model/object model/object/experiment.py
./execute.py --strategy preinitialized --preload cad model/object/check.py
./execute.py --profile cpu model/object/experiment.py
./execute.py --profile allocations model/object/experiment.py
./execute.py --isolated model/object/experiment.py
```

Options precede the script; following tokens are its arguments. Isolated execution
is default. Preinitialized execution is opt-in: import timing/state of the common
scientific/CadQuery dependency set differs from a pristine interpreter. Every
user script still gets a fresh child. Both preload labels use the same qualified
import-only host (scientific dependencies are included by CadQuery). Gmsh and
solvers are never initialized in that host. The host is imported with one native
thread; jobs apply their explicit `--threads` budget. Ordinary jobs default to
50% of shared CPU capacity. CPU requests exceeding capacity fail before execution.
Admission uses CPU threads and job slots. RSS is sampled for performance records;
it does not reserve capacity or stop jobs. There are no shared RAM budgets,
memory-limit options or memory-pressure watchdogs. Process isolation is not a sandbox.

Ordinary scripts, CAD evaluation, slicing, native analyses, diagnostics and
recovery run **without automatic computation deadlines**. Do not invent a cap
from expected duration or add one as a precaution; follow the
[repository deadline rule](../AGENTS.md#shared-engineering-execution).
Optional timeout arguments implement explicit user-requested deadlines.
Native compatibility probes, tool discovery and benchmark computation also have
no agent-selected runtime ceilings.

At the user's request, coordinator connections allow **60 seconds per handshake**,
replacement allows **30 seconds** for the old socket to disappear, and new
coordinator startup allows **120 seconds** of retries while the process lives.
If it exits before dispatch (for example a cloud sandbox denies socket binding),
use the existing isolated fallback immediately. Check `.execution/coordinator.log`
for the startup error. These are generous service
connection allowances, not measured computation limits. After dispatch, the
connection waits without a timeout. Idle retirement and post-termination cleanup
waits retain their separate lifecycle roles.

`--isolated` bypasses the coordinator for compatibility diagnosis, using the same
traced lifecycle. Coordinator startup failure also falls back *before dispatch*;
an ambiguous dispatched job is never automatically replayed. Exit codes preserve
script behavior; timeout is 124, interruption is 130, signals map to 128+signal.
File descriptors carry actual input/output streams; output isn't stored in traces.
Profiling artifacts remain local. Environment values and arguments aren't logged.

`ENGINEERING_CPUS` and `ENGINEERING_JOBS` configure coordinator CPU capacity and
job-count limit. `ENGINEERING_TRACE=0` disables detailed spans for overhead
measurement; compact run summaries remain. `ENGINEERING_DATA` selects local
performance storage. No normal engineering task needs to inspect these records.

When investigating queue waits, inspect CPU/job blocking and initialization.
Historical memory-policy measurements remain in the performance reviews;
RAM reservation and limit controls have been removed.
For sequential scripts on the current single-thread CalculiX/Gmsh route, use
`--threads 1`; requesting four threads reserves four cores even while that
native worker uses one. Parallel batches and other backends need their own
budgets. If the user explicitly requests a deadline, an outer command limit
includes admission wait and all sequential study levels; an optional native
limit applies to one isolated worker. Neither is enabled by default.

## CAD evaluation and exports

`./evaluate_model.py --help` is the option/default reference. Run from the
repository root. The model directory becomes the worker's working/import directory;
`__file__` and ordinary sibling imports are supplied. Explicit `result` selects
output; otherwise all `show_object()` outputs are combined. Keep display-only
hands, contents, supports and operating poses in inspection-only entry points,
reusing component builders without exporting/slicing those reference objects.

Native `cq.Assembly` results retain established compound selection/export
semantics. [Assembly geometry snapshots](../assembly_geometry/README.md) expose
`configuration.assembly()` for this boundary; inspect named component shapes and
run geometric questions upstream, before compound selection removes identities.

No views is the default. Select only views that answer a distinct question;
`--views none` suffices for geometry checks. Save intermediate views under
`renders/scratch/`, useful final views under `renders/print/` or `renders/assembled/`.
Exterior views normally omit hidden lines; sections/hidden lines answer specific
internal questions. Remove disposable scratch output before staging. Reuse saved
images instead of rebuilding just to open them. A saved path is not visual evidence:
inspect a successful image when a visual question requires it.

Use [`--review`](../cad_inspection/README.md#review-in-chat) for a portable 3D
review and a same-scale shaded PNG when EGL is available. Use the current
`review.path` and `review_image.path`. Inspect any `review.warning` if the PNG is
unavailable. The HTML template is an automatic input. Both files follow the
same publication rules as ordinary views.

For arbitrary cameras, close-ups, sections and annotated repeated views, use
[CAD inspections](../cad_inspection/README.md). Object-owned `inspections` maps
names to lazy factories. `--list-inspections` lists names without calling them;
`--inspect NAME` repeats or accepts `all`. `--view-spec FILE.json` adds quick
recipes against `result` (select with `--inspect`). Native assembly names remain
available before compound selection. Independent inspection statuses, resolved
settings and image reuse are reported with SVG/PNG files and multi-view sheets.
These use existing admission, caching and staged source-guarded publication;
destination ownership covers the source's inspection directory. Display operations
do not alter print exports.
Managed export/view/report paths must be disjoint from the source and declared
file/directory inputs, including view-spec files. Dynamic inspection paths are
checked together before publication; a collision preserves all input files.

Slice profile overrides must supply printer, process and filament together.
With none supplied, the JSON `slice.setup_selection` labels the reference profiles
as diagnostic and identifies the default centering policy. Neither establishes
an agreed production setup or printed performance. Direct Python `review()` calls
require all three profiles and an explicit `placement`. Use `--slice-bed`
(Python `bed=`) to match the actual plate. Check `slice.temperatures` in the
summary for the selected table and Q2C start command.
[Orca bed selection](../.agents/skills/orca-slicer-printability/SKILL.md#which-bed-temperature)

`--output-dir` resolves relative to the model directory (use `renders/assembled`,
not `model/<object>/renders/assembled`, or supply an absolute path). Camera Z is
upright in side/isometric views and Y in top/bottom views; successful views report
camera directions. Camera orientation changes the image, not print placement.
Older pre-correction images may look tilted; do not infer placement from screen-up.

Publish the parametric source and print-ready **STEP**. Use
[`--review`](../cad_inspection/README.md#review-in-chat) for preview.
Keep the supplied units and placement. Use `_assembled.step` for an
additional inspection pose. Keep references out of the print layout.

| Command option | Result for `part.py` |
| --- | --- |
| `--export` | `part.step` beside the source |
| `--mesh` | STEP plus `.execution/part.stl` and `.execution/part.mesh.json` for local checks |
| `--slice` | Same files, Orca review of that STL and automatic-support probe |
| `--slice-existing FILE` | Review a supplied STL or an existing 3MF directly, without rebuilding CAD |

Both exports use the same selected shape in the same orientation. The
diagnostic mesh uses **0.003 mm absolute linear deflection, 0.5 rad angular
deflection, relative=False**. For custom layouts use
`diagnostic_mesh(shape, step, __file__)` from [the evaluator](../evaluate_model.py)
after exporting and validating that STEP. This records the exporter hash
and tool versions with the local mesh. Keep sample meshes local too. STL files
and `.execution/` are ignored. A local mesh is bound to the exact STEP and
mesh hashes. After a STEP-only change, request a fresh matching mesh before
[running exchange checks](../cad_inspection/README.md#check-an-exported-bed).

For a new slice retain the entry source and dependency revision, source and
export SHA-256 values, versions, tessellation settings, `slice.input_sha256`,
placement, effective profiles and review outcome. The evaluator reports the
export hashes even on cache hits. With `--slice-keep-run`, a CAD slice also
keeps `cad.json` alongside the exact Orca input and settings snapshots.
Review evidence for private paths before publication.

A successful slice describes **the mesh Orca actually received**. Orca's GUI
STEP importer can produce different triangles even at the same deflections.
For an import warning, identify the exact file, version, settings and stage.
If possible, inspect the saved model project before repair. Count edges by
vertex index in each mesh. Merging coincident points hid the
[split seam](../model/pixel_11_pro_xl_case/notes/import.md). The same
[`meshes()`](../model/pixel_11_pro_xl_case/check_import.py) check caught
[354 unpaired edges on R8](../model/tpu_coil_cord/notes/r8_retained.md#orca-import-comparison).
Keep the STEP. For a known exception, explain the affected importer and
link the verified archived input beside that STEP. Check scale, grouping
and placement. A later printer rejection is
a separate question.

For valid evaluation requests, stdout is one JSON report. Inspect geometry validity,
errors and each requested export/view/slice status: a failed render can coexist
with successful exports and slice. Paths indicate successful outputs only when
the corresponding `ok` is true. Exit **1** means an evaluation/report/slice failure;
**2** means a completed slice needs review (`slice.review_required`, notices or
support probe); **0** reports no automated review condition. Invalid arguments
may produce no JSON. Build and slice times are separate. Trusted model-written
side effects are not rolled back.

Retain native evidence when useful, without rebuilding it into a second schema:

```sh
./evaluate_model.py model/object/object.py --views none --slice \
  --report .execution/final_review.json --summary
```

`--report` resolves from the command's working directory, creates parents and
atomically replaces an existing report under output ownership/input guards.
`--summary` alone prints compact stage status, inspection checks, errors,
notices, the support probe and [primary plate estimates](../.agents/skills/orca-slicer-printability/SKILL.md#read-the-result)
without saving a report. `slice.plate_estimates` uses Orca footer comments
for `filament_g` and `normal_time`. The latter usually overestimates this
owner's Q2C run times substantially. Unknown fields stay null. The duration
in `timings_seconds.slice` measures running the tool. Combine both flags for
a short response with a path to the full settings, inputs and diagnostics.
Report-write failure is a separate error with exit 1 and preserves completed
stage statuses. Saving is optional and is not a new dependency declaration.
Retain valid historical reports and record revision/input identity when needed.
In tool orchestration, parse the returned JSON in the evaluation call, summarize
needed statuses/paths, and open only a successful view with an image viewer;
inspect full diagnostics for a failure or unresolved question. No required outer
tool wrapper or second manually assembled report is needed.

For profile options, placement and support-probe interpretation, read the
[Orca skill](../.agents/skills/orca-slicer-printability/SKILL.md#run-the-review).
Use compatible agreed profiles; `--slice-placement preserve` retains an intentional
layout. Record different GUI arrangement/compound splitting: only actual CLI
placement is covered. Manufacturing review is owned by
[print planning](../.agents/skills/cadquery-3d-design/references/print-planning.md),
not inferred from evaluator validity.

### Recover an earlier slice input

The [last paired tree](https://github.com/arthow4n/vibe-modelling-3d/tree/65969f9f7aa9ecfcf3f6eff5bab9758cd2644275/model)
keeps the original source, layouts and mesh bytes. Earlier notes and print
receipts may name a sibling STL or a historical exporter. Those names refer
to the recorded revision. A fresh export can change byte order even when
the triangles agree. Never substitute a STEP remesh for a recorded slice.

The [reader](print_mesh.py) can use the paired Git blob directly when the
STEP is byte-identical. For old tools that open a sibling STL, restore only
the inputs needed, then use the exact setup in the object's print record.
For example, from a clone with the paired revision available, run

```sh
uv run --locked python -m execution.print_mesh model/pixel_grip/grip_trial.step
```

This prints the STEP and mesh SHA-256 values and a permanent GitHub link.
Compare them with [the receipt](../model/pixel_grip/beds.json), then use
[the original slice and path commands](../model/pixel_grip/paths.md#reproduce-from-the-root).
Multiple STEP paths or the archived `.step.gz` study layouts are accepted.
The command refuses changed STEP bytes and never overwrites a different
local mesh. If a shallow clone lacks the paired tree, fetch that revision
with `git fetch origin 65969f9f7aa9ecfcf3f6eff5bab9758cd2644275`.
For a superseded layout or source use its specific historical revision
instead. Keep any recorded version and meshing settings with the original
receipt. Where old settings are missing, treat them as unknown.

Recovery confirms the original bytes. It cannot certify the old geometry.
For example, the [first coil](../model/tpu_coil_cord/notes/r1_baseline.md)
fails a fresh STEP validity check, and the [old wheel cover](../model/dental_travel_case/notes/matte_rotary.md#verification-and-remaining-limits)
reopens as an open shell. Preserve these as evidence. For an actual print
follow the current object record and any importer warning.

## CAD iterations and incremental outputs

```sh
./evaluate_model.py model/object/object.py
./evaluate_model.py model/object/object.py --views isometric,front
./evaluate_model.py model/object/object.py --export --slice
./evaluate_model.py model/object/object.py --fresh
```

No views, exports or slices are produced by default. Ordinary evaluations use a
fresh child of the import-only CAD host; user modules and globals aren't shared.
`--isolated` selects the conventional process. Explicit views, errors, native
reports and exit codes remain compatible. Each report separates dependency load,
construction, selection, validation, export format and individual view durations.

When comparing several edits to the same part, [build the unchanged
shape once](../cad_inspection/README.md#compare-edits-to-one-solid).
`--inspect all --fresh` runs the edited parts and their checks together.
Use the normal production entry point for the final STEP and mesh.

Validated actual BREP content (excluding export triangulations), implementation,
runtime and export/render settings identify controlled artifacts automatically,
even when construction must run freshly. Dynamic model inputs therefore change
artifact identities; required model side effects still execute. Complete slice
reviews also reuse automatically by input/profile bytes, placement and tool identity.
`--fresh` forces new construction, exports, renders and slices.

Save the full report on the first run. Reopen it for the same question about
those exact inputs. Use `--slice-keep-run` when you need the actual paths,
logs or [exchange check](../cad_inspection/README.md#check-an-exported-bed).
It always runs Orca again and bypasses the ordinary slice cache for both reads
and writes. Keep the matching STEP, mesh, settings and retained directory
together. Recheck the hashes before using that evidence. If the deployment
behind a launcher might have changed, use `--fresh` and verify the version
directly. The launcher's cached version string can outlive that change.

Use `--reuse` only when construction is deterministic and all inputs are
known. Add `--dependency PATH` for each extra input. The [coordinator](coordinator.py)
combines the resolved entry path with the [input digest](identity.py) in
`reuse.identity`. Two scripts can share every dependency and even have
identical bytes. Each needs its own build. Check `reuse.geometry` for a
construction hit and each export's `reused` and `sha256` for the actual file.

**Rebuild suspect older exports.** Repeat the original output options with
`--fresh`, for example `./evaluate_model.py model/object/object.py --mesh --fresh`.
In a
[five-entry test](../performance/README.md#check-which-entry-supplied-the-mesh),
the old worker reported Rail's source hash but returned Cove's mesh.
Repeat any downstream checks that used the wrong shape.

For deterministic models, declare complete inputs once beside the source.

```json
{"schema_version":1,"deterministic":true,"inputs":["settings.json"]}
```

Name it `object.execution.json` for `object.py`. Paths are relative to the source.
The declaration's resolved path and bytes enter the identity alongside
every file in declared directories. Entries can share settings. Subsequent
ordinary calls automatically reuse compatible geometry for that entry.

The evaluator trusts the declaration. List every external or non-Python input.
An omitted file can silently leave a stale shape. Keep construction fresh for
unknown or dynamic inputs, clocks, randomness and required side effects.
Two bounded idle workers can retain geometry. They recycle after
100 jobs, 60 seconds idle or input/environment changes. Unchanged geometry and
validated artifacts carry explicit reuse flags and content identities. Outputs
are staged and published atomically only after current-input checks under
exclusive destination ownership; an old revision cannot replace newer exports.
Saved reports also acquire destination ownership and recheck source identity
after slicing, preserving a newer report when source changes during review.
Cached artifact bytes are digest-verified, so tampered outputs are restored from
valid artifacts, never claimed as verified in place. Cache size/count is bounded.

## Concurrent agents, scheduling and recovery

Use the shared defaults for ordinary work. A configuration change such as
a different `ENGINEERING_DATA` directory needs a new worker. Automatic
replacement waits for accepted work, including queued jobs and leases, to
finish before stopping the old worker. Compatible requests can still join.
The socket replacement allowance starts after the stop request. An explicit
stop or a disconnected client still cancels work.

For intentional isolation, such as a test that kills its worker, set a unique
`ENGINEERING_INSTANCE` before connecting. Each instance has its own admission
accounting. Keep the aggregate within the same machine's resources.

The default shared CPU capacity is **50%** of affinity/cgroup available cores.
`ENGINEERING_CPUS=75%` or `ENGINEERING_CPUS=8` changes it; `--threads 50%` (the
command default) allocates half that shared capacity. Integer thread counts are
also accepted. Admission gives simultaneous jobs disjoint CPU sets on Linux.
OCCT and BLAS receive the thread count; external native processes inherit CPU
binding through `taskset`, so libraries ignoring OMP limits still stay within
allocated cores. CPU threads and a default maximum four jobs bound admission;
actual memory use is recorded diagnostically. Import-only preload remains single
threaded for safe forking.

Independent scripts can use `execution.batch.ScriptTask` and `execution.batch.run`:

```python
from execution.batch import ScriptTask, run
answers = run([
    ScriptTask('mesh_a', 'model/object/check_a.py'),
    ScriptTask('mesh_b', 'model/object/check_b.py'),
    ScriptTask('compare', 'model/object/compare.py', depends_on=('mesh_a', 'mesh_b')),
])
```

Scripts stay ordinary files. Dependencies wait for successful upstream work;
failed prerequisites produce `dependency_failed`. Declare output paths when
jobs share destinations. Nested batches divide their parent's admitted CPU set
and launch isolated children inside that lease; they do not recursively acquire
capacity or deadlock. Conditional numerical refinements retain QuestionStudy's
existing sequential acceptance/stopping rules.

Concurrent coding agents use the same private coordinator without administration.
Managed CAD destinations have cross-process ownership locks and staged publication;
identical declared geometry/artifact jobs serialize around the identity and reuse
completed work. Arbitrary scripts keep responsibility for their own side effects.

### Dependency and capacity planning

Run the available checks that can reject a candidate before its longer dependent
studies. A quick check queued behind resource-heavy work delays the design
decision even when the computations overlap. When a check becomes ready during
independent work, leave room in the declared CPU/job plan for it if that advances
the decision; this is caller planning, not a scheduler priority or reserved lane.

Batch independent variants or physical questions after their shared prerequisites
pass. Give each task distinct outputs and a budget suited to the operation. Use
the existing batch API for scripts and concurrent tool calls for independent CAD
entry points. A one-thread native solver need not occupy half the shared CPU
capacity merely because that is the command default. Measure representative
work before changing a workload's budget; do not assume every solver is single
threaded. Compare complete batch elapsed time at equal total capacity and
preserve numerical results and quality checks.

With **one verified mesh and two free CPUs**, give Orca two threads.
When the profile explicitly specifies the support settings, the evaluator
can run the support probe alongside the primary slice. For the Cove trial,
set `mesh` to its exact STL and `report` to a new local JSON path.

```sh
profiles=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
./evaluate_model.py --slice-existing "${mesh:?Set mesh first}" --threads 2 --summary \
  --slice-printer "$profiles/qidi-q2c-0.4-nozzle.json" \
  --slice-filament "$profiles/generic-petg-qidi-q2c-0.4.json" \
  --slice-process model/dental_duo/notes/process_2mm_brim.json \
  --slice-placement center --slice-bed 'High Temp Plate' --report "${report:?Set report first}"
```

Across three pairs of fresh reviews on that mesh, median time fell from
9.39 seconds with one thread to 4.75 with two. For new CAD exchange
evidence use the source with `--slice --slice-keep-run`.

With **two independent layouts** on the same budget, give each one
thread and separate outputs. The
[five-bed replay](../performance/README.md#five-dental-beds) runs each
exchange check in a fresh child with CAD imports preloaded. Both groups
must finish successfully before the final path audit.

Do not batch a correction with the check that decides it, or speculate past a
study's adaptive stopping rule. Finish Python edits before CAD launch under the
[input identity contract](#architecture-contract-version-1); review existing
evidence or write non-Python documentation while jobs run. Final exports and
slice reviews wait for settled geometry, except when an earlier targeted slice
answers a manufacturing question needed to settle it.

A watchdog stops orphan process groups and observed detached descendants after
abrupt coordinator death. On Linux, kernel parent-death signals additionally stop
native jobs that hold the Python GIL; the preload host is created by the long-lived
coordinator main thread. Owned external tools use an exec shim with the same
parent-birth guard. The next command starts a replacement, which also reaps
repository-tagged arbitrary subprocesses whose
recorded supervisor PID/birth identity has died, including detached children.
Digest-verified artifact caches survive; in-memory geometry is reconstructed. Durable `jobs/`
metadata records queued/running/terminal states without argument or environment
values. `python -m execution.history --incomplete` lists recoverable work. A queued
or running record whose owner died is evidence of interruption, not completion.
`execute.py --restart RUN_ID SCRIPT [ARGS...]` explicitly restarts matching
script inputs; it does not pretend to resume a partially executed Python function.
Never automatically replay unknown side effects. Physical-analysis saved-field
recovery and identity-checked mesh/evidence reuse remain the checkpoint APIs;
an incomplete native solve cannot become successful evidence through recovery.

Slicing uses immutable input/profile snapshots. Binary/deployment/configuration
identities cache version discovery and completed reviews automatically. Primary slices
already using the required auto-support policy serve as their own probe. Explicit
independent probe settings can run alongside the primary, with separate logs and
verified effective settings; failures preserve the primary evidence and request
review. For explicit renders plus slicing, slicing starts at STL completion while
CAD rendering continues. Traces show the actual overlap rather than summed work.

## Architecture contract (version 1)

Requests are bounded JSON messages over a private local Unix socket, with a
unique run ID, strategy, absolute source/cwd, argument list, input identity,
resource budget, deadline and trace context. Output streams travel separately
from concise result metadata. The coordinator starts on demand, admits independent
jobs against CPU threads/job slots and idles out. RSS sampling is diagnostic.
Native work runs in owned process groups. Disconnect, deadline and cancellation
terminate owned descendants; ambiguous dispatch is never retried automatically.
The fallback starts a conventional isolated process using the same lifecycle.

Three strategies share this interface: isolated (ordinary scripts), preinitialized
(fresh child of a compatibility-tested preload host), persistent (repository CAD
operations retaining immutable geometry under an explicit closed-input contract).
No arbitrary script executes repeatedly in a shared mutable interpreter.
Source/dependency/environment changes invalidate compatible infrastructure.
Worker recycling bounds idle-worker count, jobs and lifetime. The coordinator idle
timeout starts after the last request completes and does not expire while handlers
are queued. A long active job does not consume the subsequent idle allowance.

Geometry reuse requires a closed-input declaration because trusted model scripts may read arbitrary
files, clocks or environment and write side effects. The `--reuse` flag declares
determinism and repeated `--dependency` options add inputs. See
[how to declare inputs](#cad-iterations-and-incremental-outputs).
All repository Python sources (excluding virtual environments/generated caches), adjacent Python modules, declared inputs, lockfile,
worker implementation and process environment are content-identified. Unknown
inputs require fresh execution. Validation results carry their originating identity;
reused stages are explicitly marked, never represented as fresh computation.
Lifecycle/trace bookkeeping is excluded from model-input identity, including
`CODEX_TOOL_CALL_ID`, which changes between coding-agent tool calls. Ordinary
model environment inputs remain identified; do not use bookkeeping IDs as
deterministic geometry inputs.
Managed outputs are staged, identity-checked and atomically published with destination
ownership. Model-written side effects are outside that transaction.

The same contract applies to deterministic inspection entry points with reference
contents, not only printable outputs. Declare their complete inputs too when
they have no required side effects; choosing a different render destination
does not require constructing the same inspection geometry again.

Keep Python files in the repository and under the entry script's directory
stable during CAD work. Even editing an unrelated script while CAD is queued
or running can invalidate publication. Keep [independent scratch scripts](../performance/README.md#why-an-unrelated-python-edit-still-rebuilds-geometry)
outside both the repository and the entry directory. Give each external
study its own folder so a shared temporary directory does not bring other
studies into the scan. Declare any external files the model actually reads.
If inputs changed, rerun the affected request once they are stable.
Content-verified exports and images can still be reused.

Resource leases cover external tasks and script budgets; nested operations inherit
and divide their parent's budget rather than creating uncontrolled parallelism.
Solver-specific thread/evidence settings remain explicit. Independent tasks may
use the common scheduler; dependent study levels retain their stopping rules.

## Performance evidence

Automatic lightweight records live under ignored `.execution/`: compact run
summaries, OTLP JSONL traces, resource samples and optional profiles. Version 1
uses the OpenTelemetry SDK and protobuf OTLP trace encoder, serialized as standard
JSON messages, one ExportTraceServiceRequest per line. Trace context propagates
through the shared process environment. No environment values or script output
are stored in traces; arguments are fingerprinted. Per-run files avoid concurrent
append corruption. Retention is bounded by age and count. Committed
`performance/benchmarks/` contains reproducible bounded benchmark history, not
unrestricted raw diagnostics. Tracing is best effort and cannot fail a calculation.

See [performance evidence](../performance/README.md) for measured policies and
limitations; `performance/IMPLEMENTATION.md` records implementation milestones.

## Analysis and local data schema

```sh
.venv/bin/python -m execution.history --last 30
.venv/bin/python -m execution.history --last 200 --stats
.venv/bin/python -m execution.history --compare RUN_A RUN_B
.venv/bin/python -m execution.history --incomplete
.venv/bin/python -m execution.history --run RUN_ID --perfetto /tmp/timeline.json
```

Load the timeline in Perfetto's trace viewer when investigating overlap. These
commands inspect retained evidence and never rerun calculations. Compare identity,
status, cold/warm strategy and tool/environment context before interpreting latency.
Native computation can dominate cProfile's calling function; external sampling
such as py-spy or solver facilities is an optional targeted investigation, not a
normal-run dependency.
`lifecycle.wait` attaches its sampled summary as `execution_resources` to
`TimeoutExpired`. Physical-analysis native results preserve it in provenance;
the exception and failed status remain unchanged. Missing samples stay null.

| Local directory | Version 1 representation |
| --- | --- |
| `runs/` | One atomic JSON summary per run: identity, source and repository-Python hashes, lock hash, strategy, status, actual wall/observer CPU and RSS, worker/resource fields where observed. |
| `traces/` | OTLP ExportTraceServiceRequest JSONL with hex trace/span IDs, actual timestamps, parent IDs, PID/thread identity and operation attributes. |
| `resources/` | Schema 1 columns plus bounded samples: Unix nanoseconds, sampled process-tree RSS and live-tree CPU seconds. Short-lived processes can be missed; CPU is a sampled lower bound, not an exact integral. Summed RSS includes shared pages; unavailable samples stay null. |
| `profiles/` | Optional cProfile pstats or tracemalloc snapshots. Python allocation profiling does not measure native allocations. |
| `jobs/` | Durable request hashes and owner birth identity, queued/running/terminal status; unknown side effects are never replayed. |
| `cache/` | Digest-verified controlled bytes and their complete identity, independent of execution reuse. |

Repository output locks and staging stay under `.execution/` independently of
`ENGINEERING_DATA`, so trace-storage failure cannot corrupt computation or split
concurrent-agent output ownership. Optional cache writes fail safely.

Normal summaries/raw groups retain 500 runs for 14 days, protecting files younger
than one hour from concurrent cleanup; abandoned groups also expire. A trace file
is capped at 4 MiB with a `.truncated` marker. Resource sampling is capped at 2000
samples per script. Controlled caches keep at most 200 entries/256 MiB per
namespace; coordinator logs rotate at 2 MiB. Raw data stays Git-ignored. Deliberately
commit only bounded summaries, small representative trace snapshots and benchmark
history; tools never commit evidence automatically. No arguments, environment
values, script output or exception messages are stored in normal trace evidence.

On busy hosts a process-tree scan can cost a large fraction of a CPU core.
The worker wait loop checks cancellation and deadlines at every poll. When a
scan is expensive it spaces diagnostic samples by up to 100 ms of requested
delay, rounded to the next poll. Short peaks and brief children can go
unobserved. Termination still checks the current tree separately.

Run summaries can also retain `artifact_reuse`: existing evaluator decisions for
geometry, export/view counts and slice status, with no paths or new cache semantics.
Absence in older records means unreported. Effective request budgets and bounded
`admission` observations now retain capacity, first blocking occupancy, wait status
and work seconds attributed to CPU/job slots. Older memory/resident-memory
blocking records describe the removed reservation policy.
Reasons can overlap and their sums are not elapsed time. Native leases carry a
`resource.admission` span with the measured queue duration and effective budgets;
its full span also includes connection/protocol overhead.

`execution_inputs_sha256` is a comparison fingerprint of actual options, resource
budgets and compatibility inputs. It does not authorize output caching. Older CAD
`arguments_sha256` fields represent an empty outer argument list and do not
establish matching view/export/fresh requests. Treat those groups as candidates
only. Comparison fingerprints still do not control machine load or validate task
necessity. `queue_seconds` measures resource wait;
the `coordinator.admission` span encloses both waiting and admitted execution, so
its duration must not be interpreted as queue time.

Native preload is checked before user dispatch: the import-only host must have
one thread, and two fresh children must complete matching native Boolean/validity
checks. An incompatible stack selects clean spawn workers. Dependency/runtime
content changes replace the coordinator and invalidate compatible worker state.
Gmsh and solvers remain isolated regardless of the CAD preload check.

The coordinator/watchdog and affinity implementation target Linux (including
WSL) and local POSIX environments. Native process birth identity on Linux uses
boot ticks so wall-clock corrections do not falsely terminate live work.

Physical backends automatically find candidate unchanged meshes through the existing
backend-specific identity guards. The cache stores references, not a competing mesh
format. Geometry, mesh settings, backend implementation and dependency identity
must match; copied input snapshots are rechecked. Stale/deleted references compute
freshly. `ENGINEERING_REUSE_MESH=0` requests fresh meshing for qualification. Every native solve and its quality/evidence checks still execute. Reports
identify automatic mesh reuse and original input hashes. Explicit `mesh_from`
retains its existing strict failure behavior; completed question-study evidence and
saved-field recovery retain their separate identity/completion requirements.

Combined coding-agent/execution investigations use the
[local workflow analyzer](../performance/WORKFLOW.md), which reuses these summaries
and OTLP spans read-only. Ordinary execution requires no session inspection.
