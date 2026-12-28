# Inset lock on a 55 mm box · failed hand operation

## Physical feedback

**Do not repeat this print or move on to the full case.** On 2026-12-26
the owner reported printing the new dental travel box test piece and
being unable to operate its lock by hand. On 2026-12-27 the owner clarified
that the drawing and printing were correct. **The control itself was
unusable with real hands.** A reprint would repeat the design error.

The description matches the 55 mm demonstrator introduced in
[`3912bf2`](https://github.com/arthow4n/vibe-modelling-3d/commit/3912bf2)
by context. Exact files, material and settings were not identified.
The tests below explore possible contributors to poor hand operation.
The owner did not isolate one. The full case shares the control.
Its use has not been tested by this print. The [current upright case](../../dental_cup/README.md)
uses a different release. [See the failed lock in 3D](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-lock.html#view=drive-06).

The files and intended sequence below identify the trial for comparison.

[Three-piece STEP plate](../inset_mini.step) · [Matching STL](../inset_mini.stl) ·
[Exterior and lid lifted](../renders/assembled/inset_mini_views_inspections/sheet.png) ·
[Zoomable diagram](../renders/assembled/mini_lock/operation.svg)

Think of a sliding door bolt. The lid lowers a loop into the body. The bolt
slides through that loop. A spring on the bolt keeps it in the body even when
you take the lid away.

![Insert, open, lock and the spring stop in CAD section](../renders/assembled/mini_lock/operation.png)

<a id="try-it"></a>

## Intended sequence before the failure

1. Print all three pieces together, no liner. **[Clip both temporary ties](inset.md#thumb-window)
   flush at top and bottom** with small cutters. Clear debris and inspect the channel
   through the side hole for sag. Check that the lid seats with its loop in the
   notch, then remove it.
2. Face the window toward you. Push the beveled solid end into the right side
   hole, grooves toward you, spring trailing against the inner wall. Finish
   with your thumb on the grooves until the first click. Installation is
   permanent. Stop if it binds, cracks or the spring fails to return.
3. **Watch with the lid off.** Slide left and see the bolt cross the empty
   notch. Slide right to the stop. The notch clears and the bolt stays inside.
   This is OPEN. Leave it there to seat the lid.
4. **Lock** by sliding all the way left, 16.65 mm to the second click. Check
   that the grooves are at the left end and gently test the lid while holding
   the base. A little play is expected, but the loop should catch. Release
   tension, slide right to OPEN and lift straight up.

## Reaching the slider

The old check passed. A **1 × 5 mm strip** reached one ridge at each
sample. The guide then told the owner to finish insertion with a thumb
and slide 16.65 mm using the grooves. Those actions ask much more.

Try **Open by hand** in the [review](#reproduce).
The pink ball starts on that ridge with just 0.015 mm between it and the
body. At the other end the same contact would put 12.31 mm³ inside the rim.
The positions are imposed, including the impossible one.

The order matters. At 14.2 mm travel the tip ends at X 9.6, already
past the loop at X 10 on this centred path. At the face the ball meets
the left edge of the slot near **14.22 mm** of travel
(`1.5 + 16.5 + 0.55 − 8.66/2` in assembly coordinates).
The spring only starts to relax at **14.75 mm**. The user could clear the
loop without reaching that point. A release click or the ability to keep
the same grip until the end cannot be assumed. The drawing looks down
from the window side, so decreasing X runs right on screen.

The [poses](../inset_mini_views.py) impose the bend of a parallel tooth
following the track. For illustration they use the [middle beam estimate](inset.md#can-the-hand-drive-the-bolt)
for stored energy ½kδ² and the resistance kδ times ramp slope before
friction. The checked pair is the rigid ball and trimmed body. This leaves
grip traction, loads and spring recovery unresolved.

Even ignoring the grooves and choosing the best centred straight path,
the ball clips the rim. The outer opening is 25.1 × 8.7 mm. At 1.65 mm
setback a 6.5 mm radius ball presents a chord
`2√(2 × 6.5 × 1.65 − 1.65²) = 8.66 mm` at the face.
That leaves just 16.44 mm to travel. The [CAD check](../inset_checks.py)
measures the nearest rim along the entire centre line.

| Assumed contact | Gap to rim minus radius |
| --- | ---: |
| [Earlier pad study](../recessed_closure_study.py), 0.7 mm deep, 12 mm stroke | +0.965 mm |
| Inset, slider 0.25 mm forward | +0.123 mm |
| Inset, centred | −0.068 mm |
| Inset, pressed 0.25 mm back | −0.254 mm |

The radius comes from the right distal thumb capsule in
[`myo-sim` 0.2.3](grip_human/native_search.md#contact-side-audit-and-lesson)
(`myohands`, `distal_thumb_coll_r`). A 5 mm radius would clear the centred
path. The gauge omits the rest of the hand. Skin can deform, roll or slip
and the user might regrip. This is a preprint warning, **not a diagnosis**.
The earlier pad was an exterior study with no demonstrated lock.

**What would the ball touch first?** Approach straight from +Y, centred
in height, with the bolt locked and centred in the guide. On the ridge at
X 1.5 the ball meets the bolt at Y 41.350 and the window rim at 41.330.
Only 0.020 mm of inward movement separates those events. Over the groove
at X 0, **the rim wins**. The groove shoulders would need Y 41.263.
The [round cut](../inset_design.py) leaves its two edges at
X ±√(1.1² − 0.3²). Hence the ball centre at first shoulder contact is
34.85 + √(6.5² − 1.12). The rim requires 36.5 + √(6.5² − 4.35²).
Native solids touched at each predicted position to numerical precision.
Moving the ball 0.01 mm outward gave clearance and 0.01 mm inward gave overlap. The
[mesh estimate](../../../assembly_geometry/README.md#where-will-it-touch-first)
also distinguished the two approaches. Guide play alone can reverse the
order. A finger can deform into the groove.

Pressing in also loads the guide. The old ramp calculation drove the
bolt directly. [Balancing the hand and guide forces](inset.md#can-the-hand-drive-the-bolt)
reveals a conflict even if the contact can be reached.

### Would one successful swipe be enough?

Try a smaller 5 mm radius ball at mid-height. Keep it on the **same**
spot all the way across the slider with the guide pressed back 0.25 mm.
Compare two requirements at each start. The ball must miss the rim
throughout, and it must transmit the sideways force at the first ramp
crest in the [same ideal sliding state](inset.md#can-the-hand-drive-the-bolt).

| Ball centre X at start | Least clearance to rim | Minimum friction coefficient at ball | Both tests at 0.50 |
| --- | ---: | ---: | --- |
| 3.80 mm | +0.157 mm | 0.551 | Too little traction |
| 4.03 mm | +0.035 mm | 0.492 | Possible in this model |
| 4.09 mm | −0.008 mm | 0.482 | Rim in the way |

These are CAD and calculation results. The signed clearance is the
distance from the centre path to the trimmed body minus 5 mm. Near
the groove at X 3, the right shoulder is at `e = 3 + √(1.1² − 0.3²)`.
For starts X just to its left the ball touches the shoulder. Use
`dx = e − X`, `dy = √(5² − dx²)`. For starts on the flat to its right
use e = X. The ball centre starts at (X, 34.6 + dy) in plan. For the
force balance replace the thumb point by (e − 1.90, 34.6) and its
normal by (dx, −dy), normalized. The tilt towards +X opposes opening.

The rim alone leaves about 0.49 mm of starting positions. Of those only
about **0.08 mm** pass both tests at 0.50. At 0.35 none do. At 0.65
almost the whole 0.49 mm does. This sensitivity is a reason to want a
more forgiving action. These widths describe the rigid ball and assumed
contacts. They are neither finger-placement limits nor an explanation
of exactly how the owner tried to open the box.

For comparison, take the earlier [exterior study](../recessed_closure_study.py)
with a 12 mm stroke. Move the contact 0.8 mm above the pad centre to
avoid its horizontal grooves. At least 10 mm of starts (±5 mm) stay
on the face and miss the rim throughout, even for the 6.5 mm ball.
The pad was a mockup. It had no working lock to test for force.

## Can a tug confirm locking?

**No.** In the model the lid can catch even when the bolt has missed the
far guide. Check the end position. The earlier [play calculation](inset.md)
covers drift from a seated lock. Stopping partway is a different action.

Try a 0.5 mm virtual lift and switch between the three positions in the
[interactive review](../../../cad_inspection/README.md#review-in-chat).

| Short of locked | Full-width bolt in far guide | Full-width bolt in lid eye | Lid interference at 0.5 mm lift |
| ---: | ---: | ---: | ---: |
| 0 mm | 4.60 mm | 8 mm | 2.40 mm³ |
| 5.50 mm | 0 mm | 7.65 mm | 2.30 mm³ |
| 16.65 mm | 0 mm | 0 mm | 0 mm³ |

At 5.50 mm the nose ends at X 18.30 mm, short of the guide at 18.55.
Subtract the 0.65 mm bevel and it still spans X 10–17.65 in the eye.
All three positions clear 0.4 mm of lift with the bolt fixed and centred.
The overlap is the result of *trying* the next position in CAD. Real parts
would take up play, react and deform.

The [track](../inset_design.py) is flat between 1.90 and 14.75 mm of
travel. A parallel spring tip bends 1.05 mm throughout those 12.85 mm.
In this idealization stored energy is constant there, so even a stiffer
spring supplies no push toward either end. Friction can resist movement.
The review prescribes the bend. It cannot establish how often someone
stops short, the force needed to move the slide or how a print will behave.
If the end position is hard to recognize or reach, reconsider this closure
before spending more on local strength analysis or a full print.

## Archived print and comparison

The reference plate has both shells on their closed ends
(lid upside down) and the bolt flat along bed X. OrcaSlicer 2.4.2,
[Qidi Q2C 0.4 mm](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json),
[QIDI PLA Rapido Matte](inset/pla.json), [process](inset/process.json).
Arachne, 0.2 mm layers, three walls, solid rectilinear fill, auto brim
5 mm, **90° bridge angle, supports off**.

| Matching PLA plate | Normal time | Volume | Mass at profile density of 1.42 g/cm³ |
| --- | ---: | ---: | ---: |
| [Mini](inset_mini/slice.json) | 2 h 17 min 40 s | 59.01 cm³ | 83.80 g |
| [Full](inset/slice.json) | 4 h 29 min 31 s | 122.47 cm³ | 173.91 g |

G-code estimates for the supplied STLs, excluding liners. The mini used
48% as much estimated filament. The owner generally finds actual print times
much shorter than the estimates. The STEP reimport yielded three valid
solids with closed, nondegenerate triangulations. Orca GUI STEP import is untested.

The main mini slice has no support paths. The separate auto-support probe
still proposes material around the body channel and window (review exit 2).
The longest guide and eye bridge lines at Z 19 and 48.2 mm respectively
are 8.36 and 5.26 mm, matching the [full design](inset.md). At Z 17 mm the
window roof crosses gaps up to 6.89 mm between underlying paths at Z 16.8
(including both ties at bed X 47 and 54). Each tie has 0.85 mm of material
at its center on all 38 sampled layers. Minimum spring slit across 224
samples is 2.34 mm.

## What this tests

The short box retains the full perimeter, 30 mm sleeve, four seats, both
guides, lid eye, port, detents, stops and the original bolt. Two 1 mm end
plates close the crop just below the notch and above the sleeve. The
[Preprint CAD checks](inset_mini/verification.json) compare the common volume in both
directions, including the print ties and trimmed state. They sample insertion
and travel with prescribed spring bends, lid-off escape attempts and lift.
Even with 1.52 mm of bolt travel toward the opposite position, OPEN clears
through a 60 mm lift and LOCK obstructs a 1.6 mm lift with both guides engaged.

**The printed lock could not be operated by hand.** Spring return, click
feel and sag were not reported separately. Short ends change stiffness and leverage. This test cannot establish
full-length fit, liner clearance, rocking resistance, load capacity or durability.

| Scope | Printed | Files | Purpose |
| --- | --- | --- | --- |
| Test pieces | Yes, identified by context | [Reference STEP](../inset_mini.step) · [STL](../inset_mini.stl) | Hand operation failed |
| Full object | Unknown | [Separate prototype](inset.md) | On hold |

## Reproduce

[Plate](../inset_mini.py) · [Crop](../inset_mini_design.py) · [Checks](../inset_mini_checks.py) ·
[Drawing](../inset_mini_guide.py) · [Views](../inset_mini_views.py)

```sh
D=model/dental_travel_case
./execute.py "$D/verification.py" --variant inset-mini
./execute.py "$D/inset_mini_guide.py"
./evaluate_model.py "$D/inset_mini_views.py" --inspect outside --inspect lift --inspect open --inspect locked --output-dir renders/assembled
./evaluate_model.py "$D/inset_mini_views.py" --review --summary \
  --inspect outside --inspect drive --inspect seated --inspect short --inspect released
./evaluate_model.py "$D/inset_mini.py" --views none --slice --slice-placement preserve \
  --slice-keep-run --slice-printer .codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json \
  --slice-process "$D/notes/inset/process.json" --slice-filament "$D/notes/inset/pla.json" --summary
```

OpenAI GPT-6 family, exact model and reasoning effort not exposed. Codex
cloud coding agent, OpenAI. User requested a small working lock demonstrator.
