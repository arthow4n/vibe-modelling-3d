<a id="at-a-glance"></a>

# Earlier Pixel 11 Pro XL cases and removable ring mechanisms

<a id="pixel-11-pro-xl--v10-covered-lift-off-grip"></a>

**V10 is an earlier removable grip.** For a folding grip,
[compare four designs](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#compare).
The [broad plate](../pixel_pocket/README.md) folds thinnest.
[Bow, Glide and Span](../pixel_three/README.md) test different ways
to lift the grip with a finger. Each needs its own matching case.

**The owner retired the [later detachable ring](../pixel_grip/README.md)
for bulk.** The [base shroud was always printed in PETG](../pixel_grip/feedback.md).
TPU socket instructions below describe historical designs and proposed tests.
The parts, release angles and hinge cleanup below belong
to older designs. Keep each mechanism with its matching case and instructions.

- On the [earlier full case](#verification-and-print-status) (V4S with the
  V4C ring), the buttons and ring worked. The owner could not remove the
  three lower port supports.
- Both [V9 trial pieces](#v9-petg-trial--2026-12-19) were PETG. The joint
  felt strong enough to the owner, but this test left the intended TPU
  socket and full assembly unverified.
- The [covered design](notes/covered.md) (V10) used a wider stationary
  flange to keep lint out and larger locking tabs to resist pull-through.
  There is no physical result for V10.

<details>
<summary>V10 only · print layouts, support removal and 38° collar test</summary>

<a id="v10-layouts"></a>

The blue cover stays still while the orange collar turns underneath it.
The grip lifts out in one piece. The soft lip is designed to sit flush
with the case. The first two plates form the sample. Keep the phone supported.

| Order • QIDI Q2C 0.4 mm | STEP | Mesh | Estimate |
|---|---|---|---|
| 1. TPU 95A socket | [covered_trial.step](covered_trial.step) | [STL](covered_trial.stl) | 60 min |
| 2. PETG cover and collar | [covered_pair.step](covered_pair.step) | [STL](covered_pair.stl) | 28 min |
| 3. Complete PETG grip | [covered_ring.step](covered_ring.step) | [STL](covered_ring.stl) | 58 min |
| 4. TPU case and guard | [covered_case.step](covered_case.step) | [STL](covered_case.stl) | 4 h 21 min |

Use four separate centred plates at 100%, grouped as supplied. Print TPU outside down. The two PETG layouts each include four temporary support pieces. Orca flags a floating cantilever on both PETG plates. The TPU groove also has tangential bridge paths up to 19.22 mm over the recess. Inspect it for sag before inserting the skirt. Inspect the first cover layers over these supports in Preview. Leave automatic support off to protect the moving joints. The colours below identify parts of one PETG print. [Settings, dimensions and evidence](notes/covered.md)

![Folded and raised ring, lift-off and bare back](renders/v10/assembled.png)

## Prepare the sample

1. Cool both prints. Clear TPU brim and strings from the opening and the two shallow circular grooves. Inspect the thin lip for gaps or tearing.
2. Turn the PETG sample bed side up. Wear eye protection. Hold the cover near a tab, then ease that tab toward you, away from the cover. Each support has one 0.60 × 0.80 break point at the white circle. Peel the four pieces off individually. Trim only the remaining nib on the underside of the skirt. Leave the four rounded diagonal lugs intact. Stop if a support is fused. Check the circular underside for sag or burrs before fitting. The complete grip uses the same supports.
3. Hold the wide cover by its edges. Use the two rounded recesses to turn the collar gently between its stops. It prints halfway. Reject binding or separation. The sample omits the hoop and central swivel.

![Underside supports, collar positions and print section](renders/v10/guide.png)

## Try the lock

1. Lay the socket outside up on clean, flat backing with its short notch at 12 o’clock. Match the cover’s raised hood to that notch. Viewed from outside, turn **only the collar counterclockwise** to the stop and insert straight down. Never stretch the windows to force a fit.
2. Turn **clockwise 38°** to the other stop and draw the collar gently outward into the seats. The two finger recesses are now near 4:45 and 7:45. There is no click. Test a gentle turn while pulling outward. Reject any lift-out, peeling or unintended turning.
3. Relax the pull, invert the backed sample, brush across the collar and simulate pocket movement over padding. **Unloaded, the collar can drift.** Reject any sample that moves toward release during handling. Check the recess positions before every pull.
4. Ease the collar toward the case roughly 0.4 mm to clear the shoulders. Turn counterclockwise to the stop and lift straight out. Repeat ten times. With a clean contrasting card behind the socket, inspect for fibres after exposure to a clean fabric pocket. Inspect the lip for folding and uneven contact marks. Compare seated and gently pulled conditions. Never introduce grit near a phone.

![Sections showing the stationary lip, loaded lug, open window and bare case](renders/v10/section.png)

## Check the complete grip

- Wear eye protection. Support the axle and clip all three thin webs flush at both ends, one under each heel and one in the middle. Remove fragments. Leave the bearing seams intact. Check the hinge and both concentric bearings move separately. Raise the hoop for collar access.
- Try the complete grip on the sample, then the empty case over padding. Pull gently outward and obliquely from several directions while watching the collar and shelves. Fold, swivel and simulate pocket handling between checks. Reject free drift, lock motion during swivel, jamming, stretching or backing contact. Do not suspend or yank a phone.
- Clear brim from all three lower ports. Install the guard from inside one curved end first and seat its foot evenly. Fit the phone button side first without the grip. Check corners, lip, buttons and rocker return, cable, microphones, audio, widest lens and flash. Repeat the lock sequence with the phone supported. Check for pressure marks. Park the hoop toward USB for photos.
- The bare back has no runners or raised socket, but the opening exposes the handset. Keep grit out. Small accessories can rock. Charging, sealing and retention are unverified.

</details>

## Earlier designs and trials

V9 remains available. The owner tested its [socket](bayonet_trial.step) and [hub](bayonet_pair.step) in PETG. [V9 case](bayonet_case.step) · [V9 ring](bayonet_ring.step) · [Measurements](notes/bayonet.md) · [Instructions](https://github.com/arthow4n/vibe-modelling-3d/blob/4df2cf8785cb4a4f2eeb063fdb1c144a93e3c025/model/pixel_11_pro_xl_case/README.md). Keep the revisions separate.

The owner declined V8 before printing. [V8 files and comparison](notes/quarter.md) · [Original instructions](https://github.com/arthow4n/vibe-modelling-3d/blob/01918992a126eb692712f78116a021d2551ca8b7/model/pixel_11_pro_xl_case/README.md). Do not mix revisions.

V7 used a turning base and TPU detents. Keep [V7 instructions](https://github.com/arthow4n/vibe-modelling-3d/blob/69acabc2daf46ac634bc008626d1f6105c7bedbe/model/pixel_11_pro_xl_case/README.md) and [V7 evidence](notes/indexed.md) for comparison. Do not mix the tracks and modules.

[Earlier V6 mechanism](notes/key.md) · [V6 trial](key_trial.step) · [V6 grip](key_ring.step) · [V6 shell](key_case.step). The owner reported inadequate engagement with both pieces printed in PETG. Keep these for comparison only.

V5 remains available as a separate pair with a fixed receiver and pinch catches. [V5 TPU](slide_case.step) · [V5 PETG](slide_ring.step) · [V5 checks](notes/slide.md) · [V5 assembly guide](https://github.com/arthow4n/vibe-modelling-3d/blob/14ae0d1287aa1a583d28c14a0db2edb22142f238/model/pixel_11_pro_xl_case/README.md). Do not mix revisions.

Keep [V4S case](supported_case.step) and [V4C grip](captive_ring.step) available for comparison. The buttons and ring worked in the owner trial. Avoid repeating the trapped TPU supports. The [full previous release](https://github.com/arthow4n/vibe-modelling-3d/blob/e3cd1bf42d9dc3dd5a1663776533075afae1e019/model/pixel_11_pro_xl_case/README.md) preserves its pairing, coupons and assembly steps. The older [spread-arm design](compact_ring.step) was questioned on visual review. These modules do not fit V5.

## Owner brief

These requests applied to the individual revisions below. The
[later detachable ring brief](../pixel_grip/README.md#what-to-preserve)
records what the owner wanted to keep when the bulky base was dropped.

V10 follows the PETG trial. Cover the opening with a wider stationary removable flange and keep lint out while increasing lug engagement.

V9 supersedes the slide. Use axial insertion and lift with broad opposed captive lugs on an independent rotary control and a passive flat case.

V8 replaces the V6 and V7 selector action. Slide a flat rectangular base along passive rails, with one captive rotary lug independent of the finger ring as the only lock. The owner rejected the 3B spring and slider sketch. Control play through clearances. No preload, spring, translating bolt, second catch or loose tool.

V7 follows the PETG trial. Make unlocking deliberate and shrink and lower the swivel host while retaining independent rotation.

V6 summarises Sheng-Han's earlier direction. Leave a flush accessory contact face under the camera with the whole module removed. Turn a flat-sided base independently of the swivel, then pull along a short track without a button. Keep the liked V4C hinge and hoop, the shorter crown bridge and the case improvements.

For V5 the owner asked to tighten camera clearance, resolve all three lower port supports, reduce crown bridging and retain the working buttons and hinge. Remove the complete ring from outside without tools while the phone stays in the case. This supersedes the earlier case-off removal workflow. Normal swivel torque and outward loads must not operate the separate release. Magnetic access is secondary to anchoring.

For V4C Sheng-Han asked to try print-in-place and prevent detachment. Keep the hoop mechanically captive at the hinge and the swivel captured in the installed case. Removal as a whole with the case off remains acceptable.

The owner requested stronger removable TPU retention after V1, protected controls and ports, camera protection with slight table tilt acceptable, and a printable spinning PETG ring. They selected the recessed inside flange and accepted taking the case off for removal. The module should stay together and preserve magnetic access when removed. For V3 Sheng-Han asked for a much larger connection area and suggested shrinking the exposed rotating core.

For V4 the owner prioritised a smaller opening and neck with a broad hidden flange, independent hinge sizing and one-piece removal. Case material over the magnetic area is acceptable. The owner also reported that open holes were difficult to print cleanly and requested shorter unsupported spans while retaining port access. [Original brief and printed-case report](https://github.com/arthow4n/vibe-modelling-3d/tree/73f9913f4c35295e90611da8625af5a8f5b9ee87/model/pixel_11_pro_xl_case)

The owner requested this combined V4S revision with three removable lower supports, a pointed upper microphone, locally flexible covered buttons and a smaller swivel and opening to increase capture.

## Verification and print status

### V9 PETG trial • 2026-12-19

Sheng-Han printed both V9 test pieces in **PETG**, including the socket meant for TPU ([V9 baseline](https://github.com/arthow4n/vibe-modelling-3d/commit/cd825b7f8de9768ce25b303cc318ed5e46757ff7)). The assembled test interface felt strong enough to the owner. Loads, print settings and exact input format were not reported. This trial does not establish retention with a TPU socket or with the complete case and grip. Before testing, the owner flagged the small lug overlap as a possible pull-through risk because the TPU shelf can flex. That is a design concern, not an observed failure. For a future revision, the owner would like the assembled interface to keep out dust. No sealing performance was tested. The owner subsequently authorized V10 on December 19.

The owner also suggested revisiting the wider PETG flange from the earlier approved ring base so the base sits snugly against the case. Treat the flange as a candidate for reducing rocking and covering the seam, not as evidence of pull-out strength or a dust seal. Preserve deliberate release and a flush case back with the module removed.

### V8 design review • 2026-12-18

Sheng-Han thought [V8](https://github.com/arthow4n/vibe-modelling-3d/commit/01918992a126eb692712f78116a021d2551ca8b7) looked better and declined to print it. These are design concerns and requested changes. No physical failure, measured load or fit result was reported.

1. Replace the single lug. Direct and oblique pulls should meet broad stops without driving the lock open or lifting over a catch. Isolate ordinary folding and swivel torque from the deliberate rotary release. Use no preload, spring, sliding bolt, loose key, friction lock or TPU clamp.
2. Prefer axial insertion, turn only the actuator, then lift axially when aligned. Keep opposed lugs captive on the removable PETG module and fixed buttressed shelves on the passive TPU case. Key the stationary base if necessary.
3. Only if axial capture is impractical, use a short recessed guide aligned with the case edges and integrate the visible fin. Keep the bare contact surface thin and flush either way.
4. Shrink the actual base and hinge housing. Bring the supports together or merge them if stability and printability allow. Reduce bridging.
5. Move the control closer to the phone centre, outside the normal grip. Round and recess it for deliberate fingertip operation.

### Earlier print evidence

2026-12-18 • V6 trial by context (ded5fa6). Sheng-Han printed the test piece and base plate **both in PETG**. The basic idea looked right, but turning to unlock required almost no deliberate effort, contact felt nearly absent and the base could drop out. Exact files, settings, motion at separation and forces are unknown. The intended TPU fixture remains untested. Nominal CAD bump interference and extrusion paths did not establish real engagement. The owner wants a very deliberate unlock and a shorter, smaller, lower base with independent swivel.

Owner report recorded 2026-12-17. “the camera protection isn't fitting well” and “the button part is hard to press.” The case print is presumed V3 from context. V2 shares both features. Exact file, direction and location of the mismatch, affected key, dimensions, material, orientation, printer and profile are unknown. Other fit and ring results were not reported.

Port feedback recorded 2026-12-17. The owner clarified “All 3 have problems not just C” about USB-C and both lower audio openings, then “Even the top one was not print friendly consider make that diamond shape instead”. Revision, trial versus full print, exact defects, material, printer, profile and orientation are unknown. The V4 automatic probe flagged USB only. It could not establish clean printing on the other three openings.

Full-case report recorded 2026-12-18. The owner reported “orca says abnormal file can't print although slice success go fix” and confirmed the whole case. Exact file, Orca version, point of rejection, transfer method and firmware are unknown. The earlier V4S STEP produced a reproducible four-edge warning in Orca 2.4.2. The corrected STEP imported cleanly and exported a local sliced plate. Printer acceptance remains unknown. [Import fix, verification and troubleshooting](notes/import.md)

V4C ring printability observation, 2026-12-18 (design baseline `cc99f5a`): the owner reports too much bridging at the top of the ring. This prompted a request to reduce unsupported spans at the top of the hoop and inspect that area in the layer preview. The exact spans, settings and effect on the finished part have not been established. The ring and case had not yet been tested at the time of this observation; see the subsequent trial below.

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
| V10 test pieces | Unknown | [Socket](covered_trial.step) and [lock](covered_pair.step) | Inspect support removal, lip contact, drift, TPU peel and lint. |
| V10 final printable objects | Unknown | [Case](covered_case.step) and [grip](covered_ring.step) | Check swivel isolation, release, pull-through, controls and camera. |
| V9 test pieces | Yes, both PETG | [Socket](bayonet_trial.step) and [collar](bayonet_pair.step) | Owner reported adequate retention by feel. TPU retention, wear and dust ingress are unverified. |
| V9 final printable objects | Unknown | [Case](bayonet_case.step) and [grip](bayonet_ring.step) | Check hinge, drift, oblique pull, pressure and camera. |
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

OpenAI Codex Cloud, provider OpenAI. V4S, V4C, V5, V6, V7, V8, V9 and V10 continue the session identified in the handoff as GPT-6.3 Astra, medium reasoning effort. No independent runtime effort label was exposed. V1 attribution is preserved in the linked record. Sheng-Han supplied the physical feedback and selected the flange architecture.
