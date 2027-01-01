# Compare real CAD edits

These are scratch studies of [Cove](../../../model/dental_duo/README.md)
and [Sprig](../../../model/squirrel_sprig/README.md). Both remain declined for printing.
Keep all results local. The partial bodies, cutters and gauges here have
no print, strength or fit qualification.

## Three settings for one feature

Run from the repository root after `uv sync --locked`. Both entries use
the [ordinary inspection command](../../../cad_inspection/README.md#compare-edits-to-one-solid).
Each full comparison builds the current part once and shows three finished
parts at one scale. One of the two alternative settings deliberately breaks a check.

```bash
set -eu
src=performance/fixtures/features
work=$(mktemp -d)
for part in cove sprig
do
  ./evaluate_model.py "$src/$part.py" --threads 1 --fresh --inspect all \
    --output-dir "$work/$part" --report "$work/$part.json" --summary
done
```

Open each `inspection_sheet.path`. Read `inspections[].settings.purpose`
in the full report. A successful inspection can show a failed fit.

| Part | Vary | Look for |
| --- | --- | --- |
| [Cove lid](cove.py) | Both stop heights, 41.6, 42.2 and 42.8 mm | The low stops intersect the 30 mm handle. The other two gaps are 0.323 and 0.923 mm. Recheck both handle sizes over the [full lift](../../../model/dental_duo/checks.py). |
| [Sprig body](sprig.py) | Offset on all ten flats, 0.35, 0.20 and 0.25 mm | At 0.35 mm the [bound on rocking](../../../model/squirrel_sprig/retention.py) exceeds sin(7°). This loses a proof. It does not predict the key will fall out. The closer settings still need the bead and loading checks. |

Use [two controls](reference.py) to repeat the comparison. `rebuild`
runs the same features and full inspections, reconstructing the common
geometry each time. `screen` shows only the two stop pads or the socket
tool against its gauge. No other walls are present. The socket screen
checks the angular bound alone. Use this to stop early or decide which
full parts to build. Never export the screen.

```bash
cp "$src/reference.py" "$work/"
for mode in rebuild screen
do
  for part in cove sprig
  do
    name=${part}_$mode
    sed "s/^from cad_inspection.features import feature_inspections$/from reference import $mode as feature_inspections/" \
      "$src/$part.py" > "$work/$name.py"
    grep -q "^from reference import $mode " "$work/$name.py"
    ./evaluate_model.py "$work/$name.py" --threads 1 --fresh --inspect all \
      --output-dir "$work/$name" --report "$work/$name.json" --summary
  done
done
```

For time to the first warning, change `selected='current'` in the scratch
copies to `selected='low'` for Cove or `selected='wide'` for Sprig.
Use `--inspect low` or `--inspect wide` respectively. With that choice
the full control builds just the part under test. The screen still
makes tools for all three choices. Restore `current` for the full sheet.

## Change the sculpted outline

The ear lift changes the original control net. There is no unchanged
finished body to share. In a second scratch directory expose the lift as
a parameter on the original [tufts](../../../model/squirrel_sprig/face.py)
and [skin](../../../model/squirrel_sprig/skin.py). Leave the control file
and its transformation intact.

```bash
set -eu
base=model/squirrel_sprig
scratch=$(mktemp -d)
cp "$base/brush.py" "$base/control.json" "$scratch/"
sed -e 's/def tufts(net):/def tufts(net, lift):/' -e 's/z += t\*10\.4/z += t*lift/' \
  "$base/face.py" > "$scratch/face.py"
sed -e 's/def nets():/def nets(lift):/' -e '/p = tufts/s/dtype=float))/dtype=float), lift)/' \
  -e 's/def blank():/def blank(lift):/' -e 's/in nets())/in nets(lift))/' \
  "$base/skin.py" > "$scratch/skin.py"
for mode in patches sewn finished
do
  sed "s/^MODE = 'patches'/MODE = '$mode'/" performance/fixtures/features/ears.py > "$scratch/$mode.py"
  ./evaluate_model.py "$scratch/$mode.py" --threads 1 --fresh --compare all \
    --report "$scratch/$mode.json" --summary
done
```

[Compare the same three lifts](ears.py) from the side. Each [Bézier
surface](https://pages.mtu.edu/~shene/COURSES/cs3621/NOTES/surface/bezier-properties.html)
stays within the convex hull of its poles. The requested frame spans
Z = 74 to 111 mm. In these three [shaded panels](../../../cad_inspection/shading.py)
the 37 mm height fits in 430 of 458 pixels. Including the border, the
lowest visible point is at Z = 92.5 − 229 × 37 / 430 ≈ 72.80 mm.
The first command checks every net for non-finite values, keeps every
patch whose highest pole can reach 71 mm after raising the sole and
builds these faces without sewing.

Use this cut only for the fixed side view. Check the visible limits again
if the framing or renderer changes. Shading and seams can differ from
the sewn skin. Turning a partial head exposes the missing faces.

The second command sews the complete skin. Both quick views omit the seat,
eye and ear cuts, raised details and socket. Check the third board for what
they change. The reports give the same three top heights to five decimal places
(103.78455, 106.07372 and 108.12609 mm). Another trim could change those
heights. Check the finished solid every time.

For negative controls in the scratch `skin.py`, set a pole to NaN on
a low patch, or lower every net by 200 mm just before `yield net`.
Both runs must stop without publishing an outline.

## Finish curved faces faster

Compare the shape methods with [CadQuery's free functions](https://cadquery.readthedocs.io/en/stable/free-func.html).
Check the cutters before grouping them. Here all six pairwise intersections
were empty and the smallest distance was 7.21 mm. Repeat that check if the
cutters move or grow.

Pass the grooves together as one compound to `cut`, then fuse the additions.
Keep the same tools, operation order and raised details. This changes both
the grouping and the boolean implementation. Results can depend on the
surfaces and the CadQuery version.

In [Sprig’s face builder](../../../model/squirrel_sprig/face.py), the
replacement for the final cut and join is small.

```python
import cadquery as cq
from cadquery.func import cut, fuse

def finish_face(body, grooves, lids, nose):
    recessed = cut(body, cq.Compound.makeCompound(grooves))
    return fuse(recessed, *lids, nose)
```

Run both versions in separate scratch copies.

```bash
set -eu
base=model/squirrel_sprig
pair=$(mktemp -d)
for mode in methods functions
do
  dir=$pair/$mode
  mkdir "$dir"
  cp "$base"/{body.py,brush.py,control.json,skin.py,face.py} "$dir/"
  if [ "$mode" = functions ]
  then
    sed -e '/^import cadquery as cq/a from cadquery.func import cut, fuse' \
        -e 's/return body.cut(\*grooves).fuse(\*lids, nose)/return fuse(cut(body, cq.Compound.makeCompound(grooves)), *lids, nose)/' \
        "$base/face.py" > "$dir/face.py"
    grep -q 'return fuse(cut(' "$dir/face.py"
  fi
  ./evaluate_model.py "$dir/body.py" --threads 1 --fresh --mesh --review \
    --report "$dir/report.json" --summary
done
cmp "$pair"/{methods,functions}/.execution/body.stl
cmp "$pair"/{methods,functions}/renders/scratch/body_review.png
```

Repeat with `z += t*7.5` and `z += t*13.0` in place of `z += t*10.4`
in both scratch copies of `face.py`. Reopen and compare the actual STEP
files. For these three pairs even their text matched after excluding the
creation timestamp in `FILE_NAME`. Compare mesh bytes and inspect the
review images. Keep the original hashes for all evidence. A faster boolean
that changes a seam, the solid count or a critical clearance needs a new
geometric check before use.

### Combine the two changes

In a new model, finish the common face before branching on socket size.
To try it here, put a copy of [sprig.py](sprig.py) next to each scratch
`face.py`. Insert this block before `from model import squirrel_sprig`
to verify the local builder loads before Sprig imports its siblings.

```python
from pathlib import Path
import face
if Path(face.__file__).resolve() != Path(__file__).resolve().with_name('face.py'):
    raise ValueError('Wrong face source')
```

Use `--threads 1 --fresh --inspect all` on each copy. Compare the three
images and the sheet. A run with `--mesh --review` added should export
the current body and show the three sections. For the four outside
views, run the body by itself.

## Qualify the selected design separately

Use the object-owned production entries in a disposable worktree. Repeat
[Cove's plate, exchange and decisions](../../../model/dental_duo/notes/repeat.md)
or [Sprig's complete studies](../../../model/squirrel_sprig/notes/print.md#repeat-the-studies)
and [decisions](../../../model/squirrel_sprig/notes/checks.md#repeat-the-decision).
Fresh files need their own evidence. Saved receipts only cover the exact
registered inputs. See the [timing method and limits](../../README.md#compare-cad-edits).
