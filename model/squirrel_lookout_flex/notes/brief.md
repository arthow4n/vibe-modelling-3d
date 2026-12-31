# CQ-006

The owner’s 31 December 2026 instruction supersedes the earlier idea
of fixing Flick alone. Make a separate squirrel with Lookout’s body,
space around the tail and removable joint style. Keep Flick’s three
bends. Hold the full upright brush under its own weight and let it
come off deliberately. Give the bed side more organic relief where
printing, strength and movement permit. Keep both existing models.
Use the Q2C with a 0.4 mm nozzle and approved printable polymers,
without added hardware. Supply STEP. Use the existing licensed real
squirrel footage for the poses.

The 30 December print reports are preserved for
[Lookout](https://github.com/arthow4n/vibe-modelling-3d/blob/59569597b5c145107a6909375f0a27d9502a015f/model/squirrel_lookout/README.md)
and [Flick](https://github.com/arthow4n/vibe-modelling-3d/blob/59569597b5c145107a6909375f0a27d9502a015f/model/squirrel_flick/README.md).
The first worked well in early use. On the second the bends worked
as intended, but the raised tail could fall off. An updated Flick
catch alone would leave the body and gap unchanged. A spring clip
would put the retention decision on layer strength and repeated flex.
Lookout already has two flat-sided, opposed pivots. A new mating
part achieves the change in one job on the existing body.

## Shape and movement

![Lookout, Flick, then Lookout Flex, at the same scale](../../../docs/images/lookout-flex/comparison.webp)

The gap here is the vertical strip of daylight between the top of
the back and the bottom of the folded brush in a side projection.
These [display measurements](sweep.json) show the visual change.
Physical spacing is checked separately on the moving solids.

| Station X in mm | Lookout | Flick | Lookout Flex |
| --- | ---: | ---: | ---: |
| −12.03 | 10.22 | 8.92 | 15.95 |
| 0.03 | 5.41 | 6.00 | 9.20 |
| 8.03 | 2.64 | 5.89 | 8.66 |

The body uses the original Lookout build. The first bearing moved
11 mm back and 3.2 mm down from Flick. Growing the narrow stem out
behind the foot brings the moving brush away from the back and keeps
its weight on the seating side of the pin even in a tight curl.

[Play the 17 pairs](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#evidence)
or [watch the original](https://upload.wikimedia.org/wikipedia/commons/e/e1/Squirrel_squealing.ogv#t=42.8,43.48).
The three turns are the same [hand-guided approximations](../../squirrel_flick/motion.py)
as Flick, one pose per frame. The lower part eases back as the tip
continues to turn down. The real animal also turns sideways. This
brush moves in one plane and stays higher at the end of the tight
curl. The reset, independent sliders and removal are manual actions.
No spring holds the individual bends at a chosen angle.

| Frame | Lift · 1076 | Turn · 1077 | Hook · 1078 |
| --- | --- | --- | --- |
| Film | ![Tail raised](../../../docs/images/flick/field-1076.jpg) | ![Middle turns](../../../docs/images/flick/field-1077.jpg) | ![Tip folds](../../../docs/images/flick/field-1078.jpg) |
| CAD | ![Lift on Lookout Flex](../../../docs/images/lookout-flex/cad-1076.webp) | ![Turn on Lookout Flex](../../../docs/images/lookout-flex/cad-1077.webp) | ![Curl on Lookout Flex](../../../docs/images/lookout-flex/cad-1078.webp) |

Frames 1070–1086 of [Squirrel squealing.ogv](https://commons.wikimedia.org/wiki/File:Squirrel_squealing.ogv)
by Doug Coldwell, 21 September 2006, cropped and converted to JPEG
under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
[Original disclaimer](https://en.wikipedia.org/wiki/Wikipedia:General_disclaimer) ·
[Frame selection and attribution](../../squirrel_flick/notes/field.md).

## Required comparisons

The four-part brush must load the actual body joint at the filmed
lift (23°, 51°, 49°) and curl (9°, 82°, 131°), an adverse upright
setting (34°, 76°, 44°) and all three upper stops (34°, 88°, 132°).
The last two are mechanical load cases. The push towards the back
is strongest when the weight sits farthest behind the pivots.
Test the contact reactions and the effect of deleting them. Compare
Flick’s raised hook with the new joint, including a non-straight exit.
Check the intentional movement, a folded-tip mistake, a side miss,
a wider opening and smaller pivots.

The print comparison requires the one-solid body bed with supports
off and the four-solid tail bed with automatic trees on, both at
0.20 mm layers in PETG. Keep the real first-layer brim, plate orientation,
full material distribution, stops and slot. The [smallest useful trial](../README.md#try-the-full-load)
pairs the new brush with an already printed Lookout body.
