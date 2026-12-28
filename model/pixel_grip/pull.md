# Tip the grip before trusting the stop

[Pixel case](README.md) · [Off-phone test](print.md) · [The rotary control](guard.md)

**Keep the shorter lugs and fill the layer under the insert.** The
old [PETG pair](../pixel_11_pro_xl_case/notes/bayonet.md) felt strong.
The new lugs have about half the total flat area, yet a similar bending
estimate under a modest sideways pull. Wider lugs [caught during removal](guard.md#make-room-to-unlock).
A hard tug near the crown is a much worse case. Keep the phone supported.

## What if just one side goes down?

Pulling straight out puts the square lug behind its step. A sideways
force on the raised band can tip it **past** that step. The other side
still has to go down a ramp against the pull before the dial can turn
far enough to come out.

![Two sections along the direction of travel. At a fixed tilt the near lug fits under the square step and the opposite one runs into the sloped wall.](tip.svg)

The middle column clears the STEP socket by 0.006 mm. At 7° the
opposite lug interferes by 0.028 mm³. At 9° two lugs interfere by
0.50 mm³ in total. Straight removal needs about 35° when centred.
These are **imposed positions**, showing how little room the stop can
have. No release torque follows from this picture. The sections are
20.8 mm from centre at azimuths 266.6° and 86.6°. Tip by 1.17°,
lower the centre 0.46 mm and keep the key still as the dial turns.

Try pulling diagonally off the phone, toward and away from the closed
padlock. Swivel under load. A little movement through the key clearance
is possible. **Reject a grip that walks toward open** with repeated
pulls, or that lets a brush of the lower edge drive it open. Also try
[turning it unloaded](guard.md#try-turning-the-phone).

## Would wider lugs be worth the snag?

[Local calculation](lug.py) on the delivered STEP faces, including
the V9 pair in PETG. At each joint apply 2 N with the tip raised
0.022 mm per mm relative to the ledge. Then try 8 N at the same slope.
The table reports load-weighted closure and nominal bending stress at
the lug root.

| Opposing PETG faces | Closure at 2 N | Bending at 2 N | Bending at 8 N |
| --- | ---: | ---: | ---: |
| V9, one sector | 0.112 mm | 6.54 MPa | 13.84 MPa |
| New, range over four | 0.084–0.089 mm | 6.14–6.19 MPa | 15.12–16.27 MPa |

Near the tip, the longer V9 lug sees a larger bending moment. As contact moves
inward, its wider root helps. The comparison says little about peak
stress in a corner. V9 was tried by hand without a measured load.

## How much goes through one lug?

[Balance the dial](pull.py) against those four pairs and the outer
runner. Let each patch carry compression or lift off. Take a load
along the hinge and out of the case, from 0° straight out to 90°
sideways. Try 24 swivel positions. The columns give separate maxima.
Use 2.8 N for roughly the weight of the phone in its case. The 10 N
tug is a sensitivity test.

| Load and height above back | Angle | On one lug | Nominal bending | Inward travel at square edge |
| --- | ---: | ---: | ---: | ---: |
| 2.8 N at 22.25 mm | 0° | 1.11 N | 1.53 MPa | None |
| 2.8 N at 22.25 mm | 45° | 2.10 N | 6.52 MPa | **0.71 mm** |
| 10 N at 22.25 mm | 45° | 7.80 N | 16.25 MPa | 0.71 mm |
| 10 N at 36 mm | 45° | 10.16 N | 20.31 MPa | 0.74 mm |

The entire square edge can move inward by more than the 0.60 mm step. Changing
seating by 0.10 mm on alternate lugs, varying the runner stiffness
and trying 900 or 2100 MPa gives **0.70 to 0.81 mm** at 2.8 N and
45°. The hard high tug reaches 22.4 MPa. Check the roots, the eyes
and both bearing rings for cracks, whitening and a permanent tilt.
[Printed PETG](https://ultimaker.com/materials/petg/) from a different
machine broke at 38.5 MPa in XY and 19 MPa in Z on average. These
are context for material variation, not allowable stresses.

## What holds the socket in the soft case?

The flange sits inside the case, backed by the phone. The broad overlap
falls to 3.60 mm at the three flats, or 3.30 mm with full side play.
A flat, straight passage through the 54.6 mm opening would require
spreading it to at least 61.8 mm. Peeling one edge at a time can
defeat that comparison. Watch the flat below the camera line in
particular.

The **fourth TPU layer** was mostly air under the insert in the
[first slice](https://github.com/arthow4n/vibe-modelling-3d/blob/9ee9e85fd35d32756fa77c220266715027216d4c/model/pixel_grip/profiles/tpu.json). On the
unchanged shell STL, going from three to four bottom layers took its
mean covered width from 0.97 to 2.92 mm out of 2.95. This costs 1.53 g
and about 11 minutes. The small test seat goes from 0.90 to 2.93 mm.
Use the same settings for both.

[Measure the sliced paths](paths.py) along 180 rays over radii 27.55
to 30.50 mm. The largest single uncovered interval on layers 4–11 is
0.44 mm in the shell, 0.29 in the test. Dividing the filled section by
2.95 mm gives a median thickness of 1.79 mm. Both still have their
thinnest section at the recessed line, about 1.39 mm. Width commands
cannot establish bonding or TPU resistance to peeling. Repeat the
[test](print.md#lock-and-unlock) on the assembled case.

<details>
<summary>Reproduce the two calculations</summary>

Use the repository [CalculiX setup](../../physical_analysis/README.md)
and the [retained Q2C slices](paths.md#reproduce-from-the-root).

```sh
./execute.py --isolated model/pixel_grip/pull.py --fine
./execute.py --isolated model/pixel_grip/paths.py .execution/seat_trial.json .execution/pixel_case.json
```

- Clamp the cropped sectors at radius 14 on the dial and 27.3 on
  the receiver. Use C3D10 tetrahedra, 1500 MPa and Poisson ratio
  0.37. The nominal 0.72 mm mesh has opposing patch centres within
  0.27 mm. Dropping `--fine` uses 0.95 mm. The 45° high tug then
  gives 20.27 MPa in the middle setting.
- Split contact into three radial strips and bisect each. Load the
  actual triangles by area. Minimise complementary energy using
  the paired compliance at the mean positions. Support the runner
  at 24 points, each 0.006 mm/N with 1 mm slack in the middle case.
  Take moments about a horizontal guide at −1.05 mm. Use the
  radial arm beyond the root and a full rectangular section for
  nominal bending. Omit local stress concentration and twist.
- The calculation assumes the load reaches the dial. It leaves out
  friction, yaw torque, hinge and central race compliance, lateral
  movement, whole-case flex, layer structure, fatigue and impacts.
  Test the **whole grip**. No rated load or drop protection is implied.

</details>
