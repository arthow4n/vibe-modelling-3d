# Assembly geometry

Native CadQuery assemblies, stable configurations, explicit geometric
requirements and sampled rigid movement. Units are mm, mm³ and degrees. Geometry
builders remain in each object. There is no second component tree, constraint
solver, scheduler, persistent result cache or export pipeline.

Use [named assemblies](../.agents/skills/cadquery-3d-design/references/parametric-and-edges.md#assembly-representation)
when sharing placements across checks, inspection or print layouts. Ordinary
shapes and direct functions work well for simple geometry. `check_pair()`
also accepts Shapes and Workplanes without an assembly.

When the question moves beyond placement/clearance to forces, dynamics or
compliance and the appropriate representation is uncertain, use
[engineering method selection](../.agents/skills/engineering-method-selection/SKILL.md).
Geometric constraints remain geometric evidence, not physical joints or supports.

## Public interface

Build a **native `cq.Assembly`** with explicit names and locations:

```python
import cadquery as cq
from assembly_geometry import Configuration, PairRequirement, sample_motion

part = cq.Workplane().box(2, 2, 2)
a = (cq.Assembly(name='fixture').add(part, name='fixed')
     .add(part, name='moving', loc=cq.Location((4, 0, 0))))
pose = Configuration.explicit(a, name='released', parameters={'travel_mm': 4})
answer = pose.check('moving', 'fixed', PairRequirement(
    'Release needs at least 1 mm separation', min_gap_mm=1))
answer.require_passed()
print(answer.to_dict())
```

`Configuration.explicit(assembly, name=..., kind=..., parameters=...)` captures
geometry/placements. `kind` is `operating`, `intermediate` or `print`; scalar
parameters describe the operating inputs, **not** a cache identity. Calling the
object's factory with new parameters creates a new snapshot; old ones stay stable.
Named configurations are ordinary object-owned Python functions, not another
registry or generic joint system.

- `names`: exact root-relative geometry paths; a geometric root uses its own name.
- `shape('subassembly/part')`: positioned Shape copy, including all ancestor/root
  locations and any placement already authored in the component geometry.
- `location(path)`: native accumulated placement copy relative to the author's
  geometry frame; it is not a component centroid.
- `assembly()`: independent native assembly copy for the existing evaluator.
- `check(first, second, requirement)`: component/configuration-aware pair result.

Repeated native instances can share one component definition. Hierarchy paths
stay distinct even when leaf names repeat; short-name lookup never guesses.
Grouping nodes are not substituted with geometry. Empty/invalid geometry,
unlabelled UUID nodes, duplicate siblings and incorrect paths are rejected.
Workplanes cannot silently discard vectors or other non-shape entries.
Check methods do not move the snapshot or the original assembly. Returned shape
copies isolate external placement changes from later questions.

Existing builder functions sometimes bake placement into geometry. Keep using
those functions. `rigid_location(lambda frame: posed(frame, ...))` adapts an
existing rigid Workplane transformation to native Location using four ordered
datum vertices. It rejects scale, shear/reflection and dropped entries. The 1e-9
basis arithmetic check qualifies that transformation only; it is not a universal
clearance tolerance. Geometry-dependent bed placement stays with the real part's
existing builder. New models can simply author `cq.Location` directly.

## Native constraint resolution

Use native `assembly.constrain(...)`, then:

```python
from assembly_geometry import solve, constrain

constrained = (cq.Assembly(name='seating').add(part, name='base')
               .add(part, name='cap', loc=cq.Location((6, 1, 0))))
constrained.constrain('base', 'Fixed')
constrain(constrained, 'base@faces@>Z', 'Point', second='cap@faces@<Z')
constrained.constrain('cap', 'FixedRotation', (0, 0, 0))
resolution = solve(constrained, name='seated', position_tolerance_mm=1e-6,
                   rotation_tolerance_deg=1e-4)
seated = resolution.require_configuration()
```

The qualified policy is deliberately narrow: **flat assemblies**, explicit `Fixed`
anchors, `FixedRotation` orientations, and `FixedPoint` or zero-distance `Point`
connections that connect every translation to an anchor/absolute point. A geometric
root is locked by CadQuery itself. Solve root placement must be identity. Point
constraints use native selected geometry centres. `constrain(assembly, first,
kind, second=..., param=...)` uses native selectors and rejects empty/multiple
matches before declaring the native constraint. Explicit datum-shape overloads
can use `Assembly.constrain` directly. Native selectors themselves use their first
match; this adapter cannot recover selector provenance from already declared
native constraints. Use the strict helper for selector-based declarations.

This graph policy establishes unique rigid poses for the supported relationships;
it does not solve them. **CadQuery's actual `Assembly.solve()`** (CasADi/IPOPT)
calculates them on a separate candidate. Input locations are initial guesses,
never fallback outputs. A mixed configuration must constrain its explicit fixed
parts with `Fixed`. Direct explicit snapshots reject any constraint declarations.

Native success alone is insufficient. Independent world-coordinate centre
residuals (mm) and quaternion orientation residuals (degrees) must meet the
caller's tolerances. The returned configuration contains only solved placements;
there is no competing expected-placement table. Native status, iteration count,
normalized objective and individual residuals remain in `Resolution` and
`configuration.resolution`. Objective value is not a physical residual/tolerance.

`Resolution.status` is `resolved`, `invalid`, `unsupported`, `inconclusive`,
`failed` or `residual_failed`. Only `resolved` carries a configuration.
Missing declarations/references fail; free orientations/translations and implicit
first-entity anchoring are inconclusive. Unsupported native constraint families,
nonzero Point distance branches and nested solves are not silently accepted.
Native exceptions/failure statuses and successful least-squares compromises are
preserved. Native solving must run under the ordinary execution resource budget.

Use native CadQuery directly to investigate other networks; their fully
constrained determinacy, residual interpretation and solution branches are not
qualified by this package. No general DOF-rank estimator, constraint solver or
automatic kinematics is claimed. A unique calculated pose still needs explicit
mechanical questions to establish seating, engagement, clearance and reachability.

## Pair intent and sampled paths

`PairRequirement(intent, max_overlap_mm3=..., min_overlap_mm3=...,
min_gap_mm=..., max_gap_mm=...)` supplies only the relevant criteria:

| Question | Criteria |
| --- | --- |
| Forbidden interference, contact permitted | maximum overlap volume |
| Required retention obstruction | minimum overlap volume |
| Positive separation | minimum unsigned gap |
| Required seating without penetration | maximum gap **and** maximum overlap |

Limits are inclusive and finite/nonnegative, with no default CAD tolerance. State
why the product uses its threshold. Contradictory limits are rejected. Volume
criteria require solids only. Keep loose faces and edges for gap checks.
The query takes the union on each side so shared material counts once.
For clearances it measures between members, including loose geometry. The
nearest surface of a compound can be millimetres away from a tool buried
entirely in one of its solids. That tool has **zero** gap. Include only
relevant members to keep the number of distance queries small.

This package reuses CadQuery booleans and OpenCascade's distance algorithm.
The product supplies the intent. Only the requested measurements run.
A volume-only sweep skips distances.

Results preserve identities, intent/criteria, numerical measurements, execution
completion, `passed`/`failed`/`inconclusive`, kernel error text and scope limits.
Unsigned distance is zero for both touch and penetration; overlap volume cannot
establish positive clearance. Gap questions retain a kernel distance witness pair
when available. These points are not a contact patch, penetration depth, force or
invented collision location. Invalid booleans, failed distances and nonfinite
measurements cannot become a zero measurement or a passing result.

### Where will it touch first?

Try a section or a simple length comparison first. For an awkward shape
entering in a straight line, put the parts at their intended destination.

```python
from assembly_geometry import first_touch_offset

# The card is drawn seated. From above it must pass the dividers first.
dz = first_touch_offset(card, tray, from_side=(0, 0, 1))
if dz is not None:
    first = card.translate((0, 0, dz))
```

The answer estimates how many mm **short** of the target the first touch
occurs. Positive is early, negative is beyond, `None` means the mesh
projections miss. For a different direction, translate by the answer times
the unit vector **toward the starting side**. Fixed orientation from far
outside. A new approach between already assembled parts can start past that
first contact.

Try a likely offset or tilt. In the [card example](../tests/test_approach.py)
one degree of twist lets the clipped corners enter 1.93 mm before they
touch. Will the edge steer the card, jam it or let it slide? Check just
before and after on the original solids with `check_pair`. A touch alone
cannot tell. Use these positions in a [review](../cad_inspection/README.md#try-a-whole-action).

This uses [moving triangle projections](https://www.geometrictools.com/Documentation/MethodOfSeparatingAxes.pdf)
on fresh meshes. The default `deflection_mm=.01` is a meshing parameter.
It gives **no error bound** on travel. Grazing can amplify small errors.
Tiny contacts can vanish. Use this to locate interesting poses and keep
acceptance on native geometry.

### Shape a grip from the load

Suppose two round jaws must lift 1 N. Each can supply 1.5 N normal force.
At assumed friction 0.1, straight sides give only 0.3 N of lift. **Give
the push an upward component.** If the sides flare by angle a from vertical,
the ideal limit is `2 × 1.5 × (sin a + 0.1 cos a)`. That suggests at least
13.7°. Try 15°, then ask where the jaws actually land after rounding.

```python
from math import radians, tan
from assembly_geometry import ContactSurface
from physical_analysis.statics import PointContact, PointLoad, equilibrium

cone = cq.Solid.makeCone(13 - 18*tan(radians(15)), 13, 18)
piece = cq.Workplane(obj=cone).edges().fillet(2).val()
surface = ContactSurface(piece)
load = PointLoad('piece', piece.Center().toTuple(), (0, 0, -1))
for z in (8, 15, 16):
    jaws = []
    for side in (-1, 1):
        hit, = surface.touch((0, 0, z), radius_mm=6, from_side=(side, 0, 0))
        jaws.append(PointContact('piece', hit.point_mm, hit.normal,
                                 friction=.1, normal_limit_N=1.5))
    print(z, equilibrium([load], jaws).status)
```

At 8 mm the load can balance. At 15 and 16 mm it cannot. At 16 the jaws
push straight in again. Move the contact lower or change where the rounding
begins. Check which approaches the surroundings permit. These are hypothetical
point contacts. Real pads can spread pressure and resist twisting about
the line between the jaws. [Contact balance](../physical_analysis/README.md#contact-balance)
only tests the supplied supports.

`ContactSurface(shape_or_workplane)` snapshots the obstacle. Aim the **centre**
from outside as above. `touch` returns a tuple of `BallContact` witnesses or
`()` for a miss. Each gives `offset_mm`, `center_mm`, `point_mm` on the
object and a unit `normal` **into** it. The example expects a unique hit.
A ball can bridge a recess. Inspect all returned points before assuming
which side bears. The kernel can repeat a witness or return only a few
points on a continuous ring. Ties give neither independent loads nor a
pressure distribution.

The ball advances on native CAD by the remaining gap. Near a graze the
search uses the minimum distance along the entire approach so far. Failed
or inconsistent measurements raise. Small changes near tangency can switch
the first obstacle or the direction of the moment. Vary position and radius.

### Try the action

For a round gauge that must reach and **follow** a control, draw its centre
path. Check the nearest distance from the *whole edge* to the fixed obstacle.
This tests every position along that path with one kernel query.

```python
path = cq.Edge.makeLine(start_mm, end_mm)
reach = check_pair(path, housing, PairRequirement(
    'Can the ball stay on the slider for the stroke?', min_gap_mm=radius_mm))
print(reach.gap_mm, reach.closest_points_mm)
```

The ball clears if the distance is at least its radius. Allow separately
for manufacturing variation. This only tests the chosen spherical sweep.
For a tool check the handle, approach and room to turn too. For a finger
ask where it gets purchase, which way it can push and what resists that
push. Test the return and a plausible partial stroke. A smaller gauge
passing can hide the problem, a rigid finger failing can miss skin
compliance or a change of grasp. See the [printed slider](../model/dental_travel_case/notes/inset_mini.md#reaching-the-slider).

For several moving parts, build the assembly at each input. A
[PoseSeries](../cad_inspection/README.md#try-a-whole-action) can show the
same geometry and individual pair results, including motion that changes
the shape of a part. For one moving rigid part try prescribed relative poses.

```python
path = sample_motion(pose, 'moving', 'fixed', PairRequirement(
    'Specified rigid withdrawal clears obstacle', max_overlap_mm3=1e-8),
    samples=(0, 1, 2), transform=lambda t: cq.Location((t, 0, 0)),
    parameter='withdrawal', units='mm')
print(path.to_dict())
```

`transform(t)` supplies a **world-frame delta** applied to the snapshot's moving
component; the obstacle stays fixed. Native Location multiplication composes
rotation and translation. Name the axis/origin/direction in the product function;
no extra numerical solve is needed for deterministic motion. Strictly increasing
samples state the checked coverage. Results retain every requested pose/sample,
first unsuccessful parameter, largest sampled overlap and smallest sampled gap
when requested. A single attempted pull can also express required obstruction.

Sampled success means only that the criteria hold at those poses. Endpoints can
miss an intermediate collision, as the reference test deliberately demonstrates.
No adaptive/continuous guarantee, swept-volume bound, general insertion planner,
multiple-body coupling, dynamic simulation or elastic motion is implemented.
Rigid overlap does not establish force, friction, fatigue, recoverability or
printed fit. Transform callback/declaration errors raise instead of pretending
the requested movement was checked.

The [product verification layer](../product_verification/README.md) now consumes
these operations to retain user provenance, variant applicability and missing
coverage. This package remains independent of that reporting layer; it still
does not discover omitted product intent or qualify physical behavior.

## From loose parts to a fitted assembly

For a [working example](../examples/quarter_turn.py) and a replay
linked to each measurement, use the [assembly review](../cad_inspection/README.md#assembly-from-loose-parts).
The same joins work without rendering.

Start with the exact `Configuration` you want to reach. Include each
physical part once. Describe the forward moves a person would make on the
bench. Here a key drops through a slot, then turns under the plate.

```python
from assembly_geometry import Join, Move, PairRequirement, assembly_steps

steps = assembly_steps(locked, {
    'lock': Join('key', 'plate', (
        Move((0, 0, -18), intervals=12),
        Move((0, 0, 0), intervals=6, turn_deg=90, axis=(0, 0, 1), pivot_mm=(0, 0, 0)),
    )),
}, requirement=PairRequirement('Allow touch at the slot', max_overlap_mm3=0))
answer = steps['lock'].check()
print(answer.summary())
```

- Each `Join` moves the **whole unit** containing the first named part
  onto the unit containing the second. Earlier joins determine both groups.
  At every sample, each moving member is checked against every receiving
  member on full CAD. Other loose units are set aside. A repeat join or a
  plan leaving loose parts is an error. Use one name for a purchased unit
  you actually receive assembled. Include fasteners supplied separately.
- A `Move` rotates about a fixed world line by the right-hand rule and
  adds a world translation, both proportional to progress. A shift along
  that line gives a helix. The start follows from undoing the declared
  moves in reverse order. Thus the last pose is exactly the named fit.
  Check that this is the **right** fit independently. A passing path
  into a missing socket would say very little.
- `intervals` sets the sampling resolution, with at least two intervals
  per move and at most 90° per interval. Refine near thread starts,
  narrow lips and contact changes. `at` runs from 0 to 1 on the first
  move, 1 to 2 on the next, etc. For each straight leg, if the
  [first mesh touch](#where-will-it-touch-first) from outside falls
  inside that leg, try another CAD pose 0.05 mm farther in or halfway
  to the end, whichever is nearer. Earlier touches can hide later ones.
  A graze needn't obstruct motion. Neither this probe nor the interval
  count bounds errors or proves continuous clearance.
- Give a maximum overlap or a positive minimum gap. Override the
  requirement for a particular join when needed. A positive gap
  and a volume roundoff allowance answer different questions. Verify
  required contact, capture and access separately. Report intersections
  even for a snap. Explain the flex or preparation it would require.
- Each step can run alone. Later steps **assume** earlier ones are
  complete. Read every status and `calculation_completed`.
  An approach lacking a clear start (separate world bounding boxes
  on at least one axis) is inconclusive even when all pairs pass.
  Extend the first move to open space. A failed sample takes precedence
  over missing measurements. `answer.to_dict()` keeps all pair results,
  probes and world deltas. `answer.require_passed()` asserts this step.

## Existing consumers and integration

Executable inspection/verification entry points:

```sh
./execute.py --threads 1 model/sunglasses_case/assembly_checks.py
./execute.py --threads 1 model/book_reading_plate/assembly_checks.py
./execute.py --threads 1 model/vaseline_container/assembly_checks.py
./execute.py --threads 2 model/filament_swatch_box_study/check_quiet_assembly.py --variant q1f
./evaluate_model.py model/book_reading_plate/assembly_checks.py
./execute.py --threads 2 assembly_geometry/experiments/qualify.py
./execute.py --threads 1 assembly_geometry/experiments/native_probe.py
```

The first three product inspection entries leave production checkers and accepted
exports untouched and print diagnostics without writing product evidence. The
quiet-swatch migration updates its engineering checker/inspection code and saves
native evidence in the object's existing reports. All four reuse authoritative
builders, original placements and object-owned thresholds; accepted print exports
remain unchanged. Evaluator entry uses native
`result = configuration.assembly()`.

| Consumer | Demonstrated improvement |
| --- | --- |
| Sunglasses case | Named body/lid/keeper; original hinge transform; closed and print configurations; 37 shell-only hinge poses; explicit rotational retention obstruction and prescribed released-loop lift. Reports clarify that shell motion excludes elastic loop behavior. |
| Book plate | One screw definition/four instances at original stations; assembled vs three print jobs; required contact on four selected seating-ring patches alongside forbidden solid overlap. Optional native resolution starts screws displaced, checks mm/degree residuals and reproduces original poses. A width/height candidate uses the same checks. |
| Vaseline jar | Named closed/opened/print pair; 37 poses of coupled helical withdrawal; separate required axial obstruction. Same interface transfers without a thread/joint class. |
| [Quiet swatch Q1/Q1F](../model/filament_swatch_box_study/README.md#named-assembly-engineering-2026-10-06) | Shared actual parts for checks and inspection; closed/loaded/opened, separate print jobs and mixed rows at both ends. Required floor contact uses a crop of the actual base. Wrong hood placement, absent retention beads and a floating card are rejected. Local bead masks and independent TPU access envelopes retain their explicit scope. |

At initial qualification, the phone stand, glove insert and original swatch
storage checkers informed scope without migration: they use selected rigid pairs,
two moving frames, prescribed elastic
release approximations and local source-card seating checks. A general all-pairs
checker would incorrectly flag deliberate retention overlaps. Glove coupling can
remain in its object-owned function; elastic interfaces belong to explicit
physical questions. The swatch K reflected-reference failure is already documented
by its original checker; shared kernel measurements cannot correct a bad reference
item. No new historical product failure was found in the three qualified products.

The existing evaluator deliberately converts native assemblies to compound
geometry for validation/render/export. Keep named snapshots in inspection scripts
before that selection boundary. [CAD inspections](../cad_inspection/README.md)
consume the same snapshots for component selection, cameras, sections and
annotations. Their pair/motion adapters check complete geometry and illustrate
fresh native results; replay uses recorded poses. The evaluator retains native
subjects alongside compound selection without another artifact pipeline.
Established print files are not re-exported/sliced
for this infrastructure task; explicit print snapshots compare against the
original layouts, and regression tests fingerprint accepted export bytes.

`configuration.shape(name)` is an ordinary positioned CadQuery Shape. Pass it
straight to `StructuralQuestion`, `FlexureQuestion`, `SnapFitQuestion` mates,
`ContactQuestion` bodies or `AnalysisCase.add_part`, with explicit material,
regions, supports and loads. All physical regions are in the resulting assembly
frame. Constraints never infer physical supports or contacts. Qualification
constructs `StructuralQuestion`/`QuestionStudy` fixtures from real positioned
plate geometry; it launches no new native physical solver and makes no load claim.
The existing question/study identity and execution contracts remain authoritative.

Ordinary parameter studies call the object factory, capture the candidate and run
the same questions. No new numerical study API, scheduler or result cache is
required. Expensive independent work uses `execute.py`; evaluator managed outputs
retain existing identity/publication/reuse safeguards. Do not mutate Python during
CAD publication. This implementation claims diagnostic consistency and preserved
placements, **not** a measured runtime improvement. Snapshot copies add work; the
reliable baseline is direct CadQuery for simple scripts.

## Remaining gaps and extension decisions

The [October 2026 Q1/Q1F trial](../model/filament_swatch_box_study/README.md#named-assembly-engineering-2026-10-06)
found genuine value in shared component identity, actual floor contact and
checks for required obstruction. Keep these distinctions in mind.

- **Choose the right references.** A reflected source item or missing
  requirement can yield a misleading pass. An all-pairs collision check
  also flags intentional retention. Q1/Q1F needed an actual base patch for
  floor contact and valid local booleans to mask retention beads. Keep the
  bead-free fixture and expanded TPU access gauges separate from real parts.
- **Check the controlling geometry.** Whole-scene and coincident-card
  subtraction produced invalid results during qualification. Comparing
  named components, native locations and transformed source datums established
  rigid placement in that case. Reject invalid booleans.
- **Choose the right motion.** Use an object-owned function for two coupled
  [glove frames](../model/glove_drying_insert/glove_drying_insert.py) or a
  [prescribed spring shape](../model/dental_travel_case/inset_mini_views.py).
  `sample_motion` handles a single moving part. Constraint resolution has
  a deliberately limited scope, with version-sensitive CadQuery internals.
  Check determinacy, residuals and branches before extending it.
- **Keep the decision visible.** Q1/Q1F retained 16,835 and 18,885 lines
  (563,841 and 629,308 bytes) including sample poses and qualification.
  Use the compact console result during iteration. Detailed traces in
  `MotionResult.to_dict()` remain available when a specific pose matters.
  A summary must still distinguish inconclusive and failed samples.

## Qualification and limitations

Qualified 2026-10-05 with Python 3.12.14/CadQuery 2.7.0: the admitted
`qualify.py` run passed **30 tests**, including all three product regressions,
local seating patches and the resized plate candidate. Existing evaluator and
rigid-driver regressions passed **33 tests** with
`ENGINEERING_INSTANCE=assembly-evaluator-qualification uv run --locked pytest -q tests/test_evaluate_model.py tests/test_rigid_motion.py`.
The separate instance follows the execution contract: the evaluator's
unavailable-storage test changes `ENGINEERING_DATA` and interrupted an earlier
shared-instance run; both unfinished suites were rerun rather than promoted to
completion. All three new inspection entries passed final managed CAD evaluation.
A resolved box-seat fixture also passed managed STEP/STL export and front render;
the image was inspected. Product export fingerprints remained unchanged. No new
print or physical solver run was needed.

The initial qualification used CadQuery **2.7.0**. Native API/source references:
[assembly documentation](https://cadquery.readthedocs.io/en/stable/assy.html),
[2.7 assembly implementation](https://github.com/CadQuery/cadquery/blob/2.7.0/cadquery/assembly.py),
[2.7 solver implementation](https://github.com/CadQuery/cadquery/blob/2.7.0/cadquery/occ_impl/solver.py).
The adapter isolates version-sensitive details: `_copy()` drops constraints and
full descendant lookup paths, `_flatten()` rebuilds the native lookup index, native
query grammar supports strict selections, and `_solve_result` contains statistics/Opti. Tests qualify their current
behavior; future dependency upgrades need the same fixtures.

`native_probe.py` established that a Point/FixedRotation seat converges from a
6/1/0 initial translation, and changing cube size from 2 to 4 moves the solution
from Z=2 to Z=4. An inconsistent target still reports `Solve_Succeeded` with a
4 mm face residual and objective approximately 0.41558. A plane-only arrangement
reports acceptable convergence while leaving approximately -112.85° yaw from
that initialization. These are native least-squares/underconstraint limitations,
not product failures. The adapter rejects unqualified freedom and inconsistent
residuals rather than treating solver termination as mechanical success.

`tests/test_assembly_geometry.py` independently qualifies known box volumes/gaps,
touching and ±0.0001 mm signed clearances, required contact/obstruction, distance
witnesses, hierarchy/root transforms, repeated identities, stable snapshots,
missing/malformed inputs, solver failure diagnostics, independent residuals,
parameter changes, rotation obstruction, and coarse motion missing an intermediate
collision. Product regressions independently compare original transformed
geometry/layouts and check established artifact bytes. Their cut-volume comparison
thresholds are the original product's engineering limits, not a universal kernel
accuracy estimate. CAD and physical-analysis compatibility are separately checked.

Successful kernel execution, supplied geometric acceptance, native numerical
qualification and physical product validity remain separate conclusions. Physical
success previously reported for the three products stays historical evidence
under its recorded conditions; this capability adds no print, force or durability
qualification.

Implementation attribution: GPT-6-based Codex (exact runtime model variant and
reasoning effort not exposed), Codex shared-workspace agent, OpenAI. No subagents.
Original product provenance and print records are unchanged.
