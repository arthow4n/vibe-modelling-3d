# Where the sliding roof needs a print check

OrcaSlicer 2.4.2 sliced the [three centred layouts](../README.md#which-plate-to-print)
from STL. The [exchange receipts](../beds.json) record the exact input and
profile hashes. Each STEP reopened with two valid solids. The STL shells
are closed and oriented. The largest relative volume difference is under
0.005%. This checks the exchange files independently of Orca’s desktop
STEP importer. A desktop import and physical prints remain unverified.

## Why leave the grooves unsupported?

The separate automatic support probe put interface only under the
two grooves on both PETG plates. On the full plate that is within
X ±17.19 mm, Y 136.42–152.60 and Z 1.0–1.6 in the STL frame.
On the trial it moves 66 mm towards the bed front. The intended print
crosses the short direction. Of the bridge strokes crossing each centreline,
the 86 at Z 1.8 span at most 5.20 mm of open air and the 108 at Z 2.0
span at most 8.00 mm against the preceding layer. The slicer still asks
for review. A loose strand could catch a thumb. Inspect the trial before
printing the long roof.

![Section through both blind grooves in print orientation](grip.svg)

The [fixed bead](rail.svg) builds out on a slope. The [flexing leg](root.svg)
is continuous through its root. The [tooth](tooth.svg) grows inward from
the leg. A good-looking path can still split across layers on the first
pass over the rear stops.

## Keep the skins

The [cup floor](floor.svg), [wall](wall.svg) and [roof pad](pad.svg)
show where the two 0.8 mm skins enclose a 0.4 mm gap. The cup corners and
the changing slope at the front stay solid. The TPU probe generated no
supports. Check the faces that touch the glasses for rough spots.

To repeat, use the [plate settings](../README.md#which-plate-to-print) with
`./evaluate_model.py`, `--slice-placement center --slice-keep-run` and
one `--report` per plate. Run `./execute.py model/sunglasses_slide/paths.py`
with the three report paths. It checks mesh and G-code identity and
redraws these sections from the retained print paths.
