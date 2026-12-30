# Why the tail stays on

**Archived.** The owner [declined this design before printing](../README.md).
The concern below about a transverse hinge applied to this upright pose.
It did not rule out a limited rise at the rump in a different pose.

The brush rises beside the back. A hinge laid across the hips would swing
it into the spine or down into the desk. A ball joint adds that same
unwanted motion and needs a socket that can flex or split. A vertical
axis keeps the high curl clear of the table. A plain peg could spin,
but its grip would have to do two jobs. Wear that made it easier to
turn would also make it easier to lose.

Here a single lug runs behind a shelf. Turning sideways gets the lug
to the end of the shelf. A short lift then opens a second passage to
the exit. No screw, adhesive, separate pin or spring is needed.
PETG suits both pieces because the surfaces have to keep their shape
and the track works with clearance. A soft insert would add another
fit to tune. The tail has no detent or spring pressure. Its weight seats
it when upright. A free-running example may drift when tilted.

## What to check at the bench

The original [7 g post and handle](../README.md#try-the-joint) remained unprinted.
The pilot is 10 mm across and 16 mm tall. The lug projects 1.8 mm
to the rear and spans 30°. Its underside and the roofs in the pocket
slope at 45°. The pilot has **0.22 mm radial clearance** and the
rim of the lug has 0.36 mm. The shelf allows 0.6 mm of straight lift
at centre. After the stop at +40°, allow 2.6 mm of lift to turn into
the exit. The gate spans +32.5° to +40°. The slot is centred at +90°
with 7.5° of angular clearance to either side. Angles increase
counterclockwise from above.

If it catches, check for a lip on the first layer, strings in the
track and droop under the lug. Don't wrench the tall brush or file away
the catch. An alternative trial calculation with 0.27 mm radial
clearance kept all seven obstructions. Only the 0.22 mm fit is supplied.
The trial uses the same [post and socket](../lock.py), with less
leverage and different cooling than the full print.

## Motion and stability

- [Full STEP checks](motion.json) reopened the production solids.
  The post and tail had zero measured overlap at 202 distinct sampled
  positions, with increments of at most 2° or 0.5 mm. The running gap
  at 65° and 2.6 mm lift was 0.22 mm. Contact at the seat and stops is
  intentional. Straight insertion or lifting at centre, turning past
  either stop, turning too soon, missing the slot and turning beyond
  the exit each gave interference. The catch also blocked a 1.4 mm
  pull at both extremes of fore-and-aft float.
- A separate shell distance test excludes the post and its seat.
  With the tail displaced 0.22 mm towards the nose, its smallest gap
  to the back was **1.24 mm** at centre across 68 samples. These
  samples do not bound every intervening angle, wobble or print error.
- The [plate checks](plates.json) used the centred primary G-code.
  [balance.py](../balance.py) approximates deposited volume at constant
  layer height by stroke length times width. It ignores the brim and
  differences in bridge flow. At every layer the projected mass centre
  stayed inside the convex hull of first-layer outer wall centrelines,
  by at least 15.90 mm for the body and 3.52 mm for the tail.
  With the two prints assembled, the least margin across 81 angles
  one degree apart was 13.51 mm. This is a static tipping check.
  A tall, narrow tail could still detach from the bed during printing.

## What the slicer saw

The first wrist and muzzle shapes began some layers in mid-air.
The arms now grow forward from the chest, the wrists meet under
the food and the lip crease slopes up into the cheek. OrcaSlicer
2.4.2 raised no notices on either final upright STL. The automatic
tree support probe at 30° with a 10 mm bridge limit generated no supports.
These sections register actual toolpaths to each STL. Stroke widths
are nominal. The cut through the fingers misses their side connections.

| Full-size features | Look for |
| --- | --- |
| [Post](post.svg) | Continuous walls climbing the back of the lug |
| [Socket](socket.svg) | Flared entrance, clear shelf and sloped roof. The longest external bridge stroke here is 4.4 mm at Z 20.8. |
| [Paws and muzzle](bite.svg) | The rising grip beneath the food. External bridge strokes near the paws and nose reach 1.3 and 2.9 mm respectively. |

The two STEP files each reopen as one valid solid with one shell.
Each [original mesh](../../../execution/README.md#recover-an-earlier-slice-input) passed the exchange checks and was the exact input
to the recorded slice. The largest coordinate difference was 0.045 mm
rounded up. The fast volume comparison differs by up to 0.182% on the
fluted tail. With adaptive integration of the STEP surfaces the
volume differences are about 0.013% on the body and 0.002% on the tail.
Recheck the preview after importing STEP into a different slicer.

## Reproduce from the repository root

Use the locked environment. The first two commands build and slice the
two jobs. The last check needs the two retained run directories that
the slicer reports, in body then tail order.

```sh
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for part in body tail
do
  ./evaluate_model.py "model/squirrel/$part.py" --slice --slice-placement center \
    --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process "$p/qidi-q2c-0.20-standard-adaptive-cubic-7.json" \
    --slice-filament "$p/generic-petg-qidi-q2c-0.4.json" --slice-keep-run --summary
done
./execute.py model/squirrel/check_animal.py
./execute.py model/squirrel/balance.py "$body_run" "$tail_run"
```

## Check the walkthrough and the moving section

The [assembly guide](../assembly_guide.py) starts with two loose pieces.
Both paths lower the socket over the post, turn, drop, centre, swing,
remove and refit. The full build adds a sideways approach. The samples
cleared the zero-overlap check at 100 positions for the squirrel and
92 for the practice handle. **Inspect step** opens at the top of the
2.6 mm lift, check 55 of 100.

The [use page data](../use_data.py) uses lighter copies of the outside
surfaces. Its section through the catch comes from separate CAD meshes
of the post and socket without that reduction. The [section check](../check_use.mjs)
tests the actual display paths 6.5 mm behind the axis at 81 swing,
401 removal and 401 refit positions. It checks the endpoints, the gap
at centre and the clear exit. Use the full STEP check above for fit
away from that section. The final command replays the [two hands](handling.md).

```sh
./evaluate_model.py model/squirrel/assembly_guide.py --compare all --summary
./execute.py model/squirrel/use_data.py > docs/objects/squirrel.json
node model/squirrel/check_use.mjs
./execute.py model/squirrel/handling.py
```

[Print and assembly instructions](../README.md) ·
[Photograph comparisons](photographs.md)
