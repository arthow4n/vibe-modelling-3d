# Can you reach the brush and toothpaste?

[Try the hand positions](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#pods) ·
[Compare all three at one scale](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#compare)

<img src="../../docs/images/dental-pods/three-open.webp" width="730" alt="The stand at left holds both items upright. The pods in the middle separate. The flat case at right opens across the front.">

All three are unprinted. From left to right, choose the [stand](../dental_cup/README.md)
to leave the kit upright at the sink, the [pods](README.md) to cover the
items separately or the [front opening](../dental_wrap/README.md) for a
lighter case with the cap up. I would try the short front section and band
first. They test the main uncertainty for 39 g and the band can go on the
finished case. For separate access, start with the 27 g thread and slide.

## Two pods

**Do not copy the short-lid regrip in the older viewer.** The local
clearance check below passed. Connecting the forearms to one person
failed. [See the recorded turns, the failed step and alternatives
with both arms attached](notes/turn.md).

Brace the **narrow** body, even to undo the wider lid. Its lid stops the
other body sliding up the rail. With the tall lid off, either support the
narrow body or separate the two. Put each loose cover somewhere dry.
The [short lid](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#pods&do=short&at=30)
has less finger room beside the tall one. A long swing can hit it.
The proposed turn uses six short strokes with a release and new grip
between them.

| Motion with the other item covered | Positions checked | Example skin gaps at the grip |
| --- | ---: | --- |
| Tall lid, approach through lift | 106 | 0.25 and 0.27 mm |
| Short lid, approach through lift | 106 | 0.21 and 0.24 mm |
| Brush, reach to 124 mm up | 26 | 0.45 and 0.15 mm |
| Tube, reach to 124 mm up | 26 | 0.23 and 0.17 mm |

The narrow body is the harder end to hold in a simple torque estimate.
For two opposite pads and no other contact, the normal force per pad is
`torque / (2 × friction coefficient × radius)`. With an **assumed**
0.10 N·m opening torque and coefficient 0.25, that gives about 10.5 N
per pad at the 19.12 mm body, 7.9 N on the tall lid and 6.4 N on the
short one. Halving friction doubles those forces. The real hand can use
more fingers and the ribs. It must also support the weight and steady
the offset pod. Neither torque nor friction was measured.

Keep the bristles clear while lifting the cover. Turn the narrow side
towards the working hand to reach the handle above the switch. Try this
with the actual other lid in place. The small joint sample cannot check it.

## Front opening

[Push the ledge up](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#wrap&do=band&at=3)
while gripping both halves below it. The example widens the long faces
of the band to get past the two stops. See the [rigid and widened
checks](../dental_wrap/print.md#where-the-route-needs-give). Keep the
halves together as you move your hand under the bottom. Tip the back
into the supporting hand. Pull the face straight out.

| Motion | Positions checked | Example skin gaps at the grip |
| --- | ---: | --- |
| Band, reach to 138 mm up | 54 | 0.26 and 0.19 mm across the band, 0.40 and 0.39 mm at the ledge |
| Front, reach to 63 mm out | 31 | 0.15 and 0.18 mm at the narrow end |
| Tube, draw the cap forward | 27 | 0.65 mm above the cap |
| Tube, pinch, lift and remove | 50 | 0.19 and 0.34 mm |
| Brush, grip, tip and remove | 55 | 0.83 and 0.32 mm |

One direct pinch put a middle finger through the brush. Instead,
[draw the cap forward](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#wrap&do=tip&at=6)
with one finger. A 6° tilt about the front edge of the seal brings the
cap about 16 mm closer. Open the thumb and shift the wrist slightly as
you take the sides of the cap. Lift 17 mm along the tube and pull it
clear. A separate [solid check](../dental_wrap/review.py) found no
overlap above 0.001 mm³ with the soft heel, back or brush at 42 positions.
The assembly video shows the simpler straight placement for packing.

Check whether the cap slips back during the change of grip. Try a damp
finger and check the lid stays on the tube. Keep the heel seated as
you lift the brush. The loose pieces have to go somewhere during use.
The tray stays in the supporting hand.

## What was checked

Run `node model/dental_pods/handling.mjs` from the repository root.
The [check](handling.mjs) uses the [same hand positions](../../docs/objects/dental-holds.mjs)
and [motion](../../docs/objects/dental-handling.mjs) as the review.
The two shape files come from each model's `review.py --write-scene`.
Shell vertices are rounded to 0.01 mm. The coloured contents reuse
[the stand's profiles](../../docs/objects/dental-cup.mjs) with the
brush straight and the tube reversed in the front opening.

The [MyoSim](../../docs/objects/myosim-license.txt) joint shapes and
the articulated [WebXR](../../docs/objects/webxr-license.txt) skin,
including wrists and forearms, cleared the other hand and the visible
parts at the listed samples. The test also checks the fingers against one
another and tendon landmarks against skin. The table gives distances
from selected skin vertices to the display meshes. Gaps under 1 mm
indicate proximity in this model. They do not prove purchase.

The examples use one hand size. Each action starts with the supporting
hand in place. Grip changes between actions, handoffs, the rest of the
body, wet grip, tissue compression and the force to hold the contents
are untested. The motion between samples could still catch. The
[loose-parts checks](assembly_guide.py) and the [tray checks](../dental_wrap/assembly_guide.py)
separately test rigid part placement. Both cases need a real print.

## Review checks

On 29 December 2026, both guides ran from a local Pages build in Chromium 151 with
a 1400 × 910 desktop viewport and a 390 × 844 touch viewport. In each
assembly, **Play all** reached the end. **Inspect step** allowed a closer
look at a blocked position and its clear alternative. A two-point mark
and two numbered notes survived copying and reopening the sketch at the
other screen size. The hand views also restored the selected surface and
sketch.

| Silent MP4 from the Video button | 1280 × 720 | 720 × 1280 |
| --- | --- | --- |
| Pods | 1.5× · 945 frames | 8× · 178 frames |
| Front opening | 8× · 191 frames | 1.5× · 1,014 frames |

All four downloads decoded as H.264 at 24 fps. Sample frames showed
the step captions and the red overlap warning at the band stops.
These checks used a desktop browser with touch emulation for the narrow
layout. A particular phone's encoder and available memory may differ.
