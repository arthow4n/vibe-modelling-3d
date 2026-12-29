# Five short dental case locks under a repeated straight pull

After the lid catches, does the same control still let it go? This experiment
uses the delivered STEP samples. It keeps the clearance taken up by one tug
when the next operation begins. It also checks whether a round contact can
follow the external control. Both checks are conditional. Neither measures
effort or durability.

[Fixed operating tests](protocol.md) · [Parts, assumptions and exposure to
prior results](bindings.md) · [Run the experiment](trial.py)

## Predictions recorded before comparing the detailed print reports

The table shows lid travel in mm. The first number is the start of contact
with the intended catch. The second is travel to a supported stop, after
the control has moved on its bearing. Two fresh trials would repeat the first
column and hide this difference. The last column gives the minimum clearance
to other parts along the 6.5 mm radius gauge path. Negative means interference.

| Control | First tug | Second tug | Required local motion | Gauge margin |
| --- | --- | --- | --- | --- |
| Mini bolt | 0.45 → 0.70 | 0.70 → 0.70 | 1.05 mm tooth travel | −0.071 mm |
| R1a tab | 0.80 → 1.10 | 1.10 → 1.10 | 0.276 mm outward at full play | +3.00 mm |
| Short wheel | 0.80 → 1.00 | 1.00 → 1.00 | 0.352 mm peak radial relief | +3.56 mm |
| Tall wheel | 0.80 → 1.00 | 1.00 → 1.00 | 0.352 mm peak radial relief | +3.56 mm |
| B1 yoke | 0.30 → 0.78 | 0.78 → 0.78 | 0.659 mm peak local spread | +7.38 mm |

**B1, first unload and unlock.** Both ledges catch. The yoke takes up
0.484 mm against the cap rails. On the first lock each detent needs
0.200 mm spread and returns to zero. Retaining that vertical shift leaves
0.634 mm required at rest, peaking at 0.659 mm on the return stroke.
The arms would need to remain spread or the yoke would have to move back
on its guides. Full recovery is **unresolved**. This is a risk to check,
not evidence that the actual part sticks.

All five guided sequences reached full separation twice under the stated
contact assumptions. The two wheels gave indistinguishable contact and
access results. This method predicts no difference in straight guide fit
or success between those two nominal models. The mini is the only one with
a blocked round gauge. No candidate has an established hand effort.

**Mini, first lock.** The rigid gauge meets the window. Moving the slider
0.25 mm inward or outward changes the margin to −0.257 or +0.120 mm.
An inward push cannot be assumed to keep the bolt at its outward limit.
A 5 mm radius clears even in the inward position. An 8 mm radius hits even
in the outward position. This flags a purchase risk while leaving soft
contact and regripping open. Keep the guided motion result separate.

**R1a, first tug.** The hub rises 0.30 mm on the shaft. Its edge needs
0.276 mm of outward motion at the sloping stop. The nominal 0.30 mm at
the head allows that shift. If it stays up, it also clears the 0.20 mm
bump on the next turn. Losing this optional cue need not defeat retention.

**Both wheels.** The first turn needs 0.350 mm local radial relief. Once
the tug takes up the journal clearance, the peak becomes about 0.352 mm.
These are displacement demands. No holding torque or recovery force follows
from them alone.

## Reproduce

From the repository root at this branch, run

```sh
./execute.py --threads 1 examples/closure_trial/trial.py
```

Read each line of JSON. `complete_conditional_path` covers the guided
sequence only. Read `gauge` separately. Each event records the lid height,
stroke from LOCK and retained play before and after the operation.
`flex_mm` gives start, peak and end displacement. First-touch estimates
from triangulation locate places to check on the native solids. A null
estimate means the projections miss. Poses are sampled at most 3° or
0.5 mm apart in a control stroke. The lid check samples the ends, guide
and contact transitions. A 0.02 mm attempted overtravel confirms contact
opposes motion. The 1e−5 mm and 1e−6 mm³ numerical checks address roundoff.

The run challenges each completed sequence with a missing second cycle
and two copies of the first cycle. It also cuts the swivel nose off an
in-memory copy. That control must fail on the tug. No model is written.

## Historical checks

Each original check reran against a separate archive. All five result
files matched the repository receipts byte for byte. The mini used its
historical locked environment. The other four used their archived model
sources with the shared execution and geometry code at 15911be. The
fastener check used the original STEP files too. The replacement screw
belongs with the tall wheel. Testing its superseded M6 screw would answer
a different question.

| Sample | Historical check and result |
| --- | --- |
| [Mini](https://github.com/arthow4n/vibe-modelling-3d/blob/3912bf26139794a332db52925b6f00b5dd11bf41/model/dental_travel_case/notes/inset_mini/verification.json) | Three CAD groups passed with prescribed bends. Physical operation was UNKNOWN. |
| [Tab](https://github.com/arthow4n/vibe-modelling-3d/blob/8a282712a9c1a8e82d42d916293eb6fc1d33caac/model/dental_travel_case/notes/rotary_r1/cad.json) | Passed 19 turn poses, 27 capture witnesses, withdrawal and a missing-nose control. |
| [Short wheel](https://github.com/arthow4n/vibe-modelling-3d/blob/4caea0c6778ece29bb30c93c92331c4734f70d69/model/dental_travel_case/notes/quick_rotary/cad.json) | Passed guide, contact, capture, short-shell and rounded-seat checks. |
| [Tall wheel](https://github.com/arthow4n/vibe-modelling-3d/blob/11ea5e5762eda0c6af79c92d8d0a5738a9d71f73/model/dental_travel_case/notes/printed_fasteners/cad.json) | Passed thread checks and indexed sample motion including clearance, detent and guide play. |
| [B1](https://github.com/arthow4n/vibe-modelling-3d/blob/e5673cf85f795c67f318dec131b9b293e1814c1e/model/dental_travel_case/notes/slider_b/cad.json) | Passed both ledges, 11 slider poses, stops and withdrawal at three slider offsets. |
