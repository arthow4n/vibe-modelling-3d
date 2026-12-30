# Two beds for the QIDI Q2C

[Case and assembly](../README.md) · [Print placement](../prints.py) ·
[Slice receipts](beds.json) · [Command checks](../paths.py)

**Unprinted. Digital and product release denied.** Skip these jobs
until the [grip failure](checks.md#why-the-grip-is-denied) is resolved.
The tiny positive gaps in the commanded paths leave
little room for real overextrusion, sag, strings or a warped bed.
A changed packing, STEP tessellation or slicer preset can change them.

## Files and setup

Use one 0.4 mm nozzle. Import each STEP in millimetres as one **group**,
at 100%, centred with the supplied orientation and spacing. Print by
layer. No automatic reorientation or individual part arrangement.
Remove the inert phone, plug and bank from consideration. None belongs
on a bed. The CAD already puts the parts in print orientation.

| Job | Contents | First / later nozzle and bed | Walls | Estimated material and time |
| --- | --- | --- | --- | --- |
| [PETG STEP](../bridge_full.step) · [source](../bridge_full.py) | Outer plate rails up, inner back smooth side down, swivel flange down and ring flat face down | 245 / 250 °C, 80 / 80 °C | 4 | 42.62 g · 1 h 10 min 57 s |
| [TPU 95A STEP](../bridge_rim.step) · [source](../bridge_rim.py) | One uncompressed rim, screen edge down | 230 / 230 °C, 35 / 35 °C | 2 | 21.23 g · 2 h 25 min 46 s |
| Full kit | Four rigid parts and one flexible rim | Two jobs | | 63.85 g · 3 h 36 min 43 s |

OrcaSlicer 2.4.2, High Temp Plate, 0.20 mm layers, 0.50 first width,
0.42 outer and 0.45 inner, 100% rectilinear infill. No brim, supports,
printed breakaway aids or added hardware. Use the Q2C profile and
Generic PETG with [the mechanism process](../../pixel_grip/profiles/petg.json).
The other bed uses the existing [TPU 95A](../../tpu_damping_box/profiles/tpu95a.json)
and [0.20 Arachne process](../../tpu_damping_box/profiles/tpu-selected-process.json).
The machine, profile and actual plate-start settings are in
[the measurements](beds.json). Match the material and machine physically
before trying these temperatures. Inspect the first layers after cooling.
Do not force a tight bearing into the case or shave a retaining wall.

## What was measured

Both automatic support probes generated no support. The runs had no
log notices. Each command start measured bed 80 / nozzle 245 for PETG or
35 / 230 for TPU. No physical printer was connected. The nearest path
to a bed edge is 20.98 mm on the rigid job and 51.60 mm on the soft job.

| Feature | Measured from commanded paths |
| --- | --- |
| First deposited chains after the bed layer | 4,447 starts on PETG and 2,410 on TPU. Narrowest underlying overlaps 0.034 and 0.070 mm. A positive projection alone cannot establish adhesion. |
| Two rails and two folded stops | 78 rail stations start on the plate and reach layer 28. Each stop reaches course 12 on the swivel. Look along the whole top for lifted edges and ridges. |
| Swivel | Boss radial room 0.148 mm. Flange radial room 0.225 mm. The three-course floor, six-course flange and seven-course retaining lip leave one course of axial room in the 17-course back. |
| Rod ends and tracks | Maximum measured envelope radius 1.894 mm. Closest arch radius 2.017 mm. The floor limits radial room to 0.106 mm. Minimum measured arm track 4.798 mm for a 4.40 mm arm. |
| Roof | At least eight occupied courses over all 322 stations. Nine at the two centres, ten stations below nine. Longest measured local arch bridge 1.554 mm. No measured unsupported span at the selected pivot starts. |
| TPU perimeter | 76 layers. Key web 0.759 mm minimum, top mic span 0.150 mm. Eight 0.12 mm side squeezes. Front bias 0.080 mm. These are geometric values before flex. |

Earlier, a different bed placement left a seven-course section and
the rounded heel gave less reliable starts. The revised bevel and
print positions put the swivel centre at about X 219.72, Y 161.37.
Use these results for that packing only. Check both pivot tips, the
first loops of the bearings, the roofs, floor, retaining edge and rails
in the actual preview.

The two STEP solids sets match the source meshes used by Orca within
0.00178 mm on checked extents and 0.047% by volume. There are four
rigid solids and one flexible solid. The verifier also imports both
STEP files and checks each location and volume against current CAD,
including the **loose** sleeve. The [full digests](beds.json) identify
the inputs and actual G-code. For the matching mesh inputs, these are
the SHA-256 values.

- PETG `cca14cba7470fdf588fdc9ba0b7f225ca8ebed0dfa2a1341a84bc39c69bbba27`
- TPU 95A `02f7e4cba1979ad84f7686ac4d28d9b74fb6691f213e0668961fdb026b116814`

These runs slice the exported meshes. A desktop STEP import can
retessellate or rearrange the parts. That route, a physical print
and the actual fit remain unverified. Keep routine meshes and toolpaths
in scratch. [Recovering an earlier input](../../../execution/README.md#recover-an-earlier-slice-input)

## Reproduce

From the repository root with its locked environment, Orca and browser
prerequisites. Keep the two retained run directories until the path
analysis finishes. The exports replace the local STEP files. If the
geometry or assembly recipe changes, regenerate the corresponding
public surfaces and review before retaining the new evidence.

```sh
out=.execution/pixel
mkdir -p "$out/q2c"
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
for job in full rim
do
  process=model/pixel_grip/profiles/petg.json
  material=$p/generic-petg-qidi-q2c-0.4.json
  if test "$job" = rim
  then
    process=model/tpu_damping_box/profiles/tpu-selected-process.json
    material=model/tpu_damping_box/profiles/tpu95a.json
  fi
  ./evaluate_model.py model/pixel_bridge/bridge_$job.py --views none \
    --export --slice --slice-placement center --slice-keep-run --summary \
    --report "$out/q2c/$job.json" --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process "$process" --slice-filament "$material" --slice-bed "High Temp Plate"
done
./execute.py --threads 1 model/pixel_bridge/paths.py "$out/q2c"
./evaluate_model.py model/pixel_bridge/bridge_guide.py --views none --compare all \
  --summary --report "$out/guide.json"
./execute.py --threads 1 model/pixel_bridge/review.py docs/objects/pixel-bridge.json
node model/pixel_bridge/views.mjs
./execute.py --threads 1 model/pixel_bridge/handling.py "$out/handling.json" --images
node model/pixel_bridge/contact.mjs "$out/contact.json"
./execute.py --threads 1 model/pixel_bridge/entry.py "$out/entry.json" --images
node model/pixel_bridge/movie.mjs "$out"
```

Check the assembly output against its current public revision. Use
the exact HTML generated by the evaluator. If the revision changes,
update the review links, catalog and revision in [receipts.py](../receipts.py)
before running the movie and release checks. Keep the two MP4s in
scratch. The receipts command condenses the new raw runs. Run it
only after reviewing those runs against the same inputs.

```sh
./execute.py --threads 1 model/pixel_bridge/receipts.py .execution/pixel assembly beds handling contact entry movies
./execute.py --threads 1 model/pixel_bridge/release.py --variant bridge --stage digital
./execute.py --threads 1 model/pixel_bridge/release.py --variant bridge --stage product
```

[Review the individual denials](contract.md#make-the-decision).
