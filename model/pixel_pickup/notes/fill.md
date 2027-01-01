# Would filling the back flat be enough?

[Decision](../README.md) · [Move the full gauge](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#bank) · [Solid checks](../support.py) · [All measurements](results.json) · [Test the real surface](bench.md)

**It helps the nominal landing. This solid fill still fails.** The 65 × 100 mm bank has 24.00 mm of spare support both at centre and 15 mm towards USB. A height change of 0.20 mm can make the very same size bank rise 0.690 mm across its face near the camera window. The separate shifted disc can tip 0.955°. These are counterexamples on a particular ideal geometry. No print or charger was measured.

| Full bank displaced 15 mm | Load towards camera | Smaller face over the grip |
| --- | --- | --- |
| [![Entire gauge above its landing position](../../../docs/images/pickup/bank.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#bank&base=-15&above=1&at=90) | [![Load on the bank](../../../docs/images/pickup/full.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#full) | [![Disc near the opening](../../../docs/images/pickup/shift.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#shift) |

## Give the fill generous support

Use the whole 76.5 × 162.7 mm rectangle, square corners and a continuous rigid face 6.50 mm above the phone. Remove only a circular opening of radius 18 at Y = −37.8 and a rectangular camera window 73 mm across from Y = 40.7 to 69.8. The window is a **test assumption** around the estimated island. A different cut, rounded corners or added camera surround can change the bank result. The shifted disc witness never reaches it.

The hoop is the same round section used in the pickup rig. Its outside radius is 17.1 mm, leaving 0.90 mm radially, with a folded top at 5.50 mm. The assumed camera guard reaches 5.10 mm over a 4.60 mm island. The floor is at 0.70 mm. Ignore any joint housing and rim that could protrude. At every folded swivel angle the circle occupies the same footprint and the same heights. The nominal vertical gap is 1.00 mm. Subtract 0.20 mm on each opposed height and 0.20 mm upward play, leaving **0.40 mm** before local distortion.

A 65 × 100 mm face 15 mm towards USB spans Y = −65 to +35 and X = ±32.5. It covers the whole opening at every swivel. A tilted hoop adds 29.6 sin θ mm at its far centreline. Just 0.774° can consume the 0.40 mm reserve. At 5° the rise is 2.58 mm. A bank might push a free ring shut. That needs measured pressure and hinge resistance. No such force or manual alignment is assumed.

## Whole footprints and shifted loads

The [unchanged common gauges](../../pixel_bridge/seating.py) generate actual unrelieved solids 9 mm thick. Check dimensions, position, lower face area, volume and validity of every gauge. Their lower faces matter here. A comparison thickness of 9 mm does not model actual mass distributions. The [product envelopes](sources.md#what-a-fixture-can-settle) add three dimensions without replacing the originals.

- 60 × 95, 65 × 100 and 70 × 110 mm at body centre and 15 mm towards USB, each at X and Y offsets of −5, 0, +5 mm and yaw of −5°, 0°, +5°. These give 162 rectangular poses.
- Ø40 and Ø56 at the same nine X and Y offsets give 18 more. The exact family check rejects an omitted pose even when another pose is duplicated. The 180 footprints cover 72 folded turns each, **12,960 nominal poses**. Analytic circular symmetry also covers angles between samples.
- Add the same 18 discs at the 15 mm displacement and 162 further rectangles at 70.6 × 102, 70.6 × 104 and 72 × 103 mm. Apply the same offsets and yaw limits. Together these make 360 distinct gauge placements.

For balance, take half-millimetre sites on the upper fixed CAD faces. Keep a site only when its four neighbours also lie on the land. Inset the gauge by 0.50 mm. Take the nearest edge of the remaining convex hull and subtract the full load radius, 8 mm for a bank or 4 mm for a disc. This checks every load direction. Require at least 2 mm residual margin. The displayed outline spans sites. Material inside a cut-out earns no contact.

| Family | Nominal minimum margin | Largest sampled tilt | Largest sampled rise |
| --- | ---: | ---: | ---: |
| 162 original rectangles | 21.50 mm | 0.468° | 0.661 mm |
| 18 original discs | 12.97 mm | 0.573° | 0.473 mm |
| 18 additional displaced discs | 5.50 mm | 0.938° | 0.655 mm |
| 162 larger rectangles | 24.50 mm | 0.388° | 0.627 mm |

The last two columns come from **different warped surfaces** where appropriate. Apply 0.20 mm ridges falling over 20 mm along X, Y and a diagonal. For each of 1,080 fields test every upper supporting facet touching the load disc. These are sampled screens. The continuous placement bound on the ideal flat surface uses 250 rectangular and 100 disc cells with extra erosion for shift and yaw. It leaves 14.79 and 11.79 mm respectively in the original ranges. It does not certify the extra displaced discs or continuous warped surfaces.

## Reverse the load on three actual solid pairs

For each pair the land has one transverse crest. The surface drops linearly away from it by up to 0.20 mm and then stays level. Rotate the **whole rigid gauge** around the crest until it lies on the loaded flank. Keep the centre of load between two actual strips on that side. The other flank is below the plane. No hinge or camera supplies the reaction.

| Gauge and crest | Flank runs to USB / camera | Applied load Y | Tilt | Rise across face | Edge change on reversal |
| --- | --- | --- | --- | --- | --- |
| [65 × 100 at Y = +5, crest +12](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#full) | 57 / 29 mm | −3 / +13 mm | +0.201° / −0.395° | 0.351 / **0.690 mm** | 0.593 mm |
| [Ø40 at Y = +5, crest +5](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#disc) | 20 / 20 mm | +1 / +9 mm | **±0.573°** | 0.400 mm either way | 0.400 mm |
| [Ø40 at Y = −20, crest −20](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#shift) | 12 / 20 mm | −24 / −16 mm | **+0.955° / −0.573°** | **0.667** / 0.400 mm | 0.533 mm |

The retained comparison limits are 0.50° tilt and 0.65 mm full-face rise. Rise is span × sin |tilt|. Edge change compares the height of the same physical edge across both equilibrium positions. It is a different measurement. Any actual rocking remains a problem even where individual numerical screens look favourable.

- **Full bank.** Beyond Y = 40.7 the entire camera-side width is over the window. The last supporting land is 28.7 mm from the crest, short of the end of the 29 mm slope. A shift of +8 mm from the bank centre puts the load on this flank. The small tilt alone would miss the excessive rise over 100 mm. Contact points lie at X = ±22 mm, Y = load ±0.5 mm.
- **Ordinary disc.** At X = ±10 mm there is fixed material around both loads. The same 0.573° tilt can occur even if all holes are filled. Reducing the spread below 20 tan 0.50° = 0.175 mm would be necessary to rule out this particular slope by height control alone.
- **Displaced disc.** The centre separation of the two openings is 17.8 mm. Along the USB axis the circle intersection chord lies (17.8² + 20² − 18²) / (2 × 17.8) = 11.035 mm from the gauge centre. Beyond this the round gauge projects into the grip hole. The slightly inclined footprint projects to an even smaller ellipse. No flat outer land can stop the gauge reaching the 12 mm slope. Contact points at X = ±16 mm straddle both loads. The steep flank would need **at most 0.105 mm** spread just to reach 0.50°. Its 0.333 mm maximum descent still leaves over 0.066 mm of the opposed hoop allowance.

Each pair is checked for solid intersection in both directions. All six overlaps are zero within 0.000001 mm³. Lowering by 0.01 mm produces 1.51–29.75 mm³ of overlap. Points surrounding the load belong to both the gauge and the fixed surface. Symmetric upward reactions can balance the normal load with small static traction on the slope, requiring at most 0.20 / 12 = 0.0167 tangential force per normal force. These are possible rigid equilibrium positions. Actual sliding, friction, local yielding and surface form remain unmeasured.

## Bulk and pickup interact

The coupon measures 16.30 mm including an assumed 1.30 mm screen lip, below 17.60 mm. Its 9,304.37 mm² of fixed area times 3.10 mm above the 3.40 mm datum makes **28.84 cm³** before adding the moving grip. The comparison limit for all rigid material there is 5.11 cm³.

Hollowing it can save volume. A 0.60 mm continuous skin still takes 5.58 cm³. At 0.40 mm it takes 3.72 cm³. Above the datum the circular tube contributes another 0.687 cm³, from the circular segment at 0.20 mm above its centre multiplied by its centreline circumference. Only **0.70 cm³** would remain for ribs and bearings above that level. No stiffness, bridge quality or flatness is credited to that hypothetical skin.

The pickup calculation deliberately leaves out the raised land. To test whether the same path could simply be reused, transform 25 sphere centres along the capsule into the block frame at each replay sample. The flat trace overlaps the proposed fill by 0.30 mm during withdrawal, first detected at 0.760 s. The failed 15° trace intersects it by 5.81 mm after losing the hoop. A sampled intersection disproves that exact path. A clear sample set cannot establish a continuous path, and the changed surface could change the forces. No forces are carried over from one geometry to the other.
