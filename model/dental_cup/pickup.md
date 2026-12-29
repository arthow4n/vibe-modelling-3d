# A reach is only the first check

[**Take the brush**](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#reach&at=1) · [**Take the tube**](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#reach&at=2) · [Kit](README.md)

![Liner with a raised cap seat and six flexible guides at the top of the brush sleeve](../../docs/images/dental/insert.webp)

The first brush grip cleared every surface. The two nearest finger pads
were about 16 mm apart **vertically**. The brush could turn in that grip.
Putting them opposite one another, within 1 mm vertically, drops the
estimated squeeze for a 1.35 N brush from about 25 N to 2 N at friction
0.4. The earlier tube grip also cleared, but the fingers pushed obliquely
across the taper. Reach down from above and hold the flats below the seal.

## Does the hand move with the part?

[Follow the press](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#open)
before looking at the lifts. At the 13 integer positions through release,
the thumb pad stays within 0.025 mm of the moving leaf. The two surfaces
move into the press together. Tracking the same triangle points across
one step gives at most 0.076 mm relative travel. Moving the thumb back
5 mm at step six still clears the leaf but [fails the contact test](../../tests/action.test.mjs).

The [same check](action.mjs) follows the cover from step 12 to 100 and
the brush and tube from 0 to 125 mm. All stay seated through approach.
The cover has a thumb opposite the ring finger. The brush and tube use
the thumb and index. Across those 89, 126 and 126 positions respectively
the maximum gaps are 0.239, 0.217 and 0.236 mm. The paired surface
points travel together to numerical precision. On the brush their
heights differ by 0.82 mm. Keep the 1 mm limit here to catch the
staggered grip. The tapered tube has a different load path.

These are checks of the [illustrated motion](../../docs/objects/dental-cup.mjs).
Assume up to 0.05 mm local closure for the press and 0.30 mm on each
lifting pad, both inside the wider band used for force estimates. The
cup is held in air for opening and the tube. Check the little finger
at the rear against the front thumb too, allowing up to 0.6 mm at the
rear. Only the brush pickup assumes a counter. The separate views
do not establish a continuous handover, reach from a common shoulder
setup or an easy lift. Both prototype and trial remain unprinted.

## Can those fingers carry it?

These are estimates with the hands in the review. The previous poses are
in [the first pickup study](https://github.com/arthow4n/vibe-modelling-3d/blob/c985a9b/docs/objects/dental-cup.mjs).
Use hypothetical weights and closed contacts within 0.9 mm of the rigid
skin. The actual contents, finger pressure, friction and compliance are unknown.

| Part and vertical load | Friction 0.20 | 0.40 | 0.55 |
| --- | ---: | ---: | ---: |
| Cup, 4.2 N | 9.80 N | 4.51 N | 3.13 N |
| Cup tilted 30°, less favourable direction | 9.86 N | 5.90 N | 4.86 N |
| Hood, 1.6 N | 5.03 N | 2.20 N | 1.58 N |
| Brush, 1.35 N | 4.65 N | 1.96 N | 1.37 N |
| Tube, 4 N high pull scenario | No balance | 16.41 N | 7.48 N |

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
At 1.8 N total pull, the 16.41 N estimate drops to about 7.4 N.
A tube that releases easily could also move in a bag.
A real tube flattens under the fingers. These figures cannot establish
a comfortable grip on it. Especially with wet hands, check the tube first.

## How tight should the seats be?

The [original cap grip](https://github.com/arthow4n/vibe-modelling-3d/blob/ff1bd17/model/dental_cup/pickup.md#how-tight-should-the-seats-be)
applied an estimated 1.82 N radially to a 30 mm cap. A 32 mm cap brought
that to 5.43 N. Moving the grip above the closure lets a larger cap pass.
The four fingers can open over the tube shoulder and relax again before
the lid reaches them.

| Tube shoulder | Cap diameter × height | Peak radial force | Tip spread per side | Last contact during lift |
| --- | --- | ---: | ---: | ---: |
| 35 mm | 30 × 21 | 0.17 N | 0.7 mm | 4 mm |
| 37 mm | 30 × 21 | 0.48 N | 1.9 mm | 6 mm |
| 40 mm | 30 × 21 or 32 × 21 | 0.98 N | 3.8 mm | 8.5 mm |
| 40 mm | 30 × 16 | 0.98 N | 3.8 mm | 13.5 mm |
| 40 mm | 30 × 24 | 0.84 N | 3.5 mm | 5.5 mm |
| 41 mm | 32 × 16 | 1.25 N | 4.4 mm | 14 mm |

Assume 26 MPa TPU and a 7 mm transition above the cap. Move in 0.5 mm
steps. Last contact means a total radial load above 0.01 N. At friction
0.5, 0.98 N gives roughly 0.49 N of drag on a parallel section.
On the taper, the fingers can also urge the tube upwards. Assume it
**can slide in a bag** and [limit its travel](packing.md).

The [27 mm handle correction](../dental_travel_case/notes/README.md#clip-feedback--2026-10-14)
ruled out a simple 31.7 mm bore all the way up. A 27 mm handle would have
2.35 mm of play on either side. Four wide tabs around a smaller opening
predicted 7.42 N total at 30 mm. Six narrower, longer tabs and a 27.8 mm
throat bring that to 0.88 N. A 27 mm handle has 0.4 mm radial play at the
throat. The base has a shallow centring slope. A tight handle could lift
an otherwise empty cup. Brace it if needed.

[CalculiX study](seat.py) uses the curved radial sections, one fixed-root
finger, a rigid round tube profile or handle and unilateral frictionless contact.
It ignores the lip round, base compliance, cap hinges, ovality, large
deformation, material relaxation and the small tilt of the brush. Reducing
the element size from 1.12 to 0.88 mm changed peak estimates for a
40 mm shoulder and 30 mm handle by less than 1%. Different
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
