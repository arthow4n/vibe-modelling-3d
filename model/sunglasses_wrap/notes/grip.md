# Why the first wrap grip failed

The owner rejected the hand posture at [47° front bend](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=46&eye=-0.26429%2C0.26287%2C0.6).
The strip and full case are unprinted. This is feedback on the shown
action. It does not settle whether a different grip could work on a print.
[Compare the replacement grip with recordings](comparison.md).

![Rejected opening in the original shared view, from above and from below. The spread right hand hangs over the narrow shield.](rejected-grip.webp)

These are browser captures of [5d5b4f5](https://github.com/arthow4n/vibe-modelling-3d/tree/5d5b4f5487edbe26343ea59ce9865b6fd89fbd94).
Viewed from the front the fingers seem to rest on the shield. From below
there is air beneath them. The thumb and four fingers follow the flap as
one frozen shape. Later the right arm disappears before the roof rises.
The caption still asks the reader to guide it.

## Measure before changing it

At slider 46 the front bend has **46.7° left**. The flap has turned
43.3°. Using the bend reading as the rotation would test the wrong pose.

| Question about the old view | What the geometry shows |
| --- | --- |
| Is the thumb floating? | Its pad comes within 0.138 mm of the lower edge. This is plausible purchase with a small amount of skin closure. Force in the pulling direction is a separate question. |
| Is the hand guiding both sides? | The index is 4.95 mm from the visor. The other three tips are 15.34, 21.55 and 37.54 mm from the roof. Only the thumb is close. |
| How open is the hand? | 100.27 mm between the outer ends of the distal thumb and index capsule axes, over a wrist to middle knuckle distance of 81.53 mm. The separation stays fixed as the tab turns. |
| Can it press the bar back? | The nearest thumb surface is 0.18 mm away but on the nail side. The contact is 14.15 mm behind the plane through the distal capsule axis perpendicular to the palmar direction. |
| What about the other hand? | The supporting index, middle and ring pads come within 0.26, 0.30 and 0.78 mm of the back or underside. The low thumb is close to the front wall on the wrong side of its pad. |
| Should the whole sequence be discarded? | In the separate frame pickup the thumb and index have opposed pad directions across the rim, at gaps of 0.62 and 0.35 mm. Retain the pinch and test the arm and lens clearance. |

Distances use the [visible triangles](../../../examples/fit/action.mjs).
The signed side uses the [direction of distal flexion](../../../docs/objects/myohand.mjs).
The thumb can deliberately use its side or nail for another job. This
case calls for bearing on a soft loop without needing a fingernail.

The [old check](https://github.com/arthow4n/vibe-modelling-3d/blob/5d5b4f5/model/sunglasses_slide/hands.mjs)
passed 101 samples per direction. The smallest screened wrap clearances
were 0.329 mm within either hand, 7.86 mm between hands and 0.035 mm
from the body or cover to a native shape. All can be positive with
**no grip at all**. The separate [load study](../../sunglasses_slide/notes/handling.md)
allowed 0.90 mm of skin closure at selected poses. A feasible force
distribution there cannot certify the intervening movement.

The [old placements](https://github.com/arthow4n/vibe-modelling-3d/blob/5d5b4f5/docs/objects/sunglasses-grips.mjs)
took two snapshots from a hinged case, rotated each with a different
mechanism and let the forearms start wherever they landed. The check
skipped absent hands. Joint ranges survived those rigid transforms
automatically. Neither elbow had to meet a shoulder. The slide shared
the problem on closing, with its closest thumb surface about 11.8 mm
behind the palmar plane.

Run `node --test tests/action.test.mjs` to recreate both rejected wrap
poses against the actual loop and visor. Keep these tests even if a new
solution uses a different grip.

## Compare with real actions

In [Fu et al., GigaHands](https://arxiv.org/abs/2412.04244), look at
`p036-tea/003`, cameras ending `007_cam1`, `014_cam1` and `030_cam1`,
frames 48–120. The left hand steadies and turns a box on a transparent
surface. The right thumb works under the flap, with the fingers grouped
above. The fingers flex as it rises. The hand leaves the edge once it is
open. From above alone the thumb is hard to place. The underside view
at frames 56 and 69 resolves it. The table, light carton and free movement
of the box all make that task easier than peeling this buttoned wrap in air.

As a second comparison, `p019-makeup/024`, cameras ending `007_cam1`,
`020_cam0` and `030_cam1`, frames 0–79, shows a person opening a
palette with both hands near its ends. The grip then changes to take a
tool. In [a glasses-case demonstration](https://pixta.jp/footage/135821674)
look at the change from lid to glasses in the first six seconds and
the reverse from about 12 seconds. In [the tabletop example](https://elements.envato.com/black-frame-mens-sunglasses-with-glasses-MYP4NJ5)
watch which hand keeps the lid out of the way as the other takes the
frame near its bridge. Neither shows a two-band cover or measures force.

To compare opening widths, use the [dataset](https://huggingface.co/datasets/freddie007/GigaHands/tree/0908ac4be5688d8c5c881807348e872c3e67cba9)
under its **CC BY-NC 4.0** terms. Pair each row of
`keypoints_3d/<sequence>/right.jsonl` with its `chosen_frames_right.json`
frame number. Use Euclidean distances in the first three columns.
For each centre frame take the median over that frame and its two
neighbours on each side.

| Sequence and centre frames | Thumb tip to index tip, joints 4 and 8 | Same distance divided by wrist to middle knuckle, joints 0 and 9 |
| --- | --- | --- |
| Tea 51, 75, 91 | 31, 24, 20 mm | 0.30, 0.23, 0.19 |
| Palette 30, 40 | 32, 32 mm | 0.27, 0.26 |

Two observations are useful here. The fingers work near the operating
edge, and the aperture changes through the motion. Compare the old
model's constant ratio of 1.23. The tracked points and capsule ends
are different landmarks, the hands differ in size and triangulation
can fail under occlusion. These values motivate a closer grip and a
release check. They set no human limit. See the [camera excerpts and
licence](recordings/ATTRIBUTION.md). No source mesh or motion track is
included here.

## Between the slider settings

Even the [first full-arm replay](https://github.com/arthow4n/vibe-modelling-3d/tree/0208aaf10fe147c0b0439402a6461f8696935463)
missed two collisions. Each endpoint of closing steps 25–26 and 29–30
passed. At 25.5 the little finger's distal ellipsoid crossed the visor
by about 0.90 mm in the conservative bound. At 29.25 the **visible
skin** crossed the loop in 14 triangle pairs. A single midpoint test at
29.5 missed the latter. The [regression](../../../tests/refine.test.mjs)
keeps the old angles with the actual case. The same screen rejects
reaching straight through the upright shield and accepts a direct reach
where the slide leaves space.

The index still presses the bar. I changed how the free fingers bend
and spread around it. On opening I relaxed the index into and out of
its short job guiding the flank. Previously 28 opening steps and 22
closing steps exceeded the [glove comparison threshold](../../../examples/fit/coordination.md).
The largest scores in the updated paths are 6.16 and 6.62, below 6.76.
The closing peak still occurs near the loop. Full finger independence,
contact force and comfortable control at this height remain open.
The [new samples](../../../examples/fit/refine.mjs) follow the same
pose functions between ticks. They cannot prove continuous clearance.
