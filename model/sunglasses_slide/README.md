# A sunglasses case with a sliding roof

**Rejected before printing.** The owner rejected the exterior on visual review.
The trial and case remain unprinted. **Do not print either.**

The lid slides back on two tracks and stays attached.
Allow **89.4 mm behind the case**. To repeat the case that worked for
the owner, use the [hinged case (E)](../sunglasses_case/notes/printing_and_design.md).

[Archived runner trial](#which-plate-to-print) · [Fit the roof and lining](#line-and-load-the-full-case)

Hold the deep well under the glasses. [Push in the nearer groove](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=open&at=45).
At 72 mm pause, lift the thumb and push the exposed edge away from you.
[Compare this grip with a slider tin](../sunglasses_wrap/notes/comparison.md#changing-grip-on-a-slide).
The roof stays level, clears the whole lined opening and
parks behind the glasses. Take the frame by its rim. Push the middle of
the far edge **horizontally** towards you until both sides seat. Pushing
down on the overhang can lock the runners.

![Closed case and the same roof pushed back over the rear stops. The frame is an example.](notes/slide.webp)

[**Archived opening**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=open&at=25)
· [Loaded](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=loaded)
· [Empty](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=empty)
· [Close](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=close&at=15)

[**Play all · Assemble the four parts**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-slide-52f583a6fcf2.html#play=all)
· [**Inspect the tips at the first ramp**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-slide-52f583a6fcf2.html#view=feed&sample=11&inside=1)

Push in the middle. Pressure at one corner can jam the runners.
The closed case measures 173.6 × 100.1 × 70.4 mm, 5.72 mm shallower and
9.6 mm wider than E. The [wraparound case](../sunglasses_wrap/README.md)
opens above and in front of the glasses instead.

The lower seat keeps E’s lined 154.4 × 74.4 mm plan and 5.2 mm corner
radii. There is 60.1 mm between the floor and roof pads. The front
opens out another 10 mm above the seat for the thumb. Keep the folded
arms below the lip. The example frame helps check reach. The owner’s real
glasses still need a fit check. [How the printed case informed the two alternatives](notes/choice.md)

[![Hold the deep well while picking up the upper rim](../../docs/images/sunglasses-carry/lift.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=take&at=57)

[Lift out the frame](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=take&at=57)
· [Put it back](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=return)
· [Fit, grip, effort and hand credits](notes/handling.md)

![Lined well without glasses and the short two-sided trial at its open stop.](notes/inside.webp)

<a id="which-plate-to-print"></a>

## Archived files · Trial and case

**Rejected · Do not print.**

**Trial.** [PETG runners STEP](runner_trial.step) ·
[Source](runner_trial.py). OrcaSlicer estimates 56.22 g and 1 h 53 min
on the QIDI Q2C. [Test both stops](#test-the-two-stops) before making the long roof.

**Full case.** The case uses both plates below. The times and weights are slicer estimates.

- Well and roof in PETG · [STEP](sunglasses_slide.step) · [Layout](sunglasses_slide.py) · [Parts](slide.py) · 201.09 g, 5 h 06 min
- Cup and pad in TPU 95A · [STEP](slide_lining.step) · [Layout](slide_lining.py) · [Parts](cushion.py) · 115.07 g, 17 h 39 min

Use the [Q2C 0.4 mm nozzle and Generic PETG](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/).
Centre each layout in mm. Keep each pair together in the supplied orientation.
Use 0.20 mm layers, High Temp Plate and supports off. Match the actual surface
and release layer.

- **PETG** · [Panel preset](../sunglasses_shell/profiles/panels.json), four
  Arachne walls and 31% rectilinear infill. Well upright, roof upside down.
  Bed 80 °C, nozzle 245 °C then 250 °C. Both PETG plates trigger a support
  review at the [two thumb recesses](notes/grip.svg). Check them for sag.
- **TPU** · [95A](../tpu_damping_box/profiles/tpu95a.json) and
  [uniform L20](../tpu_damping_box/profiles/l20-uniform-process.json),
  two Classic walls, 100% infill, 9 mm³/s limit, 50% ironing flow.
  Cup upright, pad flat. Bed 35 °C, nozzle 230 °C.
  Keep the closed air spaces when importing.

### Test the two stops

1. Cool and clear the brim and strings. With the deeper side of the well
   towards you, start both tracks together from the back. Lead with the
   grooved edge. The hanging tips must spread over the two rear ramps.
   Stop if either tip splits, turns white or rides out.
2. Push centrally to close. Both tips should return inside the front bumps.
   Try nudging one end and rubbing the roof sideways. Then push straight
   back with your thumb. You should feel one firm release and a lighter
   bump just before the stop. Let go. The roof should stay open.
3. Reject accidental release, racking, sharp or drooping edges, high effort,
   loose tips or a cover that pulls straight off. The trial keeps both
   springs and the open overlap but shortens the stroke to 45.4 mm and
   brings the tracks 100 mm closer. It cannot settle warp or leverage
   on the full roof.

### Line and load the full case

The [assembly guide](assembly_guide.py) checks the two soft parts first.
Both paths clear at ten positions each. Of 43 positions feeding the lined
roof, 24 show rigid interference between the well and roof. The legs have
to spread at three places. Inspect the [entry](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-slide-52f583a6fcf2.html#view=feed&sample=11&inside=1),
[open stop](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-slide-52f583a6fcf2.html#view=feed&sample=20&inside=1)
and [closing bump](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-slide-52f583a6fcf2.html#view=feed&sample=37&inside=1).
Playback continues assuming the legs can bend. [Dropping it straight on](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-slide-52f583a6fcf2.html#view=feed-trial&sample=24&inside=1)
blocks the long hooks. Lead from the rear.

In the assembly player, **Play all → Video** exports a captioned MP4.
Pause to **Draw** numbered notes, or **Inspect step → Mark** to point to a
part. **Copy for chat** saves the pose with your feedback.

Dry fit first. Seat the wide side of the cup against the flared front.
Centre the pad in the roof pocket with its rounded edge facing the glasses.
Allow up to 0.20 mm of thin transfer adhesive on the flat backings.
Keep the edges down and glue clear of the tracks. Slide on the roof as for
the trial. Check it empty and then with a soft dummy before risking lenses.
Watch for pad lift, roof sag, pinching and opening in a bag. Support the well
throughout. Lifting by the open roof can lever the last 10 mm of track apart.

For the first carry test, use a soft dummy as high as the folded frame.
Close the roof and press gently on its centre. Check for an imprint on
the dummy. Rub the grooved edge against a folded cloth in both directions.
Both tips should stay seated. Stop for contact, an open catch or loose lining.

[Reopened files and slice receipts](beds.json) · [What the toolpaths show](notes/printing.md)
· [Check STEP, stops and lining](fit.py)

Neither the runner trial nor the full case has been printed. The trial
tests spring return and effort. Fit, wear and access need the full case.

## Credits

Design, checks and renders by OpenAI GPT-6 in Codex Cloud. Reasoning effort unavailable.
