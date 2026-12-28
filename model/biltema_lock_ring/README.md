# Biltema U-lock anti-rattle rings

<a id="at-a-glance"></a>

A flexible ring fits over one leg of the [Biltema 19.5 cm U-lock (27-0643)](https://www.biltema.se/cykel-elcykel/cykeltillbehor/cykellas/bygellas-195-cm-2000044596)
to take up play between the shackle and lock body. Three flexible strips
grip the shaft. If the ring is too tall, the lock may be hard to release
or fail to engage fully.

**Start with the engraved 8.5 mm ring** ([STEP](grip_85.step) · [STL](grip_85.stl)).
The owner said this height seemed to work well enough. Both short rings
were printed, but the 8.6 mm ring has no separate fit verdict. The 8.8 mm
grip made release difficult. Do not repeat that trial.

**[Check both legs off the bicycle](#one-ring-at-a-time-off-the-bicycle).**
Fit just one ring on the previously tested free leg. Leave the opposite leg
bare. Remove the ring if either leg takes extra effort to seat, engagement
is uncertain or release changes. Keep TPU out of the lock opening.

The [8.3 mm version](grip_83.step) is an **unprinted comparison**. It
shortens the straight middle by 0.20 mm and retains both ramps, the
body-side recess and the same radial grip. The revised 8.8 mm plain
ring has a different bore and could still hinder release.

| Bench trials | STEP | Sliced STL | Source |
| --- | --- | --- | --- |
| [Plain Ø16.00 × 8.8 mm](renders/print/biltema_lock_ring_isometric.png) | [Plain](biltema_lock_ring.step) | [Plain](biltema_lock_ring.stl) | [Plain](biltema_lock_ring.py) |
| Two rings, 8.6 left and 8.5 right | [Pair](short_pair.step) | [Pair](short_pair.stl) | [Layout](short_pair.py) |
| 8.3 mm trial | [8.3](grip_83.step) | [8.3](grip_83.stl) | [8.3](grip_83.py) |
| [8.5 mm preview](renders/print/grip_85.png) | [8.5](grip_85.step) | [8.5](grip_85.stl) | [8.5](grip_85.py) |
| [8.6 mm preview](renders/print/grip_86.png) | [8.6](grip_86.step) | [8.6](grip_86.stl) | [8.6](grip_86.py) |

Use one file at 100%, bore upright. QIDI Q2C, TPU 95A trial profile, 0.4 mm nozzle, Classic two walls, 7% adaptive cubic, supports off. Use 0.20 mm layers for the 8.8 mm rings. For engraved rings and bench coupons use **0.20 mm first layer and 0.10 mm thereafter**. Check the sliced top matches the chosen height (8.30, 8.50 or 8.60 mm). A uniform 0.20 mm step cannot reproduce this comparison.

![8.6 on the left and 8.5 on the right](renders/print/short_pair.png)

Dark shading highlights the engraved recesses. Both rings print in a single material. The [shared builder](short_grip.py) keeps the original grip cross-section and both ramps, trimming the straight middle. See [CAD measurements, sliced lettering and print settings](notes/short_trials.md).

The 8.3 mm CAD was checked in locked CadQuery 2.8.0 for the 8.30 mm height, 24.80 mm outer diameter, three grip strips, both ramps, exit recess and the exterior digit. The 8.5 and 8.6 solids are unchanged. OrcaSlicer 2.4.2 accepted the centred STL using the Q2C 0.4 mm, TPU 95A, 0.20 mm first and 0.10 mm subsequent layers, two walls and 7% adaptive cubic; 82 layers ended at Z = 8.30 mm. The target run had supports off and no plate warning; the matching automatic tree-support probe generated none. An alternate normal-support probe on the preliminary mesh did generate supports, so this is not a blanket result for other support settings. The managed evaluator worker could not start in this sandbox; CAD was run in the locked environment and the STL sliced directly. No physical fit or Orca GUI STEP import verified.

## Fit dimensions

The revised plain ring and circular off-lock samples have a true Ø16.00 mm bore.
The grips use that same shaft reference, with the three strips touching a
centred Ø15.30 mm circle before fitting.

The shaft was reported as approximately Ø16 mm. Its exact diameter, free-end envelope and cooled print dimensions are unknown. The [shared dimensions](ring_dimensions.py) keep the outside of the main rings fixed at Ø24.8 mm independently of the inner reference.

| Part | Free CAD geometry | Change from revision `c883f33` |
| --- | --- | --- |
| Plain and left part of the 8.8 comparison | Ø16.00 bore, 4.40 mm radial wall | Removed 0.40 mm diametral clearance. No intended clearance or interference at exactly Ø16.00. |
| Grip at 8.8, 8.6, 8.5 and 8.3 mm, including both plates | Ø15.30 centred contact circle, Ø16.50 ramp mouth, Ø20.30 inner surface of outer seat | Grip geometry unchanged. Each strip projects 0.35 mm into the nominal radius with 1.35 mm central relief behind it. |
| Off-lock samples | Ø16.00 bore, Ø18 outside, 1.00 mm radial band | Bore reduced by 0.40 mm. Heights remain 0.20 and 0.30 mm. |

A larger grip opening at the ramp and the spaces behind the strips allow insertion and flexing. Subtracting another 0.40 mm from the contact circle would increase the nominal strip deflection from 0.35 to 0.55 mm. The plain-bore change does not require that extra preload.

## One ring at a time, off the bicycle

1. Close and reopen the bare lock. Note both legs' seating depth, key action, pull-apart effort and rattle. Check for an uninterrupted exterior seat under the ring (Ø20.3–24.8 mm for grips, Ø16.0–24.8 mm for plain) and a clear tip path. Skip the trial if uncertain.
2. Measure the cooled bore and height without squeezing. For the engraved pair, read the marks and compare heights. A 0.10 mm difference can disappear in printing. On grips, check that all three strips spring back, their reliefs are open and the tapers have no tears or loose material.
3. With the shackle detached, slide **one** ring over the same free leg as before. Either face of the plain ring may lead. On grips the bed face goes toward the shoulder and the recessed ends of the strips face the body. Stop if it snags, folds or could enter the opening.
4. Seat both legs normally. Confirm the bare-lock seating positions, normal key operation and full engagement of each leg with a firm pull after key removal. Unlock and check that the lock pulls apart normally. Repeat several times before relying on it. **Stop and remove the ring for any extra effort, partial seating, doubtful engagement or difficult release. Never force the lock.** Recheck without the ring.
5. Only after those checks, compare movement and sound on each leg. If 8.5 already works, keep the extra clearance. If 8.5 binds, stop the comparison. Never stack the rings or use a loose coupon to fill remaining play.

## Flat thickness test • off the lock

For the 1 cm thickness test use the [flat pair STEP](flat_coupons.step)
or [STL](flat_coupons.stl). The square-corner piece is 0.20 mm thick
and the clipped one is 0.30 mm. [Source](flat_coupons.py).

Both pieces measure 10.00 × 6.00 mm in plan. The 6 mm width gives room to pick them up and measure away from the edges. A 2 × 2 mm corner cut distinguishes the thicker piece without changing its thickness. The preview colours and lettering are annotations only. Print flat at 100% in one TPU, supports off, with a 0.20 mm first layer and 0.10 mm subsequent layers.

![Square corners on the left, clipped corner on the right](renders/print/flat_coupons.png)

Let the pieces cool and lift them without stretching. Check for tears, open lines or curling. Compare their centres with light measuring pressure. First-layer spread, bed texture and gauge pressure can obscure the 0.10 mm difference. These are bench samples only. Do not put either into the lock or its gap. See [STEP and toolpath checks](notes/short_trials.md).

## Opposite leg • separate circular samples only

The owner clarified that the tiny gap is axial. The approximate Ø16 bare and Ø18 coated diameters do not tell us where a washer could safely bear. The next useful reference is **one straight-on, scale-referenced photo of the detached opposite-leg shoulder beside its matching socket**, showing the full lip and flat bearing surfaces. The fully closed gap also remains unknown.

[Earlier Ø18 circular coupon STEP](off_lock_coupons.step) · [STL](off_lock_coupons.stl) · [Source](off_lock_coupons.py) · [Sliced paths](renders/print/off_lock_paths.png). Measure the left 0.20 mm and right 0.30 mm samples on the bench only. Keep them away from the lock. Neither is a fit recommendation.

## Owner feedback on the earlier prints

**Observed.** The owner printed both original designs. The earlier Ø16.4 mm smooth ring A was much too loose. The new Ø16.00 plain ring has no print report. The three-strip ring B stayed in place and the grip concept worked, but the lock was hard to pull apart. With one side fitted, the other leg still rattled back and forth. Full latch engagement was not confirmed.

**Open questions.** Excess axial compression might explain the difficult release. Incomplete engagement is a concern, not a reported diagnosis. The source of A's looseness was not isolated. Retain B's radial grip for shorter comparisons. Leave the other leg clear pending measured geometry.

The reference designs are in revision `c4a15a5`. The exact printed files, print date, process, orientation, material grade and cooled dimensions were not reported. The slicer settings describe digital checks only.

## 8.8 mm comparison plate

| Print choice | STEP | STL tested in Orca | CadQuery |
| --- | --- | --- | --- |
| **Revised A + unchanged B** • comparison only, 12 mm apart | [Pair](grip_pair.step) | [Pair](grip_pair.stl) | [Layout](grip_pair.py) |
| A • revised Ø16.00 plain bore | [Plain](biltema_lock_ring.step) | [Plain](biltema_lock_ring.stl) | [Plain](biltema_lock_ring.py) |
| B • earlier grip, difficult release | [Grip](grip.step) | [Grip](grip.stl) | [Grip](grip.py) |

[Plate view](renders/print/grip_pair_top.png) shows A on the left and B on the right.
The review used TPU on a QIDI Q2C with a 0.4 mm nozzle, 0.20 mm layers, Classic walls, two loops, 7% adaptive cubic and supports off. The bore runs vertically.
The bed face of B faces the shoulder. The recessed face points toward the body.

**Remove the ring immediately if either leg needs extra effort to seat or fails to latch fully. Never allow TPU inside the lock opening.**

![Free sections through both rings and the body-side recess](renders/print/comparison.png)

The [section drawing](renders/print/comparison.svg) shows the free shapes over a nominal shaft. Orange and teal are the same TPU. The arrows show intended motion. The lock faces are schematic.

### 8.8 mm geometry

Both main comparison rings retain their **8.8 mm free length**. The working gap of 8.7 mm plus 0.1 mm allowance implies 0.1–0.2 mm shortening only if the fully seated gap really is 8.6–8.7 mm.

B keeps a full-height 2.25 mm radial outer wall, about 159 mm² of continuous annular face per end. Its three strips span the inside at 120° intervals and join the rim at both ends. They bow into separate open spaces to create friction against the shaft. There are no loose tips, slits or clips. The strips stop 0.6 mm short of the body face, leaving the outer wall to carry axial compression. Actual stiffness and bulging can differ from A.

Each strip starts with a 1 mm ramp from radius 8.25 to 7.65 mm, runs straight for 6.2 mm and ramps out again. The middle is 1.15 mm thick with 1.35 mm of room behind its centre. The nominal shaft asks for 0.35 mm outward motion. A smooth, concentric tip no larger than Ø16.5 mm can enter the ideal mouth before meeting a ramp. Real tip shape, eccentricity and print errors could prevent this.

- For a sensitivity check, use Ø15.8–16.2 shafts and ±0.10 mm radial strip placement error. The overlap ranges from 0.15 to 0.55 mm. These are trial assumptions, not measured tolerances. A Ø15.3 shaft at nominal strip placement would have zero preload.
- At the high end, 0.80 mm of the central relief remains geometrically available. The free span along the strip back is about 10.1 mm. A smooth trial bow that falls from 0.55 mm at centre to zero at the roots fits that relief. See the [fit calculation](notes/fit.md). Actual forces remain unknown.

### Verification after the bore change

CadQuery 2.8.0 validated the individual rings and paired placement. The two-part footprint is 61.6 × 24.8 mm within the 270 × 270 × 256 mm volume. The annular bases and strips start on the bed. The ramps shift at most 0.12 mm per 0.20 mm layer. The strips bend in the layer plane and the outer seat takes load across layers.

All seven entry points were rebuilt and sliced. The individual grips and the engraved pair reproduced their previous STEP and STL files byte for byte. Only the plain ring, its 8.8 mm comparison plate and the off-lock plate changed shape. The [short trial notes](notes/short_trials.md) cover the height, label and coupon checks.

OrcaSlicer 2.4.2 completed each 8.8 mm STL on one centred plate, 44 layers, with the setup above and the Generic TPU 95A trial profile (9 mm³/s limit). No notices or automatic supports appeared. Both grip layouts retained two perimeter paths per strip through 41 layers, with open central relief. The [check notes](notes/fit.md) explain the exit taper correction. GUI STEP import was not checked. These checks did not predict acceptable release or full engagement.

## Print status

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Flat test pieces | Unknown | `flat_coupons.step`, `flat_coupons.stl` | Check cooled heights and handling off the lock |
| Circular test pieces | Unknown | `off_lock_coupons.step`, `off_lock_coupons.stl` | Off-lock thickness and survival only |
| Short grip trial (8.3 mm) | Not tested | [8.3 STEP](grip_83.step) | CAD and STL slicing checked. Compare play, full engagement and normal release against the 8.5 mm ring. |
| Short grip trials (8.5 and 8.6 mm) | Yes, both | [8.5 STEP](grip_85.step) · [8.6 STEP](grip_86.step) · [Pair STEP](short_pair.step) | 2026-12-17 owner report: 8.5 mm seemed to work well enough. No separate 8.6 fit result, measured print dimensions, print settings, or explicit engagement and release checks were reported. Short-ring geometry is unchanged since `f7764e0`; exact print input unknown. |
| Revised plain A | Unknown | `biltema_lock_ring.step`, `biltema_lock_ring.stl` | Check zero-clearance fit, engagement and release |
| Earlier plain A | Yes | `biltema_lock_ring.step` / `biltema_lock_ring.stl` at `c4a15a5` | Ø16.4 too loose, exact printed file unknown |
| Unchanged grip B | Yes | `grip.step`, `grip.stl` | Retained, difficult release. Engagement unconfirmed. |
| Revised 8.8 mm layout | Unknown | `grip_pair.step`, `grip_pair.stl` | Print layout unknown |

### Reproduce the revised 8.8 mm comparison

Keep the object’s Python files together, including `ring_dimensions.py`. Substitute `grip.py` or `biltema_lock_ring.py` for an individual build.

```sh
./evaluate_model.py model/biltema_lock_ring/grip_pair.py \
  --views top --width 1100 --height 560 --output-dir renders/print --slice --slice-placement center \
  --slice-printer .codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json \
  --slice-process model/filament_swatch_box_study/notes/quiet_q1_profiles/tpu_020_2walls_7percent.json \
  --slice-filament model/tpu_damping_box/profiles/tpu95a.json
```

### Attribution

The user supplied the concept and approximate dimensions. Primary model GPT-6.3 Astra, medium reasoning effort (user-provided attribution). Environment OpenAI Codex Cloud. Provider OpenAI.

The owner supplied the print feedback, shorter trial heights, opposite-leg clarification and Ø16.00 revision. The same GPT-6.3 Astra attribution and medium reasoning effort apply to the revisions.

The owner requested the 10 mm flat samples. Primary model GPT-6.3 Astra, medium reasoning effort (user-provided attribution), OpenAI Codex Cloud, OpenAI.

The 8.3 mm trial was requested by the owner. Primary model and reasoning effort not exposed; OpenAI Dot cloud computer, OpenAI.
