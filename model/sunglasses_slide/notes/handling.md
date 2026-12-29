# Getting the glasses in and out

Try [closing the slide](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=close&at=14)
and [opening the wrap](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=open&at=20).
On the slide, press the centre of the far edge towards you. Downward pressure
on that long overhang can lock it. On the wrap, reach under the bar with a
thumb and pull towards you with a slight lift. Lifting too hard makes it
difficult for the other hand to steady the base.

**Both designs are unprinted.** Use the [short runners](../README.md#test-the-two-stops)
to check effort and the [narrow wrap](../../sunglasses_wrap/README.md#what-changes-the-decision)
to check grip and recovery. Keep using [printed E](choice.md) if neither motion
is an improvement. The tests below are digital.

## What fits

![Side sections through the lined cases at the same scale. The lenses are at left.](inside.svg)

Both closed cases accept a rounded block the size of the [lined interior of E](../../sunglasses_case_liner/README.md),
154.4 × 74.4 × 59.4 mm with 5.2 mm plan radii. The section cuts 17.67 mm
off centre. Amber shows the soft surfaces. The frame in the view is the
[existing example](../../../docs/objects/shades.mjs). No scan of the actual
glasses is available.

- The [slide](../fit.py) and [wrap](../../sunglasses_wrap/fit.py) checks
  matched the STEP and STL hashes for all seven beds. All 15 STEP solids
  reopened. After filling only enclosed air for the comparison, subtracting
  each exterior from its source and vice versa left no solid fragments.
- On both sizes of slide, pushing 0.6 mm past either end or lifting 1.2 mm
  at half or full travel hit both guides or stops. The full roof clears
  the back of the lined opening by 0.10 mm. The trailing edge of the
  example frame has another 2.34 mm to spare. The pads cleared each other
  and the opposite hard parts at eight positions.
- In the [prescribed fold](../../sunglasses_wrap/roll.py) the panels move
  around two 12.57 mm bands. Across 25 poses on each size, the only rigid
  overlap with the cradle was at the button, peaking at 12.74 mm³. The
  intact loop needs to stretch there. The closed face clears by 0.20 mm.
- A 12° tilt of the example cleared 41 cover positions in each orientation
  on both cases. Raising the resting frame 8 mm instead blocked both roofs.
  Keep the arms tucked down. These samples cannot rule out every placement,
  a bulging liner, roof deflection or rubbing on the real frame.

## What has to flex

![One sliding runner at rest, climbing the bump and on the far side](cams.svg)

Each orange tooth travels to the right in this plan cut. The first pair
of bumps spreads the tips 1.30 mm per side. The parking pair needs 0.70 mm.
Feeding the roof from behind during first assembly asks more of the legs,
up to 1.65 mm. The [rigid check](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-slide-52f583a6fcf2.html#view=feed&sample=11&inside=1)
shows the interference. Stop at any crack or white line.

At full travel the roof has about 10 mm of track left. Distributing the
slicer masses by displayed volume gives a roof and pad weighing about 0.99 N
with a 37 N mm moment at the rear edge. With friction 0.30 the simplified
side view gives about 3 N drag from weight alone. For every newton of push,
a 0.05 N downward component adds about 0.01 N drag. At 0.50 N down it can
add nearly 3 N. The latter can jam. The trial shortens the overhang.

![The ears of the button between the two flexible sides, then the loop moving outwards](../../sunglasses_wrap/notes/button-action.svg)

The orange sides of the wrap’s loop must move out by 0.75 mm each to clear
the button. The [use view](../../../docs/objects/sunglasses-motion.mjs)
allows up to 1.02 mm each during the turn. It prescribes the bend and
recovery. The first short bar gave the thumb little purchase from below.
The longer, steeper bar reaches to 0.8 mm above the floor.

### What the force estimates mean

| Idealised release | Open | Close | Open over the example settings |
| --- | ---: | ---: | ---: |
| Slide at the front bumps, before track drag | 7.3 N | 4.8 N | 2.7–16.4 N |
| Wrap at the bar, horizontal component | 8.4 N | 13.2 N | 2.2–30.0 N |

These are sensitivity estimates. The [local stiffness calculations](../stiffness.py)
use a 1 N lateral load on cropped, supported geometry. At the finer of
[two mesh sizes](compliance.json), travel was 0.564 mm at the slide leg,
0.0011 mm at the wall and 0.126 mm at one loop side. The leg and loop
results changed by under 3% between meshes. The [force calculation](../controls.py)
uses rounded ramps, Coulomb friction and the leverage of the bar. It assumes
a lift half as large as the outward pull.

The middle values use 1,500 MPa PETG, 40 MPa TPU and friction 0.30.
The other settings span 900–2,100 MPa PETG, 20–80 MPa TPU, friction 0.15–0.45
and changes to the interference of ±0.15 and ±0.10 mm respectively. None
were measured. Layer strength, wear, large strains and time under load
could change the result substantially.

Treating the two wrap shields as links pivoting at the start of each band,
gravity subtracts about 68 N mm/rad from the rear stiffness of 168 at
40 MPa. At 20 MPa the rear stiffness drops to 84 and the estimated backward
lean grows from about 2° to 12°. A permanent fold can also pull the cover
forward. Check after a night closed. A narrow strip cannot settle whether
the weighted full cover stays clear.

**Correction to the original hand study.** The owner rejected the
[wrap opening at 47°](../../sunglasses_wrap/notes/grip.md). The geometry
below established clearance at sampled poses. It missed a rigid open
grip, a rise with no guiding hand and a nail-side press on both designs.
Keep the original load estimates conditional on their original contacts.

## Where the hands go

[Take the frame from the slide](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=take&at=40)
or [return it to the wrap](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=return&at=60).
Both show a straight 80 mm lift. The [hand check](../hands.mjs) used each of
the 101 slider positions for opening, closing and pickup, and the same poses
in reverse for return. Both hands, wrists and 215 mm forearm surfaces cleared
each other, the moving parts and the glasses at the sampled positions.
The nearest sampled lens gaps at the pinch were 1.42 and 1.57 mm.
A different thumb, frame or wrist path could put a finger on a lens.

The [contact balance](../effort.py) uses [nearby points](../sites.mjs) on
the displayed surfaces and balances forces and moments. Assume that skin
closes gaps up to 0.90 mm, friction is 0.40 and the glasses weigh 0.40 N.
The two full beds total 316 g for the slide and 309 g for the wrap in Orca.
The estimated supporting hand force below sums **normal** contact forces.
Rim squeeze uses half that sum on the frame.

| Example hold | Slide | Wrap |
| --- | ---: | ---: |
| Loaded, closed | 3.75 N | 8.05 N |
| Loaded, open | 3.31 N | 6.81 N |
| Empty, open | 2.93 N | 5.80 N |
| Rim squeeze during pickup | 4.79 N | 3.81 N |

At 0.65 mm reach and friction 0.25 the slide grip could no longer balance
the frame. The wrap needed 16.46 N of squeeze. Pulling its bar outward with
5 N and up with 2.5 N needs friction of at least 0.345 at the sampled thumb.
At 0.40 the supporting hand needs 13 N in this pose. Increasing the lift to
5 N takes that to 33 N. These are possible load distributions at selected
instants. Muscle effort, comfort, shoulder reach and grip while changing
hands or releasing the bar remain open.

## Repeat the checks

From the repository root run each linked Python check with `./execute.py`.
Run the two fit scripts first. Then run `node model/sunglasses_slide/hands.mjs`
and `node model/sunglasses_slide/sections.mjs` for both objects. The
[sections](../sections.mjs) use the same surfaces as the handling page.
Run `effort.py` and `controls.py` through the same managed launcher.
To repeat one stiffness case use
`./execute.py --isolated model/sunglasses_slide/stiffness.py leg 1.3 .execution/slide-leg`
and a fresh output directory. The six cases and their input hashes are in
[the calculation record](compliance.json).

The [handling page](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide)
and both assembly players were exercised in Chromium at 1400 × 875 and
390 × 844 CSS pixels. Play all, Inspect step, Mark and two numbered Draw
notes with copy and replay worked on both assemblies. The generated workshop
links reached the same checked positions at both sizes, including the
blocked entries. Without WebGL, the mobile layout stepped through selected
CAD stills for both assemblies. With scripts disabled the handling page
still offered the images and three trial files.

The Video control saved four silent H.264 files at 24 fps. Sampled frames
showed the step captions and the slide’s rigid check warning. These are
browser tests on a computer. Physical phone hardware remains untested.

| MP4 export | Landscape · 1280 × 720 | Portrait · 720 × 1280 |
| --- | --- | --- |
| Slide | 2× · 523 frames | 1.5× · 697 frames |
| Wrap | 1.5× · 804 frames | 2× · 603 frames |

The [grips](../../../docs/objects/sunglasses-grips.mjs) adapt the
[earlier hand poses](../../../docs/objects/sunglasses-hands.mjs). The
[MyoArm model](../../../docs/objects/myohand.mjs) checks finger and wrist
angles against the imported limits. The [outer hand](../../../docs/objects/webxr-hand.mjs)
uses WebXR geometry. Both sources identify the upstream revisions.
[MyoSim licence](../../../docs/objects/myosim-license.txt) ·
[WebXR licence](../../../docs/objects/webxr-license.txt)
