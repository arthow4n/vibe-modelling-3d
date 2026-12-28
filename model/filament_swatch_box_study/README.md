# Desk storage for filament sample cards

<a id="filament-swatch-storage--display-bases--15-card-archive-box"></a>
<a id="quiet-tpu-revision--svg-proposals-2026-10-05"></a>
<a id="filament-swatch-box--display-and-compact-archive"></a>
<a id="at-a-glance-what-works-what-to-print--what-to-ignore"></a>

Use the **15-card box** to store loose [filament samples](../filament_archive_swatch/filament_archive_swatch.scad).
Its continuous walls hold the cards together even when only one remains.
For viewing five cards separately, the [slotted display](#display) shares
the same cover and connector, but the cards can still tilt.

<a id="1-accepted-15-card-archive-box-archive-r2-a"></a>
<a id="archive-r2--four-printable-15-card-trials"></a>
<a id="physical-history-and-print-status"></a>

## What to print for the 15-card box

| Part | Files | How to use it |
| --- | --- | --- |
| Walled base (R2 A) | [STEP](archive_r2_walled_15.step) · [STL](archive_r2_walled_15.stl) · [Source](archive_r2_walled_15.py) | Print floor down. The 40 mm walls leave the top half of each card exposed. |
| Lift-off cover (G) | [STEP](cap_g_hood_5.step) · [STL](cap_g_hood_5.stl) | Print roof down. Use clear or translucent PETG to see the cards. |
| Optional joining key (I3) | [STEP](cap_i_grip_keys.step) · [STL](cap_i_grip_keys.stl) | Print flat. Use key 3 from the set to connect two bases. |

Use PETG, a 0.4 mm nozzle, 0.2 mm layers, two walls, 7% adaptive cubic
infill and no supports. Stand the 50 × 80 × 2 mm cards notch up in the
50.4 × 30.3 mm pocket. To join modules, put the ends of two bases together
on the desk and press the key in from above. The closed cover traps it.

**What the owner tried.** A single card stayed in place during browsing.
The box joined the five-card display (J4). With all 15 cards inside, the
base stayed attached when lifted by the cover. The [4 October 2026 report](notes/cap_comparison.md#archive-r2-a-print-report--2026-10-04)
covers that single box. It gives no load rating for a joined row or worn
parts. The actual settings, file hashes and key number were not reconfirmed.

![CAD comparison of the walled base, corner supports and side guides with three cards](renders/archive_corner_proposals/inspect_archive_corner_proposals_isometric.png)

<details>
<summary>Three unprinted alternatives to the walled base</summary>

The owner rejected the first design’s deep side cutouts before printing.
The four replacements share the 64 × 44.8 mm footprint. Only A was printed.

| Variant | Retaining Geometry | Status | Files (`.py` / `.step` / `.stl`) |
| --- | --- | --- | --- |
| A — Walled | Continuous 40 mm walls | Printed | See the walled base above |
| `B` — Slim | Four L-corners (`4 × 3 mm` returns) | Unprinted alternative | [`archive_r2_slim_15.py`](archive_r2_slim_15.py) · [`archive_r2_slim_15.step`](archive_r2_slim_15.step) · [`archive_r2_slim_15.stl`](archive_r2_slim_15.stl) |
| `C` — Corner | Four L-corners (`8 × 6 mm` returns) | Unprinted alternative | [`archive_r2_corner_15.py`](archive_r2_corner_15.py) · [`archive_r2_corner_15.step`](archive_r2_corner_15.step) · [`archive_r2_corner_15.stl`](archive_r2_corner_15.stl) |
| `D` — Side guides | Two side cheeks (`8 mm` returns) | Unprinted alternative | [`archive_r2_side_guides_15.py`](archive_r2_side_guides_15.py) · [`archive_r2_side_guides_15.step`](archive_r2_side_guides_15.step) · [`archive_r2_side_guides_15.stl`](archive_r2_side_guides_15.stl) |

- **Visuals & receipts:** [Comparison SVG](renders/concepts/archive_structure_options.svg) ([PNG](renders/concepts/archive_structure_options.png)) · [CAD checks](notes/archive_r2_checks.json) · [Corner support study](notes/archive_corner_support.json) · [Slice receipt A](notes/archive_r2_walled_review.json) ([B](notes/archive_r2_slim_review.json), [C](notes/archive_r2_corner_review.json), [D](notes/archive_r2_side_guides_review.json)).

</details>

<a id="2-five-card-display-bases-j4--k4"></a>
<a id="j4k4-recessed-upward-facing-grips--current-base-trials"></a>
<a id="display"></a>

## Five-card display with separate slots

The owner preferred **J4** for its firmer grip. Both printed bases have
useful finger recesses. The joining key works at both ends of J4, but
seated cards still tilt slightly. Extra space at the bottom is a possible
cause. K4 holds the cards more loosely and stops the key at only one end.
The owner [deferred both fixes](notes/cap_comparison.md#j4k4-print-report--2026-10-04).

![Closed appearance of J4/K4 with upward-facing side grip recesses](renders/recessed_grip_assembled/inspect_recessed_grip_isometric.png)

- **Files:**
  - **`J4` (Preferred — broad spring follower):** [`cap_j4_base_5.step`](cap_j4_base_5.step) · [`cap_j4_base_5.stl`](cap_j4_base_5.stl) · [`cap_j4_base_5.py`](cap_j4_base_5.py)
  - **`K4` (Domed shoulder follower):** [`cap_k4_base_5.step`](cap_k4_base_5.step) · [`cap_k4_base_5.stl`](cap_k4_base_5.stl) · [`cap_k4_base_5.py`](cap_k4_base_5.py)
- **How the recessed grip works:** Two `18 mm` long × `2.2 mm` deep side recesses sit inside the `64 × 44.8 mm` footprint above a `2 mm` floor. Reach a fingertip edge into the `3 mm` side gap below the closed `G` hood to hold the base down while lifting the hood ([access cross-section](renders/recessed_grip_section/inspect_recessed_grip_section_front.png)).

<a id="requirements-to-preserve"></a>

### Core Requirements to Preserve (If Display Work Resumes Later)
- Store the [cards vertically](swatch_reference.py) with the notch at the top, fully enclosed by the `G` hood.
- Keep seated display cards upright and aligned even when only 1–3 slots are occupied; funnel card insertion from both X and Y so thin cards do not catch on narrow slot edges.
- Maintain `64 × 44.8 mm` base compatibility with the accepted `G` hood and `I3` joiner key.

<a id="print-status-verification--attribution"></a>
<a id="damped-prototype-print-feedback-and-svg-exploration-2026-10-06"></a>
<a id="tpu-damping-discontinued-2026-10-06"></a>

## Why the other keys and covers were retired

- The early D, H and I trials included small test pieces. The H key was
  too loose. The owner chose [key 3 from set I](notes/development_record.md#i--printed-replacement-key-result).
  The full display bases and archive box were tried directly.
- The [single-wall vase print (V1)](notes/cap_comparison.md#v1-print-and-recessed-grip-feedback)
  held the base, but squeezing one side made another bulge and the cover
  popped and crackled. Keep the standard PETG cover.
- The [noise reduction trials](notes/development_record.md#tpu-damping-discontinued-2026-10-06)
  ended on 6 October 2026. The printed Q1F insert joined successfully
  but still made too much sliding noise. The top felt loose and the
  contrasting bands were visible. A full TPU cover was quieter but still
  too loud and distorted near the top. The owner ended this work.

<a id="product-verification"></a>

### Automated Product Verification
To reproduce the discontinued TPU trials, run
`./execute.py --threads 2 model/filament_swatch_box_study/verification.py --variant q1f`
(or `q1`, `q1f-tpu-hood`, `replacement-fixture`). The verification plan preserves user requirement IDs (`swatch.storage`, `swatch.open`, `swatch.join`, `swatch.quiet`, `swatch.appearance`, `swatch.upper-fit`) and recorded physical outcomes (`PASS` on `A`/`G`/`I3` storage and `Q1F` joining; `FAIL` on `Q1F` noise/appearance/upper-fit) while keeping the discontinuation directive explicit ([`notes/verification_sources.json`](notes/verification_sources.json)).

<a id="attribution"></a>

### Attribution
- **Primary CAD & Engineering:** Primary language model **GPT-6.1 Sol**, reasoning effort **high** (user-provided); Codex harness in shared repository workspace; provider OpenAI; no subagents. Swatch card dimensions derive from the user-supplied [`filament_archive_swatch`](../filament_archive_swatch/README.md) SCAD model.
- **Quiet TPU & Verification Phases:** GPT-6-based Codex (exact runtime variant/effort not exposed); OpenAI; no subagents. Orca profile snapshots in [`notes/quiet_q1_profiles/`](notes/quiet_q1_profiles/ATTRIBUTION.md) are [AGPL-3.0](notes/quiet_q1_profiles/LICENSE.txt).
- **Effort & Performance Records:** [Selected token/timing record](notes/agent_effort.md) · [Archive reflection & memory policy review](../../performance/reviews/2026-10-04-152419-archive-reflection-and-memory-policy.md) ([shared RAM controls removed](../../performance/reviews/2026-10-04-163751-shared-memory-controls-removed.md)).

---

## Navigation: Detailed History & Superseded Designs

All historical phases, print reports, and retired prototypes live in [`notes/cap_comparison.md`](notes/cap_comparison.md) and [`notes/development_record.md`](notes/development_record.md) (anchors below are preserved for automated verification provenance):

<a id="three-directions-for-discussion"></a>
<a id="three-directions-for-discussion--retained-concept-history"></a>
<a id="named-assembly-engineering-2026-10-06"></a>
<a id="quiet-tpu-revision--q1f-with-the-accepted-exterior-2026-10-05"></a>
<a id="quiet-tpu-revision--q1-prototype-2026-10-05"></a>
<a id="archive-r1--rejected-before-printing-retained-history"></a>
<a id="j3k3-upward-facing-ledges--rejected-before-printing"></a>
<a id="preserved-j2k2-card-support-revisions"></a>
<a id="historical-jk-files--preserve-the-rejected-bases"></a>
<a id="v1-single-wall-vase-hood--additional-transparency-trial"></a>
<a id="k--existing-dome-shoulder-with-less-seated-spring-bend"></a>
<a id="j--centered-broader-card-panels"></a>
<a id="i--printed-replacement-key-result"></a>
<a id="h--connector-without-a-handle"></a>
<a id="g--retained-modular-five-card-proof"></a>
<a id="f--smooth-exterior-hood"></a>
<a id="e--thin-hood-and-matching-base"></a>
<a id="earlier-thin-hood--e"></a>
<a id="historical-matched-prototype--d"></a>
<a id="printed-reference--d"></a>
<a id="earlier-cap-alternatives"></a>
<a id="seating-and-handling"></a>
<a id="print-and-test"></a>
<a id="decisions-and-evidence"></a>

- **Archive & Display Comparisons ([`notes/cap_comparison.md`](notes/cap_comparison.md)):**
  - [Archive R2 A print report (2026-10-04)](notes/cap_comparison.md#archive-r2-a-print-report--2026-10-04) & [Four retaining forms (`A`–`D`)](notes/cap_comparison.md#archive-r2--four-retaining-forms)
  - [J4/K4 print report (2026-10-04)](notes/cap_comparison.md#j4k4-print-report--2026-10-04) & [J/K print feedback and revisions](notes/cap_comparison.md#jk-print-feedback-and-revisions)
- **Full Chronological Development Record ([`notes/development_record.md`](notes/development_record.md)):**
  - [TPU damping discontinued, 2026-10-06](notes/development_record.md#tpu-damping-discontinued-2026-10-06) & [Damped prototype print feedback and SVG exploration, 2026-10-06](notes/development_record.md#damped-prototype-print-feedback-and-svg-exploration-2026-10-06)
  - [Named assembly engineering, 2026-10-06](notes/development_record.md#named-assembly-engineering-2026-10-06)
  - [Quiet TPU revision — Q1F with the accepted exterior, 2026-10-05](notes/development_record.md#quiet-tpu-revision--q1f-with-the-accepted-exterior-2026-10-05) & [Q1 prototype, 2026-10-05](notes/development_record.md#quiet-tpu-revision--q1-prototype-2026-10-05)
  - [Archive R1 — rejected before printing](notes/development_record.md#archive-r1--rejected-before-printing-retained-history) & [J3/K3 upward-facing ledges — rejected before printing](notes/development_record.md#j3k3-upward-facing-ledges--rejected-before-printing)
  - [Preserved J2/K2 card-support revisions](notes/development_record.md#preserved-j2k2-card-support-revisions), [V1 single-wall vase hood](notes/development_record.md#v1-single-wall-vase-hood--additional-transparency-trial), and earlier iterations [K](notes/development_record.md#k--existing-dome-shoulder-with-less-seated-spring-bend), [J](notes/development_record.md#j--centered-broader-card-panels), [I](notes/development_record.md#i--printed-replacement-key-result), [H](notes/development_record.md#h--connector-without-a-handle), [G](notes/development_record.md#g--retained-modular-five-card-proof), [F](notes/development_record.md#f--smooth-exterior-hood), [E](notes/development_record.md#earlier-thin-hood--e), [D](notes/development_record.md#printed-reference--d), and [physical history](notes/development_record.md#physical-history-and-print-status).
