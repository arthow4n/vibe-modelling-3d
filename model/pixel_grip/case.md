# The edge under your little finger

[Pixel case](README.md) · [First shapes](form.md) · [Earlier hinge study](mount.md)

![End and screen views. The two flared tabs at the top are gone in the lower pair.](lower.webp)

All three slots in the upper pair sliced cleanly. They still left two
little hooks where a finger or a pocket could catch. Below, **one
rounded edge** follows the two grilles and dips under the cable. The
print grows from the back into the corner guards, with no TPU inserts
to cut or roofs to bridge over the plugs. More of the phone’s lower
edge is exposed. Protection against a strike between the corners and
resistance to peeling there are the tradeoffs.

The [open and closed ends side by side](https://bullstrap.co/cdn/shop/files/new_CC_16_carousel_pics_8.png?v=1779216297&width=3840)
and [experience of supporting a phone on a little finger](https://forums.macrumors.com/threads/which-case-did-you-get-or-recommend-for-your-new-iphone-15-plus-pro-max.2400406/page-101)
helped choose the cut. For a commercial comparison see the
[Ostand review](https://the-gadgeteer.com/2025/05/21/torras-ostand-o3-air-iphone-case-review-it-runs-rings-around-other-cases/).
The slim, recessed stand looks attractive. The reviewer found the thin
ring dug into fingers in use. Keep the rounded band here despite the
thicker fold.

## Check the cable housing

The [reference phone](../pixel_11_pro_xl/README.md) has estimated
opening locations. At the low end of the USB estimate, a
[12.35 × 6.50 mm housing with R2.6 corners](https://www.usb.org/sites/default/files/USB%20Type-C_Compliance%20Document_Rev_2_1b_June_2021.pdf#page=49)
reaches 4.15 mm above the bed. The initial sill rose to 4.40 mm. A
3.60 mm sill still caught a chunkier plug. Lowering just the middle to
3 mm and ramping it into the back clears both.

| Gauge through the case | Least sampled clearance |
| --- | ---: |
| USB-IF outline | 1.15 mm |
| Larger 14 × 8 mm plug, R1.4 | 0.40 mm |
| Two lower audio openings, 12.7 × 3.6 mm each | 0.62 mm |
| Top microphone, 4.1 × 2.9 mm, R0.85 | 0.67 mm |

[Reproduce](openings.py) with `./execute.py --isolated model/pixel_grip/openings.py`.
Try the plug at nominal, then 0.60 mm toward the back and 0.90 mm to
either side. The sound openings include estimated size and location
errors together. These straight passages cannot establish audio quality,
plug insertion depth or actual port location.

## Turn the rim, keep the loop independent

This intermediate rim became [a stationary cover and a separate control](guard.md).

![Rear view with the closed padlock under the notch. On the right the notch has moved to the open padlock.](turn.webp)

[The earlier full-width dial on the phone](body.webp)

The [new dial](joint.py) reaches down around the rim of the rigid
socket. That shields the open side gap and puts support under a press
at any angle. The rim lands at 1 mm of travel. The lugs need 0.60 mm
to get past the stops. The [case](jacket.py) has a 4 mm back, 0.60 mm
thicker than V10. A thin disc sits in a recess between the joint and
the phone. This version measured 52.6 mm across. The [balanced rim](guard.md)
now measures 53.3 mm, 7.9 mm smaller than the V10 cover. It still costs pocket space.

A light fold can leave the ring standing proud. With the pin centred,
the stop now meets at 81° from upright and the grip projects 13.1 mm.
Moving the pin 0.327 mm in its clearance toward the bearing roofs
permits 87.6° and 10.1 mm. Moving it in the opposite direction limits
the fold to 74.4° and 16.6 mm. Pressure near the end of the band levers
the axle toward the roofs. Inspect how far it actually settles and how
freely it flops.

**The first stop check missed a collision.** Tilt the keyed middle ring
1.31° and the swivel 3.21° while the rim stays level. A lower stop
allowed just over 90.86° of fold, forcing 0.70 mm³ of band through the
old dial. With the new profile the same fault produces 1.31 mm³
of overlap. Raising the two ledges by 0.184 mm leaves **1.36 mm**
to the new dial at the stop in that direction. This is roughly one
print layer. [Check both folds](stop.py) with
`./execute.py --isolated model/pixel_grip/stop.py`. This example tests
one combination of play. A flexible or worn hinge can behave differently.

The covered keys retain the 0.76 mm diaphragms and separate rocker
contacts from the working button trial. The camera rim has 0.85 mm
nominal clearance around the island, down from 1.35 mm in V4S.
Check the [view past the rim and grip](camera.md), the real island
and the keys, including the fit when the case is
gripped. The grip still needs checks for deliberate turning, drift,
assembly and removal. No drop, dust, charging or print claim.
