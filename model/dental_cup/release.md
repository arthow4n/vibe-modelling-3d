# Why the toothbrush case can jam if you pull before pressing

<a id="what-holds-the-hood"></a>

[**Try the side cut**](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#release) · [Watch the hands](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-cup.html#open) · [Back to the kit](README.md)

Two catches inside the cover (hood) hook under ledges on the cup.
Press the ridged button before lifting. Your thumb bends a broad strip. The
index finger supplies the opposing push. Both ledges (shoulders) retract together.
The inner wall keeps the brush away from the strip and limits its travel.
Let the hood settle onto the cup if it catches. No sideways swipe.

## What changes the effort?

At the illustrated contact, about 3 mm to one side and 3 mm below centre,
a **6 N press** moves the pad in about **1.35 mm**. The mechanism amplifies
this at the shoulders. The motion in the main view is prescribed. The
[close-up](../../docs/objects/dental-ui.mjs) compares calculated positions
at one cut 6 mm from the spring centre. One edge clears by 0.94 mm there.
Pulling up with just 2 N while pressing can leave 1.05 mm still hooked.

| Pressure location | Early pull | Thumb force for 0.75 mm spare | Pad travel |
| --- | ---: | ---: | ---: |
| Centre | 0 N | 5.2 N | 1.45 mm |
| As illustrated | 0 N | 6.0 N | 1.34 mm |
| As illustrated | 2 N | 10.0 N | 1.51 mm |
| As illustrated | 4 N | 14.0 N | 1.67 mm |
| 9 mm low, 5 mm off centre | 0 N | 8.2 N | 1.15 mm |
| 8 mm high, 6 mm off centre | 0 N | 3.9 N | 1.92 mm |

The 0.75 is **extra clearance** after retracting both 2.21 mm shoulders.
A [squeeze of the hood](lap.md) can consume 0.46 mm, guide movement
another 0.22. Warping could consume the rest. The guide behind the spring
still allows about 1.54 mm extra at the illustrated position in a free press.
Changing the assumed PETG stiffness from 1500 to 900 or 2100 MPa changes
unloaded effort by −40% or +40%. A soft spring with a simultaneous 4 N pull
and high friction can reach the back wall too soon.

- [Bending model](spring.py) uses 0.2 mm steps through the CAD cross sections,
  90% effective section stiffness and a rectangular torsion approximation.
  A tensile pull stiffens the beam. The loaded estimate assumes two symmetric
  bearing surfaces sliding against their draw-in with friction coefficient
  0.30. It extends resistance to the clearance target even after contact
  would end, so use it as a sensitivity. The polished, dry and wet values
  are unknown. See the [material assumptions](lap.md).
- [Mesh test](stroke.mjs) moves the rounded spring with those displacements.
  Five pressure locations, 11 press positions and 20 lift positions through
  25 mm clear the guide and catches with the hood seated at centre and at
  ±0.22 mm offsets in both axes. Lifting only 0.15 mm early causes contact
  in one high, off-centre trial. A combined 0.3 mm side shift, 0.5 mm inward
  movement and 0.15 mm early lift catches in all five. These are imposed
  offsets, including cases beyond rigid play. Root weld and between-sample
  motion are excluded.
- To close, align the hood with the cup and lower it straight. The guide
  enters first. The sloped nose should push the spring back. At one late
  ramp position it needs about 1.2 N inward, 0.8–1.6 N axial for friction
  0.2–0.6 before guide drag. Pressing the pad while seating also works
  geometrically. Check that the pad comes back and both sides sit level.

## A pull without the thumb

The [printed M1](../dental_travel_case/notes/m3.md#why-the-simpler-simulation-is-informative)
could bend away from its receiver under an eccentric load. The new spring
carries the pull **behind** most of its neutral axis. The bearing slopes
0.11 mm per mm toward the hood. A pull tends to seat the head against the
inside of that wall. At 4.1 N this model uses almost all 0.67 mm of space
there. Beyond contact the free beam no longer predicts motion.

Even a purely axial reaction at the outer edge leaves about 2.2 mm of
overlap under 16 N. Force it **inward** instead by 6% of the axial pull and
the free model leaves 1.13 mm at 1500 MPa, 0.69 mm at 900 MPa, before
wall motion or dimensional errors. A loaded bag pressing the button at the
same time is a different failure route.

The [broken matte PLA teeth](../dental_travel_case/notes/matte_rotary.md#user-feedback)
make layer direction important. The central 7.6 × 3.2 mm stem still loads
across layers. Mean tension at 16 N would be 0.66 MPa before bending,
stress concentrations or defects. A centred 11 N grip against a rigid
backstop gives about 0.65% peak nominal bending strain, 0.75% in the soft
case. Neither figure predicts a breaking load, fatigue or drop survival.

Run `./execute.py --isolated model/dental_cup/spring.py` from the repository
root. See [the grip and cap](pickup.md) for what the fingers must supply.
