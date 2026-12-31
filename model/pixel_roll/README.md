# Roll · Pixel 11 Pro XL case and folding ring

**Study only. Skip both prints.** The folded ring fits under a full
flat power bank at every angle in nominal CAD. Uneven rails let the
bank rock. A turned grip also defeats the simulated one-handed pickup.
The [print decision](notes/digital.json) and [product decision](notes/product.json)
cover both failures.

The middle pad presses a shaped crossbar. It rolls an attached bow
over the same finger. The two hinge ends and crossbar are one PETG
print. A second plate behind the swivel traps both axes when the phone
is fitted. No filament axle, fasteners, magnet or adhesive.

[Lower a bank](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#bank) ·
[Shift the load](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#load) ·
[Hand trials](notes/handling.md) ·
[Missed pickup](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#drift)

| Level rails | Rejected Arc | Exposed bearings |
| --- | --- | --- |
| [![The whole face over the folded grip](../../docs/images/roll/seated.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#bank&at=175&detail=1) | [![Arc tips the bank into the camera guard](../../docs/images/roll/tip.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#failure&at=100&detail=1) | [![Crossbar and both hinge ends](../../docs/images/roll/hook.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#lift&at=120.282&detail=1) |

The purple 65 × 100 mm face is a reference. The owner's bank was
not measured. Try moving it towards USB, turning it slightly and
switching to a smaller disc. Lift it clear between positions.
The green marks show fixed supports. The yellow disc shows how far
the normal load can move. With the two rails level, the moving parts
stay at least 1.10 mm below them. Play and height error can cut this
to **0.268 mm**. A one-layer drop over 20 mm near the centre can
leave **0.776 mm** between the heights of the two bank ends.
[Contact, camera and flatness checks](notes/checks.md#whole-face)

## Assembly study

[Play all · Assembly](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll-d1ab34f1d868.html#play=all) ·
[Inspect the ring feed](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll-d1ab34f1d868.html#view=hoop&sample=15) ·
[See the wrong angle](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll-d1ab34f1d868.html#view=hoop-trial&sample=7)

The [handset dimensions](../pixel_11_pro_xl/README.md) are provisional.
Use the virtual dummy. Keep a real phone out of this experiment.

1. Hold the rigid outer plate with the rails down over a gap.
   Align the two small lines. Seat the swivel flange from inside.
2. Stand the bow upright. Feed its rounded end out through the window
   until **both** pivot ends sit in the arches. Fold the bow towards
   the camera. Its sides rest on two ledges. An angled feed jams.
3. Add the thin cover with its smooth face towards the dummy. Keep
   the stack together while seating the dummy, camera end first.
4. Ease the TPU over the corners. Check that the edge pads grip both
   plates and that all four front seats close. The purple plug in the
   last step is a clearance gauge. Nothing holds the loose parts
   together when the phone comes out. Support them during removal.

| Feed upright | Cover the swivel | Check the seat |
| --- | --- | --- |
| ![The ends of the hinge approaching the underside](../../docs/images/roll/feed.webp) | ![The bearing cover closing on the outer plate](../../docs/images/roll/cover.webp) | ![Power bank over both fixed rails](../../docs/images/roll/bank.webp) |

## Intended use and failure

[How to use](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-roll.html#lift&play=use) ·
[Reach diagonally](notes/handling.md#approach-fails) ·
[Inspect the hold](notes/handling.md#equilibrium-during-withdrawal)

Camera end down, reach low from USB. Find the space between the
arches with the middle pad. Press towards the glass. Squeeze the
sides of the raised bow with the index and ring fingers and brace
the USB corner with the little finger. Losing that corner can lose
the hold. The aligned simulation lifts the dummy 180 mm.

Return the weight to support before easing the grip. To turn the
phone, keep a finger through the upright bow and loosen the side
grip. Guide the bow onto both stops before placing anything flat
over it. Never suspend a device from this unverified grip.

The opening stroke is only about a millimetre. If the swivel drifts,
the same reach can miss or jam. The [hand calculations](notes/handling.md)
also show how little journal drag it takes to stall. The two axes
must stay free and captured. Tightening the swivel would conceal
the recovery problem.

## Files and print status

**No print, assembly or use has been reported** for any Roll part.
The following are the two checked jobs for reproducing the experiment.
OrcaSlicer 2.4.2, QIDI Q2C, 0.4 mm nozzle, 0.20 mm layers, solid infill,
no brim or supports. The groups stay flat at 100% in the exported
orientation. [Slicing records and limits](notes/checks.md#manufacturing)

| Material | Job | Slicer estimate |
| --- | --- | --- |
| PETG · four walls | [Four-piece STEP](roll_full.step) · [source](roll_full.py) | 43.55 g · 1 h 12 min 6 s |
| TPU 95A · two walls | [Rim STEP](roll_rim.step) · [source](roll_rim.py) | 21.23 g · 2 h 25 min 46 s |
| Complete set | Five pieces | 64.78 g · 3 h 37 min 52 s |

Actual flatness, blind use, comfort, fit, protection, strength, wear
and bearing friction remain unverified. The test applies a normal load
to an independently supported accessory. It measures neither magnetic
holding force nor charging performance.

## Credits

The owner supplied the requirements, material choices, earlier print
feedback and folded-view objection. The model reuses the earlier
[Pixel shell](../pixel_arc/README.md) and [Bridge supports](../pixel_bridge/README.md).
[Hand model credits](notes/handling.md#credits) · [CAD](roll.py) ·
[Assembly source](roll_guide.py) · [Pixel family gate](../pixel_arc/verification.py).
OpenAI GPT-6 in Codex Cloud. Exact model variant and reasoning effort unknown.
No subagents.
