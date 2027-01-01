# From the task to a design

## Adaptive development and the next deliverable

Make the smallest version of the idea that can **lose**. A block can tell
you if the desk stays usable. A section can show if a finger can get
behind a catch. A spring coupon can miss the leverage of the whole case.
Choose what to leave out on purpose. [Houde and Hill on prototype purpose](https://hci.stanford.edu/courses/cs247/2012/readings/WhatDoPrototypesPrototype.pdf).

Find a cause you can change. If the task is reducing noise, locate the
source and transmission path before designing a shell. A [fitted vent
enclosure](../../../../model/circular_vent_enclosure/notes/development_record.md#fit-and-sound-trial--discontinued-2026-10-24)
made the perceived noise worse. For a [glove dryer](../../../../model/glove_drying_insert/README.md)
trace the air to the damp lining. A spreader can open the cuff while the
fingertips stay collapsed. Even open fingers leave the drying rate unproven.

## Feedback and autonomous continuation

Treat “too tight” as an observation. Is that first assembly, starting motion,
deliberate release or extraction? [Preserve the report and correct the
advice](../../engineering-reflection/SKILL.md). Reuse earlier answers.
Stop at a requested discussion or sample. Where delegated, choose, implement
and revise. If a necessary input blocks a costly choice, give a recommendation
and keep doing independent work. Silence grants no approval.

## Inexpensive visual and form exploration

Sketch the task **with the product missing**. Place the item as someone
might casually leave it. Draw the useful grip, tool or cable route through
the movement. Repeat that space along with the contents. Now put material
where you need support, a stop or a reaction. Keep the free space open.

![Changing where the pieces sit makes room for a grip](pickup.svg)

Pick up any Ø38 × 3 mm playing piece without a nail, a lever or moving
another piece. The close grid fails the horizontal pinch shown. Try 45°
at the centre. Two round gauges fit by `44 / √2 − 19 − 12 ≈ 0.11 mm`.
But give each side 2.5 mm to close. As you reach down, each gauge now
crosses a **diagonal** neighbour by `31 + 2.5 + 31 − 44 × √2 ≈ 2.27 mm`.
Cutting holes in the tray won't move the pieces.

- For the same grip each time, let the pieces overhang straight rails.
  At 74 mm between columns there's `74 − 2 × 31 − 2.5 = 9.5 mm` left
  for variation on the straight approach. Pay for that in width.
- For play around a table, bend one row into a ring. Now every piece is
  on the edge. The grip turns, and the centre takes space.
- For reading from one side, stand the pieces up in rising rows. Pinch
  the two faces. Raising the next row reveals more of its face but can
  put its upper rim in the path of a finger. Draw that section and the
  line of sight together. Try a deeper grip to reduce the turning moment
  when lifting a tilted piece.

For the ring, the chord to a neighbour is `2 D sin(π / n)`. Project it
perpendicular to the most oblique radial grip. Solve for the radius D in mm.

```python
from math import ceil, cos, hypot, pi, radians, sin

a = pi / 9
miss = hypot(2.75, 2)  # allowed across and along the band
space = 19 + 12 + 2 * miss + .75  # piece, gauge, two offsets and reserve
D = ceil(space / (2 * sin(a) * cos(a + radians(15))))  # 69
```

This clears the immediate neighbours in plan for the assumed ±15°. Also
check the finite grip against farther pieces, the support and the table.
In section try an 18 mm wide band, 15.4 mm high. A round tip of radius
12 mm can reach 0.9 mm below a piece with 2.5 mm to the table. Splay the
stems out and [sweep the approach](../../../../assembly_geometry/README.md#try-the-action).
Straight stems can hit the side before the tips reach underneath. These
are illustrative gauges. They don't establish wrist access or comfort.

**Try putting it back.** A close pocket turns placement into an aiming
task. A sloping lip relies on sliding and prints in steps. If all we need
is spacing, a shallow groove *between* places can leave a flat landing even
when off centre. For transport that same freedom may be unacceptable.

[Look outside the category](design-research.md) for a familiar action
or visual idea. Sketch a rival that changes the difficult part of the task.
A [hinged deck](https://github.com/arthow4n/vibe-modelling-3d/blob/1c30dd337298285f9d6ae0deb97343048c95c64e/model/swatch_book_case/README.md)
showed twenty swatches but still required handling ten to get one.
[Two later covers](https://github.com/arthow4n/vibe-modelling-3d/blob/53f2e9607a47a391ccc91dd665e3e0ee0885c6e4/model/filament_swatch_box_study/README.md)
left the same ±0.4 mm aiming allowance. Vary how the card finds its slot
first. A [lead-in](https://github.com/arthow4n/vibe-modelling-3d/blob/3ed415874a72720d7e5539fb3c82faae1d787f04/model/filament_swatch_box_study/README.md)
can help entry and still leave a seated card free to lean.

Use the surroundings. A rest for a wet brush can leave the tail on the
table and support the metal band. A V centres the brush but may roll it.
Try a flat perch. Check both orientations and the balance with a heavy tip.

Use the [SVG discussion preference](user-preferences.md#proposal-workflow).
Keep useful editable sketches under the object's `renders/concepts/`, link
the comparison and state what is schematic. When depth matters [compare
rough assemblies](../../../../cad_inspection/README.md#compare-before-detailing)
at common scale with the same contents, camera and setting.

For a sculpted outline, [compare the relevant surface patches](../../../../performance/fixtures/features/README.md#change-the-sculpted-outline)
before sewing the whole skin. Keep every patch that could enter the fixed
view. Label missing details and compare the finished solid before relying
on the silhouette or dimensions.

## Whole-object form and handling

Choose a visible idea that suits the setting. Should the contents appear
to float or should the support be a small sculpture? The [postcard displays](../../../../model/postcard_display/README.md)
can let the picture dominate. Seen from the side the supports look very
different. Make the outline first, then carry its rhythm, tangent or contrast
through the seam, openings and transitions. Use a photo's viewpoint when
matching a reference.

- Hide labels and arrows. What draws the eye, where do you hold it, what
  do you move? Can someone tell when it's done, even with their hand on it?
  Make it work either way round or let the shape show the difference.
  [Signifiers](https://jnd.org/signifiers-not-affordances/).
- See it small, idle and in use, including feet, handles, spines, cables
  and swing space. Does the shape survive when you let go? Compare with
  the first sketch after fitting the mechanism. The [barrel connector](../../../../model/double_ended_connector/README.md#concept-comparison-retained-for-e-and-f)
  grew from 44 to 62 mm and five parts to eight. Does it still win?
- Turn it under oblique light. Inspect accidental ledges, tangencies and
  [inside corners](parametric-and-edges.md#edge-treatment). Check an apparent
  kink in section. [Eliminate clutter](https://www.vitsoe.com/us/about/good-design)
  but preserve deliberate expression. In the [tray study](../../../../model/faceted_storage_tray/README.md#options-and-files)
  H and C isolate relief. C and F change a peak to a ridge at the same
  relief. The effect depends on moving highlights.

## Pre-CAD concept screen

For new or changed handling, access or a proxy for either, first
[watch the action](design-research.md#watch-the-action). Reuse directly
comparable observations. Before fitting poses or spending compute, sketch
the loaded scene beside the real views. Use a section for tight access.

Start clear of the object, outside any opening. Mark landmarks, wrist, palm,
neighbouring fingers and the direction from knuckle to tip **before**
curling. Does the probe stem point back along the observed finger in that
frame? Trace the whole reach past obstructions to first purchase,
through load, regrips and release to a stable end. Can the arm follow
without a jump? At each change, show which surface drives the movement
and what supports the load between poses, or explain passive motion.

Compare the sketch and proposed test against a working example and a
real failure. [Holding down a base and driving a slider](../../articulated-human-interaction/SKILL.md#put-the-hands-on-the-object-before-choosing-a-shape)
require different contacts. Try reversing the probe, blocking entry or
[lifting a driving pad](../../../../model/sunglasses_wrap/notes/grip.md).
If the check misses the difference, fix it before running a sweep.

If the approach contradicts the evidence or a critical step is unseen,
stop that study. Change the approach or keep only an independent, narrower
result. A [flat landing](../../../../model/pixel_pickup/notes/fill.md) can hide
a lifting edge. Trace the finger from the pocket mouth to that edge.
Clearance alone cannot decide usability. Leave the action
unknown instead of animating or simulating an invented grip.

Find what makes a dimension too small and what makes it too large. A guide
must admit the thickest card. With the thinnest, can it stop a lean before
the weight passes the bottom corner? A deeper guide can hide the picture.
If the intervals miss, check the assumptions. Could the card rest deliberately
against one face? Try a different principle before demanding tighter prints.

For storage try rotation, staggering and nesting. Check the narrowest connected
passage, closed space and sparse contents. For a support separate the room
the item needs from the space spent on adjustment. Even the [smaller stand](../../../../model/analysis_phone_stand/README.md)
gave the owner no reason to print it. For oversized parts [resolve the
joint](#structural-load-paths-and-joint-screens) before splitting.

Try removing the mechanism. What is lost? What still needs support?
The [slide-out grip](../../../../model/pixel_11_pro_xl_case/notes/quarter.md)
needed a 60.8 mm slot. With the grip off, support under a centred 56 mm
disc ended just 11.6 mm below centre (22.5 travel minus 10.9 half-slot).
[Turn and lift](../../../../model/pixel_11_pro_xl_case/notes/bayonet.md)
keeps support to the rim. Removing a part from the [slider](../../../../model/dental_travel_case/notes/inset_mini.md#reaching-the-slider)
also removed an accessible pad. Count the actions and respect real
constraints like positive retention or captive parts.

## Deterministic motion and interface checks

Use a common assembly frame and check handedness against an independent
reference. Keep first assembly separate from everyday use. Trace approach,
engagement, load, release and reset. Verify **necessary contact** as well as
clearance. What touches first and what takes the reaction? A [spatula](https://github.com/arthow4n/vibe-modelling-3d/blob/a6d02edde1d8a903338dc9c9d429ec88a3fc8068/model/vaseline_transfer_spatula/README.md)
fit the mouth. The stop needed 42.5 mm of travel and the nose hit bottom at
20.75 mm. The [later tool](../../../../model/vaseline_transfer_spatula/README.md#design-and-use)
lost the stop to reach freely into the other container.

For [first assembly](../../../../cad_inspection/README.md#assembly-from-loose-parts),
take the finished object apart in your head. Can the last part leave?
What must be held aside, rotated, supported or compressed? Replay the
reverse order from open space with **all** the parts carried along.
Check the full material of each unit. A snap can fail a rigid check
by design. Locate that overlap, quantify the give needed and check
access and recovery before recommending a print.

[Find first touch](../../../../assembly_geometry/README.md#where-will-it-touch-first)
and test the full stroke with neighbours installed. For [sampled movement](../../../../cad_inspection/README.md#compose-with-engineering-evidence)
concentrate poses around contact changes. Include play, a stalled stroke
and the load a catch must resist. Record pair, path, resolution, numerical
tolerance and limiting pose. Clear endpoints can hide a collision.

For catches and joints show an SVG section with load, real stops, free
play and contact order at comparable scale. [M4](../../../../model/dental_travel_case/notes/m4.md)
let the weak side lift before the guide acted. A stronger guide acting too
late cannot protect the hook.

## Actuation effort and cheap mechanics

Start with the fingers. What force can they transmit **here**? Where does
the opposing reaction go?

- Torque is tangential force times radius. Frictional traction is at most
  μ times normal force. Pressing can also increase guide friction and cock
  the part. [Slider example](../../../../model/dental_travel_case/notes/inset.md#can-the-hand-drive-the-bolt).
- For a friction fit show the source of preload **after** seating and taking
  up play. With a gap and no normal force there is no designed frictional
  retention. [Elastic grip screen](../../../../physical_analysis/README.md#friction-only-retention-screen).
  A loose captured key may still make a poor joint.
- Test accidental release separately. Pull without pressing the button.
  Allow the receiver to move. An offset load can rotate a square shoulder.
  Try a single engaged catch. A [partial stroke can feel locked](../../../../model/dental_travel_case/notes/inset_mini.md#can-a-tug-confirm-locking).
  When lifting by a cover, only mass hanging across the joint loads it.
- For a slender rectangular cantilever with transverse end displacement δ,
  length L, width b and bending thickness t, small-deflection stiffness
  k ≈ Ebt³/(4L³), end force kδ, root strain ≈ 1.5tδ/L². Use mm and N/mm².
  Vary thickness and printed stiffness. Check recovery and creep separately.

## Structural load paths and joint screens

For a split oversized object, establish loads and directions, permanence,
permitted fasteners or adhesive, access and failure consequences with the
owner before committing to the joint. Respect existing agreement. Allow
full-size alignment and insertion travel. A locator alone may carry little
bending moment.

Check shear, torsion, pull-out, opening across the seam and allowable sag or
rotation as relevant. On freestanding parts check combined mass, tipping
about actual feet, slip and twist under off-centre use. For moving contents
check balance as they leave. A short bearing span amplifies reactions.
Credit only support present at that pose. Try [contact balance](../../../../physical_analysis/README.md#contact-balance)
for coupled forces and moments.

Confirm critical sections in CAD after holes, reliefs and rounds. Check
bearing, bending, tear-out, thin skins, fastener seats and printed layer
direction where they govern. Vary load sharing, tolerances and material
assumptions. If even optimistic bounds fail, change the design. When the
decision turns on contact or compliance use [method selection](../../engineering-method-selection/SKILL.md).
No calculation here establishes a printed strength rating.
