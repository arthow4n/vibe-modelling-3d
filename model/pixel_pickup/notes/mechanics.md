# Did the probe open the ring and keep the load?

[Decision](../README.md) · [First contact](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#map) · [Complete traces](results.json) · [Surface test](fill.md) · [Repeat](repeat.md)

**A small opening moment, rotation and a lift are three different results.** In these calculations the 5° start gives an opening moment for an instant and then closes. The reversed 15° start opens past 47° without lifting. In the forward 15° start the block can leave the guides and fall. A single favourable 10° start cannot establish blind pickup.

| Flat start | Reversed hinge | After the guide ends |
| --- | --- | --- |
| [![Closing push](../../../docs/images/pickup/flat.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#flat) | [![The hoop opens but the stop carries the weight](../../../docs/images/pickup/reverse.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#reverse) | [![The probe loses the hoop](../../../docs/images/pickup/slip.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#slip) |

## Select a mechanism by what the first push can do

The [product comparisons](sources.md) motivated four cheap tests. Compare them [interactively](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#bench) or check the [section equations](../screens.py). These are favourable bounds. They omit the thickness of a real joint.

- **Direct circular hoop.** The opening arm of a normal force is signed. Check it at contact before doing any dynamics. The calculation below covers the whole flat swivel continuously.
- **[Rocker with a driven plunger](rocker.md).** A chord divides a circular centreline of radius R into a short tail b and long arm 2R − b. A downward press only opens on the tail side. At a fixed rim contact its fraction of all swivels is acos(1 − b/R) / π. The first mechanical stop occurs at sin θ = gap / b, capped at vertical. With an equal-arm rocker and even 0.60 mm of room the far underside reaches just 1.20 mm over the floor. With b = 0.50 and 0.20 mm room, it reaches 11.84 mm but stops at 23.6°. With 0.60 mm it can pass vertical, but only 8.3% of the rim drives it. A more elaborate circumferential trigger would have to prove a new force path.
- **Strap.** A taut span 2a over a round section of radius r resting on the sheet requires two straight tangents of length a each and an upper arc of length 4r atan(r/a). For a = 13 mm this adds 10.38, 12.93, 15.70 or 21.80 mm at 12, 13.5, 15 or 18 mm diameter. A 23 mm round gauge adds 33.32 mm. Treat these as ideal payouts. Real end radii, recovery and insertion force remain unknown. A longitudinal stroke on a one-way slider has a positive projection in just 35 of 72 turns. Even paired directions lose both exact quadratures. Auto-rotation would need a torque before the stroke.
- **Crossed links.** For a 26 mm diagonal, height h and horizontal projection x, shortening the base by ds raises the cap by (x/h) ds. Ideal input force per newton of opposing output is 25.98 at h = 1 mm and 1.04 at h = 18 mm. At zero height the lateral trigger has a singular start. A cap directly pressed inward cannot simultaneously be the output rising against that press. A stopped open linkage could carry tension, but first needs positive actuation from either side and room through the closed position. No phone weight was applied as an invented deployment resistance.

Once outside the guides, a flat friction-only contact parallel to the back would require at least 2.943 / 0.50 = 5.886 N of squeeze to oppose the comparison weight while vertical. Something must also balance that squeeze and the moment. The pocket cannot do this after exit. A hook underneath can instead support load normally. None of these alternatives supplies evidence for the others.

## First contact without a hand model

The [smooth calculation](../contact.py) uses a spherical tip and a circular tube. The body is stationary **only until first contact**. There is no driven rotation. A ray through the centre of the moving sphere intersects the tube enlarged by the sphere radius. Solve the torus quartic on each straight piece and take the earliest approaching root in the segment. The code checks the distance and approach sign. The [independent derivative check](../../../tests/test_pixel_pickup.py) holds the tip at that position, perturbs the joint both ways and differentiates the clearance.

Use +Y down towards the camera, −Y towards USB, +Z outward from the phone back. The folded hoop centre is Y = −37.8 mm. At zero swivel the hinge is at Y = −23, on the camera side of the hoop. It turns around the folded centre. Positive fold rotates around local −X. Let H be a point on the axis, Q the nearest tube centreline point, P the ball centre, n = (Q − P) / (r + t), t the tube radius and C = Q − tn the contact patch. The opening velocity per radian there is u = axis × (C − H). Its dot product with n is the **normal opening arm** in mm, or N·mm per newton.

When flat, the entire centreline lies on one side of the tangent hinge. In local coordinates Qy − Hy ≤ 0 and Qz = Hz. Replacing C with Q does not change the normal moment. The arm is therefore −(Qy − Hy) nz. The tip centre must remain at least r above the sheet, so nz ≤ (t + gap − r) / (r + t). Even the smallest radius 6 mm exceeds 2.3 + 0.6 mm. Thus **every flat normal contact closes or has zero leverage**, at any swivel and from either side, for this rigid section and floor. This statement does not cover compliant skin, a protruding end, a different cross-section, a rolling pad, an off-centre pivot or tangential force.

The next two columns add friction. For an incoming unit direction v, project v into the tangent plane and normalise it to get the sliding direction d. Add μ u·d to the normal arm. The best possible cone value instead adds μ times the length of the tangential part of u. It can demand traction in a direction the stroke cannot deliver. This upper bound cannot certify opening.

### Counts of positive opening arms

Each line has 12,960 first contacts at assumed μ = 0.50. Multiply 72 swivels at 5° intervals by five approach angles (0°, ±15°, ±24°), three lateral aims (0, ±3 mm), four radii (6, 6.75, 7.5, 9 mm) and three running gaps (0, 0.20, 0.60 mm). Travel begins on the USB side. The inside path dips into the hole and curls back. The outside path runs first at the near rim. The smooth screen omits the shank, housing and raised fill. A positive value must exceed 0.0000001 mm. A miss would earn no drive.

| Start | Path | Normal | Sliding | Best cone | Turns where sliding opens for all 180 variations |
| --- | --- | ---: | ---: | ---: | ---: |
| Flat | Inside | 0 | 2,998 | 3,466 | 0 |
| Flat | Outside | 0 | 2,146 | 4,094 | 0 |
| 5° | Inside | 0 | 7,358 | 10,510 | 0 |
| 5° | Outside | 113 | 7,432 | 9,220 | 21 |
| 10° | Inside | 178 | 9,152 | 12,960 | 0 |
| 10° | Outside | 4,096 | 6,180 | 9,790 | 0 |
| 15° | Inside | 3,272 | 8,669 | 12,450 | 0 |
| 15° | Outside | 5,940 | 5,657 | 10,048 | 0 |

All 103,680 encounters found a root. The 2.5° repeat gives 41 favourable turns out of 144 in the one nonzero last-column case. **No row works through the turn.** Counts describe the chosen test grid. They give no probabilities. The [angle view](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#map&tilt=10) shows only the centred 13.5 mm diameter ball and 0.20 mm gap. The outside path deserves a controlled bench comparison if the working product's outer lip is accessible. The analytical model gives no reason to choose it as a product.

## Drive only the probe

[Fixture definition](../rig.py) · [Forces and events](../motion.py) · [Run matrix](../study.py) · [Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#lever&at=0&play=use)

The article has six free body degrees of freedom plus passive swivel and fold. A 296 g rectangular block includes a 0.70 mm backing sheet over the 8.5 mm device depth. Add a 2 g ideal rotor and a 2 g ideal circular hoop. The 25 mm clear hoop has centreline radius 14.8 mm, tube radius 2.3 mm, hinge height 3.20 mm and a nominal 0.20 mm gap. An ideal bearing permits unbounded swivel and 0–130° fold. Both joints have 0.30 N·mm friction loss and 0.00002 N·m·s/rad damping. These are assumptions. No actual bearing, bearing cover, guard, permanent fastener, textile, deformable pad, spare digit or second hand supplies support.

An open cradle has a camera-end stop, rear plate and two narrow edge guides ending at Y = −58 mm. The initial screen clearance is 0.01 mm, side clearances 0.10 mm and upper lip clearance 0.15 mm. This stiff, close guide can brace the block during acquisition. Its side loads and exit impulses can also hinder it. Gravity is 9.81 m/s² along +Y. Count exit only after both the last block corner and a conservative envelope of the hoop clear the ends of the guides. Measure guide reactions throughout.

Only a 15 g gravity-compensated capsule carriage is controlled. Its stem goes 13 mm along the reach and 21 mm outward. The standard radius is 6.75 mm. A 1,400 N/m spring and 8 N·s/m damper track the following rounded command with a 10 N drive cap. Inertia and impacts can give larger local reactions. The carriage may lag, deviate or lose contact. The same command is used at every swivel and initial tilt. It is an intentionally favourable machine stroke aimed at a known centre. The thresholds for a real hand are unchanged.

| Time, s | Along approach from hoop centre, mm | Height above phone, mm | Withdrawal towards USB, mm |
| ---: | ---: | ---: | ---: |
| 0 | −34 | 29 | 0 |
| 0.20 | −8 | 26 | 0 |
| 0.30 | 0 | 23 | 0 |
| 0.44 | 0 | 7.55 | 0 |
| 0.59 | −4.8 | 7.50 | 0 |
| 0.80 | −16 | 12.95 | 0 |
| 2.10–2.70 | −16 | 12.95 | 200 |

Each piece uses cubic easing between rests. The low heights change with probe radius. One trial reverses the carriage after the hold. A 20 mm fall from the peak ends a failed draw. A 0.00001 N cutoff distinguishes numerical zero from a positive contact reading. It is **not** a sufficient supporting force. The first millimetre of block travel marks the start of the withdrawal accounting window. Contact events before it remain in the trace. Track lift of the block origin separately from centre-of-mass motion.

At each solver step, read the force on the article from each active contact frame. Separate probe on hoop, probe on block and all guide reactions. Sum each hoop contact's own moment about the current hinge. The plotted dot is a compression-weighted centre for display only. Multiplying one resultant by a convenient radius would give the wrong answer. Positive opening work accumulates only while the external moment and fold velocity both open the hoop. A passive swing after the probe leaves receives no credit.

### Can the instruments distinguish success from a miss?

| Control | Prediction | Result and scope |
| --- | --- | --- |
| [Press underneath](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#lever) | With a raised 35° hoop and friction set to zero, the ideal normal arm is 29.6 cos 35° = 24.247 mm. | 24.249 mm at first touch, +2.60° over the first 15 ms. This checks sign and scale. The hoop starts raised. |
| [Already hanging](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#hang) | Align the hanging load through the pivot in free space. Expect 2.943 N upward. | 2.94306 N mean over the last 0.4 s, zero guide and backing load, 0.00125 mm range of movement. This checks support only. |
| [Move the probe clear](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#miss) | Offset 35 mm. With no contact, the last pre-step position after a 0.5 s run should be ½g t(t − Δt) downward for this discrete integrator. | Zero probe force and 1,225.76 mm fall. No safety catch is simulated. The separate 18 mm high stroke in guides also misses. |
| [Reverse the hinge](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#reverse) | A test that awards a lift for merely opening must fail. | 47.53° and less than 0.001 mm rise. The stop takes the weight. |
| Contact loss | An unsupported interval cannot be filled in by interpolation. | At 90° the rim loses the probe before exit. At 0° swivel and 15° tilt it loses the probe **after** exit. A diagonal run later recontacts. The loss is still recorded. |

A [separate shear calibration](../../../tests/test_pixel_pickup.py) puts the same capsule on the top of one actual tube facet with 0.04 mm imposed solver overlap. Reverse the initial sliding velocity between ±0.15 m/s. At the first force evaluation the measured signed tangential to normal ratios are ±0.40000 and ±0.50000 respectively. Requesting zero friction leaves about 0.00001 in magnitude. The moment change equals the signed shear force times 2.28 mm, the local lever to the solver's contact midpoint. This checks traction bookkeeping on that patch. It cannot establish real surface friction or continuous sticking during pickup.

Across all 48 trials the largest difference between measured article momentum change and integrated external impulse was **0.00000748 N·s** or less. This checks bookkeeping within the simulation. It says nothing about the real friction law.

### Follow the load through exit

| Start and change | First moment from normal / total, N·mm | Change over 15 ms | Peak lift | Observed outcome in this fixture |
| --- | ---: | ---: | ---: | --- |
| [Flat](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#flat) | −7.003 / −3.946 | −0.020° | <0.001 mm | Closes against the soft stop. |
| [5°](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#slight) | −9.641 / +0.473 | −0.142° | <0.001 mm | Initial positive moment integrates to −0.00175 N·mm·s over 15 ms. |
| [10°](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#carry) | −2.287 / +0.578 | +0.332° | 211.24 mm | Friction helps. Exits at 1.582 s. The shank can also bear on the back. |
| [15°](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#slip) | +2.266 / +0.461 | +0.197° | 185.98 mm | Exits at 1.5852 s, first loses contact at 1.799 s, falls. |
| [15°, friction 0.50](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#catch) | +2.266 / +0.461 | +0.197° | 210.45 mm | Brief suspension with only friction changed from 0.40. |
| [15°, reversed](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#reverse) | −0.035 / +0.963 | +0.872° | <0.001 mm | Opens and pulls out. |
| [15°, quarter turn](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#across) | −1.216 / +1.329 | +1.254° | 127.56 mm | Swivel moves from 90° to over 197°. Contact breaks at 1.5236 s in the guides. |
| [15°, approach +15°](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#diagonal) | +1.955 / +0.464 | +0.225° | 210.63 mm | Hoop force drops out for 108 ms in total. Mirroring the approach gives the same loss. |

| 10° start, 1.750 s | 15° start, 1.799 s | Same 15° run, 1.981 s |
| --- | --- | --- |
| [![Ring supplies 2.93 N at this instant](../../../docs/images/pickup/carry.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#carry) | [![Ring contact lost](../../../docs/images/pickup/slip.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#slip) | [![The block falls away from the rising probe](../../../docs/images/pickup/drop.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#slip&at=344) |

In the middle picture the probe still projects across the opening. The hoop carries zero at the first loss. The very next solver step at 1.7992 s shows 3.11 N upward. At 1.850 s the hoop supplies 6.83 N upward. During this brief recovery the solver switches rapidly between load and no load. The final zero interval lasts 63.0 ms from 1.918 s through the end of the run. The block falls 20 mm from its peak. Follow **Clear**, **Lost**, **Force back**, **Last loss** and **End** to distinguish those events. When hoop force vanishes the leader points at the probe itself.

The base run has 74 zero intervals totalling 116.4 ms after the first millimetre of travel. Many last just one 0.20 ms step. Halving the time step gives 130 intervals totalling 115.8 ms and the last interruption lasts 62.5 ms. **The count and tiny pulses are numerical observations.** They cannot establish real repeated catches. The loss of the load persists. The 90° turn also shows brief reloads before a final 69.0 ms of separation inside the guides. The diagonal has four interruptions in its base run and can recover. Its outcome is sensitive to numerical settings.

### Is there an actual gap?

The red bands measure absence of **compressive force** on the hoop. A soft contact can stop carrying force while the two surfaces still overlap slightly. The [viewer](../../../docs/objects/pixel-pickup.mjs) also checks the geometry at each displayed sample. Minimise the distance from the finite probe centreline to each of the 32 finite hoop segments. Test the common perpendicular when it meets both segments and the four endpoint projections clamped to the opposite segment. Subtract the sum of the two radii. No force value or contact location enters the gap calculation.

Of the 2,921 displayed poses, all 1,471 with a compressive reading have touching or overlapping surfaces within 0.00001 mm. Seven unloaded poses still show overlap. In the 15° straight draw the gap is just 0.00168 mm at the first loss and 0.01124 mm at the final loss. Both are smaller than the polygon approximation error. By the end it is **16.79 mm**.

Try the [diagonal pull](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#diagonal&detail=1). Look along the blue shaft. Its rounded end crosses the middle of the opening before striking the opposite side.

| Lost · 1.6436 s | Gap · 1.6600 s | Downforce · 1.6836 s |
| --- | --- | --- |
| [![The load disappears near the top of the hoop](../../../docs/images/pickup/diagonal.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#diagonal&detail=1) | [![Clear space around the probe](../../../docs/images/pickup/gap.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#diagonal&at=171&detail=1) | [![The probe pushes down near the hinge](../../../docs/images/pickup/impact.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#diagonal&at=174&detail=1) |
| 0.034 mm solver overlap | 4.238 mm clear | 0.028 mm solver overlap |
| 0 N upward | 0 N upward | **−3.07 N** upward |

At the last sample the probe has reached the hoop again, but pushes down. Neither the backing nor the guides carry any load then. Keep a positive support reading, loss of force and physical separation distinct. The numerical overlaps give no allowance for printed parts.

### What carried the weight on the 10° withdrawal?

**The 10° trace is a useful near miss.** The first ring contact at 0.6164 s carries 0.738 N of compression. The normal alone gives a closing moment. Total opening impulse over 15 ms is +0.00421 N·mm·s. The probe does 0.423 mJ of positive opening work over the full trace. The maximum fold before exit is 19.53°. There is no evidence that a real middle finger can pass through that moving space.

From the first millimetre to complete exit, the 0.903 s means are +3.20089 N through the hoop, −0.00525 N through the back and −0.20878 N through the guides. Subtract 2.943 N gravity and the remaining +0.04386 N agrees with the change in upward momentum per second. Gravitational energy increases by 407.60 mJ. The large difference from opening work is expected. Most work raises the block.

After exit the guide reaction is zero, while direct probe contact on the back reaches **1.895 N** in resultant magnitude. In the last 0.4 s the hoop and backing average +2.926 and +0.011 N upward, the block moves through 3.32 mm and the hinge sweeps 27.65°. This is a moving, multi-contact suspension. It does not settle the static balance, allowed contact surfaces, real handoff to an edge grip or recovery after a disturbance.

### How fragile is it?

- Move the 10° aim 3 mm to either side. Both starts give a closing moment and lose hoop force after exit even though the block ends high. The 18 mm probe raises the block just 5.97 mm, loses hoop force and leaves it on the stop. The 15 mm probe ends high despite a closing first impulse. Final height alone would misclassify these starts.
- Increasing guide friction from 0.10 to 0.30 makes the 10° block fall after exit. The probe resultant reaches 13.37 N across multiple contacts. Peak single-patch force is 6.75 N. Identifying a numerical patch with a human contact would require more evidence.
- [Return](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-pickup.html#return) puts the load back on the stop and disengages the probe. A 12.82 N single contact exceeds the 12 N comparison limit. Peak solver overlap is 0.280 mm. The controlled return remains unresolved.
- Base settings are 0.20 ms, 32 capsule segments around the tube and 1.5 ms contact time. Repeat flat, 10°, both 15° frictions, reversed and diagonal with 0.10 ms, 64 segments or 0.9 ms contact time separately, then all three together. The original centreline chord error is at most 0.0713 mm. First-step force magnitudes vary, so report the integrated impulse too. All five settings leave flat and reversed lift below 0.001 mm. All five lose the forward 15° load at 0.40 and retain it briefly at 0.50. At 10° all five show temporary suspension.
- The +15° diagonal changes outcome. Two settings recontact and three fall. All five lose hoop force for a cumulative 108–212 ms, with 0.137–0.258 mm peak overlap. One stiff-contact run reaches 14.06 N on one patch. The reversed test also reaches 0.104–0.263 mm overlap. These are substantial numerical effects, never allowances for interpenetrating printed parts.

The bar-and-ball tests use favourable access, an ideal hinge and assumed resistance. The [bench protocol](bench.md) checks those assumptions on a working article. Neither the old rejected hand model nor a successful fixture pose can answer the outstanding human questions.
