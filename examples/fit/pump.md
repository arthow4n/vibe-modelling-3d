# Which finger would press the pump?

**Both a thumb press and an index press occurred.** A collision-free
thumb press in our first trial still held the palm about 51° away from
a comparison recording. Giving the solver an observed palm direction
and a starting shape for the other fingers brought that difference to
14°. It still leaves the hand more open next to the button.

This is a test of the [hand workflow](motion.md) on a different action.
The square pump is a test fixture. It has no print files. The photographs
show people wearing tracking gloves, including the black hardware on
the backs of the hands. The orange heads and blue bottles are simulations.
The matches are by event. Camera perspective, hand size, stroke and time
are different.

## Approach, load and release

| Recorded human, BrainCo, CC BY 4.0 | Simulated right hand, same view direction across steps |
| --- | --- |
| ![Episode 0, image 122. The open right hand reaches in from the right.](pump/recorded-0-122.jpg) | ![Before the head moves. The thumb and little finger are clear.](pump/approach.webp) |
| ![Episode 0, image 144. The gloved hand rolls over the head and the fingers extend past it.](pump/recorded-0-144.jpg) | ![On the last millimetre of the stroke. The thumb bears on the head, other fingers pass behind.](pump/thumb.webp) |
| ![Episode 3, image 135. A repeated press keeps the fingers gathered.](pump/recorded-3-135.jpg) | ![Same simulated load from the palm side showing separation at the other fingers.](pump/thumb-side.webp) |

At first approach the person has the fingers together and the thumb
out. The test hand has already taken its loaded shape. A low diagonal
approach caught the little finger on the bottle **before** the thumb
arrived. The test retains that failure. A higher arc clears it. During
the push the real glove hides the thumb from above. Its leading taxels,
rather than the silhouette, identify which part of the hand bears down.
The model's other fingers curve farther apart. The orientation constraint
leaves rotation about vertical free.

| Second view of the load | After the load |
| --- | --- |
| ![Original right wrist camera JPEG. The bottle is below the four free fingers. The thumb is partly hidden.](pump/recorded-wrist.jpg) | ![Episode 0, image 163. Hand off the raised plunger.](pump/recorded-0-163.jpg) |

The right wrist camera at 4.788 s shows space by the four fingers but
also hides some of the thumb. In episode 0 the summed thumb signal
exceeds 0.5 N from about 4.596 to 4.993 s. At frame 163 the hand is
away. The simulated part stops depressed. There is no measured spring
or simulated upstroke. To show a return, either keep a reacting hand
or demonstrate the [passive motion independently](../../tests/test_hinge_release.py).

## What the fit changed

| A point reaches the head | Surface and joint checks also pass |
| --- | --- |
| ![Rejected point fit. The head intersects the thumb and the bottle intersects a finger.](pump/through.webp) | ![Feasible comparison pose, with more curl and a nearly edge-on palm.](pump/unobserved.webp) |

The left image has 28 intersecting skin and head triangle pairs.
Both images meet the joint ranges and fall below the
[finger coordination flag](coordination.md). The right image also has
the correct loaded pad and no detected collision. Keep it as a feasible
alternative. It matches the recorded thumb strategy less closely.

- **Fit** from episodes 0, 1 and 2 at peak right thumb signal.
  Thumb sensor sums were 8.73, 1.89 and 4.46 N at 4.787, 4.800 and
  4.890 s. At those peaks, all but rounding was on the distal segment.
  The other right fingers together registered at most 0.02 N in these
  trials. These are glove readings, with unknown calibration error.
- **Compare** with episode 3, held out of the fit. Its thumb peak was
  5.46 N at 4.512 s. The angle between world-up vectors expressed in
  the two palm frames fell from **51.0° to 14.4°**. Mean absolute
  difference over 12 finger descriptors fell from **16.4° to 3.2°**.
  Each non-thumb finger contributes two directions of its MCP-to-DIP
  chord and an unsigned bend at the PIP. The comparison uses the nearest
  joint and palm timestamps. We do not know whether repetitions are
  different people.
- **Transfer cautiously.** The glove and the simulated hand have
  different dimensions. Build a palm frame from the wrist toward the
  middle knuckle and across from little to index. Use fixed MPR bases
  for this frame on the glove, whose MCP centres are offset. Use the
  actual MCP, PIP and DIP centres for the finger segments. The
  [shape fit](posture.py) sets starting angles. [PalmTarget](contact_pose.py)
  keeps vertical within an illustrative 6° of the first three trials'
  mean. Neither that angle nor this test's regression margins are
  thresholds for human comfort.

## Challenge the choice with other recordings

