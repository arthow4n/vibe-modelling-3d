# V8 • Straight rails with one captive quarter-turn lug

**Earlier Pixel 11 Pro XL case.** The owner declined to print this single-tab lock. [Current grip and case](../../pixel_grip/README.md).

[V8 instructions at the time](https://github.com/arthow4n/vibe-modelling-3d/blob/702adf7ca8496a21e3f66184efcdebbc5176932f/model/pixel_11_pro_xl_case/README.md) · [Assembly](../renders/v8/assembled.png) · [Lock detail](../renders/v8/lock.png) · [Release](../renders/v8/release.png) · [Parametric geometry](../quarter.py)

The owner selected a single rotating lock. V7's turning base and both detent pairs are retired. The proposed 3B spring and sliding bolt were discarded. No V7 physical trial is inferred from the earlier [V6 PETG report](../README.md#verification-and-print-status).

## Load paths

The module has a rectangular, 32.5 mm wide guide and a short extension on the camera side for the dial. All PETG comes off in one piece. The circular grip bearing is at the phone centre. The lock has its own axis 8 mm right and 23 mm up, looking at the back with the camera up. No part of the TPU receiver needs to move.

**Outward pull.** The rigid base has a 60 × 21 × 1.25 mm crosspiece with rounded ends. Each wing extends 13.4 mm under a fixed 1.20 mm TPU rail. At first lift the reimported flat faces overlap by 280.78 and 280.76 mm². Total projected contact is 561.54 mm², about 69% more than V7's 332.08 mm². The rails carry peel and outward loads independently of the dial. The TPU can still bend, stretch or tear and the printed wings can split.

**Along the track.** The only obstruction to sliding toward USB is a 22° PETG sector with 13 mm outer radius, integral with the dial. It projects up to 3.96 mm past the straight throat when locked. The 90° turn parks the whole lug inside the throat with 0.776 mm nominal clearance at its nearest corner. The ends of the opening in the PETG bearing limit dial rotation. They do not latch the base to the case.

The fixed ledge contains a short 13 mm radius arc centred on the dial after 0.70 mm of downward travel. Two relief arcs keep the seated lug clear. At that ideal contact position the matching span is about 7.8°, or 1.76 mm along the arc. The normal passes through the dial axis in that ideal alignment. This reduces the tendency to turn the dial under load. Actual contact may be at one edge after printing. The small lug carries a different load from the broad rails. Neither wall strength nor resistance to back-driving is established.

**No detent.** The 10.2 × 4.4 mm finger groove is 1.6 mm deep. Its horizontal position indicates locked and vertical indicates open. The dial prints halfway between stops. A protruding handle would reduce clearance to the folded hoop, so the groove stays below the 2 mm deck. There is no spring return or intentional drag. An unloaded dial might drift or move under a snag. Verify by hand before carrying a phone. Reject inaccessible, freely drifting or binding samples.

## Fits and sensitivity

All numbers are nominal millimetres. Error examples are design screens, not printer calibration.

| Interface | Nominal | What could matter on the print |
|---|---|---|
| 32.5 guide in 33.2 throat, 60 wings in 60.7 lane | 0.35 per side | A combined 0.20 closing error leaves 0.15 on the affected side. Check brim and elephant foot. |
| Wings under shelf | 0.15 outward gap | 0.15 combined vertical error consumes this gap. Check warped parts on a flat backing. |
| Frame and dial below phone | 0.80 gap to phone in centred pose | Inward motion, tilting, strings and grit can consume this. Inspect the phone after trial. |
| Seated turning arc | 0.30 radial clearance to primary relief | A 0.35 offset toward the ledge can bind. Centre and unload before turning. |
| Lug withdrawn through throat | 0.776 at full open | Simultaneous nominal frame and journal side play of 0.35 + 0.42 could consume nearly all of this. Keep the base square. |
| Wing exit | 60.8 × 21.8 opening for 60 × 21 wings | 0.40 allowance at each end of travel alignment. Lift only at the end. |
| Captive dial | 0.42 radial, about 0.30 normal to 45° flanks | Ø13.2 ridge inside Ø11.24 exits on the retained arc. The 112° open sector limits support. Check wobble and lateral escape. |
| Grip bearing | 0.52 radial, 0.37 normal | V7's Ø25.70 ridge and Ø23.94 exits. Test independent rotation with the hoop folded and upright. |

The 3.4 mm back has no fixed projection below the camera. The wide exit is centred 22.5 mm toward USB. The through opening reaches from Y −38.5 to +31.65 mm including the narrower dial extension. Grit and pressure can reach the exposed handset. The outer plane covers about 31% of a centred solid Ø56 disc, down from 49% on V7. Four separated contact points at X ±20 and Y +9 or −8 remain. A small or offset accessory can rock. Magnetic coupling and charging are unknown.

## Checks on the delivered files

[STEP checks](../check_quarter.py) compare both trial solids with the final base and lock, match the TPU pocket to the full shell and match the released hoop and rotor to V7 after removing only the three temporary hinge webs.

- **Straight and angled pull.** Each rail intercepts 0.40 mm outward travel on its own. Three-degree tilts and pulls offset 0.55 sideways and 0.42 outward meet TPU in eight directions. These are rigid interference checks. They give no force or fatigue limit.
- **Locked slide.** Nominal contact at 0.70, interference at 1.00. At 3 mm forced travel the locked lug intersects the ledge even for separate X offsets of ±0.77 combined with Z offsets of ±0.40. These worst-direction probes do not imply all those displacements are freely reachable.
- **Partial turn.** At 15° the lug blocks a 3 mm slide and at 45° it blocks 8 mm. At 75° a 14 mm slide is clear but 21 mm interferes. Near the end of the turn, tolerance changes the release angle. The lock has no automatic return. Never treat an intermediate position as locked.
- **Complete release.** Sample the turn every 5° through both stops. Three degrees past either stop intersects the PETG frame. Axial dial shifts of ±0.65 and a 2 mm shift toward the window encounter the retaining bearing. With the dial vertical the frame and lug move through the entire 22.5 mm passage every 0.5 mm, including selected points with ±0.20 lateral offsets. Eight lift poses to 10 mm clear the case, guard and phone with the hoop raised. The same rigid poses in reverse describe reinsertion. No TPU geometry was masked or deformed.
- **Independent ring.** The Ø23.8 gauge clears. Fold is sampled every 5° over 180° and swivel every 30° over 360°. The arm heels dip to 3.30 above the TPU near the axle, outside the dial's sweep. Beyond 17.4 mm from the grip centre the hoop stays above 3.49, leaving at least 1.49 over the nominal dial face. Check for rubbing under tilt. Camera, corner, lip, button and port checks use the reconstructed phone and retained guard geometry. The camera check assumes the hoop parks toward USB.

## Print and slice

Use a QIDI Q2C with 0.4 mm nozzle, millimetres, 100% centred, each file individually grouped in the provided orientation. The TPU coupon and case print outside down. The rail pockets widen above the shelf. The separate guard sits on its foot. PETG starts on the broad base, independent dial and nested rotor, with the hoop upright. The three 0.52 mm clip-away hinge webs remain accessible. Generated support could fuse the bearings. Leave it off.

| Layout | Settings | OrcaSlicer 2.4.2 estimate | Separate 30° support probe |
|---|---|---|---|
| Track | TPU 95A assumed, 230/35 °C, first 0.20 then 0.16, two walls, 7% adaptive cubic, auto brim | 7.59 g, 55m 33s | None |
| Trial base | Generic PETG, 245 then 250 °C, bed 80 °C, 0.20, six walls, 60% adaptive cubic, brim off | 4.69 g, 13m 15s | None |
| Full grip | Same PETG settings | 9.87 g, 43m 35s | Hinge and crown flagged |
| Shell and guard | Same TPU settings | 32.45 g, 3h 56m 27s | None |

All four STEP files opened individually in Orca with grouping preserved and no edge warning. The full case reached Preview using the GUI Generic TPU 95A 0.16 Optimal preset. Timings above come from the matching STL slices with the project profiles. All four primary slices generated without log notices. No printer transfer or firmware test.

[Toolpath checks](../quarter_paths.py) use commanded line widths. Both TPU layouts place the sampled ledge edge at 19.466 from centre. The two PETG layouts show the lug through six layers and at least 0.410 horizontal gap on the sampled closed side of the dial. Minimum sampled swivel gap is 0.511, hinge radial and axial gaps 0.329 and 0.320. Longest marked overhang strokes are 13.01 at the axle and 2.64 at the crown. Check for fusion, sag and weak layer adhesion. The case retains two or more strokes through sampled button skins, the open centre of all three lower scallops and no flagged upper mic overhang.

Prepare the [two process profiles](v4s.md) and run from the repository root. The separate grip support review can return 2. Inspect the report and physical unknowns independently.

```sh
d=model/pixel_11_pro_xl_case
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for stem in quarter_trial quarter_case
do
  ./evaluate_model.py "$d/$stem.py" --views none --slice --slice-placement center --slice-keep-run --report ".execution/$stem.json" --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4tpu.json --slice-filament model/tpu_damping_box/profiles/tpu95a.json
done
for stem in quarter_key quarter_ring
do
  ./evaluate_model.py "$d/$stem.py" --views none --slice --slice-placement center --slice-keep-run --report .execution/$stem.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4spetg.json --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
done
./execute.py "$d/quarter_paths.py" .execution/quarter_trial.json .execution/quarter_key.json .execution/quarter_case.json .execution/quarter_ring.json
./execute.py "$d/verification.py" --variant V8
./execute.py "$d/quarter_view.py"
```
