# Spread the two lips

**Use the hold at top right.** Cup the base from below. Reach over the lid
with the other hand. Left thumb down, right thumb up. Let the fingers behind
the box take some of the pressure. The first few degrees matter most.

![Top row, end grip at left and fingers over the lid at right. Bottom row, view from behind and the initial lift](underhand.webp)

The end grip in tan looks easy. Try following the lid with that hand. At
just 1° a finger already runs into the base at the back. The two thumbs also
tend to roll the case. Bringing the fingers over the lid gives them a better
place to push back. The early [small ledges](form.md) left the thumb close
to a vertical wall. A **3.83 mm round** on each exposed shelf lets the side
of the thumb push in and up, or in and down, without using the nail.

## Is there purchase?

A comparison on the revised shell, changing the right hand only.
Assume a 9 N catch load for this comparison, 1.51 N on top, 1.89 N
below including glasses, and free pivots. Allow small skin gaps to close.
Find one equilibrium of both halves in the [contact solver](../../physical_analysis/statics.py).
Compare the largest group effort, summing the magnitudes at each thumb
and each set of fingers.

| Friction assumed | Gap allowed | Around end | Over lid |
| --- | ---: | ---: | ---: |
| 0.40 | 0.55 mm | 25 N | 16 N |
| 0.25 | 0.90 mm | 24 N | 17 N |
| 0.40 | 0.90 mm | 14 N | 14 N |
| 0.60 | 0.90 mm | 11 N | 12 N |
| 0.40 | 1.25 mm | 14 N | 12 N |

These figures compare reliance on grip and contact area. The solver
minimises total normal load. It can concentrate force on one spot or
use capacities a hand cannot produce. It cannot certify comfort.
The 9 N is close to the middle [catch estimate](catch.md). The actual catch and tissue compliance are unknown.
The pictures show [posed hands](form.md#hands). Both grips in this comparison use
the revised corners. They tie under some assumptions. The collision
on lifting rules out the end grip.

## Can the right hand let go?

The [stronger edge](support.md#in-the-bag) made both old hand meshes
cross the case. Moving the skin clear and repeating the grip check
exposed a second problem. With the lid up, most lower contacts were
over 35 mm left of centre. Supporting the loaded case depended on
closing a 1.14 mm gap under the ring finger. With only 0.9 mm available
the force estimate exceeded 70 N.

Set the middle and ring fingers against the lower rear edge before
opening. They now reach to the middle of the case. At 87°, allowing
0.9 mm and friction 0.40, the largest group effort is about **4 N**
for support with a 40 g frame, **3 N** once empty. Tilt by 10° either
way in pitch or roll and the loaded estimates stay under 5 N. This
uses a stationary lid and one reference anatomy. Keep a second hand
there until its balance is familiar.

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
