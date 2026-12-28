# Lid stops and tipping in the two-thumb sunglasses case

<a id="where-the-lid-comes-to-rest"></a>

[See the hands](handling.md) · [Fold the test piece](print.md) · [Return to the case](alternate.md)

**Open gently and let the stops take the lid.** Overthrow matters. With
no glasses, the new box has about **6 mm** of support behind its centre
of mass when the lid is vertical. By about 105° it would tip backwards
on a level table. Both figures use rigid geometry and uniform density.
The panel touches down to about 39.5 mm behind centre. The two liners
move the tipping angle by less than a degree.

## Why these two projections?

<img src="back.webp" width="510" alt="The pair of small springs project just beyond the two bearings. The tips reach up to meet the lid rim.">

The rim must pass the springs once after printing. After that it bears
on their rounded ends. The lower tips in the first version could let
the lid pass with soft material and loose pivots. Move each contact
0.25 mm out and 0.18 mm up. Lengthen the bending section from about 22
to 24 mm to reduce strain. Round off the inside corner that touched ahead
of the intended crest in the early part of the opening.

| Assumptions · MPa / friction / effective play | Guided opening balance | First fold · normal per stop | First fold · largest sideways bend |
| --- | ---: | ---: | ---: |
| 1500 / 0.25 / 0.25 mm | 90.5° | 13 N | 2.26 mm |
| 2100 / 0.45 / 0.05 mm | 86° | 18 N | 3.48 mm |
| 900 / 0.15 / 0.40 mm | 96° | 7 N | 1.81 mm |
| 900 / 0.05 / 0.25 mm | 94° | 10 N | 2.00 mm |

[Estimate](rear.py) the first balance between a 1.43 N lined lid and two
equal contacts while opening slowly. During the first fold from flat,
an added 0.5 N at the front in the middle scenario can load each stop
by 13 N because of the short lever. That bend corresponds to roughly
1.4% nominal outer fibre strain for a cantilever. The tight case gives
about 2.1%. Layer strength and local strain at the roots are unknown.
This is the most important reason to try the first fold separately.

- The calculation solves for tangency of the rim, spring side and
  round tip as the lid turns. The spring and wall compliances come from
  static [rear sections](handling.md#where-does-the-lid-go). At 1500 MPa,
  relative lateral flexibility is 0.344 mm/N at the stop and 0.024 mm/N at
  the lid rim. Include pivot translation under load and approximate
  shortening as the leaf bends.
- These are sensitivity cases. Assume sliding in the direction of travel.
  Bearing friction, sticking, unequal loading, twist, dynamics and creep
  could change the result. The overlap in the [rigid sweep](check.py)
  marks when something must bend. The fitted pose shown at 87° takes up
  0.24 mm of pivot clearance without bending.

## In the bag

Keep the 3 mm walls and panels. Reduce the heavy rounding at the bed edge.
The deepest bevel left as little as about 1.8 mm across the wall-to-floor
join in side section. The revised one leaves about 2.5 mm.

For a **50 N** squeeze between centred 24 mm square patches, one panel
moves in about 0.86 mm on E and 0.87 mm here. The thinner corner gave
0.90 mm. Spread that load over a 70 mm square and the revised panel moves
about 0.4 mm. In a softer 900 MPa print, two opposed 24 mm patches
would together consume about 2.9 mm of clearance. The real frame's
overhead space is unknown.

This compares the underlying shells, omitting grips, pivots, lining and
frame. Static C3D10 quarter models, symmetric at the centre planes, seam
restrained vertically, equal load shares on the outer patch nodes. Isotropic
1500 MPa, Poisson ratio 0.36. Nominal element sizes 2.64 and 1.9 mm
changed the new panel's central reading under local load by less than
0.01 mm with straight element edges. Neither E nor this version has a
known safe bag load. Keep hard edges and concentrated loads off the case.
