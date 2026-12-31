# Which principle deserves a case?

[Case and decision](../README.md) · [Real examples behind the comparison](research.md)

**Rejected.** Both forced hand paths failed. The [commercial comparison](control.md) could only reproduce insertion through an already open ring. Real pickup remains inconclusive. [The second search](second-search.md) reopens the case layout and the way the finger supplies the force. The two integral ends of the hoop run directly inside a circular recess in the back. The line between them is a chord of that circle. They turn together around the back and the hoop can tilt on them. This puts the whole mechanism inside the camera-end and USB-end outlines. It needs no separate swivel plate, latch, spring or inserted pin.

## What loses before CAD

In every comparison the fixed back has to protect the phone, stay with it under a pull and support a bank. The rim must clear the controls, case ends and screen. The same requirements for the Q2C, separated jobs, assembly, full review and tests apply even when a concept loses early. None has a measured human grip, strength or wear result.

| Principle | Getting in and lifting | Resting face, profile and manufacturing | Decision |
| --- | --- | --- | --- |
| Fixed undercut pull | Finger bears directly on a stationary wall. It can start a pull parallel to the back. It cannot surround the finger or swivel. | A real finger pocket consumes more depth than the camera. Making it thinner leaves little positive purchase. | Reject as a grip. Retain the idea of a fixed bearing face. |
| Stretch or pay out a strap | A taut band spanning 26 mm needs about **47.8 mm** of path around an 18 mm round finger tangent to the case. Even the shortest triangular path needs 44.4 mm. | The 84% extension or 21.8 mm of stored extra length has to come from somewhere. A slider must travel and lock before withdrawal. Entry runs across the direction of sliding. No approved elastic web or rewind hardware. | Reject. Retain the handset as the final keeper. |
| Fold on printed flexures | An integrated hinge frees one hand. Rotating 90° in 8 mm of 0.8 mm thick PETG requires about **7.85%** outer-fibre strain in pure bending. | This exceeds the reference material's reported yield elongation. A longer bend also needs somewhere to go under the bank. Swivel would still require a second joint. | Reject the short bend. This does not rule out every compliant mechanism. |
| Bias the grip open | Even a light leaf can present an edge to the finger. Pocket cloth can press it back down. | An assumed 0.03 N at 28 mm needs 0.42 N at a 2 mm lever to close. An offset charger can touch close to the hinge or miss the high part entirely. Retraction and creep are unresolved. | Reject the automatic opener here. Pressure-dependent seating is a poor trade for a missing first contact. |
| Direct running ends | Pull goes from the ring into two enlarged ends, the stationary back, rim and phone. No moving plate. A shallow sweep might start a grip. A steep hook can miss the edge. | The grip turns inside one round well, away from the middle of the back. The thin neck, radial play and real contact during the curl are risks. | Rejected after the hand comparison below. |

The strap calculation uses two tangents and the arc over the top of a circle. The flexure calculation is thickness × rotation / (2 × bend length). The spring comparison balances moments about the hinge, omitting friction. [Run these calculations](../compare.py) with `./execute.py --threads 1 model/pixel_harbour/compare.py`.

## Is the first touch pushing it closed?

