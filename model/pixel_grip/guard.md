# Keeping the index finger off the Pixel grip release dial

<a id="let-the-finger-rest-on-the-cover"></a>

[Pixel case](README.md) · [Earlier hand study](handling.md) · [Why the band needs a stop](case.md)

While holding the phone by its rotating ring, the index finger could
press the exposed dial and unlock the grip by accident. A fixed guard
now covers the camera end of the dial. The lower notch remains accessible
for deliberate release. These checks use CAD and posed hands. The revised
grip has yet to be printed.

![Rear and finger views. Left, the first fully moving disc. Right, the upper part stays still.](shelter.webp)

**Orange turns.** Teal stays keyed to the case. White swivels and
folds. These are explanatory colours. The grip prints in one colour.

## Move the control away from the reading hand

The [earlier disc](https://github.com/arthow4n/vibe-modelling-3d/tree/f4badcb1a2501f9e3c43266c4108e6558f7766a3/model/pixel_grip)
came within 0.23 mm of the index finger while the middle finger was
inside the band. With the new cover, the same patch lies 0.19 mm from
the stationary part. The nearest sampled skin to the moving part is
**1.44 mm away** with the new notch, down from 1.63 mm on the
[earlier plate](https://github.com/arthow4n/vibe-modelling-3d/blob/9ee9e85fd35d32756fa77c220266715027216d4c/model/pixel_grip/guard.md). A flatter outer edge brings
the moving surface slightly closer. Mirroring the reach with the buttons
and release left in place gives the same gap to two decimal places.

These are two positions of one hand model. The cover can still move
in and out and take up play in its key. A tight grip, another hand or
something in a pocket could press and sweep the lower part. Check for
drift in use before trusting it with a phone.

## Try turning the phone

The [first guard](https://github.com/arthow4n/vibe-modelling-3d/tree/3fefc793b70854b358a69418bb3739aa2de0b7fd/model/pixel_grip)
solved a finger problem and made the control bottom-heavy. Imagine
putting the phone in a pocket, pressing the loop flat and turning
sideways. If the lugs clear their steps, **the weight of the dial
itself could turn it**. Continuing its low rim around the camera end
and moving the key brings the mass back towards the axis.

![Sections through each moving part, viewed from the back. The red dot moves from 6.84 mm to 1.50 mm off centre.](balance.svg)

The rim sits 1.8 mm below the top of the guard. A taller arc came
within 0.86 mm of the reading hand. A thin rim can also bend sideways.
The rigid socket is just 0.47 mm inside it. Check the rim for rubbing
and test for drift **with the assembly backed, off the phone**.

| Uniform PETG | Offset | Largest gravity torque | Time to exit at low drag |
| --- | ---: | ---: | ---: |
| [V9](../pixel_11_pro_xl_case/notes/bayonet.md) | 1.74 mm | 0.040 N mm | 0.29 s |
| First guard | 6.84 mm | 0.171 N mm | 0.09 s |
| Recessed rim, first face | 2.01 mm | 0.058 N mm | 0.26 s |
| Raised notch, lighter wings | 1.50 mm | 0.041 N mm | 0.51 s |

[Calculated](balance.py) with the camera end pointing right, all
shoulders clear, the axis fixed and no axial pressure. For low drag
use the weight of the dial on a 16 mm journal at friction 0.08. At 0.18
and 0.35 only the first guard reaches its exit. If the journal carries
3.5 times the dial weight at 0.18 none start. These are **sensitivity
cases**. The weight carried at each bearing and friction are unknown.
A loaded straight pull engages a [physical stop](paths.md#after-removing-the-tabs).

Moving material outward can also raise rotational inertia. Turning the
phone 90° in 0.30 s with equal acceleration and braking would start
the new dial with the equivalent of a **2.65 mm** gravity arm, up
from 2.29 mm. Turning one way can oppose gravity and the other way
can add to it. Try quick turns in both directions. The printed V9
pair [felt strong](../pixel_11_pro_xl_case/README.md#v9-petg-trial--2026-12-19).
Its behaviour in this particular test is unknown.

Run `./execute.py --isolated model/pixel_grip/balance.py` from the root.
For the earlier guard use the same calculation with its own dial.
Both the source and [released STEP](check.py) give 1.50 mm here.
The [new face](finish.md) makes the release less bottom-heavy while
keeping the low rim. The dial **still reaches the exit** in the
lowest drag scenario.

## Leave a wide enough foot

A slim moving tab looked good. It also took away part of the track
under the pushing finger. Press near the inside of that notch and
the back edge could tip up. The tab now spans **122°** centred on
the notch. The new rim continues around the
other side. Keep the same support check even if that arc flexes.

![Turning the notch, with the upper guard held in place.](paddle.webp)

The [sliding calculation](purchase.py) allows the contact pressure
to move over the curved foot. Its centre has to stay inside the circle
**and** forward of the chord between the ends. Trim 2.5° at either
end for rounded corners. Vary finger position from 18.75 to 22.3 mm,
sliding friction from 0.25 to 0.50, the guide, bearing radius and
added drag. Of 192 combinations the worst needed a centre 3.33 mm
behind the chord on the 101° tab. The new one leaves 2.75 mm in front.
This only checks support during a steady slide. The [broad fingertip](handling.md#can-one-finger-actually-turn-it)
can still run out of purchase, especially close to the centre.

## Make room to unlock

The grip drops in with the two lines pointing at the camera and the
notch at the open padlock. The stationary key can shift a little in
its slot. The first lugs could strike the end wall before the turn
reached the stop. Backing off a little might free them. Avoid needing
that adjustment. Keep the webs beside the key and trim the lugs.

| With the control turned to its stop | 30° lugs | 24° lugs |
| --- | ---: | ---: |
| Centred, key turned 1.45° in its play | 0.043 mm gap | 0.400 mm gap |
| Shift 0.178 left, 0.212 down, turn 2.18° | 4.60 mm³ clash at 0.96 press | 0.123 mm gap during lift |
| Flat area under the four ledges, centred and locked | 219 mm² | 173 mm² |

Another combined shift leaves only **0.05 mm** during lift. Rough edges
matter. The V9 PETG pair that felt strong had [336 mm²](../pixel_11_pro_xl_case/notes/covered.md).
This more compact grip gives up area. It has a shorter reach from
the roots of the lugs and a rigid socket in the soft case. [Test the
whole load path](pull.md) before relying on it.

The **third flat** in the pocket faces the camera. Two flats let the
socket go in backwards, putting the symbols at the wrong end. In the
[registration check](registration.py) all three wrong quarter turns
now interfere by 31 mm³ each. The insert should sit flat without force.
The floor screens the phone from the moving parts. There are gaps
around the collar and visible openings during release. Expect lint
and clean the joint with the module off.

For the 189 proposed poses and the new clearances, use the commands in
[the hand study](handling.md). For the two lug shapes and insert, run
`./execute.py --isolated model/pixel_grip/registration.py`.
