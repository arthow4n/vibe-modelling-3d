# Pixel 11 Pro XL dummy phone for checking case openings

<a id="google-pixel-11-pro-xl--exterior-reference"></a>
<a id="at-a-glance"></a>

Use this model to compare the estimated phone shape and port positions
with an empty case. For the case itself, see the [spring-lifted
rotating ring](../pixel_pocket/README.md).

**Check both ends separately with the two short gauges (revision 2).**
The first full dummy seemed to fit the owner’s case, but its top hole
and all three bottom openings missed. One revised end lined up on a
print. The report does not say which end. Neither the other end nor
the revised full dummy is confirmed. The body, camera and button shapes
are unchanged. Skip the first version for port checks.

| Part | Primary file | Matching mesh | Orientation guide |
| --- | --- | --- | --- |
| Top with camera segment | [Top STEP](top_coupon.step) | [Top STL](top_coupon.stl) | [Top end](renders/assembled/pixel_11_pro_xl_inspections/top.png) |
| Bottom with three marks | [Bottom STEP](bottom_coupon.step) | [Bottom STL](bottom_coupon.stl) | [Bottom end](renders/assembled/pixel_11_pro_xl_inspections/bottom.png) |
| Whole reference for CAD | [Full STEP](pixel_11_pro_xl.step) | [Full STL](pixel_11_pro_xl.stl) | [Photo measurements and changes](notes/end_alignment.md) |

**Coupon setup.** QIDI Q2C, PETG, 0.4 mm nozzle, 0.2 mm layers, two walls, 7% adaptive cubic, no supports. Print each at 100% as exported with the flat cut on the bed, marks up. Keep rotation fixed. Before lifting, mark the **back** just above the bed with a pen. It faces printer −Y on top (camera side) and +Y on bottom. Both keep phone X along printer X.

**Try each separately in the empty case.** Darken the recess floors for contrast. Put the glass side toward the open screen face and the camera segment in its opening. Seat both corners against the end stop without squeezing the case, then look straight through the case apertures. Check whether each mark is visible and centred, including after removing and reseating. A blocked mark or consistent offset leaves that feature unresolved. If the short piece rocks or the case bows, the test cannot distinguish registration from case flex. Do not insert cables or pins. Successful local registration still leaves full-length fit untested.

Both ends retain the full 76.5 mm width. Their 20 mm length covers each R12.5 corner and 7.5 mm of straight rail to limit rocking. The top retains 6.4 mm of the island. The views below show the complete phone, so the bottom view also shows the distant camera.

[Dimension chart](renders/assembled/pixel_11_pro_xl_inspections/dimensions.png) · [Front](renders/assembled/pixel_11_pro_xl_inspections/front.png) · [Back](renders/assembled/pixel_11_pro_xl_inspections/back.png) · [Side](renders/assembled/pixel_11_pro_xl_inspections/side.png) · [Bottom](renders/assembled/pixel_11_pro_xl_inspections/bottom.png) · [All views](renders/assembled/pixel_11_pro_xl_inspections/sheet.png) · [CadQuery parameters](pixel_11_pro_xl.py)

**Rejected reference.** The user reported incorrect body and camera dimensions and positions in a purchased model. They printed it and the print failed to fit a known-working phone case. This rules it out as a useful reference. The test supplies no dimensions, cannot isolate the mismatch or exclude print error, and does not validate this independent reconstruction. No purchased geometry was used.

