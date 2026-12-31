# Lookout Flex and Flick Flex · One removable brush for two stances

[![Lookout Flex on the left and Flick Flex on the right, at the same scale](../../docs/images/flick-flex/bodies.webp)](notes/brief.md)

**[Lookout Flex](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#refit&at=3)** on the left accepts the original Lookout print.
**[Flick Flex](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick-flex.html#refit&at=3)** on the right keeps Flick’s lower stance and turned head. Print its adapted body. The earlier Flick pocket cannot take this tail.

Both use the same four-piece brush. The exposed tongue is now 2.97 mm
on Lookout and 2.34 mm on Flick Flex at the measured cross section.
The [before and after views](notes/brief.md#shorter-tongue) show the change.

**[Move the tail](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#flick)** · [How to use](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#flick&play=use) · [Film beside CAD](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#evidence) · [Bend each joint](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#bend&bends=19,63,67) · [See the back](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#flick&look=back&plain=1)

Lookout’s four paws and upright ears sit under a new brush. Lift the
first two bends, then curl the tip while the lower bend comes back.
The weight of the brush seats a little foot behind the two pivots.
The slot turns across their flats to keep the tail on. A deliberate
turn towards the ears lines it up for removal.

**No physical result yet.** The [digital print decision](notes/acceptance.json)
covers both bodies and the shared tail. The strongest next test is the **new [tail STEP](tail.step)
on an existing Lookout body**. That keeps the full lever for a single
17.07 g job. A short key alone cannot tell us whether the raised tail
will stay attached. Keep a hand ready to catch it.

| Raise | Turn the end down | See the body joint |
| --- | --- | --- |
| [![Up above the ears](../../docs/images/lookout-flex/raised.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#flick&at=6) | [![Tip curling back](../../docs/images/lookout-flex/hook.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#flick&at=8) | [![The brush slides free as one unit](../../docs/images/lookout-flex/loose.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#remove&at=3) |

## Print files

Open a STEP link and choose **Download raw file**. Use millimetres, 100%
scale and the supplied orientations. Keep the four solids in the tail
file in their original positions as one object. No separate axles,
springs, glue or other hardware. The original Flick body takes a different hook.

| Job | File and source | Placement | OrcaSlicer estimate |
| --- | --- | --- | --- |
| New brush | [Tail STEP](tail.step) · [Python](tail.py) | Flat side down, automatic trees on, critical regions only | 51 min 55 s · 17.07 g |
| Body, if needed | [Body STEP](body.step) · [Python](body.py) | Paws down, supports off | 58 min 35 s · 16.03 g |
| Crouching body | [Flick Flex STEP](flick_body.step) · [Python](flick_body.py) | Paws down, automatic trees under chest and muzzle | 1 h 03 min 40 s · 18.10 g |
| Flick Flex pair | Two separate jobs | Centre each on the plate | 1 h 55 min 35 s · 35.17 g |
| Lookout Flex pair | Two separate jobs | Centre each on the plate | 1 h 50 min 30 s · 33.10 g |

Use **QIDI Q2C · 0.4 mm nozzle · Generic PETG**. High Temp Plate at
80 °C, nozzle 245 °C for the first layer then 250 °C, flow 0.95.
Use 0.20 mm layers, two walls, 7% adaptive cubic and automatic brim
with 5 mm width and 0.10 mm separation. On the crouching body, use automatic trees under the chest and muzzle. Remove them after cooling. On the tail, use tree supports
with the critical regions option, 30° threshold and 10 mm maximum bridge.
Check the [support under the key](notes/key.svg) and [clear bearing](notes/bearing.svg)
in preview. Stop if support fills a bearing or leaves the key in mid-air.

These are estimates from matching meshes in OrcaSlicer 2.4.2.
The owner often finds the actual run shorter. Allow time for cooling
and cleanup. Direct import of these STEP files into the printer software
and the actual print times are untested.

## Fit and remove

**Flick Flex** · [Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick-flex-3e673411cd69.html#play=all) · [Inspect step](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick-flex-3e673411cd69.html#view=seat&sample=15) · [How to use](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick-flex.html#flick&play=use) · [Refit](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick-flex.html#refit)

**Lookout Flex** · [Play all](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex-378b0afe32f4.html#play=all) · [Inspect step](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex-378b0afe32f4.html#view=seat&sample=15) · [Take off](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#remove&at=1) · [Refit](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#refit) · [Body alone](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#off)

1. Cool both prints. Peel the brim from the shallow curved grooves and round ends. Remove the trees and interface under the key. Clear strings from both slot edges and the two sloping ledges. Leave the bearings captive. Gently move one bend at a time.
2. With the nose to your left, brace the shoulders. Return the three bends to the shape they had on the bed, about **15°, 30°, 32°**. Hold the stem below the first ring. Keep the end clear of the ears.
3. Lean the stem **21° towards the ears**. Slide the slot down and towards the nose, **21° from vertical**, over both pivots. Rock the stem back until the foot rests. Stop on contact. Back out if either side catches.
4. To remove it, open all three bends first. The folded tip can hit the head. Turn towards the ears, then slide up and back. Keep the brush supported. Pulling straight back loads the lips.

| Seated | Turn to align | Slide along the flats |
| --- | --- | --- |
| [![Pin across the opening](../../docs/images/lookout-flex/seat.svg)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#remove&at=1&look=root) | [![Opening parallel to the pin](../../docs/images/lookout-flex/align.svg)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#remove&at=2&look=root) | [![Pin passing between the lips](../../docs/images/lookout-flex/slide.svg)](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#remove&at=2.12&look=root) |

## Try the full load

Test over a soft surface. Raise the brush, then ease your hand away
while ready to catch it. Watch the foot between the hips. The three
loose bends can settle even if the body joint holds. Try the
[filmed lift](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#flick&at=6)
and the [rearward load case](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-lookout-flex.html#bend&bends=34,76,44).
If it stays seated, try the deliberate removal and refit a few times.
Stop for a slipping root, binding, a whitening lip or a crack. Keep
fingers out of closing gaps. Carry by the body.

| Scope | Physical report | What still needs checking |
| --- | --- | --- |
| [New tail](tail.step) on the earlier Lookout body | Unknown | Slot fit, removal, cleaning the underside and retention at full height |
| [Flick Flex body](flick_body.step) with the shared brush | Unknown | Crouch balance, bridges under the chest, pivot fit and full-load retention |
| [Body](body.step) and [tail](tail.step) together | Unknown | Balance, free movement, repeated use, wear and actual strength |

The owner reported [Lookout](../squirrel_lookout/README.md) printed
without issues and worked well initially. They liked the articulation
on [Flick](../squirrel_flick/README.md) and found the upright tail
could release under its own weight. Those reports belong to the two
earlier models. Both originals are unchanged.

[![Lookout, Flick and Lookout Flex shown from the side at the same scale](../../docs/images/lookout-flex/comparison.webp)](notes/brief.md)
*Left to right · Lookout, Flick and Lookout Flex.*

[Design and real poses](notes/brief.md) · [Full load and release](notes/retention.md) · [Two hands](notes/handling.md) · [Printing and reproduction](notes/checks.md) · [Verification sources](notes/verification_sources.json)

OpenAI Codex Cloud, GPT-6 family. Exact model variant and reasoning
effort unknown. Original geometry and code under the [repository licence](../../LICENSE).
The [Lookout body](../squirrel_lookout/stance.py), [Flick bearings](../squirrel_flick/brush.py)
and [surface helpers](../squirrel/skin.py) are reused here.
[Film credits](../squirrel_flick/notes/field.md) and
[hand references](notes/handling.md) retain their own licences.
