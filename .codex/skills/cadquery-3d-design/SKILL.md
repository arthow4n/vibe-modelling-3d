---
name: cadquery-3d-design
description: Design or revise practical parametric CadQuery objects for single-material FDM printing. Use for every 3D modelling task in this repository; choose proportionate evidence and retrieve mechanism, manufacturing or experiment guidance only when relevant.
---

# CadQuery 3D design

[AGENTS.md](../../../AGENTS.md) owns repository execution, ownership, evidence
integrity, delivery and Git requirements. This skill owns functional design and
the choice of the next useful investment. A valid solid or clean slice alone does
not establish product value or physical function.
For Python interfaces, check helpers and code review, also apply
[coding conventions](../coding-conventions/SKILL.md); product design choices remain here.

## Headless operation

When evaluation, slicing, rendering, visual dumps or diagnostic inspection can
answer the question headlessly, **do it headlessly**. Inspect saved images, SVGs,
reports or relevant actual toolpaths without opening a desktop application.
A visual review requirement does not imply a GUI requirement. Use a GUI only
when the needed evidence cannot be obtained headlessly; do not open or manipulate
the user's active desktop unless they explicitly request or authorize it.

For hidden interfaces, local features or recurring visual questions, use
[reusable CAD inspections](../../../cad_inspection/README.md): named lazy recipes,
arbitrary upright cameras, framing, sections/cutaways and model-space annotations.
Discover names with `--list-inspections`; run useful views with `--inspect`, then
open successful images. Reuse the check's assembly configuration and derive anchors
from current parameters. Pair/motion adapters illustrate native evidence without
checking cutaway geometry. Prefer existing recipes or quick `--view-spec` over
another cut/rotate/export script; keep repeated recipes and feature meaning with
the object. Simple views need no assembly/verification ceremony. Rendering is
not acceptance, and inspection references are never printable exports.

## Decide what to build next

Establish the actual task, contents/held item, critical dimensions, normal
interaction and foreseeable failure modes. Inspect existing source, user changes
and current object evidence. Read applicable
[user preferences](references/user-preferences.md) early: printer/manufacturing
before sizing printable features; form/protection before choosing an enclosure;
assembly tools and stock hardware before committing to fasteners. Search the
[reusable evidence index](references/reusable-model-lessons.md) for an analogous
interface or problem, then consult only the applicable linked source and limits.
Project requirements remain with their object; latest user instructions prevail.

Before committing to an unresolved mechanism, product architecture or consequential
appearance/interaction choice, use [design research](references/design-research.md)
to find relevant established physical solutions and visual precedents. Reopen
discovery when the existing concept is rejected or repeatedly needs compensating
features. A sufficient supplied or proven precedent can settle the choice directly;
simple known objects and isolated revisions do not need routine web research.

Choose the deliverable from the uncertainty that could change the next decision:

