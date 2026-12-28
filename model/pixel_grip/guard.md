# Let the finger rest on the cover

[Pixel case](README.md) · [Earlier hand study](handling.md) · [Why the band needs a stop](case.md)

Raise the loop. Press the notch near the charging end, sweep it to
the open padlock and lift the loop straight off. The loop can swivel
without turning the lock. The camera end now stays still under the
index finger.

![Rear and finger views. Left, the first fully moving disc. Right, the upper part stays still.](shelter.webp)

**Orange turns.** Teal stays keyed to the case. White swivels and
folds. These are explanatory colours. The grip prints in one colour.

## Move the control away from the reading hand

The [earlier disc](https://github.com/arthow4n/vibe-modelling-3d/tree/f4badcb1a2501f9e3c43266c4108e6558f7766a3/model/pixel_grip)
came within 0.23 mm of the index finger while the middle finger was
inside the band. With the new cover, the same patch lies 0.21 mm from
the stationary part. The nearest sampled skin to the moving part is
**1.62 mm away** near the next finger down. Mirroring the reach with
the buttons and release left in place gives 1.62 mm too.

These are two positions of one hand model. The cover can still move
in and out and take up play in its key. A tight grip, another hand or
something in a pocket could press and sweep the lower part. Check for
drift in use before trusting it with a phone.

## Leave a wide enough foot

A slim moving tab looked good. It also took away part of the track
under the pushing finger. Press near the inside of that notch and
the back edge could tip up. The tab now spans **122°** centred on
the notch. Each end stays over solid material at the locked stop.

![Turning the notch, with the upper guard held in place.](paddle.webp)

The [sliding calculation](purchase.py) allows the contact pressure
to move over the curved foot. Its centre has to stay inside the circle
**and** forward of the chord between the ends. Trim 2.5° at either
end for rounded corners. Vary finger position from 18.75 to 22.3 mm,
sliding friction from 0.25 to 0.50, the guide, bearing radius and
added drag. Of 192 combinations the worst needed a centre 3.04 mm
behind the chord on the 101° tab. The new one leaves 2.96 mm in front.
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
| Shift 0.095 right, 0.26 up, turn 2.18° | 4.97 mm³ clash at 0.96 press | 0.123 mm gap during lift |
| Flat area under the four ledges, centred and locked | 219 mm² | 173 mm² |

Another combined shift leaves only **0.05 mm** during lift. Rough edges
matter. The V9 PETG pair that felt strong had [336 mm²](../pixel_11_pro_xl_case/notes/covered.md).
This more compact grip gives up area. It has a shorter reach from
the roots of the lugs and a rigid socket in the soft case. Test the
whole load path before relying on it.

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
