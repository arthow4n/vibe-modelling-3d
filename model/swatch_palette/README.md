# Swatch palette

[**Try the pickup in 3D**](https://arthow4n.github.io/vibe-modelling-3d/reviews/palette.html#view=lift-01) · [Frame only](https://arthow4n.github.io/vibe-modelling-3d/reviews/palette.html#view=frame) · [Assembled view](https://arthow4n.github.io/vibe-modelling-3d/images/palette.png)

Put three [80 × 50 mm cards](../filament_archive_swatch/README.md) together
on a desk. Move them together from white to dark paper. Keep all fifteen
thin patches over open air. To take the middle sample, press its back edge
and slip a thumb underneath the raised front.

**C is the first prototype.** One frame lets each sample act as its own
lever. A wider scoop in the middle admits the thumb all the way to the
solid strip behind the thin patches. B is the fall-back if pickup needs a
second hand or the card slides off. Keep the archive box for storage.

### Build and use

[Python](swatch_palette.py) · [STEP](https://arthow4n.github.io/vibe-modelling-3d/files/swatch_palette.step) [STL](https://arthow4n.github.io/vibe-modelling-3d/files/swatch_palette.stl)
· [Build status](https://github.com/arthow4n/vibe-modelling-3d/actions/workflows/pages.yml)

Print the frame flat as supplied. Start with PETG on the Q2C, 0.4 mm
nozzle, 0.2 mm layers, two walls, 7% adaptive cubic, supports off. Centre
the 258 × 60 mm footprint and leave room for a brim up to 5 mm. There is
no assembly. Use three existing cards. Place each with its notch on the
right and the row of five patches nearest you. Put the whole frame over
a dark or light surface, then slide it onto the other field in the same light.

In the [pickup](https://arthow4n.github.io/vibe-modelling-3d/reviews/palette.html#view=lift-01), press Play.
Watch the load on the back of the card. The thumb moves into the scoop
and the index finger closes from above. Try [letting go](https://arthow4n.github.io/vibe-modelling-3d/reviews/palette.html#view=return-01)
and pressing [too far forward](https://arthow4n.github.io/vibe-modelling-3d/reviews/palette.html#view=miss-01).
The [contact model](pickup_trial.py) gives each card six free degrees of
freedom. Three force-limited guides drive round tips. The tray is stationary.
The reference card geometry supplies inertia scaled to a 9.2 g sample. Flat
contact patches approximate the actual lands. Friction, mass and fingertip
properties are assumptions. See [the checks](checks.py) for the comparison
with solid geometry, off-centre presses and a smaller time step.

![Three ways to pick up a card at the same scale](pickup.svg)

## What decided it

A desk already gives a good comparison. It takes an extra move to expose
an edge, and sliding loose samples between backgrounds can disturb their
alignment. A tall open shelf solves both. The tipping seat saves 6.8 mm
of height over that shelf. The cost is having to find the right place
to press.

The first 11.6 mm seat looked good with a centred card. Allow the card to
slide back and a 21 mm round thumb gauge runs into the desk by 1.30 mm in
the adverse setup. Allow a sticky card to start at the forward stop and
the upper finger loses leverage instead. We need space **and** a usable push.

[The sizing calculation](sizing.py) tries 22,755 combinations of seat,
rear stop and pivot. Thirteen pass three selected adverse setups. The lowest
passing seat is 15.4 mm, with a 9.8 mm stop and the pivot 17.5 mm from
the back. The sketch shows the nominal sticking case. At the stop the
card edge rises 10.4 mm there and 9.18 mm if it slides back.

| Question at the stop | Design target | Selected section |
| --- | --- | --- |
| Can a 21 mm thumb gauge get 6 mm under the edge when the card slides back? | 1 mm spare to desk and ledge | 1.17 mm |
| Will gravity favour return if the rear corner slides and the centre of mass is nearer the press? | At least 0.8 mm restoring arm | 0.94 mm |
| With the card held forward by friction, can the round tip still turn it? | Positive lever arm, under 0.45 N and 28° | 2.97 mm, 0.386 N, 21.6° |

These are comparison targets, chosen to leave clearance, favour self-return
and avoid relying on a hard press on a thin sample. The positions of both
round gauges are design assumptions. Use `./execute.py model/swatch_palette/sizing.py`
from the repository root. Coordinates run from the back towards the reader.
The calculation balances normal forces on a rigid side section at the stop.
It gives no credit for traction at the finger. The 3D trial separately drives the loose
card and records the movement at the neighbouring corners.

### What informed the shape

[Samples on spools](https://github.com/RookieITSec/IkeaBestaFilamentCabinet/blob/ef79b4727ceccc00e97a56f9baa3368d5ea3d3e5/IMG_8032.jpeg)
keep the label with the material. The view and background change with
each spool. The [FilamentColors camera rig](https://github.com/itsthejoker/filamentcolors.xyz/blob/c82a8a1187baae2a13f3ed09c792579ca552a343/filamentcolors/appstatic/swatchrig.png)
puts one sample on a consistent field. Here the three labels read the same
way and the five steps line up along an open edge. Compare by eye in the
same light. This is a holder for real samples, with no colour calibration.

### Print status and attribution

| Item | Printed | Decision |
| --- | --- | --- |
| Test piece | No | Skip a separate coupon |
| Full palette | No | Prototype for comparison |

Original design and calculation by OpenAI GPT-6 in Codex. Reasoning
effort unknown. Card dimensions come from the linked project. The photographs
are external references. No part or image from either project is redistributed.
