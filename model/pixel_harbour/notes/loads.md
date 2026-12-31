# Can the end of the phone start the lift?

[Compare the proposed motions](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-harbour.html#bench) · [Limits of the hand control](control.md) · [Earlier mechanism comparisons](second-search.md)

Moving the first contact outside the case changes the sign of the opening moment. It also exposes a harder constraint. The feature has to stay reachable when the ring swivels away. A working design would need that first touch, the continuous transition into the opening, support after withdrawal, a free fold and swivel, retained strength, the complete flat accessory surface, device access and a practical two-material assembly. The tests below deliberately give each idea favourable space before spending any of it on a printed joint.

## Use the end of the case

[SYANTO's lower-edge strap](https://www.mdn.co.jp/product/goodsLab/4856) and [the tether anchor inside a case](https://phoneloops.com/blogs/posts/how-to-attach-a-phone-strap-to-any-case-with-a-lanyard-patch) move the point of purchase to a boundary. [A commercial strap ring](https://item.rakuten.co.jp/splash-wall/sw-silicon-ring/) is explicitly intended for pocket retrieval. The opening can hang free. A fixed USB loop can also interfere with the cable or the little finger. A loose tether, extra strap material or a parked angle would change the problem.

There are **two opposite approaches** at an end. In the first one, curl inside the opening and pull back towards USB. A 9 mm round finger, a 1.8 mm lip radius, lip centre height 4.2 mm and an outward tilt of the force of 20° need **20.93 mm beyond the end** to miss even the bare corner. Moving the pull sideways to a finger at X = 35 mm would impose a 105 N mm yaw moment at a 3 N pull. No balancing couple is available from that single contact.

In the second, push from *outside* towards the camera, under the near rim. With the phone ending at Y = −83.5 mm, the rim centre at −87.5 mm and the hinge at −55.9 mm, the outer edge projects just **5.8 mm**. Leave a bare end without a protective wall to favour the idea. A force directed 28° out from the back can reach underneath in the simplified round-tip section. This changes how the ring could start before the finger enters it.

![Side of the short overhang with the hand coming from USB](../../../docs/images/harbour/outer-out0-0-side0.webp)

[The full-hand test](../edge.py) uses the wider native ranges and the lower shoulder-relative phone placement that cleared the upright control. At a 24° diagonal all ten forced angles clear the scene. The nearest skin normals give positive opening arms, **7.33 to 30.93 mm** at the endpoints. The visible finger still misses by **3.13 to 2.37 mm** at those endpoints. The straight approach loses clearance after the first pose. The −24° approach never clears. No force can be credited across the gaps. A finger pushing the *outside* would still have to enter the opening, curl back and take the pull. A rigid 18 mm cylinder needs at least 40° above the plane of a 28 mm opening to pass. This cylinder comparison ignores the joint and adjacent fingers.

The independent reason to stop is geometric. At swivel angle θ the greatest extension beyond the phone is

    15.8 (1 + cos θ) + 1.8 − 27.6 mm

Only **21 of 72** positions at 5° spacing expose any lip at all. At ±50.73° it disappears. The formula grants access to the entire outside of the circle. The quarter-turn and reversed tests also fail to give a usable continuous path. Even a perfect contact model cannot supply this edge at the other angles. Drop this layout. A larger permanent projection would need a new test for pocket snagging, cable access and overall profile.

## Take the load before opening

[FlyGrip's pocket sequence](https://shop.flygrip.com/pages/flygrip-benefits) makes this worth testing. [A luggage grip and bezel](https://patents.google.com/patent/US6450308B1/en) separate the guiding surfaces from the pull. Consider a closed, round eye that moves towards USB and rises as the hand withdraws. The clear lane is 42 mm wide with no real guide, swivel, catch or spring in the way. [Travel](../withdraw.py) is 18 mm. At fraction t the eye rises 18 × (0.07t + 0.29t²) mm.

The 24° diagonal had seven scene-clear poses with the visible pad within 0.15–0.17 mm. Use the measured normal direction as if the small gap closed. Project onto the instantaneous guide tangent, then subtract 0.30 times the transverse component. The resulting drive per unit normal is **−0.03, −0.06, −0.10, −0.12, −0.11, −0.06, +0.04**. The first six positions can stick under that assumed friction. Bearing moments would add another demand. The other approaches lost scene clearance. A low-friction guide or extra tangential skin traction cannot be taken for granted.

Now grant a stop at the very first position, so the closed eye carries the weight with no sliding. The normal components towards USB and inward are about 0.33 and 0.94. For a 3 N comparison pull this needs **9.06 N on the pad and 8.55 N of backing**. The thigh might react part of it early. The force and moment must be supplied by the same hand once clear. There is no demonstrated grip to do that, and the finger is still outside. The 3 N is a sensitivity load, not a measured phone weight or drag.

## Move a plate before reaching the opening

[A cam-rise hinge](https://www.mymortuarycooler.com/products/kason-1245-reversible-cam-rise-hinge-1-14-offset-reversible-6710215) converts rotation into axial travel. [The chair return, Figs. 1, 7 and 8](https://patentimages.storage.googleapis.com/1a/1d/f0/55fcae7719b829/US3837611.pdf#page=2) uses shaped contact faces to prefer a home direction. Instead of asking the pad to find the underside of an edge, [put the treadle first](../threshold.py). The finger lands at Y = −58 mm, depresses a plate 3.8 mm and advances along it through an arch at Y = −39 mm. An ideal 3 g arch with a 16 mm arm would need just 0.188 N to lift against its maximum gravitational moment at a constant 87° per 3.8 mm ratio. This omits the linkage, friction and lifting a real finger.

At zero swivel the plate clears the folded crown. At **180° the same two rigid parts occupy 130 mm³ of common space**. This follows directly from 25 × 4 × 1.3 mm of overlap, even ignoring the arms. The tested hand did not maintain contact either. A return cam would have to reset the orientation by itself. With 3.8 mm available stroke a cosine cam at radius 4 mm has an assumed friction dead band of 39.17° either side of reversal for μ = 0.30. At radius 8 mm even the steepest point is insufficient. A real case also sees different directions of gravity. Do not prescribe a parking angle.

## Give the support surface its own test

The [earlier support research](second-search.md#preserve-a-complete-supporting-face) suggests independent resilient patches. [Test a complete bed of them](../compliance.py) at 6 mm pitch with a camera opening and a 25 mm radius grip opening. Moving its centre from 48 to 52 mm towards USB changes the worst nominal spare margin from zero to 6 mm. Now give each patch a linear PETG cantilever. Stiffness is Ebt³/(4L³), with E = 1,700 N/mm². Coupling, creep, hard stops, interference and the difficulty of fitting long beams on that pitch are ignored. Solve normal force and both moments, allowing only compression. Reject a rank-deficient or unbalanced equilibrium.

Each cell below counts failed equilibria out of 3,620 attempts for that force. The number in parentheses is additional unresolved cases. Each run uses 180 family placements and a Ø40 disc at Y = −20 mm, flat and three ridge profiles, centre and four shifted loads. A failure exceeds 0.5° tilt or 0.65 mm height difference. These are screening assumptions.

| Stiffness, N/mm | 0.25 N | 1 N | 3 N |
| ---: | ---: | ---: | ---: |
| 0.1063 | 38 | 279 | 1,194 |
| 0.2519 | 27 | 64 | 357 |
| 2.0148 | 49 (32) | 16 (1) | 29 |
| 10.2 | 49 (51) | 49 (32) | 24 (27) |

The centred bank alone hides the problem. At 2.0148 N/mm and 1 N, its worst tilt is 0.356°. The shifted small disc reaches 0.575°. Softer supports need more travel on that small footprint. Stiffer ones can leave too few points under load. Keep the 143 unresolved cases separate from the 2,175 failures in 43,440 attempts. None of these arrays earns a case.

Two more ways to avoid a high spot fail for different reasons.

- [Bal-tec's three-point examples](https://old.precisionballs.com/Kinematic_Stability.php) show the importance of off-centre loads. Three identical fixed point supports shared by every Ø40 mm placement have to lie within 14.365 mm of the centre to stay under the disc at all four ±5 mm corners. At least one angular gap is 120° or more. In that direction their span is at most 7.182 mm from centre. The load requires at least 5 + 4 mm even before the 2 mm spare margin. This bound applies to the same three points, not to an arbitrary number of contact patches.
- [Solidteknics' cold pan shape](https://solidteknics.com/pages/concave) and [Lotus Rock's straightedge and dial measurement](https://lotusrock.com/lotus-rock-qc-8-concavity-of-pan-bottom-test/) suggest deliberately relieving the centre. Grant a completely filled back. [Test a parabolic relief](../relief.py) with radii 12, 18, 24, 36 and 50 mm and depths 0.05, 0.10, 0.20 and 0.40 mm. The small depths are ideal mathematical surfaces. They are below the 0.20 mm print layer. For nine Ø40 placements and four height profiles the upper supporting facets over the full load disc exceed the tilt limit in **270 of 720** tests on a 1 mm grid. All twenty shapes fail at least eleven times. Relief that helps a centred load can tilt an off-centre one.

## Would linked supports eliminate the high spot?

[JP Astrocraft's 27-point mirror cell](https://jpastrocraft.com/cells.htm) has nine [three-pad triangles](https://jpastrocraft.com/cells_files/32incell1.jpg) behind one large mirror. The [separated frames](https://jpastrocraft.com/cells_files/cell_apart_web.jpg) show the points and supports. [Lockwood's workshop photographs and trials](https://www.loptics.com/intheshop/shop54.html) show why pad shape and friction matter. The mirror always covers its supports. A small charger can land on part of a triangle.

[Try an ideal array](../flotation.py). A free pivot at the centroid carries no bending moment. The three pad loads must be equal, so the effective contact height at the centroid is the mean of the three pad heights for small rotations. If even one pad is outside the accessory, the remaining two cannot balance a load through the centroid. A physical stop would change the calculation and could itself become a high spot.

Give the pivots an exact plane and fill even the grip and camera openings. Tile a 76 × 162 mm area with equilateral triangles in two positions, one displaced halfway along each lattice vector. Each Ø2 mm pad centre lies 1.4 mm inside each adjoining side. Keep the whole pad and 0.5 mm spare under the accessory. For each of 198 placements, check support under the entire load disc with the same 2 mm spare margin. Where that works, test three directions of a 0.20 mm ridge. Each pair of counts below gives the two different array positions.

| Triangle side | Triangles in the back | Placements losing margin out of 198 | Remaining ridge tests exceeding 0.5° or 0.65 mm |
| ---: | ---: | ---: | ---: |
| 9 mm | 300 / 266 | 0 / 0 | 47 of 594 / 58 of 594 |
| 12 mm | 154 / 150 | 0 / 0 | 27 of 594 / 66 of 594 |
| 16 mm | 70 / 88 | 17 / 16 | 5 of 543 / 12 of 546 |
| 20 mm | 40 / 54 | 21 / 21 | 30 of 531 / 6 of 531 |
| 24 mm | 30 / 28 | 44 / 33 | 11 of 462 / 15 of 495 |

Small rockers follow the slope. Large ones lose the third contact near a boundary. At 20 mm and the first offset-disc failure, just two complete triangles remain. In addition, even 28 loose swivelling parts would be a heavy assembly burden. Drop this equaliser. A printed flexure would add stiffness and a new tilt limit.

These results apply to the stated layouts and loads. They do not prove that every printable support or ring must fail. [Repeat the comparisons](repeat.md) · [What actually happened in the full-size study](checks.md)
