# Glide R3 · What holds the empty back together?

**Archive · Declined before printing.** [Review decision](../README.md#glide-r3).
Skip this build. The instructions below document the proposal.

[Print and fit one corner](../README.md#glide-r3) ·
[Take the case apart](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r3.html#remove&play=use) ·
[Try a blocked shortcut](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r3-b673eb2b685d.html#view=coupon-trap-tr-trial&sample=16) ·
[Q2C evidence](#what-orca-commanded) · [Test over padding](../README.md#test-r3-over-padding)

R3 keeps the [R2 steel-pin swivel](glide_r2.md#keep-this-interface-for-the-next-case-trial)
and gives the case two independent sets of fasteners. The back is a
complete module before the dummy goes in. The finger loop turns on a
plain circular bearing. Nothing on that bearing unscrews. To take the
dummy out, remove four screws **from the screen side**. To remove the
swivel too, undo another six **from the back**. It costs ten small
machine screws, ten thin nuts and a hand tool. **No print or service
test has been reported for R3.** The comparison uses the [integrated
R2 revision](https://github.com/arthow4n/vibe-modelling-3d/commit/5ea43dcfc72b09244d3c93c75c0a2786f35321f3).

![R2 at left, R3 at right, same scale, folded. Six heads surround the R3 grip, with squarer corners, open keys and two webs at the USB end.](../../../docs/images/three/r3-pair.webp)

## What the loose print tells us

The [owner's report](../README.md#glide-print-feedback--2026-12-30)
establishes an assembly that felt too loose to hold itself together.
The case coming apart during removal was a concern. There is no
confirmed separation event, identified loose joint, material, slice,
revision hash or print measurement. PETG was intended. The earlier
[case notes](build.md#what-the-backing-changes) call for a soft TPU
shell and trim around rigid PETG parts. The PETG trial instead has an
open, rigid frame meant to be backed by a board. Neither tells us
which version was printed.

Dimensions below are nominal CAD in mm. Look at the back, camera up.
The rear glass is Z = 0, +Z points out, +Y points to the camera. The
centre of the bearing is (0, −19.20). The old [pocket and inserts](../casework.py)
and [fitting check](../retention_fit.py) explain how looseness can
persist even on an accurate printer.

| Interface | Before R3 | R3 |
| --- | --- | --- |
| Moving flange | Radius 27.40 in 27.70, boss 21.80 in 22.04. A 1.40 flange in 1.56 has 0.16 axial play. The shoulder catches outward pull with 5.36 overlap before rounds. It leaves the inside open. | Same bearing dimensions and hard stops. A bolted shield closes the inside. The flange carries pull at any swivel angle. |
| Drag on flange | Three soft pads bite 0.10 radially. The rigid frame omits them. The 0.325 mm³ interference in the case is deliberate. Friction cannot close the open side. | Omit the pads in rigid PETG. Keep free rotation. A skewed pickup can turn the hoop away. |
| Separate rest | 0.27 per side. Foot 0.94 in a 1.12 rebate gives 0.18 axial space. No return ledge. | 0.18 per side. A 0.80 foot from Z 1.20 to 2.00 seats between the shield and tray. No intended axial gap. The outside still reaches Z 6.10. |
| Flat shield and approach ramp | The 0.40 film has an apron with 0.35 per side and 0.17 depth spare in a 0.57 recess. Its shape keys direction. It can lift out towards the glass. | A 1.20 panel surrounds the unchanged 0.40 running floor and approach. Six raised posts locate the panel. Six threaded ties retain it. |
| Camera and screen | The 0.55 projecting camera bead crosses the screen lip. The [R2 rigid checks](glide_r2.md#assembly-and-motion) measured 44.24 mm³ overlap tilted and 82.02 straight. The old 1.44 screen bite, 0.05 side gap and 0.76 button skin assume flex. | The camera surround grows from the shield. The whole screen rim comes off. A 1.85 lip, 0.25 side gap, 0.30 axial gap and open key windows avoid stretching the shell over the dummy. |

**Control.** Pull the old rest and shield towards the glass with the
backing removed. Both clear the old shell and trial at eight offsets
from 0.02 to 6.2. With the shield out, the upright swivel can follow
through the rigid frame. Narrowing the side gaps could reduce shake but
leaves that exit open. R3 makes the interior barrier a structural part.
The corners are squarer to fit the nuts. Width 80.60, height 166.80
and folded thickness 16.10 remain compact. The new rear heads stand
1.72 above the deck, 0.98 below the folded grip and rest.

## Why these joints

- [GILD design's two-piece phone case](https://www.gilddesign.com/pdf/galaxy.pdf#page=2)
  uses bolts, a correctly fitted tool and a final check. The metal
  product gives an assembly precedent. Its strength and tightening
  practice cannot be transferred to printed plastic. A clipped inner
  frame and flexible skin are another familiar construction, as in
  [OtterBox removal instructions](https://www.otterbox.com/blogs/explore-otterbox/how-to-take-off-a-phone-case).
  Thin repeated PETG snaps near the openings would need a deformation
  and wear trial. A through screw and nut make both seats inspectable.
- A tighter interference fit or a compliant TPU surround still leaves
  the shield dependent on the phone. A central threaded collar or bayonet
  would add a possible release axis under repeated swivelling. A separate
  lock would then be needed. The peripheral screws stay outside the grip.
  M3 hardware takes too much of these corners. Heat-set inserts add hot
  operations and need more depth around the glass. Printed threads make
  repeated refitting sensitive to bead quality.
- A permanent bond could reduce part count if the back never needs to
  open. It would complicate grip replacement. An uncontrolled bond line
  changes the axial stack and squeeze-out could enter the bearing. No
  adhesive, primer or cure has been qualified here. Keep the trial dry.
  Use tape only while centring the loose rear nuts, as in
  [Prusa's kit practice](https://help.prusa3d.com/wp-content/uploads/generated/original-prusa-mini-kit-assembly_1215_en_2025-03-25.pdf#page=13).
- [Prusa on PETG](https://help.prusa3d.com/article/petg_2059) and
  [flexible materials](https://help.prusa3d.com/article/flexible-materials_2057)
  explain why stringing, bridge sag and fitting effort need separate
  checks. The split removes the need to flex a deep PETG lip over the
  body. It does not remove print variation. [Prusa's design guidance](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135)
  also recommends testing fits in their intended orientation.

## The fastenings in section

![Same-scale cuts through one corner. A front screw leaves a trapped square nut. The adjacent rear screw keeps the shield and tab in place.](r3_sections.svg)

[Move both sections](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r3.html#remove&at=13&detail=1) ·
[Look through the open slot](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r3-b673eb2b685d.html#view=coupon-trap-tr&sample=15)

**Short screws.** A pan head bears against the tray at Z 3.40.
A square nut loads the back of a shield post at Z 1.60. The nominal
grip is 1.80. A 3 mm screw reaches 1.20 into the nut and ends 0.40
short of the glass. With the stack held flat, the screw head cannot
pass through the tray. The nut cannot pass through the post. The screw
keeps the nut in its open, glass-side recess. A protruding tip or
tilted nut would be a scratch hazard. Check with a straightedge every time.

**Long screws.** The screw axes are at X = ±36.321, Y = ±79.421.
Each Ø4.56 head pocket ends at Z −8.00. The rim meets the tray at
−2.20. The corner nut slides **5.45** towards the outside under a ledge,
through a 4.44 wide slot between Z 0.60 and 2.20. With the nut drawn
against the ledge, a 10 mm screw reaches 1.40 beyond the seat at
Z 0.60, passes a 1.20 nut and stops 0.60 short of the roof at Z 2.60.
At the far wall of the slot the first 0.40 of advance takes up slack.
The rim lifts off when the four long screws are removed.

**Where the nut goes.** The nut starts flat in a wide opening. At the
target, in local radial coordinates, the 4 mm square spans 12.95–16.95.
The closed end is at 17.17. A shield tab reaches 12.68, leaving 0.27
for movement towards the entry. Above the tab there is 0.20 of free
height. Along its sides the free strips are 0.32 wide. Neither can
pass a selected 1.10–1.20 thick nut. The slot is too shallow to stand
a 4 mm square on edge. The ledge has a stepped Ø2.48 pilot. The tab
retains the nut when the front screw is gone. It cannot stop minor
rattle, centring error or thread damage.

**Standard parts.** The [3 mm](https://www.accu.co.uk/phillips-pan-head-screws/65372-SIP-M2-3-A2)
and [10 mm](https://www.accu.co.uk/phillips-pan-head-screws/65366-SIP-M2-10-A2)
DIN 7985 H references specify M2 × 0.4, PH1, Ø3.70–4.00 and head
height 1.48–1.72. Their lengths allow ±0.20 and ±0.25. [DIN 562
M2 square nuts](https://www.westfieldfasteners.co.uk/Standards/Nut-SqThin-M.pdf#page=2)
can range from 3.70 to 4.00 across flats and 0.80 to 1.20 thick.
[An A2 example](https://fastenerwholesale.com/m2-0-4-hgt-1-2mm-af-4mm-din-562-metric-thin-square-nuts-a2-stainless-steel/)
illustrates the nominal size. Select the tighter [trial stock](../README.md#hardware-before-printing)
before relying on the numbers here. These are size references. No parts
were sourced or measured.

**Threads.** CAD uses touching Ø2 cylinders for assembly clearance.
Those cylinders alone would slide apart. For a separate engagement
check, [the fit script](../retention_fit.py) compares 60° flanks with
flat truncations using a helical phase of axial advance minus 0.40
times turns. Reference limits come from the [6g external](https://amesweb.info/Screws/metric-external-thread-dimensions-chart.aspx)
and [6H internal](https://amesweb.info/Screws/metric-internal-thread-dimensions-chart.aspx)
tables. Across 4,000 phases per pitch, matched rotation and advance
leave at least 0.0095 radial space in the tight profile. Moving straight
along Z first interferes at sampled slips of 0.006 and 0.051 in the
tight and loose profiles. Even the loose half-pitch mismatch produces
(1.886 − 1.679)/2 = 0.1035 radial interference. These are ideal reference
profiles. End chamfers, root shape, plating, incomplete turns, fit class
and strength require real parts. Count smooth engaged turns on the
coupon. Reject less than two or any binding.

The square socket blocks a nut from turning through 90°. A 4 mm square at 12°
intersects the wall. A sharp 3.95 square in a 4.44 slot first touches
at about 7.64° from aligned. Production nuts can have relieved corners.
Even the 5.00 minimum diagonal exceeds a 4.64 wide slot. Check for
spinning in the print. None of this stops a screw backing out.
[Plastic joint guidance from SPIROL](https://www.spirol.com/resources/white-papers/how-to-ensure-bolted-joint-integrity-when-using-a-compression-limiter-in-a-plastic-assembly/)
describes loss of clamp force as plastic relaxes. There is no
compression limiter, prevailing-torque lock or validated torque here.
Snug by hand, witness-mark the heads and stop at any change.

## Tolerance stack

[Dimensions](../retention.py) · [Sensitivity and statics](../retention_load.py)

**Location.** The middle left post is round, Ø8.20 in Ø8.64. The
middle right post has the same 0.22 radial clearance in a slot 0.50
longer along X. The other four sockets have 0.42 radial clearance.
These register the shield without requiring six exact centres.
The panel perimeter has 0.25 side clearance. The camera opening has
0.26 around the integral shroud. The running skirt has 0.40 to the
outer wall of its panel recess. The Ø2.48 screw pilots still limit
alignment to 0.24 per side with Ø2 shanks. A 3.95 nut free to settle
in the closed corner can be 0.295 off radially and 0.245 tangentially,
0.383 combined. **Centre it before starting a screw.**

The figures below are independent adverse changes in mm. Each printed
dimension in a row can vary by ±e. A negative result means interference.
These deliberately simple scenarios are neither measured calibration nor
a prediction that all errors take the same sign. The table keeps each
mating pair centred and all panel seams closed.

| Remaining space or reach | Nominal | e = 0.05 | e = 0.10 |
| --- | ---: | ---: | ---: |
| Boss to mouth, 0.24 − 2e radial | 0.24 | 0.14 | 0.04 |
| Flange to pocket, 0.30 − 2e radial | 0.30 | 0.20 | 0.10 |
| Rest side, 0.18 − 2e | 0.18 | 0.08 | −0.02 |
| Corner slot to 4 mm stock, 0.22 − e per side | 0.22 | 0.17 | 0.12 |
| Tab barrier above the slot, 1.10 − (0.20 + 2e) | 0.90 | 0.80 | 0.70 |
| Axial swivel, two effective surfaces, 0.16 − 2e | 0.16 | 0.06 | −0.04 |
| Axial swivel, three finished dimensions, 0.76 + 0.80 − 1.40 − 3e | 0.16 | 0.01 | −0.14 |
| Rest axial, 0.80 seat − 0.80 foot − 2e | 0 | −0.10 | −0.20 |
| Rear tip setback, 1.20 + 2.20 − 3.05 − 2e | 0.35 | 0.25 | 0.15 |
| Rear reach past the seat, 2.95 − (2.20 − 0.40) − 2e | 1.15 | 1.05 | 0.95 |
| Front tip to roof, 5.80 + 4.80 − 10.05 − 2e | 0.55 | 0.45 | 0.35 |
| Front reach past the ledge, 9.95 − (5.80 + 2.80) − 2e | 1.35 | 1.25 | 1.15 |

For the four screw rows the first column already uses the longest
or shortest selected screw. Cap engaged length at the actual nut
thickness and allow for end chamfers. For example, 0.95 gross rear
reach is only 2.375 pitches before end losses. Unsorted 3.20 mm stock
and two 0.10 short dimensions would put the rear tip at the glass.
With the nut all the way up the corner slot, engagement begins later.
A 1.10 nut has 0.50 travel before allowing for print variation.

**Measure the seam too.** The 0.76 above the tray-to-panel contact
plus the 0.80 drop to the shield floor gives the 1.56 chamber.
One high register on the shield, 1.20 rise into a 1.20 recess, can
prop open the seam by 2e. Each extra 0.10 of opening adds that much
to the axial gaps and subtracts it from rear thread reach and gate
overlap. At e = 0.10 an extra 0.20 of local opening reduces the
0.95 reach to **0.75**, less than two pitches even before chamfers.
That would fail the assembly test. A thick rest can have the same
effect. A low post leaves
the surrounding panel as the stop. Inspect at all six seats. Do not
crush the raised part to take out motion. The broad shield must seat
flat and the rest must stay quiet without dragging the flange.

Differential scale matters over a full part. A hypothetical 0.1%
difference gives 0.064 over the middle pair, 0.070 from the middle
to the top register on one side and 0.159 across a 158.84 corner span.
At 0.2% the last becomes 0.318. Two centred halves could share that
error. Locking one end first can leave the other beyond the 0.24 pilot
margin. This is why the sample cannot clear the whole fit or justify
blindly rescaling the bed. The [R2 steel pin stack](glide_r2.md#tolerance-and-escape)
also remains sensitive to slot, shaft and keeper tolerances.

## What can move and what can come out

[CAD checks](../retention_fit.py) · [First assembly](../retention_guide.py) ·
[Manual rotation](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r3.html#turn&at=95) ·
[Unbacked inspection](https://arthow4n.github.io/vibe-modelling-3d/reviews/glide-r3.html#remove&at=400)

1. **Closed.** Reimported the assembly STEP with 28 valid solids,
   including the pin and 20 case fasteners. Matched bounds, centres
   and volume to the native parts. Worst coordinate change was under
   0.000010 mm and worst volume fraction below 0.00000018. With the
   reference dummy added, all 406 pairs clear at the seated position
   with 0.00001 mm³ numerical overlap tolerance.
2. **Build.** The two [assembly routes](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-glide-r3-b673eb2b685d.html#play=all)
   start from loose parts. The sample passed six joins at 124 poses
   with 445 pair checks. The full sequence including the dummy passed
   28 joins at 594 poses with 9,410 pair checks. Each moving group
   includes its earlier joins. Other loose units stay on the bench.
   The straight insertion shortcut hits the ledge by up to 12.779 mm³
   even though its final pose fits. These are sampled paths.
   The hinge sequence inserts the raw keeper and checks the formed one.
   Forming, hand transfers, real thread starts and tightening are omitted.
3. **Undo the four long screws.** A PH1 access gauge with 2.10 radius
   at the front tip, 2.20 at the rear and 4 mm shank radius farther out
   clears by at least 0.18 front and 1.72 rear. A 4 mm rear screw hits
   the dummy by 1.885 mm³. A 12 mm front screw hits the roof by 2.513 mm³.
   The manual path follows 3½ turns at 0.40 pitch out of the seated
   corner nut and clears the pilot before parking the screws past the ends.
   It takes the rim 17 towards the screen, then 91 sideways. The dummy
   moves 24 towards the screen, then 91 the other way. The empty back
   fits between them throughout a half turn. The same poses in reverse
   reinstall it. Earlier translation samples check the openings. The
   stops catch a dummy driven 0.60 towards the fitted lip by 129.46 mm³.
4. **No phone, no rim, no long screws.** Forcing the rest 0.30 towards
   the glass or out through its opening hits by 141.03 or 46.88 mm³.
   The corresponding hub tests give 693.24 and 114.69 mm³. A 0.36
   lateral displacement of the hub, rest or shield in each cardinal
   direction hits the tray. The hub still clears at 0.24 in each direction.
   Forcing the shield 0.20 towards the glass hits each fixed rear nut by
   at least 1.216 mm³. Moving the short screws with it would drive their
   heads into the tray by at least 1.547 mm³ each. Flipping the shield
   end for end also fails.
5. **Leave the corner gates in.** At both axial extremes of every
   nut, forcing it 0.50 towards the entry meets the tab. Trying the
   other three directions meets the tray. The ledge and roof block
   axial loss. The open-gate control lets every nut reverse the 5.45
   slide and leave the well. Only a separate back teardown releases
   the panel, rest and upright swivel. Their reverse paths clear at
   the tested offsets. A real user still has to support the unfastened
   parts and keep the nuts flat.
6. **Off-centre.** Repeat at each corner with the shield 0.20 away
   from the nut along the diagonal. The panel still fits the tray.
   At each end of its 0.50 axial travel a sharp 3.95 × 1.10 nut
   clears the slot at 7° and hits the tray at 10°. Pushing it 0.55
   towards the entry meets the displaced tab by at least 0.176 mm³.
   The same displaced nut clears the tray with the tab removed.
   Shift the dummy 0.25 towards that corner, opposite the shield.
   It still fits. Moving it 0.60 towards the screen meets the
   fitted rim by at least 129.109 mm³. These checks test individual
   stops. They omit screw preload, loosened joints and part bending.

### Why swivelling does not unfasten the case

The R2 part files and travel law are unchanged. The grip load goes from
the hoop through the axle and cheeks into the flange and circular tray
shoulder. The keeper closes the shaft entry. It does not fasten any
part of the case. The circular shoulder has no lead, keyway or rotational
release. Tangential drag reacts on the tray and shield. A screw is
neither on the bearing axis nor engaged by any moving part.

- The CAD check expands the moving flange to radius 27.64, top Z 1.96,
  and the boss to 22.04 up to the 3.40 deck. These include the full
  0.24 lateral and 0.16 outward float. At and above the deck it uses a
  **35 mm radius cylinder** up to Z 40. The complete envelope clears
  all stationary parts at every swivel angle, allowing bearing contact.
  Extending just that 35 mm cylinder through the entire stack leaves
  3.327 to the nearest rear screw, 2.522 to a rear nut, 33.327 to a
  front screw and 32.920 to a corner nut. A control screw moved inside
  the swept region collides.
- To see why the cylinder covers folding, let r be distance from the
  pin towards USB in the flat loop, d be original Z minus 3.04, s the
  forward slide and θ the fold. Relative to the swivel centre,
  **Y = −2.40 + s − r cos θ + d sin θ** and
  **Z = 3.04 + r sin θ + d cos θ**. For r ≤ 8, including the −2.04
  heel, the radius is at most hypot(17.15, 2.4 + hypot(8, 3.06)),
  less than 21.80. The rounded heel and its sloped top stay above
  the film. For r > 8, Y starts negative and grows towards zero up to
  the 17.033° ramp end, while Z rises. The flat low points clear the
  mouth even with ±0.25 hinge play. After the ramp, the lower bound
  3.04 + 8 sin θ − 2.04 cos θ exceeds 3.40 through 90°. From 90° to
  110° even replacing −2.04 with +3.06 clears the deck. The flat loop
  fits inside radius 33.60. Additional radial growth is bounded by
  hypot(8, 3.06) − 8 + 0.25 + 0.24, keeping it inside 35.
- The [R2 checks](../steel_fit.py) still pass 203 fold, slide and play
  poses including alternatives. R3 repeats the case-envelope checks at
  both hinge offsets and compares the viewer's hinge meshes with R2.
  All ordinary integer lift, fold and turn settings keep every case
  screw and nut fixed. Only a deliberately selected service step drives
  a fastener. The model cannot rule out loosening by vibration, wear,
  settling, damage or repeated transverse loads. Check witness marks.

## If the case bends

[Load and section script](../retention_load.py) ·
[Elastic models](../retention_panel.py) ·
[Two mesh sizes per question](glide_r3_panel.json)

The 47.24 cm³ of printed solids and 0.657 cm³ of metal gauges give
292.7 g including a 226 g reference phone, using the [R2 allowances](glide_r2.md#force-and-material-assumptions)
of 1.30 and 8.0 g/cm³. Weigh the actual assembly. The calculations
compare 3 N steady weight and, for the seat calculation only, a 9 N
brisk pull. Neither is an allowable load. The back is unprinted and
the hinge has no physical endurance result.

**Seats.** Intersecting the centred head and nut footprints with the
actual interrupted bearing faces gives these projected areas in mm².

| Bearing | Nominal | Ø3.70 head or 3.95 square |
| --- | ---: | ---: |
| Front pan head on rim | 3.325 | 2.319 |
| Corner nut on tray | 5.560 | 5.392 |
| Rear pan head on tray | 7.736 | 5.922 |
| Rear nut on shield | 6.080 | 5.807 |

The smaller front head has little bearing left beside the two bridge
strips. Treat each corner as carrying a fraction
(1 ± X/36.321)(1 ± Y/79.421)/4 of a normal force. This balances both
moments and the force. For X = 17, Y = −19.20 the most loaded corner
would see 1.37 N at 3 N, or 4.10 N at 9 N. Over 2.319 mm² those
give 0.59 and 1.77 MPa. Concentrating the entire force on that footprint
would give 1.29 and 3.88 MPa. This is a scale comparison only. Screw
preload can dominate those values. Off-centre heads, rounded nuts,
incomplete beads or warpage can reduce the true area. Do not infer
torque, durability or resistance to stripping.

**Screen edge.** An early split at Z −5.40 with a deeply cut button
window left a rail section with about 1.66 mm⁴ of bending inertia.
Moving the split to −2.20 and flaring the key opening preserves
4.30 mm⁴ at the keys and 93.19 elsewhere. The USB and audio windows
leave two 1.4 wide webs. A simple beam between the corner screws,
158.84 long with 1.5 N distributed along it at E = 1.2 GPa, gives
0.34 mm centre lift for the key rail with fixed ends versus 1.36
for the early version. Pin supports would give 7.98 versus 21.41.
Such large linear estimates are warnings about end rotation. They
are a poor model of a continuous rectangular rim.

**Elastic checks.** CalculiX with a Gmsh mesh, solid isotropic
[PETG screening properties](../../../physical_analysis/materials.py)
E = 1,200 MPa, ν = 0.38, linear small displacement. The table gives
largest movement towards the screen in the named patch, in mm, for
coarser and finer meshes. All eight retained solves passed the
numerical evidence checks. Maximum relative force residual was below
0.00000065. Preliminary 2.2 shield and 2.4 rim meshes failed a scaled
Jacobian check. They contributed no displacement result. Refinement
includes more points around curvature. Agreement on scale is useful
here. Local stress convergence was not established.

| Model | Held and loaded | Coarser | Finer |
| --- | --- | ---: | ---: |
| Empty back, lower corner tab | Six short screws, weight of back inserts | 0.020 | 0.021 |
| Empty back, centre film | Same | 0.149 | 0.169 |
| Lower tab, both lower screws omitted | Four remaining short screws | 1.589 | 1.617 |
| Centre film, both lower screws omitted | Same | 0.707 | 0.728 |
| Screen lip, four heads fixed | 3 N across the lip | 0.382 | 0.397 |
| Screen lip, four heads fixed | 1.5 N along each long rail | 0.637 | 0.670 |

- **Shield.** Mirror the right half about X = 0, constrain X at that
  plane and hold the nut seats against a rigid tray. Use half of
  0.15 N on the smooth side, 0.12 N over the central 36 × 36 patch
  and 0.024 N on the rest patch. These approximate downward weights
  with the inside facing down and no phone. Actual flange contact
  will redistribute. The film can deflect on the scale of its axial
  clearance when inverted, even with six screws. The corner remains
  well short of the nominal 0.90–1.00 travel needed to open the slit.
  The missing lower pair puts tab motion beyond that scale. Keep **all
  six**. That large displacement does not establish a specific escape.
  The shield meshes have 12,526 and 30,897 elements.
- **Rim.** Hold nodes within 3.4 mm square patches at the four head
  seats. Use the complete rim including key flares and port webs,
  27,559 and 30,539 elements. The finer result with rail loading moves
  the key side out 0.229 and the opposite side 0.184. Nominal plan
  overlap is 1.85 per side, but the glass roll is estimated at 1.50
  and the body may shift 0.25. Only 0.10 of nominal flat-face overlap
  remains at the shifted edge before flex. The roll, local contact,
  changing load distribution and screw movement matter. **Check for
  lip lift and slip with the dummy.** No contact solution, anisotropy,
  initial curl, creep, vibration, fall arrest or fatigue was modelled.

## Handling, camera and magnets

The right-hand pull was replayed against the new stationary geometry
with the R2 hinge. The old thumb path met the squarer bottom corner
near the end of closure. Changing thumb abduction from −0.20 to −0.27
radians moves that contact about 2.76 mm along the rail. The
[81 saved poses](../../../docs/objects/glide-r3-pull.json) and intermediate
checks cover 161 pull positions. The other hand paths and [archived
review](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-three.html#pickup&v=glide&path=pull)
remain available. That public hand review still shows the original
hardware. The R3 player shows the mechanism and service order, without
hands, tools or a claim that the ring self-centres.

- [Pickup](../pickup.mjs) checked the pull and 14 other approaches including skew, offset,
  already ajar and a longer sweep. A high or level approach has the
  wrong initial drive. Crosswise and reversed starts fail to lift it.
  The low push from USB has to catch both ramps. A free swivel can
  escape sideways. Use the other fingers and a leg or surface to steady
  the dummy before taking both edges. [Reading and camera grips](../hold.mjs)
  clear the nominal meshes on either side. The 0.067 mm thumb gap to
  the glass is effectively contact at this scale.
- At **3 N**, a prescribed middle-finger contact with 0.4 N normal force
  reserved, 12 N per-contact limits and a free swivel, the first two
  contacts cannot withdraw the dummy. At assumed skin friction 0.50,
  four contacts need backing at the tested 0.2 drag ratio. With six,
  the solver finds a free equilibrium at 4.61 N grip normal. At 0.25
  even six fail. In the separate hold study the braced pose works at
  0.50 for six tested gravity directions. The edge-only pose fails all
  six. These are possible force balances at sampled poses. Dexterity,
  friction and comfort are unmeasured.
- The [opening gauges](../../pixel_grip/openings.py) leave 0.95 at the
  lower audio openings and 1.40 at the top mic. The 14 × 8 rounded
  plug gauge retains 0.50 at the tested offsets. A rigid R7 fingertip
  gauge with 0.20 extra travel clears each key by at least 0.102.
  A straight window with a short bevel failed the R7 probe. The final
  flare still blocks R8 at 0.20. Key travel and real plug shapes are
  unknown. Access comes at the cost of exposed keys and ports.
- The integrated camera rim uses the original 0.85 nominal island
  margin, 1.35 flare and Z 4.90 crown. The [reference estimates](../../pixel_11_pro_xl/README.md#dimensions-and-limits)
  for size and position can exhaust that margin. With the nominal
  geometry, the [access study](../access.mjs) sees no moving part in
  the two estimated fields in 36 angles at 16 fold and slide settings.
  No optical or flash test was performed.
- The separate rest and carrier lands still meet the 56 mm seating
  disc at Z 6.10. Across 72 swivel angles its centred load point stays
  at least 13.39 inside the support polygon without relying on the
  moving hoop. A 5 mm lateral offset leaves 8.44. The raised heads are
  below the seating plane. Raising the hoop 0.20 alone can give 0.64
  edge-height difference. No magnetic holding force or charging result
  follows. The steel axle and additional metal may interfere. **Remove
  the case before wireless charging.** [Google's charging precautions](https://support.google.com/pixelphone/answer/9155005?hl=en-au)
  warn against metal between a phone and charger.

## What Orca commanded

[Profiles, inputs, outputs and measurements](glide_r3_beds.json) ·
[Path checks](../retention_paths.py) · [R2 hinge details](glide_r2.md#q2c-paths)

OrcaSlicer **2.4.2** ran each primary job and its automatic tree
support probe. QIDI Q2C 0.4 mm nozzle, Generic PETG, 0.20 layers, four
walls, solid rectilinear infill, 245 °C first layer then 250 °C, 80 °C
High Temp Plate, no brim. Each primary bed was centred together, by
layer, without support. Times and weights exclude hardware, preparation
and retries. All three primary jobs completed with zero log notices.
All three probes generated support, hence **review required** and
evaluator status 2. This is a reason to inspect the print before use.

| STEP | Solids | PETG | Estimate | Max coordinate error | Max volume change |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Corner](../glide_r3_coupon.step) | 3 | 2.54 g | 12 min 45 s | 0.000521 mm | 0.01857% |
| [Case](../glide_r3_case.step) | 4 | 48.10 g | 1 h 40 min 36 s | 0.001122 mm | 0.01678% |
| [Case with hinge](../glide_r3_full.step) | 7 | 57.02 g | 2 h 00 min 36 s | 0.003257 mm | 0.06112% |

The STEP files reopened as valid solids without enclosed voids.
The CLI received internal meshes from the same geometry, in mm at
the same locations and orientations. The exchange check matched
bounds, centres and per-solid signed volumes to those exact bytes.
Limits were 0.005 mm and 0.1%. Direct GUI STEP tessellation and
physical extrusion were not checked. Keep the bodies grouped on
import. The full file nests the R2 posts-up keeper, carrier and
face-down hoop inside the rim. The other job omits those three.

### Check the layout before printing

![First layer on the Q2C for the three-part corner and full seven-piece bed. The small red key is just to the right of the hoop.](../../../docs/images/three/r3-bed.png)

Each colour follows one piece's first-layer extrusion commands.
The upper and lower maps use different scales. View from above with
+Y up. The full group's STEP bounds are **252.60 × 195.15 mm**.
Keep the rest above the shield. The four-piece job leaves the middle
of the screen rim clear. There is no metal on any bed.

Expand every command by half its specified width including end caps.
Across **all layers**, the resulting XY boxes leave at least 5.72 mm
between pieces on the sample and 7.44 on the four-piece bed. For the
seven-piece bed, every rim stroke misses a 66 × 120 rectangle centred
in the opening. Use its edges to bound the gaps to the nested pieces.
The lower bound between any two pieces on this job is 5.60. All three
jobs clear the excluded corner and leave at least 8.69 to the outside
edges of the 270 × 270 plate. This checks the deposited paths by layer.
It does not check nozzle clearance for sequential printing.

### Check the bridges

See the full bed in print orientation through the
[rear nut pocket](r3_rear_nut.svg), [corner slot](r3_corner_nut.svg)
and [rim head seat](r3_rim_seat.svg). Each section compares the
sliced mesh with the commanded plastic. The centre of the passage
should be clear. A ledge that looks unsupported in one cut can
bridge between walls on either side of the cut.

The probe puts interface material only at the corner slot on the
sample, at all four corner slots on the case, and also at the two
axle slots on the full job. Internal support would be difficult to
remove completely. Each case fastening instead closes over two
staggered chords before rounding to the pilot. An early circular
counterbore started an unsupported loop. Changing the steps and
rounding the last square improved starts. The actual bridges still
need testing in the intended material.

Treat each deposited command as a capsule of the specified width
and one layer deep. In 10 × 10 windows at the fastenings, trace
continuous command chains and measure intervals without even partial
overlap with the preceding layer. Longest observed spans in mm follow.

| Plate | Rear nut | Corner nut | Front head |
| --- | ---: | ---: | ---: |
| Corner | 4.015 | 4.019 | 2.930 |
| Case and full plate | 4.021 | 4.020 | 2.927 |

Across each complete job every detected chain start above layer one
has some nominal overlap. The smallest is **0.026** on the sample,
**0.015** on the case at a rim seat and **0.012** on the full bed
at the R2 hoop. A bead centre can be in air with only its edge
overlapping. On the full bed a start centre at Z 2.40 on the rim
is 0.195 beyond the previous layer. A 0.42 wide bead leaves only
about 0.015 of overlap. Inspect the first course across
the nut wells, the head seats and the axle roofs for loose strands.
Check the new layer does not lift when touched lightly with a blunt
probe. Reject a weak bridge. Do not drill away the ledge to rescue it.

### Fit along the commanded paths

Align the layers back in installed coordinates, reversing the tray.
Compare planar segment distances with both commanded half-widths
removed. The insertion check compares each moving course with every
fixed course it passes on a straight approach. For square hardware
test the filled nut footprint throughout its drop and slide. A 4.60
square and the direct corner drop intersect. Removing the tab in CAD
reopens the slide. With the printed tab present, a 0.50 inward move
meets material at three tested heights.

| Commanded gap, mm | Corner | Case | Full |
| --- | ---: | ---: | ---: |
| Rear nut | 0.188 | 0.182 | 0.182 |
| Rear screw pilot | 0.208 | 0.200 | 0.199 |
| Corner drop / slide | 0.217 / 0.210 | 0.212 / 0.210 | 0.212 / 0.210 |
| Front pan head / pilot | 0.247 / 0.166 | 0.243 / 0.166 | 0.243 / 0.166 |
| Shield entry | 0.234 | 0.182 | 0.182 |
| Rest entry | — | 0.156 | 0.156 |
| Hub entry | — | — | 0.208 |

Check both bearing strips beside every pilot using three 0.50-wide
sections per side. The least nominal fill was 0.438 rear and 0.500
front. This does not establish a continuous bearing area. At both
X = ±25 witnesses the shield occupies Z 0–0.40, flange 0.40–1.80 and
tray 2.00–3.40. Layer rounding gives **0.20 axial space** there,
against 0.16 in CAD. Both rest edges close at Z 1.20 and 2.00 without
a spare layer. The centred swivel has a conservative 360° radial gap
of 0.203 at either neighbouring course alignment, including a partial
rise. No allowance here for flow error, first-layer spread, ovality,
stringing, surface texture or distortion across a 167 mm print.

On the full job the 2.01 shaft gauge retains 0.080 radial room in the
bore and 0.104 in the slot in the tested sections. Least spare lift
is **0.0448 at 16.52°**. The unformed key sweeps through with 0.118
remaining. Upper post fill is at least 1.343. Lower post centre gaps
reach 0.578. Least estimated adjacent post footprint overlap is
1.222 mm². These repeat the [R2 method and limitations](glide_r2.md#q2c-paths)
on the new plate. Stop for drag, poor roots or a distorted head.

## Reproduce the checks

Use the repository root, locked environment and configured Orca.
Keep the four STEP files with their matching sources and evidence.
An export can change a file hash. Keep any regenerated sets together.

```bash
mkdir -p .execution/r3
./evaluate_model.py model/pixel_three/glide_r3_assembled.py --isolated --export --review --summary
./execute.py model/pixel_three/steel_fit.py
./execute.py model/pixel_three/steel_load.py
./execute.py model/pixel_three/retention_fit.py
./evaluate_model.py model/pixel_three/glide_r3_guide.py --views none --compare all --summary --report .execution/r3/guide.json
./execute.py model/pixel_three/retention_review.py
node model/pixel_three/pickup.mjs glide --r3 --verify
node model/pixel_three/hold.mjs glide --r3
node model/pixel_three/access.mjs glide --r3
node model/pixel_three/retention_views.mjs --r3
./execute.py model/pixel_three/retention_load.py
./execute.py model/pixel_three/retention_panel.py .execution/r3/panel
```

The [guide](../glide_r3_guide.py) and [assembled STEP](../glide_r3_assembled.step)
are for inspection. Run the print jobs separately, keeping all three
slice directories for the path checks. Read the notices and the probe
results even when the primary slice succeeds.

```bash
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for part in coupon case full
do
  job=glide_r3_$part
  ./evaluate_model.py model/pixel_three/$job.py --isolated --views none \
    --slice --slice-placement center --slice-keep-run --summary \
    --report ".execution/r3/$job.json" \
    --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process model/pixel_grip/profiles/petg.json \
    --slice-filament "$p/generic-petg-qidi-q2c-0.4.json" \
    --slice-bed 'High Temp Plate'
done
./execute.py model/pixel_three/retention_paths.py .execution/r3
node --test tests/glide-r2.test.mjs tests/glide-r3.test.mjs tests/use-sequence.test.mjs tests/use-browser.test.mjs
node docs/build-index.mjs --check
```
