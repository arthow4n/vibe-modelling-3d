# A squirrel with a removable tail

**Archived · Declined before printing.** The owner rejected the separate
base and the sideways swing. With the tail off, both the shelf and the
post remain behind the feet. Skip these prints, including the 7 g trial.
See [Lookout](../squirrel_lookout/README.md) for the new four-paw pose and lift at the hips.

In the centred view the owner marked the body near (−26.8, −10.9, 4.3) mm.
That point is about 0.05 mm from the side of the seat on [the original
STEP](body.step). The tail should grow out of the rump and move with it.
The checks below tested the chosen mechanism. They could not establish
whether it resembled a living squirrel. Neither the trial nor the animal
was printed.

## Original design

This palm-sized eastern gray squirrel holds an acorn against its nose.
Its brush swings 40° to either side. A ledge inside the tail catches a
lug on the body. At the left stop, lift a little and turn farther to
take the tail off. Everything else prints in one piece.

[Swing the tail in 3D](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel.html#swing) ·
[How to use](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel.html#swing&play=use) ·
[Play assembly](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-f158b69e4f67.html#play=all) ·
[Inspect step](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-f158b69e4f67.html#view=seat&sample=54) ·
[Captioned video · 53 s](notes/tail.mp4) ·
[Print files](#print-files)

![Single-colour CAD rendering of the squirrel eating, with its tail curled over its back](../../docs/images/squirrel/feeding.webp)

## Print files

**Historical instructions only.** The following files belong to the
declined feeding pose. Both jobs for the animal and the joint trial
cleared the original CAD and slicer checks.

With its tail centred, the squirrel measures **95 × 45 × 90 mm**
from nose to back, side to side and floor to crest. The full pair takes
about 33 g of PETG. Each row below is a separate QIDI Q2C job at 100%.

| Print upright | Files | OrcaSlicer estimate | Physical result |
| --- | --- | --- | --- |
| Joint trial, both pieces on one plate | [STEP](trial.step) · [CAD](trial.py) | 7.00 g · 30 min | Unprinted |
| Body, feet flat | [STEP](body.step) · [CAD](body.py) | 19.46 g · 1 h 21 min | Unprinted |
| Tail, socket down | [STEP](tail.step) · [CAD](tail.py) | 13.74 g · 1 h 28 min | Unprinted |

Use the [Q2C PETG profiles](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
with a 0.4 mm nozzle, 0.20 mm layers, two walls and 7% adaptive cubic.
Keep the automatic outside brim, especially on the tall tail. Leave
supports off and the slot clear. Select the actual plate fitted to your
machine. The diagnostic slice used Cool Plate at 60 °C, with 245 °C
at the nozzle on the first layer and 250 °C thereafter.

Let the prints cool. Remove the brim and any strings. Look into the
opening for a first-layer lip. Leave the lug and the ledge intact.
Stop if the joint binds, cracks, sheds plastic or pulls free at centre.
Keep loose pieces away from young children and pets.

## Fit and swing the tail

[Take it off](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel.html#remove) ·
[See the lift at the post](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel.html#remove&at=2&detail=1) ·
[Put it back](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel.html#refit)

The two colours identify the parts. Choose **One colour** to see how
they look in a single filament.

Read turns from above. The squirrel's left is your left when you look
from behind it towards the nose.

1. Stand the body on its feet. Brace it below the shoulders, clear
   of the ears. Point the curl to the squirrel's left. Line up the wide
   slot underneath with the lug on the back of the post.
2. Lower the tail over the post. Leave about 2.6 mm between the tail
   and its seat. Turn clockwise about 54° until it can drop the rest
   of the way. Turn the curl towards the nose.
3. Try a gentle lift at centre. The ledge should catch after about
   0.6 mm. Swing the brush both ways to its stops. It can move freely
   within that arc. Pick up the squirrel by its body.
4. To remove it, turn counterclockwise to the left stop. Pinch across
   the middle of the brush and lift about 2.6 mm. Hold that gap and
   turn another 50° counterclockwise until the curl points sideways.
   Keep hold of the brush. Lift straight off and stand it on its flat
   end. To refit, repeat steps 1 and 2.

## Try the joint

[Play the trial assembly](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-f158b69e4f67.html#play=all&start=practice)

Use the tab as a pointer in place of the curl. Look down at the little
base with its lug pointing left. Point the tab away from you. Lower the
wide slot over the lug, turn clockwise about 54°, let it drop and turn
the tab to the right. That is centre. Check the catch and swing both ways.
Turn counterclockwise to the stop, lift a little, turn until the tab
points away again and lift off. Refit it several times. Check for a
change in drag, play or retention.

The [trial lug](notes/lug.svg) and [socket](notes/keeper.svg) show
what to look for in the sliced paths. This small print checks the track.
The tall brush has more leverage and a different cooling history.

## Design and checks

The [photograph comparisons](notes/photographs.md) show how the seated
posture, back, paws and face relate to two real squirrels. Edit the
[body and acorn](animal.py), [facial features](anatomy.py) or
[brush](plume.py) using the [surface controls](skin.py). The
[post and socket](lock.py) share their dimensions with the trial.

[Joint choice, clearances and slice sections](notes/engineering.md) ·
[Holding the brush through removal](notes/handling.md) ·
[Full motion results](notes/motion.json) · [Plate checks](notes/plates.json)

The full STEP pair cleared 202 sampled positions. An attempted straight
pull at centre and overtravel past both stops produced interference as
intended. Only printing can settle how easily the tail turns, whether it
rattles, how the thin relief prints or how long the catch lasts.

## Credits

Designed and checked for Sheng-Han Su by OpenAI Codex in Codex Cloud,
December 2026. GPT-6.3 Astra was requested. Exact running model and
reasoning effort are unverified. The geometry is original. Repository-owned
source and geometry follow the [MIT licence](../../LICENSE).
[Jeff Kubina and Bruno Nascimento’s photographs](notes/photos/LICENSE.md)
retain their CC BY-SA 2.0 licences.
