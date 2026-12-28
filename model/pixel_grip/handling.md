# Pixel grip hand study before the release dial had a guard

<a id="the-other-hand-has-a-job"></a>

[Pixel case](README.md) · [The first mount](mount.md) · [The revised stop and rim](case.md)

**Earlier hand study · [See the new fixed cover](guard.md).** In the model, one finger could reach a single notch more easily than
two fingers could reach opposed pads. This left much of the release dial exposed.
In this reading grip, the index finger is just 0.23 mm from the dial, near
its outer edge. It could press and turn the control while the middle finger
turns the loop. Independent bearings alone cannot prevent that.

![The same right hand from the back and screen side. The middle finger passes through the loop.](read.webp)

## Scoop the loop up

![Slide the tip toward the hinge and follow the rounded end up.](scoop.webp)

When packed down hard, the end still projects 4 mm beyond the rim.
An index tip approaching along the back can get under the round on that
edge and start it up. A broad pad can push **down** instead. With the
loop folded 87.59° and the base fully pressed, a 10 mm radius sliding
0.35 mm above the back first meets a face pointing the wrong way. The
normal force alone gives a closing moment of 6.27 N mm per newton.
If lifting takes 5 N mm per newton of push, that pad needs a friction
coefficient of 0.32. The 7 mm radius needs 0.13. Try a short nail and
a light touch. An opening that needs a long nail would be a poor result.

## Take the grip off

Lay the phone screen down across the left hand. Press the notch in,
sweep right to the open padlock and let go. Hook the loop and lift
straight away. To refit, lower the aligned grip onto the socket and
sweep back to the closed padlock. Pull gently to seat the lugs.

![Start and end of the turn, lift by the loop, sweep back to lock.](exchange.webp)

![From the screen side. The first hand cradles a corner. The revised hand straddles both edges.](brace.webp)

On the left, **the hand fits but the phone tips** in the calculation.
Most nearby contacts are on one side of the press. On the right, move
the base of the thumb across to one edge and let the fingers cradle
the other. This arrangement can balance the turn in both directions.

The [contact calculation](loads.py) includes the moment of the push.
Try a horizontal phone with 2.8 N total weight, 2 N down and 1.04 N
tangentially at 22.3 mm radius. Test nine angles each way. Allow local
gaps of 0.35, 0.55 or 0.75 mm to close, with friction of 0.25 or 0.40.
The [first grip](loads.mjs) balances none of those 108 cases. The new
one balances all 108. At 0.55 mm and 0.25, it also balances a doubled
push or a weight centre shifted 8 mm either way along the phone.
These assume available contacts and static friction. Tissue stiffness,
pressure distribution and muscle effort could change the result.

## The hidden edge

![A slice near the inner wall of the notch. In A the orange nail model cuts the rim even though the hand surface clears.](nail.svg)

At the end of a reach across the phone, the hand surface cleared.
The separate MyoArm nail ellipsoid caught the inner wall. Follow the
turn with the wrist instead, keeping the other fingers up. The section
is 1.34 mm off the notch centreline at the end of travel. These are
two different approximations of the hand. At pickup, the sphere around
that ellipsoid cut 4.34 mm into the folded band. The actual ellipsoid
cleared it by **at least 0.5 mm** on the illustrated mesh.

[188 combinations](hands.mjs) cover approach, pickup, the two sweeps,
insertion of the finger, lifting the grip and a screen reach. The
[poses](../../docs/objects/pixel-use.mjs) use full skin, wrists, forearms
and separate native contact shapes. The closest cross-hand bound is
9.0 mm. Some margins to the product are hundredths of a millimetre.
Treat those as near touch. The poses prescribe the motion in stages.
Hand changes between stages, shoulder range, different hands and
successful operation remain open.

## Can one finger actually turn it?

![Turn from the side. In the reading grip a neighbouring finger can lie on the control.](reach.webp)

At full press the rounded wall stands just 1.8 mm high. A ball of
radius 7.5 mm running 0.6 mm above the back meets that wall with a
tangential force of 0.62 per unit downward force. At radius 9.5 mm
the ratio falls to 0.54. Both reach the wall in the sampled turns.

| Assumed sliding friction inside | Required ratio | With added drag |
| --- | ---: | ---: |
| 0.18 | 0.21 | 0.29 |
| 0.35 | 0.43 | 0.52 |
| 0.50 | 0.63 | 0.73 |

[Balance](purchase.py) a sliding circular rim at radius 25.42 mm and
a single guide at 16 mm. Added drag is 1.5 N mm per newton pressed.
At 0.35, varying the guide and bearing radius gives 0.40–0.49 before
extra drag. **The broad pad runs out of drive at high drag.** Skin
friction may help. Pressing harder increases resistance too. Inspect
the actual printed contact, especially for rocking, residue and snags.
[Finger friction varies with wetness and load](https://www.sciencedirect.com/science/article/pii/S0165027009000764).
These coefficients are scenarios. No measured friction, successful
lift, retention strength or print result is available.

At [f4badcb](https://github.com/arthow4n/vibe-modelling-3d/tree/f4badcb1a2501f9e3c43266c4108e6558f7766a3/model/pixel_grip)
these checks use the original disc illustrated above. On the current
branch they use the [fixed cover and recessed rim](guard.md) and include the mirrored reading pose.
Run from the root, regenerating the installed surfaces only after a change.

```sh
./execute.py --isolated model/pixel_grip/review.py
node model/pixel_grip/hands.mjs
./execute.py --isolated model/pixel_grip/loads.py
./execute.py --isolated model/pixel_grip/purchase.py
```
