# How much will the closed case rock?

**Try 30 mm of overlap and 0.22 mm of play per side.** The extra 5 mm of
guide costs 5 mm of pickup height and about 1.8 cm³ of material. It also
lets the hood find the sleeve before meeting the spring. Thickening the
whole rim would add a visible belt for much less improvement.

The [12 mm printed joint](../dental_travel_case/notes/m1.md#full-box-print-feedback--2026-10-15)
felt unstable and pulled apart by hand. A local sample had seemed to hold.
The later [30 mm rotary joint](../dental_travel_case/notes/rotary_case.md#full-rotary-travel-case)
used 0.20 mm guide play. That is a useful reference for this printer.
A tight corner could still bind on a bowed, damp or stringy print.

### Loaded comparison

Hold the cup and pull up on the hood without touching the button. Even a
centred pull twists the case because the latch is on one face. Enough
rotation to strike the brush or lose a shoulder would change the design.

| Nominal overlap | Play per side | Straight 4.1 N | Add 2 N sideways | Straight 16 N |
| --- | --- | ---: | ---: | ---: |
| 25 mm | 0.32 mm | 2.8° | 3.2° | 3.5° |
| Same, 0.8 mm thicker collar | 0.32 mm | 2.7° | 3.1° | 3.3° |
| 25 mm | 0.22 mm | 2.0° | 2.3° | 2.6° |
| 30 mm | 0.32 mm | 2.2° | 2.5° | 2.7° |
| **30 mm** | **0.22 mm** | **1.6°** | **1.8°** | **2.0°** |

Angles are model estimates of combined pitch and roll at the far ends.
At 150 mm from the seam, 2.8° corresponds to about 7 mm lateral movement,
1.6° to about 4 mm. The corners carry much of the reaction. Splitting it
equally across a flat wall and its corners overstated the outward movement.
The metal-free catch still needs its own press, bending and wear checks.

In the 30 mm / 0.22 mm case the two bearing heights change their **radial**
alignment by less than 0.2 mm across these load cases, compared with
2.21 mm nominal engagement. This isolates the case walls. A separate
10 N squeeze on the unsupported hood alone moves one catch inward about
0.46 mm. Leave additional button travel for this and press before lifting.

### Reproduce the comparison

Run `./execute.py --isolated model/dental_cup/lap.py` with
[CalculiX](../../physical_analysis/README.md#setup) on PATH. The
[script](lap.py) regenerates [the readings](lap.json). Both 3 and 2 mm
nominal meshes put the chosen guide within 0.01° of the same straight lift.
This checks sensitivity to discretisation only.

- The model uses the full free wall lengths between the closed ends and
  the joint. C3D8I solids represent the curved sides, ends held as rigid
  rings, approximate keeper blocks and stiffer strips at the channels.
  The two guide plays change the contact gap on the same meshed walls.
- Unit loads on patches preserve each force and moment. The two stiffness
  matrices give the response at these patches. Let the halves move freely
  in six directions. Solve for compressive contacts at the guides, seam and
  two bearing slopes by minimising complementary energy in force balance.
  Check reciprocity, balance, gaps and unloaded contacts. This is a linear,
  frictionless calculation with fixed contact directions. The arms are
  rigidly connected to their roots here. Omit radial draw-in.
- 4.1 N represents a hypothetical 418 g loaded lower half. 16 N is a pull
  sensitivity. The lateral load acts toward the front at 245 mm from the
  base. Also try 8 N up at (−16, 22) mm, a hood squeeze and a softer case.
  Assume isotropic 1500 MPa, Poisson ratio 0.37, with 900 MPa in the softer
  run. These are assumptions informed by [printed PETG data, p. 2](https://sourcegraphics.com/wp-content/uploads/2021/05/ultimaker-petg-technical-data-sheet-en.pdf#page=2)
  from a different printer. The Q2C material and layer adhesion are unknown.

This comparison cannot rate incidental opening, impact, failure load,
release under pressure or service life. Challenge the assembled, loaded
case before trusting the closure. A short sample can check a fit but
removes the leverage that mattered in the full print.

[Back to the dental kit](README.md)
