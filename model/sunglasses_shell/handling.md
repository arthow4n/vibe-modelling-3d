# Spread the two lips

[**Try the opening**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#open) · [**See the blocked finger**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#end) · [**Lift the frame**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#take)

**Use the hold at top right.** Cup the base from below. Reach over the lid
with the other hand. Left thumb down, right thumb up. Let the fingers behind
the box take some of the pressure. The first few degrees matter most.

![Top row, end grip at left and fingers over the lid at right. Bottom row, view from behind and the initial lift](underhand.webp)

The end grip in tan looks easy. Try following the lid with that hand. At
just 1° the ring and little fingers already reach the base at the back.
In the [cut through the little finger](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#end),
the nearest horizontal gap starts at 0.29 mm. Holding the same pose
gives 0.20 mm of overlap at 1° and 2.57 mm by 6°. Skin can yield or
slide. A grip that asks for this adjustment just as the springs release
makes the lid harder to guide. The two thumbs also tend to roll the case. Bringing the fingers over the lid gives them a better
place to push back. The early [small ledges](form.md) left the thumb close
to a vertical wall. A **3.83 mm round** on each exposed shelf lets the side
of the thumb push in and up, or in and down, without using the nail.

## Is there purchase?

The first part of the opening has to spread the springs. Compare
the right hand placements under the same 9 N load at the catch, close
to the [middle estimate](catch.md). Allow skin to close small gaps.
Use 1.43 N on top, 1.83 N below including glasses, and free pivots.
The [solver](../../physical_analysis/statics.py) finds one static balance
with low total normal force. Compare the largest group effort, summing
the magnitudes at each thumb and each set of fingers.

| Friction assumed | Gap allowed | Around end | Over lid |
| --- | ---: | ---: | ---: |
| 0.40 | 0.55 mm | 27 N | 16 N |
| 0.25 | 0.90 mm | 22 N | 17 N |
| 0.40 | 0.90 mm | 14 N | 13 N |
| 0.60 | 0.90 mm | 11 N | 12 N |
| 0.40 | 1.25 mm | 14 N | 13 N |

The two holds are close under some assumptions. The increasing conflict on lifting
makes the end grip a poor choice. Both calculations can concentrate large forces
on a small area or require pressure a real hand cannot apply. Keep
the opening and security tests in the [fold trial](print.md).

## From the catch to the stop

![Hold the case, lift clear of the catch, slip the fingers forward over the cover, then bring the index finger opposite the thumb](guide.webp)

At 1.3° the middle case still needs 13 N at the busiest group of
contacts. Once free, let the fingers slide over the dome. Keep the
thumb on the rounded shelf. Come to a light thumb and index finger
grip near the leading edge before the lid tips away under its own
weight at about 65°. Let it reach the stops gently.

Following the whole lid with a fixed grip put the right elbow more than
200 mm above the base. Allowing the wrist to turn still took it near
the limit of its sideways bend. Moving the fingers forward instead
keeps the modelled elbow within 80 mm of base height through the turn. At 18 intermediate
and open positions from 4° to 87° the load estimate drops below 4.4 N
at friction 0.4 with 0.9 mm closure. These are sample equilibria. Drag
in a rough pivot or a lid that snaps open can change the motion.

## Can the right hand let go?

The [stronger edge](support.md#in-the-bag) made both old hand meshes
cross the case. Moving the skin clear and repeating the grip check
exposed a second problem. With the lid up, most lower contacts were
over 35 mm left of centre. Supporting the loaded case depended on
closing about 1.14 mm under the ring finger. Allowing 1.15 mm gave
4 N. With only 0.9 mm available the estimate exceeded 70 N.

Set the middle and ring fingers against the lower rear edge before
opening. They now reach to the middle of the case. At 87°, allowing
0.9 mm and friction 0.40, the largest group effort is about **4 N**
for support with a 40 g frame, **3 N** once empty. Tilt by 10° either
way in pitch or roll and the loaded estimates stay under 5 N. This
uses a stationary lid and one reference anatomy. Keep a second hand
there until its balance is familiar.

## Pick up the glasses

![The corner grip at left and the grip higher on the upper rim at right](pickup.webp)

On this folded frame a corner looks inviting. Most of the weight then
hangs far from the grip. The comparison at left couldn't hold it level
at friction 0.25, 0.40 or 0.60, even with 1.25 mm closure. It could
swing until the far end of the frame hits the case.

Reach over the **upper rim closer to the bridge**. Take it between
thumb and index finger and lift. The first rim grip put the thumb close
to a lens and its nail clearance was doubtful against the front edge.
Moving the thumb tip up by about 5 mm cleared both in the model. With no support
from the lenses, the illustrated grip needs about **3.8 N of squeeze**
for a 40 g frame at friction 0.40 and 0.9 mm closure. That's half the
total normal force. It ranges from 2.5 to 5.6 N with 1.25 to 0.65 mm
closure. At 0.25 friction and the smallest gap it takes 16 N. Soft
fingertips could still leave a print. This is a sample frame, not
a measurement of the actual sunglasses.

## What was checked

Run from the root with Node available.

```sh
./execute.py --isolated model/sunglasses_shell/review.py
node model/sunglasses_shell/hands.mjs
./execute.py --isolated model/sunglasses_shell/grip.py
```

[Reopen](review.py) the STEP files. [Screen](hands.mjs) the same
[poses](../../docs/objects/sunglasses-hands.mjs) on their display
surfaces. The [comparison poses](grip-examples.mjs) keep the same
reference anatomy. The index and thumb arc between two clear positions
originally cut through the shell. Refitting at intermediate steps
cleared the path. On the final pass the skin, joint bounds, forearms
and enclosed tendon landmarks passed at 144 positions from approach
to release and 111 from reach to lift. The grip around the end still
gives 30 crossing triangle pairs at 1°. Thin contact, deformation,
hand size variation and what happens between samples remain untested.

[Sample](grip.mjs) the skin near the parts, then [balance](grip.py)
forces and moments. The finger positions are prescribed. No opening
force after release beyond the weight, no acceleration or modelling
of muscles. [Hand model credits](form.md#hands).

## Where does the lid go?

![A loose lid coming down on the backs of the fingers at left. The upright stop leaves room at right.](support.webp)

Without a stop the moving rear wall reaches the backs of the fingers
at about 145° in the left pose. Another grip buys 11° more. Either way
one hand has to manage the lid while reaching for the glasses.

Keep two short spring stops alongside the pivots. The aim is to fold the
box once from its flat print position, then guide it to about a right angle
in daily use. The right picture shows 87° with
0.24 mm of pivot play. The lid can still go over if forced or if the stops
yield. The frame coming out, an empty lid tipping the box and a hard flick
are different load cases.

Preserve the full rear wall. On a section through half the back, the first
recess let the wall move about **0.60 mm** relative to the pivot under
10 N between the stop and bearing. The full wall reduced this to about
**0.25 mm**. Shifting the stop towards the outer corner only changed that
to 0.24 mm. Leave the stops inboard, clear of the main grip. Spend
1.2 mm on moving the pivots back. This still saves nearly 10 mm over E.

This comparison used static quadratic tetrahedra, 1500 MPa isotropic
material, 0.36 Poisson ratio, symmetry at the middle and a clamp at the cut
18 mm in from the back. Loads are distributed across the cone faces and a
band of the rim. It screens wall flexibility only. See the [first fold and lid balance](support.md)
for the second calculation. Wear and the real angle are unmeasured.

[Back to the shell](README.md) · [Printed E](../sunglasses_case/notes/printing_and_design.md)
