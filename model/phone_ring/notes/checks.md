# P3 engineering evidence

## Choice of load path

A twist-on bezel could back out under repeated swivel torque. Two 14 × 8 mm rectangular posts instead key the outside bezel through the plate and inside flange, with 0.30 mm nominal clearance per side. Two removable transverse clips bear on the flange. The resulting rear projection limits this approach to the open-backed test fixture. The loop loads the pin between two 6 mm cheeks. The swivel foot bears under a continuous 2.8 mm thick lip with 3.2 mm radial overlap. The printed studs, clip shoulders and upright pin are potential layer-separation sites. No measured material data, load target or retention force is available.

## Geometry and operating limits

Run from the repository root with CadQuery 2.8.0 using the project environment.

```sh
./execute.py model/phone_ring/verification.py --variant P3
./execute.py model/phone_ring/views.py
```

All four CAD groups passed. The three physical questions remain UNKNOWN. The STEP check matters here because the reader must keep nine independent solids on each plate, including six easily confused small washers. Each reimported solid matched a unique source body by position within 0.001 mm and volume within 1e-5 relative tolerance.

- The Ø59.4 plug slides axially through Ø60. The flange and bezel each span Ø70. Translation tests cover the keyed path and the Ø38 journal through the lip. A 2° attempted key rotation interferes. The straight walls have no axial undercut before the clips enter.
- Insertion tests move the pin and compressed clip proxies along their slots and lower the barrel and washers between the cheeks. Each clip has a 3.0 mm body, 4.2 mm across the free shoulders and a 1.2 mm split. A prescribed 0.45 mm inward displacement per tip leaves 3.3 mm across the shoulders for a 3.4 mm opening. This is a space check only. The short fork is the highest concern for strain and fingertip release. Locked-state controls find obstruction to withdrawal of the clips, pin, loop, bezel and rotor. Reversing the released paths permits disassembly.
- With nominal washers and centred axes the test checks all component pairs at rest, folds every 5° including endpoints and turns the swivel every 15° with varying fold. Ø38 and Ø45 rotating surfaces have 0.30 mm radial running clearance throughout a full turn. All noncircular moving parts above the journal clear the stationary lip by height. The Ø6 pin runs in Ø6.6 holes with a small relieved roof.
- For continuous folding, a point at local coordinates y,z relative to the axis has height change from the axis of y sin θ + z cos θ. For 0–180° the positive-y loop and neck stay at least 7.6 − 5.4 = 2.2 mm above the deck. The chamfered barrel sweeps radius at most √(5.4² + 3.4²) = 6.38 mm. Barrel and neck fit between the cheeks. At the inner cheek edge x = 9 the hoop starts at y ≥ 24 − √(17.3² − 9²) = 9.22 mm, beyond the cheek corner radius of 8.49 mm. The head and short clip sit farther out along X, and even a freely turning clip sweeps under 7.16 mm radius. The folded far edge clears the bezel by at least 2.8 mm for nail access. These are nominal bounds, excluding tilt, print errors, elastic distortion and wear.

## QIDI Q2C toolpaths

OrcaSlicer 2.4.2 accepted both matching STLs on separate centred 270 × 270 mm beds, with the configured corner exclusion. Both final 30° automatic tree probes generated no support. The first trial pointed to bridges at the post and pin slots. Changing their roofs to 45° slopes with a 0.9 mm crown removed those support requests. Remaining short bridges still need good cooling. Inspect the slot roofs for sag and check the tall head-down axle for poor adhesion or layer cracks. STEP GUI import was not tested.

Positive-extrusion linear paths reviewed with `physical_analysis.manufacturing` showed inner and outer walls on every PETG part. The three clips retained separate 0.90 mm beams across their middle with 1.20 mm clear between them. The pin section at Z34.6 and both post sections at Z15 showed 3.40 mm openings. The barrel at Z5.4 and cheek at Z14.4 showed 6.59 mm openings. PETG layer counts were plate 15, flange 35, bezel 99, swivel 101, loop 54, pin 197 and each clip 12. TPU columns showed 7/8/10 extrusion layers for the large washers and 5/6/7 for each row of small washers.

Reproduce from the root. The PETG process changes only name, wall count and sparse fill from the project reference. TPU uses the existing 95A study profile. Nominal nozzle settings were 245 then 250 °C PETG and 230 °C TPU. Check the actual spool and surface before printing.

```sh
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
mkdir -p .execution/p3
python3 - "$p/qidi-q2c-0.20-standard-adaptive-cubic-7.json" <<'PY'
import json, sys
profile = json.load(open(sys.argv[1]))
profile.update(name="P3 PETG", wall_loops="4", sparse_infill_density="30%")
json.dump(profile, open(".execution/p3/petg.json", "w"))
PY
./evaluate_model.py model/phone_ring/phone_ring.py --views none --slice --slice-placement center --slice-keep-run --report .execution/p3/phone_ring.json --summary \
  --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/p3/petg.json \
  --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
./evaluate_model.py model/phone_ring/friction.py --views none --slice --slice-placement center --slice-keep-run --report .execution/p3/friction.json --summary \
  --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
  --slice-process model/filament_swatch_box_study/notes/quiet_q1_profiles/tpu_020_2walls_7percent.json \
  --slice-filament model/tpu_damping_box/profiles/tpu95a.json
```
