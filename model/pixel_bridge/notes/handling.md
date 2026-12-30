# Can the same hand open the ring and take the weight?

[Case](../README.md) · [Lift from below](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#lift&at=15&detail=1) ·
[Turn](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#turn&at=90) ·
[Measurements](handling.json)

**Approach and transfer fail. The hold is inconclusive.** One continuous outer skin clears
the case through the sampled motion. Larger rigid fingers in the same
poses hit the ring or case in 308 of 533 positions. The independent
scene check rejects that first touch. A [second opening](#more-curl-at-entry)
uses a more bent finger and tests the two surfaces together. The
public player shows the mechanism. Treat the hand views below as offline diagnostics. A blind
pickup, especially in tight clothing, still needs a real test.

## Start with the camera down

The [earlier pocket feedback](../../pixel_grip/feedback.md) puts the
opening finger at the USB end. Hold the dummy in place against the
fabric. Reach along the shallow scoop, feel for the rounded edge with
the back of the middle finger and push along the back. Curl through
as the bow lifts. Take both sides with the same hand before lifting.
If the ring drifts, feel for an arch and sweep it around on the
supported case before trying the low reach again.

The [Ohsnap demonstration](https://ohsnap.com/pages/snap-grip-stand-tutorial)
helps distinguish starting a grip, catching a finger and carrying weight.
Its cap has its own mechanism. The recording links below are the
[earlier comparison frames](../../pixel_arc/notes/handling.md#what-a-person-actually-does).
The maker retains the footage. The images here are new calculations
on the rail case.

| Observation in the linked example | Test on Bridge |
| --- | --- |
| [0.50 s · open][reach] The other hand steadies the phone. | ![Shoulder to fingertip, camera end down and opposite hand away](reach.webp) One shoulder frame. The leg and pocket take the initial reaction. |
| [1.50 s · open][push] The finger depresses a cap. | ![Middle finger encounters the folded loop](hook.webp) On Bridge the useful push is low and along the cover. Bearing down from above can close the ring. |
| [15 s · open][pry] A second hand helps with the edge. | ![The middle finger with the back and rim hidden](palm.webp) Here the middle finger enters first. This view hides the rest of the case to show the contact. No second hand or separate nail lift in the skin calculation. |
| [11.50 s · modes][edge] One finger reaches underneath in profile. | ![Edge view of first touch](edge.webp) The leading round on the bow meets the finger above the three-layer floor. |
| [14 s · modes][grip] Neighbouring fingers spread beside the grip. | ![Side fingers closed on both edges during withdrawal](hold.webp) Take both edges at 105° before lifting 110 mm. Releasing the sides loses the unsupported balance. |
| [15 s · modes][swing] The hand comes away before a swing. | ![The supported dummy in landscape](turn.webp) Here the dummy is supported again. Loosen the grip and back out 16 mm before turning. A tight grip obstructs even a 5° turn. |
| [12 s · modes][leave] Support is still present. | ![Finger drawing out towards USB](leave.webp) Return the dummy to support before sliding the finger out. The calculation holds the bow open during exit. |

[reach]: https://ohsnap.com/cdn/shop/videos/c/vp/6a3fec6194824b42884f1924fab4b49d/6a3fec6194824b42884f1924fab4b49d.HD-1080p-7.2Mbps-60635668.mp4?v=0#t=0.5
[push]: https://ohsnap.com/cdn/shop/videos/c/vp/6a3fec6194824b42884f1924fab4b49d/6a3fec6194824b42884f1924fab4b49d.HD-1080p-7.2Mbps-60635668.mp4?v=0#t=1.5
[pry]: https://ohsnap.com/cdn/shop/videos/c/vp/6a3fec6194824b42884f1924fab4b49d/6a3fec6194824b42884f1924fab4b49d.HD-1080p-7.2Mbps-60635668.mp4?v=0#t=15
[edge]: https://ohsnap.com/cdn/shop/videos/c/vp/4b7bd71d6ca34343b5df53ad761a8faf/4b7bd71d6ca34343b5df53ad761a8faf.HD-1080p-7.2Mbps-60633077.mp4?v=0#t=11.5
[grip]: https://ohsnap.com/cdn/shop/videos/c/vp/4b7bd71d6ca34343b5df53ad761a8faf/4b7bd71d6ca34343b5df53ad761a8faf.HD-1080p-7.2Mbps-60633077.mp4?v=0#t=14
[swing]: https://ohsnap.com/cdn/shop/videos/c/vp/4b7bd71d6ca34343b5df53ad761a8faf/4b7bd71d6ca34343b5df53ad761a8faf.HD-1080p-7.2Mbps-60633077.mp4?v=0#t=15
[leave]: https://ohsnap.com/cdn/shop/videos/c/vp/4b7bd71d6ca34343b5df53ad761a8faf/4b7bd71d6ca34343b5df53ad761a8faf.HD-1080p-7.2Mbps-60633077.mp4?v=0#t=12

## Find the lower edge

[First touch and diagonal tracking](../pickup.mjs) use all fitted
surfaces. Positive opening moment means the first force tends to lift
the ring. These are geometric moments per newton at contact. Neither
available force nor static friction in a real hinge is known.

| Approach | Result |
| --- | --- |
| Straight, low | +4.20 N mm/N. Aim 6 mm either side of the nominal lane and the moment stays positive. |
| −15° and +15° | +1.62 and +3.17 N mm/N minimum. Each uses 40 steps from below and 16 lift poses, steering straight as the bow reaches 15°. Both meet the same straight lift, with 1.08 mm maximum step. |
| −25°, low | −9.70 N mm/N. It can ride over. |
| Straight, high at 3.80 mm | −21.92 N mm/N. Move down the scoop and try again. |
| Lose contact at 25° | Pulling back 2 mm opens a 0.98 mm gap. The finger can no longer drive the bow. |

In this lower stroke the full arm replay follows the straight approach.
The two diagonal entries check the whole hand to the common path.
Their different shoulder paths have not been solved independently.

| Reset a backward ring | Leave the grip |
| --- | --- |
| ![Fingertip follows the arch back to the scoop](steer.webp) | ![Fingers withdrawn with the dummy supported](release.webp) |

Direct lifting fails at many swivel angles. In the 180° reversal the
finger meets the rotor first at all three aim points. The recovery
follows one spot on an arch for 91 positions at 2° spacing. This
assumes a sticking fingertip, a free swivel and support from the
pocket. At the same wrist poses the rigid envelope reaches 3.05 mm
into the assembly. Recovery therefore fails. A normal push alone
cannot supply the turn. The swipe can
also move the entire case. No such alignment is needed to seat a bank.

With the pocket mouth level with USB the sampled skin needs about
83 mm width and 30 mm above the back at first touch, up to 114 mm
and 49 mm during the curl, and as much as 58 mm above the back
during repositioning. These estimates omit fabric elasticity and the
case thickness. If a normal pocket cannot admit the reach or the
dummy follows the push, reject the pickup.

## What the two hands tell us

[The reach](../arms.mjs) applies the [same modelling procedure](../../pixel_arc/arms.mjs)
to the current meshes. Torso yaw stays fixed and the shoulder midpoint
is (−260, 125, 675) mm relative to the dummy. USB points up. The other
arm stays idle. A seam must resist the initial push. The finger drives
the first 95° in 1° steps before curling and bracing. The same hand
takes the sides. The lift and return use 5 mm steps. The side grip
opens again on support before the loose turn and exit.

- In 533 samples, 299 positions have measured contact. The largest
  combined hand and object contact error is 0.00050 mm. The independent
  arm replay leaves 22.8 mm body clearance and 12.0° to the nearest
  joint stop. The largest wrist coordinate reaches 22.2°. The largest
  adjacent arm change is 6.35°. At the loose turn the swept case clears
  the skin by 1.69 mm with the bow still on the finger.
- The [rigid comparison](../../pixel_arc/touch.mjs) is materially different.
  At first touch the native finger reaches 2.67 mm through the cover.
  The strict scene check flags the ring as well. Peak crossing during
  the lift is 3.34 mm into the plate. The two representations have
  different outer surfaces. Neither was resized, and no collision
  allowance was increased to get the motion.
- Put the alternate finger on its own contact instead. With its lowest
  point at 0.65 mm, only 0.05 above the floor, it can open at 2° or 8°
  approach tilt. At 1.15 it opens at 8° only. At 2.15 and 3.80 neither
  works. The native nail ellipsoid meets the bow first on the low
  approach. The skin is still 2.11 mm away at the 8° and 1.15 mm
  contact. Whether a real pad catches without using a nail is unresolved.

### What if either fingertip surface can get in the way?

A [separate approach](../contact.mjs) keeps the skin and the
unmodified rigid shapes together on **one** hand at an 8° tilt.
At each angle move forward to the first of the two predicted contacts.
Check the other representation and every fixed component there.
Test the opening direction from the contact normal on the skin or
from the change in signed separation at ±0.1° on a rigid shape.

[Forty approach points and 96 lifting positions](contact.json) clear.
The native nail shape leads through 7°, the skin from 8° to 62°, and
the alternate distal shape from 63° to 95°. Peak contact error is
0.00020 mm. The largest positional increment is 1.08 mm. Minimum
clearance from the **rigid shapes** to fixed material is 0.26 mm.
The visible skin stays outside the solids. This is a geometric
sensitivity check on the opening stroke. The first-contact envelope
is a conservative construction. It cannot represent a real compliant
finger, prove nail-free opening or substitute for replaying the arms.
It ends before the loaded grip, where the representations still disagree.

### More curl at entry

| Both arms at the same shoulder positions | Middle finger above the scoop |
| --- | --- |
| ![Supported dummy on the thigh and the idle arm](bent-reach.webp) | ![The bent finger reaching in from USB](bent-hook.webp) |
| ![The bow under the bent finger with the case hidden](bent-palm.webp) | ![First contact from the edge](bent-edge.webp) |

The [alternate stroke](../entry.mjs) bends the middle and index fingers
more at the start. Slide towards the bow from below or diagonally,
keeping the fingertips facing the bow. Ease the curl up to 30° of lift,
then roll the wrist. The leading skin drives the bow. Check every
rigid shape as well as that skin. In an earlier trial rotating the hand
to match the −15° diagonal left an unresolved wrist target with 0.339 mm
combined error. A failed arm solve does not establish impossibility.

The [two-arm replay](../entry.py) solves each approach separately on the
same torso. The fingertip paths coincide after 15°. The upright hand
images above are diagnostics from the straight path.

The [three results](entry.json) cover straight entry and both 15°
diagonals. Each has 40 approach points and 96 opening poses. All 408
keep both envelopes outside the solids. The smallest measured rigid
gap is only **0.075 mm** during the +15° entry. The nail ellipsoid
clears the bow by 2.19 mm at first skin contact and at least 0.232 mm
through lift. The minimum drive is +2.90 N mm/N. At first contact the
swivel moment magnitude is 3.84–4.23 N mm/N, so the swivel could turn
away first. Pocket space increases to 54 mm above the back at first
touch and 56 mm during lift.

The [generic hand check](../../../examples/fit/trace.mjs) flags
contact on the nail side of the finger even when the rigid nail itself
has room. The model cannot show whether a particular nail, knuckle or
finger pad would actually take the force. This test ends at 95°.
It supplies no second solution for the loaded transfer or exit.

## Transfer the weight

[The equilibrium calculation](../../pixel_arc/handling.py) uses 2.943 N
near the centre towards the camera end. Leave both ideal joint axes
torque-free. Cap normal reactions at 12 N per contact, reserve 0.40 N
on the bow without friction credit on that portion, and use 32-sided
friction cones. Give the supporting plane four possible lip contacts
and sliding drag of 0.15 N per newton against the leg.

At friction 0.50 one six-contact solution peaks at 4.52 N both while
backed and free. The first uses 0.60 N of backing. At four contacts
there is a backed solution but no free balance. With just the hook
and its neighbour neither works. At friction 0.25 the free grip fails
even at six contacts. The other five gravity directions at 0.50 admit
solutions up to 5.10 N. Feasible static forces cannot predict skin
pressure, required effort, motion through cloth, shock or comfort.
The six-contact posture has **3.34 mm of overlap** on the alternate
geometry. The force result alone leaves the hold inconclusive.

## Reproduce

Run from the root with the repository environment and Node installed.

```sh
./execute.py --threads 1 model/pixel_bridge/handling.py .execution/pixel/handling.json --images
node model/pixel_bridge/pickup.mjs
node model/pixel_bridge/contact.mjs .execution/pixel/contact.json
./execute.py --threads 1 model/pixel_bridge/entry.py .execution/pixel/entry.json --images
```

[Native replay](../../../examples/fit/arm.py) uses Vikash Kumar and
Vittorio Caggiano's [MyoSim 0.2.3 right arm](../../../docs/objects/myoarm.mjs),
reflected for the left arm, under the [Apache 2.0 licence](../../../docs/objects/myosim-license.txt).
The [fitted skin](../../../docs/objects/webxr-hand.mjs) comes from WebXR
Input Profiles under its [MIT licence](../../../docs/objects/webxr-license.txt).
