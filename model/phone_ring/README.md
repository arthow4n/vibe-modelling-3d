# P3 detachable finger ring

## At a Glance

Print the **PETG plate** first and dry-fit all nine pieces over a tray. Add the optional TPU washers one joint at a time. This is an unprinted, off-device bench prototype. Keep phones and other valuable loads away.

| Print once | STEP | Matching STL | QIDI Q2C, 0.4 mm nozzle, 0.20 mm layers |
|---|---|---|---|
| Nine structural parts | [PETG](phone_ring.step) | [PETG mesh](phone_ring.stl) | Generic PETG, 4 walls, 30% adaptive cubic |
| Three sets of replaceable washers | [TPU](friction.step) | [TPU mesh](friction.stl) | TPU 95A, 2 walls, 7% adaptive cubic |

Keep each layout flat, centred and at 100%. Preserve the grouping and orientations on import. Use automatic brim, supports off. The bezel prints face down with its keys up, the axle stands on its head, the fork clips lie on their sides and the ring lies flat. Leave the washers in column order until labelled. Check the preview for open slots and two separate prongs per clip. Remove brim, strings and loose material before testing.

[Assembled and folded views](renders/assembled.png) · [Exploded assembly with dimensions](renders/exploded.png) · [CAD and slicing evidence](notes/checks.md)

![P3 open, folded and viewed from inside](renders/assembled.png)

## Brief

The owner requested a fully printed, detachable, keyed mechanism on a flat 163 × 77 × 3 mm plate. Removal leaves a Ø60 mm window with two key cutouts for future accessory experiments. The brief calls for positive printed retention, tunable friction, a Ø38 swivel with continuous rotation, a centred double-supported Ø6 hinge folding 0–180°, a Ø25 opening and a 4–5 mm band with nail access. No magnets, glue, metal hardware, dummy phone or ballast are needed.

The inside must be accessible. The rear posts extend 9.2 mm behind the plate. The hinge centre sits 15.8 mm above its front face. This deliberately bulky fixture has no verified phone, case or magnetic accessory fit. The loop centre is offset 24 mm from the hinge and its outer edge reaches 41.3 mm from the swivel axis. Allow for a small overhang across the narrow side of the plate. The band is 4.8 × 4.8 mm with rounded finger edges.

## Assembly and release

![Dimensioned P3 components](renders/exploded.png)

1. **Capture the swivel first.** With the bezel keys pointing towards you, feed the two cheeks through its centre from the keyed side. The Ø45 foot stays behind the Ø38.6 lip. Support the foot until the rear flange is secured.
2. **Fit the mounting parts.** Set the Ø70 inside flange into the plate from behind, small central boss facing out. If using TPU, centre one large washer on the boss. Lower the bezel keys through the matching slots from the front. Hold the flange and bezel together.
3. **Lock the back.** Slide one long clip through each key from the side, tapered fork first, flat against the rear flange. Pinch the tips together just enough to pass. Both shoulders must spring fully out beyond the post and the wide head must stay outside the opposite end. Check both clips before releasing your grip.
4. **Fit the hinge.** Drop the upright loop barrel between the cheeks. For TPU, place one small washer at each end of the barrel. Start the headed pin from the left and align each hole as you go. Turn the exposed slot across the pin so the short fork can slide through parallel to the plate. Pinch and insert the short clip, then check both shoulders. Never drive the pin or pry the cheeks apart.
5. **Remove the module** by supporting the swivel, pinching the long clip tips and drawing the heads back. Lift the front assembly away and remove the washer and inside flange. Keep the foot supported to avoid dropping it. For hinge service, pinch out the short clip and withdraw the pin by its head. The pin must come out before the swivel can pass back through the bezel.

## Tuning and bench checks

The foot, lip, rear flange, printed axle and three clips provide capture even with the washers omitted. Without washers, expect play. The TPU plate has one large washer below two small ones in each column. Dimensions are free thicknesses in mm.

| As laid out, left to right | Large swivel washer | Each hinge washer |
|---|---:|---:|
| Loose | 1.4 | 1.0 |
| Nominal contact | 1.6 | 1.2 |
| High interference trial | 2.0 | 1.4 |

Start with the middle column after dry fit. The large washer has 1.6 mm available with the faces seated, up to about 1.8 with clip play. The two small washers share 2.4 mm. For an intermediate hinge trial, combine 1.2 and 1.4. The thickest choices could require excessive compression. Revert to thinner washers if the clip slots or pin do not align freely. Never stack large washers. Printed thickness, surface texture and TPU stiffness determine the actual drag.

- First check the forks recover, the posts resist rotation, and gentle hand separation cannot free either joint. A clip that slides out, cracks, whitens or stays pinched fails the trial.
- Over a padded bench, move the empty ring through both folded positions and turn the swivel fully at several angles. Lift the far edge with a nail. Check pinch points, binding, rocking and unintended clip movement before putting a finger through.
- Repeat after several cycles and after resting under washer compression. Record actual pin and hole sizes, washer thickness, clip recovery and which combination holds position yet moves by hand. Stop at any damage or release. No safe load, service life or drop protection is established.

## Source and attribution

[PETG layout](phone_ring.py) · [TPU layout](friction.py) · [Parametric mechanism](mechanism.py) · [Verification](verification.py) · [Views](views.py)

Primary model GPT-6.3 Astra, medium reasoning effort, as identified in the owner's session handoff. Environment OpenAI Codex Cloud. Provider OpenAI. The owner supplied the integrated P3 brief and nominal dimensions.

## Physical print status

| Item | Print status | Artifact(s) | User result or remaining physical checks |
|---|---|---|---|
| Test pieces | N/A | No separate coupon | Washer choices belong to the integrated trial. |
| Final object | Unknown | [P3](phone_ring.step) and [washers](friction.step) | Awaiting print, assembly, motion, retention, friction, comfort and wear checks. |
