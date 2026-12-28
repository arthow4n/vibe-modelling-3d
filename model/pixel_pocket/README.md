# Pixel 11 Pro XL case with a rotating finger ring

[Turn the case](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html) · [Reach into the pocket](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pickup) · [Try a pressed ring](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#entry) · [Slide a fingertip](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad) · [See the joint](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#joint)

The ring stays open just far enough to catch with the pad of a middle
finger. Two rigid feet under the legs keep pocket pressure from folding
it flush. Hook the curved end, or follow the hinge over into the opening
and curl underneath the far side. The whole carrier turns in the case.

![Resting on the two orange feet, picking up from the USB end with the camera deep in the pocket, then reaching across the screen](backs.webp)

**Try the joint off the phone first.** This is an unprinted design.
At the lower stop, the middle of the curved end sits **7.65 mm** clear
of the back in CAD. Axle play can reduce this to about 7 mm under
pressure. A fingertip still has to lift the loop. A straight slide can
stall against a leg or the hinge. **A flat
charger or mount cannot sit against this back with the grip installed.**

## Print these plates

| QIDI Q2C · one copy | STEP | STL | Source | Orca estimate |
| --- | --- | --- | --- | --- |
| 1 · PETG carrier, ring and key | [swivel](swivel.step) | [Mesh](swivel.stl) | [Bed](swivel.py) · [Joint](pivot.py) | 12.01 g · 30 min |
| 2 · TPU 95A trial frame and shield | [trial](trial.step) | [Mesh](trial.stl) | [Bed](trial.py) · [Seat](cover.py) | 11.24 g · 1 h 23 |
| 3 · TPU 95A case, camera trim and shield | [case](case.step) | [Mesh](case.stl) | [Bed](case.py) · [Shell](cover.py) | 36.34 g · 4 h 25 |

**Trial** · Print 1 and 2. **Full case** · Use 1 and 3. Reuse all three
PETG parts. Install just one thin round TPU shield. The second is a spare.
No other base, shroud, supports, hardware or glue. Use all files from
this revision together. The [spring prototype](https://github.com/arthow4n/vibe-modelling-3d/tree/31582d02047809b909b62b858898ccf498ed7d8c/model/pixel_pocket)
has different dimensions.

Centre a complete layout in mm at 100%. Keep it together and in the
supplied orientation. Print by layer with **supports off**. The estimates
use OrcaSlicer 2.4.2, [Q2C 0.4 mm nozzle](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
and [these process settings](../pixel_grip/profiles/README.md).
Match the actual bed surface and its release instructions. These slices
assume High Temp Plate. Time and mass are estimates from the STLs.

- **[PETG](../pixel_grip/profiles/petg.json)** · Broad flange, ring’s
  flat face and key base on the bed. 0.20 mm, Arachne, four walls, solid, rear seam,
  no brim. Generic PETG at 245 then 250 °C, bed 80 °C. Both the shaft and
  loop print flat with continuous paths around the loop. Orca's automatic
  probe would put support under the two bearing roofs. The [sliced paths](notes/build.md)
  span 3.42 mm there. Check both for sag or loose strands from underneath
  before inserting the axle. Reject a collapsed roof or a cracked shaft.
- **[TPU process](../pixel_grip/profiles/tpu.json)** ·
  [95A](../tpu_damping_box/profiles/tpu95a.json) at 230 °C, bed 35 °C.
  First layer 0.20 mm then 0.16, Classic, two walls, four bottom layers,
  7% adaptive cubic, automatic brim. Case exterior down. The trim sits on
  its flange. Let everything cool. Peel the two-layer shield up slowly. Clear strings
  and brim at the ports, three narrow slots and trim.

## Assemble from inside

[Step through assembly](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#inside) · [Look through the bearings](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#joint)

![Underside of the empty carrier, with the cream hoop inserted, then with the orange PETG key closing the groove](inside.webp)

All three coloured pieces are PETG. The orange key forms both feet and
the floor of the axle bearings. Keep the raised bearing blocks pointing
**away** from you for the first two steps.

1. Hold the broad flange towards you with the straight groove at the
   bottom. Lay the loop parallel to the disc, flat print face away from
   you. Push the whole arch through the U-shaped slot. Leave its straight
   shaft in the groove under the two bridges.
2. Lift the curved end a little on the far side. Fit the key from your
   side, tall shoulders first, crossbar across the shaft. Its flat bed
   face should sit level with the flange. The ring now rests on the two
   shoulders when lowered. **Hold the key in place until backed.**
3. Set the trial frame exterior down over a gap for the ring. Lower
   the assembly into the frame from inside. Keep the broad flange on
   your side. Cover it with the TPU shield, smooth side towards the
   phone. Hold a smooth, flat, rigid board snug against the entire
   frame and shield, then turn the assembly over. The board substitutes
   for the phone. Keep it in place throughout the test.
4. Push the ring down against both feet. Slide a relaxed fingertip into
   it from several directions without watching or setting the angle.
   Try again inside a pocket with the fabric pressing down on the ring.
   Fold and turn separately, then together. Pull gradually in several
   directions, including at the upper stop. Reject binding, a slipping
   key, a wrinkling shield, a cracked root or a lip rolling over the
   flange. Look again after repeated use.
5. On the full case press the camera trim through from inside, broad
   foot towards the phone. Check that the bead clears the opening all
   round. Install the grip and shield as above. Keep the case level
   while seating the phone, button side first. Pull the four corners
   over it. Check the shield stayed flat, the controls release, the screen
   rim sits evenly and the trim clears the glass. To service, remove
   the phone over a tray, then lift out the shield and key.

**Keep a second hold over padding until thoroughly tested.** First try
off-axis pulls with a [dummy](../pixel_11_pro_xl/README.md). A flexible case
can peel away from the phone even when the bearing stays together.
There is no drop or suspension rating.

## What changes in the pocket

<img src="side.webp" width="510" alt="At one scale from top to bottom, the earlier dial at its lowest, the new case at the lower stop, then the ring opened to 73 degrees.">

The [old dial](../pixel_grip/case.md) could settle at 10.1 to 16.6 mm
above the back depending on axle play. At the new lower stop, the loop
projects **10.53 mm**, or about **23.9 mm overall** including the front
lip, phone and back. The best previous pose was about 24.1 mm overall.
Most of the change is around the hinge. The solid volume above the back
falls from **5.11 to 2.78 cm³** in the [two folded models](notes/design.md).
The full print estimate including waste falls from 57.31 to 48.35 g.
There are no equivalent measurements for the commercial setup.

The opening is 24.7 mm wide. The swivel centre sits 64.4 mm from the
bottom. The hinge moves between 52.4 and 76.4 mm as you turn it. The
[commercial measurements](../pixel_grip/feedback.md) were to pivot edges.
They guided the low, central location.

## Evidence and print status

For the first pickup trials let the ring fall wherever it will. Put
the camera end down and bring the middle finger in from the USB end.
On a miss, note whether the finger met a straight leg, the shaft or
the curve, and whether the phone slid away. A short sequence of first
attempts in the usual pocket tells more than a successful staged lift.

| Item | Print report | What still needs trying |
| --- | --- | --- |
| swivel + trial | None | Which approaches catch after a firm press? Are the fold and full turn independent? Does the backed lip hold under diagonal pull? |
| swivel + case | None | Pocket retrieval from the USB end, corner retention, one-handed reach, buttons, both ends, camera, pocket snagging and wear |

[Design and handling evidence](notes/design.md) · [Print and rebuild](notes/build.md) ·
[Source and slice records](beds.json) ·
[Phone dimensions and gauges](../pixel_11_pro_xl/README.md) ·
[Earlier case, print reports and credits](../pixel_11_pro_xl_case/README.md)

OpenAI Codex Cloud · GPT-6 · provider OpenAI · reasoning effort unknown.
Geometry and notes follow the repository licence. The links above retain
the original phone, shell and [profile credits](../pixel_grip/profiles/README.md).
