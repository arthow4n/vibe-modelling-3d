# How the hands open the case

[Wrap at 47°](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=46&eye=-0.26429%2C0.26287%2C0.6) · [Slide at 36.2 mm](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=open&at=45&eye=-0.56828%2C0.49758%2C1.16228) · [Both arms](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=46&arms=1) · [Rejected grip](grip.md)

**Try the narrow strip and the two runners before trusting either grip.**
The owner rejected the first wrap posture and pointed out the thumb
pushing in the wrong place on the slide. Both cases are unprinted.
The new grips are proposals. In particular, check whether a thumb can
keep hold of the shallow bar and whether the roof stays put during a
change of grip.

## Follow the right thumb

Compare by event. The cameras, lever lengths and playback speeds differ.
The first column shows cropped camera frames from [GigaHands](https://huggingface.co/datasets/freddie007/GigaHands/tree/0908ac4be5688d8c5c881807348e872c3e67cba9)
by Rao Fu and colleagues, **CC BY-NC 4.0**. Numbers identify the person,
tea sequence, camera and zero-based frame. [Original files, rights and
reproduction](recordings/ATTRIBUTION.md). The second column comes from
the [checked scene](../../sunglasses_slide/action.mjs). Open any step
to turn it around.

| Recording | Simulation | What to compare |
| --- | --- | --- |
| ![Camera still](recordings/036-3-007_cam1-55.jpg)<br>036 · 3 · 007 · F55 | ![wrap open 12](views/catch.webp)<br>[wrap open 12](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=12) | The right hand lies across the carton while the left steadies the far end. In the model the left hand carries the full weight. |
| ![Camera still](recordings/036-3-030_cam1-56.jpg)<br>036 · 3 · 030 · F56 | ![wrap open 12](views/below.webp)<br>[wrap open 12](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=12) | Camera 030 shows the thumb coming under the edge. The loop gives much less purchase than a broad paper flap. |
| ![Camera still](recordings/036-3-030_cam1-69.jpg)<br>036 · 3 · 030 · F69 | ![wrap open 32](views/clear.webp)<br>[wrap open 32](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=32) | The white tab emerges under the thumb. In the model the bar must get past two ears. No recording here tests that resistance. |
| ![Camera still](recordings/036-3-007_cam1-75.jpg)<br>036 · 3 · 007 · F75 | ![wrap open 46](views/guide.webp)<br>[wrap open 46](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=46) | The fingers group around the lifted edge. At 47° the index guides the side while the thumb stays underneath. The other fingers clear the shield. |
| ![Camera still](recordings/036-3-007_cam1-83.jpg)<br>036 · 3 · 007 · F83 | ![wrap open 75](views/rise.webp)<br>[wrap open 75](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=75) | The carton hand turns as the panel rises. The model still guides the side, then lets the index leave first. |
| ![Camera still](recordings/036-3-007_cam1-83.jpg)<br>036 · 3 · 007 · F83 | ![wrap open 92](views/end.webp)<br>[wrap open 92](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=92) | The same carton frame shows the difference at the top. The model reaches higher and its thumb alone stays to control the last rise. |
| ![Camera still](recordings/036-3-007_cam1-120.jpg)<br>036 · 3 · 007 · F120 | ![wrap open 100](views/release.webp)<br>[wrap open 100](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=100) | The right hand comes away compact. Our fingers stay farther apart after release. The simulated wrap is assumed to stay up on its own. |

For this actor the thumb and index tips are about 24 mm apart at F75.
Divide by wrist to middle knuckle length to account roughly for hand
size. The ratio is **0.23**, against **1.23** in the rejected opening
and **0.29** now (23.6 mm). The guided index is on the left side of
the loop, where it can resist sideways movement. It contributes no
assumed lift.

The resemblance is partial. Normalised index to little finger spread at
the turn is 0.45 in the recording and 0.69 in the model. At release,
thumb to index is 0.09 versus 0.70. Moving the three free fingers even
partway towards the observed carton posture made them cross the shield
in a trial at 44° of total turn. The model leaves room for that shield.
Its wide, high finish still deserves scrutiny.

### From lid to contents

| Recording | Simulation | What to compare |
| --- | --- | --- |
| ![Camera still](recordings/036-4-007_cam1-48.jpg)<br>036 · 4 · 007 · F48 | ![wrap take 28](views/reach.webp)<br>[wrap take 28](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=take&at=28) | The fingers disappear inside the carton. Our right hand can approach the upper rim from above. |
| ![Camera still](recordings/036-4-007_cam1-96.jpg)<br>036 · 4 · 007 · F96 | ![wrap take 60](views/lift.webp)<br>[wrap take 60](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=take&at=60) | The person draws a packet upwards. The glasses have to clear the wall as one folded assembly. |
| ![Camera still](recordings/036-4-007_cam1-109.jpg)<br>036 · 4 · 007 · F109 | ![wrap take 100](views/out.webp)<br>[wrap take 100](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=take&at=100) | The packet can turn away. Our frame stops 80 mm up, still held. Movement to the face is outside the review. |

### Four other people

These sequences were held out of the initial grip choice. At the first
frame shown for each person the normalised thumb to index spans are
0.76, 0.13, 0.38 and 0.45. They have different supports and timing.
A single recorded pose would rule out useful alternatives.

| Recording | Simulation | What to compare |
| --- | --- | --- |
| ![Camera still](recordings/039-3-007_cam1-84.jpg)<br>039 · 3 · 007 · F84 | ![wrap open 34](views/support.webp)<br>[wrap open 34](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=34) | Here the other hand is up in the air. A tabletop can replace a stabilising hand. The wrap needs space below its bar. |
| ![Camera still](recordings/041-4-007_cam1-60.jpg)<br>041 · 4 · 007 · F60 | ![wrap open 46](views/flank.webp)<br>[wrap open 46](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=46) | The hand works between other objects. The thumb is obscured. Looking under the simulated grip exposes the two contacts. |
| ![Camera still](recordings/042-6-024_cam1-143.jpg)<br>042 · 6 · 024 · F143 | ![wrap open 12](views/ends.webp)<br>[wrap open 12](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=12) | This person actually lifts the carton. One hand supports an end while the other takes the opposite edge. The model holds the sides farther apart. |
| ![Camera still](recordings/042-6-024_cam1-150.jpg)<br>042 · 6 · 024 · F150 | ![wrap open 67](views/hold.webp)<br>[wrap open 67](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=67) | The person turns the box and hand together. Our model holds the case level and asks the wrist to do more. |
| ![Camera still](recordings/050-3-020_cam0-26.jpg)<br>050 · 3 · 020 · F26 | ![wrap open 74](views/other.webp)<br>[wrap open 74](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=74) | The end view shows separated hand roles and the flap upright. The model has a longer lever and two bends. |

## Changing grip on a slide

Watch [Dawn Johnson Prickett opening a large slider tin](https://vimeo.com/823770350)
in the **Vimeo player**. Follow the trailing thumb from 11 to 14 seconds,
then the returning fingers to 15 seconds. Watch again at 23–24 seconds.
I used the public timeline previews. The small images show hand roles
and sequence. They cannot resolve a pressure patch. There is no footage
of this grooved prototype. The original video stays on Vimeo.

| Recording | Simulation | What to compare |
| --- | --- | --- |
| [11 s](https://vimeo.com/823770350#t=11s) | ![slide open 12](views/engage.webp)<br>[slide open 12](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=open&at=12) | A thumb starts at the trailing end of the tin. The tin has no groove. Our thumb starts inside the near groove. |
| [13 s](https://vimeo.com/823770350#t=13s) | ![slide open 45](views/groove.webp)<br>[slide open 45](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=open&at=45) | The lid advances over the supporting hand. Here the thumb pushes against the far slope of that groove, 36.2 mm into the stroke. |
| [14 s](https://vimeo.com/823770350#t=14s) | ![slide open 69](views/shift.webp)<br>[slide open 69](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=open&at=69) | The other hand helps take the advancing tin lid. Here the hand lifts free. The level rails have to keep the roof still at 72 mm. |
| [14 s](https://vimeo.com/823770350#t=14s) | ![slide open 87](views/park.webp)<br>[slide open 87](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=open&at=87) | In the same recording fingertips control the exposed edge. Here the thumb retakes the trailing edge for the final 17.4 mm. |
| [15 s](https://vimeo.com/823770350#t=15s) | ![slide close 22](views/return.webp)<br>[slide close 22](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=close&at=22) | Fingertips control the lid on return. A middle finger pushes the far face here. Loading the overhang downwards can jam the slide. |

At the owner's 36.2 mm view the original right thumb did come near the
moving roof. In closed roof coordinates it was at about y = −51.8 mm,
on the edge. The other thumb was against the stationary well. Neither
demonstrated a push in the recess. The new right thumb follows its
far lip at y = −34.55 mm, then moves back to the exposed edge only
after the roof has stopped. A near point on the wrong part of the same
mesh fails the [feature test](../../sunglasses_slide/action.mjs).

## Take the glasses, return them and close

Open the [PIXTA preview](https://pixta.jp/footage/135821674) and pause
the 24 fps watermarked video. Step forward from 2.5 to 3 seconds and
again from 18.625 to 19.5 seconds to see the change of grip.
These are zero-based frame numbers. The commercial stills stay with
their publisher. Use this sequence for the order of operations. Its
provenance and the hidden finger surfaces are less certain than in the
multi-camera study.

| Recording | Simulation | What to compare |
| --- | --- | --- |
| [F64](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=2.6666666666666665) | ![wrap take -30](views/wrap-approach.webp)<br>[wrap take -30](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=take&at=-30) | The fingers have curled clear of the hinged lid by F64. Here the right wrist must go around a much taller shield before reaching down. |
| [F72](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=3) | ![wrap take 40](views/wrap-pinch.webp)<br>[wrap take 40](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=take&at=40) | The taking fingers obscure the frame. Check the right index behind the rim and thumb on the outside here. |
| [F447](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=18.625) | ![wrap return 60](views/wrap-seat.webp)<br>[wrap return 60](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=return&at=60) | The other hand steadies the case. In the model the liner takes the weight before release. |
| [F450](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=18.75) | ![wrap return 120](views/wrap-withdraw.webp)<br>[wrap return 120](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=return&at=120) | The fingers spread towards the outside of the hinged lid. Our index must come up to the top of the loop. This side view shows the space in front of the shield. |
| [F468](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=19.5) | ![wrap close 70](views/wrap-press.webp)<br>[wrap close 70](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=close&at=70) | Closing the hinged case uses broad contact. A single index pad on the narrow wrap bar is a hypothesis specific to this geometry. |
| [F64](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=2.6666666666666665) | ![slide take -11](views/slide-approach.webp)<br>[slide take -11](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=take&at=-11) | A short curved reach in the recording. There is also room for a direct reach over the well here. |
| [F72](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=3) | ![slide take 40](views/slide-pinch.webp)<br>[slide take 40](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=take&at=40) | The same obscured lift. The deep well limits how far the thumb can open. |
| [F447](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=18.625) | ![slide return 60](views/slide-seat.webp)<br>[slide return 60](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=return&at=60) | The frame goes back first. The model maintains the pinch until the rims and one folded arm are seated. |
| [F450](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=18.75) | ![slide return 118](views/slide-withdraw.webp)<br>[slide return 118](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=return&at=118) | The palm partly hides the glasses at F450. The slide calls for a longer reach across the well and the middle finger has to pass clear of its neighbour. |

## Choosing a strategy for the whole action

Use **Play all** in either opening view. The left hand starts with the
loaded case already supported in air, clear of a table. It keeps that
grip until the right fingers have left the closed cover. A counter would
help with weight but prevent the approach under the wrap. A left-handed
operator might reverse roles. The asymmetric folded temples and the
operator's reach would then need another fit. No dominant hand is assumed.

| Strategy | Consequence for the next action | Decision |
| --- | --- | --- |
| Guide and lift clear | Keep the thumb hooked while the index steadies the bar. Leave the cover upright, move forward and lower the hand. On return, clear the shield before turning to press. | Use this route for wrap. It leaves the right hand available for the glasses. Check the high reach, prolonged left grip and whether the open cover stands on a print. |
| Direct reach across the shield | Join the same free poses by the shortest changes in joint angles. Halfway to the rim the hand cuts through the front bend. Halfway back the little finger hits the visor. | Reject for wrap. The direct reach to the glasses works on the slide. [Repeat both trials](../../../tests/refine.test.mjs). |
| Low brace and two pushes | Left thumb on the straight front wall, index at the back. The other thumb leaves the groove at 72 mm and finishes on the exposed edge. This reduces the worst estimated supporting load here and costs more wrist bend throughout. | Try on the slide first, with no glasses. Pause on level rails. Check for binding and a hard squeeze. |
| High brace and two pushes | Moving only the left grip to the flared lip reduces wrist flexion from 25° to 11° and deviation from 19° to 14°. It takes less estimated force to hold the case shut and to push it closed, but much more to finish opening it. | Keep as an alternative if the real parking resistance is small. [Compare the loading assumptions](../../sunglasses_slide/notes/handling.md#where-the-hands-go). |

A single push in the groove is a separate risk. At full opening, downward
pressure there can increase track drag faster than forward force. The edge
changes the lever arm. A regrip only works if the roof stays still during
the pause. The recording of the tin shows a second hand available to take
its lid. That hand is busy supporting our case.

## What still looks demanding

These are signed model coordinates in degrees, rounded to the nearest
degree. Each triple gives **forearm rotation, wrist deviation, wrist
flexion** in the [imported convention](../../../docs/objects/myohand.mjs).
Compare corresponding events under the same setup. They do not measure
pain, effort, preferred posture or time under load.

| Right hand | At first purchase | Last loaded pose | What to try |
| --- | ---: | ---: | --- |
| Wrap, lift bar | 82, −6, −28 | −29, −3, 28 | Can the thumb stay on the bar as the forearm turns through 111°? At the owner's view the triple is 79, 0, −9. |
| Wrap, take frame | 30, −2, 17 | 25, −6, 26 | A trial nearer the bridge required about 39° flexion at the top. The present pinch increases the moment about the fingers. |
| Wrap, press home | 80, −6, 8 | 79, −1, −28 | Check precision at the button. The elbow moves in to leave more room at the wrist. |
| Slide, groove | 48, −2, 4 | 29, 8, −13 | Can the thumb leave cleanly and reacquire the edge? |
| Slide, edge | 27, 11, −10 | 25, 16, −13 | A short final stroke still adds wrist deviation. Test the parking bump. |
| Slide, take frame | 22, −4, 15 | 14, −7, 21 | Check access between rim and wall without pressing the lens. |
| Slide, close | 29, 1, −2 | 60, −8, 20 | Keep the push level at the far edge. Watch the wrist when seating. |

Return of the glasses reverses each pinch. The loaded case stays at one
height. In mm from the case origin the neutral shoulder midpoint is
(70, −407, 200) for wrap and (105, −429, 162) for slide, facing +Y.
A common placement trial put the upright wrap out of reach. Through
opening, pickup, replacement and closure the simulated right wrist
travels about 1.55 m for wrap and 0.81 m for slide. The left wrist stays
fixed. This is a cost of the tall cover in these trials, with no credit
for natural turning of the case or shoulders as seen in the recordings.

### Could the same hand work farther from a stop?

I compared the [previous proposals](https://github.com/arthow4n/vibe-modelling-3d/blob/8f9c3fcf7b6309990b7aaa9fb4edc3d541424565/docs/objects/sunglasses-reaches.mjs)
with three small changes. These are **model limits**. Even an ordinary
straight finger can be at one. The comparisons suggest what to try on a
physical part. None ranks comfort for a person.

* **Sustain the wrap.** The left thumb used its full abduction. Moving
  its purchase about 2 mm across the front and 1 mm down leaves 3° at
  that joint. I kept the other fingers close to their earlier curl.
  Letting all of them move freely had allowed the middle and ring fingers
  to cross. Wrist deviation rises from 20° to 22° with 2.75° remaining.
  In the [same illustrative pull](../../sunglasses_slide/notes/handling.md#where-the-hands-go)
  of 5 N out and 2.5 N up, the supporting normals total 14.54 N versus
  15.40 N. I would try this small change, but still check the sustained
  wrist bend and whether rotating the case helps.
* **Press the wrap home.** I kept the finger angles and wrist frame at
  each loaded knot and tried a different elbow path. Sampling every
  quarter step from 8 to 88, the elbow moved up to 15.54 mm from its old
  path. The wrist and hand joint centres changed by less than 0.001 mm.
  The smallest margin to the −10° deviation stop increased from 0.04°
  to 3.28°. Peak forearm rotation went from 79.4° to 80.8°. Check the
  turn from the side with the elbow in view.
* **Close the slide.** Turning the middle finger 2° about the rear edge
  gave the wrist more room at the closed stop. The right pad was still
  0.10 mm away and the visible hand cleared. The [native finger
  check](../../../tests/refine.test.mjs) rejected it with a −0.134 mm
  clearance bound. With 0.7° and an extra 0.035 mm outward, the full
  path leaves 1.65° at the wrist versus 0.23° before. The middle finger
  needs up to 0.158 mm of local closure. Test that it can actually
  control the far edge.

The shared pinch still puts the thumb and index end joints about 0.30°
and 0.26° from their respective stops. The index straightens even farther
on the wrap bar. Check whether the pad can roll and release without the
nail taking over. A different frame or hand size could change all three
choices.

The [checked paths](../../../docs/checks/sunglasses-carry.json) include
both hands between actions and extra samples near changes of contact.
The loaded and empty stills omit the hands. [Free finger suggestions](../../../examples/fit/coordination.md)
helped with the previously unusual combinations during wrap opening and
closure. Even a combination common in the glove data can strike the
cover. See [the missed crossings](grip.md#between-the-slider-settings).
These remain single-size proposals. No test here proves that the user
would choose either grip or could comfortably sustain the required forces.

Design study, measurements and renders by OpenAI GPT-6 in Codex Cloud.
Reasoning effort unavailable.
