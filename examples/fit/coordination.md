# Do the fingers move together?

Use this as a preference while fitting and a reason to take another look.
It can catch an isolated rigid finger in a curled hand. It cannot see the
thumb, the wrist, which object moved or the reason for the gesture.
[Two plausible presses score well, and so does a hand inside the bottle](pump.md).

## An experiment with held-out people

The [reproduction script](coordination.py) compares three simple ways
to flag unusual combinations of eight finger angles. In each column the
threshold is the 99th percentile on a separate calibration group.
Numbers are frames **above** that threshold. Fewer is better in the
recorded rows. More is useful in the two stress tests.

| Tasks and input | Frames | Adjacent differences | Nearest recorded pose | Covariance |
| --- | ---: | ---: | ---: | ---: |
| Familiar, recorded | 1,800 | 18 | 12 | 49 |
| Familiar, fingers shuffled | 1,800 | 839 | 854 | 1,101 |
| Familiar, one finger at endpoints | 1,800 | 1,295 | 1,409 | 1,573 |
| New, recorded | 600 | 0 | 0 | 0 |
| New, fingers shuffled | 600 | 85 | 104 | 245 |
| New, one finger at endpoints | 600 | 466 | 494 | 555 |

Shuffling independently permutes the four fingers across frames in a
test group, preserving each finger's own MCP and PIP pair. The other
test sets both angles of one randomly chosen finger to 0° or both to
90°. Some combinations could occur in real life. Neither test labels
a posture impossible. Frames from one recording are correlated. These
are descriptive counts on two held-out people, with no uncertainty
estimate for the owner's hands.

The **adjacent** score is the Euclidean length of the six differences
between neighbouring fingers. The **nearest** score is distance to the
closest training row. Both flag fewer recorded poses. **Covariance**
uses the distance from the training mean after whitening by the
training covariance. It detects more disruptions and needs only the
[small aggregate](coordination.json) for a smooth fitting penalty.
It can miss a strange but coordinated pose or discourage an intentional
gesture like pointing. A strong constraint would discard real grips.

## Propose a shape before testing it

`Coordination().suggest(q, ['ring', 'little'])` holds the active fingers,
arm, spread and distal bends fixed. It fills only the named MCP and PIP
angles by minimising the same covariance cost. Use the result as a seed.
Check the joint bounds and retest the skin, nails and nearby mechanism
before using any of it. For example, some of the suggested bend of the
wrap index helped on approach, but its active guide still needs a
[separate fit on the flank](../../model/sunglasses_slide/action.mjs).

How much does that help? Hide one finger at a time on the same two
held-out people. Predict the two missing channels from the training
mean, the adjacent finger or mean of the two neighbours, or the other
three fingers together. The numbers are mean absolute errors in degrees
over both channels, before collision checks.

| Missing finger | Familiar, mean | Neighbours | Conditional | New, mean | Neighbours | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Index | 15.42 | 9.30 | 6.99 | 11.98 | 10.24 | 7.11 |
| Middle | 12.97 | 6.64 | 5.16 | 8.35 | 4.88 | 3.15 |
| Ring | 16.27 | 6.57 | 5.65 | 13.06 | 4.97 | 5.19 |
| Little | 15.10 | 9.74 | 6.98 | 11.68 | 8.47 | 5.24 |

The conditional proposal improved on neighbours in seven comparisons.
For the ring finger on the two new tasks the simpler estimate did
slightly better. These measurements describe prediction of glove
channels within the dataset. A finger reaching around a shield or
holding a switch may need to move independently.

## What was measured

[Reach&Grasp v1.0, IIT Dataverse](https://doi.org/10.48557/L6OWMM),
22 January 2025, by Dario Di Domenico, Inna Forsiuk, Simon Müller-Cleve,
Simone Tanzarella, Florencia Garro, Andrea Marinelli, Michele Canepa,
Matteo Laffranchi, Michela Chiappalone, Chiara Bartolozzi,
Lorenzo De Michieli, Nicolò Boccardo and Marianna Semprini.
[Study and instrument description](https://www.nature.com/articles/s41597-025-04552-5).
Data and derived statistics under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Changes here include channel selection, sampling, aggregation, model
fitting and artificial perturbations. No raw glove rows are included.

- Right CyberGlove, 100 Hz, degrees. Use MCP then PIP for index through
  little. The channel file calls the ring base `RingMIJ`. This uses
  columns 5, 6, 7, 8, 10, 11, 13 and 14 counting time as column 0.
- Take 150 uniformly spaced rows including endpoints from each file.
  Keep rest and transition frames. Fit on people 01–06, tasks `HO`,
  `HC`, `ReaCyl`, `ReaSph`, `Trid` and `Screw`, 5,250 frames.
  Person 03 has no `ReaCyl` glove CSV in the release.
  Calibrate on 07–08. Evaluate on 09–10, then the same two people on
  `EatFruit` and `Pour`, absent from training and calibration.
- `Coordination.score(q)` takes the 27 independent MyoArm angles in
  radians. Inspect above **6.76**. This compares glove flexion with
  model flexion, an approximation even on the right. Applying it on
  the left assumes symmetry. Do not equate glove zero, joint axes,
  skin motion, loading or hand size across subjects and rigs.
  [Manipulation measurements by Roda-Sales and colleagues](https://peerj.com/articles/14051/)
  are a further reason to keep distal flexion independent.

## Reproduce the numbers

Download the original `*_acq-cyberglove_motion.csv` files named by
[files()](coordination.py) from the
[release](https://doi.org/10.48557/L6OWMM) into one local directory.
Use the [authors' download instructions](https://github.com/DarioDiDomenico/SData_ReachGrasp#how-to-download-the-dataset).
Keep the data outside Git. Run from the repository root.

```sh
./execute.py examples/fit/coordination.py /path/to/csv
```

The fit includes a digest over filenames and original file digests.
It stops on a difference from the committed aggregate. Normal fitting
and review checks use the aggregate offline.
