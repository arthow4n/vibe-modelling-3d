# Glide R2 · What keeps the pin in?

**Archive · Steel pivot untested.** [Review decision](../README.md#glide-r3).
Skip this build. The instructions below document the proposal.

[Print and assemble](../README.md#glide-r2) ·
[Try to move the pin out](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#walk) ·
[Inspect a section during lift](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#lift&at=17&detail=1) ·
[Dummy test](../README.md#test-r2-over-padding) · [Q2C paths](#q2c-paths)

The owner found the filament axle unstable and the printed assembly loose.
[The report](../README.md#glide-print-feedback--2026-12-30) contains no
fracture, measured load, confirmed revision or print settings. It cannot
tell us which interface moved. R2 addresses two things we can check
independently, **bending of the axle** and **loss of a bearing if the
pin slides out**. Case retention remains open.

![Above, the original orange pin slides out to the right. Below, the R2 pin stops inside the swivel. Both carriers are out of the case at the same scale.](../../../docs/images/three/r2-walk.webp)

R1 has two open cheeks. Without its housing, a 5 mm axial move of the
42 mm filament clears all parts and leaves one cheek empty. The housing
may restrict that movement when assembled. This is a geometric control,
not a reconstruction of what happened in the print. In R2 the steel pin
runs in two closed-ended slots. It can turn with the hoop or slip in the
bore. The separate right stop stays fixed to the swivel while the pin
travels. The back shield provides a second barrier to losing the keeper
when the module is backed.

## Why this joint

A slim ring can fold on a separate metal pivot while the base swivels.
[Spigen](https://www.spigen.com/products/style-ring-360) describes a flat D-shaped grip in zinc alloy and
stainless steel and lists 0.12 inch overall depth. [ESR](https://www.esrtech.com/products/esr-halolock-ring-stand-black) describes
a folding zinc-alloy ring and claims 5,000 uses for its precision hinges.
Neither product page establishes the axle dimensions, load or test
protocol for Glide. A [published phone case mechanism](https://patents.google.com/patent/CN209283295U/en)
explicitly pivots ring 2 on rivet 6, independently of connector 5 turning.
[SPIROL's hinge guidance](https://www.spirol.com/assets/files/cldp-wp-how-to-design-the-optimum-hinge-us.pdf) explains why closing the gap
between members and allowing movement at the rotating member matter.
Its press-fit pin details do not transfer to a pin that must travel in
both cheeks.

| Candidate | What happens in Glide |
| --- | --- |
| Thicker filament or printed pin | Matching the proposed steel shaft's bending stiffness at 1.7 GPa would need about 6.5 mm diameter. The heel radius is 2.04 mm. Separate printed stub pivots could shorten the span but need two travelling retainers or flexible open cheeks, with a seam at each loaded root. |
| Bare 2 mm dowel or glue | The open right insertion path is also an exit. Glue in the cheeks blocks the required slide. Glue in the hoop would make retention depend on a tiny bond to polished stock. |
| Rivet, through screw or E-clips | End heads must fit **inside** a 44.08 mm moving mouth, follow the slot and leave the carrier free to rotate. Peening a steel rivet in the assembled plastic risks crushing it. Threads in the bearing add wear. A [metric E-clip example](https://springfasteners.co.uk/wp-content/uploads/2019/10/E-Clips-Metric-and-Imperial-Information-Specifications.pdf) uses a 1.50 mm groove and 0.40 mm clip on a 2 mm shaft. That needs machined ends and access for two moving clips. |
| **Plain shaft, blind pocket, keyed end** | Keeps full diameter through both bearings. One stock item. No preload, glue or threads. The cost is a printed key with two small permanent heads, a controlled forming operation and an extra check of the right cheek. |

Use solid, straight **304 stainless** sized to 2 × 40 mm. Examples of the
stock form include [2 mm 304 rod](https://www.goodfellow.com/eu/aisi-304-stainless-steel-rod-group) and [2 × 300 mm lengths](https://www.harfington.com/en-de/products/p-1049597)
that can be cut and finished. [This ISO 2338A listing](https://www.accu.co.uk/dowel-pins/394869-HDP-2-40-V1-A1) illustrates
a 2 × 40 mm m6 dowel with a 0.35 mm end chamfer. It is a discontinued
A1 listing, useful for dimensions only. Verify the actual grade, finished
length, diameter and ends. A nominal size alone does not ensure the
tolerances below or the material properties used for comparison.

[Branson's thermal staking guide](https://www.branson.emerson.com/is/content/emerson/en/corporate/branson/documents/thermal-staking-design-guide-pgs.pdf) describes forming a projecting
thermoplastic post through a mating hole. Here the two posts keep the
key from falling back out while unmounted. Its shoulders transmit the
pin's sideways thrust to the carrier. The main pull on the ring goes to
the slot roofs. Forming a small printed PETG post with a flat tool needs
a physical trial. No vendor rating transfers to this part.

**Other designs.** Bow has the same unheaded 42 × 1.75 mm filament in a
fixed hinge. Span uses a 47 × 1.75 mm filament with formed ends. Its heads
address drift differently, but the shaft is still compliant and the heads
and sliding feet add their own release paths. No failure was reported for
either. Keep both unloaded. Their [original designs](design.md) remain for
comparison.

## Force and material assumptions

The [Pixel 11 Pro XL specification](https://store.google.com/gb/product/pixel_11_pro_specs?hl=en-GB) gives 226 g. The full R2
solids contain 46.082 cm³ of plastics and 0.1257 cm³ of pin. Allowing
1.30 and 8.0 g/cm³ respectively gives **286.9 g** including the phone.
Those are mass allowances, not measured densities of the print. A 300 g
total dummy weighs 2.94 N at 9.81 m/s². Reweigh if changing anything.
The estimates below put **all** that load on the hoop. The normal hand
also supports the edges.

- **3 N** represents steady weight. **9 N** is a design check for a
  brisk, aligned pull of about three times the weight. **12 N** tests
  sensitivity. These multipliers are choices, not recorded accelerations.
  A short fall onto a caught finger can be far worse. Even a 50 mm fall
  stopped in 5 mm averages about 32 N along the stopping direction by
  energy balance. No drop protection, tether or allowable working load
  follows from these checks.
- Use diameter 1.99 mm, [193 GPa for 304](https://www.ssina.com/education/technical-resources/composition-properties/) and compare with
  [205 MPa room-temperature 0.2% proof strength for a 304/304L bar product](https://www.alleima.com/en/technical-center/material-datasheets/bar-and-hollow-bar/bar/sanmac-304304l/).
  The latter is a comparator. Small rod or unspecified dowel stock needs
  its own evidence. The ratio below covers only elastic shaft bending.
- [Prusament PETG's data sheet](https://storage.googleapis.com/prusa3d-content-prod-14e8-wordpress-forum-prod/2024/10/e525c593-prusament-petg-technical-data-sheet.pdf) gives 1.7 GPa horizontal printed
  modulus, 47 ± 2 MPa horizontal tensile yield, 18 ± 3 MPa interlayer
  adhesion by its own method and 52 ± 1 MPa filament tensile yield. These
  are different tests. Borrowing 1.7 GPa for an illustrative old pin does
  not establish its modulus. None is a certified allowable for this Q2C,
  print direction, shear, heat-formed head or repeated loading.

## From the finger to the frame

Take X along the pin, +Y towards the camera and +Z out from the rear
glass. Dimensions below are local to the swivel in mm. In a straight
pull the crown loads two arms, then the continuous bored heel, steel
shaft, cheek roofs, flange and frame shoulder. The frame and backing
must stay secured. The [calculation](../steel_load.py) cuts the solids
and compares several reaction locations because clearance, flex and the
continuous bore make the real pressure distribution unknown.

### Shaft bending and shear

Use a simply supported circular shaft of span `L` with half the total
load `F` applied a distance `a` inside each support. Then `I = πd⁴/64`,
`M = Fa/2`, `σ = 32M/(πd³)` and centre deflection
`δ = Fa(3L² − 4a²)/(48EI)`. The middle point-load case sets `a = L/2`.
The entire load on one arm instead gives `M = Fa(L − a)/L`.
Average shear on two planes is `F/(2A)` where `A = πd²/4`.

| Assumed contact | 3 N stress / deflection | 9 N stress / deflection | 12 N stress / deflection |
| --- | ---: | ---: | ---: |
| Arms at ±14.75, supports at ±18.50 | 7.3 MPa / 0.006 mm | 21.8 MPa / 0.019 mm | 29.1 MPa / 0.026 mm |
| Arms at ±12.60, supports at ±20 | 14.3 / 0.014 | 43.0 / 0.043 | 57.4 / 0.057 |
| Entire pull at centre of 40 mm span | 38.8 / 0.027 | 116.3 / 0.081 | 155.1 / 0.108 |
| One arm at 12.60, 40 mm span | 23.4 MPa | 70.2 MPa | 93.5 MPa |

The 40 mm span bounds separation by the shaft length. At 9 N the central
case has a conditional proof ratio of **1.76**, falling to **1.32** at
12 N. The equal-arm estimate at 9 N is **9.4**. Average double shear at
9 N is 1.45 MPa, or 2.89 MPa on one plane. Even the simple circular-section
peak of 4/3 times the latter is about 3.86 MPa. Bending is the more
demanding shaft check.

On the same first span and 3 N, the 1.75 mm PETG comparison gives
10.7 MPa and 1.21 mm linear deflection. The steel shaft has about
**190 times the bending stiffness** in that comparison. Real contact
would shift long before a flexible pin could bend freely that far inside
the hoop. This is a stiffness comparison, not a measured displacement or
a prediction that the original pin broke.

### The print can govern

These are separate **9 N** screens. Nominal stresses omit local
concentrations, layer defects, slack take-up and material creep. Section
moduli come from centroidal CAD area moments divided by the greater
distance to the outer fibre.

| Location | Simplification and result |
| --- | --- |
| Hoop | A centred crown load on a 29.5 mm span with section modulus 7.342 mm³ gives **9.04 MPa** in plane. Each 9.477 mm² arm averages **0.47 MPa** in tension. A single 4.30 × 0.51 mm thin ligament per heel would average **2.05 MPa** each with equal load. Local peeling at the pointed bore can be worse. |
| Right cheek | Treat the 6.01 mm roof across the ends of the slot as a simply supported strip. The cropped section at the middle is 2.69 mm wide and 1.855 mm deep, modulus 1.494 mm³. One half-load gives **4.53 MPa**, the full load **9.05 MPa**. The full reaction through only 1 mm of projected bearing length gives **4.52 MPa** average pressure. |
| Flange | A local 6.01 mm strip, 1.40 mm thick, spans 3.54 mm from the assumed reaction to the frame mouth. Cantilever bending `6Fa/(bh²)` gives **8.11 MPa** for half the load or **16.23 MPa** for all of it. The annulus can spread the reaction. Flexible case opening, clips and pull-through are outside this model. |
| Pull along X | The hoop can shift 0.25 mm each way before side contact with a cheek. A 9 N side force at 28.1 mm could add a **7.37 N** opposing reaction couple across 34.3 mm. Combined with a 4.5 N normal reaction this can exceed the one-cheek screen. Avoid side levering. |
| Blocked fold | At 28.1 mm the pivot moment would be **253 N mm**. With the whole load on one jammed arm, section modulus 4.663 mm³ at Y = −8 and a 22.5 mm lever give **43.4 MPa**, already close to the horizontal coupon result before a notch or weak layer. **Release a jam. Do not pull harder.** |

The flat hoop puts the long arms and bow in the layer plane. A tilted
pull can peel the barrel skin. The carrier is flange down, so normal
pulls load the roof supports across layer bonds. The keeper stands on
its broad foot with vertical posts. Pulling on a post or overheating its
root can separate layers. A material ratio for the shaft cannot be
applied to the joint as a whole.

### Axial retention

Axial pin walking is distinct from a normal pull. The cheek faces carry
direct sideways hoop contact. As a sensitivity case put **4.5 N**
(half the screening pull) along the pin from drag or skew. This is an
assumption, not a friction limit. Double the following linear estimates
for 9 N axial.

- The blind wall has at least **1.020 mm** along X over the slot by
  `√(21.8² − 3.605²) − 20.48`. Full end pressure is 1.45 MPa, or 2.89 MPa
  on half the face. Cylindrical plug shear `F/(πdt)` averages 0.71 MPa.
  Burrs, point contact and splitting invalidate that simple distribution.
- A 12.8 mm span between the keeper's ears with a central axial push and
  the least of seven sampled section moduli, 1.215 mm³, gives
  **11.86 MPa** nominal bending. The two ears seat against the socket
  walls and the bottom flange provides a hard stop. One 1.4 mm post
  taking the full 4.5 N directly would average **2.92 MPa** over its
  solid section or **3.68 MPa** over 1.22 mm² of nominal adjacent path
  overlap. Neither is a prediction of printed strength.
- For a separate 4.5 N extraction attempt perpendicular to the key, the
  two nominal head seats intersect **3.093 mm²** of solid, averaging
  1.45 MPa if both engage. One-sided prying or malformed heads can lose
  that support. The backing plane is 0.15 mm behind the key with a
  seated flange. The heads are necessary for the unbacked module.

**Check spread as well as depth.** The inward half of each post hole
is squared to support the socket roof during printing. Its two corners
are 1.245 mm from the centre. A centred 1.17 mm radius head leaves
0.011 mm² exposed per hole there and overlaps the seat by 0.29 mm along
the centre lines. Centre both posts before lining up the tool. A 0.18 mm
post offset could exceed its 0.125 mm radial clearance.

The [calculation](../steel_load.py) intersects the actual two pocket
floors with ideal flat discs at constant post volume. A 0.75 mm head
still fits below the face but loses two thirds of the contact area.
Only the first row is the target. Heat, porosity or off-centre flow
can leave less contact.

![A 2.34 mm head bears on both sides. A taller 2.00 mm head also sits below the face, but has much less contact. Gold marks the contact area.](r2_heads.svg)

| Head height | Diameter | Below face | Both seats | Mean at 4.5 N |
| ---: | ---: | ---: | ---: | ---: |
| 0.55 mm | 2.34 mm | 0.23 mm | 3.093 mm² | 1.45 MPa |
| 0.65 mm | 2.15 mm | 0.13 mm | 1.867 mm² | 2.41 MPa |
| 0.75 mm | 2.00 mm | 0.03 mm | 1.036 mm² | 4.34 MPa |

Wear could oval the slot, abrade the heel, relax a head or fret a pin.
A [review of fatigue in printed polymers](https://www.sciencedirect.com/science/article/pii/S0142112320305399) describes how
process, orientation and loading matter. There is no S–N curve for this
part, no measured interlayer strength, no hot-car or sweat test and no
credible service-life estimate. Inspect both backed and free at intervals
in the [dummy procedure](../README.md#test-r2-over-padding).

## Assembly and motion

[Play all trial steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r2-c7558ab188c4.html#play=all&start=trial-hoop) ·
[Inspect the unheaded key](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r2-c7558ab188c4.html#view=trial-keeper&sample=20) ·
[Inspect the staking position](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#fit&at=4)

[The solid checks](../steel_fit.py) use the [R2 geometry](../steel.py).
The local shaft centre runs from Y = −2.40 to +1.20 at Z = 3.04.
The 2.31 mm nominal bore has 0.065 mm relief on its bed side and a
narrow pointed closure on the other. The 2.41 mm slots have 3.60 mm
between end centres. Cheek play drops from 0.36 to 0.25 mm each side.

1. With the hoop upright at the near end, one cylinder covers the full
   54 mm insertion from the right. It clears the carrier by 0.205 mm
   and the hoop by 0.155 mm. Installing the key first blocks the path.
   A full swept volume through 3.6 mm of travel clears the carrier by
   0.205 mm and the key by 0.250 mm with the pin centred.
2. The [guide](../assembly_guide.py) checks 15 hoop, 28 pin, 29 key,
   42 frame, 13 rest, 15 shield and 11 backing poses with the earlier
   parts present. All seven rigid trial steps pass their pair checks.
   The 1.4 mm straight posts enter from the back. The finished heads
   pass all three neighbouring pairs at the seat. Moving the formed
   key 0.35 mm back out hits the seat while the unformed one clears.
   Pushing the key bodily 0.45 mm along +X hits its socket.
3. The 1.537 mm post projection is the equal-volume cylinder for a
   2.34 × 0.55 mm flat head. The recess starts at Z = 5.32, diameter
   2.70 mm. The target top is 5.87, below the 6.10 mm face. A coaxial
   2.45 mm flat tip with an 8 mm shank beginning 6.03 mm above its
   face clears the carrier by 0.125 mm and the **folded** hoop by at
   least 0.735 mm at the bottom of the stroke. Upright, the near shank
   intersects the hoop by **0.474 mm³**. The animation substitutes
   formed heads after insertion. The [separate snapshots](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#fit)
   show the intervening fold and tool access. They do not simulate
   heat, post collapse, hand clearance or plastic flowing into a gap.
4. Cam contact raises the hoop to **17.03°**, then it swings freely.
   Across 203 CAD poses, including sideways shifts to ±0.249 mm and
   alternate partial or zero slide above the ramps, it clears the carrier
   out to 110°. Forcing −1°, 125° or full slide while flat interferes.
   On release the user guides both heels back down together. There is
   no spring return, brake on the fold or stand detent.
5. The [unchanged case route](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r2-c7558ab188c4.html#play=all)
   retains **two failed rigid checks**. The camera guard meets the lip
   by up to 44.24 mm³ on the tilted approach, compared with 82.02 mm³
   straight in, and clears at the end. Three 0.10 mm brake-pad bites
   give 0.325 mm³ total at the swivel. At 0.16 mm outward float each
   bite is about 0.118 mm³. These need TPU deformation. Inspect
   [the guard](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r2-c7558ab188c4.html#view=trim&sample=48)
   and [the pads](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r2-c7558ab188c4.html#view=mount&sample=42).
   No assumption about flexible retention follows from the rigid trial.

### Tolerance and escape

The flat stops are at X = −20.48 and +20.02. The 40 mm shaft centres
at −0.23. It can float **±0.25 mm** if the key stays put. At five
positions along the slide, either stop obstructs another 0.30 mm.
The total nominal float is 0.50 mm. Allow the key to shift inward
0.18 mm, a pin 0.05 mm long over nominal and both end faces 0.10 mm
inward. Only **0.07 mm** remains. At 0.15 mm per end the stack is
**−0.03 mm**. A long pin can prevent seating or bind. Recheck all
dimensions and reject a bad fit instead of forcing the stop.

For a separate escape screen, let the pin skew as far as the two
slots at X = ±17.50 permit, ignoring the long guiding bore. With radial
slack `q`, the absolute slopes in Y and Z are bounded by
`(3.60 + 2q)/35` and `2q/35` while both stations remain engaged. Project
the shaft length onto X, deduct the farther stop distance, the projected
edge of the tilted end and the cheek position at 17.15 mm. The remaining
full-diameter overlap is **1.99 mm** nominal. With a 1.99 × 39.95 mm
pin, 0.35 mm end break, 0.18 mm keeper play, 0.10 mm extra radial slack
and 0.10 mm each for adverse stop and cheek shifts, it is still
**1.36 mm**. The end centre can reach 2.48 mm along Y from the slot
middle, within the 3.22 mm half-width of the stop. This bound holds
before either station can lose engagement. It assumes intact, rigid
walls and seated ears. It cannot cover a tilting key, cracked post or
plastic yielding around the pin.

### Keep this interface for the next case trial

Retain the centre Y = −19.20 in phone coordinates, boss radius 21.80,
mouth radius 22.04, flange radius 27.40 between Z = 0.40 and 1.80,
0.16 axial float, the flat shield and the separate rest. The key stays
inside radius 21.54. Cutting back the old fixed-pad corner overhangs
to the boss clears the rigid frame without hand filing. Solid differences
in the thrust annulus outside the boss and the loop below the heel
(Y ≤ −4.40) are both below 0.00001 mm³. The [original shell](../glide_case.step),
guard, rest, shield and trial frame are reused. The next retention change
needs its own assembly and load checks, including unmounting while the
shield is no longer backed. Preserve a clear exit for the whole module
and avoid clamping the moving shaft or using it to retain the case.

## Handling and accessories

[Use the grip](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#lift&play=use) ·
[Check the gauge](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#mount) ·
[Original hand study](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=glide&path=pull)

- The one-handed hook still starts low from USB. The middle finger
  pushes the rounded outside edge, both followers climb, then the
  fingertip curls underneath. The leg or a surface steadies the dummy
  on approach. Take both edges before pulling or releasing. The ring
  can turn away if the push is skewed. A high, sideways or reversed
  stroke still fails. The sweep path needs a second approach.
- The [pickup check](../pickup.mjs) reruns all 15 original Glide paths
  with the new carrier and keeper treated as one rigid body and the
  actual R2 hoop and pin surfaces. The stored poses and contact results
  replay unchanged at the saved precision. The straight trace samples
  103 positions, first contact at 24, maximum driven gap about 0.0005 mm.
  Both reading-to-photo turns retain the earlier 0.067 mm least sampled
  clearance to the screen at the thumb. These are prescribed hands and
  contact geometry. They do not prove comfort, friction, hook success
  or a safe catch. The new use player shows the mechanism and three
  checked hand stills. The linked animated hand study keeps R1 hardware.
- The 25.2 × 23.1 mm nominal opening, 16.10 mm folded thickness measured
  from the screen lip, 2.70 mm projection and 6.10 mm seating plane
  from rear glass stay unchanged. Maximum moving radius is 33.55 mm.
  Clearance to the separate rest is 0.15 mm at its hidden foot and
  2.15 mm at the exposed part. The [access study](../access.mjs) finds
  no grip in either estimated camera field for 36 swivel angles at
  each of 16 fold and slide combinations. This excludes real lens,
  hand, worn-fit and camera-processing effects.
- For a centred 56 mm flat disc the load centre stays at least **13.39 mm
  inside the support polygon** of the fixed-height lands without relying
  on the moving hoop, over 72 swivel angles. A 5 mm lateral offset still
  gives 8.44 mm minimum. Raising the hoop 0.20 mm can produce 0.64 mm
  edge-height difference. Check for rocking. These are seating checks
  only. There is no magnetic-force or charging validation. The conductive
  pin crosses the accessory region. **Remove the case and grip before
  wireless charging.** [Google warns about metal between phone and charger](https://support.google.com/pixelphone/answer/9155005?hl=en-au).

## Q2C paths

[Machine, profile, STEP, internal mesh and command hashes](glide_r2_beds.json) ·
[Audit code](../steel_paths.py) · [Slot section](r2_slot.svg) ·
[Keeper post section](r2_key.svg)

OrcaSlicer 2.4.2 ran each main job and a separate automatic tree support
probe on a QIDI Q2C 0.4 mm nozzle profile. The main process uses PETG,
0.20 mm layers, 4 walls, solid rectilinear infill, 245 then 250 °C,
80 °C High Temp Plate, no supports and no brim, centred together on a
270 mm bed. Times and weights exclude hardware, preparation and retries.

| STEP | Solids | Estimate | Bore / slot radial room | Least spare lift | Key entry gap |
| --- | ---: | --- | ---: | ---: | ---: |
| [Hinge](../glide_r2_hinge.step) | 3 | 8.98 g · 21 min 06 s | 0.079 / 0.104 mm | 0.044 mm | 0.118 mm |
| [Grip](../glide_r2_grip.step) | 5 | 14.01 g · 31 min 15 s | 0.079 / 0.104 mm | 0.044 mm | 0.111 mm |
| [Trial](../glide_r2_trial.step) | 6 | 34.74 g · 1 h 04 min 03 s | 0.080 / 0.104 mm | 0.045 mm | 0.112 mm |

The print STEPs reopened as 3, 5 and 6 valid solids. The inspection
STEP reopened as 8 including the pin. The CLI sliced private meshes
from the same CAD and placement. Comparison with the print STEPs
found no enclosed voids, maximum bounding coordinate error 0.003257 mm
and worst per-solid volume discrepancy 0.0612% rounded up. Limits were
0.005 mm and 0.1%. No new STL is required for delivery. Direct GUI
STEP tessellation and physical extrusion remain unverified.

**All three support probes need review.** Each main slice completed
with zero log notices. Each automatic support probe placed interface
commands under both slot roofs at bed Z 1.80–2.00. The evaluator's
review exit code 2 is expected. Printing the primary jobs without
support avoids leaving captive material inside the blind pocket.
It also makes bridge quality a real acceptance check.

- Treat the commanded beads as capsules one layer deep. Across all
  three jobs, the longest unbacked centreline interval in one command
  is 4.746 mm on the left slot at bed Z 4.0, 2.269 mm on the right at
  3.8 and 0.380 mm at the pointed bore roof at 4.8. An earlier bore
  closure left a long unsupported strand along the shaft. Check the
  pointed closure as well as both slots. Near the right post socket a
  start centre lies up to 0.121 mm outside the previous footprints.
  A 0.383 mm wide command still has about 0.071 mm nominal overlap
  there. Sag or a stray strand can easily consume the running gap.
- With a **2.01 mm** gauge, sample seven bore and four slot sections.
  Compare eight paired sections through both heels at 101 points up the
  ramps. Split the needed lift between moving the pin up in the slot
  and moving the hoop over the pin. The smallest spare room comes at
  **16.52°**, just before free motion. This is the first place to look
  if one heel hesitates. The check assumes a straight pin and nominal
  paths. A 0.05 mm ridge can exceed the remaining margin.
- A preliminary key intersected the socket by 0.048 mm in the sliced
  layers. Tapering the wings and offsetting the sloped edges improved it.
  The final check sweeps each course of the unformed key past every
  earlier socket course it can meet. Post centreline fill through the
  upper courses is at least 1.343 mm. There are small gaps up to 0.578 mm
  through the lower roots even with 100% infill. Integrating adjoining
  command overlaps at 0.02 mm spacing inside the 1.40 mm post circle
  gives at least 1.222 mm² per layer pair. Check for splits and weak
  roots. Paths cannot establish adhesion or a successful head.

## Reproduce the checks

From the repository root with its locked environment and configured Orca,
use an ignored working directory for retained runs. Generate the STEP and
matching internal mesh together before slicing if changing geometry.
A new export may have a different file hash. Keep the matching new
records together.

```bash
mkdir -p .execution/glide
./execute.py model/pixel_three/steel_load.py
./execute.py model/pixel_three/steel_fit.py
./evaluate_model.py model/pixel_three/glide_r2_guide.py --views none --compare all --summary --report .execution/glide/assembly.json
./execute.py model/pixel_three/steel_review.py
node model/pixel_three/pickup.mjs glide --r2 --verify
node model/pixel_three/hold.mjs glide --r2
node model/pixel_three/support.mjs --r2
node model/pixel_three/access.mjs glide --r2
node model/pixel_three/steel_views.mjs
```

The [assembly source](../glide_r2_guide.py) and
[installed inspection model](../glide_r2_assembled.py) stay off the bed.
Use the normal `--export` path for the assembled STEP only. Run these
three separate print jobs with the **originals of the matching CAD
inputs**. The report directory must keep all three runs until the path
audit finishes.

```bash
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for part in hinge grip trial
do
  job=glide_r2_$part
  ./evaluate_model.py model/pixel_three/$job.py --isolated --views none \
    --slice --slice-placement center --slice-keep-run --summary \
    --report ".execution/glide/$job.json" \
    --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process model/pixel_grip/profiles/petg.json \
    --slice-filament "$p/generic-petg-qidi-q2c-0.4.json" \
    --slice-bed 'High Temp Plate'
done
./execute.py model/pixel_three/steel_paths.py .execution/glide
```
