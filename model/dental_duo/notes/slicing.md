# Five PETG beds for the Q2C

**Diagnostic slices only. Do not print.** These are two full layouts,
two smaller trials and the separate insert shared by both cases. The
[matching files](../README.md#files-and-print-status) contain only the
parts. The brush and tube never go to the printer.

| Bed | Solids | Orca mass | Normal time | Nearest plate edge | Front-left exclusion |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Cove trial](../cove_trial.step) | 4 | 29.98 g | 1 h 18 min 1 s | 71.550 mm | 61.379 mm |
| [Rail trial](../rail_trial.step) | 3 | 28.42 g | 1 h 9 min 52 s | 69.550 mm | 99.300 mm |
| [Cove](../cove_case.step) | 4 | 242.50 g | 5 h 50 min 49 s | 3.000 mm | 4.432 mm |
| [Rail](../rail_case.step) | 2 | 329.60 g | 8 h 9 min 38 s | 2.505 mm | 1.880 mm |
| [Spacer](../spacer.step) | 1 | 10.57 g | 31 min 54 s | 104.550 mm | 102.475 mm |

The short tests use 12.4% and 8.6% of their respective main plates.
They retain the grip section and a closure in its full orientation.
Cove's two open frames keep the hinge-to-catch distance. Rail tests a
single pair of tracks. The 160 mm tube needs **one** additional spacer.
Leave it out for the 200 mm variation check. Keep these costs separate.

## Position on the plate

Use the [exported layout](../layouts.py) as a single centred object.
Keep the broad outer surfaces on the bed with the insides facing up.
Cove's hinge ears face outward. The two short PETG pins stand on their
heads between the halves. Rail's tall cover is inverted. The open spacer
stands on its narrow rim. Keep the samples in their own layouts.
Redistributing components or changing the brim requires a new check.

The actual printer is a Qidi Q2C with a **270 × 270 mm** plate and a
**0.4 mm** nozzle. The process uses fixed **0.20 mm** layers. OrcaSlicer
2.4.2 reported Generic PETG and a High Temp Plate. The bed stays at
80 °C. The nozzle starts at 245 °C and goes to 250 °C. Each start
command was checked. The diagnostic settings do not specify a tested
material, dry state, strength or machine calibration.

In the first Cove layout the Q2C's 11 × 16 mm excluded corner stopped
the slice even with a narrower brim. Turning the two halves in the
plate plane and relocating the pins gave the present clearance. Rail's
object centre in the emitted G-code is (135.495, 138.280) mm. Measuring
at (135, 135) would miss its stem. The table includes all deposited
lines and their programmed half-widths, including brims. The last column
gives a conservative separation from the excluded rectangle. The purge
routine and machine tolerances need their own checks.

## What reached the toolpath

[Reproduce the slices](repeat.md#rebuild-the-plates) ·
[Exact bytes and settings](beds.json) · [Path calculations](../paths.py)

The evaluator made a mesh from each CAD export in the same orientation.
The [exchange check](../../../cad_inspection/exchange.py) reopened the
STEP and the exact STL that Orca used. Across five beds the largest
bounds or centre difference was 0.001494 mm, and the largest relative
volume error was 0.00088952, within 0.04 mm and 0.002 respectively.
There were no enclosed air shells. The record includes the STEP, STL,
profile, source and G-code hashes, CAD versions and tessellation settings.
Orca sliced the **mesh**. STEP import in the desktop slicer remains untested.

| Bed | Extrusion starts above layer 1 | Least previous-layer overlap | Longest bridge line | Largest uncovered span on a bridge |
| --- | ---: | ---: | ---: | ---: |
| Cove trial | 7,006 | 0.103 mm | 3.569 mm | 0.480 mm |
| Rail trial | 5,241 | 0.067 mm | None | None |
| Cove | 15,246 | 0.080 mm | 3.569 mm | 0.480 mm |
| Rail | 22,388 | 0.067 mm | None | None |
| Spacer | 722 | 0.168 mm | None | None |

All 50,603 starts had some previous-layer footprint under the initial
bead. The straight 1.6 mm release stems, 1.5 mm jaws and 1.8 mm spacer
wall were sampled at the recorded stations on every layer from 18 to
105. No internal gap appeared at those cuts. Minimum covered widths
were 1.5895, 1.4999 and 1.7971 mm respectively. There were no slicer
notices. The separate automatic tree probe at 30° and a 10 mm maximum
bridge length generated no supports on any bed.

These checks have limits. A narrow line touching the previous layer
can still curl. The section cuts omit the tips, roots, window edges and
pin slits. Print direction puts the upright catches, grip arms and pins
at risk of splitting between layers. Inspect the hinge bore, track faces,
vent openings and first layer around the release. Long PETG panels can
bow and change the effort required to close the two ends.

## Failures that changed the layout

- Earlier horizontal ledges spanned roughly 18 mm at the tracks and
  15 mm at the finger pad. The probe placed support under the window.
  The tracks now have sloping faces. The release aperture and its pad
  taper together. Cove uses a peaked roof in each hinge bore.
- Tangent features at a Rail floor slot and the end collar produced
  degenerate mesh faces. The current lead-in and collar clear those cuts.
- A 7% adaptive cubic experiment missed previous-layer contact at five
  starts on the early Cove test, twelve on the Rail test and nineteen on
  the full Cove layout. A solid diagnostic process removed that problem
  in this screen. The extra mass and cooling stresses remain costs.

## Profile and licence

The [diagnostic process](process_2mm_brim.json) derives from the
[resolved Qidi base profile](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.20-standard-adaptive-cubic-7.json)
by the OrcaSlicer and Qidi profile contributors. It retains the inherited
0.20mm Standard @Qidi X3 preset. It changes the name, specifies an outer
brim of 2 mm in place of 5 mm, raises the wall count from two to three
and changes 7% adaptive cubic to 100% rectilinear infill. Pair it with
the [Q2C printer](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json)
and [Generic PETG](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/generic-petg-qidi-q2c-0.4.json).
The process JSON is under [AGPL-3.0](../../dental_cup/profiles/LICENSE.txt).
The design and notes retain the repository's default licence.
