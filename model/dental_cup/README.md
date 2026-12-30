# Travel case and stand for an electric toothbrush and toothpaste

<a id="a-travel-case-that-becomes-a-brush-stand"></a>

**Unprinted prototype.** Pack an electric toothbrush without removing the head.
The short bottom cup doubles as a stand at the sink. A flexible insert
holds the handle beside a tube of toothpaste with its cap facing down.
The tall cover (hood) clips to the cup.

[Open the case in 3D](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#open) ·
[Check the toothpaste angle](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#fit) ·
[Compare the stand, screw lids and front opening](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-packing.html#compare)

Hold the cup upright or slightly tilted. Press the three raised lines on the
front with your thumb **before** lifting the cover with your other hand.
Pulling first can wedge the latch. Stand the cover on its closed end.

**[Try the two flexible grips first](print.md).** Check your own handle and
tube before printing the case. The hand poses and latch calculations leave
actual effort, wet grip and retention in a bag untested. Try the empty shells
before making the lining. The complete kit uses plates 2 and 3, about 197 g
and 12 hours by the slicer estimate. Use one colour per plate.

1. Grip samples in TPU 95A · [STEP](seat_trial.step) · 13 g, 1 h 52 min
2. Cup and hood in PETG · [STEP](dental_cup.step) · 141 g, 3 h 56 min
3. Insert and pad in TPU 95A · [STEP](cushions.step) · 56 g, 8 h 05 min

[Print settings and checks](print.md#print-settings-and-actual-paths) · [Install and clean](print.md#install-remove-and-dry) · [Force and retention](release.md) · [Files and hashes](beds.json)

<img src="../../docs/images/dental/pair.webp" width="510" alt="The same 265 mm case closed and open. A full-size electric brush and the end of the toothpaste stick out of the short cup.">

| Press the face | Brace the back | Clear the brush |
| --- | --- | --- |
| ![Lower thumb on the pad](../../docs/images/dental/press.webp) | ![Index finger bracing opposite the pad](../../docs/images/dental/back.webp) | ![The light hood lifted clear](../../docs/images/dental/lift.webp) |

The short cup leaves **about 50 mm of handle and 115 mm of tube above the
rim**. In the [illustrated fit](../../docs/objects/dental-cup.mjs), the
160 mm tube sits 73.6 mm above the base and the rim is 119 mm high. Let the bristles face the front, toward the
release. Take the handle above the switch. Try the tube **cap down** with its
flat end diagonal. No need to fish for the cap at the bottom of a long shell.

| Soft insert | Both items in place | Reach above the rim |
| --- | --- | --- |
| ![Four wide fingers around the tube and a round handle sleeve](../../docs/images/dental/insert.webp) | ![The cap in its seat with the handle next to the tube](../../docs/images/dental/inside.webp) | ![Tube seal and handle just above the cup](../../docs/images/dental/reach.webp) |

The old [packed print](../dental_travel_case/notes/m1.md#full-box-print-feedback--2026-10-15)
was loaded with the flat seal down. A [caddy in use](https://www.hsw.com.au/joseph-joseph-easystore-toothbrush-caddy-ecru/)
shows a hand picking up the tube by the broad end. Here you can align the
seal while you can still see it. Four fingers guide the shoulder, leaving
space around the flip lid.

[Compare three seats](packing.md). Raising the tube limits a straight
slide in a bag to about 28 mm for the measured length. The earlier seat
allowed 64 mm. Roof stops could hit a turned brush. A [shorter tube](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#inside&at=3)
can still come loose.

<a id="take-something-out"></a>

### Removing the toothbrush or toothpaste

| [Brush on the counter](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#reach&at=1) | [Tube in the hand](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#reach&at=2) |
| --- | --- |
| ![Picking up the brush above the switch](../../docs/images/dental/brush.webp) | ![Holding the cup while taking the tube](../../docs/images/dental/tube.webp) |

[Extending the guide](lap.md) by 5 mm and reducing the play cut predicted
rocking from 2.8° to 1.6° in one lift calculation. That left just 45 mm
of soft tube sticking out. The first hand reached the narrow seal. A
70 mm rise gives a choice of where to grip below the seal. Keep the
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
In the calculation a 6 N press clears the catch at this section.
Pull up with 2 N at the same time and the catch can stay hooked. [The force comparison](pickup.md) changed the brush grip and
the flexible guides on both seats. Wet, slippery toothpaste remains the
harder pickup.

## What the model shows so far

- The [shells](cup.py) and [inserts](boot.py) seat in either hood orientation.
  The outside measures 265 × 86 × 60 mm plus 0.49 mm tactile lines. The
  30 mm overlap guides the halves. The spring has two wide shoulders. With
  it at rest, a straight 2 mm lift drives the catches into solid material.
  The [printed M1](../dental_travel_case/notes/m1.md) also passed a rigid
  check and pulled apart by hand. The new [release and retention study](release.md)
  includes bending, early pull and the backstop.
- The [four solids](review.py) total about 165 cm³. The prior [covered
  case](https://github.com/arthow4n/vibe-modelling-3d/blob/65969f9f7aa9ecfcf3f6eff5bab9758cd2644275/model/dental_travel_case/rotary_covered_case.stl) and [uniform liner](https://github.com/arthow4n/vibe-modelling-3d/blob/65969f9f7aa9ecfcf3f6eff5bab9758cd2644275/model/dental_travel_case_liner/rotary_l20_uniform_liner.stl)
  alone total about 265 cm³ by mesh volume. This saves material by
  concentrating the soft lining at the boot and end. The sides of the tube
  have less cushioning. Neither figure is a scale reading.
- The [uniform L20](../tpu_damping_box/notes/l20_standard.md) floor section
  stays. Around the handle the 0.8 mm ties run in rings at 4.4 mm pitch.
  In the first flat insert, on the same Q2C TPU 95A profile, changing vertical ties to rings reduced
  separate deposition paths on the 50 mm layer from 26 to four and the
  slicer estimate from 6 h 10 min to 5 h 42 min. The skins are still 0.8 mm
  each around 0.4 mm air. The flexible fingers are solid. The final split sleeve and raised seat
  bring the pair to an estimated 55.77 g and 8 h 05 min.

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

This earlier drawing compares access with both items on the floor. The
current raised tube socket and 119 mm rim are shown above. It uses approximate
profiles and common heights, ignoring any lift from a folded tail. The
[lined case](../dental_travel_case_liner/notes/uniform_l20.md) has a roughly
201 mm deep cup. A 108 mm rim puts 52 mm of tube and 57 mm of handle above it.
Aim for the top of the handle, above the switch. Try a shorter tube too.
The cost is lifting about 160 mm to clear the brush from the seam, and
more exposed length that could tip into a narrowing hood.

## Which familiar approach to pursue

[Compare the three forms and both hands](form.md). The design uses a straight,
reversible cover. Narrowing the top on one side puts the head at risk if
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
