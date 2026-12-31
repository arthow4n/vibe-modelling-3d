# Hold below the first ring

[Try the motion](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#remove&at=1) · [Contact sequence](../grip.mjs) · [Two-arm solve](../grip.py)

With the body on the table facing left, brace across the shoulders.
Start with the three bends opened to the print pose. Approach the
stem from above, thumb on the near side and index on the bed side.
Keep the same pinch through the turn and slide. Hold the brush
clear, reverse, ease it onto the foot, open the fingers and lift
your hand away. Keep the brace until the animal is steady.

| Approach | Pinch below the ring | Turn, seen from behind |
| --- | --- | --- |
| ![Open hand over the stem](approach.webp) | ![Thumb low on the stem](pinch.webp) | ![Far finger on the bed side](lift.webp) |
| Out | Out from behind | Release after refitting |
| ![Lift clear of the pivots](out.webp) | ![Hold both pieces](far.webp) | ![Right hand clear of the seated stem](release.webp) |

This separate reach study starts with the brace in place. The three
bends ride with the stem. It assumes their angles can be held for the
move. It omits opening the bends, setting down a loose brush, picking
it up again and lifting the whole animal. The public review shows the
parts. The contact study uses those same posed triangles with hands
added. The table extends 80 mm towards the viewer from the part
origin. Arms may pass below its height **beyond** the actual edge.

## Why these hands

The [existing recorded examples](../../squirrel_flick/notes/grip.md#compare-the-gesture)
show a bracing hand opposite a working hand. In GigaHands 036/003
007_cam1 frame 55 two hands steady a carton. In 036/012 009_cam1
frames 48 and 104 one steadies the container while the other removes
and keeps the cap. Here the working hand also has to turn the
long brush without folding it. These are gesture references. No
recording shows someone handling this model.

The original Lookout brace clears the body but exceeded the
[measured coordination](../../../examples/fit/coordination.md) review
threshold on all 121 frames. Transferring Flick’s brace directly
missed this shoulder. Keep Lookout’s thumb and index and ease the
middle and ring fingers towards the measured preference. Moving
the little finger as well put its collision shape through the table.
On the moving side a first arm interpolation crossed the stem near
the end of the turn and overshot the pronation limit. Reserve range
when solving the arm and interpolate the preferred posture between
each pair of endpoints. The native replay checks the original limits.

## What cleared

[260 mm shoulder height](hold-260.json) · [340 mm shoulder height](hold-340.json)

Both setups reached 121 poses including 64 subdivisions. At position
11 the right hand closes, at 20 the slot is aligned, at 28 the brush
is out, at 45 it is refitted and at 56 the hand is clear. The
moving pads needed at most 0.222 mm closure against a 0.26 mm
allowance. Maximum motion relative to the grip was 0.0047 mm.
The supporting pair needed 0.146 mm. Both coordination scores
stayed under 6.33 against a 6.76 review threshold. The two arms,
skin, neighbouring digits, table, body and all three moving links
participated. Each setup replays 242 limb poses.

At the lower table, 340 mm below shoulder level, peak loaded wrist
flexion fell to 22.53° from 38.61°. Native body clearance fell to
0.30 mm from 0.50 mm. The working forearm reached 89.14° pronation,
only 0.86° from the model limit in both setups. The closest hand
bound to the scene is about 0.125 mm. Small pose changes matter.
Opening the thumb by 0.03 rad lost contact, closing another 0.025 rad
crossed the stem and a 0.06 mm part slip failed the tracking check.
Reach and purchase here do not establish strength or comfort.

GigaHands examples by Rao Fu and colleagues, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
[Carton credit](../../sunglasses_wrap/notes/recordings/ATTRIBUTION.md) ·
[Cap credit](../../dental_pods/notes/recordings/ATTRIBUTION.md) ·
[WebXR hands, MyoSim and Reach&Grasp credits](../../../README.md#hand-models-in-interactive-reviews).

## The crouching body

The new body uses Flick’s original brace together with the same
moving pinch on the shared brush. Across the [260 mm](flick/hold-260.json)
and [340 mm](flick/hold-340.json) shoulder offsets each run checked
121 poses. Maximum closure was 0.222 mm for the moving pads and
0.167 mm for the brace. Relative slip stayed below 0.005 mm.
These checks use the new socket and leave comfort and actual finger
force open.

| Approach | Pinch | Turn from behind |
| --- | --- | --- |
| ![Open hand](flick/approach.webp) | ![Fingers below the ring](flick/pinch.webp) | ![Clearance at the rump](flick/lift.webp) |
| Out | Out from behind | Release |
| ![Lift clear](flick/out.webp) | ![Brace from behind](flick/far.webp) | ![Refitted](flick/release.webp) |
