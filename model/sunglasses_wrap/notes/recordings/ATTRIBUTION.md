# Camera stills of people opening tea cartons

Rao Fu, Dingxi Zhang, Alex Jiang, Wanjia Fu, Austin Funk, Daniel Ritchie
and Srinath Sridhar, [GigaHands, A Massive Annotated Dataset of Bimanual
Hand Activities](https://arxiv.org/abs/2412.04244), CVPR 2025.
[Authors' terms](https://github.com/brown-ivl/GigaHands#license) ·
[Dataset revision](https://huggingface.co/datasets/freddie007/GigaHands/tree/0908ac4be5688d8c5c881807348e872c3e67cba9)
· [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

These fourteen JPEGs and related measurements are included for
noncommercial study of the gestures. Keep the credit, source, changes
and licence with them. No endorsement or warranty is implied. Other
rights may apply. The model geometry has its own terms.

## Find the moment

The [manifest](sources.json) lists the original camera MP4 in
`multiview_rgb_vids`, byte range in its session archive, SHA-256,
zero-based frames and crop rectangle in original pixels (left, top,
width, height). For example `036-3-030_cam1-69.jpg` is p036-tea,
sequence 003, brics-odroid-030_cam1, frame 69. The stills are decoded,
cropped to the task, resized to 480 pixels wide and JPEG encoded.
Colour comes from the capture. There are no synthetic views or inferred
hands in these JPEGs. Look for the repeated carton, fingers and rings
from above and below, the lighting rig and the transparent work surface.
The [paired views](../comparison.md) identify the separate simulations.

The measurements come from the corresponding `hand_poses` archives,
using the authors' triangulated right-hand landmarks. The script matches
the chosen frame IDs, then uses medians over five frames. Camera
occlusion, landmark estimates and the model's shorter hand all matter.

With curl and ffmpeg available, from the repository root run

```sh
./execute.py model/sunglasses_wrap/observe.py /tmp/cartons --download
./execute.py model/sunglasses_wrap/observe.py /tmp/cartons --frames
```

The first command retrieves about 143 MiB. It checks every input before
reporting measurements. Alternatively put the files listed by
[inputs()](../../../../examples/fit/recordings.py) in a local directory and omit `--download`.
The second command regenerates the JPEGs in this directory. Different
ffmpeg builds may encode different bytes. The ordinary review check
needs neither the network nor these raw recordings.
