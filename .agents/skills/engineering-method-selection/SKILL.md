---
name: engineering-method-selection
description: Choose a physical representation, run a decision-changing comparison or recover from an unhelpful mechanical study. Use when behaviour or modelling assumptions matter to the choice.
---

# Engineering method selection

## Choose from the decision

Work backwards to get dimensions, then **let the input act on them**.
For a control, the travel needed to clear a hook sets a lower limit.
Now start at the reachable surface, with a hand supporting the case.
Which way does the force point? What moves first? Try an incomplete stroke,
the unintended pull and letting go. Driving the hidden hook skips the
question of whether someone can operate it.

Decide what result could change the choice and how precisely you need
it. Include the environment, contents, play and opposing supports. For
each important state ask what balances each body or what can still move.
The simplest complete answer might be a section with two lever arms.

## Preferred starting routes

| Decision | Try first | Change representation if… |
| --- | --- | --- |
| Can it fit and be assembled? | Measured profiles, datums, sections, [native CAD gaps, contact and paths](../../../assembly_geometry/README.md#try-the-action) | The box envelope dominates size, a flare lies outside the section or a flexible part must move. |
| Can someone reach and drive it? | [Shape the contact from the force you need](../../../assembly_geometry/README.md#shape-a-grip-from-the-load). Try the loaded approach, stroke and opposing support. | Joint limits, neighbouring fingers, held contact or a repositioning path govern. Use [established anatomy](../articulated-human-interaction/SKILL.md) then. |
| Will it tip, twist, slide or bind? | Free-body moments, bearing spans, [coupled contact balance](../../../physical_analysis/README.md#contact-balance) | Gaps open, supports migrate, preload depends on deformation, or impulse duration matters. Change contact sets or integrate motion. |
| Can it hold **and** come off deliberately? | Actual escape paths, lever and wedge forces, available travel, compliance and work along each path | Receiver flexibility, corner rotation, unloading or friction changes the outcome. Include the moving receiver or use a representative trial. |
| Will it bend, split or recover? | [Load paths](../cadquery-3d-design/references/design-decisions.md#structural-load-paths-and-joint-screens) and [sizing from the working motion](../../../physical_analysis/README.md#size-a-flexure-from-the-action) | Real sections, nonlinear deflection or interacting contacts matter. Use local or coupled [structural analysis](../../../physical_analysis/README.md#use). |
| Will it print and come off the bed ready to assemble? | Orientation, extrusion paths and access to cut or extract supports | Sag, layer bond, texture, removal effort or material variation dominates. Use [printing evidence](../cadquery-3d-design/references/physical-experiments.md). |

### Keep a counterexample nearby

- A [diagonal pack](../../../model/dental_travel_case/notes/m1.md#printed-joint-feedback--2026-10-15)
  worked where bounding boxes suggested excess bulk. Try rotation, staggering
  and measured profiles, then test loading. Never invent a taper to gain space.
- For a [recessed control](../../../model/dental_travel_case/notes/inset_mini.md#would-one-successful-swipe-be-enough)
  put clearance and force on the **same** contact path. The easiest
  place to push can be inaccessible. How far either side of the best
  start will the action still work? Include any change of grip. A single
  successful trajectory may demand an implausibly precise start.
- A [wall snap](../../../model/dental_travel_case/notes/closure_pull.md) can store
  elastic energy without frictionless withdrawal resistance. For imposed
  displacement x, the external force against a conservative spring system
  is dU/dx. Constant compression gives zero. Include receiver motion and
  friction separately. For a loose start compare work acquired through the
  play with the barrier. A slow peak cannot rate impact or fatigue.
- An [offset pull](../../../model/dental_travel_case/notes/m2.md) can retract a hook.
  A forced passage past a rigid mate and pull-off of two compliant cups
  are different tests. [M3](../../../model/dental_travel_case/notes/m3.md)
  used an elastica with assumed contact directions, strip sensitivity and
  guide couples checked against local FEM. Useful for comparing weak routes,
  insufficient to predict complete escape.

## Distinguish capability from evidence

Test where competing explanations disagree. Try a known failure and
a working print where available. If the check approves the failure or
rejects the working print, narrow its claim.
Show the limiting pose, contact or load next to the design change.

- **Geometry.** Use explicit transforms for determined motion and
  [constraints](../../../assembly_geometry/README.md) for unknown placements.
  [Estimate first touch](../../../assembly_geometry/README.md#where-will-it-touch-first).
  Test mid-path and the wrong configuration. Meshes can miss enclosure
  or tiny contacts. Check decisive positions in CAD.
- **Rigid dynamics.** Use [MuJoCo](https://mujoco.readthedocs.io/en/stable/computation/index.html)
  when inertia, speed, duration or slip decides. Compare [a free hinge
  with a fixed one](../../../physical_analysis/README.md#what-happens-when-you-let-go)
  or [a tap with a slow press](../../../physical_analysis/README.md#design-backwards-from-a-press).
  Check units, inertia, initial contacts and collision surfaces. A convex
  hull can fill the dip a finger presses into. Compare its actual contact
  distances with CAD in several poses before trusting the motion. Check
  reactions and lost contact. Vary time step, [contact regularization](https://mujoco.readthedocs.io/en/3.15.0/modeling.html#preventing-slip)
  and friction. For traction try driving against a known spring and
  comparing settled force with μN. A scripted motion shows a sequence only.
- **Deformation.** Use [Gmsh and CalculiX](../../../physical_analysis/README.md#study-sequence)
  on the controlling geometry. Check changing normals, fixture freedom,
  balance, recovery and local singularities. For difficult sliding or
  finite edges try [IPC](../../../physical_analysis/backends/polyfem.md)
  or FEBio only if their specific treatment matters. Qualify that
  behaviour on the installed runtime.
- **Printed properties.** State orientation, walls, infill, support, load
  history and property source. A change in the bending thickness from
  1.50 to 1.68 mm as in [these ABS specimens](https://par.nsf.gov/servlets/purl/10233565)
  changes ideal stiffness by 40%. A finer mesh cannot recover a missing
  section. Isotropic elasticity alone cannot establish adhesion, creep or
  TPU hysteresis.

## Refine, switch, combine or remain inconclusive

Try a credible adverse combination and move just outside a chosen range.
If a little misalignment or a change in friction flips the decision,
change the shape to tolerate both sides, get a measurement or limit the
claim. An optimistic failure can justify dropping the idea.

[Diagnose failed solves](../../../physical_analysis/README.md#locate-a-contact-quality-failure).
Fix the cause when the result could still change the design. Switch methods
when the formulation is the obstacle. Stop when you can choose or the
remaining uncertainty needs different evidence. Preserve failed attempts
and unresolved quantities. No arbitrary timeouts.

Do not let an agent-invented criterion become the customer's problem. The
[dental placement correction](../../../model/dental_travel_case/notes/grip_human.md#working-approach-correction)
needed a useful grip location. Replace a mismatched active question, keep
the user intent and make the practical choice under the stated assumptions.

## Improve recommendations from actual work

Keep parameters and acceptance limits with the product. Reuse an existing
[execution path](../../../execution/README.md#architecture-contract-version-1).
Change shared guidance or software when a concrete case demonstrates a
transferable improvement. Preserve the counterexample and its limits.
