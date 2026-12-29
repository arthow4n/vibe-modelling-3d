# How far does the hand need to leave a screw lid?

**Try opening the fingers around the lid and turning back in place.**
On the wide pod this saved about 83 cm of wrist travel over five grip
changes, with the same six loaded turns. If the tall neighbour or a
stiff thread makes control difficult, try smaller turns. If the narrow
body feels steady, [let that hand turn it too](#what-if-both-hands-turn).
Both parts are unprinted. We have no measured opening torque or user
preference.

[Old view, turn](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#pods&do=short&at=30) ·
[Old view, regrip](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#pods&do=short&at=70) ·
[Source of the alternatives](../turn.py) · [What to print first](../README.md#try-the-joint)

## What the older page missed

At the short lid the working thumb and index really are close to the
correct part. The pad gaps at the start are about 0.20 and 0.24 mm.
The [old check](../handling.mjs) screened 106 short-lid poses for local
clearance. In the first 60° turn the wrist moves about 104 mm and the
model's radius origin swings 326 mm. The wrist angles stay locked.
Then the hand backs away while the other forearm stays fixed.

Where could the shoulders be? Take each displayed forearm frame with
its actual pronation. Undo each possible elbow bend and place the shoulder
one upper-arm length away with the native offsets. Compare those arcs to
the movement of the shoulder joints on one [MyoArm body](../../../examples/fit/arm.py).

| Old short-lid drawing | Required at least | Available at most |
| --- | ---: | ---: |
| Same right shoulder, 0 to 60, torso fixed relative to the pods | 208.6 mm displacement | 87.6 mm |
| Both shoulders at step 70, even allowing the torso to move | 391.3 mm separation | 341.0 mm |

The [bound](../../../examples/fit/shoulders.py) gives the drawing every
elbow angle and the torso every elevation, independently. It allows for
motion between the 360 subdivisions on each arc and rounding. Even
these generous sets miss. A match alone would leave collisions, joint
limits and effort open. This rules out the original forearm placement
on the test body. The [positive control](../../../tests/test_arm_replay.py)
allows the elbows and wrists to bend. It retains the same hand landmarks
distal to the wrist at both ends to within 0.0003 mm. **The old public
animation remains a part inspection view.** The alternatives below are
a separate, reproducible study.

## Watch what the fingers do

The first column comes from [GigaHands](recordings/ATTRIBUTION.md)
by Rao Fu and colleagues under [CC BY-NC 4.0](recordings/LICENSE).
Person 036 unscrews a small cap on a clear cream container. Sequence
012, camera 023 cam0, frames numbered from zero. The other columns
are simulations of the **wider** pod. Match the events, not the camera
angle, elapsed time or cap size. Both simulated starts have the left
hand already holding the narrow body. It must stay there to catch the
pair if it separates.

| Recorded person | Two ribs, 60° | One rib, 30° | What is visible |
| --- | --- | --- | --- |
| ![036 first grip](recordings/036-12-023_cam0-32.jpg) F32 | ![Two-rib start](pod-60-start.webp) | ![One-rib start](pod-30-start.webp) | The real fingertips cluster near the cap. The simulated thumb has to fit beside the tall lid. The shorter stroke starts farther round. |
| ![036 turn](recordings/036-12-023_cam0-48.jpg) F48 | ![Two-rib turn](pod-60-turn.webp) | ![One-rib turn](pod-30-turn.webp) | The right hand changes orientation. The left also turns the vessel. Both models hold the base fixed, so the right arm takes the whole turn. |
| ![036 open fingers](recordings/036-12-023_cam0-56.jpg) F56 | ![Compact two-rib reset](pod-60-compact.webp) | ![One-rib reset](pod-30-reset.webp) | The fingers open locally before the next purchase. The simulated fingertips have to clear protruding ribs. |
| ![036 next grip](recordings/036-12-023_cam0-64.jpg) F64 | ![Next two-rib grip](pod-60-again.webp) | ![Next one-rib grip](pod-30-again.webp) | The thumb and index come together again. The actual contact patches are obscured. The model checks them before continuing. |

### Look again from the other side

| Camera view | Simulation | Consequence |
| --- | --- | --- |
| ![036 turn from side](recordings/036-12-009_cam1-48.jpg) 009 cam1 F48 | ![Back of long turn](pod-60-turn-back.webp) | The container is braced opposite the turning hand. The rear view exposes the curled fingers, tall pod and wrist bend. |
| ![036 reset from side](recordings/036-12-009_cam1-56.jpg) 009 cam1 F56 | ![Long withdrawal](pod-60-reset.webp) | The extra withdrawal clearly separates the hand. The same separation test also passes for the much smaller reset above. |
| ![036 after removal](recordings/036-12-023_cam0-100.jpg) 023 cam0 F100 | ![Lifted lid](pod-30-lift.webp) | The real hand has moved out of view. Here the lid clears the tube and remains in the right hand. |
| ![036 side after removal](recordings/036-12-009_cam1-104.jpg) 009 cam1 F104 | ![Back of the lift](pod-30-lift-back.webp) | The second camera catches the departing hand. Both strokes finish with the same vertical lift. There is no simulated placement on a counter. |

Two further people were reserved for comparison. 041 uses a small turn
of the base. 050 moves the supporting hand appreciably and changes the
angle of the container. Watch the watchband and vessel together. The
small cap hides several pads. These clips support local finger opening
and a change of purchase, with considerable freedom in how the two
hands share the turn.

| Source | Grip | Turn | Reset | Next purchase | Also inspect |
| --- | --- | --- | --- | --- | --- |
| Person 041 · 013 · 023 cam0 | ![First grip](recordings/041-13-023_cam0-32.jpg) F32 | ![Turn](recordings/041-13-023_cam0-44.jpg) F44 | ![Open fingers](recordings/041-13-023_cam0-52.jpg) F52 | ![Second grip](recordings/041-13-023_cam0-64.jpg) F64 | ![Cap in hand](recordings/041-13-023_cam0-112.jpg) F112 |
| Person 050 · 012 · 009 cam1 | ![First grip](recordings/050-12-009_cam1-32.jpg) F32 | ![Turn](recordings/050-12-009_cam1-48.jpg) F48 | ![Open fingers](recordings/050-12-009_cam1-56.jpg) F56 | ![Second grip](recordings/050-12-009_cam1-64.jpg) F64 | ![Rear of the simulated turn](pod-30-turn-back.webp) Simulation, 30° |
| Simulated shared turn | ![Grip beside tall pod](pod-pair-start.webp) | ![Base turns with left hand](pod-pair-turn.webp) | ![Both hands reverse](pod-pair-reset.webp) | ![Ready again](pod-pair-again.webp) | ![Wide lid clear](pod-pair-lift.webp) |

## Distinguish a feasible detour from a useful one

For the first four events above, take the median position of each
tracked joint over five frames. Estimate the change of each palm's
orientation between grip and turn using the wrist and index, middle
and little knuckles. This is a **hand rotation**. There is no measured
cap angle. The reset distance follows the midpoint of the thumb and
index tips from turn to reset and divides by wrist-to-middle-knuckle
length. Compute it again in the other palm's moving frame. That palm
is an imperfect proxy for the container. The model uses distal capsule
ends in place of tracked tips. Measure it with fingers open halfway
round the return stroke. The midpoint in a list of poses can shift
when extra steps are needed on the way back.

| Source | Turning hand / support | Turn between palms | Tip gap at turn, reset, next grip (mm) | Reset distance | Relative to support |
| --- | ---: | ---: | ---: | ---: | ---: |
| 036 | 56° / 23° | 68° | 22, 67, 21 | 0.160 | 0.219 |
| 041 | 41° / 7° | 35° | 22, 70, 38 | 0.138 | 0.285 |
| 050 | 33° / 35° | 61° | 53, 86, 51 | 0.164 | 0.280 |
| 60° and withdraw | 60° / 0° | 60° | 77, 102, 77 | 0.687 | 0.687 |
| 60° in place | 60° / 0° | 60° | 77, 102, 77 | 0.148 | 0.148 |
| 30° in place | 30° / 0° | 30° | 77, 102, 77 | 0.121 | 0.121 |
| Share 60° | 40° / 20° | 60° | 77, 102, 77 | 0.251 | 0.148 |

The relative comparison weakens the apparent match. All three compact
resets are smaller than the recorded ones in the supporting frame.
The 60° compact trial still removes the conspicuous reach away.
The first two trials have identical lid angles and lift under load.
Across their 129 loaded samples per hand the largest change in a
joint origin or elbow is 0.0027 mm or less. The [matched comparison](../../../examples/fit/regrip.py)
rejects a change over 0.01 mm. A different grip could change leverage.

| Strategy | Resets | Checked poses | Right wrist path | Right elbow path | Wrist flexion range |
| --- | ---: | ---: | ---: | ---: | ---: |
| 60° and withdraw | 5 | 452 | 2,154 mm | 2,186 mm | −30° to 40° |
| 60° in place | 5 | 267 | 1,321 mm | 1,554 mm | −30° to 31° |
| 30° in place | 11 | 264 | 1,375 mm | 1,162 mm | −3° to 32° |
| Share 60° | 5 | 223 | 745 mm | 992 mm | −19° to 19° |

The longer withdrawal adds room to see the part. On this geometry we
found no need for it. At **first purchase** the short turn starts with
about −1° wrist flexion versus −24° on the long turn, useful to try if
breaking the thread free takes effort. At the end of the first stroke
both reach about 31°. The short turn costs six extra grips. At the final
lift both have forearm rotation −37°, deviation 2° and flexion 20°
in native coordinates.

## What if both hands turn?

At F48 the palms of 050 have turned through similar angles. Only
looking at the turning hand would suggest a small stroke. Express
its orientation in the bracing palm's axes first and the change is
about **61°**. The axes of the two turns matter. Subtracting 35° from
33° would miss most of it.

Try giving the left hand 20° of the work, close to the 23° excursion
in 036. This is a trial in one horizontal plane. The real container
tilts and the palm need not follow it exactly. Hold the narrow body
on its axis. In the simulated row above the wide pod swings towards
the right wrist as the thumb comes around. Then the hand opens. The
left hand turns both pods back while the right fingers are clear.
The same two pads on the narrow body must keep their grip. Freezing
that hand for one sample during this return
[breaks the check](../../../tests/test_regrip.py).

This reduces right wrist flexion at the end of the first turn from
31° to 19° and at the final lift from 20° to 6°. The closest the
right wrist comes to its deviation limit during the first stroke
changes from 3.2° to 6.7°. But the left wrist travels **417 mm**
instead of staying still. Its peak deviation increases from 16° to
19° and it has to support the offset weight throughout. The same
60° relative stroke still needs the same thread torque. Sharing the
turn does not halve the squeeze. Try the fixed base if it slips.

Moving the pivot midway between pods also gave plausible endpoints.
On the approach the [wrist moved just 0.08 mm while the elbow jumped
21 mm](../../../tests/test_arm_replay.py), even after six subdivisions.
We discarded that path. Another fit might work.

[Chang, Ho and Su](https://pubmed.ncbi.nlm.nih.gov/18484399/) measured
16 women opening an instrumented cylinder. Both grasp pattern and holding
position affected overall torque. [Imrhan](https://pubmed.ncbi.nlm.nih.gov/15676836/)
found that wrist position affected maximum pinch strength in 30 men.
Neither study establishes comfortable angles or opening force for this
pod. The [two-pad estimate](../handling.md#two-pods) assumes a torque
and friction. Turning, supporting the offset weight and lifting would
have to be tested together.

## Repeat the test

Run from the repository root.

```sh
uv run --locked python -m pytest -q tests/test_arm_replay.py tests/test_regrip.py
./execute.py model/dental_pods/turn.py
```

The [arm fit](../turn.py) uses the same neutral shoulder midpoint
(−20, −355, 285) mm facing +Y, no counter, one hand size. It retains
the right-hand grip, bends the free left little finger and lets wrists
and elbows move. The [scene](../turn.mjs) uses the older viewer's pods
and 9.6 mm lead. Follow a full revolution and 66 mm lift. During each
reset the lid remains on its threads and we assume no backdrive. Check
the base pads, opposite cap pads, other hand, native shapes, torso and
visible skin at every sample. In the proposed grasps, pad gaps stay
under 0.24 mm and per-step relative travel under 0.021 mm, assuming
local skin closure. For the [moving support](../../../examples/fit/carried.mjs)
the solid checks run in the frame of the narrow pod. Verify that the
same supporting skin stays within 0.01 mm of its original location
there. Match the rendered vertices to the world poses and replay both
arms with one fixed torso. The native body clearance is at least about 2 mm.
Subdivide steps over 7° or 12 mm of tracked motion. Finer sampling
could expose a missed contact. The wrist skin and arm outlines are
approximate.

Use `--write` to update the simulated views. [Reproduce the camera
excerpts and measurements](recordings/ATTRIBUTION.md) separately.
Study and simulation by OpenAI GPT-6 in Codex Cloud. Reasoning effort
unavailable.
