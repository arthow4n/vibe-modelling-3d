# Pixel 11 Pro XL • V7 turn-and-slide grip

## At a glance

**Print the V7 track in TPU and the grip in PETG first.** The V6 all-PETG trial could drop out. V7 uses a smaller base and two larger pairs of detents designed to flex in TPU. Do not use PETG for this track or mix V6 and V7 parts. The new parts have only been checked digitally.

| QIDI Q2C • 0.4 mm | STEP | Mesh | Estimated time |
|---|---|---|---|
| Track test • TPU | [indexed_trial.step](indexed_trial.step) | [STL](indexed_trial.stl) | 1 h 01 min |
| Complete cartridge • PETG | [indexed_ring.step](indexed_ring.step) | [STL](indexed_ring.stl) | 35 min |
| Full case and camera surround • TPU | [indexed_case.step](indexed_case.step) | [STL](indexed_case.stl) | 4 h 06 min |

Use a fresh centred plate for each file at 100%. Keep each STEP grouped in its supplied orientation. Leave automatic supports off. Use TPU 95A (assumed), 0.20 mm first layer then 0.16 mm, two walls, 7% adaptive cubic and auto brim. Use Generic PETG at 0.20 mm, six walls, 60% adaptive cubic and no brim. Check the swivel seam and hinge gaps in Preview. [Settings, measurements and checks](notes/indexed.md)

![Locked, aligned, slid toward USB and bare](renders/v7/release.png)

## Fit and release

1. Let the parts cool. Clear brim and strings. With eye protection on, support the hoop near its axle and use fine flush cutters to clip only the three narrow webs under the axle and arms. The two outer webs now lean outwards from the swivel. Clip them at both ends. Clear fragments and gently free the fold and swivel. Stop if either binds. Never spread the arms or cut the swivel seam.
2. Face the smooth bed side of the coupon toward you, with the diagonal opening at the bottom sloping down to the right. Lay the coupon flat on a clean hard surface to keep it from bowing. Raise the hoop. Line up the hidden ears with that opening, lower them through and slide the base **31 mm toward the camera**. Turn the outer blue flats **40° counterclockwise** until horizontal. Check both ears are under the shelf.
3. To remove, face the back with the camera up. Pinch the two outer edges of the blue base and turn it **40° clockwise** to the stop. Pull the base **31 mm toward USB**, then lift the whole grip straight out. Check for two distinct resistance peaks, one during the turn and another early in the slide. Stop if either is missing or requires levering. Keep the orange swivel free. Do not lever on the hoop or force the base past a stop.

![Sections showing where the turning and sliding contacts occur](renders/v7/contact.png)

## First physical checks

- Over padding, try gentle straight, angled and sideways pulls while locked on the coupon and again on the empty case. Fold and spin the hoop while watching the flats. Reject creeping rotation, peeling, whitening, cracks, unreliable stops or a sticky bearing. Repeat after cycling and resting. The coupon lacks the case rails and phone support.
- Clear all three lower scallops of brim. They have no inserts. Roll one curved end of the guard through from inside the empty shell and seat the broad foot evenly below the phone seat. With the grip removed, fit the phone button side first. Check corners, front lip, key return and rocker independence, cable, recording, playback, upper mic, camera seating, widest lens and flash.
- Support the phone independently. Check for grit before fitting the grip. Repeat the sequence gently and inspect for rear contact marks or pinching. Fold toward USB for photography. Check any accessory for rocking while supported by hand. Avoid suspending the phone from the grip until retention, wear and behaviour under snags have been tested. No drop, charging or sealing rating.

## What changed

The raised base shrank from 39.8 × 35.3 to 32.8 × 30.2 mm and from 3.2 to 2.0 mm high. The grip folds to 10.05 mm above the TPU. The same 60 mm paddle now sits under more of the shelf. Removing the grip leaves a flush back with an opening that exposes the handset. Keep grit out of it.

![V6 and V7 at the same scale with sections through the ears](renders/v7/compare.png)

## Earlier designs and trials

[Earlier V6 mechanism](notes/key.md) · [V6 trial](key_trial.step) · [V6 grip](key_ring.step) · [V6 shell](key_case.step). The owner reported inadequate engagement with both pieces printed in PETG. Keep these for comparison only.

