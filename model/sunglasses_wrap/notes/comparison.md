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
the linked 24 fps watermarked preview at 3, 18.625 and 19.5 seconds.
These are zero-based frame numbers. The commercial stills stay with
their publisher. Use this sequence for the order of operations. Its
provenance and the hidden finger surfaces are less certain than in the
multi-camera study.

| Recording | Simulation | What to compare |
| --- | --- | --- |
| [F72](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=3) | ![wrap take 40](views/wrap-pinch.webp)<br>[wrap take 40](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=take&at=40) | The taking fingers obscure the frame. Check the right index behind the rim and thumb on the outside here. |
| [F447](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=18.625) | ![wrap return 60](views/wrap-seat.webp)<br>[wrap return 60](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=return&at=60) | The other hand steadies the case. In the model the liner takes the weight before release. |
| [F468](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=19.5) | ![wrap close 70](views/wrap-press.webp)<br>[wrap close 70](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=close&at=70) | Closing the hinged case uses broad contact. A single index pad on the narrow wrap bar is a hypothesis specific to this geometry. |
| [F72](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=3) | ![slide take 40](views/slide-pinch.webp)<br>[slide take 40](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=take&at=40) | The same obscured lift. The deep well limits how far the thumb can open. |
| [F447](https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4#t=18.625) | ![slide return 60](views/slide-seat.webp)<br>[slide return 60](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=return&at=60) | The frame goes back first. The model maintains the pinch until the rims and one folded arm are seated. |

## Where the comparison stops

- The left hand supports the case throughout each action. Changing
  hands would also change access to the asymmetrically folded temples.
  No dominant hand is known. The illustrated right-hand choice keeps
  one hand free for the contents after operating the lid.
- Both arms start from a common shoulder reference facing +Y. In mm
  from the case origin it is (70, −407, 200) for wrap and
  (105, −429, 162) for slide. Holding the slide nearer chest height
  reduced left wrist deviation from 25° to about 14°. The same
  placement put the upright wrap out of reach in a trial. The left
  thumb is still near its model abduction limit on both.
- A pinch farther along the rim lets the wrist stay less flexed during
  the wrap lift (about 26° at the top versus 39° nearer the bridge).
  The longer offset increases the moment of the glasses about the grip.
  The well can block a more open thumb during approach.
- The eight actions are separate. The empty and loaded stills omit the
  hands. The re-positioning between tabs, gravity stability of the
  upright cover, rail friction and effort on real parts remain unverified.
  The prescribed bends and spring spread do not predict material behaviour.
- [Every displayed step](../../../docs/checks/sunglasses-carry.json)
  includes both arms, surface crossings, support and a motion owner.
  Look at the [coordination flags](../../../examples/fit/coordination.md)
  on the wrap turn and closure. They indicate unusual free fingers in
  a sample of other tasks. They cannot establish comfort. Contact gaps
  assume local skin closure. See [fit and effort](../../sunglasses_slide/notes/handling.md).

Design study, measurements and renders by OpenAI GPT-6 in Codex Cloud.
Reasoning effort unavailable.
