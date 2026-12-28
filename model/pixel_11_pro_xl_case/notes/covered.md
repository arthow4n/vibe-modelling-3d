# V10 • Stationary cover and radial TPU lip

**Earlier Pixel 11 Pro XL grip, no print report.** [Current detachable ring](../../pixel_grip/README.md).

[V10 layouts and assembly](../README.md#v10-layouts) · [Assembled and removed](../renders/v10/assembled.png) · [Section](../renders/v10/section.png) · [Support removal](../renders/v10/guide.png) · [Geometry](../covered.py) · [STEP checks](../check_covered.py) · [Toolpath checks](../covered_paths.py)

## Why change the interface?

Sheng-Han reported that the V9 interface felt strong enough with both test pieces printed in PETG. The [owner report](../README.md#verification-and-print-status) leaves the softer case untested. The owner wanted more protection against lint and pull-through. This version retains the V9 fold joint, rotor and separate concentric lock. The removable outer cover shields the socket and carries the stationary key. It contributes **zero** to the quoted lug bearing area.

Dimensions in mm. Camera up in rear view. Z zero is the case contact surface, positive outward. The reconstructed repository phone is the only handset reference.

| Feature | V9 | V10 |
|---|---:|---:|
| Stationary part over opening | Short hub and long tongue | Ø61.2 flange with hood |
| Max radius of entry windows | 24.90 | 27.20 |
| Lug angle / radial reach beyond Ø32 throat | 28° / 8.50 | 30° / 10.80 |
| Reimported flat contact per lug | 83.927 mm² | 120.826 mm² |
| Four contacts combined | 335.71 mm² | 483.30 mm² |
| TPU seat thickness / passage roof | 1.10 / 1.45 | 1.20 / 1.50 |
| Web angle between swept chambers before local key | 21° | 19° |
| Key tip radius along Y / slot end | 22.80 / 21.90 | 18.25 / 18.65 |
| Bare rear thickness / raised receiver | 3.40 / 0 | 3.40 / 0 |
| Flat TPU beneath centred Ø56 disc | 50.2% | 42.8% |

### Load path

The V9 through-axle transfers pull into two eyes, the swivel bearing, the stationary hub and the separate collar bearing. Four 1.20 thick lugs engage the TPU. The same 38° turn and radial entry clearance of 0.40 remain. Window half-clearance is 1.5° per side. The flat overlap increases **44%**. The shelf has a thicker roof and is supported at the outside and between swept cavities. The span increases and side webs narrow. At the outer ends, 0.60 of full back remains between the pocket and first relief. The concentric grooves leave 1.88 and 1.72 of backing. They interrupt the full thickness path toward the case perimeter. A tilted load can still flex one shelf, tear the backing, split a lug or spread the interrupted collar. Neither contact area nor a rigid stop establishes strength.

The stationary key now has two short parallel flats, 3.80 wide in a 4.76 pocket. Only 2.25 extends beyond the throat. The small notch is necessary to index the hub independently of the turning lugs. The 14° root under the hood doubles as both collar stops. No separate post, track, spring, key to carry or sliding bolt. Direct pull seats the lugs on faces normal to the load. The square 0.30 shoulders resist a turn when drawn outward. The assembly can drift when pushed back into its running position. That is a deliberate limitation of a free lock without preload. Do not depend on friction or lip pressure to hold an angle.

### Dust path and contact

An early flat contact design could lift clear of the entire seal as the two bearings took up play. The final geometry uses side contact. The cover extends 3.40 beyond the windows on each radius. A continuous stationary skirt enters a recessed trench around the TPU crest. The lip lies between radii 28.58 and 29.22 at the outer plane. Its root is 0.50 wide. A 45° entry lead on the PETG guides it inward. The working skirt radius is 29.15, giving **0.07 radial interference** at the crest. A tolerance error of that size can erase contact. A larger interference could curl the lip or make insertion difficult.

At centred running height the skirt enters 1.20 into the 1.68 recess. In the locked section the hub is centred and the lugs are drawn up to the shelf. At the outward bearing limit the cover may rise another 0.82 from centre. Even then the straight portion extends 0.08 below the outer plane before the lead begins. These are geometric positions. The intended light pressure, concentricity and recovery cannot be predicted from them. Off-centre seating, warp, rough seams and tilt can open a path. The lip is separate from both the rotating collar and the lug bearing surfaces.

The 96° fixed hood covers the interrupted part of the collar. Along the high part of the collar, the 45° flare overlaps the inside edge of the cover by up to 1.15 radially with 0.45 running clearance in radius. The ends of the hood leave local relief for rotation. Fine lint may pass there, below the hood or through the moving bearing gaps. The socket is open to the handset when removed. There is no IP rating. No magnetic or charging performance has been established.

## Physical trial and digital limits

The [V10 print guide](../README.md#v10-layouts) separates the sample trial from fitting a phone. Use fresh, dry material. Print the 68 × 68 × 3.4 socket in **TPU 95A** and the lock in PETG. A rigid PETG socket would change both pull-through and the lip deflection. No material hardness was measured. The STEP group includes every necessary temporary support. Do not add automatic supports inside the bearings, grooves or hinge.

### Registration and motion

All ten V10 CAD check groups passed on the four reimported plates. Physical questions and superseded mechanisms remain unresolved in the CLI report. The TPU socket matches a centred 65 mm square from the case. The sample and full grip use the same keyed cover, supports and collar. Removing the temporary pads in CAD leaves the intended cover. With the three axle webs trimmed, the reimported hoop and swivel match V9 on a common datum. The V9 guard, ports, pointed microphone and button regions are retained. Camera checks assume the hoop parks toward USB. The projected optical envelope cannot prove flash or wide-angle performance.

- **Mount.** The four feet enter axially. Twelve positions from 0 to 5 outward screen removal and reinsertion, allowing only the designed lip displacement. At 0.90 lift the open collar clears at 0.20 offset in eight directions. That offset test concerns the collar alone. The assembled lip is more sensitive. The innermost PETG is 0.55 from the handset at the inward reference. Dirt, tilt and cumulative bearing motion can consume this. Test the empty shell first.
- **Pull and peel.** Each shelf intercepts 0.80 outward independently. A forced 3° tilt about Z −1.6 and a 0.20 lateral plus 0.75 outward displacement each intersect the TPU in eight directions. These checks locate rigid stops. They cannot exclude a flexible escape path or estimate impact loads.
- **Lock.** Centred lugs are 0.10 below the passage, 0.40 below the final seat. The inward reference allows another 0.05. At 0.45 outward from that reference, 1° fits. A 2° turn hits TPU. At 0.80 forced lift the lugs hit every 4° through 36° and at 34°. At 37° the same pose clears. Use the full 38° stop. Unloaded, sampled angles every 2° clear at both running heights. Nothing returns this lock automatically. The key meets TPU at 3° yaw, and rotating 3° beyond either collar stop hits the hub.
- **Swivel.** A Ø23.8 gauge fits. Fold is sampled every 5° through 180° and swivel every 30° around the axis. The centred normal race gap is 0.325. The inward datum offsets the rotor 0.05, reducing that gap to 0.290. This exposed a datum mismatch in an initial check using V9’s centred clearance. Both poses are checked separately. A 0.70 axial rotor displacement and 0.65 collar displacement meet the hub in both directions. Local overlap witnesses also test a 2 mm lateral collar displacement. Jamming, bearing torque and accidental operation need hand testing.

### QIDI Q2C • 0.4 mm

OrcaSlicer 2.4.2 opened each grouped STEP individually without a visible edge warning. The full case reached GUI Preview on Generic TPU 95A 0.16 Optimal. The matched STL exports were separately sliced at 100% centred on the project profiles below. No printer transfer, firmware acceptance or physical print was tested.

| Layout | Profile | Material | Time |
|---|---|---:|---:|
| Socket | TPU 95A, 230/35 °C, 0.20 first then 0.16, two walls, 7% adaptive cubic, auto brim | 8.22 g | 1h 00m 23s |
| Hub and collar | Generic PETG, 245 then 250 °C, bed 80 °C, 0.20, six walls, 60% adaptive cubic, brim off | 12.32 g | 28m 07s |
| Complete grip | Same PETG | 16.60 g | 58m 01s |
| Shell and guard | Same TPU | 35.98 g | 4h 21m 05s |

Both PETG plates have an Orca **floating cantilever** warning, even with the four built-in pads. A separate automatic support probe proposes material below the cover and hood and under the full hinge. The TPU plates have no primary notices, but the probe proposes support inside the annular groove. All four primary jobs have automatic support off. Inspect the sample before committing to the full parts.

The path checks compare the exact input mesh with the current export, then inspect linear strokes at nominal widths. Each TPU sample section shows the lip starting at the bed, four roofs through Z 1.16 and a two-layer 0.32 step to Z 1.48. At this layer height the 0.10 CAD shelf increase over V9 does **not** add a complete layer. The lower scallops remain open, the upper microphone has no flagged overhang at the sample and the three button regions show at least two skin strokes.

The PETG lugs span six layers. Every pad has an extruded break point at Z 1.60. Away from it the sampled gap under the skirt and the underside of the cover is one 0.20 layer. These areas may stick. The sampled collar and swivel gaps are at least 0.409 and 0.450 horizontally. Axle radial and end gaps are 0.329 and 0.320. The longest marked overhang X strokes remain 8.53 at the axle and 1.44 at the crown. These checks cannot predict sag, fusion or how cleanly a support peels away.

The longest PETG bridge stroke at Z 3.20 measures 41.70. Only portions cross the fan-shaped voids above the lugs. Sampling straight bridge strokes at ≤0.05 intervals gives a longest continuous projected distance of 15.64 between the nearby pads. This does not assume the filament adheres to a pad one layer below. At the hood, the longest bridge stroke at Z 4.20 is 20.51 on the sample and 21.20 on the grip. Inspect for sag into the 0.60 space above the low collar sector. That gap can narrow to 0.20 with lugs drawn up relative to the cover.

**The TPU trench is a print risk.** At Z 1.80, a bridge can run almost tangentially along the narrow outer groove. The longest sampled portion over the nominal 29.08–30.78 annulus is 17.98 on the sample and 19.22 on the full case. This is a projection of individual commanded lines, not a sag estimate. The skirt has 0.48 floor clearance at centre. If the TPU roof hangs into the groove, the cover rocks, a pad sticks or the collar drags, stop at the sample. Do not pry or increase insertion force. Check the full shell again because the paths differ.
Prepare the [two process profiles](v4s.md) and run from the repository root. The support review can return 2 even when the primary slice succeeds. Inspect the report and physical unknowns independently.

```sh
d=model/pixel_11_pro_xl_case
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for stem in covered_trial covered_case
do
  ./evaluate_model.py "$d/$stem.py" --views none --slice --slice-placement center --slice-keep-run --report ".execution/$stem.json" --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4tpu.json --slice-filament model/tpu_damping_box/profiles/tpu95a.json
done
for stem in covered_pair covered_ring
do
  ./evaluate_model.py "$d/$stem.py" --views none --slice --slice-placement center --slice-keep-run --report .execution/$stem.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4spetg.json --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
done
./execute.py "$d/covered_paths.py" .execution/covered_trial.json .execution/covered_pair.json .execution/covered_case.json .execution/covered_ring.json
./execute.py "$d/verification.py" --variant V10
./execute.py "$d/covered_view.py"
```
