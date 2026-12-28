# What would make the grip worth carrying?

[Back to the Pixel case](README.md) · [Earlier brief and prints](../pixel_11_pro_xl_case/README.md#owner-brief)

![Closed and open, on the same XL outline. From left to right, fixed strap, magnetic strap, V10, bar, wings and bare hinge](choices.webp)

Original scale sketches on the same handset. The optics indicate orientation.
Only the third mount comes from finished CAD. The narrow end of each strap
would have to slide or stretch to make the arch.

| From left | In use | Decision |
| --- | --- | --- |
| Strap | A single low loop in the pocket. It has to stand up far enough to fish out with a nail. | Good if a fixed direction and removing the phone to get the strap off are acceptable. |
| Magnetic puck | Pull the entire grip off. A pull is also how the grip supports a dangling phone. | Needs bought parts and puts both jobs on the same interface. |
| V10 | Strong visual centre, but a 61.2 mm disc fills three quarters of the back. The two tiny hollows next to the hinge are the controls. | Keep the idea of a cover. Check the hand first. |
| Bar | Enough room for big pads. Corners swing out into the grip and leave the direction of travel unclear. | Too much extra width. |
| Wings | The controls stand out but could catch in a pocket or drag under an ordinary grasp. | Bring them inside the outline. |
| Hinge alone | The folded hoop reads cleanly. The base is almost lost underneath. | Keep the silhouette as a goal. Reserve room to turn a control independently. |

## Look at how a finger gets in

- [Peak Design](https://www.peakdesign.com/en-gb/products/everyday-loop-case-iphone-14-charcoal)
  and the [pocket and grip photos](https://enjoyyourmobile.com/peak-design-mobile-everyday-case-fuer-iphone-mit-loop-68924517)
  show the appeal of a flat band. [Users describe](https://www.reddit.com/r/peakdesign/comments/sf1aw2)
  the fiddly first lift and different choices of finger. The wider [Loopy grips](https://www.loopycases.com/products/cool-gray)
  can stay proud. Check for a place to **start** lifting the folded ring, then
  see what sits between the adjacent fingers.
- [Quad Lock](https://www.quadlockcase.com/products/phone-ring-stand)
  shows the other hand raising a ring out of a recessed disc, then the
  phone in landscape. Their [4 mm accessory](https://support.quadlockcase.com/hc/en-us/articles/11356803818511-Phone-Ring-Stand)
  benefits from a purpose-built recessed receiver. Its thickness is a
  useful comparison when judging a printed through axle and two eyes.
- [Ohsnap's two grips](https://ohsnap.com/cdn/shop/files/GripModes.jpg?v=1772052235&width=1440)
  and [reports on magnetic attachments](https://www.reddit.com/r/MagSafe/comments/1twm817)
  suggest checking leverage during removal from a mount as well as a
  straight pull. These are examples of use, not force measurements.
- The [flat print-in-place ring](https://makerworld.com/en/models/1242453-print-in-place-phone-ring-holder)
  avoids printing a crown in the air. Compare the extra width of a full
  ring and its hinge with the [shorter bridge](../pixel_11_pro_xl_case/bayonet.py)
  on the upright hoop. A fold alone covers only one axis.

## The hand behind the hand

![Orange probes inside the old ring legs on the left. The same probes clear the ring when placed across a larger diameter on the right.](probes.webp)

The left view is 36° into V10's 38° release. A 15 mm ball placed normally
over one groove would overlap the upright assembly by **4.68 mm**. The right view reserves space for the
same pads at opposite ends of a 40 mm diameter.

| Pad diameter | V10, best fixed hoop angle tried | Opposed at radius 20 |
| --- | ---: | ---: |
| 12 mm | −1.82 mm | +5.29 mm |
| 15 mm | −3.32 mm | +4.60 mm |
| 19 mm | −5.32 mm | +3.87 mm |

[Reproduce](targets.py) with `./execute.py --isolated model/pixel_grip/targets.py`.
The table gives the least space left to the STEP hoop or swivel across
both pads during a sampled turn. Negative means overlap. Take 2° steps on
the pressed plane. For V10 try 36 half-turn orientations at 5° spacing.
For the proposal, set the axle across the pad line at mid-turn, then leave
it fixed over 40°. The adjacent skirt, real skin, angled approaches and
using a single nail can all change the result. V10's print status is unknown.

![Trying the opposed pinch. The close views from the side reveal the little finger passing through the supporting hand, then the fingers lifted clear.](pinch.webp)

In the upper left view the raised hoop looks easy to straddle. From the side the little
finger goes straight through the fingers holding the phone. Red marks
the intersection of the two skins. A different approach puts the ring
finger there instead. Below, curling the spare fingers away restores
space between the hands but the pinching pads can miss the control.
These rough [articulated hand](../../examples/fit/README.md) sketches
also have local skin folds. They serve to reject a demanding gesture,
not to establish the reach of a population.

**Drop the required pinch.** Let one finger push against a broad face
towards the edge of the disc. Reserve a way to keep the control from
opening in ordinary use. Check what happens when the hoop is down,
where the other hand reacts the turn and how to lift the released part.
