# How tightly will the brush fit?

[Try the small joint first](../README.md#try-the-joint-first) · [Measured paths from the slicer](printing.md)

The conspicuously small **0.092 mm** value concerns *staying on* at the
raised stop. It is the margin of one geometric argument. The slot used
for *taking the tail off* has **0.23 mm clearance per face** in CAD.
Neither figure measures what comes off a particular printer.

## What has to pass through what?

| Feature | Nominal dimensions | Clearance on one side |
| --- | --- | --- |
| Tongue between the hips | 3.80 mm tongue, 4.24 mm recess | 0.22 mm |
| Eye around each journal | 5.00 mm maximum pin diameter, 5.42 mm circular bore below the peaked roof | 0.21 mm radially |
| Open slot over each flat | 2.40 mm across flats, 2.86 mm between slot walls | 0.23 mm |

The axis is at (23.3, 0, 17.8) mm on the body. The animal faces −X
and +Z is up. Each short pin reaches 1.40 mm into the gap. It overlaps
the tongue by 1.18 mm per side when centred and at least 0.96 mm at
the limit of lateral play, away from the tapered undersides. The slot
goes down and forward. Pull in the opposite direction, up and back,
when the brush is 12° away from its folded stop.

## Could a real print be stuck?

Yes. Consider a simple sensitivity test. Move each pair of opposing
surfaces inwards by a combined amount. For instance, 0.10 mm extra
material on **each** mating surface loses 0.20 mm of one-sided room.
The extrusion width is not a tolerance. These scenarios use fractions
of the 0.20 mm layer and 0.42 mm outside line width. They are neither
a Q2C specification nor a measured error distribution.

| Combined loss at one face | Side / eye / track left, mm | Ideal half-angle along the turned slot |
| --- | --- | --- |
| 0 | 0.22 / 0.21 / 0.23 | 6.20° |
| 0.10 mm | 0.12 / 0.11 / 0.13 | 3.46° |
| 0.20 mm | 0.02 / 0.01 / 0.03 | 0.79° |
| 0.24 mm | −0.02 / −0.03 / −0.01 | Even a straight, centred entry can bind |

With slot allowance g and a fixed pin, the ideal projected limit is
asin((1.20 + g) / 2.50) − asin(1.20 / 2.50). This changes the slot only
and assumes you can pull exactly along its direction. A straight line
fixed to the body instead makes angle errors accumulate along the draw.
On the small STEP pair at the nominal dimensions, moving along that
fixed line while off by 1° either way passed at 1, 3, 5 and 7 mm.
A 5° error towards folded gave 1.19 mm³ interference at 4 mm. Start
gently with a light pull as you rock through the opening. Do not
force the tab.

More room is also risky. If a rounded edge or an oversized slot loses
the narrow obstruction at the raised stop the tab may release there.
Start with the exact mating surfaces. A separate loose sample could
move beautifully while failing to retain the real brush. Avoid scaling
one piece or filing the lips to make it work. Try the tab **both ways**
before spending another 26.32 g. The trial is a go/no-go check for this
particular pair. Save its two pieces if the full print behaves differently.

## What holds it on?

At each end of the arc, the narrow opening is turned across the flats.
[Planar check](../retention.py) takes an actual section at Y = 1.62 mm.
A loop around the pivot centre follows solid material all the way round
the eye except for one straight line across the slot. The two endpoints
of that line, centred on the pin, fall inside its section. The section
is convex. As the pin centre crosses any part of the closing line it
must contain at least one endpoint. That blocks a rigid, fixed-angle
translation in this plane, even an indirect one. The script checks
every solid edge of the loop and the winding, on the full and trial
STEP pieces.

For a deliberately conservative pair of points set 0.025 mm inside
the lips, the smaller distance to the chosen pin boundaries is 0.135 mm
at rest and 0.092 mm raised. The earlier 14° release gave only 0.043 mm
at the raised end. Moving release closer to the folded stop improves the
weaker side. **No tolerance guarantee follows.** The active boundary can
change, the edges can round, and the hand can tilt or rotate the part.
Even an ideal toy can come off if you pull up and back while passing
the release angle. There is no snap or middle detent.

## Try to make the check fail

[Reopen the STEP pieces](../operate.py) after exporting. On the trial,
check all 29 whole degrees and 26 withdrawal distances up to 25 mm,
including 0.5 mm increments through the first 10 mm. The assembled
endpoints meet and the centre of release has a 0.21 mm minimum gap.
The trial pieces are 6.049 mm apart after withdrawal. The return
simply reverses these placements. These are sampled rigid poses.

| Wrong move on the trial | Overlap volume |
| --- | --- |
| 1° past folded or raised | 1.82 / 0.43 mm³ |
| Pull 4 mm at rest or raised along the intended extraction line | 5.38 / 4.26 mm³ |
| Lift straight up 3 mm at 12° | 4.57 mm³ |
| Push sideways 0.6 mm at 12° | 29.06 mm³ |
| Follow the actual opening at a stop with ±0.21 mm of transverse drift or none | At least 6.84 mm³ folded and 0.15 mm³ raised at 3.4 mm of draw |

A longer rear seat was another useful failure. Its front edge began
1.05 mm behind the pivot, ahead of the crossing of the two seat planes
at 4.8 tan(14°) = 1.197 mm. It trapped the toe. Rebuilding that fault on
the trial gave 0.0816 mm³ overlap at rest. The working land starts at
1.54 mm. None of the volumes above gives a force or a safe load.

## Does the long brush change the result?

The [full and trial numbers](poses.json) use the SHA-256 identities
in the [bed record](../beds.json). On the complete squirrel both end
stops meet. The 15 seated poses every 2° and 17 distances on the
lift line showed no overlap. After 25 mm the minimum separation is
6.049 mm. The same seven wrong moves on the complete squirrel hit
material. The small test reproduces those overlap volumes to
0.0001 mm³.

I also cut the tail 10.64 mm above its axis in the print frame to
leave the heel and its intended contacts out of one clearance check.
Across 14 sampled poses the remaining brush came closest to the back
at rest. Its least separation was **1.146 mm** near (19.78, 0.66,
32.00) mm. This screen includes the head and ears. It does not cover
roughness, warping or every intermediate angle.

From the repository root, run `./execute.py model/squirrel_lookout/operate.py`
to recheck both STEP sets. Use `trial` or `whole` as a final argument
for one set. Check the blocking loop separately with
`./execute.py model/squirrel_lookout/retention.py`.

## What the slicer changes

I checked 113 angles from 0° to 28° and the first 10 mm of withdrawal
using sections of the primary G-code at Y = ±1.0, ±1.4 and ±1.8 mm,
through both studs. The [small
and large prints](printing.md#look-between-the-layers) use their own
paths. Compare each layer band in the tab against every band in the
corresponding pivot. Each band is a rectangle at its nominal height and
width, rotated the same way as its part. This deliberately keeps the
sharp corners of the layer steps.

| Worst sampled band separation, mm | Trial | Full |
| --- | --- | --- |
| Rock through the full arc with the eye centred | +0.0365 | +0.0366 |
| Aligned at 12°, brim removed | +0.063 | +0.063 |
| Held at 11° on the same line | +0.013 | +0.013 |
| Held at 13° on the same line | +0.047 | +0.046 |
| Aligned with 0.05 mm extra on each edge of both bands | −0.049 | −0.049 |
| Aligned with the brim left across the entrance | −0.550 | −0.550 |
| Follow the turned slot at the folded stop | −0.231 | −0.231 |
| Follow the turned slot at the raised stop | −0.200 | −0.200 |

[Calculation](../layers.py) uses the largest signed gap along the
four face normals of a pair of rectangles, then the least result
over pairs and sampled positions. Positive means a lower bound on
distance. Negative means the two rectangles overlap. During the turn
the tightest sampled position in both prints was **9.75°**, just before
the release angle. These quarter-degree checks only cover the pivot
and eye. The heel should contact the seats at either end.

On the straight draw, sampling every 0.02 mm can miss up to 0.01 mm
between positions because a projection onto any unit vector moves at
most that far. The smallest aligned result occurred with the pivots
still seated. The brim obstruction appears several millimetres
further out.

The centred, clean trial and full sections agree closely. With a one
degree aiming error towards folded the picture is already marginal.
Even the 0.05 mm sensitivity case blocks both sets *in this screen*.
Real strands can be rounder, wider, rougher or lower than these bands.
These six slices miss defects between planes, side rubbing and twist.
Do not subtract the extra material twice or treat this as a calibrated
error estimate. That is why the printable test uses the same slot,
pivot and first-layer relief as the full job. The fit has to work in
both directions with both stops intact.

## Will the brush stay up?

[Balance check](../balance.py) uses the path-weighted centres from
the [slice record](../beds.json). Take illustrative downward loads
of 0.16 N on the body and 0.12 N on the tail, slightly above their
estimated printed weights. Four horizontal contacts under the feet
can push upwards. All contacts are frictionless and unilateral.
The check verifies each point and its inward direction against the
reopened STEP solids.

At rest a possible balance uses 0.171 N at the inclined toe and
0.086 N at the higher face. Omit the high face, keeping only the toe
and the four feet, and equilibrium fails. Raised, the rear land can
take the full 0.12 N. The clearance around the journals means this
calculation needs no friction at the pivots. It shows a way for the
ideal surfaces to support the brush at the ends. It does not show
that a printed part will sit at the exact angle, recover after a
bump or resist a hand pulling it off.

```sh
./execute.py model/squirrel_lookout/balance.py model/squirrel_lookout/beds.json
```

## Assembly and replay

[Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-88bfadbc2cbd.html#play=all)
starts with the brush 43 mm out on the 12° release line. The approach
comes from above the head. [Inspect step](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-88bfadbc2cbd.html#view=seat&sample=10)
pauses 4 mm from the seat. The [trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-88bfadbc2cbd.html#play=all&start=practice)
starts 25 mm out. The [assembly plan](../assembly_guide.py) checks 23
poses per pair, including the final turn towards the head. Start with
the pieces in hand, oriented as shown. The animation assumes the
supporting hand keeps the block or body still.

[Normal use](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout.html#lift&play=use)
starts on all four paws. It includes a shorter 25 mm withdrawal that
still clears the animal, then refitting and returning to rest. Compare
the [film and final player](field/choice.md#the-finished-brush) and
the [loaded and unloaded hand poses](grip.md).

The web meshes trade resolution for speed. I checked the reduced
surfaces for paired edges and compared vertices of each mesh to the
other surface in both directions. The largest sampled distances
on body and tail were about 0.049 and 0.031 mm in the product view
and 0.303 and 0.117 mm in the hand view. Use the reopened beds for
fit checks.

```sh
d=model/squirrel_lookout
./evaluate_model.py "$d/assembly_guide.py" --compare all --summary --report .execution/look-assembly.json
./execute.py "$d/meshes.py"
node "$d/clean.mjs"
node "$d/notes/field/replay.mjs"
node "$d/browser.mjs" .execution/lookout-browser use build video tour
```

Generate the meshes after the [bed exports](printing.md#reproduce-the-beds).
The browser exercise uses a Chromium build with an H.264 encoder. It
keeps local screenshots and captioned silent exports for inspection.
