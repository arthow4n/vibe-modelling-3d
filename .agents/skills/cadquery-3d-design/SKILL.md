---
name: cadquery-3d-design
description: Design, compare or revise physical objects for the owner's QIDI Q2C in cloud agents. Use for 3D modelling from concept through CadQuery, operation, printing and feedback.
---

# CadQuery 3D design

Read the request, current object record and applicable
[owner preferences](references/user-preferences.md). Respect stopped work,
matching parts, supplied references and actual print feedback. Look up
[similar interactions](references/reusable-model-lessons.md) before inheriting
a dimension. Ask for a measurement or choice only when it matters and
you cannot recover it, bound it or decide under authorization.

Use [documentation writing](../documentation-writing/SKILL.md) as you name
the object, explain a mechanism or change, label a view and update print
advice. Check the rendered text independently of the design history before
handoff, including any public catalogue entry and linked review state.

## Decide what to build next

For a working product, start at the affected surfaces. Preserve the parts
and habits people like. [Compare the changed area](../../../model/sunglasses_shell/README.md)
and verify the rest still fits. Move on when the complaint is addressed.

For a new or reworked consumer product exterior, [study real products first](references/design-research.md#find-references-for-the-actual-problem).

For a handling or access change, [check the approach against real use](references/design-decisions.md#pre-cad-concept-screen)
before choosing a mechanism or a test.

For an open design, start with the action you'd like to show the owner.
Try it with the simplest familiar solution. **What still gets in the way?**

- If it's a reach, draw the grip with room to be a little off. Move the
  contents, the gap or the direction of approach. [Give every item a free
  edge](references/design-decisions.md#inexpensive-visual-and-form-exploration).
- If it's another operation, try using the one the person already does.
  [Winding the cable](../../../model/macbook_charger_holder/notes/README.md)
  can also retain both ends. Look for an [analogue in use](references/design-research.md)
  even in another product category.
- If it's force or motion, use the result you want to **generate** a shape.
  [Choose a slope from the lift you need](../../../assembly_geometry/README.md#shape-a-grip-from-the-load)
  or [solve for a fold from the press and visible movement](../../../physical_analysis/README.md#design-backwards-from-a-press).
  Then start at the fingers and see what actually moves.

Give the strongest rival the same care, surroundings and scale. Look for
a reason to drop your favourite while it is cheap to do so. Use a
[sketch](references/user-preferences.md#proposal-workflow) or a rough solid.
Recommend one direction. Where delegated, choose and continue.

## Test an idea before detailing it

For an uncertain choice, [put the cheapest disproof in the rough model](../../../execution/README.md#try-to-disprove-a-design).
Run `./evaluate_model.py path/to/rough.py --summary` before committing to
the layout. For visual alternatives, start with `--compare all --first-look`.
Open the image. What would happen next? Pick a more revealing view and test
that prediction. Report the observation that kept or changed the decision.

See the [whole object](references/design-decisions.md#whole-object-form-and-handling)
where it lives. Shape the outside, openings and transitions together in
one finish. What do you reach for first? For handling changes, inspect
[both hands](../articulated-human-interaction/SKILL.md) through the
[actual action](references/design-decisions.md#deterministic-motion-and-interface-checks).
Try a short stroke, release and reset, empty and loaded. Keep sharp edges
away from loaded skin and slips. Use [mechanics](../engineering-method-selection/SKILL.md)
where the answer could change the choice.

Choose [how it will print](references/print-planning.md) and how it goes
together while the layout can change. Include tools, cleanup, supports,
[hinge bulk](references/print-in-place-hinges.md) and operating space.
Look again from the same angle after packaging the mechanism. Try the
[first five minutes](../../../model/pixel_grip/finish.md) from plate to use.
**What are you trading away every day for an occasional operation?**
If its character or convenience is gone, change the concept. A poor
proposal needn't be proven impossible.

For a kit, [check the installation sequence](../../../cad_inspection/README.md#assembly-from-loose-parts)
from loose parts through the last fastener. Try the tempting wrong order
or angle. The [connector](../../../model/double_ended_connector/notes/d_model.md#how-to-assemble)
fits with the sleeve extended at both ends of a move, yet jams in between.
Show the owner where to start, what to hold and when to stop.
Watch **Play all** on a narrow screen. Link the whole build with
`#play=all` and the difficult moment with its own checked position.

## Headless operation

Use [parametric construction](references/parametric-and-edges.md). Reuse parts,
placements and datums in CAD, [checks](../../../assembly_geometry/README.md),
inspection and separate print layouts. Keep assumptions, materials, contacts
and loads close to the design. Compare simplified models to the real geometry.

[Inspect the images](../../../cad_inspection/README.md#review-in-chat).
Use `--review --summary` for one model, `--compare all --summary` for
[rough alternatives](../../../cad_inspection/README.md#compare-before-detailing)
or an action. Use `--list-inspections` to discover views and `--inspect` for
detailed drawings. Show the outside first. Explain a joint in section SVG.
For a [public review](../../../cad_inspection/README.md#share-a-review-on-github-pages),
link to the revealing moment. No desktop control without permission.

## Finish the agreed phase

Complete the authorized scope. A [physical trial](references/physical-experiments.md)
should resolve a remaining decision under the conditions that matter.
If feedback contradicts the evidence, correct readiness first.

Follow [export](../../../execution/README.md#cad-evaluation-and-exports),
[final FDM review](references/print-planning.md#final-review-and-reference-smoke-slice)
and [delivery](../../../AGENTS.md#delivery-and-provenance). Lead with what
to do, show the useful view and link the exact matching files.
