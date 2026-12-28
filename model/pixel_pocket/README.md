# Pixel 11 Pro XL case with a flat folding ring

[Fold and turn](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html) · [Reach into a pocket](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pickup) · [See the first curl](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad) · [Turn in one hand](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#hold) · [Try a flat accessory](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#face)

The hinge pin runs through the centre of the swivel. Its midpoint stays
**62.4 mm from the bottom** as the ring turns through 360°. Fold the
loop flat and it sits level with the smooth carrier. The only recess
is the 24.7 mm finger opening and the space the loop needs to move.
Raise the loop to wipe the floor clean. The seams can still admit lint.

![The folded grip, a diagonal reach from the USB end with the camera deep in the pocket and a one-handed turn](backs.webp)

**Unprinted. Try the joint first.** Can you catch the ring after fabric
presses it flat? Can the flexible lip hold the carrier under a sideways
pull? Plates 1 and 2 test both questions before a full case print.

## Print these plates

| QIDI Q2C · one copy | STEP | STL | Source | Orca estimate |
| --- | --- | --- | --- | --- |
| 1 · PETG carrier and ring | [swivel](swivel.step) | [Mesh](swivel.stl) | [Bed](swivel.py) · [Joint](pivot.py) | 13.48 g · 23 min |
| 2 · TPU 95A trial frame and shield | [trial](trial.step) | [Mesh](trial.stl) | [Bed](trial.py) · [Seat](cover.py) | 10.73 g · 1 h 20 |
| 3 · TPU 95A case, camera trim and shield | [case](case.step) | [Mesh](case.stl) | [Bed](case.py) · [Shell](cover.py) | 34.31 g · 4 h 12 |

Cut **60 mm of 1.75 mm PETG filament** for the pin. Use a straight
piece with smooth square ends. The pin is cut from stock, so it is absent
from the print beds. Use plates **1 and 3** for the full phone. Reuse
the trial mechanism and fit just one shield. There is no loose release
key, spring, shroud, glue or purchased hardware. Keep all files from
this revision together.

**For a rigid PETG mock-up**, use your PETG profile for both plates.
The trial on a board is enough to feel the first curl and check the
pin. If you print the full case in PETG, keep the real phone out.
Its 1.44 mm corner returns and buttons need to flex. Three small
pads inside the socket deliberately overlap the flange by 0.10 mm.
If the rigid mock-up binds, ease just those high spots a little.
Leave the retaining lip intact. Judge drag, retention and button feel
on the TPU version. The frame and case estimates in the table use TPU.

Centre a complete layout in mm at 100%. Keep it together and in the
supplied orientation. Print by layer with **supports off**. The estimates
use OrcaSlicer 2.4.2, [Q2C 0.4 mm nozzle](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
and [these process settings](../pixel_grip/profiles/README.md).
Match the actual bed surface and its release instructions. These slices
assume High Temp Plate. Time and mass are estimates from the STLs.

- **[PETG](../pixel_grip/profiles/petg.json)** · Broad flange, ring’s
  flat outside face on the bed. 0.20 mm, Arachne, four walls, solid,
  rear seam, no brim. Generic PETG at 245 then 250 °C, bed 80 °C.
  Check for strings in all three bores with a short piece of filament.
  Reject a collapsed roof or a cracked hinge. The [roof shape](notes/build.md)
  is important for printing this long, narrow passage cleanly.
- **[TPU process](../pixel_grip/profiles/tpu.json)** ·
  [95A](../tpu_damping_box/profiles/tpu95a.json) at 230 °C, bed 35 °C.
  First layer 0.20 mm then 0.16, Classic, two walls, four bottom layers,
  7% adaptive cubic, automatic brim. Case exterior down. The trim sits on
  its flange. Let everything cool. Peel the two-layer shield up slowly. Clear strings
  and brim at the ports, three narrow slots and trim.

## Assemble the grip

[Step through assembly](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#inside) · [See the pin and supports](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#joint)

<img src="inside.webp" width="590" alt="Clockwise from top left, the empty carrier, ring above the two shelves, assembled trial and the pin going in from the right.">

1. Set the carrier wide flange down. Lower the ring flat side up onto
   the two short shelves. Line up the barrel with the side holes.
2. **Thread the pin before installing the carrier.** Feed it from the
   side, through the ring and into the far bearing. Centre it about
   1 mm in from each outside edge. It should slide by hand without
   splitting the roof. Check that the band swings freely, lies flat
   on both shelves and lifts slightly past upright.
3. Put the trial frame exterior down. Lower the swivel into the hole
   from the inside, ring towards the table. Lay the thin round shield
   flat over the flange. Back the frame and shield firmly with a smooth
   rigid board in place of the phone. For reach, use a roughly 80 × 167 mm
   board. Centre the frame across it with the lower edge 20 mm up from
   the USB end. Tape both short ends clear of the swivel for a pocket
   rehearsal. Clamp or hold the frame against the board for pull tests.
4. Try turning and folding separately. Check for pin migration, a dragging
   heel or a wrinkling shield. Pull gradually straight and sideways,
   watching for separation of the flange, lip roll or whitening at the
   hinge. Stop at any crack, escaping part, binding or permanent stretch.
   Check again after repeated turns and a night at rest.
5. For the full case, press the camera trim through from inside, broad
   foot towards the phone. Check that its bead clears the opening all
   round. Install the swivel and shield as above. Keep the case level
   while seating the phone, button side first. Pull the four corners
   over it. Check the shield, button release, even screen rim and
   clearance to the camera glass. For service, remove the phone over a
   tray, lift the shield and carrier out, then push the pin out sideways.

**Keep a second hold over padding until thoroughly tested.** First try
off-axis pulls with a [dummy](../pixel_11_pro_xl/README.md). A soft case
can peel away from the phone even when the hinge stays together.
There is no drop or suspension rating.

## What changes in the pocket

<img src="side.webp" width="560" alt="At one scale from top to bottom, the earlier dial at its lowest, the new case with the ring flat, then opened to 73 degrees.">

At the grip, overall thickness drops from **24.1 mm** in the lowest
[guarded dial pose](../pixel_grip/case.md) to **14.56 mm** folded.
The camera guard sets the new maximum of **14.9 mm**. Grip material
above the back drops from 5.11 to 2.73 cm³ in the folded models.
The PETG and full case plates together fall from 57.31 to 47.79 g
including waste, before the cut pin.

The [flat mount study](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#face) places a 56 mm face at the
phone centre. It seats across the folded assembly, 4.56 mm from the
rear glass. Smaller faces can need the loop itself for support.
A ring standing past upright can block seating. Magnetic hold and
charging at this distance are unknown. Try real accessories over a
soft surface.

## Evidence and print status

For the first pickup trials let the ring fall wherever it will. Put
the camera end down and bring the middle finger in from the USB end.
On a miss, note whether the finger met a straight leg, the shaft or
the curve, and whether the phone slid away. A short sequence of first
attempts in the usual pocket tells more than a successful staged lift.

| Item | Print report | What still needs trying |
| --- | --- | --- |
| swivel + trial | None | Which approaches catch after a firm press? Does the pin stay recessed? Are the fold and full turn independent? Does the backed lip hold under diagonal pull? |
| swivel + case | None | Pocket retrieval from the USB end, corner retention, one-handed reach, buttons, both ends, camera, pocket snagging and wear |

[Design and handling evidence](notes/design.md) · [Print and rebuild](notes/build.md) ·
[Source and slice records](beds.json) ·
[Phone dimensions and gauges](../pixel_11_pro_xl/README.md) ·
[Earlier case, print reports and credits](../pixel_11_pro_xl_case/README.md)

OpenAI Codex Cloud · GPT-6 · provider OpenAI · reasoning effort unknown.
Geometry and notes follow the repository licence. The links above retain
the original phone, shell and [profile credits](../pixel_grip/profiles/README.md).
