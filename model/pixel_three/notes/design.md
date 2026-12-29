# How the three grips compare

[Print and assemble](../README.md) · [Q2C evidence](build.md) · [First contact with the broad plate](start.md)

Try **Glide** first on the dummy. Forward pressure has a useful way to
raise the loop even before the finger can get under it. A flat disc has
support independent of the slider. Two real questions could reverse
that choice. Does the pin bind when pushed off centre? And how often
does the finger find the wrong side? Bow makes a much simpler comparison.
Span can open from either end. All four designs below still need a print.

![From left to right, the existing plate, Bow, Glide and Span folded and part open. The four models share a scale within each row.](../backs.webp)

| Measure | [Broad plate](../../pixel_pocket/notes/design.md) | Bow | Glide | Span |
| --- | ---: | ---: | ---: | ---: |
| Screen lip to folded grip, mm | 14.76 | 17.70 | 16.10 | 17.75 |
| Above 3.40 mm back, mm | 1.36 | 4.30 | 2.70 | 4.35 |
| Grip material above back, cm³ | 3.39 | 1.63 | 3.76 | 4.92 |
| Swivel centre above USB end, mm | 58.4 | 64.2 | 64.2 | 63.4 |
| Hinge offset from centre, mm | 6.7 | 1.4 | 2.4 to −1.2 | 0 fully open |
| Nominal opening, mm | 24.7 × 23.18 | 25.2 × 24.1 | 25.2 × 23.1 | 23.2 × 20.83 |
| Useful first push, 36 sampled turns | 7 | 8 | 8 | 4 |
| Ideal initial lift per N, straight | 0.061 N | 0.171 N | 0.553 N | 0.176 N |
| [PETG trial](build.md), min / g | 55 / 29.46 | 50 / 27.89 | 63 / 35.92 | 60 / 28.88 |
| PETG pieces with frame, plus one pin | 6 | 4 | 5 | 8 |
| 1.75 mm filament to cut | 58 mm | 42 mm | 42 mm | 47 mm, form heads |

The camera guard reaches 14.90 mm on all four. The [bulk calculation](../access.mjs)
counts pins, seats and inserts above the ordinary rear plane, omitting
the camera. The complete new products excluding the phone occupy about
45.76, 47.19 and 47.11 cm³ of solid material. The [old dial](../../pixel_grip/case.md)
was 24.1 mm thick at its lowest setting, with 5.11 cm³ above its case.
The broad plate still has the lowest profile. Bow has the least raised
material, concentrated in a hoop that could catch a pocket seam.

The [edge measurements](start.md) suggest a low centre. Both new hoop
hinges stay within 2.4 mm of it. With the loop held at 95° the finger
can still move inside the opening. The position of its support depends
on where it bears. Span's sleeve shifts up to 8.05 mm **during** opening.
Its fully raised position lies directly over the swivel axis.

## Catching the outside edge

The [reach calculation](../motion.mjs) starts at USB. The camera lies
deeper in the pocket. The hand slides over the case, drops into the
entry and meets the outside of a flat grip. A finger skimming across
the well can miss. The examples hold the phone still, as if backed by
the leg and fabric. A free phone could move deeper instead.

- **Bow** raises the rounded loop over a smooth lowered floor. Forward
  force above the pin and outward force below the rim both help turn it.
  The leading skin moves 0.74 mm for the first 6° in the straight example.
  There is no separate lift or release. The finger has to keep pushing up
  under the curve. Pressing vertically on top simply holds it closed.
- **Glide** starts with both round heels touching their ramps. The first
  1.89 mm of finger travel opens 6°. After 6.90 mm, the pin has moved
  3.60 mm and the loop has risen 17.04°. The same skin continues under
  the loop to 95°. When a heel loses contact earlier the hinge can fold
  independently. The pin can also move back along the slot. The example
  follows the forward stop. A printed slider could skew or stick.
- **Span** puts a sleeve across an open lane. The flat mechanism still
  has 2.65 mm height difference between eye and foot centres. The first
  0.40 mm of foot travel raises the sleeve 1.29 mm. With one pair of
  feet at its inward stop the sleeve centre is 19.64 mm above glass.
  The finger straightens, lifts and passes through as the other feet
  advance. Its tip finishes about 21.5 mm past the sleeve. The wrist
  rolls 9°. Try this in a tight pocket. Stopping halfway leaves a much
  shorter hold. The sleeve has a small printing flat and may slide on
  the skin or roll. The reach holds its angular position fixed.

These are inverse solutions. We prescribe the hand posture, the motion
branch and one coordinate of the approach. At each opening we [solve
the remaining travel](../contact.mjs) to the first touch of the displayed
[WebXR surface on MyoSim joints](../../../docs/objects/three-hand.mjs).
The same hand, neighbours and wrist appear in the view and [checks](../audit.mjs).
The forearm past the wrist is illustrative. This is one reference hand.
There is no tissue deformation, second supporting hand or hidden pusher.

