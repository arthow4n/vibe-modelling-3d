# A reach is only the first check

[**Take the brush**](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#reach&at=1) · [**Take the tube**](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#reach&at=2) · [Kit](README.md)

![Liner with a raised cap seat and six flexible guides at the top of the brush sleeve](../../docs/images/dental/insert.webp)

The first brush grip cleared every surface. The two nearest finger pads
were about 16 mm apart **vertically**. The brush could turn in that grip.
Putting them opposite one another, within 1 mm vertically, drops the
estimated squeeze for a 1.35 N brush from about 25 N to 2 N at friction
0.4. The earlier tube grip also cleared, but the fingers pushed obliquely
across the taper. Reach down from above and hold the flats below the seal.

## Can those fingers carry it?

These are estimates with the hands in the review. The previous poses are
in [the first pickup study](https://github.com/arthow4n/vibe-modelling-3d/blob/c985a9b/docs/objects/dental-cup.mjs).
Use hypothetical weights and closed contacts within 0.9 mm of the rigid
skin. The actual contents, finger pressure, friction and compliance are unknown.

| Part and vertical load | Friction 0.20 | 0.40 | 0.55 |
| --- | ---: | ---: | ---: |
| Cup, 4.1 N | 9.55 N | 4.39 N | 3.05 N |
| Cup tilted 30°, less favourable direction | 9.54 N | 5.72 N | 4.60 N |
| Hood, 1.6 N | 5.03 N | 2.20 N | 1.58 N |
| Brush, 1.35 N | 4.65 N | 1.96 N | 1.37 N |
| Tube, 4 N including grip at the cap | No balance | 16.41 N | 7.48 N |

The [contact search](grip.mjs) samples skin vertices, edge midpoints and
triangle centres. [Balance](grip.py) solves all six force and moment
equations with a friction cone at each assumed contact. The figures give
half the total normal force in one economical solution, or the inward
thumb force alone for the cup. Add enough pressure for the [release](release.md).
The rear index finger lies on a round. A line from there to the pad is
inside both cones at friction 0.17, so an extra opposed squeeze can
increase pressure without disturbing the balance.

For a 0.65–1.2 mm contact band at friction 0.4, brush effort is 1.9–2.2 N
and tube effort 13.5–17 N. A lighter extraction scales the forces down.
A slick cap that releases easily could also let the tube move in a bag.
A real tube flattens under the fingers. These figures cannot establish
a comfortable grip on it. Especially with wet hands, check the tube first.

## How tight should the seats be?

| Assumed diameter | First cap seat | Revised cap seat |
| --- | ---: | ---: |
| 29.5 mm | 2.18 N | 0.99 N |
| 30 mm | 4.90 N | 1.82 N |
| 31 mm | 16.28 N | 3.48 N |
| 32 mm | Blocked at foot | 5.43 N before surrounding walls |

These are **total radial forces** at an assumed modulus of 26 MPa. At
friction 0.5 the 30 mm cap could take another 0.91 N to pull free in the
revised seat. The new fingers are longer, 1.7 mm thick and broader at
the foot. Their tips move out about 1 mm when loaded. Larger caps may
push those tips against the brush sleeve.

The [27 mm handle correction](../dental_travel_case/notes/README.md#clip-feedback--2026-10-14)
ruled out a simple 31.7 mm bore all the way up. A 27 mm handle would have
2.35 mm of play on either side. Four wide tabs around a smaller opening
predicted 7.42 N total at 30 mm. Six narrower, longer tabs and a 27.8 mm
throat bring that to 0.88 N. A 27 mm handle has 0.4 mm radial play at the
throat. The base has a shallow centring slope. A tight handle could lift
an otherwise empty cup. Brace it if needed.

[CalculiX study](seat.py) uses the curved radial sections, one fixed-root
finger, a rigid round cap or handle and unilateral frictionless contact.
It ignores the lip round, base compliance, cap hinges, ovality, large
deformation, material relaxation and the small tilt of the brush. Reducing
the target element size from 0.94 to 0.67 mm for the cap and 1.12 to 0.88 mm for the sleeve changed the 30 mm force estimates by less than 2%. Different
95A data sheets give [26 MPa](https://www.utwente.nl/en/rpl/Data%20sheets/Ultimaker%203/TPU%2095A.pdf#page=2)
and [67 MPa](https://um-support-files.ultimaker.com/materials/2.85mm/tds/TPU-95A/TDS-TPU95A-V2.01-250915.pdf#page=2).
At 67 MPa these linear estimates scale up 2.58 times. This is a reason
to test a small seat in the actual filament.

Run from the root with Node and CalculiX available.

```sh
node model/dental_cup/hands.mjs
./execute.py --isolated model/dental_cup/grip.py
./execute.py --isolated model/dental_cup/seat.py
```
