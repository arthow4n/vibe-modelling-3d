# Will a pinch release both M1 catches?

**The ideal pinch releases both pairs. The round gauge releases neither.**
The [print records](#comparison-with-the-prints) describe failures of
retention. They do not establish a pinch failure on either sample.

The [first comparison](README.md) lacked a reported print for B1. These
two joint samples apply the same [operating tests](protocol.md) and
[round gauge](bindings.md) to a different input. Selection used the
presence of print records and available CAD. The second design and its
instructions show that the catches moved, a clue about the earlier sample.

Use the two `m1_joint_test.step` plates and their respective `m1_design.py`
files. Both samples have a 12 mm guide. Check an empty joint in a straight
pull, without leverage, whole-case contents or impact.

| Sample | Where to press | Input |
| --- | --- | --- |
| [733b92f](https://github.com/arthow4n/vibe-modelling-3d/blob/733b92f88c896f90b3b43bb30fd24d60e351c1e1/model/dental_travel_case/notes/m1.md#L25-L43) | Opposing broad faces, x = −29.5, z = 168 mm | Hold both inward to seat. Release to engage both shoulders. |
| [001b739](https://github.com/arthow4n/vibe-modelling-3d/blob/001b739103ad6678e29acc53c1e6e0cb845441fe/model/dental_travel_case/notes/m1.md#L222-L228) | Opposing end pads, y = 0, z = 166 mm | Same operation. Squeeze both again to lift off. |

## What decides the result

1. Start fully apart. Approach each exposed contact normally with a 6.5 mm
   radius gauge. Measure the first fixed obstruction and the moving surface
   throughout the pinch. If a rim stops the gauge, test **whether the hook
   still holds at that limit**. Failure to reach the specified full stroke
   alone need not prevent removal.
2. Separately test the nominal squeeze with an ideal point input. Hold both
   contacts in while seating, relax both, pull to first contact, unload,
   press again, lift completely clear and relax. Repeat without a reset.
   The stop must bear, each relaxed hook must obstruct before the sleeve
   clears and both squeezed hooks must clear. Keep the same samples and
   positions for the gauge and point comparisons.
3. Omit one press at a time. The remaining relaxed catch must still prevent
   straight removal. A run that lets the cap through on one press fails
   this check even if a two-handed cycle succeeds.

Use the original fixed-root leaf shape under a point load at the designated
press position. For a press displacement u at distance a from the end of
the fixed root and a free span L, the overhang gives tip movement
u(3L−a)/(2a). Use this relation to bind the design stroke to a press.
On release the bending energy decreases towards zero displacement. Check
that the return path is free. Estimate the ideal reaction 3EIu/a³ using
the historical 800–2200 N/mm² assumptions. No reaction threshold, friction,
yield, permanent set or measured effort is available. The gauge only tests
the specified contact and pressure direction. A soft fingertip or different
aim may give another result.

## Predictions before opening the two print records

The criteria were saved in `50c2e24`. While the new code was running,
the archived second verification report exposed an earlier retention
failure. The broad-face result is a regression comparison. The end-pad
sample's own physical outcome is still held out.

| Sample | Ideal press per side | Press available at rim | Lift to hook at rim | Ideal force at full stroke |
| --- | --- | --- | --- | --- |
| Broad faces | 0.955 mm | 0.108 mm | 0.40 mm | 1.34–3.69 N per leaf |
| End pads | 1.305 mm | 0.703 mm | 0.15 mm | 1.23–3.38 N per leaf |

Both point-driven sequences complete twice. Both relaxed hooks catch on
each tug. Either unpressed hook stops withdrawal on its own. This predicts
no straight retention difference beyond the amount of play. A positive
stop says little about how hard the joint is to pull apart.

Both rigid gauges reach the leaf, then meet the port rim during the first
pinch. At that maximum input both hooks would still block removal from a
seated cap. The extra 0.02 mm tug at the rim limit intersects each broad
hook by 0.098 mm³ and each end hook by 0.048 mm³. Neither path clears.
This is a warning about the specified pinch, with no prediction of soft
finger performance or retention under load.

## Comparison with the prints

- The [earlier ring](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/notes/m1.md#L75-L87)
  lost engagement intermittently and held poorly at the far end. The
  733b92f match is contextual. Both digital checks find a straight stop.
  Neither diagnoses intermittent retention. A blocked pinch does not
  explain why an **unpressed** joint separates.
- The [later record](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/notes/m1.md#L309-L314)
  says small samples seemed to hold. The specific revision is unknown.
  This is weak evidence for the ring comparison. It gives no direct
  evidence for the rigid gauge prediction.
- The [full slim box](https://github.com/arthow4n/vibe-modelling-3d/blob/15911be5d0fafdb8ffaf6c7229354c0b2f25d09d/model/dental_travel_case/notes/m1.md#L26-L46)
  could open under a pull without either press. That separate failure
  rules out treating the ring as evidence of full-box retention. The
  historical plan covered both pieces. This experiment bound only the
  rings, with no long-wall flex, off-axis leverage or calibrated loads.

The point model assumes a fixed contact station, symmetric bending and
an unloaded return. The round gauge can move its actual touch point as
the surface tips. The beam law still uses the nominal press station.
Results are conditional on that approximation. On release the two springs
return to the same neutral shape, so the cycle boundary itself cannot
distinguish a reset here. The other five fixtures retain measurable play.

## Reproduce

Run the [joint check](squeeze.py) in a clone with both revisions available.
It reads the pinned objects locally with `git show`, checks each source
and plate digest, and compares the rebuilt relaxed body to the STEP in
both directions. The original upper ring is used throughout.

```sh
./execute.py --threads 1 examples/closure_trial/squeeze.py
```

In the two JSON lines, event positions give cap lift and local press in
mm. The seven gauge margins are remaining travel **along the press axis**
from the moving contact to the first fixed rim, at equal steps from rest
through full press. The first zero locates the limiting position.
The cap path uses a mesh approach followed by solid checks near contact
and along the guide. Both archived `--variant slim-m1` runs reproduced
their [first](https://github.com/arthow4n/vibe-modelling-3d/blob/733b92f88c896f90b3b43bb30fd24d60e351c1e1/model/dental_travel_case/notes/m1_verification.json)
and [second](https://github.com/arthow4n/vibe-modelling-3d/blob/001b739103ad6678e29acc53c1e6e0cb845441fe/model/dental_travel_case/notes/m1_verification.json)
receipts byte for byte. The temporary launchers required escaping a percent
sign in their help text for Python 3.14.11. Both passed retention, release,
admission and beam screens for their own CAD with physical questions open.