At the straight starts, [the checks](../pickup.mjs) cover 103 positions
per hoop and 117 for Span, including a position between each displayed
pair. They check intersections against all solids and the device, the
direction of work, and the distance from the reported contact to the
middle finger and the driven part. Combined mesh distance stays below
0.001 mm. This is numerical precision. The print, actual pad shape and
trajectory can vary by much more. No timing, drop catch or free motion
is predicted.

## Direction and pressure

The [first-touch sweep](../starts.mjs) advances the whole hand without
steering at 10° swivel intervals. Each design gets its own rear terrain.
Count a positive first impulse on the intended part. These counts are
sensitive to the assumed path and say nothing about how often a person
will succeed.

| Start | Broad plate | Bow | Glide | Span |
| --- | --- | --- | --- | --- |
| Pad 5 mm to either side, out of 36 | 6–7 | 7–8 | 6–8 | 1–4 |
| Pad 1.2 mm higher, out of 36 | 7 | 7 | 4 | 4 |
| Example failure straight on | +0.6 mm interrupts transfer | +3 mm closes | +1.5 mm closes | +1.5 mm closes |
| 90° across | Shoulder | Fixed slope | Fixed slope | Carrier |
| Reversed | Shoulder | Fixed slope | Fixed slope | Opens the other way |

The two hoops also accept a ±22° approach with a 0.3 mm higher pad,
a straight approach with the ring turned ±22°, and a 12° open start.
Span accepts a 22° diagonal **aligned with its tunnel** and a start with
one pair of feet 4 mm in. In another [Span example](../traces.mjs) the
straight finger first turns a shoulder from 30° to about 12.6°. The
smallest calculated turning moment on the shoulder is 8.17 N mm per N.
High drag can kill that route. Partly open starts assume the grip
stays there until touched. The flat examples don't require this.

A reversed hoop can [turn under a sideways sweep](../redirect.mjs).
The pad hits the fixed slope, lifts, reaches the outside of one leg,
pushes it around from 180° to 18°, withdraws and tries again. Every
change of angle has a closing push and a turning moment, at least
8.36 N mm per N on Bow and 8.58 on Glide. The pad moves across about
52 mm of width. This is an awkward recovery in a narrow pocket. A
straight low stroke alone fails. All examples assume enough drag to
hold an angle between touches. Too little drag also lets a diagonal
push spin the loop away.

### Can it lift against cloth?

Take the normal from the contacting triangles. On a hoop with forward
and outward force components Fy and Fz at coordinates y and z relative
to the pin, opening work per radian is z Fy − y Fz. During Glide's
initial constrained motion add Fy times the slot travel per radian.
For Span, let g be horizontal run divided by rise from a foot to the
sleeve. Work per mm of sleeve rise is Fz + Fy/g for the nearer feet,
Fz − Fy/g for the farther ones. A forward push favours the nearer feet
against downward pressure. Once they stop, the farther pair needs a
different force direction. Fz must exceed Fy/g. A straight push alone
can stall there.

[Load examples](../play.mjs) use 0.2 N down at the free end or sleeve.
Ignoring losses gives roughly 3.3 N normal input on the old plate, 1.17 N
on Bow, 0.36 N on Glide and 1.14 N on Span. Nearly all the new initial
normal force points along the phone. Cloth pressure is unknown. A sliding
shear opposing lift about 17–18% as large as the normal can already
cancel Bow or a seized Span sleeve. A curling finger can change the
direction of shear. With assumed ramp friction 0.25, Glide still has
0.40 N per N before pad shear, or 0.11 with adverse shear of 30%.
That omits pin friction, swivel, fabric snag and bending.

The 2.15 mm round sections give 0.20 mm nominal radial clearance on
1.75 mm filament. Allow 0.40 mm hinge rise on Glide and the calculated
end angle drops to 13.71°. Also lose 0.40 mm of slot travel and it falls
to 11.72°. A 0.60 mm rise with this short stroke leaves 10.16°.
These are sensitivity cases. The tapered roofs give directional play.
The [toolpaths](build.md) give less room in some directions.

## Holding and turning the phone

The [loose grip study](../hold.mjs) turns the open grip 32° in either
hand. It checks the full visible skin and the separate MyoSim envelopes
in 21 poses per hand. The thumb end lies about 10–18 mm to either side
of centre and 18–32 mm towards USB. A far corner can require a regrip.
Estimated 82° and 123° diagonal fields clear these hands, guard, Glide
support and the moving parts in a separate sweep every 10° at sampled
folds. The [pupil and crop](../../pixel_grip/camera.md) are estimates.
Inspect real photos. The transfer from a pocket hold to a reading grip
is left to the user. There is 1–3 mm of air under the open grip in the
loose poses. These illustrate fit.

For [static balance](../support.py), close four fingers individually
onto the displayed surfaces, with no thumb force. Test a 2.8 N load
near the phone centre, six gravity directions, free hinge and swivel,
12 N normal limit per finger, 60 N component limits at the ideal joints.
The skin contacts are within 0.001 mm. The independent anatomy envelopes
can encroach by up to 3.31 mm in these tighter postures. They supply no
force. This discrepancy matters for a bigger hand.

