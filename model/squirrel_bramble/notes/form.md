# A squirrel turning towards a sound

The reference pose is the low stance in [M0tty’s St James’s Park photograph](https://commons.wikimedia.org/wiki/File:Sciurus_carolinensis_in_St_James%27s_Park_06.jpg).
Follow the line from chin to wrist, the dark space behind the elbow
and the folded hind leg. The weight sits low. The nose projects past
the front toes. [Pierre-Selim Huard’s running squirrel](https://commons.wikimedia.org/wiki/File:Sciurus_carolinensis_-_2012-07-13.jpg)
shows where the brush leaves the rounded hips.

[Charles J. Sharp’s close view](https://commons.wikimedia.org/wiki/File:Grey_squirrel_%28Sciurus_carolinensis%29_02.jpg)
helped place the upper lid, paired muzzle pads and nostrils.
[This turned head](https://commons.wikimedia.org/wiki/File:Red_squirrel_%2852706240304%29.jpg)
and [these ears](https://commons.wikimedia.org/wiki/File:Red_squirrel_%2852778270437%29.jpg)
by hedera.baltica suggested unequal ear angles.
[Dein Freund der Baum’s front view](https://commons.wikimedia.org/wiki/File:Sciurus_vulgaris_%28DFdB%29.jpg)
shows the spread of the fingers. Bramble borrows gestures from grey
and red squirrels. The crescent in each eye casts a shadow in one
colour. These are sculpting choices. The photos are linked for study
and supply no dimensions.

## From the cage to a solid

Edit the [control points](../sculpt.py) in millimetres. An opening
in the cheek leads into the lid and eye. A patch of crown grows into
each ear, folds over its rim and turns back into the cup. The shoulder
runs into the forearm. The knee returns around the hock. Each paw
branches again at the digits. A weighted head turn leaves all four
feet planted. There are no separate limbs to union into the trunk.

The [surface code](../subdivision.py) applies Catmull–Clark subdivision
to this closed cage of 1,600 quads. It samples the limit at dyadic
parameters. [Regular neighbourhoods](https://opensubdiv.org/docs/mod_notes.html)
give single bicubics. At a vertex where three, five or six faces meet,
the limit requires a different treatment. See
[Stam’s evaluation method](https://damassets.autodesk.net/content/dam/autodesk/www/autodesk-reasearch/Publications/pdf/exact-evaluation-of-catmullclark.pdf).
Here, closer knot spacing at the ends approximates those regions with
one bicubic B-spline per original face. This is a practical compromise
for STEP. Patch boundaries meet. Tangency at every join is not guaranteed,
especially deep between the toes.

Of the original patches, 1,024 use four poles in each direction and 576
use nine. The [fit check](../form.py) evaluates another 332,800 positions
on the untrimmed skin. The largest sampled distance from the subdivision
limit was 0.00261 mm rounded up. This sample measures the fit at those
parameters only. It gives no printer tolerance. Open CASCADE sews the
curved surfaces into a solid. No faceted conversion is involved.

The [unpierced body](../exterior.py) ends in five 0.8 mm pads.
A first cut directly at the bed left trimmed spline domains extending
0.599 mm below the STEP datum in the exchange check. The new pads use
the actual outline at 0.8 mm and run straight down to the bed. The
four paws and the centre beneath the hips stay separate at that level.
The mating cut belongs to a later operation and can change independently.

Run `./execute.py --threads 1 model/squirrel_bramble/form.py` from the
repository root to repeat the cage and fit checks.

## Matching the camera

For each comparison the body and tail were reopened from the delivered
STEP files. The original brush uses Lookout’s installed placement at
zero lift. The two jointed brushes use Flex’s installed fold, with
all three bend angles at zero. Tessellations for Blender are temporary.
Coordinates below are in millimetres. The material and lights stay fixed.

| View | Direction from target | Target | Orthographic width |
| --- | --- | --- | ---: |
| Three-quarter | −0.54, −1, 0.32 | 0, 0, 34 | 134 |
| Profile | 0, −1, 0.038 | 0, 0, 35 | 132 |

Lookout and Lookout Flex have the same body geometry. Their identical
body in these views comes from Lookout. Bramble uses a new solid.
