# Alternate case with two thumb shelves

[**Turn the case over**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html) · [**Guide the lid**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#open) · [**Lift the glasses**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#take) · [**Compare with E**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#compare)

**Unprinted prototype · keep using [E](../sunglasses_case/notes/printing_and_design.md).**
For smaller hinges alone, [keep E’s latch](README.md). To try this
alternate opening, start with the [fold trial](print.md). The printed E and its [S16 liners](../sunglasses_case_liner/README.md)
already work well. Secure closure and lid support have to earn a change.

[Trial STEP](fold_trial.step) · [Full case STEP](sunglasses_shell.step) · [Both STLs, sources and Q2C setup](print.md) · [Loads and limits](support.md)

![E with smaller hinges and the alternate front](envelope.webp)

The two shells hold the same space. E with smaller hinges on the left is
**98.75 mm** deep. The alternate box on the right takes **96 mm**. The
rear pivots project 7.25 mm instead of 14.32. Two stops project
7.37 mm and aim to keep the lid off the backs of the fingers. Both halves print
flat together, with no rods or separate keeper. The trade is a much smaller bearing
and a catch that must spring open under the thumbs yet stay shut in a bag.

[**See the hands and the stop**](handling.md) · [Inside the new catch](catch.md) · [Guarded buttons and a sudden pull](fronts.md) · [Thumb pressure](pressure.md) · [Earlier shapes](form.md) · [What failed on earlier prints](../sunglasses_case/notes/mechanism_history.md)

Both retain the specified 158 × 78 × 63 mm straight-wall interior with
7 mm plan corner radii. The liners leave 154.4 × 74.4 × 59.4 mm.
The folded frame is an original illustration of a demanding fit. The
recorded measurements describe the **box**. No scan of the glasses exists here.

<img src="../../docs/images/sunglasses/inside.webp" width="528" alt="The liner follows the walls around the corners. The catch and pivot stay outside the space for the folded arms and lenses.">

## Room to close

[**Move the lid through the tight spot**](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-shell.html#fit)

Cup the base. Spread the two offset lips with the thumbs. Guide the lid
upright. [Grip the upper rim](handling.md#pick-up-the-glasses) near the bridge.
To put it back, fold the arms and
let the frame settle into the base. Keep the high curve away from the
moving front edge if it is propped up. Never force the lid over a frame.

The [illustrated glasses](../../docs/objects/shades.mjs) rest on both rims
and one arm, tipping back about 7°. In the centre they clear the liner by
1.77 mm at the ends. Reverse the frame and the clearance holds.
Now prop the arms high so the frame tips **12° forward**. It still fits
inside with 0.94 mm to spare, but the passing lid would cut in by
**1.14 mm**. Turn it round and it clears. [Run the sweep](sweep.mjs)
with `node model/sunglasses_shell/sweep.mjs`. These are sample points
on one illustrative frame against the nominal liner extended to the seam.
The propped frame also crosses the reopened liner mesh with its real
setback and assumed pivot movement from 4° to 15° in 1° steps.

## Print status and credits

| Item | Printed | What remains |
| --- | --- | --- |
| [Fold trial](print.md) | No | First fold, spring condition and deliberate release. |
| [Full case](print.md) | No | Grip, lid balance, security, frame fit and handling in use. |

[Case geometry](shell.py) · [Flat layout](sunglasses_shell.py) · [Reopened layouts and slicing record](beds.json).
OrcaSlicer 2.4.2 estimates **200 g · 5 h 04** for this box and 191 g ·
4 h 42 for E under the same [PETG process](profiles/).
The automatic support probe proposed material under E's front loop,
none here. E has worked in practice. These are comparison estimates.

[Printed case and files](../sunglasses_case/notes/printing_and_design.md).
Original design and images by OpenAI GPT-6 in Codex Cloud. Reasoning
effort unavailable. [Hand model credits](form.md#hands).
