# Roll pickup and release

[First touch](touch.webp) ·
[Turned start](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#drift) ·
[Aligned grip](hold.webp) ·
[Decision](digital.json)

The aligned stroke models the missing transition from initial touch to
taking the weight in the earlier [Bridge study](../../pixel_bridge/notes/handling.md).
That study had **308 intersections in 533 poses**, including 2.67 mm
through the cover on first touch. Here the heel is a crossbar behind the
axis. The middle pad presses down, the far end swings up over that finger,
then the other digits close. This path **still does not establish a blind
one-handed pickup**. Free swivel changes what the pad encounters. The
opening force can also turn the swivel before the other fingers arrive.

| Whole arm | Find the heel | In the bow | Return with the weight supported |
| --- | --- | --- | --- |
| ![Torso setup with the other arm clear](reach.webp) | ![First middle finger contact](touch.webp) | ![Grip at 180 mm](hold.webp) | ![Hand backs away](release.webp) |
| ![Middle pad at the crossbar](bar.webp) | ![Edge view of first touch](edge.webp) | ![Bow raised 70 degrees](raise.webp) | ![With the case turned 90 degrees](turn.webp) |

## Approach fails

![First touch seen from the side on the aligned and reversed grip](contact.svg)

[Sections](../contact.mjs) pass through each measured witness, at
the X value above the drawing. Purple is the middle finger, orange
the bow and blue the case. The top row measures travel along the
approach. The bottom row measures the closest distance to the rigid
finger surface. Contact within 0.001 mm is shown as touch.

The [same hand](../pickup.mjs) comes from 70 mm towards USB, straight
and at ±15°. Both diagonal branches meet the straight branch at the
same wrist, elbow and first pad contact. Thirteen independent first
touches shift the middle pad laterally by −6 to +6 mm. The little
finger spreads slightly on these probes. They do not demonstrate
recovery from a miss.

[Turn the grip instead](../drift.mjs). In the reversed position the
original approach leaves the visible pad **0.293 mm short** and puts
the rigid finger **1.077 mm through the ring**. Only one of 91
orientations at 2° intervals meets both first-contact targets on
this path. A second manoeuvre tries to steer the grip back by pressing
on the left arch. It follows the arch from 180° to 0° with the same
hand orientation. In **all 91 poses** some part crosses material and
the second representation disagrees about pad contact. This disproves
that recovery manoeuvre. Other paths might exist. See the
[first, reversed and worst witnesses](drift.json).

## Transfer remains inconclusive

[Arm replay](handling.json) starts with the camera end down. A rigid
leg proxy backs the pocket. At each pose the two native arms are
reconstructed and checked against the case, one another and the leg.
The left arm stays clear. The right arm drives the entire action.
The two hand representations are a fitted triangle skin and the
rigid finger, palm and nail bodies tied to the same joints. Both
must meet the intended parts within 0.001 mm, with no negative rigid
gap or mesh crossing. The approach, pressure, side closure, lift,
return, relaxation, supported turn and retreat share 544 samples.
Two extra approaches contribute 71 each and the lateral probes 13.
[Native placement](../handling.py) and [contact checks](../arms.mjs)
keep the failed poses in the result. Sampling leaves intervals and
does not demonstrate continuous contact or blind control through cloth.

The worst contact error in the main sequence was 0.000227 mm.
The nearest rigid gap was 0.000192, nail clearance 0.692,
body clearance 22.81, and the closest arm joint stop 6.02° away.
The largest step was 2.44° and 5.00 mm. The proxy pocket is open
at the front. Entry requires up to 32.8 mm beyond the back and
97.6 mm across the mouth on the central path. The later supported
turn needs more room. This does not verify a real pocket or any
particular person's reach.

The middle pad drives the first 120.282° over 0.9995 mm. A deliberate
2.7 mm high start misses. A 1 mm deeper start cuts into the part.
Raising the pad 2 mm at 25° loses contact. The opposing middle-finger
contact closes at the top. Index and ring squeeze the outside arms.
The little finger braces the USB corner. The thumb stays clear.
The grip is fixed for the 180 mm rise and return in 5 mm steps.
During release the weight is already on external support. The
middle finger passes through the bow at 90°. The stationary case's
swept volume clears this hand by 0.453 mm throughout a complete
turn. A 5° turn in the obstructed direction while still clamped
hits the little-finger side. Closing to 105° in the loose pose
crosses the finger. Rotation requires changing grip.

### Can the finger actually open the bow?

[Sliding calculation](../drive.mjs) · [Load calculation](../resistance.py) ·
[Measured torque and friction cases](resistance.json)

A positive lever under a normal force is insufficient. On the curved
portion the pad slides. The test follows the same material point
on the skin triangle or rigid finger and compares its velocity with
the moving cam. Sliding friction opposes that relative motion.
A constant lead stalled. The new profile decreases the distance
from the pivot to the tangent exponentially, keeping the ideal
lever 0.60 times that distance on the ramp. The actual faceted
profile, contacts and friction decide the result.

At 482 intervals, at most 0.25° apart, each representation supplies
964 end and midpoint measurements. With friction 0.50 the first
101 intervals stick and 381 slide. The assumed solid PETG density
is 1.30 g/cm³. Gravity acts at the actual bow centroid.

| With a 12 N normal force limit | Skin | Rigid |
| --- | ---: | ---: |
| Least sliding leverage over the friction cone, mm | 0.0332 | 0.0262 |
| Peak normal force for the moving bow alone, N | 3.85 | 4.93 |
| Largest unbalanced swivel moment per N of normal load, mm | 0.3175 | 0.3870 |
| Intervals that stall with 0.05 mm journal friction lever | 108 | 190 |

Even a 0.05 mm drag lever corresponds to only about 0.028 friction
at a 1.8 mm journal. At 117.75° the rigid model supplies a
0.02616 mm opening lever. To overcome that drag and the 0.1291 N mm
gravity moment at the 12 N limit requires 0.05 + 0.1291 / 12 =
**0.06076 mm**. This is a sensitivity case. The printed drag is
unknown. A steering force that appears available inside the static
friction cone cannot be freely chosen during slip. The simulation
prescribes a straight swivel while sliding produces an unbalanced
moment. It therefore cannot establish a self-consistent transfer.
The reverse trajectory also lacks a verified closing force.

## Equilibrium during withdrawal

The isolated **hold** question concerns the clamped pose. Four
contacts on the ring and one on the TPU are measured separately
for each representation. Their own sites and normals feed a
[static balance](../../pixel_arc/handling.py) with independent case,
rotor and bow bodies, two freely rotating bearings and 32-sided
friction cones. The reference load is 2.943 N towards the camera.
Each normal is limited to 12 N. Reserve 0.4 N on the inner bow
with no friction credit for that portion.

Both representations balance at friction 0.45 and 0.50, with a free back
and with each of the two ±0.15 backing drag ratios. A shift of
0.1 times the weight towards either side or normal to the screen
also balances at 0.50 without backing. In free withdrawal at 0.45,
the largest contact normals are 9.75 N on the skin and 11.31 N
on the rigid model. At 0.50 they drop to 6.61 N and 6.33 N.
Removing the corner brace
or both sides defeats the free grip even at 0.50. At 0.25 even
the five-contact free grip fails. This is a conditional force
solution. It cannot establish that a person can reach and sustain
the forces, or that the thin cam will withstand them.

## Reproduce

Use the [geometry generation order](checks.md#reproduce) first.
Run at the repository root with the locked environment and Node.

```sh
out=.execution/roll
mkdir -p "$out"
./execute.py --threads 1 model/pixel_roll/handling.py "$out/handling.json" --images
node model/pixel_roll/drive.mjs > "$out/drive.json"
./execute.py --threads 1 model/pixel_roll/resistance.py "$out"
node model/pixel_roll/drift.mjs > "$out/drift.json"
./execute.py --threads 1 model/pixel_roll/records.py "$out" handling resistance drift
node model/pixel_roll/contact.mjs
```

## Credits

[Native replay](../../../examples/fit/arm.py) uses Vikash Kumar and
Vittorio Caggiano's [MyoSim 0.2.3 right arm](../../../docs/objects/myoarm.mjs)
and its left reflection, under the [Apache 2.0 licence](../../../docs/objects/myosim-license.txt).
The [skin](../../../docs/objects/webxr-hand.mjs) comes from WebXR Input
Profiles under the [MIT licence](../../../docs/objects/webxr-license.txt).
