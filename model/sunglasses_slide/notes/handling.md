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
side view gives about 3 N drag from weight alone. For each newton pushing
on the far edge while closing, 0.05 N down adds about 0.01 N drag.
At 0.50 N down it can add nearly 3 N. The latter can jam. The trial
shortens the overhang.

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

**Why change grip at 72 mm?** At full extension the roof has only
9.7 mm between bearings. Consider another 1 N of forward push. At
the groove the force acts about 7.85 mm beyond the rear bearing and
6 mm above it. With 0.8 N down, the simplified pitch balance adds
1.16 N of drag at rail friction 0.30. Pressing harder could make a jam
worse. At 0.45 N down that falls to 0.85 N. The nearer edge with
0.35 N down gives 0.25 N. This is the reason to pause before the last
ramp and take the edge. Gravity alone already accounts for about
3.1 N of estimated drag here. Check that the part can pause level,
then restart without tipping or wedging. None of these loads is measured.

## Where the hands go

[Take the frame from the slide](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=take&at=40)
or [return it to the wrap](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#wrap&view=return&at=60).
Both show a straight 80 mm lift. The owner rejected the
[first wrap grip](../../sunglasses_wrap/notes/grip.md) and spotted the
slide thumb on the wrong feature. In the [old view](rejected-slide.webp)
the thumb rode the near edge of the moving roof. It missed the intended
groove by about 17 mm. [Open the same view at 36.2 mm](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=open&at=45&eye=-0.56828%2C0.49758%2C1.16228)
and [compare the new contact sequence with recorded hands](../../sunglasses_wrap/notes/comparison.md).

The [hand check](../action.mjs) follows the whole sequence, including
the reach from one grip to the next. The left thumb and index oppose
one another on the base. On the slide the thumb now braces the straight
front wall, about 7 mm up, instead of the high lip. The
right thumb opens the cover. An index guides the wrap on steps 43–77.
On the slide the thumb lifts off between 64 and 75. For closure the
index pushes the wrap and the middle finger pushes the slide. Both
pinch the example frame with thumb and index. Two rims and a folded
arm rest on the lining before and after the lift.

The moving pads must come within 0.20 mm of the specified feature
(0.16 for the lateral guide). The bracing pads must reach 0.26 mm.
These are geometry checks under a small local closure assumption.
The [surface test](../../../examples/fit/trace.mjs) follows the same
material on each side between poses. Allow up to 0.01 mm of relative
travel per step for pickup, 0.025 for the opening thumb and slide
return, 0.35 for the side guide and 1.6 for the rolling index during
wrap closure. For the fixed support, compare each pad with its **first**
purchase throughout, allowing 0.01 mm drift. In a [trial](../../../tests/refine.test.mjs)
at the 72 mm pause, moving the left wrist 5 mm along the wall still
passed the pad, posture and clearance checks. The gap stayed at about
0.20 mm. Following the pad against the wall catches the slide.

The nearest sampled lens gap at the pinch is now
**0.88 mm** in both. Even the 0.90 mm force calculation below could
involve some lens contact under load. Keep that uncertainty in mind.

The [eight replays](../../../docs/checks/sunglasses-carry.json) cover
966 displayed states and 1,244 intermediate poses. The largest movement
of a displayed vertex between samples is under 4 mm. The smallest gap
between a native hand or arm shape and the product is only **0.028 mm**
during wrap closure. The [old path](../../sunglasses_wrap/notes/grip.md#between-the-slider-settings)
passed every slider setting and still crossed the loop between them.
The revised path stays below the [finger review threshold](../../../examples/fit/coordination.md)
at these samples. Watch the free fingers and high reach on a real strip.
Even these closer samples can miss contact changes.

The [contact balance](../effort.py) uses [nearby points](../sites.mjs) on
the displayed surfaces and balances forces and moments. Assume that skin
closes gaps up to 0.90 mm, friction is 0.40 and the glasses weigh 0.40 N.
The two full beds total 316 g for the slide and 309 g for the wrap in Orca.
The estimated supporting hand force below sums **normal** contact forces.
Rim squeeze uses half that sum on the frame. Count only palmar samples
on the named distal pads for manipulation. The support may use any
of its five pads. Give no credit for broader palm support. The solver
can choose different forces and points for different scenarios.

| Example hold | Slide | Wrap |
| --- | ---: | ---: |
| Loaded, closed | 6.62 N | 8.98 N |
| Loaded, open | 5.74 N | 6.62 N |
| Empty, open | 5.40 N | 5.43 N |
| Rim squeeze during pickup | 2.52 N | 2.52 N |

At 0.65 mm reach and friction 0.25 the estimated squeeze rises to
4.96 N. Pulling the wrap bar outward at 5 N and up at 2.5 N needs
friction of at least 0.345 at the sampled thumb. The selected point
on the slope requires **0.76 mm** of closure. The nearer bottom contact
alone does not demonstrate that purchase. At friction 0.40 the support
needs about 15 N. Increasing the lift to 5 N takes it to 29 N.

### Which slide grip costs less to hold?

Keep the same roof, loaded case and right-hand forces. Only the left
hand changes. These views show the last push at [full travel](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&view=open&at=87).
Look at the front wall and the space between the palm and the floor.
Both simulated grips passed the surface checks at the three tested
loads. Only the low grip went through the new full sequence.

| High thumb on the flare | Low thumb on the wall |
| --- | --- |
| ![Thumb against the higher lip](high-grip.webp) | ![Thumb down near the floor](low-grip.webp) |
| ![High hold seen from below](high-under.webp) | ![Low hold seen from below](low-under.webp) |

Each number below sums the supporting normal forces in N. These are
point contacts. Pressure would need a loaded contact area.

| Assumed push, friction 0.40 | High thumb on flare | Low thumb on straight wall |
| --- | ---: | ---: |
| Groove, 10 N forward and 8 N down | 15.06 | 16.25 |
| Exposed edge, 5 N forward and 1.75 N down | 40.68 | 20.42 |
| Far edge, 5 N back and 0.25 N down | 10.35 | 15.35 |

The low grip reduces the largest supporting load in these scenarios.
It also leaves the wrist more bent, makes closure more demanding and
increases the squeeze when holding the closed case. [Compare the wrist
angles and complete sequence](../../sunglasses_wrap/notes/comparison.md#choosing-a-strategy-for-the-whole-action).
If closing takes more force than opening, the choice may change.

The table uses 3 mm support sample spacing. At 0.75 mm, the high and low
edge estimates are 40.20 and 20.40 N. Allow just 0.26 mm of support pad
closure at that spacing and they rise to 69.39 and 24.44 N. The right
thumb still needs 0.39 mm in this calculation. At friction 0.25 and
0.90 mm closure, changing the spacing takes the high estimate from
495 to 311 N. Treat that as near loss of support in the restricted model.
The low estimate remains around 28 N. A broader palm underneath, real
friction or a different roof load could change the result. Try both
hands without glasses. Stop if the case tips or needs a hard squeeze.

### Could the load spread out?

**The low brace needs more force to close but could spread that load
better.** On the straight wall, 53 mm² lie within 0.90 mm of the thumb
pad. At the flare it is just 17 mm². To see why this matters, change
the calculation. Give the fingers the best possible distribution of
pressure on those areas while balancing the same forces and moments.
Allow friction of 0.40. Values are the **smallest peak normal pressure**
found in this model, in MPa. These are neither skin measurements nor
comfort limits.

| Support and assumed closure | Groove | Edge | Closing |
| --- | ---: | ---: | ---: |
| High, 0.90 mm | 0.76 | 1.99 | 0.51 |
| Low, 0.90 mm | 0.40 | 0.42 | 0.23 |
| High, 0.65 mm | 1.58 | 3.47 | 0.90 |
| Low, 0.65 mm | 0.93 | 0.79 | 0.42 |

At 0.26 mm the high thumb has less than 1 mm² available. Even on the
low grip the edge result rises above 9 MPa. Read that as a warning
that the tiny rigid contact is inadequate evidence for the proposed
load. Skin could deform, the case could shift or the person could
support the floor with the palm.

There is a similar risk under the **wrap bar**. Require 5 N outward
and 2.5 N up from the thumb alone. Let any of the nearby slope carry
load, ignoring the moment about the thumb. Even this favourable test
needs about 1.72 MPa at 0.90 mm and 3.55 MPa at 0.65 mm. At friction
0.25 the sampled faces cannot deliver that direction at 0.90 mm.
The nearest point and the small slope beside it offer very different
directions. Try the narrow strip first. Check for a slip or concentrated
load on the edge before trusting the full cover.

The [area check](../sites.mjs) subdivides the object faces to edges of
at most 0.30 mm. Give each centroid to the nearest eligible distal pad
once. Keep the actual inward face normal. [Combine](../effort.py) cells
of the same pad and normal on a 0.75 mm grid by area, then use
[20-sided friction cones](../../../physical_analysis/statics.py).
Repeating at 0.60 mm, a 1.5 mm grid and 12 sides gave edge results
of 1.94 and 0.42 MPa at 0.90 mm. For the tiny wrap contact at 0.26 mm
the estimated area changed from 0.17 to 0.27 mm² with refinement.
Do not trust a precise peak there.

Actual skin deforms as the load changes. [Fingerpad imaging during
slip](https://pmc.ncbi.nlm.nih.gov/articles/PMC4191101/)
showed a shrinking contact against glass during tangential loading.
That experiment used a supported index finger. The hard case walls,
soft loop and the owner's hand still need their own test.

## Repeat the checks

From the repository root run each linked Python check with `./execute.py`.
Run the two fit scripts first. Then run `node model/sunglasses_slide/hands.mjs`
and `node model/sunglasses_slide/sections.mjs` for both objects. The
[sections](../sections.mjs) use the same surfaces as the handling page.
Run `effort.py` and `controls.py` through the same managed launcher.
Use `./execute.py model/sunglasses_slide/effort.py --areas` for the
pressure study. It checks the four grip views too. Use `--write` to
regenerate them after changing a pose.
For the full [scene and native arm replay](../../../examples/fit/motion.md)
run `./execute.py examples/fit/check.py model/sunglasses_slide/action.mjs`.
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

The [grips](../../../docs/objects/sunglasses-grips.mjs) use
[full arm poses](../../../docs/objects/sunglasses-reaches.mjs). The
[MyoArm model](../../../docs/objects/myohand.mjs) checks finger and wrist
angles against the imported limits. The [outer hand](../../../docs/objects/webxr-hand.mjs)
uses WebXR geometry. Both sources identify the upstream revisions.
[MyoSim licence](../../../docs/objects/myosim-license.txt) ·
[WebXR licence](../../../docs/objects/webxr-license.txt)

Revised interaction study by OpenAI GPT-6 in Codex Cloud. Reasoning
effort unavailable. No geometry, print file or print status change.