| At an assumed friction coefficient of 0.50 | Possible balances | What failed |
| --- | ---: | --- |
| Bow or Glide, index against sloping carrier | 0 of 6 | All directions |
| Bow, index on back and little finger curled | 5 of 6 | One landscape direction |
| Glide, same change | 6 of 6 | None in this posture |
| Span | 4 of 6 | One landscape direction and screen down |

With the index braced on the back, all three fail all six at 0.25
and admit all six at 0.75. The other directions are upright, a 37°
lean and screen up. A feasible set of contact forces may be tiring
or impossible to maintain. There is no muscle or pressure model. Span
treats the raised arch as a locked translation with a free sleeve,
checking that both pairs of feet would load their inner stops.
Glide checks that the pin bears forward. The earlier plate used a
[different gap allowance](../../pixel_pocket/notes/design.md#can-the-thumb-move-freely).

## Where a suspended phone could come loose

- **Hoops.** The 4.8 mm band has a 1.83 or 1.68 mm inside round.
  Flat printing puts tension along the legs in the layer plane. Check
  the thin barrel roofs, slot ends, cheeks and Glide followers for
  cracks. The housing blocks the pin ends after fitting. With a rigid
  mouth and a pin slid to one wall at the nominal closed height, at least
  2.70 mm still enters the other cheek. A stretched lip, tilted or soft
  joint, short pin or asymmetric wear reduces security.
- **Span.** A 4.7 mm sleeve spreads load. The pin loads four eyes,
  then the links pull their studs against sloping rails. The studs print
  upright and can shear at layer boundaries. A cap, rail or eye failure
  can release the arch. Its tracks expose more lint and pinch points
  than the hoops. Fold by pressing the sleeve with the finger out. Keep
  skin away from the links and slot ends. Sweep out debris with a brush.
- **Pin bending.** At 2.8 N the nominal double shear is 0.58 MPa. A
  simple round beam with two equal loads 4.65 mm from their supports
  gives 12.4 MPa bending in the hoop pin. For Span, stiff sleeve ends
  bearing 1.85 mm inside the inner supports give 4.9 MPa. If only the
  outer pair carries load with 8.45 mm levers, that reaches 22.5 MPa.
  An 8 N tug scales these to 35, 14 and 64 MPa. Load sharing, curved
  stock, creep, stress concentrations and impact are unknown. No strength
  rating follows. Inspect the pins for a permanent bow after dummy tests.
- **All three.** The load then goes through a broad PETG flange into
  a continuous TPU ledge and through the back to the phone-retaining
  corners and front returns. An 8 N sideways pull 30 mm above the pin
  can apply 240 N mm. The 1.44 mm shoulder can peel locally. Span leaves
  less material at the sides. The [backed shield and pads](build.md#what-the-backing-changes)
  limit inward travel and add drag. The phone cannot stop an outward
  tear. The whole phone can also leave the shell while the swivel stays
  put. The board test cannot establish either form of TPU retention.

## Protection and rear contact

Kept the 2 mm corner walls, 1.50 mm screen lip, 1.44 mm return and
0.05 mm body allowance. Later handling gave little reason to tighten
them. The split button covers use a 0.76 mm diaphragm and 0.22 mm
gap. The trim stands 0.90 mm over the camera, with 0.50 mm minimum
clearance to the nominal device. The low USB sill trades protection
for a clean print and cable access. The [reference gauges](../fit.py)
leave 0.40 mm at a shifted 14 × 8 mm plug, 0.62 mm at the lower audio
ports and 0.67 mm at the top mic. Try the actual buttons and cables.

Place a [flat gauge](../../../docs/objects/three-seating.mjs) at the
phone centre, about 20 mm **above** the swivel. Measure the smallest
signed distance from the gauge centre to the support polygon over
72 turns 5° apart. Positive means the centre load is inside that
polygon. Use level top vertices and a 0.5 mm grid on the new models.
The original used a 1 mm grid. All dimensions below are mm.

| Folded rear | Broad plate | Bow | Glide | Span |
| --- | ---: | ---: | ---: | ---: |
| 56 disc to glass | 4.76 | 7.70 | 6.10 | 7.75 |
| 56 disc, all parts | +5.34 | −20.31 | +13.39 | +3.49 |
| 56 disc, exclude all folding or lifting parts | −3.52 | No land | +13.39 | +2.58 |
| 56 disc, 5 towards camera, all | +0.34 | −25.70 | +13.91 | +0.55 |
| 40 disc, all | +5.34 | Land can miss | +9.62 | −3.26 |
| 65 × 100 face, 15 towards USB, all | +20.34 | −5.31 | +12.18 | +20.55 |

Bow supports a centred 56 mm face in only 23 of the 72 turns. Span's
smaller disc loses stable support in 12. Glide's fixed upper support
and level carrier straddle the load even with 5 mm offsets each way.
The hoop sweep passes within 2.15 mm of the exposed support. A centred
65 × 100 face overlaps the guard in plan. Its 4.90 mm crest remains
below the three new contact planes. A rocking face could still strike
it. A flat face pressing on a partly raised grip might jam a link.
A warped rest or 0.16 mm of carrier float can change which lands
actually touch. There is no proof of magnetic attachment, charging,
thermal behaviour or stability in a vehicle. No magnet is added.
