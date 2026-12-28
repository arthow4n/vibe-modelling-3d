# A shallower sunglasses box

**Unprinted design study.** Keep using [E](../sunglasses_case/notes/printing_and_design.md).
Its closure works, its hinges turn and the two [S16 liners](../sunglasses_case_liner/README.md)
fit. Here is what would make a second case worth printing.

![Same scale. Printed design E on the left, slimmer study on the right, from front, behind and above](envelope.webp)

The two shells hold the same space. The tan one on the left packs like a
**106 mm** deep box. The green one on the right aims for **96 mm**. The
rear pivots project 7.25 mm instead of 14.32. Two short springs beside
them aim to stop the lid before it lands on the fingers. Both halves print
flat together, with no rods or separate keeper. The trade is a much smaller bearing
and a catch that must spring open under the thumbs yet stay shut in a bag.

[**See the hands and the stop**](handling.md) · [Inside the new catch](catch.md) · [Earlier shapes](form.md) · [What failed on earlier prints](../sunglasses_case/notes/mechanism_history.md)

Both retain the specified 158 × 78 × 63 mm straight-wall interior with
7 mm plan corner radii. The liners leave 154.4 × 74.4 × 59.4 mm.
The folded frame is an original illustration of a demanding fit. The
recorded measurements describe the **box**. No scan of the glasses exists here.

<img src="loaded.webp" width="528" alt="The liner follows the walls around the corners. The catch and pivot stay outside the space for the folded arms and lenses.">

## Room to close

Let the frame settle into the base. Keep the high curve away from the
moving front edge if it is propped up. Never force the lid over a frame.

The [illustrated glasses](../../docs/objects/shades.mjs) rest on both rims
and one arm, tipping back about 7°. In the centre they clear the liner by
1.77 mm at the ends. Reverse the frame and the clearance holds.
Now prop the arms high so the frame tips **12° forward**. It still fits
inside with 0.94 mm to spare, but the passing lid would cut in by
**1.14 mm**. Turn it round and it clears. [Run the sweep](sweep.mjs)
with `node model/sunglasses_shell/sweep.mjs`. These are sample points
on one illustrative frame against the nominal liner extended to the seam.

## Print status and credits

[Case geometry](shell.py) and [flat layout](sunglasses_shell.py) for review.
The first Q2C slices put this version at about **223 g · 5 h 19**
and E at 216 g · 4 h 57 under the same [solid PETG process](../dental_cup/profiles/).
OrcaSlicer 2.4.2, 0.20 mm layers, 0.4 mm nozzle, without supports.
The automatic support probe proposed material under E's front loop,
none here. E has worked in practice. These are comparison estimates.
Check the smaller pivots, first fold and retention before printing a box.
[Printed case and files](../sunglasses_case/notes/printing_and_design.md).
Original design and images by OpenAI GPT-6 in Codex Cloud. Reasoning
effort unavailable. [Hand model credits](form.md#hands).
