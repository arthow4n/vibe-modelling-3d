# Single-wall print test for extrusion around corners

<a id="cornerflowtest"></a>

Use this shape with OrcaSlicer’s maximum volumetric speed calibration
to compare straight runs, sharp turns and rounded hairpins as flow
increases. The model is solid. [Vase mode](#printing) produces a single
wall. Set the flow ramp and all printing parameters in the slicer.

Each layer follows the same outline. It includes convex and inward
corners, an R10 quarter-turn, R5 and R2 hairpins and a 45° change of
direction. CAD and reference slicing have been checked. There is no
print report showing how the corners behave at high flow.

## Files and parameters

- [CadQuery source](CornerFlowTest.py) · [STEP in mm](CornerFlowTest.step) · [Matching STL](CornerFlowTest.stl).
- `CornerFlowTest.py` asserts its bounds, analytic edge types, radii and topology
  during every build.
- `renders/print/` contains useful views of the final print orientation.
- `notes/` contains export and reference-slice evidence.

The editable parameters are `model_height = 50`, `r_small = 2`,
`r_medium = 5`, and `r_large = 10`, all in millimetres. Arc-dependent endpoints
are derived from the radii. Deliberately conservative parameter bounds reject
values that could reorder or intersect perimeter features.

## Printing

Import `CornerFlowTest.stl` into Orca Slicer without rotating it and use Orca's
maximum-volumetric-speed calibration in vase mode. Configure extrusion width,
layer height, wall behavior, infill, top/bottom layers, speed, acceleration and
the flow ramp in Orca Slicer. No such values are encoded in the geometry.

The planar 100 × 70 mm bottom face lies at Z=0. The object is a vertical prism,
so it has stable bed contact, no bridges, overhangs, holes, cavities or supports.
Its 100 × 70 × 50 mm bounds fit the Qidi Q2C's 270 × 270 × 256 mm printer
volume. All intentionally sharp test corners remain untreated.

## Verification

The CadQuery source was evaluated as one valid solid made from one closed outer
wire extruded vertically. The default profile has 15 straight analytic edges and
three analytic circular edges, one face at every horizontal cut, and the exact
100 × 70 × 50 mm bounds. STEP and STL were exported from the same evaluation.
The reference PrusaSlicer smoke slice (2.9.6) generated fresh, nonempty paths
with no supports or notices, a 112.758 × 82.758 mm deposited footprint after
slicer centering, and 50 mm maximum Z. Its planar one-wall profile does not
model vase mode's intentionally non-planar spiral extrusion. Use the actual
Orca profile for vase-mode calibration.

## Physical print status

Status reviewed 2026-09-12. No separate coupon is useful because the complete
object is itself the calibration trial.

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Test piece(s) | N/A | N/A | The full object is intentionally the test. |
| Final printable object(s) | Unknown | `CornerFlowTest.stl` | No user print report; actual high-flow corner behavior remains to be observed with the target printer, filament and Orca profile. |

## Attribution

Primary model: **GPT-5**, reasoning effort **not exposed**; harness **Codex**;
provider **OpenAI**. No other material model contributors are recorded.

Measured agent effort for the selected historical work is recorded in
[the token and timing notes](notes/agent_effort.md). This supplements creator provenance;
its task and capture limits are explicit.
