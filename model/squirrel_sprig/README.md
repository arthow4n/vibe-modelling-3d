# Sprig · A listening squirrel

One paw hangs lower as the squirrel turns towards a sound. The tail rises from the hip in one continuous curve. Its narrow waist bends. The whole brush slides out along a hidden slope, leaving the feet and body together.

![Sprig in one colour, with daylight between the brush and the back](../../docs/images/sprig/hero.webp)

**Study only · DENY. Do not print.** The new shape is open for visual review. The hand study failed to find a clear grip, some supported surfaces still have open spans, and the margin at the socket mouth is too small to trust on a real machine.

[Turn the figure](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-sprig.html#listen) ·
[How to use](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-sprig.html#listen&play=use) ·
[Compare the ten forms](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-sprig.html#compare) ·
[Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-sprig-89c125090a7f.html#play=all) ·
[Inspect step](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-sprig-89c125090a7f.html#view=seat&sample=11&inside=1)

**On a feature branch** the workshop links above await publication on Pages. Open the [portable reader](../../docs/reviews/squirrel-sprig.html) on GitHub, choose **Download raw file** and open the saved HTML in a browser. The reader includes the model, comparison and assembly. The [separate assembly](../../docs/reviews/squirrel-sprig-89c125090a7f.html) also works as a standalone download.

## Look from the front

Drag to turn the model. Compare **Sprig · final** with **Eddy**, then choose **Front**. The drinking pose has a long, attractive diagonal, but loses the eyes down by the table. The seated pose keeps the chin and both wrists visible. Much of the tail hides behind the head from this angle. Turn a little towards the side to see the gap open. The [animal photographs, sculpture references and nine earlier studies](notes/form.md) show how the choice developed.

![Side, front and three-quarter views from the actual STEP pair](../../docs/images/sprig/final.webp)

## Try the movement on screen

**How to use** starts with the assembled figure. **Fold**, **Open**, **Let go**, **Remove** and **Refit** jump to the end of each action. Drag the slider to inspect any intermediate pose. **Play this step** replays one action. Pause and turn the figure, **Mark** a surface or add numbered **Draw** notes. **Video** exports a silent, captioned MP4 on supported browsers.

| Fold towards the ears | Rest upright | Open away from the back |
| --- | --- | --- |
| ![Folded](../../docs/images/sprig/tuck.webp) | ![Upright](../../docs/images/sprig/profile.webp) | ![Open](../../docs/images/sprig/open.webp) |

The tip travels about 24 mm horizontally. The guide moves the tail back to upright by hand. Spring return, friction and spontaneous movement are untested. The figure can tip if the body is left free during a bend. [See the force and balance checks](notes/load.md).

## First assembly

[Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-sprig-89c125090a7f.html#play=all) starts with two loose parts. [Inspect step](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-sprig-89c125090a7f.html#view=seat&sample=11&inside=1) makes the hip translucent with 14 mm of travel left.

| Loose pieces | Ridge up, stem partway in | Seated |
| --- | --- | --- |
| ![Loose brush and body](../../docs/images/sprig/free.webp) | ![Ridge and taper](../../docs/images/sprig/piloted.webp) | ![Hidden stem](../../docs/images/sprig/seated.webp) |

The intended grip steadies the shoulders with one hand and takes the thick sweep of the tail with the other. The peaked edge faces upwards. The stem slides down and in at 34° until the inner end seats. Stop if it catches. Let the tail take its own weight before releasing the shoulders. To remove it, support both pieces and lift back along the same slope. There is no latch. Do not lift the figure by its tail. [The hand study](notes/handling.md) explains why the animation omits hands.

## Print status

The assembled figure is approximately 102 × 50 × 115 mm. Each study file contains one curved solid in its own bed orientation. No extra hardware, glue or stand is intended. The estimates below came from two actual QIDI Q2C 0.4 mm CLI slices of matching meshes. The [print study](notes/print.md) includes support comparisons, temperatures, exact input hashes and what remains uncertain.

| Item | Report | Files and estimated job | Open question |
| --- | --- | --- | --- |
| Separate trial | None proposed | No trial files | A short stem cannot establish full-tail stability. |
| Whole figure | No physical report | [PETG body STEP](body.step), 26.99 g, 1 h 54 min · [TPU 95A tail STEP](tail.step), 11.08 g, 27 min | Can the supports come away cleanly, the brush move without binding, stay up and return without taking a set? |

The selected trees leave the guide free of support. A 2.55 mm run remains under a forepaw. At the mouth, two approximate strand shapes give as little as 0.085 and 0.006 mm transverse clearance. Gravity seats an ideal rigid key. Adding just 0.10 mm to its clearance makes that retention check inconclusive. The [acceptance command](verification.py) keeps this study at **DENY**. [Check the result and its limits](notes/checks.md).

[Body](body.py) · [Surface construction](skin.py) · [Head](face.py) · [Tail](tail.py) · [Brush and fit](brush.py) · [First assembly](assembly_guide.py) · [Product brief](notes/brief.md)

Designed in OpenAI Codex Cloud with the GPT-6 family. The exact model variant and reasoning effort were unavailable. The owner supplied the product direction. No additional design agents worked on Sprig. Credits for the referenced work appear in [the form study](notes/form.md), [hand placement](notes/handling.md) and [repository licences](../../README.md#licensing).
