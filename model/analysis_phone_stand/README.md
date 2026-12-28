# Phone stand · rejected before printing

**Do not print V1, V2 or V3.** On 2026-12-26 the owner said the stand
didn't look useful and they would not print it. The smaller base and hidden
lock addressed earlier complaints, yet the overall design still gave them
no reason to make it. No specific mechanical cause or print failure was
reported. The engineering work below is historical. No revision is planned.

The last version aimed to hold a phone in portrait or landscape while
leaving room behind it for a ring or camera. A rear button was meant to
release the cradle so it could tilt to 45°, 60° or 75°. The 105 × 140 mm
base, sliding lock and cradle used four PETG parts in total, including
a split-tail pin. The TPU feet were optional.

![Portrait view of Phone Stand V3](renders/assembled/v3/inspect_v3_isometric.png)

---

<a id="at-a-glance-current-status--what-to-do-next"></a>

<details>
<summary>Retired stand · V3 files, assumed print settings and intended assembly</summary>

## Archived V3 files and assumptions

- V3 followed V1 (exposed gears) and V2 (oversized `224 × 246 mm` footprint).
  - CAD fit/motion checks, conditional solid-PETG FEA (fork deflection reduced to `0.904 mm`; deformable dog-lock contact checked), MyoArm rear-button reach screening, and reference OrcaSlicer smoke review are **complete**.
- **Historical layout**
  - **4-part PETG core** · [`phone_stand_v3.step`](phone_stand_v3.step) · [`phone_stand_v3.stl`](phone_stand_v3.stl) · [Python source](phone_stand_v3.py)
  - **Optional TPU feet:** [`phone_stand_v3_feet.step`](phone_stand_v3_feet.step) · [`phone_stand_v3_feet.stl`](phone_stand_v3_feet.stl)
  - **Archived slice** · PETG, `0.4 mm` nozzle, `0.2 mm` layers, 4 walls, 100% infill and supports. About 436 g including support material and 11 h on the QIDI Q2C. The statics assumed a 373 g solid stand. Neither those calculations nor the fork analysis establish a minimum infill.

---

## How V3 Assembles & Operates

![Editable V3 adjustment mechanism diagram](renders/concepts/v3_adjustment.png)

- **Views:** [Adjustment mechanism SVG](renders/concepts/v3_adjustment.svg) · [Side view](renders/assembled/v3/inspect_v3_right.png) · [Landscape view](renders/assembled/v3/inspect_v3_landscape_isometric.png)
- **Target phone & accessory clearance (`fit, cable and ring space`):**
  - Designed around a Pixel 7 Pro in a bulky case (`13 mm` thick, `85 × 170 mm`, `0.30 kg`) in both **portrait and landscape**.
  - **Charging cable gap:** Split lower ledges leave a `20 × 30 × 18 mm` central plug/cable passage (`63–74 mm` above the desk).
  - **Rear ring / camera clearance:** Open fork reserves `33 mm` depth behind the phone (`60 × 115 mm` portrait, `170 × 50 mm` landscape) so a `30 mm` rear hanging ring or camera bar sits completely clear of the outboard support pads.
- **One-pin assembly (no screws or glue):**
  1. Remove supports carefully from the base's rear slider/root channels and beneath the cradle pads ([support locations preview](notes/v3_support_review.png)).
  2. Slide the spring-slider into the base from the rear, position the fork cradle inside the base hood, and push the printed `8 mm` pin (`8.3 mm` bore) through the base, spring roots, slider slots, and cradle until its split tail snaps into capture.
- **Adjusting the angle (`45°`, `60°`, `75°`):**
  - Support the phone/cradle with one hand to unload the lock tooth, press the rear button forward (`3 mm` stroke), tilt to the desired angle, and release so the folded PETG springs return the dog into the pocket.

---

</details>

<a id="summary-of-engineering-improvements-in-v3"></a>

## What changed in V3

<a id="agreement-and-architecture-decisions"></a>
<a id="print-setup-and-remaining-physical-checks"></a>

