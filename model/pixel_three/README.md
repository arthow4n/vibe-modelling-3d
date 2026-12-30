# Three pocket grips for the Pixel 11 Pro XL

**Current design** · [Arc, a fully printed grip with two integral pivots](../pixel_arc/README.md)

## Glide R3

**Archive · Declined before printing on 30 December 2026. Skip both
the corner and case.** R3 carried over the R2 steel pivot and added
M2 screws and nuts to keep the empty case together. Neither hardware
choice was approved or physically tested. The case rarely comes off.
What matters is a firm fit with the phone installed, a secure folding
ring and a swivel that moves freely. The replacement needs to print
in full on the Q2C with a 0.4 mm nozzle.

Only the [original Glide](#glide-print-feedback--2026-12-30) has a
reported print. Its loose fit and unsuitable filament axle remain
physical feedback. The R3 decision was a design review.

<details>
<summary>Archived R3 design, parts, setup and proposed tests</summary>

Six short screws held the proposed PETG back together with the screen
rim and dummy off. Four long screws released the rim separately. The
[R2 steel-pin grip](#glide-r2) could slide, swivel and fold flat in CAD.

[Take the case apart and use the ring](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r3.html#remove&play=use) ·
[Turn over the empty back](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r3.html#remove&at=500) ·
[Play all · Corner](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r3-b673eb2b685d.html#play=all) ·
[Play all · Case](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r3-b673eb2b685d.html#play=all&start=hoop) ·
[Inspect step · Slide in the nut](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r3-b673eb2b685d.html#view=coupon-trap-tr&sample=15) ·
[Fit, hardware and slicer evidence](notes/glide_r3.md)

| Back held together | Inside with the rim off | Lift from USB |
| --- | --- | --- |
| [![Ring and rest held in the back between the dummy and the screen rim](../../docs/images/three/glide-r3.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r3.html#remove&at=500) | [![Four corner nuts behind tabs on the green shield](../../docs/images/three/r3-inside.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r3.html#remove&at=400) | [![The hoop climbs the ramps while the six rear screws stay still](../../docs/images/three/r3-lift.webp)](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r3.html#lift&at=17&detail=1) |

### Hardware before printing

Match **M2 × 0.4** threads throughout. Measure length from **under** the
head. Check the actual hardware against these trial limits. Standard
production tolerances are wider. The quantities below are for one build.
Reuse sound sample hardware after inspection.

| Part | One corner | Whole case | Check |
| --- | ---: | ---: | --- |
| [M2 × 3 pan screw](https://www.accu.co.uk/phillips-pan-head-screws/65372-SIP-M2-3-A2) | 1 | 6 | Rear, 2.95–3.05 mm under head |
| [M2 × 10 pan screw](https://www.accu.co.uk/phillips-pan-head-screws/65366-SIP-M2-10-A2) | 1 | 4 | Front, 9.95–10.05 mm under head |
| [M2 thin square nut](https://www.lederer-online.com/fileadmin/users/redakteur/redakteur_upload/DIN562.pdf#page=1) | 2 | 10 | DIN 562 A2, 3.95–4.00 mm across flats, 1.10–1.20 mm thick, diagonal at least 5 mm |

- **Case fasteners** use A2 stainless DIN 7985 H Phillips pan heads,
  Ø3.70–4.00 mm, height 1.48–1.72 mm. Have a slim **hand PH1**
  screwdriver, calipers, a blunt centring probe, removable tape, a
  straightedge and a padded tray. Test each metal pair by hand first.
  Separate the lengths. A 4 mm rear screw can reach the glass.
  Skip washers, countersunk heads, hex nuts and power drivers. The
  sample and case joints need **no heat or glue**.
- **The R2 hinge is separate.** A complete one transfers as a unit.
  Building a new one needs one smooth solid **304 stainless 2 × 40 mm
  pin**, measured Ø1.99–2.01 × 39.95–40.05 mm, and **heat staking** of
  both PETG keeper posts. Use the [R2 stock and tool checks](#before-printing)
  and [staking sequence](#assemble-r2-off-the-case), including the
  supported, guided 2.45 mm flat tip and depth stop. Fold flat before
  heating, off the case. Without repeatable heads, stop at an unloaded
  hand-held dry fit. Never load a loose keeper or substitute filament.

### R3 print files

| Job | Print status | Matching files | QIDI Q2C PETG estimate |
| --- | --- | --- | --- |
| **Corner sample** | No | [Corner STEP](glide_r3_coupon.step) · [Source](glide_r3_coupon.py) | **2.54 g · 12 min 45 s**, three pieces |
| Case for a complete R2 swivel | No | [Case STEP](glide_r3_case.step) · [Source](glide_r3_case.py) | **48.10 g · 1 h 40 min 36 s**, tray, shield, rest and screen rim |
| Case with all printed hinge parts | No | [Full STEP](glide_r3_full.step) · [Source](glide_r3_full.py) | **57.02 g · 2 h 00 min 36 s**, seven pieces |
| Complete assembly | N/A | [Assembled STEP](glide_r3_assembled.step) · [Source](glide_r3_assembled.py) | **Inspect only.** Includes metal and formed heads. Dummy omitted. |

After the sample, choose **one** case job. Use the matching R3 tray,
shield, separate rest and rim together. Leave the old loose shield,
camera guard, rest and shell out. The grip folds to 2.70 mm above the
back, 16.10 mm overall including the screen lip.

Keep the STEP in millimetres as one multipart object, centred at 100%.
Print dry PETG by layer. Leave the tray outside down, the shield glass
side down and the rim screen side down. On the full bed the hinge parts
sit **inside** the rim, keeper posts up. Use a 0.4 mm nozzle, 0.20 mm
layers, four walls, 100% infill, no brim or support. The checked
profile uses 245 °C then 250 °C, bed 80 °C. Respect the filament's limits.
Orca suggested support inside small slots. Inspect those bridges closely.
[Toolpaths and STEP comparison](notes/glide_r3.md#what-orca-commanded)
use same-build meshes. Check your slicer's STEP import against the
[first-layer map](../../docs/images/three/r3-bed.png). The sample has
the tray on the left, the shield in the middle and the rim on the right.

### Try one corner

![Sections through the long front screw before and after removal, then through the separate short rear screw. The green tab blocks the purple square nut.](notes/r3_sections.svg)

1. **Look under the ledges.** This is the upper right as seen from the
   back. Keep the larger tray piece inside up. Reject curl, split walls,
   loose bridges, crushed holes or strings that obstruct the nut slot.
   The nut should enter the wide opening flat and slide **out towards
   the corner**, under the ledge. Centre the hole by sight. Pushing
   straight through the screw hole is blocked.
2. **Close the back.** Put the other nut in the square recess on the
   smooth side of the shield. Centre it and hold it with removable tape.
   Lower the shield, smooth side up. Its raised tab closes the first
   nut's entry. Pinch the stack flat. Fit the **3 mm** screw from the
   back. Start with fingers and use the hand driver just to seat it.
   Remove the tape. Check that the nut and tip sit below the smooth
   surface with a straightedge. Stop if anything is proud or spins.
3. **Fit and remove the rim.** Set it flat, screw recess facing out.
   Centre the trapped nut gently with the probe. Start the **10 mm**
   screw from the front. Aim for at least two smooth turns in the
   thread before seating. Never use a screw to pull misaligned parts
   together. Check the head is recessed. Undo only the long screw.
   Lift the rim. Invert over the tray. The nut may shift slightly but
   must stay behind the tab. Refit five times. Stop for a stripped
   thread, pinched seam, slipping nut, widening gap or whitening.

The corner checks the two fastenings and bridge quality. It cannot
check long-part shrinkage, shield bow, swivel freedom or phone fit.

### Assemble and remove the case

1. **Check the back empty first.** Lay the tray inside up over a gap
   deep enough for the raised loop. Slide in all four corner nuts.
   Install the checked R2 swivel upright from inside, fold towards
   USB. Drop the rest through its opening, wider foot inside.
   Stay level and support the loose pieces.
2. **Keep the six short screws in for ordinary use.** Tape the six
   nuts into the shield as above. Lower it over the rest and flange.
   Align the camera surround, locating posts and four corner tabs.
   Pinch it flat. Start the middle pair first, then alternate opposite
   ends. Seat evenly by hand. Remove all tape. Check every recess,
   seam and screw. Draw a fine witness line across each head and its
   fixed seat. Never clamp out the swivel's running clearance.
3. **Try the empty back over padding.** Turn it over and back slowly.
   Check the corner nuts, rest, shield and grip stay in place without
   the dummy. Fold, slide and turn the ring in both directions. The
   carrier should turn freely through 360° without moving any screw.
   A small tick from a captive corner nut is possible with the rim off.
   Stop for a moving witness line, binding, a loose rest, a lifted
   panel or loss of a nut. Do not mask a fault with glue.
4. **Fit a smooth, measured [dummy](../pixel_11_pro_xl/README.md)**,
   nominally 162.7 × 76.5 × 8.5 mm with the camera and buttons.
   Lower it straight in, screen up. Check both ends, button access and
   the island. Lay the rim on without bending it. Centre the nuts.
   Start the four long screws diagonally in pairs. Seat lightly and
   mark each head. Reject a pinched dummy, a bowed lip or a rocking
   joint. The reference shape and actual printed fit are uncertain.
5. **To take the case off**, support it screen up with the hoop folded.
   Use the PH1 to undo **only the four front screws**. Set them aside.
   Lift the rim straight up, then lift the dummy clear of the keys and
   island. Check the empty back as in step 3. Repeat removal and
   refitting ten times over a padded tray, checking every mark.
6. **To replace the grip deliberately**, remove the dummy first.
   Keep the tray level and inside up. Tape over the six rear nut wells.
   Pinch both layers and use the PH1 from below to undo all six
   [short rear screws](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r3-b673eb2b685d.html#view=back-br&sample=22).
   Lift the [shield](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r3-b673eb2b685d.html#view=shield&sample=24)
   and collect all four loose corner nuts. Lift out the rest. Raise the
   hoop and push the [complete swivel](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r3-b673eb2b685d.html#view=mount&sample=41)
   towards the inside. Drag each assembly slider backwards for removal.
   The R2 keeper stays staked. Do not drive the pin through a stop.

### Test R3 over padding

- Record the revision, material, settings, hardware measurements and
  baseline close-ups. Check both keeper heads, stop action, seam
  gaps and marks. Try 50 slow lift, turn, return and fold cycles
  while supported, then ten one-handed starts. Brace the dummy.
  Slide low from USB, curl under the loop and take both edges before
  lifting. Take the weight back on the support before withdrawing
  your finger. Return the hoop towards USB and check flatness.
- Only if unchanged, mechanically secure ballast **inside a dummy**
  to make the **entire assembly 300 g**. Weigh it. Put thick padding
  a few millimetres below. Use an independent slack catch on the
  dummy, clear of the joint and rim. If that cannot be arranged,
  keep the assembly supported. Use a wide soft strap in the upright
  hoop and a scale, with fingers and face clear. Lift just clear at
  about 2.94 N for ten seconds. Lower gently and inspect. Repeat up
  to five times. No drops, swinging, extra load or shock.
- Recheck empty, refitted and after a day. Stop for a changed mark,
  new play, edge lift, fretting dust, whitening, crack, distorted
  post, end drift or added drag. Record the first part to move and
  the cycle. A successful trial cannot establish fatigue life, screw
  security or safe phone use. Keep the case off wireless chargers.
  A flat 56 mm disc checks seating only. Magnetic hold is unknown.

</details>

## Glide R2

**Archive · Skip this steel-pin proposal.** No R2 print or physical
test has been reported. The pivot and staking setup are outside the
approved materials and tools for this case.

<details>
<summary>Archived R2 grip, parts, setup and proposed tests</summary>

**Use a dummy only.** The owner [rejected the original filament axle](#glide-print-feedback--2026-12-30).
R2 traps a smooth **2 × 40 mm steel pin** inside the swivel. A blind pocket
stops it on the left. A keyed PETG insert closes the right. The pin can
still slide 3.6 mm to lift the hoop. Fold it flat for a 2.7 mm projection
above the case back.

There is **no R2 print or strength result**. Loose case parts are a separate
unresolved problem. Keep the phone out, even if the new hinge works. Bow
and Span still use filament axles. Neither has a reported failure or a
basis for carrying a phone.

[Watch R2 in use](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#lift&play=use) ·
[Compare pin drift](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#walk) ·
[Play the rigid trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r2-c7558ab188c4.html#play=all&start=trial-hoop) ·
[Inspect the keeper step](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r2-c7558ab188c4.html#view=trial-keeper&sample=20) ·
[Load calculations](notes/glide_r2.md) · [Dummy test](#test-r2-over-padding)

Start with the **[six-part trial STEP](glide_r2_trial.step)** for a rigid
dummy frame and the complete hinge. The three-part hinge saves plastic
if you already have the original frame, rest and shield.

| R2 job | Print status | Matching files | QIDI Q2C estimate and purpose |
| --- | --- | --- | --- |
| **Rigid trial** | Unknown | [Trial STEP](glide_r2_trial.step) · [Source](glide_r2_trial.py) | **34.74 g · 1 h 04 min**. All six PETG parts. Start here for a backed test. |
| Hinge only | Unknown | [Hinge STEP](glide_r2_hinge.step) · [Source](glide_r2_hinge.py) | **8.98 g · 21 min**. Carrier, hoop and keeper. Reuse an undamaged original two-dot frame, rest and shield. |
| Grip | Unknown | [Grip STEP](glide_r2_grip.step) · [Source](glide_r2_grip.py) | **14.01 g · 31 min**. Hinge plus rest and shield. Supply your own original trial frame. |
| Complete R2 in the original shell | Unknown | [Assembled STEP](glide_r2_assembled.step) · [Source](glide_r2_assembled.py) | **Inspect only.** Includes the metal pin and finished heads. The [shell job](glide_case.step) is unchanged. No new case fit claim. |

Choose **one** print job. The hardware is separate. Replace all three
hinge parts together. The old hoop, carrier and 42 mm pin do not belong
in R2. [Play all case steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r2-c7558ab188c4.html#play=all)
to inspect the existing interface. The guard and brake pads need flex.

![An unbacked R1 pin moved 5 mm right leaves the left cheek. The R2 pin stops after 0.25 mm. A side section shows the two headed posts.](notes/r2_sections.svg)

The drawing compares the loose swivels at the same scale. Orange is the
pin. The upper view shows a possible escape path in CAD. The owner did
not report the pin sliding out.

### Before printing

- Have **one straight, smooth solid 304 stainless pin** ready. Check
  diameter **1.99–2.01 mm** along the length and finished length
  **39.95–40.05 mm** including both ends. Use a straight measured dowel
  or cut rod finished square and deburred. Keep each end break within
  0.35 mm along the shaft. Check for roll, burrs, grooves and raised cut
  edges. Reject bent, threaded or unknown stock. [Hardware examples and limits](notes/glide_r2.md#why-this-joint).
- The keeper needs **two heat-formed heads**. Have a temperature-controlled
  staking tool with a small flat tip, a stable perpendicular guide, depth
  stop and a flat backing fixture. If you cannot form repeatable heads,
  limit the test to a hand-held dry fit. Never load a loose keeper.
  For practice, isolate the upright keeper from a second copy of the
  hinge STEP. Preserve its orientation and inspect that new slice
  separately. The estimates above apply to the supplied groups only.
- Keep the supplied STEP as one multipart object in millimetres. Centre
  the group without changing the layout. Leave the broad flange down,
  the hoop's flat face down and the small keeper posts up. Use dry PETG,
  Q2C 0.4 mm nozzle, 0.20 mm layers, four walls, 100% infill, by layer,
  no brim or supports. The checked profile uses 245 °C then 250 °C
  and an 80 °C bed. Follow the filament maker's limits.
  [Review the slot bridges, small posts and actual Orca paths](notes/glide_r2.md#q2c-paths).

### Assemble R2 off the case

| [Insert the pin](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r2-c7558ab188c4.html#view=trial-pin&sample=15) | [Close from behind](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#fit&at=2) | [Fold flat before forming](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r2.html#fit&at=4) |
| --- | --- | --- |
| ![Orange dowel entering the right cheek with the hoop upright](../../docs/images/three/r2-pin.webp) | ![Red keeper entering from the underside of the carrier](../../docs/images/three/r2-stop.webp) | ![Purple clearance gauge over one red head with the hoop folded](../../docs/images/three/r2-heads.webp) |

1. **Check the channels.** Clear loose strings. Reject split or sagging
   slot roofs, bent posts or a lifted flange. Check the carrier in the
   empty frame. The old overhanging pad corners are already trimmed in
   R2. Never file the stop, bearing, ramps or flange to make them fit.
   Pass the pin through the hoop alone. Try both ends of the carrier
   slots without the hoop. The pin must slide and turn freely.
2. **Check capture before closing the bearing.** With just the pin in
   the carrier, insert the keeper from behind and hold it flush in its
   seat. Leave the centre of the pin exposed. Nudge it left and right
   at both ends of the slot. Look for two distinct stops and a little
   end play, nominally 0.50 mm total with the keeper fixed. Neither end
   should leave a cheek. Stop for binding, a loose stop or a lifting
   keeper. Remove the keeper and pin.
3. **Fit the hoop.** Face the ramps towards you. Rest the flange on a
   flat support. Lower the hoop upright with the bore at the near end
   of both slots. Feed the pin from the **right** to the blind left
   pocket. It must clear the keeper socket. Support the flange over a
   gap. Push both straight posts through from the back. Seat the wide
   ears. Hold the keeper in place and try several slow open, slide,
   close and return strokes. Check that the heels rise together.
   Withdraw the keeper from behind if anything catches.
4. **Practise before staking.** Use a spare keeper on a heat-safe fixture
   with the same support and post projection. Support the installed key
   against a flat anvil under its ears. Its base sits **0.15 mm inside**
   the back face, so pack that recess without lifting the flange. The
   1.4 mm posts should project about **1.54 mm above the floors** of the
   two 2.70 mm recesses. Stop if the posts do not seat equally.
5. **Fold the hoop all the way down.** A wider tool shank can hit an
   upright hoop. Off the case, on a ventilated bench, follow the tool's
   heat and burn precautions. Use no flame. Centre both posts in their
   recesses. Check the flat **2.45 mm** tip cold over each recess.
   The [tool envelope](notes/glide_r2.md#assembly-and-motion) leaves only
   0.125 mm radial room. Stop if the tool touches the wall. Soften just
   the projecting PETG. Press straight down to form a head about
   **2.34 mm across and 0.55 mm high**. Keep the key backed until
   cool. Repeat for the second post. Temperature, force and dwell need
   practice on this print.
6. **Check cold.** Look closely at both heads. Aim for round, centred
   discs **2.34 mm across and 0.23 mm below the face**, bearing on
   both sides of each post. The two tiny inward-facing corners of each
   hole may still show. A [tall, narrow head](notes/glide_r2.md#axial-retention)
   can sit below the face and miss most of the seat. Reject that, a split,
   a thin crescent, a loose key, distortion or a proud head.
   Check the motion again. Raise the hoop, pass the swivel through
   the two-dot frame from the dotted side and seat the flange. The hoop
   folds towards the large well. Seat the oblong rest in the small opening,
   wide foot inside. Fit the flat shield and its shaped apron from behind.

![Look down on each head and check its height. Gold shows contact with the carrier. Reject a tall, narrow head even if it is recessed.](notes/r2_heads.svg)

For release, support the dummy and take the weight with your hand. Slide
your finger out. Guide the heels down the ramps towards USB and check
with a straightedge that the rim lies flat. To remove the whole module,
back it with your hand, remove the dummy, shield and rest, then push the
raised grip out towards the inside. Keep it together. Both heads are
permanent. Retire a damaged hinge. Do not drive the pin through a stop.

### Test R2 over padding

These are proposed screening steps for one build. Stop at the first
change. A pass cannot qualify the grip for carrying or arresting a fall.

1. **Record a baseline.** Photograph both heads, the back of the key,
   slot roofs, heels and flange beside a scale. Mark the key-to-carrier
   seam. Record the stock size, print job, material, settings, ease of
   travel and any side play. Over a tray, turn the loose module each way
   and check that the keeper stays seated without the shield.
2. **Fit a rigid dummy.** Use a smooth board about **81 × 167 × 10 mm**.
   Start the frame 4 mm above the USB end. Fill that gap with 3.4 mm of
   card and tape the join smooth. Keep the back flat on the shield. For
   a load check mechanically secure the frame edges to the board, clear
   of the swivel and the full flange. Tape alone is for handling trials.
   Secure ballast to make the **entire moving assembly 300 g**, including
   clamps. Weigh it. Put thick padding just below it and add an independent
   slack catch to the board so it can move only a few millimetres.
3. **Exercise the motion.** Keep the dummy supported. Make 50 slow
   lift, turn, return and fold cycles. Then try ten blind starts with
   one hand from USB, including slightly off-centre strokes. Slide low,
   catch the outer edge, then curl under. Take both sides of the dummy
   before lifting. Record misses, pinches, one heel moving first or the
   swivel turning instead. Stop before levering a jam. Try the flat
   56 mm disc at several turns as a seating gauge only.
4. **Test the joint separately.** Keep fingers and faces clear. Put a
   soft wide webbing loop around the middle of the upright hoop. With
   a force scale, pull slowly perpendicular to the back, letting the
   hinge align. Raise the dummy just clear of its support for 10 seconds
   at about **2.94 N**. Lower it gently. Repeat five times. Try the
   strap a little off centre on both sides at the same load. Watch the
   hoop, flange and fixture separately. No drops, swinging or shock.
5. **Inspect and repeat.** If unchanged, work up to 500 unloaded cycles
   and 100 gentle centred 300 g pickups in batches. Check after each 25
   pickups. Unmount and inspect the free module as well.
6. **With a controlled fixture only**, restrain the board on the padded
   bench. Pull slowly to **3 N** with the scale, first straight out,
   then about 15° towards each pin end in turn. That gives about 0.78 N
   sideways at the hoop. Let it align freely. Watch for rocking, a
   lifting key or a cheek opening. This checks skew handling. It cannot
   isolate the force on the hidden pin. If unchanged, pull straight out
   again at **3, 6, then 9 N**, 10 seconds each. Lower to zero and
   inspect between pulls. Do not add 9 N to the hanging weight. Recheck
   play, return and the witness marks after a day.
7. **Stop and retire** for whitening, cracking, wear dust, any change
   in key seating or end restraint, bent metal, a raised edge, added
   play or drag, or any opening of the fixture. Record the first load,
   direction and cycle where it happened. Distinguish frame lift from
   a pin or bearing change. A hidden pin cannot be cleared by a visual
   check alone. A rigid frame cannot establish flexible case retention.

Keep metal away from wireless charging. **Remove the entire case and
grip before charging wirelessly.** [Limits and sources](notes/glide_r2.md#handling-and-accessories).

</details>

## Earlier three-grip comparison

**Archive only. Keep the filament joints unloaded.** The following
comparison, files and assembly order describe the earlier parts. The
[printed Glide report](#glide-print-feedback--2026-12-30) supersedes the
old advice. The [R2](#glide-r2) and [R3](#glide-r3) proposals are archived too.

<details>
<summary>Original pickups, filament axles, sample layout and case files</summary>

## Which grip to try

[Turn all four cases](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#compare) ·
[See the folded thicknesses](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#compare&look=side) ·
[See where the finger touches](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=glide&at=16)

![Existing broad plate, Bow, Glide and Span folded and part open, rendered from the models at matching scales within each row](backs.webp)

- **Broad plate** is the [earlier folding ring](../pixel_pocket/README.md).
  It is thinnest at the grip, 14.76 mm. A high finger can pass straight over
  the plate. It has [its own two print jobs](../pixel_pocket/README.md#print-these-plates)
  and is separate from the comparison print.
- **Bow** has one fixed hinge. Push directly on the rounded hoop
  above a shallow hollow. Try it for the simplest joint.
- **Glide** slides the hoop forward. Two followers ride up ramps.
  Two fixed supports give a centred 56 mm disc a flat place to land.
  A backwards start is difficult.
- **Span** opens from either end. Push the sleeve to slide the nearer
  feet along their tracks and raise the arch. The sleeve can turn as the
  finger passes underneath. If drag is low, a push against the curved
  shoulder can steer the opening.

[First contact and effort](notes/start.md) · [Compare starts and load paths](notes/design.md)

## Interactive reviews

- **Bow** · [Turn and fold](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#case&v=bow) · [First contact](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=bow) · [High finger](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=bow&path=high) · [Assemble](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#build&v=bow) · [Rocking disc](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#mount&v=bow)
- **Glide** · [Turn and fold](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#case&v=glide) · [Diagonal](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=glide&path=diagonal) · [Turn and retry](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=glide&path=sweep&at=37&look=rear) · [Assemble](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#build&v=glide) · [Hold for a photo](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#hold&v=glide&at=20&look=landscape)
- **Span** · [Turn and fold](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#case&v=span) · [Reversed](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=span&path=reverse) · [Turn against a shoulder](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#cut&v=span&path=skew&at=20) · [Assemble](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#build&v=span) · [Studs and rails](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#joint&v=span)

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

Choose **trial** for the rigid frame and dummy or **case** for the
flexible shell. Use the same PETG grip in both.

- **Bow** · [Play trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html#play=all&start=trial-hoop) · [Play case](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html#play=all) · [Inspect steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html)
- **Glide** · [Play trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#play=all&start=trial-hoop) · [Play case](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#play=all) · [Inspect steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html)
- **Span** · [Play trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html#play=all&start=trial-inner_l) · [Play case](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html#play=all) · [Inspect steps](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html)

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
Use the 270 × 270 mm bed,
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

For Bow and Glide the snapshots under the **Parts** tab show the
hoop flat for pinning. In the walkthroughs the hoop is upright for
pinning and entry. Either way, use the same end of the slots on Glide
and centre both pin ends before mounting.

### 1 · Bow

Use the one-dot frame and the 42 mm pin. [Play the Bow trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html#play=all&start=trial-hoop)

1. Set the carrier on its broad flange. Put the shorter end of the central
   opening towards you. Lay the loop across the centre with its plain
   outside face up and its curved end over the opening towards you.
2. Feed a 42 mm pin through one cheek, the loop and the other cheek. Centre
   both ends just inside the rim. Check that the loop swings past upright.

<a id="glide-fit"></a>

### 2 · Glide

Use the two-dot frame and a 42 mm pin. [Play the Glide trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#play=all&start=trial-hoop)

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
2. With the loop closed, thread a 42 mm pin at the end of the slots
   closest to you. Centre it. Push the whole loop away from you. Both heels
   should climb together. The axle can slide 3.6 mm. Check that folding back
   down sends it home without pinching or binding. If it hangs up, try a
   light pull towards the free end while closing. Stop if it catches.
3. Lay a straightedge over the folded hoop and fixed pad. Check for a
   proud edge or rock. Repeat after mounting, including the oblong rest.

### 3 · Span

Use the three-dot frame and the 47 mm pin. [Play the Span trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html#play=all&start=trial-inner_l)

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

Each **trial** includes a rigid frame and the grip parts. After a successful
trial, transfer the grip to the flexible case. Choose **grip only** if
you already have a frame or want a second set. All files use millimetres.

The [PETG estimates](notes/build.md) are from OrcaSlicer on a QIDI Q2C.
The TPU 95A cases and camera guards are CAD only. The new sockets
have no TPU slice or physical fit check.

### Bow files

The trial includes the grip and frame. [Fit the hoop](#1--bow) · [Play the trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-bow-4dfd78ae4109.html#play=all&start=trial-hoop)

- **PETG trial** · [STEP](bow_trial.step) · [Source](bow_trial.py) · 26.71 g, 49 min. Add a 42 mm pin of 1.75 mm PETG filament.
- PETG grip only · [STEP](bow.step) · [Source](bow.py)
- TPU case and guard · [STEP](bow_case.step) · [Source](bow_case.py)
- [Inspect the assembled Bow](bow_assembled.step) · Reference only.

### Glide files

The trial includes the grip and frame. [Dry fit the bare carrier before pinning](#glide-fit) · [Play the trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-23c9e596ca3b.html#play=all&start=trial-hoop)

- **PETG trial** · [STEP](glide_trial.step) · [Source](glide_trial.py) · 34.74 g, 1 h 02 min. Add a 42 mm pin of 1.75 mm PETG filament.
- PETG grip only · [STEP](glide.step) · [Source](glide.py)
- TPU case and guard · [STEP](glide_case.step) · [Source](glide_case.py)
- [Inspect the assembled Glide](glide_assembled.step) · Reference only.

### Span files

The trial includes the grip and frame. [Fit the links and sleeve](#3--span) · [Play the trial](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-span-329680e188e2.html#play=all&start=trial-inner_l)

- **PETG trial** · [STEP](span_trial.step) · [Source](span_trial.py) · 30.17 g, 1 h 01 min. Add a 47 mm pin of 1.75 mm PETG filament.
- PETG grip only · [STEP](span.step) · [Source](span.py)
- TPU case and guard · [STEP](span_case.step) · [Source](span_case.py)
- [Inspect the assembled Span](span_assembled.step) · Reference only.

### Fit the flexible case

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

- **Bow** · Does the raised edge catch under cloth without snagging?
- **Glide** · Do both cams lift together and does the slider return?
- **Span** · Can the finger get far enough through from either side?

Check a flat disc over the centre with the grip folded at different
angles. Tap the edges for rocking. This tests seating only. Keep the
dummy for repeated pulls, twisting and wear. Stop at whitening, cracks,
pin migration, a lifting rim or loose feet. Soft shell retention, drag,
button feel, magnetic hold, charging and heat still need physical checks.

</details>

## Glide print feedback · 2026-12-30

The owner reported printing Glide and reviewing its assembly instructions.
The assembled printed parts fit too loosely to stay together reliably.
They may come apart when the case is removed; whether removal actually
caused separation is not established. The owner judged the specified
1.75 mm filament axle too unstable for a phone ring. No axle fracture or
load test was reported. Do not rely on it to support a real phone.

| Item | Print status | Files | Observation |
| --- | --- | --- | --- |
| Glide trial | Unknown | [glide_trial.step](glide_trial.step) | No separate trial reported. |
| Glide case and grip | Yes (Glide print reported; exact parts and revision not confirmed) | [glide_case.step](glide_case.step), [glide.step](glide.step) | Loose assembled fit; filament axle rejected for carrying. |
| Bow and Span trials and complete cases | Unknown | [Individual files](#individual-jobs) | No separate print reports. Shared filament-pin assumption is a risk, not a reported failure. |

The earlier intended material was PETG for the case and grip; the actual
print material, orientation, settings and file hash were not confirmed.
The assembly design reviewed used a 42 mm length of 1.75 mm PETG filament
as the Glide axle. These observations concern assembly and intended
retention, not measured strength, fatigue, or comfort.

The [later review](#glide-r3) clarified that separation during removal
is acceptable. Test for looseness with the case installed. Do not
repeat the original print unchanged.

## Credits and checks

[Glide R3 geometry](retention.py) · [Assembly guide](glide_r3_guide.py) ·
[Design and checks](notes/glide_r3.md) · [Q2C records](notes/glide_r3_beds.json)

R3 was developed in OpenAI Codex Cloud with GPT-6 by OpenAI. Reasoning
effort is unavailable. The owner supplied the printed-fit report, use
requirements and PETG preference. R3 retains the R2 hinge, phone
reference, shared player and existing hand study. Hardware is modelled
from dimensions. No supplier meshes are included.

[Glide R2 geometry](steel.py) · [Assembly guide](glide_r2_guide.py) ·
[Design, research and checks](notes/glide_r2.md) · [Q2C records](notes/glide_r2_beds.json)

The R2 joint and checks were developed in OpenAI Codex Cloud with GPT-6
by OpenAI. Reasoning effort is unavailable. The owner supplied the print
feedback and PETG preference. The grip keeps the earlier folding path,
hand study, reference phone and case. The hardware references in the
design notes supplied dimensions and examples, no imported parts.

### Earlier comparison

[Parametric assembly](assembly.py) · [Combined CAD](compare.py) · [Case](casework.py) · [Hoops](hoops.py) · [Arch](arch.py) · [Build and evidence](notes/build.md)

OpenAI Codex Cloud · GPT-6 · provider OpenAI · reasoning effort unavailable.
The owner supplied the use case, placement measurements, physical feedback
and printer context. The [phone](../pixel_11_pro_xl/README.md),
[shell](../pixel_11_pro_xl_case/README.md) and [previous grip](../pixel_pocket/README.md)
retain their source and licence credits.
