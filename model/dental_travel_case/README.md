# Earlier travel cases for an electric toothbrush and toothpaste

<a id="dental-travel-case"></a>

**Do not print the recessed lock or either box that uses it.** The
[slider was meant to withdraw a bolt](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-lock.html#view=drive-06)
so the lid could lift off. On 26 December 2026 the owner reported being
unable to operate the printed test box by hand. The next day the owner
confirmed the drawing and print were correct. The exact cause is unknown.

[Compare three unprinted alternatives](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#compare).
The [upright stand](../dental_cup/README.md) uses a push button to release
the cover and has its own [grip trials and lining](../dental_cup/print.md).
The [two pods](../dental_pods/README.md) open independently. The
[banded case](../dental_wrap/README.md) opens across the front.

<a id="try-the-lock-first"></a>
<a id="closure-redesign"></a>
<a id="current-revision"></a>

## Recessed lock on hold

- **[55 mm sample and feedback](notes/inset_mini.md#physical-feedback).**
  The nominal slice estimated 2 h 18 min and 84 g of PLA. A
  [round contact can foul the rim](notes/inset_mini.md#reaching-the-slider). The
  [motion drawing](renders/assembled/mini_lock/operation.png) illustrates
  how the lock was meant to work. A [partial slide can still catch](notes/inset_mini.md#can-a-tug-confirm-locking)
  in CAD. A tug alone cannot confirm full locking.
- **[Full-size case](notes/inset.md).** No reported print. It uses the same
  recessed grooves, spring and bolt, with the same two ties to trim and
  one-way installation. The case is sized for a 255 mm brush, toothpaste and
  [two L20 liner cups](../dental_travel_case_liner/notes/uniform_l20.md).

## Previous rotary box

A wheel on the side held the lid on the lined rotary box. The owner could
use it but found it too heavy. Its matte PLA lock teeth broke
during a lid lift. The earlier two-part repair addressed facecap and screw print
defects. [Physical report and prior repair record](notes/matte_rotary.md).

<a id="how-the-current-design-works"></a>

## Previous prototypes and held files

- The owner rejected the [sliding yoke (B1)](notes/slider_b.md) for bulk.
  There is no print or handling report.
- The printed PLA snap joint (C2) took too much effort to open and close.
  The owner suspected PETG would also be tight. Neither a PETG trial nor
  a complete smooth case was tested.
- The hinged cases (C6–C8) are discontinued. The short loop on C8 broke
  on the first push. Do not print these or the earlier M1–M5 sleeve designs.
- The [printed M1](notes/m1.md#full-box-print-feedback--2026-10-15) held both
  items, but the halves separated without pressing the release buttons.
  It had a 12 mm sleeve. The [78 mm guide](notes/m5.md) came later. The
  [M1 liner](../dental_travel_case_liner/README.md#historical-m1-s16-liner--retained-evidence)
  tore during installation.

<details>
<summary>Earlier snap closures, print setups and inconclusive side-load checks</summary>

<a id="smooth-c-grip-and-closure"></a>

## Historical Smooth C: Grip and Closure

The [smooth shell](short_lap_case_smooth.py) grew 1.6 mm wider and deeper
to 75.8 × 52.8 × 264 mm. It kept the contents space and guide dimensions,
with 1.2 mm backing behind the catches. The internal stop and mating
offsets differ from the wrap-grip and earlier 2 mm pairs. Keep the two
halves together. The [closed STEP](short_lap_case_smooth_assembled.step)
is for inspection only.

The [reference slice](notes/short_lap/profiles/process.json) used PETG,
a 0.4 mm nozzle, 0.2 mm layers, three configured wall loops, 7% adaptive
cubic infill, a 5 mm automatic brim and no supports. The body stood upright
(204 mm) and the cap rested on its roof (87 mm). Thick ends can have more
than three strokes. The intended grip kept the body underneath while the
cap lifted upright or diagonally. [CAD sections](renders/assembled/smooth_case_sections.svg)
and [design record](notes/smooth_exterior.md).

![Closed smooth C case, historical CAD on hold](renders/assembled/smooth/short_lap_case_smooth_assembled_isometric.png)

The cap ends `3 mm` above the body shoulder, exposing the continuous inner sleeve. Rounded opposing rim edges provide a place to grip without separate bands. Inside the cap, a tapered seat contacts the sleeve tip and prevents overclosing; the catch pockets remain at their original height. The cap covers `27 mm` of the unchanged `30 mm` sleeve.

![Actual smooth C seam and stop sections](renders/assembled/smooth_case_sections.png)

The end-wall bites increase from `0.6` to `0.75 mm`, with a 2 mm sleeve and stiffer broad walls; the relief-track construction remains. Rigid CAD checks establish seated clearance, independent catch obstruction and a clear sampled withdrawal path after the initial snap. Fresh C2 analysis predicts about **11 N aligned pull-apart** and **6.8 N closing**, using an uncalibrated PETG elastic model and no friction credit. The first C's thin sleeve had an optimistic pull bound of only 3 N, so it was strengthened. The final ordinary main walls and sleeve are 2 mm; both pieces must be updated together.

| Retention evidence | Current conclusion |
| --- | --- |
| Centered slow-pull / closing estimate | **11 N / 6.8 N** nominal; material/fit scenarios give 6.3–25 N pull, not guaranteed print limits. |
| One-end radial fixture | About **6 N**, not a freely rocking peel-release prediction. |
| Principal side-bearing comparison | About **30% / 56% less** widthwise/broad-face flexibility than the intermediate thin C. X point-value mesh variation is 11.6%; this is a comparative result, not a bag-impact pass. |
| Actual operation / accidental opening | **PLA sample too tight** to open and close; measured force and full-case bag retention remain unknown. |

[Force plot](renders/assembled/smooth_retention_force.svg) · [method, assumptions and primary research](notes/smooth_exterior.md#retention-check-authorization). Earlier thick-case force/contact numbers are not transferred to this model.

## Previous Wrap-Grip Design (Superseded Comparison)

### 1. Wraparound Grip Bands & Upright Opening (`grip_human.md`)

![Selected opening sequence](notes/grip_human/selected_opening.png)

Because the box holds a loose toothbrush and toothpaste tube, **open it upright or diagonally with the body underneath** so contents do not spill out:
1. **Support with the lower hand:** Wrap your lower hand around the body grip band (`-30 mm` below the seam, spanning `-40` to `-20 mm`). Its lower curved shoulder stops your hand from sliding down.
2. **Pull with the upper hand:** Wrap or pinch the cap grip band (`+55 mm` above the seam, spanning `+45` to `+65 mm`, `6 mm` clear of the snap-backing blend). Its upper curved shoulder gives your fingers a gentle slope to push upward against.
3. **Lift straight up:** The snap releases within the first `6 mm` of travel, the sleeve clears at `30 mm`, and a `90 mm` lift clears the top of the enclosed toothbrush.

- **Actual CAD cross-sections:** [SVG](notes/grip_human/finished_band_sections.svg) · [PNG](notes/grip_human/finished_band_sections.png)
- **Band placement comparison (`+40`, `+50`, `+55`, `+65 mm`):** [SVG](notes/grip_human/placement_comparison.svg) · [PNG](notes/grip_human/placement_comparison.png) · [Full placement & CAD record](notes/grip_human.md)

### 2. Three-Line (`1.2 mm`) Wall Construction vs. `2 mm` Control (`wall_comparison.md`)

![Wall sections, actual sliced strokes and material comparison](notes/wall_comparison/comparison.svg)

With a `0.4 mm` nozzle and 3 configured wall loops in OrcaSlicer, a `2 mm` wall actually slices as **5 extrusion strokes** (`183.3 g`, `5 h 01 m`). Thinning the main walls to **`1.2 mm`** produces **3 continuous extrusion strokes** (two `0.42 mm` outer walls + one `0.43 mm` center gap-fill line) with zero sparse infill, cutting filament use by **40.8% (`108.5 g`, `4 h 05 m`)**.
- To keep `1.2 mm` of solid backing behind the `0.6 mm` snap pockets without cutting slots through the shell, the thin cap adds two smooth `0.65 mm` exterior pads (`19 mm` wide with tangent cubic blends) over the end catches.
- [Full wall & comfort comparison record](notes/wall_comparison.md) · [Comfort blend details SVG](notes/wall_comparison/comfort.svg)

### 3. Short-Lap (`30 mm`) End-Wall Snaps & Sideways-Knock Findings (`short_lap.md`)

| Diagram | What it shows |
| --- | --- |
| [Actual CAD joint sections (`short_lap/sections.svg`)](notes/short_lap/sections.svg) | `30 mm` overlap (62% shorter than the [78 mm guide on M4 and M5](notes/m5.md)), `0.6 mm` opposed end-wall bumps, `0.10 mm` per-side guide clearance, and relief tracks that stop tooth drag after the initial `6 mm` snap. |
| [What was tried for sideways hits (`sideways_test_map.svg`)](notes/short_lap/sideways_test_map.svg) | Visual map of completed static checks vs. interrupted contact runs. **No physical drop tests or dynamic impact simulations were run.** |
| [What the `12.6 N` snapshot means (`sideways_result_explained.svg`)](notes/short_lap/sideways_result_explained.svg) | Under a static sideways push on the cap roof of `12.6 N` (~`1.3 kgf`, about the weight of a full `1.25 L` bottle), one end catch loses nearly all of its overlap (`0.028 mm` left) while the far catch stays hooked (`0.347 mm`). Whether a real bag bump pops the cap off requires a physical test with the printed case. |

- [Full short-lap mechanics & sideways-hit record](notes/short_lap.md)

---

</details>

<a id="all-deliverable-files-in-modeldental_travel_case"></a>

## Identify older case files

Use the table to match a past print to its design. None of these parts
belong to the [upright case](../dental_cup/README.md).

<details>
<summary>Retired layouts, variants and matching parts</summary>

| Variant / Phase | Status | Printable STEP / STL | Notes |
| --- | --- | --- | --- |
| **Covered keyed control kit** | **Historical control kit** | [STEP](rotary_covered_mechanism.step) · [STL](rotary_covered_mechanism.stl) | Same-shape facecap, keyed wheel and longer screw; [instructions](notes/covered_rotary.md). |
| **Conical wheel + screw** | **Previous exposed-wheel files; print status unknown** | [Wheel STEP](rotary_conical_wheel.step) · [screw STEP](rotary_conical_screw.step) | Matched 45° recess / flush hex-key head; body/cap/nut reusable. |
| **Previous exposed full rotary case** | **Superseded; unprinted** | [STEP](rotary_travel_case.step) · [STL](rotary_travel_case.stl) | Tighter guide, full-width keeper; [instructions](notes/rotary_case.md). |
| **50 mm open-ended trial** | **Printed in PLA; works, slightly loose** | [STEP](rotary_quick_test.step) · [STL](rotary_quick_test.stl) | Historical accepted body/cap/wheel baseline; the later conical pair addressed wheel printability. [Instructions](notes/quick_rotary.md). |
| **Coarse printed replacement pair** | **Included in successful complete PLA trial** | [STEP](rotary_printed_fasteners.step) · [STL](rotary_printed_fasteners.stl) | The conical pair reused this nut. Its wheel needs the matching conical screw. [Instructions](notes/quick_rotary.md). |
| Indexed spring sample | PLA shells printed; guide sliding rejected; old screw superseded | [Original STEP](rotary_index_test.step) · [STL](rotary_index_test.stl) | Guide bound with wheel removed; accidental chamber heating now suspected by user. Fine M6 screw also has a confirmed hollow CAD core. Superseded by the shorter trial. |
| **R1a swivel-tab trial** | **Printed; action works okay; exposed form rejected for final box** | [`rotary_r1_test.step`](rotary_r1_test.step) · [`.stl`](rotary_r1_test.stl) | Three printed parts + M3×12 + two M3 nuts; [instructions](notes/rotary_r1.md). |
| **B1 sliding-yoke trial (On hold)** | **Bulk rejected; print status unknown** | [`slider_b_test.step`](slider_b_test.step) · [`.stl`](slider_b_test.stl) | Three separate parts; short manual lock/unlock trial. |
| **Short PLA C2 joint trial** | **Printed in PLA; rejected for effort** | [`smooth_joint_test.step`](smooth_joint_test.step) · [`.stl`](smooth_joint_test.stl) | Open-ring 46/37 mm pair; local fit/action trial, not full-case force validation. |
| **Smooth C seam-grip case (On hold)** | **Full box unprinted; sample rejected** | [`short_lap_case_smooth.step`](short_lap_case_smooth.step) · [`.stl`](short_lap_case_smooth.stl) | Smooth sides, `3 mm` collar, internal stop; matching pair. |
| **Three-line wrap-grip case** | Superseded comparison (`Unknown` print status) | [`short_lap_case_three_line_grip.step`](short_lap_case_three_line_grip.step) · [`.stl`](short_lap_case_three_line_grip.stl) | `1.2 mm` walls, `+55/-30 mm` wrap bands, no seam notches. |
| **Three-line case (with old seam notches)** | Superseded comparison (`Unknown`) | [`short_lap_case_three_line.step`](short_lap_case_three_line.step) · [`.stl`](short_lap_case_three_line.stl) | Earlier `1.2 mm` pair before wrap-grip bands replaced seam notches. |
| **`2 mm` thick short-lap case** | Heavy control (`Unknown`) | [`short_lap_case.step`](short_lap_case.step) · [`.stl`](short_lap_case.stl) | `2.0 mm` walls (`183 g`), rounded seam notches, no wrap bands. |
| **Short-lap joint test crop (`2 mm`)** | Unprinted comparison | [`short_lap_joint_test.step`](short_lap_joint_test.step) · [`.stl`](short_lap_joint_test.stl) | `46 mm` cropped body + full `90 mm` `2 mm` cap. |
| **Printed `M1` slim box** | **Printed & usable shell**, weak retention (Superseded) | [`m1_case.step`](m1_case.step) · [`.stl`](m1_case.stl) | Printed 2026-10-15; fits brush + paste, but halves pull apart without pressing release buttons. |
| **Earlier discarded/historical files** | **Do not print** | See historical notes below | Hinged (`C6`–`C8`), `M2`–`M5`, `R1`–`R4`, cylinder, and initial two-lane clamshell. |

---

</details>

## Print Status & Verification Summary

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| **Test pieces** | R1a Yes — fit nice; older indexed shells tight; complete quick trial Yes — works, slightly loose | `rotary_quick_test.step` / `.stl` and `rotary_printed_fasteners.step` / `.stl`; [50 mm trial record](notes/quick_rotary.md) | Earlier PLA guide bound with wheel removed; overheating now suspected, unconfirmed. The quick trial held together. A tighter guide and wider keeper followed in CAD. Subsequently, wheel face-down overhang finish was rejected; the conical pair addresses it. Earlier: initial clip/socket worked (2026-10-14); M1 joint partly worked (2026-10-15); short wall snaps had high effort/noise and C8 hinge broke (2026-10-19). |
| **Inset mini** | Yes, identified by context | [Reference STEP](inset_mini.step) · [STL](inset_mini.stl) | [Hand operation failed](notes/inset_mini.md#physical-feedback). |
| **Inset full case** | Unknown | [STEP](inset_case.step) · [STL](inset_case.stl) | On hold. [Scope of the short trial](notes/inset.md#physical-validation). |
| **Previous rotary object** | **Yes — initially worked, later teeth broke** | `rotary_covered_case.step` plus `rotary_matte_repair.step` / `.stl` | The replacement pair initially worked (2026-10-23). The old wheel cap and screw have print-quality trouble in matte PLA and STEP import warnings. Later lid-lift failure supersedes the earlier success. M1 physically packed brush/paste diagonally but had weak retention. Old snap C and wrap-grip full cases remain unprinted. |

### Verification & Scope Limits

- **Historical covered rotary:** Continuous wraparound skirt, scalloped profile, spring clearance screens, keyed co-rotation with play/negative control, full-case lock paths and solid thread pass CAD checks. The control kit uses four walls/100% infill; actual key paths and short pocket roofs are reviewed. The support probe flags a small plug in one key pocket; the selected control print keeps supports off. Body/lid supports remain exterior. [Prior repair evidence and instructions](notes/matte_rotary.md#verification-and-remaining-limits). The case, cap and screw initially worked. Later physical feedback documented broken lock teeth.
- **Smooth C CAD:** Valid geometry; 20 actual wall/outline sections and six strengthened-sleeve sections, internal hard-seat contact and overclosing obstruction, six independent-catch witnesses, 13 sampled opening poses and individual brush/tube passages pass ([CAD record](notes/smooth_case/cad.json)). OrcaSlicer 2.4.2 accepts the matching layout with the stated profile, no notices and no generated support ([slice report](notes/smooth_case/print_review.json), [publication association](notes/smooth_case/publication.json)). The [verification report](notes/smooth_case/verification.json) keeps physical requirements UNKNOWN.
- **Previous wrap-grip evidence (historical):** Valid CadQuery geometry, 66 section thickness checks, individual brush (`30 mm`) and tube (`55 × 40 mm`) passage gauges, and OrcaSlicer 2.4.2 smoke slices (`0` notices, no supports, verified 3-stroke wall toolpaths) pass for `slim-short-lap-three-line-grip` ([report](notes/grip_human/finished_verification.json)).
- **Force & side evidence:** [Fresh pull model](notes/smooth_case/retention/final/pull.json) and [side-bearing comparison](notes/smooth_case/retention/final/side.json). Pull compliance is mesh-stable below 0.7% change. The X side point-value precision target remains INCONCLUSIVE; the stiffening decision is supported by consistently lower coarse/fine responses in both directions. Neither is printed-force or impact validation.
- **Historical physical limits:** The snap-C numerical forces were never validated on a full printed PETG case. The earlier joint and side checks cannot establish rotary lock strength or resistance to bag impacts.
- **Reproduce verification CLI:**
  ```sh
  ./execute.py --threads 1 model/dental_travel_case/verification.py --variant inset-pla
  ```

---

## Navigation: Detailed Engineering Notes & History

[Reusable historical C2 inspections](inspections.py) expose whole, seam and catch
sections through the [shared camera framework](../../cad_inspection/README.md).
These show how to reproduce views of the old snap joint. The recessed bolt
and upright kit use different closures.
[Inspection sheet](renders/framework/inspections_inspections/sheet.png) ·
[Resolved view receipt](notes/camera_framework.json).

All historical phases, negative results, and solver investigations are preserved in [`notes/`](notes/README.md):

1. **Earlier rotary locks, short sleeves and exterior grips**
   - [`notes/quick_rotary.md`](notes/quick_rotary.md) — 50 mm open-ended trial, separate print jobs, preserved fit and chamber-heating hypothesis.
   - [`notes/rotary_refinement.md`](notes/rotary_refinement.md) — compatible coarse printed pair, hollow-core diagnosis, preceding print feedback and evidence.
   - [`notes/rotary_r1.md`](notes/rotary_r1.md) — printed R1a action sample, qualitative success, hardware, operation and scoped evidence.
   - [`notes/smooth_exterior.md`](notes/smooth_exterior.md) — C selection and implementation, earlier SVG proposals, continuous cap exterior, exposed seam grip and internal stop.
   - [`notes/grip_human.md`](notes/grip_human.md) — Wraparound grip band placement (`+55 / -30 mm`), upright opening walkthrough, finished 3-line CAD sections, and retirement of the over-constrained MyoSim 4-finger search ([`notes/grip_human/native_search.md`](notes/grip_human/native_search.md)).
   - [`notes/wall_comparison.md`](notes/wall_comparison.md) — `2 mm` (5-stroke) vs. `1.2 mm` (3-stroke) wall comparison, local snap-backing pads, finger-slot edge rounding, and `A`/`B`/`C` & `B1`–`B4` grip concept SVGs.
   - [`notes/short_lap.md`](notes/short_lap.md) — Selection of `30 mm` overlap (`18`/`24`/`30 mm` comparison), sideways-hit deformable contact investigation (`12.6 N` snapshot), and practical stopping lessons.
2. **Earlier Wall-Snap Coupon Trials (Oct 17–19, 2026 — Superseded)**
   - [`notes/closure_short.md`](notes/closure_short.md) — Shortened wall-snap samples (two printed with high effort/noise before the `30 mm` full-case redesign).
   - [`notes/closure_pull.md`](notes/closure_pull.md) & [`notes/closure_research.md`](notes/closure_research.md) — `R1`–`R4` minimal wall-flexure specimens and `R1`/`R2` pull-force studies.
3. **Discarded Hinged Mini-Box Branch (Oct 17–19, 2026 — Discontinued)**
   - [`notes/spine.md`](notes/spine.md) (`C8` flush TPU spine — shortened loop broke on first push), [`notes/internal_hinge.md`](notes/internal_hinge.md) (`C7` internal pivot shelves — rejected before printing), [`notes/clamshell_exploration.md`](notes/clamshell_exploration.md) (`C6`).
4. **Printed `M1` Slim Box & Deep-Sleeve Revisions (Oct 14–16, 2026 — Superseded)**
   - [`notes/m1.md`](notes/m1.md) — Printed `M1` (`264 × 74.2 × 51.2 mm`, `78 mm` lap) build and physical feedback (usable shell, weak retention).
   - [`notes/m2.md`](notes/m2.md), [`notes/m3.md`](notes/m3.md), [`notes/m4.md`](notes/m4.md), [`notes/m5.md`](notes/m5.md) — Follow-up retention and space-recovery investigations on the `M1` architecture.
   - [`notes/slim_exploration.md`](notes/slim_exploration.md) & [`notes/cylinder.md`](notes/cylinder.md) — Initial slim concept selection and threaded cylinder alternative.
5. **Original Measured Two-Lane Clamshell & Provenance (Oct 13–14, 2026)**
   - [`notes/README.md`](notes/README.md) & [`notes/current_design.md`](notes/current_design.md) — User item measurements (`255 mm` brush, `160 × 55 × 40 mm` paste), initial `handle_clip` print feedback (`27.3 mm` bore / `25.4 mm` throat adjustment), and `R1`–`R3` rounded clamshell studies.
   - [`notes/provenance.md`](notes/provenance.md) & [`notes/agent_effort.md`](notes/agent_effort.md) — Model attribution and historical token/timing records.
