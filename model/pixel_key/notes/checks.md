# Key · What clears and what still fails

**Rejected. Do not print.** Key tests whether the support can stay
fixed while a separate button opens the loop through either end of
a free swivel. It can move the loop without relying on a turning
finger force. It still sweeps into the finger. A wider fixed plate
improves one rocking case but fails the same flatness limits.

[Digital decision](digital.json) · [Product decision](product.json) ·
[Hand, pressure and load](handling.md) · [Generated parts](../key.py)

## Whole face

Distances in mm, glass at Z = 0. USB is −Y. Test the attached
folded grip and the complete fitted shell. The phone and inner sheet
are in place. The plate has no accessory pocket. The load acts
normally and needs no magnetic preload. The 65 × 100 rectangle is
the retained comparison envelope from [Pixel Three](../../pixel_three/notes/design.md).
The personal accessory size, magnetic force and charging behaviour
have not been measured.

1. The [family check](../../pixel_arc/verification.py) extrudes each
   intact face and finds the first surfaces under it. Both reference
   rectangles, centred and at Y = −15, land on the fixed plate.
   The hull of the flat faces’ CAD vertices puts the centre
   27.18 and 25.22 inside respectively. The
   [Arc control](../../pixel_roll/notes/arc-control.json) puts it
   24.89 and 9.89 outside the span. Its first flat surface ends
   at Y = −24.89. Even crediting the full fillet only takes it to
   −23.75. Both load centres lie beyond it. The viewer shows the
   inset sample grid ending at −25.50. The bank tips into the
   camera guard. Even Arc's
   passing aligned Ø56 comparison cuts roughly 0.47 mm³ at 6°.
2. [Full coverage](../../pixel_bridge/seating.py) uses 60 × 95, 65 × 100,
   70 × 110, both centres, X and Y offsets of −5, 0 and +5 and bank yaw
   of −5°, 0 and +5°. Ø40 and Ø56 use the same translations around
   centre. All 180 faces at 72 swivel positions give 12,960 checks.
   Swivel about Z preserves the heights even between those angles.
   The fixed surface is at 7.60. Nominal gaps to the wheel, loop,
   button, sleeve and tall camera are 1.10, 3.00, 1.40, 2.40 and 3.00.
3. With level supports the sampled contact hulls retain at least
   13.207 for rectangles and 6.50 for discs after a load shift of 8
   and 4 respectively. For the two reference rectangles the viewer
   shows 18.88 and 20.45 after that shift. Its inset 0.5 grid can
   include points along a curved edge between the CAD vertices.
   Both hulls use actual contact sites and give inner bounds.
   The coarse 250 bank cells erode common support
   by 5.608 and give a **−0.961 lower bound**. That conservative check
   remains failed. [Subdividing only the yaw interval](../seat.py)
   into ten 1° cells per XY cell retains 12.751 across all 2,500.
   This bound subtracts a 0.707 centre excursion after keeping only
   sites shared by the whole cell. All 100 disc cells retain 6.293.
   A failing lower bound alone cannot show actual tipping.

### Uneven support

The original 10,000 height cases include 320 off-grid placements.
Peak tilt is **0.559°** with one pad high and a shifted Ø40 face.
Worst rise and reversal are 0.610 and 0.582, respectively. Charge
a 0.20 high obstruction, a 0.20 low support, 0.3734 adverse corner
drop and the [separate play allowances](../fit.py). The wheel retains
0.226 and the loop 1.362. The button has **−0.084 clearance reserve**
after its 0.711 allowance. This is a failed bound. The individual
extremes need not all occur at the same contact.

The [ridge calculation](../seat.py) adds 540 scans over the same
faces with transverse, longitudinal and diagonal high lines. The
sampled supports indicate up to 0.812 rise and 0.694 reversal on
rectangles. Those are estimates on the sampled contact set. The
following independent failure uses full edges and actual CAD.

Place the crest across both straight rails at Y = 5. Let both
sides drop one 0.20 course over 20 and stay low beyond. This is
a sensitivity case, with no measured printer or part warp. On
each side a rigid plane through the crest and outer contact clears
the ramp between them. The inclined bank clears every other fitted
part by at least 0.901. A further 0.01 descent cuts the lowered
plate by 0.069 and 0.191 mm³ in the two poses. Opposing X contacts
straddle the load. The lever rule gives a positive fraction on
each line.

