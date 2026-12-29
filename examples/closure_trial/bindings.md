# How the controls and measurements were chosen

These are the assumptions [recorded before reviewing the detailed print
reports](https://github.com/arthow4n/vibe-modelling-3d/blob/0abb732777db0a6b8eccdba70ed267986019e146/examples/closure_trial/bindings.md).
The [comparison](README.md) lists the evidence available afterward.

The [operating requirements](protocol.md) were committed first (a8f9e12).
Reading dependencies **after** that commit exposed a mini outcome in a
hand skill, a short-wheel outcome in a later full-case builder and a heading
about guide binding in a rotary note. The detailed retrospective analyses
and print reports have stayed closed. Those clues compromise blindness.
Use the long wheel as a transfer check, and run the already listed B1 reserve
to keep a separate comparison free of these clues. Its original instructions,
design, checks and re-run CAD receipt are available. Its later outcome and
whether there is any qualifying observation are still unknown. No sample
will be dropped for being inconvenient.

## What moves and what can stop it

[Plate bindings](samples.py) reverse the original print layouts on checked
STEP bytes. Hold the base, constrain the lid to a straight pull and start
with an installed fastener or a trimmed bolt. Assume the historical bearing
and nut remain fixed. Measure the first keeper contact, then let it carry the
control across the available vertical play until the support touches too.
Confirm obstruction just beyond both contacts. Retain the offset on unload
unless the opposite surface pushes back. This is one possible history with
no self-centring. It exposes a dependence on play even if gravity or a grip
would move a particular part back. Measure a new pull next cycle.

| Control | Implementation assumption | Observation |
| --- | --- | --- |
| Mini | In-plane leaf with parallel tip. A grooved bolt translates through the window. | Required outward tip motion against the track, eye contact and bolt support at the guide roof |
| Tab | The two nuts leave the nominal 0.3 mm at the head. A shallow bump is a cue only. | Axial travel needed around the bump and stop, then keeper and shaft contact |
| Both wheels | Positive restoring stiffness in the curved leaf. A fixed pin rides in its channel. | Minimum local radial relief for the actual pin, both end rests, keeper and shaft contact |
| B1 | Each arm can spread locally for the rounded bump. The yoke travels with the cap. | Minimum local spread, both rests, lug contact and the cap-side support |

These local spring models use no permanent set, inertia or friction. Contact
sets the required displacement. Check for an intervening barrier and report
both end displacements. A nonzero end displacement leaves full return
unestablished. Test the remaining rigid material on the same poses. Separate
the existence of the guided path from an input that can actually follow it.

## A reproducible input challenge

Use a rigid **6.5 mm radius** round gauge, the radius of the distal thumb
capsule in the locked MyoSim 0.2.3 arm asset (`distal_thumb_coll_r`).
It represents a contact scale only. The model also has a tip ellipsoid.
Neither skin compression nor a whole hand is simulated. A collision rules
out the specified rigid contact path. Clearance needs traction, support
and accessible posture before it can mean a usable human action.

For the mini, centre the sweep between the window ends and touch the real
grooves. Check a fresh approach for each direction. Inspect the two limits
of fore-and-aft guide play separately. Vary gauge size to see sensitivity.
For the tab and wheels, use friction on the exposed front face 12 mm from
the axis, outside the fastener and inside the rim. Use side traction on
the end bridge of B1. Test the whole centre path against its surroundings.
None of these choices is a required grip or an acceptance limit for a person.
