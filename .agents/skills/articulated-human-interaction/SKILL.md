---
name: articulated-human-interaction
description: Investigate articulated hand/arm contacts and sampled access paths against CAD using established MyoSim anatomy and explicit setup/collision assumptions. Useful for consequential control, recess or service access; geometric reach cannot answer physical comfort or force questions.
---

# Articulated human interaction

## First watch a person do the job

[Trace the approach](../cadquery-3d-design/references/design-decisions.md#pre-cad-concept-screen)
before even a simplified probe study.
Use the [worked sequence](../../../examples/fit/motion.md). Before fitting
a pose, record an observed action, the differences from this product and
the points hidden from view. Include grip changes, work height, shoulder
placement and the support needed at each step. If no comparable action
can be found, label the proposed strategy unobserved. Try another one
and leave the human choice open.

Put **camera frames beside the actual simulation**, phase by phase.
Distinguish a recorded person from a rendered hand, estimated landmarks
and a caption. Include an independent repetition or a different grip.
Show what changed because of the comparison. Record the view, source,
frame or time, redistribution rights, changes and uncertainties. For
restricted imagery give exact retrieval instructions beside your own
render. [Two ways to press a dispenser](../../../examples/fit/pump.md)
shows why a reachable hand with the right contacts may still look wrong.

Compare strategies over the whole task. Include end posture, leverage
when resistance is highest, the next operation, support and regrips.
Keep hard failures separate from preferences and unknowns. Check whether
the choice changes with object orientation, the other hand or the need
to release. Never infer comfort from one recorded person or pose score.
For a [controlled comparison](../../../examples/fit/motion.md#change-one-thing-at-a-time),
keep the same loaded grip but vary how the hand gets back. Then change
stroke length and count the extra grips. In the [short-lid study](../../../model/dental_pods/notes/turn.md)
the support hand also turns the container. Compare relative motion at
matched events. A shorter reach for one wrist can put more work on the
other. Through every reset, compare a fixed bracing grip to its first
purchase. Pads can slide along a wall with unchanged gaps.

Inspect the actual shared state from several directions without relying
on the caption or the pose author's account. [The wrap](../../../model/sunglasses_wrap/notes/grip.md)
passed clearance with the wrong side of a thumb and an unowned rise.
Follow the named surfaces on **both ends** of every driven interval.
Check approach, opposition, relative travel and release alongside collision
and force. Include a negative control that still clears, such as a
[missing press halfway through](../../../tests/action.test.mjs).
A disagreement with a physical report or a visibly broken action reopens
the grip even when every numerical check is green.

For a Pages hand review use the [publication check](../../../examples/fit/motion.md#publish-a-hand-review).
Specify the controls before fitting. Exercise each public route in the
browser check. Keep its painted surfaces and full slider range in
agreement with the study, including any new controls. Include fractional
poses and connect releases to the next approaches. Play through every
join. Check the loaded wrist peaks and the nearest joint stops for
each purchase and the full support interval. Try moving a constrained
grip inward. Recheck neighboring digits and loading before choosing the
tradeoff. Resolve free finger warnings against recorded hands and
the actual obstacles.
The runner requires a strategy comparison with the paired views.
Stage the adapter, data, annotated record,
views and report together. A changed pose or recording invalidates the
old report. Do not copy an old exemption or weaken a threshold to clear a
failed action. Keep the mechanism and physical trial separate.

## Put the hands on the object before choosing a shape

Start outside with the contents and surroundings. What does each hand do
next? Try stopping early, changing grip and putting everything away. Drop
a layout that needs a trick or leaves an item unsupported. If the grip
hasn't changed, reuse the existing evidence within its limits.

For a new interaction render and inspect the whole grip, including the
other hand, on the loaded object. Include the fleshy thenar and little-finger pads, finger
webs and full palm in the rendered and checked volume. Start with a
relaxed reach. Look from the palm side and
behind the knuckles. Follow the fingers through take-up, peak load,
release and any change of grip. Include the wrist, forearm and support.
Which edge will catch skin if a wet hand slips? Remove exposed pressure
edges and forced stretches. Make the decisive poses easy to find in the
interactive review. [A tray that failed this check](../../../model/sink_kit/README.md)
includes a [continuous hand](../../../examples/fit/README.md) and
[surface checks](../../../examples/fit/hand-clearance.mjs) for reuse.
Use the full arm setup below if shoulder or elbow reach decides the fit.

Ask what the finger pushes **against**. Use the cheapest check that
distinguishes the grips. These are digital examples, each with a different
reason to change an apparently clear pose.

- [Guide the lid](../../../model/sunglasses_shell/handling.md). The little
  finger met the base in the first degree of travel. Start over the lid.
- [Pick up the brush](../../../model/dental_cup/pickup.md). Vertically offset
  pads left a turning moment. Oppose the pads and compare effort again.
- [Release the phone grip](../../../model/pixel_grip/handling.md). The hand
  cradling one corner couldn't balance the press. Support both edges.
  Check nearby fingers during ordinary use too. One nearly touched the dial.

A prescribed pose tests space. A balance calculation assumes contact and
friction. Neither tells you whether a person would choose that grip.

Choose the contact from the action. Two actual prints illustrate why.

- [Hold a base down](../../../model/filament_swatch_box_study/notes/cap_comparison.md#j4k4--recessed-upward-facing-base-grips).
  An upward-facing floor takes a downward push directly. A 2.6 mm edge gauge
  enters the 3 mm recess with the rest of the finger outside. The imported
  rigid distal thumb barrel cannot sit flat there. The owner liked the grips.
- [Drive a recessed slider](../../../model/dental_travel_case/notes/inset_mini.md#reaching-the-slider).
  A thin probe reached it, yet the correctly printed control was unusable by
  hand. Test a [round contact through travel](../../../assembly_geometry/README.md#try-the-action),
  including guide play. Then ask how it transmits sideways force.
  [Pressing harder](../../../model/dental_travel_case/notes/inset.md#can-the-hand-drive-the-bolt)
  can increase the resistance. Test a face that takes the load directly.

Try moving the contact off the ideal spot. How wide a target does the
person have, including the need to hold on and push in the right direction?
If the choice hinges on skin friction, find where the result flips.
An [index finger study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11929835/)
found 28–33% relative standard deviation on each of six textured plastics.
That was light stroking, with participants guided towards 0.8–1.2 N.
Avoid importing its mean into a loaded thumb press on printed ridges.

With MyoSim 0.2.3, placing the rigid thumb barrel at the task surface hit
surrounding material in **both** examples. Neither a blocked barrel nor a clear
probe decides hand use. The gauges test particular actions. They cannot
identify the owner's grip, skin deformation, effort or comfort.

For a broad grip let the hands settle across contact zones. An invented
finger pair, wrist posture or tight point tolerance can derail the decision.
The [band placement correction](../../../model/dental_travel_case/notes/grip_human.md#working-approach-correction)
retired such a search. Use **MyoSim** when joint reach matters. State the task,
setup and what a witness could change. The [local kinematic example](../../../model/analysis_phone_stand/human_interaction.py)
has [specific limitations](../../../model/analysis_phone_stand/README.md#articulated-release-access).
Use [other methods](../engineering-method-selection/SKILL.md) for force,
tissue compliance or missing anatomy.

## Import and inspect anatomy

Inspect the installed `myo-sim` distribution and maintained source before choosing
a model. `myo_sim.load_spec('myoarm_r')` supplies right arm, all five digits and a
passive torso scaffold; a hand/finger model is appropriate only if the question
actually excludes arm placement. Do not substitute guessed lengths, joint axes,
limits, couplings or hand envelopes merely for convenience. Preserve imported
geometry and distinguish visual bones, muscle wrap geoms and collision skin.
If available anatomy is technically unsuitable, demonstrate that limitation before
choosing an alternative. Synthetic geometry is useful for isolated numerical
fixtures and controlled comparisons, with its scope explicit.

Record package/version, source/asset digests, bodies, joints/ranges, equality
constraints, collision masks and explicit pairs. The example's `audit()` describes
these and its supplemental pair coverage. MyoArm has 38 hinge coordinates and 11
active affine shoulder equalities. The local solver eliminates these exactly and
intersects master bounds with dependent limits. `mj_forward` does **not** project
arbitrary qpos onto equalities. Its index DIP is independent; never carry the old
synthetic DIP/PIP coupling into this model. Unsupported constraint topology must
be qualified or handled by a suitable constrained solver before use.

Kinematic use is legitimate: the example disables actuation, prescribes qpos and
never integrates dynamics. Muscle/tendon presence does not qualify force, strength,
fatigue or physiological effort. Imported anatomy is not a measurement of the user.
Keep torso/shoulder placement and coordinate transforms separate from anatomy.

## Own the product scene and contact

Start consumers locally. Use authoritative CadQuery builders/configurations to
derive selected collision representations and surfaces; keep units/transforms
explicit. The example rotates the whole reference anatomy about Z and translates
its neutral humerus origin to an unmeasured shoulder reference, without scaling.
CAD portions are conservatively boxed: holes/rounding are filled; this may reject
real free space. A single convex mesh hull can seal an opening. Include relevant
setup obstacles and declare missing support hands/accessories.

For repeatable CAD context and contact/approach close-ups, compose
[CAD inspections](../../../cad_inspection/README.md) with the current product
configuration. Reuse model-space labels/arrows and named cameras; keep anatomy
conversion, metres-to-mm, transforms and proxy provenance object-owned. Label
reference skin/collision proxies explicitly. Native simulator outline/field plots
remain useful; this renderer supplies no anatomical or collision evidence.

Target a **skin surface**, not just a nearby marker. The example uses the imported
index ellipsoid's +local-Z pole and normal against the CAD rear button face;
`IFtip_r` is retained as a descriptor, not presumed to be the contact skin. Allow
only the declared pad/patch contact with named numerical tolerances. Other finger,
arm or product penetration remains forbidden. These tolerances are screens, not
user requirements or universal ergonomic thresholds.

For a new grasp, qualify the anatomical side before searching: a primitive's
outward pole is not automatically palmar skin, and mirrored native hands can
reverse local axes. The [dental band contact audit](../../../model/dental_travel_case/notes/grip_human/native_search.md#contact-side-audit-and-lesson)
found the flattened distal ellipsoids extensor-facing. Its grasp instead uses
the imported capsule's flexor-facing barrel, identified from native joint motion
and flexor-tendon shortening, without force claims. Preserve the phone example's
original geometric scope; do not transfer its +local-Z target as a pad convention.
Retain actual rounded-corner access when that space could decide a grasp;
filled corners may be conservative but can make a negative search uninformative.

Audit self-collision separately. Imported MyoArm skin masks have `conaffinity=0`
and only four torso/arm pairs are explicit. No simulator contacts does not establish
anatomical nonpenetration. The example directly queries native signed distances,
adds selected cross-digit/nonadjacent and finger/arm pairs, and lists exclusions.
Forearm/metacarpal composites and a proximal middle/ring proxy overlap are excluded
without resizing geometry. The latter has a retained [finite collision audit](../../../model/analysis_phone_stand/audit_myoarm_collision.py).
Do not blindly enable all pairs or interpret these exclusions as validated anatomy;
palm gaps, adjacent/composite overlaps and hand/torso coverage remain limitations.

## Solve, then independently validate movement

MuJoCo supplies FK/distances; SciPy bounded multi-start least squares searches
independent imported coordinates. Inspect multiple initializations and posture,
joint margins, contact/normal errors and named collision witnesses. Solver
termination is neither necessary nor sufficient for acceptance. Penalty residuals
can settle just outside a hard screen; the example's optimization buffer does not
change final acceptance. One discovered cluster does not establish uniqueness.

Separate endpoint reach from pre-contact approach, prescribed press, maintained
contact and withdrawal. Check nonlinear FK between solved states, including limits,
couplings, forbidden collisions and requested-contact scope. The example samples
at <=2° independent-joint and <=0.5 mm mechanism increments. These are sampled
paths, not continuous guarantees; optimizer trial iterates are not a movement path.
The start is only 40 mm from contact; withdrawal holds the button released.

Preserve regressions: valid MyoArm endpoints can hide a middle-finger/floor collision
on withdrawal. Historical invented-anatomy fixtures retain desk-sweep and held-press
counterexamples in [synthetic tests](../../../tests/test_synthetic_human_interaction.py).
They protect numerical semantics and must not become default product anatomy.
Do not delete obstacles, shrink skin or loosen screens to make a path pass.

## Scope evidence and improve from real work

A found witness supports only the declared finite model/screens. No witness is
normally INCONCLUSIVE, not physical impossibility. Missing/stale evidence is UNKNOWN;
malformed attempted receipts are INCONCLUSIVE; programming errors remain errors.
Keep physical operation UNKNOWN until measured. No digital PASS overrides user rejection.

Choose sensitivity around actual uncertainty. The example varies shoulder rearward
placement with anatomy unchanged; old uniform-scale outcomes remain historical.
Scaling is not physiological personalization or a population percentile.

Run through `./execute.py`. Keep concise diagnostics plus replayable states and
source/asset/tool/setup/search/collision identities with the product. The local
[verification adapter](../../../model/analysis_phone_stand/verification.py) independently
replays against current CAD and rejects old synthetic receipts. Stored PASS flags
or optimizer counts cannot supply PASS. Compose ordinary `product_verification`
questions; shell success only means a trustworthy command report, not product readiness.
No new scheduler, cache, score or evidence database is needed.

Future agents may improve this skill when real engineering work establishes a
reusable lesson, confirmed failure mode or qualified capability. Link its consumer
and applicability limits. Cross-method preference lessons belong in
[engineering method selection](../engineering-method-selection/SKILL.md#improve-recommendations-from-actual-work);
keep human-model operational lessons here. Do not add speculative methods or
universal human design thresholds. Extract shared code only when concrete consumers or demonstrated
correctness needs justify it; additional contacts, measured profiles and force
analysis still need their own qualification.
