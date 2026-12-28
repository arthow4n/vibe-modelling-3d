# The hinge and the swivel share a centre

[Print and assemble](../README.md) · [Rebuild the checks](build.md) · [Print history](../../pixel_grip/feedback.md)

## Why this position?

The owner's [54.67 and 37.11 mm readings](../../pixel_grip/feedback.md)
ran to the near edges of a small circular pivot. The centre lies about
one pivot radius further in from each outside edge. In the two reference
photos the pivot is close to the phone centreline and roughly 37% of
the way up the installed case. Perspective, the different case and an
unknown pivot radius rule out a precise transfer.

In a first flat layout the carrier turned at the phone centre. Moving
it 10 mm towards USB improved reach and the estimated camera view.
But the hinge sat 14.5 mm away from the turn axis. That moved the
finger around a **29 mm circle** with the ring upright. The reference
photos and the owner's concern about that movement changed the joint.

The new hinge pin crosses the turn axis on the centreline, **21 mm
towards USB** from mid-height. The shared centre stays 62.4 mm from
the bottom, 40.3 mm from either side. The curved end now sweeps out
to 30.46 mm when down. A wider buried flange, an opening through part
of the raised rim and a slightly shorter D make room. The opening
measures 24.7 mm across and 23.84 mm along the centreline. The two
short shelves were pulled back so they clear a roughly 23.8 mm round
gauge in the opening. The outside has no release or exposed key.