| Item | Print status | Artifact(s) | User result or remaining physical checks |
| --- | --- | --- | --- |
| Earlier external model | Yes | Purchased print, revision unknown | Fit failed. Date, printer, material, orientation, profile and scale unknown. |
| Previous trial | Yes | [In-house exterior reference STEP](https://github.com/arthow4n/vibe-modelling-3d/blob/9f025d3a72307709f4b44171357f2917449bf285/model/pixel_11_pro_xl/pixel_11_pro_xl.step) | 2026-12-17: The user printed the reconstruction, tried it in a phone case, and reported that it seemed to fit. Exact print input, printer, material, orientation, slicer profile and scale were not reported. The owner later reported misalignment of the top hole and every bottom opening. Direction, amount, case model and clearances unknown. |
| Test piece(s) | Partial | [Top](top_coupon.step) and [bottom](bottom_coupon.step), revision 2 (`c13c903`) | 2026-12-17: The owner printed one coupon. It seated in the phone case, and the owner confirmed its openings were in the right places relative to the case apertures. The tested end, print settings and measured clearances were not reported. This does not verify both coupons or the revised full model. |
| Final printable object(s) | N/A | None | This is an exterior reference, not a finished phone case or accessory. |

## Dimensions and limits

All distances in mm. Looking at the **back**, X increases right, Y up. XY origin is the body centre, Z runs from the front glass at 0 to the back at 8.5. Top distances run down from Y = 81.35. No design clearances are included. The ± values are engineering estimates for screening, with no statistical confidence or production tolerance implied.

| Feature | Value and evidence status |
| --- | --- |
| Height × width × depth | **Verified published nominal** 162.7 × 76.5 × 8.5. Actual production spread unknown. Depth convention inferred from side view. |
| Outer camera island | Estimated 69.5 ± 1.0 wide × 24.6 ± 0.8 tall. Capsule ends R12.3 ± 0.6. Flat, vertical-sided envelope. Root flare, lip and glass step unknown. |
| Island location | Estimated 13.6 ± 1.0 from top, lower edge 38.2 ± 1.8 from top. Centred X = 0 ± 0.7, each side gap 3.5 ± 1.2. |
| Rise above back | Estimated 4.0 ± 0.6, giving 12.5 overall before body variation. Individual lens and sensor surfaces omitted. Keep the whole island unobstructed. |
| Body corners and edge roll | Estimated equivalent circular R12.5 ± 0.8 in plan and R1.5 ± 0.7 through thickness. Actual changing curvature, seams and glass heights unknown. |
| Power / volume | Estimated top offsets 46.3 / 65.3 (each ± 0.9), lengths 12.2 / 21.3 (each ± 0.6). Both on −X, 3.5 ± 0.5 across, Z centre 4.7 ± 0.5, proud 0.5 ± 0.3. Travel unknown. |
| USB-C | Estimated X 0 ± 0.9, mouth 9 ± 0.6 × 3 ± 0.5. Plug clearance unknown. |
| Lower speaker / microphone grilles | Estimated X −17.5 and +17.5 (each ± 1), each 10 ± 0.7 × 2 ± 0.4. |
| Top microphone | Estimated X −25 ± 1.2, diameter 1.3 ± 0.4. |
| All end marks | Estimated Z 4.5 ± 0.6. The 0.6 recess is a visual aid. Internal depths, top speaker slit, SIM details and regional differences unknown or omitted. |

See [end photographs, orientation, projection checks and prior values](notes/end_alignment.md). The earlier print established an alignment failure; the later revision 2 report confirms local alignment on one unspecified end, not measured coordinates. Final fit needs physical confirmation of the end positions, cross-section, controls and island root and crown.

## Reconstruction evidence

- [Google UK technical specs](https://store.google.com/gb/product/pixel_11_pro_specs?hl=en-GB) distinguish the 226 g XL from the 204 g Pro (152.7 × 71.9 × 8.4). [Pixel Help](https://support.google.com/pixelphone/answer/7158570?hl=en) lists the XL separately and notes manufacturing variation. The [US page](https://store.google.com/us/product/pixel_11_pro_specs?hl=en-US) rounds to tenths of an inch. These are one manufacturer source family. The Fold's camera exclusion footnote cannot establish the XL convention.
- [Google Store configuration](https://store.google.com/us/config/pixel_11_pro?hl=en-US), unlocked **XL Canyon 256 GB**, gallery assets below. Read outer alpha at half opacity, excluding keys, and use the colour transition at the outer metal rim, excluding shadow. The back spans x 541–1013, y 121–1124 (exclusive ends), giving 6.17 and 6.16 px/mm. Front gives 472 × 1004 px. Parallel edges and matched scales support direct scaling without projective correction. The rim spans about 429 × 152 px, starting 21–22 px in and 84 px down. The dark inset alone would underestimate width by about 1.8 mm.
- Side height 1004 px, rail 52 px (8.43 mm), total 77 px (12.48 mm). This supports using 8.5 for the body alone. The extra 25 px give 4.05 mm. The bar runs y 205–359 from a body top of 120, or 13.8 down and 25.0 tall. Side key outlines run about 285–361 and 403–534 px below top. The rear silhouette confirms starts at 286 and 403 px. Side corner retreat of about 11 px in the first row and near zero by row 7 motivates the edge round. In plan the silhouette retreats 23 px at 20 px below top and 5 px at 50 px. R12.5 predicts about 25 and 5 px. A circle approximates the curved transition.
- [Google hardware diagram](https://support.google.com/pixelphone/answer/7157629?hl=en), XL at original 3840 × 2160. Back 692 × 1472 px, outer rim about 628 × 222 with top gap 123 px, giving 69.4 × 24.5 and 13.6 down. The top microphone leader proved unsuitable for locating the hole. This artwork appears related to the gallery. Count it as a scale and identification check only.
- [GSMArena hands-on photographs](https://www.gsmarena.com/google_pixel_11_pro_xl-review-2994p2.php) provide independent images. In frame 016 rotated upright, the local transverse span is about 497 px and the rim about 455 px (70.0 mm). In 032 the corresponding spans are about 366 and 332 (69.4 mm). In 015 the visible near wall is about 25 px against a 55 px rail (roughly 3.9 mm). Oblique views shift the elevated rim relative to the body. Use local ratios only, without treating either plane as a calibrated frontal survey.

The gallery and diagram agree to a few tenths on most island dimensions. Allow several pixels for edge selection, plus the observed photo spread and uncertain styling of the renders. End locations carry wider allowances for foreshortening. No lens calibration, authoritative dimensioned mechanical drawing or independent caliper readings were available to establish absolute accuracy.

Google XL gallery originals — [Back](https://lh3.googleusercontent.com/jEVeFlAk_7Dy27zIImbR5s0tX--gd9pjhrItGqBriNCF7NDrGzfiqf48V_LbB2srWU29xkuoZzbJgsBtBWPydKgoLjq5tBbO5_o=s0) · [Front](https://lh3.googleusercontent.com/8zef4fGTcFZobQv7kgKa0mlPWF3hUON4dzIhPTZ4cdd2teR6L9LSA6B-luoqFbfPmszWODZ_XRZXdXbuAPoJflt4pWBwWNd_Xg=s0) · [Side](https://lh3.googleusercontent.com/tIvYGeq5AMhNOSafZo3NvU3IvC1u_Flz2NWdHWe2gSP1WXQCIBiEooPuw3Dv2mdx1iEx8tO7mx_wfjuuiSLwPAzGuQ4zHzZd-A=s0)

## Reproduction and verification

From the repository root run

```sh
./evaluate_model.py model/pixel_11_pro_xl/pixel_11_pro_xl.py --export --inspect all --width 690 --height 920 --output-dir renders/assembled
./evaluate_model.py model/pixel_11_pro_xl/top_coupon.py --views none --slice
./evaluate_model.py model/pixel_11_pro_xl/bottom_coupon.py --views none --slice
./execute.py model/pixel_11_pro_xl/check_step.py
```

CadQuery 2.8.0 produced valid geometry and six reviewed views. The [STEP check](check_step.py) reimported three single valid solids. The full envelope is 77 × 162.7 × 12.5 including controls and island. Nine planar face bounds matched within 0.001 mm. Inverse rotations of the two bed poses returned each coupon to the corresponding 20 mm band. Both directions of each Boolean difference yielded zero unmatched volume (limit 0.001 mm³). This checks exchange and placement only.

Both 20 mm tall coupons stand on continuous cut faces at least 76.5 × 8.5 mm across the main body, well inside the Q2C envelope. The profile narrows toward the exposed end. Recesses open upward without bridge roofs. The closest mic edge stays 0.1 mm inside the plan tangent, with solid material continuing around the corner. The 1.3 mm mark can still close from extrusion error. Keep the test free of support scars.

OrcaSlicer 2.4.2 completed plate 1 for each matching coupon STL separately, centred, using the repository Q2C Generic PETG diagnostic settings above. No notices or automatic support paths appeared. Final-layer outer-wall moves included the small mic and all three lower marks. The cloud run used a writable temporary home for slicer scratch. Neither GUI STEP import nor physical print quality was tested. No slice claim applies to the full CAD reference.

## Attribution

OpenAI GPT-6.3 Astra, medium reasoning effort (task-supplied identity), OpenAI Codex cloud environment. The owner supplied both physical print reports. Source imagery remains with its publishers.
