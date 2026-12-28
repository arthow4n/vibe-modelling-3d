# Park the loop toward USB for wide shots

[Pixel grip](README.md) · [Print and fit](print.md) · [Phone dimensions](../pixel_11_pro_xl/README.md)

**At 0.5×, fold toward the charging port or take the grip off.** The
trim has room. The raised band can show across the bottom of the image.
Folding toward the camera can leave it in shot, especially if the pin
sits low in its eyes. Check the real viewfinder and saved picture with
your fingers clear.

![Projected loop over an illustrated target. Raised and folded toward camera both clip the lower edge. The USB fold leaves it clear.](camera.webp)

## What the camera might see

These are **geometric projections**. The centre of the ultrawide
window looks out at an illustrated target. Each triangle of the loop
clips against the frame. The camera is modelled at the outer glass.
Assume a 3:4 portrait image, straight rays and the full published
diagonal field. Try 36 swivel angles 10° apart.

| Loop | 82° wide | 123° ultrawide |
| --- | ---: | ---: |
| Raised | 0 of 36 | 36 of 36 |
| Folded 81° from upright toward USB, before swivelling | 0 of 36 | 0 of 36 |
| Same fold toward camera | 0 of 36 | 5 of 36 |

In the first view the band reaches **9.4% of the frame height**
up from the bottom. Put the viewpoint 1.5 mm deeper and it reaches
10.9%. At the closest camera-side fold, 87.6°, that same change takes
the band from invisible to just inside the frame. Real lens position,
vignetting, distortion correction, stabilisation, aspect ratio, fingers
and cropping can change the picture. The illustration supplies no
evidence of image quality or flash performance.

## Does the trim need a wider mouth?

[Google's diagram](https://support.google.com/pixelphone/answer/7157629?hl=en)
identifies the middle window as the ultrawide. On the [XL back view](https://lh3.googleusercontent.com/jEVeFlAk_7Dy27zIImbR5s0tX--gd9pjhrItGqBriNCF7NDrGzfiqf48V_LbB2srWU29xkuoZzbJgsBtBWPydKgoLjq5tBbO5_o=s0)
at 1554 × 1243, I read the wide and ultrawide centres near (635, 280)
and (732, 280). Use X −23 and −7.4 mm, Y 55.5 mm. The
[field angles](https://store.google.com/us/product/pixel_11_pro_specs?hl=en-US)
apply to the lenses. The positions and visible radii are estimates.

Give each ray room to start anywhere across the visible circle
(R3.9 or R6.3) plus 1.2 mm radial allowance. Start 0.6 mm behind
the nominal island face. Allow the full diagonal angle in **every**
direction. The installed STEP trim stays 5.46 mm from the wide
cone and **1.85 mm** from the ultrawide cone. With the axle across
the phone, the band stays at least 12 mm from the ultrawide cone at
all three [stops toward USB](case.md). Check island fit separately.
That narrower physical gap is 0.85 mm nominal.

## Why keep the grip in the middle?

Moving it down 15 mm clears the nominal raised view. Tilt just 28°
toward the camera and 11 of 36 swivel positions obstruct it again.
The lower mount also moves the same thumb reach down the screen.
[Other owners describe](https://www.reddit.com/r/iphone/comments/1orccec)
both easier keyboard access and a tall phone feeling top-heavy.

In two lower case sketches, the two hands still fit. But keep the same
supporting palm and move the weight centre up relative to the grip.
Allow 0.35 mm for skin to close and use 0.25 friction. Across nine
angles each way, **18 of 18** pushes and turns balance in the middle,
17 at 10 mm lower and **9 at 15 mm lower**. Allow 0.55 mm and all
three balance again. This is a sensitive comparison with one hand shape.
Keep the better-supported location and leave the loop easy to fold.

From the root run `./execute.py --isolated model/pixel_grip/camera.py`
for STEP distances, `node model/pixel_grip/camera.mjs` for the
[frame calculation](../../docs/objects/pixel-lens.mjs) and
`./execute.py --isolated model/pixel_grip/loads.py` for the
[supporting hand](handling.md).
