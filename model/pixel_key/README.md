# Key · Pixel 11 Pro XL case and folding grip

**Rejected study. Skip both prints.** The centre button opens a loop
over the middle finger in one direction. Reverse the folded loop
and the same motion drives it into that finger. In the clearer
direction the hand loses contact during transfer and the resulting
grip cannot balance the load. A flat accessory can rock too.
[Print decision](notes/digital.json) · [Product decision](notes/product.json)

Key separates the opening force from the direction of the finger.
The yellow button slides straight in. Two short crank pins on the
orange loop run against its underside. The pins and both pivots
print with the loop. The teal wheel can turn through a full circle.
A sheet over the inside closes the bearings when the dummy is fitted.
The fixed supports extend around the swivel and towards the camera.
There is no extra hardware, glued joint or filament axle.

[Lower a bank](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#seat&at=0) ·
[Shift the load](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#rock&at=1&detail=1) ·
[Press the button](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#lift&at=25&detail=1) ·
[Reverse the loop](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#jam&at=25&detail=1)

| Key at nominal height | Key with a one-layer ridge | Rejected Arc |
| --- | --- | --- |
| [![Full bank seated on the fixed plate](../../docs/images/key/seated.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#bank&at=175&detail=1) | [![The bank dips towards the camera](../../docs/images/key/rock.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#rock) | [![The gauge tips from the hinges onto the camera rim](../../docs/images/key/tip.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#failure&at=100&detail=1) |

The 65 × 100 mm comparison face is a reference. The owner's bank
dimensions are unknown. With the loop attached and folded, try
either bank position, offsets, a slight twist and the smaller discs.
Lift the bank clear between trials. The moving parts sit at least
1.10 mm below the nominal fixed surface. A centre ridge only
0.20 mm high can leave **0.680 mm** between the two bank ends.
An offset Ø40 disc can tilt **0.573°** on the same profile.
[Whole-case checks and tolerance limits](notes/checks.md#whole-face)

## Assembly study

[Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key-db54868253d0.html#play=all) ·
[Inspect both pivots](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key-db54868253d0.html#view=hoop&sample=15) ·
[See why the tilted feed jams](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key-db54868253d0.html#view=hoop-trial&sample=12)

Use the virtual inert dummy. The [phone dimensions](../pixel_11_pro_xl/README.md)
are provisional. Keep a real handset out of this experiment.

1. Stand the loop upright. Pass the button through the loop with the
   four feet down. Rest its bar across both crank pins.
2. Keeping the bar against the pins, feed the loop from the inside of
   the wheel. Guide the four feet into their slots. Check that both
   pivot ends seat under their arches.
3. Support the wheel from behind. Pass the open loop through the
   outside plate. Seat the flange in the recess, then close it in
   with the thin sheet. Its smooth face goes towards the phone.
4. Hold the stack while fitting the dummy and easing the TPU rim over
   the corners. Check all eight side contacts and four front seats.
   The last step tests a 14 × 8 mm plug housing. Remove the gauge.
   Support the stack during removal. The loose parts can fall out
   when the phone comes out.

| Button and loop | Feed together | Bearing cover |
| --- | --- | --- |
| ![Yellow key and orange loop](../../docs/images/key/hook.webp) | ![Align both pivots with the underside of the wheel](../../docs/images/key/feed.webp) | ![Inner plate closing over the wheel](../../docs/images/key/cover.webp) |

## Intended use and failure

[Play the intended motion](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#lift&play=use) ·
[See actual hand trials](notes/handling.md) · [Inspect a supported turn](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-key.html#turn&at=90)

Camera down, reach from the USB end or diagonally. The intended
action is to press with the middle pad, keep that finger inside the
rising loop, brace the sides and USB corner with the same hand
and lift. The 1.68 mm press leaves a gap before that finger can
support the arch. The illustrated withdrawal needs external support.
The player shows the parts and backing alone. The case and the
little finger both turn the phone the same way about the free hinge.
A fifth support on the fixed rail would oppose that turn. Even
changing the bend of the fingertip leaves it at least 5 mm short.
See the [measured contacts](notes/handling.md#why-the-grip-fails-without-backing).

Keep the dummy supported to relax the grip, turn and return the
loop. Guide it back onto both stops before placing the gauge. The
crank lifts the button on closing. There is no return spring.
Never suspend a device from this study.

## Files and print status

**No print, assembly, fit or use has been reported for Key.**
Both jobs are retained for comparison. The sliced paths leave
too few layers over the bearings and lack positive clearance
at the loaded crank. [Manufacturing evidence](notes/checks.md#manufacturing)

| Material | Geometry at 100% in the exported orientation | OrcaSlicer estimate |
| --- | --- | --- |
| PETG · four walls | [Five-piece STEP](key_full.step) · [source](key_full.py) | 42.44 g · 1 h 19 min 5 s |
| TPU 95A · two walls | [Rim STEP](key_rim.step) · [source](key_rim.py) | 21.23 g · 2 h 25 min 46 s |
| Complete set | Six pieces | 63.67 g · 3 h 44 min 51 s |

QIDI Q2C, 0.4 mm nozzle, 0.20 mm layers and solid infill. Neither
job requires generated supports in this slice. Actual flatness, blind
use, comfort, protection, strength, friction and wear remain unverified.
The accessory trials measure seating under a normal load. Magnetic
holding and charging performance are outside these tests.

## Credits

The owner supplied the requirements and feedback on earlier designs.
Key reuses the [Pixel shell](../pixel_arc/README.md), [Bridge](../pixel_bridge/README.md)
and [Roll](../pixel_roll/README.md) measurements and review tools.
[Hand model credits](notes/handling.md#credits) · [CAD](key.py) ·
[Assembly](key_guide.py) · [Family verification](../pixel_arc/verification.py).
OpenAI GPT-6 in Codex Cloud. Exact variant and reasoning effort unknown.
No subagents.
