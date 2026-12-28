# Rounded square storage tray

<a id="rounded-storage-tray"></a>

This one-piece tray has a smooth interior 220 mm across and 34 mm deep.
The rounded corners leave less space for square items. There is no
physical print report for this version. For the tray with patterned
sides that the owner printed, see [H Soft](../faceted_storage_tray/README.md).

The [reference photo](references/photo.jpg) guided the tapered exterior,
lower shoulder and softened rim. Staggered vertices form mirrored
triangles around a central flat face on each corner. The same pattern
repeats every 90°. The requested inside width was about 22 cm. The
remaining dimensions and proportions were design choices.

## Files and dimensions

- [Printable STL](storage_tray.stl), [STEP](storage_tray.step), and [parametric source](storage_tray.py).
- [Corner-detail preview](renders/print/view_tray_isometric.png). The display-only wrapper `notes/view_tray.py` rotates the tray for the viewer; exports remain flat on Z=0.
- Interior: **220 × 220 mm between opposing straight walls**, 28 mm corner radius; rounded corners reduce corner clearance.
- Overall: **238 × 238 × 38 mm**; interior depth 34 mm, base 4 mm.
- Floor blend radius 4 mm: the flat floor spans 212 mm between blend tangencies at the middle of each side. The rim's 0.8 mm edge rounding slightly widens the very top opening.
- Rim wall 4 mm along straight sides before edge rounding, approximately 2.91 mm at the middle of the polygonal corner chords; exterior grows to a 9 mm horizontal wall section at the lower shoulder. A 0.6 mm underside chamfer breaks the bed edge.

Edit the named parameters at the top of `storage_tray.py`; `build_tray()` is the main builder. STEP and STL share millimetre units, XY centre at the origin and flat underside at Z=0. No assembly is required.

## Printing and use

Print flat underside down, open side up. Assumed indoor general storage in PLA, 0.4 mm nozzle, 0.2 mm layers, four perimeters, five top/bottom layers and 20% gyroid infill. No supports are intended. Use your printer's own material and machine profile; the retained reference profile is for inspection only.

The broad flat base provides stable contact. The lower exterior grows just 2 mm per side over 9 mm of height. Corner facets are deliberately left crisp to preserve their broad triangular faces, while the rim stays rounded. The upper wall slopes inward and the cavity remains open, with no roof or trapped supports. Wall thickness accommodates multiple extrusion paths. The floor blend makes small items easier to retrieve and avoids a sharp internal dirt trap. Retention is by the open tray walls, with unrestricted top access; it is not a closed transport container.

The 238 mm footprint passed the original 250 × 250 × 250 mm review limit; the
repository's current Qidi Q2C default is 270 × 270 × 256 mm. The reference
slice uses no skirt or brim. If adhesion needs a brim, recheck the complete
footprint against the selected printer profile. Large flat prints can warp;
actual flatness, surface feel and load capacity remain untested. No separate
coupon is useful for this simple tray because full-footprint warping is the
main physical uncertainty.

## Verification

- CadQuery MCP evaluation: valid single solid, 238 × 238 × 38 mm, volume 406,928.46 mm³. Versions: CadQuery 2.8.0, OCP 7.9.3.1.1, Python 3.12.14, server 0.2.0.
- Source SHA256: `3f657965938c29a4bde6afae6df1a9de52b35ab9c506a67186e9bd51252336cc`.
- Viewed the revised preview for triangular corner faces, polygonal lower band, smooth cavity and softened rim. Facet positions are inferred from the photo; a single photograph does not establish exact original geometry.
- [Geometry checks](notes/geometry_checks.json), reproduced by [verify_export_geometry.py](notes/verify_export_geometry.py), inspect the four interior wall planes at X/Y = ±110 mm and sample horizontal thickness at Z=8.1, 9, 20, 30 and 37 mm. A representative 200 mm interior variant also builds as a valid 218 mm-wide solid via `notes/check_parameters.py`; the final 220 mm source was then re-evaluated.
- Final STEP symmetry: symmetric-difference volume was 0.0 mm³ for 90° rotation, reflection across X=0, and reflection across X=Y (acceptance tolerance 0.01 mm³). This checks the completed solid including rim fillets and proves matching corners within CAD tolerance.
- [Reference smoke slice](notes/symmetric_slice_review/summary.json), [command](notes/symmetric_slice_review/command.json), [profile](notes/review.ini): PrusaSlicer 2.9.6 produced fresh nonempty deposition, no supports, no notices; no repair reported in the inspected log. Deposited XY bounds after centering: 6.017–243.983 mm on each axis; height 38 mm.
- Reference estimate: 312.58 g PLA, 25 h 16 min. These are profile-specific estimates, not predictions for the user's printer. Geometry and slice checks do not establish physical strength or print quality.

## Physical print status

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Test piece(s) | N/A | None | Full tray is the physical trial; no fit or moving interface needs a coupon. |
| Final printable object(s) | Unknown | `storage_tray.stl`, `storage_tray.step` | No user print report. Check base flatness, rim comfort, finish and stiffness with intended contents. |

## Attribution

Primary language model: GPT-6 Astra; reasoning effort: low (both explicitly supplied by the user). Harness: Codex coding agent/API environment. Provider: OpenAI. Corner-facet revision: GPT-6-based Codex agent, provider OpenAI; exact runtime model variant and reasoning effort not exposed. No subagents used. User supplied the reference photograph; original photograph creator and licence are unknown. The photograph is retained as design reference, with no claim of authorship or relicensing.

Measured agent effort for the selected historical work is recorded in
[the token and timing notes](notes/agent_effort.md). This supplements creator provenance;
its task and capture limits are explicit.

Product verification opt-out: this one-piece object retains its adequate local
checks and scoped human evidence. No coupled mechanism or demonstrated variant
coverage gap currently justifies a separate plan; see the
[adoption convention](../../product_verification/README.md#migrated-consumers-and-deliberate-exclusions).
