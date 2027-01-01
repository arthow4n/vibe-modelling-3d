# Can an inward press open a flush rocker?

[Compare the press](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#bench) · [Products](sources.md#compare-the-load-paths-before-building-a-joint) · [Solver](../rocker.py) · [Independent check](../../../tests/test_pixel_pickup.py) · [Decision](../README.md)

**Yes at a favourable orientation. The same normal push cannot lift the block.** This alternative puts the pivot **across** the hoop, leaving a short pressable tail beyond it. The opposite edge rises like a flush lifting handle. It deserves a different bench test from hooking the inside of a loop.

Set the tail to 0.50 mm and the clearance to 0.60 mm. Turn the tail by 0°, 5°, 10° and 15° in [Other mechanisms](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#bench). Blue marks the initial aim. Amber marks the part of the rim that can open under an inward push. The other drawing looks along the pivot. Projected shapes overlap when the probe is off centre.

## What is driven

Hold the back fixed and the swivel at the test angle. Put a 13.5 mm ball over the top of the rim nearest USB. Drive **only the ball** directly towards the back without traction. Its aim stays fixed as the starting orientation changes. Find the first rotation that removes overlap. Stop if the tail meets the sheet, the normal loses its opening arm or the grip reaches vertical. At zero opening arm any finite opposing torque stops it earlier. There is no assumed catch, spring, hidden actuator or second finger.

This is a quasistatic upper bound on the **first** move, with a braced back, known centre and ideal bearing. Only the [separate direct hoop trials](mechanics.md#drive-only-the-probe) have free block and joint dynamics. No angle from the rocker calculation is fed to those trials.

| Tail from USB | Command | Actual input limit | Fold limit | Opposite rise | Cause or remaining lever |
| --- | ---: | ---: | ---: | ---: | --- |
| 0° | 0.10 mm | 0.100 mm | 11.54° | 5.82 mm | 0.490 mm arm |
| 0° | 0.40 mm | 0.400 mm | 52.72° | 23.15 mm | 0.311 mm arm |
| 0° | 0.80 mm | 0.514 mm | 90° | 29.10 mm | 0.02762 mm arm |
| 5° | 0.80 mm | 0.365 mm | 90° | 29.10 mm | 0.00609 mm arm |
| 10° | 0.80 mm | 0.090 mm | 33.12° | 15.90 mm | The contact line goes through the pivot. |
| 15° | 0.80 mm | 0 | 0° | 0 | The initial arm is −0.00431 mm. |
| 90° and 180° | 0.80 mm | 0 | 0° | 0 | Initial arms −14.3 and −29.1 mm. |

The 15° start is a boundary case. Just 0.005 mm of pivot displacement can change that sign. The quarter and half turns still close by large margins. At only 0.20 mm of clearance, the **aligned** tail meets the sheet at 23.58°. Even the 23.15 mm value in the table is a rise at one point. No useful opening diameter or finger passage follows.

- Of 72 orientations 5° apart, only five give a positive start. Two of those lose the arm before vertical. At 1° steps 29 of 360 give a positive start and just 11 reach the vertical geometric limit. The latter count changes to 13, 11 and 7 for 12, 15 and 18 mm balls respectively. These are geometric counts.
- With a uniform hoop, its centre must rise against gravity. At 90° the ideal normal force needed just for that is **5.08 N per gram** of hoop when aligned, **22.94 N per gram** at 5°. At the 12 N per-contact screen, that allows about 2.36 g and 0.52 g respectively, before bearing friction or pocket loads. No actual mass, breakaway torque or available finger force is asserted.

## Check the contact

Let R = 14.8 mm, tube radius 2.3 mm, b = tail, a = R − b, φ = tail angle from USB. Let S be the sum of ball and tube radii. Use local coordinates from the pivot with positive Y towards the tail, positive Z out of the phone. For inward travel d the ball centre has coordinates x = R sin φ, y = R cos φ − a, z = S − d. In this experiment **zero means tail at USB**. The dynamic hoop uses a different origin for its swivel.

At fold θ set w = a + y cos θ − z sin θ, h = y sin θ + z cos θ and ρ = hypot(x,w). Distance to the nearest centreline point on the moving circle is D = hypot(ρ − R,h). Contact requires D = S. The derivative of D with respect to θ, in mm per radian, is the opening arm **A = (Rw/ρ − a)h / D**. At first contact A = y. For a positive start h stays positive to vertical and w decreases, so the lever can be lost only once. Bracket the first separating root before that point and before b sin θ exceeds the clearance. If the requested press cannot fit, solve for the last admissible input.

At exact alignment, d must equal b sin θ + S − sqrt(S² − b²(1 − cos θ)²). An independent test minimises distance directly around the rotated 3D circle, computes the cross product of position and unit normal and checks the signed moment and upward projection. The static closing moment per gram is 0.00981 a sin θ cos φ N·mm. Divide by the remaining arm for the incremental normal force per gram. This keeps the mass sensitivity on this geometry.

## Why the same normal cannot take the weight

During positive drive let L = Rw/ρ − a ≥ 0. The horizontal projection of the nearest centreline point, measured from the folded centre, is (Rx/ρ, a + L cos θ). Its radius is at most R because (Rx/ρ)² + (a + L)² = R². The ball remains at radius R exactly on the USB side. The normal force it puts on the hoop points from the ball towards that centreline point. Its component towards USB is therefore **zero or negative** throughout this opening stroke. The reaction comes from the braced back and stop.

A different trajectory, a switch to an underside contact, another opposing surface, traction or a retained opening could change that conclusion. No such transfer has been demonstrated. A large rise alone does not justify a printable design. [Measure the first edge](bench.md#separate-a-press-from-an-under-edge-catch) on the working article before investing in a circumferential trigger.
