# Does the whole brush stay on?

A 34° uphill exit gives gravity a reason to seat the brush. The peaked cross section defines which side faces up and keeps the bend in the plane of the back. The root is straight for 24.2 mm. The cut in the hip follows the coat, so the first lip appears after 18.51 mm and the last after 25.11 mm. Past the straight part, the stem narrows into one continuous spring.

![Full brush seated in the sloping root](../../../docs/images/sprig/seated.webp)

**The nominal rigid stem has a gravity barrier. Real retention remains unresolved.** A wider channel, a bent stem, creep or a hand pulling along the slope can change the result. There is no snap or lock. Hold the body and lift the brush separately. Never carry the figure by its tail.

## Full weight and balance

[Reopen the measured beds](evidence.json) and use only model extrusion in [the balance calculation](../loadcase.py). The removed supports, brim and startup extrusion do not sit on the figure. The PETG body contributes 23.834 g. The entire upright TPU brush contributes 11.013 g. Its centre in assembled coordinates is (36.85, −4.77, 61.69) mm. The moment about the side-view base of the socket is 2.90 N mm. Gravity contributes 0.0604 N along the guide towards the stop.

The stance test projects the combined centre onto the convex hull of model paths in the first PETG layer. It assumes a rigid, level table and flat, attached feet. The 0.8 mm sole follows the animal's outline. There is no pedestal.

| Condition | Distance inside the hull |
| --- | ---: |
| Body alone | 14.27 mm |
| Seated, both parts | 9.59 mm |
| Folded in | 10.20 mm |
| Opened out | 8.65 mm |
| Worst of all 18 bend samples with 25% more tail mass at the same centre | 6.99 mm |

A frictionless contact balance allows the tapered end and two rings of wall reactions at 0.85 and 17.50 mm. The solver found a possible equilibrium at all sampled bends, assuming play has been taken up. With only the end stop it returned impossible. With only the walls it returned unresolved. Ideal side normals are transverse to the guide, so the latter model lacks an opposing axial force. These checks do not determine which contacts really close, pressure on an edge or local deformation.

## How much can the stem rock?

[The second calculation](../retention.py) allows lateral shift, tilt and roll instead of assuming closed contacts. The [result](retention.json) uses the reopened STEP geometry. A continuous 0.08 mm shell with a floor, extending 18.0 mm along the socket, is contained in the body. The corresponding straight key from 0.85 to 24.2 mm is present. A clearance volume inset 0.001 mm from the socket walls is empty. The three Boolean residuals contain no solid.

Consider the first 6 mm of outward travel from the ideal seated pose. Until the first possible rotation of 7° in any direction, the cross sections 0.937 and 11.070 mm from the end stay between the floor and that 18 mm limit. For each vertex, impose all ten wall inequalities at both sections. Use the actual key, allowing 0.25 mm normal clearance at every wall.

To see the relaxation, write coordinates as axial distance u, lateral position y and height n normal to the guide. Let d be the rotated unit guide direction, and r the axial component of the rotation axis times the sine of the turn. The transverse displacement is bounded by

```text
dy = offset_y + u d_y − r n + error_y
dn = offset_n + u d_n + r y + error_n
norm(error) ≤ (1 − cos 7°) hypot(y, n)
```

This follows from the axis-angle rotation formula applied to the transverse vector. Ten linear optimisations bound both signs of the five unknowns. The norm of the component bounds for (d_y, d_n, r) is 0.10675. At a 7° rotation that norm must reach at least sin 7° = 0.12187. Thus that first rotation cannot occur on a continuous path out to 6 mm under these rigid assumptions.

For the rise calculation let s and c be the sine and cosine of the guide slope. At the full brush centre (u, y, n), minimise

```text
6 s + c offset_n − s y d_y + (c u − s n) d_n + c y r
− (1 − cos 7°) [s |u| + (s + c) hypot(y, n)]
```

The last term allows the axial direction to shorten and bounds the symmetric and transverse remainders of the rotation matrix. The result is a rise of at least **1.47 mm**, or 0.159 mJ at the estimated full weight. Even holding each prescribed bend fixed in turn, the lowest bound is 1.16 mm. A level exit loses the positive bound. At 0.35 mm clearance the component bound rises to 0.14216, so that angle proof fails. Neither negative control demonstrates the behaviour of a printed joint. The analysis excludes elastic energy exchange, a bent key, wear, a sloping table, a push and dynamic loads.