The original [brief](HISTORY.md#confirmed-use-and-form-requirements)
called for watching and reading, occasional taps, charging and hand
adjustment. The owner authorized [proposal A](HISTORY_V2.md#compact-replacement-discussion--silhouettes-only).
The following comparisons concern the implementation of that proposal.

1. **105 × 140 mm pedestal** · Less than half the desk footprint of V2 (224 × 246 mm). The hood hides three index pockets. The layout used an upright base, side-printed cradle for continuous fork fibres, flat slider for in-plane spring bending and a flat pin.
2. **Fork Stiffness & Deformable Lock Contact ([`notes/v3_engineering.md`](notes/v3_engineering.md#analysis-and-verification)):** Deepening the fork sections behind the phone reduced modeled tip deflection under full phone load to **`0.904 mm`**, and two-body deformable contact FEA guided local reinforcement of the locking nose.
3. **Articulated Hand Reach Screen ([`notes/v3_engineering.md`](notes/v3_engineering.md#articulated-release-access)):** Replaced synthetic hand proxies with the MyoSim `MyoArm` biomechanical model to screen rear-button reach behind the tilted phone. A nearer shoulder setup achieves a collision-free button press witness, while nominal straight withdrawal and farther shoulder setups remain constrained/inconclusive—confirming that comfortable one- or two-hand operation is a physical test question (`UNKNOWN`).

---

## Print Status, Verification & Detailed Notes

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| **Test pieces** | N/A | None | Complete compact prototype tests assembly, spring return, and stability together; scaled miniatures do not qualify full-size clearances or loads. |
| **Final printable objects** | Unprinted, declined | `phone_stand_v3.step/.stl`, `phone_stand_v3_feet.step/.stl` | Usefulness rejected. Support cleanup, pin fit, spring return, lock seating, cable/ring clearance, tap wobble and desk grip were never physically qualified. |

### Reproduce Verification
```sh
./execute.py model/analysis_phone_stand/verification.py --variant v3-60-nominal
```

<a id="attribution"></a>

### Attribution
- **Design & Analysis:** Original repository CadQuery design and CalculiX/MuJoCo studies authored from user requirements; no external CAD copied. See [selected agent token/timing record](notes/agent_effort.md) and historical attribution in [`HISTORY.md`](HISTORY.md#attribution) and [`notes/v3_engineering.md`](notes/v3_engineering.md).

### Links to Deep Engineering Notes (Preserved Anchors)

<a id="analysis-and-verification"></a>
<a id="timeout-investigation-requested-by-the-user"></a>
<a id="contact-and-collision-qualification"></a>
<a id="evidence-integration-and-reproduction"></a>
<a id="imported-constraints-and-setup"></a>
<a id="results-and-sensitivity"></a>
<a id="articulated-release-access"></a>
<a id="qualification-and-interpretation"></a>
<a id="setup-and-collision-scope"></a>
<a id="evidence-integration-and-reproduction-1"></a>
<a id="historical-synthetic-release-access"></a>

- **V3 Structural, Contact & Kinematic Studies ([`notes/v3_engineering.md`](notes/v3_engineering.md)):**
  - [Analysis and verification (fork deflection & deformable lock contact)](notes/v3_engineering.md#analysis-and-verification)
  - [Articulated release access (MyoSim MyoArm reach study)](notes/v3_engineering.md#articulated-release-access) & [Historical synthetic release access](notes/v3_engineering.md#historical-synthetic-release-access)
  - [Timeout and solver progress investigation](notes/v3_engineering.md#timeout-investigation-requested-by-the-user)
- **Superseded Revisions (Rejected Before Printing):**
  - [`HISTORY_V2.md`](HISTORY_V2.md) — Revision 2 (`224 × 246 mm` base rejection and compact proposals `A`/`B`/`C`)
  - [`HISTORY.md`](HISTORY.md) — Revision 1 (exposed gear-sector stand and initial physical-analysis benchmarks)
