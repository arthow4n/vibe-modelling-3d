# Does a second use expose failures the old lock checks missed?

**Keep this as an experiment.** Repeating the operation exposed changes
in play and spring travel. None identified an additional confirmed print
failure beyond the checks at [15911be](https://github.com/arthow4n/vibe-modelling-3d/commit/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d).
The one warning consistent with a reported failure came from testing how
to reach the mini bolt. It was visible on the **first grip**. Today's
mini check already raises it. Both working rotary samples remained feasible.

[Operating tests](protocol.md) · [Assumptions and case bindings](bindings.md) ·
[M1 squeeze comparison](squeeze.md) · [Run the experiment](#reproduce)

## What happened on the prints

The links below point to the repository records used as labels. They
identify samples by name or context. No report ties the print to exact
file bytes or documents this complete two-cycle protocol.

| Sample and observation | What the comparison tells us |
| --- | --- |
| [Mini bolt](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/notes/inset_mini.md#physical-feedback) · The printed control could not be operated by hand. The 55 mm match is contextual. | Original CAD passed and left physical use open. The round gauge meets the rim first. Useful warning against that historical baseline. The actual failed phase and cause are unknown. |
| [R1a tab](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/notes/rotary_r1.md#L1-L5) · Basic action and guide fit were acceptable. | Neither approach rejects the named sample. The loss of a possible position cue after a tug is unconfirmed. |
| [Short wheel](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/notes/quick_rotary.md#L67-L72) · The complete PLA assembly worked and held with slight looseness. | Neither rejects it. A measured gap in CAD cannot establish perceived looseness. |
| [Tall guide](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/notes/rotary_refinement.md#L28-L36) · The PLA shells were difficult to separate **with the wheel removed**. | Both miss the resistance. Compare only the lid against the body. The 27 mm and 15 mm guides both clear in nominal CAD at 0.30 mm per side. The print cause is unknown. |
| [B1 yoke](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/notes/slider_b.md#L53-L55) · Exterior bulk was rejected. Use was unreported. | The new spring-return question below has no operational label. |
| [M1 joints](squeeze.md) · The earlier joint sometimes lost engagement. Later small samples seemed to hold. The full slim box could open without pressing. | Both approaches miss the earlier retention problem. A blocked pinch tests a different action. The later ring cannot be identified confidently or stand in for the full box. |

The [current mini plan](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/inset_mini_checks.py)
still passes the three original CAD groups. It separately fails the
retained print observation and the round-contact check (6.432 mm clear
radius against 6.5 mm). A follow-up measurement on the trial's original
path locates the first obstruction. At X = −12.825 mm the rim stops the
gauge 0.094 mm before the groove along its approach. The shortest-distance
interference is 0.071 mm. The [existing analysis](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/notes/inset_mini.md#reaching-the-slider)
also explores aim, force transmission and incomplete locking. Reproducing
that warning is a regression check. Using the gauge as a universal hand
test would risk rejecting usable grips. Neither M1 ring has a reported
pinch failure against which to validate that inference.

## How independent was the comparison?

The [operating criteria](https://github.com/arthow4n/vibe-modelling-3d/commit/a8f9e1238c894c0b24e9f5996092b69acf3703e3)
preceded the implementation. The [first predictions](https://github.com/arthow4n/vibe-modelling-3d/commit/0abb732777db0a6b8eccdba70ed267986019e146)
preceded review of the detailed print reports. The brief and dependencies
gave [prior clues](bindings.md), including a guide-binding heading.
The tall fixture tests transfer only. B1 had no reported use. The added
[M1 criteria](https://github.com/arthow4n/vibe-modelling-3d/commit/50c2e246d47d360ba8408d128e80ee44cf1d8b39)
and [predictions](https://github.com/arthow4n/vibe-modelling-3d/commit/d28f83ec7073630e1c3c824b27330ba26c81083c)
kept the revised sample's outcome separate. Its uncertain print identity
leaves **no clean, revision-matched held-out verdict**.

The experiment takes its separation of requirements, inputs and observed
outputs from [FunCADBench, §§3.4, 4 and 5.2 and Appendices C–D, F.4 and F.6](https://arxiv.org/html/2610.26861v1).
One investigator fixed the test before comparing evidence. The checks
apply quasistatic contact constraints to existing solids. There is no
dynamic simulation, force-limited hand, calibration or design search.
The comparison tests the extra information in the measurements. It
cannot isolate the effect of independent authorship from the extra work.

## Predictions recorded before comparing the detailed print reports

The table shows lid travel in mm. The first number is the start of contact
with the intended catch. The second is travel to a supported stop, after
the control has moved on its bearing. Two fresh trials would repeat the first
tug and hide this difference. The last column gives the minimum clearance
to other parts along the 6.5 mm radius gauge path. Negative means interference.

| Control | First tug | Second tug | Required local motion | Gauge margin |
| --- | --- | --- | --- | --- |
| Mini bolt | 0.45 → 0.70 | 0.70 → 0.70 | 1.05 mm tooth travel | −0.071 mm |
| R1a tab | 0.80 → 1.10 | 1.10 → 1.10 | 0.276 mm outward at full play | +3.00 mm |
| Short wheel | 0.80 → 1.00 | 1.00 → 1.00 | 0.352 mm peak radial relief | +3.56 mm |
| Tall wheel | 0.80 → 1.00 | 1.00 → 1.00 | 0.352 mm peak radial relief | +3.56 mm |
| B1 yoke | 0.30 → 0.78 | 0.78 → 0.78 | 0.659 mm peak local spread | +7.38 mm |

**B1, first unload and unlock.** Both ledges catch. The yoke takes up
0.484 mm against the cap rails. On the first lock each detent needs
0.200 mm spread and returns to zero. Retaining that vertical shift leaves
0.634 mm required at rest, peaking at 0.659 mm on the return stroke.
The arms would need to remain spread or the yoke would have to move back
on its guides. Full recovery is **unresolved**. Whether the actual part
sticks is unknown.

All five guided sequences reached full separation twice under the stated
contact assumptions. The two wheels gave indistinguishable contact and
access results. This method predicts no difference in straight guide fit
or success between those two nominal models. The mini is the only one with
a blocked round gauge. No candidate has an established hand effort.

**Mini, first lock.** The rigid gauge meets the window. Moving the slider
0.25 mm inward or outward changes the margin to −0.257 or +0.120 mm.
An inward push cannot be assumed to keep the bolt at its outward limit.
A 5 mm radius clears even in the inward position. An 8 mm radius hits even
in the outward position. This flags a purchase risk while leaving soft
contact and regripping open. Keep the guided motion result separate.

**R1a, first tug.** The hub rises 0.30 mm on the shaft. Its edge needs
0.276 mm of outward motion at the sloping stop. The nominal 0.30 mm at
the head allows that shift. If it stays up, it also clears the 0.20 mm
bump on the next turn. Losing this optional cue need not defeat retention.

**Both wheels.** The first turn needs 0.350 mm local radial relief. Once
the tug takes up the journal clearance, the peak becomes about 0.352 mm.
These are displacement demands. No holding torque or recovery force follows
from them alone.

## Reproduce

From the repository root at this branch, run

```sh
./execute.py --threads 1 examples/closure_trial/trial.py
./execute.py --threads 1 examples/closure_trial/squeeze.py
./execute.py --threads 1 model/dental_travel_case/verification.py --variant inset-mini
```

The first command reads the checked STEP plates in this tree. The
[second](squeeze.md#reproduce) also needs the two M1 commits locally.
The third is the existing verification entry point. Read its
`exit_reason` even on exit zero. The mini reports `criterion_failed`.

In the first command's JSON lines, `complete_conditional_path` covers
the guided sequence only. Read `gauge` and `spring_rest` separately.
Each event records the lid height, stroke from LOCK and retained play
before and after the operation.
`flex_mm` gives start, peak and end displacement. First-touch estimates
from triangulation locate places to check on the native solids. A null
estimate means the projections miss. Poses are sampled at most 3° or
0.5 mm apart in a control stroke. The lid check samples the ends, guide
and contact transitions. A 0.02 mm attempted overtravel confirms contact
opposes motion. The 1e−5 mm and 1e−6 mm³ numerical checks address roundoff.

The run rejects one cycle alone, a missing final withdrawal and two
copies of the first cycle with an intervening reset. It also cuts the
swivel nose off an in-memory copy. That control seats and turns, then
fails at the first tug. No model is written. The five-sample run took
about 145 seconds and the two M1 rings took 56 seconds here, each with
one worker thread. Both also needed mechanism-specific bindings. The
physical evidence does not justify adding them to routine verification.

## Historical checks

Each original check reran against a separate archive. All five result
files matched the repository receipts byte for byte. The mini used its
historical locked environment. The other four used their archived model
sources with the shared execution and geometry code at 15911be. The
fastener check used the original STEP files too. The tall assembly uses
the replacement screw. For the physical shell comparison, the
[earlier guide check](https://github.com/arthow4n/vibe-modelling-3d/blob/d2e367c3a7eabfd8c6393ad3f443a15a7a71354b/model/dental_travel_case/notes/rotary_refinement/cad.json)
also reproduced byte for byte. Its `rotary_index_test.step` at d2e367c is
identical to the one at 11ea5e5. The stand-alone lid/body check excludes
the wheel and either screw. No assembled tall print result is inferred.

The mini and both [M1](squeeze.md#reproduce) baselines used
`model/dental_travel_case/verification.py` with `--variant inset-mini`
or `--variant slim-m1` in their respective archives. The other checks
were `rotary_r1_checks.py`, `rotary_quick_checks.py`,
`rotary_printed_fastener_checks.py`, `rotary_refinement_checks.py` and
`slider_b_checks.py`. They write to their local `notes` directories.
Use temporary archives to preserve the original receipts.

| Sample | Historical check and result |
| --- | --- |
| [Mini](https://github.com/arthow4n/vibe-modelling-3d/blob/3912bf26139794a332db52925b6f00b5dd11bf41/model/dental_travel_case/notes/inset_mini/verification.json) | Three CAD groups passed with prescribed bends. Physical operation was UNKNOWN. |
| [Tab](https://github.com/arthow4n/vibe-modelling-3d/blob/8a282712a9c1a8e82d42d916293eb6fc1d33caac/model/dental_travel_case/notes/rotary_r1/cad.json) | Passed 19 turn poses, 27 capture witnesses, withdrawal and a missing-nose control. |
| [Short wheel](https://github.com/arthow4n/vibe-modelling-3d/blob/4caea0c6778ece29bb30c93c92331c4734f70d69/model/dental_travel_case/notes/quick_rotary/cad.json) | Passed guide, contact, capture, short-shell and rounded-seat checks. |
| [Tall wheel](https://github.com/arthow4n/vibe-modelling-3d/blob/11ea5e5762eda0c6af79c92d8d0a5738a9d71f73/model/dental_travel_case/notes/printed_fasteners/cad.json) | Passed thread checks and indexed sample motion including clearance, detent and guide play. |
| [B1](https://github.com/arthow4n/vibe-modelling-3d/blob/e5673cf85f795c67f318dec131b9b293e1814c1e/model/dental_travel_case/notes/slider_b/cad.json) | Passed both ledges, 11 slider poses, stops and withdrawal at three slider offsets. |
