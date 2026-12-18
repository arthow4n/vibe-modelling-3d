# Pixel 11 Pro XL • V8 straight rails and a quarter-turn lock

## At a glance

**V8 was declined at design review. Keep these files for comparison only.** The TPU track has two fixed rails and one fixed ledge. The recessed orange dial on the PETG base turns a single lug behind that ledge. The base stays square and the ring swivels independently. No spring or detent holds the dial in position. This design awaits a physical trial.

| QIDI Q2C • 0.4 mm | STEP | Mesh | Estimate |
|---|---|---|---|
| 1. TPU track coupon | [quarter_trial.step](quarter_trial.step) | [STL](quarter_trial.stl) | 56 min |
| 2. PETG trial base with captive dial | [quarter_key.step](quarter_key.step) | [STL](quarter_key.stl) | 13 min |
| 3. Complete PETG grip including base and dial | [quarter_ring.step](quarter_ring.step) | [STL](quarter_ring.stl) | 44 min |
| 4. TPU case and guard | [quarter_case.step](quarter_case.step) | [STL](quarter_case.stl) | 3 h 56 min |

The trial base omits the hoop and rotor. It is a separate sample. No piece from the trial goes into the final assembly. Use a fresh centred plate at 100% for each file, keep each STEP grouped as supplied and leave generated supports off. The orange, blue and cream parts in the images print together in one PETG colour. [Profiles, measurements and evidence](notes/quarter.md)

![Folded and open V8 grip with a section through both rails](renders/v8/assembled.png)

## Try the lock first

1. Cool both parts and remove brim and strings. Find the recessed groove on the small dial. It prints diagonally, halfway between the two stops. Gently rotate it with a fingertip or fingernail. Stop if fused. There is no separate key.
2. Put the coupon smooth bed face up, narrow extension at the upper right and wide cross opening at the bottom. Back it with a clean flat surface. Hold the base with the dial at the upper right. Turn the groove **vertical**. Lower the broad wings through the cross opening and slide straight up 22.5 mm toward the camera end.
3. At the upper stop, turn **only the dial clockwise 90°** until the groove is horizontal. The lug is now behind the ledge. Check both sides are under their rails. Expect a little movement before the lug takes load. Nothing clicks into place.
4. Test over padding. With the dial horizontal, pull gently toward USB, then outward and at an angle. Try different orientations and repeat ten cycles. Reject dial drift, lift-out, peeling, cracking or any need to bend the track. Verify the slot is horizontal each time. A partly turned dial can allow substantial travel.
5. To remove, support the phone or coupon and push the base toward the camera to unload the lug. Turn the dial **90° counterclockwise** to vertical. Slide straight toward USB 22.5 mm, then lift the whole module out. If it sticks, return it to the top and check alignment. Never pry with the hoop.

![Dial positions and horizontal sections through the lug](renders/v8/lock.png)

## Try the complete grip

- With eye protection, support the hoop near the axle. Clip the three narrow PETG webs under the axle and arms at both ends. The two outer webs lean outward. Remove fragments and free the hinge and swivel gently. Do not cut the bearing seams. Try the complete grip on the coupon, then on the empty case.
- Raise the hoop for access to the dial. With the lock horizontal, fold and spin the ring through a full turn. Stop if it rubs, turns the dial, jams or causes the rails to lift. Check the slot after pocket handling. Do not suspend a phone from this untested grip.
- Clear brim from all three lower scallops. With the grip removed, roll one curved end of the camera guard through from inside and seat the foot evenly. Fit the phone button side first over padding. Check the lip and corners, buttons and rocker return, cable, microphones, sound, widest lens and flash.
- Keep the phone supported while fitting and removing the module. Inspect for grit, pressure marks and bowing. Fold toward USB for photography. The bare back is flush below the camera, but its opening exposes the phone and can let small accessories rock. Charging, sealing and retention remain unverified.

![Quarter-turn release, straight withdrawal and flush bare back](renders/v8/release.png)

## Earlier designs and trials

