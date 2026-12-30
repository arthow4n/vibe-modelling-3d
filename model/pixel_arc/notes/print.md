# Q2C setup and path checks

[Arc](../README.md) · [Trial STEP](../arc_trial.step) · [First test](../README.md#first-test) · [Orca records](beds.json)

**Archive only. Skip this rejected print.** It keeps the full bearing, both seats, the
scoop and the real thin cover. If the swivel and bow move well, the
three loose parts go straight into the [back](../arc_back.step).
Add [one rim](../arc_rim.step). The cut-down frame is the only test
part to set aside. The [full PETG bed](../arc_full.step) replaces the
trial and back if making everything in one go.

## Place and slice

- Keep each STEP in millimetres at 100%, as oriented. Keep the four
  solids on their common bed plane. Centre the set together, with
  rotations off. Leave the spacing as supplied. Print by layer.
  Colour identifies parts in the drawings. Each bed uses one spool.
- Put the **outside** of the rigid back or frame on the bed. The circular
  step opens upwards. Lay the swivel on its wide foot, arches up. The
  bow's flat face runs through both short pivots on the bed. Keep the
  cover flat, with its bed face towards the dummy at assembly.
- Lay the TPU rim on the **camera surround**. Both openings and the
  strip between them start on the bed. The screen lip finishes on top.
  Look for the upper microphone passage and split button covers.
- Use the Q2C 0.4 mm nozzle, 0.20 mm layers, Arachne and 100% rectilinear
  infill. No brim, raft or supports. Use your known plate and material
  preparation. The temperatures below describe these slices.

| Bed | Walls | First layer, then nozzle | High Temp Plate | OrcaSlicer 2.4.2 estimate |
| --- | ---: | --- | --- | --- |
| [Trial](../arc_trial.step) | 4 | 245 then 250 °C | 80 °C | 14.54 g PETG · 32 min 20 s |
| [Back alone](../arc_back.step) | 4 | 245 then 250 °C | 80 °C | 29.87 g PETG · 45 min 9 s |
| [Full PETG](../arc_full.step) | 4 | 245 then 250 °C | 80 °C | 39.68 g PETG · 1 h 6 min 40 s |
| [Rim](../arc_rim.step) | 2 | 230 °C throughout | 35 °C | 21.23 g TPU 95A · 2 h 25 min 46 s |

Going through the trial and reusing the three parts takes about
**65.64 g and 3 h 43 min 15 s** including the frame. The assembled case
uses about 61 g. The owner often sees shorter times on this machine.
The estimates here have no timing correction.

![Actual first-layer commands for trial, full set and rim. Enlarged section through one pivot, arch and cover.](beds.png)

The three first layers share a scale. The enlarged section registers
the right pivot at X 19.50 in the swivel. It undoes the initial 4.5°
tilt so the pivot's print layers lie horizontally. The spaces between
stripes show layer boundaries. Other small gaps can be real omissions
in the projected widths. These commands do not show cooled plastic.

## Where to look in the preview

1. **Both ends of the bow.** Follow the outside wall on layer two. On
   the first round-ended version it ran for as much as 5.09 mm with
   no overlap below. Two shallow flats on each end brought the local
   unsupported run below 0.01 mm. Each checked end has 22 courses.
2. **Underside of the arches.** The 45° faces leave a short flat to
   bridge. A local scan found up to 1.92 mm without any preceding
   bead underneath. A longer line includes its supported ends.
   Look for eight or nine layers through the middle of the arches.
   Watch these two bridges for droop. A single loose string can jam
   a seat. The small registration line on the back spans under 0.70 mm.
3. **Thin cover and raised foot.** Three layers of cover, six of flange
   and seven of retaining lip use 16 of the back's 17 layers. The
   remaining 0.20 mm allows the swivel to run. Check for an extra
   course, ripples or a thick first layer.
4. **Rim.** The local mic scan found about 0.15 mm without previous
   overlap. At the sampled button sections there was at least 0.75 mm
   of TPU. All eight lands were present with 0.12 mm nominal squeeze.
   The four front ramps had about 0.080 mm vertical bias on layers
   65–70 with no unsupported span found in those local scans.
   An earlier sparse TPU slice started a line at Z 14.2 with a 0.058 mm
   gap to the previous course. The solid profile removed that miss.

Let the parts cool fully. Free the thin cover gently, without creasing it.
Remove stray threads with fingers. Inspect the hidden seat ceilings
from below and check the openings against light. Stop if anything needs
carving, a pivot shows a split, a pad is missing or the cover rocks on a
flat surface. Do not sand down the pivots to force a fit.

## Measured from the commands

The [path check](../paths.py) expands each extrusion by half its recorded
width and checks starts against the previous layer. A moving line can
still run beyond support after a good start. The bridge checks follow
consecutive short strokes in local windows around the critical features.
Any partial width overlap counts. These checks cannot predict sag, weak
adhesion, stringing or how two real surfaces will slide.

| On the centred bed | Trial | Full PETG | Back alone | TPU rim |
| --- | ---: | ---: | ---: | ---: |
| New chains above layer one | 3,114 | 3,602 | 1,773 | 2,410 |
| Least overlap at a start, mm | 0.062 | 0.052 | 0.043 | 0.070 |
| Least clearance to bed edge, mm | 30.58 | 30.58 | 53.65 | 51.60 |

All four retained jobs fit the 270 × 270 × 256 machine, clear the
11 × 16 exclusion and generated no support or brim. The separate
back has about 1.80 mm of commanded width on the narrow camera rail
at the checked height, as does the full bed.

For the pivots the calculation takes the largest radius to a commanded
stair corner and the smallest radius inside a seat. It samples 18
stations per end. The opposing corners need not line up at the same
time. The swivel comparison uses full radial extremes at the bearing
and flange. The cover check follows its projected footprint through
the back opening.

| Space left in the commanded widths, mm | Trial | Full PETG |
| --- | ---: | ---: |
| Pivot radial minimum at sampled stations | 0.095 | 0.096 |
| Swivel body radial minimum | 0.141 | 0.139 |
| Flange radial minimum | 0.149 | 0.149 |
| Cover entry | 0.130 | 0.126 |

The trial frame sits a little lower and further left on purpose.
Centring an earlier layout put two small gaps directly above each
other in one arch, on layers 26 and 33. At five points between X 18.85
and 18.95 from the swivel centre, only seven layers crossed the roof.

The final layout puts the swivel at X 210.825, Y 158.000 on both
beds to within 0.001 mm in the slicer. Each bed now has eight layers
at 14 points and nine at 308 across both arches. Both centre lines
at X ±19.50 have nine. The 322 stations are 0.025 mm apart over the
central 4 mm of each roof. Import or placement changes can shift these
gaps. Check the preview even at solid infill.

The wider relief on the two sloping saddle walls recovered about
0.06 mm at the tightest pivot. A rough seam, a high bed or a small
flow error can still consume the available space. This is the reason
to **try the bearing unloaded** before making the case.

## Reproduce the checks

[Bed construction](../prints.py) supplies the STEP and the matching
source mesh. The [exchange and settings record](beds.json) gives the
STEP, mesh, G-code and profile hashes, versions, estimates, support
checks and per-solid comparisons. The four STEP imports contained
4, 4, 1 and 1 solids for trial, full, back and rim. The maximum difference
in checked bounds was under 0.002 mm and the largest per-solid volume
difference under 0.05%. The Orca runs sliced the matching source meshes.
**GUI STEP import is unverified.** Inspect the imported layer preview
before printing, especially at the pivots and cover.

From the repository root with the locked environment and external
OrcaSlicer available, use an empty output directory. Keep the runs
until the last two checks finish.

```sh
set -e
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
out=.execution/arc
mkdir -p "$out"
for job in trial full back rim; do
  process=model/pixel_grip/profiles/petg.json
  material=$p/generic-petg-qidi-q2c-0.4.json
  if test "$job" = rim; then
    process=model/tpu_damping_box/profiles/tpu-selected-process.json
    material=model/tpu_damping_box/profiles/tpu95a.json
  fi
  ./evaluate_model.py model/pixel_arc/arc_$job.py --views none \
    --slice --slice-placement center --slice-keep-run --summary \
    --report "$out/$job.json" --slice-printer "$p/qidi-q2c-0.4-nozzle.json" \
    --slice-process "$process" --slice-filament "$material" \
    --slice-bed "High Temp Plate"
done
./execute.py model/pixel_arc/paths.py "$out"
./execute.py model/pixel_arc/maps.py "$out"
```

[First assembly](../arc_guide.py) · [Fit and limits](checks.md) ·
[Grip checks](handling.md) · [Test instructions](../README.md#first-test)
