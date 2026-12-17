# Pixel 11 Pro XL • first TPU case

## At a glance

**Printed and too loose; do not reprint this revision unchanged.** The links below identify the tested design, not a recommended print. [Trial STEP](pixel_11_pro_xl_case.step) · [Matching STL](pixel_11_pro_xl_case.stl) · [Front and controls](renders/assembled/pixel_11_pro_xl_case_inspections/front.png) · [Bottom ports](renders/assembled/pixel_11_pro_xl_case_inspections/ports.png) · [Top mic](renders/assembled/pixel_11_pro_xl_case_inspections/top.png) · [Back](renders/assembled/pixel_11_pro_xl_case_inspections/back.png)

| Printer and material | Placement | Process |
|---|---|---|
| QIDI Q2C, 0.4 mm nozzle, TPU. 95A assumed for slicing. | At 100%, centre with broad smooth back flat on bed, screen opening up, as exported | 0.20 mm, two walls, 7% adaptive cubic, automatic brim, supports off for this trial |

Watch the end openings for droop. **The camera stands 2.6 mm proud** of the case on the reference. Keep it off rough surfaces. No ring parts are needed. Do not reprint the [retired standalone ring](notes/ring_history.md).

## First-fit procedure for the next revision

1. Let the part cool. Clear brim and strings, especially inside the key pockets and across the ports. Check the flat back for curl and the corner lips for splits.
2. Over padding, start with the reference print if available. Seat the button side first, guide the camera through its opening, then roll the opposite corners over one at a time. Stop if a key catches, a lip folds under or the back bows.
3. Check all four corners, side play and the gap around the whole camera root. On a clean flat surface, check for daylight or a freely moving paper strip under the face-down glass. Check screen gestures and the upper earpiece separately.
4. Look straight through **both** ends. Test your normal cable without force, then audio, microphones, power and each end of the rocker with the real device. Check for a held key, neighbouring key activation or missed clicks.
5. Peel the plain upper corner outward, then the lower one, and lift away from the keys. Check recovery after reseating. Report where it binds or lifts, cable size and key feel along with material, scale and profile. Skip drop or hanging tests.

## How the grip would fit

![Bare case, future carrier and cross-section](renders/assembled/carrier.png)

[Editable drawing](renders/assembled/carrier.svg) · [Installed CAD views with the phone in brown and TPU in teal](renders/assembled/pixel_11_pro_xl_case_inspections/sheet.png)

The print keeps the entire central Ø60 mm disk smooth and 1.4 mm thick. A rear socket would add a dirt pocket or take away backing before we know the grip works. With the carrier removed there is no hardware or plug between that surface and a magnetic accessory. Coil location, holding force and charging through TPU remain unknown.

**Non-printable proposal.** Looking at the back, use the body midpoint as XY zero, top positive Y, and outer back as the seating plane. Reserve a Ø38 mm swivel on the normal through zero, a Ø25 opening with a 4 mm band and a 33 mm folded sweep radius. That leaves 8.45 mm to the camera opening. Aim for at most 6 mm total added folded depth, including the bridge, with a separate supported axle and a nail lift under the loop. These are packaging targets. The old loose printed-in-place joint is closed.

A rigid printed PETG bridge would span the 80.3 mm body **9–21 mm below centre**, clearing the volume pocket by 2.85 mm. Hook the fixed shoe around the plain rail, seat the bridge, then close the other shoe with a recessed captive printed screw under a cover. Target 1.6 mm inward reach over each TPU rim, keeping both toes outside the screen opening. Pull away from the back loads the axle, swivel shoulder, bridge and both front lips. Side grip would rely on TPU compression for resistance to sliding along Y. The 15 mm offset also tends to rock the carrier. Check slip, peel, screw retention, swipe access, lint and folded bulk before trusting any load. For release retract the moving shoe 4 mm, tip away, unhook and pocket as one piece. No loose key, exposed press tab or shell slot. No mechanism has been built or qualified.

## Verification, limits and print status

