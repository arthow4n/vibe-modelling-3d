# Who moves the part?

Start with an uncaptioned view. Stop at first contact, maximum load,
any change of grip and final release. Point to what supports and drives
each moving piece. If you have to read the intended answer to see it,
open the palm side and the view along the joint. Then measure it.

[How an opening survived the old checks](../../model/sunglasses_wrap/notes/grip.md) ·
[Four ways to turn a screw cap](../../model/dental_pods/notes/turn.md) ·
[A press and three lifts](../../model/dental_cup/action.mjs) ·
[Tests that break the grip](../../tests/action.test.mjs) ·
[The same release with and without gravity](../../tests/test_hinge_release.py)

For a complete public adapter, compare the [recorded and simulated
grips](../../model/sunglasses_wrap/notes/comparison.md) with the
[two case mechanisms](../../model/sunglasses_slide/action.mjs).
See the slide for a change of grip and the wrap for a second guiding
digit during only part of the opening.

**Start here for a new action.** [Check the approach against real use](../../.agents/skills/cadquery-3d-design/references/design-decisions.md#pre-cad-concept-screen)
before fitting. [Observe and compare two real presses](pump.md).
Then follow the [fit](../../tests/test_contact_pose.py) and the
[independent scene test](../../tests/pump.mjs). Both run offline.

```sh
uv run --locked python -m pytest -q -s tests/test_contact_pose.py tests/test_arm_replay.py
```

## Before fitting the hand

1. **Observe the job.** Find a person doing the task with comparable size,
   resistance, support and access. Record the source, moment, visible
   contacts, uncertainty and differences. Look for an alternative grip or
   a counterexample. Keep source material under its actual licence. Prefer
   the owner's reports about their print to an analogy or a computed pass.
2. **Choose supports and a sequence.** For each phase record what is
   held, by what surface, which way it can load the part, what reacts
   that load and when it lets go. Include gravity, the contents and the
   next action. On a grip change, keep a support or explain the free
   motion. Try a simpler action if it needs an extra hand.
3. **Pose the body and digits together.** Establish the work height,
   facing, reach, nearby table and both shoulders. Separate measured
   dimensions from a trial setup. Start from the observed approach,
   adapt to the actual edge and let unoccupied fingers follow the grip.
   Try moving the object or changing hands before straining a joint.
   Show both arms and both sides of the loaded grip before polishing it.
4. **Try to disprove it.** Move a fingertip off the target without a
   collision. Delay the grasp by one step. Let the part slide past still
   fingers. Use the back of a finger. Keep a working comparison. A check
   that passes those failures cannot support the claim.

## What makes a grip worth showing?

Match a real approach, a loaded change of direction or grip, and the
handoff to the same **events** in the review. Put camera frames and
simulation views side by side. Keep a second repeat, view or different
strategy outside the fit. Name the source, recording stream, camera,
zero-based frame or time, licence, transformations and anything hidden.
Show the unmarked contact before any explanatory overlay. If re-use
is restricted, put the original link and exact frame retrieval steps
beside your own render. A reconstruction or an annotation can help find
a moment. Inspect the recording itself. Say what changed in the design
or action after doing so.

Separate three questions.

1. **Can this happen?** Screen anatomy, obstacles, support, the correct
   control, motion ownership and separation. Solve relevant loads or
   label them unknown. A failed hard constraint rules a candidate out.
2. **Would this be a good way to do the task?** Compare different hand
   roles, work orientations, grip changes and the next action. Use
   the same checkpoints for each, including where force peaks and where
   precision is needed. Inspect forearm rotation, wrist excursion,
   free fingers and regrip space there. Compare measured directions
   relative to the work and differences from real attempts. Try moving
   the work before asking for a more extreme hand pose.
3. **Is it comfortable for this person?** Keep this open until they
   try it under the relevant load. Never convert proximity to a recorded
   pose, a low force estimate or a joint range into a comfort claim.

There are reasons to compare the entire task.
[Bimanual bar placement](https://pubmed.ncbi.nlm.nih.gov/16909939/)
elicited different starting grips to achieve useful end postures.
[Feix and colleagues](https://www.eng.yale.edu/grablab/pubs/Feix_TOH2014_2.pdf)
found size, constraints and mass informative but far from sufficient
to predict grasp choice in four workers' daily tasks. In
[Rounis and colleagues' cup and vase study](https://link.springer.com/article/10.1007/s00221-017-4883-x)
grasp location and end posture interacted differently for familiar
objects. These observations guide comparisons. None supplies a universal
cutoff for the owner's grip.

### Change one thing at a time

In the [short-lid trial](../../model/dental_pods/notes/turn.md), local
pad contact survived a motion that required impossible shoulder spacing
on the model. Attaching the arms fixed that problem but left a large
excursion each time the fingers came off the cap. To find out whether
the excursion helped, keep the same work and compare the resets.

1. Choose matching events from **recorded** views. Reserve a repetition
   or a different technique for comparison. [Verify the source files](recordings.py)
   and decode the camera data separately from any hand estimate.
   [describe](regrip.py) measures hand rotation, tip gap and reset
   displacement at the first grip, end of turn, release and new grip.
   Track the base too. Compare the palm frames relative to each other.
   Equal turns can add or cancel. Pick the same event in each trial,
   such as fingers open halfway round the return. Counting samples
   gives a different answer if one part of the path needed finer steps.
2. Hold the object, motion under load and support fixed. Compare the
   complete path with a local reset. [same_purchases](regrip.py)
   checks that the two runs retain both sets of loaded landmarks. Check
   the part states separately. Try a shorter stroke as a further option,
   this time counting the extra grips.
3. Compare the [whole trajectories](trajectory.py). Which wrist works
   near a stop when precision is needed? Which hand carries the reaction
   while the other moves? What would justify a longer path, such as
   clearance or visibility? Keep feasible alternatives when the answer
   depends on unknown loads. [Moving the slide support](../../model/sunglasses_slide/notes/handling.md#which-slide-grip-costs-less-to-hold)
   helped the last push but cost more wrist bend and more effort on
   closure in the calculation.
4. Try [sharing a turn](../../model/dental_pods/notes/turn.md#what-if-both-hands-turn)
   if the object can move. For a separate study of a vertical turn held
   in air, [sharedTurn](carried.mjs) checks the mechanism in the moving
   base frame. The same distal skin of both supporting digits must stay
   with the base, including during resets. Supply all carried solids,
   world joint tracks, a vertical pivot, step limit in radians and
   allowed movement in mm. [Replay](check.py) both arms in the fixed
   world setup and inspect the rendered turn. A counter, nearby wall,
   rolling grip or changed support needs its own treatment. This study
   alone cannot certify a public review.

## Generate a candidate under constraints

1. Define one [Setup](arm.py) for the action, in mm and radians. Locate
   the neutral shoulder midpoint, yaw and work surface. Use the same
   setup with [reach](../../docs/objects/myoarm.mjs) on either side.
   The reflected left arm assumes symmetry. Keep a body shift explicit.
2. Choose a surface on the actual part. Start from an observed hand or
   an authored seed. [seed_fingers](posture.py) can use MCP, PIP and DIP
   landmarks. [PalmTarget](contact_pose.py) can transfer a direction
   such as gravity or a panel normal. Neither requires adopting camera
   coordinates, bone lengths or the original joint zeros.
3. [markPad](action.mjs) identifies skin on the named digit. Fit one
   or more [PadTarget](contact_pose.py) points and their directions
   together. Use [Obstacles](obstacles.py) for nearby solids and free
   fingers. After an initial solve, search again. On a flat control
   try `leadingPad`. A neighbouring vertex or nail may arrive first.
   Around rounded edges, increase `edge_segments` above one to include
   intermediate skin points. Always check actual triangle crossings.
   Declare search clearances, allowed angle changes and the
   [coordination weight](coordination.md). Never display an intermediate
   solve merely because the least-squares search stopped.
4. For a held translation, `NativeArm.translate` moves the wrist frame
   while solving for the arm. To compare work heights, pass a different
   `new_setup`, an explicit `clearance` in mm and a zero translation.
   Refit both arms and test the approach and finish as well as the grip.
   For a turn, use `fit_wrist` with the target wrist position and basis.
   For a legacy pose with a known forearm orientation, [separation](shoulders.py)
   can rule out incompatible shoulders before fitting. A positive
   reach still needs a complete replay. For unoccupied fingers, try a
   [conditional flexion seed](coordination.md#propose-a-shape-before-testing-it).
   `jointPath` interpolates uniformly spaced angles. Break it
   at mechanism changes, inspect its extrema and test the actual in-between
   frames. Reaching the end from an arbitrary pose says nothing about
   getting in from the side.
5. In a separate [study](scene.mjs), call `action` for each driven
   phase. Give it the names of the rendered hand and target, reference
   mesh, first and last step, acquisition and last loaded frame,
   [contact and motion criteria](trace.mjs), stationary support and
   any connected moving parts. Pass the viewer's actual parts and
   the hands keyed by name to each sample.
   Include every integer step and every surrounding solid. `finish()`
   rejects empty or incomplete actions. Replay its limbs with
   `NativeArm.replay` and reject negative body gaps. Keep passive
   mechanisms, human loads and any omitted surroundings explicit.

The surface test follows a triangle back to the **reference** object
before applying `region(point, direction, at, worldPoint)`. The first
argument identifies the feature in that reference. Direction and the
last point are in world coordinates. A material triangle must retain
its vertex ids. Immutable mesh arrays allow reuse of the surface index.
The [dental cup](../../model/dental_cup/action.mjs) uses this contact
test on an older wrist-only scene. It has no shoulder replay.

## Publish a hand review

Put a named `review` export in `model/<object>/action.mjs`. For a small
example see the [pump adapter and its negative controls](../../tests/pump.mjs).
Use a real HTML entry for publication. Work from the same scene builder
as the interactive view. Keep the test outside the viewer.

- Set `page` to the repository path of the HTML. List fetched meshes,
  motion files and any other non-imported inputs in `assets`. List
  `step.mm`, `step.degrees` and `step.surface`. These bound, respectively,
  the largest movement of an elbow or hand joint origin, the largest
  independent joint change and the largest movement of a displayed vertex
  in mm between **adjacent samples**. Choose these for the scale of the
  action. They say nothing about speed.
- Give each motion a local navigation link in `nav` or `.product`.
  Use its fragment as `spec.route`, e.g. `#wrap&view=open`. Match
  `start` and `end` to the visible integer slider. In `exercise(action)`
  call `const tick = action(spec)` once per route. Describe changes of
  ownership within the route. Provide `spec.frame(at)` returning
  `{at,parts,hands}` from the same pose function as the page. Call
  `tick(spec.frame(at))` at every integer. The [runner](refine.mjs)
  also calls it at halves, quarters near changes of grip and finer
  subdivisions where motion exceeds the chosen limits. Put additional
  joint and obstacle checks in `spec.inspect(pose, at)` so they run on
  those poses too. Preserve the order of corresponding vertices.
  Check relative travel over both the original slider interval and
  each subdivision. Splitting a step should never buy more slip.
  Apply that rule to any extra guide contact in `inspect` too.
  For `support` use `{object,level}` on a counter or
  `{object,actor,pads,opposition,travelError}` for a bracing hand. For
  this fixed grip, specify allowable drift since **first contact** in
  mm. Check the same skin and object material as well as the current
  gap. A hand sliding along a straight wall can keep the same gap.
  A deliberate rolling or sliding support needs its own motion and
  force check. Both the stationary base and the reaction contacts
  are tested afresh. Set `followers` to
  the names of pieces that move with the driver. Unexpected motion or
  motion when the driver stops fails. Verify the actual joints, stops,
  coupled travel and any [passive handoff](../../tests/test_hinge_release.py)
  separately. A list of names cannot establish that connection.
- If the same hand lets go and takes a new grip, keep **one** action
  through the pause. Give the first hold its own `acquire`, `release`,
  `pads`, `travelError` and `drive` or `opposition`. Put each subsequent
  set of those fields in `regrips`. The part and its followers must
  stay still from release through reacquisition. Identify what keeps
  them there. Show the entire driving hand clear at the midpoint
  (round down to an integer). Include a comparison at that step and
  under each load. The [pump control](../../tests/pump.mjs) fails
  both a moving plunger in the gap and a hand that never lifts.
  Deliberate [motion after release](../../tests/test_hinge_release.py)
  needs an independent physical cause, outside this stationary pause.
- Give each entry in `comparisons` a Markdown `record` path, the original
  recording's `source` URL and a `rights` string visible in the record.
  Each of its `views` selects an action `label`, integer `at`, camera
  `eye` direction, `target` and `span` in mm, and an `image` path ending
  in `.webp` relative to the record. Pair that render on one Markdown
  table row with a recorded `reference` image or a link to the original
  and a visible `frame` identifier or timestamp. Include the loaded
  step for every action. Compare the other consequential phases too.
  Identify the held-out comparison, disagreement, strategy decision
  and unresolved phases in the text. Do not imply an exact match when
  the person operated a different object.
- Declare `tasks` as an array of `{actions, record, chosen, alternative}`.
  List action labels in actual playback order. Put the two strategy
  names in the first column of a table in the same record as the
  recordings (rows begin with `| Name |`). Show the evidence, tradeoff
  and decision for each. Include a paired view with the hand free when
  moving between purchases. Follow the [case example](../../model/sunglasses_slide/action.mjs).
  Use one task for each whole playback, or one per independent action
  when there is no connected sequence. Splitting the tabs of an actual
  sequence to omit its hand changes is a failed review.

Use Node with Playwright and Chromium as for the sketch checks. Set
`CHROMIUM_PATH` for a custom executable. Run from the root, replacing
the example object name.

```sh
./execute.py examples/fit/check.py model/example/action.mjs --write
./execute.py examples/fit/check.py model/example/action.mjs
```

The [browser check](controls.mjs) walks the local review in Chromium.
It operates each slider, compares the parts actually painted by the
viewer at **every** setting with the offline parts (including shifts,
faces and points rounded to 0.0001 mm) and tests the view switches,
jumps and every pose during an individual Replay. For a sequence, use a
`#sequence` button with `aria-pressed` during play and a current
`nav a[aria-current="step"]`. The check follows every actual canvas
paint during that run. Skipping a pose, a hand appearing at a join or
changing the declared order fails. When there is a separate guided
player (`#playUse`), the walk also seeks its `#useTime` slider at
0.01 s intervals. Each new shared route and step must paint the
corresponding parts. Both sequences must include the free reach
and withdrawal. The check then plays the guide and compares every
paint with the pose at the displayed time. A slow device can skip
timestamps, but a different grip or a missing endpoint fails.
Check exported video, captions and device timing separately.
For a different control or viewer,
extend the walk and [test the failure](../../tests/controls.test.mjs) first.

The [runner](review.mjs) renders those steps from the checked parts. The
[replay](check.py) joins the native tracks and requires the same body
and joint angles at each boundary. Each `loadedWrist` lists forearm
rotation, wrist deviation and flexion in degrees at acquisition and
release. Its three peak angles can occur at different settings. Inspect
the listed `at` positions under the expected load.

`nearest` reports the smallest remaining angle in degrees to a native
stop within each purchase. It separates the shoulder and elbow, the
forearm and wrist, and each credited digit. `supportLimits` checks the
other hand for the whole action, **including the interval between
pushes**. The imported model has asymmetric limits and coupled angles.
The largest absolute angle may have more room left than a smaller
one in the other direction. A straight finger can have zero room left
in extension. A wrist can have room in isolation but no way to use
it without breaking contact. Try an alternative at the decisive load
and check the neighbors, force balance and next action again. These
angles cannot establish pain, dexterity or a safe effort.

Whole-task paths
include the free motion. A coordination flag pauses publication for
review. Refit or record the exact flagged action, side, peak setting
and count printed by the check with the reason for retaining it.
This cannot waive a physical failure. Inspect the paired views yourself,
including the other side and
the release. A valid link cannot tell you if a frame shows a real person,
if the camera hides a finger or if the posture makes sense for the next
operation. Record what you actually saw. Re-run after edits.

Stage the sources, evidence and `docs/checks/<page>.json` together.
`node docs/build-index.mjs --check` and the Pages build [verify the Git
blob IDs](../../docs/interaction-proof.mjs). The sparse build never runs
model code. This catches stale comparisons, including a changed pose,
mesh, reference crop, notes or verifier. The walk covers the standard
viewer and observed local assets. Check for other entry points, custom
gestures or external inputs yourself. It cannot verify the appearance
of the rendered pixels or tell whether a real person would choose a grip.

### Playback on older reviews

Older pages with unchanged hand sources have frozen entries, **no
new validation**. Migrate a page when changing its interactions and
remove its entry. Never refresh the old fingerprint as a substitute
for a study.

For the six older reviews with **How to use**, the Pages build and the
local reader add the player to the displayed copy. The [comparison](check-guides.mjs)
walks every guide, then opens each distinct pose through the original
manual controls in another browser tab. It compares the painted meshes,
including shifts. This establishes that the guide replays existing poses.
The quality of those grips remains unverified.

After a local edit, replay the affected guides with
`node examples/fit/check-guides.mjs --update`. A change to the front-opening
case mesh replays just the wrap route. The two pod routes use another
mesh. Changes to the shared player, checker or versions of Chromium,
Playwright or Node require all 15 comparisons.

Each receipt ties the route and ordered pose digest to the browser
settings and the files used by both loads. The checker follows imports
and includes the selected meshes, styles, images and video worker.
An unexpected browser request stops the check. If a receipt is missing
or damaged, or the list of inputs changes, investigate and run a full
comparison. Even a full run rejects a change to the original poses.

Use `--write` for a fresh report or omit it to replay every route and
compare with the saved report. Add `--serial` to run one guide at a time
instead of two. Both modes use separate browser contexts for the guide
and original controls.

```sh
node examples/fit/check-guides.mjs --write
node examples/fit/check-guides.mjs
```

Stage [the report](../../docs/guide-playback.json) with all changed inputs.
Run both Pages checks. The [first](../../docs/guide-proof.mjs) verifies each
receipt against the staged files, including the recorded meshes, browser
settings and original pose counts and digests. The catalog check still
requires the frozen manual controls and checks the full list of blobs.

```sh
node docs/guide-proof.mjs
node docs/build-index.mjs --check
```

#### Playback cost

On one Linux runner with a four-CPU quota and headless Chromium 151,
the original checker at `39189ef9` took 244 s. In a separate timed
profile, 30 page loads hashed 8,714 painted surfaces for 4,357 poses.
Waiting for animation frames took 102 s, including 85 s in callbacks
that painted the canvas. Packing geometry took 26 s and hashing took 21 s.

Running two guides together cut the profiled run from 253 s to 190 s.
Neither run sampled a hidden tab. The CPU quota throttled 248 of 1,901
periods with two guides and 12 of 2,535 with one. Peak summed process
RSS rose from 1,645 to 2,140 MiB, sampled every 200 ms with shared
memory counted per process. Use `--serial` if memory is tight.

For the same accent colour edit in `sunglasses.css`, the original full
run took 281 s and peaked at 1,654 MiB. The update took 16.5 s and
934 MiB, rechecked all 255 poses on the one affected route and preserved
the other 14 receipts. Changing `pixel-pocket.json` replayed eight
guides. Changing `use.css` replayed all 15. These are single runs on
the same machine. Timing varies with load.

## Follow real triangles

Use the same state and world transforms as the review. Include separate
scene shifts. Keep vertex identities stable. [Test crossings, containment,
neighbours and native shapes](README.md) independently, including between
the two hands, against the work surface and along the arm.

- `inspectSurface(object).closest(patch,limit)` searches both meshes for
  nearest points on edges and faces. A miss returns `null`. It measures
  unsigned distance. Crossing a face can give zero too.
- `witness(hand,skin,digit,index,limit)` narrows this to a distal patch
  of the WebXR hand. It accepts `flesh` or `forearm` with the original
  vertex ids. Faces need at least half their mean binding weight on the
  distal bone. Check other surfaces separately for a lateral grip, hook
  or broad palm support. The closest point is only one possible contact.
- `pad(label,hit,{gap,palmar,alignment,region})` checks the claimed pad
  against object-specific criteria. `palmar` is the minimum signed mm
  from the distal axis toward flexion. `alignment` is the minimum cosine
  between that direction and the line from skin into the part. At zero
  gap the target's inward face normal supplies the line. `region(point,
  direction)` must accept the point on the correct feature. Name any
  allowed skin closure and test what changes when it shrinks.
- `follow(label,previous,next,{travelError,drive})` takes two
  `{hit,skin,object}` records. It transports both contact points with
  their triangles, then repeats from the other end. Set `travelError`
  in mm per interval to suit sampled rolling or a no-slip hold. For a
  direct push, `drive` is the minimum cosine of **both** displacements
  with the direction into the part. Omit it for frictional carriage,
  then test opposition, slip and the required wrench separately.

Check acquisition before any motion, every loaded interval and release
after seating. Cover boundaries and short events between key poses.
Declare which movements are prescribed, including any spring or gravity
phase. Refine near a small margin. Report the sample spacing and a known
miss. A distance check at isolated frames cannot establish continuous
contact, real grip strength, comfort or dynamic stability.

### When a secure grip might pinch

Keep the same acting load and compare the reactions on two different
grips. After checking the directions and total squeeze, give each
eligible [object patch](contact.mjs) to one pad only. Pass its area to
[`equilibrium`](../../physical_analysis/statics.py) in `areas_mm2` to
minimise peak normal pressure while balancing moments. Vary allowable
closure, friction, sampling and load. Test the direction of a hook or
push independently. The [controls](../../tests/test_grip_pressure.py)
include a load outside two pads and a hook that needs the slope beside
its nearest contact. On the [sliding roof](../../model/sunglasses_slide/notes/handling.md#could-the-load-spread-out)
the grip requiring less force on closure gave a **higher** ideal peak.
Keep both questions open until someone tests the contact under load.

## Why combine these checks?

- [Westling and Johansson](https://pubmed.ncbi.nlm.nih.gov/6499981/)
  measured how grip and load forces coordinate through pickup and
  replacement. Their test object could change friction. A visually
  unchanged grip can require different pressure. Use [contact balance](../../physical_analysis/README.md#contact-balance)
  and vary friction or weight when it changes the choice.
- [Santello and colleagues](https://doi.org/10.1523/JNEUROSCI.18-23-10105.1998)
  measured coordinated movement of the fingers in imagined grasps.
  [AnimSchool's hand posing example](https://blog.animschool.edu/2018/07/17/hand-posing-101/)
  starts at the palm and larger knuckles. Both help organise a starting
  pose. Keep each imported degree of freedom available. A fixed DIP to
  PIP ratio can hide an impossible fit. [Measured wrist motions in 22 tasks](https://pubmed.ncbi.nlm.nih.gov/34049729/)
  also occupy only part of the full joint envelope.
- [ContactPose](https://contactpose.cc.gatech.edu/) pairs poses with
  thermal evidence of touched areas. [ContactOpt](https://arxiv.org/abs/2104.07267)
  shows how contact can refine an estimate. A heat mark lacks timing or
  force. A learned contact target can still be wrong for a new control.
  [ARCTIC](https://arctic.is.tue.mpg.de/) captures moving articulated
  objects. Its reconstructed contacts are useful for transitions, with
  model and registration uncertainty. [GigaHands](https://ivl.cs.brown.edu/research/gigahands.html)
  offers other angles and triangulated landmarks. Check the original
  frames where a finger disappears. Keep real observations separate
  from anything generated or optimised from them.

Run `node --test tests/action.test.mjs tests/contact.test.mjs` and
`node model/dental_cup/hands.mjs` from the repository root.
