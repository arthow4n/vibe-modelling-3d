# Print and test the detachable Pixel 11 Pro XL grip off the phone

<a id="try-the-grip-without-the-phone"></a>

**Archive only. Skip this print.** The owner rejected the bulk and reported a [support failure on a ring print](feedback.md). The exact plate is unknown. The following instructions identify the previous guarded set.

[The design](README.md) · [Why the ribs matter](paths.md) · [What the hand can reach](guard.md) · [Files and slice checks](beds.json)

Start with **one PETG plate**. It has the whole grip, the socket and
the back disc. If the hinge frees and the control works, print the small
square of TPU to test the joint through the soft case wall. Keep the
PETG parts for the full case. This grip has no drop or load rating. Use the grip and socket **from the same
file**. The [new balance](guard.md#try-turning-the-phone) changes the key position.

<img src="../../docs/images/pixel/trial.webp" width="510" alt="The grip aligned over the small TPU test surround. Orange marks the moving control.">

| One plate per row | Primary | Matching mesh | Source | Orca 2.4.2 estimate |
| --- | --- | --- | --- | --- |
| 1 · Grip and socket · PETG | [STEP](grip_trial.step) | [STL](grip_trial.stl) | [Bed](grip_trial.py) · [Joint](joint.py) | 21.85 g · 1 h 09 |
| 2 · Seat trial · TPU 95A | [STEP](seat_trial.step) | [STL](seat_trial.stl) | [Surround](seat_trial.py) | 8.87 g · 1 h 05 |
| 3 · Shell and camera trim · TPU 95A | [STEP](pixel_case.step) | [STL](pixel_case.stl) | [Bed](pixel_case.py) · [Shell](jacket.py) | 35.46 g · 4 h 17 |

Allow about **31 g and 2 h 14** to try both materials. These are slicer
estimates from the supplied STLs. No measured times are available. The
full assembly uses plates 1 and 3. The square is only a test.

## At the printer

Centre each layout as a unit at 100%, in mm. Keep the orientation. Avoid
splitting or arranging individual pieces. Use [Q2C 0.4 mm](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
and slice by layer. **Generated supports off**. Each plate prints in one colour. Orange marks the dial in the
overview. In the cleanup images below it marks supports to remove.

- **[PETG process](profiles/petg.json)** · Generic PETG, 245 then 250 °C,
  0.20 mm, Arachne, four walls, 100% rectilinear, **back seam**, no brim.
  The loop stands upright. Orca warns about a floating cantilever.
  Inspect the [axle and roof bridges](paths.md) before printing.
  Generated support can trap the joint.
- **[TPU process](profiles/tpu.json)** · [95A](../tpu_damping_box/profiles/tpu95a.json)
  at 230 °C, 0.20 mm first layer then 0.16, Classic, two walls,
  [four bottom layers](pull.md#what-holds-the-socket-in-the-soft-case),
  7% adaptive cubic, wall speeds 30 mm/s, auto brim. Print the case and
  square exterior down. There are no temporary bridges to cut out of the ports.
- These slices use Orca's **High Temp Plate** setting, PETG 80 °C and
  TPU 35 °C. Match the plate to the actual surface. Use the surface
  maker's release advice, especially for TPU. Let the parts cool fully.

## Free the moving parts

<img src="bed.webp" width="370" alt="PETG print orientation with the upright loop, socket and separate thin round disc.">
<img src="../../docs/images/pixel/pads.webp" width="370" alt="Turn over the grip to see four orange pieces that come off downwards. Keep the four intervening pale lugs.">

1. Set aside the thin **round disc**. Keep the socket and the four broad
   **lugs** on the grip. Remove the four loose curved pads under the socket.
   Turn the grip over. Rock the four outer handles under its rim to break
   their small ties. Pull each orange sector out towards the bed side.
   Smooth two tie marks on the rim and two higher up inside the guard.
   Do not cut the lugs or the narrow key.
2. **Leave the loop upright.** Wear eye protection. Hold the base with the
   little line at the far side. Find the tabs in front of the hinge, shown
   in orange below. Grip one flat tab with slim pliers. Ease its top
   a little **outwards**, away from the adjacent bearing. Avoid
   levering against the ring. Once loose, pull it straight forward
   about 5 mm and then lift it away. Repeat on the other side.
   Check the empty gaps under both heels for strings and stumps.
   The middle tongue and both round bearings stay.

![Grip a tab from the front. Pull the short foot forward until clear, then lift. The second tab stays in place in this sequence.](tabs.webp)

   Stop if a tab stretches, cracks or starts to take the bearing with it.
   Clean breakage is untested. The [earlier complete plate](https://github.com/arthow4n/vibe-modelling-3d/blob/9ee9e85fd35d32756fa77c220266715027216d4c/model/pixel_grip/print.md#free-the-moving-parts)
   uses fine cutters instead. Keep its instructions and parts together.

3. Remove strings. Turn the centre a little and fold the loop gently
   both ways. Then check a full swivel. The lower notch must move between
   stops independently while the outer cover stays still. Stop at a hard
   snag, whitening, a cracked eye, a loose arm or a joint that needs force.
   A snag once per revolution suggests residue or warp. A frozen hinge
   needs the heel gaps, axle floor and bores inspected before changing the fit.

## Lock and unlock

Set the socket face up on a flat surface. Match the projecting key to
the narrow slot. With the line on the cover pointing up, the notch
starts **down and right**. [Find it in one colour](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-grip.html#remove&detail=1&plain=1). Lower it flat. Press the notch and sweep it
left to the bottom stop. Pull the loop gently to seat the lugs. Repeat
in reverse to remove it. There is **no spring or click**. Make sure a
partial turn or a false seat cannot be mistaken for locked.

<img src="stacks.webp" width="420" alt="Viewed from inside the TPU square. The socket goes into the pocket and the round disc rests in the back recess.">

Turn the TPU square over. Seat the socket from the inside with its flat
end towards the line on the case. Its front should sit flush. Set the disc
in the shallow recess and hold it in with a flat backing while turning
the sample over. The disc is loose until backed. Match the two lines.
Repeat the sweep between the padlocks. Pull straight and then
[obliquely in both directions](pull.md) over padding. Swivel under a light
pull. Inspect the lug roots and eyes. Fold the loop and brush the dial.
Press and release without turning.
With a hand underneath, turn the square briskly sideways in both
directions. Hold the camera mark pointing right. Carry it loose, then
look for a change at the closed padlock before trying a pull again.

- **Dial drifts or lifts out near closed** · Reject the lock even if
  the first pull felt strong. Check the square stop and its seating.
- **Socket peels through** · Inspect the TPU shoulder, flange orientation
  and corner lift. A change to the lock alone will not fix this.
- **Will not open by hand** · Check for a high tie mark, a sagging
  underside or a catch at the key. If clean, revisit the finger contact
  and the turn. No prying or tools for normal removal.

## Fit the complete case

![View from inside. Press in the camera trim and socket, then set the loose gold disc against the socket before fitting the phone.](inside.webp)

Check the complete case empty first. Fit the camera trim from inside,
press the bead through evenly and check that its flange lies flat. Install
the socket and disc as above. Remove all grit and raised edges. Keep the
case opening up while seating the phone. Watch the disc and the flexible
buttons. Check the screen lip, real cables, microphones, camera contact
and the corners of photos at the widest setting. Stop for a lifted
corner, pressure mark, sticking button, loose component or visible obstruction.

**At 0.5×, fold toward USB or remove the grip.** The raised loop and
a camera-side fold can [clip the lower frame](camera.md). Check the
saved picture with the loop in place and with it removed.

The square leaves out the side rails and camera opening. Repeat the
retention checks on the full case over padding, supporting the phone
separately. Do not rely on this prototype to catch a fall. The old
[working hinge](../pixel_11_pro_xl_case/notes/captive.md) remains available.
