# V7 • A smaller base with two deliberate release steps

**Earlier Pixel 11 Pro XL case.** This version used a turning base and detents in the TPU track. [Current grip and case](../../pixel_grip/README.md).

[V7 instructions at the time](https://github.com/arthow4n/vibe-modelling-3d/blob/69acabc2daf46ac634bc008626d1f6105c7bedbe/model/pixel_11_pro_xl_case/README.md) · [Comparison](../renders/v7/compare.png) · [Contact sections](../renders/v7/contact.png) · [Removal](../renders/v7/release.png) · [PETG trial record](https://github.com/arthow4n/vibe-modelling-3d/commit/1395ce068f05c6f11a0a690a7cd548a82f7f2f6a)

Sheng-Han reported almost no contact and possible drop-out with both trial pieces in PETG. The cause and forces are unknown. The V6 nominal interferences were small enough to disappear in a 0.40 mm local clearance-loss scenario. This comparison motivates a larger obstacle in each step. It cannot diagnose the earlier print.

## What changes in use

| Nominal dimension | [V6](key.md) | V7 |
|---|---:|---:|
| Flat-sided base above the case | 39.8 × 35.3 mm | 32.8 × 30.2 mm |
| Deck above case | 3.20 mm | 2.00 mm |
| Height folded | 11.25 mm | 10.05 mm |
| Hidden paddle | 60 × 12 × 1.25 mm | Same |
| Central throat width away from bumps | 35.2 mm | 30.4 mm |
| Ear reach past each straight edge | 12.4 mm | 14.8 mm |
| Projected bearing area at first lift | 272.17 mm² | 332.08 mm² |
| Rotational interference per ear | 0.24 mm | 1.05 mm |
| Slide interference per side at cylindrical neck | 0.20 mm | 0.65 mm |
| Flat contact under a centred Ø56 solid disc | 40.9% | 49.2% |

**Lock.** Turning the flats back to horizontal seats the two PETG ears under a 1.20 mm TPU shelf. A 0.15 mm outward lift brings 166.04 mm² per ear into nominal contact. The sector ends block further rotation and the pocket walls block direct sliding. Even at the release angle, before sliding, 109.14 and 167.00 mm² remain under the shelf. The smaller throat adds about 22% total locked contact. Peel, twisting, hinge leverage, in-plane bending of the paddle and separation between printed layers could still cause failure.

**Turn.** Both rounded tips sweep past opposed TPU lobes at 16° clockwise. Each lobe has a 3.2 mm outer radius and a blind Ø3.2 relief behind it, leaving a curved 1.6 mm wall over a continuous 1.2 mm skin. Nominal contact begins around 7° from rest. The intended motion loads and then unloads these lobes before reaching the 40° end stop. Expect some initial free movement. One continuously tight fit would make the swivel and the release harder to distinguish.

**Slide.** At 40° the paddle enters the diagonal passage. After 6 mm toward USB the Ø29.6 neck meets a 28.3 mm throat between the second pair of bumps. Interference reaches 0.85 mm per side at the flare in the nominal rear plane. Continue to 31 mm before lifting. The 60.8 × 12.8 exit remains centred 31 mm below the phone centre. Neither turning alone nor lifting alone is the intended release.

**Spin.** The rotor turns inside the base through 360°. A Ø25.70 ridge between Ø23.94 exits gives 0.88 mm nominal radial capture, down from 0.98 mm. The 0.52 mm radial clearance gives about 0.37 mm normal clearance on the 45° flanks. A seized swivel could transmit torque to the base. The shorter rim gives less area to grasp. Try turning it with the hoop upright and reject a grip that needs the hoop as a lever.

**Remove.** All PETG comes off together. The 3.4 mm back stays flat below the camera. The central opening reaches 15.2 mm above the centre and the diagonal exit reaches 52.83 mm below it. The handset is exposed through the slot. A narrow accessory can rock. The rigid parts have 0.80 mm nominal clearance to the phone, but combined axial play, pressure, grit and TPU flex can consume that space. No charging or holding claim.

## Print-first decision

Use the complete PETG cartridge and 70 × 80 × 3.4 mm TPU 95A track. The track reproduces the case pocket without the surrounding rails. Test it flat against a rigid backing, then over padding in different orientations. Try turning the swivel repeatedly with the selector locked. Try a gentle pull with the selector horizontal, then with it at 40° but before sliding. Check that gravity alone cannot start the slide and that both detents recover after ten release cycles and a rest. Stop if a lobe folds over, the base follows ordinary swivel motion, the rim cannot be grasped, or the module moves out without both deliberate steps.

A rigid PETG receiver would need a separately designed compliant mechanism. Do not force the PETG grip through a PETG copy of this track. If the TPU turn is excessive, compare a fresh coupon with ROTATE_BUMP reduced by 0.10 mm in [indexed.py](../indexed.py). If the slide alone binds, reduce SLIDE_BUMP by 0.10 mm instead. For a weak step, first confirm full seating and inspect actual printed widths and relief holes. Change only one parameter per trial and regenerate both TPU layouts after choosing a value. The shipped values are the sole configurations checked here.

## Digital checks

The [shared STEP checks](../check_key.py) and [contact checks](../check_indexed.py) passed nine groups covering eleven CAD questions. Eleven physical questions remain unknown. The CLI returns unresolved_evidence.

- Each of four actual lobe regions on each reimported TPU plate clears before and after its peak. At the peak it intersects the mating STEP by more than 0.05 mm³ at Z offsets −0.20, 0 and +0.15 mm, both nominally and with a separate 0.40 mm displacement away from that lobe. The latter represents a hypothetical 0.20 mm loss on each surface. Residual nominal radial interference is 0.65 mm turning and 0.25 mm sliding at the neck. This is a local sensitivity check, not a measured process tolerance or a simulation of flex.
- With just the four detents masked, each ear still blocks 0.40 mm lift at 0°, 10°, 20°, 30°, 35° and 40°. The pocket blocks a locked 1 mm slide, 7 mm travel at sampled turns through 37°, 5° overtravel at both ends, 3° tilts and offset tugs in eight directions. Travel near 40° has clearance. The tests do not exclude a combined elastic snag.
- Masking the detents isolates passage from required deformation. The base clears every 2° through the turn and every millimetre through the slide. Eight exit lift positions clear the shell, phone and guard. The coupon matches the corresponding shell crop. The selector meets the throat by 0.35 mm inward travel.
- After virtual trimming, the V4C hinge crop matches, the Ø23.8 finger gauge clears, the fold clears every 5° over 180° and the swivel every 30° over 360°. Both axial directions encounter the race by 0.70 mm. The phone seating and optical checks use the repository phone. Solid comparisons preserve the V5 guard, open lower ports, covered controls and pointed mic.

## QIDI Q2C • 0.4 mm • OrcaSlicer 2.4.2

Each grouped STEP opened individually in Orca at 0.003 linear and 0.50 angular deflection without an edge warning. The case reached Preview under the GUI Generic TPU 95A 0.16 Optimal preset. The estimates below use the archived mesh inputs and [repository profiles](v4s.md) with generated supports off. Each primary slice completed without log notices. No transfer or firmware test.

| Layout at 100%, centred | Material | Estimate | Separate support probe |
|---|---:|---:|---|
| TPU track | 8.36 g | 1h 00m 57s | None |
| PETG grip | 6.96 g | 35m 25s | Hinge and crown flagged |
| TPU shell and guard | 33.88 g | 4h 06m 04s | None |

Use the [print settings](https://github.com/arthow4n/vibe-modelling-3d/blob/69acabc2daf46ac634bc008626d1f6105c7bedbe/model/pixel_11_pro_xl_case/README.md#at-a-glance), TPU 230 °C and PETG 245 °C first then 250 °C. TPU prints exterior down with the broad guard foot down. The pocket widens above the shelf. PETG prints on the paddle and rotor together with the hoop upright. Keep the nested components grouped. Generated supports could jam the bearing.

[Measured toolpaths](../indexed_paths.py) place both TPU slide edges at |X| 14.151–14.156 and the angular contacts at 27.829–27.838 mm in the sampled sections. Both ear centre lines carry material from radius 14 to 29 through six layers with individual inter-line gaps up to 0.083 mm. The original single uninterrupted stroke-coverage check flagged a 0.029 mm gap at Z 0.60. The revised check measures all gaps across each ear and flags any at least 0.10 mm wide. This does not establish bonding.

The outer temporary webs lean from |X| 12.55 on the rotor to 14 under the hoop so the smaller base retains V4C arm support. All three webs show extrusion on ten sampled layers. The minimum sampled swivel gap is 0.511 mm horizontally. Hinge gaps are 0.329 radial and 0.320 axial. Longest marked X overhang strokes are 13.01 mm at the axle and 2.64 mm at the crown. Check sag, fusion, first-layer spread and strings. The shell paths retain at least two lines across sampled key skins, the open central 8 mm of each port above its sill and no marked upper mic overhang.

From the repo root, prepare the two JSON profiles per the V4S recipe above. Review the PETG support probe even when the evaluator returns 2.

```sh
d=model/pixel_11_pro_xl_case
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for stem in indexed_case indexed_trial
do
  ./evaluate_model.py "$d/$stem.py" --views none --slice --slice-placement center --slice-keep-run --report ".execution/$stem.json" --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4tpu.json --slice-filament model/tpu_damping_box/profiles/tpu95a.json
done
./evaluate_model.py "$d/indexed_ring.py" --views none --slice --slice-placement center --slice-keep-run --report .execution/indexed_ring.json --summary --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process .execution/v4spetg.json --slice-filament "$p/generic-petg-qidi-q2c-0.4.json"
./execute.py "$d/verification.py" --variant V7
./execute.py "$d/indexed_paths.py" .execution/indexed_case.json .execution/indexed_trial.json .execution/indexed_ring.json
./execute.py "$d/indexed_view.py"
```
