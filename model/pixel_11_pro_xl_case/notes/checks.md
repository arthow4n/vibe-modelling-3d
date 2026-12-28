> **Closed historical record.** [Current case](../../pixel_grip/README.md) · [Retirement and owner requirements](ring_history.md). All procedures below belong to the old checkout. Do not print.

# P5 engineering record

## What the P5 print changed

The [owner’s P5 report](https://github.com/arthow4n/vibe-modelling-3d/blob/46a01f2ead47e64353a2d7a85ca671cfaf6ec3a6/model/phone_ring/README.md#p5-print-report) supersedes the bench recommendation. The sections below preserve the original design, digital checks and trial plan. The embedded dimensions and slicer profiles describe the repository reference.

P5 reused the nominal 0.70 mm radial and 0.60 mm end gaps of the [earlier sunglasses coupon](https://github.com/arthow4n/vibe-modelling-3d/blob/46a01f2ead47e64353a2d7a85ca671cfaf6ec3a6/.codex/skills/cadquery-3d-design/references/print-in-place-hinges.md#interpret-clearance-and-physical-evidence) even though the owner had already requested less play. That was a poor basis for selecting a hinge fit. The [subsequent case history](https://github.com/arthow4n/vibe-modelling-3d/blob/46a01f2ead47e64353a2d7a85ca671cfaf6ec3a6/model/sunglasses_case/notes/mechanism_history.md) records play in the full case and tilt even in a tighter sample. The [dental rotary trial](https://github.com/arthow4n/vibe-modelling-3d/blob/46a01f2ead47e64353a2d7a85ca671cfaf6ec3a6/model/dental_travel_case/notes/quick_rotary.md) likewise worked while feeling slightly loose. The latter used a different mechanism and supplies no hinge tolerance.

The toolpath check asks whether modeled extrusion strokes remain separate. The motion check turns a centred loop about a prescribed axis. Neither measures how far the printed loop shifts or tilts under the finger, or the torque needed to fold it. A larger gap can help separation while allowing unwanted motion. The report establishes unacceptable feel without identifying its cause. Likewise, reducing rear projection alone left both the hinge and housing unacceptably bulky for the intended case.

## What changed

P4 kept the unit together but left fork tips, slits and a long catch on each side. A bayonet would need a separate anti-rotation stop and open entry paths. A rigid plate with concealed slides would still have moving pockets. P5 uses the elasticity of the entire TPU aperture and a continuous keyed oval. The flexible plate is a deliberate change from P4. This design cannot be substituted directly into a rigid case. No joint needs a removable key.

The ring and U-shaped carrier print as an interlocked pair on their broad sides. Printing the loop above the assembled rotor would start it in air or trap support behind it. The separate through-slot rotor lets the paired hinge start on the bed, then accepts the upright loop from below. The foot seats behind a tapered shoulder. No cover hides old clips. The cap is the actual bearing backstop and the hoop closes around blind pivots.

The [sunglasses hinge](https://github.com/arthow4n/vibe-modelling-3d/blob/46a01f2ead47e64353a2d7a85ca671cfaf6ec3a6/.codex/skills/cadquery-3d-design/references/print-in-place-hinges.md) informed the starting clearances. Its physical result applies only to that print. P5 replaces the old pin with two integral cones. Each starts at radius 3.6, tapers 1:1 to a 0.2 tip radius and reaches 2.8 mm into the barrel beyond the 0.6 end gap. At the socket entrance each pivot is Ø6. Matching sockets add 0.70 radially, about 0.495 normal to the slope. Across the central 16.8 mm barrel the sockets leave a solid core. The print pose is upright relative to the future module, laid over 90° about X onto the bed.

Independent friction washers would require access or assembly gaps at the pivots. P5 drops separate drag settings. The replaceable TPU cap presents a rear thrust surface with 0.4 mm nominal clearance, no designed preload. In intentional service only, support the bare housing off the plate over a tray and ease the rotor back evenly to unseat the cap. Avoid loading the hinge. Stop if stuck. Service effort and reuse are unverified.

## What holds it

An outward pull goes from the loop through the paired pivots, carrier heel, rotor shoulder and housing into the broad flange. At the face of the plate the flange extends 4.9 mm beyond the aperture on both axes. In the reverse direction a continuous ridge reaches 1.25 mm beyond the aperture. The shape keys the mount independently of the revolving journal. Release expands the aperture, with no angular unlock position. The TPU cap bead catches inside the housing by 1 mm radially and does not carry the primary outward pull.

The clearance proxy expands both aperture radii by 1.5 mm, about 5% on the short axis and 4.4% on the long one. The sheet actually bends and peels locally. The separate skirt proxy retracts the cap bead by 1.15 mm into the annular space behind its wall. These are prescribed displacement envelopes. They do not solve force, recovery, wrinkling, strain concentrations or unintended roll-off. A soft plate can flex under a corner load even if straight withdrawal is blocked in CAD. The rim has about 0.2 mm axial room before the lower ramp begins, plus travel up the slope. The key has angular play.

For a centred axial pull F the ideal pivot reactions share F/2 each. A single-sided catch may see nearly F. The 45° surfaces can also push each ear outward by a comparable force in a frictionless contact model. At Ø6 each gross area is 28.3 mm². Nominal direct shear per newton of total pull is about 0.018 MPa shared or 0.035 MPa one-sided, excluding local cone contact and root bending. A force perpendicular to the loop centre offset can apply 24 N·mm per newton at the hinge. Do not infer allowable load from these ratios. Ear spreading, tapered heel bearing, layer adhesion, the narrow rotor corners and TPU peel could govern first. No calibrated properties or required force were supplied.

## Geometry checks

The shared verification CLI returns six CAD passes and five physical UNKNOWN questions. The assembly uses the same named parts and local prescribed poses as the renderings. Native assembly snapshots verify print placement. Interference thresholds are below 1e-6 mm³ for clearance and above 0.01 mm³ for intended obstruction. Sampling describes nominal aligned parts only.

- The STEP kits retain four PETG solids and two TPU solids at the intended positions. Reimport checks matter because two independent hinge solids must retain registration. Centre tolerance 0.001 mm, relative volume tolerance 1e-5.
- All installed pairs are clear. The Ø60 witness fits through the bare plate. ±10° key rotation, outward 0.3 mm and inward 1.5 mm encounter the undeformed plate. The flange still catches the expanded aperture. The entire upright module clears it at sampled displacements through 60 mm, steps up to 10 mm. A folded loop moved 17.5 mm inward encounters the plate. Reverse the upright path to install.
- Assembly checks feed the paired hinge through the rotor and the complete rotor through the housing, with the cap absent. Samples span 60 mm to zero, steps up to 12 mm. The narrowest rectangular slot is 33.7 × 11.4 versus a 33 mm hoop and 10.8 mm carrier depth. The cap enters over 7 mm in half-millimetre steps with the skirt compressed, then returns inside its groove. Negative controls obstruct individual axial escapes of the heel, rotor and cap, sideways translation of carrier and rotor, and seated cap movement in either direction.
- Both hinge bodies start at bed level with more than 0.45 mm surface separation. Attempted barrel shifts of ±1 mm axially and ±1.5 mm transversely encounter the pivots or ears. Folding sampled every 5° including 0° and 180° retains over 0.45 mm to the carrier and over 1 mm above the deck. The hub corner sweep is at most √(5.4² + 3.9²) = 6.66 mm about an axis 7.8 mm above the deck. The hoop at x = 9 starts 10.17 mm from the axis along the loop, beyond the ear corners at 7.64 mm. The lower folded band has 2.4 mm nominal lift space above the deck. The offset band sits higher at the other end.
- The Ø38 journal and Ø45 foot have 0.30 mm radial clearance at cylindrical lands. Circular symmetry allows continuous rotation. Checks at 15° intervals include housing, plate and cap. A 3.2 mm shoulder overlap, closed rear face and blind ears interrupt selected straight paths. The dust section shows remaining channels, including the carrier fit. These are geometric barriers only.

## QIDI Q2C and print review

CadQuery 2.8.0 and OrcaSlicer 2.4.2 processed the two complete, separate material layouts on centred 270 × 270 mm beds. PETG used 245 then 250 °C, four walls, 30% adaptive cubic. TPU 95A used 230 °C, two walls, 7% adaptive cubic and automatic brim. Both used 0.20 mm layers and a 0.4 mm nozzle. Confirm spool settings. No structured notices or proposed supports in either 30° automatic tree probe. Slices use matching STLs. Orca GUI STEP import was not tested.

- PETG uses **no brim** after the automatic trial put brim near the joint. The loop and carrier have separate bed footprints. The flat hoop and broad carrier face avoid suspended starts. Both sides of the conical interface grow on 45° slopes, ending in a short Ø0.4 truncation. No horizontal through-pin bridge, enclosed support or sacrificial ties to remove. Orca marked some internal bridges but no external bridge or support role in the hinge. Reject stray material bridging the moving seam. Clean the bed and check first-layer spread before attempting release.
- The housing sits on its flange, with a continuous rising bead, sloping bearing and cap groove. The wide end of the rotor sits on the bed. The first heel reached too close to the circular rim, leaving about 0.45 mm at a lower corner. Reducing its half-width from 21 to 19.6 mm retains 2.75 mm engagement per end and at least 1.21 mm nominal radial wall at the limiting slot corner. Local Orca width sections through all four upper corners at Z5.6–8.0 in 0.2 steps showed about 0.86–1.21 mm total wall coverage. Do not assume a solid cross-section. The TPU plate and cap print flat with 15 and 28 wall layers respectively. Remove TPU brim fully before fitting.
- The [path check](https://github.com/arthow4n/vibe-modelling-3d/blob/46a01f2ead47e64353a2d7a85ca671cfaf6ec3a6/model/phone_ring/hinge_paths.py) compares the retained STL input byte-for-byte with the delivered mesh. It splits the isolated right-hand pair by the mid-gap surface using segment endpoints and midpoints, checks for both tips and both bodies on all 54 layers, and rejects support or brim there. It models positive linear extrusion as strokes of reported width. Sampling at ≤0.04 mm along each segment and subtracting 0.04 mm from nearest sampled distances bounds endpoint interpolation error for each pair. Bounds on nominal projected edge separation are 0.449 mm on the same layer (26) and 0.401 mm between neighbours (21/20). Adjacent comparisons include both directions. The [hinge view](https://github.com/arthow4n/vibe-modelling-3d/blob/46a01f2ead47e64353a2d7a85ca671cfaf6ec3a6/model/phone_ring/renders/hinge.png) uses those same paths. This screen excludes extrusion errors, pressure effects, strings, sag, nozzle rub and material sticking.

## Physical trial

1. Record actual first-layer spread, cone freedom, side play and any whitening. Start unloaded, then try ten full folds and revolutions. Inspect both roots and check the pivot tips remain seated. Reject fusion or any jump out of the sockets.
2. Mark the initial ear spacing and cap position. Over padding check repeated mounting, inversion and gentle pulls. Separate thumb pressure on the housing from loads applied through the ring. Stop on permanent spread, layer opening, a shifting cap, rim roll, cracking or binding.
3. For a later quantified test, restrain only the plate edges over a tray. Apply measured increasing pulls through the loop with a force gauge, first centred and then off-axis on a fresh specimen. Record force, displacement and residual play at each increment. Stop at first damage or slip. Repeat after cycling and resting before setting any working limit. No valuable load or drop trial.
4. Compare clean motion with motion after rubbing against pocket fabric in both states. Inspect the seams, brush, repeat and note any remaining grit, new play or stiffness. This is a lint challenge, not an ingress certification.

## Reproduction

Run from the repository root with writable HOME for Orca's retained jobs. The PETG process changes the reference name, walls, sparse percentage and brim. Keep the two reports and retained jobs until the path and view scripts finish.

```sh
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
mkdir -p .execution/p5
python3 - "$p/qidi-q2c-0.20-standard-adaptive-cubic-7.json" <<'PY'
import json, sys
profile = json.load(open(sys.argv[1]))
profile.update(brim_type="no_brim", name="P5 PETG", wall_loops="4", sparse_infill_density="30%")
json.dump(profile, open(".execution/p5/petg.json", "w"))
PY
./evaluate_model.py model/phone_ring/phone_ring.py --views none --slice --slice-placement center --slice-keep-run --report .execution/p5/phone_ring.json --summary \
  --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/p5/petg.json \
  --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
./evaluate_model.py model/phone_ring/friction.py --views none --slice --slice-placement center --slice-keep-run --report .execution/p5/friction.json --summary \
  --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
  --slice-process model/filament_swatch_box_study/notes/quiet_q1_profiles/tpu_020_2walls_7percent.json \
  --slice-filament model/tpu_damping_box/profiles/tpu95a.json
./execute.py model/phone_ring/verification.py --variant P5
./execute.py model/phone_ring/hinge_paths.py .execution/p5/phone_ring.json
./execute.py model/phone_ring/views.py .execution/p5/phone_ring.json
uv run --locked python -m pytest -q tests/test_product_verification.py tests/test_product_verification_cli.py tests/test_product_verification_entrypoints.py tests/test_manufacturing_paths.py
```