V7 used a turning base and TPU detents. Keep [V7 instructions](https://github.com/arthow4n/vibe-modelling-3d/blob/69acabc2daf46ac634bc008626d1f6105c7bedbe/model/pixel_11_pro_xl_case/README.md) and [V7 evidence](notes/indexed.md) for comparison. Do not mix the tracks and modules.

[Earlier V6 mechanism](notes/key.md) · [V6 trial](key_trial.step) · [V6 grip](key_ring.step) · [V6 shell](key_case.step). The owner reported inadequate engagement with both pieces printed in PETG. Keep these for comparison only.

V5 remains available as a separate pair with a fixed receiver and pinch catches. [V5 TPU](slide_case.step) · [V5 PETG](slide_ring.step) · [V5 checks](notes/slide.md) · [V5 assembly guide](https://github.com/arthow4n/vibe-modelling-3d/blob/14ae0d1287aa1a583d28c14a0db2edb22142f238/model/pixel_11_pro_xl_case/README.md). Do not mix revisions.

Keep [V4S case](supported_case.step) and [V4C grip](captive_ring.step) available for comparison. The buttons and ring worked in the owner trial. Avoid repeating the trapped TPU supports. The [full previous release](https://github.com/arthow4n/vibe-modelling-3d/blob/e3cd1bf42d9dc3dd5a1663776533075afae1e019/model/pixel_11_pro_xl_case/README.md) preserves its pairing, coupons and assembly steps. The older [spread-arm design](compact_ring.step) was questioned on visual review. These modules do not fit V5.

## Owner brief

V8 replaces the V6 and V7 selector action. Slide a flat rectangular base along passive rails, with one captive rotary lug independent of the finger ring as the only lock. The owner rejected the 3B spring and slider sketch. Control play through clearances. No preload, spring, translating bolt, second catch or loose tool.

V7 follows the PETG trial. Make unlocking deliberate and shrink and lower the swivel host while retaining independent rotation.

V6 summarises Sheng-Han's earlier direction. Leave a flush accessory contact face under the camera with the whole module removed. Turn a flat-sided base independently of the swivel, then pull along a short track without a button. Keep the liked V4C hinge and hoop, the shorter crown bridge and the case improvements.

For V5 the owner asked to tighten camera clearance, resolve all three lower port supports, reduce crown bridging and retain the working buttons and hinge. Remove the complete ring from outside without tools while the phone stays in the case. This supersedes the earlier case-off removal workflow. Normal swivel torque and outward loads must not operate the separate release. Magnetic access is secondary to anchoring.

For V4C Sheng-Han asked to try print-in-place and prevent detachment. Keep the hoop mechanically captive at the hinge and the swivel captured in the installed case. Removal as a whole with the case off remains acceptable.

The owner requested stronger removable TPU retention after V1, protected controls and ports, camera protection with slight table tilt acceptable, and a printable spinning PETG ring. They selected the recessed inside flange and accepted taking the case off for removal. The module should stay together and preserve magnetic access when removed. For V3 Sheng-Han asked for a much larger connection area and suggested shrinking the exposed rotating core.

For V4 the owner prioritised a smaller opening and neck with a broad hidden flange, independent hinge sizing and one-piece removal. Case material over the magnetic area is acceptable. The owner also reported that open holes were difficult to print cleanly and requested shorter unsupported spans while retaining port access. [Original brief and printed-case report](https://github.com/arthow4n/vibe-modelling-3d/tree/73f9913f4c35295e90611da8625af5a8f5b9ee87/model/pixel_11_pro_xl_case)

The owner requested this combined V4S revision with three removable lower supports, a pointed upper microphone, locally flexible covered buttons and a smaller swivel and opening to increase capture.

## Verification and print status

### V8 design review • 2026-12-18

Sheng-Han thought [V8](https://github.com/arthow4n/vibe-modelling-3d/commit/01918992a126eb692712f78116a021d2551ca8b7) looked better and declined to print it. These are design concerns and requested changes. No physical failure, measured load or fit result was reported.

1. Replace the single lug. Direct and oblique pulls should meet broad stops without driving the lock open or lifting over a catch. Isolate ordinary folding and swivel torque from the deliberate rotary release. Use no preload, spring, sliding bolt, loose key, friction lock or TPU clamp.
2. Prefer axial insertion, turn only the actuator, then lift axially when aligned. Keep opposed lugs captive on the removable PETG module and fixed buttressed shelves on the passive TPU case. Key the stationary base if necessary.
3. Only if axial capture is impractical, use a short recessed guide aligned with the case edges and integrate the visible fin. Keep the bare contact surface thin and flush either way.
4. Shrink the actual base and hinge housing. Bring the supports together or merge them if stability and printability allow. Reduce bridging.
5. Move the control closer to the phone centre, outside the normal grip. Round and recess it for deliberate fingertip operation.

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
| V8 test pieces | Declined before printing | [Track](quarter_trial.step) and [trial base](quarter_key.step) | Check dial access and drift, sliding fit, stops and capture. |
| V8 final printable objects | Declined before printing | [Case](quarter_case.step) and [ring](quarter_ring.step) | Check independent motion, pressure, accidental release, wear, controls and camera. |
| V7 test piece | Unknown | [indexed_trial.step](indexed_trial.step) | TPU only. Verify two resistance peaks, positive capture, release and recovery with the V7 grip. |
| V7 final printable objects | Unknown | [indexed_case.step](indexed_case.step) and [indexed_ring.step](indexed_ring.step) | V7 pairing only. See the earlier fit guide. |
| V6 test piece and base plate | Yes, PETG | Exact files unknown, [track reference](key_trial.step) | Almost no unlock resistance, base could drop out. TPU result unknown. |
| V6 final printable objects | Unknown | [Case](key_case.step) and [grip](key_ring.step) | Full TPU assembly unconfirmed. Do not rely on retention. |
| V5 test pieces | N/A | Full layouts only | The earlier coupon omits both the slide and the revised crown. |
| V5 final printable objects | Unknown | [Case](slide_case.step) and [ring](slide_ring.step) | Use the V5 assembly guide linked above. |
| V4S and V4C | Yes, owner trial | [supported_case.step](supported_case.step) and [captive_ring.step](captive_ring.step) | Buttons and ring worked; camera gap too large. Support removal failed: too difficult to remove. Other physical checks remain open. |

The owner suspects underestimated TPU flexibility. Side clearance, lip engagement and wall compliance remain possible contributors. A rigid stop alone did not establish real retention. [V1 record and files](https://github.com/arthow4n/vibe-modelling-3d/tree/acfa5acdd877c7ae37ea75c92c6e98e46eea62f5/model/pixel_11_pro_xl_case) · [Rejected ring history and requirements](notes/ring_history.md)

## Attribution

OpenAI Codex Cloud, provider OpenAI. V4S, V4C, V5, V6, V7 and V8 continue the session identified in the handoff as GPT-6.3 Astra, medium reasoning effort. No independent runtime effort label was exposed. V1 attribution is preserved in the linked record. Sheng-Han supplied the physical feedback and selected the flange architecture.
