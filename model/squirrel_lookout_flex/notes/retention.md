# Why the brush stays on in CAD

[Watch removal](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#remove&at=1&look=root) · [See the three sections](../README.md#fit-and-remove) · [Trial and stop conditions](../README.md#try-the-full-load)

The heavy end bears down behind two opposed pins. The little foot
below it bears on the body. Under the pins, two matching sloping
ledges prevent the front of the foot lifting off. A straight pull
meets the wide sides of the pins. Turning the stem towards the head
brings the narrow faces into line with the slot.

## How Flick can get out

The [earlier print](../../squirrel_flick/README.md) came loose under
its raised brush. The owner did not report the precise motion. A
straight rearward pull of 2 mm on the original reopened STEP gives
44.20 mm³ of overlap with the sill. That test missed a second route.

[Reopen Flick](../loose.py), take up 0.14 mm of the 0.26 mm end
clearance, tip back about the sill at X = 29.12, Z = 10 mm by 20.75°,
then slide back to X offset 24 mm. Across [27 sampled configurations](flick.json)
the hook has zero intersection volume. Even the lower bound on
separation of the other three pieces from the body exceeds 10.39 mm
at the adverse upright setting. X points towards the rear, Z up.

Flick’s retained extruded line areas put that full brush’s centre
4.28 mm **behind** the edge and 53.14 mm above it. At pitch *a*,
the change in height is *h*(cos *a* − 1) − *x* sin *a*. It falls
4.96 mm by the end of the turn, downhill all the way after taking
up play. In the actual filmed lift at frame 1076 there is a small
0.060 mm rise first. This is a plausible escape route. We do not
know whether the printed joint tipped, lifted, flexed or wore.

The short Flick sample has a different mass and lever. Even when
raised, its centre is only 30.63 mm above that edge and its rear
offset is 6.75 mm. It also has a downhill route. A useful comparison
needs all four parts at the intended angles.

## Full weight and balance

[Reactions](load.json) · [Sliced beds](beds.json) · [Contact calculation](../load.py)

The new Q2C jobs give 15.106 g of body and 15.876 g of brush after
removing brim, support and other auxiliary paths. Positive feed is
assigned by part, using the midpoint of each extrusion and nominal
PETG density 1.27 g/cm³. This puts 0.1557 N of gravity on the joint.
The [new stem](../brush.py) centres the brush to within 0.028 mm
laterally on this estimate. Flick’s line-area estimate was 3.94 mm
off centre.

Each case holds the three bends fixed to transmit the entire load
to the root. Actual hinges may settle. Check the normals and closed
contacts on both imported STEP solids. The pin centre is X = 23.30,
Z = 17.80 mm. At X = 23.51 the sloping ledges take downward, inward
reactions at Y = ±1.65, Z = 15.77. Vertical reactions enter the sole
at X = 25.0 and 26.5, Y = ±1.5, Z = 13. Four ground contacts sit on
the actual feet at X = −28 and 22. The rigid equilibrium solve uses
no friction or preload. Forces below are one feasible distribution.

| Setting | Gravity moment about pins, N·mm | Up at sole, N | Each pin, N | Peak rise on release turn, mm |
| --- | ---: | ---: | ---: | ---: |
| 1076 · Lift | 2.025 | 0.666 | 0.361 | 1.65 |
| 1078 · Curl | 2.120 | 0.698 | 0.384 | 1.97 |
| 34°, 76°, 44° · Upright load | 3.104 | 1.027 | 0.616 | 3.89 |
| 34°, 88°, 132° · All stops | 3.318 | 1.099 | 0.667 | 4.52 |

For each row, deleting the ledges **or** deleting the sole leaves
no static solution. The rise is along the prescribed turn about
X = 24.35 with the listed bends held. It is not a minimum energy
over every route. Opening the links first reduces that rise to
0.588 mm and avoids striking the ears.

The centre of mass is a fixed contribution plus three rotating
vectors. Bounding their X components over their entire heading
intervals, allowing even incompatible extrema, gives 26.622 to
44.913 mm. Lateral position is fixed. With purely vertical gravity,
interpolating the two endpoint solutions covers the intermediate
wrenches. The combined centre stays at least 3.52 mm inside the
sliced paw hull, or 2.91 mm for a 5% heavier brush. The first
stem concept put the folded centre near X = 24.65 mm, ahead of
the supporting land. Moving the first bearing another 2.15 mm
back and filling out the stem corrected that.

The [crouching body calculation](flick/load.json) uses the 16.109 g
body after removing support. The same full brush gives the same
reactions at the two journals and foot. The smaller of the two
combined paw margins is 4.43 mm at nominal mass and 3.83 mm with
the 5% increase. These are geometric bounds for vertical gravity.

## Capture and release

[STEP checks](root.json) · [Loop and clearances](../operate.py) · [Insertion samples](installation.json)

The original body has 5 mm diameter pins cut to 2.40 mm across
the flats. The new 3.80 mm thick tongue has 0.22 mm side clearance.
Its eye has 0.27 mm radial clearance at the release pose and its
slot is 2.88 mm wide. The opening is angled 48° above horizontal
when seated. A 21° turn aligns it with the pins at 69°. Moving
the turning axis 1.05 mm behind the pin axis lets both ledges
separate. A centred pull then follows the flats.

Test a winding loop through the actual eye material at Y = ±1.69.
The only open edge joins the two lips. Widen the slot by 0.09 mm
on each side and check that every other line stays in the STEP
and outside this wider cut. For the pin centre to leave the loop
it must cross that open edge. If the pivot were centred at the
edge midpoint, both endpoints would lie inside its convex footprint.
At every other point along the edge one endpoint is even closer
along that same ray. Thus at least one lip would intersect the pin.
The bevel is included. Even with 0.22 mm side play at least one
loop runs through a journal at absolute Y between 1.69 and 1.91.
The [calculation](../operate.py) verifies the journal against the
body, samples orientation every 0.1° and deducts the endpoint arc
to a half step.

* With the enlarged slot and nominal pins the limiting margin is
  0.018 mm through ±5.5°. Losing another 0.06 mm at the pin
  boundaries leaves 0.023 mm through ±3°. These are separate
  sensitivity cases. Neither is a measured printer tolerance.
* Pitch back by 1° about the new rear land after the same 0.14 mm
  shift used on Flick and the actual STEP interferes by 0.066 mm³.
  Pulling 3 mm along the exit before turning gives 6.28 mm³.
  Straight lift by 2 mm gives 9.13 mm³. These volumes detect
  obstruction. They cannot predict a breaking force.
* After the turn the gate test no longer blocks release. Actual
  stem clearances are 0.22 mm at 0, 3.5 and 6.5 mm of draw and
  12.14 mm at 32 mm. A lateral shift of 0.15 mm clears in both
  directions at 3.5 mm. A 0.45 mm miss interferes by 8.29 mm³.
  The folded tip would hit the head by 10.14 mm³ at 5 mm of draw.
* The [assembly guide](../assembly_guide.py) begins with a 46 mm
  standoff and checks all 23 sampled poses. The usage review
  reverses from a shorter, already separated 32 mm standoff.
  Neither path claims continuous CAD collision checking.

On the [adapted Flick body](flick/root.json) the same three slot
clearances are 0.22 mm. A side miss gives 9.77 mm³ interference and
the folded tip crosses the head by 61.39 mm³. The [crouching assembly](flick/installation.json)
also starts with the whole brush held clear. Always open the bends first.

## What changes on a printer

The [toolpath sections](bands.json) put about 0.019 mm of nominal
bead overlap at the ideal seat. With 57 transverse cuts, solving for
the foot and ledges to touch simultaneously gives a [centred seat](seat.json)
1.15° towards the ears and 0.011 mm lower. A ±0.10 mm fore-aft offset
and ±0.04 mm key bead radius change in nine combinations give −0.58°
to +5.12°. These computed positions stay within the nominal-pin gate
range. Stop when the foot rests. Do not force it to zero.

On the centred slice the slanted contact normals have a small
horizontal component. Four sampled sites on the fixed body **cannot**
balance the upright brush there at zero friction. With an assumed
coefficient of 0.03 the same sites can, with reactions up to 2.23 N.
This [model](../seat.py) allows local settling before the geometrical
barrier. It does not measure friction, solve every shifted equilibrium
or verify retention of a physical print.

What if the key slides farther? A [second calculation](../settling.py)
allows tiny changes in the X and Z offsets across the width, keeping
the transverse strips and normals fixed. This approximates a little
tilt on the sampled strips. With zero friction and 57 cuts, a pose
1.37 mm farther back at −4.50° balances the four raised loads, yet
the same five sites cannot balance the open brush. Refining to 171
cuts [changes which sites work](settling.json). The upright and
all-stop cases need two front contacts at Y = −1.850 and −1.825 mm
in this comparison. The filmed lift and curl instead work at −1.825
and −1.800 mm. Dropping both front contacts loses the balance.
A shift of just 0.025 mm changes the result. Actual bead shapes and
contact positions remain unknown. The calculation does not establish
a path to this pose or a stable frictionless fit. Watch for movement
at the stem in the trial.

The barrier argument covers in-plane translation and rotation with
limited lateral play. Side tilt, twist, dynamic motion, compliance,
surface defects, fatigue, creep, wear and the comfortable release
force need the [real trial](../README.md#try-the-full-load).

### Crouching body with the same tail

The [supported Q2C job](flick/beds.json) places every support path
forward of X = −9.3 mm. The [nine seating cases](flick/seat.json)
span −0.51° to 5.12°. The central case rests at 1.15° with a
0.011 mm drop. The sliced contacts require friction in this model.
At an assumed coefficient of 0.03 the largest reaction is 2.64 N.
The [free settling comparison](flick/settling.json) gives a different
balance near −4.05°. As on Lookout, the refined solution depends
on where the front contacts fall. Neither numerical result establishes
what a print will do when released.
