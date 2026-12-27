---
name: cadquery-3d-design
description: Design, compare or revise physical objects for the owner's QIDI Q2C in cloud agents. Use for 3D modelling from concept through CadQuery, operation, printing and feedback.
---

# CadQuery 3D design

Start at the scale of the user and the task. A cable wrap may need one sketch
and a fit check. A new closure may need to show that someone can operate it
before it deserves a spring design. Choose the next investment yourself.

## Decide what to build next

Read the request, the object's current status and relevant
[owner preferences](references/user-preferences.md). Respect stopped work,
matching parts and actual print feedback. Recover the reason for an old
dimension before inheriting it. [Earlier examples](references/reusable-model-lessons.md)
are useful when the same physical relationship recurs.

Imagine demonstrating the improvement to someone who has never seen the
design. Show what they do today, then the new action. Include putting away
and moments when hands are full. If the best argument is how the mechanism
works, look again for the benefit to the person. Ask only for a missing
measurement or choice that could reverse the design and that you cannot
recover, reasonably bound or decide under authorization.

**For a straightforward request**, build directly. **For an open choice**,
look at [established products and instructions](references/design-research.md).
[Design the important action](references/design-decisions.md#inexpensive-visual-and-form-exploration)
before choosing a mechanism. Sketch the space the hand and item sweep
through. Shape the remaining space around the contacts you need.
Try a genuinely different principle for the
hard part. Compare the same job, size, appearance, handling, printing and
failure consequences. Recommend a direction and explain the decisive tradeoff.
Use [SVG first](references/user-preferences.md#proposal-workflow) for an
unresolved discussion. When delegated, choose and continue.

## Test an idea before detailing it

Make a cheap representation that can lose the comparison. A section, a
scale drawing, a few solids or a calculation may do. **What do you trade
away every day to make the occasional operation possible?** Try ordinary
use and the hardest moment. A catch you release twice a year can dig into
your palm every time you hold the object.

- [Shape and use](references/design-decisions.md#whole-object-form-and-handling).
  Start outside, in a single finish, from the user's side. Hide the labels,
  instructions and cutaways. What would you actually try first? Does that
  work? Turn it around. Can it work either way, or does the shape tell
  you which way? Judge it with the contents and when empty. Compare again
  with the first sketch after packaging the mechanism. If its character
  or convenience has gone, change the layout before polishing the surfaces.
- [Operation](references/design-decisions.md#deterministic-motion-and-interface-checks).
  Start from what the person can actually touch. Move their input, account
  for the opposing support and see what touches first. Try a short stroke,
  plausible misalignment or the load during release. Look for an
  easier way to get the same result before tuning a difficult interaction.
- [Fabrication](references/print-planning.md). Choose print directions,
  stable first layers, finish faces, wall paths and accessible cleanup while
  layout can still change. Include supports, purchased parts and tools in
  the comparison. Resolve structural loads and permanence before splitting
  a large part. For [hinges](references/print-in-place-hinges.md) include
  protrusion, play, print orientation and the open sweep.

When changing the design, retry the same action and check what the change
displaced. If success requires coaching, a trick grip or another part to undo
an earlier compromise, try a different principle. You can reject a bad design
without proving it impossible. Do not send an avoidable failure to the printer.

## Headless operation

Use [parametric construction](references/parametric-and-edges.md).
For assemblies, reuse actual parts and placements across use, checks,
inspection and separate print layouts. Use [assembly geometry](../../../assembly_geometry/README.md)
where useful. A small fixture or a few explicit transforms can suffice.
Keep materials, datums, contacts and loads close to the design. Derive
simplified models from the relevant dimensions and check them against the CAD.

Choose [mechanics](../engineering-method-selection/SKILL.md) by what could
change the design. For uncertain joint forces start with
[load paths](references/design-decisions.md#actuation-effort-and-cheap-mechanics).
Use [articulated anatomy](../articulated-human-interaction/SKILL.md) for
questions that depend on the joints. Stop when the practical choice is robust
or the remaining uncertainty needs different evidence.

Use [CAD review](../../../cad_inspection/README.md#review-in-chat) and inspect
the actual images. `--review --summary` gives a shared-scale board and portable
inspection. `--list-inspections` discovers named views, repeated `--inspect`
selects them in order. Compare rough alternatives in one run. For a hidden
mechanism, show the outside first, then a cut through the action. Explain the
contact sequence in SVG. Let the owner [try the action](../../../cad_inspection/README.md#try-a-whole-action)
when the changing positions or loads explain the decision. For public
reviews, [link directly to the useful moment](../../../cad_inspection/README.md#share-a-review-on-github-pages).
No desktop control without permission.

## Finish the agreed phase

Complete the authorized scope. A [physical trial](references/physical-experiments.md)
should resolve a remaining decision. Reproduce the real use conditions that
matter. A bad concept deserves a different solution, even if it slices well.
When feedback contradicts the evidence, correct readiness first.

For deliverables follow [export](../../../execution/README.md#cad-evaluation-and-exports),
[final FDM review](references/print-planning.md#final-review-and-reference-smoke-slice)
and [delivery](../../../AGENTS.md#delivery-and-provenance). Lead with what
to do, show the useful view and link the exact matching files. The owner
should be able to respond in ordinary language or by pointing at a part.