After comparing the first four, sample every 40th episode from 20
to 180. Keep the alternative strategies. A thumb-only rule inferred
from the first four would miss four of these five.

| Two observations | What to keep or reconsider |
| --- | --- |
| ![Episode 20, image 142, a thumb press.](pump/recorded-20-142.jpg) ![Episode 60, image 169, a right index press with the left hand nearby.](pump/recorded-60-169.jpg) | The thumb repeats in 20. In 60 the right index bears on top and the left hand comes close to the nozzle. That matters if the next step is to catch soap. The pictures do not establish that the left hand braces the bottle. |
| ![Episode 100, image 231, index above the head.](pump/recorded-100-231.jpg) | ![Alternative index simulation with thumb clear of the lower bottle.](pump/index.webp) |
| ![Episode 140, image 100. Two fingers over the head.](pump/recorded-140-100.jpg) ![Episode 180, image 68. Left hand remains on the table.](pump/recorded-180-68.jpg) | ![Simulated index press from the side. The thumb reaches down by the bottle.](pump/index-side.webp) |

The alternative takes its starting palm direction from 60. The same
hand and bottle can press with the index. The thumb now passes close
beside the bottle, with less room to change grip. The angle to 100 is
about 27°. The index dominates in 140 and 180 but the middle finger
also registers appreciably during each trial. The single-pad simulation
doesn't reproduce that load sharing or the second hand. A different
nozzle, occupied hand or need to steady a light bottle could change
the better choice. Neither version establishes who would prefer it.

## Reproduce the comparison

[Solver and native replay](../../tests/test_contact_pose.py) ·
[Actual meshes, action and deliberate failures](../../tests/pump.mjs)

```sh
uv run --locked python -m pytest -q -s tests/test_contact_pose.py
./execute.py --threads 1 tests/test_contact_pose.py
```

The second command regenerates the seven simulated WebP views from
the same poses using the [review rasteriser](../../docs/objects/orbit.mjs).
The assumed upright setup has its neutral shoulder midpoint 395 mm
behind and 220 mm above the base. The 36 × 30 mm plunger moves 6 mm.
The central 8 × 8 mm square is a **test target**. In each of 19 poses
per version, check the hand, wrist and arm against the bottle, stem and
head and replay the anatomy. The stationary bottle rests on a plane.
Six loaded steps have an inward normal push, under 0.081 mm initial
pad gap and under 0.001 mm relative travel per step. Allow 0.10 mm
of local closure. Other distal patches stay at least 11.55 mm away
in the thumb sequence and 2.66 mm in the index sequence. A 6 mm shift
of the target still gives contact on the same broad face. The test
must reject it. These samples cannot prove continuous clearance or
dispensing force.

### Camera and sensor provenance

**BrainCo CoMaR RevoHuman, by BrainCo**, licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Dataset card and layout](https://huggingface.co/datasets/BrainCoTech/BrainCo-CoMaR-RevoHuman/blob/a7cfe4e2ec73988cba0d1c50654521b5771dbf10/README.md) ·
[Original episodes](https://huggingface.co/datasets/BrainCoTech/BrainCo-CoMaR-RevoHuman/tree/a7cfe4e2ec73988cba0d1c50654521b5771dbf10/revohuman/press_soap_pump_once) ·
[Glove calibration](https://huggingface.co/datasets/BrainCoTech/BrainCo-CoMaR-RevoHuman/blob/a7cfe4e2ec73988cba0d1c50654521b5771dbf10/hand_model/41f875bf/urdf/hands.urdf)

[Source hashes](pump/source.json) identify nine MCAP files and
`hands.urdf` at that revision. Put them in a single directory outside
Git. [The extraction script](pump/observe.py) checks the bytes before
reading the original ROS 2 streams. Normal fitting works offline
without these files.

```sh
./execute.py --threads 1 examples/fit/pump/observe.py /path/to/recordings --frames
```

`recorded-episode-frame.jpg` files are crops of zero-based frames of
`/ego_e6/left/image_raw/h264` decoded with FFmpeg and re-encoded as
JPEG. `recorded-wrist.jpg` is the original `/camera/rgb2/image_raw/compressed`
payload. The derived measurements combine `/revohuman/pair/tactile_right`,
`/revohuman/pair/joint_states` and `/eef/right/pose_world`. The camera
records a gloved person. The kinematics are estimates, separate from the
images. The measurements and camera extracts retain CC BY 4.0. The
[hand model credits](../../README.md#hand-models-in-interactive-reviews)
cover the simulation.

Study and software by GPT-6 in Codex Cloud (OpenAI). Reasoning effort unknown.
