# Camera stills of screw-cap opening

Rao Fu, Dingxi Zhang, Alex Jiang, Wanjia Fu, Austin Funk, Daniel Ritchie
and Srinath Sridhar, [GigaHands, A Massive Annotated Dataset of Bimanual
Hand Activities](https://arxiv.org/abs/2412.04244), CVPR 2025.
[Authors' licence](https://github.com/brown-ivl/GigaHands#license) ·
[Dataset revision](https://huggingface.co/datasets/freddie007/GigaHands/tree/0908ac4be5688d8c5c881807348e872c3e67cba9) ·
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

These 17 JPEGs and the corresponding measurements are for noncommercial
study. Keep the credit, source, licence and modifications with them.
No endorsement or warranty is implied. Other rights may apply.

## Find the source and repeat the measurement

The [manifest](sources.json) identifies four original camera movies in
`multiview_rgb_vids`. It gives each archive member, byte offset, length,
SHA-256, frame indices and crop in original pixels (left, top, width,
height). For instance `036-12-009_cam1-56.jpg` identifies person 036,
tea sequence 012, camera brics-odroid-009_cam1 and zero-based frame 56.
The [annotations](https://huggingface.co/datasets/freddie007/GigaHands/blob/0908ac4be5688d8c5c881807348e872c3e67cba9/annotations_v2.jsonl)
describe unscrewing a cream container. The cap can be seen leaving the
container in the recording.

The JPEGs are decoded camera frames, cropped, resized to 480 pixels wide
and re-encoded. Colour is from the cameras. Look for the same green mug,
clear vessel, patterned cuff and lighting rig from different sides of 036.
Estimates of hand motion use the separate `hand_poses` archives and their
chosen frame numbers. The [WebP views](../turn.md) come from the simulated
arms and pod geometry. No reconstructed or generated hand was substituted
in a recording.

Run from the repository root with curl and ffmpeg available.

```sh
./execute.py model/dental_pods/observe.py /tmp/cap-study --download
./execute.py model/dental_pods/observe.py /tmp/cap-study --frames
```

The first command fetches about 88 MiB and checks every source digest.
For a local copy use the names from [inputs](../../../../examples/fit/recordings.py)
and omit `--download`. The second command updates these crops. ffmpeg
versions can differ in encoding. The pose study itself works offline
without the raw clips.
