# Designing for the owner

The owner describes a need in Codex Cloud or Antigravity, reviews the result
and prints on a QIDI Q2C. Take responsibility for the design, tradeoffs,
implementation, inspection and handoff. Work headlessly. No local CAD setup
or live review session should be necessary. Use the latest user instructions
and existing authorization. **No subagents unless explicitly requested.**

## What would make this worth printing?

For a known solution, use [design](.agents/skills/cadquery-3d-design/SKILL.md)
and the object's record. For a new design, recover the need, measurements,
constraints and observations first. **What would you make if you had never
seen the old shape?** Keep earlier solutions available for comparison.
Respect stopped work and preserve accepted objects.

Make the improvement visible beside the simplest way to do it today.
See [how people do it](.agents/skills/cadquery-3d-design/references/design-research.md)
in actual use. Arrange the contents and the hands before adding parts.
Try [leaving an edge open for pickup](.agents/skills/cadquery-3d-design/references/design-decisions.md#inexpensive-visual-and-form-exploration).
Decide what result would change your choice. Test that first and use it
to build or drop the idea. Keep the useful comparison with the model.

For a handheld object, **put the [articulated hands](.agents/skills/articulated-human-interaction/SKILL.md)
on the loaded object before choosing its form**. Render and inspect the
grip from both sides using [filled hands](examples/fit/README.md) with palm
and thumb muscle bulk. Keep the outer skin in the collision check and
show it in the interactive review. Check the palm,
wrists, neighbouring fingers, the supporting hand and every edge they
load or brush past. Redesign a grip that needs a trick or risks a scrape.
A clear fingertip gauge alone missed the [tray failure](model/sink_kit/README.md).

Work out what someone can see, hold and actually drive from the outside.
Try the whole action through release and putting it away. Let the input
move the mechanism when that matters. [The same press at different speeds
can give opposite results](physical_analysis/README.md#design-backwards-from-a-press).
Judge the finished silhouette, handling and fabrication cost together.
A successful hinge can still spoil the case. Change a poor concept yourself
before asking the owner to spend time or filament on it.

## Shared engineering execution

From the repository root, use the locked environment and managed commands.

```sh
./evaluate_model.py model/storage_tray/storage_tray.py --review --summary
./evaluate_model.py examples/press.py --compare all --summary
./execute.py model/book_reading_plate/assembly_checks.py
```

Open the images yourself. [Review](cad_inspection/README.md#review-in-chat)
can give the user a portable 3D view and a precise way to point at a change.
Offer the useful picture and recommendation in chat even if they never open it.

Use `uv sync --locked` or `uv run --locked` for direct package work. Commit
`pyproject.toml` and `uv.lock` together for dependency changes. Keep OrcaSlicer
external. Follow [execution](execution/README.md) for admission, nested work,
native isolation, identity, reuse and publication. Keep repository Python
fixed during CAD publication. Never impose agent-selected computation
timeouts. Diagnose stalled work and change unproductive methods.

Consult just the relevant specialist material.

| Need | Reference |
| --- | --- |
| Decide how to model behaviour or resolve uncertainty | [Engineering choices](.agents/skills/engineering-method-selection/SKILL.md) |
| Place parts, check contact and motion | [Assembly geometry](assembly_geometry/README.md) |
| Check forces or deformation | [Contact balance](physical_analysis/README.md#contact-balance) · [Continuum analysis](physical_analysis/README.md#use) |
| Articulated human interaction | [Hands and arms](.agents/skills/articulated-human-interaction/SKILL.md) |
| Python interfaces or implementation | [Coding](.agents/skills/coding-conventions/SKILL.md) |
| Recovery or performance investigation | [Execution](.agents/skills/engineering-execution/SKILL.md) · [Requested workflow studies](.agents/skills/workflow-performance-analysis/SKILL.md) |
| Substantial writing, feedback or workflow changes | [Documentation](.agents/skills/documentation-writing/SKILL.md) · [Reflection](.agents/skills/engineering-reflection/SKILL.md) |

## Avoid repeated work

Reuse valid evidence within scope. Recheck what changed or is in doubt.
Use the responsible tool's output before adding another audit. Batch
independent work when useful. Reproducible compute can save agent effort.
Distinguish design calculations, CAD, slicing and actual printed experience.
An STL slice cannot settle a GUI STEP import issue.

Preserve user intent across revisions. Keep engineering choices replaceable.
Where variants could lose important coverage, use
[product verification](product_verification/README.md). Preserve explicit IDs,
meaning, criteria, sources and directives. Keep uncovered questions unknown.
Use the shared CLI and `make_plan(variant)` with explicit variant, no fallback.
Read the JSON outcomes. Exit zero includes completed reports with failed or
unresolved criteria. A straightforward model can keep local checks.

## Improve shared tools from concrete needs

Fix demonstrated, reusable problems within scope. Prefer simplifying or
extending an existing path. Leave assumptions, geometry and thresholds with
the object. Keep exploratory infrastructure out of routine work.

## Delivery and provenance

Keep each object in `model/<object>/` with authoritative parametric Python,
related components, references, exports, drawings and notes. Lead its README
with the current decision, matching files, how to print and use them, and
anything to avoid. Put detailed development history in linked `notes/`.
Preserve physical reports, corrections, useful negative results and attribution.

For agreed printable items including samples, supply raw Python, STEP
(primary) and matching STL from the same geometry, units, orientation and
placement. Keep references out of exports. No archives. Use
[print planning](.agents/skills/cadquery-3d-design/references/print-planning.md)
and [Orca](.agents/skills/orca-slicer-printability/SKILL.md) on the delivered
files. Rough studies need only the evidence that helps choose.

Keep [current work](README.md#on-the-bench) true at each public milestone.
Name the object, the issue, what changed and the best view or evidence.
For every public interactive page, add or revise its [review row](README.md#open-3d-reviews-from-a-link)
with the model. Follow [publication](cad_inspection/README.md#share-a-review-on-github-pages).
Run `node docs/build-index.mjs --check` on the staged catalog. Check the
model and publishable files before pushing. Keep unfinished CAD out of the
Pages workflow. Follow a public deployment through its result.
Archive superseded material in named commits and keep valuable failures
reachable from the object record.

Update [print status](.agents/skills/cadquery-3d-design/references/physical-experiments.md#standard-per-object-print-status-record)
in the object and [catalog](README.md#models) together. Distinguish sample and
whole object. Record model, reasoning effort, harness, provider and known
material contributors. Mark unavailable facts unknown. Preserve
[licensing](README.md#licensing) and third-party credits.

## Git workflow and handoff

Inspect status and relevant diff, protect concurrent work, stage only intended
changes, run `git diff --cached --check`, **commit and push completed work** to
the current upstream without switching branches. Leave exporter whitespace
to `.gitattributes`. Report actual Git outcome, verification, key assumptions,
remaining limitations and direct links. Never pre-record success.
