# V5 • Outside release and fit changes

**Earlier Pixel 11 Pro XL case.** This case used a separate sliding receiver and pinch catches. [Current grip and case](../../pixel_grip/README.md).

[V5 instructions at the time](https://github.com/arthow4n/vibe-modelling-3d/blob/14ae0d1287aa1a583d28c14a0db2edb22142f238/model/pixel_11_pro_xl_case/README.md) · [Release sequence](../renders/v5/release.png) · [Sections](../renders/v5/section.png) · [Owner trial baseline](https://github.com/arthow4n/vibe-modelling-3d/tree/e3cd1bf42d9dc3dd5a1663776533075afae1e019/model/pixel_11_pro_xl_case)

The owner tried the V4S case with the V4C ring. The controls and ring worked in that trial. All three lower TPU inserts proved too difficult to remove, camera clearance looked excessive and the PETG crown had too much bridging. The owner did not quantify the camera gap or sag. V5 dimensions are design choices. No V5 physical result yet.

## Fit revisions

| Feature | Tested design | V5 nominal or sliced |
|---|---|---|
| Camera throat clearance per side | 1.35 mm | 0.85 mm |
| Opening at top of flare per side | 2.40 mm | 2.35 mm |
| Camera neck allowance to shell | 0.35 mm | 0.35 mm |
| Camera height above nominal island | 0.90 mm | 0.90 mm |
| Lower USB and two audio roofs | 6.04 and 1.72 mm X overhang strokes | Open to the lip, zero roof spans |
| Hoop crown flat in CAD | 7.74 mm | 2.74 mm |
| Longest marked X overhang at crown | 7.44 mm | 2.64 mm |
| Folded projection above case | 9.85 mm | 13.25 mm |
| Receiver projection after removal | None | 5.2 mm |

The surround closes in at the bar while keeping an outward flare for the wide lens and flash. The [reimport checks](../check_slide.py) cover the nominal seating path, 0.30 mm lateral shifts and a 2.2 to 1 outward cone from the entire nominal capsule, enlarged another 0.30 mm through the guard. The radial clearance lower bound at the throat with this shift is 0.55 mm. The check assumes the foot sits flat and the ring parks toward USB. Test actual lenses, reflections and a tilted table with and without the cartridge. The retained rails can be the first contact with a table.

Three open scallops sacrifice part of the bottom return lip to remove every TPU roof and insert. The 12 × 6 USB and two 11 × 3 audio gauges clear. Check bottom-edge flex, snagging, corner retention and actual cable access. STEP differences within the key rail and upper mic crops were below 0.00001 mm³. The same local pads, pivot rib, covered membrane and pointed top mic remain. Added stiffness behind the case can still alter feel.

![Crown closing strokes on the actual Orca layers](../renders/v5/crown.png)

Raising the outer arc and extending the 45° inner shoulders by 2.50 mm keeps the 24 mm opening and material at the crown. The fold reaches 35.1 mm from the axle. The longer band increases snagging and leverage. The through-axle, both eyes and lower arms match V4C in the checked STEP crop. The hinge still needs its three temporary PETG webs. The two 13.08 mm axle overhang strokes remain a sag risk.

## How loads and release are separated

The [receiver and cartridge](../dock.py) use parallel slides so a twist cannot select an unlock angle. An outward pull passes from the closed hoop through the shaft and two eyes, across the swivel ridge into the sliding frame, through both rail lips to the broad PETG foot beneath the TPU. Torque reacts at the paired rails and keyed slots. The swivel has no designed rotational stop. Even a jammed swivel has no rotary unlocking mechanism.

- **Fixed receiver.** The rounded 70 × 58 × 1.4 mm foot sits in a 2 mm deep seat, leaving 0.60 nominal to the phone. Two stems pass through elongated slots in a 1.4 mm TPU web. Initial installation models up to 0.85 mm of inward slot expansion at the lips. The 3,549.51 mm² planar contact measured from STEP exceeds the previous 3,012.54 mm². This is a different load distribution. The narrowest outer land beside a straight slot is about 4 mm. The raised rails can concentrate peel here. The plate blocks direct magnetic access. Check charging and attachment separately.
- **Captive swivel.** A 16.9 mm radius ridge runs inside a double-tapered frame with 15.44 mm radius exits. Nominal radial overlap is 1.46 mm per face. Radial clearance of 0.54 gives about 0.38 normal to the 45° flanks. This clearance allows some rocking. The hub prints in the frame and has no removable clip. Both lifting and pressing encounter mechanical stops.
- **Straight slides.** Each rigid shoe reaches X 27.35 under a fixed lip at 25.8, for 1.55 mm transverse capture before play. Side clearance is 0.45. The long rail and forward stop take axial pull and camera-end travel. Two independent recessed side shoulders catch the USB-end gates. Each has up to 1.35 mm lateral engagement before blends and play. The load faces are square. These are integral PETG cantilevers, so release and return depend on flex and print quality. Dirt can still accumulate in the slots.
- **Press and slide.** Pinch near the USB ends of the pads. A prescribed 5.2° inward beam rotation gives about 2.35 mm travel at the tip. A 26 mm long, 1.6 mm wide ideal cantilever at that displacement gives an outer strain scale of 1.5 × 1.6 × 2.35 / 26² ≈ 0.83%. The real pad, root and layer structure differ. This does not establish force, yield or fatigue life. Try several unloaded cycles and reject a pad that takes a set or fails to spring back. A simultaneous pinch and sliding snag could still release the cartridge.

## Evidence boundaries

The [V5 verification plan](../verification.py) returned seven passing CAD checks covering eight questions and eight open physical questions. The earlier magnetic-access goal remains unqualified. The new design prioritises the anchored plate. No part was sent to a printer.

- Reimport both plates, subtract only the three PETG trim webs, verify the Ø23.8 finger gauge, sample 0–180° fold every 5° and 360° swivel every 30°. The folded band stays above the rails. The entire cartridge slides upright. The fixed receiver clears the phone by over 0.59 mm.
- Sample positive stops at ±0.75 mm rotor displacement and ±4° rotor tilt, 1.2 mm frame lift, ±4° frame yaw and roll, ±7° frame pitch, forward and lateral shifts. Check receiver restraint at ±1.5° yaw and ±0.5° tilt. Tilted foot clearance exceeds 0.25 mm in those poses. These are deliberately forbidden rigid poses. They establish interference with stops, not a safe load.
- Test each unpressed catch separately against 1.6 mm downward travel including ±0.45 mm side shift. Check nine squeeze positions, a 4 mm side-access gauge at two locations and 17 slide offsets to 42 mm, followed by five lift positions with the phone installed. Beam bending is represented by rotation about its root, excluding the root transition from self-contact. A real nail, fingertip, elastic TPU and spring recovery are outside this proxy. The owner's first trial must confirm one-pad retention, insertion and reliable release.

## Q2C print review

OrcaSlicer 2.4.2, centred at 100%, nozzle 0.4 mm. Use the [paired settings](https://github.com/arthow4n/vibe-modelling-3d/blob/14ae0d1287aa1a583d28c14a0db2edb22142f238/model/pixel_11_pro_xl_case/README.md#at-a-glance) and the [repository process recipe](v4s.md). TPU 95A assumed, 230 °C, 9 mm³/s preset limit. Generic PETG 245 °C first then 250 °C. The shell back and separate guard foot lie flat. Both PETG pieces start flat, with the receiver foot and moving frame on the bed. The cartridge's nested rotor starts on the same bed. Do not print the assembly view.

| Matched STL | Estimate | Primary slice | Separate 30° support probe |
|---|---|---|---|
| V5 shell and guard | 36.58 g, 4 h 28 min | No notices | No supports |
| Receiver and cartridge | 21.02 g, 1 h | No notices | Proposed support at hinge and crown |

Both primary paths have automatic support off. [Path checks](../slide_paths.py) show no extrusion across the central 8 mm above each port sill, no marked mic overhang above Z 9, and at least two lines through the sampled button skins. Both spring beams show at least 1.29 mm continuous width across sampled sections. Minimum sampled swivel gap is 0.532 mm horizontally. The axle and end gaps measure 0.329 and 0.320 mm in the sampled strokes. Clearances use commanded widths. Overextrusion, first-layer spread and strings can fuse the joint. Stop if bound. Never generate trapped supports inside the race.

Both STEP files imported grouped in the Orca GUI at 0.003 linear and 0.50 angular deflection without an edge warning. A separate GUI Q2C Generic TPU 95A 0.16 Optimal case slice reached Preview. The PETG STEP mesh exported from that GUI passed the project PETG slice separately. Both supplied STLs and CAD STEP remeshes passed the earlier [collapsed-facet and paired-edge check](../check_import.py). No transfer or firmware test. Estimates above use the repository profiles.

To repeat after generating the two process JSONs per the V4S recipe, run from the repository root. The second slice can return 2 for the separate support review. The last command also needs the retained V4C report and input from the [earlier slice](captive.md).

```sh
d=model/pixel_11_pro_xl_case
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
./evaluate_model.py "$d/slide_case.py" --views none --slice --slice-placement center --slice-keep-run --report .execution/slide_case.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4tpu.json --slice-filament model/tpu_damping_box/profiles/tpu95a.json
./evaluate_model.py "$d/slide_ring.py" --views none --slice --slice-placement center --slice-keep-run --report .execution/slide_ring.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4spetg.json --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
./execute.py "$d/verification.py" --variant V5
./execute.py "$d/slide_paths.py" .execution/slide_case.json .execution/slide_ring.json
./execute.py "$d/slide_view.py"
./execute.py "$d/crown_view.py" .execution/captive_ring.json .execution/slide_ring.json
```
