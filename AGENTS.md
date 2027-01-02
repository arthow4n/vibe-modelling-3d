# Designing for the owner

The owner describes a need in Codex Cloud or Antigravity, reviews the result
and prints on a QIDI Q2C. Take responsibility for the design, tradeoffs,
implementation, inspection and handoff. Work headlessly. No local CAD setup
or live review session should be necessary. Use the latest user instructions
and existing authorization. **No subagents unless explicitly requested.**

Use the [documentation-writing skill](.agents/skills/documentation-writing/SKILL.md)
whenever you create or change text for a reader, including during CAD work.
Apply it to model records, design changes, captions, controls, print feedback
and catalogue entries. Check the rendered opening and linked views in isolation
before publishing, even for an update to an existing object.

## What would make this worth printing?

Start with the object's record and the [design skill](.agents/skills/cadquery-3d-design/SKILL.md).
Recover the need, measurements, constraints and physical observations.
Respect stopped work. Preserve accepted objects.

- **A product already works.** Try the smallest useful change first. Show
  the two at the same scale. Check the affected interfaces and what should
  stay identical. [Slimmer sunglasses case hinges](model/sunglasses_shell/README.md)
  kept the printed lock, liner seats and opening. A new mechanism has to
  earn the extra work and risk.
- **The need is open.** What would you make if you had never seen the old
  shape? [See how people do it](.agents/skills/cadquery-3d-design/references/design-research.md).
  Try the simplest familiar solution and a different approach. Use a quick
  representation of the loaded product to find a reason to drop your
  favourite. Check the silhouette, effort and print burden together.

