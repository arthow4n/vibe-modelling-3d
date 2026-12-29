# Rejected slide-out travel case for a toothbrush and toothpaste

<a id="rejected--sink-tray"></a>

**Rejected before printing.** The proposed drawer needs one hand to pinch
a release strip against a post while the other pushes the tray out of its
cover. A calculation with fingertip pads suggested the tray could slide.
In the modelled grip, fingers collide with the post and rim before the
tray moves. The simplified contact shapes also missed part of the palm
overlap. The model cannot predict pressure or pain.

**Do not print.** Even a different grip would leave sharp edges and require
a level counter. The [opening brief](../dental_travel_case/notes/grip_human/native_search.md#user-direction)
calls for holding the case upright or tilted so the brush stays put.
The [upright case](../dental_cup/README.md) uses a lift-off cover.
[Compare all three unprinted alternatives](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#compare).

[![Rejected opening pose with intersecting hand segments in red](../../docs/images/sink-grip.png)](https://arthow4n.github.io/vibe-modelling-3d/reviews/sink-kit.html)

[Turn both hands in 3D](https://arthow4n.github.io/vibe-modelling-3d/reviews/sink-kit.html) · [Look inside the pinch](https://arthow4n.github.io/vibe-modelling-3d/reviews/sink-kit.html#pinch) · [See the back rim](https://arthow4n.github.io/vibe-modelling-3d/reviews/sink-kit.html#rim) · [Reproduce the contacts](hand-check.mjs)

## Where the hands run out of room

I aimed the two thumb and index pads at the same four spots used by the
mechanism calculation before any travel. The [stored poses](../../docs/objects/sink-grip.mjs)
keep the wrists neutral and the other fingers free. I checked the native
finger pairs, both hands against one another and the collision skin against
the triangles of the cover and tray. The default view marks skin triangles that cross plastic. Switch to
**Contact shapes** for the separate MyoSim check.

| At zero travel | In the illustrated attempt |
| --- | --- |
| Left pinch | The index pad misses its intended point by 9.1 mm. Its distal segment crosses the post by 2.7 mm. The thumb meets a corner of the cover. |
| Other left fingers | The middle finger crosses the end wall by 5.8 mm. Moving the little finger aside still leaves the middle finger blocked. |
| Right push | The index pad comes within 0.9 mm of its target. The next segment overlaps the cut rim by 1.0 mm. The little finger crosses the top corner by 2.1 mm. |

The slots and strip have square edges in the grip path. They put a thin
edge under load if the finger slips. Even a different pose that clears the
walls would leave that problem and the need to change grips. Eliminate
these contacts in the next layout.

Run `node model/sink_kit/hand-check.mjs` from the repository root.
The [hand model](../../docs/objects/myohand.mjs) uses MyoSim 0.2.3 collision
geometry and joint ranges in a freely placed wrist frame. This is a replay
of a failed fit. The numbers are rigid surface overlaps for this pose,
with full forearms in the checks. The view crops them for legibility.
The code compares the thumb and index points with an earlier MuJoCo run.
It excludes conservative nail bounds from the red highlights.

## Palm against the back rim

[Slide the cut through the hand](https://arthow4n.github.io/vibe-modelling-3d/reviews/sink-kit.html#palm).
At X 214.3 mm the outside of the palm lies at Z 37.85 mm over the
middle of the back wall. The wall reaches Z 46.45 mm. That gives **8.60 mm**
of shared vertical length. The same line at X 195 and 232 mm is clear.
The separate little-finger metacarpal capsule clears the cover by 0.096 mm.
Relying on that capsule alone would miss the extent of the interference.

Each [continuous hand](../../docs/objects/palm.mjs) uses a closed, jointed
surface. The check rejects a skin that crosses itself or leaves any of
94 imported muscle and tendon landmarks outside. Both hands pass those
checks here. Both intersect the case. The hand shape is a fitted reference.
No pressure or pain is inferred from the overlap.

## What the smaller test missed

[Reproduce the misleading result](https://arthow4n.github.io/vibe-modelling-3d/reviews/sink-kit.html#operate) · [Geometry and mechanics](../../docs/objects/sink-kit.mjs) · [Local checks](check.mjs)

These were the proposed steps. They omit the obstructions above.
Sample and finished object are unprinted.

1. Set it on a counter. Pinch the strip on the left against the post inside
   the opening. The strip bends into empty space.
2. With the other hand, brace the shallow hollow on top. Push the tray from
   behind, through the oval. Release the pinch after the first 14 mm.
3. At 28 mm, take the middle of the front lip. Support the tray and draw it
   out. Leave it on the counter. Pick up the brush across the handle or
   get a finger under the sealed end of the tube.
4. To replace it, hold the strip in for the last 14 mm. Seat the front
   flush and let the tooth return into the window.

The [255 mm brush and 160 mm tube](../dental_travel_case/notes/README.md#measured-items-and-user-intent)
leave about 95 mm of spare length beside the tube. That space buys a grip
and access under the seam. The tray comes out across its 95 mm depth.
The cover never swings over the sink. Packed size is 264.5 × 97.05 × 48.5 mm.

A pouch is lighter and simpler. The reasons to carry these rigid pieces
are a protected brush lane and a tray that stays usable on the counter.
The [slim printed case](../dental_travel_case/notes/m1.md) was 22.85 mm
narrower and took effort to load. This design trades that width for access.
The tube rests on a 20.1 mm rib at 116 mm from the left. A squat tube
with a thick tail could hit that rib. Broad tube compatibility and a
watertight seal are outside this result.

## Why the control moved

The [failed slider](../dental_travel_case/notes/inset_mini.md#physical-feedback)
was hard to drive even with the print in hand. Here a finger pushes the
rear face directly. The top hollow takes the opposing thumb load on a
slope. Neither contact needs tangential skin friction. The case rests on
the counter to react the downward part of the thumb load.

A hook on the left initially looked useful. Pulling there twists the long
drawer in a short guide. With two diagonal contacts, each normal force is
the yaw moment divided by the remaining distance between those contacts.
Each adds sliding resistance. The first comparison counted the flexible strip as a guide. Removing it shortened one effective bearing span
to 39 mm. The preferred push moved closer to the middle.

| Drive line from left | Predicted binding | Bound or over 7 N |
| --- | ---: | ---: |
| 34.5 mm, corner | 162 / 324 | 222 / 324 |
| 120 mm | 0 / 324 | 0 / 324 |
| 125 mm, current | 0 / 324 | 0 / 324 |
| 153 mm | 0 / 324 | 67 / 324 |

The 120 and 125 mm placements both work in this comparison. At 125 mm
the push lines up with the next grip on the front lip. The largest push
there was 6.10 N rounded up. The 7 N comparison is a design target.
The counts describe the scenario grid.

- Guide friction coefficients 0.18, 0.32, 0.45 and 0.55. Supported weights
  1.2, 3.8 and 5.1 N. Load centres 117, 137 and 156 mm.
- Aim offsets −8, 0 and +8 mm. Opposing contact 20, 25.5 and 27 mm from
  the front. Evaluate both ends of each phase with the pinch held, then
  released. Planar quasi-static balance assumes a rigid cover and level
  support. A force that drives the diagonal reactions as fast as it
  increases the push is classified as binding.
- Independently vary side aim, thickness, modulus, pad radius and squeeze.
  For strokes of 5.5–6 mm, 243 combinations gave **1.53–7.09 N** at the
  strip and at least **0.27 mm** of clearance after deducting 0.6 mm
  for lateral play and tooth growth. Nominal 5.75 mm squeeze at 2.1 GPa
  takes 3.72 N. The beam model treats the lug as carried geometry. It
  omits local stiffening, printed root stress and repeated flexing.

## What the actual surfaces say

Run `node model/sink_kit/check.mjs` from the repository root. No package
install is needed. It checks the same triangle data used in the page.

- Clip projected triangle pairs and check relative height at every
  intersection vertex. Brush and tube lift independently. The 55 mm
  tube seam and 30 mm handle occupy disjoint lanes.
- Sweep the underside of the roof past both articles and the tray.
  Minimum vertical gaps are 3.45 mm at the handle, 3.25 mm at the tube
  and 0.448 mm at the tray. These are nominal directional gaps.
- Check access with round pads against the model. Moving the pocket wall
  1.5 mm gave the 10.5 mm radius brush grip 0.73 mm of room. That radius
  leaves 0.55 mm to the tube on the way under its seam. At 11 mm only
  0.05 mm remains. The fit depends on the filled tube keeping its shape.
- The [shared checks](../../examples/fit/clearance.mjs) test straight
  removal and round pad access. The strip, guide reactions and drive
  positions stay with this object.

The tube profile between the measured maxima, head taper, button shape
and material constants are assumptions. The two nominal closed meshes
enclose about 200 cm³ of material before slicing. The intended orientations
are tray floor down and cover on its closed rear face. That puts the
264.5 mm axis across the Q2C bed. The broad sleeve, short bridge over
the tooth window, warp and printed catch retention still matter to any
fabrication decision. The GLB is for inspection.

## Visual references and credits

The [electric brush case](https://github.com/TimTini/electric-toothbrush-case/blob/77a6ae5145053aecf45752d3fcc65ba448f69311/exports/ban-day-du/layout.png)
shows how little a single-item tube needs. The
[printed keyboard travel case](https://github.com/f3rn4nd0d/Charibdys-Nano-Travel-Case/blob/2abfebfc0d293d880f90d68c5473a138fb01e741/pics/1.jpeg)
uses colour to separate the two halves. The
[printed mouse case](https://github.com/Benjavalanche/claude-3d-designs/blob/2d9dfa7866e4d827a2a6ef9e365475a94541b44a/images/mx3s-case-printed.jpg)
makes its pressure point visible. Here the rear oval frames the contrasting
tray. The thumb rest sinks into unused space above the seam, taking 4.2 mm
off the earlier raised design.

Original tray and drawings. The hands use [MyoSim 0.2.3](../../docs/objects/myosim-license.txt)
and [WebXR Input Profiles](../../docs/objects/webxr-license.txt).
See [sources and registration](../../examples/fit/README.md).
Project measurements and earlier physical feedback informed the brief.
OpenAI GPT-6 in Codex Cloud. Reasoning setting unknown. Repository MIT licence.
