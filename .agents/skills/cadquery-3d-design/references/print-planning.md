# Choose how to make it while choosing the form

## Functional process co-design

Use the [owner's printer, material and hardware](user-preferences.md#printer-manufacturing-and-available-hardware).
Establish nozzle, layer height, material, walls, infill and consequential
support choices at planning. Follow settled choices. Decide ordinary details
yourself and explain significant tradeoffs. Assume single-material FDM unless
requested otherwise. Separate jobs where needed.

Try different ways of **making** the same shape. What changes if you turn
the part, split at a natural seam, add local perimeters, use a stock fastener,
open a scallop or let a hole grow to a point? Compare the visible finish,
strength across layers, bed risk, waste, cleaning and assembly alongside the
mechanical result. A seam can solve a support problem and create an alignment
or strength problem. A hidden screw can make service impossible.

## Printability

Work from each part's real print orientation. Check the oriented envelope,
footprint, stability, bed contact and room for brims and supports. An assembly
can exceed the bed if the parts fit. [Resolve the joint first](design-decisions.md#pre-cad-concept-screen).
Check the downside of a change too. Turning the [book screw](../../../../model/book_reading_plate/README.md#what-changed-after-the-successful-l-sample)
socket up helped its finish. The underside and seat then needed attention.

**Imagine the print growing, then the owner taking it apart.**

- Locate unsupported starts, undersides, bridge ends, holes and roofs,
  including hidden spaces. A one-sided lip is a cantilever. No universal
  overhang angle or bridge length is assumed.
- The owner accepts removable support where useful. Minimize marks and
  adhesion at critical and visible surfaces. Check how a piece is held,
  where both cutter jaws enter, their closing sweep, how waste leaves and
  what remains. Allow for a burr, fused tie or soft material stretching.
  Cutting nine short webs to free flexible inserts can dominate the job.
  [V4S](../../../../model/pixel_11_pro_xl_case/notes/v4s.md) checked withdrawal
  after ideal cuts. The owner found all three inserts too difficult to remove.
  At the [marked cut](../../../../model/pixel_11_pro_xl_case/supported_views.py#L54)
  on an outer audio tie, a pair of 30° flush wedges starting 0.1 mm clear
  on each side could close at 2.25 mm width per jaw. At 2.5 mm the open
  jaws hit the case on a [straight approach](../../../../assembly_geometry/README.md#where-will-it-touch-first).
  At the middle tie they cleared the case but hit other waste. Include
  everything still present. The real tool and failure cause are unknown.
  A design that relies on specific cutters needs a reason to do so.
  [V5](../../../../model/pixel_11_pro_xl_case/notes/slide.md) eliminated the roofs
  at the cost of losing some return lip. Compare that trade **before** adding ties.
- For [print-in-place](print-in-place-hinges.md) check the connected layout,
  how each moving body starts, pin and socket roofs, captivity, movement and
  post-processing. Keep relative positions in the printable file. A joint can
  print free and still have unacceptable play.
- Name where clearance is measured (per side, radial, diametral, axial or
  surface normal). Account for orientation, roughness and first-layer spread.
  Recheck the whole shell when material or construction changes.

### Look at the paths that matter

Use CAD for dimensions. Slice early if wall generation, bridges, support,
seams or fill could invalidate the concept. Use the actual settings and
[compare the sliced paths to the mesh](../../../../cad_inspection/README.md#compare-a-slice-with-the-exported-wall)
where useful. Tie a local check to the correct plate transform, layer,
role and part. Include a known bad condition if practical. Keep geometry,
path existence and actual deposited strength separate.

| Feature | Look for |
| --- | --- |
| Thin wall, pin, rib, spring root | Width, path count and continuity through the working height. Prefer robust local features over a marginal single line. A small overall size need not shrink every feature. [Lost Classic walls](../../../../model/tpu_damping_box/README.md#ordinary-classic-repair--r2) depended on widths and recovery options too. |
| Structural section | What bears after holes and reliefs? Solid analyses need solid paths or an explicit discrepancy. Wall count and nominal infill cannot calibrate layer adhesion, stiffness or fatigue. Check the [printed screw core](../../../../model/dental_travel_case/notes/rotary_refinement.md#the-old-thread-really-was-hollow) in CAD and the slice separately. |
| Markings | Read from the outside. Inspect actual stroke width, filled and open spaces, supporting skin and small bridges under recessed text. Keep IDs off active surfaces. |
| TPU sandwich | Inspect bends, ends, floor transitions, both skins, support spacing, actual bridge direction and extrusion height versus air gap. Printed sag and spreading can consume the remainder. [Uniform L20](../../../../model/tpu_damping_box/notes/l20_standard.md) includes floors and pad. Older [ironing feedback](../../../../model/sunglasses_case_liner/README.md#ironing-flow-print-feedback--2026-10-16) applies to that construction. |

## Final review and reference smoke slice

Inspect the final geometry against the intended print plan. Give concise
rationale for placement, fit, supports or cleanup and material direction.
[Smoke-slice](../../orca-slicer-printability/SKILL.md#run-the-review) each
final model or sample mesh with the agreed profiles when available. For a
normal entry, `--slice --views none --summary` exports STEP and checks a
local mesh. Commit the source, STEP and appropriate evidence. Retain the
mesh hash and export settings. Reuse matching evidence. Take dimensions, orientation
and relative placement from the model. Skip desktop imports for routine
exports. Reserve an [import check by index](../../../../cad_inspection/README.md#check-a-step-import-in-orca)
for a specific importer problem that could change the file or fix you
recommend, such as a reported split seam. Check the affected part only.
If an [import warning](../../../../execution/README.md#cad-evaluation-and-exports)
changes which file to use, say so at the download link.

Read notices and the automatic support result. If it suggests support, find
the affected feature and decide. It can miss bad roofs or suggest unnecessary
supports. If the agreed profile is missing, use the labelled diagnostic
setup and identify any consequential mismatches. If Orca is unavailable,
finish the CAD review and authorized exports and report the gap. A completed
slice alone cannot settle printed fit, effort or appearance.
