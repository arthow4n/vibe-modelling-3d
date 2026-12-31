# Why the grip loads from inside

[Arc](../README.md) · [See the two cuts](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#lift&at=50&detail=1) ·
[Feed the bow](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc-aa5ce597e6ed.html#view=hoop&sample=15) · [Test before carrying](../README.md#first-test)

**The handset can close the bearing.** It stays in the case during use.
That lets the opening for assembly face the glass, where the flat cover
can block it. Nothing has to open, spread or unscrew to swing or turn.

## What changed the design

The [printed Glide](../../pixel_three/README.md#glide-print-feedback--2026-12-30)
felt loose and the owner rejected the stability of its 1.75 mm filament
axle. There was no reported fracture or measured load. The R2 steel pin
and R3 fasteners were never approved or tested. R3 was declined in
design review on 30 December 2026. A separate lock to keep an empty
case together would add work with little benefit here.

| Approach | What made it attractive | What decided it |
| --- | --- | --- |
| Interlocked cones printed in place | Two parts and no later insertion | [The owner's P5 print](../../pixel_11_pro_xl_case/notes/checks.md#what-the-p5-print-changed) had play with 0.70 mm radial and 0.60 mm end clearance. Closing that gap trades play against fusion. The tapers can also spread the ears under load. |
| Side snap with printed pins | A real [drill-bit box design](https://cults3d.com/en/3d-model/tool/snap-hinge-tool-drill-bit-box-no-supports-no-hardware) prints pins and slotted seats separately, then presses them together. | The same mouth can reopen under a sideways pull. The box is an assembly example, with no evidence for a phone load. |
| Flexible strap through slots | No bearing at the finger | A flat strap still needs purchase, and a turning ring would twist the strap or need a swivel. Recovery and creep would set the opening. |
| **Two short ends under solid arches** | Print the bow flat, load it from inside and close both seats with one cover. | A continuous shoulder also holds the swivel. It costs a cover and requires a flat, backed stack. Each bearing can be inspected before closing. |

The [BOSL2 hinge examples](https://github.com/BelfrySCAD/BOSL2/wiki/hinges.scad)
illustrate the need for relief around moving leaves. Here a full bar
across the centre would raise the charger contact and close the finger
path. Two short pivots leave both regions open. A low approach on an
early layout crossed the USB web. Raising the finger could drive the bow
shut. The present opening extends through the back to a **0.60 mm**
cover and leaves a rounded edge to hook. [Hand comparisons](handling.md)

## Two different fits

Dimensions in millimetres. Look at the back with the camera up (+Y).
The glass is at Z 0. The swivel is 27.30 below centre and the hinge
is 28.65 below centre at Z 3.10. The straight parts of the bow leave
25.2 inside. From axis to inside of the crown is 24.4. The end curves
reduce the usable rectangle.

![Right edge of the case. The orange line shows the outline of each loose TPU contact over the fitted cross section.](../../../docs/images/arc/seat.svg)

The [cut](../seat.mjs) is 51 mm towards USB. It uses the two rim
surfaces in the assembly review, undoing the temporary stretch first.
The loose rim overlaps the intended seat. The solid colours show the
assumed final fit.

| Fixed when installed | Intended constraint | What to feel for |
| --- | --- | --- |
| PETG back in the TPU rim | Rim overlaps about 3.35 at each long side. Eight 6.6 mm wide lands squeeze 0.12 into the edge. Elsewhere the side gap is 0.05. The rear return sits directly on the 3.40 back. | No edge rocking or click. Only the local soft lands should yield. |
| Handset against the rigid back | The screen return overlaps by 1.44. Four TPU ramps meet the rolled edge. The loose ramps extend 0.08 past the tangent in the thickness direction. | The lip comes back all round. The dummy cannot click up and down. |
| Cover in the case | The 0.60 cover sits flush against the glass. Its tongue fits the scoop with 0.15 edge clearance. | The cover stays level. Stop if a bulge, grit or a curled edge could press the glass. |

| Free to move | Nominal space | What keeps it in |
| --- | --- | --- |
| Swivel in the back | 0.17 radial at Ø49.20. 0.22 around the Ø57.20 foot. 0.20 **total** axial float. | A 1.20 flange sits behind a 1.40 continuous lip. Radial overlap is 3.83 before edge breaks. |
| Integral Ø4.60 pivot ends | 0.20 each side at the walls, 0.18 each side of the arms and 0.32 beyond each tip. Each end extends 4.82 into its seat. | Two closed roofs and blind ends, a central bridge between the heels and the backed cover below. |

These are CAD choices. For example, 0.10 growth on each of two
opposing surfaces would consume a 0.17 radial gap. Losing 0.12 from a
soft land or shrinking the deck can remove its squeeze. Printed dimensions,
wear and heat can change both. The [commanded path check](print.md)
finds tighter local limits than the nominal ones.

The unmodified screen lip left about **0.16 mm** for the dummy to
rise off the cover. Four 6.6 mm ramps meet the curved shoulders on
the long sides, 51 mm either side of the midpoint. With a 1.5 mm
edge radius, the loose ramp has 0.057 mm normal interference. The
fitted one touches. Moving the dummy 0.01 mm away from the back in
that state cuts 0.036 mm³ into the lip. The radius matters. At a
1.25 mm roll the intended 0.08 bias becomes 0.23. At 1.75 it becomes
a gap of 0.07. This assumes the same overall width and thickness.
Check the dummy at the edges as well as across the flats.

## Assembly and motion

[The assembly calculation](../arc_guide.py) checks the earlier parts
against the moving print at each sampled position. It prescribes the
path. The operator holds the stack until the rim goes on.

- The six case steps use 13, 45, 11, 15, 21 and 10 positions. The
  four trial steps use 13, 45, 11 and 9. All intended samples passed.
  The bow goes through the slot at 65° to the plate before it folds.
  An [upright insertion](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc-aa5ce597e6ed.html#view=hoop-trial&sample=7)
  first intersects at sample 4 and reaches 173.83 mm³ at sample 7.
  The wrong path ends in a good seat, so the endpoint alone is misleading.
- A rigid rim 6 mm above its seat would intersect the dummy by 876 mm³.
  The assembly shows a **prescribed** 6% opening across and 2.8% along
  the loose TPU band, followed by a fitted shape. The eight side pads
  yield to the rigid back and the four front ramps meet the dummy.
  Their intended overlaps before fitting are 12.33 and 0.82 mm³
  respectively. This is a prescribed change of shape. Fitting effort,
  corner rolling, button feel and recovery are unknown.
- [The CAD sweep](../fit.py) substitutes a full circular collar for the
  fixed back, filling the scoop and the index lines. This encloses more
  material in the swept region. The opening shrinks another 0.17 mm
  radially and 0.10 mm axially to allow the disc to shift. The cover
  is checked separately. Every swivel direction then sees the same
  obstacle. At each angular interval centre the solid distance to seat and collar must exceed
  the maximum chord travel of any bow point to either endpoint, plus
  0.001 mm. The bounding radius is 28.95 mm. The [result](fit.json)
  covers 0–130° in 256 intervals with the pivots centred in the
  swivel. The smallest remaining bound is 0.052 mm. The cover stays
  at least 0.10 below the heels for those angles. The tests at −2°
  and 160° deliberately hit the hub.
- **Lift before turning.** The printed parts have play at both axes.
  In a separate check, close the collar by 0.45 radially and 0.20
  axially to include additional pivot motion. Space to the lip falls
  to 0.002 folded, then rises to 0.31 after just 1° of lift. The
  heel could already be on the cover at that displacement. With only
  the disc allowance, half a degree below the folded position also
  hits the collar. Stop at resistance. Tilt, compliance, friction and
  actual print error can all change the stops.

### Will it stay parked?

It can turn without unlocking. With the phone on its long edge,
the folded PETG swivel and bow weigh about 0.076 N together and
their centres of mass give up to **0.093 N mm** of gravitational
torque. If only their weight bears on the 24.6 mm cylindrical wall,
an effective friction coefficient around 0.05 could balance it.
There is no detent. A pocket can push harder, and the disc can
drift. Check the marks again before reaching low. The
[hand check](handling.md#if-the-bow-has-turned-away) tests one reset.

## Can one side withdraw?

[The solid checks](../loads.py) put 1.90 mm radius spheres **inside**
the actual bow at X ±19.50 and ±14.75. They rotate with the pivots.
The blind walls, roof and supported cover constrain the outer pair.
While both centres are still under their roofs, Y travel each way is
at most 0.60 and the floor allows another 0.10 as the disc rises.

At the first possible exit the two outer centres would have to fit
between the inner edge of one roof (17.18 from centre) and the far
wall less a radius (22.32 − 1.90). Even allowing the maximum Y and Z
differences, the X projection of their 39 mm separation is **1.36 mm
too long**. Rotation of the complete swivel leaves these dimensions
unchanged.

A flexible U can pinch inwards. For straight inward travel, raising
the inner sphere as far as the roof permits still brings it against
the central bridge after 0.50 mm. The outer centre needs 2.32 mm to
leave the seat. The [sensitivity table](loads.json) moves each wall
out and shrinks each sphere by up to 0.20 mm. Even there the rigid
span is 0.69 mm too long, and single-side inward contact occurs at
1.23 mm against 2.12 mm needed. This is a geometric screen. It does
not rule out a twisted arm, a cracked roof or a cover peeling away.

A full annular strip at radii 25.5–26.5 was checked inside the flange,
cover and back lip, including the USB side. With flat backing and the
strip under the lip, 0.20 axial room over a 52 mm span permits about
0.22° of tilt. With 0.60 total room this becomes 0.66°. Flex of the
thin sheet, the plate or the TPU can increase the actual motion.

## Follow the load

A finger loads the curved bow, both arms, then the short pivots and
their roofs or sidewalls. The disc spreads load into the back lip.
The back bears against the soft rim, which returns over the front.
Side pull can concentrate load at one edge. The finger also applies
a moment to an off-centre case. The [grip balance](handling.md) includes
the case weight and both free axes.

The CAD solids occupy about 50.29 cm³. Taking 1.30 g/cm³ throughout
and a 226 g reference gives about 291 g assembled. The comparison
below uses **2.943 N**, the static weight of 300 g. It is not a rating.
The [section calculation](loads.json) uses the actual rounded profiles.

| Location | Comparison | Nominal stress, MPa |
| --- | --- | ---: |
| Rounded crown, 11.87 mm² | Centre force on a 29.6 mm simply supported span | 3.01 |
| Pivot end, 16.24 mm² | Half load at seat centre, then full load at one tip | 0.76 / 2.34 |
| One arm | Direct pull with eccentric bearing, then jam across the bow | 2.16 / 10.61 |
| Roof across the 5 mm seat | One side takes all, spread across 4 mm at 1.90 thickness | 1.53 |
| Narrow roof contact | Only 1 mm wide, eight 0.20 layers, then one lost | 8.62 / 11.26 |
| Flange and lip | 6 mm wide cantilever sector and 2 mm lever | 4.09 / 3.00 |
| Damaged flange edge | 3 mm width, 3 mm lever and 1 mm thickness | 17.66 |

The pivot's smaller bending section modulus is 9.06 mm³, about
17 times a solid 1.75 mm round. This compares geometry only. At a
conditional 1.7 GPa modulus the short tip calculation gives about
0.011 mm deflection. The first 1.40 roof gave 15.33 MPa in the narrow
case after losing a layer. At 1.80 the Q2C paths sometimes had only
seven layers. Raising the top by another 0.10 to 1.90 leaves eight
or nine at the sampled stations after matching the two [bed
layouts](print.md#measured-from-the-commands). The arches stand just above the
folded bow. The blind wall measures 2.21 at the checked line.

The [Prusament PETG sheet](https://storage.googleapis.com/prusa3d-content-prod-14e8-wordpress-forum-prod/2024/10/e525c593-prusament-petg-technical-data-sheet.pdf)
lists 1.7 GPa in one printed orientation, 47 ± 2 MPa tensile yield
and 18 ± 3 MPa interlayer adhesion in the maker's tests. The last
figure is close enough to the damaged edge example to make a one-sided
pull a concern. These different tests do not supply allowable stresses
for the owner's spool. Printing the arms and journals flat keeps their
long paths in-plane. Roof bridging, layer separation at the flange,
voids, seams, root stress, TPU peel and repeated loading could govern
well before an ideal beam fails. Inspect the layer joins and **use an
independent catch**.

### What the soft rim has to hold

Consider the same 2.943 N pulled straight out at the hinge, with
the dummy independently restrained. The actual rear overlap at
the four seats after edge breaks is about 3.10 mm by USB and 2.00
by the camera. Split the load left and right, then balance moments
between those stations. The 45° faces try to spread the lip with
1.15 N at each USB seat and 0.32 N at each camera seat if friction
is ignored. The larger normal force is 1.63 N. Concentrating the
whole reaction at one seat would give 4.16 N normal before allowing
for the moment. No measured TPU recovery or peel strength is available.
Check all four contacts before and after the caught dummy test.

## Folded accessories

**Rejected in design review, 30 December 2026.** The owner identified
a tipping risk with a flat power bank on the folded grip. There was no
reported print. Skip Arc. The [earlier test](../../pixel_three/notes/design.md#how-the-three-grips-compare)
included complete flat faces and off-centre support. The disc check below
only asked whether an aligned small face could reach the back.

At the proposed 3.40 mm plane, a 65 × 100 mm rectangular gauge
intersects the swivel by 432.07 mm³ even with the marks aligned.
Centred on the body it also overlaps the bow by 555.69 mm³, the rim by
728.04 mm³ and the nominal camera by 248.38 mm³. Moving 15 mm towards
USB still leaves 915.33 mm³ through the bow. At the true first contact,
7.50 mm above glass, both arch tops lie on the USB side of either load
centre. A flat face balances on neither. The gauge is a comparison
envelope. The owner's power bank dimensions are unknown.

The [repeatable check](../../../product_verification/acceptance.md#repeat-the-comparison)
clips the installed solids to each complete face at 0°. The signed
support margins at the two flat arch tops are **−24.89 mm** centred
and **−9.89 mm** towards USB. Even counting the whole rounded shoulders
up to Y = −23.75 mm leaves both centres unsupported. This is a rigid
centre load with no magnetic preload. The old Ø56 disc still clears.

## Whole case

The [reference and uncertainty ranges](../../pixel_11_pro_xl/README.md)
come from a reconstructed enclosure. One revised end was tried. Which
end is unknown. The complete device, camera flare, screen protector,
speaker path, lens field and button movement remain unverified.

| Installed check | Minimum remaining CAD space |
| --- | ---: |
| Upper mic, 4.1 × 2.9 gauge | 0.67 mm |
| Lower audio openings, 12.7 × 3.6 each | 1.35 mm |
| USB housings 12.35 × 6.5 and 14 × 8, including shifted samples | 0.81 / 0.60 mm |
| Camera capsule against both openings | 0.27 mm |
| Camera guard above a 4.60 high island | 0.60 mm |
| Screen below the planar front return | 1.50 mm |

The USB samples include ±0.9 lateral and 0.6 towards the back.
Eight camera envelopes combine ±1 in width, ±0.8 in height and ±1
from the top at 0.7 lateral displacement. Left and right have the
same opening. The soft surround is 5.2 above the back glass, with
a 0.76 flare. At rest on a flat rear surface the tangent from the
arches to the far rim inclines about 1.23°. The lens envelope clears
that plane by 0.90 mm. The folded bow clears by 0.78. This assumes
a centred grip and rigid parts. Try tapping the corners with the dummy.
Check the split TPU keys individually, including both ends of volume.
Their 0.22 nominal initial gap is smaller than the uncertainty in key height.

The folded assembly is **17.50 mm** overall. The [earlier proposals](../../pixel_three/notes/design.md)
put the original Glide at 16.10. The extra 1.40 buys solid bearing
roofs and a soft rim around a rigid back. The two index lines make
the charging position repeatable by eye.

[Google's charger](https://store.google.com/gb/product/pixelsnap_charger?hl=en-GB)
gives the 56 mm disc size. At an assumed body centre, the flat gauge
rests on three plate regions around its centre, 3.40 above the glass.
The swivel clears by 0.20 at nominal alignment, also at the sampled
1 mm offsets. At 5° off the marks the gap falls to 0.048. At 6° the
[red gauge](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-arc.html#mount&at=6) overlaps by 0.47 mm³. A 2 mm shift
towards USB also collides. Axial float, wear and print error matter
even when the marks line up. There is no added magnet. Keep charging,
magnetic holding and vehicle use outside the trial. Follow
[Google's safety guidance](https://support.google.com/product-documentation/answer/17033799?hl=en).

## Recheck the geometry

From the repository root, run the two numerical checks separately.
The assembly review also includes the intentionally blocked path.

```sh
./execute.py --threads 1 model/pixel_arc/fit.py
./execute.py --threads 1 model/pixel_arc/loads.py
./evaluate_model.py model/pixel_arc/arc_guide.py --views none --compare all --summary
node --test tests/pixel-arc.test.mjs tests/arc-browser.test.mjs
```

[Grip and camera studies](handling.md#reproduce-the-study) · [Print beds and paths](print.md#reproduce-the-checks)
