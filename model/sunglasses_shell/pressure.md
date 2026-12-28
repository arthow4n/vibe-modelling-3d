# Give the thumbs a place to land

[Box](alternate.md) · [Why change the catch?](fronts.md) · [The rest of the hand](handling.md)

![Flat edges above, sloped below. On the lower box the thumbs come further over the lips.](notes/thumbs.webp)

**Keep the depth. Let the shelf fall away towards the end.** I want
a little more resistance to a bag pulling the case open. Just making the
catch stronger would ask the thumbs to work harder against nearly vertical
walls. See where the left thumb can press down, in three cuts left of centre.

![Left thumb in peach, base in green. At 34 and 40 mm the thumb reaches over more of the round on the sloped lip.](notes/thumbs.svg)

The flat lip already has a generous 3.83 mm round. Allow skin to close
0.9 mm of daylight. Of about 60 mm² close to the left thumb, only **6.5 mm²**
projects onto a horizontal surface. With a 0.21 mm fall per mm and a
closer hold it's **21 mm²** of 69. The right thumb gains less, about
10 to 14 mm². The rest of the pressure still helps through friction.

## Same pull, different pressure

Assume 10.32 N at the catch on both boxes. With a lined box and a 40 g
frame, let the two hands spread the load as evenly as force and torque
balance allow. These are the **lowest peak normal pressures** in that model,
in kPa. Less is preferable. Each cell assumes all the patches within the
stated distance could take pressure at once.

| Shape and hold · friction 0.4 | 0.90 mm | 1.25 mm | 1.50 mm |
| --- | ---: | ---: | ---: |
| Original straight lip | 659 | 367 | 280 |
| Straight, two more grips | 605–738 | 354–403 | 271–297 |
| Sloped, original depth, two grips | 370–529 | 231–337 | 181–260 |
| Sloped, 0.67 mm deeper, two grips | 434–492 | 248–301 | 193–232 |

Extra depth helps one pose. A thumb further inboard on the shallower
box does better. At 0.9 mm the advantage of that hold over the original
persists with friction of 0.25 (574 vs 1265 kPa) or 0.6 (238 vs 376).
These are fitted poses of one reference hand, with both hands clear of
the shell. Trying to use that closer hold on the straight lip put *both*
thumbs through it. The comparison includes the change in grip.

Even the first, lighter catch at 8.9 N gave 566 kPa on the original edge.
[Tool measurements](https://doi.org/10.1016/S0169-8141(96)00056-X) report
averages mostly below 250 kPa. An average on a tool can't set a limit on a
brief peak here. [Discomfort can precede pain by a wide margin](https://pubmed.ncbi.nlm.nih.gov/10582501/).
Try the lip with the pad of a thumb, especially with damp hands. Needing
a nail or losing hold as the spring gives way rules out the change.

## How to repeat the comparison

Run `./execute.py --isolated model/sunglasses_shell/pressure.py` with
Node available. [Subdivide the object](../../examples/fit/contact.mjs)
and sample each subtriangle once from its centre. Use the actual face
normal, including at the round. Combine nearby samples within 1.5 mm
grid cells by similar normals. Keep area and centre. Apply the
[same weights and free bearings](grip.py) as in the force check.
[Limit compression](../../physical_analysis/statics.py) on each patch
to its area times one unknown pressure. Minimise that pressure.

The screen used a 1.45 mm maximum edge and 12 friction directions.
On the original grip 1.65 and 0.83 mm edges gave 658 and 659 kPa.
With smaller cells and 20 directions it gave 656. The choice of available
skin movement matters much more. Real skin redistributes load unevenly.
Patch closure, contact angle, slip and comfort remain physical questions.

[Rerun the straight edge at the study revision](https://github.com/arthow4n/vibe-modelling-3d/blob/e37eaa9/model/sunglasses_shell/pressure.py).
On the revised STEP and the closer grip the finer samples give
371, 229 and 182 kPa. The [fold trial](print.md) uses that lower shape.
