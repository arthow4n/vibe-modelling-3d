# Can the hand model explain a blind ring pickup?

[Real grips](observations.md) · [Earlier tests](control.md) · [Harbour](../README.md)

**No. Keep the next Pixel design on hold.** The owner can draw the phone one-handed. The model still cannot follow that working pickup from first contact through withdrawal. Use it to find collisions. Do not use it to choose or reject a grip for this action.

The old reach left clearance. Only 13 of the same 48 starts cleared the scene. Continuing the curl from those 13 brought the pad to the tilted ring seven times. All seven pushes would tend to close it.

[![Section through the middle fingertip and the same loop before and at first contact](contact.svg)](contact.svg)

This cut follows the same hand and stationary ring. The lower views share a scale. The opening arrow is a direction, with no turn imposed. The gap is the minimum over the full fingertip surface. [Open the section](contact.svg) · [Inspect all 13 clear starts](#which-surface-arrived-first)

## Which surface arrived first?

The [original solver](../control.py) aimed a skin point 0.18 mm off the tube and asked the obstacle solver for 0.16 mm clearance. Neither setting guarantees the final gap. An empty gap cannot carry force. The new [contact search](../contact.mjs) starts from those exact saved joints. It keeps both arms, other fingers, phone, loop and pocket in place except for bending the middle finger's last two joints.

| Initial angle | Scene clear | Visible pad first on loop | Rigid finger first on loop | Mounting plate first |
| --- | ---: | ---: | ---: | ---: |
| Flat | 3 / 12 | 0 | 1 | 2 |
| 5° | 2 / 12 | 2 | 0 | 0 |
| 10° | 3 / 12 | 2 | 1 | 0 |
| 15° | 5 / 12 | 3 | 2 | 0 |

All 35 original scene failures stay excluded. Of **36 tilted starts**, ten clear the scene. The ten original visible gaps were 0.15–0.53 mm. The three rigid stops on the tilted ring still leave 0.025–0.470 mm of air at the skin. In the seven pad contacts the rigid shape is still 0.264–0.560 mm away. These two representations share a skeleton. Neither measures real tissue.

<details>
<summary>Compare every clear start before and after the extra bend</summary>

Angles in degrees. Gap to the loop in mm. The extra bend is at the proximal interphalangeal joint (PIP). The last joint adds 0.75 times that increment. A dash means no pad work was assigned. Each row starts afresh.

| Diagonal / swivel / rest | Skin gap before → after | Extra bend | First stop | Normal arm, mm |
| --- | ---: | ---: | --- | ---: |
| −24 / 90 / 15 | 0.53 → 0.470 | 0.103 | Rigid finger on loop | — |
| 0 / 0 / 0 | 0.37 → 0.253 | 0.186 | Rigid finger on loop | — |
| 0 / 0 / 10 | 0.23 → 0.088 | 0.220 | Rigid finger on loop | — |
| 0 / 0 / 15 | 0.18 → 0.025 | 0.242 | Rigid finger on loop | — |
| 0 / 90 / 0 | 0.77 → 0.713 | 0.086 | Plate | — |
| 0 / 90 / 5 | 0.20 → touch | 0.306 | Pad | −13.81 |
| 0 / 90 / 10 | 0.18 → touch | 0.271 | Pad | −13.80 |
| 0 / 90 / 15 | 0.18 → touch | 0.272 | Pad | −13.72 |
| +24 / 0 / 0 | 0.17 → 0.053 | 0.172 | Plate | — |
| +24 / 0 / 5 | 0.16 → touch | 0.234 | Pad | −27.85 |
| +24 / 0 / 10 | 0.16 → touch | 0.232 | Pad | −27.91 |
| +24 / 0 / 15 | 0.15 → touch | 0.227 | Pad | −27.96 |
| +24 / 90 / 15 | 0.17 → touch | 0.252 | Pad | −13.74 |

The 180° and 270° swivels had no scene-clear starts. No pre-alignment was credited. The positions are samples, with no estimate of success frequency. The [full results](contact.json) include the two other finger bend ratios.

</details>

| Both hands at the pocket | Pocket front hidden |
| --- | --- |
| [![Right hand enters the pocket, left hand stays clear](contact-far.webp)](contact-far.webp) | [![Right middle finger at the free side of the loop](contact-front.webp)](contact-front.webp) |
| Side view | Looking past the palm |
| [![Middle finger from the side](contact-side.webp)](contact-side.webp) | [![Same position from the opposite side](contact-palm.webp)](contact-palm.webp) |

All four views show the last clear sample at +24° diagonal, 0° swivel and 10° rest. The two close side views hide both cloth and leg. Collision checks keep them. The right middle finger points down from the USB end. Across the clear starts its knuckle-to-tip reference lies 18–31° from vertical and the final segment 23–47°.

## Why stop at contact?

**The normal points the wrong way.** For opening axis **u**, point **p** relative to the hinge and unit push **n**, the signed opening arm is (**u** × **p**) · **n**. The seven arms range from −27.96 to −13.72 mm. The swivel arm ranges from −4.38 to +0.24 mm. An actual joint could turn sideways. The comparison holds it still to isolate the first instant.

**Sliding cannot rescue these seven starts at the tested friction.** Track the same point on the skin triangle back by 0.001° of PIP bend. Project its approach onto the tangent plane for the direction of impending slip against the stationary ring. Use the measured contact location each time. At friction coefficients 0.4 and 0.9 the most favourable sliding arms are −11.46 and −8.61 mm. Even choosing the best possible tangent at 0.9 gives at most −8.27 mm. A coefficient of at least 2.27 would be needed just to cancel the smallest disadvantage with zero hinge drag. This calculation gives no rolling path, preload or effort estimate.

**A forced turn intrudes.** Hold the hand at first contact and open the loop by 1° as a deliberate error. In all seven scenes the skin crosses the ring. The original skin point lies 0.230–0.478 mm inside the new surface. That is a displacement the skin, hand or phone would have to accommodate. No unmeasured softness was allowed to bridge a gap or erase a collision.

**The phone needs a reaction.** For a hypothetical 1 N upward load at these contacts, even with friction 0.9 the smallest required horizontal reaction ranges from 0.31 to 0.68 N. This assumes a side support supplying only horizontal force. Once free of the pocket, a vertical force at the same single point would miss the rectangular phone's assumed mass centre by 19.54–31.59 mm. Other fingers, a shifting phone and a new patch could change that. Actual mass distribution, force, cloth drag and transfer are unknown. [Compare a measured lift and the loss of one support](observations.md#a-separate-measured-lift).

<details>
<summary>Inspect the numerical checks and the attempted trajectories</summary>

The [25 mm comparison opening](control.md#the-external-comparison) has a 2.3 mm round tube, a 2 mm base and an assumed hinge 23 mm towards USB. It represents commercial dimensions. The owner's rough 54.67 mm from the bottom and 37.11 mm from the right go to a [pivot base edge](../../pixel_grip/feedback.md). They supply neither a centre nor a tolerance.

Starting at [each saved pose](starts.json), advance the PIP in steps up to 0.25° and bracket the first crossing within 0.000001°. The numerical search stops within 5° or at the joint limit. The skin calculation uses triangle pairs. The rigid calculation uses native fingertip geometry. Verify both sides of each bracket, intermediate approach samples and all original results with the [unchanged scene checker](../gesture.mjs). No force acts on a separated sample. Sampling does not rule out an unseen crossing between poses.

The [published free-motion ratios](observations.md#which-measurements-transfer) of 0.56, 0.75 and 0.97 all give the same stopping categories. Rechecking the contact normals against a smooth tube at those locations keeps every best-case arm negative. The [native replay](../contact.py) checks 307 paired poses including the errors and the two illustration poses. Seven limb samples exceed the finger coordination review flag, all in earlier controls or rejected starts. No new curl sample is flagged.

| Replayed path | Original poses clear | Extra quarter steps clear |
| --- | ---: | ---: |
| Straight sweep | 3 / 6 | 5 / 15 |
| Diagonal sweep | 4 / 6 | 7 / 15 |
| Steep curl | 2 / 6 | 3 / 15 |

Interpolate the original joints and imposed fold angles linearly within each path. **All 24 clear samples still have a visible gap.** The already upright insertion retains 77 / 77 clear poses. Shifting the phone by 12 mm still rejects all 20 controls. Neither counts as a working pickup. [Inspect the earlier poses](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#examples).

Run from the repository root. The first command checks the force, motion, contact and load controls. The second regenerates the data, section and stills in scratch, then compares them to this record. Use `--write` in place of `--check` to replace those six files after a deliberate study change.

```sh
node --test tests/harbour-contact.test.mjs
./execute.py --threads 1 model/pixel_harbour/contact.py --check
```

This is a stopped diagnostic. There is no successful motion to play or certify. [Harbour's independent bank, disc, product and print checks](repeat.md#read-the-decision-first) remain in force.

</details>

## The observation that could change the decision

A short side view of the working grip could distinguish an outside catch from entry through the middle. Show only the hand, phone and pocket. Start before touch with the camera end down and leave the ring as it happens to sit. Keep the hinge, free rim, other fingers and pocket lip in view through opening, clearing the lip, a brief unsupported hold and setting down. Repeat at a different natural swivel. If cloth hides contact, repeat beside an open-sided fabric pocket for visibility and keep the real draw for comparison. No helper hand or pre-opening.

A ruler beside the resting hardware would give rim height, thickness, inside width and hinge axis relative to the base. Video alone cannot supply friction or force. A known pull at a measured lever arm, phone mass and withdrawal force would help separate hinge resistance from cloth drag. Keep any personal recording private. A usable model must reproduce the observed action and still reject missed contact, reversed drive and lost support.