V5 remains available as a separate pair with a fixed receiver and pinch catches. [V5 TPU](slide_case.step) · [V5 PETG](slide_ring.step) · [V5 checks](notes/slide.md) · [V5 assembly guide](https://github.com/arthow4n/vibe-modelling-3d/blob/14ae0d1287aa1a583d28c14a0db2edb22142f238/model/pixel_11_pro_xl_case/README.md). Do not mix revisions.

Keep [V4S case](supported_case.step) and [V4C grip](captive_ring.step) available for comparison. The buttons and ring worked in the owner trial. Avoid repeating the trapped TPU supports. The [full previous release](https://github.com/arthow4n/vibe-modelling-3d/blob/e3cd1bf42d9dc3dd5a1663776533075afae1e019/model/pixel_11_pro_xl_case/README.md) preserves its pairing, coupons and assembly steps. The older [spread-arm design](compact_ring.step) was questioned on visual review. These modules do not fit V5.

## Owner brief

V7 follows the PETG trial. Make unlocking deliberate and shrink and lower the swivel host while retaining independent rotation.

V6 summarises Sheng-Han's earlier direction. Leave a flush accessory contact face under the camera with the whole module removed. Turn a flat-sided base independently of the swivel, then pull along a short track without a button. Keep the liked V4C hinge and hoop, the shorter crown bridge and the case improvements.

For V5 the owner asked to tighten camera clearance, resolve all three lower port supports, reduce crown bridging and retain the working buttons and hinge. Remove the complete ring from outside without tools while the phone stays in the case. This supersedes the earlier case-off removal workflow. Normal swivel torque and outward loads must not operate the separate release. Magnetic access is secondary to anchoring.

For V4C Sheng-Han asked to try print-in-place and prevent detachment. Keep the hoop mechanically captive at the hinge and the swivel captured in the installed case. Removal as a whole with the case off remains acceptable.

The owner requested stronger removable TPU retention after V1, protected controls and ports, camera protection with slight table tilt acceptable, and a printable spinning PETG ring. They selected the recessed inside flange and accepted taking the case off for removal. The module should stay together and preserve magnetic access when removed. For V3 Sheng-Han asked for a much larger connection area and suggested shrinking the exposed rotating core.

For V4 the owner prioritised a smaller opening and neck with a broad hidden flange, independent hinge sizing and one-piece removal. Case material over the magnetic area is acceptable. The owner also reported that open holes were difficult to print cleanly and requested shorter unsupported spans while retaining port access. [Original brief and printed-case report](https://github.com/arthow4n/vibe-modelling-3d/tree/73f9913f4c35295e90611da8625af5a8f5b9ee87/model/pixel_11_pro_xl_case)

The owner requested this combined V4S revision with three removable lower supports, a pointed upper microphone, locally flexible covered buttons and a smaller swivel and opening to increase capture.

## Verification and print status

2026-12-18 • V6 trial by context (ded5fa6). Sheng-Han printed the test piece and base plate **both in PETG**. The basic idea looked right, but turning to unlock required almost no deliberate effort, contact felt nearly absent and the base could drop out. Exact files, settings, motion at separation and forces are unknown. The intended TPU fixture remains untested. Nominal CAD bump interference and extrusion paths did not establish real engagement. The owner wants a very deliberate unlock and a shorter, smaller, lower base with independent swivel.

Owner report recorded 2026-12-17. “the camera protection isn't fitting well” and “the button part is hard to press.” The case print is presumed V3 from context. V2 shares both features. Exact file, direction and location of the mismatch, affected key, dimensions, material, orientation, printer and profile are unknown. Other fit and ring results were not reported.

Port feedback recorded 2026-12-17. The owner clarified “All 3 have problems not just C” about USB-C and both lower audio openings, then “Even the top one was not print friendly consider make that diamond shape instead”. Revision, trial versus full print, exact defects, material, printer, profile and orientation are unknown. The V4 automatic probe flagged USB only. It could not establish clean printing on the other three openings.

Full-case report recorded 2026-12-18. The owner reported “orca says abnormal file can't print although slice success go fix” and confirmed the whole case. Exact file, Orca version, point of rejection, transfer method and firmware are unknown. The earlier V4S STEP produced a reproducible four-edge warning in Orca 2.4.2. The corrected STEP imported cleanly and exported a local sliced plate. Printer acceptance remains unknown. [Import fix, verification and troubleshooting](notes/import.md)

V4C ring printability observation, 2026-12-18 (design baseline `cc99f5a`): the owner reports too much bridging at the top of the ring. Reduce the amount of unsupported bridging at the top of the hoop in the next revision, and check that area in the sliced layer preview. The exact spans, settings and effect on the finished part have not been established. The ring and case had not yet been tested at the time of this observation; see the subsequent trial below.

Corrected V4S case and V4C grip trial, 2026-12-18 (design baseline `cc99f5a`): the owner printed the full case and tried the ring. The buttons and ring worked in this trial. The built-in supports looked fine after printing, but a subsequent removal attempt was unsuccessful: the owner found them too hard to remove. The later owner handoff identifies all three lower inserts. The attempted method and settings were not specified. Improve access and reduce release effort for the lower port supports without risking the port roofs. The gap between the camera module and the printed surround was larger than desired. Tighten this fit in the next revision without sacrificing installation or obstructing optics; the exact clearance and test settings were not reported. This is not a strength or durability qualification.

Earlier rigid checks did not predict guard fit or pressing effort. V4C passed nine [CAD checks](verification.py) with the reimported parts. See the scoped owner trial above; broader physical verification is still open. [V4C trial and evidence](notes/captive.md) · [Maker references, path checks and limits](notes/v4s.md) · [V4 engineering history](notes/v4.md)

**Support-free reference only.** The unchanged V4 [shell](pixel_11_pro_xl_case.step), [trial](trial.step) and [ring](ring.step) remain available with [their original sources and settings](https://github.com/arthow4n/vibe-modelling-3d/tree/7adde79e17ae95b41e2de9d738d1029b24118774/model/pixel_11_pro_xl_case). Do not mix V4 and V4S modules or use the earlier trial to qualify V4S.

| Item | Print status | Artifact(s) | User result or remaining physical checks |
|---|---|---|---|
| Test piece(s) | Unknown | [supported_trial.step](supported_trial.step) and [buttons.step](buttons.step) | Clip access, release, roof quality, microphone, camera and key feel. |
| V4 baseline | Unknown | trial.step, pixel_11_pro_xl_case.step, ring.step | Latest port report cannot be assigned to a specific plate. |
| Port print report | Yes, layout unknown | Exact file unknown | Owner reported problems with all four openings. See above. |
| Previous shell | Yes | [V1 STEP](https://github.com/arthow4n/vibe-modelling-3d/blob/acfa5acdd877c7ae37ea75c92c6e98e46eea62f5/model/pixel_11_pro_xl_case/pixel_11_pro_xl_case.step) | 2026-12-17. Owner printed TPU and reported loose fit. Other checks and actual hardness, dimensions and settings unknown. |
| Previous assembly | Unknown | [V2 files and evidence](https://github.com/arthow4n/vibe-modelling-3d/tree/fb3c118e14463686102fdb883a11685e716964c2/model/pixel_11_pro_xl_case) | No physical result supplied. Do not mix V2 and V3 plates. |
| Earlier case | Case yes, presumed V3. Ring unknown | [V3 files and report](https://github.com/arthow4n/vibe-modelling-3d/tree/73f9913f4c35295e90611da8625af5a8f5b9ee87/model/pixel_11_pro_xl_case) | Poor camera protection fit and difficult button press. See owner report above. |
| Earlier V4S case | Unknown | [Original full shell](https://github.com/arthow4n/vibe-modelling-3d/blob/9ad30d92112e7eccc26c9cd0493577efa7672406/model/pixel_11_pro_xl_case/supported_case.step) | Reported abnormal file after slicing. Exact input unconfirmed. |
| V4C test piece | Unknown | [hinge_trial.step](hinge_trial.step) | Check bridge sag, web removal, motion, play and folding resistance. |
| V7 test piece | Unknown | [indexed_trial.step](indexed_trial.step) | TPU only. Verify two resistance peaks, positive capture, release and recovery with the V7 grip. |
| V7 final printable objects | Unknown | [indexed_case.step](indexed_case.step) and [indexed_ring.step](indexed_ring.step) | Check empty case first. Confirm contact, free swivel, control feel, optics and phone clearance. |
| V6 test piece and base plate | Yes, PETG | Exact files unknown, [track reference](key_trial.step) | Almost no unlock resistance, base could drop out. TPU result unknown. |
| V6 final printable objects | Unknown | [Case](key_case.step) and [grip](key_ring.step) | Full TPU assembly unconfirmed. Do not rely on retention. |
| V5 test pieces | N/A | Full layouts only | The earlier coupon omits both the slide and the revised crown. |
| V5 final printable objects | Unknown | [Case](slide_case.step) and [ring](slide_ring.step) | Use the V5 assembly guide linked above. |
| V4S and V4C | Yes, owner trial | [supported_case.step](supported_case.step) and [captive_ring.step](captive_ring.step) | Buttons and ring worked; camera gap too large. Support removal failed: too difficult to remove. Other physical checks remain open. |

The owner suspects underestimated TPU flexibility. Side clearance, lip engagement and wall compliance remain possible contributors. A rigid stop alone did not establish real retention. [V1 record and files](https://github.com/arthow4n/vibe-modelling-3d/tree/acfa5acdd877c7ae37ea75c92c6e98e46eea62f5/model/pixel_11_pro_xl_case) · [Rejected ring history and requirements](notes/ring_history.md)

## Attribution

OpenAI Codex Cloud, provider OpenAI. V4S, V4C, V5, V6 and V7 continue the session identified in the handoff as GPT-6.3 Astra, medium reasoning effort. No independent runtime effort label was exposed. V1 attribution is preserved in the linked record. Sheng-Han supplied the physical feedback and selected the flange architecture.