## Why the waist got smaller

The first four broad stations are in [the comparison record](alternatives.json). The kept sections are in [the new brush](../brush.py). Both were sliced with the same TPU process. [Bending calculations](../bending.py) split the actual model extrusion into short lengths, place each at mid-layer and integrate the deposited second moment in fourteen 1 mm slices, starting 26 mm from the root. The flexible length ends at 40 mm. The distal brush rides on the last section. The estimate assumes fully bonded material, small strain, a fixed base, plane sections and moment arms in the initial pose. Effects outside that length, infill slip, print anisotropy, hysteresis and time-dependent sag remain unknown.

| Estimated force on the wide part | 8 MPa | 25 MPa | 62.6 MPa |
| --- | ---: | ---: | ---: |
| Broad waist, fold 7° | 0.70 N | 2.17 N | 5.42 N |
| Narrow waist, fold 7° | 0.29 N | 0.89 N | 2.23 N |
| Broad waist, open 9° | 1.43 N | 4.50 N | 11.28 N |
| Narrow waist, open 9° | 0.60 N | 1.90 N | 4.76 N |

The first two moduli are sensitivity cases. The last comes from [UltiMaker TPU 95A, flexural modulus, page 2](https://um-support-files.ultimaker.com/materials/2.85mm/tds/TPU-95A/TDS-TPU95A-V2.01-250915.pdf#page=2). It is a different product and specimen. None is a measurement of this owner’s printed material. Across these cases, gravity alone bends the 14 mm waist by an estimated 0.009° to 0.068° outwards. The calculation excludes the rest of the tail's flexibility and long-term sag.

The centroid of each deposited section shifts as the waist tapers, by up to 1.43 mm from the straight animation axis. Using that straight line for strain gave 5.4% folding and 6.9% opening. Recalculating relative to the neutral axis of each section gives **4.4% and 5.7%** at the most stretched sampled strand centres. The broader waist gives 6.4% and 8.5%. These are bending estimates for the prescribed curvature. They omit the strand radius and local concentrations at layer seams. Even the smaller numbers warrant caution with a linear model. The narrower waist reduces the force estimate without establishing fatigue life or spring return.

The assumed resultant acts through (46, −4, 77) mm. Fold along negative X. To open, push out and down in the direction (0.45, 0, −0.893). Both directions push into the guide. The table reaction needed without a restraining hand falls **outside** the hull even for the softest case, by 30 mm folding and 35 mm opening. Sliding may begin earlier. The second hand is essential in the proposed use.

## Travel and release

- One tracked tip vertex moves from X = 20.81 to 44.85 mm. The guide interpolates between poses. The hand is meant to guide the return. No free rebound or elastic timing is inferred.
- [Nine samples per direction](../clear.py) check signed distances from tail vertices, edge midpoints and face centres to the reopened body mesh. The free waist stays at least 1.15 mm away and the broad portion stays 4.86 mm away at the inward limit. Adding 1.72° pitch about a point 10 mm up the root reduces that last figure to 3.24 mm. This separate sensitivity uses 0.50 mm total play over 16.65 mm. It omits simultaneous lateral displacement and elastic contact.
- [The assembly](../assembly_guide.py) begins with two loose parts and samples 36 mm of straight insertion in 18 intervals. The reverse translation removes the tail. All 19 nominal solids checks have zero common volume. Upside down the key overlaps by 415.8 mm³. Moving sideways 0.55 mm gives 65.4 mm³ and advancing 0.50 mm past the floor gives 49.1 mm³.
- [The browser geometry check](../review/geometry.mjs) compares the tip and each assembly translation, all five joins in playback, mesh crossings against the body and the brush against itself. The 36 checks include the shared upright pose twice. Apparent contacts at the common end plane fall within 0.0001 mm of it after rounding. A deliberate 0.55 mm lateral error produces 100 crossings deeper than 1 mm along the guide.

These checks leave movement between samples and the [actual deposited fit](print.md#what-fits-inside-the-hip) open. [Hand placement](handling.md) is a separate unresolved question.
