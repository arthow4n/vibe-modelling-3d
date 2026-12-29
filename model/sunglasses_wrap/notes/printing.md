# Why the rear track has one sloping key

The first trial put a symmetric dovetail in the back wall. Orca warned
of a floating cantilever. The upper lip would have started in air.
The new [sloping key](key.svg) still hooks behind the lower lip.
The upper edge of the [socket](socket.svg) now grows out from the back wall.

![The upright socket. Read the green paths upwards from the two joined walls.](socket.svg)

Each [shield](shield.svg) prints the other way up. Its wide grooves narrow
towards the opening. The [matching ribs](rib.svg) grow from the soft sheet
on 45° flanks. Both shields and the casing have one closed end. A dry fit
has about 0.28 mm normal clearance on the sloping faces. Long TPU tracks
can drag. Do not force the sheet into a buckle.

The first short pull bar put the thumb on the outside of its radius.
The new bar reaches down to the base so you can hook a thumb under it.
That costs 4.6 mm of depth. Its underside now rises nearly 1 mm for each
mm inwards. Pull towards you with a slight lift. Check the grip and the
surface finish on the narrow trial.

## What to inspect

- The [button](button.svg) grows forward on a ramp. Look for an even
  underside. The [bar](pull.svg) needs a clean slope where a thumb can
  catch it. Check the [two loop arms](loop.svg) for incomplete layers.
- The [rear bend](rear-band.svg) has eight solid layers and the
  [front bend](front-band.svg) has six. Both print flat and continuous.
  The thinner front band reduces the force trying to peel the loop back off.
- In the [floor](floor.svg), [wall](wall.svg) and [shield pad](rib.svg),
  two 0.8 mm skins enclose a 0.4 mm air layer. Solid ties interrupt that
  gap. Inspect the smoothed faces for sharp strands.

OrcaSlicer 2.4.2 sliced [all four layouts](../README.md#print-one-pair-of-beds)
from STL with no notices or supports in the separate automatic probe.
Each STEP reopened as valid solids. Closed, oriented STL shells match in
placement and volume to within 0.002 mm and 0.008% in the
[exchange checks](../beds.json). These checks leave desktop STEP import
and physical performance open.

To reproduce, slice with `./evaluate_model.py`, the linked profiles,
`--slice-placement center --slice-keep-run` and one `--report` per layout.
Pass the four report paths to `./execute.py model/sunglasses_wrap/paths.py`
to check identity and redraw the sections.