| Situation | Next useful investment |
| --- | --- |
| Straightforward, clear object | Complete it directly with applicable CAD, FDM and delivery checks; no compulsory variants, coupons or intermediate approvals. |
| Consequential form or interaction remains open | Compare reference-grounded rough directions using [form exploration](references/design-decisions.md#inexpensive-visual-and-form-exploration) and the user's SVG-first preference. |
| New mechanism or functional multipart/moving product | Apply the [architecture gate](references/design-decisions.md#product-architecture-gate) before detailed interfaces, tolerance studies, simulation or final slicing. Review rough complete geometry with actual contents and normal use; local mechanics cannot justify a poor product. |
| Unqualified interface or coupled physical behavior | After establishing product value, qualify the critical relationship with targeted geometry, simple mechanics or a representative experiment before dependent full-product refinement. |
| Established-product revision | Preserve genuinely accepted architecture, successful interfaces and valid evidence. Review affected relationships, including changed surrounding stiffness or print conditions; reopen the architecture if [concept-level defects](references/design-decisions.md#product-architecture-gate) emerge. |

Screen rough fit, engagement, assembly travel, print envelope and relevant loads
before detailed CAD when these can reject a concept. Reject an approach that fails
even optimistic assumptions. Simple objects do not need structural calculations.
Use the [concept screen](references/design-decisions.md#pre-cad-concept-screen)
for consequential fit/load uncertainty. For oversized assemblies, retrieve it
**before committing to a split or joint**: establish the required loads, assembly
permanence, allowed hardware/adhesive and failure consequences with the user; bed
fit or alignment alone does not establish a structural joint.

Use existing agreement and authorization. For printable phases, establish the
proposed nozzle, layers, material, walls/infill and consequential assumptions
using the [setup defaults](references/user-preferences.md#printer-manufacturing-and-available-hardware).
For visual studies, state only process assumptions that affect the choice.
Choose routine details autonomously. Read
[adaptive development](references/design-decisions.md#adaptive-development-and-the-next-deliverable)
and [feedback rules](references/design-decisions.md#feedback-and-autonomous-continuation)
when the next commitment depends on unresolved concept judgment or an observation.
Complete the agreed rough/sample phase without assuming it authorizes dependent
work. Delegated choices need no repeated approval; sunk work never obliges keeping
a poor concept.

## Retrieve detail before it matters

Read the relevant sections, not every reference. Early retrieval governs choices;
operation details can wait until the corresponding work is justified.

When the identified engineering question makes representation/method choice
consequential or uncertain, or the current approach meets a meaningful limitation,
consult [engineering method selection](../engineering-method-selection/SKILL.md).
Clear, adequate methods proceed directly to the relevant guidance below.

| Trigger and timing | Owner |
| --- | --- |
| Multipart components/poses shared by checks, inspection or print layouts, or consequential pair/path diagnostics; before organizing placements and checks | Recommend native `cq.Assembly` with the [assembly geometry API](references/parametric-and-edges.md#assembly-representation). Keep geometry and operating relationships object-owned; explicit opt-out allows adequate local checks and unsupported cases. |
| Unresolved handling, access, protection, grips or moving-weight stability; before mechanism refinement/expensive analysis | [Whole-object form and handling](references/design-decisions.md#whole-object-form-and-handling). Revisit affected relationships after integration. |
| Justified mechanism; before developing mating geometry | [Architecture contacts and states](references/design-decisions.md#product-architecture-gate), [motion/interface checks](references/design-decisions.md#deterministic-motion-and-interface-checks) and [actuation/retention screen](references/design-decisions.md#actuation-effort-and-cheap-mechanics). Name support, guide, seat, stop, retain and release contacts; check required contact and forbidden interference through the complete path. Screen the real holding-force source before exporting a retention sample. |
| Consequential articulated finger/arm reach, control access or held-contact path | [Articulated human interaction](../articulated-human-interaction/SKILL.md); current qualification is product-local and kinematic. Computational contact cannot establish physical effort or comfort. |
| Structurally important part/joint; before detailing and after measured sections change | [Load paths and joint screens](references/design-decisions.md#structural-load-paths-and-joint-screens). |
| Parametric source, components or edge treatment; during construction | [Parametric construction and edges](references/parametric-and-edges.md). Prioritize functional topology and proportions; treat exposed/grip edges deliberately without weakening interfaces. |
| Printable geometry; during planning and final review | [Print planning](references/print-planning.md). Separate overall part/liner thickness from minimum printable feature width. For critical thin webs, check path count, width and continuity; path presence alone does not establish a robust printed feature. |
| Captive support-free hinge | [Conical pivot example](references/print-in-place-hinges.md), with its applicability and physical limits. |
| Local structural deformation/continuum-contact uncertainty suited to the physical-analysis layer exceeds CAD or analytical screens; before solving | [Shared engineering questions](../../../physical_analysis/README.md#use) and [study guidance](../../../physical_analysis/README.md#study-sequence). Prefer existing questions; select `QuestionStudy` before planned numerical comparisons. Independent solver qualification is separate from product acceptance. |
| Physical fit, force, friction, texture or durability could change the decision; before recommending a test | [Physical experiments](references/physical-experiments.md#optional-test-prints-for-physical-validation). Choose coupon, partial or complete prototype with representative conditions and explicit omissions; no automatic coupon requirement. |
| Print/use feedback or rejection | [Physical-feedback guidance](references/physical-experiments.md#when-product-use-fails) and [reflection](../engineering-reflection/SKILL.md). Correct readiness and root index immediately; distinguish visual rejection, print failure and uncertain causes. |

For consequential requirements shared across variants or mixed evidence sources,
use the [product verification convention](../../../product_verification/README.md).
Preserve user provenance and visible UNKNOWN coverage; compose existing checks
and retire architecture-specific derivations when appropriate. Agent choices are
challengeable, while historical physical evidence retains its scope. Simple
products can keep adequate local checks. The object record still owns nuanced
intent, hypotheses and project-state decisions.
Select a declared variant explicitly and inspect JSON outcomes, not exit-code
categories; the convention documents the minimal CLI and how to retrieve choices.
Adopted products must use its shared command helper and contract; product-local
argument parsers, extra flags and output formats are prohibited.

## Build and review against intent

Before a consequential investigation, establish its
[practical finish line](references/design-decisions.md#adaptive-development-and-the-next-deliverable)
and apply the user's [engineering explanation preferences](references/user-preferences.md#engineering-computation).

Use the shared evaluator to establish valid geometry and inspect errors. Repair
the smallest underlying cause of a build failure; simplify repeated failing
construction. Read dimensions from source/notes, then measure actual CAD only
where planning cannot answer a consequential question. A nominal parameter or
bounds report does not verify a contact, local gap or intended use.

Ask: **What remains uncertain, what would the result change, and what is the
cheapest reliable evidence?** Cost includes agent effort as well as computation.
Choose evidence by question, not as a mandatory sequence:

| Evidence | Establishes within its scope |
| --- | --- |
| Targeted CAD checks | Mating dimensions, required contacts, forbidden interference, engagement and clearance on the stated path/poses. Sampled motion is not continuous-path proof. |
| Useful views/task walkthrough | Proportions, appearance, component relationships, access and understandable use. A view path alone is not visual inspection. |
| Analytical mechanics or justified simulation | Predicted stiffness, force, strain or structural response under stated fixture/material assumptions; numerical quality is separate from printed validation. |
| Slice status/support probe; specific paths when needed | Toolpath acceptance and fit for the selected profile/layout, notices and support signal; no guarantee of sag, material behavior or physical fit. |
| Representative physical print | Actual fit, effort, wear, recovery and handling under tested conditions; no inferred universal tolerance or material calibration. |

Trust checked geometry rather than rendering more poses to re-prove it; improve
suspect checks instead. Once only physical/tactile uncertainty remains, record its
limit and recommend an informative test when worthwhile. Stop extra review when
adequate evidence answers the question; reopen affected evidence after relevant
changes. Continue while material functional, ergonomic or manufacturing defects
remain, and abandon concepts that perform the central task poorly.

## Finish the agreed phase

For printable deliverables, use the construction/edge and
[final FDM review and smoke check](references/print-planning.md#final-review-and-reference-smoke-slice).
Resolve available CAD fit, complete assembly-path and form questions before final
artifact batches, except when an earlier slice decides geometry. Read
[evaluator details](../../../execution/README.md#cad-evaluation-and-exports) before
export/render/report operations, and the [Orca skill](../orca-slicer-printability/SKILL.md)
for the smoke review. Reuse valid final evidence; exports must cover final geometry.

Save the phase's deliverables, useful views and concise assumptions/use/evidence
in the object's existing record, including the
[print-status block](references/physical-experiments.md#standard-per-object-print-status-record).
Apply [reflection](../engineering-reflection/SKILL.md) briefly to new evidence at
handoff, then follow AGENTS.md's review, attribution, commit and push requirements.
No duplicate completed checklist or extra reflection report is required.
