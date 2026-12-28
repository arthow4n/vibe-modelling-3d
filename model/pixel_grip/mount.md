# Keep the folded ring off the release

**First mount study.** See [what changed when the bearings tipped](case.md).

[Pixel grip](README.md) · [Why a pinch costs too much room](form.md) · [Geometry](https://github.com/arthow4n/vibe-modelling-3d/blob/4d3ea6014384a0d17314edd0d2d9d9471841472a/model/pixel_grip/joint.py) · [Check the contacts](https://github.com/arthow4n/vibe-modelling-3d/blob/4d3ea6014384a0d17314edd0d2d9d9471841472a/model/pixel_grip/stop.py)

![Closed from the side. The underside shows four orange lugs around a stationary blue ring with a single projecting key.](edge.webp)

[See the first grip on the XL](swivel.webp)

The proposed release is the **51 mm rim**. The cutout below the loop
leaves room to lift it. With the loop up, the same opening puts a
finger against a rounded wall for the turn. Putting the axle 5 mm
toward the camera leaves the end of the band proud of the disc by
about 5 mm when folded toward USB. The previous cover measured 61.2 mm.
The case in these illustrations supplies scale. Its socket is masked
for this study. The colours underneath separate moving parts.

## Push on it like it was in a pocket

![Section of the ring at 90 and 93 degrees and with the new stop. The lower pair of sections shows the contact inside the hinge.](fold.webp)

At 90° the band cleared the dial by 0.99 mm. What stopped it there?
Nothing. At 93° it cut **10.9 mm³** into the dial while still clear
of the phone. Sideways pressure there could turn the release. A tongue
in the centre of the pin now meets a ledge on the swivel in either
direction. This keeps the load off the rim in the positions below.

| Pin position relative to the eyes | Stop from upright | Least gap to dial, either fold | Height off back |
| --- | ---: | ---: | ---: |
| Centred | 86.16° | 0.93 mm | 9.95 mm |
| Out by 0.327 mm | 91.88° | 0.55 mm | 9.95 mm |
| In by 0.327 mm | 79.57° | 0.64 mm | 13.52 mm |

Rigid parts with both circular bearings centred. A cocked bearing, a
yielding stop or a finger pressing directly on the rim could still turn
it. This is a useful reason to test the **complete** grip.

## Where a turn goes

The blue key sits in a stationary slot. The swivel turns inside that
ring. The control turns outside it. Pulling outward seats four lugs
behind broad ledges. The lug directly under the finger meets a square
shoulder. Press inward to clear it and sweep the notch 40° anticlockwise
as seen from the back. The four lugs can now come straight out.

![Q2C paths in section. Two thin walls next to the key in the first version become much wider after changing lug spacing.](paths.webp)

The first layout left only 0.29 mm beside the key at radius 18.45 mm.
Each wall sliced as one line. Moving the lugs in opposed pairs leaves
**1.89 and 1.91 mm** in the path estimate. These are sample sections
through the upright face-down receiver, 0.20 mm PETG layers, 0.4 mm
nozzle. Orange shows where the key goes. Widths come from the line
commands. Actual material flow and strength can differ.

## What happens when you press on just one edge?

A dial held tilted can jam. Start by pushing down 0.81 mm at the notch
and just 0.05 mm across the diameter. Let the far side follow gradually,
reaching 0.81 mm at 8°. At 4° square shoulders on all four seats would
still obstruct the lugs by 0.56 mm³. Three short ramps give 0.15 mm
clearance there. **Keep the tilt fixed** instead and the ramped design
still jams by 6°.

At revision `4d3ea60`, run `./execute.py --isolated model/pixel_grip/stop.py` for the hinge
contact search, obstruction tests and ten samples of this proposed turn.
A clear path leaves several questions open. Can a finger actually get
the far side down and keep the dial turning? Can an unloaded grip drift
to the exit? Can the supports be removed safely? The extra rigid insert
also needs a secure seat in the soft case. This study has no physical
test result.
