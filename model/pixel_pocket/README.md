# Pixel 11 Pro XL case with a flat folding ring

[Fold and turn](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html) · [Reach into a pocket](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pickup) · [See the first curl](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad) · [Turn in one hand](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#hold) · [Try a flat accessory](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#face)

**The finger pushes from outside.** The ring lies flat with its free end
towards the USB port. Slide up the back. The paddle just in front of the
ring tips down, lifting the ring so the finger can pass underneath. In
the [cutaway](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad) move from **Touch** to **Lift** to see how this starts.

![The folded grip, a diagonal reach from the USB end with the camera deep in the pocket and a one-handed turn](backs.webp)

**Unprinted. Start with plates 1 and 2 in PETG.** This is a roughly
50 minute bench test. Start with the paddle facing the approaching
finger. Try a light, continuous slide with the loop pressed fully flat.
Then try a loose pocket and random positions. The rocker only helps
when you encounter its end. Check how often you get it on the first try.

## Print these plates

| QIDI Q2C · one copy | STEP | STL | Source | Orca estimate |
| --- | --- | --- | --- | --- |
| 1 · PETG carrier, rocker and ring | [swivel](swivel.step) | [Mesh](swivel.stl) | [Bed](swivel.py) · [Joint](pivot.py) | 13.46 g · 25 min |
| 2 · PETG trial frame and shield | [trial](trial.step) | [Mesh](trial.stl) | [Bed](trial.py) · [Seat](cover.py) | 13.89 g · 25 min |
| 3 · TPU 95A case, camera trim and shield | [case](case.step) | [Mesh](case.stl) | [Bed](case.py) · [Shell](cover.py) | CAD only |

Cut two straight pieces of **1.75 mm PETG filament** with smooth square
ends. Use **33 mm for the rocker** and **58 mm for the ring**. No other
hardware or glue. For the full phone use plates **1 and 3**. The rocker
needs this carrier and ring. Keep the parts from this revision together.

**The rigid frame is for testing the lift.** Its socket has three pads
sized for 0.10 mm overlap in TPU. If your PETG trial binds, ease just
those high spots. Leave the retaining lip intact. A PETG mock-up of the
full shell is also for bench use only. Keep the phone out of it. The
corner returns, buttons and brake pads rely on flex. Judge rotation
and security in a TPU shell with a TPU shield.

Centre a complete layout in mm at 100%. Keep it together and in the
supplied orientation. Print by layer with **supports off**. The estimates
use OrcaSlicer 2.4.2, [Q2C 0.4 mm nozzle](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
and [these process settings](../pixel_grip/profiles/README.md).
Match the actual bed surface and its release instructions. These slices
assume High Temp Plate. Time and mass are estimates from the STLs.

- **[PETG](../pixel_grip/profiles/petg.json)** · Carrier on its flange, ring on its flat outside
  face, rocker on both arms. Trial exterior and shield flat. 0.20 mm, Arachne, four walls, solid,
  rear seam, no brim. Generic PETG at 245 then 250 °C, bed 80 °C.
  Check for strings in each bore with a short piece of filament.
  Reject a collapsed roof or a cracked hinge. The [roof shape](notes/build.md)
  is important for printing this long, narrow passage cleanly.
- **[TPU process](../pixel_grip/profiles/tpu.json)** ·
  [95A](../tpu_damping_box/profiles/tpu95a.json) at 230 °C, bed 35 °C.
  First layer 0.20 mm then 0.16, Classic, two walls, four bottom layers,
  7% adaptive cubic, automatic brim. Case exterior down. The trim sits on
  its flange. Let everything cool. Peel the two-layer shield up slowly. Clear strings
  and brim at the ports, three narrow slots and trim.

## Assemble the grip

[Step through assembly](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#inside) · [See the rocker lift the ring](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad&at=14)

<img src="inside.webp" width="590" alt="The rocker above the carrier, insertion of the short pin, insertion of the long pin and the completed trial.">

1. Set the carrier wide flange down. Lower the rocker with its flat
   underside down and the paddle at the short bearings. Its two arms
   should lie flat in the recess pointing towards the long hinge.
2. Feed the **33 mm** pin through from the side. Centre it. Check the
   paddle tips down freely and both ends move up together.
3. Lay the ring flat face up, legs on the arms and curve towards the
   paddle. Thread the **58 mm** pin through the hinge. Keep both ends
   recessed. Check that the band lifts freely, including past upright,
   and presses the rocker back level when folded.
4. Put the trial frame exterior down. Lower the swivel through from
   inside with the ring towards the table. Lay the round shield over the
   flange. Hold a smooth board firmly against the shield in place of
   the phone before turning it over. For reach on an 80 × 167 mm board,
   put the trial's lower edge 16 mm up from the USB end.
5. Slide a middle finger along the board from USB onto the paddle.
   Try again after pressing the ring firmly shut. Watch for the paddle
   sinking without lifting the hoop, the phone sliding away, the finger
   hitting the top, or the hoop falling shut during entry.
6. For the full TPU case, press the trim in from inside with the broad
   foot towards the phone. Check that its bead clears all round.
   Install the swivel and the **TPU shield**. Seat the phone button
   side first. Pull the four corners over it. Check the shield, key
   release, rim and camera clearance. Remove the phone over a tray to
   service the mechanism. Slide the pins out in reverse order.

**Keep a second hold over padding until thoroughly tested.** First try
off-axis pulls with a [dummy](../pixel_11_pro_xl/README.md). A soft case
can peel away from the phone even when the hinge stays together.
There is no drop or suspension rating.

## What changes in the pocket

<img src="side.webp" width="560" alt="At one scale from top to bottom, the earlier dial at its lowest, the new case with the ring flat, then opened to 73 degrees.">

At the grip, overall thickness drops from **24.1 mm** in the lowest
[guarded dial pose](../pixel_grip/case.md) to **14.56 mm** folded.
The camera guard sets the new maximum of **14.9 mm**. Grip material
above the back drops from 5.11 to 2.68 cm³ in the folded models.
The paddle and ring sit level. Lift the band to clean the shallow
well. The moving seams can still admit lint.

The [flat mount study](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#face) places a 56 mm face at the
phone centre. It seats across the folded assembly, 4.56 mm from the
rear glass. Smaller faces can need the loop itself for support.
A ring standing past upright can block seating. Magnetic hold and
charging at this distance are unknown. Try real accessories over a
soft surface.

## Evidence and print status

For the blind trials let the ring fall wherever it will. Put
the camera end down and bring the middle finger in from the USB end.
On a miss, note whether the finger met the paddle, a leg or the hinge, and whether the phone slid away. A short sequence of first
attempts in the usual pocket tells more than a successful staged lift.

| Item | Print report | What still needs trying |
| --- | --- | --- |
| swivel + trial | None | Which approaches catch after a firm press? Do both pins stay recessed? Can the finger get under before the band drops? |
| swivel + case | None | Pocket retrieval from the USB end, rotation drag, diagonal pull on the lip, corner retention, one-handed reach, buttons, both ends, camera, pocket snagging and wear |

[Design and handling evidence](notes/design.md) · [Print and rebuild](notes/build.md) ·
[Source and slice records](beds.json) ·
[Phone dimensions and gauges](../pixel_11_pro_xl/README.md) ·
[Earlier case, print reports and credits](../pixel_11_pro_xl_case/README.md)

OpenAI Codex Cloud · GPT-6 · provider OpenAI · reasoning effort unknown.
Geometry and notes follow the repository licence. The links above retain
the original phone, shell and [profile credits](../pixel_grip/profiles/README.md).
