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
| 0.40 | 0.55 mm | 73 N | 16 N |
| 0.25 | 0.90 mm | 48 N | 14 N |
| 0.40 | 0.90 mm | 23 N | 12 N |
| 0.60 | 0.90 mm | 15 N | 11 N |
| 0.40 | 1.25 mm | 12 N | 12 N |

These figures compare reliance on grip and contact area. The solver
minimises total normal load. It can concentrate force on one spot or
use capacities a hand cannot produce. It cannot certify comfort.
The 9 N is close to the middle [catch estimate](catch.md). The actual catch and tissue compliance are unknown.
The pictures show [posed hands](form.md#hands). The tan box is an earlier
free-swinging shell. The end grip stays unsuitable even where the force
estimates tie.

## Where does the lid go?

![A loose lid coming down on the backs of the fingers at left. The upright stop leaves room at right.](support.webp)

Without a stop the moving rear wall reaches the backs of the fingers
at about 145° in the left pose. Another grip buys 11° more. Either way
one hand has to manage the lid while reaching for the glasses.

Keep two short spring stops alongside the pivots. The aim is to fold the
box once from its flat print position, then guide it to about a right angle
in daily use. The right picture shows a proposed 90° position, allowing
0.20 mm of pivot play. The lid can still go over if forced or if the stops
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
band of the rim. It screens wall flexibility only. Pivot play, wear, first
folding and the actual stopping angle still need separate checks.

[Back to the shell](README.md) · [Printed E](../sunglasses_case/notes/printing_and_design.md)
