# Printed sunglasses case with a pull-loop latch (revision E)

<a id="sunglasses-case--reduced-interior-and-accepted-e-closure"></a>

The lid opens flat. Pull the front loop away from the latch insert (keeper)
to release it. The owner reports that this case works well, including the
optional [flexible liners](../../sunglasses_case_liner/README.md), but finds
the hinges bulky. **Use these files to repeat the printed design.**
The [slimmer hinges](../../sunglasses_shell/README.md) save about 7 mm of
depth in CAD and still need a physical trial.

[Case STEP](../sunglasses_case.step) ·
[Print and fit the latch](#printing-and-assembly) ·
[Compare the hinges in 3D](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-e.html#printed) ·
[Sliding and wraparound alternatives](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#printed)

The layout holds the body, captive hinged lid and one separate keeper.
Both large exterior panels lie on the bed. The files starting with A
through E are small latch trials. All dimensions below are millimetres.

## Confirmed dimensions and physical feedback

The owner tried two latch samples and slightly preferred the thicker
loop on E (2.8 mm) to the 2.2 mm loop on D. Both were satisfactory. The accepted E artifact is retained at revision `bca684e`, STL SHA256
`e9062bcc54901fe00ca580ce24eed744d63309ab8796496524affcfe0961c00c`.

After trying the earlier full case, the user explicitly confirmed a new interior
of **158 × 78 × 63 mm**, reduced from 168 × 88 × 68 mm. These directly specified
dimensions supersede the original approximate glasses measurements. The cavity
has 7 mm corner radii; the dimensions describe its nominal straight-wall extents,
not an unrounded rectangular block that fits into the corners.

The shell is 164 × 84 × 69 mm, excluding hinge/latch projections. Closed overall
bounds including mechanisms are approximately 164 × 105.82 × 69 mm. Walls and
exterior panels remain 3 mm thick. Exterior corner radius 10 mm, broad 2 mm
bottom chamfer and 0.6 mm rounded rims retain the previous comfortable edge treatment.

On 2026-12-26 the owner called out the bulk of the hinges even on this
successful print. The [source](../sunglasses_case.py) puts the pivot axis
8.72 mm outside the back wall. Including the 5.6 mm radius, the hinge projects
**14.32 mm**. The front closure adds another 7.5 mm. Together they increase
closed depth by about **26%** over the shell alone. These are nominal CAD
dimensions. Reuse the operating and print evidence without assuming the
proportions are desirable for another product.

## E mechanism integration

The loop, receiver and keeper are translated copies of the accepted E geometry:
2.8 mm loop leaves, rounded roots, 0.2 mm seated gap and 3.2 mm outward release
travel. Flexure length and tooth shape were not scaled with the enclosure.
The two hinges use E's 0.20 mm radial cone and 0.20 mm axial ear clearances.
Their centres are 60 mm apart on the full case; E's test fixture used 36 mm.

The separately printed keeper remains identical to E's and can be reused.
Its tapered key retains the tested 0.16 mm leading-end coordinate clearance
and 0.04 mm trailing-end nominal interference. The receiver captures vertical
and outward loads; sideways retention relies on the same tapered fit.

The full shell is stiffer and the hinge/latch distance is greater than on the
coupon. The owner later reported a successful full print. The force needed to
open it, fatigue life and durability in a backpack remain unmeasured.

## Optional S16 damping retrofit

The user reconfirmed the case is printed with sufficient room on 2026-10-16 and
requested a liner using the preferred printed S16 TPU profile. The separate
[two-cup accessory](../../sunglasses_case_liner/README.md) fits inside this existing
case; use its own print files and setup. The original case remains unchanged.
On 2026-10-17, the user reported that the printed liner fits and provides damping,
works well and has no problems; see the accessory record for the report and limits.

## Physical print status

Print status reviewed 2026-09-14. See the later form feedback above.

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Test piece(s) | Yes | [D STEP](../D_firm_side_printed_keeper.step) · [E STEP](../E_extra_firm_side_printed_keeper.step) · [D archived mesh](https://github.com/arthow4n/vibe-modelling-3d/blob/bca684ea96c6d8c7403de1b0a75efbc2906a45b5/model/sunglasses_case/D_firm_side_printed_keeper.stl) · [E archived mesh](https://github.com/arthow4n/vibe-modelling-3d/blob/bca684ea96c6d8c7403de1b0a75efbc2906a45b5/model/sunglasses_case/E_extra_firm_side_printed_keeper.stl) | User printed D and E and found both satisfactory; E is the accepted mechanism baseline. |
| Final printable object(s) | Yes | [Case STEP](../sunglasses_case.step) · [Archived mesh](https://github.com/arthow4n/vibe-modelling-3d/blob/65969f9f7aa9ecfcf3f6eff5bab9758cd2644275/model/sunglasses_case/sunglasses_case.stl) | User printed the current reduced full case and reports that it works really well. Long-term fatigue and backpack durability remain untested. |

## Printing and assembly

- PETG, 0.4 mm nozzle, Qidi Q2C 270 × 270 × 256 mm build volume.
- Use your calibrated printer profile. The diagnostic check used 0.2 mm layers,
  5 perimeters, 8 top/bottom layers, 25% gyroid and a 5 mm brim, with supports off.
- Keep both hinged halves in their supplied relative positions. Keep the small
  keeper on its supplied side: rotating it upright recreates the tooth overhang.
- The full print layout is approximately 184.24 × 196.44 × 43.50 mm. Generated
  paths including the brim fit comfortably inside the safe bed. Diagnostic
  consumption is 225.90 g and estimated time 18 h 24 min; printer settings affect both.
- After cooling, remove the brim and gently free the hinges. Slide the keeper's
  narrow end (printed last, opposite the bed-facing end) into the open side of
  the front receiver until approximately flush. Its ramp faces up and flat
  retaining shoulder faces down. No rods, screws, glue or hinge assembly.
- Pull the loop outward to release before lifting the lid. Check seating and
  release on the empty case before putting the glasses inside.

The loop retains a 12 mm bridge supported by its two leaves. The keeper's
locking surface prints as a vertical perimeter rather than a hanging underside.
The source was evaluated and the complete layout sliced without supports or
warnings. These checks do not certify physical print quality.

## Source and verification

[Assembly inspection/checks](../assembly_checks.py) add named configurations and
explicit hinge, retention and prescribed-release diagnostics using the existing
geometry/placement functions. [Shared API qualification](../../../assembly_geometry/README.md)
preserves the accepted geometry, exports and physical observations; it does not
extend elastic or durability qualification.

`sunglasses_case.py` is the main entry point and defaults to the print pose.
Change `INNER_LENGTH`, `INNER_WIDTH` and `INNER_HEIGHT` to adjust the cavity;
do not scale the exported mesh to change case size. `e_closure.py` contains
the E interfaces in reference coordinates, with no export side effects.
`inspect_case_closed.py` displays the assembled pose without changing exports.

`verify_production_case.py` checks the E interfaces and hinges against the
retained coupon definitions, exercises an alternate 168 × 88 × 68 mm cavity,
and verifies the actual STEP/STL components. The symmetric geometry differences
for the transferred interfaces are zero. All three exported solids are valid,
all three mesh components are watertight and nondegenerate, and their individual
bounds and bed positions agree.

See the [production review](production_e_review/report.md),
[closure history](mechanism_history.md), and [provenance](provenance.md).
Current renders are in `renders/print/`, `renders/closed/` and `renders/verified/`.
Historical trial sources and artifacts remain in this directory; the closure
history identifies their superseded results.

Measured agent effort for the selected historical work is recorded in
[the token and timing notes](agent_effort.md). This supplements creator provenance;
its task and capture limits are explicit.

## Product verification

[verification.py](../verification.py) runs the existing case checks as independent
callable groups: component validity, requested cavity, closed fit, shell-only
hinge path, retention, prescribed release and keeper capture. Run
`./execute.py --threads 1 model/sunglasses_case/verification.py --variant accepted-e`;
stdout is JSON; `--check e.retention` focuses retention.
[Shared semantics](../../../product_verification/README.md).

User-intent IDs `case.cavity` and `case.operation` distinguish the explicitly
confirmed interior from satisfactory use. E is a challengeable implementation
choice. `case.keeper` is derived only for the inserted-keeper architecture;
`case.durability` remains physically UNKNOWN. D/E sample evidence stays scoped
to samples alongside the separate successful full-case report. Exact full-print
material/settings/hash remain unknown; intended PETG is not a measured property.
The [reviewed inventory](verification_sources.json) protects user intent and
invalidates physical transfer on source changes. A replacement or TPU fixture
cannot inherit full-case physical PASS merely by reusing geometry.

Source validation and geometry are retained. Construction and inspection now
have no export or notes-writing side effects. Publish the selected print layout
explicitly with `./evaluate_model.py model/sunglasses_case/sunglasses_case.py --export`.
`production_metrics()` returns the previous diagnostics without rewriting the
retained record. No new export/slice/solver work or physical result is implied. The retention strategy's
thresholds/path belong to its checker, not permanent user requirements.

Initial verification infrastructure contributor: GPT-6-based Codex; exact model variant/reasoning
effort not exposed; Codex shared-workspace API agent; OpenAI; no subagents. Historical
product attribution above is preserved.

Post-implementation review restored the original axial-lift retention witness
alongside rotational obstruction in one shared production/product callable, and
kept local print collision/envelope checks executable. A real keeper mutation
that preserves rotational overlap but removes axial overlap now fails retention.
This changes verification coverage only; builders, component placement and exports
are unchanged. The inventory records the reviewed assertion-only source transfer;
no new physical qualification is inferred.
