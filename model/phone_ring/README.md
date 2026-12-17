# P4 detachable finger ring

## At a Glance

**P4 comes off in one piece.** Both release tabs are part of the flat test plate. Leave the three service clips installed, even for pocket carry. Skip P3, which required disassembly during removal.

Print the **PETG plate** first and dry-fit the eight module parts over a tray. Add the optional TPU washers one joint at a time. This is an unprinted, off-device bench prototype. Keep phones and other valuable loads away.

| Print once | STEP | Matching STL | QIDI Q2C, 0.4 mm nozzle, 0.20 mm layers |
|---|---|---|---|
| Nine structural parts | [PETG](phone_ring.step) | [PETG mesh](phone_ring.stl) | Generic PETG, 4 walls, 30% adaptive cubic |
| Three sets of replaceable washers | [TPU](friction.step) | [TPU mesh](friction.stl) | TPU 95A, 2 walls, 7% adaptive cubic |

Keep each layout flat, centred and at 100%. Preserve the grouping and orientations on import. Use automatic brim, supports off. The bezel prints face down with its keys up, the axle stands on its head, the fork clips lie on their sides and the ring lies flat. Leave the washers in column order until labelled. Check the preview for free tab ends, open slots and two separate prongs per clip. Remove brim, strings and loose material before testing.

[Removal sequence](renders/removal.png) · [Assembled and folded views](renders/assembled.png) · [Exploded assembly with dimensions](renders/exploded.png) · [CAD and slicing evidence](notes/checks.md)

![P4 open, folded and viewed from inside](renders/assembled.png)

## Brief

The owner requested a fully printed, detachable, keyed mechanism on a flat 163 × 77 × 3 mm plate. Removal leaves a Ø60 mm window with two key cutouts for future accessory experiments. The brief calls for positive printed retention, tunable friction, a Ø38 swivel with continuous rotation, a centred double-supported Ø6 hinge folding 0–180°, a Ø25 opening and a 4–5 mm band with nail access. No magnets, glue, metal hardware, dummy phone or ballast are needed.

The owner's follow-up requires the complete module to stay together during mounting, removal and pocket carry. Only intentional service may free small parts. The Ø59.4 pilot now sits inside the window, lowering the hinge centre from 15.8 to 12.8 mm above the front. The 70 mm wide flange bears on the inside of the plate under outward pull. The rear posts still project 8.6 mm behind the plate. The folded assembly is about 31 mm thick including these posts. The loop centre is offset 24 mm and the rim reaches 41.3 mm from the swivel axis, so it can overhang the narrow edge. Phone fit, pocket comfort and magnetic accessory performance are unknown.

## Mount and remove

![Spread the two tabs and slide the upright unit inward](renders/removal.png)

1. **Expose the inside first.** Work above a padded surface. Stand the loop at 90° and align the pin across the short dimension of the plate. Support the module from behind. For a first trial, have a helper support it while you operate the tabs.
2. **Spread both tabs.** Place a nail in each small opening beside the bezel at diagonally opposite free ends. Slide the tabs toward opposite short ends of the plate, about 6 mm at the arrows. Keep them in the plate plane. Stop if they bind or whiten.
3. **Withdraw straight toward the inside.** Once both navy ears are behind the plate, release the tabs and guide the upright loop through the window. Fold it after it clears. The pale plate keeps only its integral tabs and a clear Ø60 opening with key cutouts.
4. **To mount**, spread the tabs, feed the upright loop from inside, line up both ears and seat the flange flat. Release the tabs. Verify both return beneath the ears and the bezel cannot turn or push through. Pull gently on the loop over the pad to check the flange.

The flange, bezel, swivel, ring, headed axle, two long clips, short clip and any installed washers travel together. The render colours distinguish PETG parts by role. Only the purple washers are TPU. Red arrows show motion.

![Keeper section and tab travel](renders/release.svg)

## Assembly and release

![Module parts for initial assembly or service](renders/exploded.png)

Keep the plate aside for this step. With the bezel face down and its posts up, feed the swivel cheeks through from the post side. Seat the Ø45 foot behind the lip. Centre one optional large washer around the flange boss and bring the flange boss-first over the posts, trapping the washer against the foot.

Slide one long fork through each post against the back of the flange. Pinch the prongs together only enough to pass. Check both shoulders spring fully out behind each post with the wide head on the other side. Turn the module over.

Lower the upright barrel between the cheeks with an optional small washer at each end. Feed the headed pin from the left. Align the pin slot parallel to the plate, pinch the short fork and slide it across the pin. Check both shoulders before letting go. Never force the pin or spread the cheeks.

For intentional service over a tray, pinch out the short fork and withdraw the pin to change hinge washers. To change only the swivel washer, lay the module face down with the loop supported, hold the flange down, pinch and withdraw both long clips and lift the flange. Keep the swivel seated. Recheck all clips after service.

## Tuning and bench checks

The foot, lip, rear flange, printed axle and three clips provide capture even with the washers omitted. Without washers, expect play. The TPU plate has one large washer below two small ones in each column. Dimensions are free thicknesses in mm.

| As laid out, left to right | Large swivel washer | Each hinge washer |
|---|---:|---:|
| Loose | 1.4 | 1.0 |
| Nominal contact | 1.6 | 1.2 |
| High interference trial | 2.0 | 1.4 |

Start with the middle column after dry fit. The large washer has 1.6 mm available with the faces seated, up to about 1.8 with clip play. The two small washers share 2.4 mm. For an intermediate hinge trial, combine 1.2 and 1.4. The thickest choices could require excessive compression. Revert to thinner washers if the clip slots or pin do not align freely. Never stack large washers. Printed thickness, surface texture and TPU stiffness determine the actual drag.

- First check both plate tabs and all forks recover, the posts resist rotation, and gentle hand separation cannot free either joint. A clip that slides out, cracks, whitens or stays pinched fails the trial.
- Over a padded bench, move the empty ring through both folded positions and turn the swivel fully at several angles. Lift the far edge with a nail. Check pinch points, binding, rocking and unintended clip movement before putting a finger through.
- Try empty inverted holds over padding. Brush the detached module against pocket fabric over the pad and reject any snag that moves a keeper. Repeat after several cycles and after resting under washer compression. Record actual pin and hole sizes, washer thickness, clip recovery and which combination holds position yet moves by hand. Stop at any damage or release. No safe load, service life or drop protection is established.

## Source and attribution

[PETG layout](phone_ring.py) · [TPU layout](friction.py) · [Parametric mechanism](mechanism.py) · [Verification](verification.py) · [Views](views.py)

P4 and original P3 primary model GPT-6.3 Astra, medium reasoning effort, as identified in the owner's session handoff. Environment OpenAI Codex Cloud. Provider OpenAI. The owner supplied the P3 brief, nominal dimensions and one-unit removal requirement. [P3 source, files and evidence at 89a35f2](https://github.com/arthow4n/vibe-modelling-3d/tree/89a35f2663351a637d8fe31ac07e5bda79e3a19a/model/phone_ring) remain available for reproduction.

## Physical print status

| Item | Print status | Artifact(s) | User result or remaining physical checks |
|---|---|---|---|
| Test pieces | N/A | No separate coupon | Washer choices belong to the integrated trial. |
| Final object | Unknown | [P4](phone_ring.step) and [washers](friction.step) | Awaiting print, assembly, motion, retention, friction, comfort and wear checks. |
