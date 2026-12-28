# Catching the ring with the phone still in a pocket

[Print and assemble](../README.md) · [Rebuild the checks](build.md) · [Print history](../../pixel_grip/feedback.md)

## Why keep a gap?

The phone can move away as the middle finger comes down from the USB
end. Pocket fabric can hold a freely hinged loop against its lower stop.
A flat rim gives the finger very little leverage there. The owner likes
a loose folding action and could already live with the old ring opening.

| Approach | Pickup under pressure | What goes on the phone |
| --- | --- | --- |
| [Detachable grip](../../pixel_grip/README.md) | A finger can find the loop, but the assembly felt bulky | Separate seat, cover and lock. Removal clears the back. A prior lock could let go. |
| Recessed tab or textile loop | A deliberate edge lift or slide works better with the other hand available | Thin when closed. A simple strap fixes the grip direction. See [Snap Grip's opening gesture](https://ohsnap.com/pages/how-to-use-snap-grip-tutorial) and [Peak Design's loop instructions](https://manuals.plus/m/280be83039c3dcd5d1a6e4faf26672a297160dc3f8b9e4b17bc965b0cd126d8c). |
| [Inset hoop with a TPU spring](https://github.com/arthow4n/vibe-modelling-3d/tree/31582d02047809b909b62b858898ccf498ed7d8c/model/pixel_pocket) | Opens in the free pose. A pocket can hold it shut just like an accessory. | 4 mm back, flush under pressure, loop 16.85 mm proud when free. Do not mix parts. |
| Raised hoop on a broad inside flange | A rigid stop keeps a starting gap. Fabric, a thick finger or a bad angle can still block entry. | 3.4 mm back, no release, 360° turn. A flat accessory stands off. |

For a sense of scale, approximate the two old spring arms as cantilevers
11.2 × 3.4 × 1.2 mm, deflected 3.3 mm. At 34 MPa, twice 3EIδ/L³ acting
5.1 mm from the shaft is about **0.034 N** at a 35 mm lever. Even several
times this would be easy to flatten. The estimate ignores large deflection
and uses the [PolyFlex TPU95 printed tensile modulus](https://polymaker.com/wp-content/uploads/lana-downloads/PolyFlex-TPU95_TDS_EN_V5.4.pdf#page=3)
as a scale only. No spring force or pocket pressure has been measured.

## Where a finger can get in

The [assembly check](../fit.py) threads the U through the disc before
inserting the key. It checks eight fold angles between **5.85°** and
**76°**. Both feet take contact at the lower end and both heel stops at
the upper end. A 0.35 mm sideways shift meets a bearing at three sampled
angles. The shaft is integral. There is no pin to walk out or swivel
position that unlocks it. The joint may still gain play as it wears.

Pressing on the curved end levers the shaft upwards. With its upper
corner 0.001 mm below the roof and centred laterally, the feet interfere
at 4.2° and clear at 4.4°. That puts the underside tangent near **7 mm**
above the back, compared with **7.65** at the centred lower stop. The
curved rim lets a round pad contact it from below and start a lift
before the full finger fits. Compliance, print variation, friction and
the moving phone are absent from this calculation.

[Slide a rounded pad](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#entry) along the case at 0.04 mm clearance.
The table gives opening moment in N·mm per newton of frictionless normal
force on the first contact. The angle across the top is how far the
curved end has turned away from the approaching finger.

| Pad and lower stop | Facing finger | 45° | 90° | 120° | 180° |
| --- | ---: | ---: | ---: | --- | --- |
| 7 mm radius, centred | 13.13 | 7.47 | 0.41 | fixed part | shaft |
| 7 mm, pressed to 4.4° | 10.12 | 5.91 | 0.39 | fixed part | shaft |
| 9 mm, centred | 5.51 | 1.86 | −1.65 | fixed part | shaft |
| 9 mm, pressed to 4.4° | 2.95 | 0.26 | −1.66 | fixed part | shaft |

There is no nail on this probe. With a 0.5 N fabric load at the arc
about 35 mm from the shaft, a 7 mm pad facing the pressed loop would need
roughly 1.7 N of contact force even before friction. Broadside contact is
much worse. For the 7 mm pad, moving the track 12 mm towards the arch
at 90° raises the centred result from 0.41 to 4.30. At 20° of opening a
head-on pad can pass underneath all the way to the axle. A negative lever
pushes the ring towards the feet. **A straight slide cannot be relied on
from every direction.**

The [first-contact sweep](../access.mjs) stops at the first part the
pad meets in 3D with the ring at 4.4°. Compare [the end of the loop](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#entry)
with [a broad pad pushing sideways](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#entry&variant=1&at=90).
Choose either 12 mm offset to see how the first encounter changes.
The mirror half of the turn swaps the two paths. The illustrated
finger shape is a round probe. This comparison stops before the finger
curls or imparts rotation to the carrier.

Raising the hinge while flattening the hoop is a poor trade for the
broader pad. In a ring-only comparison at a similar peak height, a
1.35 mm higher shaft with a 3.6° resting angle changed the 7 mm pad's
broadside lever from 0.41 to 1.70. For the 9 mm pad the broadside result
was still negative (−0.46) and the head-on lever fell from 5.51 to 4.07.
It would also make the bearing a higher obstacle on the reverse approach.

The [articulated hand](../hands.mjs) follows 20 sampled poses on each
of four paths. Straight and ±22° approaches include one where the loop
starts 24° across the finger and the finger sweeps sideways 8 mm. With
the hinge first, the pad climbs over it, drops into the opening, then
hooks the underside from inside at the far end. Splitting the original
bridge left room to drop the tip between the supports. The hand surfaces
and finger primitives clear the assembly at the samples. These are
prescribed movements. A print has to show if they happen naturally,
particularly without another hand holding the phone.

The WebXR skin can sit several millimetres above the contact model at
the tip. For the [sliding pad](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad) below, use a round,
horizontal end at 0.04 mm above the back. At each position solve for
the lowest clear opening angle against the centre section of the loop.
The 14 mm pad first touches after 10.54 mm and the ring opens to 17.73°.
For 18 mm the corresponding values are 8.18 mm and 25.55°. Travel starts
40 mm short of the pivot, with the arc towards the USB end. This 2D
calculation omits off-centre contact and uses the centred lower stop.

<img src="../entry.svg" width="510" alt="The rounded pad slides from the left towards the camera, catches the curved underside and slides beneath it.">

## What carries the phone

<img src="../joint.svg" width="570" alt="Top cut through the green bearing, cream axle and orange key. Bottom cut through the loop resting on a rigid foot. At the left, the flange overlaps the dark TPU ledge.">

The load goes through the two hoop legs, shaft ends, bearing roofs and
carrier to a **65.2 mm diameter flange** behind the flexible case. The
back is 0.36 mm of loose TPU shield, 1.40 mm of PETG flange, 0.16 mm
of axial freedom and 1.48 mm of TPU ledge. The hard key closes both
bearings. The installed phone supports the shield and keeps the key in.
The outside disc is 49 mm across. Its structural shoulder overlaps the
ledge by 7.86 mm radially before rounds. The three slits end inside a
continuous outer band. There is no small TPU snap carrying the phone.

A soft lip can still stretch or roll. The [226 g phone](../../pixel_11_pro_xl/README.md)
plus 48.35 g of sliced material would weigh about 2.7 N. An illustrative
sideways 8 N tug 40 mm out makes a 320 N·mm moment. Reacting that across
60 mm puts about 5.3 N on one side in addition to direct forces. For a
10 mm wide strip of 1.48 mm TPU at an assumed 15 MPa, the cantilever
estimate 4FL³/(Ebt³) gives 0.35 mm bending at 2 mm effective reach.
At 4 mm it gives 2.8 mm, already outside the small-deflection model.
Real contact spreads around the flange and shifts towards its edge.
Peeling under an oblique pull, layer separation and loss of case retention
need testing over padding. Inspect the tall bearing roots after twisting.

Three 1.32 mm thick curved pads have 0.16 mm radial interference. The
rest of the circular mouth clears by 0.24 mm. The empty 1.25 mm slots
let the pads yield. CAD finds just three small overlaps at both ends
of axial travel. This is an attempt to take up swivel play independently
of folding. A dimensional change of only 0.16 mm could remove all pad
preload. Surface texture, compression of the shield, grit and creep can
dominate drag. Check it again after repeated rotations and a night at rest.

## Can the thumb move freely?

The [right-hand reading pose](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#hold) curls the middle
finger over the hinge, with the three other fingertips closer to the
back than in the [first reach study](https://github.com/arthow4n/vibe-modelling-3d/blob/4acf1b5331fe241b14ae39201d101151381efab1/docs/objects/pocket-use.mjs).
The loop settles at 67° in this pose. In one hand model the index, ring
and little fingertips start within 0.2 mm of the back. The separate skin
mesh has larger gaps there. Check balance with both approximations.

Exclude central screen contacts to free the thumb. Apply 2.7 N near
the centre of the phone in six directions, covering portrait, a 37°
lean, both landscape orientations and the screen up or down. Allow
both joints to turn freely. The [calculation](../balance.py) asks if
some combination of forces from the [nearby hand surfaces](../balance.mjs)
can balance forces and moments when the initial gaps can close locally.

| Gap allowed to close | Skin, μ 0.25 | Skin, μ 0.50 | Contact shapes, μ 0.25 | Contact shapes, μ 0.50 |
| --- | ---: | ---: | ---: | ---: |
| 1 mm | 0 of 6, one unresolved | 4 of 6 | 0 of 6 | 0 of 6 |
| 2.1 mm | 6 of 6 | 6 of 6 | 0 of 6 | 3 of 6 |
| 2.6 mm | 6 of 6 | 6 of 6 | 6 of 6 | 6 of 6 |

These are counts of possible static balances. Both friction coefficients
and all closures are assumptions. The model lumps the weight onto the
phone and caps individual sample normals at 12 N and bearing reaction
components at 60 N to bound the search. It allows contacts to close
independently. The hand may be unable to make all of them at once.
The result gives little confidence in a very loose hold. Over padding,
try lifting the thumb away, rolling into landscape and releasing the
side buttons without tightening the grip.

## Where the bulk went

[Integrating the closed surfaces](../bulk.mjs) clips each grip mesh to
the case back and sums signed volume above that plane. It excludes the
shell and camera, and includes the old dial and cover. Both cases are
in their illustrated folded poses. These are geometric volumes, without
infill corrections.

| Grip | Above the back | Above 3 mm | Above 6 mm | Screen rim to highest point |
| --- | ---: | ---: | ---: | ---: |
| [Guarded dial](../../pixel_grip/case.md), lowest pose | 5.11 cm³ | 1.98 | 1.39 | 24.1 mm |
| Two feet, centred shaft | 2.78 cm³ | 1.94 | 1.21 | 23.9 mm |

The base accounts for most of the reduction. Peak thickness changes
little against the earlier best pose and can vary with clearances.
The [old Q2C layouts](../../pixel_grip/print.md) needed 57.31 g with
temporary pieces. The new full pair needs an estimated 48.35 g with
brim. Neither figure measures the assembled case.

## Placement, protection and the back face

The 162.7 × 76.5 × 8.5 mm body follows the [published dimensions](../../pixel_11_pro_xl/README.md).
The centred swivel is 19 mm below the midpoint. The 12 mm hinge offset
keeps the loop's sampled 22.84 mm sweep inside the carrier face. In
both modelled reading hands the thumb pad reaches within 0.07 mm of
the nominal screen, about 20 mm below its centre. Hand size, balance
and one-handed photography need trying. The [wide and ultrawide view
estimates](../../pixel_grip/camera.md) with pupil 1.5 mm below the
island remain clear of the trim, both reading hands and ring in the
sampled folds and 15° rotation steps. Lens locations remain estimates.

Keep the 2 mm corner walls, 1.50 mm screen lip, 1.44 mm return and
0.05 mm body allowance. Later feedback gave little reason to tighten
them. The split rocker and power pads use 0.76 mm diaphragms and
0.22 mm air. The separate trim starts 0.85 mm outside the nominal
island outline and stands 0.90 mm above it. The installed guard clears
the reference phone by at least 0.50 mm. The low USB sill sacrifices
some centre protection to avoid trapped supports. Minimum nominal
margins are 0.40 mm with a shifted 14 × 8 mm plug, 0.62 mm on the
lower sound slots and 0.67 mm at the top mic. Try the owner's actual
cables, both ends, button release and corner retention.

A [56 mm diameter flat charger face](https://store.google.com/gb/product/pixelsnap_charger?hl=en-GB)
centred on the body meets the folded assembly 8.96–10.53 mm above
the back in 5° swivel steps. Shifting that gauge ±5 mm along the phone
still gives interference. So do a 40 mm disc and a 65 × 100 mm rectangle
centred 15 mm below mid-height. The actual coil centre is unknown.
Clearing a 28 mm radius plus the 22.84 mm loop sweep in all directions
would put the swivel over 50 mm below centre, leaving insufficient
room for this flange, moving the hinge near the bottom and still
obstructing a long power bank. This version prioritises pocket pickup.
There is no claim of magnetic attachment or charging.
