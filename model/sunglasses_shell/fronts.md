# If somebody grabs just the lid

[The case](alternate.md) · [The two springs](catch.md) · [Hold the lips](handling.md) · [Printed E](../sunglasses_case/notes/printing_and_design.md)

![Four studies on the same shallow rear. Loop and offset shelves across the top. Two press catches below.](notes/fronts.webp)

**Top left is the strongest alternative.** Keep E's loop and keeper and
change only the back. That preserves a square shoulder against an accidental
pull. It would take about 99 mm of depth with the smaller hinges. It still
leaves two exposed legs and a small edge to lift outwards. The 96 mm
version on the right hides both springs, invites a direct lift and comes
off the bed complete. Its security needs more scrutiny.

## A press button?

I tried to keep a positive shoulder under a broad release. Compare
[an exposed toggle in use](https://makerworld.com/en/models/1766347-customizable-snap-lock-box-parametric)
and [a small inset press point](https://makerworld.com/en/models/192530-easy-print-hinged-box-with-latch).
In the lower left sketch the right hand has to reach over a pair of
guards. It first loads the raised ridge about 12 mm from the spring root,
giving up much of the available lever. Lowering the ridge helps.

![Lower button. A hand over the lid gives the right thumb something to press against.](notes/push.webp)

![Section through thumb and button. Brown overlap with the dark fixed bar on a straight press.](notes/button.webp)

The lower button still asks too much. Hold the fingers still, bend the
thumb joints to press **1 mm** inwards and the skin runs into the dark
bar below it. The first 0.25 mm step already crosses. The right picture
shows a way round it. The thumb has to roll up just as it presses.
The cut is 16.5 mm right of centre, through the obstruction. The closest
contact on the button is about 6 mm farther right.

These are sketches with the [reference hands](form.md#hands) and an
illustrated 2.4 mm bend at the hook. Skin can give. Even so, the wider
fittings, extra part and a long unsupported underside at the catch count
against both buttons. A similar print direction [caused trouble on A–C](../sunglasses_case/notes/mechanism_history.md).

## Can the opposing lips come apart?

Try an unfavourable pickup. The lid is held horizontal and pulled suddenly
upwards while the lined base and 40 g frame hang from it. The base can
build speed through the play. A peak pull estimate alone misses that.

| First offset catch · assumptions | Peak pull | Work to pass | Reserve above gravity | Effective weight to pass |
| --- | ---: | ---: | ---: | ---: |
| Softer, smoother, 0.15 mm less engagement | 3.4 N | 2.72 mJ | 0.91 mJ | 1.55 × |
| Middle | 8.9 N | 8.34 mJ | 6.33 mJ | 4.58 × |
| Stiffer, rougher, 0.15 mm more | 18.8 N | 19.92 mJ | 17.50 mJ | 10.60 × |

A 1.55 × load includes gravity plus 0.55 g upward acceleration.
Add 0.2 mm free travel to the first row and it falls to 1.38 ×.
A 40 g frame falling 5.15 mm releases **2.06 mJ**. Only some of that
energy would turn the shell. Slipping glasses matter most in the first
row. Neither estimate predicts a drop or a shake test.

[Integrate the first catch](https://github.com/arthow4n/vibe-modelling-3d/blob/e37eaa9/model/sunglasses_shell/tug.py) or [repeat for the revised case](tug.py) past the crest,
including sliding friction. At each travel compare the work done with
the energy supplied by gravity. Take the largest difference for reserve,
the largest ratio for a sustained step from rest. Assume small angles,
a free pivot, constant acceleration and no other losses. Actual pulse
length, damping, movement inside the liner and impact transfer are unknown.
E needs the loop to move outwards, so this calculation doesn't rate E.

Run from the root with `./execute.py --isolated model/sunglasses_shell/tug.py`.


## Where the two versions landed

The [revised catch](catch.md) increases the engagement from 0.99 to
1.22 mm. In the soft case the reserve rises from 0.91 to **2.28 mJ**
and the weight multiple to 2.21. Another 0.2 mm free travel drops
these to 2.08 mJ and 1.98. The middle estimate is 10.56 mJ and 6.15.
A sharp tug or moving contents remain concerns. The [simpler revision](README.md)
keeps the original loop and removes 7.07 mm at the hinges alone.
