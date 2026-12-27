# How will the object work?

Start at the action that could change the design. Sketch the contents,
the hand or other driver, the printed parts and what reacts the force.
Follow them from approach through use to release. Try stopping halfway,
pulling while still latched, taking the supporting hand away or allowing play
to take up in the other direction. A change to the shape or the interaction
can remove the need for the analysis below.

| What could change the decision? | First useful evidence |
| --- | --- |
| A part cannot enter, turn, escape or be serviced | Section or [assembly path](../assembly_geometry/README.md), including the controlling contact transitions and tool access |
| It could rock, twist, slide or slip out | Free-body calculation, [balance at several contacts](#contact-balance) if forces couple, [dynamics](#what-happens-when-you-let-go) if the motion itself matters |
| Users could stop halfway or struggle to release it | Trace clearance, stored energy and required effort along the travel in **both** directions. Include the load during release. [Worked questions](../.agents/skills/engineering-method-selection/SKILL.md) |
| Local flexibility could consume the clearance or change the load path | [Size the arm from the desired motion](#size-a-flexure-from-the-action) or use [spring estimates](screening.py). Test the controlling section. |
| The outcome changes with the actual grip, friction, print bias or feel | Find the crossover. Change the design for both sides, or [test the decisive interface](../.agents/skills/cadquery-3d-design/references/physical-experiments.md) |

## What this can establish

Use the structural layer for local deflection, force, stress and selected
contact problems. CadQuery supplies solids and named regions. Gmsh and
CalculiX handle meshing and solution. Numerical completion, numerical
quality, a provisional design screen and physical validation are separate.

| Need | Read |
| --- | --- |
| Install/check native tools | [Setup](#setup) |
| Formulate a known local question | [Use](#use), including force-loaded contact and retained question studies |
| Choose study resolution and tolerances | [Study sequence](#study-sequence) and [method selection](../.agents/skills/engineering-method-selection/SKILL.md) when representation is consequential |
| Interpret a native result | [Result contract](#result-contract) |
| Understand a failed solve/quality check | [Failure diagnosis](#locate-a-contact-quality-failure) before another solve |
| Preserve/reproduce evidence | [Retention](#retain-analysis-evidence) and [qualification/extension limits](#evidence-and-extension) |
| Manage resources/reuse | [Shared execution](#shared-execution-and-performance) |

## Contact balance

Use [statics.py](statics.py) when the assumed contacts have to support more
than a single resultant. No CAD or solver installation beyond the Python
project is needed. Here two stacked parts are pushed at their interface.
The example uses hypothetical loads and friction in a common mm and N frame.

```python
from physical_analysis.statics import PointContact, PointLoad, equilibrium

p = (0, 0, 10)
seat = PointContact('insert', p, (0, 0, 1), friction=.2, other='tray')
loads = [PointLoad('tray', (0, 0, 5), (0, 0, -10)),
         PointLoad('insert', p, (1, 0, -3))]
feet = [PointContact('tray', (x, y, 0), (0, 0, 1), friction=.3)
        for x in (-20, 20) for y in (-10, 10)]
answer = equilibrium(loads, [*feet, seat])
print(answer.status, answer.detail)
```

The floor could take the combined horizontal load. The insert can transmit
only 0.6 N of the required 1 N. Increasing tray weight won't fix that. Change
where the insert bears or the direction of the push. In a real assembly
derive the contact points and forces from each pose. A wall beyond a gap
doesn't support the insert until it moves. For a round contact, use the
[first point and normal from the CAD](../assembly_geometry/README.md#shape-a-grip-from-the-load).
The worked example chooses a taper from the load and finds where the
edge treatment takes the lift away.

- Use one world frame. Enter weight explicitly and choose the normal into
  the named body. Each closed point can push, with static Coulomb friction.
  An `other` body receives the opposite force. Omission means fixed ground.
  There is no contact torque. A `PointLoad` can include a free `couple_Nmm`.
- `possible` gives one set of `forces_N` on the named bodies in contact order,
  minimising total compression within inscribed friction polygons. Check the
  required squeeze. Rigid opposed jaws can admit arbitrary preload. Supply
  `normal_limit_N` per contact if bounded. The force split is nonunique.
  Possibility includes marginal balance and says nothing about reachability,
  elastic load sharing, stiffness, slip distance, impact or recovery.
- `impossible` requires a separating direction checked against the round
  cones. A missing support can cause it. Corners of a rectangle enclosing a
  flat contact patch give an optimistic screen for that patch at uniform
  friction, since any interior point force can be shared among the corners.
  Selected interior contacts alone cannot exclude all other distributions.
- `unresolved` includes numerical failure or a gap between the friction
  approximations. Try `sides=64` instead of 32 near a boundary. Check how
  load direction, contact set and friction uncertainty compare with that
  difference. No coefficient here is a printer or material calibration.

See the [slider that needed more inward pressure than its supports could balance](../model/dental_travel_case/notes/inset.md#can-the-hand-drive-the-bolt),
the [off-centre load example](../model/analysis_phone_stand/notes/v3_engineering.md#analysis-and-verification)
and [analytic controls](../tests/test_statics.py). For the underlying mechanics
see [Lynch and Park on friction](https://modernrobotics.northwestern.edu/nu-gm-book-resource/12-2-1-friction/)
and [Caron on contact wrenches](https://scaron.info/robotics/wrench-friction-cones.html).

### Design backwards from a press

[One piece on a table](../examples/press.py) can remember which side you
pressed. Fold a strip so that only one wing rests flat. As it rolls through
level, the centre of mass passes over the contact. Gravity then finishes
the move. No pin, spring or latch.

```sh
./evaluate_model.py examples/press.py --compare all --summary
```

In the [review](https://arthow4n.github.io/vibe-modelling-3d/reviews/press-581a3afee775.html),
try **Play** with **Tap 3 mm**, then **Press 3 mm**. The tap carries the
piece over centre. The slower press lets it fall back. **Press 8 mm**
works at that slower speed. Leave room for a deliberate press if a flick
would be a nuisance.

The design starts with two targets. Allow 5.5 mm to reach level under a
slow press and make one end at least 12 mm higher than the other. Offset
the raised face by the radius of the contact ball and solve for the fold
angle. Leave enough length for the ball to land on the flat. At the outer
test position this gives 11.9° per wing and 67 mm overall. Change `STROKE`
to 4 mm in a scratch copy. The shallower fold needs 83 mm to keep the cue.

The design calculation assumes pure rolling. In MuJoCo the part is free
in 3D. A force-limited guide drives only the orange tip. First contact comes
from the CAD. [Tests](../tests/test_press.py) compare desk and tip gaps
against the moving solid and halve the time step. A single convex hull
fills the dip and would push too early. Recheck the surfaces if moving
towards the bend or edge.

**Can you predict which way it will fall?** Once the tip separates,
compare kinetic energy to the rise needed to reach level. For free rolling
without slip or loss, at tilt q the speed needed towards level in rad/s is
`sqrt(2 g h (1 − cos q) / (J + R² + h² + 2 R h cos q))`.
Here g = 9810 mm/s². The uniform strip's centre of mass sits h ≈ 3.38 mm
above the centre of the R = 4 mm bottom arc when level. J ≈ 358 mm² is
the pitch inertia about the centre of mass divided by mass.

- At [120 ms in the tap](https://arthow4n.github.io/vibe-modelling-3d/reviews/press-581a3afee775.html#view=tap-13),
  q ≈ 6.21°. From 110 to 130 ms the strip turns
  towards level at about 1.64 rad/s. It needs only 0.97.
- At [330 ms in the slow press](https://arthow4n.github.io/vibe-modelling-3d/reviews/press-581a3afee775.html#view=slow-34),
  q ≈ 5.17°. The same estimate using the
  adjacent samples gives 0.22 rad/s. It needs 0.81. It turns back near 5°.

This checks the free motion using the simulated release. The example
assumes a 6 g strip, 5 g guide, friction 0.4 at the desk and 0.55 at the
tip, with no rolling resistance. At rest the centre of mass is only
0.70 mm inside the near support and 7.31 mm high. With enough friction
a desk tilt of just `atan(0.70 / 7.31)` ≈ 5.5° downhill towards the
raised end could upset it. Consider warp, infill and the surface. Hand
effort, impacts and print performance remain untested.

### What happens when you let go?

Run the [worked example](../examples/hinge_release.py) from the repository root.

```sh
./evaluate_model.py examples/hinge_release.py --inspect all --review --summary
```

In the review, move to **60 ms**, then switch between **Free hinge** and
**Fixed angle**. Watch the front of the base. Try changing the assumed
`DESK_FRICTION` from 0.65 to 0.08 in a scratch copy. Even with the free pin
the rear edge now slides about 1.5 mm by the time the lid lands. Track the
point that actually touches the table. The centre also moves during rocking.

Change the joint or remove the fixture before drawing conclusions about
motion from a static result. For example, take the
[empty case](../model/sunglasses_case/assembly_checks.py) **155° open**
(`configuration(m, angle=25)`). With uniform effective density the centre
of mass is 53.44 mm behind the base centre. The rear support ends at 40 mm.
Holding the hinge angle rigidly requires another support to keep the base flat.

Release a frictionless hinge instead. At rest the lid centre is 54.65 mm
behind the axis. The lid's moment of inertia per unit mass about that axis
is 4104 mm² from the CAD solid and the parallel axis theorem. With the base
flat, gravity initially accelerates the lid at 9810 × 54.65 / 4104 ≈ 131
rad/s². Its centre falls at about 73% of g. The pin now carries only about
27% of the lid weight vertically. The required desk reaction acts well
inside the base, about 12 mm behind centre at release.

For the rest of the fall, check ground friction and changing reactions.
In a planar MuJoCo comparison from rest with desk friction 0.65, the base
stayed down with the free pin. With the joint fixed its front lifted about
17 mm. Stop both at first lid contact. A separate pendulum calculation
about the pin or the rear edge agreed within 0.1 ms on contact times of
82 and 120 ms. These are two limiting models. Hinge resistance, contents,
play, hand support and impact could all matter in use. Neither trial
describes a fault reported on the print.

To adapt the method, keep only the relevant freedoms, including motion of
the support. Take mass distribution and contact locations from the same
configuration that you display. The example uses solid inertia, small round
desk contacts and a planar joint. The unused inertia entries are placeholders
for this plane only. For free 3D motion supply the full inertia. For a
specific torque or spring use plausible printed masses. Check the collision
approximation against the CAD where it governs. Here each displayed pose
checks the lowest points of both solids and the last pose is the last
simulation step before contact. The viewer replays these states.

### Size a flexure from the action

**Design for the movement at two places.** A finger closes a flexible arm
near a stop at P. Its end at L must cross a gap g and press an object with
force N. Where should the stop meet the arm? A stop that just lets the
end arrive gives zero grip in this model.

Try one half of a symmetric pinch. Start with a uniform, slender, clamped
strip. Measure distances from the clamp. `c(x,y)` is how far x moves for
a unit transverse force at y, in mm/N. It comes from integrating the two
unit bending moments over their shared length, divided by EI.

```python
E, b, t = 1500, 10, 1.6  # illustrative N/mm² and mm
L, P, g, N = 80, 40, 2, .4

def c(x, y):
    a, d = sorted((x, y))
    return 2 * a**2 * (3*d - a) / (E * b * t**3)

A, B, C = c(P, P), c(P, L), c(L, L)
push = (g + C*N) / B
travel = A*push - B*N
```

This gives 1.47 N at the finger and **1.97 mm of stop clearance** for
0.4 N at the end. Touch alone takes just 0.8 mm at the finger. Use the
travel to draw the stop. Draw the deflected centreline at engagement
with `c(x, P)*push - c(x, L)*N`. Does it hit anything else first?

Round the clearance to 2 mm. Try a 6 N press at H, either side of the
stop. Solve for the two reactions assuming both contacts stay closed.

```python
w, F = 2, 6
for H in (36, 40, 44):
    grip = (B*w - A*g + F*(A*c(L, H) - B*c(P, H))) / (A*C - B**2)
    stop = (F*c(P, H) - B*grip - w) / A
    print(H, grip, stop)
```

The end force goes from **0.20 to 0.41 to 0.72 N**. What if a raised
rib across the arm could keep the push within 1 mm of P? At H = 39 and
41 the same calculation gives **0.35 and 0.48 N**. Try the rib with a
soft finger. It might still spread the load or feel sharp.

**A harder squeeze can let go.** Try E = 1000, t = 1.52, g = 2.35,
w = 1.9 and H = 36. Recompute A, B and C. At F = 1 the end carries
0.15 N. At F = 6 the formula gives a negative grip. The object cannot
pull the arm. Set grip to zero and recalculate the stop reaction.
The tip now moves only `F*c(L, H) - stop*B` = 2.09 mm, short of the
gap. Check for open contacts, and check the angle of the working face
under load.

This is small-deflection bending with fixed contact locations, rigid
supports, positive gaps and concentrated forces. To vary the thickness,
integrate `(x-s)*(y-s)/(E*I(s))` from the clamp to the nearer station
in sections. For large rotations or moving contact use [the real sections
and supports](#use). Keep [lifting and slip](#contact-balance) separate.
See [Virgin's printed beams](https://par.nsf.gov/servlets/purl/10233565)
for how a return bend can even move opposite to the force. For more
complex motion see how to [design flexible links](https://crl.ethz.ch/papers/Flexible_link_mechanisms.pdf)
from several desired force and travel pairs.

## Setup

`uv sync --locked` installs the editable Python package and pinned Gmsh binding.
Install CalculiX and Gmsh's native library dependencies on the host, for example
on Ubuntu 24.04: `sudo apt install calculix-ccx libxft2 libglu1-mesa`.
`CALCULIX_COMMAND` can name an alternative executable (a path, not shell syntax).

In the original development environment there was no passwordless sudo. Ubuntu packages were
instead downloaded with `apt-get download` and extracted with `dpkg-deb -x`
under `~/.local/opt/physical-analysis`. The backend recognizes that prefix, or
`PHYSICAL_ANALYSIS_RUNTIME`, and adds its `usr/lib/x86_64-linux-gnu`, `blas` and
`lapack` subdirectories to the isolated worker's library path. No native binaries
are stored in Git. Required packages here were calculix-ccx, libspooles2.2t64,
libarpack2t64, liblapack3, libblas3, libgfortran5, libopenmpi3t64 and their Ubuntu
runtime dependencies, plus libxft2. A system installation is simpler elsewhere.

Run `uv run --locked python -m physical_analysis doctor` to check both tools;
run `uv run --locked pytest -q tests/test_physical_analysis.py` to qualify them.
Missing tools are failures, not silently skipped benchmarks.

An [optional external PolyFEM/IPC investigation](backends/polyfem.md) targets
finite-edge contact where geometric nonintersection affects the answer. It has
qualified simple contact/coupling cases but has not completed crest passage in
the local rounded-contact fixture. It remains isolated from ordinary engineering-question
selection; see the [checkpoint decision](experiments/ipc/README.md).

## Use

For a known fixture, choose `FlexureQuestion`, `StructuralQuestion`,
`ContactQuestion` or `SnapFitQuestion`. Supply geometry, named regions,
loads, material assumptions and any provisional limits. Use `AnalysisCase`
for unusual fixtures such as multiple drivers. [Choose a method](../.agents/skills/engineering-method-selection/SKILL.md)
from what matters to the [whole object](../.agents/skills/cadquery-3d-design/references/design-decisions.md#whole-object-form-and-handling).
[Show the decisive states](../cad_inspection/README.md#try-a-whole-action)
from the same geometry and calculations. If a solve or quality check fails,
[diagnose the record](#locate-a-contact-quality-failure) before trying again.

```python
import cadquery as cq
from physical_analysis import (FlexureQuestion, Support, Motion, Region,
                               PETG_SCREEN, BeamApproximation)

question = FlexureQuestion(
    name='tip_push', part=cq.Workplane('XY').box(40, 8, 2, centered=False),
    material=PETG_SCREEN, supports=(Support(Region.plane('x', 0)),),
    motion=Motion((None, None, 1), Region.plane('x', 40)),
    observations={'tip': Region.plane('x', 40)}, mesh_size_mm=1,
    beam=BeamApproximation(40, 8, 2, 'Straight uniform end-loaded leaf',
                           tip_displacement_mm=1, adequate_for_decision=True))
answer = question.run('notes/tip_push')
print(answer.metrics['question'])
```

The beam can answer on its own when marked adequate, slender, within the
small-deflection range and driven directly by the same force or peak travel.
Otherwise the question selects a numerical run. Use `numerical=True` for a
cross-check or `numerical=False` to refuse a solve. Analytical-only results
have `status='analytical_screen'` and `completed=False`. Geometry, load
distribution and supports still need engineering judgment. Use
`beam.screen(material)` alone for a separate idealization.

**Separate the drive from the output.** A soft arm might operate a long
pointer. How far does the **loaded shoulder** give under a push? How far
does the **pointer** move? Name the pointer in `observations`. For the
shoulder, use `answer.metrics['load_travel_mm']['0']` for the first
`SurfaceForce`. The keys follow load order, starting at zero. CalculiX
results include this signed travel at each saved step and the final one.
It projects the loaded surface's motion along the force, using the same
weights as the distributed load. In a [test](../tests/test_engineering_questions.py)
the pointer travels about three times as far. Substituting
`max_displacement_mm` would triple the apparent compliance.

The beam comparison uses that loaded travel for a single matching force,
or peak drive effort for a single imposed motion. Multiple inputs, contact
and older records missing the corresponding measurement give no automatic
ratio. Keep output location and direction explicit even in a section sketch.
In [Virgin's printed beams, Fig. 7 and Table VI](https://par.nsf.gov/servlets/purl/10233565),
moving the load back along a folded arm can make the bend go **up** as
the weight goes down.

`StructuralQuestion` accepts `supports`, total `SurfaceForce(region, force_N)`
loads, optional prescribed `motion` and named `observations`. Supports may leave
DOFs free through `None`. No service load is inferred. `acceptance` maps existing
metric paths to explicit upper limits, for example `{'max_displacement_mm': 2}`.
Material strain limits remain provisional screens, not calibrated printed limits.
Optional `mesh_min_size_mm` and `mesh_curvature_points` pass the existing case-level
curvature controls through `StructuralQuestion` and its subclasses; provide both
or neither. They refine curved regions without changing `mesh_size_mm` elsewhere.
The [smooth travel-case study](../model/dental_travel_case/notes/smooth_case/retention/decision.md)
uses them for small roof/rim rounds that made a uniform coarse quadratic mesh
struggle during high-order optimization. Mesh quality and response sensitivity
still need checking; local refinement is not physical calibration.


`SnapFitQuestion` takes the same `part`, `material`, `supports`, `observations`
and mesh controls, plus `contact_region`, a tuple of `MatingPart(name, shape,
motion, contact_region)`, explicit `penalty_N_mm3` and `penetration_limit_mm`.
Whole-part fully prescribed translations make the mating parts rigid drivers.
Surface-to-surface is the qualified normal default here; the low-level case's
historical node-contact default is unchanged. `Motion.round_trip(displacement)`
constructs forward/reverse travel in one solve. Piecewise `progress` remains
available for staged motions; rotations and automatic mechanism recognition are
outside this interface. All forces and signed motion histories stay available in
`AnalysisResult.history`, including reactions during stationary holding plateaus.

For passage, specify `contact_free_at` normalized-time checkpoints and
`displacement_limits_mm={observation: ((xmin,xmax),(ymin,ymax),(zmin,zmax))}`.
An optional `return_observation` requests return to the initial unloaded pose;
all moving drivers must return to their start; a stationary mating part already
satisfies that condition. This permits a press-and-return release question with
a fixed keeper and a moving finger proxy. The shared answer checks engagement,
penetration, all-frame force balance, checkpoints, displacement envelopes and
elastic return. Missing passage criteria, observations or failed native quality
cannot become a successful snap. Checkpoints use the nearest saved frame only
within `checkpoint_tolerance`; this is sampled evidence, not continuous collision
proof. Surrounding rigid-driver clearance uses the existing CAD preflight;
envelopes do not prove full deformed-flexure clearance against the enclosure.

For a one-way snap closing, the keeper may finish in its seated position while
the flexible catch returns to its initial unloaded shape. Set
`require_driver_return=False` with `return_observation` and an explicit final
`contact_free_at=(1,)` checkpoint to check that recovery without inventing an
unintended opening motion. The default still requires drivers to return to their
start. Both policies verify the observed leaf displacement; the alternate policy
also requires the sampled final contact-free condition. Neither establishes
printed recovery or permits a loaded final state to count as unloaded return.
Independent synthetic-history contract tests cover stationary mates and one-way
recovery, including rejected loaded/residual/missing-evidence states. They test
the answer policy, not native contact qualification or a product mechanism.

`metrics['question']` distinguishes `solver_completed` (a full extracted history),
`operation_completed` (native accepted completion), `numerical_evidence_adequate`
(the requested checks), `design_screen_passes` (only the supplied provisional
limits), and `physical_limits.physically_validated` (never inferred). A completed
history rejected for penetration may have `solver_completed=True` while the
others remain false/unknown. Peak locations are undeformed element centroids of
the peak integration points; missing historical stress locations stay unknown.
Elastic numerical return does **not** establish printed recovery. The layer
does not infer calibration, friction, fatigue, plasticity or creep.

Associate `ManufacturingAssumption(description, gcode, sections,
maximum_uncovered_mm=...)` when solidity
matters. Explicit registered sections `(x_mm, z_mm, (y0,y1))` use actual Orca
paths through the existing coverage helper. An uncovered section rejects the
solid-section provisional screen. Section acceptance requires an explicit uncovered
width limit, recorded beside the result. Description-only records leave path coverage
unknown. Neither mode turns walls/infill/orientation into material properties.

### Force-loaded contact questions

`ContactQuestion` extends `StructuralQuestion` with explicit `contact_region`,
`mating_parts`, `penalty_N_mm3`, `penetration_limit_mm` and `discretization`.
It accepts ordinary surface `forces` and/or `motion` on the deformable part,
as well as prescribed translations of rigid mates. Each mate must be one
connected solid. The solver and rigid motion check use the whole selection.
A compound around one solid works. A stack of parts or extra faces needs
an explicit selection. Give interacting parts their own bodies and contacts.
Rigid mates specify all three translations. Stationary mates use
`Motion((0,0,0), name='unique_support_name')`.
For a deformable mate, omit `motion` and supply explicit `supports`, optional
`forces` and an explicit `material`, even when it matches the question's material.
For example, `MatingPart('housing', housing, contact_region=roof,
supports=(Support(foundation),), material=housing_material)` permits the printed housing to share deformation
and load. Mixing rigid motion with those elastic-fixture fields is rejected.
Every elastic body's finite strain and supplied material limit enter the answer;
missing mate strain cannot qualify a result. Constraints use a mate-name prefix,
so constraint identifiers must still satisfy the existing case naming rules.
No freely rotating joints, friction, thread preload or contact-free body dynamics
are introduced. Analytical-only execution is rejected.

Multiple mates use one combined master surface by default, avoiding overlapping
slave definitions while preserving separate mate motions/reactions.
`combine_mating_surfaces=False` retains separate pairs when explicitly needed.
`SnapFitQuestion` defaults to separate pairs to preserve historical input
identities; new multi-obstacle fixtures can explicitly select the combined route.
Native two-stop qualification covers force transfer across independently fixed
mates. The phone fixture exposed the need for this existing backend facility;
the earlier overlapping-pair solve timed out and remains unqualified.

The answer requires native completion, equilibrium, finite strain, finite bounded
penetration and observed contact matching `contact_expected` (default `True`).
Use `contact_expected=False` only for an explicitly supported open-gap question.
Missing contact fields and failed solves leave the design screen unqualified.
`SnapFitQuestion` shares this construction but additionally requires engagement,
passage checkpoints, displacement envelopes and any requested elastic return.
It still rejects direct deformable-part loads; its drivers define the operation.
Snap passage currently requires rigid mate translations. Existing rigid-mate
signatures and retained case identities are preserved. Studies skip elastic
mates when reporting prescribed travel and include the main part's own motion.

The [compact fully printed phone stand](../model/analysis_phone_stand/analyze_v3.py)
uses deformable contact to distinguish nose bending from housing compliance
under its 30 N local lock-load screen. The initial nose failed the provisional
strain limit while the housing passed, directing reinforcement to the nose.
An independent pair of equal cantilevers qualifies shared deformation: a 0.1 N
load and 0.2 mm gap produce about 0.267 mm loaded-beam displacement, with finite
mate strain, equilibrium, bounded penetration and retained-identity checks.
This extends fixture construction above the existing multipart backend; it does
not qualify printed properties or an unrestricted moving assembly.

The [raised phone-stand consumer](../model/analysis_phone_stand/analyze_v2.py)
applies a 5 N lifting force to its flexible keeper against two stationary guide
cages. This resolves the previous force-plus-contact question-layer gap without
duplicating case/solver plumbing. A native clamped-beam benchmark under 0.1 N
qualifies gap closure and load transfer: the free 0.333 mm response is limited by
a stop at 0.2 mm, with equilibrium, penetration and retained-identity checks.
This qualifies the wrapper's existing frictionless backend route, not printed
PETG or a general bolted-joint model. `QuestionStudy` and `read_evidence` apply
unchanged, including explicit unsupported/failure outcomes.

### Standard question studies and retained evidence

For an explicitly constructed snap question:

```python
from physical_analysis import QuestionStudy
study = QuestionStudy(snap_question, decision='Force precision for prototype selection',
    metrics=('question.peak_actuation_force_N', 'question.peak_strain'),
    relative_tolerance=.10, motion_levels=2, mesh_levels=1, contact_levels=1)
answer = study.run('notes/study')
```

Select only axes that can affect the decision (all default to zero). The bounded
plan halves the motion increment, reduces mesh size by 0.7 or doubles contact
penalty, one factor at a time. Mesh/contact factors and absolute metric tolerances
are explicit overrides. Requested travel per increment is reported in mm from
each progress segment; actual adaptive increments may be smaller. A baseline
without adequate numerical quality stops without refinements. A completed design
screen failure can still be refined to resolve uncertainty near a limit; when
the failure already settles the design decision, revise the product instead of
requesting that refinement. Each level compares decision quantities with
the preceding level, stopping that axis when its quantities meet the tolerance.
The answer reports `stable`, `unstable`, `unresolved` or `not_run` and the stopping
reason; stability is a bounded comparison, not proof of asymptotic convergence.
The saved study records its relative and absolute metric tolerances alongside
the comparisons, so the numerical stopping rule remains explicit in evidence.
Both `QuestionStudy` and `compare_results` require `relative_tolerance`; omission
cannot choose an acceptance rule. Existing callers retain their previous limits
explicitly rather than retuning the numerical question.
`baseline_quality_adequate` preserves the operation checks; requested unstable or
unresolved studies make overall `numerical_evidence_adequate=False` without
erasing independently established passage or changing native completion/status.
Failed refinements and missing quantities remain unresolved. Force precision
and provisional strain acceptance are separate; convergence does not calibrate
material properties. Crossing a supplied acceptance limit prevents a stable
classification even if the relative change is small or another failed criterion
keeps the overall answer at FAIL. Individual main/mating-part strain screens and
explicit acceptance screens enter this comparison. Backend/tool identity
changes make a comparison descriptive; later matching levels can still establish
their own comparison. The caller chooses tolerances against the stated action.

Before refinement, every selected baseline metric must be a finite number;
missing paths, booleans and nonnumeric values leave the requested sensitivities
unresolved without launching further solves. The study records their paths in
`unavailable_metrics`. A missing refined quantity likewise stops that axis before
its next level. Native completion and baseline quality remain separately visible.
This avoids spending another solve on a comparison the baseline cannot support.
Absolute tolerance keys must name selected metrics, and refinement factors must
be finite; configuration errors fail before obtaining any runs.

Pass `evidence={'baseline': existing_run, 'increment_sensitivity_1': refined_run,
...}` to reuse checked runs; a missing entry requires a new output directory.
Unknown evidence labels, including labels for unrequested levels, fail before
any evidence reads or solves. Later levels remain optional when an earlier
comparison already settles the axis; their evidence is not read speculatively.
`question.read_evidence(path)` compares current geometry hashes, material,
supports, selections, motion, contacts, observations and numerical settings to
the saved case, and checks case/input hashes against result provenance. Changing
intent fails explicitly. Case names and timeouts are not physical inputs.
Historical backend versions/implementation identities are preserved and exposed;
interpreting historical evidence does not qualify today's backend. No saved solve
is rerun merely to add interpretation. Native result status is never promoted.
Legacy cases that omit optional curvature controls compare as unset (`None`),
matching their original meshing behavior. Explicit refinement values still enter
the identity; archives and their hashes are not rewritten for compatibility.

The [swatch-box K consumer](../model/filament_swatch_box_study/analyze_cap_k.py)
uses this route for its saved 0.8/0.65 mm meshes:

```bash
./execute.py model/filament_swatch_box_study/analyze_cap_k.py --review-evidence
```

It supplies every planned evidence entry and no run directory, so missing or
mismatched evidence fails instead of launching a solve. The native
[`AnalysisResult` report](../model/filament_swatch_box_study/notes/cap_k_physics.json)
replaces its manually assembled comparison: input identity, tool identity,
force/strain sensitivity and acceptance changes use the existing shared study
contract. Geometry, the current rear-space limit and the provisional material
assumptions remain in the consumer. Both selected quantities meet its 10%
comparison threshold; increment/contact sensitivity and printed behavior remain
unestablished. Relative change uses the refined value as denominator. This
consumer also exposed missing threshold metadata: studies now retain the chosen
relative/absolute tolerances, without changing comparison or solver behavior.

The [local rounded-contact fixture](experiments/ipc/fixtures/rounded_snap/README.md),
[phone stand](../model/analysis_phone_stand/analyze.py) and
[book plate](../model/book_reading_plate/analyze.py) exercise evidence binding,
positive/negative answers and native cross-checks in
`uv run --locked pytest -q tests/test_engineering_questions.py tests/test_question_studies.py`.
The separate study tests use synthetic responses to check early stopping,
configuration rejection and retained-result reporting without native solves;
they qualify orchestration rather than mechanical behavior.
The fixture is synthetic numerical geometry derived from a physically rejected
storage product, not a product precedent. Local CalculiX passage/return is retained;
force remains increment-sensitive. The book's plain-back calculation agrees with
structural analysis, while its monolithic L face-load fixture exposes section
distortion absent from the beam assumption. Existing joint equations remain the
cheaper primary screen. No numerical pass validates whole-product architecture.

### Lower-level experiments

```python
import cadquery as cq
from physical_analysis import AnalysisCase, Region, PETG_SCREEN

beam = cq.Workplane('XY').box(40, 8, 2, centered=False)
case = AnalysisCase('tip_load', nonlinear=True)
case.add_part('arm', beam, material=PETG_SCREEN, mesh_size_mm=1)
case.fix('arm', Region.plane('x', 0))
case.apply_force('arm', Region.plane('x', 40), force_N=(0, 0, -0.1))
answer = case.run('notes/tip_load_run_01').require_completed()
print(answer.metrics)
```

For curved solids with small fillets, an explicitly uniform coarse C3D10 mesh can
produce inverted curved elements or an expensive high-order optimization patch.
`add_part(..., mesh_size_mm=3, mesh_min_size_mm=.5, mesh_curvature_points=8)`
opts into Gmsh curvature sizing: maximum size 3 mm, minimum .5 mm, and a
request for 8 elements per full curvature circle (clipped by the size bounds). Supply both optional controls together;
leaving both absent preserves the constant-size route. These are meshing inputs,
not qualification thresholds. Check positive Jacobians, then qualify the relevant
response against finer curvature/size settings. Settings enter native requests
and mesh reuse identities for CalculiX, FEBio and the experimental IPC adapter.
An IPC obstacle-size override must remain at least the part minimum size.
The quadratic native mesher writes sibling `part_N.mesh.log` files during work;
backend evidence retention compresses these progress and optimizer diagnostics.

All coordinates are assembly coordinates, in mm. Forces are N, stress and
modulus are MPa. `Region()` means the entire part; `Region(lower, upper)` is a
box. Plane regions select a coordinate plane. Constraints select nodes; surface
loads/contact select **complete exterior quadratic triangle faces** inside the
region. Empty selections fail. Partition a CAD face when a small load patch
needs exact boundaries; a box cutting through triangles approximates that patch.
Total force is integrated over the selected surface, not multiplied by node count.

The optional [assembly geometry API](../assembly_geometry/README.md#existing-consumers-and-integration)
provides authoritative positioned Shapes through `configuration.shape(name)`.
Pass these directly to existing questions or `AnalysisCase.add_part`; regions
use that same assembly frame. Native CAD constraints do not imply physical
supports, loads or contact pairs. `QuestionStudy` remains the numerical-study
interface; ordinary Python geometry studies can reuse the same configurations
and geometric requirements before any solve.

`fix(part, region)` fixes all three displacement components.
`constrain(..., displacement_mm=(0, None, None))` fixes only x.
`prescribe_motion(..., displacement_mm=(None, None, 1))` ramps z to 1 mm while
leaving x/y free. It translates a selected region, not a hinge rotation.
A fully prescribed part behaves as a moving obstacle; otherwise an explicit
material and sufficient supports are required. Do not overconstrain a flexure's
free face unless that is the actual loading fixture.

```python
case.contact('spring', Region.plane('z', 2),
             'obstacle', Region.plane('z', 2.1), penalty_N_mm3=60000,
             penetration_limit_mm=.05)
```

Contact uses frictionless penalty contact. The default
`discretization="node_to_surface"` preserves existing cases; the optional
`discretization="surface_to_surface"` integrates over contacting faces and is
qualified by the compression benchmark and local rounded-contact studies.
The [CalculiX 2.21 manual](https://www.dhondt.de/ccx_2.21.pdf) cautions against
node-to-face contact with quadratic elements. Surface-to-surface contact enabled
the historical local rounded-cam pass-over studies after node-contact timeouts;
geometry also changed, so this is not an isolated formulation comparison.
Both choices require an explicit penalty stiffness.
`master` may instead be a nonempty tuple of `case.select(part, region)` values.
This makes one surface from multiple independently moving obstacles; it does
not join their mechanics. Duplicate selected faces fail. For example, the same
latch can touch a cap and a press actuator through one contact interface.
CalculiX requires one contact discretization throughout the deck.
In CalculiX 2.21, node-to-surface normally updates the pairing during Newton
iterations, freezing it from iteration nine to improve convergence;
surface-to-surface updates it once at the start of each increment and keeps it
fixed during that increment ([manual, §7.22 and §10.4](https://www.dhondt.de/ccx_2.21.pdf)).
Surface-to-surface can accumulate large total travel, but each increment must
resolve changes at edges and curved leads. It is not the same per-iteration
finite-sliding algorithm. Earlier result assumption strings calling every
formulation finite sliding are inaccurate descriptions, not evidence of that
capability. Keep those historical results and reassess consequential motion
resolution instead of silently relabelling their predictions.
Check engagement, penetration, force balance, mesh sensitivity and penalty
sensitivity before using its numbers. No geometry is silently adjusted to close
gaps. Loads retain one proportional static ramp. A translation can follow a
piecewise-linear progress curve in the same solve.

```python
case.prescribe_motion('obstacle', displacement_mm=(-8, 0, 0), name='drive',
                      progress=((0, 0), (.5, 1), (1, 0)))
```

Each pair gives normalized progress and a multiplier of the translation.
Times increase from `(0, 0)` through time 1. This drives 8 mm and returns
while retaining deformation and contact history. These are quasi-static
positions. They say nothing about elapsed seconds, impact or fatigue.

**Make the important positions explicit.** An entire press and release
between 0.4 and 0.5 can disappear even in a converged solve. Include a point
at a required travel or contact transition, even on a straight ramp. New
adaptive solves land on the combined times of all motion curves. CalculiX
ends a step at each turn, with all loads and motions on the same total
time scale. FEBio uses mandatory time points. Leave at least `1e-6` between
distinct times. Both check recorded times and prescribed node displacements.
For older runs check `question.missing_motion_knots`. Re-extracting saved
fields can expose a missed stroke. It cannot supply the missing evidence.

Still check contact passage and increment sensitivity **between** those
positions. The signed force uses the incoming direction at a turn. During
a pause look at the reaction vectors for holding force. Arbitrary load steps,
rotations, friction, rigid-body joints, contact activation changes and
self-contact remain outside these structural adapters.

### Optional lower-memory CalculiX linear solve

`CalculixBackend(linear_solver='iterative_scaling')` requests native
`*STATIC,SOLVER=ITERATIVE SCALING`; `linear_solver='iterative_cholesky'` instead
requests incomplete Cholesky preconditioning. The default route remains unchanged.
This changes the linear algebra, retaining the case's mesh, deformation and
contact formulation. It is useful to investigate a demonstrated direct-solver
memory failure, rather than removing deformable parts or contact to reduce cost.
[CalculiX 2.21 source](https://www.dhondt.de/ccx_2.21.src.tar.bz2),
`nonlingeo.c` and `predgmres_struct.f`, supplies diagonal-preconditioned GMRES
for asymmetric matrices; iterative Cholesky instead falls back to scaling there.
Symmetric matrices use native preconditioned CG. The requested choice and any
logged Cholesky-to-scaling fallback remain visible in provenance. The native implementation fixes
its linear tolerances; the wrapper does not retune them. Nonlinear completion,
force balance, contact penetration and comparison evidence remain necessary.

The [small native contact comparison](../model/dental_travel_case/notes/retention/solver_qualification/README.md)
qualifies this option against the direct route on one frictionless compression
fixture and an open-gap regression. It does not establish convergence, memory
fit or contact adequacy for a full product. Mesh reuse permits a comparison on
identical nodes/elements; solver choice is retained in the new request and input.

## Plan a contact study

### Study sequence

Before an investigation, state the practical decision in plain language.
What result would distinguish the explanations, what would it change, and
when can you stop? Use the existing object record. A controlled comparison
can reuse the same question. Automated checks need no repeated write-up.

- **Choose evidence.** Try a [simple calculation](#size-a-flexure-from-the-action)
  including guide and fit extremes. Set tolerances from the decision.
  Passage, recovery, strain and force can need different resolutions.
  Tool qualification, failure diagnosis and product acceptance answer
  different questions. An opening-only fixture assumes an assembled state
  and says little about getting there.
- **Qualify a new formulation.** Try an open gap, contact onset,
  compression and release first. Check signs, balance, output availability
  and strain measure. Mortar and FEBio exposed differences in field
  location, force convention and averaging. Missing penetration data must
  stay unknown.
- **Inspect the path.** For a new operation try a representative motion
  through return. Follow reactions, strain locations and penetration.
  Look at decisive accepted frames as soon as available. In a finite-edge
  study a vertex crossed a planar native master triangle between integration
  points despite a small reported gap. The diagnostic can retain such a
  witness. It can't bound all intersections or identify the solver's
  matched projection.
- **Resolve the limiting event.** A narrow force peak can disappear at
  coarse increments on every mesh. Check travel resolution before refining
  mesh or penalty. Vary one factor at a time where practical. Revisit
  coupled effects when the contact sequence changes.
- **Stop on the decision.** A single obstructed frame can rule out a route.
  Save the witness and reason. Distinguish deliberate stopping from solver
  failure. Continue only if a remaining result could change the decision
  or resolve a named diagnostic question. A small absolute change may be
  tolerable even when a percentage criterion fails. Report the failure
  and range. Justify and recheck any change of criterion. Keep numerical
  quality, provisional design targets, material uncertainty and measured
  physical limits separate.

For a fixed mesh use `case.run(new_directory, mesh_from=existing_run)`.
This solves again on the saved nodes and elements. Source deck and case
hashes must match their provenance. Ordered part names, fixture BREP
hashes and mesh settings must match the new case. The evidence helper
keeps the original mesh input and case. Material, constraints, contact
and increments are compiled afresh. Remeshing in the finite-edge study
changed node positions even with unchanged geometry, settings, mesher
version and adapter. Compare mesh refinements separately.

`studies.compare_results` compares completed results without another solve.
Run applicable established benchmarks automatically. A fixture result
alone cannot establish whole-assembly compliance or clearance.

### Experimental alternative for finite-edge contact

A historical finite-edge release investigation exposed a need for updating
contact projections during iteration and controlling overlap through augmentation. The optional
`physical_analysis.backends.febio.FebioBackend` uses FEBio's frictionless
`sliding-elastic` formulation. It accepts the existing case intent, with
`surface_to_surface` contact and prescribed nonlinear translations. Force
loading, rotations, dynamics and other material laws are not supported by this
narrow adapter; the default backend remains CalculiX.

```python
from physical_analysis.backends.febio import FebioBackend
result = case.run(directory, backend=FebioBackend(), mesh_from=previous_run)
```

The numerical penalty remains explicit. Augmented Lagrangian enforcement is
enabled by default; its native gap criterion is one tenth of the case's stated
penetration limit. Projections update without an iteration limit, node
relocation and friction are disabled, and the nonsymmetric tangent is used.
`two_pass=True` checks projections in both directions and checks native maximum
overlap on **both** surfaces; reported contact area remains the primary area's
sum. These choices are numerical strategies, not fabricated material properties.
See the [official formulation documentation](https://febiosoftware.github.io/febio-feature-manual/features/solid_surfaceinteraction_sliding-elastic/).

For a demonstrated direct-factorization memory limit, `FebioBackend` also
accepts a typed `FgmresILUT` configuration. All six numerical controls are
required: maximum and restart iterations, relative and absolute linear tolerances,
ILUT maximum fill and drop tolerance. They are retained in the request/native
provenance. A failed linear solve can trigger a smaller step. Read the
warnings and retry count alongside the final status, contact path and
resolution. On the two-block qualification, 4.13.0.32f11dd16 recovered after
262 retries under the old negative control. The unmodified native solver's
failure test now deliberately requests sub-precision residuals. The positive
comparisons and the archived plugin test keep their original settings.
Explicit restart bounds the Krylov workspace independently of total iterations.

The historical 4.13.0.3ef378562 build rejects MKL's corrected nondefault-restart parameters
before iterating. The narrowly pinned [native correction and build recipe](experiments/febio_fgmres/README.md)
uses FEBio's official plugin API and leaves the original runtime unchanged. Its
same-mesh contact/open-gap/failure controls qualify the correction, not full-case
convergence or retention. Plugin, build and runtime hashes are checked and retained;
replay requires the recorded plugin import. Other builds need a reviewed source/ABI
association. Do not relax linear tolerances or remove deformable parts to fit memory.

Zero supports use zero-valued prescribed displacements because FEBio's fixed
DOFs do not retain the needed reaction fields. Native nodal forces are negated
to match the shared external-actuation-force convention. An explicit 1e-12
native squared-residual floor avoids chasing roundoff during an unloaded
approach; independent force-balance and native-field checks remain in force.
`force_residual_tolerance_N` explicitly sets that absolute free-DOF residual
norm (default 1e-6 N); FEBio's native `min_residual` receives its square.
If tiny adaptive increments make the relative displacement criterion chase
irrelevant corrections, choose a residual accuracy against the engineering
decision, then check sensitivity. This may resolve convergence effort; it
cannot repair missed contact, pass geometric witnesses, or calibrate material.
Benchmarks cover open-gap onset, compression/unloading, bending driven by
contact, independent obstacle motion, peak-strain recovery and rejection of
excessive overlap. They do not qualify a new finite-edge operating sequence.

Install the [official standalone FEBio Linux archive](https://repo.febio.org/download/)
outside the repository and set `FEBIO_RUNTIME` to its `FEBio4` directory or
`FEBIO_COMMAND` to its executable. The investigation used 4.13.0.3ef378562;
record the downloaded archive hash and actual version. Native executable and
core/mechanics/numerics library hashes are recorded in results. No Python
dependency or new environment manager is needed. The `.inp` retained with a
FEBio case is the shared mesh deck; `.feb` is its actual native solve input.

Run `uv run --locked pytest -q -rs tests/test_febio*.py` to see which native
tests ran. The ordinary cloud setup omits this external runtime and the
[build-specific restart plugin](experiments/febio_fgmres/README.md).
Absent optional tools cause explicit skips. Set `FEBIO_RUNTIME` and, for the
corrected solver only, `FEBIO_RESTART_PLUGIN` to require them. An explicit
broken configuration fails. The parallel comparison needs at least two
admitted CPUs. A skipped test supplies no qualification.

For long contact runs, `python -m physical_analysis.progress RUN` reads compact
native accepted-increment records and converts recent progress to actual
prescribed driver travel. It does not forecast convergence or assert contact
quality. Run metadata is saved before the native solve so timeout/interruption
can retain mesh and implementation identity; no successful metrics are inferred.

CalculiX `discretization="mortar"` is an **unqualified experimental probe**:
its contact output is in FRD, outside the text extractor's supported contract.
It returns `unsupported_output`, with no successful contact metrics. The known
open-gap probe also exposed premature contact in that tested configuration.
It is not promoted as a solution, and this does not prove all Mortar setups
incapable. The [native manual](https://www.dhondt.de/ccx_2.21.pdf) also prohibits
repeated surfaces across Mortar pairs; a union of selected obstacles expresses
the cap/actuator interface without that duplicate definition.

## Result contract

`completed` means the solver finished the entire normalized load interval,
required nodal/integration-point fields exist, contact displacement/pressure rows
have matching counts and identifiers when contact is requested, and force imbalance at every saved
increment is below 1% (normalized by the larger of applied force, summed reaction magnitudes
and 1 N). It does **not** mean the design is adequate. `status`, `errors` and
`warnings` distinguish failures, timeouts and completed solves with notices.
`require_completed()` raises on incomplete analyses. Partial solves never return
successful metrics. Peak forces are reaction-vector magnitudes per constraint
region, including only its prescribed DOFs; history retains signed components
and per-frame force imbalance.
Overlapping constraint regions may report the same reaction in both regions;
force balance deduplicates constrained node/DOF pairs.

The parser accepts CalculiX's fixed-width numbers with omitted `E` markers in
three-digit exponents, preserving tiny elastic-return fields. If extraction
fails after a completed solve, the private worker's `--postprocess-only` recovery
can reuse its saved mesh and fields in the configured native environment. It
requires a byte-identical regenerated input, checks the saved solver completion
log and reruns field/quality checks; it neither remeshes nor launches a solver.
Recovery records its provenance and leaves the original input/log intact.
Keep the original artifacts; this is not an importer for arbitrary solver decks.

Use the shared wrapper for either backend:

```sh
uv run --locked python -m physical_analysis.recovery /tmp/existing_run
```

`recover_run(directory)` verifies original input/case identity, uses the same
process-group cleanup as a solve, regenerates byte-identical native input, and
rechecks existing fields. It launches no native solver and preserves the original
result when recovery fails. A successful extraction repair records a separate
recovery log; failed quality screens remain failures. Large raw fields must still
be present locally.

Strain is the maximum absolute principal mechanical strain at integration
points across saved increments, with the part, element and integration point.
It is neither engineering shear strain nor a promise of elastic recovery.
The named material strain limit is an explicit screening assumption. Sharp
fixed edges can create mesh-sensitive singularities. Inspect/converge the
quantity relevant to the design rather than treating a peak as a universal
failure criterion. Displacement includes prescribed rigid travel.

The optional FEBio route reports **Green–Lagrange strain**, recovered
from nodal kinematics at the explicitly selected tet10 G8 points. The recovered
principal-strain means must agree with FEBio's native element logs within
1e-6 absolute strain. Element means alone cannot establish peak strain. Read
each result's material law and strain assumptions when transferring a screen
or comparing backends. CalculiX's nonlinear elastic E output is also Lagrangian
strain; with no thermal loading it is the same strain measure. The selected
elastic laws share the St Venant–Kirchhoff intent, while volume quadrature and
contact algorithms differ ([CalculiX 2.21, §§6.8.1 and 7.36](https://www.dhondt.de/ccx_2.21.pdf)).

`observe(part, region, name='tooth')` adds signed displacement minima, maxima
and means for a feature. History includes these observations and the signed
reaction projected along each prescribed translation and its current progress
direction. `peak_motion_force_N`
is the corresponding actuation-force magnitude; it excludes orthogonal holding
reactions. `check_strain_limits()` returns per-part conditional screening results.
At a stationary plateau in a progress curve, the motion-direction force is zero
because there is no current travel. A press-and-hold release still needs holding
effort: read the relevant axis of its recorded `reactions_N` across that plateau,
not only `peak_motion_force_N`. All reaction components remain available.

Choose driver contact faces for the intended load transfer. For a normal press
actuator, including its side faces can add unintended vertical restraint;
an engineering block is not a model of skin or grip. Conversely, include real
cap edges that cross the snap during motion. Keep these fixture choices and
their omitted physical behavior with the object.

Prescribing one displacement component over a finite pad can still suppress its
rotation: identical normal travel across the pad is a flat-press fixture, even
when both tangential components are free. The [dental M2B study](../model/dental_travel_case/notes/m2.md)
found materially different leaf motion and local strain from uniform pad traction.
Use surface force or appropriate unilateral contact for a conforming press;
retain a rigid flat-press case only for that declared support hypothesis. Neither
calibrates skin, human effort or comfort. For a round trip, final displacement
summaries can be zero while history contains substantial peak motion and strain;
inspect the loaded frame rather than interpreting the final summary as a peak.

Contact penetration above the explicit, required `penetration_limit_mm`
rejects the result with `status='quality_failed'`, retaining diagnostic metrics.
Choose a tighter limit when fit requires it. Unknown solver parameters fail
instead of being accepted as warnings. Other warning messages include context.

Each new run directory owns `case.json`, geometry BREP snapshots, solver input,
raw `.dat` results, logs, increment status and `result.json`. Existing directories
are never overwritten. Hashes, mesh sizes, tool versions and boundary selections
are retained. `AnalysisCase` and engineering questions default to
`timeout_seconds=None`: worker initialization, meshing, solving and extraction
have no automatic wall-clock limit. Recovery and contact diagnostics are also
uncapped. An explicit user-requested limit can use a positive `timeout_seconds`;
if it expires, the worker and solver process group are stopped together.
Gmsh's global state is
isolated per run, so independent callers can run concurrently.
Timed-out native runs retain the sampled resource summary in
`provenance.execution_resources` when available. This is partial CPU/RSS and
elapsed-time evidence, never completion or convergence evidence. A surrounding
command can expire first and terminate the caller before it writes a native
result; inspect its separate execution record and partial logs in that case.
Caller interruption also stops that isolated process group, records an
`interrupted` result, and re-raises `KeyboardInterrupt`. Retain it as incomplete
evidence if useful; cancelling a superseded design must not leave its solver
running in the background.

The worker streams full result fields one increment at a time, retaining a
compact history. This bounds full-field memory independently of increment count;
the compatibility `parse_dat` helper still collects frames when called directly.
A historical large contact study exposed a silent worker failure after a completed
solve with nearly 1 GB of text fields. A worker failure now reports its exit code even when
its log is empty. Recovery can re-extract the saved solve; it must still satisfy
the input-identity and completion checks above, and does not repair contact quality.

Before meshing, moving pairs of fully prescribed whole-part translations receive
a sampled CAD clearance screen. Their relative progress knots are subdivided
to at most 0.25 mm relative travel per interval. An overlap above 1e-7 mm³ returns
`invalid_rigid_motion` without launching the solver; the case, fixtures and
`rigid_driver_clearance.json` remain available. This catches collisions between
rigid drivers that would otherwise be ignored when contact is defined only to
the flexible part. No sampled overlap is not continuous-path proof. Partial
region constraints, deformable parts and static relative pairs are excluded;
contact/deformation still needs its own analysis. For example, a press actuator
must withdraw before another rigid driver passes it; generic tests cover this
preflight independently of the retired source products.

The default PETG material is an explicitly assumed homogeneous solid, **not a
model of two walls and 7% infill**. Use geometry that represents the load-bearing
section, a documented conservative effective material, or an appropriate solid
print. Calibrate against physical tests before claiming real force or strength.

## Locate a contact-quality failure

First distinguish invalid fixtures/generated input, native convergence failure,
completed solves rejected by quality checks, and provisional material/design
screens. None alone proves the product impossible or the backend incapable.
Localize the failure in saved logs, histories and fields and verify the actual
formulation's documented behavior before changing geometry, numerical settings
or backend. Qualify a new backend through the [study sequence](#study-sequence).
A deliberate investigation stop is distinct from native convergence failure.

Before launching another solve, use the saved result, input and raw fields:

```sh
uv run --locked python -m physical_analysis.diagnostics /tmp/box_run model/box/notes/contact_locations.json --rigid-parts lid_catch release_pad
```

`physical_analysis.diagnostics.contact_frames(run, fractions=None,
rigid_parts=())` defaults to the saved frame with greatest reported penetration.
Pass `--fractions .29 .75` or an explicit Python sequence for other saved frames.
The isolated adapter reads the original C3D10 mesh, pairs CDIS/CSTR rows in output
order, groups repeated element/face identifiers without mistaking them for unique
integration points, and returns pressures, gaps and ten deformed quadratic-face
samples. Optional named rigid parts use their saved BREP and actual recorded
uniform translation to report signed sample distances: positive outside,
negative inside. Input/case identity is checked against result provenance;
changed fixture snapshots, missing frames or deforming comparison parts fail.

Native contact gaps and sampled CAD distances answer different questions.
Matched master faces and actual contact quadrature coordinates are not present
in these fields; face samples do not prove absence of intersection. A discrepancy
helps locate a suspect projection, edge transition or mesh approximation. It
does not erase a failed quality screen or prove a solver defect. Keep the report
with the model, including its limits. The helper is read-only and needs raw DAT
fields still present in the original run; compact archives omit those fields.

For FEBio, the same helper samples **every selected slave face**, including
faces with no detected projection. It records native maximum gap separately
and retains the worst sampled face for each rigid CAD driver. Native FEBio gap
is positive for overlap, unlike this CalculiX version's negative CDIS sign.
Requested converged frames from an incomplete native run can be inspected
without turning them into a completed operation. FEBio requires its original
nodal/contact logs; compact archives retain replay inputs and summaries instead.
An explicit accepted fraction can also be inspected before a final result file
exists, using the frozen `run_metadata.json` identity. Missing/incomplete frames
still fail, and the report remains `no_final_result`; no completion is inferred.
For a worst sampled point on an exactly planar native master triangle, the
helper also records its projection, triangle and signed plane distance. This
can distinguish a real overlap witness from curved-master tessellation error;
it is not a native matched contact point or an intersection bound. In a historical
finite-edge release (product scene archived in Git through `d37763c`), a native gap
below 0.001 mm coexisted with a 0.039 mm planar vertex overlap. A small native
maximum gap alone therefore cannot establish passage.

## Retain analysis evidence

Use `physical_analysis.evidence.retain_run(run, destination)` or:

```sh
uv run --locked python -m physical_analysis.evidence /tmp/box_run model/your_object/notes/analysis/new_trial
```

The destination must be new. The helper preserves result history, assumptions,
failure status and provenance; copies the case and increment record; and retains
available input, logs, selected regions and all fixture BREPs as deterministic
gzip files. Artifact links name only files actually copied. Bulky raw fields are
excluded; replay instructions come from the backend. Failed/timeout runs can be
retained without claiming completion. This archives an existing CalculiX or FEBio run;
it launches no solver, changes no source run, and does not replace original raw
fields needed for postprocess-only recovery. Older object archives remain valid
historical records even when they contain fewer artifacts.

Reused-mesh runs also retain `mesh_source.inp.gz` and `mesh_source_case.json`.
Unpack the mesh-source input as well as the run input before postprocess-only
recovery; source identity is still checked. `mesh_from` expects an existing run
with uncompressed input/case/result files, not a compressed archive directly.

Keep object-specific metrics, acceptance conditions and plots with their model.
Do not copy this file-retention implementation or hand-maintain a second history
table; derive summaries from retained results and link them from the decision
record.

## Evidence and extension

This API is an evolving foundation. Agents should actively identify reusable gaps
in real modelling questions and implement justified in-scope extensions, following
the repository's [shared-tool guidance](../AGENTS.md#improve-shared-tools-from-concrete-needs).
Use simpler CAD checks or analytical screens when they adequately answer the
design question. Explicitly agreed analysis exercises may also pursue named tool
capabilities and qualification criteria; evaluate product usefulness independently.
Keep model-specific fixtures with their object, and bring reusable analysis behavior
into this package with an exercised consumer and appropriate numerical evidence.

Acceptance tests cover beam bending/refinement, displacement-controlled flexure,
contact onset and an open gap, contact penalty sensitivity, contact-driven flexure, force balance,
invalid regions, conflicting constraints, ignored solver parameters, excessive penetration,
feature observations, surface-contact compression/open gap, a contact load-and-return
cycle, missing solver, timeout and stale-run
protection. Benchmarks qualify these analysis types, not every nonlinear model.

The implementation follows the [CalculiX 2.21 manual](https://www.dhondt.de/ccx_2.21.pdf)
and [Gmsh API documentation](https://gmsh.info/doc/texinfo/). Tetrahedral midside
node ordering is explicitly converted to C3D10 ordering. Loads integrate
quadratic surface shape functions. CalculiX 2.21 contact `.dat` output uses
negative normal CDIS for overlap in the compression benchmark; penetration is
reported as `max(0, -CDIS_normal)` and tested against pressure/penalty.

Add a backend by implementing `run(case, directory) -> AnalysisResult`. Reject
unsupported case features explicitly. Add a numerical benchmark before exposing
a new analysis type through this API; keep its solver keywords inside the backend.
Suitable capabilities outside the case contract may use a justified local native
integration under the [method-selection guidance](../.agents/skills/engineering-method-selection/SKILL.md#distinguish-capability-from-evidence).
When reusable joint networks or material laws warrant shared support, extend the
case contract for a concrete model need. The [local numerical fixture](experiments/ipc/fixtures/rounded_snap/README.md)
exercises rounded contact-driven pass-over and reopening with mesh/contact/increment sensitivity;
its numerical result is conditional on frictionless elastic solids and a locally
clamped root. Sharp-tooth pass-over remains unqualified: the phone-stand
experiment did not converge, and its failed result is retained with that model.
The current process isolation targets POSIX hosts.

`physical_analysis.screening.rectangular_cantilever` provides a cheap beam and
buckling rejection screen before meshing. `physical_analysis.studies.compare_results`
compares named metrics from already completed runs without launching new solves.
Convergence of force does not imply convergence of a local strain concentration.

### Friction-only retention screen

`physical_analysis.screening.elastic_friction_grip(interference_mm=...,
contact_count=..., stiffness_N_mm=None, friction_coefficient=None,
required_retention_N=None)` rejects an elastic friction-only grip with no preload
before meshing or printing. Signed interference is measured in the contact normal
direction: a negative value is a gap. With no external normal load or other
retainer, zero/negative interference gives zero designed friction capacity even
when material stiffness or friction is unknown. Positive interference reports
required travel; unknown force remains `None`, never a successful force rating.
Supplying stiffness and friction gives a conditional Coulomb capacity, not a
complete wedge/cam release prediction or a measured printed holding force.
Supply effective interference after assembly closure and settling, not just in
an initial gapped pose. The I consumer rejects both absent preload and seam
closure that would consume its weakest key's preload before export.

The [H swatch sample](../model/filament_swatch_box_study/README.md#physical-history-and-print-status)
was physically rejected after a clearanced rigid key fell out. The new screen
rejects that design without blaming printer accuracy; the replacement-key check
uses actual pad/pocket interference. Its purpose is to catch a missing retention
load path, not replace CAD contacts, a needed nonlinear solve or tactile testing.

### Sliced manufacturing paths

For a vertical cut through the part, use the
[registered section](../cad_inspection/README.md#compare-a-slice-with-the-exported-wall)
in STL coordinates or `physical_analysis.manufacturing.path_section(path,
start_mm=(x0,y0), end_mm=(x1,y1), z_mm=(z0,z1))` in bed coordinates.
The latter groups planar Orca paths by extrusion height and layer Z, keeping
bridge and auxiliary paths separate. It clips nominal widths to the requested
line and heights to the requested Z window. Empty space between layers stays
empty. Use spatial records for changing Z during extrusion.

For a mechanical assumption that depends on actual sliced solidity or support
placement, `physical_analysis.manufacturing.orca_linear_paths(path)` yields
linear deposited segments with Orca's width/role metadata for consequential
local feature reviews. It requires
absolute XYZ, relative E and linear layer moves; incompatible modes fail.
The default record is `(x0,y0,x1,y1,z1,width,role)` for planar section tools.
Use `orca_linear_paths(path, spatial=True)` for
`(x0,y0,z0,x1,y1,z1,width,role)` on rising paths. The start Z includes preceding
non-deposited travel; inferring it from the last deposited endpoint can be wrong.
Spatial records must not be passed to the planar `section_coverage` API.
The [V1 swatch hood](../model/filament_swatch_box_study/README.md#v1-single-wall-vase-hood--additional-transparency-trial)
uses exact segment heights to measure its helical mating wall at each catch.
Keep geometry registration, section choices, support access and decisions with
the object. This does not replace Orca's layout acceptance, predict polymer
properties or justify routine G-code inspection of ordinary walls.

For a consequential local fill question,
`section_coverage(paths, x_mm=..., z_mm=..., span_mm=(y0,y1))` clips and unions
the recorded-width extrusion strokes on one Y section, excluding support and
brim roles. It returns filled/uncovered widths, internal gaps and intervals.
The planar capsule approximation includes parallel segments and finite rounded
ends; it does not measure deposited polymer. Select consequential sections and
interpret them in the object, without inferring modulus, isotropy or bonding.

`physical_analysis.screening.circular_cam_detent` screens two rigid circular
profiles against a linear transverse spring, returning pass-over travel and peak
frictionless sliding force from an explicitly supplied stiffness. This can
help interpret increment-sensitive reaction forces in rounded contact benchmarks.
It omits head rotation, spring-axis shortening, guide compliance and friction; stiffness
and printed material properties require separate assumptions/evidence. An
independent sampled-angle projection qualifies the analytical maximum. It does
not replace nonlinear contact analysis when those interactions matter.

## Shared execution and performance

Run object-owned analysis scripts with `./execute.py SCRIPT.py`; scripts keep normal
Python semantics. Existing APIs also work when imported directly. All backends use
the shared resource coordinator, tracing and owned subprocess lifecycle. Gmsh,
CalculiX, FEBio and IPC retain isolated worker state and existing native-completion,
strain, quality and provenance checks. Default capacity is 50% of available cores;
integer/percentage command budgets and explicit IPC settings remain configurable.
Nested analyses borrow their command's budget. The current CalculiX/Gmsh route
runs one thread: use `./execute.py --threads 1 SCRIPT.py` for sequential studies
on that route. Larger leases reserve capacity without parallelizing that solver.
FEBio/PARDISO instead receives its admitted CPU budget through the existing
OpenMP/MKL environment; without an inherited budget it stays at one thread.
For example, `./execute.py --threads 8 SCRIPT.py` admits eight threads for its
FEBio native solve. A serial/four-thread contact comparison checks reaction,
penetration, strain and balance equivalence; it does not establish full-product
convergence or speedup. The [official threading guidance](https://febiosoftware.github.io/febio-docs/user/chapter2/2.6-using-multiple-processors/)
notes that roundoff and contact convergence can change with thread count.
Keep explicit CPU budgets for parallel batches and other backends. Computation
runs without automatic deadlines; do not invent per-run or whole-study caps.
Follow the [repository deadline rule](../AGENTS.md#shared-engineering-execution).
Independent script studies can use
`execution.batch`. RSS is diagnostic; there are no shared memory budgets.

Dependency/solver initialization, input compilation, solve, extraction and recovery
spans are retained locally without output noise. Do not inspect them routinely;
[execution documentation](../execution/README.md) describes dedicated profiling and
history analysis. Unchanged mesh candidates are selected automatically with the existing backend
identity guards; stale/deleted references remesh. Mesh snapshots are verified after
copying, and reports identify reuse. Native solves still execute freshly.
Existing explicit `mesh_from`, saved-field recovery and question-study
`evidence` are the computational checkpoints: no unknown solve or script result
is cached. Recovery never turns an incomplete solve into engineering evidence.
Surface traction integration is batched with unchanged quadrature; repeated IPC
strain extraction reuses immutable reference-tetrahedron matrices. G-code paths
stream from disk. Conservative motion bounds skip only provably empty booleans;
exact distances and all potentially intersecting poses retain native checks.
