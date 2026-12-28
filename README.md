# Vibe modelling in 3D

[**Browse the workshop**](https://arthow4n.github.io/vibe-modelling-3d/) · [Models and print files](#models) · [Interactive reviews](#open-3d-reviews-from-a-link) · [Modelling tools](#modelling-tools)

Design in chat with Codex Cloud or Antigravity for a QIDI Q2C.
Start with what the object should make easier. The agent develops the
design, tests it and brings back the views, files and recommendation.
[Agent instructions](AGENTS.md) · [Specialist references](.agents/skills/)

## On the bench

**Dental kit.** Keep the head on. Lift the hood while the cup holds the brush and toothpaste upright.
[Press and lift](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#open) ·
[Take the tube](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#reach&at=2) ·
[Why the catch can bind](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#release) ·
[13 g grip trial and kit files](model/dental_cup/print.md)

**Sunglasses.** Shrink the two hinges. Keep E’s printed lock, opening motion and liner seats.
[Compare the backs](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-e.html#printed) ·
[See inside](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-e.html#open) ·
[Alternate catch](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#open) ·
[30 g hinge trial and case files](model/sunglasses_shell/README.md#making-the-smaller-hinges)

**Pixel case.** Turn the loop to suit either hand. Press and sweep the separate dial to take the grip off the case.
[Hold the phone](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-grip.html#hold) ·
[Release the grip](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-grip.html#remove) ·
[Try the ultrawide](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-grip.html#camera) ·
[Find the release in one colour](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-grip.html#remove&detail=1&plain=1) ·
[22 g grip, 9 g seat and case files](model/pixel_grip/print.md)

### Open 3D reviews from a link

Open a model and drag to turn it. In the current prototypes, tap a surface
and choose **Copy for chat**. Paste the link with your feedback to show the
exact view and the spot you mean. [Publishing a review](cad_inspection/README.md#share-a-review-on-github-pages)

| Review | Subject | What to look for | Views |
| --- | --- | --- | --- |
| [Upright dental kit](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html) | Unprinted · 265 mm tall | Compare lifting before and after pressing the catch. Try the flat seal at an angle. | [Packed and open](docs/images/dental/pair.webp) · [Press and lift](docs/images/dental/press.webp) · [Take the tube](docs/images/dental/tube.webp) |
| [E with smaller hinges](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-e.html) | Unprinted · 98.75 mm deep | Switch between the two backs at the same scale. The front matches E. | [Smaller hinges](docs/images/sunglasses/e-new.webp) · [Compare the backs](docs/images/sunglasses/e-old.webp) · [See inside](docs/images/sunglasses/e-inside.webp) |
| [Alternate two-thumb catch](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html) | Unprinted · 96 mm deep | Guide the lid and find the frame that only fits when shut. Compare with the printed case. | [Open box](docs/images/sunglasses/inside.webp) · [Open the lid](docs/images/sunglasses/two.webp) · [Lift the glasses](docs/images/sunglasses/four.webp) |
| [Pixel 11 Pro XL grip](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-grip.html) | Unprinted · 24 mm finger opening | Try turning under load and see when the loop gets into a photo. | [Mounted grip](docs/images/pixel/up.webp) · [Hold the phone](docs/images/pixel/right.webp) · [Release the grip](docs/images/pixel/press.webp) |
| [Why the tray failed](https://arthow4n.github.io/vibe-modelling-3d/reviews/sink-kit.html) | Dental kit · Rejected | Slide a section through the palm. Compare the full hand with the simpler contact shapes. | [Both hands](docs/images/sink-grip.png) · [Open](docs/images/sink-open.png) · [Packed](docs/images/sink-packed.png) |
| [The failed recessed lock](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-lock.html#view=drive-06) | Failed print trial | A 13 mm gauge meets the rim. The pink circle tests clearance. The slider positions were imposed, so this replay cannot show a hand driving it. | [Exterior](docs/images/outside.png) · [Section](docs/images/seated.png) |
| [Lift or tip?](https://arthow4n.github.io/vibe-modelling-3d/reviews/hinge-release.html#view=fixed-02) | Sunglasses case | Two hinge assumptions change which half moves first. Compare the front edge 60 ms after release. | [Stiff hinge](docs/images/fixed.png) · [Free hinge](docs/images/free.png) |
| [Tap or press?](https://arthow4n.github.io/vibe-modelling-3d/reviews/press-581a3afee775.html) | Contact simulation | The same 3 mm target gives two outcomes. Inspect how speed changes the rocking motion after release. | [Tap](docs/images/tap.png) · [Slow press](docs/images/press.png) |

## Models

Open the model name for materials, settings, assembly and print history.
**Unknown** means there is no confirmed result for that revision. N/A means
no separate trial applies. [Status definitions](.agents/skills/cadquery-3d-design/references/physical-experiments.md#standard-per-object-print-status-record)

### Printed objects

| Model and instructions | Sample | Finished object | Decision | Files |
| --- | --- | --- | --- | --- |
| [Book reading plate](model/book_reading_plate/README.md) | L joint worked | Printed | Join the PETG halves with four printed screws. | [Left STEP](model/book_reading_plate/plate_left.step) [STL](model/book_reading_plate/plate_left.stl) · [Right STEP](model/book_reading_plate/plate_right.step) [STL](model/book_reading_plate/plate_right.stl) · [Screws STEP](model/book_reading_plate/screws.step) [STL](model/book_reading_plate/screws.stl) · [Credits](model/book_reading_plate/README.md#attribution) |
| [Sunglasses case E](model/sunglasses_case/notes/printing_and_design.md) | D and E accepted | Printed | E works. Its hinge still looks bulky. | [STEP](model/sunglasses_case/sunglasses_case.step) [STL](model/sunglasses_case/sunglasses_case.stl) · [Credits](model/sunglasses_case/notes/provenance.md) |
| [Sunglasses liner S16](model/sunglasses_case_liner/README.md) | Floor tested | Printed | Fit and damping worked with the E shell. | [STEP](model/sunglasses_case_liner/sunglasses_case_liner.step) [STL](model/sunglasses_case_liner/sunglasses_case_liner.stl) · [Credits](model/sunglasses_case_liner/README.md#attribution) |
| [Charger and cable holder](model/macbook_charger_holder/notes/README.md) | Skipped | Printed | Wind the cable around the cradle. Check the remix licence. | [STEP](model/macbook_charger_holder/macbook_charger_holder.step) [STL](model/macbook_charger_holder/macbook_charger_holder.stl) · [Credits](model/macbook_charger_holder/notes/provenance.md) |
| [50 mm jar](model/vaseline_container/README.md) | N/A | Printed | Matching jar and threaded lid. | [STEP](model/vaseline_container/vaseline_container.step) [STL](model/vaseline_container/vaseline_container.stl) · [Credits](model/vaseline_container/README.md#attribution) |
| [Transfer spatula](model/vaseline_transfer_spatula/README.md) | N/A | Printed | Good handle fit. The full length takes storage space. | [STEP](model/vaseline_transfer_spatula/vaseline_transfer_spatula.step) [STL](model/vaseline_transfer_spatula/vaseline_transfer_spatula.stl) · [Credits](model/vaseline_transfer_spatula/README.md#attribution) |
| [Filament swatch](model/filament_archive_swatch/README.md) | N/A | Printed | Set the label in the 80 × 50 × 2 mm source. | [OpenSCAD](model/filament_archive_swatch/filament_archive_swatch.scad) · [Credits](model/filament_archive_swatch/README.md#attribution) |
| [Swatch storage and display](model/filament_swatch_box_study/README.md) | N/A | Archive printed | R2 A holds 15 cards. J4 display cards still tilt. Skip the vase hood. | [Base STEP](model/filament_swatch_box_study/archive_r2_walled_15.step) [STL](model/filament_swatch_box_study/archive_r2_walled_15.stl) · [Hood STEP](model/filament_swatch_box_study/cap_g_hood_5.step) [STL](model/filament_swatch_box_study/cap_g_hood_5.stl) · [Keys STEP](model/filament_swatch_box_study/cap_i_grip_keys.step) [STL](model/filament_swatch_box_study/cap_i_grip_keys.stl) · [Credits](model/filament_swatch_box_study/README.md#attribution) |
| [Postcard display](model/postcard_display/README.md) | N/A | Wave printed | Wave works. Other forms have no reported result. | [STEP](model/postcard_display/postcard_wave.step) [STL](model/postcard_display/postcard_wave.stl) · [Credits](model/postcard_display/README.md#attribution) |
| [Faceted tray](model/faceted_storage_tray/README.md) | Coupons unknown | H printed | H Soft worked. Other patterns have no reported result. | [STEP](model/faceted_storage_tray/variants/h_soft/h_soft.step) [STL](model/faceted_storage_tray/variants/h_soft/h_soft.stl) · [Credits](model/faceted_storage_tray/README.md#attribution) |
| [Dental liner L20](model/dental_travel_case_liner/README.md) | G08 and G16 tested | Printed | Earlier rotary case only. Insertion was tight and the floor uneven. | [STEP](model/dental_travel_case_liner/rotary_l20_uniform_liner.step) [STL](model/dental_travel_case_liner/rotary_l20_uniform_liner.stl) · [Credits](model/dental_travel_case_liner/notes/uniform_l20.md#engineering-notes-and-attribution) |

### Current prototypes

| Model and instructions | Sample | Finished object | Decision | Files |
| --- | --- | --- | --- | --- |
| [Upright dental kit](model/dental_cup/README.md) | Unprinted | Unprinted prototype | Check the two grips before making the kit. | [Trial STEP](model/dental_cup/seat_trial.step) · [Trial STL](model/dental_cup/seat_trial.stl) · [Both plates and settings](model/dental_cup/print.md) |
| [E with smaller hinges](model/sunglasses_shell/README.md) | Unprinted | Unprinted prototype | Check both smaller bearings on a short strip. The two-thumb alternate has its own files. | [Hinge STEP](model/sunglasses_shell/hinge_trial.step) [Case STEP](model/sunglasses_shell/compact_e.step) [STL](model/sunglasses_shell/compact_e.stl) [Alternate](model/sunglasses_shell/print.md) |
| [Pixel 11 Pro XL grip](model/pixel_grip/README.md) | Unprinted | Unprinted prototype | Free the two tabs and try the guarded release off the phone. | [Grip STEP](model/pixel_grip/grip_trial.step) · [Test seat STEP](model/pixel_grip/seat_trial.step) · [Shell STEP](model/pixel_grip/pixel_case.step) · [STLs and assembly](model/pixel_grip/print.md) |

### Trials and decisions

| Model and instructions | Sample | Finished object | Decision | Files |
| --- | --- | --- | --- | --- |
| [Sink tray](model/sink_kit/README.md) | No | Rejected | Do not print. Fingers cross the rim and grip post. Needs a counter to open. | [Hands](model/sink_kit/hand-check.mjs) · [Decision](model/sink_kit/README.md#where-the-hands-run-out-of-room) |
| [Dental travel case](model/dental_travel_case/README.md) | Failed hand trial | On hold | Do not print the inset design. The slider was unusable. The older rotary teeth broke. | [Failure](model/dental_travel_case/notes/inset_mini.md#physical-feedback) · [Credits](model/dental_travel_case/notes/provenance.md) |
| [Pixel 11 Pro XL case V10](model/pixel_11_pro_xl_case/README.md) | V9 PETG tested | V10 unknown | Earlier socket study. See the current Pixel grip for the guarded dial. | [Socket STEP](model/pixel_11_pro_xl_case/covered_trial.step) [STL](model/pixel_11_pro_xl_case/covered_trial.stl) · [Lock STEP](model/pixel_11_pro_xl_case/covered_pair.step) [STL](model/pixel_11_pro_xl_case/covered_pair.stl) · [Credits](model/pixel_11_pro_xl_case/README.md#attribution) |
| [U-lock rings](model/biltema_lock_ring/README.md) | 8.5 mm worked | 8.3 mm unknown | Preserve full lock travel. Avoid the tight 8.8 mm grip. | [8.5 STEP](model/biltema_lock_ring/grip_85.step) [STL](model/biltema_lock_ring/grip_85.stl) · [8.3 STEP](model/biltema_lock_ring/grip_83.step) [STL](model/biltema_lock_ring/grip_83.stl) · [Credits](model/biltema_lock_ring/README.md#attribution) |
| [Cord and key-ring connector](model/double_ended_connector/README.md) | D unknown | Study | Eight parts and four turns per gate. No load rating. | [STEP](model/double_ended_connector/d_barrel_gate.step) [STL](model/double_ended_connector/d_barrel_gate.stl) · [Credits](model/double_ended_connector/README.md#attribution) |
| [TPU coil cord R9](model/tpu_coil_cord/README.md) | R9 printed | Short trial | Relieved corners felt less prominent. Full length deferred. | [STEP](model/tpu_coil_cord/coil_r9_corner_recess.step) [STL](model/tpu_coil_cord/coil_r9_corner_recess.stl) · [Credits](model/tpu_coil_cord/README.md#attribution-and-reproduction) |
| [TPU damping panels](model/tpu_damping_box/README.md) | G08 and G16 printed | Study | G16 helped modestly. L20 remains the usual choice. | [Credits](model/tpu_damping_box/README.md#attribution) |

### Tools and references

| Model and instructions | Sample | Finished object | Decision | Files |
| --- | --- | --- | --- | --- |
| [Pixel 11 Pro XL reference](model/pixel_11_pro_xl/README.md) | One end fitted | Reference | Use the end gauges first. The tested end is unspecified. | [Top STEP](model/pixel_11_pro_xl/top_coupon.step) [STL](model/pixel_11_pro_xl/top_coupon.stl) · [Bottom STEP](model/pixel_11_pro_xl/bottom_coupon.step) [STL](model/pixel_11_pro_xl/bottom_coupon.stl) · [Credits](model/pixel_11_pro_xl/README.md#attribution) |
| [Rounded storage tray](model/storage_tray/README.md) | N/A | Unknown | 220 mm square inside. Also used for CAD checks. | [STEP](model/storage_tray/storage_tray.step) [STL](model/storage_tray/storage_tray.stl) · [Credits](model/storage_tray/README.md#attribution) |
| [Corner flow test](model/corner_flow_test/README.md) | N/A | Unknown | Use spiral vase mode for this calibration shell. | [STEP](model/corner_flow_test/CornerFlowTest.step) [STL](model/corner_flow_test/CornerFlowTest.stl) · [Credits](model/corner_flow_test/README.md#attribution) |
| [Glove drying insert](model/glove_drying_insert/README.md) | Unknown | Unknown | Open lattice for airing a glove. | [STEP](model/glove_drying_insert/glove_drying_insert.step) [STL](model/glove_drying_insert/glove_drying_insert.stl) · [Credits](model/glove_drying_insert/README.md#attribution) |
| [Latch coupons](model/dental_latch_study/README.md) | Unknown | Study | Historical comparison of two catch orientations. | [Credits](model/dental_latch_study/README.md#attribution) |

### Stopped projects

| Model and instructions | Sample | Finished object | Decision | Files |
| --- | --- | --- | --- | --- |
| [Phone stand V1–V3](model/analysis_phone_stand/README.md) | N/A | Declined | The stand did not justify the space. Do not print. | [Credits](model/analysis_phone_stand/README.md#attribution) |
| [Circular vent enclosure](model/circular_vent_enclosure/README.md) | N/A | Discontinued | Printed and rejected for damping. Do not print. | [Credits](model/circular_vent_enclosure/README.md#engineering-record-and-attribution) |

### How to interpret the records

- **Agent effort records:** Linked `agent_effort.md` files give historical token categories and timing samples with explicit scopes; they supplement creator provenance and do not measure product quality.
- **Reusable lessons:** See [reusable model lessons](.agents/skills/cadquery-3d-design/references/reusable-model-lessons.md) for tested interfaces and transfer limits.
- Three early swatch-storage concepts (sliding, lift-off, upright) were removed after user feedback exposed [problems with the underlying designs](.agents/skills/cadquery-3d-design/references/design-decisions.md#whole-object-form-and-handling). They remain in Git through `d37763c`, with a minimal solver fixture in [`rounded_snap`](physical_analysis/experiments/ipc/fixtures/rounded_snap/README.md).

## Modelling tools

The cloud [setup script](.agents/setup.sh) provisions missing system tools on
supported Ubuntu images and syncs [locked dependencies](uv.lock).
On a provisioned worker use `uv sync --locked` or `uv run --locked`.
For the first look, try `./evaluate_model.py model/storage_tray/storage_tray.py --review --summary`.

- **CAD build, views & exports:** `./evaluate_model.py model/<object>/<object>.py --export` (add `--slice` for a reference OrcaSlicer STL smoke check; see [CAD operation details](execution/README.md#cad-evaluation-and-exports) and [execution contracts](execution/README.md)).
- [Physical analysis](physical_analysis/README.md) covers force and moment balance, deflection and contact. [Design backwards from a press](physical_analysis/README.md#design-backwards-from-a-press) or [release a lid](physical_analysis/README.md#what-happens-when-you-let-go) to see how a MuJoCo experiment drives the CAD review.
- **Assembly geometry:** [assembly_geometry/README.md](assembly_geometry/README.md) for named multi-part placement, clearance, and rigid-path checks.
- **Reusable inspection views:** [cad_inspection/README.md](cad_inspection/README.md) for named cameras, close-ups, sections and annotations composed with assembly/check results through the evaluator.
- **Product verification:** [product_verification/README.md](product_verification/README.md) links user intent, variant checks, and scoped physical evidence via `model/<object>/verification.py`.
- [Articulated human interaction](.agents/skills/articulated-human-interaction/SKILL.md) covers MuJoCo/SciPy kinematic reach and collision screening.
- **Optional latency telemetry:** [performance/WORKFLOW.md](performance/WORKFLOW.md#optional-machine-setup-and-future-clones) documents optional local Codex telemetry setup.

## Licensing

This is a mixed-license repository. [MIT](LICENSE) is the default for repository-owned material; object-specific licences and third-party notices take precedence for their stated files.

| Object | Licence | Attribution |
| --- | --- | --- |
| [Continuous outer hand](docs/objects/webxr-hand.mjs) | [MIT](docs/objects/webxr-license.txt) | [WebXR Input Profiles](https://github.com/immersive-web/webxr-input-profiles/blob/f4992299601614adbfefd398dc8e281556bb7444/packages/assets/profiles/generic-hand/right.glb) · Seams welded and registered to the MyoArm wrist |
| [MyoSim hand coordinates](docs/objects/myohand.mjs) | [Apache 2.0](docs/objects/myosim-license.txt) | [MyoArm 0.2.3](https://github.com/MyoHub/myo_sim/blob/0a3e0814f68d01be9bd0700054d759236e1ea951/myo_sim/models/arm/assets/myoarm_r_chain.xml) · Wrist frame, millimetres and reflection for the opposite side |
| [Integrated MacBook charger holder](model/macbook_charger_holder/) | [CC BY-NC-SA 4.0](model/macbook_charger_holder/LICENSE) | [Original model and modifications](model/macbook_charger_holder/ATTRIBUTION.md) |
| [TPU damping-box Orca snapshots](model/tpu_damping_box/profiles/) — profile JSONs only | [AGPL-3.0](model/tpu_damping_box/profiles/LICENSE.txt) | [Orca/Qidi sources and changes](model/tpu_damping_box/profiles/ATTRIBUTION.md); model geometry retains the default licence |
| [Pixel grip PETG and TPU processes](model/pixel_grip/profiles/) — profile JSONs only | [AGPL-3.0](model/dental_cup/profiles/LICENSE.txt) | [Orca/Qidi sources and changes](model/pixel_grip/profiles/README.md) |
| [Sunglasses case PETG process](model/sunglasses_shell/profiles/) — profile JSON only | [AGPL-3.0](model/dental_cup/profiles/LICENSE.txt) | [Orca/Qidi sources and variable wall setting](model/sunglasses_shell/profiles/README.md) |
| [Dental stand PETG process](model/dental_cup/profiles/) — profile JSON only | [AGPL-3.0](model/dental_cup/profiles/LICENSE.txt) | [Orca/Qidi sources and solid-fill changes](model/dental_cup/profiles/ATTRIBUTION.md) |
| [Dental TPU Orca processes](model/dental_travel_case_liner/profiles/) — profile JSON only | [AGPL-3.0](model/dental_travel_case_liner/profiles/LICENSE.txt) | [Source and layer-height changes](model/dental_travel_case_liner/profiles/ATTRIBUTION.md); liner geometry retains the default licence |
| [Dental short-lap Orca process](model/dental_travel_case/notes/short_lap/profiles/) — profile JSON only | [AGPL-3.0](model/dental_travel_case/notes/short_lap/profiles/LICENSE.txt) | [Source and three-wall change](model/dental_travel_case/notes/short_lap/profiles/ATTRIBUTION.md); geometry retains the default licence |
| [Rotary indexed-trial](model/dental_travel_case/notes/rotary_refinement/profiles/) / [solid printed-fastener](model/dental_travel_case/notes/printed_fasteners/profiles/) Orca processes — profile JSONs only | [AGPL-3.0](model/dental_travel_case/notes/rotary_refinement/profiles/LICENSE.txt) | [Original support change](model/dental_travel_case/notes/rotary_refinement/profiles/ATTRIBUTION.md), [solid fastener change](model/dental_travel_case/notes/printed_fasteners/profiles/ATTRIBUTION.md) |
| [Swatch Q1 Orca profile snapshots](model/filament_swatch_box_study/notes/quiet_q1_profiles/) — profile JSONs only | [AGPL-3.0](model/filament_swatch_box_study/notes/quiet_q1_profiles/LICENSE.txt) | [Orca/Qidi source and snapshot changes](model/filament_swatch_box_study/notes/quiet_q1_profiles/ATTRIBUTION.md); Q1 model geometry retains the default licence |

Remixing is welcome under each object's applicable terms. For the charger holder, sharing requires attribution, commercial use is not permitted by the licence, and shared adaptations must use CC BY-NC-SA 4.0. Do not assume that every model or printable export is MIT-licensed. New remixes should include an object-level `LICENSE` and `ATTRIBUTION.md`, and an entry in this table.
