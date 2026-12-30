# How the stem and the three joints work

[Watch the lift](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick.html#flick&play=use) · [Inspect the key](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick.html#remove&at=1&look=root) · [Body alone](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick.html#off)

I opened the [original Swing view](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel.html#swing&eye=0.13553%2C0.27853%2C1)
and located the low projection on the original body. The separate base
outlives removal of the brush. For Flick the entire projecting key belongs
to the brush. The body keeps a smooth upper line through the back and
hips. A narrow, rounded opening is visible at the rear.

| Looking towards the root | From the flat side |
| --- | --- |
| ![Stem rising just behind the haunches](../../../docs/images/flick/hip.webp) | ![Flush ends of the bearings on the far side](../../../docs/images/flick/back.webp) |

This [crouch](../animal.py) has its own chest, elbows, haunches and
back, with the head turned towards the near side and lowered. It uses
the detailed face and feet of the same species in Lookout. The
[film comparison](field.md) is why the lower stem stays still during
play and the brush has three bends.

## Hold the root down

The nose points towards −X. The table is Z = 0. The slot opens towards
+X. The key is 7.2 mm across, centred at Y = 2.8 mm. It enters a
7.72 mm wide opening with a pitched roof. Its 4.3 mm long toe sits
between two walls with 0.26 mm at each end. The pocket floor is at
Z = 6.4 mm, the sill at 10 mm. The upper opening has 0.86 mm rounded
edges. The front of the sill clears the fillet under the heel.

The intended retention is the toe behind the 3.6 mm lip. It intercepts
a rearward pull. There is no latch against lifting. With the toy on its
feet, lift the stem **4.2 mm**, then pull **24 mm** straight back to
clear. Reverse to reinstall. Do not twist or pry. These two translations
are for assembly and removal only.

| Approach | Over the lip | Down in the pocket |
| --- | --- | --- |
| [![Toe in line with entrance](../../../docs/images/flick/loose.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick.html#refit&look=root) | [![Above the sill](../../../docs/images/flick/over.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick.html#refit&at=1&look=root) | [![Heel lowered](../../../docs/images/flick/seat.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick.html#refit&at=2&look=root) |

A rear leg in the first full body filled about 8 mm³ of the seated
pocket even though the stand-alone block worked. The final body cuts
the recess **after** both thighs join. The [trial](../sample.py) uses
a crop of that same socket, the complete stem and the first moving
piece cut just before its second joint. Both retain their full print
orientation.

### Play and weight

The [printed paths](printing.md) put the brush's estimated centre at
Y = −3.94 mm. This is about 3.14 mm beyond the near edge of the key.
The sill alone cannot balance that side load. Expect the key to lean
on the walls. In [a separate roll check](play.json), a rise of 0.22 mm
and a ±3.5° roll about the middle of the toe cleared the body in the
folded pose. At ±5° the key intercepted the walls even after a 0.31 mm
rise. These are possible loose poses and blocked ones. They give no
exact resting angle or retention force. Check for objectionable wobble
under the full brush, particularly if it is raised.

Across 1,601 interpolated poses between film frames the estimated
whole-toy centre stays at least 12.80 mm inside the convex hull of
first-layer outer walls under the body. The all-limits pose gives
9.15 mm. This is an upright, static estimate with no external force,
using path length times nominal width. See the [bed results](../beds.json).
A paw curling off the plate, a hand, an impact or a loose socket changes
the assumptions.

## How the brush turns

The [four solids](../brush.py) print nested. Each incoming link has a
ring around the next link's spindle. The wide end at the bed narrows
from radius 3.95 to 2.45 mm. Above Z = 4 mm it grows outwards at
0.9 mm per millimetre of rise and opens into the lock of fur. The ring
ends at 10.6 mm. Each end of the pin is too large to slide through the
waist in the intended assembly. All three axes point up on the bed
and run across the squirrel in use.

| Relative angle of each joint | Folded | On bed | Upper stop |
| --- | --- | --- | --- |
| Lower | 0° | 15° | 34° |
| Middle | 0° | 30° | 88° |
| Tip | 0° | 32° | 132° |

At rest the three absolute headings in the side picture are 151°,
176° and 191° from +X. Each positive turn subtracts from that link's
heading and those farther out. The first bearing is at X = 36,
Z = 48.5 mm. The [chain](../motion.py) places each following centre
from the actual outgoing direction. The wide caps overlap the thin
inner rings in silhouette. The broad, planar stop faces meet at the
ends of travel. Their outer rims are rounded.

There is 0.46 mm nominal radial separation in the ring and around the
shoulder. The smallest normal separation on the 0.9 flare is 0.342 mm.
It is tempting to describe the pins as fixed axles. In fact all three
pairs admit −0.49 and +0.55 mm axial shifts at the print pose before
colliding at −0.60 and +0.65 mm. Positive here is away from the print
bed. Expect side play to accumulate along the chain. Earlier
[case hinge trials](../../sunglasses_case/notes/mechanism_history.md)
give a reason to check tilt separately from whether the pins fuse.

For the [tall brush at 43.04 s](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick.html#flick&at=6&look=back)
I tipped each bearing 1° sideways in the same direction. Each tilt
uses a fore-aft axis halfway up its ring and carries all later links.
That moves the centre of the last piece by about 1.4 mm sideways.
Adding the 3.5° root roll and 0.22 mm rise above gives **6.45 mm to
one side or 6.55 mm to the other**. In each of these two combined
poses all ten pairs of STEP solids cleared. In contrast, tipping any
single bearing 4° from nominal, in either direction, intercepted at
least 9 mm³. These are imposed displacements. The test does not predict
how much the tip will rock under its own weight or determine the limits
of play. Try this gently with the full brush after the trial passes.

[Gravity estimate](../play.py) uses the printed path centres of all
links carried by each pivot. At rest the three torques divided by
the estimated weight of the whole brush are −19.29, −7.73 and
−0.87 mm. All three signs load the forward stops. At the hook in frame
1078 they become −9.23, +1.23 and +0.90 mm. Now the two outer joints
tend to curl while the inner one tends to drop back. A hand is needed.
The numbers leave out friction, axial float, acceleration and contact
compliance. There is no automatic return or guaranteed pose holding.

## Tests that can fail

[operate.py](../operate.py) reopens all three STEP beds, checks the
solid and shell counts and moves actual solids. [Recorded results](geometry.json)
include both root tests. At the seat the pieces touch with no measured
overlap. Along each 15-position removal the raised entry has 0.26 mm
minimum separation and the fully drawn stem has 9.108 mm. The following
deliberate errors all intercepted material in both sizes.

| Wrong movement | Sampled overlap |
| --- | --- |
| Draw 2 mm while seated | 44.20 mm³ |
| Miss the centre by 0.6 mm midway up | 24.11 mm³ |
| Lift an extra 0.9 mm | 0.52 mm³ |
| Draw 2.4 mm after only a 2.6 mm lift | 14.15 mm³ |

The reopened adjacent links touch at both ends of each arc and clear
at the individual settings in the film. One degree past either end
intercepts material on each pair. A ±1.5 mm axial move also collides.
The [play check](play.json) narrows the free interval. Across the 11
different film shapes, combined limits and withdrawal samples, the
nearest sampled non-adjacent pair is 3.38 mm apart. The closest moving
link to the body is 5.33 mm away. This leaves room for motion. Keep
fingers out of the narrowing gaps.

[sweep.mjs](../sweep.mjs) also checks the actual interactive triangles.
It exercises all 501 slider positions, 585 combinations spanning the
three independent controls, every individual integer bend, and 201
removal positions and their inverses. The [results](sweep.json) count
1,086 brush poses separately from withdrawal, 8,532 pair tests in all.
The display mesh can cross a mating face at the end of travel. All 429
sampled intersections in permitted poses lay within 0.0035 mm of the
intended contact planes. A straight pull into the lip and one degree
outside every stop produced crossings. This is a sampled check with
rigid parts.

I also checked **between** the independent slider settings for pairs
that are never supposed to meet. [envelope.py](../envelope.py) projects
the vertices of both the slice input and the display mesh onto the side
view. It takes the convex hull of each combined outline. For each box of
joint angles, a separating direction at its centre gives a lower bound
on the gap. Subtract the largest possible motion from there to any pose
in the box. For a turn through at most θ, each point moves by at most
2R sin(θ/2), using the sum of downstream pitches and the farthest point
of the last lock for R. Add the separate joint bounds. If the result
is too small, split the box and check both halves. Common upstream
rotations cancel. For withdrawal the convex hull of each pair of
translated endpoints contains the straight move between them.

The [calculation](envelope.json) retained at least 1.5 mm projected
separation for all six non-adjacent pairs over the full angle ranges
and over 4.9 mm between the moving locks and the body during removal.
A duplicate lower lock obstructing the first pivot failed this check.
These bounds apply to the two rigid mesh representations in the nominal
alignment. Adjacent stop contact still uses the separate sampled checks.
Play under load, out-of-plane twisting, deposited shape and fatigue remain
outside these tests.

## Assembly and replay

[Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick-f8e95f0e1c20.html#play=all) starts with the whole folded brush 76 mm
back so even its bounding box clears the body. After the first 52 mm
of approach it follows the normal 24 mm entry and 4.2 mm drop.
[Inspect step](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick-f8e95f0e1c20.html#view=seat&sample=8) pauses above the lip.
The [trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick-f8e95f0e1c20.html#play=all&start=practice) starts 24 mm away. Both
assemblies passed the separate-start and overlap checks at 14 sampled
positions each. A person supports the moving pieces throughout. The
[hand study](grip.md) checks the shorter normal-use withdrawal.

Reproduce from the root after the [three retained slices](printing.md#reproduce-the-beds).
The first command prints all five groups of reopened STEP checks. To run
a group alone, pass its key from [geometry.json](geometry.json).

```sh
d=model/squirrel_flick
./execute.py --threads 1 "$d/operate.py"
./execute.py --threads 1 "$d/play.py"
./evaluate_model.py "$d/assembly_guide.py" --compare all --summary --report .execution/flick-assembly.json
./execute.py --threads 1 "$d/meshes.py"
./execute.py --threads 1 "$d/envelope.py"
node "$d/sweep.mjs"
node "$d/stills.mjs"
node "$d/key.mjs"
./execute.py --threads 1 "$d/grip.py"
node --test tests/use-*.test.mjs
node "$d/browser.mjs" .execution/flick-browser use build video tour
```

[meshes.py](../meshes.py) reduces the generated print meshes for the
browser. Rounding the circular lip where the top flare meets the
vertical edge to hundredths of a millimetre made tiny triangles cross.
Extra precision on that rim removed the self-intersections. Use the
STEPs for measurement. The last browser command checks the 17 film
pairs, motion controls, mark and sketch restoration and captioned silent
exports with Chromium. The screenshots and video downloads stay local.
