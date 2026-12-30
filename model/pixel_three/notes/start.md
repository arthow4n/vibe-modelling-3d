# Which surface does the finger actually push?

**Original comparison.** The [Glide print report](../README.md#glide-print-feedback--2026-12-30)
rejects its filament axle. Keep the old joints unloaded. Use the
[Glide R2 bench guide](../README.md#glide-r2) and [steel-pin evidence](glide_r2.md).

[Comparison](../README.md) · [Watch the original lift](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pocket.html#pad&variant=1&at=15) · [Original print and assembly](../../pixel_pocket/README.md)

A hand entering from USB can hit the fixed shoulder of the
[broad plate design](https://github.com/arthow4n/vibe-modelling-3d/tree/7334805/model/pixel_pocket)
before it reaches anything that moves. Turn the ring 90° or 180° and
the straight reach hits the shoulder in both cases. This matters more
to a blind reach than the precision of the plate in its best position.

## Starting with the original folded grip

I repeated the original [whole-hand checks](../../pixel_pocket/hands.mjs).
The visible pad does touch on this revision. The calculated opening at
the plate stop is 28.64°, or 24.20° with the hinge displaced by 0.47 mm.
This corrects the [gap in the older animation](../../pixel_pocket/notes/design.md#where-a-finger-can-get-in).
Neither version has a successful print report.

I also swept the entire straight approach independently against the stationary,
fully folded mechanism. [The calculation](../sweep.mjs) intersects projected
triangles and returns the first pair to touch and the force direction there.
It uses the original [WebXR skin on the MyoSim joints](../../../docs/objects/palm.mjs),
including the other fingers, wrist and a visual forearm extension. It stops
at first contact or 42 mm of travel from the original start, before intentional
curl. The model translates one hand over the nominal back. No second hand,
finger extension or skin deformation.

| Test in the model | First contact with a useful moment on the plate |
| --- | --- |
| Centred reach along the back, 36 swivel positions 10° apart | 7, from −30° through +30° |
| Same reach 5 mm to either side | 7 one way, 6 the other |
| Pad 0.6 or 1.2 mm higher | Still 7. A touch alone needn't open it. |
| Pad 1.5 mm higher | None |

These are sampled orientations, **not success rates**. The original
[moving check](../../pixel_pocket/notes/design.md#what-moves-the-ring)
already found interference around 28° and with 0.6 mm extra height.
A finger can change direction. The swivel can turn under a sideways push.
The sweep tells us where that extra movement is likely to be needed.

## How hard would that first touch have to be?

Resolve one newton along the first contact normal. The moment on the plate
is 8.01 N mm straight on and 6.36 N mm at +22°. Divide by 21.8 mm from
the fulcrum to the lifting edge, then multiply by the ratio of 4.7 mm at
the hinge to 28.3 mm at the bow. That leaves **0.061 and 0.048 N** at
the bow. An illustrative 0.2 N opposing load there would require about
3.3 and 4.1 N at the finger before losses. The straight push also puts
roughly 1.5 N along the phone. Loose fabric may let the whole phone move.

Real fabric can bear closer to the pivot, slip, snag or carry no load.
There is no measured pocket pressure or friction here. The estimate
leaves out bearing drag, twist, lost motion and compliance.

From the repository root run `node model/pixel_three/control.mjs` and
`node model/pixel_pocket/hands.mjs`. The independent check compares the
first two impact positions to the original within 0.01 mm, a numerical
cross-check on the same display meshes.

## Evidence to carry forward

- [Print history](../../pixel_grip/feedback.md) identifies PETG as the shroud
  material in use. Four temporary pieces don't identify which support tangled.
  The successful 8.5 mm anti-rattle report concerned a [U-lock spacer](https://github.com/arthow4n/vibe-modelling-3d/commit/cba67c8).
  It supplies no hinge clearance or rotary drag measurement.
- The [phone model](../../pixel_11_pro_xl/README.md) has verified nominal
  body dimensions. Its corner radii, camera and controls are estimates.
  The two caliper readings run to pivot edges. The photos aren't in the
  Pixel model directories. Roughly 37% of a 166.8 mm case puts a useful
  starting point near 62 mm from USB on the centreline.
- [Ohsnap's operating instructions](https://ohsnap.com/pages/snap-grip-stand-tutorial)
  distinguish pressing an edge from finding the one-finger tunnel. The
  distinction matters here too. [A sliding strap proposal](https://patents.google.com/patent/US20260160385A1/en)
  describes feeding material through a bridge, then inserting the finger.
  A transverse loop can strand the finger on the wrong side of the opening.
  Test transfer on the same stroke. Neither precedent validates printed
  material behaviour or accessory performance.
