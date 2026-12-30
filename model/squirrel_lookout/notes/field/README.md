# Where does the brush start?

The side view in Washington shows a narrow root leaving the **back of the
hips**. Follow the line of the spine down to it. In Brooklyn the bushier
part turns up *behind* the animal and folds forward, close to the back.
Both views rule out starting the brush on a ledge below the feet.

| Watch from four paws | Root behind the haunch | Brush folded forward |
| --- | --- | --- |
| ![Squirrel facing left with front paws reaching out and knees tucked](watch.jpg) | ![Slim dark root leaving a rounded rump in a rising diagonal](launch.jpg) | ![Crouched squirrel with a thick tail arcing over its back](rest.jpg) |
| [St James's Park, London, 8 July 2013](https://commons.wikimedia.org/wiki/File:Sciurus_carolinensis_in_St_James%27s_Park_06.jpg). Picture by M0tty, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). | [Washington, DC, 13 July 2012](https://commons.wikimedia.org/wiki/File:Sciurus_carolinensis_-_2012-07-13.jpg). Pierre-Selim Huard (PierreSelim), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). | [Prospect Park, Brooklyn](https://commons.wikimedia.org/wiki/File:Squirrel_in_Prospect_Park_(20236).jpg). Rhododendrites, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). |

These are the 960 pixel Wikimedia Commons previews, with no further
changes. Each retains the licence next to it. The Brooklyn file's date
and caption disagree on the year. For the eye surround, short muzzle
and ear rims, see also [Charles J Sharp's close view](https://commons.wikimedia.org/wiki/File:Grey_squirrel_(Sciurus_carolinensis)_02.jpg).

The London pose leaves the mouth empty, the head up and the forepaws
clear of the face. The forefeet reach forward of the elbow and the
hindfeet point toward them. The chest stays low. The Washington animal
stands taller. I took the lower posture as the starting point for the
toy so there's room over the neck for the folded brush and room at the
shoulders for the hand holding it still.

## Watch the lift

[Play Doug Coldwell's original recording](https://commons.wikimedia.org/wiki/File:Squirrel_squealing.ogv)
from 42.80 s. At ordinary speed the brush goes up in a flash. Step through
the first four pictures to see which part changes direction most.

| 42.80 s · 1070 | 42.88 s · 1072 | 42.96 s · 1074 | 43.04 s · 1076 |
| --- | --- | --- | --- |
| ![Tip just over the ears](frame-1070.jpg) | ![Gap opens over the back](frame-1072.jpg) | ![Tip points up and forward](frame-1074.jpg) | ![Tip bends back above the middle](frame-1076.jpg) |
| The brush follows the back. | Light shows below the tip. | The end rises sharply. | The tip turns again while the lower curve stays close to the hip. |

| 43.44 s · 1086 | 43.92 s · 1098 | 44.08 s · 1102 | 44.32 s · 1108 |
| --- | --- | --- | --- |
| ![S shape](frame-1086.jpg) | ![Brush across the back again](frame-1098.jpg) | ![Nearly straight rising tail](frame-1102.jpg) | ![Tip folds down behind](frame-1108.jpg) |
| The tip trails back above an S bend. | It comes forward over the back again. | The brush rises, this time much straighter. | A tight hook forms behind the animal. |

All eight crops come from [*Squirrel squealing.ogv*, 21 September
2006](https://upload.wikimedia.org/wikipedia/commons/e/e1/Squirrel_squealing.ogv)
by uploader Doug Coldwell, shot on a Sony P72. They retain
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) and the
[source disclaimer](https://en.wikipedia.org/wiki/Wikipedia:General_disclaimer).
I decoded the original 640 × 480 Theora video at 25 frames/s, cropped
286 × 270 pixels starting at (182, 48) and saved still JPEGs. No sound,
retiming, interpolation, mirroring or tracing. Numbers above are zero-based
frames, checked against presentation times. Some pictures repeat.

For example, after saving the original, extract the third image with

```sh
ffmpeg -i Squirrel_squealing.ogv -an -vf 'select=eq(n\,1074),crop=286:270:182:48' -fps_mode vfr -frames:v 1 -q:v 2 frame-1074.jpg
```

The original has SHA-256
`0a871db88b9fa382e1b0bc2bed97fc4a3a3686447f59023b17d7ae147dffd297`.

## Where the analogy stops

Compare the same recording at 24.16, 24.48 and 24.80 s. The brush
first hangs below the support. Its lower part swings upward and the
rest folds along the back. At 60.00 to 61.28 s, facing the other way,
the animal lowers a tall loop until the end hangs over the edge.
These are different postures. A toy standing on a table can't copy
a sweep below its feet.

An independent check is [*Grey squirrel video* by Gails_pictures](https://commons.wikimedia.org/wiki/File:Grey_squirrel_video.webm)
(Forest of Dean, 23 February 2018, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)).
Look at the first 0.7 s of the original. The brush near the trunk
sweeps down and up, with pronounced changes of curvature. Motion blur
and the branch make the exact root hard to follow. In contrast,
[the perched squirrel in Central Park](https://commons.wikimedia.org/wiki/File:Squirrel_squawking_in_Central_Park_(92123).webm)
by Rhododendrites offers a quieter check on how closely the fur can
follow the back.

The moving edge in these films is fur. We cannot see an individual
vertebra, measure a free joint angle or identify the same hair from one
picture to the next. The views show a low attachment and a large change
in height. They also show a tip that can reverse direction while the
lower brush hardly moves. A single solid brush can give the rise and
return. Its lower part will turn too far during the fast tip flick.
