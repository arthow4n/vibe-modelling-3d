# P5 detachable finger ring

## At a Glance

**Print both layouts for an off-device bench trial.** The ring prints captive in its carrier. There is no separate hinge pin. Peel the flexible plate over a continuous ridge to take the whole module off. The new housing replaces P4's exposed forks and push tabs. Skip the P3 and P4 files for this trial.

| QIDI Q2C • 0.4 mm nozzle • 0.20 mm layers | STEP | Matching STL | Walls / adaptive cubic | Brim |
|---|---|---|---|---|
| Generic PETG housing, rotor and paired hinge | [Mechanism](phone_ring.step) | [Mesh](phone_ring.stl) | 4 / 30% | **Off** |
| TPU 95A plate and rear cap | [Plate and cap](friction.step) | [Mesh](friction.stl) | 2 / 7% | Automatic |

Centre at 100%, supports off. **Keep each layout grouped in its supplied orientation.** On the PETG bed the loop sits between the arms of the carrier on the right. Never auto-arrange these two bodies separately or merge their gaps. The TPU file keeps the earlier filename but now contains two required parts.

[Hinge section and Orca layers](renders/hinge.png) · [Assembly](renders/exploded.png) · [Removal](renders/removal.png) · [Dust paths](renders/dust.png) ([SVG](renders/release.svg)) · [Checks and reproduction](notes/checks.md)

![P5 on the test plate, folded and seen from the back](renders/assembled.png)

## Brief

The owner requested a flat 163 × 77 × 3 mm test plate, a detachable keyed inside flange leaving Ø60 clear, continuous Ø38 swivel, centred double-supported Ø6 folding joint, Ø25 finger opening, 4–5 mm band and nail access. P4 added removal and pocket carry without handling loose parts. P5 prioritizes a genuine print-in-place hinge and dust protection over adjustable drag.

The plate is now flexible TPU. A smooth 60 × 68 mm oval keys the housing without separate slots. Its inside flange is rigid PETG. The hinge centre stays 12.8 mm above the outer plate face. The back projection drops from 8.6 to 6 mm. The folded unit is about 27 mm thick. The 4 mm band reaches 40.5 mm from the swivel centre and may overhang the plate sideways. This fixture uses no phone, dummy, ballast, magnets or nonprinted hardware.

## Assembly and release

![Hinge cross-section and three actual sliced layers](renders/hinge.png)

1. **Free the hinge first.** Let the bed cool. Lift the orange carrier and green loop together, clear loose strings and check the two end gaps against light. Grip close to the barrel and rock a few degrees both ways. Expand the arc gradually. Stop if stuck, whitening, cracking or spreading. Do not lever on the far rim, pry the ears or cut inside the sockets.
2. **Seat the upright loop.** Feed it through the rectangular opening from the wide underside of the blue rotor. The broad orange foot stays underneath. Guide the pair loop-first through the back of the navy housing until the rotor shoulder seats.
3. **Close the back.** Support the housing with the loop clear. Press the purple cap boss-first into the rear bore, working around its rim until the bead seats all the way round. The back should be flush. Reject a proud, buckled or easily displaced cap. The cap provides the rear thrust surface and closes the bearing. It stays installed during ordinary removal.

![Assembly order with the actual printed hinge pair](renders/exploded.png)

## Mount and remove

**Mount from inside.** With the loop upright, align the long axes of the two ovals. Feed the loop through the aperture. Ease the TPU edge over the ridge a little at a time until the rigid flange lies flat against the inside and the entire rim sits below the ridge. Check both sides. Twisting the loop operates only the swivel.

**Remove with inside access.** Over a pad, stand the loop upright. Hold the rigid flange from behind and peel the plate away from one side of the oval. Press on the navy housing toward the inside as you work around the edge. Avoid pushing on the loop or purple cap. Slide the loop through last, then fold it. If necessary use a helper to support the module.

![The plate separates from the complete P5 module](renders/removal.png)

The single grey plate keeps no hardware. The navy housing, blue rotor, orange carrier, green loop and purple cap stay together. Colours show part roles. Grey and purple are TPU, all others PETG.

## Dust and cleaning

The blind sockets have no exposed pin ends. The rotor shoulder and cap bead turn the path into the housing. The heel fills the rotor opening except for running gaps. The plate has a continuous wipeable rim. With it removed, the shallow band between flange and sloped ridge is exposed around the module. Wipe all the way around it before refitting.

![Axial section showing the remaining entrance paths](renders/dust.png)

The moving seams, hinge ends and space beneath the barrel can still admit fine dust or hair. Use a soft brush while moving the unloaded joint. Stop if it grinds. There is no seal or IP claim. The accessory window stays completely open on purpose. A shutter would obstruct that opening or introduce another joint, and a loose plug would defeat one-unit handling.

## Verification, limits and print status

All six CAD groups and both Orca layouts passed their digital checks. Physical performance is unknown. The conical pivots replace the cylindrical pin, with Ø6 at the socket mouths. The rear cap replaces the separate friction washers. Expect play and no guaranteed angle holding. Neither printed retention nor strength, wear, phone fit, pocket comfort or magnetic performance is established.

- Check the empty hinge through both folds and rotate the swivel through a full turn at multiple fold angles. Confirm nail access and check the cap after every mounting cycle.
- Over padding, invert the empty fixture and apply gentle centred and off-axis pulls. Watch the ear spacing, barrel, heel, flange and plate edge. Stop for spreading, permanent movement, cracks, a rolling rim or cap lift. Keep valuable loads away.
- Compare motion before and after repeated cycles and pocket-fabric contact, mounted and detached. Check for lint at the seams, trapped fibres, scuffing, binding or loss of capture. Record the print settings and first failure location. See the [bench plan](notes/checks.md#physical-trial) before load testing.

| Item | Print status | Artifact(s) | User result or remaining physical checks |
|---|---|---|---|
| Test pieces | N/A | No separate coupon | The actual hinge pair can be checked before fitting. |
| Final object | Unknown | [PETG](phone_ring.step) and [TPU](friction.step) | No physical P5 result reported. |

## Source and attribution

[Mechanism](mechanism.py) · [PETG](phone_ring.py) · [TPU](friction.py) · [CAD checks](verification.py) · [Path checks](hinge_paths.py) · [Views](views.py)

Primary model GPT-6.3 Astra, medium reasoning effort, as identified in the owner handoff for this dedicated session. OpenAI Codex Cloud, provider OpenAI. P3 and P4 share this recorded attribution. The owner supplied the integrated brief and follow-ups.

[Reproduce P4 at ddcb713](https://github.com/arthow4n/vibe-modelling-3d/tree/ddcb7137d374d72395f20c07aa24b7577c6cfbfa/model/phone_ring) · [Reproduce P3 at 89a35f2](https://github.com/arthow4n/vibe-modelling-3d/tree/89a35f2663351a637d8fe31ac07e5bda79e3a19a/model/phone_ring)