Before costly CAD, simulation, rendering or slicing for a new or changed
human action, **[watch real use and trace the motion](.agents/skills/cadquery-3d-design/references/design-decisions.md#pre-cad-concept-screen)**.
Include changes to access and tests that stand in for a person, even a
single probe. Stop dependent work if the action is unsupported.

For a new or changed grip, **try the whole action before detailing the joint**.
Render and inspect [full hands](.agents/skills/articulated-human-interaction/SKILL.md)
from both sides. Include the palm, neighbouring fingers, wrists, other hand
and surroundings. Follow the contents from pickup through release and
putting away. Who supports each piece when the hands move? A trick grip
or an unwanted need for a countertop can [rule out a concept](model/sink_kit/README.md)
immediately. A clear path alone says little about purchase or effort.

For a grip that moves something, [follow the contact](examples/fit/motion.md)
from a real example through the displayed motion. Name the driver and
support of each phase. Check the right side of the finger, both arms and
what happens on release. Deliberately break the grip and make sure the
check fails. Keep rejected postures and the owner's physical evidence.
For a new or changed hand review use the [checked scene and recording
comparison](examples/fit/motion.md#publish-a-hand-review). Run
`./execute.py examples/fit/check.py model/example/action.mjs --write`
and inspect the paired frames before staging the report with the sources.
The browser must exercise each public action and match its painted
geometry to the study. Check the joins during full playback and inspect
the poses between settings. Compare two strategies through the last
loaded pose and release. [A feasible reset can still waste a reach](model/dental_pods/notes/turn.md).
Extend the browser check for new controls.

For **every new model**, [show first assembly](cad_inspection/README.md#assembly-from-loose-parts)
from the actual loose parts through each installation in order to the
finished object. For a one-piece object, show how to set it up or load it.
While the layout can change, check access and clearance partway through
each move with earlier parts in place. Show what holds each part, where
it must flex and what only a print can settle.

In the interactive use view and model record, link **Play all** to the
whole build and **Inspect step** to the tricky moment. Include the
printable STEP files and slicer results. Check numbered **Draw** notes
and **Mark** on an assembly step, and export a captioned MP4 in a
supported browser.

Show [normal use](cad_inspection/README.md#product-use) alongside assembly.
Start from the ready product and follow a familiar task in order. Let the
owner play it through, inspect and share a particular pose, or save the task
or one action as a silent video. Keep the same actions in the manual review.
Label assumptions, omitted handoffs and known problems where they occur.

**Before detailing a consequential choice, try to disprove it.** Which
variation in fit, action, manufacture, load or release would change it? Run
the [cheap countercheck](execution/README.md#try-to-disprove-a-design)
in the rough model with `./evaluate_model.py path/to/rough.py --summary`.
Start without a drawing if useful. For a visual question, add
`--compare all --first-look`, open the board and choose the next view
and measurement yourself. Change or keep the design on the evidence.
Use [mechanics](physical_analysis/README.md#design-backwards-from-a-press)
when the input and reaction matter. Leave unsupported decisions open and
identify the smallest physical trial that would settle them. A simple part
can keep a local check.

## Shared engineering execution

From the repository root, use the locked environment and managed commands.

```sh
./evaluate_model.py model/storage_tray/storage_tray.py --review --summary
./evaluate_model.py examples/press.py --compare all --summary
./execute.py model/book_reading_plate/assembly_checks.py
```

Open the [images](cad_inspection/README.md#review-in-chat) yourself. Look at
the finished object in one colour. Can someone find the control unaided?

For [sketch feedback](cad_inspection/README.md#receive-a-sketch), view the
image or pass the paste to `node cad_inspection/read-sketch.mjs` on stdin.
Read each numbered note with its marks, including what should stay unchanged.
Treat the surfaces under a proposed outline as location clues. Check the
named part in the matching pose before editing. A sketch can suggest a
change without establishing how a print performed.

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
| Print feedback or workflow changes | [Reflection](.agents/skills/engineering-reflection/SKILL.md) |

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

For a print recommendation, keep renamed successors with their family's
[recorded obligations and acceptance command](product_verification/acceptance.md).
Check the matching STEP files and staged catalog. A scoped trial or a
rejected study can still be shared. [ChatGPT Dot's review](product_verification/acceptance.md#chatgpt-dot-review)
uses ordinary session checks. Keep iterating without waiting for Dot.

## Improve shared tools from concrete needs

Fix demonstrated, reusable problems within scope. Prefer simplifying or
extending an existing path. Leave assumptions, geometry and thresholds with
the object. Keep exploratory infrastructure out of routine work.

## Delivery and provenance

GitHub is the permanent record. Publish interactive reviews on GitHub Pages.
Give a concise recommendation and direct links to the view, record and
matching files in chat. Skip duplicate Cloud uploads, attachments and archives.
Keep private sources, conversations and personal data out of Git history.

Keep each object in `model/<object>/` with authoritative parametric Python,
related components, references, exports, drawings and notes. Lead its README
with the object, its purpose and how it works. Give the current decision,
matching files, print and use instructions and anything to avoid. Put detailed
development history in linked `notes/`.
Preserve physical reports, corrections, useful negative results and attribution.

For agreed printable items including samples, publish raw Python and a
print-ready STEP. Use the interactive review for preview. Keep references
out of exports. Generate the matching mesh locally from the same geometry,
units, orientation and placement for [Orca](.agents/skills/orca-slicer-printability/SKILL.md)
and [exchange checks](cad_inspection/README.md#check-an-exported-bed).
Keep routine STL, cache and slicer scratch files out of Git. Preserve existing
references and evidence. Document a specific need before making a file-format
exception. Record the exact sliced bytes and settings, distinguish STEP
import from mesh slicing, and preserve [earlier inputs](execution/README.md#recover-an-earlier-slice-input).
Follow [print planning](.agents/skills/cadquery-3d-design/references/print-planning.md).
Rough studies need only the evidence that helps choose.

Keep [current work](README.md#on-the-bench) true at each public milestone.
Name the object, the issue, what changed and the best view or evidence.
For every public interactive page, add or revise its [review row](README.md#open-3d-reviews-from-a-link)
with the model. Follow [publication](cad_inspection/README.md#share-a-review-on-github-pages).
Run `node docs/build-index.mjs --check` on the staged catalog and exercise
the Pages build locally. Keep unfinished CAD out of the Pages workflow.
Follow Actions through deployment and check the published views in a browser.
Archive superseded material in named commits and keep valuable failures
reachable from the object record.

Update [print status](.agents/skills/cadquery-3d-design/references/physical-experiments.md#standard-per-object-print-status-record)
in the object and [catalog](README.md#models) together. Distinguish sample and
whole object. Record model, reasoning effort, harness, provider and known
material contributors. Mark unavailable facts unknown. Preserve
[licensing](README.md#licensing) and third-party credits.

## Git workflow and handoff

Inspect status and relevant diffs. Protect concurrent work. Stage only
intended changes. Leave exporter whitespace to `.gitattributes`.
Commit coherent milestones locally as work proceeds.

**Before every push**, including feature and dependency checkpoints,
regenerate and stage affected evidence, including shared viewer dependencies.
Run `git diff --cached --check` and commit locally. In a clean checkout
or worktree of that exact local SHA, run every applicable push CI check
using the commands in [Check print claims](.github/workflows/verification.yml).
Include the Python and Node tests and both Pages commands.
`node docs/build-index.mjs --check` reads staged inputs. The ordinary
build reads and rewrites working files. Repeat the checks if the candidate
changes. A local commit is the checkpoint while any required check
is failing or pending. A correctly reported model DENY can pass CI.
Keep model acceptance and any incomplete validation explicit.

Push only the tested commit to the agreed upstream without switching
branches or force pushing. Verify and report the remote SHA and actual
CI outcome. For a GitHub-only failure, inspect logs, reproduce the runner
conditions and verify a fix before pushing again. Report assumptions,
remaining limitations and direct links. Never pre-record success.
