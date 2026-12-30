# Can a finger lift the bow and keep hold?

[Arc](../README.md) · [Lift](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#lift&at=16&detail=1) · [Turn](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#turn&at=90) · [Pocket calculation](handling.json)

**Try the low catch first, with the sample backed and unloaded.** The
same finger can ride over a folded bow, or turn the swivel away. Take
the edges as well before transferring any weight on a caught dummy.

Two digital hands disagree about how much space the fingertip needs.
The visible skin can slide in. The separate rigid finger envelopes hit
the cover and bow in that pose. The player shows the **mechanism**.
These offline hand views explain where to test it. They do not establish
a successful pickup.

## What a person actually does

The [owner's handling record](../../pixel_grip/feedback.md) puts the camera
end inside the pocket. The middle finger reaches from USB, sometimes
diagonally. A [published demonstration](https://ohsnap.com/pages/snap-grip-stand-tutorial)
shows the difference between opening a grip and taking the weight.
Its spring cap works differently from the printed bow. The demonstrator
usually supports the phone with the other hand. For Arc this argues
for a broad, low catch and keeping the case supported while changing grip.

The left column links the original Ohsnap clips, with time in seconds
from the start of that file. Use the linked time or seek the file to the
marked frame at 24 fps. Copyright remains with the recording owner.
No footage is redistributed. The right column is a model of Arc.

| Recorded action | Arc simulation and difference |
| --- | --- |
| [Open · 0.50 s, frame 12][open05]. One hand steadies the phone. A fingertip comes in at the edge, with the rest of the hand outside. | ![Shoulder-to-hand reach with the opposite arm away](reach.webp) The dummy is camera down against the thigh plane. The other hand is idle. The pocket has to oppose the downward push. |
| [Open · 1.50 s, frame 36][open15]. The finger presses the cap down and in. | ![View from behind the knuckles at first contact](hook.webp) Arc needs a push along the back that lifts the bow. Driving down from above can close it. |
| [Open · 15.00 s, frame 360][open150]. A second example pries under an edge with two hands available. | ![Palm side, with the phone, cover, rim and rigid plate hidden](palm.webp) The low reach uses the middle finger and leaves the other fingers free. The cover and phone are hidden here only. |
| [Grip modes · 11.50 s, frame 276][modes115]. In profile a single finger goes under the upper plate while the other hand supports an end. | ![A side view of the middle fingertip meeting the folded bow](edge.webp) The difficult moment for Arc is earlier, getting the rounded edge off the back with that same finger. |
| [Grip modes · 14.00 s, frame 336][modes140]. A separate front view shows the neighbouring fingers spread beside the grip. | ![Raised dummy with the middle finger through and the thumb and little finger on the sides](hold.webp) This is the last loaded pose, 110 mm up. Both side fingers help in the force example. Pressure on the skin is unknown. |
| [Grip modes · 15.00 s, frame 360][modes150]. The other hand moves away. The next movement is a free swing. | ![The bow stays on the finger as the case turns to landscape](turn.webp) Here the dummy is supported again. The same hand loosens and backs out 16 mm before the case can turn. The hand turning the case is omitted. Do not copy the free swing. |
| [Grip modes · 12.00 s, frame 288][modes120]. The supporting hand is still present at the cut. This view does not show putting a phone away. | ![Finger drawing out of the raised bow](leave.webp) Return the dummy to support before sliding out. A separate hand must keep the bow open if it falls. Closure and pocket fabric are unobserved. |

[open05]: https://ohsnap.com/cdn/shop/videos/c/vp/6a3fec6194824b42884f1924fab4b49d/6a3fec6194824b42884f1924fab4b49d.HD-1080p-7.2Mbps-60635668.mp4?v=0#t=0.5
[open15]: https://ohsnap.com/cdn/shop/videos/c/vp/6a3fec6194824b42884f1924fab4b49d/6a3fec6194824b42884f1924fab4b49d.HD-1080p-7.2Mbps-60635668.mp4?v=0#t=1.5
[open150]: https://ohsnap.com/cdn/shop/videos/c/vp/6a3fec6194824b42884f1924fab4b49d/6a3fec6194824b42884f1924fab4b49d.HD-1080p-7.2Mbps-60635668.mp4?v=0#t=15
[modes115]: https://ohsnap.com/cdn/shop/videos/c/vp/4b7bd71d6ca34343b5df53ad761a8faf/4b7bd71d6ca34343b5df53ad761a8faf.HD-1080p-7.2Mbps-60633077.mp4?v=0#t=11.5
[modes140]: https://ohsnap.com/cdn/shop/videos/c/vp/4b7bd71d6ca34343b5df53ad761a8faf/4b7bd71d6ca34343b5df53ad761a8faf.HD-1080p-7.2Mbps-60633077.mp4?v=0#t=14
[modes150]: https://ohsnap.com/cdn/shop/videos/c/vp/4b7bd71d6ca34343b5df53ad761a8faf/4b7bd71d6ca34343b5df53ad761a8faf.HD-1080p-7.2Mbps-60633077.mp4?v=0#t=15
[modes120]: https://ohsnap.com/cdn/shop/videos/c/vp/4b7bd71d6ca34343b5df53ad761a8faf/4b7bd71d6ca34343b5df53ad761a8faf.HD-1080p-7.2Mbps-60633077.mp4?v=0#t=12

## Find the edge

The [first-contact search](../engage.mjs) translates the actual complete
hand mesh towards the visible bow and solves for the first touch, including
edge contacts. A low approach on an earlier shape crossed the USB web
through the first few degrees. Moving up lost the useful moment. The
final scoop opens down to the three-layer cover.

Use the low point of the middle fingertip **1.15 mm above the dummy
back**, 0.55 above that cover. The finger lane passes 1.66 mm off centre.
The table takes a newton along each contact normal. Positive torque about
the printed ends raises the bow. Swivel torque acts about the other axis.

| Approach from USB | Opening, N mm | Swivel, N mm |
| --- | ---: | ---: |
| −25° | 1.62 | −3.95 |
| −15° | 2.11 | 0.73 |
| Straight | 4.69 | 1.75 |
| +15° | 3.66 | 1.69 |
| +25° | 1.13 | 3.92 |
| Straight with the pad at 3.80 mm | −21.34 | 0.77 |

A light push can swivel the bow away at a diagonal. Even straight on,
an illustrative 0.20 N opposing force at a 28 mm lever would need about
1.19 N along the normal at first touch, before friction. At +25° it
would need about 4.96 N. Fabric drag, hinge friction and actual effort
are unknown. **Park the bow over the scoop.** The [off-centre test](../../../tests/pixel-arc.test.mjs)
keeps the approach straight and moves the folded swivel instead. Both
20° errors still give positive drive. Both 45° errors reverse it.
[Moving the lane](touch.json) 6 mm either side still works at zero.
Combining a 6 mm shift to the right with a −20° swivel changes +3.83
to −3.12. At 90° either way the swivel blocks the low approach.
These checks start just before contact, after the USB lip.

### If the bow has turned away

![A middle finger on the flat of one arch, with the bow sideways](steer.webp)

Try sweeping the top of an arch back while the dummy is supported.
The [recovery path](../engage.mjs) starts with the bow pointing at
the camera. The middle pad follows the same spot on an arch for
91 positions at 2° intervals, comes clear and starts the low reach
again. This takes a 41 mm sweep. A purely downward push cannot turn it.
For example, 1 N down and 0.30 N tangential gives 6.16 N mm about the
swivel. This needs the finger to stick and the disc to turn before the
whole dummy moves. Pressure also raises the drag on the cover.
Neither friction nor fabric support is known.

At the first low touch, the hand projects 30 mm above the rigid back
inside the pocket, with 84 mm of hand width at a mouth level with USB.
Through the curl these figures rise to 49 and 114 mm. The recovery
and second approach need up to 58 mm above the back. These dimensions
come from clipped hand triangles. They exclude the thickness of the
case, the mouth position relative to the hand, and fabric tension.
Try this in an open pocket. If the dummy follows the finger or access
takes two hands, this pickup has failed.

## Follow one reach

[Arm replay](../arms.mjs) uses the [same hand](../../../docs/objects/three-hand.mjs)
as the [earlier pickup study](../../pixel_three/notes/design.md#pulling-towards-usb).
The camera points down the leg. World up is towards USB, world X
points out of the back and the shoulder midpoint is (−260, 125, 675)
mm relative to the dummy back centre. Torso yaw is fixed. The leg
is a support plane, with four possible reactions on the front lip.
The lower pocket seam has to keep the dummy from sliding down during
the initial push. Clothing, shoulder girdle compliance and the exact
hand-off back to support are absent.

- The right hand approaches in 1 mm increments. The middle finger
  drives the bow from 0 to 95° in 1° increments, then advances a
  further 8 mm and curls. The contact is on the back of the finger
  during opening, checked against the imported flexor direction at
  every step. The smallest opening moment per newton was 4.69 mm.
  Removing the driver by withdrawing just 2 mm at 25° leaves a
  clear hand and a 0.93 mm gap. It can no longer do the job.
- Close the index and ring fingers against the case and swivel,
  then take the edges with the thumb and little finger. Lift the
  whole assembly in 5 mm increments and return it to its original
  support before loosening. Check the same skin, both arms, neighbouring
  fingers, palm and wrist at each sample. Under load the contacts
  travel with the case.
- A 5° turn with the side grip held cuts through the soft rim.
  Backing out 16 mm at 105° leaves the finger in the bow, while the
  hand clears the turning parts. Over the whole disc swept by the
  case the lowest relevant hand surface is about 4 mm above the rim.
  The bow and swivel stay stationary. The illustrated 90° turn is
  a clearance check with external support. Support the dummy before
  turning it back and sliding the finger out towards USB.
- The 105° path has 534 sampled positions, including 190 to reset
  a backward bow. The two hands stay apart
  and all named skin contacts land within 0.001 mm in the numerical
  replay. The solution leaves about 9° to the nearest arm stop and
  reaches about 22° on the largest wrist coordinate. The largest
  adjacent arm change is 7.5°. This is a sampled path. It leaves out
  the time history, muscles, clothing and deformation.

**The stricter check fails.** At first touch the alternate rigid distal
finger shape reaches about 2.67 mm through the cover. The nail shape
overlaps the bow by 0.88 mm. The index shape later reaches as much
as 3.92 mm into the rim. During the sweep the deepest alternate
overlap is 2.91 mm. The continuous outer skin clears at those
samples. The [standard scene check](../../../examples/fit/scene.mjs)
rejects the first grip. The finger envelopes have not been resized
or given a larger allowance. There is no certified hand playback.

[Try the alternate geometry on its own](../touch.mjs). Put its lowest
middle-finger point 1.15 mm above the dummy and find the local contact
again. The nail ellipsoid reaches the bow first. Raising the bow by
0.05° separates the shapes, lowering it by the same angle gives overlap.
This agrees with a lifting push. At 3.80 mm the round distal pad
contacts first and the signs reverse. At the low native contact the
visible skin is **2.08 mm away**. The two digits give a similar warning
about height but disagree about where first contact occurs.

## Which grip can support a dummy?

[The balance calculation](../handling.py) applies 2.943 N near the centre
of the case towards the camera end. Leave the two bearing axes free
of torque. At each named contact allow up to 12 N normal force. Require
0.40 N against the bow without crediting its friction. Use 32-sided
friction cones on the other forces. Assume sliding cloth drag of 0.15 N
per newton against the leg when backed. The figures below use an
illustrative skin friction coefficient of 0.50 and one force solution
per posture.

| Strategy | While backed | After leaving the pocket | Release and decision |
| --- | --- | --- | --- |
| 105° lift | Middle finger alone fails. With two neighbours, 7.62 N goes into the backing. | With the side grip, a solution uses 2.89 N on the bow and 6.01 N at the little finger. Removing the side grip fails. | Return to support, loosen, back out to turn and slide clear. Use this angle for the trial. |
| 125° lift | The same three fingers need 8.75 N against the backing. With all five fingers, 5.40 N still goes into it. | No free balance at 0.50. It becomes possible at 0.75. | The supported return and withdrawal also clear the visible skin. The extra 20° did not help the unsupported transfer. |

At 0.25 both free holds fail. At 0.50 the selected grip admits a
solution in each of six gravity directions, though one sideways case
uses 11.69 N at the thumb. The deeper posture fails in both sideways
directions and with the screen up. A feasible set of forces says
nothing about local skin pressure or whether a real hand would choose it.
Use the [independently caught dummy](../README.md#try-the-complete-case)
to test the reach and transfer. Never rely on one hooked fingertip.

| Leave the ring | Try the right hand in portrait | Check the thumb on the left |
| --- | --- | --- |
| ![Open hand withdrawn from the supported bow](release.webp) | ![Middle finger through the raised bow and other fingers around it](reading.webp) | ![Screen and left thumb above its lower half](front.webp) |

## Does the hand fit while reading?

[This separate check](../reading.mjs) places a supported dummy in
the earlier [loose grip](../../../docs/objects/three-hold.mjs). The
original posture clipped the rim. Shift the wrist 2 mm out, 0.4 mm
towards USB and 0.05 mm towards the glass in the starting grip frame.
Change the thumb and index settings by +0.010 and −0.012 rad.
Keep the same size hand. With the bow up 105°, turn it from 80°
to 112° on either side. The thumb moves above the lower screen.

Both the skin and the anatomical shapes clear the case at
[33 readings per hand](reading.json). The smallest anatomical margin
is 0.13 mm. At the ends the middle finger is 1.69 mm from the bow
and the round thumb tip is 0.67 mm above the screen. These are loose
poses ending at the forearm. No thumb press, load, transfer between
hands or automatic move from pocket to reading is implied.

The two [assumed camera crops](../../pixel_grip/camera.md) use 82°
and 123° diagonal fields, with the viewpoint 2.5 mm above the back.
No hand triangle crosses either crop at these reading settings.
Each print also clears in this test, including the bow at each
integer lift from 0 to 130° and 36 swivel angles 10° apart. The actual
lens positions, flare and distorted edge of the wide view remain unknown.

## Reproduce the study

Run `./execute.py model/pixel_arc/handling.py --images --report .execution/arc-hand.json`
from the repository root. Run `node model/pixel_arc/touch.mjs` for
first contact and `node model/pixel_arc/reading.mjs --images` for the
two loose grips and camera checks.

The [MyoSim 0.2.3 chain](../../../docs/objects/myoarm.mjs)
uses Vikash Kumar and Vittorio Caggiano's right arm, with a reflected
left arm and [Apache 2.0 licence](../../../docs/objects/myosim-license.txt).
The fitted [WebXR hand](../../../docs/objects/webxr-hand.mjs) comes from
WebXR Input Profiles under its [MIT licence](../../../docs/objects/webxr-license.txt).
[Native replay](../../../examples/fit/arm.py) solves both wrist frames
and checks joint limits and body gaps. The left arm stays at rest throughout.
