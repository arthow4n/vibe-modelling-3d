# Pixel 11 Pro XL case with a flat folding ring

This is the **broad plate** in the [four-grip comparison](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#compare).
It folds thinner than [Bow, Glide and Span](../pixel_three/README.md)
but can miss a finger sliding high. Which grip works best in a pocket
is still open.

[Print the broad plate trial](#print-these-plates) · [Play the assembly](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-assembly-e30c66c42c28.html#play=all) · [Fold and turn](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html)

**Slide from the USB end with the camera deep in the pocket.** When
the free end faces your finger, a wide plate just outside the ring
tips under the pad of your middle finger. The other end of the plate
lifts both sides of the ring. Keep sliding and curl through.

[See the diagonal approach](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pickup&variant=1&at=15&eye=2.00616%2C0.09384%2C3) · [Watch the plate lift the ring](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad&variant=1&at=15) · [Compare the old gap and new contact](notes/design.md#where-a-finger-can-get-in)

![The folded grip, a diagonal reach from the USB end with the camera deep in the pocket and a one-handed turn](backs.webp)

Try a [reach into a pocket](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pickup)
from flat. The model uses the surface of the visible hand to move the
plate. Fabric can hold the ring shut. Check how often it catches in one
pass before printing the full case. Then try [turning in one hand](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#hold)
and [seating a flat accessory](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#face).

## Print these plates

**The trial and case are unprinted.** Start with plates 1 and 2,
about 55 minutes together on a QIDI Q2C. Print one of each.

1. **PETG swivel** · [STEP](swivel.step) · [STL](swivel.stl) ·
   [Bed](swivel.py) · [Joint](pivot.py). Carrier, ring, plate and support.
   Orca estimate 15.57 g, 30 min.
2. **PETG trial** · [STEP](trial.step) · [STL](trial.stl) ·
   [Bed](trial.py) · [Seat](cover.py). Rigid frame and shield.
   Orca estimate 13.89 g, 25 min.
3. **TPU 95A case** · [STEP](case.step) · [STL](case.stl) ·
   [Bed](case.py) · [Shell](cover.py). Flexible case, camera trim
   and shield. CAD only.

Cut **one 58 mm piece of straight 1.75 mm PETG filament**. Smooth the
ends. No other hardware or glue. For the phone use plates **1 and 3**.
If you have the [previous two-pin model](https://github.com/arthow4n/vibe-modelling-3d/tree/b0c1d5b/model/pixel_pocket),
replace **all of plate 1**. The frame, case and shields are unchanged.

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
  face, lifting plate flat underneath and thin support flat. Trial exterior and shield flat.
  0.20 mm, Arachne, four walls, solid,
  rear seam, no brim. Generic PETG at 245 then 250 °C, bed 80 °C.
  Check each bore with a short piece of filament. Clear strings from both pairs of slots.
  Reject a collapsed roof or a cracked hinge. The [roof shape](notes/build.md)
  is important for printing this long, narrow passage cleanly.
- **[TPU process](../pixel_grip/profiles/tpu.json)** ·
  [95A](../tpu_damping_box/profiles/tpu95a.json) at 230 °C, bed 35 °C.
  First layer 0.20 mm then 0.16, Classic, two walls, four bottom layers,
  7% adaptive cubic, automatic brim. Case exterior down. The trim sits on
  its flange. Let everything cool. Peel the two-layer shield up slowly. Clear strings
  and brim at the ports, three narrow slots and trim.

## Assemble the grip

[Watch all six steps of the PETG trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-assembly-e30c66c42c28.html#play=all) · [Start with the ring](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-assembly-e30c66c42c28.html#view=ring) · [Follow the pin through the hinge](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-assembly-e30c66c42c28.html#view=pin&sample=12&inside=1) · [See the plate lift the ring](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad&at=14)

**The carrier goes into the frame ring first.** The 72.8 mm flange
cannot pass through the 62.48 mm opening. The old instruction to lower
the frame over the flange would jam against the entire lip.
[See the obstruction](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-assembly-e30c66c42c28.html#view=frame-trial&sample=36)
and [inspect the three brake pads](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-assembly-e30c66c42c28.html#view=frame&sample=41).

[![The carrier enters the wide recess ring first](../../docs/images/assembly/flip.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-assembly-e30c66c42c28.html#view=frame)

1. Set the carrier wide flange down. Hold the ring flat between the
   bearings, smooth outside face up, curve towards the open end.
   Thread the **58 mm pin** through both bearings and the ring.
   Centre it. Both ends must stay recessed. Try folding past upright.
2. Fold the ring flat. Support the trial frame by the edges with its
   **large recess up**. Leave space under the opening for the ring.
   Turn the carrier face down and lower it into the recess. The flange
   stays on your side of the lip. Stop if it binds. The rigid CAD
   check fails at the three small pads. Ease only those spots as needed.
3. Lower the lifting plate from the phone side, flat underside facing
   you. Its broad curved edge goes just beyond the free end of the ring.
   Fit the side tabs into the slots nearest that edge.
4. Drop the thin support into the other pair of slots, long end
   towards the hinge. It should lie level with the flange. **Keep
   the assembly face down.** These parts are loose until backed.
5. Lay the round shield over the flange. Hold a smooth, rigid board firmly
   against it in place of the phone before turning it over. For
   reach on an 80 × 167 mm board put the trial's lower edge 16 mm
   up from the USB end.
6. Press the ring flat. Slide a middle finger along the back from
   USB onto the curved edge. The ring should rise before the finger
   reaches it. Check for sticking, twist, lost motion or pinching as
   the finger passes through. Fold the ring down to reset the plate.
7. For the full TPU case, press the trim in from inside with the broad
   foot towards the phone. Check that its bead clears all round.
   Install the swivel and the **TPU shield** as above. Seat the phone
   button side first. Pull the four corners over it. Check the shield,
   key release, rim and camera clearance. To service, remove the phone
   over a tray, lift the shield, support and plate, then lift out the
   carrier before pushing out the pin.

The [installation checks](notes/build.md#first-assembly) cover the
off-phone PETG trial. The actual pad drag, ease of feeding the filament
and fit of the complete TPU case need physical trials.

**Keep a second hold over padding until thoroughly tested.** First try
off-axis pulls with a [dummy](../pixel_11_pro_xl/README.md). A soft case
can peel away from the phone even when the hinge stays together.
There is no drop or suspension rating.

## What changes in the pocket

<img src="side.webp" width="560" alt="At one scale from top to bottom, the earlier dial at its lowest, the new case with the ring flat, then opened to 73 degrees.">

At the grip, overall thickness drops from **24.1 mm** in the lowest
[guarded dial pose](../pixel_grip/case.md) to **14.76 mm** folded.
The camera guard sets the new maximum of **14.9 mm**. Grip material
above the back drops from 5.11 to 3.39 cm³ in the folded models.
The outside edge of the plate sits level with
the folded ring. The centre is 0.5 mm lower. Lift the band to wipe it. The moving seams can still admit lint.

The [flat mount study](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#face) places a 56 mm face at the
phone centre. It seats across the folded assembly, 4.76 mm from the
rear glass. At some angles it relies on the ring lying fully flat.
Small or off-centre faces can rock.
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
| swivel + trial | None | Which approaches catch after a firm press? Does the pin stay recessed? Can the finger get under before the band drops? |
| swivel + case | None | Pocket retrieval from the USB end, rotation drag, diagonal pull on the lip, corner retention, one-handed reach, buttons, both ends, camera, pocket snagging and wear |

[Design and handling evidence](notes/design.md) · [Print and rebuild](notes/build.md) ·
[Source and slice records](beds.json) ·
[Phone dimensions and gauges](../pixel_11_pro_xl/README.md) ·
[Earlier case, print reports and credits](../pixel_11_pro_xl_case/README.md)

OpenAI Codex Cloud · GPT-6 · provider OpenAI · reasoning effort unknown.
Geometry and notes follow the repository licence. The links above retain
the original phone, shell and [profile credits](../pixel_grip/profiles/README.md).
