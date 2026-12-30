# How the three grips compare

**Original comparison.** The [Glide print report](../README.md#glide-print-feedback--2026-12-30)
rejects its filament axle. Keep the old joints unloaded. Use the
[Glide R2 bench guide](../README.md#glide-r2) and [steel-pin evidence](glide_r2.md).

[Print and assemble](../README.md) · [Q2C evidence](build.md) · [First contact with the broad plate](start.md)

The earlier comparison favoured Glide on a dummy. Forward pressure has a useful way to
raise the loop even before the finger can get under it. A flat disc has
support independent of the slider. Two real questions could reverse
that choice. Does the pin bind when pushed off centre? And how often
does the finger find the wrong side? Bow makes a much simpler comparison.
Span can open from either end. The table below predates the Glide print report.

![From left to right, the existing plate, Bow, Glide and Span folded and part open. The four models share a scale within each row.](../backs.webp)

| Measure | [Broad plate](../../pixel_pocket/notes/design.md) | Bow | Glide | Span |
| --- | ---: | ---: | ---: | ---: |
| Screen lip to folded grip, mm | 14.76 | 17.70 | 16.10 | 17.75 |
| Above 3.40 mm back, mm | 1.36 | 4.30 | 2.70 | 4.35 |
| Grip material above back, cm³ | 3.39 | 1.63 | 3.77 | 5.95 |
| Swivel centre above USB end, mm | 58.4 | 64.2 | 64.2 | 63.4 |
| Hinge offset from centre, mm | 6.7 | 1.4 | 2.4 to −1.2 | 0 fully open |
| Nominal opening, mm | 24.7 × 23.18 | 25.2 × 24.1 | 25.2 × 23.1 | 23.2 × 20.83 |
| Useful first push, 36 sampled turns | 7 | 9 | 8 | 4 |
| Ideal initial lift per N, straight | 0.061 N | 0.171 N | 0.563 N | 0.176 N |
| [PETG trial](build.md), min / g | 55 / 29.46 | 49 / 26.71 | 62 / 34.74 | 61 / 30.17 |
| PETG pieces with frame, plus one pin | 6 | 4 | 5 | 8 |
| 1.75 mm filament to cut | 58 mm | 42 mm | 42 mm | 47 mm, form heads |

The camera guard reaches 14.90 mm on all four. The [bulk calculation](../access.mjs)
counts pins, seats and inserts above the ordinary rear plane, omitting
the camera. The complete new products excluding the phone occupy about
44.80, 46.22 and 48.13 cm³ of solid material. The [old dial](../../pixel_grip/case.md)
was 24.1 mm thick at its lowest setting, with 5.11 cm³ above its case.
The broad plate still has the lowest profile. Bow has the least raised
material, concentrated in a hoop that could catch a pocket seam.
Span trades height for a wider load path compared with the dial.
It puts 0.84 cm³ more material above the back than the dial.

The [edge measurements](start.md) suggest a low centre. Both new hoop
hinges stay within 2.4 mm of it. With the loop held at 95° the finger
can still move inside the opening. The position of its support depends
on where it bears. Span's sleeve shifts up to 8.05 mm **during** opening.
Its fully raised position lies directly over the swivel axis.

The actual point touching the finger can be farther out. At the end
of [the straight reach](../room.mjs) it lies 4.9 mm from the swivel on
Bow, 5.6 on Glide and 6.0 on Span. As the finger pulls and the hoops
lean to 105°, the radii grow to 9.6 and 10.2 mm. Span stays near 6 mm.
A point fixed there would travel twice that distance across the phone
on a half turn. The finger can slide or change the fold angle, so try
turning each grip both upright and while pulling sideways.

## Catching the outside edge

The [reach calculation](../motion.mjs) starts at USB. The camera lies
deeper in the pocket. The hand slides over the case, drops into the
entry and meets the outside of a flat grip. A finger skimming across
the well can miss. The examples hold the phone still, as if backed by
the leg and fabric. A free phone could move deeper instead.

- **Bow** raises the rounded loop over a smooth lowered floor. Forward
  force above the pin and outward force below the rim both help turn it.
  The leading skin moves 0.76 mm for the first 6° in the straight example.
  There is no separate lift or release. The finger has to keep pushing up
  under the curve. Pressing vertically on top simply holds it closed.
- **Glide** starts with both round heels touching their ramps. The first
  1.90 mm of finger travel opens 6°. After 6.88 mm, the pin has moved
  3.60 mm and the loop has risen 17.03°. At this point the contact
  already gives 28.7 N mm per N about the pin without any help from
  the ramps. The same skin continues under the loop to 95°.
  When a heel loses contact earlier the hinge can fold
  independently. The pin can also move back along the slot. The example
  follows the forward stop. A printed slider could skew or stick.
- **Span** puts a sleeve across an open lane. The flat mechanism still
  has 2.65 mm height difference between eye and foot centres. The first
  0.40 mm of foot travel raises the sleeve 1.29 mm. With one pair of
  feet at its inward stop the sleeve centre is 19.64 mm above glass.
  The finger straightens, lifts and passes through as the other feet
  advance. The hand rolls 4°. The drive on the far feet fades after
  9.97 mm of travel. At that point the tip leads the sleeve by 18.43 mm.
  The sleeve has a small printing flat and may slide on the skin or roll.
  The reach holds its angular position fixed.

On [curling under Span](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=span&at=76),
the middle finger bends another 7.2° and 4.9° at the two smaller joints.
The changed force direction can push the far feet back out. The
calculation lets them retreat until the finger supplies almost no
further drive along those tracks. The near feet stay at their stop.
With free sliding, the sleeve drops from 22.56 to 20.52 mm above glass.
Its offset towards the camera grows from 3.07 to 6.84 mm. The finger
still reaches about 14.66 mm beyond it. Rough tracks may hold it higher. A short reach that
stops halfway leaves much less purchase.

These are inverse solutions. We prescribe the hand posture, the motion
branch and one coordinate of the approach. At each opening we [solve
the remaining travel](../contact.mjs) to the first touch of the displayed
[WebXR surface on MyoSim joints](../../../docs/objects/three-hand.mjs).
The same hand, neighbours and wrist appear in the view and [checks](../audit.mjs).
The forearm past the wrist is illustrative. This is one reference hand.
There is no tissue deformation, second supporting hand or hidden pusher.

At the straight starts, [the checks](../pickup.mjs) cover 103 positions
per hoop and 153 for Span, including a position between each displayed
pair. They check intersections against all solids and the device, the
direction of work, and the distance from the reported contact to the
middle finger and the driven part. Combined mesh distance stays below
0.001 mm. This is numerical precision. The print, actual pad shape and
trajectory can vary by much more. No timing, drop catch or free motion
is predicted.

### Space for the rest of the hand

Set the pocket opening level with USB. [Measure the hand](../room.mjs)
from the ordinary case back, counting everything inside the pocket.
At first touch the straight approach takes 32 mm on Bow and Glide and
40 mm on Span. [Straighten the knuckles a little and roll the hand 5°](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=glide&path=low).
Those figures fall to 29 and 37 mm. The lower section shows the fingers
at the USB end. Continuing all the way through with the phone stationary
takes 49–52 mm of space and up to 114 mm across the pocket mouth. Tight
clothes can force the phone to come up with the hand or stop the reach.

An earlier [full-travel path for Span](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=long&at=58&look=side)
reaches 21.5 mm past the sleeve with a 9° roll. It puts the thumb and
part of the illustrated arm alongside the case, up to 30 mm past the
plane of the front lip. A leg can block this. The straight paths keep
the whole hand on the back side of that plane and allow a shorter reach.

## Direction and pressure

The [first-touch sweep](../starts.mjs) advances the whole hand without
steering at 10° swivel intervals. Each design gets its own rear terrain.
Count a positive first impulse on the intended part. These counts are
sensitive to the assumed path and say nothing about how often a person
will succeed.

| Start | Broad plate | Bow | Glide | Span |
| --- | --- | --- | --- | --- |
| Pad 5 mm to either side, out of 36 | 6–7 | 8–9 | 8 | 1–4 |
| Pad 1.2 mm higher, out of 36 | 7 | 8 | 7 | 4 |
| Example failure straight on | +0.6 mm interrupts transfer | +3.4 mm closes | +2 mm closes | +1.5 mm closes |
| 90° across | Shoulder | Fixed slope | Fixed slope | Carrier |
| Reversed | Shoulder | Fixed slope | Fixed slope | Opens the other way |

The two hoops also accept a ±22° approach down at the floor,
a straight approach with the ring turned ±22°, and a 12° open start.
Span accepts a 22° diagonal **aligned with its tunnel** and a start with
one pair of feet 4 mm in. Partly open starts assume the grip stays
there until touched. The flat examples don't require this.

A circular rim gives no turning moment from a normal push. Span uses
[two curved shoulders](../arch.py) with their centres 4.65 mm either
side of the swivel axis. Short roofs carry the contact over the parked
feet. These changes cost 1.03 cm³ above the back. A straight push can
[turn the lane from +50°](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=skew&at=14&look=rear)
to +12.6° or [from −50°](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=opposite&at=18&look=rear)
to −7.2° before reaching the sleeve. The reference right hand meets
different parts of each shoulder. The lowest turning moments along
[these paths](../traces.mjs) are 2.27 and 1.83 N mm per N respectively.
Only 0.1 N of drag at 30 mm radius would beat either minimum at 1 N
input. Span's TPU pads therefore leave 0.12 mm free. Loaded friction
against the backing can still stop it. A square crosswise start fails.

Shifting the shoulders fore and aft improved the first contact at 90°
in a shape study. It moved the weak sector around the circle and spoiled
some easier diagonal starts. The printed shoulders stay symmetric.

[Turn after a crosswise stop](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=rub&at=38&look=rear)
shows a deliberate recovery. The hand comes over the shoulder and
presses the flat on top. [In section](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=span&path=rub&at=38)
the same point on the visible pad stays on the same material point
26 mm from the axis. The quarter circle takes 26 mm sideways and 26 mm
towards the camera. The finger comes off, comes back towards USB and
tries again. The bar stays folded until the pad reaches it.

Normal pressure alone supplies **zero** turning moment here. The
[example](../redirect.mjs) assumes the pad sticks. At 1 N down and 0.30 N
of tangential force it can oppose 7.8 N mm. Even that can be too little.
If the extra pressure reaches the shield at 26 mm radius, a sliding
friction coefficient of 0.30 there would consume the entire moment.
Neither friction coefficient nor the actual pressure distribution is
known. The example deliberately turns a full 90°. If the sweep falls
short, the shoulder may block the next stroke.

A reversed hoop can [turn under a sideways sweep](../redirect.mjs).
The pad hits the fixed slope, lifts, reaches the outside of one leg,
pushes it around from 180° to 18°, withdraws and tries again. Every
change of angle has a closing push and a turning moment, at least
8.36 N mm per N on Bow and 8.58 on Glide. The pad moves across about
52 mm of width. This is an awkward recovery in a narrow pocket. A
straight low stroke alone fails. All examples assume enough drag to
hold an angle between touches. Too little drag also lets a diagonal
push spin the loop away.

### A high or displaced finger

The [follow-through checks](../sensitivity.mjs) keep each swivel facing
USB. The finger starts higher and returns to the original path over
28° of opening or 6 mm of foot travel. At +0.6 mm the first ideal lift
per N is 0.171, 0.563 and 0.176 N for Bow, Glide and Span. At +1.2 mm
the finger still passes through in each case. The forces are 0.171,
0.525 and 0.065 N.

This result depends on the finger **following the floor**. The first
44 mm wide opening left the pad on a side slope in a diagonal approach.
On Glide a 1.2 mm gap above the old 0.8 mm floor gave just 0.027 N per N.
Widening the opening to 51 mm and extending the low part down to the
0.4 mm shield lets the pad reach the lower curve even when the hand is
flatter. Keep it at the same absolute height and the advantage disappears.
[Skim level across the ordinary back](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=glide&path=level)
and both Glide and Span receive a closing push.
[Bow can still open](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=bow&path=level)
at this height. Its initial ideal lift falls to 0.137 N per N.

The hoops reach 95° at both 5 mm offsets with the swivel held still.
An early square edge on Glide's new heel caught the hand just past 92°
on the [right-hand path](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=glide&path=offset&at=50).
Rounding that inside edge by 0.5 mm lets the same hand finish the stroke
without backing up. At 95°, about 95% of the contact force is directed
sideways against a leg. A free swivel could turn away earlier.

Span is tighter. At a fixed 5 mm offset the hand hits a link or the
carrier. At [2.5 mm to the right](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=span&path=drift&at=40)
another finger meets an outside link at 13.10 mm of travel. Moving
the hand [back to centre](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=offset&at=40)
over the first part of the lift clears that link. With the hand centred,
five other starting angles of the sleeve also clear. With the flat at
90° the ideal initial lift falls to 0.124 N per N.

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
0.41 N per N before pad shear, or 0.12 with adverse shear of 30%.
[Include sliding friction at the pin](../friction.mjs) at the same
coefficient and those figures fall to 0.38 and 0.086. The latter would
take about 2.3 N of input against the same cloth load. None of these
examples includes swivel, snagging, material deflection or layer steps.

How much drag could keep the grip from turning away? Take the
[same 0.2 N example](../play.mjs) before friction losses and hold the
swivel fixed. At first lift the resisting moments required are as follows.

| Moment in N mm | Bow | Glide | Span |
| --- | ---: | ---: | ---: |
| Straight | 2.23 | 0.60 | 1.96 |
| Hand at +22° | 13.52 | 5.53 | 1.96 with the tunnel turned too |
| Hand at −22° | 8.92 | 2.42 | Untested |
| Off centre | 3.17 at 5 mm | 1.17 at 5 mm | 4.80 at 2.5 mm |

After steering from −50°, Span needs 2.56 N mm to keep exactly that
new angle as the sleeve starts up. Yet 1.83 N mm could already stop the
preceding turn with a 1 N push. A bearing that turns easily can also
drift during entry. This needn't spoil the catch. It means the tests
where the angle stays fixed can overstate how well the parts stay aligned.
The [motion checks](../pickup.mjs) also verify that the push still loads
Glide's forward stop and favours the near feet on Span under a vertical
resisting load. Actual friction and any twist of the phone remain unknown.

The 2.15 mm round sections give 0.20 mm nominal radial clearance on
1.75 mm filament. Allow 0.40 mm hinge rise on Glide and the calculated
end angle drops to 14.21°. Also lose 0.40 mm of slot travel and it falls
to 12.18°. A 0.60 mm rise with this short stroke leaves 10.87°.
These are sensitivity cases. The tapered roofs give directional play.
The [toolpaths](build.md) give less room in some directions.

Span would flatten completely if each foot moved just 0.164 mm further
out and the eyes could fall in line. The tracks allow 0.27 mm. The
central stops matter. Even with the printing flat down, the sleeve ends
bottom out at an axis height of 5.11 mm. The inner eye lands put the eye
centres at 5.27 mm or higher and the pin at 5.07 mm or higher with nominal
radial play. Even allowing 0.85 mm of foot lift leaves 1.67 mm between
inner eye and foot levels. This check assumes a centred, straight arch
and a flat, backed sheet. Try squeezing it shut off centre and look for
twisting, sag and creep.

### Will Glide fold flat again?

The first ramps rose 0.62 mm per mm of travel. Press straight down
at the outer edge with the pin sliding against the slot roof. At equal
friction coefficients of about 0.33 on the roof and heels, this model
can stick on the way home. [Moving the two heels](../hoops.py) from 7.60
to 9.35 mm from the pin allowed a steeper 0.75 slope. That keeps the
initial lift and moves the sticking threshold to about 0.40. A 1.32 mm
strip of deeper material on each side carries load around the taller ramps.

These are smooth contact estimates. If a normal press leaves the pin
forward, try a light draw towards the free end as you close. Check both
heels before pushing harder. The [sliced steps](build.md#where-to-look-before-threading-the-pins)
leave little room for strings, roughness or a bent pin.

## Pulling towards USB

Opening a grip can push the phone deeper into the pocket. Pulling it
back out reverses the load. Follow the same hand from first touch to
[the pad reaching the back](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=glide&path=pull),
[two neighbours bracing](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=glide&path=pull&at=69)
and [the two edges](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=glide&path=pull&at=80&look=tips).
Only one hand participates.

The [extra reach](../pull.mjs) takes both hoops from 95 to 105° as the
leading skin advances 8 mm. Under [Span](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=span&path=pull)
it advances 1.69 mm after curling. The pressure on the far feet is
now almost neutral. The back of the finger stays against the moving
part. Stop flexing each neighbour at its own first contact. The thumb
and little finger close around the sides last. The full check covers
161 positions per hoop and 211 for Span. Reversing Span and exchanging
the feet also clears this last part of the reach.

### What keeps the phone up?

The [force check](../withdraw.py) holds each pose still with 2.8 N
towards the camera. The hinge, sleeve and swivel can turn freely.
Four points on the front lip can slide against a plane representing
the leg. Take 0.20 N of downward drag per newton against that plane
and a skin friction coefficient of 0.50. Allow up to 12 N normal per
skin contact. Reserve 0.40 N of it on the grip with no shear credit
on that portion. That way the grip has to take some load. This is a
scenario with assumed friction and effort limits.

| Contacts in the same straight reach | Bow | Glide | Span |
| --- | ---: | ---: | ---: |
| Middle finger alone, pressure against leg in N | No balance | No balance | 9.81 |
| Add index and ring fingers, pressure against leg in N | 8.93 | 8.02 | 9.56 |
| Remove leg at this stage | No balance | No balance | No balance |
| Also take the sides, free phone, normal on grip in N | 3.11 | 2.93 | 0.61 |

Each number describes **one** distribution of forces. The back of the
middle finger pushes towards the camera as well as lifting the grip.
The pads use friction to drag the case back towards USB. A feasible
pull can depend heavily on rubbing against the back. Doubling clothing
drag raises the second row to 24–29 N and defeats Span's first row.
At skin friction 0.25 the free phone fails even with the side contacts.
The calculation checks that Glide bears into its forward stop. On Span
the near feet must remain against their stops and the far feet may
resist up to 0.02 N of sliding per newton on the sleeve.

The free swivel makes the first row particularly demanding. Allow up
to 3 N mm of resisting torque and Bow admits a balance with 8.93 N
against the leg. Glide fails there but admits one at 6 N mm with 8.25 N
against the leg. These are sample points. Brake torque on the actual
print is unknown. The rigid frame omits the soft pads. Too much drag
can also prevent a sideways start from turning.

In a pocket the phone can swing, and real pads press over a finite area.
This test holds the camera down and gives no credit
for a swinging phone, cloth helping the hand or pressure from the palm.
It leaves the phone stationary in the review. Check on a weighted dummy
whether the finger stays hooked during the change in direction and when
the other fingers need to help.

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
can encroach by up to 3.37 mm in these tighter postures. They supply no
force. This discrepancy matters for a bigger hand.

| At an assumed friction coefficient of 0.50 | Possible balances | What failed |
| --- | ---: | --- |
| Bow or Glide, index against sloping carrier | 0 of 6 | All directions |
| Bow, index on back and little finger curled | 5 of 6 | One landscape direction |
| Glide, same change | 6 of 6 | None in this posture |
| Span | 4 of 6 | One landscape direction and screen up |

With the index braced on the back, both hoops fail all six at 0.25
and admit all six at 0.75. Span balances upright and at a 37° lean
at 0.25. It still misses the same two directions at 0.75. A feasible
set of contact forces may be tiring or impossible to maintain. There
is no muscle or pressure model. This separate grip starts with Span
fully open. The sleeve is free to rotate. Both pairs of feet must bear
against their inner stops to count as balanced.
Glide checks that the pin bears forward. The earlier plate used a
[different gap allowance](../../pixel_pocket/notes/design.md#can-the-thumb-move-freely).

## Where a suspended phone could come loose

- **Hoops.** The 4.8 mm band has a 1.83 or 1.68 mm inside round.
  Flat printing puts tension along the legs in the layer plane. Check
  the thin barrel roofs, slot ends, cheeks and Glide followers for
  cracks. The housing blocks the pin ends after fitting. With a rigid
  mouth and a pin slid to one wall at the nominal closed height, at least
  2.70 mm still enters the other cheek. [Allow the whole carrier to shift
  sideways and rise, and skew the pin in its holes](../fit.py). The
  remaining engagement is at least 2.42 mm on Bow and 2.20 mm on Glide
  with a straight, full length pin and a rigid, level carrier. Even
  giving Bow the full height of its pointed roof across the bore leaves
  0.15 mm below the rim chamfer. Glide leaves 0.60 mm. A peeling edge,
  short pin, bending or asymmetric wear can defeat that stop.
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
| 56 disc, 5 towards camera, all | +0.34 | −25.70 | +13.91 | +0.68 |
| 40 disc, all | +5.34 | Land can miss | +9.62 | −3.26 |
| 65 × 100 face, 15 towards USB, all | +20.34 | −5.31 | +12.18 | +20.68 |

Bow supports a centred 56 mm face in only 23 of the 72 turns. Span's
smaller disc loses stable support in 12. Shift its 56 mm face 5 mm
towards USB and four turns need support from moving parts.
Glide's fixed upper support and level carrier straddle the load even
with 5 mm offsets each way.
The hoop sweep passes within 2.15 mm of the exposed support. A centred
65 × 100 face overlaps the guard in plan. Its 4.90 mm crest remains
below the three new contact planes. A rocking face could still strike
it. A flat face pressing on a partly raised grip might jam a link.
How much could the disc tilt? The [uneven-height study](../access.mjs)
keeps the same 56 mm footprint and lowers a rigid plane onto the
sampled flats under a centre load. On Glide a rest 0.20 mm too high
gives up to 0.25 mm height difference across the face. Lifting the
whole swivel 0.16 mm gives 0.33 mm. A hoop 0.20 mm proud gives 0.64 mm,
worst [turned sideways](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#mount&v=glide&angle=270).
Lifting Span's arm contacts by 0.20 mm gives up to 0.44 mm. Try tapping
opposite sides of the disc with the dummy on a table. Real parts
can rock, flex and settle below the assumed heights.

There is no proof of magnetic attachment, charging, thermal behaviour
or stability in a vehicle. No magnet is added.
