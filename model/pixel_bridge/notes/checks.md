# What supports the case, grip and accessory?

[Case](../README.md) · [Frozen questions](verification_sources.json) ·
[Decision rule](contract.md) · [Live checks](../verification.py) ·
[Digital result](digital.json)

**Digital and product release denied.** The loaded grip intersects the
plate. The three pickup verdicts below block release even if every other
answer passes. There is also no physical evidence for the seven
print, fit, protection, wear, comfort, blind pickup and accessory
trials. This is a geometric and static comparison on a provisional
phone. All lengths are in millimetres. Look at the back with USB below.
Use the centre of the back glass as zero, camera towards +Y and
outward towards +Z.

## Whole face

[Lower the full bank](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#seat&at=10) ·
[Worst bank margin](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#bank&size=60&base=-15&x=-5&y=-5&skew=5&at=151) ·
[Small shifted disc](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#bank&size=40&y=-5) ·
[Arc first contact](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#failure&at=0)

| Requirement | Actual measurement | Limit and consequence |
| --- | --- | --- |
| `pixel.seat/bank` | 60 × 95, 65 × 100 and 70 × 110, 162 placements including ±5 shifts in both axes, Y 0 and −15, yaw ±5° and zero | All 11,664 sampled turns clear. No underside relief, removal or alignment step. |
| `pixel.seat/discs` | Ø40 and Ø56, 18 placements | All 1,296 sampled turns clear. The Ø40 disc fits on the two straight portions alone. |
| `pixel.seat/balance` | Lowest margin after an 8 mm bank or 4 mm disc load shift on the 180 placements is 12.91 on banks and 5.50 on discs. Continuous lower bounds are 5.779 and 4.541. | Require at least 2.00 on fixed material. No nominal tilt or rocking. |
| `pixel.seat/height` | 10,000 height evaluations. At worst 0.4492° slope, 0.5785 end difference and 0.5850 change on load reversal | Limits 0.5° and 0.65. Minimum combined gap to the ring 0.087. The tolerance reserve is small. |

[The solver](../seating.py) measures the solid tools and works on
the actual flat faces of the outer plate. A half-millimetre grid
with an interior border leaves 2,162 candidate sites across both
rails. These are sample counts. The convex polygon spans the gaps
between them. Its area cannot be used as plastic contact area.

| Gauge at X 0, no yaw | Y | Interior sites | Span area, mm² | Margin at centre | After load shift |
| --- | --- | --- | --- | --- | --- |
| Arc 65 × 100 at first touch, USB aligned | 0 | 208 | 264 | −25.50 | −33.50 |
| Arc 65 × 100 at first touch, USB aligned | −15 | 208 | 264 | −10.50 | −18.50 |
| Bridge 65 × 100 | 0 | 1,958 | 4,389 | 27.10 | 19.10 |
| Bridge 65 × 100 | −15 | 2,162 | 4,772 | 28.21 | 20.21 |
| Bridge Ø40 | 0 | 564 | 820 | 12.50 | 8.50 |
| Bridge Ø56 | 0 | 936 | 1,534 | 18.00 | 14.00 |

The 72 swivel poses are 5° apart. For nominal seating there is
also a continuous proof. Rotation around the back normal preserves
every height. The plane of both fixed rails is 7.60. All other
parts stay below it everywhere on the back. This includes a shift
or rotation of the footprint over the camera, and lateral play.
The balance calculation bounds normal loads **anywhere in the
specified load disc**. It does not cover an arbitrary shove at an
overhanging corner or driving vibration.

The nominal check also covers the positions *between* grid stops.
Move a bank anywhere from Y −20 to +5, a disc from −5 to +5, and
either up to 5 to each side. Include every bank yaw within ±5°.
In each 1 × 1 cell retain only contact sites inside the smallest
face throughout the cell. At its centre, inset by an extra 0.7071
for translation and, for banks, another 4.9011 for the corner's
rotation. Subtract the translation allowance again from the load
margin. The resulting lower bounds over all 250 bank cells and
100 disc cells also cover larger centred faces with the same load
limits. The calculation uses full precision. Only nominal balance
and swivel clearance have this continuous coverage.

| Part | Highest Z | Nominal gap | Added motion allowance | Remaining gap in combined test |
| --- | --- | --- | --- | --- |
| Swivel including arches | 6.50 | 1.10 | 0.163 | 0.206 |
| Attached folded ring | 6.044 | 1.556 | 0.738 | 0.087 |
| TPU guard | 5.20 | 2.40 | 0 | 1.669 |
| Tall camera allowance | 4.60 | 3.00 | 0 | 2.269 |
| Inner back | 2.00 | 5.60 | 0 | 4.869 |

For every part also subtract 0.20 for a high obstruction, 0.20
for a low support plane and **0.3314** for the worst downward corner
of any equilibrium plane in the height tests. The ring allowance
includes swivel lift, a separately high stop, the lowest plausible
heel, reduced lever length and the bow overhang. Folded means both
arms settled on the stops. An open, binding, damaged or loose grip
is outside that condition. Inspect it with the dummy fitted.

A high rail under a shifted Ø40 disc gives the largest slope. A broad
transverse ridge gives the largest bank rise and reversal. The
[height tests and earlier failures](contract.md#how-the-tests-changed-the-design)
include isolated changes, paired changes and a ridge across both
sides. A string, seam, local bump or a worn bearing can consume
the reserve. In particular 0.10 **additional** rise at the bow
would remove the combined lower bound. Stop at any tilt, click or
contact with the ring. Magnetic force and charging are unmeasured.

## Ring and back

[Folded](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#close&at=0&detail=1) ·
[Open](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#lift&at=105&detail=1) ·
[Check the sections](../fit.py)

- **`pixel.motion/sweep`**. The centre of rotation is Y −36.
  The bearing line is Y −29.55, Z 2.60. Two stops at Z 3.10 set
  the folded pitch of 3.743°. A circular gauge bounding the low
  portion of the entire loop leaves 1.39 to the bore throughout
  0–130° lift and full swivel. The rotor body and flange have
  0.18 and 0.24 radial clearance. The enclosing solids include
  intermediate poses. Actual CAD intersections at −2° and 160°
  find 13.17 mm³ of stop intrusion and 50.67 mm³ of back intrusion.
  The [supported 105° turn](handling.md) clears the relaxed hand.
- **`pixel.motion/capture`**. The Ø3.60 end profiles have
  0.22 radial room at the arched sides and 0.32 beyond the tips.
  The backed 0.60 floor closes both openings. Rigid spheres contained
  in each end still span both inner walls after allowable skew.
  Nominal spare span is 1.78. Squeezing the arms meets the central
  web after 0.64 at each side, before the 2.50 needed to escape.
  The adverse 0.20 end and wall perturbation leaves 1.12 span and
  gives 1.66 to the pinch stop versus 2.30 needed.
- The Ø58.60 foot behind a Ø50.96 bore is interrupted at USB.
  Even with the two openings facing different ways the retained
  arc at R 27.25 spans at least 39.99 across the tilt direction.
  Nominal total axial room 0.20 allows up to 0.288° tilt.
  A separate wear experiment removes 0.20 from each axial side.
  It still traps the foot at 0.868° but permits as much as 0.495
  of local lift. **Capture alone cannot authorize seating in that
  state.** Discard a loose assembly. The wear sweep holds radial
  dimensions fixed and supplies no wear-life estimate.
- **`pixel.motion/sections`**. At a 2.943 N static reference
  load, the weaker section modulus of the two bending directions
  at an end is 3.851 mm³, 7.32 times the round 1.75 comparison.
  A single tip taking the load gives 5.20 MPa. Across 69 arm cuts
  a jammed lever gives 16.08 MPa. The 1.88 roof, 1.20 flange and
  1.40 outer lip give simple bending estimates of 1.26, 4.09 and
  3.00 MPa. Localising the load on a thinner flange gives 17.66 MPa.
  [Sections and reactions](../../pixel_arc/loads.py) assume intact
  sections. No allowable printed stress, impact or fatigue rating.
- **`pixel.profile/bulk`**. Including the screen lip, 17.60 total.
  The outer plate contributes 4.014 cm³ above 3.40, ring 0.589
  and rotor 0.302, total 4.905 versus 5.11 allowed. A solid
  Ø23 gauge through the bow clears the bends with 0.75 spare.
  Owner comfort remains unknown.

## Fitted case and protection

| Requirement | Method and result | What can still go wrong |
| --- | --- | --- |
| `pixel.fit/stack` | Six valid single solids including the dummy. All 15 installed pairs clear or touch. The loose TPU has eight 0.12 squeezes at **each** sheet and four front seats near Y ±51. Lifting the dummy 0.01 into the front seats gives 0.036 mm³ interference. | Front bias 0.08 at edge roll 1.50 becomes −0.066 at 1.75. Losing 0.20 at both side contacts could permit 0.16 lateral slack. Check the actual roll, rattle and edge peel. |
| `pixel.fit/build` | [Six steps](assembly.json). 115 poses and 361 comparisons against all prior parts. Tilt the bow about 64° to insert. The 46-pose upright control blocks on the rotor by up to 101.14 mm³. | Sampling leaves intervals. The perimeter is opened 6% and 2.8% in X and Y from the loose print for insertion. Actual TPU recovery, strain and assembly force remain unknown. |
| `pixel.protect/faces` | 1.50 screen lip and 0.60 over the tall 4.60 island. Estimated wide and ultrawide fields use 82° and 123° plus a 1.20 radial reserve. Fixed clearance at least 2.24. Moving grip bound at least 1.80 at all angles. | Test real lenses, corner shape, flash, flare and any glass protector. Camera centres are estimates. |
| `pixel.protect/controls` | Three distinct covered strikes return through 0.22 air. Power and both volume positions are probed across each face. Check nominal and shifted 12.35 × 6.50 and 14 × 8 housings, upper mic and both lower openings. | Minimum USB, mic and lower gaps 0.60, 0.67 and 1.35. Island extremes leave 0.269. The test stops at button contact. Actual switch travel, return force and acoustic behaviour remain unmeasured. |

## Why the grip is denied

| Obligation | Decision | Contrary evidence at the tested poses |
| --- | --- | --- |
| `pixel.pickup/approach` | **FAIL** | The rigid finger crosses the cover by 2.67 mm at first touch. Recovery after swivel drift reaches 3.05 mm overlap. The second stroke clears the rigid shapes but flags nail-side contact in all three approaches. |
| `pixel.pickup/transfer` | **FAIL** | 308 of 533 poses intersect. The worst is the distal middle finger 3.34 mm into the plate while raising the dummy. A separate 95° opening ends before the loaded motion. |
| `pixel.pickup/hold` | **INCONCLUSIVE** | The force equations balance 2.943 N using contacts on the interfering pose. There is no verified weight-bearing grip at those contacts. |

[First drive, missed strokes, alternate fingers, arm motion and forces](handling.md).
The public player shows the mechanical action. A revision needs a
continuous, collision-free path through steering, opening, capture by the
same hand, withdrawal and release. Take new contact normals on the
actual loaded pose and recompute equilibrium. Preserve the supported
turn and recheck the full flat faces if the hardware-free joint changes.

## Other obligations
- **`pixel.make/kit`, `slice`**.
  [Five reimported parts on two Q2C beds](print.md).
  Toolpath margins do not establish physical clearance.
- **`pixel.review/use`**.
  [Phone tests](../../../tests/bridge-browser.test.mjs) open the
  original folded Arc link, follow the comparison, shift and change
  the complete face, restore views, inspect both cuts and annotate
  both pivots at insertion. [Geometry tests](../../../tests/pixel-bridge.test.mjs)
  check the displayed faces and turns. [Movie measurements](movies.json)
  cover the two complete captioned, silent 1280 × 720 exports at 4×.
- **`pixel.review/regression`**.
  [Mutations](../../../tests/test_pixel_contract.py) drop each digital
  answer, stale the scope, contradict a pass, substitute a smaller
  tool, drop a pose and exercise rocking. Additional passing evidence
  cannot override the failing carry poses. The gate reruns Arc through
  the same four accessory questions and checks the measured failures.
  The standard reporting command can still finish with unresolved
  questions. Run the [release command](contract.md#make-the-decision)
  for a decision.
