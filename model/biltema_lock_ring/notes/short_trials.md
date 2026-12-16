# Short grip trials and off-lock thickness samples

[Fit guide](../README.md) · [Original grip calculation](fit.md)

## What changed

The [common Ø16.00 reference](../ring_dimensions.py) leaves the three-strip geometry unchanged. The 8.8 mm grip stayed on the shackle but release was difficult. To test the axial-compression hypothesis, [the builder](../short_grip.py) removes a 0.20 or 0.30 mm slice at the middle of the straight portion of the [original grip](../grip.py). It brings the ends together without scaling either ramp. The straight contact length changes from 6.2 to 6.0 or 5.9 mm, so identical holding force cannot be assumed. Both keep the 0.6 mm body recess, Ø24.8 outside and three 1.15 mm strips.

If the closed gap is 8.6–8.7 mm, the 8.5 design leaves 0.1–0.2 mm free and 8.6 leaves 0–0.1 mm. The earlier 8.8 design would require 0.1–0.2 mm compression. These comparisons exclude printed size error, shaft tilt and part deformation. One layer separates the new sizes. Compare measured heights first.

The exterior marks face −Y. The 5.8 mm block digits use 0.9 mm strokes, a 1 mm square point and 0.75 mm spacing. The cylindrical floor removes 0.38 mm radially, leaving at least 1.87 mm of the 2.25 mm wall and at least 1.35 mm clear of each end face. The full annular bed contact is unchanged. The small outward step above the recess is less than a 0.42 mm wall line, but check for sag and strings. The two rings fit in 61.6 × 24.8 mm with 12 mm between them. Both build bore-up with strips bending in the layer plane.

## Evidence for the new files

The repository evaluator validated all four entries with CadQuery 2.8.0 and wrote matching STEP and STL files. Vertical line intersections at radius 11 mm on the three strip axes gave Z = 0 to 8.60 or 8.50 mm on both the individual and combined CAD. At Z = 4 mm each strip centre occupied radii 7.65–8.80 mm and the outer seat occupied 10.15–12.40 mm along those axes. That keeps 0.35 mm nominal radial overlap on a Ø16 shaft and 1.35 mm central relief.

OrcaSlicer 2.4.2 accepted each centred STL on QIDI Q2C 0.4 mm with the repository's Generic TPU 95A profile, 9 mm³/s maximum, Classic two-wall process and 7% adaptive cubic. The first layer was 0.20 mm and subsequent layers 0.10 mm. The four reviews returned no notices or automatic support paths. The smaller step resolves both heights on one plate. The old 0.20 mm process cannot represent both heights exactly.

| Ring | Last extrusion Z | Layers with ring | Layers with strips |
| --- | ---: | ---: | ---: |
| 8.6, alone and left in pair | 8.60 mm | 85 | 79 |
| 8.5, alone and right in pair | 8.50 mm | 84 | 78 |

The repository's `orca_linear_paths` and `section_coverage` readers checked actual extrusion segments. Both layouts retained two outer wall crossings per strip centre on every strip layer (0.50 mm first, 0.42 mm thereafter). Minimum centre relief exceeded 0.89 mm. Across the middle 6 mm sampled every 0.1 mm, the minimum summed path coverage was 0.817 mm. The approximation left a 0.013 mm gap between lines on the penultimate taper layer only (Z = 7.9 or 7.8). Both lines survived there and were joined across the centre one layer above and below. This is a path-width estimate, not evidence of a printed crack or a bonded strip. Inspect the taper before fitting.

![Dark blue shows the recessed areas reconstructed from the paired extrusion paths](../renders/print/slice_marks.png)

Front sections sampled every 0.05 mm across each layer give approximately 0.39 mm recess at the point and middle bar of the 8. The lower-left stroke of the 6 showed 0.388 mm versus 0.009 mm at the open side of the 5. The sampled depth maps for single and paired prints agreed within 0.003 mm. Printed readability, actual dimensions and GUI STEP import remain unchecked.

