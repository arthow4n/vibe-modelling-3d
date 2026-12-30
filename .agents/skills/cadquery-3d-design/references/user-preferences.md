# Designing for this owner

Use the current request first. These are recurring preferences and specific
choices with their scope. A catalogue part or a preference is no proof of fit.

## Proposal workflow

When given responsibility for the outcome, challenge the idea, choose and
finish it. For a useful existing product, first try fixing just the complaint.
[The sunglasses case with slimmer hinges](../../../../model/sunglasses_shell/README.md) keeps
the familiar opening. Keep comparisons available without making the owner
sort through the development history. Use [GitHub and Pages links](../../../../AGENTS.md#delivery-and-provenance).

For unresolved form choices the owner likes **SVG first, then discussion**
before building multiple detailed variants. Put the proposals side by side
in the same setting and recommend the one you would actually make. Use
rough CAD where a sketch cannot resolve the geometry.
[Origin](../../../../model/filament_swatch_box_study/notes/cap_comparison.md#archive-r2--four-retaining-forms).

The owner reports giving up on a case after tiring of repeated poor proposals
(December 2026, project identity uncertain). Reconsider the premise instead
of offering another menu of fixes. Do not treat silence as acceptance.

## Printer, manufacturing and available hardware

- The owner normally prints from STEP. Publish STEP and source, use
  interactive reviews for preview, and keep diagnostic meshes local.
- [QIDI Q2C](https://us.qidi3d.com/products/q2c), working envelope
  **270 × 270 × 256 mm**. Allow room for print aids. Use the actual selected
  Orca printer profile for printable area and height.
- Start at **0.4 mm nozzle, 0.2 mm layers, two walls, 7% adaptive cubic**.
  PLA, PETG, ordinary TPU 95A and a 0.8 mm nozzle are available. Confirm
  consequential print choices during planning unless settled or delegated.
  The defaults imply no strength, shrinkage or material calibration.
- The owner finds this printer precise. Justify insertion room, seated
  play, retention and freedom to rotate separately. Oversized clearances have
  caused complaints about [loose hinges](reusable-model-lessons.md#print-in-place-hinge-play)
  and [guide play](../../../../model/dental_travel_case/notes/rotary_case.md#user-feedback-and-authorized-adoption).
  There is no single measured tolerance.
- **Print time** is a weak guide. The owner reports that time estimates
  in this repository almost always exceed actual printing time by a lot
  (December 2026). No calibrated factor is known. Prioritize material,
  preparation, cleanup, assembly and the likelihood of another print.
- For TPU use the requested [9 mm³/s preset limit](../../../../model/tpu_damping_box/profiles/tpu95a.json).
  For liners use **0.2 mm**. The owner confirmed even the earlier liner trials
  with [0.1 mm diagnostics](../../../../model/tpu_damping_box/notes/development_record.md#actual-liner-layer-height-correction--2026-10-16)
  were printed at 0.2 mm. See [specific liner choices](#project-requirements-and-print-preferences).

### Stock screws and nuts

When fasteners help, discuss fully printed versus stock hardware unless already
settled. In autonomous work this [Jula 002837 assortment](https://www.jula.se/catalog/bygg-och-farg/infastning/sortimentsatser/skruvsatser/skruv-muttersats-002837/)
is available. Quantities describe the original kit.

Discuss other materials or hardware with the owner before making them
necessary. A supplier listing does not establish approval or availability.
The [declined Glide R3 proposal](../../../../model/pixel_three/README.md#glide-r3)
needed a steel pin and M2 hardware absent from this kit.

| Metric | Screw length in mm × count | Nuts |
| --- | --- | ---: |
| M3 | 10 × 60, 12 × 60 | 120 |
| M4 | 10 × 50, 12 × 35, 25 × 25 | 110 |
| M5 | 20 × 25, 30 × 20 | 45 |
| M6 | 12 × 25, 20 × 18, 30 × 12 | 55 |

For printed screws the owner requires a **solid core and solid printing**.
Check actual cross-sections after booleans and separately inspect the fill.
Prefer broad coarse threads with a matching printed nut as useful.
[Hollow-core failure](../../../../model/dental_travel_case/notes/rotary_refinement.md#the-old-thread-really-was-hollow)
· [working large threads](../../../../model/book_reading_plate/README.md#what-changed-after-the-successful-l-sample).

## Assembly tools

Use the owner's existing standard tools. Specify type and size, check engagement,
turning and removal. Do not supply printed drivers or wrenches unless requested.

## Form and handling

- Smooth sides and generous rounding around **both ends** of handled objects.
  “Flat” can mean the side outline. Inspect roof, base, scoops, lips and inward
  corners after cuts. Preserve seats and bed support. [M1](../../../../model/dental_travel_case/notes/m1.md#printed-joint-feedback--2026-10-15)
  · [thin hood, flush sides and sharp recesses](../../../../model/filament_swatch_box_study/notes/cap_comparison.md).
- Compact, coherent objects. Count the feet, visible hinge, keeper, handle,
  clearance to operate and repeated ends. The [stand](../../../../model/analysis_phone_stand/README.md)
  still looked unhelpful after the [large footprint](../../../../model/analysis_phone_stand/HISTORY_V2.md#rejection-before-printing-and-footprint-explanation)
  was addressed. Even the [working case](../../../../model/sunglasses_case/notes/printing_and_design.md#confirmed-dimensions-and-physical-feedback)
  has bulky hinges.
- Prefer comfortable [recessed grips](../../../../model/filament_swatch_box_study/notes/cap_comparison.md#v1-print-and-recessed-grip-feedback)
  over flaps. Preserve a reachable bearing face in the direction the hand
  has to push. The [dental lock](../../../../model/dental_travel_case/notes/inset_mini.md)
  failed hand operation. Resolve conflicts in favour of use.
- Prefer firm seated joints and low overhead for infrequent removal. The owner
  likes an [existing cover keeping a key captive](../../../../model/filament_swatch_box_study/notes/cap_comparison.md#closed-hood-as-key-keeper--user-preference).
  Lifting a loaded box by its cover is desirable where feasible, **optional**
  unless requested. Avoid making ordinary opening hard to achieve this.
- Make IDs bold and legible where possible. Keep marks small enough to preserve
  [functional skins](../../../../model/tpu_damping_box/notes/marking_options.md).
  With contrasting materials prefer connected, well-located coverage and
  intentional openings over scattered patches. [Physical feedback](../../../../model/filament_swatch_box_study/README.md#damped-prototype-print-feedback-and-svg-exploration-2026-10-06).

## Protection and mechanism visibility

Ordinary storage should fully cover contents against dust and incidental spills.
No ingress rating follows. Open trays and ventilation serve other tasks.
Protect [heads, nuts, tips and loading paths](../../../../model/dental_travel_case/notes/rotary_refinement.md#what-the-user-requires-and-what-changed).
Conceal mechanism internals where practical. Keep controls modest, obvious
and usable. Explain consequential tradeoffs.

## Project requirements and print preferences

- [Swatches](../../../../model/filament_swatch_box_study/README.md#requirements-to-preserve)
  need all-printed storage, firm alignment including sparse cards, easy entry
  and a removable hood. Use the [printed 15-card box](../../../../model/filament_swatch_box_study/README.md)
  for storage. For display changes the owner preferred a five-card trial
  first. The card tilt fix is deferred. Keep the unprinted comparisons. [TPU noise work stopped](../../../../model/filament_swatch_box_study/README.md#tpu-damping-discontinued-2026-10-06).
- [Telephone cord](../../../../model/tpu_coil_cord/notes/r9_decisions.md) retained the
  octagonal winding with relieved outer vertices. The [connector](../../../../model/double_ended_connector/notes/hand_lock_decisions.md)
  must be entirely printed and hand-operated.
- For most impact liners use the [shared uniform L20](../../../../model/tpu_damping_box/notes/l20_standard.md)
  source. Walls, floor and lid pad use **0.8 skin / 0.4 air / 0.8 skin** in mm.
  Choose a thin overall assembly with substantial local paths. Both skins
  continuous. [G16 felt modestly better](../../../../model/tpu_damping_box/notes/gap_comparison.md#physical-comparison-and-application-selection)
  but L20 remains preferred. The [older rotary case](../../../../model/dental_travel_case_liner/README.md)
  had usable liner walls and an uneven floor. Keep the failed thin floor
  separate. The [upright kit](../../../../model/dental_cup/README.md) uses
  this section in different parts, with solid fingers around the toothpaste.
- For this liner work, show how each proposal prints with actual paths, including
  upright walls. Prefer one preformed cup, allow two pieces plus the usual lid pad.
  [Folding and nested thin cups were set aside](../../../../model/tpu_damping_box/notes/print_first_concepts.md).
  Preserve [Classic compatibility for the support trials](../../../../model/tpu_damping_box/README.md#ordinary-classic-repair--r2)
  and the [discrete ties and infill study](../../../../model/tpu_damping_box/notes/tie_surface_study/README.md).
  These choices do not ban Arachne elsewhere.

## Engineering computation

Use an explanatory **section SVG with source** for joints and catches. Show
grip, loads, contacts, free play and motion in order at comparable scale.
Explain quantities in everyday terms. Distinguish a steady push from a knock.
Say what ran, what failed, what was omitted and how that changes the choice.
[M4](../../../../model/dental_travel_case/notes/m4.md) ·
[stopping and explanation](../../../../model/dental_travel_case/notes/short_lap.md#practical-stopping-and-explanation-feedback).

The owner wants a practical choice even when a particular [calculation](../../../../model/dental_travel_case/notes/grip_human.md#working-approach-correction)
is inconclusive. Change the question if the agent invented an irrelevant one.
Try a simpler representation when warranted. [No arbitrary timeouts](../../../../model/analysis_phone_stand/README.md#timeout-investigation-requested-by-the-user).
[No subagents without explicit request](../../../../model/dental_travel_case/notes/closure_research.md).
If review is requested, first complete and check a coherent implementation.

## Updating this record

Keep explicit or repeated preferences here with scope and evidence. Keep
one-off choices with the product. Questions and suggestions are open until
settled. Update changed preferences in place.
