---
name: coding-conventions
description: Implement and review Python and engineering interfaces in this repository. Use for explicit design choices, source identity, execution and evidence boundaries.
---

# Repository Python

Inspect the affected callers, tests and object evidence. Preserve the requested
scope. Read-only review stays read-only.

## Make consequential choices explicit

- Require choices that change the design, meaning, evidence, acceptance or
  publication. Reject unknown variants and partial setups **before** expensive
  work or writes. A fixed-purpose builder can supply the known choice directly.
- Keep routine defaults that preserve the question. Require material properties
  for deformable bodies, including mates, and explicit limits when judging
  measurements. Separate algorithm settings and numerical roundoff from product
  tolerances. Retain the applied values.
- Keep command errors distinct from failed criteria, unresolved computations and
  uncovered questions. Missing evidence cannot become zero or success. Preserve
  explicit zero, false and absent where they differ. Do not mask programming
  errors as physical findings.
- Follow [execution](../../../execution/README.md) for admission, isolation,
  lifecycle, controlled outputs and reuse. No invented runtime deadlines.

## Use shared boundaries and control side effects

Use the shared [verification CLI](../../../product_verification/README.md#running-during-iteration)
for adopted plans. Require explicit variant, declared checks, JSON stdout and
diagnostics on stderr. Completed diagnostics exit 0 even with failed criteria.
Command failures and explicit [acceptance denials](../../../product_verification/acceptance.md)
exit 1. Retain user intent on focused runs and replacements.

Keep builders and [view recipes](../../../cad_inspection/README.md) free of
implicit publication. Use supplied context for paths. Prevent outputs from
overwriting inputs, including dynamically discovered artifacts. Share measured
geometry and poses. A check uses full parts. Display cuts and derived motion
poses must preserve unrelated world placements and must not imply a new solve.

Tie evidence to the current source, selected geometry, tools and settings.
Matching an old mesh to an old slice cannot establish either belongs to an
edited model. Preserve [source associations](../../../model/dental_travel_case/notes/m1.md#verification)
and protect retained reports. For new optional inputs normalize older omission
only to the equivalent unset value at the [identity boundary](../../../physical_analysis/README.md#standard-question-studies-and-retained-evidence).
Test both reuse and invalidation. Do not rewrite history to pass a guard.

## Implement and qualify

Update callers together. Make any old implicit choice explicit before changing
its value. Test through the real entry point, including a failure the old code
missed. Recheck affected behavior, outputs and side effects. Keep command
diagnostics useful enough to reproduce the decision.

Test data readers on actual tool output. For example, Orca emits
[`E.89832`](../../../model/dental_travel_case_liner/notes/development_record.md#toolpath-reader-correction).
An empty parse is distinct from a missing printed feature. Test tangency and a
real gap for [transformed paths](../../../model/tpu_damping_box/README.md#four-printable-support-pairs--2026-10-20).
Use the shared reader where applicable.

## Improve this convention autonomously

Check the diff against user intent. Fix concrete defects within the assignment.
A local assumption belongs with its object. Change this guidance only for a
recurring or consequential gap that code and existing examples cannot cover.
