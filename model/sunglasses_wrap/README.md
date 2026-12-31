# A sunglasses case that unwraps at the front

**Rejected before printing.** The owner rejected the exterior on visual review.
The trial and case remain unprinted. **Do not print either.**

A soft sheet bends around two rigid shields. It needs room
in front and about **210 mm above the base** to stand upright.
For the owner's working design, use the [hinged case (E)](../sunglasses_case/notes/printing_and_design.md).

[Archived narrow trial](#print-one-pair-of-beds) · [Fit the shields](#assemble-it-flat-before-folding)

The owner rejected the [first grip at 47°](notes/grip.md). In the
[revised opening](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=46)
the index guides one side of the loop. [Compare the hand with recordings](notes/comparison.md).
The small lip may still slip.

Hold the case above the table. Catch the soft bar from below and peel
it towards you with a slight lift. Guide the narrow shield up, then let the roof
stand behind the glasses. The low front leaves room for your thumb under
the rim. Fold the roof back down, turn the front over and press the loop
around the button to close.

![The buttoned case and the same cover standing behind an example folded frame](notes/wrap.webp)

[**Archived opening**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=30)
· [Loaded](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=loaded)
· [Empty](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=empty)
· [Close](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=close&at=65)

[**Play all · Assemble the five parts**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-wrap-3cdd938d2846.html#play=all)
· [**Inspect the rear slot**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-wrap-3cdd938d2846.html#view=back&sample=9&inside=1)

The sheet also lines both shields. The rigid ends of the cradle support
them when closed. The case measures **164 × 103.4 × 71.6 mm** closed.
The [sliding roof](../sunglasses_slide/README.md) needs space behind the
glasses instead. [What the glasses and print history require](../sunglasses_slide/notes/choice.md)

The lined seat keeps 154.4 × 74.4 mm and 5.2 mm plan corners. There is
60.2 mm between the floor and the centre of the roof. The inside of the
bend leaves about 59.9 mm at either edge of that rectangle in the proposed
fold. The shape the material takes after a day closed is unknown.

[![A thumb takes the sloping bar from below while the other hand supports the low wall](../../docs/images/sunglasses-carry/peel.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=30)

[Lift out the frame](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=take&at=57)
· [Put it back](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=return)
· [Fit, grip, effort and hand credits](../sunglasses_slide/notes/handling.md)

![Empty lined cradle and the narrow trial with the same button and full folding length](notes/inside.webp)

<a id="print-one-pair-of-beds"></a>

## Archived files · Trial and case

**Rejected · Do not print.**

**Trial.** The 46 mm strip uses two plates. [Check the loop
and both folds](#what-changes-the-decision) after a night closed.
All weights and times are OrcaSlicer estimates for the QIDI Q2C.

- Trial cradle and shields in PETG · [STEP](button_trial.step) · [Source](button_trial.py) · 48.66 g, 1 h 49 min
- Trial wrap in TPU 95A · [STEP](loop_trial.step) · [Source](loop_trial.py) · 22.87 g, 3 h 27 min

**Full case.** The full case uses a separate pair of plates.

- Cradle and shields in PETG · [STEP](sunglasses_wrap.step) · [Layout](sunglasses_wrap.py) · 180.05 g, 4 h 28 min
- Wrap and cup in TPU 95A · [STEP](wrap_lining.step) · [Layout](wrap_lining.py) · 129.14 g, 19 h 53 min

[Part geometry](wrap.py) · [Prescribed fold](roll.py) · [Assembly route](assembly_guide.py)
· [File checks and settings](beds.json) · [Sections through the actual print paths](notes/printing.md)

Centre in mm as supplied. Keep the grouped layouts. Use the
[Q2C 0.4 mm nozzle and Generic PETG](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/),
0.20 mm layers, High Temp Plate and supports off. Match the actual surface
and release layer.

- **PETG** · [Panel preset](../sunglasses_shell/profiles/panels.json), four
  Arachne walls, 31% rectilinear infill. Cradle upright, channels up on
  both flat shields. Bed 80 °C, nozzle 245 °C then 250 °C.
- **TPU** · [95A](../tpu_damping_box/profiles/tpu95a.json) with
  [uniform L20](../tpu_damping_box/profiles/l20-uniform-process.json).
  Two Classic walls, 100% infill, 9 mm³/s, 50% ironing flow. Keep the
  sheet flat, ribs up, and the cup upright. Preserve the enclosed air.
  Bed 35 °C, nozzle 230 °C.

## Assemble it flat before folding

1. Cool both prints. Remove brim and strings. Feel along the tracks for
   snags. On the full case seat the cup low side forward, high ends flush
   inside the cheeks. Use thin transfer adhesive under the floor, up to
   0.20 mm. The trial omits the cup.
2. Lay the sheet smooth side down. Slide the wide shield onto the two
   widely spaced rows of ribs. Start both grooves at their open ends.
   Feed the narrow shield onto the pair next to the pull loop. Keep the
   sheet flat and centre both plates against the stops.
3. Hold the cradle down. Stand the cover up with the shields outside and
   the pull bar at the top. Feed the low sloping key along the rear slot.
   The [other end is closed](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-wrap-3cdd938d2846.html#view=back-trial&sample=7).
   The trial has one continuous key per row. Each long row has three sections.
4. Dry fit first. To keep the shields and rear strip from walking out
   sideways, tack the flat margins at the open ends with thin transfer
   adhesive. Allow 0.20 mm. Keep the tracks and the thin bends free.
   Check for sideways movement after cycling.

The [assembly guide](assembly_guide.py) checked the cup at 13 positions,
then each shield and the rear attachment at 21 each. All cleared in this
order. Starting at the closed end blocked the rear attachment. The
[fold check](fit.py) separately needs the loop to expand past the button.

In the assembly player, **Play all → Video** exports a captioned MP4.
Pause to **Draw** numbered notes, or **Inspect step → Mark** to point to a
part. **Copy for chat** saves the pose with your feedback.

<a id="what-changes-the-decision"></a>

### Original test plan

The trial uses a 46 mm strip. Fold at the two thin bands, keeping the thick
pads flat. Seat the loop over both ears of the button. Nudge the front
shield up without touching the bar. The loop should hold. Now catch the
sloped underside of the bar and peel outward. Guide the shields up.
The bar stops just 0.8 mm above the base. Lift the case to reach it.
Keep your supporting thumb on the low wall and off the moving flap.

Stop for a binding key, migrating shield, tearing, whitening, a button that
slips free or a loop that needs a fingernail. Leave it closed overnight.
Check its return before and after a few more cycles. The strip tests the
actual loop, both bends and the reach around the case. Its narrow bands
give less opening force and it has no end cheeks. Only a full print can
settle how well the cover stays put, stands clear of the frame and resists
pressure. Check it empty and with a soft dummy before using real glasses.

For the first carry test, use a soft dummy the size of the folded frame.
With the loop seated, press gently in the middle of each shield and along
the exposed bends. Check for an imprint. Pass a folded cloth up the front
to see if it catches the bar. Stop for contact, a loose panel or a loop
that peels off without a deliberate pull.

Neither the strip nor the complete case has been printed. The strip
tests fit and effort at the button. Retention and wear still need a full case.

## Credits

Design, checks and renders by OpenAI GPT-6 in Codex Cloud. Reasoning effort unavailable.
