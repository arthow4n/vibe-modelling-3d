# Grip travel and sliced sections

[Fit guide](../README.md) · [Grip source](../grip.py)

## Can the strip move far enough?

A radial line through each strip centre at 0°, 120° and 240° intersected the finished CAD at these radii in mm. Z starts at the shoulder. The seat occupied radii 10.15–12.40 at all seven samples.

| Z | Strip front | Strip back |
| --- | ---: | ---: |
| 0.001 | 8.2494 | 9.3994 |
| 0.5 | 7.95 | 9.10 |
| 1.1 and 4.4 | 7.65 | 8.80 |
| 7.7 | 7.95 | 8.925 |
| 8.199 | 8.2494 | 9.0498 |
| 8.5 | absent | absent |

For a centred cylinder moving along Z the largest overlap occurs on the straight portion. Both ramps reduce it monotonically toward the ends. The 0.6 mm body recess would leave 0.4 mm at a gap of 8.6 mm if the strip stayed at its free height. Folding or axial dragging can invalidate that estimate.

For a simple clearance screen, let y run along a straight strip, with y = 0 at its centre. Its back meets the seat at half-span a = √(10.15² − 8.8²) = 5.06 mm. Try an outward displacement d(1 − y²/a²)² over that span, zero elsewhere. The ends stay fixed with zero slope. At the trial maximum d = 0.55 mm this fits because the circular space behind the strip is at least 1.35(1 − y²/a²) mm. The bow falls away by at most 2d y²/a², less than the shaft surface recedes (at least y²/(2 × 8.1) mm). Thus the displaced front can clear the cylinder across the contact region. This uses the nominal strip back with the placement error folded into the demanded travel. A whole strip shifted inward would have extra space behind it.

This is a possible displacement in one cross-section. It does not solve elasticity, ramp coupling, local root strain, friction or the actual tip path. Restoring force and surface friction must suffice to resist gravity and handling while still permitting hand removal. The full print is the smallest representative test. Check both faces for continuous support before installation.

## Plain and grip comparison at Ø16.00

At mid-height, radial CAD intersections on three axes 120° apart gave radii 8.00–12.40 mm for the revised plain ring alone and in the plate. The grip retained the strip and seat radii above. Vertical sections through each seat reached 8.80 mm. Both standalone STLs and both plate positions had extrusion through Z = 8.8 mm. In the positive X section at Z = 4.4 mm, the plain inner edge estimated from the extrusion widths lay at radius 7.988 mm both alone and in the pair. The compensated first-layer estimate was 8.144 mm. Neither estimate measures cooled polymer.

## Toolpath decision

The initial 1.15 mm constant-thickness exit left a 0.31 mm void between the two wall lines at Z = 8.2 mm. Tapering the back to an 0.80 mm end thickness brings the lines together at the final slice plane while preserving the lead angle and straight grip.

For each final STL containing B, the repository's `orca_linear_paths` reader and `section_coverage` width approximation were applied to actual plate 1 moves in strip-local coordinates. Grip centres were (135, 135) alone and (153.4, 135) in the pair. Require two distinct outer-wall crossings at each strip centre on each grip layer and open relief behind the strip. Check the middle 6 mm every 0.1 mm for missing material. The nominal 0.42 mm paths should together cover about 0.84 mm at the thin exit.

- Both layouts retained two crossings on all three strips on all 41 layers, 0.50 mm lines on layer one and 0.42 mm thereafter. The minimum combined material width sampled in the central band was 0.834 mm. At Z = 4.4 mm the centre material ran from radius 7.65 to 8.80 mm to within 0.001 mm. The centre relief stayed above 0.92 mm across the grip layers.
- The last three layers retained the seat and no strip across those centre sections. These local path checks cannot prove bonding, root life or clearance after extrusion.
- A's individual slice had an internal bridge over sparse infill at Z = 8.0 mm with four covering layers. No external supports were generated for any layout. The diagnostic tree probe used a 30° threshold and 10 mm maximum bridge length.
