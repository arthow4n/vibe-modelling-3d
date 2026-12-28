# How the two-thumb sunglasses case stays shut

<a id="what-keeps-it-shut"></a>

[Hold the case](handling.md) · [See the shell](alternate.md) · [CAD](shell.py)

**Spread the two lips to open. Squeeze the broad panels to close.**
Two springs inside the lower lip give way as the lid rises. Pressing the
front as if it were a button is unnecessary. The pocket keeps the working
edges away from a hand or the lining of a bag.

![A section through the front. Lift the pale lid. The dark springs bend apart, then return.](catch.svg)

This is the CAD section with an illustrated bend. Allow about **1.22 mm**
outwards on each side. The earlier, longer tongue almost hit the outside
wall on the way in, with 0.03 mm to spare on its arc. The shorter and
narrower end now clears by **0.615 mm** before pivot play. A gentler
slope on the bottom helps it press home.

## Can it stay shut in a bag?

[What if someone grabs just the lid?](fronts.md#can-the-opposing-lips-come-apart)

The [printed E](../sunglasses_case/notes/printing_and_design.md) has a
shoulder that the loop must pass. Keep using E. This new catch can
open under a hard pull. Its attractions are the everyday opening motion,
a smaller envelope and no loose piece to install. It has to earn the trade.

[Calculate the peaks](catch.py) with
`./execute.py --isolated model/sunglasses_shell/catch.py`.
These are scenarios at the catch, **not measured forces**. See
[what the two grips can supply](handling.md). The middle case informed
the 3.38 mm spring width. Lengthening the springs and giving the
rounded ends more engagement increased the [work to open](fronts.md).

| Assumed PETG · friction · change in engagement | Pull open | Press shut |
| --- | ---: | ---: |
| 900 MPa · 0.15 · 0.15 mm less | 3.9 N | 3.6 N |
| 1500 MPa · 0.15 · nominal | 8.1 N | 6.9 N |
| 1500 MPa · 0.30 · nominal | **10.3 N** | **9.9 N** |
| 1500 MPa · 0.45 · nominal | 13.2 N | 13.7 N |
| 2100 MPa · 0.45 · 0.15 mm more | 22.2 N | 21.7 N |

Shifting the key sideways relieves one spring and loads the other.
In a symmetric calculation this hardly changes the peak sum but **increases
the strain**. At the middle setting the highest nominal root strain on
closing goes from 1.29% to 1.51% with a 0.20 mm shift. The last row
with that shift gives 1.68%. Check for whitening, permanent spread and
loosening over cycles. The springs bend across layer bonds.

## Why the old snap is a useful warning

The owner found the [first ramp catch](https://github.com/arthow4n/vibe-modelling-3d/blob/c2fe963/model/sunglasses_case/sunglasses_case.py)
weak. This is a retrospective check. Treat its 20 × 1.6 mm leaf as a
13.2 mm cantilever fixed at its root, take the full 1 mm bite and the
middle material assumptions, and the estimated pull is **25 N**.
That would have been misleading.

Let **both walls bend**. In the half model the end of the leaf moved
0.376 mm for 1 N outwards. A patch of lid wall behind it moved 0.173 mm
and the opposing keeper contributes another 0.121 mm per N. Including
the coupled upward load gives about **6.4 N**. Let the moving half use up
0.6 mm of hinge play in that same direction and this falls to **2.5 N**.
This is one plausible explanation. There was no instrumented test. E's
loop has a different release path and these ramp equations do not apply.

## Limits of this comparison

- Model the two rounded noses and their tangents in the front plane.
  At each separation solve for the sideways load that clears the profile.
  Include the vertical component from slope and sliding friction. Ignore
  twist, changing pressure patches, layer steps and the small rotation
  during the initial lift. An off-centre key uses a common separation.
- Local flexibility comes from static CalculiX C3D10 solves. Symmetry at
  the case centre, clamp halfway through the depth, equal shares of 1 N
  among nodes near each crest. About 60–63k nodes per new quarter and
  76–81k per old quarter. Straight midsides for both.
  At 1500 MPa and Poisson ratio 0.36, one new tip moves out 0.196 mm/N
  under lateral force and 0.039 mm/N under lift. The key contributes
  less than 0.001 mm/N sideways. [Material basis](../dental_cup/lap.md#reproduce-the-comparison).
- These figures screen a design choice. Local stress at a fillet, rough
  or stuck layers, permanent set, asymmetric release, a drop or a hot bag
  can change the outcome substantially. There is no rated holding load.
