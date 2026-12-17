# P4 engineering evidence

## Choice of load path

The first design used the long clips to assemble the plate and module together. Releasing them also opened the bearing. P4 uses them only to close the bearing. A keyed pilot passes through the plate from inside, with two flat tabs cut into the plate itself. Unlike a twist release, the mount has no release angle that swivel drag could select. The tradeoffs are extra plate openings, two simultaneous tab movements, inside access and exposed service parts on the back. A future case would need space for these parts and testing of its own.

An outward pull runs through the pin between two 6 mm cheeks, the Ø45 foot, the continuous lip (2.8 mm thick, 3.2 mm radial engagement before its face chamfer), two 14 × 6.4 posts, the long forks and the flange. The side lands extend 5 mm beyond the window radius. The tabs block the opposite direction. They do not have to carry the primary outward load. Under a centred force F, ideal equal sharing gives F/2 per post. One-sided engagement could put F on one post. A transverse force F at the 24 mm loop offset contributes up to 24 F N·mm with F in newtons. Avoid trusting symmetry, especially across the narrow clip beams and layer lines. No force target, material calibration or strength rating is available.

## Geometry and operating limits

Run from the root with CadQuery 2.8.0. Keep the existing named parts and local poses for flexible proxies and the shared native assembly snapshots for print layouts.

```sh
./execute.py model/phone_ring/verification.py --variant P4
./execute.py model/phone_ring/views.py
```

All five CAD groups passed. Four physical questions remain UNKNOWN. The STEP check matters because the reader must keep nine independent solids on each plate, including six easily confused small washers. Each reimported solid matched a unique source body by position within 0.001 mm and volume within 1e-5 relative tolerance. The first relief outline left two disconnected slivers beside the slots. Moving the access openings away from the circular window restored solid guides. The checks now require a single connected plate through the tab stroke.

- Nominal radial clearance is 0.30 mm, with 0.30 per key side. At ±2° the key meets solid plate. The flange is blocked at +0.5 mm. An inward 1 mm attempt is blocked even with either tab open at centred and ±0.3 mm longitudinal positions. CAD uses under 1e-6 mm³ overlap for clearance and over 0.01 mm³ for obstruction.
- Each 2.4 × 3 tab covers 1.4 mm of ear with 0.3 axial play. The prescribed end-loaded cantilever curve at 6 mm spread per side over 54 mm gives about 2.7 mm at the centre and 2.0 at the nearer edge of the 10 mm ear. This leaves about 0.6 mm nominal release margin there. The small-deflection surface strain estimate 1.5 × 2.4 × 6 / 54² is about 0.74% before root concentration. This screens travel only. Actual deflection, recovery, fatigue, tilt and nail access need a print. The check samples 0–6 mm in 1 mm steps inside the relief and fits a 6 × 3 mm access gauge at each free end.
- With both tabs spread, the checks move all eleven installed module bodies together toward the inside from 0 to 60 mm, with steps up to 10 mm, and reject folded extraction. Straight extrusion of the open plate section and the upright upper assembly inside Ø60 allow axial passage. Reverse the path to mount. No claim for tilted insertion. The Ø27 boss pilots the Ø28 washer bore and stops the bare foot after 0.6 mm seated travel. The closed ring around the pilot and both washers threaded onto the axle stay captive independently of the plate.
- Insertion tests move the pin and compressed clip proxies along their slots and lower the barrel and washers between the cheeks. Each clip has a 3.0 mm body, 4.2 mm across the free shoulders and a 1.2 mm split. A prescribed 0.45 mm inward displacement per tip leaves 3.3 mm across the shoulders for a 3.4 mm opening. This is a space check only. The short fork is the highest concern for strain and fingertip release. Locked-state controls find obstruction to withdrawal of the clips, pin, loop, bezel posts and rotor. Reversing the released paths permits disassembly.
- With nominal washers and centred axes the test checks all component pairs at rest, folds every 5° including endpoints and turns the swivel every 15° with varying fold. Ø38 and Ø45 rotating surfaces have 0.30 mm radial running clearance throughout a full turn. All noncircular moving parts above the journal clear the stationary lip by height. The Ø6 pin runs in Ø6.6 holes with a small relieved roof.
- For continuous folding, a point at local coordinates y,z relative to the axis has height change from the axis of y sin θ + z cos θ. For 0–180° the positive-y loop and neck stay at least 7.6 − 5.4 = 2.2 mm above the deck. The chamfered barrel sweeps radius at most √(5.4² + 3.4²) = 6.38 mm. Barrel and neck fit between the cheeks. At the inner cheek edge x = 9 the hoop starts at y ≥ 24 − √(17.3² − 9²) = 9.22 mm, beyond the cheek corner radius of 8.49 mm. The head and short clip sit farther out along X, and even a freely turning clip sweeps under 7.16 mm radius. The folded far edge clears the bezel by at least 2.8 mm for nail access. These are nominal bounds, excluding tilt, print errors, elastic distortion and wear.

## QIDI Q2C toolpaths

OrcaSlicer 2.4.2 accepted each centred STL layout on QIDI Q2C with the configured corner exclusion. Both actual material profiles used 0.4 mm nozzle, 0.20 mm layers, automatic brim and no primary support. Neither 30° automatic tree probe generated support or flagged notices. The 45° slot roofs retain the short 0.9 mm crowns from P3. Check for sag and layer cracking, particularly at the upright pin and post slots. The flat plate puts beam bending in the bed plane. Check brim removal at both tab gaps before flexing. STEP GUI import remains untested.

The shared positive-extrusion reader in `physical_analysis.manufacturing` found inner and outer walls on all 18 separate parts. PETG wall layer counts were 15 plate, 19 flange, 81 bezel, 101 swivel, 54 loop, 197 pin and 12 on each fork. At Z1.6 six continuous wall passes across each tab gave approximately 2.40 mm coverage at its centre. At Z1.2 all three fork midsections retained two 0.90 mm beams separated by 1.20 mm. Both post slots at Z12 and the axle slot at Z34.6 showed 3.40 mm clear. TPU wall layers left to right were 7/8/10 for swivel and 5/6/7 for both hinge rows. These are slicer paths and nominal widths. No printer was driven.

Reproduce from the root with a writable home directory for retained Orca runs. In Cloud the default home was read-only, so the slice commands used a workspace scratch home. The PETG process changes only name, wall count and sparse fill from the project reference. TPU uses the existing 95A study profile. Nominal nozzle settings were 245 then 250 °C PETG and 230 °C TPU. Check the actual spool and surface before printing.

```sh
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
mkdir -p .execution/p4
python3 - "$p/qidi-q2c-0.20-standard-adaptive-cubic-7.json" <<'PY'
import json, sys
profile = json.load(open(sys.argv[1]))
profile.update(name="P4 PETG", wall_loops="4", sparse_infill_density="30%")
json.dump(profile, open(".execution/p4/petg.json", "w"))
PY
./evaluate_model.py model/phone_ring/phone_ring.py --views none --slice --slice-placement center --slice-keep-run --report .execution/p4/phone_ring.json --summary \
  --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/p4/petg.json \
  --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
./evaluate_model.py model/phone_ring/friction.py --views none --slice --slice-placement center --slice-keep-run --report .execution/p4/friction.json --summary \
  --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
  --slice-process model/filament_swatch_box_study/notes/quiet_q1_profiles/tpu_020_2walls_7percent.json \
  --slice-filament model/tpu_damping_box/profiles/tpu95a.json
```
