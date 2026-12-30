# What a Pixel case has to do

[Case record](../README.md) · [Fixed inventory](verification_sources.json) ·
[Original gauge study](../../pixel_three/notes/design.md#how-the-three-grips-compare) ·
[Handling feedback](../../pixel_grip/feedback.md) · [Arc rejection](../../pixel_arc/notes/checks.md#folded-accessories)

**The owner rejected the folded fit and the omission of the power-bank
test on 30 December 2026. A missing check denies acceptance.** The
earlier disc example could pass its own assertions while the case
failed the job. At the old back plane the nominal centred disc cleared
by 0.20 mm. The same test turned 6° overlaps by 0.466 mm³. Moving 2 mm
towards USB overlaps by 0.784 mm³.

At the first contact with a centred **65 × 100** face, both Arc arches
are 7.50 mm above glass. The centre lies 25.5 mm outside the polygon of
sampled contacts. Moving 15 mm towards USB still leaves it 10.5 mm out.
Even crediting those moving pads, the sample misses stable centre
support in 134 of 144 placements over those two positions. A reader
should never have to infer stability from a slider stopping at zero.

## Keep the requirements separate from the examples

The inventory protects the instructions and their meaning. The digital
questions and dimensions alongside them are engineering tests chosen
here, before a replacement design. They are open to an explained review
across the product family. Keep the old comparison when revising a test.
A candidate can supply geometry and evidence. It cannot change a
footprint, substitute a different question or opt out of an instruction.

- Flat, stable seating includes a power bank, charger and flat mount.
  The 65 × 100 face is the existing comparison envelope. The owner's
  actual bank dimensions are unknown. This is seating under normal
  pressure. Magnetic holding force, electrical or thermal performance
  and vehicle dynamics are outside it.
- Reaching from USB with a middle finger, often diagonally, matters more
  than reproducing a measured edge. 54.67 and 37.11 mm refer to near
  edges of another pivot on a different case. They are loose references.
  Show a possible turn, release and recovery from misalignment. Do not
  equate a posed finger inside an open loop with a blind pickup.
- The fitted phone may close a joint. Keeping an empty case assembled,
  a kickstand, a specific hinge design and a specific amount of damping
  are unnecessary. The ring must turn freely and stay captured.
- The profile screens use the 17.50 mm Arc envelope rounded up to a
  0.20 mm course, the retired dial's 5.11 cm³ raised-material comparison
  and the earlier 23–25 mm openings. They guard against hiding bulk in a
  larger base. They cannot establish that the owner likes the shape.
- Retain the protected screen, camera, ports and covered controls. Keep
  assembly, grip, printability and strength distinct. The complete bill
  of materials must fit the Q2C and the approved polymers.

## Lower the whole face

Use millimetres. Origin at the back glass centre, camera towards +Y.
[The same calculation](../seating.py) takes the installed solids.
The 9 mm thick rectangular and round gauges have unbroken undersides.

1. Start with the [old matrix](../../../docs/objects/three-seating.mjs).
   Keep the 65 × 100 rectangle at Y 0 and −15, Ø40 and Ø56 discs, ±5
   shifts and 72 swivel turns 5° apart. Add 60 × 95 and 70 × 110 to
   test a narrower contact span and a longer camera overhang. Cross
   both ±5 mm offsets and zero in both directions. Turn the banks ±5°
   as well. This gives 162 rectangular and 18 circular placements.
2. Bound every non-support part over the entire back. Rotation about
   Z preserves its exact maximum height. This stronger check includes
   intermediate swivel angles and lateral play. The fixed contacts are
   common to all 72 turns. A high obstruction anywhere denies that
   proof. For Arc also intersect the complete solid gauges at the old
   datum and measure the first-contact polygon at the high arches.
3. Sample only upward flat CAD faces of the stationary rigid back.
   Respect openings. Use a 0.5 mm grid, drop sites without four neighbours
   and leave 0.5 mm inside each face edge to avoid grazing contacts.
   Take the convex hull of those real patches. Hull area is the span
   of support. Its area includes empty spans between contacts. Test normal loads **anywhere**
   within 8 mm of a bank centre or 4 mm of a disc centre, roughly a
   quarter or a fifth of the smaller half-width. Require another 2 mm
   signed margin after that shift. No moving part may be needed. This
   is a static test, with no arbitrary hand torque, sliding or knock.
4. Require a common plane at nominal size. Vary grip height and
   bearing play as well as print height. Allow one 0.20 mm course high
   on an obstruction and one low on the back. Separately distort the
   entire land by up to one more course peak to valley. Try a crown,
   dish, both twists and each side or end curling. Also vary all single
   and paired connected patches by a course, in either direction. Try
   a high ridge and a trough across both rails at Y −20, 0 and 15.
   Give the local deviation a 40 mm run to full depth. These last six
   cases allow a transverse high spot even on uninterrupted rails.
   Lower a rigid plane
   onto the upper convex hull of each height field. Include every contact
   triangle under the permitted load disc, both sides of any switch,
   and the overhanging corners. Limit tilt to 0.5° and rise or movement
   under load reversal to 0.65 mm, about half a degree over a phone
   width. Clear the camera and grip even after combining the worst drop
   with play and print errors. These are sensitivity screens, with no
   assertion that a real Q2C holds them.
5. The height field stays fixed when moving a gauge. A discarded test
   rescaled a local 0.20 mm curl to each individual footprint. It gave
   0.60° even on an uninterrupted plate under a centred Ø40 face. Keep
   this fault in the [negative controls](../../../tests/test_pixel_contract.py).
   A sharp local step, string or high spot can still cause rocking.
   Reject a print that does. The specified fields test finite scenarios.
   They cannot certify arbitrary damage, wear or random surface errors.

## How the tests changed the design

- On Arc this is a flatness and load problem even **without** an offset.
  [The full-face replay](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#failure&at=100&detail=1)
  starts at both arches. The rim first meets the sides of the bank near
  Y 43.82. The angle to this tangent is 1.918°, a 3.35 mm end difference.
  The verifier checks the entire solid at first touch, halfway and at
  the new support. Lowering it another 0.03 produces overlap with the
  arches and, in the tipped position, the camera rim too.
- Ten small pads were stable at nominal height. Taking one pad a
  layer off level exposed eight failures in 2,860 trials. The worst
  angle was 0.704°. A twelve-pad version survived the smooth fields
  and all 3,648 single changes. **Two** pads high or low exposed 387
  failures in 17,610 trials. Raising the two short side pads under a
  Ø56 disc at Y 5 tipped it 1.76°. The opposite edge changed 0.94 mm
  under load reversal. The [actual sampled top](pad-trial.json) and
  [replay](../../../tests/test_pixel_contract.py) preserve that failure.
- Two continuous rails replace the separated contacts. Each wraps the
  moving aperture and extends up the back before turning out. Both
  meet every footprint. There are 14 shape perturbations plus two
  directions each for the two rails and the pair. The pair raised or
  lowered together gives level controls. Counting these and the
  symmetric single changes gives 20 evaluations per position, 3,600
  on the original placement grid. A second check takes 64 positions
  per shape from an unscrambled Halton sequence across the complete
  placement ranges. The additional 6,400 evaluations raised the worst
  slope from 0.4443° to 0.4492° and reversal from 0.5656 to 0.5850 mm.
  The 10,000 height cases remain finite. A separate conservative bound
  covers nominal balance between positions and angles.
  [Results and limits](checks.md#whole-face)

## Make the decision

Run from the root. The first command is for diagnosis. Its successful
exit means a report exists. The other commands are fresh gates. A
denial exits nonzero. Both current designs must be denied. Arc fails
the accessory checks. Bridge fails the pickup checks.

```sh
./execute.py --threads 1 model/pixel_bridge/verification.py --variant bridge
./execute.py --threads 1 model/pixel_bridge/release.py --variant bridge --stage digital
./execute.py --threads 1 model/pixel_bridge/release.py --variant bridge --stage product
./execute.py --threads 1 model/pixel_bridge/release.py --variant arc --stage digital
./execute.py --threads 1 model/pixel_bridge/release.py --variant arc --stage product
uv run --locked python -m pytest -q tests/test_pixel_contract.py
```

[The contract](../contract.py) loads a versioned inventory independently
of the plan. [The shared comparison](../../../product_verification/contract.py)
checks definitions and reruns the whole plan. Missing, stale, partially
scoped, unknown, inconclusive, failed or non-applicable answers deny the
corresponding stage. Configuration and runner errors also stop release.
The digital stage alone never qualifies the product. Real print, actual
device fit, blind pickup, acceptance of the profile, attachment, strength
and wear remain separate physical questions. No evidence transfers from
a rejected design or from a successful simulation.

The initial Bridge report at `c3bf550f` is superseded. The motion
checker recorded conflicting measurements but returned a pass on
completion of the skin study. The release plan now uses explicit
verdicts from each of the three pickup checks. First contact and
transfer fail. The static hold is inconclusive because it assumes
an overlapping grip. The frozen criteria are unchanged. The regression
test puts an extra passing answer beside each of the conflicts and
requires both release stages to deny the design.


The [assembly, hand, movie and path records](../receipts.py) are
measurements from expensive runs. Each binds the result to the covered
source files and relevant assets. The release script checks both
digests before reading measurements, reimports the STEP solids and
reruns the geometry, motion, equilibrium, browser and regression checks.
The hand force solutions are retained with the arm replay. Recreate
the records using [the commands](print.md#reproduce) only after running
the underlying jobs. Editing a digest cannot qualify a changed design.
The inventory and evidence hashes detect drift. Deliberate changes to
the verifier require independent review, like changes to the CAD.