The [first shared pivot](https://github.com/arthow4n/vibe-modelling-3d/tree/f7fd05368dd3c0809c0c6bfdefe1ab669b480c2f/model/pixel_pocket)
left a second, unused opening. Closing it and fitting the recess to the
D adds 4.93 g to the solid PETG plate without raising the face. The two
rounded stops hide under the band. A 0.40 mm floor closes the well
except under the moving barrel, where the shield is just below it.
There are no exposed ribs. The hinge and circular running seam still
need occasional cleaning. Lift the band to sweep lint out of the well.

## What the alternatives cost

| Approach | Pickup under pressure | What goes on the phone |
| --- | --- | --- |
| [Detachable grip](../../pixel_grip/README.md) | A finger can find the loop, but the assembly felt bulky | Separate seat, cover and lock. Removal clears the back. A prior lock could let go. |
| Recessed tab or textile loop | A deliberate edge lift or slide works better with the other hand available | Thin when closed. A simple strap fixes the grip direction. See [Snap Grip's opening gesture](https://ohsnap.com/pages/how-to-use-snap-grip-tutorial) and [Peak Design's loop instructions](https://manuals.plus/m/280be83039c3dcd5d1a6e4faf26672a297160dc3f8b9e4b17bc965b0cd126d8c). |
| [Inset hoop with a TPU spring](https://github.com/arthow4n/vibe-modelling-3d/tree/31582d02047809b909b62b858898ccf498ed7d8c/model/pixel_pocket) | Opens in the free pose. A pocket can hold it shut just like an accessory. | 4 mm back, flush under pressure, loop 16.85 mm proud when free. Do not mix parts. |
| [Tilted ring with rigid feet](https://github.com/arthow4n/vibe-modelling-3d/tree/59e79b1a7a6909e0ed53e76e6ecb2277b7b20b29/model/pixel_pocket) | Room for a straight slide, still vulnerable to a bad approach | The owner rejected the fixed tilt and exposed U-shaped key. Even at rest it blocked a flat face. |
| Level ring on a central pin | Reach into the opening or hook under a partly open curve. First lift still needs a print. | The ring shares a plane with its carrier and can stay installed. It takes some of the contact load. |

For a sense of scale, approximate the two old spring arms as cantilevers
11.2 × 3.4 × 1.2 mm, deflected 3.3 mm. At 34 MPa, twice 3EIδ/L³ acting
5.1 mm from the shaft is about **0.034 N** at a 35 mm lever. Even several
times this would be easy to flatten. The estimate ignores large deflection
and uses the [PolyFlex TPU95 printed tensile modulus](https://polymaker.com/wp-content/uploads/lana-downloads/PolyFlex-TPU95_TDS_EN_V5.4.pdf#page=3)
as a scale only. No spring force or pocket pressure has been measured.

## Where a finger can get in

<img src="../entry.svg" width="424" alt="The finger comes from the USB end at left, enters the well and curls towards the curved end. The pale area is a round pad estimate.">

The dark outline and the pale 14 mm pad represent the same finger on
the same bones. There is 1.6 mm under the unsupported band and 3.8 mm
from the face to the floor. Round 14 and 18 mm [test pads](../access.mjs)
can use that full depth inside the D. Both stay on top of the closed
face behind the hinge.

A straight shove can still press the loop shut. Advancing those round
pads towards the curve, 0.18 mm above the floor, gives a closing moment
at first contact. In this rigid model even the best direction of friction
needs a tangential force of at least 69% or 89% of the normal force
respectively just to balance it. A real pad can flatten, catch the
rounded underside and curl. The first few degrees of lift need a print.

The [hand study](../hands.mjs) samples 20 poses per path. Two start
flat with the hinge nearer the USB end. Two start at 20° with the
curved end nearer. The wrist reaches from USB, straight or diagonally
at 22°. An early mirrored diagonal struck the case with the little
finger. The illustrated approaches clear with both skin and finger
primitives at the samples, sometimes by very little. These imposed
motions cannot establish purchase, catch rate, fabric load or effort.
Try other angles, especially a side-on approach. The phone can slide
away while the hand is still looking for the opening.

## What carries the phone

<img src="../joint.svg" width="600" alt="Along the filament pin, then through a leg at its shelf. The green flange extends behind the dark TPU ledge.">

The printed ring transfers pull to a continuous 1.75 mm PETG filament
pin. The pin bears in PETG at both ends. The 2.22 mm bores give 0.235 mm
nominal radial clearance at the round sections. The leg ends have 0.46 mm
lateral room. A 60 mm pin centred between the bearings extends about
12.9 mm into each. Even when one end reaches the nominal case mouth,
about 11.7 mm remains inside the far bearing. A soft case can give,
especially under peel. Recheck pin position and rubbing after use.

With the pin centred, the [CAD checks](../fit.py) find contact at the
shelves at 0°, clearance through 105° and contact with the wall by
110°. The heel comes within 0.23 mm of the shield early in the stroke.
Play can bring them together. Check the replaceable shield for scuffing.
An upright or over-centre ring can need a nudge before a flat face seats.

The 3.40 mm back contains a 0.36 mm shield, 1.40 mm flange, 0.16 mm
axial play and 1.48 mm continuous TPU ledge. The hidden flange is
72.8 mm across. Radial overlap is 5.16 mm before edge rounds, about
4.73 mm at the small relief by the curve. A phone or a rigid trial
backer limits inward motion. Pull outwards loads the flexible lip.
Three pads rub on the buried rim with 0.10 mm nominal radial overlap.
The 1.15 mm relief slots behind them start above the continuous ledge.
The other surfaces have clearance. Texture, printing error or creep
could consume the entire pad preload. Test turning drag separately
from folding friction, including after a night at rest.

A 226 g phone plus the full plate estimates weighs about 2.69 N.
Nominal double shear on the pin at 2.7 N is 0.56 MPa. At an illustrative
8 N tug it is 1.66 MPa. Applied sideways 30 mm above the pin, that tug
can also impose a 240 N mm bending moment on the assembly. These are
load scales. They omit pin bending, local bearing stress, layer splitting,
dynamic shock and soft lip deformation. No strength rating follows.
A peeling corner or a torn case can release the phone with the pin intact.

## Can the thumb move freely?

The [holding study](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#hold)
turns each hand 40° around the single pivot with the loop open 95°.
The thumb lifts and returns about 11–12 mm to one side of the centreline,
27 to 18 mm below the midpoint in this hand. Reaching the far corner may
take a shift. In the [camera estimate](../../pixel_grip/camera.md), the
trim, ring and both end poses clear both fields with the pupil 1.5 mm below
the island surface. The ring alone clears 36 turns at each of 16 sampled
folds. The lens positions and crop are estimates. Check the viewfinder
and saved photos with the fingers in place.

Exclude central screen contacts to free the thumb. Apply 2.7 N near
the centre of the phone in six directions, covering portrait, a 37°
lean, both landscape orientations and the screen up or down. Allow
both joints to turn freely. The [calculation](../balance.py) asks if
some combination of forces from the [nearby hand surfaces](../balance.mjs)
can balance forces and moments when the initial gaps can close locally.

| Gap allowed to close | Skin, μ 0.25 | Skin, μ 0.50 | Contact shapes, μ 0.25 | Contact shapes, μ 0.50 |
| --- | ---: | ---: | ---: | ---: |
| 1 mm | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 |
| 2.1 mm | 1 of 6 | 3 of 6, one unresolved | 3 of 6 | 6 of 6 |
| 2.6 mm | 6 of 6 | 6 of 6 | 3 of 6 | 6 of 6 |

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
| [Tilted version](https://github.com/arthow4n/vibe-modelling-3d/tree/59e79b1a7a6909e0ed53e76e6ecb2277b7b20b29/model/pixel_pocket) | 2.78 cm³ | 1.94 | 1.21 | 23.9 mm |
| Covered shared pivot, folded flat | 2.73 cm³ | 0 | 0 | 14.56 mm |

The carrier is broader than the [old dial](../../pixel_grip/case.md),
but the moving parts now sit almost entirely inside the case back.
The [old Q2C layouts](../../pixel_grip/print.md) needed 57.31 g with
temporary pieces. The new full pair needs an estimated 47.79 g with
brim, plus the cut pin. Neither is a measured assembly mass. There are
no corresponding thickness or weight measurements of the commercial set.

## Protection and the back face

The 162.7 × 76.5 × 8.5 mm body follows the [published dimensions](../../pixel_11_pro_xl/README.md).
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

A [56 mm flat charger face](https://store.google.com/gb/product/pixelsnap_charger?hl=en-GB)
is a useful scale. The exact coil centre is unknown. The [contact study](../access.mjs)
places flat gauges on the upper plane of the folded assembly, 1.16 mm above
the case back. Sample the flat triangles at their vertices and on a
1 mm grid. Only points inside each footprint count. Across 72 swivel
angles the least distance of the load line from the boundary of the
support polygon is about 8.55 mm for the centred 56 mm disc, 3.55 mm in
the worst of four 5 mm offsets, 8.55 mm for a centred 40 mm disc and
23.54 mm for a 65 × 100 mm rectangle centred 15 mm towards USB. These
are sampled, coplanar points on both parts, with each face loaded at
its own centre. A narrow margin means an accessory can rock easily.

On the carrier alone the centred 56 mm disc still has at least 4.69 mm
of support margin in these samples. Shift it 5 mm towards the camera
and that falls to 0.14 mm. A centred 40 mm face needs the folded band
at some turns. Warping, hinge slack or a raised band can change seating.
The wider plate can also hit the camera if placed higher. None of these
checks establish magnetic hold, charging, heat or performance in a car.
