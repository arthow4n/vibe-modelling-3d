# End alignment · revision 2

The owner reported that the earlier full print seemed to seat in a case, yet the top hole and **all** bottom holes were misaligned. There was no measured displacement or direction. The changes below come from the photos. A loose case, print shrinkage, and exact device-to-case registration remain unmeasured.

## Reading the photographs

On the upright phone seen from behind, +X is right, +Y points to the top and +Z points out of the back. The buttons are on −X. Look directly into the end. With the camera island **above** the rail the top view has +X left and the bottom view has +X right. With the glass above, both signs reverse. This explains why the microphone changes sides between photos. The eject pin sits **inside** the tray outline. The isolated circular opening on the button side is the microphone. Only that hole is represented on the top. The tray is flush and market dependent.

| Original hands-on files | Orientation and use |
| --- | --- |
| [testr.at XL review](https://testr.at/google-pixel-11-pro-xl/) · [top 12](https://testr.at/wp-content/uploads/2026/09/Google-Pixel-11-Pro-XL-12.jpg) · [bottom 14](https://testr.at/wp-content/uploads/2026/09/Google-Pixel-11-Pro-XL-14.jpg) | Both 1500 × 1000, glass up. Primary pair. Top mic left of antenna break, tray right. Bottom antenna break right of USB. |
| [GSMArena XL review](https://www.gsmarena.com/google_pixel_11_pro_xl-review-2994p2.php) · [top 011](https://fdn.gsmarena.com/imgroot/reviews/26/pixel-11-pro-xl/lifestyle/gsmarena_011.jpg) · [bottom 013](https://fdn.gsmarena.com/imgroot/reviews/26/pixel-11-pro-xl/lifestyle/gsmarena_013.jpg) | 3800 × 2534 and 3800 × 2533, back up. Top mic right, tray removed with eject cavity visible, bottom antenna break left of USB. |
| [McDulll XL unboxing](https://www.mcdulll.com/google-pixel-11-pro-xl-unboxing/) · [top](https://www.mcdulll.com/wp-content/uploads/2026/09/20260901141949_0_16061f.jpg) · [bottom](https://www.mcdulll.com/wp-content/uploads/2026/09/20260901141947_0_96d3fe.jpg) | 700 × 525 each, back up. The buttons on the right in the top shot confirm the mic side. Bottom adjacent spacings about 101 and 109 px. Oblique, order check only. |
| [unwire.hk XL review](https://unwire.hk/2026/09/02/google-pixel11proxl-review/review-2/) · [bottom](https://cdn.unwire.hk/wp-content/uploads/2026/09/img_20260829_150011.jpg) | 1200 × 900, back up. Grilles flank USB at roughly 196 and 208 px. Same antenna order. No absolute scale used. |

The first two pairs were inspected at native resolution, including the mic, SIM opening, grille mesh and port bevel. The alternative views check handedness. The owner did not report a mirror error. Reversing the two lower grilles cannot be detected from their identical model shapes alone. The speaker and microphone names follow [Google's XL diagram](https://support.google.com/pixelphone/answer/7157629?hl=en). Their centres were taken from photos.

## Scale and cross-check

A global width ratio misplaced the old bottom datum. With yaw, the apparent left and right extremes belong to different points on the rounded corners. Their midpoint can miss the centre of the near end by several mm. A diagram leader also missed the actual top microphone.

For each primary view, fit a pinhole camera by least squares to the body alone. Assume square pixels, principal point at image centre and no lens correction. Solve for focal length, rotation and translation. Starting frame in camera coordinates is (image-right distance, negative image-up distance, distance along phone away from near end), centred halfway through the near rail. Project by multiplying the first two coordinates by focal length divided by depth, then add the principal point. Use 76.5 × 162.7 × 8.5 mm, with R12.5 plan corners. Fit horizontal extrema along the near corner arcs at mid-thickness and vertical rail midpoints at image-right distances −20 and +20 mm. Include rough intersections of the extended long edges with the far visible face edge at one fifth weight. Invert each measured centre onto the near end plane. No openings constrain the fit.

Approximate manual landmarks in pixels from upper left, with the two far points in left-to-right order. The GSMArena bottom coordinates here use width 1200 after checking the original (multiply by 3800/1200 for original pixels).

| Image | Near extremes u | Midpoints v | Far points (u,v) | Projected centre u / local px per mm |
| --- | --- | --- | --- | --- |
| 12 | 279, 1285 | 534, 539 | (339,260), (1044,265) | 795.5 / 13.6 |
| 14 | 256, 1309 | 563, 551 | (277,117), (1024,105) | 801.6 / 14.2 |
| 013 | 88, 956 | 627, 628 | (456,293), (1080,293) | 486.7 / 11.6 |

| Photo | Observed centres (u,v), left to right | Reprojected revision 2 | Inferred X in mm |
| --- | --- | --- | --- |
| 12 | (452,537) | (454,537) | −25.15 |
| 14 | (551,565), (801,559), (1049,554) | (552,566), (802,560), (1049,555) | +17.57, +0.04, −17.49 |
| 013 | (289,629), (490,630), (696,631) | (285,624), (487,625), (692,625) | −17.18, +0.27, +17.84 |

Frame 013 gives an independent check on centring, with residuals up to about 0.5 mm per axis. In 011 the isolated hole, antenna break and eject cavity are near u 3263, 2848 and 2374. The break divides the hole-to-eject span at 0.47 from the mic, close to 0.49 in the reversed 12 view (452, 678, 916). This checks the feature identification. Severe yaw and a soft far edge make 011 poor for an absolute offset.

At the primary scales the mic spans roughly 17 px, each grille 140 × 28 px and the USB rim 128 × 46 px. Rounded trial sizes include bevel ambiguity. The primary centres sit roughly 3–4 px toward the back of the rail, giving Z around 4.5. Screening sensitivity over 100 fits per primary image (uniform perturbations of ±4 px near extremes, ±3 px midpoints, ±15 px far coordinates) gave X ranges −25.53 to −24.79 for the mic and +17.26 to +17.90, −0.20 to +0.39 and −17.78 to −17.08 for the lower row. The wider allowances in the [model record](../README.md) account for uncertain edges, perspective residuals and unknown lens distortion. They are judgement estimates, not guaranteed limits.

## What the trial changes

| Feature | Previous X | Trial X | Movement of CAD centre |
| --- | ---: | ---: | ---: |
| Top mic | −17.7 | −25 | −7.3 |
| Lower speaker | −20.5 | −17.5 | +3 |
| USB | −2.5 | 0 | +2.5 |
| Lower mic | +15.5 | +17.5 | +2 |

All centres move from Z 4.25 to 4.5. Recess depth increases from 0.3 to 0.6 for visibility across three nominal layers. These are registration marks. The test cannot establish cable insertion, acoustic performance, or exact hole depth. The body, island, side controls and coordinate frame are unchanged.
