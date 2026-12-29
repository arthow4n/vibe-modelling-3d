# Three pocket grips for the Pixel 11 Pro XL

**[Print the PETG comparison plate](compare.step)** · [Same plate in STL](compare.stl) · [Play assembly](#play-the-assembly) · [Assembly](#assemble-the-three-samples) · [Individual jobs](#individual-jobs) · [Q2C paths and rebuild](notes/build.md) · [Measured comparison](notes/design.md)

[**Turn all four cases**](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#compare) · [Side profiles](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#compare&look=side) · [Cut through a contact](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=glide&at=16)

A middle finger comes from the USB end of the phone, brushes the back and
meets the *outside* of the folded grip. These three prototypes test different
ways to catch it with the phone still in a pocket. Each swivels continuously.
All three fold level. None has a reported print or a proven suspension load.

![Existing broad plate, Bow, Glide and Span folded and part open, rendered from the models at matching scales within each row](backs.webp)

- **[Bow](bow_assembled.step)** puts a rounded, raised hoop over a shallow
  basin. The finger pushes directly on the hoop. One fixed hinge, no actuator.
- **[Glide](glide_assembled.step)** lets the whole hoop slide forward. Two
  followers ride up ramps. A fixed support inside the loop and another towards
  the camera give a flat accessory somewhere to land.
- **[Span](span_assembled.step)** replaces the hoop with a two-ended tunnel.
  Pushing the central sleeve moves the nearer feet along their tracks and
  raises the arch. The sleeve can turn as the finger passes under it. A push against a
  curved shoulder can steer the opening if drag is low.

The [existing broad plate](../pixel_pocket/README.md) remains available.
[First contact and effort](notes/start.md) explains why that design can
miss a blind reach. The three assembled STEPs above are for inspection.
Use the bed layouts below for printing.

**Try Glide first.** It has the largest initial lifting force in the model
and a flat landing for a central 56 mm disc. Check for binding under
off-centre pushes. Its biggest weakness is a backwards start. Span can
accept that direction directly. [Compare the starts and load paths](notes/design.md).

## Interactive reviews

| Grip | Complete case | Reach from USB | A difficult start | Inside | More to test |
| --- | --- | --- | --- | --- | --- |
| Bow | [Turn and fold](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#case&v=bow) | [First contact](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=bow) | [High finger](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=bow&path=high) | [Assemble](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#build&v=bow) | [Rocking disc](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#mount&v=bow) |
| Glide | [Turn and fold](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#case&v=glide) | [Diagonal](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=glide&path=diagonal) | [Turn and retry](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=glide&path=sweep&at=37&look=rear) | [Assemble](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#build&v=glide) | [Hold for a photo](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#hold&v=glide&at=20&look=landscape) |
| Span | [Turn and fold](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#case&v=span) | [Reversed](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=reverse) | [Turn against a shoulder](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=span&path=skew&at=20) | [Assemble](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#build&v=span) | [Studs and rails](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#joint&v=span) |

Choose **Contact** at any pickup step to see the finger in section.
The movement is calculated for a chosen path with the phone stationary.
Use **Draw** to circle where the finger catches. In 3D you can also
choose **Mark** and tap a surface. **Copy for chat** shares that view.

Span shows why a touch by itself is insufficient. Compare [a second
finger catching the link](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=span&path=drift&at=40)
with [a 2.5 mm sideways correction](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=offset&at=40).
Once through, [curl under the sleeve](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&at=76)
and look at the feet. One pair can back out.

A straight stroke [stops on the shoulder](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=crosswise)
when Span lies across the phone. [Press on top and turn](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=rub&at=38&look=rear)
shows one possible recovery. It depends on skin friction and space for
a second stroke.

Try pulling towards USB with the same hand. Follow the [middle finger](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=glide&path=pull),
then [the neighbours](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=glide&path=pull&at=69)
and [the case edges](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=glide&path=pull&at=80&look=tips).
[The force check](notes/design.md#pulling-towards-usb) shows where this
reach depends on backing from the leg or friction at the swivel.

## Play the assembly

| Grip | Full TPU case | Rigid PETG trial | Check a pose |
| --- | --- | --- | --- |
| Bow | [Play case](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html#play=all) | [Play trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html#play=all&start=trial-hoop) | [Inspect steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html) |
| Glide | [Play case](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#play=all) | [Play trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#play=all&start=trial-hoop) | [Inspect steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html) |
| Span | [Play case](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html#play=all) | [Play trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html#play=all&start=trial-inner_l) | [Inspect steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html) |

Start with loose parts. Tap the model to pause. **Inspect step** opens
the measurement at that stage. Choose **Compare** on the guard or Glide
carrier to see the other approach. Switch between the case and the trial
in the step view. **Video** makes a silent, captioned MP4 in browsers
with a suitable encoder. **Draw** freezes a pose for notes. Use **New
note** for the next change, then **Copy for chat**.

The red patches are rigid CAD overlaps. Later steps assume the parts can
get past them. The case needs flex at the screen lip and camera window.
Bow and Glide also depend on give at three brake pads. Glide's rigid
trial shows a small manual cleanup of the carrier described below.
[Inspect the checks and limits](notes/build.md#assembly-checks).

## Start with one plate

[compare.step](compare.step) carries **17 PETG parts** including three
rigid test frames. The QIDI Q2C estimate is **91.55 g and 2 h 48 min**.
Keep the supplied layout together as a single object with multiple parts.
The [STL](compare.stl) carries the same layout. Use the 270 × 270 mm bed,
0.4 mm nozzle, 0.20 mm layers, four walls, 100% infill and supports off.
Leave orientation and spacing as supplied. No brim in this slice.
[Profile, support probe and tight spots](notes/build.md).

![Overhead CAD view of the single plate with Bow in teal at left, Glide in amber, Span in purple at right](plate.webp)

One colour suffices. The colours show which parts to collect. The frames
at the front of the plate have one, two or three shallow dots on the board
side. The two shields with a shaped apron are interchangeable. The thicker
hoop with plain heels goes on Bow. The two little curved followers go on Glide.
Span uses the circular shield, four identical links and the short hollow sleeve.

Also cut **two 42 mm lengths and one 47 mm length of straight 1.75 mm PETG
filament**. Roll the stock on a flat surface first. Keep a short offcut for
checking the bores. Span needs two formed ends on its pin.

## Assemble the three samples

Clear loose strands from the pin passages, slide roofs and tracks. Pass the
offcut through each part separately. Stop if it jams. A short loose strand
is much easier to clear before assembly. Keep heat, cutting tools and the
test frames away from the phone.

For Bow and Glide the snapshots below the **Assemble** tab show the
hoop flat for pinning. In the walkthroughs the hoop is upright for
pinning and entry. Either way, use the same end of the slots on Glide
and centre both pin ends before mounting.

### 1 · Bow

1. Set the carrier on its broad flange. Put the shorter end of the central
   opening towards you. Lay the loop across the centre with its plain
   outside face up and its curved end over the opening towards you.
2. Feed a 42 mm pin through one cheek, the loop and the other cheek. Centre
   both ends just inside the rim. Check that the loop swings past upright.

### 2 · Glide

**Dry fit the bare carrier first.** On the USB side of the fixed pad,
two thin corners overhang the round boss. They catch the rigid frame
before the flange seats, even though they clear at the end. If they
catch, remove the carrier and file only the two overhangs flush with
the curved side of the boss. Leave the round bearing, flange, ramps
and frame intact. Remove debris and try again. Stop if it still binds.
The trial walkthrough assumes this cleanup. The case walkthrough shows
the original corners. Both let you compare the other fit.

1. Run the scrap filament along the full length of both slots. Clear
   strands under the roofs. Face the two ramps towards you. Place the
   rounded followers at the low ends. The fixed pad rises through the loop.
2. With the loop closed, thread the second 42 mm pin at the end of the slots
   closest to you. Centre it. Push the whole loop away from you. Both heels
   should climb together. The axle can slide 3.6 mm. Check that folding back
   down sends it home without pinching or binding. If it hangs up, try a
   light pull towards the free end while closing. Stop if it catches.
3. Lay a straightedge over the folded hoop and fixed pad. Check for a
   proud edge or rock. Repeat after mounting, including the oblong rest.

### 3 · Span

1. Make a small head on one end of the 47 mm pin before assembly. Soften
   just the end with a temperature-controlled flat tip and press it flat
   against a smooth metal surface. Practise on scrap. Aim for a head about
   3.1 mm across and 0.5 mm thick. Avoid an open flame.
2. Look at the underside of the large carrier. There are four slots.
   Feed each link **eye first from underneath** near the middle of its slot.
   The studs on the closer-spaced pair point outwards. Those on the
   wider-spaced pair point inwards. Each stud stays under the adjoining
   sloping rail.
3. Support the feet on the round sheet on a flat table. Slide them towards
   the centre. Lean the eyes together above the middle of the disc. Place
   the sleeve between the inner two eyes. From one side the order is
   outer eye, inner eye, sleeve, inner eye, outer eye.
4. Insert the headed pin and upset the free end. Protect the eye with a thin
   metal shim and leave about 0.5 mm total side play between the two heads
   and the links. Let it cool. The pin must stay captive and the sleeve
   must turn. Reject a cracked, loose or fused joint.
5. Check both pairs of feet slide to the ends with the sheet in place.
   The sheet closes the middle of the disc and forms the finger lane.
   Keep the sheet behind the hub when handling it. The feet can exit from
   behind with the sheet removed.

### Mount and back each frame

Raise the grip. Feed it through the circular opening from the dotted side.
Seat the flange in the recess. The pins on Bow and Glide pass **inside**
the circular mouth when centred. Point the free end towards the rectangular
finger well. On Span put the wider-spaced feet towards USB to start.

Press the shield into the back with its smooth flat side towards the board.
The shaped apron fills the large rectangular well on Bow and Glide. On Glide
insert the separate oblong support through the smaller opening too. Its
wide foot goes against the board.

Use a smooth rigid dummy about **81 × 167 × 10 mm**, or a stiff board
with card built up to a similar thickness. Tape along the sides, clear of
the swivel and entry. Start the straight bottom edge of the frame about
**4 mm** above the USB end on Bow and Glide, **16 mm** on Span. Fill the
strip below this edge with **3.4 mm of card** level with the frame. Tape
over the join so the finger can slide in without catching a false step.
Keep the shield flat against the board. The samples reproduce the grip and
its immediate surroundings. The board stands in for the installed phone.
Test the actual weight with a weighted dummy of known mass over a cushion.
Do not put a real phone in a rigid sample.

To take apart, lift the frame off the board and support the carrier from
below. Remove the shield and push the raised grip back out from the outside.
Slide out the hoop pins. To separate Span's links, cut off one formed end
and use new filament when rebuilding.

## Individual jobs

All files use millimetres. Each trial already includes the corresponding
grip parts. Move those same parts to the complete TPU case after testing.

| Product | One PETG trial with frame | PETG grip and inserts alone | Complete TPU 95A shell and camera guard |
| --- | --- | --- | --- |
| Bow | [STEP](bow_trial.step) · [STL](bow_trial.stl) · [CAD](bow_trial.py) | [STEP](bow.step) · [STL](bow.stl) · [CAD](bow.py) | [STEP](bow_case.step) · [STL](bow_case.stl) · [CAD](bow_case.py) |
| Glide | [STEP](glide_trial.step) · [STL](glide_trial.stl) · [CAD](glide_trial.py) | [STEP](glide.step) · [STL](glide.stl) · [CAD](glide.py) | [STEP](glide_case.step) · [STL](glide_case.stl) · [CAD](glide_case.py) |
| Span | [STEP](span_trial.step) · [STL](span_trial.stl) · [CAD](span_trial.py) | [STEP](span.step) · [STL](span.stl) · [CAD](span.py) | [STEP](span_case.step) · [STL](span_case.stl) · [CAD](span_case.py) |

The case jobs start on the exterior, and the separate guard starts on its
foot. Use the [flexible case settings](../pixel_grip/profiles/tpu.json)
as a starting point. From inside, ease the flexible screen lip aside.
Start one curved end of the guard and roll the bead through the camera
window. Stop if the foot will not sit flat in the recess. The model
cannot tell how much force this takes. Fit the grip as above. Inspect the glass-facing side for
grit, rough edges, lifted corners and proud parts. Install a dummy first.
Fit a phone only after checking retention on the flexible print. Ease in the
button side first and stretch the opposite corners over. To remove, peel
the opposite corners away while holding the phone and supporting the swivel.

## What to try

Start completely flat. Reach in from USB without looking. Mix in diagonal,
sideways, reversed and partly open starts. Check if the finger catches,
slides over the top, stalls halfway or pushes the whole phone deeper.
Note whether a small change of direction is enough and which hand position
feels secure. As you reverse direction, does the finger stay through?
Note when you need the other fingers of that hand and whether they
can get to the sides before the sample clears the pocket. The rigid
frames turn without the soft brake pads found in the complete cases.

On diagonal starts, try once with the dummy free and once with the frame
steadied on a table. Watch which moves first, the loop, the swivel or the
whole dummy. If only the swivel moves, try holding its rim still for one
stroke on the table. Use this to diagnose drag. Count only the blind,
one-handed attempts as retrieval tests.

Then try turning the backed sample, reaching across it and
holding it for a photo. Feel for pinching, pressure on the finger, drag
and the distance the support wanders as you turn it.

| Trial | Print report | Complete product | First thing to learn |
| --- | --- | --- | --- |
| Bow | None yet | No report | Does the high edge catch under cloth without snagging? |
| Glide | None yet | No report | Does forward pressure lift both cams and does the slider return? |
| Span | None yet | No report | Can the finger get far enough through from either side? |

Check a flat disc over the centre with the grip folded at different
angles. Tap the edges for rocking. This tests seating only. Keep the
dummy for repeated pulls, twisting and wear. Stop at whitening, cracks,
pin migration, a lifting rim or loose feet. Soft shell retention, drag,
button feel, magnetic hold, charging and heat still need physical checks.

[Parametric assembly](assembly.py) · [Combined CAD](compare.py) · [Case](casework.py) · [Hoops](hoops.py) · [Arch](arch.py) · [Build and evidence](notes/build.md)

OpenAI Codex Cloud · GPT-6 · provider OpenAI · reasoning effort unavailable.
The owner supplied the use case, placement measurements, physical feedback
and printer context. The [phone](../pixel_11_pro_xl/README.md),
[shell](../pixel_11_pro_xl_case/README.md) and [previous grip](../pixel_pocket/README.md)
retain their source and licence credits.
