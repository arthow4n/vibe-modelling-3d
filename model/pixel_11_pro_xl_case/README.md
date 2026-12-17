# Pixel 11 Pro XL • V2 case and rotating grip

## At a glance

**Print the TPU plate first and check retention without the grip.** V2 is a physical trial. The owner printed V1 and found it too loose. Do not reprint V1 or the standalone P5 ring.

| Print one of each layout | STEP | Matching mesh | QIDI Q2C • 0.4 mm nozzle • 0.20 mm layers |
|---|---|---|---|
| Shell and camera surround | [TPU](pixel_11_pro_xl_case.step) | [STL](pixel_11_pro_xl_case.stl) | 95A assumed, two walls, 7% adaptive cubic, auto brim |
| Swivel disc and U-shaped finger hoop | [PETG](ring.step) | [STL](ring.stl) | Generic PETG, five walls, 35% adaptive cubic, brim off |

Centre each plate at 100% as exported, supports off. Keep the parts separate in their supplied positions. The shell lies screen-up, both flanges face the bed and the hoop lies flat beside the disc. Confirm spool settings and inspect the port roofs and pin ends before fitting.

![V2 front, clear opening, folded and open grip](renders/v2/assembled.png)

Colours distinguish the two parts on each plate. Both teal parts are TPU. Orange and cream are PETG. Grey is the [in-house phone STEP](../pixel_11_pro_xl/pixel_11_pro_xl.step), used only for assembly and checks.

## Fit the shell first

1. Remove strings and brim. Check for curled edges and sag through the [bottom windows](renders/v2/assembly_inspections/ports.png) and [top mic](renders/v2/assembly_inspections/top.png). Fit the camera surround from inside the empty case. Feed one curved end first and work the rounded bead through the opening. Seat the wide flat foot in its recess. Check all around for a twisted rim or a proud inner edge.
2. Over padding, seat the bare phone without the ring module. Start on the button side, guide the bar through the surround and roll the opposite corners over the frame individually. Stop if it needs force, a key binds or a lip folds under. Check all four corners after a gentle side squeeze and after reseating. Reject lift, rattling or a bowed back.
3. Check the 1.5 mm front lip on a clean flat surface, then check that the camera clears the table face-up. A little tilt is intentional. Try the widest camera setting, flash and sensors. Check for dark corners and reflections. Test screen swipes, earpiece, both ends of the volume key, power, audio and a normal charging cable. Check magnetic accessories with the opening empty.
4. Peel back a plain corner and then the next on that side. Lift away from the controls without levering on the screen. Report print settings, measured gaps and which corner gives way. Resolve a loose shell before trying to carry anything by the grip.

## Assemble the ring once

![Inside mounting and hinge detail](renders/v2/installation.png)

1. Inspect the two blind sockets and flat undersides of the pins. Hold the hoop near its ends and spread evenly just far enough for both pins to straddle the central boss, about 2.6 mm per arm. Align and release into both sockets. Stop on whitening, cracking, excessive force or permanent spread. Cycle unloaded. Reject a pin that jumps out, binding, gritty motion or excessive sideways play.
2. With the phone out, stand the hoop upright and feed it from inside through the circular opening. Ease the TPU edge over the shallow outer bead in small steps. Check that the entire inner flange sits below the phone seat. Press around the edge and turn a full revolution. Stop if the flange rises, rubs the phone area or peels through.
3. Test with the empty shell over padding first. Hold the rails and pull gently outward, then off-centre. Watch both pin roots, the TPU surrounding the disc and the corners. Recheck after folding, turning and resting. Only after those checks, refit the phone over a soft surface and repeat gently while supporting its weight separately. Never suspend a valuable load or try a drop test.
4. For photos, fold the hoop onto the disc and turn the curved end toward the **bottom** of the phone. For removal take the phone out, raise the hoop, peel the TPU off the bead and push the disc inward. Keep the hoop attached. The Ø60 mm window stays open. No plug, key or screw is needed.

![Load path and release](renders/v2/seat.svg)

## What changed

- The 2 mm rails have 0.05 mm nominal side clearance. The front return reaches 1.44 mm inside the body outline around all four corners. V1 used 1.7, 0.20 and 0.90 mm respectively. The blind key pockets leave 0.22 mm nominal air at the button faces.
- The [camera guard](renders/v2/assembly_inspections/camera.png) stands 0.9 mm above the nominal bar and flares outward. Printing this captured insert separately keeps the whole back on the bed. A raised ring printed underneath the shell would leave most of the back suspended.
- The [bearing section](renders/v2/assembly_inspections/bearing.png) shows the Ø70 mm flange under the smaller opening. The entire disc rotates in the TPU. The concentric seat distributes outward pull around the perimeter. The shallow external bead limits inward movement. The 3.4 mm back allows 0.6 mm between the seated flange and phone. The phone midpoint is the assumed magnetic centre. Actual coil position, magnetic coupling and accessory fit remain unknown.
- The Ø4.6 mm integral pins snap into blind sockets after printing. This separates fit adjustment from fusion clearance and eliminates the old hinge housing. The hinge sits 5.8 mm below the rotation centre in the illustrated fold so the hoop can lie inside the disc edge. Maximum folded projection is 9.05 mm above the case back. There is no detent or guaranteed holding torque. Brush grit from the seams. No seal or IP rating is claimed.

## Owner brief

The owner requested stronger removable TPU retention after V1, protected controls and ports, camera protection with slight table tilt acceptable, and a printable spinning PETG ring. They selected the recessed inside flange and accepted taking the case off for removal. The module should stay together and preserve magnetic access when removed. The earlier side carrier drawing is superseded.

## Verification and print status

The five [CAD groups](verification.py) passed. The real OrcaSlicer 2.4.2 Q2C jobs completed both matching STLs. The TPU support probe flagged the end openings, where sag still needs checking. PETG had no proposed support. [Engineering evidence, reproduction and limits](notes/v2.md) · [Native assembly](assembly.py)

| Item | Print status | Artifact(s) | User result or remaining physical checks |
|---|---|---|---|
| Test piece(s) | N/A | None | Whole corners, window and flexible rails interact. |
| Previous shell | Yes | [V1 STEP](https://github.com/arthow4n/vibe-modelling-3d/blob/acfa5acdd877c7ae37ea75c92c6e98e46eea62f5/model/pixel_11_pro_xl_case/pixel_11_pro_xl_case.step) | 2026-12-17. Owner printed TPU and reported loose fit. Other checks and actual hardness, dimensions and settings unknown. |
| Final printable object(s) | Unknown | [V2 TPU](pixel_11_pro_xl_case.step) and [V2 PETG](ring.step) | Physical fit, optical performance, load capacity, durability and grip feel untested. |

The owner suspects underestimated TPU flexibility. Side clearance, lip engagement and wall compliance remain possible contributors. A rigid stop alone did not establish real retention. [V1 record and files](https://github.com/arthow4n/vibe-modelling-3d/tree/acfa5acdd877c7ae37ea75c92c6e98e46eea62f5/model/pixel_11_pro_xl_case) · [Rejected ring history and requirements](notes/ring_history.md)

## Attribution

OpenAI Codex Cloud, provider OpenAI. V2 continues the session identified in the handoff as GPT-6.3 Astra, medium reasoning effort. No independent runtime effort label was exposed. V1 attribution is preserved in the linked record. Sheng-Han supplied the physical feedback and selected the flange architecture.
