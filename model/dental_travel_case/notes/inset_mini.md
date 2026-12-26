# Try the lock on a 55 mm box

[Three-piece STEP plate](../inset_mini.step) · [Matching STL](../inset_mini.stl) ·
[Exterior and lid lifted](../renders/assembled/inset_mini_views_inspections/sheet.png) ·
[Zoomable diagram](../renders/assembled/mini_lock/operation.svg)

Think of a sliding door bolt. The lid lowers a loop into the body. The bolt
slides through that loop. A spring on the bolt keeps it in the body even when
you take the lid away.

![Insert, open, lock and the spring stop in CAD section](../renders/assembled/mini_lock/operation.png)

## Try it

1. Print all three pieces together, no liner. **[Clip both temporary ties](inset.md#thumb-window)
   flush at top and bottom** with small cutters. Clear debris and inspect the channel
   through the side hole for sag. Check that the lid seats with its loop in the
   notch, then remove it.
2. Face the window toward you. Push the beveled solid end into the right side
   hole, grooves toward you, spring trailing against the inner wall. Finish
   with your thumb on the grooves until the first click. Installation is
   permanent. Stop if it binds, cracks or the spring fails to return.
3. **Watch with the lid off.** Slide left and see the bolt cross the empty
   notch. Slide right to the stop. The notch clears and the bolt stays inside.
   This is OPEN. Leave it there to seat the lid.
4. **Lock** by sliding all the way left, 16.65 mm to the second click. Check
   that the grooves are at the left end and gently test the lid while holding
   the base. A little play is expected, but the loop should catch. Release
   tension, slide right to OPEN and lift straight up.

## Print and comparison

Keep the supplied plate placement. Stand both shells on their closed ends
(lid upside down) and keep the bolt flat along bed X. OrcaSlicer 2.4.2,
[Qidi Q2C 0.4 mm](../../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json),
[QIDI PLA Rapido Matte](inset/pla.json), [process](inset/process.json).
Use Arachne, 0.2 mm layers, three walls, solid rectilinear fill, auto brim
5 mm, **90° bridge angle, supports off**.

| Matching PLA plate | Normal time | Volume | Mass at profile density of 1.42 g/cm³ |
| --- | ---: | ---: | ---: |
| [Mini](inset_mini/slice.json) | 2 h 17 min 40 s | 59.01 cm³ | 83.80 g |
| [Full](inset/slice.json) | 4 h 29 min 31 s | 122.47 cm³ | 173.91 g |

G-code estimates for the supplied STLs, excluding liners. The short box saves
49% of the time and 52% of the filament. The STEP reimport yielded three valid
solids with closed, nondegenerate triangulations. Orca GUI STEP import is untested.

The main mini slice has no support paths. The separate auto-support probe
still proposes material around the body channel and window (review exit 2).
The longest guide and eye bridge lines at Z 19 and 48.2 mm respectively
are 8.36 and 5.26 mm, matching the [full design](inset.md). At Z 17 mm the
window roof crosses gaps up to 6.89 mm between underlying paths at Z 16.8
(including both ties at bed X 47 and 54). Each tie has 0.85 mm of material
at its center on all 38 sampled layers. Minimum spring slit across 224
samples is 2.34 mm. Check bridge finish and tie removal before inserting.

## What this tests

The short box retains the full perimeter, 30 mm sleeve, four seats, both
guides, lid eye, port, detents, stops and the original bolt. Two 1 mm end
plates close the crop just below the notch and above the sleeve. The
[CAD checks](inset_mini/verification.json) compare the common volume in both
directions, including the print ties and trimmed state. They sample insertion
and travel with prescribed spring bends, lid-off escape attempts and lift.
Even with 1.52 mm of bolt travel toward the opposite position, OPEN clears
through a 60 mm lift and LOCK obstructs a 1.6 mm lift with both guides engaged.

**Unprinted.** Spring return, click feel, sag and actual operation remain
unknown. Short ends change stiffness and leverage. This test cannot establish
full-length fit, liner clearance, rocking resistance, load capacity or durability.

| Scope | Printed | Files | Purpose |
| --- | --- | --- | --- |
| Test pieces | Unknown | [STEP](../inset_mini.step) · [STL](../inset_mini.stl) | Understand the captive lock |
| Full object | N/A | [Separate prototype](inset.md) | Unchanged |

## Reproduce

[Plate](../inset_mini.py) · [Crop](../inset_mini_design.py) · [Checks](../inset_mini_checks.py) ·
[Drawing](../inset_mini_guide.py) · [Views](../inset_mini_views.py)

```sh
D=model/dental_travel_case
./execute.py "$D/verification.py" --variant inset-mini
./execute.py "$D/inset_mini_guide.py"
./evaluate_model.py "$D/inset_mini_views.py" --inspect all --output-dir renders/assembled
./evaluate_model.py "$D/inset_mini.py" --views none --slice --slice-placement preserve \
  --slice-keep-run --slice-printer .codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json \
  --slice-process "$D/notes/inset/process.json" --slice-filament "$D/notes/inset/pla.json" --summary
```

OpenAI GPT-6 family, exact model and reasoning effort not exposed. Codex
cloud coding agent, OpenAI. User requested a small working lock demonstrator.
