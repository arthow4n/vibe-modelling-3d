# Parametric construction and edge treatment

## Maintainable parametric design

Name the few dimensions a person might change and the limits that matter.
Give units. Derive positions, spans, symmetry and repeats from one source.
Keep fit allowances separate from nominal size and stock hardware independent
of scale. Reject impossible combinations early. Avoid edge numbers and
one-off coordinate fixes. No need for a configuration framework.

**Let the action draw the tool.** Suppose a round item must line up across
a guide, but where it lands along the guide hardly matters. Instead of
pulling it into a round pocket from every direction, sweep its outline over
the allowed travel. Flare the opening for entry. In a horizontal section
the swept circle is an ordinary slot.

```python
import cadquery as cq

radius, clearance, slide = 19, .55, 2.75  # mm, radial clearance and ± travel
seat = radius + clearance
# Bottom at z=0. Each wall opens another 1.5 mm over 2.60 mm of height.
tool = (cq.Workplane().slot2D(2 * (slide + seat), 2 * seat)
        .extrude(2.60, taper=-30))
```

Use the tool only where guidance earns its space. Check seating at the
ends of travel, freedom during use and the as-sliced slope. A smooth CAD
face can become steps. [A flat landing](design-decisions.md#inexpensive-visual-and-form-exploration)
can be better still. For a changing contact direction try [building the
part from tangent arcs and their common flats](../../../../examples/press.py).

Set the sketch origin before drawing or transform the **solid** afterwards.
In the [TPU tie study](../../../../model/tpu_damping_box/notes/tie_surface_study/README.md)
`rect(...).translate(...).extrude(...)` moved the stack but left the pending
profile behind. The foot still joined a valid body while ties missed the
opposite skin. [Check material at the connection](../../../../tests/test_tpu_tie_profile.py).

Trace a likely user edit through the design. Test an alternate size when a
dependency might break. Rebuild the requested configuration for delivery.
State known limits. One successful change cannot qualify the whole range.

When a few alternative dimensions affect only a late feature, [build the
common solid once and compare independent edits](../../../../cad_inspection/README.md#compare-edits-to-one-solid).
Try the real tool or contact feature against its gauge before building the
rest. Keep the full check for every setting you rely on.

On a detailed skin, try [CadQuery's free functions with grouped cutters](../../../../performance/fixtures/features/README.md#finish-curved-faces-faster)
if cuts and joins dominate construction. Compare a real edit through STEP,
mesh and review. Recheck the seams and fit. A valid solid alone can hide a
change in geometry.

## Components and shared parameters

Keep a clear main entry point in `model/<object>/`. Use small builders,
splitting into files when that helps. Give interfaces one source of truth
and say where to edit it. Avoid import-time side effects. Test independent
components and the assembly through the shared command. A parameter module
alone is no CAD target.

Build identical copies or crops once per configuration. Transform without
mutating the original. Keep variant checks in an object-owned helper taking
the real builders and expected values. Check affected variants after edits.
Test the full insertion and removal paths when a crop omits possible blockers.

Organize source independently of print layout. Unite features meant to
form one connected part. For separate parts give individual printable
exports and assembly placements. Preserve required relative positions for
print-in-place work.

### Assembly representation

Use native `cq.Assembly` with [assembly geometry](../../../../assembly_geometry/README.md)
when checks, inspections or print layouts share named parts and poses.
Try one function of the input, such as lid angle, to derive placements,
loads and [views](../../../../cad_inspection/README.md#try-a-whole-action).
Known transforms need no constraint solve. A local calculation or
`check_pair()` may suffice.

Keep masks and envelopes separate from physical parts. Select reference
surfaces, supports, contacts, thresholds and path coverage with the object.
Try a missing seat, wrong face or absent keeper. A check that only asks
for clearance can pass all three. [Assembly limits](../../../../assembly_geometry/README.md#remaining-gaps-and-extension-decisions).

## Edge treatment

Set the **large** curves of the silhouette and hand contact in the profile.
A tiny edge break won't make a square grip comfortable. Follow fingertips
around both ends, openings, inward corners and protrusions. Keep deliberate
bearing edges and inspect sliding surfaces, snags and vulnerable corners.

Use a radius for a soft transition or to ease a stress concentration.
Try a bevel for entry, alignment or a change of plane. Check the junction
after cutting a scoop through a rim. Even a rounded cutter can leave a
sharp inward corner. Verify remaining wall, lips, retention and lead-in.
A bottom fillet can cost bed support and leave an overhang. Change the
profile, bevel or orientation as appropriate.

## Fillet and chamfer failure handling

Inspect the selected edges and their neighbours before retrying. Exclude
smooth seams. Adjacent rim and window lips may need one combined operation
before either changes the topology. See the [R2 rim fixture](../../../../model/filament_swatch_box_study/archive_corner_proposals.py).
Locate the limiting section, reduce or localize the radius, or build that
transition directly into the sketch. Preserve sound geometry when a cosmetic
round fails. Check the resulting solid and the actual touch path.
