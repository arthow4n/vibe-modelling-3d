# Which part of the movement can one rigid brush play?

[Watch the original from 42.8 s](https://upload.wikimedia.org/wikipedia/commons/e/e1/Squirrel_squealing.ogv#t=42.8,44.4)
or [open the file page](https://commons.wikimedia.org/wiki/File:Squirrel_squealing.ogv).
Compare the gap above the back in each column. The pictures below the
film show the **shape study**, before surface detail or working catches.
The only movement is a turn about a left-to-right line buried in the hips.

| Folded · 42.80 s | Starting to lift · 42.88 s | Clear of the back · 42.96 s |
| --- | --- | --- |
| ![Frame 1070](frame-1070.jpg) | ![Frame 1072](frame-1072.jpg) | ![Frame 1074](frame-1074.jpg) |
| ![CAD study, rest](../../renders/concepts/g-rest.webp) | ![CAD study, early rise](../../renders/concepts/g-step.webp) | ![CAD study, raised](../../renders/concepts/g-lift.webp) |
| **0°**. The upper brush returns over the shoulders. | **8°**. A small gap opens. The rigid root has already turned too. | **28°**. The end sits higher and farther back. The toy still leans forward more than the animal. |

Film stills from Doug Coldwell's *Squirrel squealing.ogv*, 21 September
2006, cropped and saved as JPEGs under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
[Original disclaimer](https://en.wikipedia.org/wiki/Wikipedia:General_disclaimer)
· [Frame numbers, extraction and full-body references](README.md).
The animal turns slightly. The CAD side views share one camera and
scale with each other. These are separate views, with no attempt to
stretch the animal onto the toy.

## Keep the rise. Drop the full flick.

Follow the fur near the base in the first two pictures. It lies just
behind the hip in both. The tip meanwhile rises by about 23 pixels.
At 42.96 s the tip has moved about 53 pixels back and 85 pixels up
relative to the low attachment. The lower bend has barely moved in the
image. Then the tip reverses above it.

| 43.04 s | 43.44 s | 43.92 s |
| --- | --- | --- |
| ![Frame 1076](frame-1076.jpg) | ![Frame 1086](frame-1086.jpg) | ![Frame 1098](frame-1098.jpg) |
| The upper end is turning away. | The end hooks back. | The brush returns forward. |

**The toy cannot make that hook.** All sections turn by the same angle.
Moving the whole brush far enough to chase the hook would swing the
lower half well away from the animal. A swivel around a vertical post
couldn't raise the end at all. The compromise is a modest lift that can
settle forward again. During removal the whole piece also translates.
That is an assembly operation.

## How much turn?

The [small calculation](motion.py) tests a rigid rotation of the *observed*
folded outline before choosing a joint. It uses ten stations up an
eye-estimated centreline, equally spaced along each projected curve.
The first point is aligned near the root. The sampled points correspond
by fraction of length, with no scaling. These are comparisons of shapes.
Changing perspective, blur and depth confound the motion of the fur.

Use the command below from the repository root.

```sh
./execute.py model/squirrel_lookout/notes/field/motion.py
```

With a trial centre 6 pixels forward of the guessed root and 18 above it,
the best fit to the first lift is 8.1°, then 28.2°. This places the turn
inside the haunch. Moving the centre to the root itself or as high as
20 pixels above it gives fits of 22° to 30° at 42.96 s. There is no
measured hinge location on the animal.

| Motion from the folded outline to 42.96 s | RMS miss at ten stations | Miss at 20% / half / tip |
| --- | --- | --- |
| Stationary | 45.9 px | 1.2 / 10.6 / 100.2 px |
| Swivel about vertical | At least 39.3 px from height alone | No lift at any station |
| First sketch, 36° rise | 29.9 px | 17.3 / 31.5 / 42.0 px |
| Shorter rise, 28° | 28.2 px | 13.8 / 24.0 / 50.9 px |

The small difference in total error cannot pick an exact angle. I chose
28° to keep the middle closer to the body while still showing daylight
under the brush. The tip will fall short. Extending the same calculation
to 43.04 s gives a worse miss of 39.5 pixels, even at 28°. The later
bend should stay out of a rigid replay.

## What stays on the animal?

| Earlier recessed bar | Two inward pivots | Body with tail removed |
| --- | --- | --- |
| ![Wide slot with exposed crosspiece](../../renders/concepts/bar.webp) | ![Narrower rounded recess between two hips](../../renders/concepts/g-straight.webp) | ![Rounded haunch without a rear extension](../../renders/concepts/g-naked.webp) |
| A rectangular opening still reads as a separate fitting. | About 4.2 mm across. Two short ends sit inside the opening. | There is a visible recess from behind. No shelf or pin projects past the rump. |

| Side with the tail removed | Folded at the hips | Raised at the hips |
| --- | --- | --- |
| ![Uninterrupted side profile](../../renders/concepts/g-off.webp) | ![Folded connection](../../renders/concepts/g-root.webp) | ![Raised connection](../../renders/concepts/g-high.webp) |

The two inside pivots preserve the transverse motion without a visible
bar. The root needs a narrow neck and a rounded underside to avoid a
square step at the base. The shell still has to print around the opening.
The stud ends must carry the load, leave enough room to turn and prevent
release in the middle of the stroke. This comparison selects a direction
for those tests.
