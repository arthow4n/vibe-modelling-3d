# Pixel 11 Pro XL case with a spring-lifted finger ring

The middle finger can curl under the loop while the phone is still in a
pocket, camera end down. A small TPU spring lifts the loop clear of the
back. A flat object can press it back into the case. The whole disc turns
through 360°. There is no release to find or unlock.

![The ring raised by the orange spring, then pressed into the back of the same case](backs.webp)

**Try the joint off the phone first.** This is an unprinted prototype.
The high loop could catch fabric, or a tight pocket could hold it shut.
The trial checks the lift, folding, swivel drag and flexible lip without
risking the phone. It cannot establish that the full case will stay on.

## Print these plates

| QIDI Q2C · one copy | STEP | STL | Source | Orca estimate |
| --- | --- | --- | --- | --- |
| 1 · PETG carrier and ring | [swivel](swivel.step) | [Mesh](swivel.stl) | [Bed](swivel.py) · [Joint](pivot.py) | 10.60 g · 21 min |
| 2 · TPU 95A trial surround, spring and shield | [trial](trial.step) | [Mesh](trial.stl) | [Bed](trial.py) · [Seat](cover.py) | 12.14 g · 1 h 31 |
| 3 · TPU 95A case, camera trim, spring and shield | [case](case.step) | [Mesh](case.stl) | [Bed](case.py) · [Shell](cover.py) | 37.82 g · 4 h 36 |

**Trial** · Print 1 and 2. **Full case** · Use 1 and 3. Reuse the PETG
parts. The thin round TPU shield and curved strip are working parts.
Install just one of each. Keep the second set as spares. No hardware,
glue, separate base, shroud or temporary inserts.

Centre a complete layout in mm at 100%. Keep it together and in the
supplied orientation. Print by layer with **supports off**. The estimates
use OrcaSlicer 2.4.2, [Q2C 0.4 mm nozzle](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
and [these process settings](../pixel_grip/profiles/README.md).
Match the actual bed surface and its release instructions. These slices
assume High Temp Plate. Time and mass are estimates from the STLs.

- **[PETG](../pixel_grip/profiles/petg.json)** · Broad flange and ring's
  smooth face on the bed. 0.20 mm, Arachne, four walls, solid, rear seam,
  no brim. Generic PETG at 245 then 250 °C, bed 80 °C. Both the shaft and
  loop print flat with continuous paths around the loop. Check the two
  shallow channels on the bed side for drooping strands.
- **[TPU process](../pixel_grip/profiles/tpu.json)** ·
  [95A](../tpu_damping_box/profiles/tpu95a.json) at 230 °C, bed 35 °C.
  First layer 0.20 mm then 0.16, Classic, two walls, four bottom layers,
  7% adaptive cubic, automatic brim. Case exterior down. The trim sits on
  its flange. The spring lies on its side so the paths follow the bend.
  Let everything cool. Peel the two-layer shield up slowly. Clear strings
  and brim at the ports, three narrow slots and trim.

## Assemble from inside

![Underside of the PETG carrier empty, with the axle in the lower groove, then with the orange spring across the arms](inside.webp)

Colours identify parts. The ring and carrier can use the same PETG.
The orange part prints with the TPU. In these views the smooth outside
face points **away** from you.

1. Hold the carrier with its broad flange towards you and the straight
   groove at the bottom. Feed the rounded loop through the U from this
   side. Leave its straight shaft in the groove. The shallow cutouts
   on both legs should face you. Let the loop rise freely on the far side.
2. Place the little curved spring across the legs. Its centre tooth
   goes into the matching pocket. Both tips curve away from you, into
   the leg cutouts. The middle of its underside should sit level with
   the flange. The shaft and spring stay loose until backed.
3. Put the TPU frame exterior down over a gap for the loop. Lower the
   assembly into it from inside. The large flange stays inside. Cover it
   with the thin shield, smooth side towards the phone. For the trial,
   hold a smooth rigid board against the entire shield and frame and
   turn them together. **Without this backing the parts can fall out.**
4. Check for lift after a flat press, a smooth full turn and free folding
   beyond the spring. Reject binding, a shaft walking sideways out of
   its seat, cracks, a curling shield or a lip that rolls over the flange.
   Pull in several directions with the backing held against the frame.
   Try the loop by feel through loose and close-fitting fabric.
5. On the full case press the camera trim through from inside, broad
   foot towards the phone. Check that the bead clears the opening all
   round. Fit the grip and shield as above. Keep the case flat while
   seating the phone, button side first. Pull the four corners over it.
   Check that the shield stayed flat, the controls release, the screen
   rim sits evenly and the trim clears the glass. Remove the phone over
   a tray to service the joint.

**Keep a second hold over padding until thoroughly tested.** Check
off-axis pulls on a dummy, including at the fold limit. Inspect the
shaft roots, underside of the hinge roof, case lip, corner grip and
spring again after repeated use. Stop if anything walks out, tears or
starts sticking. There is no drop or suspension rating.

## What changes in the pocket

<img src="side.webp" width="510" alt="Side profiles at the same scale. The spring raises the ring above the camera, then lets it lie inside the case back.">

The [previous dial](../pixel_grip/feedback.md) stood at least 10.1 mm
above a 4 mm case back even folded. Here the bearing lives in that 4 mm.
Pressed against its shield, the disc face is 0.04 mm below the case and
the ring fits below that. The camera rim sets a nominal **15.1 mm**
screen-lip-to-back envelope when pressed flat. With the spring free at
32°, the loop itself can project **16.85 mm**. The change removes the
fixed bulk. The loose loop still needs room, and a caught edge can snag.

The revised PETG and full TPU plates total **48.42 g** against
[57.31 g previously](../pixel_grip/print.md) with the same profiles.
This includes brim and the earlier disposable supports. There are no
corresponding thickness or mass measurements of the commercial case.

The hinge is 12 mm off the rotation centre. That lets the whole loop
nest inside the disc. Its position ranges from 55.4 to 79.4 mm above
the bottom edge as you turn it. The [commercial measurements](../pixel_grip/feedback.md)
were to pivot edges. They guided the low, central location of the
swivel at 67.4 mm. The opening is 24.7 mm wide.

## Evidence and print status

| Item | Print report | What still needs trying |
| --- | --- | --- |
| swivel + trial | None | Does the loop rise by itself and admit a curled finger even sideways? Does the backed insert stay in under a diagonal pull? |
| swivel + case | None | Blind pickup from the USB end, corner retention, buttons, both ends, camera, pocket pressure and actual accessories |

[Source and slice records](beds.json) · [Rebuild and inspect](notes/build.md) ·
[Phone dimensions and gauges](../pixel_11_pro_xl/README.md) ·
[Earlier case, print reports and credits](../pixel_11_pro_xl_case/README.md)

OpenAI Codex Cloud · GPT-6 · provider OpenAI · reasoning effort unknown.
Geometry and notes follow the repository licence. The links above retain
the original phone, shell and [profile credits](../pixel_grip/profiles/README.md).
