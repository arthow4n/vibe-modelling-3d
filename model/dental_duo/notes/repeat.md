# Repeat the two case studies

From the repository root, use the [managed commands](../../../execution/README.md).
Keep the Python sources fixed until publication finishes. These checks do
not require a local CAD editor. They do need the locked environment,
OrcaSlicer and the workshop browser tools.

## Check the decision

| Case | Print | Product |
| --- | --- | --- |
| Cove | [DENY](decisions/cove-print.json) | [DENY](decisions/cove-product.json) |
| Rail | [DENY](decisions/rail-print.json) | [DENY](decisions/rail-product.json) |

Both print decisions require evidence on the flex needed for assembly
and the strength of the loaded restraint. The product decisions also
lack physical results for the brush, toothpaste, spring effort, life
and short trials. Nothing in a slicer estimate can answer those questions.

Run each command separately. Each study should produce **DENY** with a
completed report and no command error. A denial uses exit code 1. Check
the reasons and the measured observations, including the control failures.

```sh
./execute.py --threads 1 model/dental_duo/verification.py --variant cove --accept print
./execute.py --threads 1 model/dental_duo/verification.py --variant cove --accept product
./execute.py --threads 1 model/dental_duo/verification.py --variant rail --accept print
./execute.py --threads 1 model/dental_duo/verification.py --variant rail --accept product
```

The [historical case command](../../dental_travel_case/verification.py)
serves 25 diagnostic variants with per-variant snapshots. It has no
reviewed acceptance inventory. The [paired inventory](verification_sources.json)
retains the same four common user requirements. The new command checks
them against the historical source too. The new checks cover loading,
capture, opening, closure, compliance, separate tube sizes and small
trials. The shoulder position, backpack and two-hand tests now have
explicit obligations. Older declined models retain their own records.

A passed geometric obstruction means a deliberate attempt to pull a
rigid part through another part produced contact. A red assembly mark
means the unbent parts overlap. No provider can establish continuous
manual release or loaded corner security from these two facts. Physical
questions stay unknown. A trial or assembly with a failed or missing check
does not authorize a print.

## Rebuild the plates

The [plate entry points](../README.md#files-and-print-status) export
only the intended solids. Keep each centred layout together. Run the
entire block in one shell with [OrcaSlicer available](../../../.agents/skills/orca-slicer-printability/SKILL.md).
Read the evaluator output and stop for an error or review requirement.

```sh
set -eu
profiles=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
reports=.execution/duo
base=model/dental_duo
mkdir -p "$reports"
for job in cove_trial rail_trial cove_case rail_case spacer
do
  ./evaluate_model.py "$base/$job.py" --views none --summary \
    --slice --slice-keep-run --slice-placement center --slice-bed 'High Temp Plate' \
    --slice-printer "$profiles/qidi-q2c-0.4-nozzle.json" \
    --slice-filament "$profiles/generic-petg-qidi-q2c-0.4.json" \
    --slice-process "$base/notes/process_2mm_brim.json" --report "$reports/$job.json"
  kept=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["slice"]["kept_run_directory"])' "$reports/$job.json")
  ./execute.py --threads 1 cad_inspection/exchange.py "$base/$job.step" \
    --mm .04 --fraction .002 --slice-run "$kept" > "$reports/${job}_exchange.json"
done
./execute.py --threads 1 "$base/paths.py" "$reports" "$base/notes/beds.json"
```

[Matching settings and scope](slicing.md) · [Recover the earlier slice input](../../../execution/README.md#recover-an-earlier-slice-input)

## Rebuild the inspection views

Check both walkthrough groups and the independent grip checks. A straight
pin, an undeformed catch or a solid handle can deliberately fail the rigid
test. Verify the locations. The publisher preserves revisioned names,
binds each report to its HTML and reads the actual pin and slide offsets
for the stills. Retire only a superseded review after fixing all links.

```sh
mkdir -p .execution/duo
for job in cove_guide rail_guide
do
  ./evaluate_model.py "model/dental_duo/$job.py" --views none --compare all \
    --review --summary --report ".execution/duo/$job.json"
done
./execute.py --threads 1 model/dental_duo/record.py .execution/duo
./execute.py --threads 1 model/dental_duo/review.py
node model/dental_duo/views.mjs
node --test tests/dental-duo-browser.test.mjs
mkdir -p .execution/duo/video
node model/dental_duo/movie.mjs .execution/duo/video
```

The [Cove](../../../docs/objects/dental-cove.mjs) and
[Rail](../../../docs/objects/dental-rail.mjs) modules each load one
walkthrough. They share the comparison page's mesh and pose code. Each
export worker imports its matching module independently. Neither review
adds a product to the existing shared registries.

The browser checks use the public controls on a phone viewport. They
compare the displayed mesh bounds, exchange the two gauges, seek to a
loaded position, return to that same pose in manual inspection and
follow each link to the rigid check. They mark a surface and copy two
numbered drawings for each assembly. Confirm that the tests ran with a
browser. A skipped browser is missing evidence. The separate MP4 check
uses landscape, captions and accelerated playback to test export. Use
normal speed for reading. Inspect the downloaded frames as well as the
codec and duration.

The catalogue and object headers use separately lit Blender stills. They
show the review triangles with illustrative finishes. The matched
engineering stills and the public controls use the workshop renderer.
Keep both in sync with geometry changes. For changes to shared playback
or the video worker, regenerate every affected interaction report before
running the [publication checks](../../../AGENTS.md#git-workflow-and-handoff).
