# Bramble

**Study only · DENY. Do not print.** One front paw reaches ahead as the
head turns towards a sound. Guide the brush at its three bends. This
study uses the shorter brush shared with Lookout Flex and Flick Flex.
Support gaps under the muzzle and chest need review.

![Bramble, crouched with the articulated brush folded over the back](../../docs/images/bramble/bramble-near.webp)

[Turn Bramble in 3D](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#flick) ·
[See the head](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#off&look=face&plain=1) ·
[Move each bend](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#bend) ·
[Watch the tail](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#flick&play=use) ·
[Compare all three](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#compare)

## Same camera and scale

From left to right, **Lookout**, **Lookout Flex** and **Bramble**.
The first two share the original Lookout body. The last two share
the same Flex tail. Compare the muzzle, the two ear cups, the
slope down to the wrists and the space behind the front legs.

![Three-quarter views of the three squirrels in the same one-colour material](../../docs/images/bramble/comparison-near.webp)

![The same three squirrels in profile](../../docs/images/bramble/comparison-profile.webp)

The tail still has the visible circular seams of the three captive
joints. The body's continuous shoulder and folded ankle stand out
in profile. The turned head, swept ear rims and staggered feet are
easier to see from the front. [Photographs and surface construction](notes/form.md).

| The trailing forefoot and folded ankle | The ear cups and turned muzzle |
| --- | --- |
| [![Bramble without the brush from the side](../../docs/images/bramble/body.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#off) | [![A cupped ear, paired muzzle pads and leading paw](../../docs/images/bramble/face.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#off&look=face&plain=1) |

## Fitting the shared brush

[Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble-eb7f5b52bd05.html#play=all) ·
[Inspect step](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble-eb7f5b52bd05.html#view=seat&sample=15) ·
[Line up the slot](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#remove&at=2&look=root) ·
[Take off the brush](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#remove&at=3) ·
[Inspect the body](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble.html#off)

Open all three bends to clear the ears. Lean the stem 21° towards the
head. The opening now lines up with the two flats on the pivots. Slide
the brush up and back. Reverse the slide to refit, then rock the heel
down onto the seat. The animation guides each rigid piece by hand.

| Approach | Slot aligned | Seated |
| --- | --- | --- |
| [![Open brush near the socket](../../docs/images/bramble/entry.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble-eb7f5b52bd05.html#view=seat&sample=4) | [![Slotted stem over both pivots](../../docs/images/bramble/aligned.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble-eb7f5b52bd05.html#view=seat&sample=15) | [![Stem resting on the heel](../../docs/images/bramble/open.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-bramble-eb7f5b52bd05.html#view=seat&sample=22) |

## Study files

[Body STEP for inspection](body.step) · [Shared Flex brush STEP](../squirrel_lookout_flex/tail.step) ·
[Build the body](body.py) · [Uncut sculpture](exterior.py) · [Socket operation](receiver.py)

The socket uses Lookout’s cutter and two recessed journals.
Their position, bearing flats and clearance come from that design.
The separate socket operation can change without altering the skin.
The exposed stem measures 2.14 mm in the cheek section. With
the earlier brush the same section measured 7.01 mm. The new
lobe covers more of the tongue without changing the bearing flats.

## Print status

**DENY. Do not print.** No physical print reported for this model. The two QIDI Q2C PETG jobs
were simulated separately with a 0.4 mm nozzle and 0.20 mm layers.
OrcaSlicer estimates 21.05 g with trees for the new body and 17.07 g
with critical trees for the shared tail. These are mesh slices.
The toolpaths leave possible unsupported edges under the muzzle and
chest. Denser trees made the worst gap larger. Repeating the same
job changed some support moves. The part paths and feeds matched.
In the centred simulation, the raised tail needs friction at the printed seat.
Direct STEP import in the printer software, support cleanup,
retention and wear remain unverified.

[Read the fit and slicing checks](notes/checks.md) ·
[Review the requirement](notes/brief.md) ·
[Repeat the decision](notes/checks.md#decision-checks)

## Credits

Designed in OpenAI Codex Cloud with the GPT-6 family. The exact model
and reasoning effort were unavailable. See the [photographers and
method](notes/form.md) and [repository licence](../../README.md#licensing).
