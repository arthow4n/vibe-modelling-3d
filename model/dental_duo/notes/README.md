# Packing and handling the assembled brush

**Design studies. Do not print.** Both closures need evidence on actual
release, latch recovery and opening from either end. A successful local
joint would leave the full case and the user's grip untested.

[Product comparison](choice.md) · [Same cameras](../README.md#same-camera-same-load) ·
[Fit checks](../checks.py) · [Trial procedure](#first-print-and-test-procedure) ·
[Q2C profiles and measurements](slicing.md)

## Measured items and user intent

The [2026-10-13 measurements](../../dental_travel_case/notes/README.md#measured-items-and-user-intent)
are approximate. The complete brush is **250–255 mm**. Allow **165 mm**
for a nearly cylindrical handle about **30 mm** across, then **90 mm**
for the neck **and** head. The head is 10–15 mm wide and up to 25 mm
thick including bristles. A 10–20 mm button about 115 mm from the butt
is tentative. Keep the head attached. The full tube measures about
**160 × 55 × 40 mm**, with a cap about 30 mm across. Leave room for
alternatives, keep the items on separate sides and omit the floss bay.
The owner requested compliant printed features, preferably without a
separate TPU print, and a small fit test alongside the complete files.

Three observations change how the fit should be read.

- In the [earlier PETG test](../../dental_travel_case/notes/README.md#clip-feedback--2026-10-14)
  the clip worked. The owner wanted the bore and throat each reduced by
  3 mm. The resulting 27.3 mm bore and 25.4 mm opening were design
  targets. The 27 mm handle shown here is a trial gauge. The space check
  retains the original 30 mm measurement. These new integral arms have
  a V under the handle instead of a circular bore.
- [Backpack retention](../../dental_travel_case/notes/README.md#backpack-retention-and-cylinder-direction--2026-10-14)
  matters in arbitrary orientations. The old plain-cylinder exception
  does not apply here. Check restraints in both axes and straight out
  of the tray. Also check the lid, including lifting either corner.
- [M1](../../dental_travel_case/notes/m1.md#full-box-print-feedback--2026-10-15)
  carried both at **264 × 74.2 × 51.2 mm**. The user had to work them
  in, tail down and cap up. The full joint could be pulled apart without
  operating the release. Preserve that finding. The owner stopped M1.
  Its narrow section is a useful packing target but offers no evidence
  for a different tube, easy loading or a secure closure.

## What the sizing views mean

The same [reference solids](../contents.py) drive both candidates. The
centred 15 × 25 mm head section extends through the entire 90 mm span.
The neck offset, handle taper and exact button height are unknown. The
display's 62 mm neck, 28 mm head, cap length and tube taper are visual
aids. The button check assumes 2 mm of height and a 14 mm width. A real
shoulder that narrows early could miss the two posts. Check it before
counting on that stop.

The two complete tube boxes sit on the 2.2 mm floor at the left stop.
A removable 39.15 mm long ring leaves about 2 mm of axial play across
the 160 mm box, ring and end gaps. Remove the ring for the **200 × 60 ×
44 mm** engineering check. The latter follows the historical variation
screen. The ring interferes if left installed for this size. The shorter
tube may move as it empties. A divider with a finger scoop separates
the lanes. Nothing here makes a liquid seal.

Both cases retain the 264 mm outer length. Budgeting a 60 mm tube beside
a 30 mm handle already takes 90 mm before the spring arms, divider,
clearances and skins. Both designs pay a real width penalty. The
114.8 mm Rail saves 11 mm over the maximum width of Cove. The broadest
part of Cove's body is 112.4 mm. Its 54 mm corner radius cuts away the
empty area beside the brush head. For a smaller bag, judge the maximum
size including protrusions, not just that curved plan.

## What actually touches

The [contact calculation](../fit.py) samples the rounded jaw profile at
intervals no longer than 0.08 mm. The two supports at 24.5 and 81.5 mm
from the butt touch the cylinder on both sides of each V. A 0.25 mm
downward move cuts the seat. The constriction measures 25.53 mm after
rounding. The straight exit asks each arm to move out about 0.74 mm at
the throat for a 27 mm handle or 2.24 mm for 30 mm. The assumed deflection
field uses a reference station at Z = 30.25 mm. There the corresponding
displacements are 0.57 and 1.74 mm. The calculation extends the tangent
from that station up to the narrowest point at Z = 35.64 mm. It omits
a moving contact load and local yielding.

The first version had a 5.4 mm lower mouth. A 30 mm cylinder cut about
128 mm³ into each resting pair and would keep each jaw bent 1.89 mm.
Raising the mouth and widening the straight legs now leaves about 0.26 mm
at the nearest point of each jaw on the wider handle. The V still touches.
An ideal 9 × 1.5 mm cantilever, 28.05 mm long with an illustrative
1,500 MPa modulus, gives only about 0.29 N per jaw at the smaller peak
at the reference station. That is an outward force. It cannot establish
the resistance to lifting the handle.

The weak spring estimate prompted two integral ceiling stops. The straight
gaps to those stops are 4.10 and 0.92 mm. The cylinder axis would need
to rise 10.44 and 8.77 mm respectively to reach the new jaw throat.
The old comparison expected the cylinder to clear a bare lid at throat
height. After raising the throat, that prediction **failed** on both lids.
Even the bare roof blocks the straight rise. To isolate the stops, check
0.05 mm before and after the first pad contact as well. The pads should
hit at both supports while a bare lid still clears. This comparison omits
pitch, roll, drop loads and lid flex.

The original low Rail end wall missed the handle altogether. On a
counter with the cover off, the handle could slide out to the left.
A heel now intercepts the straight cylinder at the butt end of both
trays. Its top sits at Z = 26 mm, slightly
below the larger axis but well above the lowest handle surfaces. For
the short 250 mm check, assign the 5 mm difference to the butt and test
the extra travel. A shorter head instead would trim the 255 mm envelope.
This does not establish clearance for an offset or sharply tapered head.

## If the handle rolls

A circular handle can turn against the V. I checked the entire turn at
the seated axis. Rotating a centred 15 × 25 mm rectangle about that axis
sweeps a cylinder with a radius of 14.577 mm. I also swept the tentative
14 × 2 mm raised button at the larger of its two corner radii. Both
checks include the 0.95 mm forward limit for a straight shoulder.

The [first version](https://github.com/arthow4n/vibe-modelling-3d/commit/10f9747a9559e4c9321e0d3b6fc8507961c41eaa)
cleared the upright boxes. With a 27 mm handle and the head pushed to the
forward stop, the turning head entered Cove's back corner near X = 126.27 mm.
It also clipped the lower end of Rail's pocket between X = 128.30 and
128.45 mm. These are conservative swept volumes. They include space
between bristles and corners which the real head may never occupy.

I reduced Cove's rear head-end radius from 22 to 15.5 mm and moved Rail's
inner end from X = 128.3 to 129.2 mm. The outer lengths are unchanged.
The new [roll check](../checks.py#L313) starts beyond the posts at
X = 43 mm. It also checks the switch along the uncertain axial band.
Both rotational sweeps now clear both cases at the seated axis. The
smallest switch gap is 0.89 mm. The head sweep clears the lids by at
least 0.55 mm on Cove and 8.34 mm on Rail. The 0.20 mm minimum to
the tray comes from the deliberate split at X = 43, just 0.20 mm past
the posts. It says nothing about the fit of a real neck.

The transition at the shoulder is unknown. As a separate adverse check,
extend the full head diagonal back through that region. It cuts both
posts over X = 38.45 to 42.8 mm. Their 17.6 mm opening lets the upright
15 mm width through but cannot pass the full diagonal. A slim round neck
might clear and an early taper might bypass the stops instead. Check the
neck, button and bristles through a real turn before relying on either
case. The brush could also shift sideways or pitch in an impact.

## Press and release

The release is a 19.8 × 1.6 mm upright leaf. The [beam calculation](../../../physical_analysis/README.md#size-a-flexure-from-the-action)
uses a force at height H to produce displacement d at a lower catch
height L. With H and L measured up from the floor,

```text
F = d E b t³ / (2 L² (3 H − L))
```

For d = 1.95 mm and the same illustrative modulus, Cove gives about
1.9 N with H = 33.9 and L = 29.75 mm. Rail gives about 4.5 N with
H = 24.6 and L = 22.8 mm. These estimates omit friction, fillets,
anisotropy and the flexibility of the floor. The separate point-load
strain check uses a provisional one percent screen. No PETG material
rating or safe service load follows.

| Screen | Cove | Rail |
| --- | --- | --- |
| Pad touching the actual boss | 8.5 mm radius at the centre, about 2.32 mm travel | Same pad, about 2.11 mm travel |
| Let go at the first opportunity | At 1° the depressed pad clears by 0.15 mm. The relaxed boss would hit the moving rim. | At 2 mm of slide the depressed pad clears by 0.63 mm. The relaxed boss would hit the moving wall. |
| Miss the control | A pad displaced 8 mm hits the window | The same miss hits the window |
| Open without pressing | Test 1° and 3° and each pin backing out 1 mm | Test 1 and 5 mm of slide and 1.25 mm straight lift across all six teeth |
| Move the loaded lid | 27 angles from closed through 180° | 21 positions through 30 mm sideways and 62 mm up |

These are separate CAD positions. At the proposed handoff the passing
edge has to keep the boss depressed as the thumb moves away. The next
contact, effort, snagging and spring return have no measured bounds.
See the [hands and rejected reaches](choice.md#why-these-actions-changed).
The use view imposes the motion and the small bends. Assembly shows
rigid parts from separated starts, including the conflicts.

## What can still open in a bag

Tipping the rigid lid one degree about either short end would raise the
far end by about 4.6 mm. Both ends meet restraints in both models. The
separate local check cuts away the surrounding lid and moves one wall
outward. A 2 mm displacement at Cove's catch clears the first degree
of lift. On Rail about 1 mm can clear the first 1.25 mm of upward
movement. At 4 and 7 mm of lift, a 1.5 mm spread still catches and
2 mm clears the isolated edge. These are imposed displacements at selected poses. A locally
free corner need not lift the entire lid. The force, actual deflection,
rack, skirt spreading and recovery are unknown. The assembly and use
guides deliberately show these parts in different states.

For the split pins, closing each half of a circular barb 0.42 mm still
left 0.38 mm³ outside a 4.16 mm bore. Two flats let the tip clear this
round gauge while retaining 0.26 mm between the two legs. The relaxed
tip projects beyond the bore. Both installed pins resist a rigid 1 mm
outward move. Root strength and whether the tips actually return after
insertion are unresolved. Keep exposed fork slots clear when cleaning.

## First print and test procedure

**On hold for both trials and both cases.** These steps describe the
smallest tests that would inform a later revision if released. Neither
plate can establish complete-case retention.

1. Use the full-size grip section on the selected trial bed. Keep its
   flat foot supported. Try a straight part of the unpowered handle.
   Stop for a marked surface, whitening or excessive force. Check that
   the V contacts the handle and the arms return on removal. Do not
   infer seating from a loose neck.
2. On Cove, keep the halves flat. Interleave the three ears and press
   the split pin through from the outer ear. Stop if the split stays
   closed or the pin can back out. Fold the short frame. Try opening
   it gently with the button untouched, then press and lift. The short
   frame preserves the hinge-to-catch distance. It moves one hinge in
   line with the catch and changes the torsional restraint.
3. On Rail, stagger the two track sections by 30 mm, lower the cover
   strip and slide right. Verify return of the button, retention on
   direct lift and resistance to sliding left until pressed. Listen
   for scraping. This strip has only one tooth pair. It omits alignment
   across the tray, five pairs, the finger loop and full panel warping.
4. Any split, sticking or uncommanded opening rules out that interface.
   A promising local result would still require full-width restraint,
   both hands through release and regrip, a loaded push at each corner,
   inversion over a padded surface, wet handling and repetition. Check
   that the bristles stay clear and the brush stays off. Inspect for
   toothpaste transfer. Keep all earlier failure reports in scope for
   the decisions they actually tested.
