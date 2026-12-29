# Will a pinch release both M1 catches?

The [first comparison](README.md) left no clean comparison with an observed
print for B1. Add one pair of joint samples with a different input. Keep the
[operating tests](protocol.md) and [round gauge](bindings.md) unchanged.
This addition follows the first comparison. Selection used the presence of
print records and available CAD. The second design and its instructions
show that the catches moved. That can suggest a concern about the earlier
sample. The reported outcomes are withheld until both predictions are saved.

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
