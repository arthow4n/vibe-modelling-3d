# vibe-modelling-3d

Design in chat with Codex Cloud or Antigravity, then print on a QIDI Q2C.
Each [object](#models) keeps the editable design, print files, decisions and
reported results together. **Check the current status before printing.**
The repository includes failed trials and declined concepts.

## Start here

- **Request** an outcome in everyday language. A photo, the item to fit, a
  measurement or an example of a nuisance can help. “I want to wind the cable
  around the charger and have both ends stay put in my bag” is a useful brief.
  Leave the choice of mechanism open. The agent can take it through to print files.
- **Review** the object in use. Give ordinary feedback, mark a picture, or
  open the optional [single-file 3D review](cad_inspection/README.md#review-in-chat)
  and tap a surface to copy a precise point into chat. No CAD installation needed.
- **Print** the matching parts and settings in the [catalog](#models).
  Slicer times here usually far exceed actual Q2C print times in the owner's experience.
  If something fails, describe the action and what actually happened.
  An observation like “I can't move the catch with my thumb” is enough to
  change the recommendation. You don't need to diagnose it.

Agents start with [AGENTS.md](AGENTS.md) and the shared
[skills](.agents/skills/). [Modelling tools](#modelling-tools) covers
building, inspection, checking and slicing.

### Open 3D reviews from a link

Try the [interactive examples](https://arthow4n.github.io/vibe-modelling-3d/)
on a phone or computer. [Tap or press the same part](https://arthow4n.github.io/vibe-modelling-3d/reviews/press-581a3afee775.html),
compare the [hinges at 60 ms](https://arthow4n.github.io/vibe-modelling-3d/reviews/hinge-release.html#view=fixed-02)
or [look inside a lock that failed a hand trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-lock.html#view=drive-06).
Keep using chat as usual. The agent handles
[preparing future links](cad_inspection/README.md#share-a-review-on-github-pages).

## Models

Models are grouped by their real-world physical print status. In the standard status lines:
- **Yes / Partial / Printed** = physically printed by the user with reported results.
- **Unknown** = no confirmed physical result for that item. Check CAD and slicing separately.
- **N/A** = separate sample coupons do not apply (or object is a sample study only).

Full status definitions live in [physical-experiments.md](.agents/skills/cadquery-3d-design/references/physical-experiments.md#standard-per-object-print-status-record).

---

### 1. Printed & Working Objects (Ready to Print)

#### Book reading plate — [`model/book_reading_plate/`](model/book_reading_plate/README.md)
Two-piece PETG plate for a book on a lap or table (`400 × 260 × 50 mm` assembled), joined by four printed screws. Use an `8 mm` Allen key.
- **Action / Print:** Ready to print — [`plate_left.step`](model/book_reading_plate/plate_left.step) ([`.stl`](model/book_reading_plate/plate_left.stl)), [`plate_right.step`](model/book_reading_plate/plate_right.step) ([`.stl`](model/book_reading_plate/plate_right.stl)), and [`screws.step`](model/book_reading_plate/screws.step) ([`.stl`](model/book_reading_plate/screws.stl)).
- **Test pieces:** Yes — prior `L` thread sample worked; head/socket revised; no new coupon.
- **Final object:** Yes — user reports the complete plate printed with a really nice result.
- **Provenance:** [Record](model/book_reading_plate/README.md#attribution) · **Agent effort:** [Selected token/timing record](model/book_reading_plate/notes/agent_effort.md)

#### Sunglasses case (Variant E) — [`model/sunglasses_case/`](model/sunglasses_case/notes/printing_and_design.md)
Reduced-interior (`158 × 78 × 63 mm`) captive-hinged PETG travel case with the accepted `Variant E` loop-and-keeper snap latch.
- **Action / Print:** Ready to print — [`sunglasses_case.step`](model/sunglasses_case/sunglasses_case.step) ([`.stl`](model/sunglasses_case/sunglasses_case.stl)). Optional TPU liner available below.
- **Test pieces:** Yes — `D`/`E` joint samples accepted (`D_firm_side_printed_keeper.stl`, `E_extra_firm_side_printed_keeper.stl`).
- **Final object** · Printed and works well. The owner finds the hinges [bulky](model/sunglasses_case/notes/printing_and_design.md#confirmed-dimensions-and-physical-feedback).
- **Provenance:** [Record](model/sunglasses_case/notes/provenance.md) · **Agent effort:** [Selected token/timing record](model/sunglasses_case/notes/agent_effort.md)

#### Sunglasses-case S16 TPU liner — [`model/sunglasses_case_liner/`](model/sunglasses_case_liner/README.md)
Two-cup flexible TPU 95A sound-damping insert for the printed Variant E sunglasses case.
- **Action / Print:** Ready to print — [`sunglasses_case_liner.step`](model/sunglasses_case_liner/sunglasses_case_liner.step) ([`.stl`](model/sunglasses_case_liner/sunglasses_case_liner.stl)) at `0.2 mm` layers with `50%` top-surface ironing flow.
- **Test pieces:** Yes — ironing sample ([`bottom_sample_18p5mm.step`](model/sunglasses_case_liner/bottom_sample_18p5mm.step)) printed at `0.2 mm` layers; `50%` flow preferred ("perfect"), `10%`/`30%` leave gaps, `100%` raises bumps.
- **Final object:** Yes — successful fit and damping (2026-10-17); confirmed intact walls with no dental-style breakage (2026-10-19). Long-term wear and optional tape adhesion not separately assessed.
- **Provenance:** [Record](model/sunglasses_case_liner/README.md#attribution) · **Agent effort:** N/A — no performance study requested

#### MacBook charger holder — [`model/macbook_charger_holder/`](model/macbook_charger_holder/notes/README.md)
One-piece PETG cable-wrap ring with an integrated slide-in MagSafe 3 cradle for the 96W MacBook charger.
- **Action / Print:** Ready to print — [`macbook_charger_holder.step`](model/macbook_charger_holder/macbook_charger_holder.step) ([`.stl`](model/macbook_charger_holder/macbook_charger_holder.stl)).
- **Test pieces:** No — optional `cradle_test` coupon not used.
- **Final object:** Yes — user reports good print.
- **Provenance:** [Record](model/macbook_charger_holder/notes/provenance.md) · **Agent effort:** [Selected token/timing record](model/macbook_charger_holder/notes/agent_effort.md)

#### Vaseline container — [`model/vaseline_container/`](model/vaseline_container/README.md)
Scalloped `50 × 25 mm` screw-top travel jar (`38 mm` mouth, `3 mm` pitch thread) for petroleum jelly.
- **Action / Print:** Ready to print — [`vaseline_container.step`](model/vaseline_container/vaseline_container.step) ([`.stl`](model/vaseline_container/vaseline_container.stl)).
- **Test pieces:** N/A — full pair is the trial.
- **Final object:** Yes — user reports good print.
- **Provenance:** [Record](model/vaseline_container/README.md#attribution) · **Agent effort:** [Selected token/timing record](model/vaseline_container/notes/agent_effort.md)

#### Vaseline transfer spatula — [`model/vaseline_transfer_spatula/`](model/vaseline_transfer_spatula/README.md)
Flat `30 × 141 mm` scrape-and-fill hand tool matched to the `38 mm` Vaseline jar mouth.
- **Action / Print:** Ready to print — [`vaseline_transfer_spatula.step`](model/vaseline_transfer_spatula/vaseline_transfer_spatula.step) ([`.stl`](model/vaseline_transfer_spatula/vaseline_transfer_spatula.stl)).
- **Test pieces:** N/A — complete tool is the trial.
- **Final object:** Yes — user reports the print works well and has the right handle size (future compact storage revision noted as optional).
- **Provenance:** [Record](model/vaseline_transfer_spatula/README.md#attribution) · **Agent effort:** [Selected token/timing record](model/vaseline_transfer_spatula/notes/agent_effort.md)

#### Filament archive swatch — [`model/filament_archive_swatch/`](model/filament_archive_swatch/README.md)
OpenSCAD filament sample card with thickness steps. The [source](model/filament_archive_swatch/filament_archive_swatch.scad) defaults to `80 × 50 × 2 mm`.
- Edit the label and export in the [SCAD live editor workflow](model/filament_archive_swatch/README.md).
- **Test pieces:** N/A — full swatch is the trial.
- **Final object:** Yes — user reports previous print works as intended.
- **Provenance:** [Record](model/filament_archive_swatch/README.md#attribution) · **Agent effort:** [Selected token/timing record](model/filament_archive_swatch/notes/agent_effort.md)

#### Swatch display & archive box — [`model/filament_swatch_box_study/`](model/filament_swatch_box_study/README.md)
Modular 5-card display bases and 15-card compact archival box sharing a clear PETG lift-off hood (`G`) and joiner key (`I3`).
- **Action / Print:**
  - **15-card Archive Box (Accepted):** Print **Archive R2 A** ([`archive_r2_walled_15.step`](model/filament_swatch_box_study/archive_r2_walled_15.step) / [`.stl`](model/filament_swatch_box_study/archive_r2_walled_15.stl)) + **G Hood** ([`cap_g_hood_5.step`](model/filament_swatch_box_study/cap_g_hood_5.step) / [`.stl`](model/filament_swatch_box_study/cap_g_hood_5.stl)) + **I3 Key** ([`cap_i_grip_keys.step`](model/filament_swatch_box_study/cap_i_grip_keys.step) / [`.stl`](model/filament_swatch_box_study/cap_i_grip_keys.stl)). Ignore `R1` and unprinted `B`/`C`/`D`.
  - **5-card Display Base (Partial / Deferred):** `J4` ([`cap_j4_base_5.step`](model/filament_swatch_box_study/cap_j4_base_5.step) / [`.stl`](model/filament_swatch_box_study/cap_j4_base_5.stl)) is preferred over `K4` ([`cap_k4_base_5.step`](model/filament_swatch_box_study/cap_k4_base_5.step)), though cards still tilt slightly; user deferred further display-base and `K4` stop fixes.
  - **Do not print** the [rejected PETG vase hood V1](model/filament_swatch_box_study/notes/cap_comparison.md#v1-print-and-recessed-grip-feedback) or the [discontinued TPU experiments](model/filament_swatch_box_study/README.md#tpu-damping-discontinued-2026-10-06).
- **Test pieces:** N/A — complete boxes/modules are the trials.
- **Final object:** Archive R2 A: Yes (printed and accepted — holds all 15 cards on hood lift). Display J4/K4: Partial (printed; fixes deferred). TPU Q1F/G-TPU: Discontinued.
- **Provenance:** [Record](model/filament_swatch_box_study/README.md#attribution) · [Named assembly investigation](model/filament_swatch_box_study/notes/development_record.md#named-assembly-engineering-2026-10-06) · **Agent effort:** [Selected token/timing record](model/filament_swatch_box_study/notes/agent_effort.md)

---

### 2. Active Prototypes, Print Trials & Partial Results

#### Pixel 11 Pro XL V10 — [Covered lift-off grip and TPU case](model/pixel_11_pro_xl_case/README.md)
- Try the [TPU socket](model/pixel_11_pro_xl_case/covered_trial.step) with the [PETG lock](model/pixel_11_pro_xl_case/covered_pair.step) first. Check [support removal](model/pixel_11_pro_xl_case/renders/v10/guide.png) and unloaded drift before printing the [full grip](model/pixel_11_pro_xl_case/covered_ring.step) and [case with guard](model/pixel_11_pro_xl_case/covered_case.step). [Assembly](model/pixel_11_pro_xl_case/renders/v10/assembled.png) · [Cover and catch sections](model/pixel_11_pro_xl_case/renders/v10/section.png)
- **Test pieces** V10 unknown. The owner printed both V9 coupons in PETG and reported adequate retention by feel. TPU retention is unverified; the owner suggested a wider PETG flange for a snug fit and wants better dust exclusion when assembled. V8 declined before printing. V7 track unknown. V6 test piece and base plate printed in PETG, exact files unknown. Unlock felt almost effortless and the base could drop out. No TPU trial confirmed. **Final objects** V10 and V9 unknown. V8 declined before printing over the single lug, slide track and footprint. V5 through V7 physical trials unknown. The owner printed the corrected V4S case and tried the V4C ring. Buttons and ring worked. Camera margin was excessive, all three TPU supports resisted removal and the ring crown had too much bridging. Avoid reprinting those supports. [Earlier evidence and limitations](model/pixel_11_pro_xl_case/README.md#verification-and-print-status) · [Retired standalone ring](model/pixel_11_pro_xl_case/notes/ring_history.md)
- [Attribution](model/pixel_11_pro_xl_case/README.md#attribution)

#### Biltema 19.5 cm U-lock anti-rattle rings — [Fit guide and feedback](model/biltema_lock_ring/README.md)
Article 27-0643. All ring trials use a Ø16.00 mm reference. The [revised plain ring](model/biltema_lock_ring/biltema_lock_ring.step) ([STL](model/biltema_lock_ring/biltema_lock_ring.stl)) has zero nominal clearance. Its fit is unknown.
- **New 8.3 mm trial** — [STEP](model/biltema_lock_ring/grip_83.step) · [STL](model/biltema_lock_ring/grip_83.stl). Same radial grip and ramps as 8.5 mm; shortened and engraved, not yet physically tested.
- **Short grip trials** — Both heights were printed; the owner reported that [8.5 mm](model/biltema_lock_ring/grip_85.step) worked well enough. No separate 8.6 fit verdict. Require normal full engagement and release.
- **Prior prints** — The old Ø16.4 plain ring was too loose. The unchanged 8.8 mm grip stayed put but release was difficult. The opposite leg rattled. Do not repeat the old grip or install thickness coupons.
- **Off-lock thickness trial** — [10 mm flat pair STEP](model/biltema_lock_ring/flat_coupons.step) or [STL](model/biltema_lock_ring/flat_coupons.stl). Square corners 0.20 mm, clipped corner 0.30 mm.
- **Print status** — Short grips printed. Revised plain and off-lock samples unknown. Q2C TPU slices checked. [Provenance](model/biltema_lock_ring/README.md#attribution)

#### Two-ended cord / key-ring connector — [D first CAD increment](model/double_ended_connector/README.md)
All-printed PLA/PETG hand locks. D has assembled/open/assembly CAD views and an eight-part prototype; E then F remain next.
- **Action / View:** [D assembled](model/double_ended_connector/renders/d/d_barrel_gate_inspections/closed.png), [assembly instructions](model/double_ended_connector/notes/d_model.md); [D STEP](model/double_ended_connector/d_barrel_gate.step) / [STL](model/double_ended_connector/d_barrel_gate.stl) are separated for printing. Old A/B/C superseded.
- **Test pieces / Final object:** D Unknown / N/A — CAD prototype, physically untested. E/F remain SVG concepts; thread fit, hand use, shaking and strength unqualified.
- **Provenance:** [Attribution](model/double_ended_connector/README.md#attribution)

#### TPU coil cord — [R9 negative octagon-corner relief](model/tpu_coil_cord/README.md)
25.2 mm octagonal TPU spring with eight shallow negative vertex scallops, preserving the broad-face cord section and inner roof.
- **Action / Print** — [R9 STEP](model/tpu_coil_cord/coil_r9_corner_recess.step) ([STL](model/tpu_coil_cord/coil_r9_corner_recess.stl)), horizontal/flat-down as supplied, TPU, 0.4 mm nozzle, 0.2 mm layers, solid fill, supports/brim off. For the retained R8 control in Orca 2.4.2, [use its STL](model/tpu_coil_cord/notes/r8_retained.md#orca-import-comparison). R5 remains the printed working baseline. Do not repeat R7's defective circular print or R6's rejected form.
- **Test pieces:** R1 Yes — earlier control. R2 Yes — rejected form. R3 Partial / failed — fusion/lifting. R4 Yes — sticking. R5 Yes — working. R6 No — visually rejected. R7 Yes — printed/rejected. R8 Unknown — retained as okay; explicit print confirmation absent. R9 Yes — works okay; extended edges feel less obvious.
- **Final object:** N/A — short sample only; 70 mm version remains deferred.
- **Provenance:** [Attribution](model/tpu_coil_cord/README.md#attribution-and-reproduction)

#### Dental travel case — [Model and instructions](model/dental_travel_case/README.md)
Slim two-piece travel box for a toothbrush and toothpaste with uniform L20 TPU liners.
- **Do not print the inset lock.** The [test box printed correctly](model/dental_travel_case/notes/inset_mini.md#physical-feedback). The control was unusable by hand.
- **Full prototype on hold.** The [full case](model/dental_travel_case/notes/inset.md) shares that control. No full-size print was reported.
- **Previous print** · The lined rotary box was usable but too heavy. Matte PLA lock teeth broke during a lid lift. [Physical report](model/dental_travel_case/notes/matte_rotary.md#user-feedback).

#### TPU damping box & wall-support research — [`model/tpu_damping_box/`](model/tpu_damping_box/README.md)
30–34 mm TPU 95A test coupons used to qualify impact damping, tall-wall support durability, and surface finish before full liner prints.
- **Action / Print:** Gap comparison complete. User retains **updated L20, 0.8 / 0.4 air / 0.8 mm**, for most uses: [cup + pad STEP](model/tpu_damping_box/uniform_l20.step) / [STL](model/tpu_damping_box/uniform_l20.stl). [Standard and setup](model/tpu_damping_box/notes/l20_standard.md).
- **Test pieces:** **G08 and G16 printed and compared**. G16 gives a perceptible, modest damping benefit over L20; G08's difference is less meaningful. Application-dependent preference; no measured attenuation or new floor-finish claim. [Physical results](model/tpu_damping_box/notes/gap_comparison.md#physical-comparison-and-application-selection).
- **Final object:** N/A — research samples feeding the sunglasses and dental liners.
- **Provenance:** [Record](model/tpu_damping_box/README.md#attribution) · **Agent effort:** N/A — no performance study requested

#### Dental box L20 TPU liner — [`model/dental_travel_case_liner/`](model/dental_travel_case_liner/README.md)
Two preformed L20 TPU 95A cups for the earlier rotary box and the lightweight case redesign.
- **Action / Print:** Revised [uniform two-cup STEP](model/dental_travel_case_liner/rotary_l20_uniform_liner.step) / [STL](model/dental_travel_case_liner/rotary_l20_uniform_liner.stl). **Same 0.8/0.4/0.8 in walls and floors as the experiment**. TPU 0.4/0.2 mm, Classic, two walls, four top/bottom layers, solid material fill, supports off. [Setup and fit limits](model/dental_travel_case_liner/notes/uniform_l20.md).
- **Test pieces:** After printing G08/G16, user selects **updated L20** as sufficient for the dental application. Existing exports use that recipe; see the full liner result below.
- **Final object:** Uniform L20 liner **Yes — usable** (2026-10-24): walls/overall appearance fine; insertion difficult but doable. Interior bottom uneven; ironing off, effect unknown. [Report](model/dental_travel_case_liner/notes/uniform_l20.md#physical-print-report--2026-10-24). Prior dental print **Partial — canceled for floor defects**. Old M1 S16 damaged/rejected.
- **Provenance:** [Current record](model/dental_travel_case_liner/notes/uniform_l20.md#engineering-notes-and-attribution) · [Historical attribution](model/dental_travel_case_liner/README.md#attribution) · **Agent effort:** N/A — no performance study requested

#### Postcard displays — [`model/postcard_display/`](model/postcard_display/README.md)
Seven stand-alone A6 / `100 × 150 mm` postcard holders (`Original`, `Outline`, `Wave`, `Prism`, `Orbit`, `Bolt`, `Pebble`).
- **Action / Print:** `Wave` ([`postcard_wave.step`](model/postcard_display/postcard_wave.step) / [`.stl`](model/postcard_display/postcard_wave.stl)) is printed and confirmed working; six other stylistic variants ([`postcard_display.step`](model/postcard_display/postcard_display.step), `postcard_outline.step`, `postcard_prism.step`, `postcard_orbit.step`, `postcard_bolt.step`, `postcard_pebble.step`) are ready to print.
- **Test pieces:** N/A — full holder is the trial.
- **Final object:** Partial — `Wave` printed and works well; six other variants unreported (`Unknown`).
- **Provenance:** [Record](model/postcard_display/README.md#attribution) · **Agent effort:** [Selected token/timing record](model/postcard_display/notes/agent_effort.md)

#### Decorative faceted tray — [`model/faceted_storage_tray/`](model/faceted_storage_tray/README.md)
`220 × 220 mm` interior square trays with eight outer faceted wall patterns (`A`–`H`).
- **Action / Print:** Variant `H Soft` ([`variants/h_soft/h_soft.step`](model/faceted_storage_tray/variants/h_soft/h_soft.step) / [`.stl`](model/faceted_storage_tray/variants/h_soft/h_soft.stl)) is printed and works well; root default `C Slender` ([`faceted_storage_tray.step`](model/faceted_storage_tray/faceted_storage_tray.step) / [`.stl`](model/faceted_storage_tray/faceted_storage_tray.stl)) and variants `A`–`G` are ready to print.
- **Test pieces:** Unknown — eight 1:1 wall coupons (`test_pieces/*/*_coupon.step`/`.stl`), no user report.
- **Final object:** Partial — variant `H` printed and works well; other full tray variants unreported.
- **Provenance:** [Record](model/faceted_storage_tray/README.md#attribution) · **Agent effort:** [Selected token/timing record](model/faceted_storage_tray/notes/agent_effort.md)

#### One-sided dental latch study — [`model/dental_latch_study/`](model/dental_latch_study/README.md)
Standalone mechanical study comparing an upright catch (`A`) vs. a flat lower-travel PLA flexure latch (`B`).
- **Action / Print:** Optional standalone sample coupons ([`a_original.step`](model/dental_latch_study/a_original.step) / [`.stl`](model/dental_latch_study/a_original.stl), [`b_flat_pla.step`](model/dental_latch_study/b_flat_pla.step) / [`.stl`](model/dental_latch_study/b_flat_pla.stl)); does not modify the dental case.
- **Test pieces:** No — unprinted A/B samples; CAD, path checks, and diagnostic slices complete; PLA behavior untested.
- **Final object:** N/A — samples only.
- **Provenance:** [Record](model/dental_latch_study/README.md#attribution) · **Agent effort:** N/A — no performance study requested

---

### 3. Unprinted Prototypes & Calibration Objects

#### Rounded storage tray — [`model/storage_tray/`](model/storage_tray/README.md)
Rounded square tray, `220 × 220 mm` inside and `238 × 238 × 38 mm` overall. Interior depth `34 mm`.
- **Action / Print:** Unprinted — [`storage_tray.step`](model/storage_tray/storage_tray.step) ([`.stl`](model/storage_tray/storage_tray.stl)).
- **Test pieces:** N/A — full tray is the trial.
- **Final object:** Unknown — no user report.
- **Provenance:** [Record](model/storage_tray/README.md#attribution) · **Agent effort:** [Selected token/timing record](model/storage_tray/notes/agent_effort.md)

#### CornerFlowTest — [`model/corner_flow_test/`](model/corner_flow_test/README.md)
OrcaSlicer spiral vase-mode corner calibration shell.
- **Unprinted** · [`CornerFlowTest.step`](model/corner_flow_test/CornerFlowTest.step) ([`.stl`](model/corner_flow_test/CornerFlowTest.stl)). Enable spiral vase mode in Orca.
- **Test pieces:** N/A — full object is the trial.
- **Final object:** Unknown — no user report.
- **Provenance:** [Record](model/corner_flow_test/README.md#attribution) · **Agent effort:** [Selected token/timing record](model/corner_flow_test/notes/agent_effort.md)

#### Glove drying insert — [`model/glove_drying_insert/`](model/glove_drying_insert/README.md)
Open-lattice five-finger insert for airing and drying gloves.
- **Action / Print:** Unprinted — [`glove_drying_insert.step`](model/glove_drying_insert/glove_drying_insert.step) ([`.stl`](model/glove_drying_insert/glove_drying_insert.stl)).
- **Test pieces:** Unknown — no user report.
- **Final object:** Unknown — no user report.
- **Provenance:** [Record](model/glove_drying_insert/README.md#attribution) · **Agent effort:** [Selected token/timing record](model/glove_drying_insert/notes/agent_effort.md)

---

#### Google Pixel 11 Pro XL — [end alignment trials](model/pixel_11_pro_xl/README.md)
- **Print the two 20 mm ends first.** [Top STEP](model/pixel_11_pro_xl/top_coupon.step) · [Bottom STEP](model/pixel_11_pro_xl/bottom_coupon.step) · [Revised full reference](model/pixel_11_pro_xl/pixel_11_pro_xl.step)
- **Test pieces:** One revision 2 coupon was printed and fitted in the owner's case; its openings aligned. The tested end was not specified. Both coupons sliced on Q2C. The earlier full print seemed to seat in one case but the top and all bottom openings missed. Discard the separate purchased reference that failed to fit.
- **Final object** N/A. [Measurements](model/pixel_11_pro_xl/notes/end_alignment.md) · [Attribution](model/pixel_11_pro_xl/README.md#attribution)

---

### 4. Discontinued Objects — History Only

#### [Phone stand V1–V3](model/analysis_phone_stand/README.md)
**Do not print.** The owner declined the stand on usefulness, including the compact V3. V1 and V2 were already rejected. No physical failure was reported.
- Test pieces N/A. Final object unprinted. [Engineering record](model/analysis_phone_stand/README.md#attribution) · [Agent effort](model/analysis_phone_stand/notes/agent_effort.md)

#### Circular vent enclosure V3 — [`model/circular_vent_enclosure/`](model/circular_vent_enclosure/README.md)
PETG hood and adjustable clamp intended to reduce vent noise; retained as a failed physical prototype.
- **Action / Print:** **Discontinued — do not print or revise for this task.** [Archived source and STEP/STL files](model/circular_vent_enclosure/README.md#at-a-glance) remain available for history.
- **Status:** Fit mismatch attributed by the user to supplied measurements. Hood made sound louder even with clamp removed; user identified the relevant source elsewhere. Original problem resolved by other means; no replacement requested. [Final report and lessons](model/circular_vent_enclosure/notes/development_record.md#fit-and-sound-trial--discontinued-2026-10-24).
- **Test pieces:** N/A. **Final objects:** Yes — printed, tried and rejected for the intended damping task.
- **Provenance:** [Record and attribution](model/circular_vent_enclosure/README.md#engineering-record-and-attribution) · **Agent effort:** N/A — no performance study requested.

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
| [Integrated MacBook charger holder](model/macbook_charger_holder/) | [CC BY-NC-SA 4.0](model/macbook_charger_holder/LICENSE) | [Original model and modifications](model/macbook_charger_holder/ATTRIBUTION.md) |
| [TPU damping-box Orca snapshots](model/tpu_damping_box/profiles/) — profile JSONs only | [AGPL-3.0](model/tpu_damping_box/profiles/LICENSE.txt) | [Orca/Qidi sources and changes](model/tpu_damping_box/profiles/ATTRIBUTION.md); model geometry retains the default licence |
| [Dental TPU Orca processes](model/dental_travel_case_liner/profiles/) — profile JSON only | [AGPL-3.0](model/dental_travel_case_liner/profiles/LICENSE.txt) | [Source and layer-height changes](model/dental_travel_case_liner/profiles/ATTRIBUTION.md); liner geometry retains the default licence |
| [Dental short-lap Orca process](model/dental_travel_case/notes/short_lap/profiles/) — profile JSON only | [AGPL-3.0](model/dental_travel_case/notes/short_lap/profiles/LICENSE.txt) | [Source and three-wall change](model/dental_travel_case/notes/short_lap/profiles/ATTRIBUTION.md); geometry retains the default licence |
| [Rotary indexed-trial](model/dental_travel_case/notes/rotary_refinement/profiles/) / [solid printed-fastener](model/dental_travel_case/notes/printed_fasteners/profiles/) Orca processes — profile JSONs only | [AGPL-3.0](model/dental_travel_case/notes/rotary_refinement/profiles/LICENSE.txt) | [Original support change](model/dental_travel_case/notes/rotary_refinement/profiles/ATTRIBUTION.md), [solid fastener change](model/dental_travel_case/notes/printed_fasteners/profiles/ATTRIBUTION.md) |
| [Swatch Q1 Orca profile snapshots](model/filament_swatch_box_study/notes/quiet_q1_profiles/) — profile JSONs only | [AGPL-3.0](model/filament_swatch_box_study/notes/quiet_q1_profiles/LICENSE.txt) | [Orca/Qidi source and snapshot changes](model/filament_swatch_box_study/notes/quiet_q1_profiles/ATTRIBUTION.md); Q1 model geometry retains the default licence |

Remixing is welcome under each object's applicable terms. For the charger holder, sharing requires attribution, commercial use is not permitted by the licence, and shared adaptations must use CC BY-NC-SA 4.0. Do not assume that every model or printable export is MIT-licensed. New remixes should include an object-level `LICENSE` and `ATTRIBUTION.md`, and an entry in this table.
