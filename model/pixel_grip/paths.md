# Make room for the tool and the first strand

[Print and assembly](print.md) · [Installed grip](README.md) · [File checks](beds.json) · [Filling the TPU shoulder](pull.md#what-holds-the-socket-in-the-soft-case)

The old case printed cleanly around the ports. The temporary supports
still [proved too hard to remove](case.md). The new case leaves the
bottom edge open. The grip still needs two cuts under the axle and four
small ties under the rim.

## Remove something real

The [STEP rehearsal](check.py) cuts the two 0.52 × 2.90 webs and four
0.59 × 0.74 ties, each tie spanning a 0.20 gap. All eight curved pads
have a straight path back off the underside. Two ties sit over windows in the socket when assembled. The other two
lie on the rim that carries the finger load. A high spot there can tilt the dial.

![Look past the edges of the two outer heels for the two webs](web.webp)

With the first webs 7 mm from centre, the space to the adjacent eye
was **0.34 mm**. Moving them out to 7.8 leaves **1.14 mm**. The first
11 mm of a hypothetical fine cutter now reach both webs, from both
sides, at both heights. The first layout failed all eight approaches.
A cutter thickening to 3.60 mm instead of 2.39 over those 11 mm fails
four. See the [tool model](clip.mjs) and compare the blade shapes on
[small angled cutters](https://www.micro-tools.com/products/xur-9250et)
and [tapered precision cutters](https://www.weller-tools.com/eu/gb/precision-tools/weller-erem/products/cutters/622n).
These are size references. No specific tool is qualified.

The check samples the jaw travel and closing against the actual review
surfaces. It omits the shank, power needed, access for the operator's
hand and fracture. One cut can leave a moving stump long enough to jam.
Leave at most 0.5 mm on the heel and 0.6 on the deck, preferably less.
Even this leaves only 0.16 mm by a swept corner bound at the low pin
position. More cleaning may be necessary if the axle tips.

## Make the first line count

Moving the webs made the gap longer. With aligned seams in an intermediate
slice, the centreline of the very first strand started **0.20 mm inside
the gap**. Its nominal radius was 0.24 mm. Back seam starts the new
strand **0.239 mm inside a web**. Both webs run through all ten layers
below the axle. Keep the bed orientation.

| Q2C PETG, mm | [Earlier V4C](../pixel_11_pro_xl_case/notes/captive.md) | This grip |
| --- | ---: | ---: |
| Clear span between web faces | 13.48 | 15.08 |
| Longest single X overhang command at pin | 13.08 | 12.60 |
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

The first line along the thin balance rim started **0.045 mm outside**
a tie and the guard started over air. Moving the four break points
puts those starts **0.258 and 0.185 mm inside** the respective tie
paths. Slicing the desktop STEP triangles separately gives the same
two starts to 0.001 mm in the plate frame. They still have to bridge
the gap to the pads along much of the arc.

| Bridge location | Longest centreline with nothing directly below | Also count a pad or material two layers down |
| --- | ---: | ---: |
| Socket flange at Z 2.00 | 37.00 mm | 4.79 mm |
| Above the key at Z 3.00 | 7.41 mm | 7.41 mm |
| Under the guard at Z 3.60 | 24.81 mm | 9.25 mm |
| Under the paddle at Z 4.20 | 13.87 mm | 7.19 mm |

The last column measures where a strand might land after drooping one
layer. The first guard had 11.21 mm. The pads can also stick.
The numbers use commanded widths and individual linear moves marked
Bridge. They omit curved runs made of multiple commands, hot strand
shape and adhesion. The automatic 30° probe placed interface starts
at Z 1.60 through 6.20 around the grip, including the axle. Keep the
modelled pads and avoid filling the moving parts with supports.

## After clipping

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
Use the paired STL on a fresh plate if the import changes or splits.

The [three- and four-layer processes](pull.md#what-holds-the-socket-in-the-soft-case)
used the same TPU case STL. A mesh hash by itself accepted both slices.
The [profile check](../../cad_inspection/README.md#check-an-exported-bed)
refused the earlier slice against today's four-layer process. All three
current plates passed, including the Q2C start command. The grip still
needs the bridge and support review above.

```sh
d=model/pixel_grip
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
# PETG returns 2 for the support review. Inspect the result above.
./evaluate_model.py --slice-existing "$d/grip_trial.stl" --slice-placement center --slice-keep-run --report .execution/grip.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$d/profiles/petg.json" --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
./execute.py "$d/paths.py" .execution/grip.json
for item in seat_trial pixel_case; do
    ./evaluate_model.py --slice-existing "$d/$item.stl" --slice-placement center --slice-keep-run --report ".execution/$item.json" --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$d/profiles/tpu.json" --slice-filament model/tpu_damping_box/profiles/tpu95a.json
done
./execute.py "$d/paths.py" .execution/seat_trial.json .execution/pixel_case.json
./execute.py cad_inspection/exchange.py "$d"/*.step --mm .005 --fraction .0006
./execute.py "$d/check.py"
node "$d/clip.mjs"
```
