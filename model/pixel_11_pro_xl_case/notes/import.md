# V4S full case • Orca import and export

**Earlier Pixel 11 Pro XL case.** This import fix applies to the older full case with three hard-to-remove port supports. [Current grip and case](../../pixel_grip/README.md).

**Download the [corrected STEP](../supported_case.step) into a fresh Orca project.** Choose Qidi Q2C 0.4, confirm the actual TPU preset and use the [V4S case settings and orientation](https://github.com/arthow4n/vibe-modelling-3d/blob/afd08e4571ffdf0262840dd88c3d3c86913abe04/model/pixel_11_pro_xl_case/README.md). Keep the guard beside the shell at 100%. If STEP still shows invalid edges, import the [model-only 3MF](../supported_case.3mf) on a fresh plate. This contains the same triangles as the corrected STL and no machine settings or toolpaths.

Check Preview for both parts, three lower inserts and a clear gap under each roof. Export a new sliced plate. Keep the earlier slice out of this test. If the printer rejects the export, stop and capture the exact message, whether it appeared at import, export, transfer or printer selection, the slicer version and the transfer method. For a compatibility comparison, re-slice the corrected model with the matching Q2C preset in [QIDI Studio](https://wiki.qidi3d.com/en/software/qidi-studio/quick-guide). Do not rename extensions, patch printer IDs or bypass a warning.

## What changed

The [owner report](../README.md#verification-and-print-status) concerns the whole case after slicing. I reproduced a mesh warning on the [original V4S file](https://github.com/arthow4n/vibe-modelling-3d/blob/9ad30d92112e7eccc26c9cd0493577efa7672406/model/pixel_11_pro_xl_case/supported_case.step). The exact post-slice rejection remains unexplained.

- Both original solids passed CAD validity. OrcaSlicer 2.4.2 on Linux reported four non-manifold edges on STEP import at 0.003 mm linear and 0.50 angular tolerance, with splitting disabled.
- The original case and trial STL each contained two collapsed triangles at the lower mic shoulder. Remeshing the original case STEP exposed four. Moving the two lower relief corners 0.10 mm outward and 0.08 mm down cleared the sliver. Boolean comparison against the original STEP found 1.282 mm³ removed on each layout, zero added and zero difference outside a 9 × 6 × 4 mm box centred at (25, 82.4, 5.6). The pointed roof and three lower inserts remain intact.
- The mic edit alone still gave the four-edge Orca warning. A saved Orca project had two vertex indices at the same position on the swivel chamfer near model (17, 0, 0). Turning the circular cutter seam 30° kept the dimensions and resolved the split. The corrected case and trial opened without the warning. The ring is unchanged.

## Repeatable checks

Run from the repository root after [exporting the layouts](v4s.md). The second command regenerates the fallback and reads it back. Optionally append a project saved from Orca immediately after STEP import to check the slicer's triangle indices before welding coincident points.

```sh
./execute.py model/pixel_11_pro_xl_case/verification.py --variant V4S
./execute.py model/pixel_11_pro_xl_case/check_import.py
```

The [regression check](../check_import.py) caught the old collapsed facets and the intermediate project's four unpaired edges. All corrected STL and STEP remesh checks passed, including the button and PETG controls. The corrected full STEP (SHA-256 `fd923592f8c07e775f7235ba0fd33decf415d03241d68610d2759ac1b40aeb41`) yielded 56,072 shell and 11,796 guard triangles in the Orca project with every directed edge paired. The fallback round-tripped all 68,612 indexed STL triangles exactly. Different tessellators give different triangle counts.

Nine CAD checks passed. The supported STL layouts and fallback 3MF sliced with the repository Q2C TPU settings. The separate automatic support probe still flags lower bridges for review. Keep automatic support off for the [built-in insert test](v4s.md). Physical removal, bridging and fit remain open.

## Local export versus printer acceptance

In the Orca GUI I sliced the corrected STEP using the bundled Q2C 0.4, Generic TPU 95A and 0.16 mm Optimal presets with supports off. This separate export test used 230 °C nozzle and 35 °C bed. The local sliced 3MF passed ZIP integrity and XML checks. Its 3,325,115-byte G-code matched the embedded MD5 `54FEAEE995DBD22636830914A664C7CD`. Plate metadata indicated a 0.4 nozzle, no out-of-bounds object and no automatic support. The header, layer changes and print stats agreed on 83 layers through Z 13.32. The file included a 150 × 150 thumbnail, `PRINT_START BED=35 HOTEND=230 EXTRUDER=0`, `SET_PRINT_STATS_INFO TOTAL_LAYER=83` and closing executable and configuration markers.

Orca's start script matched the repository machine preset. QIDI Studio's [Q2C preset](https://github.com/QIDITECH/QIDIStudio/blob/21d47457919212b8af3f97705716c261b97be559/resources/profiles/Q%20Series/machine/Qidi%20Q2C%200.4%20nozzle.json) uses Klipper, supports 3MF and uses the same start macro arguments. Subsequent command order, thumbnail settings and end scripts differ. The official [machine identifier](https://github.com/QIDITECH/QIDIStudio/blob/21d47457919212b8af3f97705716c261b97be559/resources/profiles/Q%20Series/machine/Qidi%20Q2C.json) is `QD_Q2C` while Orca exported `Qidi-Q2C`. These differences alone cannot establish a firmware incompatibility. No file was sent to a printer.

Recorded 2026-12-18 by OpenAI Codex Cloud. Session handoff specifies GPT-6.3 Astra with medium reasoning effort. See [attribution](../README.md#attribution).
