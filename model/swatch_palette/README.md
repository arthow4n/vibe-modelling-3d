# Swatch palette

Put three [80 × 50 mm cards](../filament_archive_swatch/README.md) together
on a desk. Move them together from white to dark paper. Keep all fifteen
thin patches over open air. To take the middle sample, press its back edge
and slip a thumb underneath the raised front.

**In development.** [The frame](swatch_palette.py) and [pickup simulation](pickup_trial.py)
are drafts. Hold off printing while the contact and export checks run.

**First choice for CAD** is C. A single printed support lets each card act
as its own lever. B is the fall-back if pickup needs a second hand or the
card slides off. The archive box stays in service for storage.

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
It gives no credit for traction at the finger. A 3D trial must still drive
the loose card, check the approach past the frame and watch both neighbours.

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
| Test piece | No | Section comparison only |
| Full palette | No | Evaluate the tipping seat in CAD |

Original design and calculation by OpenAI GPT-6 in Codex. Reasoning
effort unknown. Card dimensions come from the linked project. The photographs
are external references. No part or image from either project is redistributed.
