# Printing the comparison

[Plate and assembly order](../README.md) · [Path checks](../paths.py) · [Solid checks](../fit.py) · [Print records](../beds.json)

Keep the pieces in their supplied positions. Set the printer to a
**QIDI Q2C with a 0.4 mm nozzle**. The combined job is already positioned
on the 270 mm square. Keep the wide flange on the bed, hoop faces down,
Span links flat with studs up, sleeve on its narrow flat, shield flat side
down, test frames exterior down. Print all parts by layer.

The estimates below use OrcaSlicer 2.4.2, the [Q2C profiles](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
and [PETG process](../../pixel_grip/profiles/petg.json). Four walls,
0.20 mm layers, 100% infill, 245 °C first layer then 250 °C, 80 °C bed,
no brim, supports off. Dry the PETG according to its maker. Allow the
thin shields to cool before lifting them. The estimates exclude the loose
filament pins and any failed parts. There is no physical print report.

| PETG job | Estimate | Filament | Separate automatic tree test |
| --- | ---: | ---: | --- |
| [All three trials](../compare.step) | 2 h 47 min 54 s | 91.55 g | Glide slots and Span sleeve |
| [Bow trial](../bow_trial.step) | 48 min 44 s | 26.71 g | None |
| [Glide trial](../glide_trial.step) | 1 h 01 min 54 s | 34.74 g | Support requested |
| [Span trial](../span_trial.step) | 1 h 01 min 13 s | 30.17 g | Support requested |
| [Bow grip](../bow.step) | 23 min 23 s | 10.68 g | None |
| [Glide grip](../glide.step) | 29 min 06 s | 14.01 g | Support requested |
| [Span grip](../span.step) | 38 min 40 s | 16.58 g | Support requested |

## Where to look before threading the pins

All seven primary jobs sliced without support. The automatic test separately
asks Orca where it would add material. Its suggestions trigger a review
exit code of 2. In the combined file it would put interface lines inside
Glide's horizontal slots and Span's roller. These are difficult places to
remove a tree without scarring the joint. The combined slice gives a more
specific reason to try them bare.

- **Hoop bores and roller.** In an early combined slice, an inner wall ran
  28.74 mm along the last open gap in Glide. Counting only paths labelled
  as bridges missed it. Changing the roof slope, height and position within
  a layer put the last open sections at 0.318 mm across. In the resulting
  three roof windows, the longest unbacked centreline interval in one
  command is 0.318 mm. The three parts close at Z 6.4, 4.8 and 3.8 mm
  respectively. The narrow flats mean first-layer adhesion still matters.
- **Span rails.** The first horizontal roofs crossed 18 mm with a chain
  starting in space. The tracks now build out from the side walls on
  slopes. Matching conical studs run under them. In the first revision,
  the tip of a stud came within 0.03 mm of the ceiling when the link
  shifted 0.32 mm sideways. At matching 45° slopes the vertical clearance
  is 0.53 mm with the link centred and 0.21 mm at that extreme. Pushing
  the other way lets the foot lift up to 0.85 mm before the roof bears.
  A side fence resists spreading. Remove strings in the tracks and underneath. Check the
  small studs for weak layer bonds before assembly.
- **Span track ends.** A first cover over the folded feet fouled the
  link when the arch opened from the other end. The underside now follows
  the steepest parked link with 0.62 mm normal clearance. An intermediate
  Q2C slice at Z 5.8 started a tiny triangular wall 0.67 mm beyond the
  previous beads. Widening the adjacent wall removed that island. The
  longest unbacked command in the rail and cover windows is now 1.90 mm.
  The worst starting centre is 0.14 mm outside the previous footprints.
  Check the first strands and pull both ways. Sag or a raised foot can
  still use up that clearance.
- **Glide slots.** Both roofs bridge about 3.94 mm at Z 4.0. On one side
  the next layer runs alongside that bridge. Its centreline lies outside
  the preceding beads for 6.63 mm. The 0.42 mm strand starts 0.12 mm
  inside the preceding footprint and its full width gives at least partial
  overlap the whole way. Some shorter chains at Z 3.6 start with their
  centres as much as 0.14 mm outside the previous footprints. Any sag or
  curl here can block the slide. Thread a scrap pin and traverse both
  slots. Stop and inspect if it catches.
- **Glide ramps.** The [sliced sections](../ramps.py) include both
  followers, both fixed slopes, the land beneath each arm and the pin
  passages. With square layer edges the loop has to sit 0.10 mm higher
  than nominal at rest. The oblong rest, carrier and seated loop all
  reach 6.20 mm above the dummy at the sampled flats. The CAD value is
  6.10 mm. At 16.52° the required rise reaches 0.204 mm. The pin can
  take up 0.126 mm in the slot and 0.150 mm in the bore at that step.
  That leaves only 0.072 mm extra along the chosen path. A rough print
  might open at a slightly different angle, move in jumps or stick.
  Check for a click just before the pin reaches the far end.
- **Clearance.** The narrowest radial margins against nominal layer
  rectangles were 0.11 mm on the long bores and 0.10 mm at the ends of
  the slides for round 1.75 mm stock. Excess first-layer spread, seams and
  curved filament can exhaust them. Pull the pins through each loose
  part first. Check for cracking where a thin roof meets the side wall.

The analysis uses preceding-layer widths and round line ends. A strand
can continue through several commands or partly overlap a neighbour
in the same layer. It cannot predict bond strength, actual hole size,
sag, wear or the cause of the [earlier support failure](../../pixel_grip/feedback.md).

## What the backing changes

The same PETG parts go in the full case. The smooth 0.40 mm shield covers
the joint on the glass side. It provides a hard running surface under
Span's feet and depends on continuous backing. The bottoms of the
two hoop wells also reach this two-layer sheet. Keep it supported
during handling. A sharp bend here can leave a crease. It can trap grit. Clean
both faces and the glass before closing. Reject a warped or sharp-edged
sheet. Take the phone out over a tray. With no backing the parts can
come out from the inside.

The normal back is 3.40 mm thick. A 1.40 mm flange sits between the
shield and a 1.44 mm TPU shoulder, with 0.16 mm nominal axial clearance.
The radial overlap before edge rounding is 5.36 mm for Bow and Glide,
4.01 mm for Span. Pull-out strength is unknown. An angled pull can peel up one sector of
the TPU even with the phone installed. The hoop cases have three relieved
pads with 0.10 mm radial interference. This should help keep an off-centre
push from spinning the hoop away. Span needs easy steering. Its three pads
leave 0.12 mm free before side load closes the gap. The PETG trials omit
the pads. Test drag again in TPU after heat, pocket time and repeated turns.

The [TPU 95A process](../../pixel_grip/profiles/tpu.json) and
[filament](../../tpu_damping_box/profiles/tpu95a.json) are starting points
for the shell and trim. Both start on broad flats. The flange seats open
upwards. Clear pad slits, button gaps, port edges and the pointed microphone
roof. These three case plates have new CAD exports. Their unchanged
phone-facing details inherit [earlier TPU evidence](../../pixel_pocket/notes/build.md#flexible-case).
The three new socket arrangements have no TPU slice or physical validation.

## Rebuild

From the repository root use the [locked environment](../../../execution/README.md)
and external OrcaSlicer. Individual jobs centre on import. The combined
file uses machine coordinates. Keep the diagnostic directory to inspect
the printed paths. A review code still warrants reading the actual
report and checking the locations described above.

```sh
d=model/pixel_three
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for job in compare bow glide span bow_trial glide_trial span_trial; do
    where=center
    if [ "$job" = compare ]; then where=preserve; fi
    ./evaluate_model.py "$d/$job.py" --isolated --views none --slice --slice-placement "$where" --slice-keep-run --summary --report ".execution/three-$job.json" --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process model/pixel_grip/profiles/petg.json --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
done
for job in bow_case glide_case span_case; do
    ./evaluate_model.py "$d/$job.py" --isolated --views none --export --summary
done
./execute.py --isolated "$d/paths.py" .execution/three-compare.json
./execute.py --isolated "$d/ramps.py" .execution/three-compare.json
./execute.py --isolated "$d/fit.py"
./execute.py --isolated "$d/assembly.py"
./execute.py --isolated "$d/review.py"
node "$d/control.mjs"
```

[The bed layouts](../beds.py) transform the same parts as the
[installed products](../assembly.py). The inspection assemblies include
filament at nominal diameter and estimated upset ends on Span. Their three
small pad overlaps on Bow and Glide are intentional. The fit checks exercise phone and trim
clearance, plug and acoustic gauges, insertion, seating at opposite axial
limits, both branches of the sliding joint and folding from either end of
the tunnel. They leave out flexible deformation.

## Repeat the interaction studies

The same display meshes feed the browser and the checks. After rebuilding
them with `review.py`, use Node from the repository root. The full reach
run saves every second checked pose, with the driving contact. Use
`node "$d/pickup.mjs" glide sweep` to inspect just the recovery without
replacing the public data. [Interpret the tests and their limits](design.md).

```sh
d=model/pixel_three
node "$d/starts.mjs"
node "$d/pickup.mjs" --write
node "$d/room.mjs"
node "$d/sensitivity.mjs"
node "$d/play.mjs"
node "$d/friction.mjs"
node "$d/access.mjs"
node "$d/hold.mjs"
./execute.py --isolated "$d/support.py"
./execute.py --isolated "$d/withdraw.py"
```
