# Bridge · Pixel 11 Pro XL case and folding ring

On level rails a flat power bank clears the grip. The folded ring stays
attached below them at any swivel angle. A low opening from USB lets
a middle finger reach the rounded bow. Both ends of the bow are part
of the print. The inner back closes their seats and captures the swivel.

**Rejected digital experiment. Product release denied. Unprinted.**
The rigid hand crosses the case in **308 of 533 poses**, including
the loaded grip by 3.34 mm. A second stroke reaches 95° and stops
before the hand takes the weight. The [original release check](notes/digital.json)
denies approach, transfer and hold. The [family check](../pixel_arc/verification.py)
also finds [rocking on the shared rails](../pixel_roll/notes/checks.md#whole-face)
with a 0.20 mm transverse ridge. Skip printing this revision.

The gap
above the folded grip can be as small as **0.087 mm** in the combined
height test. Uneven supports still allow up to 0.585 mm of simulated
edge motion. Reject any real rocking. The
[phone dimensions](../pixel_11_pro_xl/README.md) are provisional.
Keep a real phone out of the trial. A simulation cannot establish
a level print, strength, wear, a blind pickup or fit to your handset.

[Try the full bank](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#bank) ·
[How to use](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#lift&play=use) ·
[Play all · Assembly](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge-afffe833cb97.html#play=all) ·
[Inspect step · Feed ring](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge-afffe833cb97.html#view=hoop&sample=15)

| Lower the bank | Expose the rails | Lift the bow |
| --- | --- | --- |
| [![Solid rectangular gauge over the folded case](../../docs/images/bridge/bank.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#bank) | [![The full underside above the curved supports](../../docs/images/bridge/above.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#bank&at=35&above=1) | [![Printed pivot ends under the two arches](../../docs/images/bridge/hook.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#lift&at=105&detail=1) |

## What touches the bank?

The purple block is a complete **65 × 100 mm** flat reference face.
The owner's exact accessory dimensions are unknown. Try a shift
towards USB, a slight turn, another rectangle or a Ø40 or Ø56 disc.
The green marks show sampled rail contacts and their span. The yellow
disc shows the allowed range of normal load centres. The displayed
margin already accounts for the off-centre load.

| [Bridge at 175°](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#bank&at=175&detail=1) | [Arc after tipping](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#failure&at=100&detail=1) |
| --- | --- |
| ![Level 65 × 100 bank on two continuous supports](../../docs/images/bridge/seated.webp) | ![Arc lifts the USB end by 3.35 mm](../../docs/images/bridge/tip.webp) |

[The rejected Arc](../pixel_arc/README.md) reaches the bank on the
arches first. The load centre is 25.5 mm outside the first contact
span and one end drops about 3.35 mm. On Bridge the stationary rails
stand 7.60 mm above the glass. The moving parts stay at least 1.10 mm
lower at nominal size. A 3.40 mm rigid back lies between them.
[Offsets, play and rocking](notes/checks.md#whole-face) ·
[Why a centred disc missed the failure](notes/contract.md)

## Print files

Two jobs, five prints. **No print of the parts or complete assembly
has been reported.** Keep each job together at 100%, centred and flat
in the exported orientation. QIDI Q2C, 0.4 mm nozzle, 0.20 layers,
solid infill, no supports or brim. [Setup and path limits](notes/print.md)

| Material | Job | Orca estimate |
| --- | --- | --- |
| PETG · four walls | [Four-piece STEP](bridge_full.step) · [source](bridge_full.py) | 42.62 g · 1 h 10 min 57 s |
| TPU 95A · two walls | [Rim STEP](bridge_rim.step) · [source](bridge_rim.py) | 21.23 g · 2 h 25 min 46 s |
| Whole case | One of each job | 63.85 g · 3 h 36 min 43 s |

There is no loose axle, pin, screw, nut, extra insert, glue or magnet.
The colours identify parts. The bank, plug and dummy are gauges.
Seating tests cover geometry and static support. Retention force,
charging, heat and electrical performance are outside the study.
Keep the accessory independently supported.

## First assembly

Use a padded bench and an inert dummy with an independent catch.
Keep the stack in your hand until the rim is on. The fitted handset
normally closes the stack. Loose parts may fall out on removal.

1. Let everything cool. Check the two rails against a flat reference.
   Reject a curled back, sharp ridge, string inside either arch, split
   pivot or raised edge against the glass.
2. Hold the outer plate rails down over a gap, scoop towards you.
   Line up the two open ends and place the swivel inside the plate.
3. [Tip the bow in](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge-afffe833cb97.html#view=hoop&sample=15)
   at about 64° to the plate, rounded end first towards the scoop.
   Seat the short ends in the arches. Hold them there while folding
   both arms onto their stops. A [straight insertion jams](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge-afffe833cb97.html#view=hoop-trial&sample=7).
   Leave the arms apart.
4. Fit the inner back around the flange, smooth face towards the dummy.
   The thin floor covers both pivots. Check that the two sheets lie flush.
   Seat the dummy with its camera in the opening.
5. Keep the stack together. Roll the TPU over the corners one by one.
   Check the entire screen lip, four front seats, eight side contacts,
   camera guard and button covers. Stop if anything clicks, bulges,
   whitens, opens or presses a key. Try both ends and the USB opening.
6. On the supported dummy, fold, turn and gently try to lift each pivot
   and the flange. Reject binding, roughness, excessive slack, any
   escape or whitening. Remove the rim over the bench, holding both
   sheets until the pivot parts can be set aside.

| Feed the bow | Close both journals |
| --- | --- |
| ![Two pivot ends enter from the inside](../../docs/images/bridge/feed.webp) | ![The thin floor below the swivel closes the seats](../../docs/images/bridge/cover.webp) |

## Everyday action to test on a dummy

- **Pocket.** Start camera down with the bow towards USB. Brace the
  screen side. Without looking, sweep low into the scoop with the middle
  finger, straight and diagonally. Curl through. Close the same hand
  around both edges before lifting. If the swivel strays, feel for an
  arch, turn it back with the pad and try again. A high fingertip can
  ride over. Needing a nail, another hand or a visual reset fails the
  trial. [Hand comparison and force limits](notes/handling.md) ·
  [Bent finger and extra pocket space](notes/handling.md#more-curl-at-entry)
- **Turn.** Support the dummy before changing grip. Ease the sides and
  slide back slightly, keeping one finger through. Turn the case to
  [landscape](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bridge.html#turn&at=90)
  and back. Support it again before leaving the bow. Guide the ring
  down onto both stops. The two short marks help with the next pickup.
- **Flat accessory.** Leave the ring attached and fully down. Try the
  actual flat face at several swivel positions and offsets, lifting
  the accessory between trials. Press alternate corners gently. Reject
  **any** rocking, raised end, contact on the moving grip or camera,
  or need to align the swivel. Repeat after cycling the mechanism.
  Never suspend a device from an unverified grip.

## Evidence and credits

[Requirements and denial rule](notes/contract.md) ·
[Per-requirement results](notes/checks.md) ·
[Release gate](release.py) · [CAD](bridge.py) · [Assembly](bridge_guide.py)

The owner supplied the product requirements, material choices, prior
print feedback and the folded-view objection. The shell uses the earlier
Pixel model and TPU perimeter. The [hand study](notes/handling.md)
credits the imported models and comparison clips. GPT-6 by OpenAI,
working in Codex Cloud. Reasoning effort unknown.
