# Roll verification

**Release denied. Do not print.** The [Pixel family gate](../../pixel_arc/verification.py)
uses the [reviewed requirements and fixtures](../../pixel_arc/notes/verification_sources.json)
for Arc, Bridge and Roll. The [digital decision](digital.json) keeps
all 13 obligations, including the three below. The
[product decision](product.json) also denies all seven physical
questions for lack of evidence.

| Blocking obligation | Observation | Decision |
| --- | --- | --- |
| `pixel.seat/balance` | A transverse high spot on the rails lets the camera end rock down under a shifted load. | FAIL |
| `pixel.pickup/approach` | The same middle-finger reach hits a reversed bow and the attempted return path collides. | FAIL |
| `pixel.pickup/transfer` | The centred path has a balanced hold. Sliding on the opening ramp turns the free swivel and leaves very little torque for hinge friction. | INCONCLUSIVE |

See the [two hand models, load transfer and release](handling.md).
The next useful test is to open from both swivel directions under
load with a positive lever and a balanced swivel moment. Repeat
the ridge test on an independently supported seat before investing
in another full case. Tightening the swivel would defeat free rotation.

## Whole face

[Lower the full gauge](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#seat&at=10) ·
[Bank at an offset](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#bank&size=60&base=-15&x=-5&y=-5&skew=5&at=151) ·
[Shift the load](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#load) ·
[See Arc tip](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#failure&at=100)

All lengths in mm. Back glass centre is zero, +Y towards the camera
and +Z out of the back. The 65 × 100 gauge is the earlier comparison
envelope. No measurement of the owner's bank is available. The
load acts normally at a point within 8 of a bank centre or 4 of a
disc centre. The analysis covers geometric seating. It assumes an
independent attachment and does not test magnets or charging.

**First contact.** The independent family check lowers the entire
rectangle against all fitted solids at 0° swivel. It uses the convex
hull of vertices of planar first-contact faces. The earlier study
uses a denser set of interior sites inset from the edges of the real
planes. The two constructions give different conservative margins,
especially at rounded ends. In the viewer, green denotes sampled
supports. The hull spanning them includes empty space.

| 65 × 100, centre X = 0 | First material | Height | Centre margin, family | Centre margin, sampled |
| --- | --- | ---: | ---: | ---: |
| Arc at Y = 0 | Moving arches | 7.50 | −24.89 | −25.50 |
| Arc at Y = −15 | Moving arches | 7.50 | −9.89 | −10.50 |
| Roll at Y = 0 | Fixed rails | 7.60 | 25.10 | 27.10 |
| Roll at Y = −15 | Fixed rails | 7.60 | 22.61 | 28.21 |

The [Arc control](arc-control.json) retains its missing providers
as additional reasons to deny. The [Bridge control](bridge-control.json)
keeps the 308 crossing poses, failed approach and transfer, and
inconclusive hold. It also fails the short ridge below. The
[earlier Bridge decision](../../pixel_bridge/notes/digital.json)
predates that extra case and remains available.

The original aligned Ø56 check on Arc clears. At 6° the same gauge
cuts about 0.47 mm³ and a 2 mm shift towards USB cuts 0.78 mm³.
Neither test alone assesses support of a full bank.

**Level rails.** The [seating calculation](../../pixel_bridge/seating.py)
runs on the actual Roll assembly. It checks the intact rectangles
60 × 95, 65 × 100 and 70 × 110 at both centres, with ±5 and zero
lateral and longitudinal offsets and ±5° and zero yaw. It checks
Ø40 and Ø56 with the same translations around the centre. These
180 placements at 72 angles give **12,960 poses**. Turning about
the back normal preserves all part heights. Every moving part stays
below the fixed support plane for the entire revolution. The nominal
arch gap is 1.10, the folded bow gap 2.12, the TPU guard gap 2.40
and the tall camera gap 3.00.

The least margin after load shift is 12.91 for a bank and 5.50
for a disc. The [cell bounds](../../pixel_bridge/notes/checks.md#whole-face)
cover 250 bank and 100 disc cells between the samples, retaining only
supports common to a whole cell and subtracting translation and yaw
allowances. Lower bounds of 5.779 and 4.541 exceed the 2.00 minimum.

**Uneven rails.** The earlier 10,000 height cases reach 0.449°
tilt, 0.5785 end difference and 0.5850 reversal. The limits are
0.5° and 0.65. The [folded motion allowance](../fit.py) includes
the backed swivel lift, a 0.20 high stop and bow overhang. Add
0.20 for a high obstruction, 0.20 for low supports and the worst
0.3314 downward corner from the earlier height cases. This leaves
0.268 over the arches and 0.768 over the folded ring. These are
small conditional reserves. The Bridge ring had only 0.087 left.
The sensitivity to journal wear is separate from the nominal play
allowance.

**Counterexample.** [One more rail profile](../../pixel_arc/bias.py)
uses the same one-layer 0.20 spread. Across both rails put the high
line 5 towards the camera. Drop 0.20 in 20 either way and stay low
beyond. That span fits inside the smallest reference disc. This is
a plausible sensitivity case, with no claim of measured bed warp.
A line through the crest and outer contact clears the intervening
ramps. The displaced load falls between the two contact lines,
with a support on each side in X. For the bank, the outer contacts
are its USB edge or the tangent to the 0.50 rail fillet at the
camera end. The complete inclined gauge touches the lowered plate
with no solid overlap. Lowering another 0.01 cuts 0.112 or 0.138 mm³
respectively. Other parts remain at least 0.915 away in those poses.

| Load on this common profile | Outer Y | Tilt magnitude | End difference |
| --- | ---: | ---: | ---: |
| Centred bank, load −8 | −49.9996 | 0.2083° | 0.3636 |
| Centred bank, load +8 | 30.7639 | 0.4448° | **0.7763** |
| Ø40 centred at +5, load ±4 about that centre | Both ramp faces | **0.5729°** | 0.4000 |

Bank edge motion on reversing this load reaches 0.627. Even though
that value is under 0.65, the end difference exceeds the limit
and the disc exceeds the slope limit. A positive gap to the bow
does not prevent rocking. The public load view exaggerates the
vertical scale to show the two equilibria.

**What would change this result?** For the centred bank and this
crest, a rise of 0.65 sets an angle of arcsin(0.65 / 100), or
0.37243°. With the 0.50 fillet centred 25.76 from the crest, the
largest allowable drop is (0.50 + 25.76 sin θ) / cos θ − 0.50,
or **0.16745 mm**. Keeping the 0.20 test would require the fillet
centre at least 30.77 from the crest, about 5 mm farther than now.
That change alone leaves the small disc on the same ramps. Its
slope limit requires a drop of at most 20 tan(0.5°), or 0.17454.
These are sensitivity bounds for this profile. Keep the full 0.20
test and recheck both discs on any replacement.

## Motion, fit and access

- [Rigid envelope and actual cuts](../fit.py) bound folding
  through 130° and continuous swivel. Overtravel of −2° and 180°
  intersects the assembly. Integral journals enter from behind.
  A full circular flange remains captured under the backing while
  the dummy is fitted. Nominal spare end span is 1.783, falling
  to 1.115 with the adverse 0.20 perturbation. Nominal total axial
  room is 0.20. Capture under perturbation cannot certify flat seating
  with a worn joint.
- The journal's weaker bending modulus is 3.851 mm³. The thin drive
  bar measures only 0.781 mm³. A simply supported 3 N centre load
  gives about **28.4 MPa** on that section. Scaling this idealization
  to the peak 4.93 N opening force gives about 47 MPa. Printed
  stiffness, strength, fatigue, friction and sag are unknown.
- The 17.60 overall envelope includes the 1.50 screen lip.
  Material above the 3.40 back totals about 4.85 cm³ against
  the 5.11 comparison ceiling. A full Ø23 opening gauge clears
  the inner bends by 0.35. Carry comfort needs a person.
- [Fit and access](../../pixel_bridge/fit.py) use the provisional
  handset. Eight edge pads at each plate have 0.12 interference
  before fitting. Four front seats have 0.08 nominal bias.
  Changing the edge roll from 1.50 to 1.75 can remove that bias.
  No empty-case lock is required.
- The guard stands 0.60 over a 4.60 camera island. Check wide
  and ultrawide fields, the tall island, three covered strikes,
  both plug housings, microphones and lower openings. Minimum
  USB, upper mic and lower gaps are 0.60, 0.67 and 1.35. Button
  force, camera flare, sound and protection in a drop remain unknown.
- [Assembly](assembly.json) checks six steps, 125 sampled poses
  and 381 pairs. The separate angled ring feed cuts the rotor by
  34.37 mm³. The upright feed clears. Dummy and plug are gauges.
  The opened rim uses 6% and 2.8% expansion. This checks geometry
  only. The TPU strain and springback need physical evidence.

## Manufacturing

[STEP groups and estimates](../README.md#files-and-print-status) ·
[Q2C jobs and profile hashes](beds.json) · [Path checks](../paths.py)

OrcaSlicer 2.4.2 with the 0.4 nozzle sliced the matching exported
meshes on the High Temp Plate. Reimporting both STEP files checks
five independent solids, their locations, extents and volumes.
This does not exercise a GUI STEP import. Both jobs are centred at
100%, solid, 0.20 layers, with no brim, support or log notices.
The first nozzle and bed commands are 245 and 80 °C for PETG and
230 and 35 °C for TPU 95A. The narrow clearances are on the
commanded paths. No physical printer was connected.

| Measured paths | Result |
| --- | --- |
| PETG | Four parts, 29 layers, nearest edge 20.98. Of 4,481 starts the least overlap is 0.046. |
| Rails and stops | 78 rail stations reach layer 28. Both stops contain ten courses. |
| Arches | 1.554 span. At 322 stations the roof has at least eight courses, nine in the centre. |
| Bearings | Boss and flange radial room 0.147 and 0.225. Journal room 0.106 and arm side room 0.198. |
| Pressure bar | Eleven courses. Through the 521-angle supported sweep the bar clears the floor by only **0.077** after allowing for the intervals. |
| TPU | One loose rim, 76 layers, nearest edge 51.60. Of 2,410 starts the least overlap is 0.070. The thinnest tested button web is 0.759. |

## Reproduce

Run from the repository root with Node, Chromium, Playwright and
the repository's locked CAD, arm and slicer environments. Retain
the output directory for the path checks. Only STEP is published
for the two jobs.

```sh
out=.execution/roll
mkdir -p "$out/q2c"
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for job in full rim
do
  process=model/pixel_grip/profiles/petg.json
  material=$p/generic-petg-qidi-q2c-0.4.json
  if test "$job" = rim
  then
    process=model/tpu_damping_box/profiles/tpu-selected-process.json
    material=model/tpu_damping_box/profiles/tpu95a.json
  fi
  ./evaluate_model.py model/pixel_roll/roll_$job.py --views none \
    --export --slice --slice-placement center --slice-keep-run --summary \
    --report "$out/q2c/$job.json" --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process "$process" --slice-filament "$material" --slice-bed "High Temp Plate"
done
./execute.py --threads 1 model/pixel_roll/paths.py "$out/q2c"
./execute.py --threads 1 model/pixel_roll/review.py docs/objects/pixel-roll.json
node model/pixel_roll/trial.mjs
node model/pixel_roll/views.mjs
./evaluate_model.py model/pixel_roll/roll_guide.py --views none --compare all \
  --summary --report "$out/guide.json"
node model/pixel_roll/movie.mjs "$out"
./execute.py --threads 1 model/pixel_roll/records.py "$out" assembly beds movies
```

Follow the [hand replay](handling.md#reproduce) on the same files.
The [two exported movies](movies.json) are tested through the actual
browser downloads. The [phone controls](../../../tests/roll-browser.test.mjs)
also exercise the exact Arc folded camera, reversed pickup, manual
inspection, assembly annotations, use playback and the complete
contact face. The public player shows the mechanism. The
[separate study](handling.md) retains the skin and rigid hand
measurements and renders. It lacks a matched recording of this
motion, so there is no public animated hand review.
[Regression tests](../../../tests/test_pixel_roll.py) isolate omission,
contradiction, tampering, a bad drive and collision on either hand.
The positive control supplies a real flat slab to the two bank fixtures
and synthetic evidence to the other questions solely to test the gate.

```sh
uv run --locked pytest -q tests/test_pixel_roll.py tests/test_pixel_contract.py
./execute.py --threads 1 model/pixel_arc/verification.py --variant arc --accept print
./execute.py --threads 1 model/pixel_arc/verification.py --variant bridge --accept print
./execute.py --threads 1 model/pixel_arc/verification.py --variant roll --accept print
./execute.py --threads 1 model/pixel_arc/verification.py --variant roll --accept product
```

Each acceptance command should return exit 1 with a completed report,
no checker error and **DENY**. A missing receipt or mismatched input
is itself a reason to deny. The independent owner questions and
archived faces stay in the [same family](../../../product_verification/acceptance.md)
when a mechanism changes.