## Flat 10 mm thickness pair

The flat pair is a separate experiment because an Ø18 mm ring cannot have a 10 mm overall length. The two broad faces start directly on the bed, 12 mm apart, with no bridges or supports. Both fit in 32 × 6 mm before print aids. In CadQuery 2.8.0 the source and reimported paired STEP had identical corner coordinates to six decimals. Each spans ±5 mm in X and ±3 mm in Y about its own centre. The left part spans Z = 0–0.20 mm, the right Z = 0–0.30 mm. The right upper corner runs from local (5, 1) to (3, 3) mm.

OrcaSlicer 2.4.2 completed the matching centred STL with the same QIDI Q2C TPU 95A profile above, no notices and no automatic supports. The first layer was 0.20 mm, then 0.10 mm. The shared Orca path reader found these positive-extrusion moves on the parts.

| Piece | Z = 0.20 mm | Z = 0.30 mm |
| --- | --- | --- |
| Left, square corners | 40 moves, wall and bottom surface | None |
| Right, one clipped corner | 42 moves, walls and bottom surface | 26 moves, wall and top surface |

At local X = 4 mm the upper edge from the path widths reached Y ≈ 2.85 mm on the square part and 1.79 mm on the clipped first layer, then 2.00 mm on the clipped top layer. This confirms the identifier survived slicing. The first layer has 0.15 mm edge compensation. The width approximation left small gaps near the square part's perimeter, including about 0.06 mm at the centre section. Check cohesion after peeling. No printed dimension, mechanical fit or GUI STEP import has been verified.

## Opposite leg • off-lock only

The owner described a tiny axial gap, with approximately Ø16 bare and Ø18 over the coating. These figures do not establish the opening diameter, a load-bearing shoulder or the closed gap. Even an ideal concentric Ø16-to-18 step would give just 1 mm of radial land. The [product page](https://www.biltema.se/cykel-elcykel/cykeltillbehor/cykellas/bygellas-195-cm-2000044596) did not establish the common external seat. Do not install these samples or slide them into the gap.

The current Ø16.00 × Ø18 sample rings have a 1.00 mm radial band. CadQuery sections at three angles confirmed radii 8 and 9 mm on both samples. At Z = 0.20 mm both show two 0.50 mm circular wall tracks, 138 positive-extrusion moves on the left and 137 on the right, about 106.64 mm travel each. Only the right sample continues to Z = 0.30 mm. Its 197 moves include two 0.42 mm walls and a narrow 0.187 mm gap-fill path, totalling about 159.95 mm. No strength assumption depends on the narrow fill. The profile applies 0.15 mm first-layer edge compensation. These numbers describe commanded paths. Measure the cooled samples away from the lock and inspect for tearing, distortion or fused edges. Neither value is an established minimum printable or usable washer thickness.

![Off-lock samples, first layer in teal and second in orange](../renders/print/off_lock_paths.png)

## Reproduce

Run from the repository root. This creates a local copy of the existing process with only its name and layer height changed. The original profile and licensing stay in [their source directory](../../filament_swatch_box_study/notes/quiet_q1_profiles/ATTRIBUTION.md).

```sh
mkdir -p .execution/ring
python3 - <<'PY'
import json
from pathlib import Path
p = Path('model/filament_swatch_box_study/notes/quiet_q1_profiles/tpu_020_2walls_7percent.json')
process = json.loads(p.read_text())
process.update(layer_height='0.1', name='Biltema TPU 95A 0.10 with 0.20 first layer')
Path('.execution/ring/short_process.json').write_text(json.dumps(process, indent=2))
PY
for name in grip_85 grip_86 short_pair off_lock_coupons flat_coupons; do
  ./evaluate_model.py model/biltema_lock_ring/$name.py --views none \
    --slice --slice-placement center --slice-keep-run \
    --slice-printer .codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json \
    --slice-process .execution/ring/short_process.json \
    --slice-filament model/tpu_damping_box/profiles/tpu95a.json
done
```
