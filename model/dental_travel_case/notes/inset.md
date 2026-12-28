# Inset slider · complete lined prototype

**On hold. Do not print.** The owner could not operate the lock on the
[printed short box](inset_mini.md#physical-feedback) by hand. This design
has the same control and travel. No full-size result has been reported.
The files and build procedure below are retained for diagnosis.
The [current toothbrush case](../../dental_cup/README.md) uses a push button.

[PLA set STEP](../inset_case.step) · [matching STL](../inset_case.stl) ·
[print source](../inset_case.py) · [dimensions and components](../inset_design.py) ·
[sections and operating views](../renders/assembled/inset_assembled_inspections/sheet.svg)

The matching body, lid and slider replace the entire rigid box. Reuse the two
[uniform L20 cups](../../dental_travel_case_liner/notes/uniform_l20.md).
The prototype requires support under the base when carried. A positive
crossbolt replaces the [failed matte rotary teeth](matte_rotary.md#user-feedback).
The [previous concept](recessed_closure.md) put a separate pad on a bolt.
Here the finger grooves and indexing spring are integral with the bolt.
There is no button to pull off, loose end plug, adhesive or fastener.

## Assembly and use

1. Print with the settings below. **[Clip the two window ties](#thumb-window)
   before inserting the slider.** Clear any
   first-layer lip and inspect the roof of the channel through the side port.
   Check the empty lid slides onto all four stops with the eye in the notch.
   Remove it. The slider installation is meant to be permanent.
2. Hold the body upright, thumb window facing you. Feed the **beveled solid
   end first** through the port on your right. Grooves face you and the spring
   points back toward the port, against the inside wall. Push straight in.
   As the tail goes below the surface, use the grooves in the window or the
   blunt end of a small hex key against the thick tail to complete insertion.
   The ramp compresses the spring. Its tip must drop behind the first square
   shoulder. Stop if it jams, cracks or fails to recover.
3. With the lid off, move through both clicks. Confirm that the slider stays
   captive at the port. Leave the grooves toward the port (**OPEN**). Install
   the cups as in the linked liner instructions. Seat the lid, then slide
   **toward the eye** until the second click (**LOCK**). Check both the final
   groove position and engagement. A partly slid bolt can look closed.
4. Support the body upright or diagonally. Unload the catch, slide 16.65 mm
   **toward the port**, release the grip and lift the lid straight up. The
   35 mm view clears the sleeve. Allow about 110 mm to clear the brush and eye.
   If closed with the lid off, retract the bolt before replacing the lid.

### Thumb window

![Clip both narrow ties before assembly](../renders/print/inset_case_inspections/window.png)

The two narrow vertical ties **are temporary**. Before inserting the bolt,
use small flush cutters from the outside. Clip each tie at both narrow ends
with the flat side toward the lip. Lift out the pieces, clear the channel
and trim any remaining nibs level with the edge. Do not twist the ties off
or cut into the rail. Check for a smooth, unobstructed opening before
committing to the one-way installation.

The earlier [f1674ec layout](https://github.com/arthow4n/vibe-modelling-3d/tree/f1674ec9eb657d9440a0eed85187e02a2e6fca64/model/dental_travel_case)
left the full window unsupported. A 45° arch across its 20.6 mm straight
span would need 10.3 mm above the opening. Only 6.2 mm remains to the seam,
including the roof of the guide. The two ties instead use the flat 0.85 mm
land between the chamfer and the track. The 1 mm necks can be cut from
outside. No support material needs to be removed from behind the lip.
The print uses these two integral supports with slicer supports off.

The [trim check](../inset_checks.py) removes the ties with two straight
external cuts and compares the whole remaining body in both directions
with the original working geometry (less than 0.001 mm³ difference).
This preserves the window geometry, entry port, lid-off stops, 16.65 mm stroke
and 3.08 mm adverse-case guide engagement. No lid, bolt or liner changes
are needed. Flush removal, marks at the cuts and actual sag remain physical
checks.

## What fits

The shell is 73.84 mm wide and 264 mm long. Depth is 50.84 mm away from the
joint and 61.92 mm at the widest part of the tapered face. The added depth
includes the rails and a continuous inner wall. The outside has a beveled
24 × 7.6 mm window, a visible eye seam and a small side assembly port. The
groove crests sit 1.65 mm below the face. The storage cavity stays covered.
No seal or ingress rating is implied.

Both closed ends remain 2 mm with 2.6 mm exterior rounds. The existing 30 mm
sleeve has 27 mm seated overlap and 0.2 mm clearance per side. The L20
envelopes clear at the seat and through sampled lift to 110 mm. The prior
0.1 mm local lid-pad squeeze and elastic installation remain intentional.
The [liner record](../../dental_travel_case_liner/notes/uniform_l20.md) owns
those interfaces. It leaves 255.4 mm between floors and a 62.6 × 39.6 mm
throat. The 255 mm brush has little spare length and the nominal 40 mm
tube still needs to yield. Combined packing remains a real-item question.

## Why the lock holds in the model

The eye surrounds the bolt. Its foot bears up on a continuous 6 × 11.2 mm
section spanning two body guides. Their roofs return the load to the shell.
The spring controls sideways travel only. The flat lift faces have no designed
release slope. Even after losing the far support the bolt would have to
withdraw across the eye or break through material to release. This differs
from [M1](m2.md), where edge contact and bending could erase the useful bite.

- **Locked.** The 8 mm eye occupies X 10–18 mm. The far guide begins at
  18.55 mm. Excluding the 0.65 mm nose bevel gives 4.60 mm nominal full
  bearing length. A 1.52 mm retreat still leaves 3.08 mm. CAD checks intact
  2.2 and 3 mm strips at both supports. Vertical take-up is nominally
  0.45 mm in the eye plus 0.25 mm in the guides. Prescribed ±0.8° tilts
  about both horizontal axes with 0.2 mm lateral offset still obstruct a
  1.6 mm lift at full upward bolt float. These are obstruction witnesses,
  including offsets the sleeve can itself block.
- **Play.** A loose scenario allows 0.3 mm sleeve play per side over 25 mm,
  13 mm extrapolation to the bolt and 0.2 mm local error. That gives 0.812 mm
  eye movement before crediting the 0.55 mm notch stops. The slider can
  coast 0.35 mm in its seat plus 0.25 mm assumed error and the unloaded
  portion of the ramp, up to (0.40 + 0.45) × 1.55 / 1.45 mm including guide
  float and print error. This gives 1.51 mm total. The initial 15 mm stroke
  lost OPEN clearance in that stack. The revised nose ends at X 7.15 mm
  in OPEN, leaving about 0.52 mm even with both adverse shifts.
- **Lid off.** The 11.2 mm bar cannot pass through the 7.6 mm window.
  The blind end stops forward travel. On return the hidden square shoulder
  overlaps the recovered tip by 1.60 mm, still 1.15 mm after 0.45 mm loss.
  The entrance tapers only on the outside. A damaged or permanently bent
  spring can defeat capture. The first-assembly check uses 11 prescribed
  poses with up to 1.75 mm bend. The operating check uses 18 poses including
  both relaxed parks and 1.15 mm prescribed clearance bend between them.
  A 1 mm imposed shift meets each ramp, while 1.9 mm tests the crest or stop.
  The old 1 mm probe did not reach the full ramp. The [checks](../inset_checks.py)
  reuse the local intersection and liner helpers (0.001 mm³ clearance
  tolerance), preserving the full shells and replacing only the bent leaf.
  Prescribed curvature and a ridge-access probe establish space, without
  predicting self-assembly, continuous elastic contact or thumb comfort.

## Load and release screens

These are provisional sizing calculations. The [screen function](../inset_checks.py)
uses deliberately separate limits for lift and sliding.

**Lifting.** Allow 0.4–0.7 kg suspended including the base, liner, brush and
paste (estimate, 4–7 N static). A 20 N pull covers roughly three times the
upper weight during a controlled pickup. With the center of mass 32 mm
behind the bolt, the 25 mm effective sleeve span may have to react a
26 N bearing couple at each end. A separate sideways 10 N roof push with
an 87 mm lever can give about 35 N at the sleeve. The sleeve can rock or
flex under that load. Its clearance alone cannot unthread the eye.

| 20 N static scenario | Predicted nominal stress |
| --- | ---: |
| 6 × 11.2 mm bolt, entire load on one plane | 0.30 MPa average shear |
| Same section, 13 mm cantilever arm | 2.07 MPa bending |
| Eye foot, 8 mm wide, 4.05 mm deep, 6.9 mm span | 1.58 MPa bending |
| Near guide roof, 2.2 mm strip, 4.15 mm deep, 6.5 mm span | 5.15 MPa bending |
| Thinner 1.2 × 8 mm eye cheek taking all tension | 2.08 MPa |

The roof and foot use a central line load on simply supported strips.
Assume solid deposition and provisional 8 MPa across layers, 15 MPa along
the bolt. These are engineering budgets for unknown bonding and stress
concentrations, without printed strength data. The roof governs this
comparison. At 5 MPa weak-layer capacity or a contact strip half as wide
that screen fails. A 20 N lift on a tilted 0.024 rad surface could drive
about 0.48 N sideways before friction. Even small loads from a zipper
directly on the grip can add to this. Snatching through the lash, layer
peel, thin-wall distortion and impact can exceed the static assumptions.
A contact solve with guessed bond failure and friction would not certify
these. The through-eye topology and the strip checks support evaluating
the prototype, without assigning a carrying load.

**Sliding.** Model the in-plane PLA spring as an end-loaded cantilever
(11.2 × 1.35 mm), with a sliding wedge rising 1.45 over 1.55 mm and a
return reaction on the front rail. At stiffness k = Ebt³/(4L³), displacement
d, slope s and friction μ the estimated ramp peak is
kd × [(s + μ)/(1 − μs) + μ]. The 10 N unloaded thumb target, 0.9% repeated
strain and 1.3% one-time strain screens are provisional design choices.

| E (GPa), effective length (mm), μ | Bend (mm) | Strain | Slide peak | Elastic work |
| --- | ---: | ---: | ---: | ---: |
| 1.6, 21, 0 | 0.60 | 0.28% | 0.67 N | 0.21 mJ |
| 2.3, 20, 0.20 | 1.05 | 0.53% | 3.32 N | 1.09 mJ |
| 3.0, 19, 0.35 | 1.30 | 0.73% | 8.86 N | 2.55 mJ |

Allowing 2 mm on entry gives about 1.12% nominal strain at 19 mm.
Rotation of the tip at this deflection can be about 9°, so the corners
can touch earlier than in the parallel-tip CAD proxy. The rounded root,
local stress, thumb pressure, contamination and creep affect the real
response. A 3.2 g slider at sustained 2g from rest does about 0.135 mJ
of work through 2.15 mm. The weakest scenario clears this, but at 5g
the work already exceeds its barrier. Repeated shocks, direct rubbing or
simultaneous rocking and sliding remain credible release routes. A weak
click, migration or a spring that takes a set disqualifies travel use.

## Can the hand drive the bolt?

The 3.32 N estimate above does not answer this. Try a deliberately simple
alternative after the [failed hand trial](inset_mini.md#physical-feedback).
Assume the slider is pressed back against the guide, just climbing the
last bit of ramp while opening. Use the same middle stiffness and μ of 0.20
for both printed contacts. Ignore gravity along the guide, lid tension,
skew and any positive purchase from the groove.

- At 1.90 mm travel the extra 0.25 mm inward shift raises spring bend to
  1.30 mm. The ideal ramp reaction is 2.575 N outward (S) and 3.597 N
  against travel (C), using the wedge term above.
- At thumb pressure P in newtons the back guide carries P − S. The thumb
  must deliver sideways T = C + 0.20(P − S) = 3.082 + 0.20P. With **assumed**
  thumb friction 0.50, T ≤ 0.50P needs P ≥ 10.27 N.
- Also balance moments. In assembly XY the ramp acts at (−16.90, 27.8),
  thumb at (−0.40, 34.6) on the ridge used by the strip check, and guide
  resultant at (x, 28.6). The prescribed bent leaf leaves the straight
  back bearing from root to bevel, x within 3.95–21.25 mm. Even allowing
  both ends to support, this restricts P to **3.36–5.82 N**. These ranges
  do not intersect. The assumed contact state cannot do the job.

To reproduce, substitute both x limits into
`(−16.9 − x) S + 0.8 C + (x + 0.4) P + 6 T = 0`.
An independent [contact balance](../../../physical_analysis/README.md#contact-balance)
uses load (C, S), two guide resultant directions (0.20, 1) with zero
additional friction and one thumb normal (0, −1). It also rules out this
state. The analytical friction threshold is 0.729. Shifting the thumb
3 mm along +X to the next ridge lowers it to 0.443, but the rim obstructs
that start for the same rigid gauge. Grip placement matters.

This tests one opening pose. Real hands deform, the bar can tip to another
support and friction is uncertain. The owner confirmed a [usability failure
on a correct print](inset_mini.md#physical-feedback). The relative contributions
of reach, grip and effort remain unknown.

## Printing

Use the STEP as one layout in the supplied orientation. PLA, Q2C 0.4 mm,
0.2 mm layers, Arachne, three configured walls, 100% rectilinear infill,
5 mm auto brim, **bridge angle 90°**, supports off. Keep the bolt long axis
parallel to bed X. The halves stand on broad closed ends, body 204 mm,
inverted cap 87 mm. The bolt lies flat so spring bending and the long
load-bearing strands run in the bed plane. Check that slicing leaves the
spring slit open. Keep proven temperatures and chamber conditions for the
actual PLA.

After trimming, the three rigid parts use 124.30 cm³ of CAD material versus 159.32 cm³
for the previous rotary shells alone, down 22.0%. The liner is unchanged.
The [OrcaSlicer 2.4.2 receipt](inset/slice.json) covers the matching STL
at supplied placement. The diagnostic estimate is 122.47 cm³, 173.91 g at
the profile's 1.42 g/cm³, 4 h 30 min. It excludes both cups. Actual lined
weight and comparison with the owner's print remain unknown.

The primary STL slice completed without notices. The separate automatic
tree probe puts interfaces inside the rail (Z 158.6–158.8 and 169.2–169.6)
and at the window lip (167.2–167.6). Pulling support out through the
side port risks leaving debris in the spring seats. Keep it off. In an
earlier automatic-angle slice bridge lines ran 43.74 mm along the channel.
The final 90° setup runs them across it. Longest labeled bridge segments
were 8.36 mm at the body rail and 5.26 mm at the eye. The probe still proposes material under parts
of the window. No support roles occur in the intended slice.

| Same placement and profile, actual G-code | f1674ec | With ties |
| --- | ---: | ---: |
| Longest gap beneath either window roof path | 21.74 mm | 6.88 mm |
| Longest rail / eye bridge segments | 8.36 / 5.26 mm | 8.36 / 5.26 mm |
| Minimum sampled open spring slit | 2.34 mm | 2.34 mm |
| Body / lid wall paths | 2 / 3 | 2 / 3 |

The old 20.64 mm figure described one overhang move. To avoid counting
shorter commands as shorter spans, compare the actual support beneath
the two Z168 mm roof lines. At Y95.348 and 95.802, the previous layer
(Z167.8) had no deposited material between X39.628 and 61.372. The new
layer includes both ties centered at X47 and 54, each at least 0.97 mm
wide there. The largest remaining gap is below 6.89 mm. Both centers have
0.85 mm depth coverage across all 38 tie layers. For the slit, measure
the open interval containing Y126.4 at X88, 95, 100 and 105 on every
bolt layer (224 samples per layout). Small unrelated gaps within the
spine are excluded. All dimensions here are nominal deposited widths
using the shared Orca path reader. They cannot establish sag or removal
quality on a physical print.

Local G-code sections from the shared Orca path reader show two 0.531 mm
paths in the 1.02 mm body wall (X55 Z75), three in the 1.12 mm lid wall
(X150 Z25) and three in the 1.35 mm spring (X95 Z6). Nominal uncovered
width was below 0.01 mm there and in the grip spine, eye foot, far roof and
bolt sections (X/Z 100/6, 164/108, 76/172 and 114/6 mm). Actual adhesion
and bridge finish are unknown. Because of the previous STEP warning the
[existing diagnostic](../rotary_matte_step_checks.py) was also run on the
new STEP. All three components reopened as valid solids without degenerate
triangles or unmatched mesh edges. Orca GUI STEP import remains untested.

## Physical validation

The failed hand trial stops progression. The following was the original
test plan. The full halves matter for sleeve rocking, grasp, packing and the upright
bridges. A loose short coupon cannot qualify those conditions. First confirm
lid-off capture, free seating, distinct end positions and a comfortable
unloaded stroke over repeated cycles. Stop on sticking, weak return, whitening
or cracking. Check the actual brush and tube before loading. For a controlled
lift check, record the loaded weight. Hold the locked lid a few millimetres
above padding, first centered and then offset, with a second hand ready
underneath. Inspect the eye, guide roofs and bolt position after each.
Reject on visible damage, unexpected movement or separation. Check ordinary
bag rubbing separately with soft dummy contents. Passing one gentle lift
would leave shocks, aging and cycle life open.

| Item | Print status | Artifact | Remaining checks |
| --- | --- | --- | --- |
| Short lock sample | Yes, by context | [Print report](inset_mini.md#physical-feedback) | Could not operate by hand |
| Full rigid set | Unknown | [STEP](../inset_case.step) · [STL](../inset_case.stl) | On hold after the short sample failed |
| Existing uniform L20 | Yes, reported usable in earlier shell | [Liner record](../../dental_travel_case_liner/notes/uniform_l20.md) | Fit in this shell, packing and total weight |

## Reproduce

The [pre-print verification report](inset/verification.json)
contains seven scoped passes and keeps physical results UNKNOWN. The slicer
review returns 2 when the automatic support probe generates paths.

```sh
D=model/dental_travel_case
./execute.py "$D/verification.py" --variant inset-pla
./evaluate_model.py "$D/inset_assembled.py" --inspect all --output-dir renders/assembled
./evaluate_model.py "$D/inset_case.py" --inspect window --output-dir renders/print --slice --slice-placement preserve --slice-keep-run \
  --slice-printer .codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json \
  --slice-process "$D/notes/inset/process.json" --slice-filament "$D/notes/inset/pla.json"
```

[Process](inset/process.json) derives from the [wheel profile](rotary_case/profiles/ATTRIBUTION.md)
with Arachne, solid rectilinear fill and 90° bridges. [Filament](inset/pla.json)
combines OrcaSlicer 2.4.2 Qidi fdm_filament_common, QIDI PLA Rapido Matte
@Q2C and the Qidi Q2C 0.4 nozzle override. Both profile JSONs retain
[AGPL-3.0](rotary_refinement/profiles/LICENSE.txt) and attribution to
OrcaSlicer and Qidi profile contributors.

OpenAI GPT-6 family, exact model and reasoning effort not exposed. Codex
cloud coding agent, OpenAI. User supplied prior design and print feedback.
