# Recessed closures for the lined dental case

The **recessed slider** is the lead concept. A single 29 × 9.4 mm recess sits
in a smooth case face. The 13 × 7 mm thumb pad stays inside the outline in
both positions. Slide it 12 mm with the hand supporting the body, then lift
the lid with the other hand. A detent at each end would let you release the
pad before lifting the lid. The inset dial is an alternate for a round
control and a turning motion.

[Exterior comparison drawings](../renders/concepts/captive_closures.svg)

![Recessed slider, inset dial and thumb access](../renders/concepts/recessed_closure_study_inspections/sheet.png)

## What changed during the review

The [exposed slider](light_slide.md#design-feedback) was rejected on appearance
before a reported print. The first recessed mockup still read as an added
housing. The current CAD uses one uninterrupted face on both halves, with
rounded ends and a continuous seam. Width and closed length stay 74.3 and
264 mm. The front face adds 8.8 mm to the bare shell's depth, for a 60.1 mm
overall depth in this envelope. The exposed slider assembly was about 70 mm
deep at its control. The new skin thickness and mass will depend on the
final guide and housing construction.

| Concept | Use | Decision |
| --- | --- | --- |
| Recessed slider | Slide sideways, then lift. Reseat the lid and slide back. | A long, shallow control leaves a small recess and makes travel visible. The bolt and pad fit within the case width through the whole stroke. |
| Inset dial | Turn, then lift. Reseat the lid and turn back. | The 22 mm dial face is a viable alternate. A captive flange and larger finger bar need more clearance behind the face. |
| Integral squeeze | Hold both pads in while lifting. | Set aside. It removes separate lock parts, but the liner occupies the needed flexure space, and previous shell snaps were sensitive to release effort. |

The appearance model carries through the existing L20 cup envelopes and the
30 mm overlap guide. In CAD, the slider clears the case across 13 sampled
positions, the lid separates in the open preview, and the dial fits within
its recess. The local slider hardware fits outside both liner envelopes at
the proposed mounting position. The preview shows the first 34 mm of lid lift, enough to clear
the overlap. The user's brush and toothpaste can require additional lift
before removal.

## Capture with the lid off

The bolt slides into its body guides from the end during initial assembly.
The pad presses into the bolt through the body slot. Two opposed tabs snap
behind square shoulders on the bolt, with their release faces buried behind
the slot. The pad stem hits hard stops at both ends of travel, so the bolt
cannot slide out. The broad bolt sits behind the face, preventing outward
withdrawal. The guides and stops stay on the body when the lid comes off.
The pad carries the user's thumb force. When locked, the lid eye bears on an
uninterrupted section of the bolt between the two body guides.

![Thumb-pad attachment and bolt load section](../renders/concepts/recessed_capture_study_inspections/sheet.png)

[Section drawing](../renders/concepts/recessed_capture_study_inspections/sheet.svg)

The [local CAD fixture](../recessed_capture_study.py) checks the insertion path
with 0.55 mm prescribed deflection per tab, the 12 mm operating stroke, blockage
of pad pull-out and bolt overtravel, and positive lid-lift obstruction in
LOCK. In OPEN the bolt clears the lid eye throughout the sampled lift. The
receiver socket stays clear of both bolt shear sections. These checks
establish the intended geometry. Assembly force, tab recovery, rail stiffness,
accidental slider movement in a bag, and loaded lift strength need a printed
trial. The exterior and the local capture fixture are separate concept models.
The final internal rail, end access and wall thickness are still open.

## Review and print status

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Test pieces | N/A | None | A short, full-width seam sample would expose thumb access, assembly effort and lid-off capture before printing the full shell. |
| Final printable case | N/A | None | This round compares exterior and operation concepts. |
| Uniform L20 liners | Yes | `rotary_l20_uniform_liner.step` and STL | Existing print usable. Its outer envelopes clear the current CAD study. |

The [appearance study](../recessed_closure_study.py) and the [capture study](../recessed_capture_study.py)
reproduce the views through the shared evaluator. Each also exposes a local
check through the object's `verification.py --variant recessed-slider-study`.

Primary language model: OpenAI GPT-6 family. Exact model and reasoning effort
were not exposed. Harness: Codex. The user identified both the exterior
problem and the requirement for captive parts.
