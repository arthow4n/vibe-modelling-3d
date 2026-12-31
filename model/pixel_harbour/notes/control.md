# Does the hand test work on a commercial ring?

[Decision](../README.md) · [See the three hand comparisons](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#examples) · [Other ways to start the lift](loads.md)

**Only part of it works.** The owner can get a phone out of a pocket with a commercial ring at arbitrary angles. The virtual hand still cannot reproduce that entire action on an external comparison ring. Reject the demonstrated paths for release. Treat the real pickup, transfer and hold as **inconclusive**. There are separate reasons to reject the case that do not depend on these hand models.

[Continue the curl on the same starts](contact.md). The earlier solver deliberately left clearance. At seven tilted starts, a little more bend reaches the loop with the pad. Each measured normal points towards closing. **Do not use the model to decide the real pickup.**

## What is actually known

- [Bunker Ring Essentials dimensions](https://store.shopping.yahoo.co.jp/haruco-sky/h001-014/free-space/) give a 38 × 48 × 7 mm envelope and a 25 mm inside diameter. Compare the [hand placement](https://biccamera.rakuten.co.jp/item/4571480951008/) with the [ring folded against the back](https://www.ebay.com/itm/126290950027). The plate is narrow relative to the phone. The outside edge is available from the side. A recessed case can hide this route.
- The [iFace circular version](https://jp.iface.com/products/ring-innercircle-type?id=41-195710) gives a 22 mm opening. [AAUXX iRing Glitter](https://uniqstyle.co.jp/news/release/20201214.html) has a roughly 35 × 40 mm plate, 2 mm base and 7 mm total thickness. [iRing specifications](https://www.bhphotovideo.com/c/product/1321297-REG/iring_ir_wt01_universal_smartphone_ring_grip_stand.html) give a 6.4 mm thickness, 360° turn and 180° swing. These products bracket the comparison. None identifies the owner's ring.
- [AAUXX exploded animation](https://www.uniqstyle.co.jp/products/mobile-acc/iring-lp/img/feature_aauxx_ring.gif) shows the central attachment and separate ring. In [the in-use comparison](https://www.uniqstyle.co.jp/products/mobile-acc/iring-lp/img/comparison_img01.gif), inspect frames 0, 2, 4, 6 and 8 of 13. The ring is open at the start. The user lets go with the phone over the table. [The Link demonstration](https://www.uniqstyle.co.jp/products/mobile-acc/iring-link2/img/link2.gif) shows a second hand operating the release.
- In the [Ohsnap press and slide clip](https://cdn.shopify.com/videos/c/o/v/b3f76cf131d24c6b93679fba2471193c.mp4) from the [tutorial](https://ohsnap.com/pages/snap-4-tutorial), the other hand supports the phone at frames 0–12. A push at 18–42 precedes the cap crossing two fingers at 48–66. Compare the slide at 72–102, counting at 24 fps. That backing cannot be assumed during withdrawal.
- [Standing and seated pocket footage](experiments.md#what-actually-moves) shows clearance and hand repositioning. Cloth hides the start. [Foldable phone owners](https://www.reddit.com/r/galaxyzflip/comments/xzggq0) also describe drawing by a ring. [FlyGrip's instructions](https://shop.flygrip.com/pages/flygrip-benefits) place the top end down and the screen toward the leg, then draw with the grip closed. An edge pull and a same-finger opening have different requirements. No inspected clip shows every phase of this owner's exact action.

## The external comparison

The [hand model](../control.py) uses a round-section ring on a flat plate. The proxy has a simple hinge block and phone. It excludes the new case. Its plate and pivot are estimates. Pivot measurements on the [existing record](../../pixel_grip/feedback.md) go to near edges. The unknown radius and installed dimensions rule out recovering the centre. The following sensitivity positions are **test assumptions**.

| Opening, height, base | Pivot towards USB from centre | Scene-clear starts at a 24° diagonal |
| --- | ---: | --- |
| 22, 6.4, 2 mm | 17 mm | 0°, 90° |
| 25, 7, 2 mm | 23 mm | 0° |
| 25, 7, 1.5 mm | 30 mm | None |

Every row tries 0°, 90°, 180° and 270°. The middle finger reaches towards the USB side of the opening. The initial comparison uses the same restricted posture search, rigid pocket lip and thigh, other arm, MyoArm collision shapes and independently posed WebXR skin as the [first study](experiments.md). Both surfaces share joint angles. They cannot provide independent measurements of soft tissue. A scene-clear pose only clears the collision tests. It can still miss the grip.

![External folded ring and reaching hand](../../../docs/images/harbour/controls-sweep0pocket-side0.webp)

In the middle row at zero yaw with a straight wrist approach, the shallow sweep clears the scene at 0°, 10° and 20°. Skin gaps are 0.37, 0.32 and 0.23 mm. The corresponding collision-shape gaps are 0.12, 0.12 and 0.15 mm. Extending the nearest skin normal across the gap gives opening arms of **−27.96, −27.94 and −27.86 mm**. The sign means closing. These are geometric directions, with no force applied across empty space. At 35° the hand crosses the pocket. The alternative steep curl misses by 2.79 mm at the first pose and crosses the pocket at 20°. The diagonal sweep clears four imposed poses before intersection at 55°.

The model follows a prescribed point on the moving ring. A real pad can flatten, slide, roll and change the point it loads. The case and cloth can move. [Measurements of fingertip motion under compression](https://pmc.ncbi.nlm.nih.gov/articles/PMC8778951/) distinguish specimens and loading conditions. A 2 mm imposed displacement in one test supplies no general allowance to close a simulated gap. There is no adjustment for favourable friction or for ignored skin overlap here.

## What if the ring starts slightly raised?

The commercial grip can rest at a slight tilt. Starting perfectly flat and then forcing it through a sequence missed that distinction. An already upright control goes too far the other way. The actual resting angle, installed dimensions and pivot radius remain unknown. The two rough edge distances give neither a hinge centre nor a fit tolerance.

[Start the reach again at each tilt](../rest.py). Keep the 25 mm comparison opening, the rigid pocket, the original shoulder height and the same shallow approach to the inside of the rim. Use a fresh arm solve at each of four swivel positions for each wrist direction. The flat column repeats the comparison for context. The 5°, 10° and 15° starts are sensitivity tests. No earlier pose pushes the ring to its starting angle.

| Wrist direction | Flat | 5° | 10° | 15° |
| --- | ---: | ---: | ---: | ---: |
| Straight, scene clear out of four | 2 | 1 | 2 | 2 |
| +24°, scene clear out of four | 1 | 1 | 1 | 2 |
| −24°, scene clear out of four | 0 | 0 | 0 | 1 |
| Smallest visible gap in a clear scene | 0.17 mm | 0.16 mm | 0.16 mm | 0.15 mm |

At 15° the quarter-turn becomes accessible on both diagonals. That matters for the reach. Across the 36 tilted starts, ten clear the scene. The visible finger still misses by 0.15–0.53 mm. Extrapolating the nearest normal in those ten poses gives closing arms of 13.74–28.01 mm. On the +24° diagonal with reversed swivel, the 15° start gives a small positive arm of 0.10 mm, but the hand crosses the leg. Two other self-intersecting poses have no usable pad witness. No force acts across the measured gaps.

These separate starts show that initial tilt changes which reaches look possible. They cannot establish a continuous under-edge curl. The rigid pocket, fixed phone attitude and restricted arm search remain limitations. The commercial success in real use remains evidence that a failed virtual reach alone cannot reject the physical action.

## What changes if the finger finds a different spot?

[Separate the first force from the arm pose](../touch.py). Use the same 25 mm commercial-size opening. Grant a round local patch of skin contact, once on the outside as the finger reaches down and once on the inside as it curls back. A tangency must reach the actual tube and avoid the hinge. Exclude positions on the far side of the opening where the opposite tube would contact first. Test 72 starting swivel angles, and sample the contact angle around the tube every quarter degree. There is no imposed turn.

For opening axis **u**, contact location **p** relative to the pivot and unit force **n** normal to the tube, the opening moment per unit pressure force is (**u** × **p**) · **n**. Add friction either in the most favourable tangent direction or along the projected horizontal finger motion. The first is an optimistic bound. The second gives friction its full assumed value during sliding. A purely horizontal normal has no slip along its tangent in this comparison. With the fingertip above the tube centre, the normal component alone always closes or gives zero moment for this circular hinge geometry. The calculation checks that sign analytically.

The table counts starting positions that admit **any positive opening moment** with the sliding direction, out of 72. The last two columns allow the contact to move up to 30° each way around the opening in 5° steps while the finger keeps its direction. All columns allow either side of the rim, 1.5 mm of local flattening against the backing, zero joint drag and no other finger obstructions. The coefficients and flattening are sensitivity assumptions.

| Local radius | Approach | On the approach line, μ = 0.50 | Contact can shift, μ = 0.50 | Contact can shift, μ = 0.80 |
| ---: | --- | ---: | ---: | ---: |
| 7.5 mm | Straight | 53 | 61 | 72 |
| 7.5 mm | ±24° | 53 | 67 | 72 |
| 13.2 mm | Straight | 25 | 25 | 53 |
| 13.2 mm | ±24° | 26 | 26 | 53 |
| 18.7 mm | Straight | 0 | 0 | 31 |
| 18.7 mm | ±24° | 0 | 0 | 38 |

At 13.2 mm radius and μ = 0.50 the straight-line test finds 25 outside starts and **zero inside starts** in the sliding direction. Giving the contact a sideways search and the best possible static traction increases the straight approach to 39. At μ = 0.80 that optimistic limit reaches 72, while horizontal slip gives only 53. Removing the 1.5 mm backing allowance at μ = 0.50 leaves zero straight-line starts for this radius.

This reveals how a single forced approach can miss useful contacts. It gives no licence to select the best friction, contact or finger size for the owner. A tangent point can still be unreachable. The calculation does not enforce the approach path, finger and nail shape, reaction balance, preload, unintended swivel, friction during actual movement or handoff. Even **72 possible starts** cannot demonstrate one continuous pickup.

## A control that distinguishes success and failure

Start with the ring **already upright**. With the original arm restrictions the straight five-position search clears only the middle sample. Removing the cloth and leg still fails to produce a complete path. The artificial lip alone cannot explain this.

[Use the native joint limits](../calibrate.py), spread the neighbours and solve backwards from an inserted middle finger. At the original height, two of seven straight poses clear. At a 24° diagonal, one clears. Without the pocket, two clear. Lowering the phone and pocket together by 55 mm relative to the shoulder clears the first four straight samples. The last three intersect. The 55 mm is a perturbation, never an owner measurement. Reusing the first pose and [advancing in smaller forward steps](../insertion.py) changes the result.

| Successful insertion control | Deliberate 12 mm error |
| --- | --- |
| ![Middle finger through the upright comparison ring](../../../docs/images/harbour/newctl-advance-palm19.webp) | ![Same hand and laterally shifted phone](../../../docs/images/harbour/newctl-shift-palm19.webp) |
| The distal reference goes from 17.77 mm before the ring to 19.76 mm past it. All 20 computed poses and 57 interpolated quarter steps clear. The smallest sampled torso gap is 0.579 mm. | Keep every joint angle. Shift the phone across the hand. All 20 poses fail, starting with the skin crossing the phone. |

The virtual finger can enter a known opening. This is a useful control for insertion only. The new pose does not explain who opened the ring. It cannot certify pickup, sustained contact, balance after leaving the pocket or release. A valid start would have to lead into these poses with continuous contact and actually supply the motion.

## Put the attempted paths back on the fitted case

The earlier rough envelope deliberately omitted detailed bearings. The same joint poses have now been replayed against all five fitted meshes.

| Straight | Steep | Diagonal |
| --- | --- | --- |
| ![The real fitted opening under the sweep](../../../docs/images/harbour/f3-front0.webp) | ![The steep tip at the edge](../../../docs/images/harbour/f4-side0.webp) | ![Hand at 30 degrees of imposed turn](../../../docs/images/harbour/f5-front2.webp) |
| A rigid distal shape intersects by 0.45 mm at the first pose. Visible skin misses by 1.88 mm. | The closest middle capsule is 0.06 mm away. Skin gap 3.62 mm, on the wrong side of the finger. | Skin gap 1.67 mm initially. At 30° the finger intersects the pocket. |

The hand images show failed or limited controls with some obstacles hidden for visibility. The [interactive motion](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#lift) shows the actual case without a simulated successful hand. [Repeat the tests](repeat.md).
