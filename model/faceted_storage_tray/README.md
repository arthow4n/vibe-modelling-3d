# Square storage tray with faceted sides

<a id="faceted-tray-eight-narrower-patterns"></a>

**For the tray the owner printed, use H Soft** ([STEP](variants/h_soft/h_soft.step) · [STL](variants/h_soft/h_soft.stl)).
It has a smooth interior 220 mm across and 34 mm deep, rounded corners
and 12 shallow facets along each side. The owner reported that it works
well. No other finish has a print report.

The files named `faceted_storage_tray` at the top level contain **C Slender**,
the visual reference. Its facets project 2.4 mm, twice the 1.2 mm relief
of H Soft. Both [print open side up](#shared-dimensions-and-print-plan).

## Options and files

The [plain tray](../storage_tray/README.md) is unchanged. The earlier
six-panel design in commit `67526b0` had nearly square panels (27.3 × 27 mm).
All eight patterns below keep the 27 mm height and narrow the panels.
The [comparison sheet](renders/print/comparison.png) shows shaded and
front views of the exported meshes under the same lighting.

![Eight rendered wall patterns at the same scale](renders/print/comparison.png)

To compare finishes start with the sheet above. H and C isolate relief depth. C and F compare a pointed peak with a long ridge at the same spacing and relief. A–E vary spacing. For unresolved questions about reflected light or feel, use the relevant [full-scale exterior samples](#full-scale-exterior-test-pieces). All eight patterns remain available as samples and complete trays.

| Version | Panels per side | Panel width × height, mm | Relief, mm | Visual intention | Files |
| --- | --- | --- | --- | --- | --- |
| A Airy | 8 | 20.5 × 27 | 2.4 | More open spacing | [STL](variants/a_airy/a_airy.stl) · [STEP](variants/a_airy/a_airy.step) · [Preview](variants/a_airy/iso.png) |
| B Narrow | 10 | 16.4 × 27 | 2.4 | Gentle narrowing | [STL](variants/b_narrow/b_narrow.stl) · [STEP](variants/b_narrow/b_narrow.step) · [Preview](variants/b_narrow/iso.png) |
| C Slender | 12 | 13.7 × 27 | 2.4 | Tall facets, root export | [STL](variants/c_slender/c_slender.stl) · [STEP](variants/c_slender/c_slender.step) · [Preview](variants/c_slender/iso.png) |
| D Fine | 16 | 10.2 × 27 | 2.4 | Fine vertical rhythm | [STL](variants/d_fine/d_fine.stl) · [STEP](variants/d_fine/d_fine.step) · [Preview](variants/d_fine/iso.png) |
| E Dense | 20 | 8.2 × 27 | 2.4 | Densest triangular texture | [STL](variants/e_dense/e_dense.stl) · [STEP](variants/e_dense/e_dense.step) · [Preview](variants/e_dense/iso.png) |
| F Long Ridge | 12 | 13.7 × 27 | 2.4 | Long crystal-like ridges | [STL](variants/f_long_ridge/f_long_ridge.stl) · [STEP](variants/f_long_ridge/f_long_ridge.step) · [Preview](variants/f_long_ridge/iso.png) |
| G Fine Ridge | 16 | 10.2 × 27 | 2.4 | Fine elongated ridges | [STL](variants/g_fine_ridge/g_fine_ridge.stl) · [STEP](variants/g_fine_ridge/g_fine_ridge.step) · [Preview](variants/g_fine_ridge/iso.png) |
| H Soft | 12 | 13.7 × 27 | 1.2 | Shallower facets, printed | [STL](variants/h_soft/h_soft.stl) · [STEP](variants/h_soft/h_soft.step) · [Preview](variants/h_soft/iso.png) |

Every variant has its own small `.py` entry point beside its exports. They call the shared [parametric builder](faceted_storage_tray.py). `build_tray(wall_panels=..., facet_relief=..., ridge_fraction=...)` controls pattern density, depth and peak form. F/G extend the peak into a 12.15 mm vertical ridge; their side faces and triangular ends give the elongated appearance. All other options have point peaks. The ridges remain shallow surface relief.

The root [STL](faceted_storage_tray.stl) and [STEP](faceted_storage_tray.step) are byte-identical copies of C. [Default preview](renders/print/shaded_preview.png) and [CAD edge view](renders/print/view_tray_isometric.png) show C. No mixed layouts or multi-tray print jobs are supplied.

## Shared dimensions and print plan

- Interior: **220 × 220 mm between straight walls**, 28 mm corner radius, 34 mm depth. Rounded corners reduce corner clearance; the 4 mm floor blend reduces the flat central floor span to 212 mm.
- Overall: **238 × 238 × 38 mm** for A–E/H and default C. F/G are **240.05 × 240.05 × 38 mm** because their extended ridges reach farther outward.
- Floor 4 mm; straight rim wall 4 mm before rounding; minimum nominal corner chord thickness approximately 2.91 mm. Rim fillet 0.8 mm, underside chamfer 0.6 mm, upper border 2 mm.
- One solid each, millimetres, XY centred at zero, underside at Z=0. Matching STEP/STL print placement. No assembly.

Print open side up, flat underside down. Reference assumptions: PLA, 0.4 mm nozzle, 0.2 mm layers, four perimeters, five top/bottom layers, 20% gyroid infill, no supports/skirt/brim. Use your machine's own material profile; reference inspection G-code is not a printer job. All eight full trays passed the original 250 × 250 × 250 mm review limit; the repository's current Qidi Q2C default is 270 × 270 × 256 mm. Recheck any generated brim against the selected printer profile.

Broad bed contact supports ordinary tabletop storage. Smooth interior walls and floor blends preserve insertion, retrieval and cleaning. Exterior facet edges are deliberately crisp; the rim remains rounded. Point-peak relief develops over 13.5 mm of height; ridge relief develops over 7.425 mm at each end. These have supporting material beneath them, with no floating ornaments, roofs or trapped supports. Walls accommodate multiple extrusion paths. The narrowest panel is 8.2 mm wide, comfortably above nozzle scale. Layer direction, large-floor warping, texture feel and strength with real contents remain physical uncertainties.

## Full-scale exterior test pieces

Each option now has a small coupon cut from the centre of a straight side. Every coupon uses the same **50 mm-wide × 40 mm-deep × 38 mm-high crop window** and retains the production wall, relief, lower shoulder, rim, floor thickness and print direction at 1:1 scale. The printable solid is 50 × 38 mm across the comparison face. A–E/H occupy 36 mm front-to-back; F/G occupy 37.025 mm because their ridges intentionally project 1.025 mm farther. This is the surface difference being tested, not a change in sampling scale.

Print flat underside down, exactly as supplied, with the same material, layer height and perimeter settings across the comparison. No supports are required. Compare facet scale, ridge shape, reflected light, layer texture and hand feel. These pieces do not test the complete tray's large-floor warping, overall stiffness, capacity or corner appearance.

| Version | Print files | Views | Reference PLA / time |
| --- | --- | --- | --- |
| A Airy | [STL](test_pieces/a_airy/a_airy_coupon.stl) · [STEP](test_pieces/a_airy/a_airy_coupon.step) · [source](test_pieces/a_airy/a_airy_coupon.py) | [exterior](test_pieces/a_airy/renders/a_airy_coupon_isometric_back.png) · [interior](test_pieces/a_airy/renders/a_airy_coupon_isometric.png) | 15.26 g / 1h 14m |
| B Narrow | [STL](test_pieces/b_narrow/b_narrow_coupon.stl) · [STEP](test_pieces/b_narrow/b_narrow_coupon.step) · [source](test_pieces/b_narrow/b_narrow_coupon.py) | [exterior](test_pieces/b_narrow/renders/b_narrow_coupon_isometric_back.png) · [interior](test_pieces/b_narrow/renders/b_narrow_coupon_isometric.png) | 15.32 g / 1h 15m |
| C Slender / root default | [STL](test_pieces/c_slender/c_slender_coupon.stl) · [STEP](test_pieces/c_slender/c_slender_coupon.step) · [source](test_pieces/c_slender/c_slender_coupon.py) | [exterior](test_pieces/c_slender/renders/c_slender_coupon_isometric_back.png) · [interior](test_pieces/c_slender/renders/c_slender_coupon_isometric.png) | 15.31 g / 1h 15m |
| D Fine | [STL](test_pieces/d_fine/d_fine_coupon.stl) · [STEP](test_pieces/d_fine/d_fine_coupon.step) · [source](test_pieces/d_fine/d_fine_coupon.py) | [exterior](test_pieces/d_fine/renders/d_fine_coupon_isometric_back.png) · [interior](test_pieces/d_fine/renders/d_fine_coupon_isometric.png) | 15.37 g / 1h 15m |
| E Dense | [STL](test_pieces/e_dense/e_dense_coupon.stl) · [STEP](test_pieces/e_dense/e_dense_coupon.step) · [source](test_pieces/e_dense/e_dense_coupon.py) | [exterior](test_pieces/e_dense/renders/e_dense_coupon_isometric_back.png) · [interior](test_pieces/e_dense/renders/e_dense_coupon_isometric.png) | 15.31 g / 1h 15m |
| F Long Ridge | [STL](test_pieces/f_long_ridge/f_long_ridge_coupon.stl) · [STEP](test_pieces/f_long_ridge/f_long_ridge_coupon.step) · [source](test_pieces/f_long_ridge/f_long_ridge_coupon.py) | [exterior](test_pieces/f_long_ridge/renders/f_long_ridge_coupon_isometric_back.png) · [interior](test_pieces/f_long_ridge/renders/f_long_ridge_coupon_isometric.png) | 15.38 g / 1h 15m |
| G Fine Ridge | [STL](test_pieces/g_fine_ridge/g_fine_ridge_coupon.stl) · [STEP](test_pieces/g_fine_ridge/g_fine_ridge_coupon.step) · [source](test_pieces/g_fine_ridge/g_fine_ridge_coupon.py) | [exterior](test_pieces/g_fine_ridge/renders/g_fine_ridge_coupon_isometric_back.png) · [interior](test_pieces/g_fine_ridge/renders/g_fine_ridge_coupon_isometric.png) | 15.45 g / 1h 16m |
| H Soft | [STL](test_pieces/h_soft/h_soft_coupon.stl) · [STEP](test_pieces/h_soft/h_soft_coupon.step) · [source](test_pieces/h_soft/h_soft_coupon.py) | [exterior](test_pieces/h_soft/renders/h_soft_coupon_isometric_back.png) · [interior](test_pieces/h_soft/renders/h_soft_coupon_isometric.png) | 15.05 g / 1h 13m |

## Verification and reproducibility

All eight were built through CadQuery MCP and exported as STEP/STL from the same solid. [build_exploration.py](notes/build_exploration.py) checks interior wall positions, sampled section thicknesses and symmetry in the exported STEP. [Build summary](notes/exploration_build.json) records individual bounds. Versions: CadQuery 2.8.0, OCP 7.9.3.1.1, Python 3.12.14, server 0.2.0. Each `checks.json` records the configuration, custom geometry measurements and source/builder hashes. The final default source also rebuilt successfully through the CAD view entry point.

For every alternative:

- The final exported STEP has the expected interior wall positions, sampled section thicknesses and symmetry.
- Exported interior wall planes verified at X/Y = ±110 mm.
- Sampled horizontal wall separations at Z=9, 20, 30 and 37 mm all exceed 2.8 mm; the smallest sample is approximately 2.91 mm. These are sampled section distances, not a global minimum claim.
- Final STEP symmetric-difference volume was 0.0 mm³ for 90° rotation and reflection across X=Y, under a 0.01 mm³ threshold. This checks matching corners, matching sides and diagonal mirror symmetry of the complete solid including fillets.
- PrusaSlicer 2.9.6 generated fresh nonempty deposited toolpaths, zero supports, no notices and no repairs reported in the inspected logs. All deposited footprints fit the practical envelope: A–E around 6.001–243.999 mm, F/G 4.992–245.008 mm, H 6.010–243.990 mm on each centred axis; height 38 mm.

One [reference profile](notes/review.ini) was used throughout. [Slice runner](notes/slice_exploration.py) records a separate command, hashes and report under each variant. Root C reuses C's export/slice evidence because its actual file hashes match. Estimates below are reference-profile results, not predictions for the user's machine.

| Version | PLA estimate | Time estimate | Evidence |
| --- | --- | --- | --- |
| A Airy | 317.08 g | 1d 1h 53m 55s | [Geometry checks](variants/a_airy/checks.json) · [Slice](variants/a_airy/slice_review/summary.json) |
| B Narrow | 317.25 g | 1d 1h 55m 47s | [Geometry checks](variants/b_narrow/checks.json) · [Slice](variants/b_narrow/slice_review/summary.json) |
| C Slender | 317.47 g | 1d 2h 2m 22s | [Geometry checks](variants/c_slender/checks.json) · [Slice](variants/c_slender/slice_review/summary.json) |
| D Fine | 317.84 g | 1d 2h 6m 9s | [Geometry checks](variants/d_fine/checks.json) · [Slice](variants/d_fine/slice_review/summary.json) |
| E Dense | 318.21 g | 1d 2h 10m 48s | [Geometry checks](variants/e_dense/checks.json) · [Slice](variants/e_dense/slice_review/summary.json) |
| F Long Ridge | 318.75 g | 1d 2h 6m 40s | [Geometry checks](variants/f_long_ridge/checks.json) · [Slice](variants/f_long_ridge/slice_review/summary.json) |
| G Fine Ridge | 319.60 g | 1d 2h 12m 3s | [Geometry checks](variants/g_fine_ridge/checks.json) · [Slice](variants/g_fine_ridge/slice_review/summary.json) |
| H Soft | 313.83 g | 1d 1h 26m 42s | [Geometry checks](variants/h_soft/checks.json) · [Slice](variants/h_soft/slice_review/summary.json) |

The saved [comparison sheet](renders/print/comparison.png) uses the actual STL files with identical lighting and camera settings. Its historical renderer is at [compare.py](notes/preview_renderer/compare.py). The sheet and C's CAD edge view were inspected for proportion, continuity, cavity and rim; images do not establish physical finish.

The coupons were built and exported together through CadQuery MCP using [build_coupons.py](notes/build_coupons.py); [coupon_build.json](notes/coupon_build.json) and each coupon's `checks.json` record the configuration, final dimensions and source/builder hashes. Matching final views were generated from each source. [slice_coupons.py](notes/slice_coupons.py) then produced fresh PrusaSlicer 2.9.6 toolpaths for all eight with the same reference profile: zero supports, no notices or repairs, and approximately 15.05–15.45 g PLA. These are reference-profile results, not predictions for the user's printer.

## Physical print status

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Exterior test pieces (A–H) | Unknown | `test_pieces/*/*_coupon.stl`, matching STEP/source files | No user print report; compare 1:1 facet appearance and feel. Coupons do not establish full-tray flatness or stiffness. |
| Default final printable object (C copy) | Unknown | `faceted_storage_tray.stl`, `faceted_storage_tray.step` | No user print report; same geometry as C below. |
| A Airy — final printable object | Unknown | `a_airy.stl`, `a_airy.step` | No user print report; check appearance, feel, flatness and stiffness. |
| B Narrow — final printable object | Unknown | `b_narrow.stl`, `b_narrow.step` | No user print report; check appearance, feel, flatness and stiffness. |
| C Slender — final printable object | Unknown | `c_slender.stl`, `c_slender.step` | No user print report; check appearance, feel, flatness and stiffness. |
| D Fine — final printable object | Unknown | `d_fine.stl`, `d_fine.step` | No user print report; check appearance, feel, flatness and stiffness. |
| E Dense — final printable object | Unknown | `e_dense.stl`, `e_dense.step` | No user print report; check appearance, feel, flatness and stiffness. |
| F Long Ridge — final printable object | Unknown | `f_long_ridge.stl`, `f_long_ridge.step` | No user print report; check appearance, feel, flatness and stiffness. |
| G Fine Ridge — final printable object | Unknown | `g_fine_ridge.stl`, `g_fine_ridge.step` | No user print report; check appearance, feel, flatness and stiffness. |
| H Soft — final printable object | Yes | `h_soft.stl`, `h_soft.step` | User printed the faceted square tray and reports that it works well. No further physical checks reported. |

## Attribution

Primary model: GPT-6-based Codex agent; exact runtime variant and reasoning effort not exposed. Harness: Codex/API coding environment. Provider: OpenAI. No subagents. Exterior coupon addition: Codex based on GPT-5; exact runtime variant and reasoning effort not exposed; provider OpenAI; no subagents. Derived from the approved tray whose primary model was GPT-6 Astra, low reasoning effort (user-supplied attribution), and the subsequent decorative variant. The user supplied the original reference photograph; its creator/licence are unknown and no photograph authorship or relicensing is claimed.

Measured agent effort for the selected historical work is recorded in
[the token and timing notes](notes/agent_effort.md). This supplements creator provenance;
its task and capture limits are explicit.
