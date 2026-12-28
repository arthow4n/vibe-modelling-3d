# How the fingertip starts the lift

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

The [previous flat ring](https://github.com/arthow4n/vibe-modelling-3d/tree/d5e7880d3020f4b4d4901904d1a180faa90952cf/model/pixel_pocket)
put the hinge right through the turn axis. The animation then assumed
a middle finger could pull from inside the loop. The owner identified
that as an unrealistic start in a pocket. A scoop outside the ring
still left a round finger pushing on the top edge. A pointed probe
could push it open, but required a shape the finger did not have.
Both approaches were discarded.

The lifting plate fits inside the round carrier by shifting the hinge
**6.7 mm** from the turn axis. That means 13.4 mm of travel between
opposite directions. The axis now sits 58.4 mm above the USB end.
The hinge sits 65.1 mm up when the free end faces USB, 51.7 mm up
after a half turn. The opening measures 24.7 by 23.18 mm at its widest
and longest. The new end is 1.06 mm shorter to make room for the plate.
Its outside rim sits level with the carrier and folded ring. The smooth
centre sits 0.5 mm lower. Fold the ring down to reset the plate. Lift
the ring to wipe the centre and clear lint from the seams.

## What the alternatives cost

| Approach | Pickup under pressure | What goes on the phone |
| --- | --- | --- |
| [Detachable grip](../../pixel_grip/README.md) | A finger can find the loop, but the assembly felt bulky | Separate seat, cover and lock. Removal clears the back. A prior lock could let go. |
| Recessed tab or textile loop | A deliberate edge lift or slide works better with the other hand available | Thin when closed. A simple strap fixes the grip direction. See [Snap Grip's opening gesture](https://ohsnap.com/pages/how-to-use-snap-grip-tutorial) and [Peak Design's loop instructions](https://manuals.plus/m/280be83039c3dcd5d1a6e4faf26672a297160dc3f8b9e4b17bc965b0cd126d8c). |
| [Inset hoop with a TPU spring](https://github.com/arthow4n/vibe-modelling-3d/tree/31582d02047809b909b62b858898ccf498ed7d8c/model/pixel_pocket) | Opens in the free pose. A pocket can hold it shut just like an accessory. | 4 mm back, flush under pressure, loop 16.85 mm proud when free. Do not mix parts. |
| [Tilted ring with rigid feet](https://github.com/arthow4n/vibe-modelling-3d/tree/59e79b1a7a6909e0ed53e76e6ecb2277b7b20b29/model/pixel_pocket) | Room for a straight slide, still vulnerable to a bad approach | The owner rejected the fixed tilt and exposed U-shaped key. Even at rest it blocked a flat face. |
| [Two-pin rocker](https://github.com/arthow4n/vibe-modelling-3d/tree/b0c1d5b/model/pixel_pocket) | The visible fingertip missed the paddle in the model. | A second pin with clearance in two bearings and only about half a millimetre of input travel. |
| Broad rocking plate | Slide over the outer edge. A reversed start can still miss. | One ring pin. A flat support carries the lift. The folded grip grows by 0.20 mm over the two-pin model. |

For a sense of scale, approximate the two old spring arms as cantilevers
11.2 × 3.4 × 1.2 mm, deflected 3.3 mm. At 34 MPa, twice 3EIδ/L³ acting
5.1 mm from the shaft is about **0.034 N** at a 35 mm lever. Even several
times this would be easy to flatten. The estimate ignores large deflection
and uses the [PolyFlex TPU95 printed tensile modulus](https://polymaker.com/wp-content/uploads/lana-downloads/PolyFlex-TPU95_TDS_EN_V5.4.pdf#page=3)
as a scale only. No spring force or pocket pressure has been measured.

## Where a finger can get in

![The previous diagonal view on the left shows air beneath the fingertip. On the right the fingertip presses the new plate.](contact.webp)

[Same camera, frame 16 of 38](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pickup&variant=1&at=15&eye=2.00616%2C0.09384%2C3) · [Cut through the contact](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad&variant=1&at=15)

**Left, previous rocker.** The 14 mm round contact shape came within
0.003 mm of the paddle. The visible finger was **2.80 mm away**. At the
supposed first touch the gap was 3.29 mm. That invalidated the lift.

**Right, new plate.** The finger approaches from USB along the back.
The green edge meets the underside of the finger while the ring is
fully flat. The plate rocks over a straight edge underneath, lifting
both legs near the hinge. Only then can the back of the finger get
under the ring. As the finger passes the support it tips the plate
back and keeps lifting the ring.

<img src="../entry.svg" width="424" alt="Four stages of the 22 degree diagonal approach. Each upper cut follows the fingertip, each lower cut passes through a ring leg and the plate that lifts it.">

### What moves the ring

The [contact calculation](../motion.mjs) uses the [same hand](../../../docs/objects/palm.mjs)
shown in 3D. This is the repository's generic WebXR surface on the
MyoSim skeleton. It has no new fingertip shape or change of scale.
The owner's finger dimensions, skin compliance and joint motion
remain unknown. The phone stays put. The hand slides from the USB
end with the pad brushing the back. The finger starts to curl once
it is under the arch.

At each position, intersect the projected skin and plate triangles to
find the required depression. Use the plate's far edge against the two
ring legs to calculate the opening angle. The [solid model](../fit.py)
checks those contacts at intermediate angles. After the plate bottoms
out, follow its surface and let the back of the finger push the ring up.
The partly open examples assume the ring starts and stays at 28° until
the plate catches up. The flat examples need no initial tilt.

- **From touch to lift** the hand advances 4.97 mm straight or 3.76 mm
  with the swivel skewed 22°. The plate tips 7.09° until its underside
  touches the backed shield. Its outside lip travels about 1.3 mm.
  The ring opens 28.64°.
- **During transfer** the hand touches both parts for 10 straight or
  11 diagonal frames. [Independent checks](../hands.mjs) measure
  distances between the visible skin and the printed surfaces, check
  the direction of the contact moments and reject intersections with
  the whole hand. All four 38-frame examples keep the active contact
  gaps below 0.001 mm in the meshes. That's solver precision. The
  printed fit will be much looser.
- **From fully flat** the straight and both 22° starts also pass at
  75 positions each, including intermediate steps. Narrower 24.5 and
  26.6 mm edges caught the hand on the fixed shoulder near 20°. The
  30.5 mm edge trades some fixed support for a wider approach.
- **Where it fails** in a separate approach study, a 28° skew one way
  hit the fixed shoulder. The other way hit a ring leg. With a straight
  approach 0.4 mm off the back the pad could still drive the plate.
  At 0.6 mm the finger met the band before full depression. These are
  examples on one hand at one pitch. The hinge side has no lifting
  edge. Try blind starts with a loose swivel.

At first contact a 1 N normal on the pad has about 8.0 N mm of moment
straight on, 6.4 N mm on the diagonal. The output edge lies 21.8 mm
from the support and 4.7 mm from the hinge. At the free end 28.3 mm
from the hinge that gives about **0.061 N straight or 0.049 N diagonal**
per newton at the pad, assuming rigid parts and no friction. The old
round-pad calculation gave 0.026 N. Neither calculation predicts the
required hand effort. The plate can twist under an off-centre press.
Pin play, flex, fabric load or the phone moving away can defeat the lift.

## What carries the phone

<img src="../joint.svg" width="600" alt="Along the hinge pin, then through a leg and lifting plate. The green flange extends behind the dark TPU ledge.">

The printed ring transfers pull to a continuous 1.75 mm PETG filament
pin. The pin bears in PETG at both ends. The 2.22 mm bores give 0.235 mm
nominal radial clearance at the round sections. The leg ends have 0.46 mm
lateral room. The single 58 mm hinge pin carries the hanging load.
At the limit of travel against an ideal round case mouth the opposite
end still engages by 10.58 mm. A soft case can give under peel. Check
for pin drift. Tabs on the plate and flat support fit into separate
slots under the carrier rim. The shield and phone back them from
inside. The rocking edge is PETG against PETG.

**How much lift can play take away?** Allow the bearing and ring bore
each to take up 0.235 mm in opposite directions. A 0.47 mm rise at the
hinge reduces the calculated lift from 28.64° to **24.20°** at the
plate stop. With that opening held fixed, the [transfer check](../hands.mjs)
advances the same hand to first contact with the ring. The contact
normal still tends to open the ring straight on and at ±22°. This tests
one direction of play. A bent pin, tilting support or soft backing can
change the result. If the plate moves but the ring barely lifts, watch
for the hinge rising before the free end.

With the pin centred, the [CAD checks](../fit.py) find contact at the
plate at 0°, clearance through 105° and contact with the wall by
110°. The heel comes within 0.23 mm of the shield early in the stroke.
Play can bring them together. Check the replaceable shield for scuffing.
An upright or over-centre ring can need a nudge before a flat face seats.

The 3.40 mm back contains a 0.36 mm shield, 1.40 mm flange, 0.16 mm
axial play and 1.48 mm continuous TPU ledge. The hidden flange is
72.8 mm across. Radial overlap is 5.16 mm before edge rounds. The outer flange
stays continuous. A phone or a rigid trial
backer limits inward motion. Pull outwards loads the flexible lip.
Three pads rub on the buried rim with 0.10 mm nominal radial overlap.
The 1.15 mm relief slots behind them start above the continuous ledge.
The other surfaces have clearance. Texture, printing error or creep
could consume the entire pad preload. Test turning drag separately
from folding friction, including after a night at rest.

Use 2.7 N as a load scale for a 226 g phone plus case and grip.
Nominal double shear on the pin at 2.7 N is 0.56 MPa. At an illustrative
8 N tug it is 1.66 MPa. Applied sideways 30 mm above the pin, that tug
can also impose a 240 N mm bending moment on the assembly. These are
load scales. They omit pin bending, local bearing stress, layer splitting,
dynamic shock and soft lip deformation. No strength rating follows.
A peeling corner or a torn case can release the phone with the pin intact.

## Can the thumb move freely?

The [holding study](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#hold)
turns each hand 32° with the loop open 95°. The thumb lifts and returns
about 4–6 mm to one side of the centreline, 29 to 26 mm below the midpoint. Reaching the far corner may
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
| 2.1 mm | 6 of 6 | 6 of 6 | 3 of 6 | 6 of 6 |
| 2.6 mm | 6 of 6 | 6 of 6 | 3 of 6 | 6 of 6 |

These are counts of possible static balances. Both friction coefficients
and all closures are assumptions. The calculation ignores the rocking plate as a source of support. It lumps the weight onto the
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
| Two-pin rocker, folded | 2.68 cm³ | 0 | 0 | 14.56 mm |
| Broad plate, folded | 3.39 cm³ | 0 | 0 | 14.76 mm |

The carrier is broader than the [old dial](../../pixel_grip/case.md),
but the moving parts now sit almost entirely inside the case back.
There are no corresponding thickness or weight measurements of the
commercial set.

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
places flat gauges 1.36 mm above the case back, 4.76 mm from the rear
glass. Sample the flat triangles at their vertices and on a 1 mm grid.
Keep only points within each footprint. The table gives the least
distance from the centre of each face to the edge of its support
polygon across 72 swivel angles. A negative margin places the load
outside that polygon at some angles.

| Flat face | All parts | Exclude lifting plate | Fixed carrier alone |
| --- | ---: | ---: | ---: |
| 56 mm disc, phone centre | 5.34 mm | 0.77 mm | −3.52 mm |
| Same, 5 mm towards camera | 0.34 mm | −4.23 mm | −4.23 mm |
| Same, 5 mm towards USB | 10.34 mm | 5.77 mm | 1.02 mm |
| 40 mm disc, phone centre | 5.34 mm | −1.26 mm | −11.68 mm |
| 65 × 100 mm, 15 mm towards USB | 20.34 mm | 15.77 mm | 15.77 mm |

A centred 56 mm disc can land on the carrier and fully folded ring
together. The carrier alone can let it rock. The smaller disc can
press the moving plate directly. Warping, hinge slack, a raised band
or interference with the camera guard can change seating. Magnetic
hold, charging, heat and stability on a moving car mount need real tests.
