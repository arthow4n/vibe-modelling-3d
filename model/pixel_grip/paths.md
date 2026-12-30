# Make room for the tool and the first strand

[Print and assembly](print.md) · [Installed grip](README.md) · [File checks](beds.json) · [Filling the TPU shoulder](pull.md#what-holds-the-socket-in-the-soft-case)

The old case printed cleanly around the ports. The supports still
[proved too hard to remove](case.md). Leave the ports open and put
**handles on the hinge supports**. No cutter has to fit under the axle.

## Remove something real

The [STEP rehearsal](check.py) separates six one-layer connections
under the two heels and four 0.59 × 0.74 ties under the cover and rim.
The eight pads can go straight down. The pads under the socket are
loose. The two high ties sit over holes when the parts are assembled.
Smooth any residue on the other two. A high spot on that running edge
can tip the dial.

![The grip on the bed. The two orange tabs in front are temporary.](../../docs/images/pixel/tab.webp)

On each handle, two feet 1.08 × 0.94 and 0.63 × 1.10 meet the deck.
A single 0.52 × 2.90 web supports the axle. Cutting those connections
in the geometry leaves a whole loop and swivel. Slim plier jaws in a
7.24 × 4.55 mm envelope, approaching from the front to the centre of
the base, miss the bearings by 0.70 mm. Tip a freed tab 8° outwards
and it clears. Tip it inwards and it hits the bearing.

Straight travel of 4.6 mm towards the notch side of the print and a
lift leave at least 0.20 mm to the other parts. The check uses solids
containing the whole path. Strings, sag, fragments on either face or
a bent tab can use up this space. There is no fracture prediction.
See [how the arrangement changed](finish.md) and the [fine cutter
access on the old plate](https://github.com/arthow4n/vibe-modelling-3d/blob/9ee9e85fd35d32756fa77c220266715027216d4c/model/pixel_grip/paths.md#remove-something-real).

<img src="handle.svg" width="410" alt="Profile through the handle base. The gap below the strip closes at two points.">
<img src="axle.svg" width="430" alt="Cross section through the two supports and shaft in the Q2C toolpaths.">

## Make the first line count

The back seam puts the starts of the two handles **0.201 mm inside**
the preceding paths. The centre of the first axle strand lands **0.169
mm inside** the top web. Reslicing the desktop STEP triangles starts
on the other web with 0.249 mm margin. Keep the bed orientation and
profile. The automatic probe would put support inside the joint.

| Q2C PETG, mm | [Earlier V4C](../pixel_11_pro_xl_case/notes/captive.md) | This grip |
| --- | ---: | ---: |
| Clear span between web faces | 13.48 | 14.28 |
| Longest single X overhang command at pin | 13.08 | 11.80 |
| Crown overhang command | 7.44 | 1.45 |
| Least transverse clearance sampled at pin | 0.329 | 0.330 |
| Least sampled gap at ends | 0.320 | 0.320 |

**Command length alone would have given the wrong comparison.** Orca
divided the new axle span into multiple moves. See [the retained path
check](paths.py) for six sections through both eyes on 21 layers and
three across the two ends on six layers. The older hinge worked. The
additional span and new stops still need a real test.

<img src="rib.webp" width="430" alt="The underside of the stationary cover. Short radial ribs run across the gap over the dial.">

A 17.57 mm strand under the guard originally crossed over the moving
part. Thirteen ribs now span the short radial distance first. On the
next layer at Z 4.60 the longest unbacked part of one Bridge command
there measures **2.75 mm**. The ribs start at Z 4.40 on wall paths.
At full press the guard now rests directly on the socket face. The
paddle has 0.60 mm above the face. Both sit over removable pads on
the bed.

On one plate, raising the rim by 0.4 mm changed the order of the
paths. The first line under the cover began 0.20 mm outside the tie.
Widening or moving the tie shifted the start along with it. Returning
the rim to its lower height and placing the second tie at 118.2°
puts the rim and cover starts **0.258 and 0.238 mm inside** the respective tie
paths. Slicing the desktop STEP triangles separately gives the same
two starts to 0.001 mm in the plate frame. They still have to bridge
the gap to the pads along much of the arc.

| Bridge location | Longest centreline with nothing directly below | Also count a pad or material two layers down |
| --- | ---: | ---: |
| Socket flange at Z 2.00 | 37.00 mm | 4.79 mm |
| Above the key at Z 3.00 | 7.41 mm | 7.41 mm |
| Under the guard at Z 3.60 | 24.81 mm | 9.25 mm |
| Under the paddle at Z 4.20 | 13.82 mm | 6.64 mm |

The last column measures where a strand might land after drooping one
layer. The first guard had 11.21 mm. The pads can also stick.
The numbers use commanded widths and individual linear moves marked
Bridge. They omit curved runs made of multiple commands, hot strand
shape and adhesion. The automatic 30° probe placed interface starts
at Z 1.60 through 6.20 around the grip, including the axle. Keep the
modelled pads and avoid filling the moving parts with supports.

## After removing the tabs

On the reimported parts a 23.8 mm round gauge fits the loop. A continuous
3.6 mm core passes through two closed eyes. A rotational envelope around
the entire carrier clears the key by over 0.30 mm. For an untilted axle
down 0.327 mm, the underside of the swept band stays at least 0.16 mm
above the cover. [Tipped examples](case.md) check different conditions.

A 0.30 mm straight pull meets the ledges through 4.6° of turn. At
5.25°, 8°, 15°, 28° and 34° the lugs still obstruct the turn at 0.58 mm
press and clear at 0.61 mm. From 35.4° they can come out. The [check](check.py)
samples full press every 4° through 40°, both angular end stops, key
insertion, straight lift and both seat layouts. Neither a positive stop
under pull nor the [palm calculation](handling.md) prevents drift while
unloaded. A real sample must be easy to open deliberately and resist
accidental movement.

## Reproduce from the root

OrcaSlicer 2.4.2 on Linux. For STEP import keep the layout together,
linear deflection 0.003 mm and angular 0.50. The [saved desktop meshes](beds.json)
matched the three plates with no reported repairs. Comparing each skin's
bounds, centre and volume cannot detect every shape change. A separate
slice of the desktop grip triangles also started the axle over its web.
If the import changes or splits, use the [archived input](../../execution/README.md#recover-an-earlier-slice-input) on a fresh plate.
The [print record](beds.json) includes the imported Python modules from
the earlier case. For example, the loop uses the original
[shaft](../pixel_11_pro_xl_case/captive.py) and the side buttons start
from the [old shell](../pixel_11_pro_xl_case/shell.py).
Run `uv run --locked pytest tests/test_exchange.py -k print_records`
after a change to check which stored inputs still match.

The [three- and four-layer processes](pull.md#what-holds-the-socket-in-the-soft-case)
used the same TPU case STL. A mesh hash by itself accepted both slices.
The [profile check](../../cad_inspection/README.md#check-an-exported-bed)
refused the earlier slice against today's four-layer process. All three
current plates passed, including the Q2C start command. The grip still
needs the bridge and support review above.

```sh
d=model/pixel_grip
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
uv run --locked python -m execution.print_mesh "$d/grip_trial.step" "$d/seat_trial.step" "$d/pixel_case.step"
# PETG returns 2 for the support review. Inspect the result above.
./evaluate_model.py --slice-existing "$d/grip_trial.stl" --slice-placement center --slice-keep-run --report .execution/grip.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$d/profiles/petg.json" --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
./execute.py "$d/paths.py" .execution/grip.json
for item in seat_trial pixel_case; do
    ./evaluate_model.py --slice-existing "$d/$item.stl" --slice-placement center --slice-keep-run --report ".execution/$item.json" --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$d/profiles/tpu.json" --slice-filament model/tpu_damping_box/profiles/tpu95a.json
done
./execute.py "$d/paths.py" .execution/seat_trial.json .execution/pixel_case.json
./execute.py cad_inspection/exchange.py "$d"/*.step --mm .005 --fraction .0006
./execute.py "$d/check.py"
```
