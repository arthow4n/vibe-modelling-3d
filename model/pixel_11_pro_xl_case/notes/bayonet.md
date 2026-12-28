# V9 • A four-lug axial socket

**Earlier Pixel 11 Pro XL case.** The owner tried the two samples in PETG. The intended TPU socket remains unverified. [Current grip and case](../../pixel_grip/README.md).

[V9 instructions at the time](https://github.com/arthow4n/vibe-modelling-3d/blob/4df2cf8785cb4a4f2eeb063fdb1c144a93e3c025/model/pixel_11_pro_xl_case/README.md) · [Assembly](../renders/v9/assembled.png) · [Sections](../renders/v9/lock.png) · [Parametric geometry](../bayonet.py) · [STEP checks](../check_bayonet.py) · [Toolpaths](../bayonet_paths.py)

## What changed after the V8 review

Coordinates are in mm, looking at the back with the camera up. Positive Z points out of the phone from the flat outer face. The reconstructed repository phone is the reference. The comparison uses [V8 geometry](quarter.md), which the owner declined to print.

| Dimension | V8 | V9 |
|---|---:|---:|
| Base including hidden engagement, locked X × Y | 60 × 46.85 | 47.67 × 47.67 |
| Exposed base envelope including stop | 35.4 × 46.85 | 34 × 39.8 |
| Hinge eye envelope across axle × depth | 23.36 × 8.6 | 15 × 8.6 |
| Eye centres apart / individual width | 17.6 / 5.76 | 9.8 / 5.2 |
| Axle length / heel width across arms | 30 / 32.4 | 20 / 24.04 |
| Deck / top of eyes in unloaded operating position | 2 / 10.05 | 2.2 / 10.25 |
| Actuator axis (X,Y) / distance from centre | (+8,+23) / 24.35 | (0,0) / 0 |
| Bare TPU back / fixed projection below camera | 3.4 / 0 | 3.4 / 0 |
| Flat fraction under a centred Ø56 disc | 31% | 50.2% |

The locked bounding rectangle shrinks about 19% despite the slightly longer hidden Y dimension. Four 28° lugs sweep within Ø49. The top face of the interrupted collar is 1.8 above the case, 0.4 below its stationary neighbour. Its two 6.4 × 2.55 finger pockets are 1.05 deep, with 0.32 edge rounds. Their centres sit at radius 14.62 and angles −51° and 129° from +X when locked. The collar is broader than the old dial, but its entire rim is closer to centre than the old dial axis. Access with large fingers or gloves is uncertain.

Keeping two shorter eyes leaves a gap for the central clip-away web and supports the shaft at two points. Their closer spacing can increase reactions under a twisting load. The heels narrow to 15.64 inside and flare to 24 above the hinge. The central Ø23.8 gauge clears. Check finger comfort near the heels. Axle diameter stays 4.8. The 45° crown shoulders leave a 1.54 flat instead of 2.74. The slightly taller deck provides room for two nested bearings. Allow another 0.50 outward at seat contact, plus bearing play.

## Load path and limits

The axle pulls on closed eyes integral with the centre swivel. Its double-cone race catches inside the stationary blue hub. That hub has a separate external double cone captured by the orange collar. The radial tongue on the hub keys into the TPU and provides both collar stops. Rotation of the hoop has no driving key to the collar. The incomplete collar wraps 310° and can flex or split in a real print. Check both bearings for binding and lateral opening.

The four lug centres are 26°, 116°, 206° and 296° at lock. The 1.20 thick lugs reach 8.50 radially beyond the central Ø32 throat. The flat seats are 1.10 thick and connect to the full back beyond radius 24.90 and to side webs between swept cavities. Each sweep spans 69°, leaving 21° between neighbouring sweeps before the local tongue cut. Printing outside down builds the roofs directly on the bed. The Ø49.8 opening envelope surrounds four radial windows and the key slot, through to the handset at depth 3.4. No slide track is needed.

At 0.50 outward travel the actual opposing STEP faces overlap by **83.927 mm² each, 335.71 mm² total**. V8 had 561.54 mm² under its two long rails and a separate single slide stop. V9 gives up 40% of that flat area to gain four distributed positive stops with no slide direction. Its thinner TPU lands and shorter lever arms can see higher local stress. An oblique pull may load only one shelf. There is no basis yet for a higher safe load.

Axial pull acts normal to flat seats with no helical ramp. A 0.35 square shoulder blocks circumferential motion once drawn into the seats. The primary pull does not supply the inward clearance needed to turn back out. Once unloaded the collar is free within its arc. An accidental combined push and twist, bearing drag, tilt, wear or TPU deformation can defeat the intended sequence. No spring, preload, clamp or friction threshold establishes a release force.

## Fit sensitivity

- A 31° window leaves 1.5° per side, about 0.42 at radius 16. The key has 1.3° per side. Taking up all its yaw can leave only 0.2° before the window edge. Centre the tongue and use the end stop. Recheck alignment if it catches.
- The chamber has 0.40 radial clearance. The collar flare and key cap start 0.30 below the outer plane. Their final approach leaves just 0.10 radial clearance there, about 0.071 normal to the taper. A 0.10 radial error can move the resting height. The passage roof at depth 1.45 leaves 0.15 above the unloaded lug. A combined 0.15 height error can bind the turn. A 0.20 loss of step height leaves only 0.15 of rotational stop.
- The closest centred PETG starts 0.60 from the handset. Inward travel, accumulated bearing play, warping or tilt can consume this. Check on a clean flat backing first. Never press through a bind.
- Nominal radial gaps are 0.42 at the collar and 0.46 at the swivel, about 0.30 and 0.33 normal to the sloped faces. Hinge clearances are 0.33 radial and 0.32 at each end. Stringing or a 0.3 closing error can fuse a race. These examples are sensitivity checks, not measured printer errors.

## Delivered STEP checks

CadQuery 2.8.0 reimports the four layouts. The small sample has the same hub and collar as the final grip. A centred 54 mm square around the TPU socket matches the shell. The separate guard and local end and control regions match V8. The phone seating, corner stops, protected keys, port gauges, pointed microphone and camera clearance checks carry over. The parked optical screen uses the hoop folded toward USB. It cannot predict flare.

- **Pull and peel.** Each of the four ledges independently intercepts its lug at 0.80 outward travel. A 3° tilt about the plane at Z −1.6 and a displacement 0.20 sideways plus 0.75 outward each hit the socket in eight azimuths. These are forced poses of rigid parts. They neither model impact nor exclude a flexible peel path.
- **Turn.** At 0.50 outward the collar fits at 0° and 1°. At 0.45 outward a ±2° rotation hits the step. At normal running height, angles from 0° through 38° every 2° clear the socket and hub. The tongue blocks 3° beyond either stop and meets the TPU at ±3° of hub yaw.
- **Partial turn.** Outward travel of 0.80 intersects the socket at every 4° through 36° and at 34°. At 37° that pose clears. The real release position is a small angular window. Use the full 38° stop and never carry at a partial angle.
- **Extraction.** At release, ten axial positions from 0 to 5 clear the socket in either sequence. At 0.90 lift a 0.20 lateral collar offset also clears in eight directions. This does not establish insertion at an arbitrary tilt.
- **Separate joints.** After virtual removal of only the three webs the hoop clears the rotor by over 0.30 from 0° through 180° sampled every 5°. The rotor clears the keyed hub and both collar positions through 360° sampled every 30°. Opposite axial displacements of 0.70 on the rotor and 0.65 on the collar each hit the hub. Full motion under load, elastic distortion and the effects of a jam are unknown.

**Lateral capture check.** The first whole-solid intersection returned zero for a 2 mm sideways displacement at mid-turn, inconsistent with the concentric sections. The revised check puts a 0.24 mm cube in the expected overlap and subtracts each STEP solid from it separately. On the interrupted side the witness must sit beside the collar gap. Both solids contain the cube for opposing displacements at 0°, 19° and 38°. This confirms rigid interference locally without relying on a total collision volume. Eight CAD groups passed in the full run and the corrected ninth passed on the focused `--check v9.rotary` rerun. Physical questions remain unresolved.

## QIDI Q2C • 0.4 mm

All four grouped STEP files opened individually in OrcaSlicer 2.4.2 without a visible edge warning. The full case reached GUI Preview on Generic TPU 95A, 0.16 Optimal. The estimates below come from separate centred slices of the paired STL exports with the project settings. Each primary slice completed without log notices, with automatic support off. No transfer or firmware test was performed.

| Layout | Profile | Filament | Estimate | Separate 30° support probe |
|---|---|---:|---:|---|
| Socket | TPU 95A assumed, 230/35 °C, 0.20 first then 0.16, two walls, 7% adaptive cubic, auto brim | 5.84 g | 43m 16s | None |
| Hub and collar | Generic PETG, 245 then 250 °C, bed 80 °C, 0.20, six walls, 60% adaptive cubic, brim off | 3.26 g | 8m 56s | None |
| Complete grip | Same PETG | 7.54 g | 38m 33s | Hinge |
| Shell and guard | Same TPU | 35.94 g | 4h 18m 59s | None |

TPU prints outside down, the guard on its foot. PETG prints on its concentric bearing faces with the collar at 19° and the hoop upright. Do not separate the nested components in the slicer. Generated support inside the eyes could fuse the shaft. Inspect bridging and remove only the three 0.52 webs.

The toolpath checks match each sliced input to the delivered STL and inspect linear extrusions at commanded widths. Both TPU layouts cover all four sampled shelf sections through Z 1.16 and open above. All four sampled shoulders continue through Z 1.48, giving a two-layer 0.32 step. Each sampled button skin has at least two strokes. The three scallops keep an open centre and the upper microphone has no marked overhang there. Both PETG layouts carry all four lug sections through six layers. Minimum sampled horizontal gaps are 0.409 at the collar and 0.450 at the swivel. At the axle the sampled radial and end gaps are 0.330 and 0.320. The longest marked overhang X strokes at the axle and crown fall from 13.008 and 2.642 in V8 to **8.530 and 1.442** at Z 7.2 and 41.6. The separate support probe places interface paths at Z 5.4–6.8. The shortened bridges may still sag. Line spacing cannot prove the print breaks free.

Prepare the [two process profiles](v4s.md) and run from the repository root. The separate grip support review can return 2. Inspect the report and physical unknowns independently.

```sh
d=model/pixel_11_pro_xl_case
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for stem in bayonet_trial bayonet_case
do
  ./evaluate_model.py "$d/$stem.py" --views none --slice --slice-placement center --slice-keep-run --report ".execution/$stem.json" --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4tpu.json --slice-filament model/tpu_damping_box/profiles/tpu95a.json
done
for stem in bayonet_pair bayonet_ring
do
  ./evaluate_model.py "$d/$stem.py" --views none --slice --slice-placement center --slice-keep-run --report .execution/$stem.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4spetg.json --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
done
./execute.py "$d/bayonet_paths.py" .execution/bayonet_trial.json .execution/bayonet_pair.json .execution/bayonet_case.json .execution/bayonet_ring.json
./execute.py "$d/verification.py" --variant V9
./execute.py "$d/bayonet_view.py"
```
