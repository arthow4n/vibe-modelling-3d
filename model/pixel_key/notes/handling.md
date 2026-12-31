# One hand from first touch to release

**Pickup fails.** The straight reach can start from either end of
the swivel. In one direction the loop passes around the finger.
In the opposite direction it passes through the finger. Even the
clearer route loses contact and cannot carry the unsupported load.

[Native trials and pressure sites](handling.json) ·
[Offsets, rotations and alternate fingers](alternatives.json) ·
[Release check](digital.json) · [Press in 3D](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#lift&at=25&detail=1)

| Camera end down | Middle pad at first touch | Attempted withdrawal |
| --- | --- | --- |
| ![Both arms with the left hand clear](reach.webp) | ![Index, middle and ring fingers around the button](touch.webp) | ![Four touches on a pose that still needs support](hold.webp) |

## Approach

The right hand reaches 70 mm from the USB end. Use the same arm
base, hand size and fixed left hand throughout. The two 15°
diagonals converge on the same arm and finger pose as the straight
approach. No wrist reset or replacement hand is allowed. Both
diagonal paths and the straight path reach the pad. These are
planned trajectories towards a known location. They cannot by
themselves establish blind pickup.

The [native replay](../handling.py) reconstructs both arms. The
[second check](../arms.mjs) tests the triangle skin and the rigid
finger, nail, palm and arm bodies against the actual fitted meshes
and backing. It also checks contact witnesses on both sides of
each touch. The first middle pad faces into the press. Its nail
clears the assembly by as little as 0.023 mm in the main trial.
No print or anatomical tolerance can be inferred from this small gap.

| Trial | Poses | Rejected poses | Observation |
| --- | ---: | ---: | --- |
| Straight, through return and release | 489 | 0 | Collision and declared contacts only. The unpowered transfer fails separately. |
| −15° diagonal | 71 | 0 | Reaches the common press state. |
| +15° diagonal | 71 | 0 | Same endpoint. |
| Reverse the wheel, retain the whole reach and press | 165 | **48** | First collision at 15° of opening. |
| Later simultaneous touch | 116 | 0 | Button and arch meet the pad at the last pose. The drive cannot reliably get there. |
| Shift the initial reach from −6 to +6 in 1 mm steps | 13 | **8** | The distal middle finger hits a guide at ±3 through ±6 mm. |

The 925 poses include independent offset trials. Only the first
row spans the entire attempted use cycle. The 489-pose trajectory
has up to 5 mm of finger travel per step, 2.761° of arm joint change,
8.11° to the nearest arm limit and 22.81 mm minimum native body
clearance. Peak wrist excursion is 36.89°. The skin needs up to
34.23 mm of depth beyond the back at Z = 3.4 and about 98.03 mm
of width at the assumed opening during reach. Cloth folds, seams,
fit in an actual pocket and comfort are unknown.

| Clear at 25° | Reversed at 25° | After release |
| --- | --- | --- |
| ![The orange loop rises outside the finger](clear.webp) | ![The same loop crosses the finger from behind](jam.webp) | ![Hand withdrawn after lowering in the simulated path](release.webp) |

[Reverse in 3D](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#jam&at=25&detail=1)
and compare the same finger from the same direction. At 25° the
reversed trial has 303 skin crossings and a rigid clearance of
**−3.958 mm**. All 72 starting swivels in 5° steps were also
checked at the same first pose. Only 0° and 180° achieve both
contacts within 0.001 mm without obstruction. Only 0° also clears
the 25° check. This is a fixed-reach sensitivity test. A person
might search or change posture.

The [alternate search](../alternatives.mjs) varied wrist tilt and
middle-finger curl in 56 combinations. Thirteen returned a shared
button contact. All thirteen intersect the reversed loop somewhere
in the sampled stroke. The other 43 did not solve to a common touch.
This search cannot exclude all possible grasps.

## Transfer and drive

Button displacement is 1.20 × [sin 30° − sin(30° − opening)] mm.
Each 1 mm radius pin has a 1.20 mm eccentricity. The pad moves
1.679 mm down to open 94°. Holding X and Y fixed while pressing
vertically can leave zero torque about the free swivel. That force
direction needs at least 0.303 friction on the rigid pad. Following
the measured rigid normal instead would give about 0.152 N mm of
yaw per newton. A free wheel has no guaranteed resistance to that
error. The straight-down solution is an optimistic case.

The [drive calculation](../drive.py) subtracts sliding friction at
the pin and bearing drag from the crank lever. It allows the guide
walls to react at either height extreme and solves for the least
effort consistent with fore-and-aft balance and pitch. The wheel
cannot be assumed to supply a restraining yaw moment. The 12 N
pressure limit, 1.30 g/cm³ density, sliding coefficients of 0.25
and 0.50, wall coefficients of 0.20 through 0.50 and effective
bearing drag arm up to 0.05 mm are sensitivity inputs. None was
measured on this device.

- Even the adverse straight-down drive has positive calculated
  torque through 94°. In reverse, gravity assists the loop over
  all 377 samples. A vertical push alone cannot brake it. Neither
  case proves control before capture.
- The attempted 94° path keeps the loop open while the same middle
  finger advances. All 23 intermediate poses have a gap to every
  rigid contact. The least distance ranges from 0.252 to 2.695 mm.
  At the widest gap the skin also needs 2.430 mm towards the
  button or 4.108 mm towards the arch. There is no latch. Advancing
  to a collision-free pose cannot carry a load through this gap.
- A separate reach ends with button and arch simultaneous at
  114.628°. It needs 0.399 friction even for the ideal vertical
  press on the rigid pad. With pin friction 0.50 and a 0.05 mm
  drag arm, torque fails at ten sampled angles on **both** hand
  models. The best-case guide calculation at 0.25 pin friction
  has just 0.031 N mm left near the end. No continued transfer
  or release is credited from that pose.
- Raising the finger by 2.70 mm at first touch or 2 mm at 25°
  loses contact on both representations. Lowering it 1 mm through
  the original button gives negative distance in both. These
  controls guard against crediting a nearby or buried fingertip.

## Why the grip fails without backing

The attempted 180 mm withdrawal and return reuse the same four
contacts at 37 outward heights and 36 return heights. The middle
finger touches the inside of the loop. Index and ring fingers
touch its sides. The little finger touches the USB corner of the
sleeve. Contact positions and normals are measured independently
for skin and rigid fingers. At each grip the [force solver](../../../physical_analysis/statics.py)
balances forces and moments of the case, wheel and loop with two
free axes. It allows 12 N per contact and reserves 0.4 N on the
arch without friction credit for that fraction. A 2.943 N load acts
at (0, −1, −3) towards the camera. These are assumptions for a
300 g assembly.

At friction 0.50 both representations can balance against backing
with an assumed drag ratio of +0.15 or −0.15. These solutions need
1.201 or 0.949 N of backing pressure respectively. At 0.45 the
rigid solution with positive drag already fails. **Without backing,
both grips fail even at 0.80.** Both fail the tested ±10% lateral
and normal force perturbations at 0.50. Removing either the corner
or both side contacts also fails.

An independent moment calculation shows why. Isolate everything
below the free hinge. The bearing cannot supply torque along that
axis. Gravity acting 6 mm below it contributes **+17.658 N mm**.
For the corner contact let the lever vector be (0, −ΔZ, ΔY).
Project it onto the measured unit normal. The least possible moment
per newton of compression equals that projection minus friction
times the length of the remaining tangential component. Even at
0.80 friction the result is **+8.49 N mm/N** on the skin and
**+2.60 N mm/N** on the rigid model. More corner pressure only
increases the imbalance. Holding the swivel fixed would leave
the same free hinge. No unmeasured friction or jam is credited.

This sign test holds for any positive load whose centre stays
below the hinge in Z. Even giving the corner all 12 N of allowed
normal force, balancing the assumed 17.658 N mm alone requires
a friction coefficient of at least 1.484 on the skin and 1.054
on the rigid model. Add 17.658 / 12 to the reported normal lever
and divide by the tangential lever to reproduce each lower bound.
Those values would still have to satisfy the other force and moment
equations. They are theoretical limits for this posture.

**Diagnostic only.** Add one hypothetical inward contact at
(−18, −21, 7.6), on the existing fixed plate. Both sets of forces
then balance at 0.45 and 0.50. At 0.50 this fifth point carries
about 1.93 N or 1.38 N respectively. The actual index finger cannot
simply bend into that solution. Retaining the grip and testing the
last joint from 0° through 90° plus the original angle leaves at
least 5.05 mm from the target to the skin. Only 27 of 92 trials
clear the distal capsule and index skin checks. Even there the
closest downward approach of that skin to the plate is 4.31 mm.
At 26° the rigid fingertip already comes within 0.142 mm of a
different part of the rail. At 27° it crosses by 0.041 mm while
the skin is still 4.17 mm away. Using that rigid point alone would
invent support in the skin trial. This fifth point never enters
the acceptance grip.

The simulated return reverses the movements, releases the side
grip, leaves the same unsupported gap, lowers the loop and withdraws
the hand. External support is essential. The decisive next test is
an accessible contact on the stationary case that opposes this
pitch **before** the finger leaves the actuator. Verify that transfer
in both swivel directions with both hand models before committing
to another full mechanism.

## Reproduce

Generate the [matching fitted meshes](checks.md#reproduce) first.
The use player shows the mechanism. Hand images above come from
the same native trial as the measured contacts.

```sh
out=.execution/key
mkdir -p "$out"
./execute.py --threads 1 model/pixel_key/handling.py "$out/handling.json" --images
node model/pixel_key/alternatives.mjs > "$out/alternatives.json"
./execute.py --threads 1 model/pixel_key/records.py "$out" handling alternatives
./execute.py --threads 1 model/pixel_arc/verification.py --variant key --accept print
```

## Credits

[Native replay](../../../examples/fit/arm.py) uses Vikash Kumar and
Vittorio Caggiano's [MyoSim 0.2.3 right arm](../../../docs/objects/myoarm.mjs)
and its left reflection under the [Apache 2.0 licence](../../../docs/objects/myosim-license.txt).
The [skin](../../../docs/objects/webxr-hand.mjs) comes from WebXR Input
Profiles under the [MIT licence](../../../docs/objects/webxr-license.txt).
