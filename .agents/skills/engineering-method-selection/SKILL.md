---
name: engineering-method-selection
description: Choose a physical representation, run a decision-changing comparison or recover from an unhelpful mechanical study. Use when behaviour or modelling assumptions matter to the choice.
---

# Engineering method selection

## Choose from the decision

What are we trying to change? A location, a working principle, a safe load
claim and a solver bug need different evidence. Set the practical stopping
point before spending heavily. For a design choice the goal is often to
find a configuration that works over a plausible range. No need to identify
the optimum or estimate a force to three decimals.

**Start with the input the world supplies.** For a button this might be
pressure at a reachable patch with a hand supporting the case. Prescribing
the hidden hook's displacement skips the very mechanism in question. Use
prescribed motion to find the required travel, contacts or reaction. Then
ask what could cause that motion, oppose it and return the part. Remove
the input. Try a plausible unintended load too.

Keep the simplest complete physical story. Sketch the interacting bodies,
what holds each, which gaps close first and how the load can change direction.
For each important state, identify where forces and moments balance or what
can still move. Include the environment and contents. Keep only the geometry
that affects that story, but include play, force arms and **other ways to fail**.

## Preferred starting routes

| Decision | Try first | Change representation if… |
| --- | --- | --- |
| Can it fit and be assembled? | Measured profiles, datums, sections, [native CAD gaps, contact and paths](../../../assembly_geometry/README.md#try-the-action) | The box envelope dominates size, a flare lies outside the section or a flexible part must move. |
| Can someone reach and drive it? | [Shape the contact from the force you need](../../../assembly_geometry/README.md#shape-a-grip-from-the-load). Try the loaded approach, stroke and opposing support. | Joint limits, neighbouring fingers, held contact or a repositioning path govern. Use [established anatomy](../articulated-human-interaction/SKILL.md) then. |
| Will it tip, twist, slide or bind? | Free-body moments, bearing spans, [coupled contact balance](../../../physical_analysis/README.md#contact-balance) | Gaps open, supports migrate, preload depends on deformation, or impulse duration matters. Change contact sets or integrate motion. |
| Can it hold **and** come off deliberately? | Actual escape paths, lever and wedge forces, available travel, compliance and work along each path | Receiver flexibility, corner rotation, unloading or friction changes the outcome. Include the moving receiver or use a representative trial. |
| Will it bend, split or recover? | [Section and beam estimates](../cadquery-3d-design/references/design-decisions.md#structural-load-paths-and-joint-screens), layer direction and printed load path | Real sections, nonlinear deflection or interacting contacts matter. Use local or coupled [structural analysis](../../../physical_analysis/README.md#use). |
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

When two ideas lead to different predictions, try the condition where they
disagree. Look just beyond a chosen range. Does a fraction more misalignment
reverse the choice? If so, establish what sets the range or change the idea.
Use an easy positive control and a known failure where available.
A method that approves a known failed predecessor needs a narrower claim.
Show the limiting pose, contact, deflection or load next to the design change.

- **Geometry.** Prefer explicit transforms for determined motion. Use
  [assembly constraints](../../../assembly_geometry/README.md) to solve unknown poses.
  Test mid-path and the wrong configuration. [Estimate first touch](../../../assembly_geometry/README.md#where-will-it-touch-first)
  along a straight approach. Mesh checks can miss enclosed solids or tiny
  contacts. Recheck decisive cases in CAD.
- **Rigid dynamics.** Use [MuJoCo](https://mujoco.readthedocs.io/en/stable/computation/index.html)
  where speed, duration, inertia or sliding changes the decision. Verify units,
  inertia, initial contacts, friction and collision shapes. One convex collider
  can fill the slot or hole. Reproduce a known gap, stop and free pose before
  driving the scene. Vary time step, contact regularization and uncertain
  inputs. [Soft contacts can creep or vibrate](https://mujoco.readthedocs.io/en/3.15.0/modeling.html#preventing-slip).
  Check reaction forces and lost contact. A [lid falling freely](../../../physical_analysis/README.md#what-happens-when-you-let-go)
  can leave the base flat where a locked hinge would rock it. Compare
  plausible limits before fitting joint friction. Moving a dry brake a little under
  force control can reflect regularization. For a traction question try
  driving against a known spring and comparing the settled force to μN.
  A prescribed animation demonstrates a sequence only.
- **Deformation.** Use Gmsh/CalculiX and the existing [questions and studies](../../../physical_analysis/README.md#study-sequence)
  where suitable. Resolve broad comparisons with simple models, then check
  a controlling case against real sections. Watch changing normals, fixture
  freedom, force balance, mesh or step dependence, recovery and local
  singularities. For difficult sliding contact or large-strain materials
  consider [IPC](../../../physical_analysis/backends/polyfem.md) or FEBio
  only when their treatment addresses the specific missing physics.
  Confirm the actual runtime and benchmark the required behaviour.
- **Printed properties.** State orientation, walls, infill, support, load
  history and where you obtained the property. Solid isotropic stiffness
  may be a useful comparison. It cannot certify layer adhesion, creep or
  TPU hysteresis. Separate model sensitivity from numerical error and both
  from observed print behaviour.

## Refine, switch, combine or remain inconclusive

Vary consequential inputs together where coupled, including one plausible
bad combination. Change a dimension, force arm or contact direction and
try the same task again. An optimistic failure is reason to change the idea.
A result that flips with unmeasured friction is reason to reduce reliance on
friction, obtain a measurement or limit the claim.

After a failed solve [diagnose the record](../../../physical_analysis/README.md#locate-a-contact-quality-failure).
Fix units, unintended constraints, contact or resolution if the result could
still decide the design. Switch or simplify when the formulation is the
obstacle. Stop adapting when an adequate decision is already possible, or
when the limiting uncertainty requires another kind of evidence. No arbitrary
timeouts. Preserve failed attempts and unresolved quantities.

Do not let an agent-invented criterion become the customer's problem. The
[dental placement correction](../../../model/dental_travel_case/notes/grip_human.md#working-approach-correction)
needed a useful grip location. Replace a mismatched active question, keep
the user intent and make the practical choice under the stated assumptions.

## Improve recommendations from actual work

Keep parameters and acceptance limits with the product. Reuse an existing
[execution path](../../../execution/README.md#architecture-contract-version-1).
Change shared guidance or software when a concrete case demonstrates a
transferable improvement. Preserve the counterexample and its limits.
