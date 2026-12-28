# A travel case that becomes a brush stand

[**Open in 3D**](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html) · [Try the lift](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#open) · [Check the diagonal](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#fit)

**Unprinted prototype.** Keep the head attached. Wrap one hand
around the dark cup, press the three lines with the thumb and lift the hood
with the other hand. Keep the cup upright or tilted. At the sink, stand the
hood on its closed end. Both items stay within reach.

**Start with [the two grips](print.md).** See how the real cap and handle fit
before making the whole kit. Try the full-length shells empty before committing
to the lining. One colour per plate.

| Print order | STEP | STL | Orca estimate |
| --- | --- | --- | --- |
| 1 · TPU 95A sample | [Trial](seat_trial.step) | [Trial](seat_trial.stl) | 10 g · 1 h 29 |
| 2 · PETG shells | [Cup and hood](dental_cup.step) | [Cup and hood](dental_cup.stl) | 141 g · 3 h 56 |
| 3 · TPU 95A lining | [Insert and pad](cushions.step) | [Insert and pad](cushions.stl) | 46 g · 6 h 47 |

[Print settings and checks](print.md#print-settings-and-actual-paths) · [Install and clean](print.md#install-remove-and-dry) · [Force and retention](release.md) · [Files and hashes](beds.json)

<img src="../../docs/images/dental/pair.webp" width="510" alt="The same 265 mm case closed and open. A full-size electric brush and the end of the toothpaste stick out of the short cup.">

| Press the face | Brace the back | Clear the brush |
| --- | --- | --- |
| ![Lower thumb on the pad](../../docs/images/dental/press.webp) | ![Index finger bracing opposite the pad](../../docs/images/dental/back.webp) | ![The light hood lifted clear](../../docs/images/dental/lift.webp) |

This is a longer lift than the old tall cup. The reward is **50 mm of handle
and 79 mm of full tube above the rim**. Let the bristles face the front, toward the
release. Take the handle above the switch. Try the tube **cap down** with its
flat end diagonal. No need to fish for the cap at the bottom of a long shell.

| Soft insert | Both items in place | Reach above the rim |
| --- | --- | --- |
| ![Six short fingers around the cap seat and a higher handle sleeve](../../docs/images/dental/insert.webp) | ![The cap in its seat with the handle next to the tube](../../docs/images/dental/inside.webp) | ![Tube seal and handle just above the cup](../../docs/images/dental/reach.webp) |

[Compare three ways to hold the tube](packing.md). Turning the brush
exposed a collision with one of the proposed roof stops. The study also
looks at how a flip lid would leave the seat. The files above still use
the first cap grip.

The old [packed print](../dental_travel_case/notes/m1.md#full-box-print-feedback--2026-10-15)
was loaded with the flat seal down. A [caddy in use](https://www.hsw.com.au/joseph-joseph-easystore-toothbrush-caddy-ecru/)
shows a hand picking up the tube by the broad end. The important change for
travel is that the six flexible fingers now have a firm cap to bear against.
An unrestrained 160 mm tube could slide over 60 mm in a bag. A soft pad
backs up the far end. How well the seat grips a real cap, especially with a
hinge or a tapered edge, remains open.

### Take something out

| [Brush on the counter](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#reach&at=1) | [Tube in the hand](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#reach&at=2) |
| --- | --- |
| ![Picking up the brush above the switch](../../docs/images/dental/brush.webp) | ![Holding the cup while taking the tube](../../docs/images/dental/tube.webp) |

[Extending the guide](lap.md) by 5 mm and reducing the play cut predicted
rocking from 2.8° to 1.6° in one lift calculation. That left just 45 mm
of soft tube sticking out. The first hand reached the narrow seal. A
34 mm rise under the cap lets the fingers grip just below the seal. Keep the
cup raised for that pull. The lower wrist extends below the base. For the
brush alone, set the cup down.

Run `node model/dental_cup/hands.mjs` to [check the illustrated grips](hands.mjs).
The opening hand initially looked clear while its inner thumb shape hit the
stationary wall by 1.76 mm. Changing the thumb angle clears both surfaces.
Across 34 opening and 36 pickup positions the posed skin clears the parts,
surrounding fingers and other hand. A 0.1 mm outward probe finds skin on
the pad through the press. In the pickup poses, two points on opposite
sides come within 0.41 mm of each item. These checks cover one hand size
and sampled motion. They leave pressure, wet grip and variation open.

[Try the shoulder close-up](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#release).
A 6 N press can clear the lock or leave it hooked, depending on when
you pull. [The force comparison](pickup.md) changed the brush grip and
the flexible fingers on both seats. Wet, slippery toothpaste remains the
harder pickup.

## What the model shows so far

- The [shells](cup.py) and [inserts](boot.py) seat in either hood orientation.
  The outside measures 265 × 86 × 60 mm plus 0.49 mm tactile lines. The
  30 mm overlap guides the halves. The spring has two wide shoulders. With
  it at rest, a straight 2 mm lift drives the catches into solid material.
  The [printed M1](../dental_travel_case/notes/m1.md) also passed a rigid
  check and pulled apart by hand. The new [release and retention study](release.md)
  includes bending, early pull and the backstop.
- The [four solids](review.py) total about 157 cm³. The prior [covered
  case](../dental_travel_case/rotary_covered_case.stl) and [uniform liner](../dental_travel_case_liner/rotary_l20_uniform_liner.stl)
  alone total about 265 cm³ by mesh volume. This saves material by
  concentrating the soft lining at the boot and end. The sides of the tube
  have less cushioning. Neither figure is a scale reading.
- The [uniform L20](../tpu_damping_box/notes/l20_standard.md) floor section
  stays. Around the handle the 0.8 mm ties run in rings at 4.4 mm pitch.
  In the first flat insert, on the same Q2C TPU 95A profile, changing vertical ties to rings reduced
  separate deposition paths on the 50 mm layer from 26 to four and the
  slicer estimate from 6 h 10 min to 5 h 42 min. The skins are still 0.8 mm
  each around 0.4 mm air. The flexible fingers are solid. The final split sleeve and raised seat
  bring the pair to an estimated 45.86 g and 6 h 47 min.

The images use the CAD exterior,
approximate contents and [posed hands](form.md). They illustrate the action.
They cannot establish comfort, effort or bag retention.

## Opening study

![The exposed handle and tube at three different rim heights](opening.svg)

## Why try a lower cup?

The [attached brush](../dental_travel_case/notes/README.md#measured-items-and-user-intent)
is 250–255 mm long. Its handle is about 30 mm across and 165 mm long.
The last 90 mm include neck and head, up to 15 × 25 mm across the head.
The 10–20 mm switch near 115 mm is uncertain. The [clip correction](../dental_travel_case/notes/README.md#clip-feedback--2026-10-14)
suggests checking a smaller handle too. A full tube is about 160 × 55 × 40 mm
with a 30 mm cap. The [narrow box](../dental_travel_case/notes/m1.md#full-box-print-feedback--2026-10-15)
took both together with effort, tube cap up. Floss can go elsewhere.

The drawing compares access, with both items on the floor. It uses approximate
profiles and common heights, ignoring any lift from a folded tail. The
[lined case](../dental_travel_case_liner/notes/uniform_l20.md) has a roughly
201 mm deep cup. A 108 mm rim puts 52 mm of tube and 57 mm of handle above it.
Aim for the top of the handle, above the switch. Try a shorter tube too.
The cost is lifting about 160 mm to clear the brush from the seam, and
more exposed length that could tip into a narrowing hood.

## Which familiar approach to pursue

[Compare the three forms and both hands](form.md). I would pursue the flat
reversible hood. Narrowing the top on one side puts the head at risk if
the hood goes back on the other way round.

![Three 265 mm travel cases at equal scale](forms.webp)

- A [small brush cap](https://www.matadorequipment.com/products/toothbrush-caps)
  and wash bag save weight. In the photo the fingers are on the neck and
  silicone. There's little protection for a tube squeezed between hard objects.
- A [zipped case](https://procase.com/products/travel-carrying-case-for-oral-b-pro-philips-toothbrush-procase)
  opens flat and gives a good view. Its large version is 230 mm long and
  the packed photo separates the electric head. Keep this head attached.
- A [two-cup holder](https://www.simplify-living.ca/products/travel-dental-storage-case)
  shows a whole hand on each half and the contents standing in the lower one.
  A round screw-on version would be familiar. Compare its packed depth,
  turning room and the sweep of the hood over an off-centre brush.
- Try a flat-sided cup with a broad thumb release. Use the space beside the
  round handle. Both hands should stay on smooth surfaces through release.
  Drop the idea if it needs a precise grip, another hand or a slippery swipe.

The [rejected tray](../sink_kit/README.md) already lost at the step that needed
a counter and two simultaneous actions before the grip change. An upright
case also needs to survive [an incidental lift](../dental_travel_case/notes/matte_rotary.md#user-feedback),
stay shut in a bag and avoid tiny loose hardware. Keep the
[liner’s cushioning](../dental_travel_case_liner/README.md) where impacts
occur. Count its weight too. Provide a way to clean and dry the interior.
[Rinse the brush and air dry it upright](https://www.ada.org/resources/ada-library/oral-health-topics/toothbrushes)
outside a closed travel container.

## Print status and credits

Sample and complete prototype both unprinted. [Hand model credits](form.md) · Original design and illustrations by
OpenAI GPT-6 in Codex Cloud. Reasoning effort unavailable. Measurements and
physical history are linked above. Commercial photos are referenced only.
