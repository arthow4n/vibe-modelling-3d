# Holding the squirrel while turning the brush

Set the squirrel near the front edge of a table, nose to your left
and angled slightly away from you. Turn the tail to its left stop.
Steady the body below the shoulders with your left hand. Pinch the
sides of the brush near its middle with your right thumb and index
finger. Leave room under your wrist. Stop if the turn needs force.

| Looking down from the operator's side | Looking back from across the table |
| --- | --- |
| ![Right thumb on the near flank of the brush as the left hand steadies the haunch](release-near.webp) | ![Fingers clear of the lug as the brush rises 2.6 mm at the stop](release-far.webp) |
| ![The right hand has turned 50 degrees and is lifting the tail off the post](withdraw-near.webp) | ![The socket has cleared the post while the left hand still holds the body](withdraw-far.webp) |

These are simulated views of the same two instants. In the first row
the ledge has cleared the lug. In the second the tail is 23.2 mm above
its seat. Keep hold of it until you can set it down on its flat end.

## What real hands do

Two photographic repair sequences show a similar turn and pull. Open
page 5 of each PDF. The photographs stay at iFixit. Reuse rights for
these individual images weren't verified.

- Anas Alaoui's [Honda CR-V guide](https://documents.cdn.ifixit.com/pdf/ifixit/guide_147490_en.pdf#page=5),
  step 6, shows one hand bracing the black socket while the other holds
  opposite sides of the bulb. The second frame shows space between
  the two parts with both grips still in place. Compare the second row.
- Kelly Dixon's [Chevy Equinox guide](https://documents.cdn.ifixit.com/pdf/ifixit/guide_137781_en.pdf#page=5),
  step 6 from left to right, shows fingers staying back from the opening
  as the bulb comes out. Step 7 shows the return along the same axis.
  The squirrel needs an extra lift before the turn. The table supports
  its feet and the wider brush puts the pinch farther from the joint.
  Neither sequence establishes our wrist angle or the force needed.

## Why grip the middle

A pinch near the bottom crowded the haunch and put the fingers under
the bulge of the brush. With the nose pointing straight left and more
table under the forearms, an early grip ran out of wrist travel after
about 14° of the extra 50° turn. Reusing that pinch at the far end
also put the hand into the rump. Gripping higher, turning the nose 36°
away, moving the shoulders a little left and bracing lower gave room
to finish the turn without changing grips. If you run out of room,
lower the tail back onto the stop before repositioning your hand.

## Scope of the check

[Replay the arms](../handling.py) with `./execute.py model/squirrel/handling.py`.
Add `--images` to remake both views. The [poses](grip.json) use one
unscaled [arm and hand model](../../../README.md#hand-models-in-interactive-reviews).
The table edge is 100 mm in front of the post. The centre between the
shoulders is 260 mm above the table, 380 mm back and 35 mm left of
the scene origin. The post is 30.6 mm right of that origin.

The [surface check](../handling.mjs) starts with both grips established
at the left stop. It follows 46 positions through the lift, turn and
straight withdrawal to 28 mm. It uses the same reduced surfaces as the
use page, with a solid bench and both forearms. The hand surfaces
cleared each other and the obstacles. Native arm replay also passed.
The largest coordination score was 4.98 against a review level of 6.76.

- Allowing 0.65 mm of local pad closure, the greatest gaps were 0.605 mm
  at the brush and 0.427 mm at the brace, rounded up. The moving pads
  faced each other throughout, with a normal dot product below −0.91.
- Relative travel between a pad and the same patch of tail stayed under
  0.021 mm per interval. Freezing the thumb at the preceding pose failed
  the 0.04 mm test on all 45 moves.

This is a reach check for one grip. It leaves the approach, ordinary
swing, release of the fingers and reinstallation to a physical trial.
It cannot establish friction, comfort, torque or a fit for other hands.

[Return to the instructions](../README.md#fit-and-swing-the-tail) ·
[Joint checks](engineering.md)
