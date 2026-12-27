# Which surface moves the key?

A flat contact can push sideways through friction. To keep a useful drive
when the surface is slippery, **give the finger a face to bear against**.
Place the landing on the stationary body. Carry the face back along both
sides of the switch so the guide resists an off-centre shove.

| Section under the same nudge | Closed | At stop | Back home |
| --- | ---: | ---: | ---: |
| Rounded 5 mm shoulder, 80° face | 308 | 259 | 704 |
| Upright face over a fixed landing | 704 | 704 | 704 |
| Upright, only 7 mm finger sweep | 584 | 386 | 704 |
| Upright, landing friction 0.80 | 640 | 635 | 704 |
| Upright, 0.18 N unloaded drag | 704 | 704 | 576 |

These are simulated cases on a fixed grid. The switches have measured
[resistance and contact states](README.md#the-trap-in-the-measured-stroke).
The 704 cases are **11 specimens × 64 corners**.
Use the counts to locate failure modes.

## What moved?

[drive.mjs](drive.mjs) advances only the pad. Press on the landing 12 mm
before the upright, sweep up to 11 mm, then back away and lift. Motion can
end at the 1.8 N horizontal effort ceiling. For each free slider interval
the net contact force must cover the measured downstroke resistance at
both ends. The spring must overcome the remaining contact and drag on
return. The electrical edges enter only after solving travel. Opening,
hitting the stop and coming home are separate events.

A circular pad of radius R presses into a section. At distance r from its
centre use line pressure `k max(0, R − r)`. Set k from the specified flat
indentation under 1 N. Solve the centre height so the upward forces sum to
the press. Integrate pressure **along each contacted face** and use the local
normal. This includes moments, finite patch size and the share of the press
lost to an adjacent stationary rim. The pad surface follows the contacted
section. The free circle is the reference for compression. Just touching
gives zero pressure.

This is a compliant foundation approximation. The [finger skin model by
Willemet](https://github.com/lwillemet/Finger-skin-model/tree/55ffc78fc53c3bd975e2b0a3f3a5ad88c69e3deb)
gives an 8 mm scale and a more complete membrane model. The pressure law,
deflections and load cases here are design assumptions. Large compressions,
rolling and tissue redistribution change the shape of the patch. The
independent force bound below avoids depending on its exact shape.

## Why make the guide longer?

With the upright, a 6 mm span appears adequate on all 352 centred strokes.
At 5 mm off centre only 217 of 352 reach the stop in the separate continuous
force calculation. A short bearing has to squeeze harder to balance the
same turning moment. Use **16 mm** between bearing stations.

For horizontal thrust H, bearing height error b and lateral error e, two
opposed reactions at spacing L each carry `H b / L` in pitch and `H e / L`
in yaw. Charge sliding friction on the sum of those magnitudes. For the
shoulder also resolve the vertical force and pitch from the loaded profile.
This uses orthogonal guide faces. The base is fixed. The upright contact
is axial and the landing takes the downward load.

- Allow |b| ≤ 3 mm about a 7 mm stem axis and |e| ≤ 5 mm.
- After landing friction, at least `H = 1.8 − 0.45 × 1.2 = 1.26 N` is available.
- With guide friction 0.25, the stem gets at least
  `H × (1 − 2 × 0.25 × (3 + 5) / L) − 0.08`.
  Requiring 0.80 N gives L ≥ 13.27 mm. At 16 mm the bound is 0.865 N.

The upright is exposed from 0.4 to 16 mm above the landing. The two
limiting bearing heights in the computed cases were about 5.7 and 9.2 mm.
A 10 mm strip centred 5 mm off axis needs at least 20 mm of face width.
Keep the guide and the pad away from the top blend and side edges.

## Repeat and challenge it

Run `node check.mjs` in this directory. The [checks](check.mjs) use both
ends of each assumed range, crossing radius 8/10 mm, flat indentation
1/2 mm at 1 N, downward press 0.8/1.2 N, lateral offset 0/5 mm, initial
compression 0.1/0.5 mm and slider stop 2.3/2.5 mm. Other settings are the
force bound above unless a row varies one of them. The 5 mm shoulder uses
a 0.8 mm blend and a guide centre 2 mm below and 2 mm before the rise.
Moving surfaces get zero credit for helpful traction. The stationary
landing charges sliding friction. For a friction-driven flat, even ideal
transfer is limited to µ times the downward force before guide losses.

The base grid uses 0.025 mm steps. The upright remains at 704 complete
cycles at 0.05 and 0.0125 mm. The short guide is close to the force ceiling.
Off centre the stepped results are 186, 201 and 207 full strokes as step
size halves. The independent calculation uses 128 and 512 midpoint strips
and solves directly for the gap at the force ceiling. It checks the hand
can reach that gap even at the stop, then compares the whole resistance
trace with the available load. Both resolutions give 217. Treat the
stepped count near a force limit as conservative.

The test also checks known normal directions, zero force at touch, the
loaded footprint, a rim stealing pressure, the work supplied for each
stroke, and loss of return under added drag. A slow sweep omits impact
and the inertia that could carry a detent past a force peak.
