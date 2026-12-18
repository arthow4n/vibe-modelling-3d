# Pixel 11 Pro XL • V5 slide-off grip

## At a glance

**Use both V5 plates, printed separately.** The grip is designed to slide off from outside with the phone installed. Only the initial fitting of the fixed receiver requires an empty case. This release awaits its first physical trial. Keep supporting the phone independently.

| Part | STEP | Mesh | QIDI Q2C • 0.4 mm nozzle |
|---|---|---|---|
| Shell and camera surround | [V5 TPU](slide_case.step) | [STL](slide_case.stl) | TPU 95A assumed, 0.20 mm first then 0.16 mm, two walls, 7% adaptive cubic, auto brim |
| Fixed receiver and complete ring cartridge | [V5 PETG](slide_ring.step) | [STL](slide_ring.stl) | Generic PETG, 0.20 mm, six walls, 60% adaptive cubic, brim off |

Use a fresh plate for each material at 100% centred. Turn off generated supports. Keep each STEP grouped as supplied. Do not split, reorient or auto-arrange the moving frame and rotor. Check Preview for the clear swivel seam and hinge gaps. **No inserts to remove from any TPU port.** The three small clip points under the PETG axle are intentional.

![V5 rear release shown in four steps](renders/v5/release.png)

## First assembly

1. Cool both plates. Clear brim and strings. Compare the three open bottom scallops and pointed top mic with the [section](renders/v5/section.png). Check the printed camera surround for blobs.
2. The PETG piece with two rails stays on the case. The other print is the removable cartridge. Wear eye protection. Support the hoop near its axle, then use fine flush cutters to trim just the three narrow PETG webs under the axle and arms as in the [inherited hinge detail](renders/v4c/hinge.png). Remove fragments. Rock near the axle, then fold and spin gently. Do not spread the arms or force a fused joint. Check both side pads spring back independently.
3. With the phone out, fit the camera surround from inside. Roll one curved end through first. Seat its broad foot evenly. Feed the receiver rails through the two slots from inside, closed ends toward the camera and short isolated stops toward USB. Ease the TPU over each lip a little at a time. Stop for tearing, whitening or force. Both broad feet must sit below the phone seat. Check for hard protrusions or bowing.
4. Practise on the empty shell over padding. Hold the hoop upright. Align the blue frame in the diagram just below both rails, red pads toward USB. Slide toward the camera. Squeeze both pads as they approach the short stops. Once the pads enter the guides, release pressure and continue to the closed ends. Both pads must spring out into the side windows. Pull back gently to check both stops. Never use a cartridge with a stuck or missing catch.

## Remove from outside

Raise the hoop. Pinch both recessed pads inward together, then slide the **frame** toward USB. Keep squeezing for the first few millimetres until the pads enter the guides. Continue sliding about 42 mm total, past both rails, then lift the complete cartridge. Leave the receiver in place. If it binds, return to the seated position and check both pads. Do not pry up on the hoop. Brush lint from the open rails before refitting.

![Receiver, captured rotor, dovetails and open lower rail](renders/v5/section.png)

## Check the first print

- With the shell empty, try a gentle outward pull, an angled pull, a twist and a slide with neither pad pressed, then with each pad separately. Reject unintended movement past either gate, flange lift, rail spreading, TPU peeling, cracks or unreliable return. Cycle the release and check again after resting.
- Remove the cartridge. Seat the phone over padding, button side first. Check all four corners, glass clearance, bottom-edge flexibility, key clicks and return, rocker crosstalk, cable fit, recording and playback. Check camera-bar seating, the widest lens and flash. Look for shadow, glare and pressure marks. Stop if the receiver or guard bears on the phone.
- With the phone supported separately, repeat the attachment and removal checks gently. Fold toward USB for photography. The upright hoop can enter the camera view. Check for snagging and try accessories separately. The fixed plate remains over the magnetic area. No drop, retention, charging or sealing rating.

[Engineering checks, profiles and limits](notes/slide.md) · [Actual crown paths](renders/v5/crown.png) · [Owner report](#verification-and-print-status)

## Tested baseline

Keep [V4S case](supported_case.step) and [V4C grip](captive_ring.step) available for comparison. The buttons and ring worked in the owner trial. Avoid repeating the trapped TPU supports. The [full previous release](https://github.com/arthow4n/vibe-modelling-3d/blob/e3cd1bf42d9dc3dd5a1663776533075afae1e019/model/pixel_11_pro_xl_case/README.md) preserves its pairing, coupons and assembly steps. The older [spread-arm design](compact_ring.step) was questioned on visual review. These modules do not fit V5.

## Owner brief

For V5 the owner asked to tighten camera clearance, resolve all three lower port supports, reduce crown bridging and retain the working buttons and hinge. Remove the complete ring from outside without tools while the phone stays in the case. This supersedes the earlier case-off removal workflow. Normal swivel torque and outward loads must not operate the separate release. Magnetic access is secondary to anchoring.

For V4C Sheng-Han asked to try print-in-place and prevent detachment. Keep the hoop mechanically captive at the hinge and the swivel captured in the installed case. Removal as a whole with the case off remains acceptable.

The owner requested stronger removable TPU retention after V1, protected controls and ports, camera protection with slight table tilt acceptable, and a printable spinning PETG ring. They selected the recessed inside flange and accepted taking the case off for removal. The module should stay together and preserve magnetic access when removed. For V3 Sheng-Han asked for a much larger connection area and suggested shrinking the exposed rotating core.

For V4 the owner prioritised a smaller opening and neck with a broad hidden flange, independent hinge sizing and one-piece removal. Case material over the magnetic area is acceptable. The owner also reported that open holes were difficult to print cleanly and requested shorter unsupported spans while retaining port access. [Original brief and printed-case report](https://github.com/arthow4n/vibe-modelling-3d/tree/73f9913f4c35295e90611da8625af5a8f5b9ee87/model/pixel_11_pro_xl_case)

The owner requested this combined V4S revision with three removable lower supports, a pointed upper microphone, locally flexible covered buttons and a smaller swivel and opening to increase capture.

## Verification and print status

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
| V5 test pieces | N/A | Full layouts only | The earlier coupon omits both the slide and the revised crown. |
| V5 final printable objects | Unknown | [Case](slide_case.step) and [ring](slide_ring.step) | Try the complete sequence above. |
| V4S and V4C | Yes, owner trial | [supported_case.step](supported_case.step) and [captive_ring.step](captive_ring.step) | Buttons and ring worked; camera gap too large. Support removal failed: too difficult to remove. Other physical checks remain open. |

The owner suspects underestimated TPU flexibility. Side clearance, lip engagement and wall compliance remain possible contributors. A rigid stop alone did not establish real retention. [V1 record and files](https://github.com/arthow4n/vibe-modelling-3d/tree/acfa5acdd877c7ae37ea75c92c6e98e46eea62f5/model/pixel_11_pro_xl_case) · [Rejected ring history and requirements](notes/ring_history.md)

## Attribution

OpenAI Codex Cloud, provider OpenAI. V4S, V4C and V5 continue the session identified in the handoff as GPT-6.3 Astra, medium reasoning effort. No independent runtime effort label was exposed. V1 attribution is preserved in the linked record. Sheng-Han supplied the physical feedback and selected the flange architecture.