A 0.8 mm rounded edge is easier on skin than a sharp corner. A circle pressed against its upper corner pushes partly **down**. Compare the angle below horizontal with the half-angle of a friction cone. An assumed 0.5 coefficient gives 26.6°. The actual coefficient is unknown. [Measurements on skin and glass](https://www.sciencedirect.com/science/article/pii/S0301679X0800251X) show sensitivity to pressure and surface. Printed PETG is another surface.

On the preliminary 6.1 mm high rim above a 0.7 mm floor, a very favourable 7.5 mm tip gives a 20.45° force angle. The best available moment opens at all 72 starting angles sampled in 5° steps. With the 13.2 mm local pad curvature and even 1.5 mm of assumed flattening, the force angle is 30.47°. **43 of 72** directions still push closed or give no opening moment. A 4.4 mm rim does worse. This is a local round-edge screen. It gives the grip full friction immediately and no resisting torque, has no moving palm and cannot demonstrate opening.

## What actually moves

[Standing draw](https://coverr.co/videos/young-man-takes-phone-out-of-pocket-and-answers-call) · [Second, seated draw](https://coverr.co/videos/taking-a-smartphone-out-of-a-pocket-nhrbppooax). Coverr preview footage. Rights remain with the original contributors. Open the linked clips and count frames from zero at 24 fps. For the standing shot, inspect frames 0, 8, 12, 16, 20, 24 and 28. The hand is down inside the pocket first. Neighbouring fingers spread over the back as it emerges. By 28 the wrist has begun to turn the phone away. Cloth hides the first contact and there is no grip on the reference. In the seated clip at 0, 12, 24 and 48, the other hand starts on the fabric and helps at transfer. That support is unavailable here.

The first simulation puts the fitted phone at a right side pocket, camera down, back out. The shoulder reference is 622 mm above the phone centre. The opening in the fabric starts 60 mm below the midline toward USB, with 47 mm of room over the deck. This already assumes generous space. The left arm stays clear. The street footage does not establish those dimensions.

| Before the case was detailed | What the fits expose |
| --- | --- |
| ![Both hands and the pocket](h3-far0.webp) | The right wrist reaches the USB end. The other hand cannot steady the case. The pocket and leg are rigid comparison surfaces. |
| ![Steep approach from the side](h4-side0.webp) | The **hook** gets the middle capsule within 0.48 mm. The independent WebXR pad is still **3.28 mm** clear. The next two fits cross the pocket or thigh. |
| ![Sweep from behind](h3-front0.webp) | The **sweep** uses the broader pad. With a direction about 63° down it gets within 0.25 mm. Even perfect contact in this direction would need a friction coefficient near 1.96 just to pull horizontally. |
| ![The ring rotates 30 degrees under the pad](h3-side2.webp) | With opening imposed, individual 0°, 15° and 30° poses clear the simple envelope. A clearance view cannot explain who would drive them. |
| ![Lost contact at 55 degrees](h3-side3.webp) | At 55° the hand intersects itself and the wrong side of the finger reaches the loop. Reject the forced turn even though the pictured hand seems close. |
| ![Diagonal reach](h5-front2.webp) | At 24° diagonal the broader pad stays near, but the proximal finger bound reaches about 0.10 mm through the pocket at the 30° pose. |

Run [the fit](../reach.py) and [the independent scene check](../gesture.mjs) from the root. The initial rounded annulus is an envelope, with no case-specific detail or strength claim. The two hand models share MyoArm angles. The second model interpolates WebXR skin. Collision checks use both. The camera hides the front cloth and sometimes the thigh to show the contact, with both present during measurement.

```sh
./execute.py --threads 1 model/pixel_harbour/reach.py --fit --mode sweep --fold 0 15 30 55 80 --save /tmp/sweep.json
node model/pixel_harbour/gesture.mjs /tmp/sweep.json
./execute.py --threads 1 model/pixel_harbour/reach.py --fit --mode hook --fold 0 15 30 --save /tmp/hook.json
node model/pixel_harbour/gesture.mjs /tmp/hook.json
./execute.py --threads 1 model/pixel_harbour/reach.py --fit --mode sweep --diagonal 24 --fold 0 15 30 --save /tmp/angle.json
node model/pixel_harbour/gesture.mjs /tmp/angle.json
```

## Where to put the opening

On a centred Ø40 mm disc shifted 15 mm toward USB, then another 5 mm the same way, the available support ends at the intersection chord of two circles. With the hole centre 34 mm below mid-height, a 22 mm hole radius leaves a **negative 1 mm** margin after another 5 mm load shift. A radius of 18.75 leaves **3.73 mm**. That is why a big hole around a conventional rotating bail is unattractive here.

A circular blank of radius 17.4 with its hinge line 13.4 off centre needs a radius of **21.81 mm** by 90°. The upright section of the blank clips the lip. Moving the hinge line to 10.4 and shifting an oval away from it gives **18.31 mm** at 90° and 18.73 mm at 95°. These are sharp blank samples every 0.25° and 500 axial locations, prior to end shapes, play and edge rounding. [Reproduce the section](../section.py) with `./execute.py --threads 1 model/pixel_harbour/section.py`.

The plain bar can slide across centre, losing the intended hinge position. Add shoulders at both ends. Test the narrowest end against the tallest throat and vice versa. A 0.20 mm change on each surface can already consume the conservative capture proof. The full design needs separate checks for loaded spreading, wear and the assembled phone.