The only phone input was the [in-house revision 2 STEP](../pixel_11_pro_xl/pixel_11_pro_xl.step). The [owner's earlier full print](../pixel_11_pro_xl/README.md) roughly seated in another case but its end openings missed. One unspecified revised end coupon aligned. That leaves the other end, full revised fit and actual tolerances unresolved.

- [Source](pixel_11_pro_xl_case.py) and [seated checks](check_fit.py) use the same frame. Rotate the phone 180° about Y and lift 9.9 mm for printing coordinates. CadQuery 2.8.0 returned valid shell geometry. Seated overlap was below 0.000001 mm³. Rigid shifts 0.1 mm into the back and 1 mm toward the screen hit material. The 1.7 mm rails wrap R12.5 phone corners with 0.20 mm nominal side clearance. The rounded lip stands 1.1 mm above glass and returns 0.9 mm inside the widest body outline. Installation requires local TPU stretch. No force or impact prediction.
- A 1.5 mm enlarged camera witness clears the 72.9 × 28 opening. The USB window passes a 12 × 6 rectangular gauge, the lower audio windows 11 × 3 each and the top 3 × 2. Key centres are Y 28.95 and 5.4 mm. The seated Boolean caught an early top-edge versus centre error. Three tactile pads cover closed walls with 0.22 mm nominal room to the key faces. This reduces direct dirt entry at the keys. Ports remain open and there is no IP claim.
- The broad back supports seven nominal layers. A 0.85 mm bed bevel and 45° inward return limit unsupported growth. The 11 mm build fits the Q2C. Peeling can still split layers. OrcaSlicer 2.4.2 completed plate 1 of the matching STL with no notices, 230 °C nozzle and a 9 mm³/s preset limit. Confirm spool settings. GUI STEP import was not tested.
- **Support review.** The 30° automatic tree probe proposed support and interface paths at the end roofs. The primary support-off job spans about 9.6–10.5 mm on overhang walls between solid jambs at Z7.8 and 9.2. Try unsupported to avoid bonding TPU inside those short passages. If sag obstructs them, revise the roofs or support locally through the open ends. Across each pad centre at Z3.4–7.0 the slice retained three or four paths per layer, including 0.42/0.45 mm paths at Z5.2. Stiffness and click feel remain physical questions.

| Item | Print status | Artifact(s) | User result or remaining physical checks |
|---|---|---|---|
| Test piece(s) | N/A | None | A full shell tests coupled corner seating and flex. |
| Final printable object(s) | Yes | [Trial STEP](pixel_11_pro_xl_case.step) · [STL](pixel_11_pro_xl_case.stl) | 2026-12-17: owner printed the TPU shell and reported that it fit too loosely. Retention failed; other fit checks were not reported. |

**Lesson for the next revision:** The owner suspects the shell flexes more than the design allowed for. The rigid overlap check and successful slice did not verify holding force; the report does not establish whether the looseness came from side clearance, lip engagement, wall flex or a combination. Actual TPU hardness, print settings and cooled dimensions were not reported. Design for stronger retention in TPU, then check whether the corners stay seated and the shell stays on during normal handling and grip, while remaining removable without pulling against keys or putting pressure on the glass. Do not rely on the shell to carry a ring load until its retention has been tested.

## Attribution

OpenAI GPT-6.3 Astra, medium reasoning effort per task handoff, OpenAI Codex Cloud. The owner specified TPU and supplied the product direction and earlier physical reports.

Reproduce from repository root with a writable HOME for Orca scratch.

```sh
./execute.py model/pixel_11_pro_xl_case/check_fit.py
./evaluate_model.py model/pixel_11_pro_xl_case/pixel_11_pro_xl_case.py --views none --slice \
  --slice-placement center \
  --slice-keep-run --report .execution/shell.json --summary \
  --slice-printer .codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json \
  --slice-process model/filament_swatch_box_study/notes/quiet_q1_profiles/tpu_020_2walls_7percent.json \
  --slice-filament model/tpu_damping_box/profiles/tpu95a.json
./evaluate_model.py model/pixel_11_pro_xl_case/pixel_11_pro_xl_case.py --inspect all --output-dir renders/assembled --width 760 --height 900 --report .execution/case.json --summary
```
