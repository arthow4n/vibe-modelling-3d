# Can you keep the same pinch?

[Play both hands](https://arthow4n.github.io/vibe-modelling-3d/reviews/lookout-grip.html#pinch) · [See the other side](https://arthow4n.github.io/vibe-modelling-3d/reviews/lookout-grip.html#pinch&at=39&side=1&close=1) · [See the reach](https://arthow4n.github.io/vibe-modelling-3d/reviews/lookout-grip.html#pinch&at=83&arms=1)

Brace the shoulders and keep all four paws down. Pinch across the broad
part of the brush between thumb and index finger. Roll the wrist to lift.
Keep the same pinch to take the brush off and slide it back on. There is
room to use both hands without putting a fingertip into the joint.

This is a **tabletop use study**. The brace is already in place. The
right hand approaches open and leaves open after putting the brush back.
The task ends with the left hand still steadying the squirrel. It leaves
out picking up the squirrel, releasing that brace and any separate
handling of the loose parts before first assembly.

## Follow real hands

Each row pairs an existing camera still with a frame of the displayed
gesture. These are analogies for individual actions. No recording shows
someone handling this unprinted toy.

| GigaHands recording | Lookout | What changes |
| --- | --- | --- |
| 036/003 · 007_cam1 · 55 [![Camera still](../../sunglasses_wrap/notes/recordings/036-3-007_cam1-55.jpg)](https://github.com/arthow4n/vibe-modelling-3d/blob/fe4868566073bbc22cf019b6822b7d20168adf5f/model/sunglasses_wrap/notes/recordings/036-3-007_cam1-55.jpg) | ![Closing on the folded brush](grip/pinch.webp) | One hand steadies the carton while the other finds the closing edge. There is no projecting flap on the toy. Reach over and span the two sides. |
| 036/003 · 007_cam1 · 83 [![Camera still](../../sunglasses_wrap/notes/recordings/036-3-007_cam1-83.jpg)](https://github.com/arthow4n/vibe-modelling-3d/blob/fe4868566073bbc22cf019b6822b7d20168adf5f/model/sunglasses_wrap/notes/recordings/036-3-007_cam1-83.jpg) | ![Rear stop from the far side](grip/turn.webp) | The lifting arm sweeps up over the lid. The wide sheet blocks the far fingers in this camera. In the model the far finger stays on the brush, with the other fingers free above the ears. |
| 036/012 · 009_cam1 · 48 [![Camera still](../../dental_pods/notes/recordings/036-12-009_cam1-48.jpg)](https://github.com/arthow4n/vibe-modelling-3d/blob/fe4868566073bbc22cf019b6822b7d20168adf5f/model/dental_pods/notes/recordings/036-12-009_cam1-48.jpg) | ![Brush partly raised at the draw angle](grip/align.webp) | The container stays supported as the other hand grips the closure. The cap turns about a different axis. Use this for the division of labour only. |
| 036/012 · 009_cam1 · 104 [![Camera still](../../dental_pods/notes/recordings/036-12-009_cam1-104.jpg)](https://github.com/arthow4n/vibe-modelling-3d/blob/fe4868566073bbc22cf019b6822b7d20168adf5f/model/dental_pods/notes/recordings/036-12-009_cam1-104.jpg) | ![Both pieces held after withdrawal](grip/separate.webp) | The separated cap stays between fingers and thumb. Keep hold of the loose brush too. The toy has a much longer lever and a shorter withdrawal. |

Stills courtesy of Rao Fu and colleagues, [GigaHands dataset revision](https://huggingface.co/datasets/freddie007/GigaHands/tree/0908ac4be5688d8c5c881807348e872c3e67cba9),
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Numbers are subject/sequence, camera and source frame. See the
[carton](../../sunglasses_wrap/notes/recordings/ATTRIBUTION.md) and
[cap](../../dental_pods/notes/recordings/ATTRIBUTION.md) attributions,
licences, changes and source manifests. The stills are unchanged from
those studies. They illustrate the actions only. The WebXR skin and
MyoSim arm have [separate credits](../../../README.md#hand-models-in-interactive-reviews).

| Camera repair | Same action on the toy | Decision |
| --- | --- | --- |
| [Step 1 · second photo](https://documents.cdn.ifixit.com/pdf/ifixit/guide_181033_en.pdf#page=3) · Zephosk, Canon EOS Rebel T7i, iFixit · Link only | ![Withdrawal with the joint aligned](grip/line.webp) | A finger and thumb angle a battery door before pulling it straight out. The specified 35° belongs to the door. The flats here align at 12°. The drawing direction follows the slot. |

I checked the second picture in [step 1 of the T5i repair](https://documents.cdn.ifixit.com/pdf/ifixit/guide_183291_en.pdf#page=2)
after choosing the action. It repeats the angled withdrawal. Neither
guide establishes necessary effort or a one-handed grasp of a heavier
lever. The [60D, step 2](https://documents.cdn.ifixit.com/pdf/ifixit/guide_11754_en.pdf#page=3)
comes away one end first. Reject that motion here. It loads a single
printed stud sideways.

## Who holds the brush?

| Slider | Driver | Support |
| --- | --- | --- |
| 0–18 | Right hand moves down, then closes | Inclined seat and high face, left hand and four feet |
| 18–60 | Pads rise to 28° and return | Both pivots, with the seats at the ends. Keep the root down when crossing 12°. |
| 60–83 | Same pads angle the brush and lift it 25 mm | Left hand and bench hold the body. The right pinch alone supports the loose brush. |
| 83–106 | Same pads guide the brush down and turn it forward | Flats enter together. The two folded contacts take the load before the right hand opens. |
| 106–124 | Right fingers spread before the hand rises | Left hand, feet and folded seat stay still. |

A pure point pinch fails a simple test. With an illustrative 0.12 N
downward load the weight of the free brush twists it about the line
between the pads. At frame 83 the detailed mesh gives a residual moment
of **0.248 N mm**. Two point forces applied anywhere on that line have
zero moment about it. Real fingers need a finite patch or a second
point of support. Use the pads rather than the tips. If the brush slips,
put it down on the heel and regrip.

[Contact calculation](../purchase.mjs) uses the path-weighted centre and
the nearest thumb and finger contacts. As an optimistic scale, take two
flat opposing patches with normal forces N and friction coefficient μ.
They can supply at most 2μN vertical force and 2μNr twisting moment for
patch radius r. With μ = 0.4 and r = 4 mm those separate bounds require
at least 0.15 N per pad. With μ = 0.2 and r = 2 mm the bound rises to about
0.31 N. Neither pair is a measured property of this material or a hand.
Sharing the patch between gravity and torque, angled surfaces, bearing
drag and acceleration can all raise the demand. The print has to settle
whether the same pinch really holds.

## How close are the fingers?

In the 260 mm setup the pad surfaces close to within 0.201 mm on
the brush and 0.158 mm at the shoulders. The motion check allows
0.23 mm of closure and checks the **palmar** side of the named
finger. A gap this small still needs a real pad to close it. The
calculation does not deform skin. Thumb and index normals must oppose,
the named material points must move with the fingers and every other
digit has to stay out of the solid. The 125 public poses and 132
intermediate samples gave at most 0.0016 mm relative pad travel per
interval and a 2.46 mm largest refined surface step. The left brace
stayed fixed. The arm and hand screens found 9.54 mm minimum between
sides and 0.91 mm within-hand finger separation on the joint proxies.
The smallest proxy clearance against the surroundings was just 0.155 mm.
The paths use one hand size. Someone else's fingers may need more room.

The hand page uses a lighter copy of the real bed meshes so it can play
through on a phone. At approach contact, full lift, full withdrawal and
final seating, I repeated the pad and crossing checks against the
detailed product viewer. The largest of the four gaps there was
0.196 mm. At full withdrawal its two driving contacts were near
(25.76, −14.96, 85.15) and (26.94, 15.45, 84.79) mm on the toy's axes.
The tip of the little finger approaches the table. Use a clear surface.

[Broken grips](../broken-grip.mjs) deliberately open the right thumb,
close it through the brush, move the brush before acquisition, move
the body out of its brace, and slip the brush 0.05 mm under the pads.
The checks rejected all five. The supporting hand is not scenery.

### The fingers look unusually straight

The [Reach&Grasp comparison](../../../examples/fit/coordination.md)
flagged **every frame**. It compares flexion combinations in four
fingers to a recorded set of other tasks. On this gesture the index
bends about 66° at the knuckle but stays almost straight at the middle
joint, just 1.6° from the driving finger's lower joint limit. Meanwhile
the other fingers stay clear of the head and the table. The far view
shows the fingers splayed away from the contact, especially on the
brace. The camera images do not validate this exact position.

| Review location | Peak score against 6.76 review threshold | What to check on a print |
| --- | --- | --- |
| Brush l at 0 (257 flagged) | 8.27 | The bracing hand has very little room between its free fingers and the tabletop. |
| Brush r at 18 (257 flagged) | 8.33 | The index is held straight against the far slope instead of curling under the tail. |

As a countercheck I used the conditional mean from
[Di Domenico et al., Reach&Grasp 1.0](https://doi.org/10.48557/L6OWMM)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) for the free
middle, ring and little fingers, leaving both contact digits unchanged.
This lowered the scores to 3.48 and 3.55 at acquisition. On *each* side
the rendered skin then crossed itself. Even one quarter and one half
of that change failed the same check. I kept the collision-free reach.
Many other hand positions are possible. The unusual index posture and
the proximity to the bench are reasons to try the grip physically before
judging comfort.

## Choose a working height

The same hand geometry and contacts were checked at two heights, from
the open approach to the open withdrawal. Each run checked 257 poses
on each side and flagged the same finger coordination. Each cleared
the hard joint and collision checks.

| Setup | Right wrist and elbow travel | Right pronation, deviation and flexion over the whole task | Left wrist flexion |
| --- | --- | --- | --- |
| Shoulders 260 mm above table | 292 and 160 mm | 46–66°, −3 to 9°, 11–30° | 19.5° |
| Lower table by 80 mm | 292 and 82 mm | 49–70°, 4–19°, −3 to 16° | 2.8° |

I chose the higher table to leave more room for sideways movement of
the wrist at the raised stop. Peak loaded deviation there fell from
19.46° to 8.51°. Across the loaded motion the smallest margin to a
wrist limit increased from 5.54° to 10.42°. This costs elbow travel
and bends the bracing wrist further. These are geometric comparisons
for the displayed arms. They cannot establish a comfortable height
or safe grip force for an individual.

Run from the root with the repository environment. The first command
regenerates both arm paths. The next two replay the displayed action
and the lower table respectively.

```sh
./execute.py --threads 1 model/squirrel_lookout/fit.py
./execute.py --threads 1 examples/fit/check.py model/squirrel_lookout/action.mjs
./execute.py --threads 1 model/squirrel_lookout/lower.py
node model/squirrel_lookout/broken-grip.mjs
node model/squirrel_lookout/purchase.mjs
```
