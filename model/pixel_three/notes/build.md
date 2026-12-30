# Printing the comparison

**Original comparison.** The [Glide print report](../README.md#glide-print-feedback--2026-12-30)
rejects its filament axle. Keep the old joints unloaded. Use the
[Glide R2 bench guide](../README.md#glide-r2) and [steel-pin evidence](glide_r2.md).

[Plate and assembly order](../README.md) · [Assembly checks](#assembly-checks) · [Path checks](../paths.py) · [Solid checks](../fit.py) · [Print records](../beds.json)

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
filament pins and any failed parts. These slice records predate the Glide print report.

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

## Assembly checks

[Play a case or rigid trial](../README.md#play-the-assembly). Use **Inspect
step** and **What was checked?** to see the moving and fixed parts.
The [guide](../assembly_guide.py) takes the parts from [the installed
assembly](../assembly.py) in rear-glass coordinates. It starts with the
grip raised so it can go through the opening. The [fold and slide
checks](../fit.py) cover use after assembly.

| Grip | Full case | Rigid trial with dummy |
| --- | --- | --- |
| Bow | 5 joins, 156 poses. Guard and three pads need flex. | 5 joins, 111 poses. All sampled positions clear. |
| Glide | 6 joins, 169 poses. Guard, two pad corners and three brakes catch. | 6 joins, 124 poses. Clear with the corners dressed. |
| Span | 9 joins, 284 poses. Only the guard needs flex. | 9 joins, 240 poses. All sampled positions clear. |

These are rigid solid checks at selected positions. Each moving unit
includes the parts already joined to it. Each is checked against every
part of its receiving unit. Other loose pieces are on the bench. Contact
is allowed up to 0.00001 mm³ of numerical overlap. The pin checks instead
require 0.18 mm of clearance and find about 0.20 mm at the closest sample.
Printed margins can be smaller, as the layer checks above show.

**Camera guard, all cases.** The wide foot clears when seated. Getting
there requires passing the screen lip and stretching the window around
a bead that projects 0.55 mm. Compare [starting one end at 10°](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html#view=trim&sample=48)
with [both ends together](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html#view=trim-trial&sample=23).
The largest sampled overlaps were 44.24 and 82.02 mm³ respectively.
That measures intersecting material. It cannot predict how far the TPU
will stretch or what force the installer needs.

**Glide, loose carrier.** The [two original pad corners](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#view=trial-mount-trial&sample=32&inside=1)
hit the rigid mouth 1.25 mm short of the seat. The combined overlap is
0.363 mm³ at this pose and disappears at the seat. Dry fit before pinning.
The [prepared trial at the same depth](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#view=trial-mount&sample=31&inside=1)
assumes a file takes the two overhangs down to a radius of 21.85 mm,
just outside the 21.80 mm boss. This removes about 0.33 mm³ per corner
from the fixed pad. The released print files are unchanged. In the case
the [original corners and brake pads](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#view=mount&sample=37)
reach 0.668 mm³ together. [Dressing the corners](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#view=mount-trial&sample=42)
leaves the same 0.325 mm³ brake interference as [Bow](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html#view=mount&sample=42).

**Span, pin and rails.** Feed the four eyes [from below](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html#view=inner_l&sample=13&inside=1)
one at a time. Support each foot under its rail, slide it 4.8 mm
towards the centre and lean the eye inward. The [plain end enters](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html#view=pin&sample=28&inside=1)
first. A 3.1 mm head cannot pass through a 2.15 mm eye. The [last
pin check](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html#view=pin&sample=32)
lists six additional pairs checked with both heads in place. The closing
shot assumes the feet stay under the rails until the shield is backed.

The player continues past failed checks to show the intended result.
The gaps between samples, hand and tool access, heat forming, friction,
deformation and retention under load remain unverified. Only the rigid
trials have a dummy in the model. Tape and levelling card are omitted.
No assembly or fit on a physical phone has been reported.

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
for grip in bow glide span; do
    ./evaluate_model.py "$d/${grip}_guide.py" --views none --compare all --summary --report ".execution/${grip}-assembly.json"
done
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
