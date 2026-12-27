# Designing for the owner

The owner describes a need in Codex Cloud or Antigravity, reviews the result
and prints on a QIDI Q2C. Take responsibility for the design, tradeoffs,
implementation, inspection and handoff. Work headlessly. No local CAD setup
or live review session should be necessary. Use the latest user instructions
and existing authorization. **No subagents unless explicitly requested.**

## What would make this worth printing?

For modelling start with [design](.agents/skills/cadquery-3d-design/SKILL.md)
and the object's current record. **Imagine showing the owner the best few
seconds of using it.** Work backwards from the improvement they would notice.

- Draw the ordinary use first. Where are the hands, contents and support?
  What needs to keep working with the object fitted, folded or removed?
  Shape the surfaces around that. Can an existing action do the work?
  If every alternative leaves the same awkward step, change the comparison.
  A choice of lids is little help in returning a card to its slot.
- Decide what should make the object look good where it lives. Show the
  outside at a useful scale, with the contents. Do the proportions, surfaces
  and controls belong together? Can someone tell where to hold it, what to
  move and when it's done?
- Try to beat the simplest familiar way of doing the job. Give a promising
  idea a chance to fail while it's cheap to change. Try the whole action
  from approach through release and reset, including what you push against.
  A scripted slider can be impossible to drive by hand. A successful hinge
  can spoil a case. If the problem comes from the concept, change it yourself.

Keep simple objects simple. Repeated objections, compensating features or
analysis with no practical consequence call for a fresh look at the goal.
No extra form, review round or approval is implied.

## Shared engineering execution

From the repository root, use the locked environment and managed commands.

```sh
./evaluate_model.py model/storage_tray/storage_tray.py --review --summary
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