| Same 65 × 100 face | Outer contact Y | Fraction there | Tilt | End difference |
| --- | ---: | ---: | ---: | ---: |
| Load at Y = −8 | −49.9996 | 23.64% | 0.2083° | 0.3636 |
| Load at Y = +8 | +34.4000 | 10.20% | 0.3898° | **0.6803** |

Reversing the load moves the same USB edge 0.5741. The permitted
end difference and edge motion are each 0.65. Extending the rail
from Roll's effective 30.76 to 34.40 still leaves the camera end
too low. A rigid contact would have to reach Y = **35.769** to
pass even this centred rectangle on this ridge.

For Ø40 centred at Y = 5, shifting the load ±4 puts it over the
opposing ramps. Both rails at X = ±18 continue through these points
inside the disc. It can tilt **0.57294°** either way. The 0.5°
limit caps the drop over that 20 run at **0.17454**. The rectangle
alone would allow 0.1911. Extending the rails again cannot change
this small-disc result. A next seat needs a different response to
unequal heights. Test equalisation under load and loss of support
at the smallest footprint first. Keep the 0.20 input variation.

[Physical-scale comparison](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#rock&at=1&detail=1) ·
[Enlarged section](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#load)

## Fitted stack and motion

- The [assembly](assembly.json) tests 135 poses and 503 moving to
  fixed pairs over seven steps, then deliberately starts the loop
  at a 30° error. That trial cuts the wheel by 68.024 mm³. The
  dummy and plug are references. Opening the TPU 6% across and
  2.8% along is an assumed insertion state. Springback is untested.
- The inner sheet closes the bearings. The fitted TPU bears at
  eight locations on each rigid sheet and four front seats. The
  0.12 side squeeze can give way to 0.16 total slack with a 0.20
  adverse error per side. A changed edge radius can also erase
  the nominal front bias. Changing the assumed phone edge roll
  from 1.50 to 1.75 gives a −0.066 tangent estimate. Secure fit
  remains inconclusive.
- The screen lip is 1.50. The camera rim stands 0.60 over the
  tall estimate. The lens checks include both fixed plates and
  the sleeve, plus a swept bound from the [actual Key pivot](../fit.py).
  The tightest fixed ultra-wide gap is 2.24. The swept grip
  retains 9.91 against that cone including the 1.20 radial allowance.
  A 14 × 8 housing clears by 0.60 with the displaced port test.
  Both lower audio probes clear by 1.35, the upper by 0.67.
  Covered controls have 0.22 return room. Exact lens fields,
  button feel, acoustics, drop protection and fit need hardware.
- Folded thickness including the dummy is 17.60. Rigid volume
  beyond 3.40 is 4.598 cm³. With the loop upright the Ø23 gauge
  clears the button by only 0.089 and the arch by 0.100. No general
  claim of finger comfort follows.
- [Fold and capture](../fit.py) checks 27 angles including 94°
  and 114.628°. The driven button remains tangent without sampled
  overlap. Full circular envelopes test the wheel bore and flange.
  Leaving the land ends untrimmed cuts the folded loop by 0.884 mm³
  at 30° while 0°, 15°, 60° and 90° all miss it. A 2° overfold, a
  0.60 button overtravel and a 0.40 downward pivot shift also
  produce distinct positive cuts.
- Each journal includes a 1.53 radius core. Confining both rigid
  cores still leaves 1.020 of capture at 0.20 adverse error. The
  model cannot exclude squeezing separate loop arms together,
  cocking the sliding button or peeling the backing under load.
  Finite fold samples cannot prove continuous clearance. Loaded
  retention remains inconclusive.

## Manufacturing

[STEP groups](../README.md#files-and-print-status) ·
[Input hashes and Q2C receipts](beds.json) · [Command analysis](../paths.py)

OrcaSlicer 2.4.2 sliced the matching local meshes at 100% on
the QIDI Q2C, High Temp Plate, 0.4 nozzle, 0.20 layers and
solid infill. The first nozzle and bed commands were 245 and
80 °C for PETG, 230 and 35 °C for TPU 95A. Both centred jobs
completed without notices or generated support. STEP reimport
checks six independent solids. Maximum extent error was 0.001495
and maximum relative volume error 0.0377%. The slicer used the
matching mesh. A GUI STEP slice and printer run remain unverified.

| Actual paths | Measurement |
| --- | --- |
| PETG | Five pieces, 29 layers, bed edge 19.455. Least overlap at 6,245 starts was 0.043. |
| Supports | All 94 land stations reach layer 28. Eight courses under the stops. |
| Wheel | Boss and flange running room 0.165 and 0.225. Axial room 0.20. |
| Pivots | Journal clearance 0.105. Arm side room 0.199. Unsupported span 1.844. |
| Arch roofs | **Four courses minimum and five at centre.** The eight and nine course screen fails. All 322 stations fall below nine. |
| Crank | Ten courses at the short pins. Twenty button return checks give 0.30 gap. Nominal shaft position leaves 0.149 above the floor. Relative to the loaded journal the 481-angle bound falls to **−0.01287** including between-sample allowance. |
| TPU | One rim, 76 layers, bed edge 51.60. Least overlap across 2,410 starts was 0.070. Minimum tested button web 0.759. |

This clearance bound needs to be positive. It does not locate a
confirmed physical jam. Neither structural behaviour nor wear can
be inferred from the number of courses alone.

## Reproduce

Use the locked repository environment, Playwright, Chromium,
Node and OrcaSlicer. Run at the repository root. Keep the slicer
runs for the path checks. The tracked jobs are STEP only.

```sh
out=.execution/key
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
  ./evaluate_model.py model/pixel_key/key_$job.py --views none \
    --export --slice --slice-placement center --slice-keep-run --summary \
    --report "$out/q2c/$job.json" --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process "$process" --slice-filament "$material" --slice-bed "High Temp Plate"
done
./execute.py --threads 1 model/pixel_key/paths.py "$out/q2c"
./execute.py --threads 1 model/pixel_key/review.py docs/objects/pixel-key.json
node model/pixel_key/views.mjs
./evaluate_model.py model/pixel_key/key_guide.py --views none --compare all \
  --summary --report "$out/guide.json"
node model/pixel_key/movie.mjs "$out"
./execute.py --threads 1 model/pixel_key/records.py "$out" assembly beds movies
```

Use the generated assembly revision in the review link. The assembly
record checks the published HTML against the CAD review byte for
byte. Follow the [hand replay](handling.md#reproduce) on the same
files. The [browser test](../../../tests/key-browser.test.mjs) follows
the original Arc camera link, measures the painted bank, changes
placement, checks both loads, switches between playback and free
inspection, marks the feed step, copies two annotations and reopens
them. The [download test](../movie.mjs) plays back both actual
[MP4 exports](movies.json) and compares separated decoded frames.
Hands appear in the measured offline study only. A public animated
hand comparison would require a matched recording.

The CAD kernel can index the ring vertices differently between
exports and split the same flat patch along either diagonal. The
[viewer check](../checks.py) requires every ring vertex to match
exactly. For each changed triangle it checks both complete pairs,
their oriented perimeter and their planes to 0.0000002 mm. All
other meshes, gauges and support coordinates must match directly.
The hand and movie receipts still bind to the exact displayed file.
If regenerating that file changes any bytes, rerun those measurements
and both acceptance commands before using the new record.

## Acceptance

[Same owner record and fixtures](../../pixel_arc/notes/verification_sources.json) ·
[Same entry point](../../pixel_arc/verification.py) ·
[Provider code](../checks.py) · [Omission and contradiction tests](../../../tests/test_pixel_key.py)

The four variants share eight owner requirements, 13 digital checks
and seven physical questions. The positive gate control combines
two measured bank faces on a real flat slab with synthetic answers
for the remaining questions. It checks the acceptance mechanism only.
Omitting any digital answer, shrinking to a puck, changing the scope,
adding contrary hand evidence or altering a receipt must deny. The
real Key test retains the nominal bank result alongside the opposing
rocking and grip measurements.

```sh
node --test tests/key-browser.test.mjs
uv run --locked pytest -q tests/test_pixel_key.py tests/test_pixel_roll.py tests/test_pixel_contract.py
./execute.py --threads 1 model/pixel_arc/verification.py --variant arc --accept print
./execute.py --threads 1 model/pixel_arc/verification.py --variant bridge --accept print
./execute.py --threads 1 model/pixel_arc/verification.py --variant roll --accept print
./execute.py --threads 1 model/pixel_arc/verification.py --variant key --accept print
./execute.py --threads 1 model/pixel_arc/verification.py --variant key --accept product
```

Expect each acceptance command to return exit 1, a completed report,
no checker error and **DENY**. Missing or inconclusive answers also
deny. Retained comparisons include [Arc](../../pixel_roll/notes/arc-control.json),
[Bridge](../../pixel_roll/notes/bridge-control.json) with the 308 conflicting
hand poses, and [Roll](../../pixel_roll/notes/digital.json). The
[family acceptance rules](../../../product_verification/acceptance.md)
apply if another mechanism replaces Key.
