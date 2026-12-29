# Front-opening case for an electric toothbrush and toothpaste

**Unprinted.** Push a wide band up over the shoulder, then take off
the whole front. Keep the back tipped into your hand. Both items are
visible, including the toothpaste cap. The brush travels with its head
attached. There is no separate latch to press while pulling.

[Play all five assembly steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-wrap-d2750fb0b8fb.html#play=all) · [Inspect a step](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-wrap-d2750fb0b8fb.html#view=brush&sample=21)

Choose **Video** in the player for a captioned MP4. Use **Inspect step** to
pause on a position. Mark a surface or draw numbered notes and copy the
view for chat.

The red warning in the last step is intentional. A [rigid band hits both stops](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-wrap-d2750fb0b8fb.html#view=band&sample=22). In a [second check](https://arthow4n.github.io/vibe-modelling-3d/reviews/dental-wrap-d2750fb0b8fb.html#view=band-trial&sample=21), holding each side 1.3 mm farther out clears them. That check says nothing about the force needed.

<img src="../../docs/images/dental-wrap/family.webp" width="800" alt="The same case closed, open with toothpaste cap up and brush in place, and empty with the soft heel fitted.">

**Try the short section first.** The band has to stretch over two bumps.
The [section](belt_trial.step) and [actual band](belt.step) together take
about 41 g. If it is hard to move by hand, creeps off, or lets the halves
peel apart, stop there. A good sample leaves the long case to check for
warping, leverage and bag retention.

| Part | Print status | Matching files | What to check |
| --- | --- | --- | --- |
| Trial only · PETG | Unprinted | [Short shells STEP](belt_trial.step) · [STL](belt_trial.stl) · [Source](belt_trial.py) | Do the edges meet flush? Can you push the band off without a tool? |
| Trial and whole case · TPU 95A | Unprinted | [Band STEP](belt.step) · [STL](belt.stl) · [Source](belt.py) | Reuse the same band if it springs back and stays put. |
| Whole case · PETG | Unprinted | [Both shells STEP](dental_wrap.step) · [STL](dental_wrap.stl) · [Source](dental_wrap.py) | Try the empty case, including a pull at the long ends. |
| Whole case · TPU 95A | Unprinted | [Heel STEP](heel.step) · [STL](heel.stl) · [Source](heel.py) | Check the actual handle, switch and toothpaste seal. |

Production uses the last three files. The estimate is 138 g and 5 h 50
across three jobs. Follow the [plate settings](print.md). The front and
back together occupy almost the full length of the Q2C bed.

## Try the band

<img src="../../docs/images/dental-wrap/trial.webp" width="520" alt="Two short shell sections and the full band, as printed with its wide edge down.">

1. On the two short PETG shells, find the half with two pairs of bumps.
   This is the front. Line up the small inside ribs. Press the halves
   together with the narrower rim inside the front.
2. Hold the halves together below the bumps. Keep the wider edge of the
   soft band at the top. Slide the band down from the end just above
   the small ribs. Ease it over the upper bumps. Let it settle between
   the two pairs. Confirm it seats on **both** sides.
3. Pull gently on opposite halves. Slide the band a little each way.
   It should stop at the bumps. Put your thumb and fingers under the
   wide edge and push it back off. Stop if it folds over, sticks, tears
   or takes a permanent set.
4. Repeat with damp fingers, then leave it fitted and try again later.
   Keep the band off the case for cleaning. This sample has two open cut
   ends. Its stiffness can differ from the complete shell.

![Vertical section through a stop and plan view of the overlapping edges](notes/band.svg)

## Pack and open

- Rest the back in your palm with the tall side to your right. Keep the
  open face tipped up and the base below the head. Set the soft heel on
  the bottom lip. The socket goes on the right, the two fins on the left.
- Start the brush handle in the socket with the bristles towards you.
  Keep the head slightly forward while the handle goes in, then swing
  the head under the upper rim. Keep the switch clear of the rests.
- Close the toothpaste cap. Put the flat seal down between the fins.
  The crimp runs across the case. Check that the tube sits behind the
  rim all the way up.
- Bring the whole front straight in. Check the edges all around before
  sliding on the band from the narrow end. The band should never have
  to pull the halves shut.
- To open, hold both shells together below the band. Push the band up by
  its wider edge. Slip it over the shoulder and off the case. Keep the
  back tipped into your hand. Grip the front by its narrow end and pull
  straight out until the rim clears. Rest the front and band somewhere
  dry. Keep supporting the heel as you lift the contents out.
- Remove the loose heel and dry the parts separately. Check under the
  band and behind the rests. This is a transport cover without a seal
  or ventilation rating.

## Fit and limits

The shells measure 264 × 104 × 50.4 mm, growing to 111.46 × 57.86 mm
across the band ledge. The [measured contents and earlier prints](../dental_pods/notes/choice.md)
explain why the toothpaste stays cap up. The seal is easier to see here
than when lowering it into a deep case.

The [size guides](../dental_pods/items.py) use a 255 mm brush, a
160 × 55 × 40 mm tube and a 30 mm cap. Only approximate overall measurements
are known. The tapered shoulder and head offset are assumptions. The
31.4 mm soft bore gives 0.7 mm radial room for a 30 mm handle and
2.2 mm for a 27 mm handle. There is about 3.3 mm above the tip on the
centreline. Two pairs of rests limit fore-and-aft travel. They leave the
tentative switch area open.

The fins guide the flat end. They do not clamp the tube. A 160 mm tube can
move more than 20 mm towards the shoulder if the case is inverted. A
shorter one can come out of the fins. Check for shifting, cap opening,
a caught switch and bristles rubbing the face. Stop if the tube needs
squeezing to close the front. Check the empty shell for peeling at both
ends. Try a gentle inversion with harmless substitutes over a towel
before trusting it in a bag.

[Print and fit checks](print.md) · [Shell geometry](case.py) ·
[Loose-parts guide](assembly_guide.py) · [Additional checks](review.py) ·
[File and slice records](beds.json)

OpenAI GPT-6 in Codex Cloud. Reasoning setting unknown. The owner supplied
the need, approximate measurements and earlier print feedback. The soft
floor uses the repository's [L20 construction](../tpu_damping_box/l20_standard.py).
